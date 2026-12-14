"""Proef in Stripe-TESTMODUS voor opzeggen en het blijfaanbod (backend/services/opzeggen.py).

  python3.13 tests/proeven/stripe_proef_opzeggen.py
Sleutel: ~/.omnivaleur/stripe-test.txt (sk_test_...). Weigert elke andere sleutel. Ruimt op.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import stripe

sleutel = (Path.home() / ".omnivaleur" / "stripe-test.txt").read_text().strip()
assert sleutel.startswith("sk_test_"), "alleen testsleutel"
stripe.api_key = sleutel
assert stripe.Balance.retrieve()["livemode"] is False

from backend.services import opzeggen

stripe.api_key = sleutel
fouten = []


def check(naam, waar, detail=""):
    print(("OK   " if waar else "FOUT ") + naam + (f"  ({detail})" if detail else ""))
    if not waar:
        fouten.append(naam)


def d(o):
    return o.to_dict()


prod = stripe.Product.create(name="proef opzeggen")
prijs = stripe.Price.create(unit_amount=1999, currency="eur", recurring={"interval": "month"}, product=prod["id"])
klanten = []


def abonnement(extra=None):
    k = stripe.Customer.create(email="proef@example.com")
    klanten.append(k["id"])
    pm = stripe.PaymentMethod.attach("pm_card_visa", customer=k["id"])
    return d(stripe.Subscription.create(customer=k["id"], items=[{"price": prijs["id"]}],
                                        default_payment_method=pm["id"], **(extra or {})))


def volgende_factuur(sub):
    return d(stripe.Invoice.create_preview(subscription=sub["id"]))["total"]


try:
    bestaand = stripe.Coupon.create(percent_off=10, duration="forever")
    s = abonnement({"discounts": [{"coupon": bestaand["id"]}]})
    check("aanbod bij duur is half", opzeggen.aanbod_voor(s, "duur") == "half")
    check("gestopt krijgt niets", opzeggen.aanbod_voor(s, "gestopt") is None)
    voor = volgende_factuur(s)
    opzeggen.neem_aanbod(s["id"], "duur")
    na = volgende_factuur(s)
    check("half geld bovenop bestaande korting", voor == 1799 and na in (899, 900), f"{voor} -> {na}")
    check("geen tweede aanbod", opzeggen.aanbod_voor(opzeggen._abonnement(s["id"]), "duur") is None)

    s2 = abonnement()
    opzeggen.neem_aanbod(s2["id"], "werkt_niet")
    check("volgende maand gratis", volgende_factuur(s2) == 0, volgende_factuur(s2))

    einde = opzeggen.zeg_op(s2["id"], "ander_programma", "Waarheen: iets anders")
    r = opzeggen._abonnement(s2["id"])
    check("opgezegd per einde periode", r["cancel_at_period_end"] is True or r.get("cancel_at"), einde)
    check("reden bij Stripe", r["cancellation_details"]["feedback"] == "switched_service"
          and "iets anders" in r["cancellation_details"]["comment"])
    check("stand zegt opgezegd", opzeggen.stand(s2["id"])["opgezegd"] is True)
    opzeggen.draai_terug(s2["id"])
    check("terugdraaien", opzeggen.stand(s2["id"])["opgezegd"] is False)

    proef = abonnement({"trial_period_days": 7})
    einde = opzeggen.zeg_op(proef["id"], "weinig_gebruik")
    check("proef opzeggen eindigt met de proef", bool(einde), einde)

    c = opzeggen.portaal_zonder_opzeggen()
    cfg = d(stripe.billing_portal.Configuration.retrieve(c)) if c else {}
    check("portaal zonder opzegknop", cfg.get("features", {}).get("subscription_cancel", {}).get("enabled") is False)
    check("portaalinstelling wordt hergebruikt", opzeggen.portaal_zonder_opzeggen() == c)
finally:
    for k in klanten:
        stripe.Customer.delete(k)

print("FOUTEN:", fouten or "geen")
sys.exit(1 if fouten else 0)
