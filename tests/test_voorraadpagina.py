from datetime import datetime, timedelta, timezone
from pathlib import Path

from fastapi.testclient import TestClient

from backend.services import herkomst, voorraadpagina as vp

NAV = {"sec-fetch-mode": "navigate", "sec-fetch-dest": "document", "user-agent": "Mozilla/5.0 Chrome/140"}


def _l(titel="Stoel", sid=7, cent=2550, soort="FIXED", foto="//images.marktplaats.com/a.jpg"):
    return {"title": titel, "sellerInformation": {"sellerId": sid}, "priceInfo": {"priceCents": cent, "priceType": soort},
            "imageUrls": [foto]}


def _pagina(**kw):
    p = vp.nieuwe_pagina("Zolder & Co", "marktplaats", 1412, [{"titel": "Stoel", "cent": 2550, "foto": "https://images.marktplaats.com/a.jpg"}])[1]
    return {**p, **kw}


def _client(monkeypatch, pagina):
    from backend import main
    geteld = []
    monkeypatch.setattr(vp, "lees", lambda c: pagina)
    monkeypatch.setattr(vp, "tel_bezoek", geteld.append)
    return TestClient(main.app, follow_redirects=False), geteld


def test_alleen_eigen_advertenties_met_foto_prijs_eerst():
    rijen = [_l("Kan", cent=0, soort="FAST_BID"), _l(), _l(), _l("Van een ander", sid=8), _l("Gereserveerd", cent=0, soort="RESERVED"), _l("Vreemde foto", foto="https://evil.example/a.jpg")]
    n, vb = vp.uit_zoekantwoord({"totalResultCount": 40, "listings": rijen}, 7)
    assert n == 40 and [v["titel"] for v in vb] == ["Stoel", "Kan"]
    assert [vp._prijs(v["cent"]) for v in vb] == ["€ 25,50", "Bieden"]


def test_plan_past_bij_aantal():
    assert [vp.plan_voor(n)[0] for n in (250, 251, 1500, 1501)] == ["Pro", "Plus", "Plus", "Ultra"]


def test_loting_is_vast_en_ongeveer_half_om_half():
    assert vp.groep("A@b.nl ") == vp.groep("a@b.nl")
    n = sum(vp.groep(f"lead{i}@voorbeeld.nl") == "voorraad" for i in range(2000))
    assert 900 < n < 1100


def test_pagina_toont_aantal_en_schermt_html_af(monkeypatch):
    c, geteld = _client(monkeypatch, _pagina(naam="<script>x</script>"))
    r = c.get("/jouw/abcdefghijkl", headers=NAV)
    assert r.status_code == 200 and "1.412 advertenties" in r.text and "€ 25,50" in r.text and "Plus" in r.text
    assert "<script>x" not in r.text and "[[" not in r.text
    assert "noindex" in r.headers["x-robots-tag"] and geteld == ["abcdefghijkl"]


def test_linkcontrole_telt_niet(monkeypatch):
    c, geteld = _client(monkeypatch, _pagina())
    c.get("/jouw/abcdefghijkl", headers={"user-agent": "Mozilla/5.0"})
    c.get("/jouw/abcdefghijkl?intern=1", headers=NAV)
    assert geteld == []


def test_verlopen_of_onbekend_gaat_naar_de_video(monkeypatch):
    oud = (datetime.now(timezone.utc) - timedelta(days=61)).isoformat()
    for p in (None, _pagina(gemaakt=oud)):
        r = _client(monkeypatch, p)[0].get("/jouw/abcdefghijkl")
        assert r.status_code == 307 and "/mp-video" in r.headers["location"]


def test_vreemde_code_vraagt_de_database_niet():
    assert vp.lees("a' or 1=1") is None


def test_aanmelding_via_pagina_telt_als_koude_mail():
    assert herkomst.kanaal_van({"pad": "/jouw/abcdefghijkl"}) == "Koude mail"


def test_prijzen_gelijk_aan_de_openbare_prijslijst():
    nl = (Path(__file__).parent.parent / "frontend/nl.html").read_text(encoding="utf-8").replace(" ", "")
    assert all(prijs.replace(" ", "") in nl for _, _, prijs in vp.PLANNEN)
