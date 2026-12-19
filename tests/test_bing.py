import time

from backend.services import bing


def _rij(dagen_geleden, **velden):
    return {"Date": f"/Date({int((time.time() - dagen_geleden * 86400) * 1000)})/", **velden}


def test_volume_per_maand_alleen_laatste_drie_maanden(monkeypatch):
    monkeypatch.setattr(bing, "_haal", lambda *a, **k: [_rij(10, Impressions=200), _rij(40, Impressions=100), _rij(200, Impressions=999)])
    assert bing.zoekvolume("x") == 100


def test_fout_is_onbekend_en_geen_nul(monkeypatch):
    monkeypatch.setattr(bing, "_haal", lambda *a, **k: None)
    assert bing.zoekvolume("x") is None
    assert bing.eigen_zoekvragen() == []


def test_eigen_vragen_opgeteld_met_gewogen_positie(monkeypatch):
    monkeypatch.setattr(bing, "_haal", lambda *a, **k: [
        _rij(5, Query="a", Impressions=1, Clicks=1, AvgImpressionPosition=2),
        _rij(12, Query="a", Impressions=3, Clicks=0, AvgImpressionPosition=6)])
    assert bing.eigen_zoekvragen() == [{"query": "a", "impressions": 4, "clicks": 1, "position": 5.0}]
