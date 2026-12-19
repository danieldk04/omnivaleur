"""Landingsblok op de drie proefroutes: alleen daar, in de juiste taal, titel ongemoeid."""
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.api import content
from backend.content.landing_routes import PAGINAS


def _pagina(language, pillar, slug):
    return {"slug": slug, "language": language, "pillar": pillar, "title": "Titel", "h1": "Kop",
            "meta_description": "m", "quick_answer": "Kort antwoord", "body_html": "<h2>Deel</h2>",
            "featured_image_url": "/x.jpg", "faq": []}


def test_landingsblok(monkeypatch):
    monkeypatch.setattr(content, "_get_page", _pagina)
    monkeypatch.setattr(content, "_related_pages", lambda page: [])
    monkeypatch.setattr(content, "_language_switch", lambda page: None)
    app = FastAPI()
    app.include_router(content.router)
    client = TestClient(app)
    for taal, slug in PAGINAS:
        pad = content._url_path(taal, "A", slug)
        html = client.get(pad).text
        assert 'data-cta="landing_boven"' in html, pad
        assert f"/assets/site/app/{taal}/" in html
        assert "<title>Titel</title>" in html and "<h1>Kop</h1>" in html
        assert "Kort antwoord" in html
        assert 'data-cta="artikel_boven"' not in html
    gewoon = client.get("/crosslisting/ebay-to-shopify-crosslisting").text
    assert "landing_boven" not in gewoon and 'data-cta="artikel_boven"' in gewoon


def test_links_vanaf_home_en_marktplaatsen():
    from pathlib import Path
    front = Path(__file__).parent.parent / "frontend"
    for bestand, taal in [("index.html", "en"), ("nl.html", "nl"), ("marketplaces.html", "en"), ("marketplaces.nl.html", "nl")]:
        html = (front / bestand).read_text()
        for l, slug in PAGINAS:
            if l == taal:
                assert f'href="{content._url_path(l, "A", slug)}"' in html, (bestand, slug)
