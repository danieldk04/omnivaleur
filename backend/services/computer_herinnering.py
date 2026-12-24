"""De link naar je computer, op het moment dat je daar zit (24-12-2026).

WAAROM. Op een computer krijgt 78% van de aanmelders de extensie, op een telefoon 6 van de 20:
daar kan de extensie niet op. De link meteen mailen helpt weinig, want dan zit iemand nog op de
bank met zijn telefoon. Daarom kiest de klant zelf: vanavond of morgenochtend.

Alleen wie erom vraagt krijgt hem, één keer, en niet meer als de extensie er intussen op staat.
Opslag: leadgen_opslag/computer_herinnering = {user_id: {"op": tijd, "verstuurd": tijd of None}}.
Wie hier staat, krijgt de algemene mail na een uur stilstand niet ook nog.
"""
from __future__ import annotations

import logging
from datetime import datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

logger = logging.getLogger(__name__)

OPSLAG = "computer_herinnering"
NL = ZoneInfo("Europe/Amsterdam")
VANAVOND, MORGEN = time(19, 30), time(10, 0)
TE_LAAT = timedelta(hours=12)   # lukte het zo lang niet, dan is "vanavond" allang voorbij


def moment(keuze: str, nu: datetime) -> datetime:
    """Vanavond 19:30 of morgen 10:00, Nederlandse tijd. Is vanavond al voorbij, dan morgen."""
    hier = nu.astimezone(NL)
    if keuze == "vanavond":
        vanavond = datetime.combine(hier.date(), VANAVOND, NL)
        if vanavond > hier:
            return vanavond.astimezone(timezone.utc)
    return datetime.combine(hier.date() + timedelta(days=1), MORGEN, NL).astimezone(timezone.utc)


def lees(db) -> dict:
    rij = db.table("leadgen_opslag").select("inhoud").eq("naam", OPSLAG).execute().data
    return (rij[0].get("inhoud") if rij else None) or {}


def _schrijf(db, inhoud: dict) -> None:
    db.table("leadgen_opslag").upsert({"naam": OPSLAG, "inhoud": inhoud}, on_conflict="naam").execute()


def zet(db, uid: str, keuze: str, nu: datetime | None = None) -> datetime:
    op = moment(keuze, nu or datetime.now(timezone.utc))
    alles = lees(db)
    alles[uid] = {"op": op.isoformat(), "verstuurd": None}
    _schrijf(db, alles)
    return op


async def verstuur(now: datetime | None = None) -> int:
    """Draait elke tien minuten. Legt vast vóór het versturen, zodat niemand hem twee keer krijgt."""
    from backend.api.account import link_mail
    from backend.database import get_admin_db
    from backend.services.billing import CONTACT_EMAIL
    from backend.services.email import send_email

    now, db = now or datetime.now(timezone.utc), get_admin_db()
    try:
        alles = lees(db)
    except Exception as e:  # noqa: BLE001
        logger.error("Computerherinnering: opslag niet te lezen (%s); niemand gemaild.", e)
        return 0
    n = 0
    for uid in [u for u, r in alles.items() if not r.get("verstuurd") and datetime.fromisoformat(r["op"]) <= now]:
        try:
            klaar = (now - datetime.fromisoformat(alles[uid]["op"]) > TE_LAAT
                     or db.table("extension_heartbeat").select("user_id").eq("user_id", uid).limit(1).execute().data)
            adres = None if klaar else db.auth.admin.get_user_by_id(uid).user.email
            verse = lees(db)      # intussen kan een ander iets gekozen hebben
            verse[uid] = {**alles[uid], "verstuurd": "niet nodig" if klaar else now.isoformat()}
            _schrijf(db, verse)
            if klaar:
                continue
            onderwerp, tekst = link_mail()
            if send_email(subject=onderwerp, body=tekst, to=adres, reply_to=CONTACT_EMAIL):
                n += 1
            else:
                verse[uid]["verstuurd"] = None
                _schrijf(db, verse)
        except Exception as e:  # noqa: BLE001
            logger.error("Computerherinnering aan %s mislukt: %s", uid, e)
    return n
