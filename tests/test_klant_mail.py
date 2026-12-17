"""Grenzen van het vanzelf versturen van klantmail (scripts/klant_mail.py)."""
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import klant_mail as K  # noqa: E402

BINNEN = datetime(2026, 12, 12, 8, tzinfo=timezone.utc)
KLANT = "klant@voorbeeld.nl"


def _redenen(adres=KLANT, verzonden=(), vraag="Mijn artikel staat niet online", antwoord="Hi, het staat er nu."):
    return K.redenen_tegen(adres, {KLANT}, BINNEN, list(verzonden), vraag, antwoord)


def test_gewone_klantvraag_mag():
    assert _redenen() == []
    eerder = datetime(2026, 12, 11, tzinfo=timezone.utc)
    assert _redenen(verzonden=[(KLANT, eerder)]) == []


def test_al_beantwoord_wordt_niet_nog_eens_beantwoord():
    later = datetime(2026, 12, 12, 9, tzinfo=timezone.utc)
    assert _redenen(verzonden=[(KLANT, later)])


def test_geld_en_opzeggen_gaan_naar_daniel():
    assert _redenen(vraag="Ik wil opzeggen en mijn geld terug")


def test_niet_klant_mag_maar_niet_wie_geen_mail_wil_of_een_automaat():
    assert _redenen(adres="lead@elders.nl", vraag="Stuur maar een filmpje") == []
    assert _redenen(adres="lead@elders.nl", vraag="Haal me maar van de lijst")
    assert _redenen(adres="lead@elders.nl", vraag="Er is geen interesse")
    assert _redenen(adres="no-reply@elders.nl")


def test_schuld_en_streepjes_geweigerd():
    assert _redenen(antwoord="Sorry, het staat er nu.")
    assert _redenen(antwoord="Het staat er nu — groetjes")
