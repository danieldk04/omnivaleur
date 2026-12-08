"""Niet herplaatsen wat in de Shopify-winkel niet meer te koop is (08-12-2026).

Zelfde gat als bij WooCommerce (services/woocommerce_weg.py): alleen BESTELLINGEN
werden gezien. GEMETEN 08-12: bij 31d28378 stonden 14 gearchiveerde producten nog
op Marktplaats of Vinted en kregen er 10 een nieuwe plaatsing; bij 5aae4954 stonden
587 uitverkochte producten nog online (8 van 8 steekproeven ook in de winkel zelf
niet te koop).

Hier wordt alleen het herplaatsen tegengehouden. Advertenties VERWIJDEREN doet deze
module niet: dat raakt klantaccounts en is niet terug te draaien.
"""
from __future__ import annotations

import logging

import httpx

from backend.database import naast_de_lus

logger = logging.getLogger(__name__)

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


async def _lees_product(shop: str, token: str, product_id: str) -> dict | None:
    url = f"https://{shop}/admin/api/2024-10/products/{product_id}.json?fields=id,status,variants"
    async with httpx.AsyncClient(timeout=httpx.Timeout(15.0, connect=10.0)) as c:
        r = await c.get(url, headers={"X-Shopify-Access-Token": token})
    if r.status_code == 404:
        return None
    r.raise_for_status()
    return r.json()["product"]


async def reden_om_niet_te_herplaatsen(db, item_id: str, user_id: str) -> str | None:
    """Vlak voor een herplaatsing. None = mag. Anders de zin voor de verkoper.

    Niet te lezen (sleutel verlopen, Shopify hikt) = mag: anders staat bij een
    kapotte koppeling al het herplaatsen stil.
    """
    from backend.platforms.shopify import _shop_creds
    from backend.services.shopify_auto_import import is_bron

    rijen = ((await naast_de_lus(lambda: db.table("listings").select("platform_listing_id")
              .eq("item_id", item_id).eq("platform", "shopify").execute(), herkans=True)).data or [])
    producten = [str(r["platform_listing_id"]) for r in rijen if r.get("platform_listing_id")]
    if not producten:
        return None
    cred = ((await naast_de_lus(lambda: db.table("platform_credentials").select("*")
             .eq("user_id", user_id).eq("platform", "shopify").limit(1).execute(), herkans=True)).data or [])
    if not cred or not await naast_de_lus(lambda: is_bron(db, user_id)):
        return None
    try:
        shop, token = await _shop_creds({**cred[0], "user_id": user_id})
        if not shop or not token or token == "session":
            return None
        for product_id in producten:
            if not niet_meer_te_koop(await _lees_product(shop, token, product_id)):
                return None
    except Exception as e:  # noqa: BLE001
        logger.warning("shopify-weg: %s niet te lezen vóór herplaatsen: %s", user_id[:8], e)
        return None
    return NIET_TE_KOOP
