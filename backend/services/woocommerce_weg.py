"""Weggegooid of uitverkocht in de WooCommerce-winkel = van alle kanalen af.

WAAROM (08-12-2026, De Juiste Toon: "Deze adv is al lang van mijn website, toch
blijven regelmatig oude artikelen terug komen op mp"). Wij merkten alleen
BESTELLINGEN in de winkel op. Verkocht hij iets op een markt en gooide hij het
product weg, dan bleef de advertentie staan en zette het automatisch herplaatsen
hem elke maand opnieuw als te koop. Gemeten: 27 weggegooide producten en 1
uitverkocht product stonden nog op Marktplaats, 2dehands, Vinted en eBay.

DE REGEL, alleen bij verkopers voor wie de winkel de bron is (is_bron):
  - product in de prullenbak, definitief gewist of uitverkocht, en dat per
    product nagevraagd of door de winkel zelf getekend gemeld → de advertenties
    op alle andere kanalen weg, klaargezette herplaatsingen terug;
  - herplaatsen mag alleen als we kort geleden gezien hebben dat de winkel het
    nog verkoopt. Weten we dat niet, dan blijft de oude advertentie gewoon staan.
Concept- en privéproducten tellen niet als weg: dat is vaak even aanpassen.

DRIE WEGEN waarlangs we het horen: de winkel meldt het zelf (webhook), een ronde
over de hele winkel (elk uur, bij een afgeschermde winkel zolang het dashboard
open is), en de controle vlak voor een herplaatsing.
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

from backend.database import fetch_all, fetch_all_in, get_db, naast_de_lus
from backend.platforms.woocommerce import PLATFORM, WooFout, client_uit

logger = logging.getLogger(__name__)

STEMPEL = "winkel_nagekeken"                 # extra_data: laatste geslaagde ronde
VERS_UUR = 72                                # zo oud mag die zijn om te herplaatsen
RONDE_ELKE = timedelta(minutes=55)
LEVEND = ("active", "relisting", "pending", "hidden", "sold_unconfirmed")
# Verdwijnt er in één keer meer dan dit, dan is de winkel verhuisd of kapot en
# geen uitverkoop. Dan gebeurt er niets en staat het in het logboek.
REM_AANTAL = 60
REM_AANDEEL = 0.15

REDEN = "Removed: this product is no longer for sale in your WooCommerce shop."
NIET_NAGEKEKEN = ("Not relisted yet: we haven't been able to check your webshop lately. "
                  "Open Omnivaleur in your browser and this happens by itself.")
WEG_UIT_WINKEL = ("Not relisted: this product is no longer for sale in your webshop, "
                  "so we are removing it from your other channels.")


def niet_meer_te_koop(product: dict | None) -> bool:
    """None is een 404 op dit ene product: definitief gewist."""
    if product is None:
        return True
    return product.get("status") == "trash" or product.get("stock_status") == "outofstock"


def _rijen_van_verkoper(db, user_id: str) -> dict[str, list[dict]]:
    ids = [r["id"] for r in fetch_all(lambda: db.table("items").select("id").eq("user_id", user_id))]
    per_item: dict[str, list[dict]] = {}
    if ids:
        for r in fetch_all_in(lambda: db.table("listings")
                              .select("id,item_id,platform,platform_listing_id,status"),
                              "item_id", ids):
            per_item.setdefault(r["item_id"], []).append(r)
    return per_item


def kandidaten(per_item: dict[str, list[dict]]) -> dict[str, list[str]]:
    """Artikelen met een winkelproduct die elders nog (kunnen) staan: item → productnummers."""
    uit = {}
    for item_id, rijen in per_item.items():
        woo = [str(r["platform_listing_id"]) for r in rijen
               if r["platform"] == PLATFORM and r.get("platform_listing_id")]
        if woo and any(r["platform"] != PLATFORM and r.get("status") in LEVEND for r in rijen):
            uit[item_id] = woo
    return uit


async def haal_weg(db, user_id: str, item_id: str, bron: str = PLATFORM,
                   reden: str = REDEN) -> int:
    """Dit artikel is uit de winkel: elders afmelden. Geeft het aantal kanalen."""
    from backend.services.crosslist import delist_all_platforms
    from backend.services.gereserveerd import _neem_herplaatsingen_terug

    rijen = ((await naast_de_lus(lambda: db.table("listings").select("id,platform,status,platform_listing_id")
              .eq("item_id", item_id).execute(), herkans=True)).data or [])
    kanalen = {r["platform"] for r in rijen
               if r["platform"] != bron and r.get("status") in LEVEND}
    if not kanalen:
        return 0
    # Net geprobeerd en mislukt: niet elk uur opnieuw een tabblad openen.
    sinds = (datetime.now(timezone.utc) - timedelta(hours=20)).isoformat()
    mislukt = {r["platform"] for r in ((await naast_de_lus(
        lambda: db.table("jobs").select("platform").eq("user_id", user_id).eq("item_id", item_id)
        .eq("action", "delete").eq("status", "error").gte("created_at", sinds)
        .execute(), herkans=True)).data or [])}
    kanalen -= mislukt
    if not kanalen:
        return 0
    for kanaal in sorted(kanalen):
        await naast_de_lus(lambda k=kanaal: _neem_herplaatsingen_terug(db, user_id, item_id, k, reden))
    # Een openstaande vraag "is dit verkocht?" is hiermee beantwoord: het product
    # is uit de winkel. delist_all_platforms slaat die stand anders over.
    await naast_de_lus(lambda: db.table("listings").update({"status": "active", "error_message": None})
                       .eq("item_id", item_id).eq("status", "sold_unconfirmed")
                       .in_("platform", sorted(kanalen)).execute())
    await delist_all_platforms(item_id, user_id, alleen_platforms=kanalen,
                               ook_naast_verkocht=True)
    logger.info("%s-weg: %s item %s uit de winkel, afgemeld op %s",
                bron, user_id[:8], item_id, ", ".join(sorted(kanalen)))
    return len(kanalen)


async def verwerk_producten(db, user_id: str, product_ids: list[str]) -> int:
    """De winkel meldde (getekend) dat deze producten niet meer te koop zijn."""
    from backend.services.woocommerce_auto_import import is_bron
    if not await naast_de_lus(lambda: is_bron(db, user_id)):
        return 0
    gemeld = {str(p) for p in product_ids}
    rijen = ((await naast_de_lus(lambda: db.table("listings").select("item_id")
              .eq("platform", PLATFORM).in_("platform_listing_id", sorted(gemeld))
              .execute(), herkans=True)).data or [])
    aantal = 0
    for item_id in {r["item_id"] for r in rijen}:
        eigen = ((await naast_de_lus(lambda: db.table("items").select("id").eq("id", item_id)
                  .eq("user_id", user_id).execute(), herkans=True)).data or [])
        if not eigen:
            continue
        woo = ((await naast_de_lus(lambda: db.table("listings").select("platform_listing_id")
                .eq("item_id", item_id).eq("platform", PLATFORM).execute(), herkans=True)).data or [])
        # Twee winkelproducten op één artikel: alleen als ze allebei weg zijn.
        if {str(r["platform_listing_id"]) for r in woo if r.get("platform_listing_id")} - gemeld:
            continue
        if await haal_weg(db, user_id, item_id):
            aantal += 1
    return aantal


async def _lees_rij(db, user_id: str) -> dict | None:
    rij = ((await naast_de_lus(lambda: db.table("platform_credentials").select("*")
            .eq("user_id", user_id).eq("platform", PLATFORM).limit(1).execute(), herkans=True)).data or [])
    return rij[0] if rij else None


def _tijd(waarde) -> datetime | None:
    try:
        t = datetime.fromisoformat(str(waarde).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


async def controleer_winkel(db, user_id: str, client=None, forceer: bool = False) -> dict:
    """Eén ronde over de hele winkel. Gooit WooFout als de winkel niet te lezen is."""
    from backend.services.woocommerce_auto_import import is_bron
    from backend.services.woocommerce_scan import bewaar_modus

    rij = await _lees_rij(db, user_id)
    if not rij:
        return {"overgeslagen": "niet gekoppeld"}
    nu = datetime.now(timezone.utc)
    vorige = _tijd((rij.get("extra_data") or {}).get(STEMPEL))
    if not forceer and vorige and nu - vorige < RONDE_ELKE:
        return {"overgeslagen": "net gedaan"}
    if not await naast_de_lus(lambda: is_bron(db, user_id)):
        return {"overgeslagen": "winkel is niet de bron"}
    client = client or client_uit(rij)
    if not client:
        return {"overgeslagen": "niet gekoppeld"}
    try:
        te_koop = {str(p["id"]) for p in await client.alle_paginas(
            "wc/v3/products", {"status": "publish", "orderby": "id", "order": "asc",
                               "_fields": "id,status,stock_status"})
            if p.get("stock_status") != "outofstock"}
        if not te_koop:
            return {"overgeslagen": "lege winkel, dat is een storing en geen uitverkoop"}
        per_item = await naast_de_lus(lambda: _rijen_van_verkoper(db, user_id))
        alle = kandidaten(per_item)
        verdacht = {i: p for i, p in alle.items() if not any(x in te_koop for x in p)}
        if len(verdacht) > max(REM_AANTAL, int(len(alle) * REM_AANDEEL)):
            logger.error("woocommerce-weg: %s mist ineens %d van %d producten, niets gedaan",
                         user_id[:8], len(verdacht), len(alle))
            return {"overgeslagen": "te veel tegelijk", "verdacht": len(verdacht)}
        weg = []
        for item_id, producten in verdacht.items():
            # Per product navragen: een lijst kan een bladzijde missen.
            stand = [await client.product(p) for p in producten]
            if all(niet_meer_te_koop(s) for s in stand):
                weg.append(item_id)
    finally:
        await bewaar_modus(db, user_id, client)

    afgemeld = 0
    for item_id in weg:
        try:
            if await haal_weg(db, user_id, item_id):
                afgemeld += 1
        except Exception:  # noqa: BLE001 — één artikel mag de rest niet tegenhouden
            logger.exception("woocommerce-weg: afmelden van %s mislukt", item_id)

    huidig = ((await _lees_rij(db, user_id)) or {}).get("extra_data") or {}
    await naast_de_lus(lambda: db.table("platform_credentials")
                       .update({"extra_data": {**huidig, STEMPEL: nu.isoformat()}})
                       .eq("user_id", user_id).eq("platform", PLATFORM).execute())
    if afgemeld:
        logger.info("woocommerce-weg: %s %d artikel(en) uit de winkel afgemeld", user_id[:8], afgemeld)
    return {"weg": len(weg), "afgemeld": afgemeld}


async def controleer_alle_winkels() -> dict:
    """Geplande ronde, alleen winkels die de server zelf kan lezen. Afgeschermde
    winkels lopen via de browser (woocommerce_browser._start_onderhoud)."""
    from backend.services.woocommerce_browser import via_browser
    db = get_db()
    rijen = ((await naast_de_lus(lambda: db.table("platform_credentials")
             .select("user_id,extra_data").eq("platform", PLATFORM).execute(), herkans=True)).data or [])
    totaal = {"winkels": 0, "afgemeld": 0}
    for rij in rijen:
        if via_browser(rij):
            continue
        try:
            uit = await controleer_winkel(db, rij["user_id"])
            totaal["winkels"] += 1
            totaal["afgemeld"] += uit.get("afgemeld", 0)
        except WooFout as e:
            logger.warning("woocommerce-weg: %s: %s", rij["user_id"][:8], e)
        except Exception:  # noqa: BLE001
            logger.exception("woocommerce-weg mislukt voor %s", rij["user_id"][:8])
    return totaal


async def reden_om_niet_te_herplaatsen(db, item_id: str, user_id: str) -> str | None:
    """Vlak voor een herplaatsing. None = mag. Anders de zin voor de verkoper."""
    from backend.services.woocommerce_auto_import import is_bron
    from backend.services.woocommerce_browser import via_browser

    woo = ((await naast_de_lus(lambda: db.table("listings").select("platform_listing_id")
            .eq("item_id", item_id).eq("platform", PLATFORM).execute(), herkans=True)).data or [])
    producten = [str(r["platform_listing_id"]) for r in woo if r.get("platform_listing_id")]
    if not producten:
        return None
    rij = await _lees_rij(db, user_id)
    if not rij or not await naast_de_lus(lambda: is_bron(db, user_id)):
        return None
    if via_browser(rij):
        # Niet rechtstreeks te lezen: wat weg is, is door de ronde of de webhook
        # al afgemeld, mits die ronde kort geleden liep.
        gezien = _tijd((rij.get("extra_data") or {}).get(STEMPEL))
        if gezien and datetime.now(timezone.utc) - gezien < timedelta(hours=VERS_UUR):
            return None
        return NIET_NAGEKEKEN
    client = client_uit(rij)
    if not client:
        return None
    try:
        stand = [await client.product(p) for p in producten]
    except WooFout as e:
        logger.warning("woocommerce-weg: %s niet te lezen vóór herplaatsen: %s", user_id[:8], e)
        return NIET_NAGEKEKEN
    if not all(niet_meer_te_koop(s) for s in stand):
        return None
    await haal_weg(db, user_id, item_id)
    return WEG_UIT_WINKEL
