"""
Welk scherm heeft een klant open in het dashboard? (Daniel, 17-12-2026: live kunnen zien
waar nieuwe en bestaande klanten mee bezig zijn.)

Alleen de schermnaam en het tijdstip, per klant per dag geteld, 45 dagen bewaard. Geen
klikken, geen invoer. Staat in leadgen_opslag onder "schermgebruik"; in het geheugen
gebufferd zodat niet elke schermwissel een schrijfactie is.
"""
from __future__ import annotations

import logging
import threading
import time
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel, Field

from backend.api.deps import get_current_user_full
from backend.database import execute_with_retry, get_admin_db
from backend.services.billing import is_owner_email

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/gebruik", tags=["gebruik"])

SLEUTEL = "schermgebruik"
SCHRIJF_NA = 30
BEWAAR_DAGEN = 45
_slot = threading.Lock()
_buffer: list[tuple[str, str, str]] = []  # (user_id, scherm, iso-tijd)
_geschreven = 0.0


class Scherm(BaseModel):
    scherm: str = Field(pattern=r"^[a-z_-]{1,30}$")


def samenvoegen(opslag: dict, gezien: list[tuple[str, str, str]], vandaag: str) -> dict:
    """dag → user_id → {"n": {scherm: aantal}, "nu": scherm, "t": iso}. Oude dagen vallen af."""
    for klant, scherm, t in gezien:
        rij = opslag.setdefault(t[:10], {}).setdefault(klant, {"n": {}})
        rij["n"][scherm] = rij["n"].get(scherm, 0) + 1
        if t >= rij.get("t", ""):
            rij["nu"], rij["t"] = scherm, t
    grens = (datetime.fromisoformat(vandaag) - timedelta(days=BEWAAR_DAGEN)).date().isoformat()
    return {dag: v for dag, v in opslag.items() if dag >= grens}


def lezen() -> dict:
    """Opslag plus wat nog in de buffer zit."""
    rijen = execute_with_retry(get_admin_db().table("leadgen_opslag")
                               .select("inhoud").eq("naam", SLEUTEL)).data or []
    opslag = (rijen[0]["inhoud"] if rijen else None) or {}
    with _slot:
        gezien = list(_buffer)
    return samenvoegen(opslag, gezien, datetime.now(timezone.utc).date().isoformat())


def _wegschrijven() -> None:
    global _geschreven
    with _slot:
        if not _buffer or time.time() - _geschreven < SCHRIJF_NA:
            return
        gezien, _geschreven = list(_buffer), time.time()
        _buffer.clear()
    try:
        db = get_admin_db()
        rijen = execute_with_retry(db.table("leadgen_opslag")
                                   .select("inhoud").eq("naam", SLEUTEL)).data or []
        opslag = (rijen[0]["inhoud"] if rijen else None) or {}
        nieuw = samenvoegen(opslag, gezien, datetime.now(timezone.utc).date().isoformat())
        db.table("leadgen_opslag").upsert({"naam": SLEUTEL, "inhoud": nieuw}, on_conflict="naam").execute()
    except Exception as e:  # noqa: BLE001 — meten is nooit een fout voor de klant
        logger.warning("schermgebruik niet opgeslagen: %s", e)
        with _slot:
            _buffer[:0] = gezien[-500:]


@router.post("/scherm", status_code=204)
def scherm(body: Scherm, user=Depends(get_current_user_full)) -> Response:
    if not is_owner_email(user.email):
        with _slot:
            _buffer.append((user.id, body.scherm, datetime.now(timezone.utc).isoformat(timespec="seconds")))
        _wegschrijven()
    return Response(status_code=204)
