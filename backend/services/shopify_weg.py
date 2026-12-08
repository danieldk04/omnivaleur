"""Niet herplaatsen wat in de Shopify-winkel niet meer te koop is (08-12-2026).

Zelfde gat als bij WooCommerce (services/woocommerce_weg.py): alleen BESTELLINGEN
werden gezien. GEMETEN 08-12: bij 31d28378 stonden 14 gearchiveerde producten nog
op Marktplaats of Vinted en kregen er 10 een nieuwe plaatsing; bij 5aae4954 stonden
587 uitverkochte producten nog online (8 van 8 steekproeven ook in de winkel zelf
niet te koop).

DE REGEL, alleen bij verkopers voor wie de winkel de bron is (is_bron):
  - verwijderd of gearchiveerd → elk uur overal afgemeld (Daniel, 08-12-2026);
  - uitverkocht → NIET afgemeld, alleen niet meer herplaatst. Een voorraadwinkel
    vult weer aan en dat is niet aan ons om te beslissen.
"""
from __future__ import annotations

import asyncio
import logging

import httpx

from backend.database import fetch_all, fetch_all_in, get_db, naast_de_lus
from backend.services import woocommerce_weg
from backend.services.woocommerce_weg import LEVEND, REM_AANDEEL, REM_AANTAL, WEG_UIT_WINKEL

logger = logging.getLogger(__name__)

REDEN = "Removed: this product is no longer for sale in your Shopify shop."
NIET_TE_KOOP = "Not relisted: this product is no longer for sale in your webshop."


def niet_meer_te_koop(product: dict | None) -> bool:
    """Verwijderd, gearchiveerd of uitverkocht. Een concept telt niet mee."""
    if product is None or product.get("status") == "archived":
        return True
    varianten = product.get("variants") or []
    return bool(varianten) and all(
        v.get("inventory_management") == "shopify"
        and v.get("inventory_policy") != "continue"
        and int(v.get("inventory_quantity") or 0) <= 0
        for v in varianten)


def weg_uit_winkel(product: dict | None) -> bool:
    return product is None or product.get("status") == "archived"


def winkelproducten(rijen: list[dict], aangemaakt: str) -> list[str]:
    """De productnummers waar dit artikel in de winkel aan hangt.

    Een 'delisted' Shopify-rij telt alleen als het product al in de winkel stond
    voor het artikel bij ons bestond. Anders hebben wij het er zelf neergezet en
    weer weggehaald (knop Delist), en dat zegt niets over de andere kanalen.
    """
    uit = []
    for r in rijen:
        if r["platform"] != "shopify" or not r.get("platform_listing_id"):
            continue
        gezet = str(r.get("listed_at") or "")
        if r.get("status") == "delisted" and not (gezet and gezet[:19] < str(aangemaakt)[:19]):
            continue
        uit.append(str(r["platform_listing_id"]))
    return uit


def te_veel_tegelijk(verdacht: int, alle: int) -> bool:
    return verdacht > max(REM_AANTAL, int(alle * REM_AANDEEL))


async def _lees_product(shop: str, token: str, product_id: str) -> dict | None:
    url = f"https://{shop}/admin/api/2024-10/products/{product_id}.json?fields=id,status,variants"
    async with httpx.AsyncClient(timeout=httpx.Timeout(15.0, connect=10.0)) as c:
        r = await c.get(url, headers={"X-Shopify-Access-Token": token})
    if r.status_code == 404:
        return None
    r.raise_for_status()
    return r.json()["product"]


async def _nog_in_de_winkel(shop: str, token: str, nummers: list[str]) -> set[str]:
    """Welke van deze producten staan er niet-gearchiveerd. 250 per verzoek."""
    uit: set[str] = set()
    async with httpx.AsyncClient(timeout=httpx.Timeout(40.0, connect=10.0)) as c:
        for i in range(0, len(nummers), 250):
            r = await c.get(f"https://{shop}/admin/api/2024-10/products.json",
                            params={"ids": ",".join(nummers[i:i + 250]), "limit": 250,
                                    "fields": "id,status"},
                            headers={"X-Shopify-Access-Token": token})
            r.raise_for_status()
            uit |= {str(p["id"]) for p in r.json()["products"] if p.get("status") != "archived"}
            await asyncio.sleep(0.55)
    return uit


async def _winkel(db, user_id: str) -> tuple[str, str] | None:
    """(domein, sleutel) als dit een leesbare winkel is die de bron is."""
    from backend.platforms.shopify import _shop_creds
    from backend.services.shopify_auto_import import is_bron

    cred = ((await naast_de_lus(lambda: db.table("platform_credentials").select("*")
             .eq("user_id", user_id).eq("platform", "shopify").limit(1).execute(), herkans=True)).data or [])
    if not cred or not await naast_de_lus(lambda: is_bron(db, user_id)):
        return None
    shop, token = await _shop_creds({**cred[0], "user_id": user_id})
    if not shop or not token or token == "session":
        return None
    return shop, token


def _kandidaten(db, user_id: str) -> dict[str, list[str]]:
    """Artikelen met een winkelproduct die elders nog (kunnen) staan."""
    aangemaakt = {r["id"]: r.get("created_at") for r in fetch_all(
        lambda: db.table("items").select("id,created_at").eq("user_id", user_id))}
    per_item: dict[str, list[dict]] = {}
    if aangemaakt:
        for r in fetch_all_in(lambda: db.table("listings")
                              .select("id,item_id,platform,platform_listing_id,status,listed_at"),
                              "item_id", list(aangemaakt)):
            per_item.setdefault(r["item_id"], []).append(r)
    uit = {}
    for item_id, rijen in per_item.items():
        producten = winkelproducten(rijen, aangemaakt[item_id])
        if producten and any(r["platform"] != "shopify" and r.get("status") in LEVEND for r in rijen):
            uit[item_id] = producten
    return uit


async def controleer_winkel(db, user_id: str, droog: bool = False) -> dict:
    """Eén ronde: wat verwijderd of gearchiveerd is, gaat overal af."""
    winkel = await _winkel(db, user_id)
    if not winkel:
        return {"overgeslagen": "geen leesbare bronwinkel"}
    alle = await naast_de_lus(lambda: _kandidaten(db, user_id))
    if not alle:
        return {"weg": 0, "afgemeld": 0}
    nog = await _nog_in_de_winkel(*winkel, sorted({p for ps in alle.values() for p in ps}))
    if not nog:
        return {"overgeslagen": "niets gevonden, dat is een storing en geen uitverkoop"}
    verdacht = {i: ps for i, ps in alle.items() if not any(p in nog for p in ps)}
    if te_veel_tegelijk(len(verdacht), len(alle)):
        logger.error("shopify-weg: %s mist ineens %d van %d producten, niets gedaan",
                     user_id[:8], len(verdacht), len(alle))
        return {"overgeslagen": "te veel tegelijk", "verdacht": len(verdacht)}
    weg = []
    for item_id, producten in verdacht.items():
        # Per product navragen: pas een 404 of 'archived' op dit ene product telt.
        stand = []
        for p in producten:
            stand.append(await _lees_product(*winkel, p))
            await asyncio.sleep(0.55)
        if all(weg_uit_winkel(x) for x in stand):
            weg.append(item_id)
    if droog:
        return {"weg": len(weg), "items": weg}
    afgemeld = 0
    for item_id in weg:
        try:
            if await woocommerce_weg.haal_weg(db, user_id, item_id, bron="shopify", reden=REDEN):
                afgemeld += 1
        except Exception:  # noqa: BLE001 — één artikel mag de rest niet tegenhouden
            logger.exception("shopify-weg: afmelden van %s mislukt", item_id)
    return {"weg": len(weg), "afgemeld": afgemeld}


async def controleer_alle_winkels() -> dict:
    db = get_db()
    rijen = ((await naast_de_lus(lambda: db.table("platform_credentials")
             .select("user_id").eq("platform", "shopify").execute(), herkans=True)).data or [])
    totaal = {"winkels": 0, "afgemeld": 0}
    for rij in rijen:
        try:
            uit = await controleer_winkel(db, rij["user_id"])
            totaal["winkels"] += 1
            totaal["afgemeld"] += uit.get("afgemeld", 0)
        except Exception as e:  # noqa: BLE001 — niet te lezen is geen bewijs van weg
            logger.warning("shopify-weg: %s: %s", rij["user_id"][:8], e)
    return totaal


async def reden_om_niet_te_herplaatsen(db, item_id: str, user_id: str) -> str | None:
    """Vlak voor een herplaatsing. None = mag. Anders de zin voor de verkoper.

    Niet te lezen (sleutel verlopen, Shopify hikt) = mag: anders staat bij een
    kapotte koppeling al het herplaatsen stil.
    """
    rijen = ((await naast_de_lus(lambda: db.table("listings")
              .select("platform,platform_listing_id,status,listed_at")
              .eq("item_id", item_id).eq("platform", "shopify").execute(), herkans=True)).data or [])
    if not rijen:
        return None
    item = ((await naast_de_lus(lambda: db.table("items").select("created_at")
             .eq("id", item_id).limit(1).execute(), herkans=True)).data or [{}])
    producten = winkelproducten(rijen, item[0].get("created_at") or "")
    if not producten:
        return None
    try:
        winkel = await _winkel(db, user_id)
        if not winkel:
            return None
        stand = []
        for product_id in producten:
            stand.append(await _lees_product(*winkel, product_id))
            if not niet_meer_te_koop(stand[-1]):
                return None
    except Exception as e:  # noqa: BLE001
        logger.warning("shopify-weg: %s niet te lezen vóór herplaatsen: %s", user_id[:8], e)
        return None
    if all(weg_uit_winkel(x) for x in stand):
        await woocommerce_weg.haal_weg(db, user_id, item_id, bron="shopify", reden=REDEN)
        return WEG_UIT_WINKEL
    return NIET_TE_KOOP
