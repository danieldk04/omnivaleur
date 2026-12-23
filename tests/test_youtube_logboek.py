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
            "metingen": [{"datum": "x", "dagen": 7, "kijk_pct": pct, "pct30": 60, "kijk_s": 170, "weergaven": weergaven, "aanmeldingen": aanm}], **extra}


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


def test_lengte_telt_in_seconden_niet_in_percentage():
    """Een langere video verliest altijd op percentage; dat mag hem niet de verliezer maken."""
    d = {"videos": []}
    for i in range(8):
        x = _video(i, "gefilmd", 30 if i % 2 else 45)
        x["varianten"]["lengte"] = "8-10" if i % 2 else "5-7"
        x["metingen"][0]["kijk_s"] = 230 if i % 2 else 160
        d["videos"].append(x)
    assert lb.advies(d)["lengte"]["winnaar"] == "8-10"


def test_elke_vierde_video_is_geen_zoekvraag():
    d = {"videos": [{"zoekwoord": f"q{i}", "soort": "vraag", "routine": True} for i in range(3)],
         "onderwerpen": [{"zoekwoord": "a", "soort": "vraag", "gb": 9000, "us": 9000}, {"zoekwoord": "b", "soort": "handleiding", "gb": 0, "us": 0}]}
    assert lb.kies_onderwerp(d)[0]["zoekwoord"] == "b"
    d["videos"][-1]["soort"] = "handleiding"
    assert lb.kies_onderwerp(d)[0]["zoekwoord"] == "a"


def test_korte_videolink_telt_alleen_mensen(monkeypatch):
    from fastapi.testclient import TestClient
    from backend import main
    geteld = []
    monkeypatch.setattr(main, "_tel_videoklik", geteld.append)
    c = TestClient(main.app)
    klik = {"sec-fetch-mode": "navigate", "sec-fetch-dest": "document"}
    r = c.get("/v/algorithm", headers={"user-agent": "Mozilla/5.0 (iPhone)", **klik}, follow_redirects=False)
    assert r.status_code == 307 and "utm_campaign=yt-vinted-algorithm" in r.headers["location"]
    c.get("/v/algorithm", headers={"user-agent": "Googlebot/2.1", **klik}, follow_redirects=False)
    c.get("/v/algorithm", headers={"user-agent": "Mozilla/5.0 (Windows NT 10.0)"}, follow_redirects=False)      # linkcontrole
    assert c.get("/v/bestaat-niet", headers={"user-agent": "Mozilla"}, follow_redirects=False).status_code == 307
    assert geteld == ["yt-vinted-algorithm"]


def test_site_en_logboek_gebruiken_dezelfde_campagne():
    from backend.content.artikel_video import VIDEOS
    log = {x["id"]: x["campagne"] for x in json.loads(lb.BESTAND.read_text())["videos"]}
    assert all(log[v["id"]] == v["campagne"] for v in VIDEOS.values())
    assert len({v["kort"] for v in VIDEOS.values()}) == len(VIDEOS)


def test_elk_onderwerp_heeft_een_serie_en_een_bestaande_volgende_stap():
    from backend.tools_data import TOOLS
    d = json.loads(lb.BESTAND.read_text())
    tools = {"/tools/" + t["slug"]["en"] for t in TOOLS}
    for x in d["videos"] + d["onderwerpen"]:
        assert x["serie"] in d["series"], x.get("zoekwoord")
    for t in d["onderwerpen"]:
        assert t["naar"] in tools | {"/", "/register"} or t["naar"].startswith("/vs/"), t["naar"]


def test_routinevideo_had_eerst_een_klikidee():
    """Daniel, 23-12-2026: eerst titel en thumbnail, dan pas de video. Zonder vijf vergeleken ideeën komt hij niet in het logboek."""
    for x in json.loads(lb.BESTAND.read_text())["videos"]:
        if x.get("routine"):
            assert len(x["klikideeen"]) >= 5 and x["belofte"]


def test_eindscherm_wijst_naar_de_nieuwste_uit_dezelfde_serie():
    d = {"videos": [{"id": "1", "serie": "a"}, {"id": "2", "serie": "a"}, {"id": "3", "serie": "b"}]}
    assert lb.vorige_in_serie(d, "a")["id"] == "2"
    assert lb.vorige_in_serie(d, "c") is None
