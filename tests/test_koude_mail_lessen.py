"""Lessen uit het inzichtenlog in de koude reeks (17-12-2026): venster voor de
eerste mail, zondag, aanhef-test en de herschreven derde mail."""
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
import leadgen_mail as L  # noqa: E402

JULLIE = [{"email": f"info{i}@voorbeeld.nl", "je_jullie": "Jullie"} for i in range(40)]


def _om(klok):
    return datetime.fromisoformat(f"2026-12-16T{klok}:00")


def test_eerste_mail_niet_voor_tien_wel_tot_een_uur():
    assert not L._nieuw_mag({}, _om("09:59"))
    assert L._nieuw_mag({}, _om("10:00"))
    assert L._nieuw_mag({}, _om("12:59"))


def test_na_het_venster_alleen_als_het_gemist_is():
    assert L._nieuw_mag({}, _om("15:00"))
    gehad = {"a@b.nl": {"verstuurd": [{"beurt": "mail1", "op": "2026-12-16T10:30:00"}]}}
    assert not L._nieuw_mag(gehad, _om("15:00"))


def test_helft_van_de_jullie_leads_krijgt_je():
    vormen = [L._vormkeuze(l) for l in JULLIE]
    assert 10 < vormen.count("je") < 30
    assert L._vormkeuze({"email": "x@y.nl", "je_jullie": "Je"}) == "je"


def test_wie_al_gemaild_is_houdt_zijn_vorm():
    for lead in JULLIE:
        assert L._vormkeuze(lead, {"verstuurd": [{}]}) == "jullie"
        assert L._vormkeuze(lead, {"verstuurd": [{}], "vorm": "je"}) == "je"


def test_derde_mail_leest_als_gewone_zinnen():
    je = L._tekst({"email": "a@b.nl"}, L.MAIL3)
    jullie = L._tekst({"email": "a@b.nl", "je_jullie": "Jullie"}, L.MAIL3)
    assert "werk je al" in je and "En wil je het" in je
    assert "werken jullie al" in jullie and "En willen jullie het" in jullie
    assert "Als je wil stuur ik" in L._tekst({"email": "a@b.nl"}, L.MAIL2)
