"""Twee seintjes aan Daniel over betalende klanten (Daniel, 23-12-2026).

WAAROM DIT ER IS
Een klant betaalde drie maanden door zonder Omnivaleur te gebruiken, zegde op en liet een
dag later twee SEPA-incasso's terugboeken. Tegen zo'n terugboeking is geen verweer (acht
weken lang, zonder reden) en hij kost 15 euro per stuk bovenop het bedrag. Niemand zag
hem stilvallen, en van de chargeback zelf wist de app niets.

1. STILLE BETALERS, dagelijks: een lopend betaald abonnement zonder teken van gebruik in
   30 dagen. Eén mail voor allemaal samen, één keer per stille periode.
2. CHARGEBACKS, elk uur: elke nieuwe chargeback bij Stripe. Bewust opvragen in plaats van
   een webhook: het webhookadres bij Stripe staat maar vijf soorten gebeurtenissen toe en
   een gemiste levering zou onopgemerkt blijven.

Beide mailen alleen Daniel, nooit de klant, en veranderen niets aan abonnement of toegang.

WAT TELT ALS GEBRUIK
Inloggen, een artikel of advertentie erbij, een verkoop, of een opdracht. Niet: scan en
extend, want die plant de server zelf, ook voor wie nooit meer kijkt. De extensie die zich
meldt telt evenmin (die draait mee zodra Chrome open is), maar staat wel in de mail.

ÉÉN KEER, ECHT
Wat gemeld is staat in leadgen_opslag. Vastleggen gebeurt vóór de mail; mislukt de mail,
dan gaat het er weer af. Is de opslag onleesbaar, dan gaat er niets uit.
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, timedelta, timezone

logger = logging.getLogger(__name__)

NAAR = "daniel@omnivaleur.nl"
STIL_NA = timedelta(days=30)
OPSLAG_STIL = "betaalsignaal_stil"
OPSLAG_CHARGEBACK = "betaalsignaal_chargeback"
VANZELF = ("scan", "extend")
# De chargebacks van 22-12-2026 kent Daniel al.
CHARGEBACKS_VANAF = datetime(2026, 12, 23, tzinfo=timezone.utc)
TERUGKIJKEN = timedelta(days=30)


def _ts(waarde) -> datetime | None:
    if not waarde:
        return None
    if isinstance(waarde, (int, float)):
        return datetime.fromtimestamp(waarde, timezone.utc)
    try:
        d = datetime.fromisoformat(str(waarde).replace("Z", "+00:00"))
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def _dag(d: datetime | None) -> str:
    return d.strftime("%d-%m-%Y") if d else "onbekend"


def _kaal(stripe_object) -> dict:
    """Gewone dict. Een StripeObject gedraagt zich per versie van de bibliotheek anders."""
    return stripe_object if isinstance(stripe_object, dict) and type(stripe_object) is dict \
        else json.loads(str(stripe_object))


# ── opslag ───────────────────────────────────────────────────────────────────

def _lees(db, naam: str) -> dict | None:
    try:
        rij = db.table("leadgen_opslag").select("inhoud").eq("naam", naam).execute().data
    except Exception as e:  # noqa: BLE001
        logger.error("Betaalsignaal: opslag %s niet te lezen (%s); niets gemeld.", naam, e)
        return None
    inhoud = (rij[0].get("inhoud") if rij else {}) or {}
    return inhoud if isinstance(inhoud, dict) else None


def _schrijf(db, naam: str, inhoud: dict) -> bool:
    try:
        db.table("leadgen_opslag").upsert({"naam": naam, "inhoud": inhoud}, on_conflict="naam").execute()
        return True
    except Exception as e:  # noqa: BLE001
        logger.error("Betaalsignaal: opslag %s niet te schrijven (%s).", naam, e)
        return False


def _meld(db, naam: str, oud: dict, nieuw: dict, onderwerp: str, tekst: str) -> bool:
    from backend.services.email import send_email
    if not _schrijf(db, naam, nieuw):
        return False
    if send_email(onderwerp, tekst, to=NAAR):
        return True
    _schrijf(db, naam, oud)
    return False


# ── stille betalers ──────────────────────────────────────────────────────────

def _nieuwste(vraag, kolom: str) -> datetime | None:
    rij = vraag.order(kolom, desc=True).limit(1).execute().data
    return _ts(rij[0].get(kolom)) if rij else None


def laatste_gebruik(db, user_id: str, login) -> datetime | None:
    """Het nieuwste teken van gebruik. Gooit door als een bron niet te lezen is: een
    storing mag niet voor stilte worden aangezien."""
    momenten = [
        _ts(login),
        _nieuwste(db.table("jobs").select("created_at").eq("user_id", user_id)
                  .neq("action", VANZELF[0]).neq("action", VANZELF[1]), "created_at"),
        _nieuwste(db.table("items").select("created_at").eq("user_id", user_id), "created_at"),
        _nieuwste(db.table("listings").select("created_at,items!inner(user_id)")
                  .eq("items.user_id", user_id), "created_at"),
        _nieuwste(db.table("listings").select("sold_at,items!inner(user_id)")
                  .eq("items.user_id", user_id).gte("sold_at", "2000-01-01"), "sold_at"),
    ]
    return max((m for m in momenten if m), default=None)


def _al_opgezegd(sub_id: str) -> bool:
    import stripe
    s = _kaal(stripe.Subscription.retrieve(sub_id))
    return bool(s.get("cancel_at_period_end") or s.get("cancel_at") or s.get("status") != "active")


def zoek_stille_betalers(db, admin_db, now: datetime, gemeld: dict) -> list[dict]:
    abos = (db.table("subscriptions").select("user_id,plan,stripe_subscription_id,current_period_end,created_at")
            .eq("status", "active").execute().data or [])
    uit = []
    for a in abos:
        uid, sub_id = a.get("user_id"), a.get("stripe_subscription_id")
        begonnen = _ts(a.get("created_at"))
        if not uid or not sub_id or not begonnen or now - begonnen < STIL_NA:
            continue
        try:
            gebruiker = admin_db.auth.admin.get_user_by_id(uid).user
            laatst = laatste_gebruik(db, uid, gebruiker.last_sign_in_at)
            if now - (laatst or begonnen) < STIL_NA:
                continue
            vorige = _ts((gemeld.get(uid) or {}).get("op"))
            if vorige and (laatst or begonnen) <= vorige:
                continue  # deze stille periode is al gemeld
            if _al_opgezegd(sub_id):
                continue
            hart = db.table("extension_heartbeat").select("last_seen").eq("user_id", uid).limit(1).execute().data
        except Exception as e:  # noqa: BLE001
            logger.error("Stille betaler: %s overgeslagen, niet te meten (%s)", uid, e)
            continue
        uit.append({"user_id": uid, "email": gebruiker.email, "plan": a.get("plan"), "laatst": laatst,
                    "extensie": _ts(hart[0].get("last_seen")) if hart else None,
                    "incasso": _ts(a.get("current_period_end"))})
    return sorted(uit, key=lambda k: k["incasso"] or now)


def stille_mail(klanten: list[dict], now: datetime) -> tuple[str, str]:
    n = len(klanten)
    blokken = []
    for k in klanten:
        gebruik = f"{_dag(k['laatst'])} ({(now - k['laatst']).days} dagen geleden)" if k["laatst"] else "nooit"
        blokken.append(f"{k['email']} ({k['plan']})\n"
                       f"  Laatste gebruik: {gebruik}\n"
                       f"  Extensie laatst gezien: {_dag(k['extensie']) if k['extensie'] else 'nooit'}\n"
                       f"  Volgende afschrijving: {_dag(k['incasso'])}")
    wie = "1 betalende klant gebruikt" if n == 1 else f"{n} betalende klanten gebruiken"
    return (f"{wie} Omnivaleur al 30 dagen niet",
            "Deze klanten betalen wel, maar deden 30 dagen of langer niets in de app. Een berichtje voor de "
            "volgende afschrijving voorkomt een opzegging of een teruggeboekte incasso.\n\n"
            + "\n\n".join(blokken)
            + "\n\nJe krijgt dit een keer per klant, tot hij weer actief wordt en opnieuw stilvalt. "
              "De klant heeft hier niets van gekregen.\n")


async def meld_stille_betalers(now: datetime | None = None) -> int:
    """Dagelijks. Geeft terug hoeveel klanten er gemeld zijn."""
    from backend.config import settings
    from backend.database import get_admin_db, get_db
    if not settings.stripe_secret_key:
        return 0
    now = now or datetime.now(timezone.utc)
    admin_db = get_admin_db()
    gemeld = _lees(admin_db, OPSLAG_STIL)
    if gemeld is None:
        return 0
    _stripe_sleutel()
    klanten = zoek_stille_betalers(get_db(), admin_db, now, gemeld)
    if not klanten:
        return 0
    nieuw = {**gemeld, **{k["user_id"]: {"op": now.isoformat()} for k in klanten}}
    return len(klanten) if _meld(admin_db, OPSLAG_STIL, gemeld, nieuw, *stille_mail(klanten, now)) else 0


# ── chargebacks ──────────────────────────────────────────────────────────────

def _stripe_sleutel() -> None:
    import stripe
    from backend.config import settings
    stripe.api_key = settings.stripe_secret_key


def _euro(centen) -> str:
    return f"€ {(centen or 0) / 100:.2f}".replace(".", ",")


def haal_chargebacks(now: datetime, gemeld: dict) -> list[dict]:
    import stripe
    vanaf = max(now - TERUGKIJKEN, CHARGEBACKS_VANAF)
    lijst = stripe.Dispute.list(created={"gte": int(vanaf.timestamp())}, limit=100, expand=["data.charge"])
    return [d for d in (_kaal(x) for x in lijst.auto_paging_iter()) if d["id"] not in gemeld]


def _abonnement_stand(klant_id: str | None) -> str:
    """Loopt er nog iets waar opnieuw een incasso uit volgt?"""
    import stripe
    if not klant_id:
        return "niet te bepalen"
    try:
        subs = [_kaal(s) for s in stripe.Subscription.list(customer=klant_id, status="all", limit=20).data]
    except Exception as e:  # noqa: BLE001
        logger.error("Chargeback: abonnement van %s niet te lezen (%s)", klant_id, e)
        return "niet te bepalen"
    lopend = [s for s in subs if s.get("status") not in ("canceled", "incomplete_expired")]
    if not lopend:
        return "gestopt, er volgt geen afschrijving meer"
    if all(s.get("cancel_at_period_end") or s.get("cancel_at") for s in lopend):
        return "opgezegd, loopt nog tot het einde van de betaalde periode"
    return "LOOPT NOG: er volgt weer een afschrijving, die hij ook kan terugboeken"


def chargeback_mail(chargebacks: list[dict]) -> tuple[str, str]:
    totaal, blokken, standen = 0, [], {}
    for d in chargebacks:
        betaling = d.get("charge") if isinstance(d.get("charge"), dict) else {}
        klant_id = betaling.get("customer")
        if klant_id not in standen:
            standen[klant_id] = _abonnement_stand(klant_id)
        kosten = sum(b.get("fee") or 0 for b in d.get("balance_transactions") or [])
        totaal += (d.get("amount") or 0) + kosten
        adres = (betaling.get("billing_details") or {}).get("email") or betaling.get("receipt_email") or klant_id
        if d.get("status") in ("needs_response", "warning_needs_response"):
            tot = _dag(_ts((d.get("evidence_details") or {}).get("due_by")))
            stand = f"je kunt bewijs insturen tot {tot}"
        elif d.get("status") == "lost":
            stand = "verloren, verweer is niet mogelijk"
        else:
            stand = str(d.get("status"))
        blokken.append(f"{adres or 'klant onbekend'}\n"
                       f"  Bedrag: {_euro(d.get('amount'))}, plus {_euro(kosten)} kosten\n"
                       f"  Betaling van: {_dag(_ts(betaling.get('created')))}\n"
                       f"  Reden: {d.get('reason')}\n"
                       f"  Stand: {stand}\n"
                       f"  Abonnement: {standen[klant_id]}\n"
                       f"  https://dashboard.stripe.com/disputes/{d['id']}")
    n = len(chargebacks)
    return (f"{'Chargeback' if n == 1 else f'{n} chargebacks'}: {_euro(totaal)} van je Stripe-saldo",
            "Er is geld teruggeboekt.\n\n" + "\n\n".join(blokken)
            + "\n\nOmnivaleur heeft niets veranderd aan het abonnement of de toegang.\n")


async def meld_chargebacks(now: datetime | None = None) -> int:
    """Elk uur. Geeft terug hoeveel chargebacks er gemeld zijn."""
    from backend.config import settings
    from backend.database import get_admin_db
    if not settings.stripe_secret_key:
        return 0
    now = now or datetime.now(timezone.utc)
    admin_db = get_admin_db()
    gemeld = _lees(admin_db, OPSLAG_CHARGEBACK)
    if gemeld is None:
        return 0
    _stripe_sleutel()
    try:
        nieuw = haal_chargebacks(now, gemeld)
    except Exception as e:  # noqa: BLE001
        logger.error("Chargebacks niet op te halen bij Stripe (%s); over een uur opnieuw.", e)
        return 0
    if not nieuw:
        return 0
    stand = {**gemeld, **{d["id"]: now.isoformat() for d in nieuw}}
    return len(nieuw) if _meld(admin_db, OPSLAG_CHARGEBACK, gemeld, stand, *chargeback_mail(nieuw)) else 0
