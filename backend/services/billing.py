"""
Billing service — background jobs and access control for subscription lifecycle.
"""
import asyncio
import logging
import time
from datetime import datetime, timedelta, timezone
from backend.database import get_admin_db, get_db, naast_de_lus
from backend.config import settings

logger = logging.getLogger(__name__)

# Days of continued access after a trial ends or a payment fails. Long enough to
# fix a card or think it over, short enough that it isn't a free plan.
GRACE_DAYS = 2

# Een eerste SEPA-incasso na de proef is werkdagen onderweg (Stripe schat 5 tot 9
# werkdagen tussen "gestart" en "geslaagd"). Zolang die betaling bij Stripe op
# "processing" staat houden we toegang aan; deze bovengrens vangt alleen het
# geval af waarin we de afloop-webhook missen en de status blijft hangen.
PROCESSING_GRACE_DAYS = 21

# How long before the trial ends the reminder mail goes out.
REMINDER_DAYS_BEFORE = 2

# Hoe ver terug de "je account staat op pauze"-mail nog verstuurd wordt. Houdt de
# eerste run klein: alleen wie net is buitengesloten, niet iedereen uit het
# verleden. Wil je die oude groep alsnog benaderen, doe dat dan bewust en met een
# eigen tekst.
LOCK_NOTICE_MAX_AGE_DAYS = 5

# Het adres in de handtekening en in Reply-To: hier komen antwoorden binnen.
# Bewust niet de afzender: uitgaand heet alles Omnivaleur, maar de postbus die
# gelezen wordt is een andere.
CONTACT_EMAIL = settings.reply_to_email

# Statuses that mean "paid and current" — no grace maths needed.
_ALLOWED = {"active", "trialing"}

# The access check runs on every crosslist and on the extension's job polling
# (every few seconds per user), so the subscription row is cached briefly rather
# than re-read from Supabase each time. The cache is dropped the moment Stripe
# reports a change (see invalidate_access_cache).
_CACHE_TTL = 60
_cache: dict[str, tuple[float, dict]] = {}


async def expire_trials():
    """
    Runs hourly. Marks trialing subscriptions as 'trial_expired'
    when trial_ends_at has passed and no Stripe subscription is active.
    """
    db = get_db()
    now = datetime.now(timezone.utc).isoformat()
    result = (
        (await naast_de_lus(lambda: db.table("subscriptions")
        .select("id, user_id, trial_ends_at")
        .eq("status", "trialing")
        .lt("trial_ends_at", now)
        .is_("stripe_subscription_id", "null")
        .execute()))
    )
    if not result.data:
        return

    logger.info(f"Expiring {len(result.data)} trial(s)")
    for sub in result.data:
        (await naast_de_lus(lambda: db.table("subscriptions").update({
            "status": "trial_expired",
            "updated_at": now,
        }).eq("id", sub["id"]).execute()))
        logger.info(f"Trial expired for user {sub['user_id']}")
        _cache.pop(sub["user_id"], None)


from backend.services import mail_nl as _nl  # noqa: E402


def _in_phrase(days_left: int) -> str:
    """'today' / 'tomorrow' / 'in 2 days' — een mail die "in 1 day" zegt terwijl
    de proef diezelfde middag afloopt, leest als een fout."""
    if days_left <= 0:
        return "today"
    if days_left == 1:
        return "tomorrow"
    return f"in {days_left} days"


def _days_until(moment, now) -> int:
    """Aantal kalenderdagen tot dat moment. Vandaag = 0, morgen = 1.

    Bewust op de kalender en niet op 24-uursblokken: een proef die vanmiddag om
    drie uur afloopt is 'today', niet 'in 1 day'.
    """
    if not moment:
        return 0
    return max(0, (moment.date() - now.date()).days)


def trial_reminder_email(days_left: int, grace_days: int = GRACE_DAYS) -> tuple[str, str]:
    """Eerste herinnering: twee dagen voor het einde van de proefperiode."""
    when = _in_phrase(days_left)
    subject = f"Quick heads up: Your Omnivaleur trial ends {when}"
    grace_word = "day" if grace_days == 1 else "days"
    body = f"""Hi there,

Daniel here, founder of Omnivaleur.

I noticed your free trial is coming to an end {when}. I wanted to reach out
personally to make sure everything has been running smoothly for you so far.

Here is what happens next:

  * Until then: Your trial remains fully active.

  * After that: You will get a {grace_days}-day grace period to make your decision.

  * Once those {grace_days} {grace_word} are up: Your account will be locked. Your active
    cross-listings will stay untouched on your platforms, but cross-listing
    functions and new outgoing listings will pause until you upgrade.

Upgrading takes less than a minute. Your items, connected channels, and history
will stay completely intact so you can keep going without missing a beat.

Activate Pro here: {settings.app_url} (Pro €19.99/month excl. VAT, or Light €9.99/month incl. VAT for up to 20 items, cancel anytime)

If you hit any snags, have questions, or feel something is missing for your
workflow, please email me directly at {CONTACT_EMAIL}
or simply reply to this message. I read every email and I am always happy to
help you get the most out of Omnivaleur.

Best regards,

Daniel
Founder, Omnivaleur
{CONTACT_EMAIL}
"""
    return subject, body


def final_warning_email(days_left: int) -> tuple[str, str]:
    """Tweede en laatste herinnering: de laatste dag van de bedenktijd, vlak
    voordat het account op slot gaat."""
    when = _in_phrase(days_left)
    subject = f"Last call: Your Omnivaleur account locks {when}"
    body = f"""Hi,

Daniel here again from Omnivaleur.

Quick heads-up: your grace period ends {when}, and this is the last email I will
send you about it. Once the clock runs out, your account will lock and automatic
cross-listing will stop.

A quick reminder of what happens:

  * No new listings: The extension pauses and no new items go out.

  * Your items stay live: Everything on Vinted, Marktplaats, eBay, and your
    other channels stays published. Nothing gets deleted.

  * Your setup is safe: Your history, items, and connected accounts stay intact
    for whenever you are ready to return.

If Omnivaleur is saving you time and keeping your store organized, you can keep
everything running without a break.

Keep Pro active: {settings.app_url} (Pro €19.99/month excl. VAT, or Light €9.99/month incl. VAT for up to 20 items, cancel anytime)

If you have decided to pass, I would genuinely appreciate knowing why. A single
sentence in reply to this mail or sent to {CONTACT_EMAIL} helps me make the
platform better.

Best regards,

Daniel
Founder, Omnivaleur
{CONTACT_EMAIL}
"""
    return subject, body


def locked_email(days_left: int = 0) -> tuple[str, str]:
    """Derde en laatste mail: het slot is dicht.

    Tot nu toe stopte de communicatie vlak vóór het slot. Wie er daarna tegenaan
    liep, kreeg alleen nog een foutmelding in de app — en een actieve gebruiker
    verdween zo geruisloos, zonder ooit iets van zich te laten horen. Dat is
    precies hoe we een klant kwijtraakten die het product gewoon gebruikte.
    """
    subject = "Your Omnivaleur account is now paused"
    body = f"""Hi,

Daniel here from Omnivaleur.

Your trial and grace period have both ended, so your account is paused as of
today. I did not want that to happen quietly, so here is exactly where you stand.

What this means right now:

  * Your listings are untouched. Everything you published on Vinted,
    Marktplaats, 2dehands, eBay and your other channels is still live and still
    yours. Nothing was removed.

  * Cross-listing is paused. The extension will not send out new listings until
    the account is active again.

  * Nothing is lost. Your items, photos, connected accounts and history are all
    still there, exactly as you left them. Turning Pro back on picks up where
    you stopped.

Pick up where you left off: {settings.app_url} (Pro €19.99/month excl. VAT, or Light €9.99/month incl. VAT for up to 20 items, cancel anytime)

And if you are not coming back, would you tell me why? One sentence is enough,
and it is genuinely the most useful thing you can send me. Maybe something was
broken, maybe a channel you needed was missing, maybe it just was not for you —
I would rather know than guess.

Reply to this email or write to {CONTACT_EMAIL}. It comes straight to me.

Best regards,

Daniel
Founder, Omnivaleur
{CONTACT_EMAIL}
"""
    return subject, body


def _mail_batch(rows: list[dict], marker_column: str, build_mail, moment_key, build_mail_nl=None) -> None:
    """Stuurt één mail per rij en zet daarna het vinkje. Mislukt het versturen,
    dan blijft het vinkje leeg en probeert de taak het morgen opnieuw."""
    from backend.services.email import send_email

    db = get_db()
    now = datetime.now(timezone.utc)
    for sub in rows:
        try:
            user = get_admin_db().auth.admin.get_user_by_id(sub["user_id"])
            email = user.user.email if user and user.user else None
        except Exception as e:
            # Dit was een stille `continue`, en daardoor is er in 27 abonnementen
            # nooit één herinnering verstuurd zonder dat iemand het merkte: het
            # opzoeken van een e-mailadres mag alleen met de service_role-sleutel,
            # en met de anon-sleutel geeft Supabase hier "User not allowed".
            # Zie /health → supabase_key_role.
            logger.error(
                f"HERINNERING NIET VERSTUURD aan {sub['user_id']}: e-mailadres niet op te "
                f"vragen ({e}). Draait de server op de anon-sleutel in plaats van service_role?"
            )
            continue
        if not email:
            logger.error(f"HERINNERING NIET VERSTUURD: gebruiker {sub['user_id']} heeft geen e-mailadres")
            continue

        dagen = _days_until(moment_key(sub), now)
        from backend.services.mail_nl import is_nl
        if build_mail_nl and is_nl(email):
            subject, body = build_mail_nl(dagen)
        else:
            subject, body = build_mail(dagen)
        if not send_email(subject=subject, body=body, to=email, reply_to=CONTACT_EMAIL,
                          afmelden_user_id=sub["user_id"]):
            continue
        db.table("subscriptions").update({marker_column: now.isoformat()}).eq("id", sub["id"]).execute()
        logger.info(f"{marker_column} verstuurd naar {email}")


def _select_or_warn(query_fn, column: str):
    """De markeerkolommen worden met de hand in Supabase gezet. Ontbreekt er een,
    dan zou de taak niet kunnen onthouden wie hij al gemaild heeft en zou hij
    iedereen dagelijks opnieuw mailen — dus stopt hij dan liever.

    Een wegvallende verbinding is iets heel anders: die ging hier ook als
    "kolom ontbreekt" het logboek in, terwijl er niets mis was en de hele
    mailgroep die dag stilletjes werd overgeslagen. Nu eerst opnieuw proberen,
    en daarna eerlijk benoemen wat het wél was.
    """
    from backend.database import execute_with_retry

    try:
        return execute_with_retry(query_fn()).data
    except Exception as e:
        tekst = str(e)
        if "42703" in tekst or "does not exist" in tekst.lower():
            logger.error(f"Mails overgeslagen: kolom {column} ontbreekt nog in Supabase")
        else:
            logger.exception(f"Mails overgeslagen: opvragen mislukt ({type(e).__name__}) — kolom {column}")
        return None


# EEN NIEUWE PROEF VERDIENT EEN NIEUWE WAARSCHUWING (08-09-2026).
#
# Hier stond `.is_("trial_reminder_sent_at", "null")` in de zoekopdracht: wie
# ooit een waarschuwing kreeg, kreeg er nooit meer een. Dat gaat mis zodra
# iemand een tweede proefperiode krijgt (terughaalcampagne, handmatige
# verlenging, een tweede kans na een mislukte betaling): het vinkje stond nog op
# de datum van de vórige proef.
#
# GEMETEN op 08-09-2026, vlak na de terughaalcampagne: van de 29 mensen in proef
# zouden er elf op 13 september zonder één waarschuwingsmail buitengesloten zijn
# geweest, acht van hen ook zonder de laatste herinnering.
#
# Het vinkje telt daarom alleen nog als het bíj deze proef hoort: een
# waarschuwing die meer dan REMINDER_DAYS_BEFORE dagen vóór het einde is
# verstuurd, ging over een eerdere ronde. Deze afweging staat hier en niet
# alleen bij het verlengen, zodat élk pad dat een proef oprekt vanzelf goed
# gaat — ook eentje die er later bij komt.
def _nog_niet_gewaarschuwd(rows: list | None, kolom: str) -> list:
    """De rijen die voor DEZE proefperiode nog geen mail hebben gehad."""
    uit = []
    for sub in rows or []:
        verstuurd = _parse_ts(sub.get(kolom))
        einde = _parse_ts(sub.get("trial_ends_at"))
        if verstuurd is None:
            uit.append(sub)
        elif einde is None or verstuurd < einde - timedelta(days=REMINDER_DAYS_BEFORE):
            uit.append(sub)          # hoorde bij een eerdere proef
    return uit


async def send_trial_reminders():
    """
    Draait dagelijks. Twee mails, allebei precies één keer per gebruiker:

    1. De proef loopt nog en eindigt binnen twee dagen.
    2. De proef is voorbij en de laatste dag bedenktijd is aangebroken.
    """
    db = get_db()
    now = datetime.now(timezone.utc)

    # 1 — proef eindigt binnen twee dagen. Bewust geen schijfje van één dag:
    # wie zich 30 uur voor het einde aanmeldt zou anders tussen twee dagelijkse
    # runs door vallen en nooit iets horen.
    rows = _select_or_warn(
        lambda: db.table("subscriptions")
        .select("id, user_id, trial_ends_at, trial_reminder_sent_at")
        .eq("status", "trialing")
        .gte("trial_ends_at", now.isoformat())
        .lt("trial_ends_at", (now + timedelta(days=REMINDER_DAYS_BEFORE)).isoformat()),
        "trial_reminder_sent_at",
    )
    rows = _nog_niet_gewaarschuwd(rows, "trial_reminder_sent_at")
    if rows:
        logger.info(f"Trial reminder: {len(rows)} gebruiker(s)")
        _mail_batch(rows, "trial_reminder_sent_at", trial_reminder_email,
                    lambda sub: _parse_ts(sub.get("trial_ends_at")),
                    lambda d: _nl.trial_reminder_nl(d, GRACE_DAYS, settings.app_url, CONTACT_EMAIL))

    # 2 — laatste dag van de bedenktijd: de proef is voorbij en het slot valt
    # binnen 24 uur. Wie inmiddels betaalt heeft geen status trial_expired meer
    # en krijgt deze mail dus niet.
    lock_within_a_day = now + timedelta(days=1)
    rows = _select_or_warn(
        lambda: db.table("subscriptions")
        .select("id, user_id, trial_ends_at, final_reminder_sent_at")
        .eq("status", "trial_expired")
        .gte("trial_ends_at", (now - timedelta(days=GRACE_DAYS)).isoformat())
        .lt("trial_ends_at", (lock_within_a_day - timedelta(days=GRACE_DAYS)).isoformat()),
        "final_reminder_sent_at",
    )
    rows = _nog_niet_gewaarschuwd(rows, "final_reminder_sent_at")
    if rows:
        logger.info(f"Final warning: {len(rows)} gebruiker(s)")
        _mail_batch(rows, "final_reminder_sent_at", final_warning_email,
                    lambda sub: (_parse_ts(sub.get("trial_ends_at")) + timedelta(days=GRACE_DAYS))
                    if _parse_ts(sub.get("trial_ends_at")) else None,
                    lambda d: _nl.final_warning_nl(d, settings.app_url, CONTACT_EMAIL))

    # 3 — het slot is dicht. Hiervoor stopte de communicatie vlák voor het slot,
    # en daarna hoorde niemand meer iets: een actieve gebruiker werd stilletjes
    # buitengesloten en meldde zich nooit. Eén mail, één keer, zonder deadline
    # erin — hij mag ook gewoon vertellen waarom hij stopt.
    #
    # Bewust alleen sloten van de afgelopen LOCK_NOTICE_MAX_AGE_DAYS dagen. Zonder
    # die ondergrens zou de eerste run ineens iedereen aanschrijven die ooit is
    # verlopen — een mailronde naar oud-klanten die niemand heeft besteld, en die
    # bij spamfilters hard aankomt. Wie eerder is buitengesloten mail je liever
    # bewust, met een tekst die daarbij past.
    lock_moment = now - timedelta(days=GRACE_DAYS)
    rows = _select_or_warn(
        lambda: db.table("subscriptions")
        .select("id, user_id, trial_ends_at")
        .eq("status", "trial_expired")
        .lt("trial_ends_at", lock_moment.isoformat())
        .gte("trial_ends_at", (lock_moment - timedelta(days=LOCK_NOTICE_MAX_AGE_DAYS)).isoformat())
        .is_("locked_notice_sent_at", "null"),
        "locked_notice_sent_at",
    )
    if rows:
        logger.info(f"Lock notice: {len(rows)} gebruiker(s)")
        _mail_batch(rows, "locked_notice_sent_at", lambda _days: locked_email(),
                    lambda sub: _parse_ts(sub.get("trial_ends_at")),
                    lambda _d: _nl.locked_nl(settings.app_url, CONTACT_EMAIL))


def invalidate_access_cache(user_id: str | None = None) -> None:
    """Drop the cached subscription so a payment takes effect immediately."""
    if user_id:
        _cache.pop(user_id, None)
    else:
        _cache.clear()


def is_owner_email(email: str | None) -> bool:
    if not email or not settings.owner_email:
        return False
    owners = {e.strip().lower() for e in settings.owner_email.split(",") if e.strip()}
    return email.lower() in owners


def _parse_ts(value) -> datetime | None:
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _fetch_subscription(user_id: str) -> dict | None:
    cached = _cache.get(user_id)
    if cached and cached[0] > time.monotonic():
        return cached[1]
    result = (
        get_db().table("subscriptions").select("*").eq("user_id", user_id).execute()
    )
    sub = result.data[0] if result.data else None
    if sub is not None:
        _cache[user_id] = (time.monotonic() + _CACHE_TTL, sub)
    return sub


def evaluate_access(sub: dict | None) -> dict:
    """
    Decides whether this subscription may still use the paid features.

    Returns {"allowed": bool, "reason": str, "grace_ends_at": iso|None,
             "grace_days_left": int|None}. A missing row is allowed: it means the
    account row was never written (RLS has bitten us before) and locking those
    people out would be worse than letting them through.
    """
    if sub is None:
        return {"allowed": True, "reason": "unknown", "grace_ends_at": None, "grace_days_left": None}

    status = (sub.get("status") or "trialing").lower()
    now = datetime.now(timezone.utc)

    if status == "complimentary":
        # Handmatig toegekende gratis toegang zonder einddatum — voor partners en
        # teamleden, nooit door de Stripe-webhook gezet. Bewust een eigen status in
        # plaats van "active" zonder stripe_subscription_id: dat pad is hierboven
        # juist geblokkeerd omdat het ooit een bug was.
        return {"allowed": True, "reason": "complimentary", "grace_ends_at": None, "grace_days_left": None}

    if status == "active":
        # "active" zonder Stripe-abonnement is geen betaling maar een handmatig
        # gezette rij: die gaf gratis toegang die nooit verliep. Alleen de webhook
        # zet deze status, en die vult altijd stripe_subscription_id.
        if not sub.get("stripe_subscription_id"):
            return {"allowed": False, "reason": "active_zonder_betaling",
                    "grace_ends_at": None, "grace_days_left": 0}
        # Blijft een verlenging uit (bijvoorbeeld doordat webhooks niet aankomen),
        # dan verloopt de toegang na de bedenktijd in plaats van eeuwig door te lopen.
        period_end = _parse_ts(sub.get("current_period_end"))
        if period_end:
            grace_ends = period_end + timedelta(days=GRACE_DAYS)
            if now >= grace_ends:
                return {"allowed": False, "reason": "period_ended",
                        "grace_ends_at": grace_ends.isoformat(), "grace_days_left": 0}
        return {"allowed": True, "reason": "active", "grace_ends_at": None, "grace_days_left": None}

    if status == "payment_processing":
        # Stripe heeft een betaling in behandeling: de eerste SEPA-incasso na de
        # proef, die dagenlang "processing" blijft. Dat is geen weigering, dus de
        # toegang blijft aan. De bovengrens is er alleen voor het geval de
        # afloop-webhook wegvalt en de rij anders eeuwig zou blijven hangen.
        started = _parse_ts(sub.get("updated_at")) or now
        if now < started + timedelta(days=PROCESSING_GRACE_DAYS):
            return {"allowed": True, "reason": "payment_processing",
                    "grace_ends_at": None, "grace_days_left": None}
        grace_ends = started + timedelta(days=GRACE_DAYS)
        allowed = now < grace_ends
        days_left = max(0, -(-(grace_ends - now).total_seconds() // 86400)) if allowed else 0
        return {"allowed": allowed, "reason": "past_due",
                "grace_ends_at": grace_ends.isoformat(),
                "grace_days_left": int(days_left)}

    if status == "trialing":
        # The hourly job flips expired trials, but don't wait for it: a trial
        # whose clock has run out starts its grace period right away.
        ends = _parse_ts(sub.get("trial_ends_at"))
        if ends is None or ends > now:
            return {"allowed": True, "reason": "trialing", "grace_ends_at": None, "grace_days_left": None}
        grace_start = ends
        reason = "trial_expired"
    elif status == "trial_expired":
        grace_start = _parse_ts(sub.get("trial_ends_at")) or _parse_ts(sub.get("updated_at")) or now
        reason = "trial_expired"
    elif status in ("past_due", "unpaid", "incomplete"):
        # Payment failed: grace runs from the moment Stripe told us.
        grace_start = _parse_ts(sub.get("updated_at")) or now
        reason = "past_due"
    else:
        # canceled, incomplete_expired, anything unknown — no grace.
        return {"allowed": False, "reason": status, "grace_ends_at": None, "grace_days_left": 0}

    grace_ends = grace_start + timedelta(days=GRACE_DAYS)
    allowed = now < grace_ends
    days_left = max(0, -(-(grace_ends - now).total_seconds() // 86400)) if allowed else 0
    return {
        "allowed": allowed,
        "reason": reason,
        "grace_ends_at": grace_ends.isoformat(),
        "grace_days_left": int(days_left),
    }


# Hoe lang een gepauzeerd account nog in het overzicht blijft staan nadat de
# respijtperiode voorbij is. Zonder afkapping groeit de tab voor altijd door
# met iedereen die ooit is buitengesloten; Daniel vroeg juist om lean te
# blijven (15-09-2026).
PROEFPERIODE_TAB = "Proefperiode"
PROEFPERIODE_ZICHTBAAR_NA_PAUZE_DAGEN = 14


def _dag_nl(waarde) -> str:
    dt = _parse_ts(waarde) if not isinstance(waarde, datetime) else waarde
    if dt is None:
        return ""
    from zoneinfo import ZoneInfo
    return dt.astimezone(ZoneInfo("Europe/Amsterdam")).strftime("%d-%m-%Y")


def _proefperiode_status_label(sub: dict, toegang: dict) -> str | None:
    """Mens-leesbaar label voor één abonnement, of None als het niet meer
    relevant is voor het overzicht (al langer betalend, of al lang genoeg
    geleden gepauzeerd)."""
    status = (sub.get("status") or "trialing").lower()
    if status in ("active", "complimentary"):
        return None
    if toegang["allowed"]:
        if sub.get("final_reminder_sent_at"):
            return "Respijt, laatste waarschuwing verstuurd"
        if sub.get("trial_reminder_sent_at"):
            return "Respijt, herinnerd"
        if status == "trialing":
            return "In proef"
        return "Respijt"
    grace_ends = _parse_ts(toegang.get("grace_ends_at"))
    if grace_ends and datetime.now(timezone.utc) - grace_ends > timedelta(
        days=PROEFPERIODE_ZICHTBAAR_NA_PAUZE_DAGEN
    ):
        return None
    return "Gepauzeerd"


async def sync_proefperiode_sheet() -> None:
    """Zet de actuele proefperiode/respijt-status van elk abonnement in de tab
    Proefperiode van de leadgen-spreadsheet, zodat Daniel dit naast de
    koude-mail- en video-opvolging kan zien zonder in Supabase te hoeven
    kijken. Alleen wie nog niet betaalt en nog niet te lang geleden is
    gepauzeerd staat erin: less is more, geen eeuwig groeiend archief.
    """
    import sys
    sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2] / "scripts"))
    import leadgen_sheets as s

    def werk():
        db = get_db()
        rows = db.table("subscriptions").select("*").execute().data or []
        regels = []
        for sub in rows:
            toegang = evaluate_access(sub)
            label = _proefperiode_status_label(sub, toegang)
            if label is None:
                continue
            try:
                user = get_admin_db().auth.admin.get_user_by_id(sub["user_id"])
                email = user.user.email if user and user.user else None
            except Exception:
                email = None
            regels.append([
                email or sub["user_id"],
                label,
                _dag_nl(sub.get("trial_ends_at")),
                _dag_nl(sub.get("trial_reminder_sent_at")),
                _dag_nl(sub.get("final_reminder_sent_at")),
            ])
        return regels

    regels = await naast_de_lus(werk)

    sheets = s.Sheets()
    kop = ["E-mail", "Status", "Proef eindigt op", "Herinnering verstuurd", "Laatste waarschuwing verstuurd"]
    if PROEFPERIODE_TAB not in sheets.tabs(s.MAIL_SHEET):
        sheets.wijzig(s.MAIL_SHEET, [{"addSheet": {"properties": {"title": PROEFPERIODE_TAB}}}])
        sheets.schrijf(s.MAIL_SHEET, [{"range": f"{PROEFPERIODE_TAB}!A1", "values": [kop]}])

    # Elke ronde de hele tab herschrijven (geen dedupe/append nodig, het is een
    # momentopname): eerst leegvegen tot ruim voorbij de langste lijst tot nu
    # toe, dan de nieuwe rijen erin.
    sheets.schrijf(s.MAIL_SHEET, [
        {"range": f"{PROEFPERIODE_TAB}!A2:E1000", "values": [["" for _ in kop]] * 999},
    ])
    if regels:
        sheets.schrijf(s.MAIL_SHEET, [{"range": f"{PROEFPERIODE_TAB}!A2", "values": regels}])
    logger.info(f"Proefperiode-tab bijgewerkt: {len(regels)} rijen")


_processing_cache: dict[str, tuple[float, bool]] = {}
_PROCESSING_TTL = 120


def incasso_loopt_nog(stripe_sub) -> bool:
    """True als de laatste factuur van dit abonnement wacht op een betaling met
    status 'processing' (een SEPA-incasso duurt werkdagen). Dan is 'past_due' de
    verkeerde conclusie: er is niets mis, het geld is onderweg.

    DE ENIGE PLEK WAAR DIT STAAT. Deze vraag werd op twee plekken los van elkaar
    beantwoord: hier (het slot van de klant) en in backend/api/billing.py (de
    webhook). Op 18-09-2026 is alleen de webhook meegegaan met Stripes
    versiewissel, en deze kant bleef achter. Vandaar één functie waar ze allebei
    aan hangen; zie de les "twee-lijstjes-knopnamen-groeien-uit-elkaar".

    `payment_intent` staat sinds API-versie 2026-06-24.dahlia niet meer op de
    factuur en is ook niet meer uit te breiden: hij hangt onder `payments`. Een
    `expand[]` van een veld dat niet meer bestaat geeft GEEN fout, het veld
    ontbreekt gewoon — dus dit is niet met een try/except te vangen.

    Gooit door bij een Stripe-storing: de aanroeper beslist wat een onbeantwoorde
    vraag waard is.
    """
    import stripe
    inv = stripe_sub.get("latest_invoice") if hasattr(stripe_sub, "get") else None
    if not inv:
        return False
    inv_id = inv if not hasattr(inv, "get") else inv.get("id")
    if not inv_id:
        return False
    inv = stripe.Invoice.retrieve(inv_id, expand=["payments"])
    pi = None
    for betaling in ((inv.get("payments") or {}).get("data") or []):
        pi = (betaling.get("payment") or {}).get("payment_intent")
        if pi:
            break
    if not pi:
        pi = inv.get("payment_intent")   # oudere API-versie op een ander account
    if isinstance(pi, str):
        pi = stripe.PaymentIntent.retrieve(pi)
    return bool(hasattr(pi, "get") and pi.get("status") == "processing")


def _subscription_awaiting_incasso(stripe_subscription_id: str | None) -> bool:
    """True als de laatste factuur van dit abonnement wacht op een betaling die
    bij Stripe op 'processing' staat (een SEPA-incasso is werkdagen onderweg).

    Puur een Stripe-navraag. Kort gecachet, want hij zit op het weiger-pad van
    check_access en dat draait bij elke opdracht en elke job-poll. In de normale
    situatie (toegang gewoon toegestaan) wordt hij nooit aangeroepen.
    """
    if not stripe_subscription_id or not settings.stripe_secret_key:
        return False
    hit = _processing_cache.get(stripe_subscription_id)
    if hit and hit[0] > time.monotonic():
        return hit[1]
    result = False
    try:
        import stripe
        result = incasso_loopt_nog(stripe.Subscription.retrieve(stripe_subscription_id))
    except Exception:
        logger.exception("Kon niet nagaan of er een incasso loopt voor %s", stripe_subscription_id)
    _processing_cache[stripe_subscription_id] = (time.monotonic() + _PROCESSING_TTL, result)
    return result


async def check_access(user_id: str, email: str | None = None) -> dict:
    """Access verdict for this user. Owners always pass."""
    if is_owner_email(email):
        return {"allowed": True, "reason": "owner", "grace_ends_at": None, "grace_days_left": None}
    try:
        sub = await asyncio.to_thread(_fetch_subscription, user_id)
    except Exception:
        # A Supabase hiccup must not lock paying customers out of their own work.
        logger.exception(f"Kon abonnement niet ophalen voor {user_id}")
        return {"allowed": True, "reason": "lookup_failed", "grace_ends_at": None, "grace_days_left": None}

    verdict = evaluate_access(sub)
    # Zou de toegang dichtvallen terwijl er wél een geldige incasso loopt (de
    # afloop-webhook van de proef is nog niet aangekomen, of de bedenktijd is
    # korter dan een SEPA-incasso duurt), dan één keer bij Stripe navragen.
    if not verdict["allowed"] and sub and sub.get("stripe_subscription_id"):
        try:
            loopt = await asyncio.to_thread(
                _subscription_awaiting_incasso, sub["stripe_subscription_id"]
            )
        except Exception:
            loopt = False
        if loopt:
            return {"allowed": True, "reason": "payment_processing",
                    "grace_ends_at": None, "grace_days_left": None}
        # Zegt Stripe zelf dat het abonnement gewoon loopt, dan mist alleen onze
        # rij een webhook: die rij bijwerken en doorlaten.
        try:
            velden = await asyncio.to_thread(_stripe_bevestigt_abonnement, sub)
        except Exception:
            velden = None
        if velden:
            return evaluate_access({**sub, **velden})
    return verdict


_bevestigd_cache: dict[str, tuple[float, dict | None]] = {}


def periode_einde(stripe_sub) -> int | None:
    """current_period_end staat sinds Stripe API-versie 2025-03-31 op het eerste
    item in `items.data`, niet meer op het abonnement zelf. Het oude veld blijft
    als terugval voor een account op een oudere versie."""
    items = (stripe_sub.get("items") or {}).get("data") or []
    if items and items[0].get("current_period_end") is not None:
        return items[0]["current_period_end"]
    return stripe_sub.get("current_period_end")


def _stripe_bevestigt_abonnement(sub: dict) -> dict | None:
    """Nieuwe rijvelden als Stripe zegt dat dit abonnement loopt, anders None.

    Het slot leunde alleen op webhooks. Zilverwebsite (26cf5471, 26-10-2026):
    Stripe verlengde op 24-10 tot 24-11, maar onze server weigerde elke
    aflevering met 400 (handtekening klopte niet), dus de rij bleef op 24-10
    staan en twee dagen later viel een betalende klant buiten de deur. Daarom
    vraagt het weiger-pad het abonnement nog één keer bij Stripe na, en zet het
    de rij recht zoals de webhook had gedaan.

    Kort gecachet, net als de incassovraag: het weiger-pad draait bij elke poll.
    """
    sid = sub.get("stripe_subscription_id")
    if not sid or not settings.stripe_secret_key:
        return None
    hit = _bevestigd_cache.get(sid)
    if hit and hit[0] > time.monotonic():
        return hit[1]
    velden = None
    try:
        import stripe
        from backend.services.light import plan_uit_stripe
        s = stripe.Subscription.retrieve(sid)
        # Server-SDK 10.x geeft een dict, nieuwere SDK's een object zonder .get.
        s = s.to_dict() if hasattr(s, "to_dict") else s
        einde = periode_einde(s)
        if (s.get("status") in ("active", "trialing") and einde
                and einde > datetime.now(timezone.utc).timestamp()):
            velden = {"status": s["status"], "plan": plan_uit_stripe(s),
                      "current_period_end": datetime.fromtimestamp(einde, tz=timezone.utc).isoformat(),
                      "updated_at": datetime.now(timezone.utc).isoformat()}
            get_db().table("subscriptions").update(velden).eq("stripe_subscription_id", sid).execute()
            invalidate_access_cache(sub.get("user_id"))
            logger.warning("Abonnement %s liep volgens Stripe nog (tot %s) terwijl onze rij "
                           "dicht zat: rij bijgewerkt, mist de webhook?", sid, velden["current_period_end"])
    except Exception:
        logger.exception("Kon abonnement %s niet bij Stripe nakijken", sid)
    _bevestigd_cache[sid] = (time.monotonic() + _PROCESSING_TTL, velden)
    return velden
