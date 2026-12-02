"""Omnivaleur Light: het goedkope plan voor particulieren, tot 20 actieve artikelen.

Een 'actief artikel' is een artikel met minstens één advertentie die draait of
klaarstaat (active, hidden, pending, relisting). Verkocht, verlopen of weggehaald
telt niet meer mee, dus wie verkoopt maakt vanzelf weer ruimte.

De limiet geldt voor NIEUWE artikelen die live gaan. Wat al online staat blijft
gewoon onderhouden (verversen, verlengen, afmelden bij verkoop), ook als iemand
na een import boven de 20 zit. Alleen Pro-klanten en de eigenaar hebben geen
limiet. Een storing bij het nakijken laat altijd door: niemand buitensluiten
omdat onze eigen telling haperde.
"""
import logging

from backend.config import settings
from backend.database import fetch_all, fetch_all_in
from backend.services.plannen import plan_uit_prijs_id, grens

logger = logging.getLogger(__name__)

PLAN_PRO = "pro"
PLAN_LIGHT = "light"
LIGHT_MAX_ARTIKELEN = 20

# Dezelfde lijst als _LEVENDE_STATUS in services/crosslist.py.
LEVENDE_STATUS = ["active", "hidden", "pending", "relisting"]
# Wat echt online staat, zonder de advertenties die nog moeten verschijnen.
ONLINE_STATUS = ["active", "hidden", "relisting"]

LIGHT_LIMIET_MELDING = (
    "Omnivaleur Light includes up to 20 active items and you have reached that. "
    "Mark something as sold, or upgrade to Pro for unlimited items."
)


def melding_bij_limiet(limiet: int | None) -> str:
    """De tekst voor wie op de grens zit. Light houdt zijn eigen tekst."""
    if limiet is None or limiet == LIGHT_MAX_ARTIKELEN:
        return LIGHT_LIMIET_MELDING
    return (f"Your plan includes up to {limiet} active items and you have reached that. "
            "Mark something as sold, or upgrade your plan for more room.")


def plan_uit_stripe(stripe_sub) -> str:
    """Het plan (light, pro, plus of ultra) uit de prijs van het abonnement.

    Een onbekende of ontbrekende prijs is 'pro': liever geen limiet dan een klant die
    we ten onrechte beperken. Staan de Plus- en Ultra-prijzen niet in de instellingen,
    dan komen die plannen niet voor en is alles zoals voor 01-01-2027.
    """
    if not stripe_sub:
        return PLAN_PRO
    try:
        items = (stripe_sub.get("items") or {}).get("data") or []
    except AttributeError:
        return PLAN_PRO
    for it in items:
        prijs = it.get("price") or {}
        pid = prijs.get("id") if isinstance(prijs, dict) else getattr(prijs, "id", None)
        plan = plan_uit_prijs_id(pid)
        if plan != PLAN_PRO:
            return plan
    return PLAN_PRO


def plan_van_gebruiker(user_id: str) -> str:
    """Het plan uit de (een minuut onthouden) abonnementsrij. Bij twijfel 'pro'."""
    try:
        from backend.services.billing import _fetch_subscription
        sub = _fetch_subscription(user_id)
    except Exception:  # noqa: BLE001 — een storing mag niemand beperken
        logger.exception("Kon het plan van %s niet nagaan, geen limiet toegepast", user_id)
        return PLAN_PRO
    plan = (sub or {}).get("plan") or PLAN_PRO
    # 5 betalende vrienden = Ultra (vriendenactie). Alleen omhoog, nooit omlaag.
    try:
        from backend.services.vriendenvoordeel import heeft_ultra_via_vrienden
        if heeft_ultra_via_vrienden(user_id):
            return "ultra"
    except Exception:  # noqa: BLE001
        logger.exception("Vriendenvoordeel niet na te gaan voor %s", user_id)
    return plan


def is_light(user_id: str) -> bool:
    return plan_van_gebruiker(user_id) == PLAN_LIGHT


def grens_van(user_id: str) -> int | None:
    """Het aantal actieve artikelen waarboven een NIEUW artikel geweigerd wordt, of
    None voor geen grens. Met de schakelaar uit is dat alleen Light (20)."""
    return grens(plan_van_gebruiker(user_id))


def actieve_artikelen(db, user_id: str, statussen=None) -> set[str]:
    """De id's van de artikelen van deze gebruiker met een draaiende advertentie.

    Bewust twee lichte vragen en geen join. De eerste versie vroeg het in één
    keer met `items!inner(user_id)` en liep bij ELKE klant vast op de
    statement-timeout van de database (4 tot 20 seconden, ook bij een account
    zonder artikelen; gemeten 30-09-2026). Eerst de artikelen van de gebruiker
    (index op user_id), dan de advertenties per brok artikelen.
    """
    statussen = statussen or LEVENDE_STATUS
    ids = [r["id"] for r in fetch_all(
        lambda: db.table("items").select("id").eq("user_id", user_id), page_size=1000)]
    if not ids:
        return set()
    rijen = fetch_all_in(
        lambda: db.table("listings").select("id,item_id,platform").in_("status", statussen),
        "item_id", ids, page_size=1000)
    # Een bewust losgekoppeld kanaal (Platforms, Disconnect) telt niet mee (Esther,
    # 02-12-2026). Alleen de eigen keuze van de verkoper, niet Vinted plaatsklaar:
    # daar plakt de verkoper zelf en staat de advertentie echt online.
    uit = _losgekoppeld(user_id)
    return {r["item_id"] for r in rijen if r.get("item_id") and r.get("platform") not in uit}


def _losgekoppeld(user_id: str) -> set[str]:
    try:
        from backend.services import instellingen
        return set(instellingen.lees(user_id).get(instellingen.KANALEN_UIT) or [])
    except Exception:  # noqa: BLE001 — bij twijfel alles meetellen, zoals het was
        logger.warning("kanalen_uit niet gelezen voor %s", user_id)
        return set()


def ruimte_over(db, user_id: str) -> int | None:
    """Hoeveel nieuwe artikelen mogen er nog bij? None = geen limiet.

    Bij een fout ook None: dan laten we door.
    """
    limiet = grens_van(user_id)
    if limiet is None:
        return None
    try:
        return max(0, limiet - len(actieve_artikelen(db, user_id)))
    except Exception:  # noqa: BLE001
        logger.exception("Kon de artikelen van %s niet tellen, geen limiet toegepast", user_id)
        return None


def publicatie_geblokkeerd(db, user_id: str, item_id: str) -> str | None:
    """Reden waarom dit artikel niet live mag, of None als het mag.

    Een artikel dat al draait (op een ander kanaal) telt al mee en mag dus altijd
    naar een extra kanaal.
    """
    limiet = grens_van(user_id)
    if limiet is None:
        return None
    try:
        actief = actieve_artikelen(db, user_id)
    except Exception:  # noqa: BLE001
        logger.exception("Kon de artikelen van %s niet tellen, geen limiet toegepast", user_id)
        return None
    if str(item_id) in actief or len(actief) < limiet:
        return None
    return melding_bij_limiet(limiet)


def neem_plaatsing_terug_boven_limiet(db, user_id: str, job: dict) -> bool:
    """Laatste zeef in get_pending_jobs, voor elk pad dat een 'create' klaarzet.

    Geeft True als de opdracht is teruggenomen. Alleen een 'create' voor een
    artikel dat nog nergens online staat telt: verversen en een extra kanaal voor
    een artikel dat al draait gaan door.
    """
    if job.get("action") != "create" or not job.get("item_id"):
        return False
    pl = job.get("payload") if isinstance(job.get("payload"), dict) else {}
    if pl.get("_refresh_rollback"):
        return False
    limiet = grens_van(user_id)
    if limiet is None:
        return False
    try:
        online = actieve_artikelen(db, user_id, ONLINE_STATUS)
    except Exception as e:  # noqa: BLE001
        logger.warning("job %s: Light-limiet niet na te gaan: %s", job.get("id"), e)
        return False
    if str(job["item_id"]) in online or len(online) < limiet:
        return False
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc).isoformat()
    melding = melding_bij_limiet(limiet)
    try:
        db.table("jobs").update({
            "status": "cancelled",
            "result": {"cancelled": "light limit", "error": melding},
            "done_at": now,
        }).eq("id", job["id"]).eq("status", "pending").execute()
        db.table("listings").update({"status": "error", "error_message": melding}).eq(
            "item_id", job["item_id"]).eq("platform", job.get("platform")).eq("status", "pending").execute()
    except Exception as e:  # noqa: BLE001
        logger.warning("job %s: Light-limiet niet kunnen toepassen: %s", job.get("id"), e)
        return False
    logger.warning("job %s: %s staat op de Light-limiet, plaatsing niet uitgedeeld", job.get("id"), user_id)
    return True
