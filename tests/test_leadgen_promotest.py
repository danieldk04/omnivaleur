"""promotest: mail 1 in drie varianten, per variant één verschil (21-12-2026)."""
import contextlib
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import leadgen_mail as m  # noqa: E402


def _draai(adres="iemand@gmail.com"):
    verstuurd = []

    @contextlib.contextmanager
    def postbode(gebruiker, host):
        yield verstuurd.append

    with mock.patch.object(m, "_mailtekst", return_value=("Vraagje over je Marktplaats-aanbod", "Hi,\n\ntekst")), \
            mock.patch.object(m, "_controleer_afzender", return_value="h"), \
            mock.patch.object(m, "_postbode", postbode), \
            mock.patch.object(m.time, "sleep"), \
            mock.patch.dict(m.os.environ, {"MAIL_USER": "jij@omnivaleur.nl"}):
        m.promotest(SimpleNamespace(adres=adres))
    return verstuurd


def test_alias_komt_in_dezelfde_inbox_en_is_per_variant_te_vinden():
    assert m._alias("iemand@gmail.com", "A") == "iemand+promotesta@gmail.com"
    assert m._alias("iemand+x@gmail.com", "b") == "iemand+promotestb@gmail.com"


def test_drie_varianten_met_elk_een_eigen_verschil():
    a, b, c = _draai()
    assert a["To"] == "iemand+promotesta@gmail.com" and c["To"] == "iemand+promotestc@gmail.com"
    # A: zoals mail 1 nu is
    assert a["List-Unsubscribe"] and not a.is_multipart()
    # B: alleen de afmeldkop weg, nog steeds platte tekst
    assert b["List-Unsubscribe"] is None and not b.is_multipart()
    # C: alleen de pixel erbij, afmeldkop blijft
    assert c["List-Unsubscribe"] and c.is_multipart()
    assert "/t/o/" in c.get_body(("html",)).get_content()
    # dezelfde tekst, onderwerpen onderling verschillend en zonder rare tekens
    assert a.get_body(("plain",)).get_content() == b.get_body(("plain",)).get_content() \
        == c.get_body(("plain",)).get_content()
    assert len({a["Subject"], b["Subject"], c["Subject"]}) == 3
    assert b["Subject"] == "Vraagje over jouw Marktplaats-aanbod"
    assert c["Subject"] == "Een vraagje over je Marktplaats-aanbod"


def test_geen_draadkoppen_zodat_het_losse_mails_zijn():
    for b in _draai():
        assert b["In-Reply-To"] is None and b["References"] is None


def test_zonder_adres_stopt_hij():
    import pytest
    with pytest.raises(SystemExit):
        _draai("geenadres")
