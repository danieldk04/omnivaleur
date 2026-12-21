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


def test_imap_datum_is_altijd_engels():
    from datetime import date
    assert m._imap_datum(date(2026, 12, 1)) == "01-Dec-2026"


def test_echte_draad_negeert_oude_mails_met_ander_onderwerp():
    """Een eerdere ronde aan hetzelfde adres mag de draad niet kapen (21-12-2026)."""
    koppen = {
        b"1": b"Message-ID: <oud@zoho.eu>\r\nSubject: Kleine Check, Daniel\r\n\r\n",
        b"2": b"Message-ID: <een@zoho.eu>\r\nSubject: Vraagje over je aanbod\r\n\r\n",
        b"3": b"Message-ID: <twee@zoho.eu>\r\nSubject: Re: Vraagje over je aanbod\r\n\r\n",
    }

    class Imap:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def login(self, *a): pass
        def select(self, *a, **k): pass
        def search(self, _, zoek):
            self.zoek = zoek
            return "OK", [b"1 2 3"]
        def fetch(self, nr, _):
            return "OK", [(b"x", koppen[nr])]

    imap = Imap()
    env = {"IMAP_HOST": "h", "MAIL_USER": "u", "MAIL_PASS": "p"}
    from datetime import date
    with mock.patch.dict(m.os.environ, env), mock.patch.object(m.imaplib, "IMAP4_SSL", return_value=imap):
        mids, eerste = m._echte_draad("a@b.nl", "Vraagje over je aanbod", date(2026, 12, 21))
    assert mids == ["<een@zoho.eu>", "<twee@zoho.eu>"]
    assert eerste == "Vraagje over je aanbod"
    assert "SINCE 21-Dec-2026" in imap.zoek


def test_echte_draad_negeert_eerdere_mail_met_zelfde_onderwerp_van_eerder_vandaag():
    """Een eerdere testronde vandaag heeft hetzelfde onderwerp; alleen vanaf mail 1 telt."""
    koppen = {
        b"1": b"Message-ID: <oud@zoho.eu>\r\nSubject: Vraagje\r\nDate: Mon, 21 Dec 2026 09:00:00 +0000\r\n\r\n",
        b"2": b"Message-ID: <een@zoho.eu>\r\nSubject: Vraagje\r\nDate: Mon, 21 Dec 2026 11:00:00 +0000\r\n\r\n",
        b"3": b"Message-ID: <twee@zoho.eu>\r\nSubject: Re: Vraagje\r\nDate: Mon, 21 Dec 2026 11:05:00 +0000\r\n\r\n",
    }

    class Imap:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def login(self, *a): pass
        def select(self, *a, **k): pass
        def search(self, _, zoek): return "OK", [b"1 2 3"]
        def fetch(self, nr, _): return "OK", [(b"x", koppen[nr])]

    from datetime import datetime, timezone
    mail1 = datetime(2026, 12, 21, 11, 0, 5, tzinfo=timezone.utc).astimezone().replace(tzinfo=None)
    st = {"verstuurd": [{"onderwerp": "Vraagje", "op": mail1.isoformat(timespec="seconds")}]}
    env = {"IMAP_HOST": "h", "MAIL_USER": "u", "MAIL_PASS": "p"}
    with mock.patch.dict(m.os.environ, env), mock.patch.object(m.imaplib, "IMAP4_SSL", return_value=Imap()):
        mids, _ = m._draad_van("a@b.nl", st)
    assert mids == ["<een@zoho.eu>", "<twee@zoho.eu>"]
