"""De maandagronde mag handwerk en lopende tests niet overschrijven (21-12-2026)."""
import json
from datetime import date

from backend.content import evaluator


def _r(slug, **k):
    return {"slug": slug, "intent_key": f"nl:B:{slug}", "translation_of": None, "verdict": "striking",
            "score": 10.0, "days_since_change": 200, **k}


def _logboek(tmp_path, monkeypatch, regels):
    pad = tmp_path / "log.json"
    pad.write_text(json.dumps(regels))
    monkeypatch.setattr(evaluator, "LOGBOEK", pad)


def test_beschermt_gewijzigd_controle_en_tweeling(tmp_path, monkeypatch):
    vandaag = date.today().isoformat()
    _logboek(tmp_path, monkeypatch, [
        {"datum": vandaag, "status": "loopt", "slugs": ["hand", "tweeling-nl"], "controle": ["controle"]},
        {"datum": "2020-01-01", "status": "loopt", "slugs": ["lang-geleden"]},
        {"datum": None, "status": "niet gedaan", "slugs": ["nooit"]},
    ])
    uit = evaluator.refresh_candidates([
        _r("hand"), _r("controle"), _r("bron"), _r("tweeling-nl", translation_of="nl:B:bron"),
        _r("net-herschreven", days_since_change=7), _r("lang-geleden"), _r("nooit"), _r("vrij", days_since_change=None),
    ])
    assert [r["slug"] for r in uit] == ["lang-geleden", "nooit", "vrij"]


def test_echte_logboek_beschermt_de_gids_van_19_december():
    slugs = evaluator.beschermde_slugs(date(2026, 12, 28))
    assert {"best-time-to-post-on-vinted", "vinted-clothing-automation"} <= slugs
    assert "best-time-to-post-on-vinted" not in evaluator.beschermde_slugs(date(2027, 3, 1))
