"""
Stripe billing endpoints — subscription management for Omnivaleur Pro.
"""
import asyncio
import logging
import stripe
from fastapi import APIRouter, HTTPException, Depends, Request, Header
from backend.database import get_admin_db, get_db, execute_with_retry, naast_de_lus
from backend.api.deps import get_current_user, get_current_user_full
from backend.config import settings
from backend.services.billing import (
    evaluate_access,
    incasso_loopt_nog,
    invalidate_access_cache,
    is_owner_email as _is_owner_email,
)
from backend.api.referrals import stempel_eerste_betaling
from backend.services import opzeggen
from backend.services.referral_rewards import (
    VRIENDENKORTING_PROCENT,
    heeft_recht_op_vriendenkorting,
    vriendenkorting_coupon,
)

logger = logging.getLogger(__name__)

from backend.services.light import (  # noqa: E402
    LIGHT_MAX_ARTIKELEN, PLAN_LIGHT, PLAN_PRO, actieve_artikelen, plan_uit_stripe,
)

router = APIRouter(prefix="/api/billing", tags=["billing"])

stripe.api_key = settings.stripe_secret_key
# Zonder eigen limiet wacht stripe-python tot 80 seconden per poging en probeert
# het daarna nóg eens. Dat is langer dan de proxy vóór de app accepteert, dus een
# trage of geblokkeerde verbinding naar Stripe kwam bij de gebruiker aan als een
# kale 502-pagina in plaats van een uitleg. Nu geven we binnen 20 seconden op.
stripe.max_network_retries = 0
try:
    try:
        from stripe import http_client as _stripe_http  # stripe 10.x
    except ImportError:
        from stripe import _http_client as _stripe_http  # stripe 12.x+
    stripe.default_http_client = _stripe_http.new_default_http_client(timeout=20)
except Exception:  # pragma: no cover - afhankelijk van de stripe-versie
    logger.warning("Kon geen timeout op de Stripe-client zetten")


# De excuus-actie na de betaalstoring. De code hoeft niemand te typen: de app
# past hem zelf toe zolang hij in Stripe actief en niet verlopen is. Loopt hij af,
# dan verdwijnt de korting van de betaalpagina en uit de app zonder dat er iets
# aangepast hoeft te worden.
PROMO_CODE = "OMNIVALEUR25"

# De actie verandert vrijwel nooit, maar de statuscontrole draait bij elke
# schermverversing. Zonder deze kortstondige onthouding zou elke gebruiker elke
# keer een aanroep naar Stripe uitlokken, en dat is precies het soort wachten dat
# de hele app eerder liet vastlopen.
_PROMO_CACHE_TTL = 300
_promo_cache: tuple[float, dict | None] | None = None


def find_active_promo() -> dict | None:
    """De actieve actiecode uit Stripe, of None. Nooit hard falen: een storing bij
    het ophalen van een korting mag het afrekenen niet blokkeren."""
    global _promo_cache

    if not settings.stripe_secret_key:
        return None
    import time as _time

    if _promo_cache and _promo_cache[0] > _time.monotonic():
        return _promo_cache[1]
    try:
        codes = stripe.PromotionCode.list(code=PROMO_CODE, active=True, limit=1)
    except Exception:
        logger.exception("Kon de actiecode niet ophalen")
        return None
    if not codes.data:
        # Ook "er is geen actie" is het onthouden waard: anders vraagt de app het
        # na de actie bij elke verversing opnieuw aan Stripe.
        _promo_cache = (_time.monotonic() + _PROMO_CACHE_TTL, None)
        return None
    # Twee vormen mogelijk: oudere API-versies zetten de coupon uitgeklapt onder
    # "coupon", nieuwere alleen het nummer onder "promotion". Beide moeten werken,
    # want Stripe verhoogt die versie zonder dat wij iets aanpassen.
    import json

    promo = json.loads(str(codes.data[0]))
    coupon = promo.get("coupon")
    if not isinstance(coupon, dict):
        coupon_id = (promo.get("promotion") or {}).get("coupon") or coupon
        try:
            coupon = json.loads(str(stripe.Coupon.retrieve(coupon_id))) if coupon_id else {}
        except Exception:
            logger.exception("Kon de coupon achter de actiecode niet ophalen")
            return None
    result = {
        "id": promo["id"],
        "code": promo["code"],
        "percent_off": coupon.get("percent_off"),
        "expires_at": promo.get("expires_at"),
    }
    _promo_cache = (_time.monotonic() + _PROMO_CACHE_TTL, result)
    return result


PROEFDAGEN_STANDAARD = 7
PROEFDAGEN_VRIEND = 14


def proefdagen_voor(user_id: str) -> int:
    """14 dagen voor wie via de link van een klant (een vriend) binnenkwam, anders 7.
    Creatorcodes blijven 7. Bij twijfel of een fout in de opzoeking: 7, zodat een
    storing nooit het aanmelden breekt."""
    try:
        from backend.database import execute_with_retry
        from backend.services.referral_codes import eigenaar_van_code
        db = get_db()
        rij = execute_with_retry(db.table("referrals").select("code").eq("user_id", user_id).limit(1))
        data = rij.data or []
        if not data:
            return PROEFDAGEN_STANDAARD
        code = eigenaar_van_code(data[0].get("code"))
        if code and code.get("kind") == "user" and code.get("owner_user_id") != user_id:
            return PROEFDAGEN_VRIEND
    except Exception:
        logger.exception("Kon proefdagen niet bepalen voor %s", user_id)
    return PROEFDAGEN_STANDAARD


def _get_or_create_subscription(user_id: str) -> dict:
    db = get_db()
    result = db.table("subscriptions").select("*").eq("user_id", user_id).execute()
    if result.data:
        return result.data[0]
    from datetime import datetime, timedelta, timezone
    trial_ends_at = (datetime.now(timezone.utc) + timedelta(days=proefdagen_voor(user_id))).isoformat()
    try:
        new_sub = db.table("subscriptions").insert({
            "user_id": user_id,
            "status": "trialing",
            "plan": "pro",
            "trial_ends_at": trial_ends_at,
        }).execute()
        return new_sub.data[0]
    except Exception:
        # Niet stil wegslikken: precies deze except verborg maandenlang dat RLS
        # alle inserts weigerde. De gebruiker zag een keurige proefperiode, maar
        # er stond niets in de database en expire_trials zag hem dus nooit.
        logger.exception(f"Kon geen abonnementsrij aanmaken voor {user_id}")
        return {"user_id": user_id, "status": "trialing", "plan": "pro", "trial_ends_at": trial_ends_at}


_VOORUITBLIK_CACHE: dict = {}
_VOORUITBLIK_SEC = 600


@router.get("/plan-vooruitblik")
async def plan_vooruitblik(user=Depends(get_current_user_full)):
    """Wat er per 1 januari voor deze klant verandert (melding in het dashboard).

    Rekent alleen uit en wijzigt niets. Bewust los van /status: dat wordt bij elk
    scherm gevraagd, en het tellen van actieve artikelen is bij grote accounts duur.
    Het antwoord wordt 10 minuten onthouden. Faalt het tellen, dan krijgt de klant
    geen persoonlijke regel (soort 'onbekend') in plaats van een gok.
    """
    import time
    from backend.services.plannen import vooruitblik
    if _is_owner_email(user.email):
        return {"soort": "zelfde", "volgend": "ultra", "aantal": None}
    nu = time.time()
    hit = _VOORUITBLIK_CACHE.get(user.id)
    if hit and nu - hit[0] < _VOORUITBLIK_SEC:
        return hit[1]
    try:
        sub = _get_or_create_subscription(user.id)
        plan = sub.get("plan") or PLAN_PRO
        aantal = len(await asyncio.to_thread(actieve_artikelen, get_db(), user.id))
        antwoord = {**vooruitblik(plan, aantal), "aantal": aantal, "huidig": plan}
    except Exception:
        logger.exception("Kon de plan-vooruitblik van %s niet bepalen", user.id)
        return {"soort": "onbekend", "aantal": None}
    _VOORUITBLIK_CACHE[user.id] = (nu, antwoord)
    return antwoord


@router.get("/status")
async def billing_status(user=Depends(get_current_user_full)):
    user_id = user.id
    if _is_owner_email(user.email):
        return {
            "status": "active",
            "plan": "ultra",
            "trial_ends_at": None,
            "current_period_end": None,
            "stripe_subscription_id": None,
            "access_allowed": True,
            "grace_ends_at": None,
            "grace_days_left": None,
            "is_owner": True,
        }
    try:
        sub = _get_or_create_subscription(user_id)
        access = evaluate_access(sub)
        status = sub["status"]
        # Valt de toegang dicht terwijl er een SEPA-incasso loopt, dan zetten we de
        # rij zelf op 'payment_processing' zodat de app de rustige melding toont in
        # plaats van het slot, ook als de Stripe-webhook nog niet is aangekomen.
        if not access["allowed"] and sub.get("stripe_subscription_id"):
            from backend.services.billing import _subscription_awaiting_incasso
            if await asyncio.to_thread(_subscription_awaiting_incasso, sub["stripe_subscription_id"]):
                status = "payment_processing"
                access = {"allowed": True, "grace_ends_at": None, "grace_days_left": None}
                try:
                    get_db().table("subscriptions").update({
                        "status": "payment_processing", "updated_at": _now(),
                    }).eq("user_id", user_id).execute()
                    invalidate_access_cache(user_id)
                except Exception:
                    logger.exception("Kon status payment_processing niet opslaan voor %s", user_id)
        plan = sub.get("plan") or PLAN_PRO
        actieve_items = None
        if plan == PLAN_LIGHT:
            try:
                actieve_items = len(await asyncio.to_thread(actieve_artikelen, get_db(), user_id))
            except Exception:
                logger.exception("Kon de actieve artikelen van %s niet tellen", user_id)
        return {
            "status": status,
            "plan": plan,
            # Het dashboard toont de keuze tussen Light en Pro alleen als Light
            # echt kan worden afgerekend, en de teller alleen bij een Light-klant.
            "light_available": bool(settings.stripe_price_id_light),
            # Plus, Ultra en jaarbetaling: alleen zichtbaar als de schakelaar aan staat
            # en de prijzen echt in Stripe staan. Anders is het dashboard ongewijzigd.
            "new_plans": bool(settings.nieuwe_plannen_aan and settings.stripe_price_id_plus
                              and settings.stripe_price_id_ultra),
            "light_max_items": LIGHT_MAX_ARTIKELEN,
            "active_items": actieve_items,
            "trial_ends_at": sub.get("trial_ends_at"),
            "current_period_end": sub.get("current_period_end"),
            "stripe_subscription_id": sub.get("stripe_subscription_id"),
            # The app shows a countdown instead of a flat "expired": access is
            # still on for a few days, and saying so is what creates the urgency.
            "access_allowed": access["allowed"],
            "grace_ends_at": access["grace_ends_at"],
            "grace_days_left": access["grace_days_left"],
            # De actiekorting hoort in de app te staan, niet in een mail: een mail
            # met een kortingscode erin belandt bij Gmail in spam. Via een aparte
            # draad, want de Stripe-client wacht blokkerend op antwoord en zou
            # anders de hele app laten stilstaan zolang die aanroep loopt.
            "promo": await asyncio.to_thread(find_active_promo),
            # Door een vriend uitgenodigd en nog niet betaald: de eerste maand is
            # half geld. Hier zodat het scherm dat kan tonen op het moment dat het
            # telt, namelijk vlak voor het betalen. Het antwoord wordt vijf
            # minuten onthouden, anders zou elke schermverversing een extra vraag
            # aan de database zijn.
            "referral_discount": (
                {"percent_off": VRIENDENKORTING_PROCENT}
                if status not in ("active", "payment_processing")
                and await asyncio.to_thread(heeft_recht_op_vriendenkorting, user_id)
                else None
            ),
        }
    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f"billing_status error for {user_id}: {e}")
        # Return trialing so the user isn't blocked if DB lookup fails
        return {"status": "trialing", "plan": "pro", "trial_ends_at": None, "current_period_end": None,
                "access_allowed": True, "grace_ends_at": None, "grace_days_left": None}


# Welke Stripe-statussen tellen als "loopt al". incomplete hoort erbij: dat is een
# betaling die nog onderweg is (SEPA-incasso duurt dagen), en juist in dat gat
# klikte de klant nog eens op de knop.
_LOPENDE_STATUSSEN = {"active", "trialing", "past_due", "unpaid", "incomplete"}


def _levende_klant(customer_id: str | None) -> str | None:
    """Het klantnummer als die klant bij Stripe nog bestaat, anders None.

    Verwijdert iemand een klant in het Stripe-dashboard (opruimen na een proef),
    dan bewaart onze tabel het dode nummer en weigerde Stripe elke afrekening
    met "No such customer". Gemeten 01-10-2026 op het eigen testaccount van de
    eigenaar. Alleen een bevestigd verwijderde of onbekende klant telt als weg;
    kan Stripe het niet zeggen, dan blijft het nummer staan.
    """
    if not customer_id:
        return None
    try:
        klant = stripe.Customer.retrieve(customer_id)
    except Exception as e:
        if "No such customer" in str(e) or getattr(e, "code", None) == "resource_missing":
            logger.warning("Klant %s bestaat niet meer bij Stripe, er komt een nieuwe", customer_id)
            return None
        return customer_id
    gewist = klant.get("deleted") if isinstance(klant, dict) else getattr(klant, "deleted", False)
    if gewist:
        logger.warning("Klant %s is bij Stripe verwijderd, er komt een nieuwe", customer_id)
        return None
    return customer_id


def bestaand_abonnement(customer_id: str | None) -> str | None:
    """Het id van een al lopend abonnement van deze klant, of None.

    Bewust bij Stripe navragen en niet in onze eigen tabel kijken: die kent maar
    één abonnementsnummer per gebruiker en wordt pas door de webhook bijgewerkt.
    Precies in de uren tussen betalen en de webhook zag onze database dus nog
    niets, terwijl er bij Stripe al een abonnement liep.
    """
    if not customer_id:
        return None
    try:
        bestaand = stripe.Subscription.list(customer=customer_id, status="all", limit=100)
    except Exception:
        # Kan Stripe het niet zeggen, dan blokkeren we het afrekenen niet: iemand
        # die nog niets heeft mag nooit stranden op een storing bij het navragen.
        logger.exception("Kon bestaande abonnementen niet ophalen voor %s", customer_id)
        return None
    for sub in (bestaand.data or []):
        status = sub.get("status") if isinstance(sub, dict) else getattr(sub, "status", None)
        if status in _LOPENDE_STATUSSEN:
            sub_id = sub.get("id") if isinstance(sub, dict) else getattr(sub, "id", None)
            return sub_id
    return None


def _maak_afrekensessie(session_args: dict):
    """19,99 is de prijs exclusief btw: Stripe rekent de btw er bovenop.

    Lukt de belastingberekening niet (registratie of adres ontbreekt), dan gaat
    het afrekenen door zonder btw in plaats van de klant te weigeren.
    """
    met_btw = dict(
        session_args,
        automatic_tax={"enabled": True},
        customer_update={"address": "auto", "name": "auto"},
        billing_address_collection="required",
    )
    try:
        return stripe.checkout.Session.create(**met_btw)
    except Exception:
        logger.exception("Afrekenen met automatische btw mislukt, opnieuw zonder btw")
        return stripe.checkout.Session.create(**session_args)


def _prijs_voor_plan(plan: str | None, interval: str | None = None) -> tuple[str, str]:
    """(plan, Stripe-prijsnummer). Onbekend of niet ingesteld Light geeft een fout,
    nooit stilletjes Pro: wie Light koos mag niet €19,99 betalen. Plus, Ultra en
    jaarbetaling kunnen pas gekozen worden als de nieuwe plannen aan staan."""
    from backend.services.plannen import keuze_beschikbaar
    plan = (plan or "").lower()
    jaar = (interval or "").lower() in ("year", "yearly", "jaar")
    if plan in ("plus", "ultra") or jaar:
        prijs = keuze_beschikbaar(plan or PLAN_PRO, jaar)
        if not prijs:
            raise HTTPException(status_code=503, detail="This plan is not available yet")
        return plan or PLAN_PRO, prijs
    if plan == PLAN_LIGHT:
        if not settings.stripe_price_id_light:
            raise HTTPException(status_code=503, detail="Omnivaleur Light is not available yet")
        return PLAN_LIGHT, settings.stripe_price_id_light
    return PLAN_PRO, settings.stripe_price_id


@router.post("/checkout")
def create_checkout(user=Depends(get_current_user_full), body: dict = None):
    if not settings.stripe_secret_key or not settings.stripe_price_id:
        raise HTTPException(status_code=503, detail="Stripe is not configured")
    plan, prijs_id = _prijs_voor_plan((body or {}).get("plan"), (body or {}).get("interval"))

    user_id = user.id
    db = get_db()
    sub = _get_or_create_subscription(user_id)

    # Get or create Stripe customer.
    # Het e-mailadres komt uit het al gevalideerde token. De vorige versie vroeg
    # het op via auth.admin.get_user_by_id, en die admin-route weigert ("User not
    # allowed") zodra de server met een gewone sleutel praat in plaats van de
    # service-role sleutel. Gevolg: iedere eerste betaalpoging klapte er hier op
    # stuk, nog voordat Stripe in zicht kwam.
    customer_id = _levende_klant(sub.get("stripe_customer_id"))

    # NOOIT TWEE ABONNEMENTEN OP DEZELFDE KLANT.
    #
    # Er zat geen enkele rem op deze knop. Wie al betaalde en nog eens op
    # "Activate Pro" drukte, kreeg een tweede abonnement bij dezelfde klant —
    # en dus elke maand twee keer 19,99 van dezelfde rekening. Onze eigen tabel
    # onthoudt maar één nummer, dus het eerste abonnement liep onzichtbaar door.
    # Gemeten geval 24-08-2026 (zilverwebsite.nl): twee abonnementen binnen drie
    # uur, twee SEPA-machtigingen op dezelfde rekening, MRR 39,98 in plaats van
    # 19,99. Ontdekt doordat de klant het zelf meldde, niet door ons.
    #
    # Loopt er al een, dan sturen we hem naar het klantportaal in plaats van naar
    # een nieuwe betaalpagina: daar kan hij wél doen wat hij waarschijnlijk wilde
    # (betaalgegevens wijzigen, opzeggen, factuur bekijken).
    lopend = bestaand_abonnement(customer_id)
    if lopend:
        logger.info("Checkout geweigerd voor %s: abonnement %s loopt al", user_id, lopend)
        try:
            portal = stripe.billing_portal.Session.create(
                customer=customer_id,
                return_url=f"{settings.app_url}/app.html",
            )
            portal_url = portal.url if not isinstance(portal, dict) else portal.get("url")
        except Exception:
            logger.exception("Kon het klantportaal niet openen voor %s", user_id)
            portal_url = None
        return {
            "already_subscribed": True,
            "url": portal_url,
            "detail": "Je hebt al een lopend abonnement.",
        }

    # De proefperiode loopt al vanaf de eerste login; hier nog eens 7 dagen
    # meegeven zou hem verdubbelen voor wie halverwege upgradet. Stripe wil een
    # trial_end van minimaal 48 uur vooruit — zit iemand daaronder, dan start
    # het abonnement meteen.
    subscription_data = {"metadata": {"user_id": user_id, "plan": plan}}
    trial_end = _trial_end_ts(sub.get("trial_ends_at"))
    if trial_end:
        subscription_data["trial_end"] = trial_end

    # Geen expliciete payment_method_types: iDEAL en Bancontact zijn in
    # mode=subscription alleen toegestaan als sepa_debit in het Stripe-dashboard
    # aan staat, en zolang dat niet zo is weigerde Stripe ELKE checkout — niemand
    # kon dus betalen. Stripe kiest nu automatisch de methodes die op het account
    # actief zijn; zet je SEPA Direct Debit aan, dan verschijnt iDEAL er zelf bij.
    try:
        if not customer_id:
            email = getattr(user, "email", None)
            customer = stripe.Customer.create(email=email, metadata={"user_id": user_id})
            customer_id = customer.id
            try:
                db.table("subscriptions").update({"stripe_customer_id": customer_id}).eq("user_id", user_id).execute()
            except Exception:
                # Opslaan mislukt (bv. RLS) mag het afrekenen niet tegenhouden; de
                # webhook koppelt de klant later alsnog aan de gebruiker.
                logger.exception(f"Kon stripe_customer_id niet opslaan voor {user_id}")

        session_args = dict(
            customer=customer_id,
            line_items=[{"price": prijs_id, "quantity": 1}],
            mode="subscription",
            success_url=f"{settings.app_url}/app.html?billing=success",
            cancel_url=f"{settings.app_url}/app.html?billing=cancel",
            subscription_data=subscription_data,
            metadata={"user_id": user_id, "plan": plan},
        )
        promo = find_active_promo()
        # Is deze klant door een vriend binnengebracht, dan is de eerste maand
        # half geld. Dat is de afspraak die in de uitnodiging staat, dus hij moet
        # hier zonder code en zonder handwerk gebeuren.
        vriendenkorting = vriendenkorting_coupon() if heeft_recht_op_vriendenkorting(user_id) else None
        if vriendenkorting and ((promo or {}).get("percent_off") or 0) <= VRIENDENKORTING_PROCENT:
            # Stripe staat maar één korting per afrekening toe. De hoogste wint,
            # anders zou iemand met een uitnodiging slechter af zijn dan zonder.
            session_args["discounts"] = [{"coupon": vriendenkorting}]
        elif promo:
            # Korting meteen toepassen in plaats van hem laten typen: elke letter
            # die iemand moet overtypen is een reden om af te haken. Stripe staat
            # een vast kortingsveld en een invulvakje niet samen toe, dus de keuze
            # valt op de variant zonder handwerk.
            session_args["discounts"] = [{"promotion_code": promo["id"]}]
        else:
            session_args["allow_promotion_codes"] = True
        try:
            session = _maak_afrekensessie(session_args)
        except Exception:
            if "discounts" not in session_args:
                raise
            # De korting mag nooit de reden zijn dat iemand niet kan betalen. Raakt
            # de actie onderweg op of verloopt hij tussen twee kliks, dan gaat het
            # afrekenen door zonder korting in plaats van te weigeren.
            logger.exception("Afrekenen met korting mislukt, opnieuw zonder korting")
            session_args.pop("discounts")
            session_args["allow_promotion_codes"] = True
            session = _maak_afrekensessie(session_args)
    except Exception as e:
        # Elke fout, niet alleen die van Stripe: een onverwachte crash gaf een
        # kale 500 waar de app niets zinnigs over kon zeggen.
        logger.exception(f"Checkout mislukt voor {user_id}")
        detail = getattr(e, "user_message", None) or f"{type(e).__name__}: {e}"
        # Bewust geen 502: Cloudflare vervangt de inhoud van een 502 door zijn
        # eigen storingspagina, waardoor de gebruiker de uitleg nooit zag.
        raise HTTPException(status_code=400, detail=detail)
    return {"url": session.url}


@router.get("/invoices")
async def list_invoices(user_id: str = Depends(get_current_user)):
    if not settings.stripe_secret_key:
        return {"invoices": [], "payment_method": None}

    sub = _get_or_create_subscription(user_id)
    customer_id = sub.get("stripe_customer_id")
    if not customer_id:
        return {"invoices": [], "payment_method": None}

    invoices = stripe.Invoice.list(customer=customer_id, limit=24)
    invoice_list = [{
        "id": inv["id"],
        "number": inv.get("number"),
        "status": inv["status"],
        "amount_paid": inv["amount_paid"] / 100,
        "currency": inv["currency"].upper(),
        "created": _ts(inv["created"]),
        "pdf_url": inv.get("invoice_pdf"),
        "hosted_url": inv.get("hosted_invoice_url"),
    } for inv in invoices.data]

    payment_method = None
    pm_id = None
    try:
        customer = stripe.Customer.retrieve(customer_id)
        pm_id = customer.get("invoice_settings", {}).get("default_payment_method")
    except Exception:
        pass
    if pm_id:
        try:
            pm = stripe.PaymentMethod.retrieve(pm_id)
            if pm["type"] == "card":
                payment_method = {"type": "card", "brand": pm["card"]["brand"], "last4": pm["card"]["last4"]}
            elif pm["type"] == "ideal":
                payment_method = {"type": "ideal", "bank": pm.get("ideal", {}).get("bank")}
            elif pm["type"] == "bancontact":
                payment_method = {"type": "bancontact"}
        except Exception:
            pass

    return {"invoices": invoice_list, "payment_method": payment_method}


@router.post("/upgrade")
def upgrade_to_pro(user=Depends(get_current_user_full)):
    """Van Light naar Pro op hetzelfde abonnement, zonder tweede abonnement.

    Lukt het wisselen niet (Stripe weigert, geen lopend abonnement), dan gaat de
    klant naar het klantportaal in plaats van een fout te zien.
    """
    if not settings.stripe_secret_key or not settings.stripe_price_id:
        raise HTTPException(status_code=503, detail="Stripe is not configured")
    sub = _get_or_create_subscription(user.id)
    sub_id = sub.get("stripe_subscription_id")
    if not sub_id:
        raise HTTPException(status_code=400, detail="No active subscription found")
    try:
        stripe_sub = stripe.Subscription.retrieve(sub_id)
        regels = (stripe_sub.get("items") or {}).get("data") or []
        if not regels:
            raise RuntimeError("abonnement zonder regels")
        stripe.Subscription.modify(
            sub_id,
            items=[{"id": regels[0]["id"], "price": settings.stripe_price_id}],
            # Het verschil meteen factureren, niet pas bij de volgende verlenging: wie
            # kort na de upgrade opzegt (05-12-2026, 76 artikelen op Light betaald)
            # betaalde anders nooit het verschil tussen Light en Pro.
            proration_behavior="always_invoice",
            metadata={"user_id": user.id, "plan": PLAN_PRO},
        )
        get_db().table("subscriptions").update({"plan": PLAN_PRO, "updated_at": _now()}).eq("user_id", user.id).execute()
        invalidate_access_cache(user.id)
        return {"upgraded": True}
    except Exception:
        logger.exception("Upgrade naar Pro mislukt voor %s, door naar het klantportaal", user.id)
        try:
            portal = stripe.billing_portal.Session.create(
                customer=sub.get("stripe_customer_id"),
                return_url=f"{settings.app_url}/app.html",
            )
            return {"upgraded": False, "url": portal.url if not isinstance(portal, dict) else portal.get("url")}
        except Exception:
            raise HTTPException(status_code=400, detail="Could not switch plans. Please use Manage subscription.")


@router.post("/wijzig-plan")
def wijzig_plan(user=Depends(get_current_user_full), body: dict = None):
    """Hoger plan of jaarbetaling op hetzelfde abonnement: de klant betaalt het verschil.

    Stripe verrekent wat nog over is van de oude prijs en rekent de nieuwe meteen af
    (proration always_invoice). Alleen omhoog; omlaag of terug naar maand gaat via het
    klantportaal. Pas bruikbaar als de nieuwe plannen aan staan.
    """
    from backend.services.plannen import keuze_beschikbaar, plan_en_jaar, wissel_toegestaan
    if not settings.stripe_secret_key:
        raise HTTPException(status_code=503, detail="Stripe is not configured")
    plan = ((body or {}).get("plan") or "").lower()
    jaar = ((body or {}).get("interval") or "").lower() in ("year", "yearly", "jaar")
    doel_prijs = keuze_beschikbaar(plan, jaar)
    if not doel_prijs:
        raise HTTPException(status_code=503, detail="This plan is not available yet")
    sub = _get_or_create_subscription(user.id)
    sub_id = sub.get("stripe_subscription_id")
    if not sub_id:
        raise HTTPException(status_code=400, detail="No active subscription found")
    try:
        stripe_sub = stripe.Subscription.retrieve(sub_id)
        # Server-SDK 10.x geeft een dict, nieuwere SDK's een object zonder .get.
        stripe_sub = stripe_sub.to_dict() if hasattr(stripe_sub, "to_dict") else stripe_sub
        regels = (stripe_sub.get("items") or {}).get("data") or []
        if not regels or stripe_sub.get("status") not in ("active", "trialing"):
            raise HTTPException(status_code=400, detail="No active subscription found")
        prijs = regels[0].get("price") or {}
        huidig = plan_en_jaar(prijs.get("id") if isinstance(prijs, dict) else getattr(prijs, "id", None))
        if not wissel_toegestaan(huidig, (plan, jaar)):
            raise HTTPException(status_code=400, detail="Use Manage subscription to make this change")
        stripe.Subscription.modify(
            sub_id,
            items=[{"id": regels[0]["id"], "price": doel_prijs}],
            proration_behavior="always_invoice",
            metadata={"user_id": user.id, "plan": plan},
        )
        get_db().table("subscriptions").update({"plan": plan, "updated_at": _now()}).eq("user_id", user.id).execute()
        invalidate_access_cache(user.id)
        return {"changed": True, "plan": plan, "interval": "year" if jaar else "month"}
    except HTTPException:
        raise
    except Exception:
        logger.exception("Planwissel mislukt voor %s", user.id)
        raise HTTPException(status_code=400, detail="Could not switch plans. Please use Manage subscription.")


@router.post("/portal")
async def customer_portal(user_id: str = Depends(get_current_user)):
    if not settings.stripe_secret_key:
        raise HTTPException(status_code=503, detail="Stripe is not configured")

    sub = _get_or_create_subscription(user_id)
    customer_id = sub.get("stripe_customer_id")
    if not customer_id:
        raise HTTPException(status_code=400, detail="No active subscription found")

    args = {"customer": customer_id, "return_url": f"{settings.app_url}/app.html"}
    instelling = opzeggen.portaal_zonder_opzeggen()
    if instelling:
        args["configuration"] = instelling
    session = stripe.billing_portal.Session.create(**args)
    return {"url": session.url}


def _abonnement_van(user_id: str) -> str:
    sub_id = _get_or_create_subscription(user_id).get("stripe_subscription_id")
    if not sub_id or not settings.stripe_secret_key:
        raise HTTPException(status_code=404, detail="No active subscription found")
    return sub_id


def _meld_daniel(onderwerp: str, tekst: str) -> None:
    try:
        from backend.services.email import send_email
        send_email(onderwerp, tekst, to="daniel@omnivaleur.nl")
    except Exception:  # noqa: BLE001 — een mail mag opzeggen of blijven niet tegenhouden
        logger.exception("Melding over opzeggen niet verstuurd")


def _stripe_stap(stap, *args):
    try:
        return stap(*args)
    except stripe.StripeError:
        logger.exception("Opzeggen: Stripe weigerde")
        raise HTTPException(
            status_code=502,
            detail="That did not work just now. Please try again, or email daniel@omnivaleur.nl.")


@router.get("/opzeggen")
def opzeg_stand(user_id: str = Depends(get_current_user)):
    sub = _get_or_create_subscription(user_id)
    if not sub.get("stripe_subscription_id") or not settings.stripe_secret_key:
        return {"kan": False, "opgezegd": False, "einddatum": None}
    stand = _stripe_stap(opzeggen.stand, sub["stripe_subscription_id"])
    try:
        stand["online"] = (get_db().table("listings")
                           .select("id,items!inner(user_id)", count="exact")
                           .eq("items.user_id", user_id).eq("status", "active")
                           .limit(1).execute().count or 0)
    except Exception:  # noqa: BLE001 — het getal is extra, opzeggen niet
        logger.warning("Opzeggen: actieve advertenties niet geteld")
    return stand


@router.post("/opzeggen/aanbod")
def opzeg_aanbod(user_id: str = Depends(get_current_user), body: dict = None):
    """Welk aanbod hoort bij deze reden (neem=false), of zet het aan (neem=true)."""
    sub_id = _abonnement_van(user_id)
    reden = str((body or {}).get("reden") or "")
    if reden not in opzeggen.REDENEN:
        raise HTTPException(status_code=400, detail="Choose a reason")
    if not (body or {}).get("neem"):
        return {"aanbod": _stripe_stap(
            lambda: opzeggen.aanbod_voor(opzeggen._abonnement(sub_id), reden))}
    try:
        soort = _stripe_stap(opzeggen.neem_aanbod, sub_id, reden)
    except ValueError:
        raise HTTPException(status_code=409, detail="This offer is no longer available")
    _meld_daniel(f"Bleef na opzegpoging: {user_id} ({reden})",
                 f"Aanbod genomen: {soort}\nReden: {reden}\n"
                 f"{str((body or {}).get('toelichting') or '')[:1500]}\n")
    return {"aanbod": soort, "genomen": True}


@router.post("/opzeggen/bevestig")
def opzeg_bevestig(user=Depends(get_current_user_full), body: dict = None):
    sub_id = _abonnement_van(user.id)
    body = body or {}
    reden = str(body.get("reden") or "anders")
    if reden not in opzeggen.REDENEN:
        reden = "anders"
    antwoorden = [(vraag, str(body.get(sleutel) or "").strip()[:1500]) for sleutel, vraag in (
        ("toelichting", "Wat speelde er"), ("beter", "Wat hadden we beter moeten doen"),
        ("overstap", "Waarheen"), ("terug", "Komt misschien terug"))]
    tekst = "\n".join(f"{v}: {a}" for v, a in antwoorden if a)
    einddatum = _stripe_stap(opzeggen.zeg_op, sub_id, reden, tekst)
    _meld_daniel(
        f"Opzegging: {getattr(user, 'email', user.id)} ({reden})",
        f"{getattr(user, 'email', user.id)} heeft opgezegd in het dashboard.\n"
        f"Toegang tot: {einddatum}\nReden: {reden}\n{tekst or 'Geen toelichting.'}\n")
    return {"einddatum": einddatum}


@router.post("/opzeggen/terug")
def opzeg_terug(user_id: str = Depends(get_current_user)):
    _stripe_stap(opzeggen.draai_terug, _abonnement_van(user_id))
    return {"ok": True}


@router.post("/admin/btw")
def btw_bovenop(apply: bool = False, user=Depends(get_current_user_full)):
    """Btw bovenop de 19,99 voor bestaande betalende klanten. Owner-only.

    Zonder apply=true verandert er niets: je krijgt de proefberekening van
    Stripe (moet 19,99 + 4,20 = 24,19 zijn) en per abonnement wat er zou
    gebeuren. Met apply=true gaat automatische btw aan, alleen bij klanten met
    een land in hun Stripe-adres; zonder adres kan Stripe niet rekenen en zou de
    volgende factuur mislukken, dus die slaan we over en melden we.
    """
    if not _is_owner_email(user.email):
        raise HTTPException(status_code=403, detail="Not allowed")
    proef = stripe.Invoice.create_preview(
        customer_details={"address": {"country": "NL", "postal_code": "4614RG"}},
        subscription_details={"items": [{"price": settings.stripe_price_id, "quantity": 1}]},
        automatic_tax={"enabled": True},
    )
    resultaat = {
        "proef_subtotaal": proef.subtotal / 100,
        "proef_btw": (proef.total - proef.total_excluding_tax) / 100,
        "proef_totaal": proef.total / 100,
        "abonnementen": [],
    }
    for sub in stripe.Subscription.list(status="all", limit=100, expand=["data.customer"]).auto_paging_iter():
        if sub.status not in ("active", "trialing", "past_due"):
            continue
        klant = sub.customer
        adres = getattr(klant, "address", None)
        land = getattr(adres, "country", None) if adres else None
        aan = bool((sub.get("automatic_tax") or {}).get("enabled"))
        rij = {"sub": sub.id, "email": getattr(klant, "email", None), "status": sub.status,
               "adres_land": land, "btw_stond_aan": aan, "actie": "overgeslagen, geen adres"}
        if aan:
            rij["actie"] = "stond al aan"
        elif land:
            rij["actie"] = "wordt omgezet" if not apply else "omgezet"
            if apply:
                stripe.Subscription.modify(sub.id, automatic_tax={"enabled": True})
        resultaat["abonnementen"].append(rij)
    return resultaat


@router.post("/admin/comp-account")
def comp_account(email: str, user=Depends(get_current_user_full)):
    """Grants a free-forever account to the given email. Owner-only."""
    if not _is_owner_email(user.email):
        raise HTTPException(status_code=403, detail="Not allowed")

    db = get_db()
    target = None
    page = 1
    while True:
        result = get_admin_db().auth.admin.list_users(page=page, per_page=200)
        if not result:
            break
        target = next((u for u in result if u.email and u.email.lower() == email.lower()), None)
        if target or len(result) < 200:
            break
        page += 1

    if not target:
        raise HTTPException(status_code=404, detail="No account found with that email address — ask them to sign up first")

    _get_or_create_subscription(target.id)
    # Bewust 'trialing' met een datum ver vooruit in plaats van 'active': status
    # 'active' zonder Stripe-abonnement wordt sinds de dichtgezette gratis-toegang
    # juist geweigerd, en dan gaf deze knop het tegenovergestelde van wat hij belooft.
    db.table("subscriptions").update({
        "status": "trialing",
        "plan": "pro",
        "trial_ends_at": "2099-01-01T00:00:00+00:00",
    }).eq("user_id", target.id).execute()
    invalidate_access_cache(target.id)

    return {"ok": True, "user_id": target.id, "email": target.email}


@router.post("/admin/announcement")
def send_announcement(dry_run: bool = True, emails: str = "", soort: str = "light",
                      user=Depends(get_current_user_full)):
    """Eenmalige mail aan iedereen zonder lopend abonnement. Standaard een
    proefronde die alleen vertelt wie hem zou krijgen; pas met dry_run=false gaat
    hij echt weg. Eigenaar-only.

    soort="light": de Omnivaleur Light-mail (standaard). Wie hem al kreeg wordt
    overgeslagen, dus een tweede druk op de knop mailt niemand dubbel.
    soort="checkout": de oude 'afrekenen werkt weer'-mail, alleen nog per hand.

    `emails` is een handmatige lijst adressen. Blijft het veld leeg, dan bouwt de
    server de lijst zelf (heeft de service-role sleutel van Supabase nodig)."""
    if not _is_owner_email(user.email):
        raise HTTPException(status_code=403, detail="Not allowed")

    from backend.services import announcement as ann
    from backend.services.billing import CONTACT_EMAIL
    from backend.services.email import html_met_open_pixel, send_email_checked

    light = soort != "checkout"
    subject, body = (ann.LIGHT_SUBJECT, ann.LIGHT_BODY) if light else (ann.SUBJECT, ann.BODY)

    if emails.strip():
        recipients = ann.parse_email_list(emails)
        if not recipients:
            raise HTTPException(status_code=400, detail="No valid email address in that list")
    else:
        try:
            recipients = ann.collect_light_recipients() if light else ann.collect_recipients()
        except Exception as e:
            logger.exception("Kon de ontvangerslijst niet ophalen")
            raise HTTPException(
                status_code=503,
                detail=(
                    f"Ontvangers ophalen mislukt: {type(e).__name__}: {e}. "
                    "Plak de adressen zelf, of zet de service-role sleutel van Supabase op Railway."
                ),
            )

    overgeslagen: list[str] = []
    if light:
        try:
            klaar = ann.al_verstuurd(recipients)
        except Exception:
            # Zonder de verzendlijst weten we niet wie hem al had: liever niets
            # versturen dan mensen dubbel mailen.
            logger.exception("Kon niet nagaan wie de Light-mail al kreeg")
            raise HTTPException(status_code=503, detail="Could not check who already received this mail. Nothing was sent.")
        overgeslagen = [e for e in recipients if e in klaar]
        recipients = [e for e in recipients if e not in klaar]

    if dry_run:
        return {"dry_run": True, "count": len(recipients), "recipients": recipients,
                "already_sent": len(overgeslagen)}

    sent, failed, niet_vastgelegd = [], [], []
    for email in recipients:
        try:
            rid = send_email_checked(subject, body, to=email, reply_to=CONTACT_EMAIL,
                                     html=html_met_open_pixel(email, body, ann.pixel_laag(soort)))
            sent.append(email)
            if light and not ann.markeer_verstuurd(email, rid):
                niet_vastgelegd.append(email)
        except Exception as e:
            # Eén geweigerd adres mag de rest van de verzending niet stoppen.
            logger.exception(f"Aankondiging mislukt voor {email}")
            failed.append({"email": email, "error": f"{type(e).__name__}: {e}"})
    logger.info(f"Aankondiging ({soort}) verstuurd naar {len(sent)}, mislukt {len(failed)}")
    return {"dry_run": False, "sent": len(sent), "failed": failed, "recipients": sent,
            "already_sent": len(overgeslagen), "not_recorded": niet_vastgelegd}


@router.get("/admin/terughaal/kandidaten")
def terughaal_kandidaten(user=Depends(get_current_user_full)):
    """Slapende oud-klanten, ingedeeld in vermoedelijke groep A/B/C (en 'rest' =
    grijs gebied). Leest alleen, schrijft niets. Eigenaar-only."""
    if not _is_owner_email(user.email):
        raise HTTPException(status_code=403, detail="Not allowed")
    from backend.services import terughaalcampagne as tc
    try:
        return tc.kandidaten()
    except Exception as e:
        logger.exception("Kandidaten ophalen mislukt")
        raise HTTPException(status_code=503, detail=f"{type(e).__name__}: {e}")


@router.post("/admin/terughaal/verstuur")
def terughaal_verstuur(
    groep: str, emails: str, verleng_dagen: int = 21, dry_run: bool = True,
    user=Depends(get_current_user_full),
):
    """Terughaalmail naar oud-klanten van één groep (A/B/C). Standaard een
    proefronde die alleen toont wie hem krijgt en met welke tekst. Met
    dry_run=false: eerst de proefperiode van iedereen op de lijst verlengen met
    `verleng_dagen`, daarna de mail versturen. Eigenaar-only.

    `emails` is een lijst, één adres per regel.
    """
    if not _is_owner_email(user.email):
        raise HTTPException(status_code=403, detail="Not allowed")

    from backend.services import terughaalcampagne as tc
    from backend.services.billing import CONTACT_EMAIL
    from backend.services.email import html_met_open_pixel, send_email_checked

    groep = (groep or "").strip().upper()
    if groep not in tc.GROEPEN:
        raise HTTPException(status_code=400, detail="groep moet A, B of C zijn")

    ontvangers = tc.parse_ontvangers(emails or "")
    if not ontvangers:
        raise HTTPException(status_code=400, detail="Geen geldig e-mailadres in die lijst")

    if dry_run:
        subject, body = tc.render(groep, ontvangers[0])
        return {
            "dry_run": True,
            "groep": groep,
            "aantal": len(ontvangers),
            "ontvangers": [o["email"] for o in ontvangers],
            "verleng_dagen": verleng_dagen,
            "voorbeeld": {"aan": ontvangers[0]["email"], "onderwerp": subject, "tekst": body},
        }

    verlenging = tc.verleng_proef([o["email"] for o in ontvangers], verleng_dagen)

    sent, failed = [], []
    for o in ontvangers:
        subject, body = tc.render(groep, o)
        try:
            send_email_checked(subject, body, to=o["email"], reply_to=CONTACT_EMAIL,
                               html=html_met_open_pixel(o["email"], body, f"terughaal-{groep.lower()}"))
            sent.append(o["email"])
        except Exception as e:
            # Een geweigerd adres mag de rest niet stoppen.
            logger.exception(f"Terughaalmail mislukt voor {o['email']}")
            failed.append({"email": o["email"], "error": f"{type(e).__name__}: {e}"})
    logger.info(f"Terughaalcampagne groep {groep}: verstuurd {len(sent)}, mislukt {len(failed)}")
    return {
        "dry_run": False, "groep": groep, "verstuurd": len(sent),
        "mislukt": failed, "ontvangers": sent, "proef_verlengd": verlenging,
    }


@router.post("/admin/test-reminder-mail")
def test_reminder_mail(kind: str = "reminder", user=Depends(get_current_user_full)):
    """Stuurt de herinneringsmail naar de eigenaar zelf, zodat de tekst en de
    mailinstellingen te controleren zijn zonder op de dagelijkse taak te wachten.
    Raakt geen enkele klantrij aan."""
    if not _is_owner_email(user.email):
        raise HTTPException(status_code=403, detail="Not allowed")

    from backend.services.billing import (
        CONTACT_EMAIL, final_warning_email, locked_email, trial_reminder_email,
    )
    from backend.services.email import send_email_checked

    if kind == "final":
        subject, body = final_warning_email(1)
    elif kind == "locked":
        subject, body = locked_email()
    else:
        subject, body = trial_reminder_email(2)
    try:
        send_email_checked(f"[TEST] {subject}", body, to=user.email, reply_to=CONTACT_EMAIL)
    except Exception as e:
        # De letterlijke melding van de mailserver: die zegt of het aan het
        # wachtwoord, de poort of de afzender ligt. "Het lukte niet" zei niets.
        logger.exception("Testmail mislukt")
        raise HTTPException(
            status_code=503,
            detail=(
                f"Versturen mislukt via {'Resend' if settings.resend_api_key else f'{settings.smtp_host}:{settings.smtp_port} als {settings.smtp_user}'}"
                f" — {type(e).__name__}: {e}"
            ),
        )
    return {"ok": True, "sent_to": user.email}


@router.post("/admin/reminder-dryrun")
def reminder_dryrun(user=Depends(get_current_user_full)):
    """Wie zou er nu een proefmail krijgen, en lukt het opzoeken van hun adres?

    Verstuurt NIETS en verandert NIETS. Bestaat omdat de mails maandenlang
    geruisloos niet aankwamen: het opzoeken van een e-mailadres mag alleen met de
    service_role-sleutel, en die fout werd weggeslikt. Met deze controle zie je
    dat in één keer, zonder te wachten op de dagelijkse taak van 09:00 en zonder
    per ongeluk een klant te mailen.
    """
    if not _is_owner_email(user.email):
        raise HTTPException(status_code=403, detail="Not allowed")

    from datetime import datetime, timedelta, timezone
    from backend.services.billing import GRACE_DAYS, LOCK_NOTICE_MAX_AGE_DAYS, REMINDER_DAYS_BEFORE

    db = get_db()
    now = datetime.now(timezone.utc)
    lock_moment = now - timedelta(days=GRACE_DAYS)

    def _rows(bouw, kolom):
        # Twee heel verschillende fouten, en die moeten niet op één hoop.
        # Een ontbrekende kolom is werk voor jou (een ALTER draaien); een
        # weggevallen verbinding is ruis die vanzelf overgaat. De eerste versie
        # noemde álles "kolom ontbreekt" en wees zo de verkeerde kant op.
        try:
            return execute_with_retry(bouw()).data or []
        except Exception as e:
            tekst = str(e)
            if "42703" in tekst or "does not exist" in tekst.lower():
                return {"error": f"column {kolom} does not exist yet in Supabase — run the ALTER TABLE"}
            return {"error": f"temporary lookup failure ({type(e).__name__}) — try again in a moment"}

    groepen = {
        "trial_ending": _rows(lambda: db.table("subscriptions")
            .select("user_id, trial_ends_at").eq("status", "trialing")
            .gte("trial_ends_at", now.isoformat())
            .lt("trial_ends_at", (now + timedelta(days=REMINDER_DAYS_BEFORE)).isoformat())
            .is_("trial_reminder_sent_at", "null"), "trial_reminder_sent_at"),
        "last_call": _rows(lambda: db.table("subscriptions")
            .select("user_id, trial_ends_at").eq("status", "trial_expired")
            .gte("trial_ends_at", (now - timedelta(days=GRACE_DAYS)).isoformat())
            .lt("trial_ends_at", (now + timedelta(days=1) - timedelta(days=GRACE_DAYS)).isoformat())
            .is_("final_reminder_sent_at", "null"), "final_reminder_sent_at"),
        "account_paused": _rows(lambda: db.table("subscriptions")
            .select("user_id, trial_ends_at").eq("status", "trial_expired")
            .lt("trial_ends_at", lock_moment.isoformat())
            .gte("trial_ends_at", (lock_moment - timedelta(days=LOCK_NOTICE_MAX_AGE_DAYS)).isoformat())
            .is_("locked_notice_sent_at", "null"), "locked_notice_sent_at"),
    }

    uit = {}
    for naam, rijen in groepen.items():
        if isinstance(rijen, dict):
            uit[naam] = rijen
            continue
        wie = []
        for r in rijen:
            try:
                gevonden = get_admin_db().auth.admin.get_user_by_id(r["user_id"])
                adres = gevonden.user.email if gevonden and gevonden.user else None
                wie.append({"email": adres or "NO EMAIL ON ACCOUNT", "trial_ended": (r.get("trial_ends_at") or "")[:10]})
            except Exception as e:
                wie.append({"email": f"LOOKUP FAILED: {e}", "trial_ended": (r.get("trial_ends_at") or "")[:10]})
        uit[naam] = {"count": len(rijen), "recipients": wie}
    return {"sends_nothing": True, "groups": uit}


@router.get("/admin/klanten")
def admin_klanten(user=Depends(get_current_user_full)):
    """Eén overzicht van waar iedere gebruiker staat: betalend, in proef, of
    verlopen. Bestaat omdat dit anders alleen in Supabase te zien is, en daar
    staan alleen gebruikers-ID's zonder e-mailadres."""
    if not _is_owner_email(user.email):
        raise HTTPException(status_code=403, detail="Not allowed")

    from datetime import datetime, timezone

    rijen = execute_with_retry(
        get_db().table("subscriptions").select(
            "user_id, status, plan, trial_ends_at, current_period_end, stripe_subscription_id"
        )
    ).data or []

    # Eén keer alle accounts ophalen in plaats van per rij: bij dertig klanten is
    # dat het verschil tussen één verzoek en dertig.
    adressen: dict[str, dict] = {}
    page = 1
    while True:
        try:
            gevonden = get_admin_db().auth.admin.list_users(page=page, per_page=200)
        except Exception as e:
            logger.warning("Klantenoverzicht kon adressen niet ophalen: %s", e)
            break
        if not gevonden:
            break
        for u in gevonden:
            adressen[u.id] = {
                "email": u.email,
                "last_sign_in_at": str(u.last_sign_in_at) if u.last_sign_in_at else None,
            }
        if len(gevonden) < 200:
            break
        page += 1

    nu = datetime.now(timezone.utc)

    def _dagen(waarde):
        if not waarde:
            return None
        try:
            moment = datetime.fromisoformat(str(waarde).replace("Z", "+00:00"))
        except ValueError:
            return None
        if moment.tzinfo is None:
            moment = moment.replace(tzinfo=timezone.utc)
        return (moment.date() - nu.date()).days

    uit = []
    for r in rijen:
        info = adressen.get(r["user_id"], {})
        uit.append({
            "email": info.get("email") or "(adres onbekend)",
            "status": r.get("status"),
            "paying": bool(r.get("stripe_subscription_id")),
            "trial_ends_at": (r.get("trial_ends_at") or "")[:10],
            "days_left": _dagen(r.get("trial_ends_at")),
            "renews_at": (r.get("current_period_end") or "")[:10],
            "last_sign_in": (info.get("last_sign_in_at") or "")[:10],
        })

    volgorde = {"active": 0, "trialing": 1, "past_due": 2}
    uit.sort(key=lambda x: (volgorde.get(x["status"], 9), -(x["days_left"] if x["days_left"] is not None else -999)))

    telling: dict[str, int] = {}
    for x in uit:
        telling[x["status"]] = telling.get(x["status"], 0) + 1

    return {"totals": telling, "customers": uit}


@router.post("/webhook")
async def stripe_webhook(request: Request, stripe_signature: str = Header(None)):
    if not settings.stripe_webhook_secret:
        raise HTTPException(status_code=503, detail="Webhook secret is not configured")

    payload = await request.body()
    try:
        event = stripe.Webhook.construct_event(payload, stripe_signature, settings.stripe_webhook_secret)
    except stripe.error.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Ongeldige webhook handtekening")

    db = get_db()

    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        user_id = session.get("metadata", {}).get("user_id")
        stripe_sub_id = session.get("subscription")
        customer_id = session.get("customer")
        if user_id and stripe_sub_id:
            stripe_sub = stripe.Subscription.retrieve(stripe_sub_id)
            (await naast_de_lus(lambda: db.table("subscriptions").update({
                "stripe_customer_id": customer_id,
                "stripe_subscription_id": stripe_sub_id,
                "status": stripe_sub["status"],
                "plan": plan_uit_stripe(stripe_sub),
                "current_period_end": _ts(_period_end(stripe_sub)),
                "updated_at": _now(),
            }).eq("user_id", user_id).execute()))
            invalidate_access_cache(user_id)
            # Start de commissieklok pas als er echt betaald wordt, niet bij het
            # afronden van de proef.
            if stripe_sub["status"] == "active":
                # Buiten de lus: het stempelen kent ook de gratis maand toe en
                # praat daarvoor met Stripe. Blokkerend werk op de webhooklus
                # laat de hele server wachten.
                await asyncio.to_thread(stempel_eerste_betaling, user_id)

    elif event["type"] in ("customer.subscription.updated", "customer.subscription.deleted"):
        stripe_sub = event["data"]["object"]
        stripe_sub_id = stripe_sub["id"]
        nieuwe_status = stripe_sub["status"]
        # 'past_due'/'incomplete' dekt zowel een echte weigering als een incasso
        # die nog loopt. De eerste SEPA-afschrijving na de proef staat werkdagen
        # op "processing"; die willen we niet als wanbetaling behandelen.
        if nieuwe_status in ("past_due", "incomplete") and _incasso_loopt_nog(stripe_sub):
            nieuwe_status = "payment_processing"
        result = (await naast_de_lus(lambda: db.table("subscriptions").select("user_id").eq("stripe_subscription_id", stripe_sub_id).execute()))
        if result.data:
            (await naast_de_lus(lambda: db.table("subscriptions").update({
                "status": nieuwe_status,
                "plan": plan_uit_stripe(stripe_sub),
                "current_period_end": _ts(_period_end(stripe_sub)),
                "updated_at": _now(),
            }).eq("stripe_subscription_id", stripe_sub_id).execute()))
            invalidate_access_cache(result.data[0]["user_id"])
            if nieuwe_status == "active":
                await asyncio.to_thread(stempel_eerste_betaling, result.data[0]["user_id"])

    elif event["type"] in ("invoice.paid", "invoice.payment_succeeded"):
        # De incasso is rond. Zet de rij weer op de echte Stripe-status (active)
        # zodat 'payment_processing' niet blijft hangen.
        invoice = event["data"]["object"]
        stripe_sub_id = _factuur_abonnement(invoice)
        if stripe_sub_id and _factuur_is_betaald(invoice):
            try:
                s = stripe.Subscription.retrieve(stripe_sub_id)
                velden = {"status": s["status"], "updated_at": _now(),
                          "plan": plan_uit_stripe(s),
                          "current_period_end": _ts(_period_end(s))}
            except Exception:
                logger.exception("Kon abonnement niet ophalen na geslaagde betaling %s", stripe_sub_id)
                velden = {"status": "active", "updated_at": _now()}
            (await naast_de_lus(lambda: db.table("subscriptions").update(velden)
                .eq("stripe_subscription_id", stripe_sub_id).execute()))
            invalidate_access_cache()

    elif event["type"] == "invoice.payment_failed":
        invoice = event["data"]["object"]
        stripe_sub_id = _factuur_abonnement(invoice)
        if stripe_sub_id:
            # updated_at is the start of the grace period, so it must be stamped
            # here — otherwise a failed payment would inherit an old date and the
            # grace days would already be used up.
            (await naast_de_lus(lambda: db.table("subscriptions").update({
                "status": "past_due",
                "updated_at": _now(),
            }).eq("stripe_subscription_id", stripe_sub_id).execute()))
            invalidate_access_cache()

    return {"ok": True}


def _incasso_loopt_nog(stripe_sub) -> bool:
    """Wacht de laatste factuur van dit abonnement nog op een lopende incasso?

    De vraag zelf staat in backend/services/billing.py, want het slot van de
    klant stelt hem ook. Twee kopieen zijn hier al een keer uit elkaar gelopen:
    op 18-09-2026 ging alleen deze webhook mee met Stripes versiewissel.

    Kan Stripe de vraag niet beantwoorden, dan is dit de webhook: die krijgt zijn
    antwoord later alsnog via invoice.paid of invoice.payment_failed.
    """
    try:
        return incasso_loopt_nog(stripe_sub)
    except Exception:
        logger.exception("Kon de lopende incasso niet inschatten")
        return False


def _trial_end_ts(trial_ends_at: str | None) -> int | None:
    """Resterende proeftijd als unix-timestamp, of None als die te kort is."""
    if not trial_ends_at:
        return None
    from datetime import datetime, timedelta, timezone
    try:
        ends = datetime.fromisoformat(trial_ends_at.replace("Z", "+00:00"))
    except ValueError:
        return None
    if ends.tzinfo is None:
        ends = ends.replace(tzinfo=timezone.utc)
    if ends < datetime.now(timezone.utc) + timedelta(hours=48):
        return None
    return int(ends.timestamp())


def _now() -> str:
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat()


def _ts(unix_ts: int | None) -> str | None:
    if unix_ts is None:
        return None
    from datetime import datetime, timezone
    return datetime.fromtimestamp(unix_ts, tz=timezone.utc).isoformat()


def _factuur_abonnement(invoice) -> str | None:
    """Het abonnement waar deze factuur bij hoort. Stripe haalde `subscription`
    van de factuur af in dezelfde versiewissel als `current_period_end`; het
    staat nu onder `parent.subscription_details`. De oude `invoice["subscription"]`
    gaf geen fout maar stil None, waardoor invoice.paid en invoice.payment_failed
    niets meer deden: een geslaagde SEPA-incasso zette niemand meer op actief."""
    ouder = (invoice.get("parent") or {}).get("subscription_details") or {}
    return ouder.get("subscription") or invoice.get("subscription")


def _factuur_is_betaald(invoice) -> bool:
    """Ook `paid` is van de factuur verdwenen; `status` zegt het nu."""
    if invoice.get("status") is not None:
        return invoice.get("status") == "paid"
    return bool(invoice.get("paid"))


def _period_end(stripe_sub) -> int | None:
    """current_period_end staat sinds Stripe API-versie 2025-03-31 niet meer op
    het Subscription-object zelf, maar op het eerste item in `items.data`. Het
    account hier draait op 2026-06-24, dus de oude `sub["current_period_end"]`
    gooit altijd een KeyError. Val terug op het oude veld voor compatibiliteit."""
    from backend.services.billing import periode_einde
    return periode_einde(stripe_sub)
