import json
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from backend.services import groei_dashboard as gd
from backend.services import herkomst

CONTENT = Path(__file__).resolve().parent.parent / "backend" / "content"


def ts(d):
    return datetime(d.year, d.month, d.day, 12, tzinfo=timezone.utc).timestamp()


def test_herkomst_kanalen():
    k = lambda ref=None, q=None, pad="/": herkomst.kanaal_van(herkomst.uit_bezoek(pad, q or {}, ref))
    assert k() == "Direct"
    assert k("https://www.google.nl/search") == "Google (zoeken)"
    assert k("https://l.instagram.com/") == "Instagram"
    assert k("https://chatgpt.com/") == "AI-assistent"
    assert k("https://omnivaleur.com/blog") == "Direct"
    assert k(pad="/mp") == "Koude mail"
    assert k(q={"utm_source": "tiktok"}) == "TikTok"
    assert k("https://nieuws.voorbeeld.nl/x") == "Website: nieuws.voorbeeld.nl"
    assert herkomst.kanaal_van(None) is None


def test_herkomst_cookie_is_niet_te_vertrouwen():
    h = herkomst.uit_bezoek("/", {"utm_source": "x" * 500}, None)
    assert len(herkomst.uit_cookie(herkomst.naar_cookie(h))["source"]) <= 80
    for kapot in (None, "", "geen json", "%5B1%5D", "a" * 5000):
        assert herkomst.uit_cookie(kapot) is None


def test_actief_telt_geen_automatische_verlenging():
    ma = date(2026, 12, 7)
    job = lambda u, dag, actie, **x: {"user_id": u, "action": actie, "done_at": (ma + timedelta(dag)).isoformat() + "T10:00:00Z", **x}
    jobs = [job("a", 0, "create"), job("a", 2, "create"),          # twee dagen: actief
            job("b", 0, "create"), job("b", 0, "create"),          # een dag: niet
            job("c", 0, "extend"), job("c", 3, "content_refresh"),  # automatisch: niet
            job("d", 1, "delete", reden="elders_verkocht")]        # verkoop verwerkt: actief
    assert gd.actief_per_week(gd.activiteit({}, jobs), [ma]) == [2]
    # samenvoegen met de bewaarde geschiedenis verandert niets en telt niets dubbel
    assert gd.activiteit(gd.activiteit({}, jobs), jobs) == gd.activiteit({}, jobs)


def test_winst_en_mijlpaal():
    inst = json.loads((CONTENT / "groei_instellingen.json").read_text())
    # De MRR is al zonder btw: er gaat geen 21% meer af. Stripe rekent over het bedrag met btw.
    dag = date(2026, 12, 24)
    assert gd.winst_per_maand(300, 15, inst, dag) == round(300 - 300 * 1.21 * 0.014 - 15 * 0.35 - 97, 2)
    assert gd.winst_per_maand(300, 15, inst, date(2026, 10, 5)) - gd.winst_per_maand(300, 15, inst, dag) == 35   # kosten van toen
    assert gd.winst_per_maand(300, 15, inst, date(2026, 8, 5)) is None   # kosten toen onbekend
    assert gd.winst_per_maand(None, None, inst) is None
    assert gd.mijlpaal(inst, date(2027, 1, 1))["winst"] == 1200


def test_effect_is_voorzichtig():
    weken = [(date(2026, 11, 2) + timedelta(7 * i)).isoformat() for i in range(8)]
    reeksen = {"bezoek": [100, 100, 100, 100, 150, 150, 150, 40], "betalers": [1, 1, 1, 1, 2, 2, 2, 2]}
    e = {"datum": "2026-11-28", "metriek": "bezoek"}
    assert gd.effect(e, weken, reeksen)["status"] == "beter"
    assert gd.effect({**e, "metriek": "betalers"}, weken, reeksen)["status"] == "te weinig data"
    assert gd.effect({**e, "datum": "2026-12-14"}, weken, reeksen)["status"] == "te vroeg"
    assert gd.effect({**e, "datum": "2999-01-01"}, weken, reeksen)["status"] == "gepland"
    # 5 of 6 aanmeldingen per week is toeval, geen verbetering
    r = {"aanmeldingen": [5, 5, 5, 5, 6, 6, 6, 0]}
    assert gd.effect({**e, "metriek": "aanmeldingen"}, weken, r)["status"] == "geen duidelijk verschil"


def test_effect_trekt_geen_conclusie_uit_kleine_groepen():
    weken = [f"2026-{m:02}-{d:02}" for m, d in ((10, 5), (10, 12), (10, 19), (10, 26), (11, 9), (11, 16), (11, 23), (11, 30))]
    e = {"metriek": "geactiveerd_pct", "datum": "2026-11-04"}
    pct = {"geactiveerd_pct": [50, 50, 50, 50, 25, 25, 25, 25]}
    assert gd.effect(e, weken, {**pct, "aanmeldingen": [2] * 8})["status"] == "te weinig data"
    assert gd.effect(e, weken, {**pct, "aanmeldingen": [5] * 8})["status"] == "geen duidelijk verschil"
    assert gd.effect(e, weken, {**pct, "aanmeldingen": [50] * 8})["status"] == "slechter"
    # betalers lopen vanzelf op: elke week een erbij is geen verbetering door de wijziging
    uit = gd.effect({**e, "metriek": "betalers"}, weken, {"betalers": [10, 11, 12, 13, 14, 15, 16, 17]})
    assert (uit["voor"], uit["na"], uit["status"]) == (1, 1, "te weinig data")


def test_bezoek_van_voor_de_meting_is_onbekend():
    weken = [date(2026, 6, 29), date(2026, 7, 6), date(2026, 7, 13), date(2026, 7, 20)]
    dag = datetime(2026, 7, 15, tzinfo=timezone.utc).timestamp()
    assert gd.bezoek_per_week({dag: 80}, weken) == [None, None, 80, 0]
    assert gd.bezoek_per_week(None, weken) == [None] * 4


def test_plan_volgt_de_lijstprijs_niet_de_korting():
    subs = [{"status": "active", "maand_cent": 2999, "lijst_cent": 4900}, {"status": "active", "maand_cent": 825.6, "lijst_cent": 9900}]
    assert [p["plan"] for p in gd.per_plan(subs)] == ["Light", "Ultra"]


def test_bouw_zonder_stripe_en_bezoek_toont_onbekend_niet_nul():
    maandagen = [date(2026, 11, 30), date(2026, 12, 7), date(2026, 12, 14)]
    nu = datetime.now(timezone.utc).timestamp()
    u = {"id": "1", "email": "a@b.nl", "aangemeld": nu - 3600, "bevestigd": True, "bron": None, "herkomst": {"ref": "google.nl"}}
    uit = gd.bouw(maandagen=maandagen, gebruikers=[u], items=[], jobs=[], subs=None, eerste=None,
                  klant_van_user={}, verwijzingen={}, door_mail=set(), tabel={}, bezoek_per_dag=None)
    assert uit["reeksen"]["betalers"] == [None] * 3 and uit["reeksen"]["winst"] == [None] * 3
    assert uit["trechter"]["nu"]["betaalt"] is None and uit["trechter"]["nu"]["bezoek"] is None
    assert uit["klanten"][0]["bron"] == "Google (zoeken)" and uit["klanten"][0]["neigt"] == "twijfelt"
    assert uit["plannen"] is None


def test_inhoudsbestanden_kloppen():
    for r in json.loads((CONTENT / "marktradar.json").read_text()):
        assert set(r) >= {"datum", "soort", "bedrijf", "wat", "les", "bron"}
        assert r["soort"] in ("concurrent", "succesverhaal")
        date.fromisoformat(r["datum"])
    for e in json.loads((CONTENT / "experimenten.json").read_text()):
        assert e["metriek"] in gd.EXPERIMENT_METRIEKEN
        date.fromisoformat(e["datum"])


def test_middleware_zet_cookie_alleen_op_openbare_paginas():
    from fastapi import FastAPI
    from fastapi.responses import HTMLResponse
    from fastapi.testclient import TestClient
    app = FastAPI()
    app.middleware("http")(herkomst.middleware)
    for pad in ("/", "/app"):
        app.get(pad)(lambda: HTMLResponse("<p>x</p>"))
    c = TestClient(app, base_url="https://omnivaleur.com")
    assert herkomst.COOKIE not in c.get("/app").headers.get("set-cookie", "")
    assert herkomst.COOKIE in c.get("/", headers={"referer": "https://google.com/"}).headers["set-cookie"]
    assert "set-cookie" not in c.get("/").headers   # de eerste herkomst blijft staan


def test_behoud_telt_alleen_rijpe_weken():
    start = ts(date(2026, 11, 2))
    dag = 86400
    gebruikers = [{"id": "u", "aangemeld": start}]
    jobs = [{"user_id": "u", "action": "create", "done_at": datetime.fromtimestamp(start + d * dag, timezone.utc).isoformat()}
            for d in (1, 2)]
    uit = gd.behoud(gebruikers, gd.activiteit({}, jobs), [{"klant": "k", "status": "active", "ended_at": None, "maand_cent": 999}],
                    {"k": start + 8 * dag}, {"u": "k"}, start - dag, start + 30 * dag)[0]
    assert uit["weken"]["1"] == {"van": 1, "actief": 1, "betaalt": 0}
    assert uit["weken"]["4"] == {"van": 1, "actief": 0, "betaalt": 1}
    assert uit["weken"]["8"] is None


def test_mrr_opbouw():
    maandagen = [date(2026, 11, 2), date(2026, 11, 9)]
    subs = [{"klant": "oud", "ended_at": ts(date(2026, 11, 10)), "maand_cent": 1999},
            {"klant": "nieuw", "ended_at": None, "maand_cent": 999},
            {"klant": "blijft", "ended_at": None, "maand_cent": 2999}]
    eerste = {"oud": ts(date(2026, 10, 1)), "blijft": ts(date(2026, 10, 1)), "nieuw": ts(date(2026, 11, 11))}
    standen = {"2026-11-02": {"blijft": 1999}, "2026-11-09": {"blijft": 2999}}
    w1, w2 = gd.mrr_opbouw(subs, eerste, maandagen, standen, ts(date(2026, 11, 20)))
    assert (w1["nieuw"], w1["weg"], w1["upgrade"]) == (0, 0, 0)
    assert (w2["nieuw"], w2["weg"], w2["upgrade"], w2["downgrade"]) == (9.99, 19.99, 10.0, 0)


def test_strandt_telt_op_tot_aanmeldingen_en_splitst_apparaat():
    u = [{"id": i, "aangemeld": 100, "apparaat": a} for i, a in
         (("a", "telefoon"), ("b", "computer"), ("c", None), ("d", None), ("e", "computer"))] + [{"id": "z", "aangemeld": 999}]
    s = gd.strandt(u, Counter({"b": 30, "c": 29}), {"b", "c", "e"}, {"c": "telefoon"}, 0, 500)
    assert [s[k] for k in ("geen_extensie", "niets", "klein", "groot")] == [2, 1, 1, 1]
    assert s["apparaat"] == {"telefoon": {"n": 2, "extensie": 1}, "computer": {"n": 2, "extensie": 2}, "onbekend": {"n": 1, "extensie": 0}}
    assert gd.strandt(u, Counter(), None, {}, 0, 500) is None   # niet te lezen is onbekend, geen nul


def test_aanmelding_bewaart_alleen_een_bekend_apparaat(monkeypatch):
    import asyncio
    from types import SimpleNamespace as N
    from backend.api import auth
    gezien = []
    client = N(auth=N(sign_up=lambda d: gezien.append(d["options"].get("data")) or N(user=N(id="1"))))
    monkeypatch.setattr(auth, "verse_auth_client", lambda: client)
    monkeypatch.setattr(auth, "get_db", lambda: None)
    monkeypatch.setattr(auth, "registreer_verwijzing", lambda *a: None)
    for waarde in ("telefoon", "<script>", None):
        asyncio.run(auth.register(auth.AuthRequest(email="a@b.nl", password="x", apparaat=waarde)))
    assert gezien == [{"apparaat": "telefoon"}, None, None]
