"""Revaleur (revaleur.com) als kanaal: Daniels eigen webshop, zonder Shopify.

Alleen voor het Revaleur-account (settings.revaleur_user_id); voor iedereen anders bestaat dit kanaal niet. Er is geen
inlog: Omnivaleur en Revaleur praten met één gedeeld geheim (zie revaleur/docs/koppeling.md). Het advertentienummer
is het product-id in de Revaleur-database; de link is de productpagina.

Plaatsen werkt een bestaand artikel met hetzelfde artikelnummer bij (ook de artikelen die uit Shopify zijn
overgezet), zodat er nooit twee van hetzelfde stuk in de winkel staan. Afmelden verbergt het artikel; een verkoop
elders zet het op verkocht (meld_aan_revaleur in backend/api/revaleur_koppeling.py).
"""
import logging

from backend.config import settings
from backend.platforms.base import PlatformBase

logger = logging.getLogger(__name__)


async def shopify_inhoud(item: dict) -> dict | None:
    """Titel, tekst, merk, type en prijs zoals het artikel nu op Shopify staat, of None (niet op Shopify, of Shopify
    niet te lezen: dan geldt de Omnivaleur-inhoud)."""
    import httpx
    from backend.database import get_db, naast_de_lus
    from backend.platforms.shopify import ShopifyClient, _shop_creds
    try:
        db = get_db()
        rij = ((await naast_de_lus(lambda: db.table("listings").select("platform_listing_id")
                .eq("item_id", item["id"]).eq("platform", "shopify").eq("status", "active")
                .limit(1).execute())).data or [None])[0]
        if not rij or not rij.get("platform_listing_id"):
            return None
        creds = ((await naast_de_lus(lambda: db.table("platform_credentials").select("*")
                  .eq("user_id", item["user_id"]).eq("platform", "shopify").limit(1).execute())).data or [None])[0]
        shop, token = await _shop_creds(creds)
        if not (shop and token):
            return None
        c = ShopifyClient(shop, token)
        async with httpx.AsyncClient(timeout=20) as h:
            r = await h.get(f"{c.base}/products/{rij['platform_listing_id']}.json", headers=c.headers,
                            params={"fields": "title,body_html,vendor,product_type,tags,variants"})
        if r.status_code != 200:
            return None
        p = r.json().get("product") or {}
        v = (p.get("variants") or [{}])[0]
        if not p.get("title") or not v.get("price"):
            return None
        tags = p.get("tags") or ""
        return {"shopify_id": str(rij["platform_listing_id"]), "titel": p["title"], "beschrijving_html": p.get("body_html") or "", "merk": (p.get("vendor") or "").strip(),
                "type": p.get("product_type") or "", "prijs": float(v["price"]),
                "retail": float(v["compare_at_price"]) if v.get("compare_at_price") else None,
                "tags": [t.strip() for t in tags.split(",") if t.strip()] if isinstance(tags, str) else tags}
    except Exception as e:  # noqa: BLE001
        logger.warning("[revaleur] Shopify-inhoud van %s niet te lezen: %s", item.get("sku"), e)
        return None


async def elders_verkocht(item: dict) -> str | None:
    """Het kanaal waar dit artikel al verkocht is, of None.

    GEMETEN 04-12-2026: bij het koppelen van de 303 Shopify-artikelen kwamen er vier in de winkel die al maanden verkocht
    waren (twee op Vinted, een op Marktplaats); Omnivaleur had hun Shopify-rij nog op actief. Een verkocht stuk hoort
    nooit op revaleur.com: een tweede koper betaalt dan voor iets wat er niet meer is. Opnieuw verkopen gaat via een kopie.
    Lukt het lezen niet, dan geldt "niet verkocht": dan werkt het kanaal zoals vroeger."""
    from backend.database import get_db, naast_de_lus
    try:
        db = get_db()
        rijen = (await naast_de_lus(lambda: db.table("listings").select("platform").eq("item_id", item["id"])
                                    .eq("status", "sold").execute())).data or []
    except Exception as e:  # noqa: BLE001
        logger.warning("[revaleur] verkoopstatus van %s niet te lezen: %s", item.get("sku"), e)
        return None
    kanalen = sorted({r["platform"] for r in rijen if r.get("platform") and r["platform"] != "revaleur"})
    return ", ".join(kanalen) or None


async def eigen_fotos(item: dict) -> list[str]:
    """Alleen foto's uit onze eigen opslag, eerst gekopieerd waar dat nog kan.

    GEMETEN 04-12-2026: vier artikelen stonden in de winkel met alleen Marktplaats-adressen. Toen die advertenties weg
    waren gaf elke foto een 404 en toonde de site lege vakken. Een vreemd adres verdwijnt altijd een keer; een foto die
    niet te kopiëren is, gaat dus niet mee. Blijft er niets over, dan weigert het plaatsen met de gewone melding."""
    from backend.platforms.shopify_importer import _public_photo_urls
    from backend.services.photo_mirror import is_mirrored, mirror_photos
    fotos = [u for u in _public_photo_urls(item) if u.startswith("https://")]
    if any(not is_mirrored(u) for u in fotos):
        try:
            fotos = await mirror_photos(fotos, str(item.get("user_id") or ""))
        except Exception as e:  # noqa: BLE001
            logger.warning("[revaleur] foto's van %s niet te kopiëren: %s", item.get("sku"), e)
    eigen = [u for u in fotos if isinstance(u, str) and u.startswith("https://") and is_mirrored(u)]
    if len(eigen) < len(fotos):
        logger.warning("[revaleur] sku %s: %d van %d foto's niet in eigen opslag, niet meegestuurd",
                       item.get("sku"), len(fotos) - len(eigen), len(fotos))
    return eigen


class RevaleurPlatform(PlatformBase):
    """Server-side kanaal via de ondertekende koppeling."""

    async def create_listing(self, item: dict, credentials: dict) -> dict:
        from backend.api.revaleur_koppeling import naar_revaleur
        from backend.platforms.shopify_importer import _product_type_from_item

        if str(item.get("user_id") or "") != settings.revaleur_user_id:
            raise RuntimeError("Revaleur is not available for this account.")
        sku = str(item.get("sku") or "").strip()
        if not sku:
            raise RuntimeError("This item has no SKU (item number). Give it one first: revaleur.com links every "
                               "sale back to Omnivaleur by that number.")
        verkocht_op = await elders_verkocht(item)
        if verkocht_op:
            raise RuntimeError(f"This item already sold on {verkocht_op}, so it is not put on revaleur.com. "
                               "Selling it again? Make a copy of the item first.")
        fotos = await eigen_fotos(item)
        if not fotos:
            raise RuntimeError("This item has no photos online yet. Add a photo and publish again.")
        bericht = {
            "sku": sku,
            "titel": item.get("title") or "",
            "beschrijving": item.get("description") or "",
            "prijs": item.get("price"),
            "retail": item.get("compare_at_price"),
            "merk": (item.get("brand") or "").strip(),
            "type": _product_type_from_item(item),
            "fotos": fotos,
        }
        # Staat het stuk nog op Shopify, dan geldt de Shopify-inhoud (Daniel, 03-12-2026: "liefst uit Shopify").
        # Staat het al in de winkel (de overzetting uit Shopify), dan alleen koppelen en niets overschrijven.
        # De foto's blijven die van Omnivaleur: die van Shopify verdwijnen met het abonnement.
        shop = await shopify_inhoud(item)
        if shop:
            bericht.update(shop, koppel_alleen=True)
        uit = await naar_revaleur("plaatsen", bericht)
        if uit.get("status") == "verkocht":
            logger.warning("[revaleur] sku %s gekoppeld aan %s, maar dat staat in de winkel op verkocht", sku, uit["id"])
        return {"platform_listing_id": uit["id"], "platform_listing_url": uit.get("url")}

    async def delete_listing(self, platform_listing_id: str, credentials: dict) -> bool:
        from backend.api.revaleur_koppeling import naar_revaleur
        if not platform_listing_id:
            return True  # nooit geplaatst: er staat niets in de winkel
        await naar_revaleur("verbergen", {"id": platform_listing_id})
        return True

    async def update_listing_price(self, platform_listing_id: str, price: float, credentials: dict) -> bool:
        from backend.api.revaleur_koppeling import naar_revaleur
        await naar_revaleur("prijs", {"id": platform_listing_id, "prijs": float(price)})
        return True

    async def get_listing_status(self, platform_listing_id: str, credentials: dict) -> str:
        """Verkocht is hier nooit een conclusie: een verkoop op revaleur.com komt met bewijs binnen via
        /api/koppeling/revaleur/verkocht. Hier alleen of het artikel er nog staat."""
        from backend.api.revaleur_koppeling import naar_revaleur
        try:
            status = (await naar_revaleur("status", {"id": platform_listing_id})).get("status")
        except Exception as e:  # noqa: BLE001
            logger.warning("[revaleur] status van %s niet op te vragen: %s", platform_listing_id, e)
            return "error"
        return {"beschikbaar": "active", "verborgen": "not_found", "onbekend": "not_found"}.get(status, "active")

    async def refresh_credentials(self, credentials: dict) -> dict:
        return credentials
