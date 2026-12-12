"""De ENE verbinding met de losse Revaleur-webshop (revaleur/docs/koppeling.md).

Revaleur is een eigen webshop met eigen database, Stripe en mail. Voor Omnivaleur is het een verkoopkanaal zoals
Shopify: verkoopt Revaleur een artikel, dan meldt het dat hier (alleen het artikelnummer), en gaat het artikel van
alle andere kanalen af. Ondertekend met HMAC-SHA256 over de ruwe body, header X-Revaleur-Signature.
"""
import hashlib
import hmac
import json
import logging

from fastapi import APIRouter, HTTPException, Request

from backend.config import settings
from backend.database import get_db, naast_de_lus
from backend.services.crosslist import BEWIJS_BESTELLING, handle_item_sold

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/koppeling/revaleur", tags=["revaleur-koppeling"])


def _klopt(body: bytes, handtekening: str) -> bool:
    geheim = settings.revaleur_koppeling_geheim
    if not geheim:
        return False
    return hmac.compare_digest(hmac.new(geheim.encode(), body, hashlib.sha256).hexdigest(), handtekening or "")


@router.post("/verkocht")
async def verkocht(request: Request):
    body = await request.body()
    if not _klopt(body, request.headers.get("X-Revaleur-Signature", "")):
        raise HTTPException(401, "Ongeldige handtekening")
    data = json.loads(body or b"{}")
    sku = str(data.get("sku") or "").strip()
    if not sku:
        raise HTTPException(400, "sku ontbreekt")
    db = get_db()
    rij = await naast_de_lus(lambda: db.table("items").select("id").eq("user_id", settings.revaleur_user_id)
                             .eq("sku", sku).limit(1).execute())
    if not rij.data:
        # Onbekend artikelnummer: geen fout naar Revaleur (die zou eindeloos opnieuw proberen), wel in het logboek.
        logger.error("[revaleur-koppeling] verkoop van onbekende sku %r gemeld (bestelling %s)", sku, data.get("bestelling"))
        return {"gevonden": False}
    await handle_item_sold(rij.data[0]["id"], "revaleur", sold_price=data.get("prijs"), bewijs=BEWIJS_BESTELLING)
    return {"gevonden": True}


async def meld_aan_revaleur(db, item_id: str, sold_on_platform: str, via_bestelling: bool = False) -> bool:
    """Omnivaleur naar Revaleur: dit artikel is verkocht, zet het op revaleur.com op verkocht. Alleen voor Revaleurs eigen
    artikelen, en alleen als de koppeling is ingesteld. True als Revaleur het heeft ontvangen.

    via_bestelling: de verkoop komt van een betaalde bestelling in de webshop zelf, die weet het dus al. Zegt de
    verkoper zelf "verkocht op Revaleur" (bijvoorbeeld aan de deur, 12-12-2026), dan weet de winkel van niets en
    moet het bericht wel degelijk weg: anders blijft het daar te koop staan."""
    import httpx
    if (sold_on_platform == "revaleur" and via_bestelling) or not (settings.revaleur_api_url and settings.revaleur_koppeling_geheim):
        return False
    rij = await naast_de_lus(lambda: db.table("items").select("user_id,sku").eq("id", item_id).limit(1).execute())
    if not rij.data or rij.data[0].get("user_id") != settings.revaleur_user_id or not rij.data[0].get("sku"):
        return False
    body = json.dumps({"sku": str(rij.data[0]["sku"])}).encode()
    handtekening = hmac.new(settings.revaleur_koppeling_geheim.encode(), body, hashlib.sha256).hexdigest()
    try:
        async with httpx.AsyncClient(timeout=15) as c:
            r = await c.post(settings.revaleur_api_url.rstrip("/") + "/api/revaleur/koppeling/afmelden", content=body,
                             headers={"X-Revaleur-Signature": handtekening, "Content-Type": "application/json"})
        if r.status_code >= 300:
            logger.error("[revaleur-koppeling] Revaleur weigerde de afmelding van sku %s: %s", rij.data[0]["sku"], r.status_code)
            return False
        return True
    except Exception as e:  # noqa: BLE001
        logger.error("[revaleur-koppeling] Revaleur niet bereikt voor sku %s: %s", rij.data[0]["sku"], e)
        return False


async def naar_revaleur(pad: str, data: dict) -> dict:
    """Ondertekend bericht van Omnivaleur naar de Revaleur-winkel (Revaleur als kanaal: plaatsen, verbergen, prijs,
    status). Gooit met een leesbare melding als het niet lukt, zodat het dashboard de fout bij het kanaal toont."""
    import httpx
    if not (settings.revaleur_api_url and settings.revaleur_koppeling_geheim):
        raise RuntimeError("The connection to revaleur.com is not set up on the server.")
    body = json.dumps(data).encode()
    handtekening = hmac.new(settings.revaleur_koppeling_geheim.encode(), body, hashlib.sha256).hexdigest()
    try:
        async with httpx.AsyncClient(timeout=30) as c:
            r = await c.post(settings.revaleur_api_url.rstrip("/") + "/api/revaleur/koppeling/" + pad, content=body,
                             headers={"X-Revaleur-Signature": handtekening, "Content-Type": "application/json"})
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(f"revaleur.com could not be reached ({type(e).__name__}). Nothing changed there; try again.")
    if r.status_code >= 300:
        try:
            reden = r.json().get("detail") or r.text[:200]
        except ValueError:
            reden = r.text[:200]
        logger.error("[revaleur-koppeling] %s weigerde (%s): %s", pad, r.status_code, reden)
        raise RuntimeError(f"revaleur.com refused this ({r.status_code}): {reden}")
    return r.json()
