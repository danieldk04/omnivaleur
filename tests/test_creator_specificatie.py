"""Het overzicht dat met elke partneruitbetaling meegaat (belofte op /affiliate, 03-12-2026).

Beproefd: elke klantbetaling staat er apart in met de juiste stand, de totalen
kloppen, een teruggave is zichtbaar, en er lekt geen klant-id naar de partner.
"""
import importlib.util
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("creator_commissie_script", ROOT / "scripts/creator_commissie.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

NU = datetime(2026, 12, 3, tzinfo=timezone.utc)
KLANT = "0f8e1c2a-aaaa-bbbb-cccc-1234567890ab"


def _rij(dagen, status="open", commissie=1156, terug=0, pct=70):
    return {"invoice_id": f"in_{dagen}", "code": "anna", "referred_user_id": KLANT,
            "paid_at": (NU - timedelta(days=dagen)).isoformat(), "netto_cents": 1652,
            "terugbetaald_cents": terug, "commission_pct": pct, "commission_cents": commissie,
            "status": status, "uitbetaald_at": (NU - timedelta(days=5)).isoformat()}


def test_elke_betaling_apart_met_stand_en_totaal():
    rijen = [_rij(100, status="uitbetaald"), _rij(70), _rij(40), _rij(10, commissie=0, terug=1999),
             {**_rij(70), "code": "iemand-anders", "invoice_id": "x"}]
    regels = mod.specificatie_regels(rijen, "anna", "en", NU)
    tekst = "\n".join(regels)
    assert sum(1 for r in regels if "  70  " in r) == 4  # andere partner telt niet mee
    assert "paid out 28-11-2026" in tekst
    assert "payable now" in tekst
    assert "payable from 23-12-2026" in tekst  # 40 dagen geleden + 60
    assert "reversed (refunded)" in tekst
    assert "Payable now: € 11,56" in tekst and "still waiting: € 11,56" in tekst
    assert "€ 19,99" in tekst  # de teruggave staat erbij
    assert KLANT not in tekst and mod.klantnummer(KLANT) in tekst


def test_leeg_en_nederlands():
    assert "Nog geen betalingen" in "\n".join(mod.specificatie_regels([], "anna", "nl", NU))
