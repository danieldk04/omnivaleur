"""Mail 2 en 3 horen in de draad van mail 1 (Daniel, 21-12-2026)."""
import sys
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import leadgen_mail as m  # noqa: E402

LEAD = {"email": "a@b.nl", "naam": "X"}
ST = {"verstuurd": [
    {"beurt": "mail1", "onderwerp": "Vraagje over jullie Marktplaats-aanbod", "mid": "<1@x>"},
    {"beurt": "mail2", "onderwerp": "Re: Vraagje over jullie Marktplaats-aanbod", "mid": "<2@x>"},
]}


def _maak(n, st):
    with mock.patch.object(m, "_mailtekst", return_value=("Een vraag voor ik stop", "tekst")):
        return m._bericht(LEAD, n, "jij@omnivaleur.nl", st)


def test_mail3_reageert_op_de_draad_van_mail1():
    b = _maak(2, ST)
    assert b["Subject"] == "Re: Vraagje over jullie Marktplaats-aanbod"
    assert b["In-Reply-To"] == "<2@x>"
    assert b["References"] == "<1@x> <2@x>"


def test_mail1_heeft_een_message_id_en_geen_verwijzing():
    b = _maak(0, None)
    assert b["Message-ID"] and not b["In-Reply-To"]


def test_echte_message_ids_uit_verzonden_gaan_voor():
    echt = (["<a@zoho.eu>", "<b@zoho.eu>"], "Vraagje over jullie Marktplaats-aanbod")
    with mock.patch.object(m, "_mailtekst", return_value=("Een vraag voor ik stop", "tekst")):
        b = m._bericht(LEAD, 2, "jij@omnivaleur.nl", ST, echt)
    assert b["In-Reply-To"] == "<b@zoho.eu>"
    assert b["References"] == "<a@zoho.eu> <b@zoho.eu>"
    assert b["Subject"] == "Re: Vraagje over jullie Marktplaats-aanbod"
