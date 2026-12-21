import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import concurrent_monitor as m


def test_prijzen_normaliseren():
    assert m.prijzen_in("Pro € 9,99 per maand en €9.99, ook 14 € en £29") == ["£29", "€14", "€9.99"]


def test_eerste_meting_en_gelijk_geeft_geen_wijziging():
    assert m.vergelijk(None, ["€9"]) is None
    assert m.vergelijk(["€9", "€19"], ["€19", "€9"]) is None


def test_prijsverhoging_wordt_gezien():
    v = m.vergelijk(["€9", "€19"], ["€12", "€19"])
    assert v == {"erbij": ["€12"], "eraf": ["€9"]}


def test_tekst_haalt_scripts_weg():
    assert m.tekst_van("<script>var x='€5'</script><p>€9</p>") == "€9"


def test_lead_signalen_filter():
    import importlib.util, pathlib
    sp = importlib.util.spec_from_file_location("ls", pathlib.Path(__file__).resolve().parent.parent / "scripts" / "lead_signalen.py")
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    assert m.relevant({"titel": "Welke tool voor Vinted en Marktplaats?", "tekst": ""})
    assert not m.relevant({"titel": "Fluffy Cat with Blue Whiskers", "tekst": "Garmin app"})
    assert not m.relevant({"titel": "Vinted kerstkrans", "tekst": "mooie dag"})


def test_lead_signalen_lead_of_info():
    import importlib.util, pathlib
    sp = importlib.util.spec_from_file_location("ls2", pathlib.Path(__file__).resolve().parent.parent / "scripts" / "lead_signalen.py")
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    assert m.soort({"titel": "Crosslee werkt niet met Marktplaats", "tekst": "", "url": "https://x.nl/a"}) == "lead"
    assert m.soort({"titel": "Flyp review", "tekst": "flyp crosslist poshmark", "url": "https://z.com"}) == "info"
