"""promotest: mail 1 in vier varianten, per variant één verschil, overal dezelfde tekst (21-12-2026)."""
import contextlib
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import leadgen_mail as m  # noqa: E402


def _draai(adres="iemand@gmail.com", reeks=""):
    verstuurd, tekst_voor = [], []

    @contextlib.contextmanager
    def postbode(gebruiker, host):
        yield verstuurd.append

    def mailtekst(lead, n, st=None):
        # De echte functie kiest het sjabloon op het ADRES. Dat leggen we hier na: een ander
        # adres geeft een andere tekst, en dat was de fout in de eerste promotest.
        tekst_voor.append(lead["email"])
        sjabloon = "TEKST-X" if lead["email"] == adres else "TEKST-ANDERS"
        return f"Onderwerp {sjabloon[-1]}: vraagje over je aanbod", f"Hi,\n\n{sjabloon}"

    with mock.patch.object(m, "_mailtekst", mailtekst), \
            mock.patch.object(m, "_controleer_afzender", return_value="h"), \
            mock.patch.object(m, "_postbode", postbode), \
            mock.patch.object(m.time, "sleep"), \
            mock.patch.dict(m.os.environ, {"MAIL_USER": "jij@omnivaleur.nl"}):
        m.promotest(SimpleNamespace(adres=adres, reeks=reeks))
    return verstuurd, tekst_voor


def test_alias_komt_in_dezelfde_inbox_en_is_per_variant_te_vinden():
    assert m._alias("iemand@gmail.com", "A") == "iemand+promotesta@gmail.com"
    assert m._alias("iemand+x@gmail.com", "b") == "iemand+promotestb@gmail.com"
    assert m._alias("iemand@gmail.com", "A", "2") == "iemand+promotest2a@gmail.com"


def test_alle_varianten_hebben_dezelfde_tekst_van_het_hoofdadres():
    mails, tekst_voor = _draai()
    assert set(tekst_voor) == {"iemand@gmail.com"}          # nooit per plusadres
    teksten = {b.get_body(("plain",)).get_content() for b in mails}
    assert teksten == {"Hi,\n\nTEKST-X\n"}


def test_vier_varianten_met_elk_een_eigen_verschil():
    a, b, c, d = _draai()[0]
    assert [x["To"] for x in (a, b, c, d)] == [f"iemand+promotest{k}@gmail.com" for k in "abcd"]
    assert a["List-Unsubscribe"] and not a.is_multipart()          # zoals mail 1 nu is
    assert b["List-Unsubscribe"] is None and not b.is_multipart()  # alleen de afmeldkop weg
    assert c["List-Unsubscribe"] and c.is_multipart()              # alleen de pixel erbij
    assert "/t/o/" in c.get_body(("html",)).get_content()
    assert d["List-Unsubscribe"] and not d.is_multipart()          # herhaling van A
    assert len({x["Subject"] for x in (a, b, c, d)}) == 4


def test_nieuwe_reeks_geeft_verse_adressen():
    mails, _ = _draai(reeks="2")
    assert mails[0]["To"] == "iemand+promotest2a@gmail.com"


def test_geen_draadkoppen_zodat_het_losse_mails_zijn():
    for b in _draai()[0]:
        assert b["In-Reply-To"] is None and b["References"] is None


def test_zonder_adres_stopt_hij():
    import pytest
    with pytest.raises(SystemExit):
        _draai("geenadres")


def test_mail_1_heeft_geen_afmeldkop_maar_mail_2_en_3_wel():
    # Promotest ronde 2 (21-12-2026): de kop zette mail 1 in Promoties.
    lead = {"email": "iemand@gmail.com", "naam": "Test", "bedrijf": "Testbedrijf"}
    with mock.patch.object(m, "_mailtekst", lambda l, n, st=None: ("Onderwerp", "Hi")):
        assert m._bericht(lead, 0, "jij@omnivaleur.nl", None)["List-Unsubscribe"] is None
        for n in (1, 2):
            assert m._bericht(lead, n, "jij@omnivaleur.nl", None)["List-Unsubscribe"]
        with mock.patch.object(m, "MAIL1_MET_AFMELDKOP", True):
            assert m._bericht(lead, 0, "jij@omnivaleur.nl", None)["List-Unsubscribe"]
