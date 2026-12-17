"""Gewijzigde productfoto's uit de webshop (WooCommerce, Shopify) overnemen.

WAAROM (17-12-2026, De Juiste Toon; eerder 28-10 en 20-11). Een import kopieert
de foto's één keer. Wijzigde hij ze daarna in zijn webshop, dan bleven wij met
de oude plaatsen en herplaatsen.

DE REGEL. De importkandidaat onthoudt welke foto's de winkel had. Toont de
winkel een andere lijst (andere bestanden of een andere volgorde), dan krijgt
het artikel die nieuwe lijst. Heeft de verkoper alleen in Omnivaleur iets aan
zijn foto's gedaan, dan is de winkel niet veranderd en blijft alles staan. De
eerstvolgende (her)plaatsing gebruikt de nieuwe foto's; er wordt hiervoor niets
van een kanaal weggehaald.

Alleen bij verkopers voor wie de winkel de bron is.
"""
from __future__ import annotations

import logging
from urllib.parse import urlsplit

from backend.database import fetch_all_in, naast_de_lus

logger = logging.getLogger(__name__)

# Verandert er in één keer meer dan dit, dan is de winkel verhuisd of zijn alle
# bestanden hernoemd: dan alleen onthouden, niets aan de artikelen doen.
REM_AANTAL = 60
REM_AANDEEL = 0.15


def _sleutel(urls) -> list[str]:
    """Alleen het bestandspad: een ander domein of ?v=... is geen andere foto."""
    return [urlsplit(u).path.lower() for u in (urls or []) if isinstance(u, str) and u]


def _is_bron(db, user_id: str, platform: str) -> bool:
    return bool(db.table("import_candidates").select("id").eq("user_id", user_id)
                .eq("platform", platform).eq("status", "imported").limit(1).execute().data)


async def neem_fotos_over(db, user_id: str, platform: str,
                          fotos_per_product: dict[str, list[str]]) -> dict:
    """`fotos_per_product` is {productnummer: fotoadressen zoals de winkel ze nu toont}."""
    nieuw = {str(p): [u for u in f if u] for p, f in fotos_per_product.items()}
    nieuw = {p: f for p, f in nieuw.items() if f}       # nooit foto's leegmaken
    uit = {"vergeleken": 0, "gewijzigd": 0, "bijgewerkt": 0}
    if not nieuw or not await naast_de_lus(lambda: _is_bron(db, user_id, platform)):
        return uit
    kandidaten = await naast_de_lus(lambda: fetch_all_in(
        lambda: db.table("import_candidates").select("id,platform_listing_id,photo_urls")
        .eq("user_id", user_id).eq("platform", platform), "platform_listing_id", sorted(nieuw)))
    vergelijkbaar = [k for k in kandidaten if k.get("photo_urls")
                     and str(k.get("platform_listing_id")) in nieuw]
    anders = [k for k in vergelijkbaar
              if _sleutel(k["photo_urls"]) != _sleutel(nieuw[str(k["platform_listing_id"])])]
    uit.update(vergeleken=len(vergelijkbaar), gewijzigd=len(anders))
    if not anders:
        return uit

    async def onthoud(k) -> None:
        await naast_de_lus(lambda: db.table("import_candidates")
                           .update({"photo_urls": nieuw[str(k["platform_listing_id"])],
                                    "photo_url": nieuw[str(k["platform_listing_id"])][0]})
                           .eq("id", k["id"]).eq("user_id", user_id).execute())

    if len(anders) > max(REM_AANTAL, int(len(vergelijkbaar) * REM_AANDEEL)):
        logger.error("webshopfoto's: %s %s: %d van %d producten ineens anders, niets aan de artikelen gedaan",
                     user_id[:8], platform, len(anders), len(vergelijkbaar))
        for k in anders:
            await onthoud(k)
        return uit

    from backend.services.photo_mirror import is_mirrored, mirror_photos
    wacht_op_github = False
    for k in anders:
        pid = str(k["platform_listing_id"])
        try:
            rijen = (await naast_de_lus(lambda: db.table("listings").select("item_id")
                     .eq("platform", platform).eq("platform_listing_id", pid).execute())).data or []
            eigen = []
            for item_id in {r["item_id"] for r in rijen if r.get("item_id")}:
                item = (await naast_de_lus(lambda: db.table("items").select("id,photo_urls")
                        .eq("id", item_id).eq("user_id", user_id).limit(1).execute())).data
                eigen += item or []
            if len(eigen) == 1:
                item = eigen[0]
                andere = (await naast_de_lus(lambda: db.table("listings").select("platform_listing_id")
                          .eq("item_id", item["id"]).eq("platform", platform).execute())).data or []
                # Twee winkelproducten op één artikel: welke foto's gelden is niet te zeggen.
                if not {str(r["platform_listing_id"]) for r in andere if r.get("platform_listing_id")} - {pid}:
                    fotos = await mirror_photos(nieuw[pid], user_id)
                    logger.info("webshopfoto's: %s item %s bijgewerkt, oud=%s",
                                user_id[:8], item["id"], item.get("photo_urls"))
                    await naast_de_lus(lambda: db.table("items").update({"photo_urls": fotos})
                                       .eq("id", item["id"]).eq("user_id", user_id).execute())
                    uit["bijgewerkt"] += 1
                    wacht_op_github |= any(u.startswith(("http://", "https://")) and not is_mirrored(u)
                                           for u in fotos)
            await onthoud(k)
        except Exception:  # noqa: BLE001 — één product mag de rest niet tegenhouden
            logger.exception("webshopfoto's: product %s van %s niet overgenomen", pid, user_id[:8])
    if wacht_op_github and platform == "woocommerce":
        # Onze server komt er niet bij (captcha); de GitHub-taak haalt ze op.
        from backend.services.bronfotos_start import start_bronfotos
        await start_bronfotos()
    return uit


async def uit_scanregels(db, user_id: str, platform: str, regels: list[dict]) -> dict:
    """Vanuit een scan of import. Gooit nooit: de scan gaat voor."""
    try:
        return await neem_fotos_over(db, user_id, platform, {
            r["platform_listing_id"]: r.get("photo_urls") or []
            for r in regels if r.get("platform_listing_id")})
    except Exception:  # noqa: BLE001
        logger.exception("webshopfoto's: %s %s niet nagekeken", user_id[:8], platform)
        return {}
