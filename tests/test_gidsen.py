"""De gidsen (/guides, /nl/gidsen) en Over ons (23-12-2026)."""
import json
import re
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.api import content, functies, gidsen, tools
from backend.gidsen_data import GIDSEN, OVER, ROUTES, gids_pad, sitemap_paden

app = FastAPI()
for m in (gidsen, functies, tools):
    app.include_router(m.router)
client = TestClient(app, follow_redirects=False)
PADEN = [p for p, _, _ in sitemap_paden()]
WORTEL = Path(__file__).parent.parent


@pytest.mark.parametrize("pad", PADEN)
def test_gids_is_vindbaar_en_compleet(pad):
    r = client.get(pad)
    h = r.text
    assert r.status_code == 200 and h.count("<h1>") == 1 and "noindex" not in h
    assert f'<link rel="canonical" href="https://omnivaleur.com{pad}">' in h
    assert 30 <= len(re.search(r"<title>(.*?)</title>", h)[1]) <= 62
    assert 110 <= len(re.search(r'name="description" content="(.*?)"', h)[1]) <= 165
    graaf = {g["@type"]: g for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S) for g in json.loads(b).get("@graph", [])}
    assert {"Person", "Organization", "BreadcrumbList"} <= set(graaf)
    assert graaf["Person"]["url"] == "https://omnivaleur.com/about"
    if "/guides/" in pad or "/gidsen/" in pad:
        assert graaf["Article"]["author"]["@id"] == graaf["Person"]["@id"] and len(graaf["FAQPage"]["mainEntity"]) >= 4
    for taal, url in re.findall(r'hreflang="(en|nl)" href="https://omnivaleur\.com([^"]*)"', h):
        assert f'hreflang="{taal}" href="https://omnivaleur.com{url}"' in client.get(url).text


def test_beide_talen_hebben_dezelfde_opbouw():
    for g in GIDSEN:
        assert len(g["en"]["delen"]) == len(g["nl"]["delen"]), g["key"]
        assert g["bronnen"]
        for taal in ("en", "nl"):
            ankers = [d[0] for d in g[taal]["delen"]]
            assert len(set(ankers)) == len(ankers) and len(g[taal]["lees"]) >= 3
    assert set(OVER["en"]) == set(OVER["nl"]) and len(OVER["en"]["werk"][1]) == len(OVER["nl"]["werk"][1]) == 4


def test_teksten_zonder_lange_streepjes_en_in_de_juiste_taal():
    s = (WORTEL / "backend/gidsen_data.py").read_text()
    assert "\u2014" not in s and "\u2013" not in s
    for g in GIDSEN:
        for _, _, inhoud in g["nl"]["delen"]:
            for l in re.findall(r'href="(/[^"]*)"', inhoud):
                assert l.startswith("/nl"), (g["key"], l)
        for _, _, inhoud in g["en"]["delen"]:
            assert not re.search(r'href="/nl', inhoud), g["key"]


def test_gidsen_staan_in_menu_voettekst_blog_sitemap_en_llms():
    sitemap = {p for p, _, _ in content.STATIC_SITEMAP_URLS}
    assert set(PADEN) <= sitemap and set(PADEN) <= set(content.LASTMOD)
    llms = (WORTEL / "frontend/llms.txt").read_text()
    for taal, pagina in (("en", "/features"), ("nl", "/nl/functies")):
        h = client.get(pagina).text
        voet = h[h.index("<footer"):]
        for g in GIDSEN:
            assert f'href="{gids_pad(g, taal)}"' in voet and h.count(f'href="{gids_pad(g, taal)}"') >= 2
        assert f'href="{OVER[taal]["pad"]}"' in voet
    assert all(gids_pad(g, "en") in llms for g in GIDSEN)


def test_artikel_wijst_naar_de_auteurspagina_en_niet_naar_een_omgeleide_vertaling(monkeypatch):
    monkeypatch.setattr(content, "get_db", lambda: None)
    s = content._language_switch({"translation_of": "x:B:how-to-bundle-items-on-ebay-for-resellers"})
    assert s["omgeleid"] and s["url"] == "/reseller-tools/how-to-create-a-bundle-on-ebay-for-resellers"
    s = content._language_switch({"translation_of": "x:A:how-to-crosslist-from-etsy-to-ebay-automatically-for-resellers"})
    assert s["omgeleid"] and s["url"] == "/crosslisting/etsy-to-ebay-crosslisting"
    assert "omgeleid" not in content._language_switch({"translation_of": "x:A:vinted-to-ebay"})
    assert content.merk_json_ld()["email"] == "info@omnivaleur.com"


def test_onbekend_en_oude_adressen():
    assert client.get("/guides/x").status_code == 404 and client.get("/nl/gidsen/what-is-cross-listing").status_code == 404
    assert client.get("/guides").headers["location"] == "/blog" and client.get("/over-ons").headers["location"] == "/nl/over-ons"
    assert len(ROUTES["en"]) == len(ROUTES["nl"])
