"""Het leerlogboek van de lange YouTube-video's: geen conclusie op te weinig cijfers, en één wijziging per video."""
import importlib.util
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_s = importlib.util.spec_from_file_location("yt_logboek", ROOT / "scripts/video/long/logboek.py")
lb = importlib.util.module_from_spec(_s)
_s.loader.exec_module(lb)


def _video(n, stijl, pct, weergaven=200, aanm=0, **extra):
    return {"id": str(n), "openbaar": f"2027-01-{n + 1:02d}", "zoekwoord": f"z{n}",
            "varianten": {"stijl": stijl, "opening": "probleem", "lengte": "5-7"},
            "metingen": [{"datum": "x", "dagen": 7, "kijk_pct": pct, "weergaven": weergaven, "aanmeldingen": aanm}], **extra}


def _set(aantal, film=50, anim=35, **k):
    return {"videos": [_video(i, "gefilmd" if i % 2 else "animatie", film if i % 2 else anim, **k) for i in range(aantal)]}


def test_te_weinig_videos_geeft_geen_winnaar():
    assert lb.advies(_set(6))["stijl"]["winnaar"] is None


def test_genoeg_videos_en_duidelijk_verschil_geeft_winnaar():
    assert lb.advies(_set(8))["stijl"]["winnaar"] == "gefilmd"


def test_klein_verschil_of_weinig_weergaven_telt_niet():
    assert lb.advies(_set(8, film=40, anim=38))["stijl"]["winnaar"] is None
    assert lb.advies(_set(8, weergaven=10))["stijl"]["winnaar"] is None


def test_alleen_gelijke_leeftijd_wordt_vergeleken():
    d = _set(8)
    for x in d["videos"]:
        x["metingen"][0]["dagen"] = 40
    assert lb.advies(d)["stijl"]["varianten"]["gefilmd"]["videos"] == 0


def test_volgende_video_verandert_precies_een_ding():
    for aantal in range(1, 9):
        d = _set(aantal)
        keus, test = lb.volgende_varianten(d)
        vast = {f: a["winnaar"] for f, a in lb.advies(d).items() if a["winnaar"]}
        vorige = {**d["videos"][-1]["varianten"], **vast}
        assert [f for f in keus if keus[f] != vorige[f]] == [test]


def test_plek_is_vrij_en_minstens_drie_dagen_vooruit():
    d = {"videos": [{"openbaar": "2026-12-31"}]}
    plek = date.fromisoformat(lb.volgende_plek(d, date(2026, 12, 28)))
    assert plek == date(2027, 1, 3)


def test_daniel_keurt_de_eerste_zes_van_de_routine_goed():
    d = {"videos": [{"routine": False, "akkoord": True}] * 2 + [{"routine": True, "akkoord": True}] * 5}
    assert lb.moet_goedkeuren(d)
    d["videos"].append({"routine": True, "akkoord": True})
    assert not lb.moet_goedkeuren(d)


def test_echt_logboek_klopt():
    d = json.loads(lb.BESTAND.read_text())
    for x in d["videos"]:
        assert x["campagne"].startswith("yt-") and len(x["campagne"]) <= 40
        assert all(x["varianten"][f] in v for f, v in lb.FACTOREN.items())
    woorden = [t["zoekwoord"] for t in d["onderwerpen"]]
    assert len(woorden) == len(set(woorden))
