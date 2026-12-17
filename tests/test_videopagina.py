"""Tab Videopagina in beheer: optellen per stap en per groep, zonder Google."""
from backend.services import videopagina as vp


def _nep(dims, metrics, start, end, veld="landingPage", gebeurtenissen=None, pad=None):
    basis = {"date": "20261217", "sessionSource": "koude-mail", "sessionMedium": "email",
             "deviceCategory": "mobile", "customEvent:cta_location": "hero"}
    r = {d: basis.get(d) for d in dims}
    r.update({m: 2.0 for m in metrics})
    if metrics[0] == "sessions":
        r.update(sessions=10.0, engagedSessions=4.0, userEngagementDuration=80.0, totalUsers=8.0)
        return [r]
    if "eventName" in dims:
        return [{**r, "eventName": "video_start", "totalUsers": 5.0},
                {**r, "eventName": "sign_up", "totalUsers": 1.0}]
    r["totalUsers"] = 3.0 if pad else 8.0
    return [r]


def test_cijfers(monkeypatch):
    monkeypatch.setattr(vp, "_vraag", _nep)
    d = vp.cijfers(("2026-12-01", "2026-12-17"), ("2026-11-01", "2026-11-17"))
    assert d["nu"]["betrokken_pct"] == 40 and d["nu"]["seconden"] == 10
    s = d["nu"]["stappen"]
    assert (s["bezocht"], s["video_start"], s["register"], s["sign_up"], s["video_50"]) == (8, 5, 3, 1, 0)
    assert d["herkomst"][0]["naam"] == "Uit onze mail (maillink)"
    assert d["apparaten"][0] == {"naam": "Telefoon", "bezoekers": 8, "video": 5, "uitgekeken": 0,
                                 "knop": 0, "aangemeld": 1}
    assert len(d["per_dag"]) == 17 and d["per_dag"][-1] == {"dag": "2026-12-17", "bezoekers": 8, "aangemeld": 1}


def test_herkomst():
    assert vp.herkomst("(direct)", "(none)").startswith("Zonder meetcode")
    assert vp.herkomst("google", "organic") == "google / organic"
