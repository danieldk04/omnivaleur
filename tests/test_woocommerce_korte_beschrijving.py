"""De korte beschrijving (vaak de maten) gaat mee in de advertentietekst.

Draaien: python3.13 tests/test_woocommerce_korte_beschrijving.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from backend.services.woocommerce_scan import naar_scanregel  # noqa: E402


def tekst(lang, kort):
    return naar_scanregel({"id": 1, "name": "x", "description": lang,
                           "short_description": kort})["description"]


def test_korte_beschrijving_gaat_mee():
    assert tekst("<p>Over de steen.</p>", "<p>ca. 18-20 mm</p>") == "Over de steen.\n\nca. 18-20 mm"


def test_niet_dubbel():
    assert tekst("<p>Over de steen. ca. 18 mm</p>", "<p>ca. 18 mm</p>") == "Over de steen. ca. 18 mm"
    assert tekst("<p>Kort.</p>", "<p>Kort. En meer.</p>") == "Kort. En meer."


def test_een_van_beide_leeg():
    assert tekst("", "ca. 5 cm") == "ca. 5 cm"
    assert tekst("Lang", "") == "Lang"
    assert tekst("", "") is None


if __name__ == "__main__":
    for naam, proef in list(globals().items()):
        if naam.startswith("test_"):
            proef()
            print("ok", naam)
