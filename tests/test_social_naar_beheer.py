"""Gesprekken op /beheer: geen namen, geen concepten, elke plaatsing een keer."""
import importlib
import json

import pytest


@pytest.fixture
def snb(tmp_path, monkeypatch):
    monkeypatch.setenv("SOCIAL_MAP", str(tmp_path))
    import scripts.social_naar_beheer as m
    m = importlib.reload(m)
    vandaag = f"{m.datetime.now():%Y-%m-%d}"
    basis = {"datum": vandaag, "platform": "facebook", "url": "https://www.facebook.com/groups/475505744810925/posts/1/", "auteur": "Jan Jansen", "tekst": "hoi"}
    rijen = [{**basis, "soort": "alternatief"}, {**basis, "datum": "2099-01-01", "antwoorden": 2, "meting": True, "meting_datum": "x"},
             {**basis, "tekst": "concept", "status": "klaargezet"}, {**basis, "tekst": "oud", "datum": "2020-01-01"}]
    (tmp_path / "gedaan.jsonl").write_text("\n".join(json.dumps(r) for r in rijen))
    (tmp_path / "groepen.json").write_text(json.dumps({"bruikbaar": ["Vinted Pro (NL) (475505744810925, prive)"]}))
    return m


def test_plaatsing_een_keer_met_meting_en_zonder_naam(snb):
    b = snb.berichten()
    assert len(b) == 1
    assert b[0]["antwoorden"] == 2 and b[0]["soort"] == "klacht" and b[0]["datum"] < "2099" and b[0]["waar"] == "Vinted Pro"
    assert "Jan Jansen" not in json.dumps(snb.overzicht())


def test_klacht_vast_onderwerp_en_niet_dubbel(snb, capsys):
    k = ["klacht", "--over", "Vendoo", "--waar", "youtube", "--wat", "te duur", "--url", "https://a.b/1", "--onderwerp"]
    assert snb.main(k + ["bestaat_niet"]) == 1
    snb.main(k + ["te_duur"])
    snb.main(k + ["te_duur"])
    assert [(x["onderwerp"], x["aantal"], x["over"]) for x in snb.klachten()] == [("Te duur", 1, ["Vendoo"])]


def test_staat_op_het_scherm_dat_daniel_opent():
    """/beheer toont groei.html; op 22-12 stond Gesprekken eerst in het oude, nergens gelinkte beheer.html."""
    import re
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    pagina = re.search(r'@app\.get\("/beheer"\).*?FRONTEND / "([\w.]+)"', (root / "backend/main.py").read_text(), re.S)[1]
    html = (root / "frontend" / pagina).read_text()
    assert 'id="gs-klachten"' in html and "/beheer/details#gesprekken" in html
    assert 'id="gesprekken"' in (root / "frontend/details.html").read_text()
