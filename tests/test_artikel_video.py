"""Video bij artikelen: alleen de gekoppelde artikelen, en een ingeplande video pas als hij openbaar is."""
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.api import content
from backend.content import artikel_video as av

START_B = av.VIDEOS["weergaven"]["openbaar"]


def test_ingeplande_video_pas_na_publicatie():
    slug = "how-to-get-more-views-on-vinted"
    assert av.artikel_video("en", slug, START_B - timedelta(minutes=1))["id"] == av.VIDEOS["algoritme"]["id"]
    assert av.artikel_video("en", slug, START_B)["id"] == av.VIDEOS["weergaven"]["id"]
    assert av.artikel_video("en", slug, datetime(2026, 1, 1, tzinfo=timezone.utc)) is None
    assert av.artikel_video("en", "ebay-to-shopify-crosslisting") is None


def test_beelden_bestaan():
    front = Path(__file__).parent.parent / "frontend"
    for video in av.VIDEOS.values():
        assert (front / video["beeld"].lstrip("/")).exists()


def test_pagina_toont_video_zonder_youtube_te_laden(monkeypatch):
    monkeypatch.setattr(content, "_get_page", lambda language, pillar, slug: {
        "slug": slug, "language": language, "pillar": pillar, "title": "Titel", "h1": "Kop", "meta_description": "m",
        "quick_answer": "Kort", "body_html": "<h2>Deel</h2>", "featured_image_url": "/x.jpg", "faq": []})
    monkeypatch.setattr(content, "_related_pages", lambda page: [])
    monkeypatch.setattr(content, "_language_switch", lambda page: None)
    # Ingeplande video's: kijk naar de pagina zoals die is zodra alles openbaar staat.
    straks = max(v["openbaar"] for v in av.VIDEOS.values() if v["openbaar"])
    monkeypatch.setattr(content, "artikel_video", lambda taal, slug: av.artikel_video(taal, slug, straks))
    app = FastAPI()
    app.include_router(content.router)
    client = TestClient(app)
    for taal, slug in av.ARTIKELEN:
        html = client.get(content._url_path(taal, "B", slug)).text
        assert html.count('class="av-speler" data-video=') == 1 and '"VideoObject"' in html
        assert "<iframe" not in html
        assert ("met Nederlands geluid en ondertiteling" in html) == (taal == "nl" and bool(av.artikel_video(taal, slug, straks).get("geluid_nl")))
    assert "artikel-video" not in client.get("/reseller-tools/lego-reselling-automation").text


def test_link_gaat_naar_de_volgende_stap_in_de_taal_van_de_bezoeker():
    from backend.tools_data import TOOLS, tool_pad
    paden = {tool_pad(t, taal) for t in TOOLS for taal in ("en", "nl")}
    for v in av.VIDEOS.values():
        for taal in ("en", "nl"):
            campagne, doel = av.video_link(v["kort"], taal)
            assert campagne == v["campagne"] and doel.split("?")[0] in paden and f"utm_campaign={campagne}" in doel
    assert av.video_link("algorithm", "nl")[1].startswith("/nl/tools/")
    assert av.video_link("bestaat-niet") is None


def test_dashboard_toont_dezelfde_videos_en_nooit_te_vroeg():
    js = (Path(__file__).parent.parent / "frontend/onboarding.js").read_text()
    for v in av.VIDEOS.values():
        if v["openbaar"] is None:      # wacht op akkoord: nergens tonen
            assert v["id"] not in js and all(sleutel not in rij for sleutel, w in av.VIDEOS.items() if w is v for rij in av.ARTIKELEN.values())
            continue
        assert v["id"] in js and v["beeld"].rsplit("/", 1)[1] in js
        if v["openbaar"] > datetime(2026, 12, 23, tzinfo=timezone.utc):
            assert v["openbaar"].strftime('vanaf: "%Y-%m-%dT%H:') in js.split(v["id"])[1][:160]
