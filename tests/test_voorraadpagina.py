from datetime import datetime, timedelta, timezone
from pathlib import Path

from fastapi.testclient import TestClient

from backend.services import herkomst, voorraadpagina as vp

NAV = {"sec-fetch-mode": "navigate", "sec-fetch-dest": "document", "user-agent": "Mozilla/5.0 Chrome/140"}


def _l(titel="Stoel", sid=7, cent=2550, soort="FIXED", foto="//images.marktplaats.com/a.jpg", cat=22):
    return {"title": titel, "sellerInformation": {"sellerId": sid}, "priceInfo": {"priceCents": cent, "priceType": soort},
            "imageUrls": [foto], "categoryId": cat}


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


def test_voorbeelden_alleen_uit_rubrieken_die_ook_op_vinted_kunnen():
    nummers = vp.rubrieken_voor_vinted()
    assert len(nummers) > 500  # leest de tabellen van de extensie; verandert de opmaak daar, dan valt dit om
    assert {22, 744, 1655, 1400} <= nummers  # ringen, effectpedalen, Nintendo DS, fotostudio
    assert not {266, 256, 1398, 2752} & nummers  # sanitair, verzenddozen, elektronicaonderdelen, modelbouwvliegtuigen
    rijen = [_l("Hygienebox", cat=266), _l("Ring"), _l("Zonder rubriek", cat=None), _l("Volvo 760")]
    assert [v["titel"] for v in vp.uit_zoekantwoord({"listings": rijen}, 7, ["volvo"])[1]] == ["Ring"]


def test_plan_past_bij_aantal():
    assert [vp.plan_voor(n)[0] for n in (250, 251, 1500, 1501)] == ["Pro", "Plus", "Plus", "Ultra"]


def test_pagina_toont_aantal_en_schermt_html_af(monkeypatch):
    c, geteld = _client(monkeypatch, _pagina(naam="<script>x</script>", voornaam="Jan", rubrieken=[["Stoelen", 9]], voorbeelden=[
        {"titel": "</script><b>kwaad", "cent": 2550, "foto": "https://images.marktplaats.com/a.jpg"}]))
    r = c.get("/jouw/abcdefghijkl", headers=NAV)
    assert r.status_code == 200 and "1.412 advertenties" in r.text and "€ 25,50" in r.text and "Plus" in r.text
    assert "Jan, zet" in r.text and "<b>9</b> Stoelen" in r.text and "</script><b>kwaad" not in r.text
    assert r.text.split("<template")[0].count('<article class="pa ') == 4 and "2 cent per artikel" in r.text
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


def test_rubrieken_grootste_eerst_zonder_hoofdrubriek():
    f = [{"type": "CategoryTreeFacet", "categories": [{"label": "Muziek", "parentId": None, "histogramCount": 99},
          {"label": "Bas | Gitaar", "parentId": 1, "histogramCount": 2}, {"label": "Effecten", "parentId": 1, "histogramCount": 5}]}]
    assert vp.rubrieken({"facets": f}) == [["Effecten", 5], ["Bas: Gitaar", 2]] and vp.rubrieken({}) == []


def test_youtube_krijgt_een_verwijzer():
    """Zonder verwijzer toont YouTube fout 153 in plaats van de video."""
    t = (Path(__file__).parent.parent / "frontend/voorraad.html").read_text(encoding="utf-8")
    assert 'referrerpolicy="strict-origin"' in t


def test_bieden_gaat_mee_naar_2dehands_maar_niet_naar_vinted_en_ebay():
    """2dehands neemt Bieden over (klantenservice-brein); Vinted en eBay hebben een bedrag nodig."""
    uit = vp.vul("[[MARKT]]", _pagina(voorbeelden=[{"titel": "Game", "cent": None, "foto": "https://images.marktplaats.com/a.jpg"}]))
    assert uit.count('<p class="prijs">Bieden</p>') == 2 and uit.count('<p class="prijs">Jouw prijs</p>') == 2


def _vragen(**kw):
    from backend.services import voorraad_vragen as vv
    return vv.vragen(_pagina(**kw), "marktplaats", "Plus", "€ 29,99", "Ongeveer 2 cent")


def test_vragen_passen_bij_deze_verkoper():
    v = dict(_vragen(hoofdrubriek="Spelcomputers en Games", bieden=True, website="winkel.example", shopsysteem="Shopify"))
    assert "Kan ik mijn spelcomputers en games ook echt op Vinted en eBay kwijt?" in v
    assert any("Bieden" in q for q in v) and "Shopify-winkel" in v["Kan winkel.example ook mee?"]
    assert "Moet ik mijn 1.412 advertenties opnieuw maken?" in v
    zonder = dict(_vragen())
    assert not any("winkel.example" in q or "Bieden" in q for q in zonder) and any("€ 25,50" in q for q in zonder)


def test_geen_belofte_voor_een_rubriek_die_nog_niet_kan():
    v = _vragen(hoofdrubriek="Auto-onderdelen")
    assert not v[0][1].startswith("Ja") and "Nog niet alles" in v[0][1]


def test_eigen_vraag_van_de_lead_staat_bovenaan_en_is_ontsnapt():
    uit = vp.vul("[[VRAGEN]]", _pagina(eigen_vragen=[["Werkt het voor <b>tickets</b>?", "Antwoord"]]))
    assert uit.startswith("<details open><summary>Werkt het voor &lt;b&gt;tickets")


def test_alleen_eerste_artikel_laadt_direct():
    """De andere artikelen zitten in een template, anders laadt een telefoon tientallen foto's tegelijk."""
    items = [{"titel": f"Ding {i}", "cent": 500, "foto": "https://images.marktplaats.com/a.jpg"} for i in range(6)]
    assert vp.vul("[[MARKT]]", _pagina(voorbeelden=items)).count("<article") == 4
    assert vp.vul("[[SJABLONEN]]", _pagina(voorbeelden=items)).count("<template") == 6
