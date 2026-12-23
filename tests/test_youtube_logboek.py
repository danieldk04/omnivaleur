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
    assert plek == date(2027, 1, 2)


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


def _proef(weergaven, eigen, pct=40):
    d = {"videos": [_video(i, "animatie", 40, w) for i, w in enumerate(weergaven)], "ideeen": [{"id": "i1", "soort": "vorm", "idee": "x"}, {"id": "i2", "soort": "titel", "idee": "y"}]}
    d["videos"] += [_video(20 + i, "animatie", pct, w, idee="i1", routine=True) for i, w in enumerate(eigen)]
    return d


def test_een_goede_proef_is_nog_geen_regel():
    o = lambda *a, **k: lb.oordeel(_proef(*a, **k), {"id": "i1"})[0]
    assert o([100, 100, 100], []) == "open"
    assert o([100, 100], [900]) == "loopt"
    assert o([100, 100, 100], [300]) == "herhalen"
    assert o([100, 100, 100], [300, 200]) == "regel"
    assert o([100, 100, 100], [300, 90]) == "af"
    assert o([100, 100, 100], [40]) == "af"
    assert o([100, 100, 100], [900], pct=15) == "af"      # veel klikken maar niemand kijkt


def test_om_en_om_een_proef_en_nooit_twee_keer_dezelfde_soort():
    d = _proef([100, 100, 100], [300])
    assert lb.kies_idee(d) is None                         # net een proef gehad
    d["videos"].append(_video(30, "animatie", 40, 100, routine=True))
    assert lb.kies_idee(d)["id"] == "i2"
    d["ideeen"][1]["wacht"] = "cijfers van Daniel"
    assert lb.kies_idee(d) is None


def test_uitschieter_is_ten_opzichte_van_het_eigen_kanaal():
    import sys
    sys.path.insert(0, str(ROOT / "scripts/video/long"))
    import concurrenten as c
    v = lambda w, sec=300, dagen=30: {"weergaven": w, "sec": sec, "dagen": dagen, "titel": "t"}
    assert [x["keer"] for x in c.uitschieters([v(100)] * 9 + [v(1000)])] == [10.0]
    assert c.uitschieters([v(5)] * 9 + [v(1000)]) == []            # te klein kanaal
    assert c.uitschieters([v(100)] * 9 + [v(9000, sec=40)]) == []  # Shorts tellen niet mee
    assert c.seconden("PT1H2M3S") == 3723
