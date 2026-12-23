"""Functiepagina's, kanaalpagina's en de stemming op /marketplaces (23-12-2026)."""
import json
import re
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.api import functies, tools
from backend.functies_data import FUNCTIE_MATRIX, FUNCTIES, KANALEN
from backend.kanalen_data import KANAALPAGINAS, LANDEN, SOORTEN, STEMLIJST, sitemap_paden

app = FastAPI()
app.include_router(functies.router)
app.include_router(tools.router)
client = TestClient(app, follow_redirects=False)
PADEN = [p for p, _, _ in sitemap_paden()]
FRONT = Path(__file__).parent.parent / "frontend"


class NepTabel:
    """Net genoeg van leadgen_opslag: upsert, delete, select met like en range."""
    def __init__(self, rijen): self.r, self.doe, self.f, self.b = rijen, None, None, (0, 999)
    def upsert(self, rij, on_conflict=None): self.doe = ("zet", rij); return self
    def delete(self): self.doe = ("weg", None); return self
    def select(self, *_): self.doe = ("lees", None); return self
    def eq(self, _, w): self.f = w; return self
    def like(self, _, w): self.f = w.rstrip("%"); return self
    def order(self, *_): return self
    def range(self, a, b): self.b = (a, b); return self
    def execute(self):
        soort, rij = self.doe
        uit = []
        if soort == "zet": self.r[rij["naam"]] = rij["inhoud"]
        elif soort == "weg": self.r.pop(self.f, None)
        else: uit = [{"naam": n} for n in sorted(self.r) if n.startswith(self.f)][self.b[0]:self.b[1] + 1]
        return type("R", (), {"data": uit})()


@pytest.fixture
def opslag(monkeypatch):
    rijen = {}
    monkeypatch.setattr(functies, "get_admin_db", lambda: type("D", (), {"table": lambda s, n: NepTabel(rijen)})())
    functies._per_ip.clear(); functies._kiezers_per_ip.clear(); functies._mail_ip.clear(); functies._mail_adres.clear()
    functies._tel_cache = (0.0, {})
    return rijen


@pytest.mark.parametrize("pad", PADEN + ["/marketplaces", "/nl/marketplaces"])
def test_pagina_is_vindbaar_en_compleet(pad):
    r = client.get(pad)
    assert r.status_code == 200
    h = r.text
    assert h.count("<h1>") == 1 and h.count('<nav class="site-nav">') == 1 and h.count('<footer class="site-footer">') == 1
    assert "noindex" not in h and "<!--" not in re.sub(r"<!--/?email_off-->|<!-- Google tag.*?-->", "", h)
    assert f'<link rel="canonical" href="https://omnivaleur.com{pad}">' in h
    titel = re.search(r"<title>(.*?)</title>", h)[1]
    meta = re.search(r'name="description" content="(.*?)"', h)[1]
    assert 30 <= len(titel) <= 62, titel
    assert 110 <= len(meta) <= 165, (len(meta), meta)
    blokken = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)]
    soorten = {g["@type"] for b in blokken for g in b.get("@graph", [])}
    assert "BreadcrumbList" in soorten
    # hreflang wijst heen en terug
    for taal, url in re.findall(r'hreflang="(en|nl)" href="https://omnivaleur\.com([^"]*)"', h):
        ander = client.get(url)
        assert ander.status_code == 200 and f'href="https://omnivaleur.com{pad}"' in ander.text


def test_titels_en_metas_zijn_uniek():
    t = [client.get(p).text for p in PADEN]
    for patroon in (r"<title>(.*?)</title>", r'name="description" content="(.*?)"', r"<h1>(.*?)</h1>"):
        w = [re.search(patroon, h)[1] for h in t]
        assert len(set(w)) == len(w)


def test_onbekende_paginas_geven_404():
    for pad in ("/features/bestaat-niet", "/nl/functies/cross-listing", "/marketplaces/etsy", "/nl/marketplaces/x"):
        assert client.get(pad).status_code == 404


def test_inhoud_is_heel():
    for naam, w in FUNCTIE_MATRIX.values():
        assert set(w) == set(KANALEN)
    for f in FUNCTIES:
        for taal in ("en", "nl"):
            assert len(f[taal]["blokken"]) == 3 and len(f[taal]["let_op"]) >= 3 and len(f[taal]["faq"]) >= 3
    for k in KANAALPAGINAS.values():
        assert len(k["en"]["blokken"]) == len(k["nl"]["blokken"]) and len(k["en"]["faq"]) == len(k["nl"]["faq"])
    assert set(KANAALPAGINAS) == set(KANALEN)
    sleutels = [s[0] for s in STEMLIJST]
    assert len(set(sleutels)) == len(sleutels) and not set(sleutels) & set(KANALEN)
    for _, _, landen, soort, _ in STEMLIJST:
        assert soort in SOORTEN and all(l in LANDEN for l in landen)


def test_geen_lange_streepjes_in_de_teksten():
    for p in ("functies_data.py", "kanalen_data.py"):
        s = (Path(__file__).parent.parent / "backend" / p).read_text()
        assert "\u2014" not in s and "\u2013" not in s


def test_interne_links_tussen_de_nieuwe_paginas_bestaan():
    for pad in PADEN + ["/marketplaces", "/nl/marketplaces"]:
        for l in set(re.findall(r'href="(/(?:nl/)?(?:features|functies|marketplaces)[^"#?]*)', client.get(pad).text)):
            assert client.get(l).status_code == 200, (pad, l)


K1, K2 = "a" * 24, "b" * 24


def test_stem_telt_een_keer_en_kan_terug(opslag):
    for _ in range(3):
        assert client.post("/api/stem", json={"kanaal": "etsy", "kiezer": K1}).status_code == 200
    assert list(opslag) == [f"stem:etsy:b-{K1}"]
    client.post("/api/stem", json={"kanaal": "etsy", "kiezer": K2})
    assert functies.tel_stemmen(vers=True)["etsy"] == {"totaal": 2, "klanten": 0}
    client.post("/api/stem", json={"kanaal": "etsy", "kiezer": K1, "aan": False})
    assert functies.tel_stemmen(vers=True)["etsy"]["totaal"] == 1


def test_klein_aantal_blijft_verborgen(opslag):
    opslag.update({f"stem:depop:b-{i:024d}": {} for i in range(3)})
    opslag["stem:etsy:b-" + K1] = {}
    assert client.get("/api/stem").json() == {"stemmen": {"depop": 3}}


def test_tellen_gaat_voorbij_duizend_rijen(opslag):
    opslag.update({f"stem:depop:b-{i:024d}": {} for i in range(2300)})
    opslag["stem:depop:k-x"] = {}
    assert functies.tel_stemmen(vers=True)["depop"] == {"totaal": 2301, "klanten": 1}


def test_rommel_wordt_geweigerd(opslag):
    assert client.post("/api/stem", json={"kanaal": "marktplaats", "kiezer": K1}).status_code == 422
    assert client.post("/api/stem", json={"kanaal": "etsy", "kiezer": "x:%"}).status_code == 422
    for i in range(5):
        assert client.post("/api/stem", json={"kanaal": "etsy", "kiezer": f"{i:024d}"}).status_code == 200
    assert client.post("/api/stem", json={"kanaal": "etsy", "kiezer": K1}).status_code == 429
    assert len(opslag) == 5


def test_klant_telt_als_klant(opslag):
    app.dependency_overrides[functies._klant_id] = lambda: "u1"
    try:
        client.post("/api/stem", json={"kanaal": "etsy", "kiezer": K1})
    finally:
        app.dependency_overrides.clear()
    assert list(opslag) == ["stem:etsy:k-u1"]


def test_verlopen_inlog_houdt_stem_niet_tegen(opslag, monkeypatch):
    async def stuk(_): raise RuntimeError("weg")
    monkeypatch.setattr(functies, "get_current_user_full", stuk)
    assert client.post("/api/stem", json={"kanaal": "etsy", "kiezer": K1}, headers={"Authorization": "Bearer oud"}).status_code == 200
    assert list(opslag) == [f"stem:etsy:b-{K1}"]


def test_adres_pas_bewaard_na_de_link(opslag, monkeypatch):
    post = []
    monkeypatch.setattr(functies, "send_email", lambda o, t, to: post.append((to, t)) or True)
    r = client.post("/api/stem/bericht", json={"kanaal": "etsy", "email": "Jan@Voorbeeld.nl", "taal": "nl"})
    assert r.status_code == 200 and not opslag and post[0][0] == "jan@voorbeeld.nl"
    link = re.search(r"https://omnivaleur\.com(/api/stem/bevestig\S+)", post[0][1])[1]
    assert client.get(link.replace("k=etsy", "k=depop")).status_code == 404 and not opslag
    r = client.get(link)
    assert r.status_code == 303 and r.headers["location"] == "/nl/marketplaces?bevestigd=1#vote"
    (naam, inhoud), = opslag.items()
    assert naam.startswith("stemmail:etsy:") and "voorbeeld" not in naam and inhoud["email"] == "jan@voorbeeld.nl"
    # het lokveld: doen alsof, niets versturen
    client.post("/api/stem/bericht", json={"kanaal": "etsy", "email": "b@c.nl", "website": "x"})
    assert len(post) == 1
