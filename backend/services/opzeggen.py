"""Opzeggen vanuit het dashboard: eerst de reden, dan één aanbod, dan pas opzeggen.

WAAROM (Daniel, 14-12-2026, na Esther). Zij kon de opzegknop niet vinden en
mailde. Opzeggen moet gewoon werken, maar wie het wil krijgt eerst een passend
aanbod om te blijven, en wie toch gaat vertelt ons waarom.

Keuzes:
- Hooguit één aanbod per klant, ooit (stempel op de Stripe-klant). Anders leert
  iedereen om elke twee maanden op "opzeggen" te klikken.
- Het aanbod kost ons ongeveer één maand: twee maanden half geld, of bij
  "iets werkt niet" de volgende maand gratis.
- "Toch opzeggen" staat altijd in beeld; opzeggen gaat in aan het eind van de
  betaalde periode, er wordt niets meer afgeschreven.
- De reden gaat naar Stripe (cancellation_details) en per mail naar Daniel.
"""
import logging
from datetime import datetime, timezone

import stripe

logger = logging.getLogger(__name__)

# reden -> (wat Stripe als feedback kent, welk aanbod)
REDENEN = {
    "duur": ("too_expensive", "half"),
    "werkt_niet": ("low_quality", "gratis"),
    "mist_iets": ("missing_features", "gratis"),
    "weinig_gebruik": ("unused", "half"),
    "ander_programma": ("switched_service", "half"),
    "gestopt": ("unused", None),   # geen verkoper meer: niets aanbieden
    "anders": ("other", "half"),
}

AANBOD = {
    "half": {"id": "OMNI_BLIJF_50_2M", "percent_off": 50,
             "duration": "repeating", "duration_in_months": 2},
    "gratis": {"id": "OMNI_BLIJF_GRATIS_1", "percent_off": 100, "duration": "once"},
}

STEMPEL = "blijf_aanbod"
PORTAAL_STEMPEL = "zonder_opzeggen"


def _d(obj) -> dict:
    if obj is None:
        return {}
    return obj.to_dict() if hasattr(obj, "to_dict") else dict(obj)


def periode_einde(sub: dict) -> int | None:
    if sub.get("cancel_at"):
        return sub["cancel_at"]
    einde = sub.get("current_period_end")
    if not einde:
        items = (sub.get("items") or {}).get("data") or []
        einde = items[0].get("current_period_end") if items else None
    return einde or sub.get("trial_end")


def _iso(ts: int | None) -> str | None:
    return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat() if ts else None


def _abonnement(sub_id: str) -> dict:
    return _d(stripe.Subscription.retrieve(sub_id))


def _klant_meta(customer_id: str) -> dict:
    return _d(stripe.Customer.retrieve(customer_id)).get("metadata") or {}


def aanbod_voor(sub: dict, reden: str | None) -> str | None:
    """Welk aanbod deze klant bij deze reden mag krijgen, of None."""
    soort = REDENEN.get(reden or "", (None, None))[1]
    if not soort:
        return None
    # Een abonnement met een prijsschema (de grote accounts) overschrijft een
    # losse korting bij de volgende fase: dan beloven we niets.
    if sub.get("schedule") or sub.get("status") not in ("active", "trialing", "past_due"):
        return None
    if _klant_meta(sub["customer"]).get(STEMPEL):
        return None
    return soort


def stand(sub_id: str) -> dict:
    sub = _abonnement(sub_id)
    opgezegd = bool(sub.get("cancel_at_period_end") or sub.get("cancel_at")) \
        and sub.get("status") != "canceled"
    return {
        "kan": sub.get("status") in ("active", "trialing", "past_due"),
        "opgezegd": opgezegd,
        "einddatum": _iso(periode_einde(sub)),
    }


def _coupon(soort: str) -> str:
    gegevens = AANBOD[soort]
    try:
        stripe.Coupon.retrieve(gegevens["id"])
    except stripe.InvalidRequestError:
        stripe.Coupon.create(name="Stay with Omnivaleur", **gegevens)
    return gegevens["id"]


def neem_aanbod(sub_id: str, reden: str) -> str:
    """Zet de korting op het abonnement. ValueError als er niets te geven is."""
    sub = _abonnement(sub_id)
    soort = aanbod_voor(sub, reden)
    if not soort:
        raise ValueError("no offer available")
    # Bestaande kortingen (vriendenkorting, actiecode) moeten blijven staan:
    # `discounts` vervangt de hele lijst.
    kortingen = [{"discount": k if isinstance(k, str) else k["id"]}
                 for k in (sub.get("discounts") or [])]
    kortingen.append({"coupon": _coupon(soort)})
    stripe.Subscription.modify(sub_id, discounts=kortingen, cancel_at_period_end=False)
    stripe.Customer.modify(sub["customer"], metadata={
        STEMPEL: f"{soort} {reden} {datetime.now(timezone.utc):%Y-%m-%d}"})
    return soort


def zeg_op(sub_id: str, reden: str, toelichting: str = "") -> str | None:
    """Opzeggen per einde periode. Geeft de einddatum terug."""
    feedback = REDENEN.get(reden, REDENEN["anders"])[0]
    sub = _abonnement(sub_id)
    if sub.get("schedule"):
        # Stripe weigert opzeggen zolang er een schema aan hangt.
        stripe.SubscriptionSchedule.release(sub["schedule"])
    details = {"feedback": feedback}
    if toelichting:
        details["comment"] = toelichting[:4900]
    sub = _d(stripe.Subscription.modify(
        sub_id, cancel_at_period_end=True, cancellation_details=details))
    return _iso(periode_einde(sub))


def draai_terug(sub_id: str) -> None:
    stripe.Subscription.modify(sub_id, cancel_at_period_end=False)


def portaal_zonder_opzeggen() -> str | None:
    """Portaalinstelling voor betaalgegevens en facturen, zonder opzegknop.

    Opzeggen loopt via het dashboard, anders zien we reden en aanbod nooit.
    Lukt het niet, dan het gewone portaal: opzeggen mag nooit stuk zijn.
    """
    try:
        for c in _d(stripe.billing_portal.Configuration.list(limit=20, active=True)).get("data", []):
            if (c.get("metadata") or {}).get("omnivaleur") == PORTAAL_STEMPEL:
                return c["id"]
        nieuw = stripe.billing_portal.Configuration.create(
            business_profile={"headline": "Omnivaleur"},
            features={
                "payment_method_update": {"enabled": True},
                "invoice_history": {"enabled": True},
                "customer_update": {"enabled": True,
                                    "allowed_updates": ["email", "address", "tax_id", "name"]},
                "subscription_cancel": {"enabled": False},
            },
            metadata={"omnivaleur": PORTAAL_STEMPEL},
        )
        return nieuw["id"]
    except Exception:  # noqa: BLE001
        logger.exception("Portaal zonder opzegknop niet beschikbaar")
        return None
