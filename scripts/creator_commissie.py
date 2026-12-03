"""Wat ben ik creators verschuldigd? (sinds 27-10-2026)

Gebruik (python3.13, vanuit de repo-root):

  python3.13 scripts/creator_commissie.py stand
  python3.13 scripts/creator_commissie.py uitbetaald --code CODE --bedrag 12,34 --ref "bank 28-12"
  python3.13 scripts/creator_commissie.py specificatie --code CODE [--taal en]

`specificatie` geeft het overzicht dat met elke uitbetaling meegaat (belofte op
/affiliate, 03-12-2026): elke klantbetaling apart, met datum, bedrag zonder btw,
teruggave, percentage, commissie en stand. De klant staat er alleen als nummer in,
nooit met naam of mail: de partner krijgt geen klantgegevens.

`stand` toont per creator wat nog wacht (jonger dan 60 dagen), wat nu
uitbetaalbaar is en wat al betaald is. De cijfers komen uit het kasboek dat de
server elk uur bijwerkt vanuit Stripe (backend/services/creator_commissie.py).

`uitbetaald` zet de uitbetaalbare regels op betaald, ná jouw bankoverschrijving.
Het script maakt zelf nooit geld over. Je moet het bedrag opnieuw intikken: komt
het niet overeen met wat er nu uitbetaalbaar is (er kwam intussen een betaling
bij), dan weigert het en verandert er niets.
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.services.creator_commissie import TABEL, WACHT_DAGEN, uitbetaalbaar  # noqa: E402


def _euro(cents: int) -> str:
    return f"€ {cents / 100:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _db():
    from backend.config import settings
    from supabase import create_client
    if not settings.supabase_service_key:
        print("SUPABASE_SERVICE_KEY ontbreekt: zonder die sleutel leest de database niets (RLS).")
        return None
    # Bewust de service-sleutel: backend.database.get_db() pakt lokaal de anon-sleutel.
    return create_client(settings.supabase_url, settings.supabase_service_key)


def _lees(db):
    from backend.database import execute_with_retry
    try:
        codes = execute_with_retry(db.table("referral_codes").select(
            "code, creator_name, commission_pct").eq("kind", "creator")).data or []
        rijen = execute_with_retry(db.table(TABEL).select("*")).data or []
    except Exception as e:
        print(f"Kasboek niet te lezen ({e}). Staat scripts/sql/creator_commissie.sql al in Supabase?")
        return None, None
    return [c for c in codes if (c.get("commission_pct") or 0) > 0], rijen


def stand(_a) -> int:
    db = _db()
    if db is None:
        return 1
    codes, rijen = _lees(db)
    if codes is None:
        return 1
    if not codes:
        print("Nog geen creatorcodes met commissie.")
        return 0
    nu = datetime.now(timezone.utc)
    for c in codes:
        eigen = [r for r in rijen if r["code"] == c["code"]]
        klaar = sum(r["commission_cents"] for r in eigen if uitbetaalbaar(r, nu))
        wacht = sum(r["commission_cents"] for r in eigen
                    if r["status"] == "open" and not uitbetaalbaar(r, nu))
        betaald = sum(r["commission_cents"] for r in eigen if r["status"] == "uitbetaald")
        klanten = len({r["referred_user_id"] for r in eigen})
        print(f"{c.get('creator_name') or c['code']} ({c['code']}, {c['commission_pct']}%): "
              f"{klanten} betalende klant(en)")
        print(f"   uitbetaalbaar nu   {_euro(klaar)}")
        print(f"   wacht (< {WACHT_DAGEN} dgn)   {_euro(wacht)}")
        print(f"   al uitbetaald      {_euro(betaald)}")
    return 0


def uitbetaald(a) -> int:
    db = _db()
    if db is None:
        return 1
    from backend.database import execute_with_retry
    codes, rijen = _lees(db)
    if codes is None:
        return 1
    nu = datetime.now(timezone.utc)
    klaar = [r for r in rijen if r["code"] == a.code and uitbetaalbaar(r, nu)]
    totaal = sum(r["commission_cents"] for r in klaar)
    try:
        opgegeven = round(float(a.bedrag.replace(".", "").replace(",", ".")) * 100)
    except ValueError:
        print(f"Bedrag '{a.bedrag}' is geen getal.")
        return 1
    if opgegeven != totaal:
        print(f"Niet gedaan: uitbetaalbaar is nu {_euro(totaal)}, jij gaf {_euro(opgegeven)} op. "
              "Draai `stand` opnieuw en maak het juiste bedrag over.")
        return 1
    if not klaar:
        print("Niets uitbetaalbaar voor deze code.")
        return 0
    for r in klaar:
        execute_with_retry(db.table(TABEL).update({
            "status": "uitbetaald", "uitbetaald_at": nu.isoformat(),
            "uitbetaling_ref": a.ref, "updated_at": nu.isoformat(),
        }).eq("invoice_id", r["invoice_id"]).eq("status", "open"))
    print(f"{len(klaar)} betaling(en) voor {_euro(totaal)} op uitbetaald gezet ({a.ref}).")
    return 0


def klantnummer(user_id: str) -> str:
    """Vast, kort nummer per klant, zonder iets over de klant prijs te geven."""
    import hashlib
    return hashlib.sha256(str(user_id).encode()).hexdigest()[:6].upper()


TEKST = {
    "nl": {"kop": "Specificatie partnercommissie {code}, stand {dag}",
           "kolommen": "betaald op   klant   zonder btw  terug      %   commissie   stand",
           "wacht": "uitbetaalbaar vanaf {dag}", "terug": "vervallen (terugbetaald)", "klaar": "uitbetaalbaar", "betaald": "uitbetaald {dag}",
           "totaal": "Nu uitbetaalbaar: {klaar}   wacht nog: {wacht}   al uitbetaald: {betaald}",
           "leeg": "Nog geen betalingen voor deze code."},
    "en": {"kop": "Partner commission statement {code}, as of {dag}",
           "kolommen": "paid on     customer  excl. VAT  refunded   %   commission  status",
           "wacht": "payable from {dag}", "terug": "reversed (refunded)", "klaar": "payable now", "betaald": "paid out {dag}",
           "totaal": "Payable now: {klaar}   still waiting: {wacht}   already paid: {betaald}",
           "leeg": "No payments for this code yet."},
}


def specificatie_regels(rijen: list[dict], code: str, taal: str = "nl",
                        nu: datetime | None = None) -> list[str]:
    """De regels van het overzicht; los van de database, zodat het te testen is."""
    from datetime import timedelta
    from backend.services.creator_commissie import _ts
    nu = nu or datetime.now(timezone.utc)
    t = TEKST[taal]
    d = (lambda x: x.strftime("%d-%m-%Y"))
    uit = [t["kop"].format(code=code, dag=d(nu)), ""]
    eigen = sorted((r for r in rijen if r["code"] == code), key=lambda r: str(r["paid_at"]))
    if not eigen:
        return uit + [t["leeg"]]
    uit.append(t["kolommen"])
    klaar = wacht = betaald = 0
    for r in eigen:
        op = _ts(r["paid_at"])
        if not r["commission_cents"] and (r.get("terugbetaald_cents") or 0) > 0:
            stand = t["terug"]
        elif r["status"] == "uitbetaald":
            stand = t["betaald"].format(dag=d(_ts(r.get("uitbetaald_at")) or op))
            betaald += r["commission_cents"]
        elif uitbetaalbaar(r, nu):
            stand = t["klaar"]
            klaar += r["commission_cents"]
        else:
            stand = t["wacht"].format(dag=d(op + timedelta(days=WACHT_DAGEN)))
            wacht += r["commission_cents"]
        uit.append(f"{d(op)}  {klantnummer(r['referred_user_id'])}  {_euro(r.get('netto_cents') or 0):>10}"
                   f"  {_euro(r.get('terugbetaald_cents') or 0):>9}  {r['commission_pct']:>3}"
                   f"  {_euro(r['commission_cents']):>10}   {stand}")
    uit += ["", t["totaal"].format(klaar=_euro(klaar), wacht=_euro(wacht), betaald=_euro(betaald))]
    return uit


def specificatie(a) -> int:
    db = _db()
    if db is None:
        return 1
    codes, rijen = _lees(db)
    if codes is None:
        return 1
    print("\n".join(specificatie_regels(rijen, a.code, a.taal)))
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("stand").set_defaults(fn=stand)
    u = sub.add_parser("uitbetaald")
    u.add_argument("--code", required=True)
    u.add_argument("--bedrag", required=True, help='bijvoorbeeld "12,34"')
    u.add_argument("--ref", required=True, help="hoe je het overmaakte, voor de administratie")
    u.set_defaults(fn=uitbetaald)
    sp = sub.add_parser("specificatie")
    sp.add_argument("--code", required=True)
    sp.add_argument("--taal", choices=("nl", "en"), default="nl")
    sp.set_defaults(fn=specificatie)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
