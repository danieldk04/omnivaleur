"""scripts/klantonderzoek.py: patronen en uitvoer op nepgegevens (de database zelf wordt niet aangeraakt)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import klantonderzoek as KO  # noqa: E402


def _rij(nr, **kw):
    r = {k: None for k in KO.KOLOMMEN}
    r.update(pseudoniem=f"K{nr:02d}", email=f"x{nr}@example.com", plan="pro", status="active", artikelen=10,
           import_gelukt=0, live_per_kanaal="-", aantal_kanalen_live=0, verkocht=0, omzet_verkocht=0.0,
           via_code=False, extensie_dagen_stil=1, inkoop_ingevuld_pct=0)
    r.update(kw)
    return r


def test_patronen_telt_en_noemt_n():
    rijen = [_rij(1, artikelen=500, live_per_kanaal="marktplaats 400, vinted 100", aantal_kanalen_live=2, verkocht=3, omzet_verkocht=90.0),
             _rij(2, extensie_dagen_stil=20), _rij(3, extensie_dagen_stil=None, via_code=True)]
    tekst = "\n".join(KO.patronen(rijen))
    assert "n = 3" in tekst
    assert "K02, K03" in tekst  # slapers
    assert "marktplaats 1" in tekst and "vinted 1" in tekst
    assert "Via een verwijslink binnengekomen: 1 van 3" in tekst


def test_markdown_zonder_namen_bevat_geen_mailadres():
    rijen = [_rij(1)]
    assert "example.com" not in KO.markdown(rijen, met_namen=False)
    assert "example.com" in KO.markdown(rijen, met_namen=True)


def test_geen_klanten():
    assert KO.patronen([]) == ["Geen klanten gevonden."]
