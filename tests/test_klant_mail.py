"""Grenzen van het vanzelf versturen van klantmail (scripts/klant_mail.py)."""
import html
import sys
from datetime import datetime, timezone
from email.message import EmailMessage
from pathlib import Path

import pytest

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


# Outlook-citaten hebben geen ">": onze eigen koude mail ("stop je gewoon weer") mag niet als
# woorden van de klant tellen (19-12-2026).
CITAAT = "Van: Daniel de Koning <daniel@voorbeeld.nl>\nVerzonden: vrijdag 18 december 2026 10:00\n\nAnders stop je gewoon weer."
KOPPEN = (
    "-----Oorspronkelijk bericht-----\n" + CITAAT,
    "Op 18-12-2026, 10:21 heeft 'Klantenservice' <ks@elders.nl> geschreven:\n\nAnders stop je gewoon weer.",
    "Op 18-12-2026, 10:21 heeft 'Klantenservice | Winkel met een lange naam'\n<ks@elders.nl> geschreven:\n\nAnders stop je gewoon weer.",
    CITAAT,
)


def _mail(tekst, soort="plain"):
    msg = EmailMessage()
    msg.set_content(tekst, subtype=soort)
    return msg


def _outlook_html(eigen, kop):
    """Zoals Outlook mobiel het stuurt: alleen HTML, alles op een regel."""
    regels = "".join(f"<div>{html.escape(r) or '<br>'}</div>" for r in kop.split("\n"))
    return _mail("<html><head><style>p {margin:0}</style></head><body>"
                 f'<div dir="ltr">{eigen}</div><div id="mail-editor-reference-message-container">{regels}'
                 "</div></body></html>", "html")


@pytest.mark.parametrize("kop", KOPPEN)
@pytest.mark.parametrize("maak", [lambda e, k: _mail(f"{e}\n\n{k}"), _outlook_html], ids=["plat", "html"])
def test_outlook_citaat_telt_niet_als_woorden_van_de_klant(maak, kop):
    tekst = K._eigen_tekst(maak("Stuur het filmpje maar.", kop))
    assert tekst == "Stuur het filmpje maar."
    assert _redenen(vraag=tekst) == []


@pytest.mark.parametrize("eigen", [
    "Stop maar met mailen.",
    "Van: mij hoeft het niet.\nStop maar.",
    "Op je vraag of ik al eens schreef: stop maar.",
    "Lange inleiding. " * 300 + "Stop maar.",
], ids=["gewoon", "van-zonder-kop", "op-zonder-datum", "lang"])
def test_echte_stop_boven_het_citaat_blijft_staan(eigen):
    for msg in (_mail(f"{eigen}\n\n{KOPPEN[0]}"), _outlook_html(eigen.replace("\n", "<br>"), KOPPEN[0])):
        assert _redenen(vraag=K._eigen_tekst(msg, None))
