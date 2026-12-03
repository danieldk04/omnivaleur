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


class RevaleurPlatform(PlatformBase):
    """Server-side kanaal via de ondertekende koppeling."""

    async def create_listing(self, item: dict, credentials: dict) -> dict:
        from backend.api.revaleur_koppeling import naar_revaleur
        from backend.platforms.shopify_importer import _product_type_from_item, _public_photo_urls

        if str(item.get("user_id") or "") != settings.revaleur_user_id:
            raise RuntimeError("Revaleur is not available for this account.")
        sku = str(item.get("sku") or "").strip()
        if not sku:
            raise RuntimeError("This item has no SKU (item number). Give it one first: revaleur.com links every "
                               "sale back to Omnivaleur by that number.")
        fotos = [u for u in _public_photo_urls(item) if u.startswith("https://")]
        if not fotos:
            raise RuntimeError("This item has no photos online yet. Add a photo and publish again.")
        uit = await naar_revaleur("plaatsen", {
            "sku": sku,
            "titel": item.get("title") or "",
            "beschrijving": item.get("description") or "",
            "prijs": item.get("price"),
            "retail": item.get("compare_at_price"),
            "merk": (item.get("brand") or "").strip(),
            "type": _product_type_from_item(item),
            "fotos": fotos,
        })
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
