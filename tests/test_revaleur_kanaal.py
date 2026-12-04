"""Revaleur als kanaal in Omnivaleur: alleen voor het Revaleur-account, plaatst met sku, foto's en webshoptitel."""
import asyncio
import hashlib
import hmac
import json

import pytest

from backend.config import settings
from backend.platforms import get_platform
from backend.services import crosslist


def run(c):
    return asyncio.run(c)


@pytest.fixture
def berichten(monkeypatch):
    from backend.api import revaleur_koppeling as rk
    verstuurd = []

    async def nep(pad, data):
        verstuurd.append((pad, data))
        return {"plaatsen": {"id": "omv-1011", "url": "https://revaleur.com/products/x-1011"},
                "status": {"status": "verborgen"}}.get(pad, {"ok": True})
    monkeypatch.setattr(rk, "naar_revaleur", nep)
    from backend.platforms import revaleur as rv

    async def geen_shopify(item):
        return None
    monkeypatch.setattr(rv, "shopify_inhoud", geen_shopify)

    async def nergens_verkocht(item):
        return None
    monkeypatch.setattr(rv, "elders_verkocht", nergens_verkocht)
    return verstuurd


ITEM = {"user_id": settings.revaleur_user_id, "sku": "1011", "title": "Blue Ralph Lauren Zip Vest",
        "description": "Mooi", "price": 49.95, "brand": "Ralph Lauren ", "category": "",
        "photo_urls": ["https://x.supabase.co/a.jpg", "blob:b"]}


def test_kanaal_bestaat_en_is_api_en_engels():
    assert "revaleur" in crosslist.API_PLATFORMS and crosslist.taal_van_platform("revaleur") == "en"
    assert get_platform("revaleur")


def test_plaatsen_stuurt_sku_fotos_en_merk(berichten):
    uit = run(get_platform("revaleur").create_listing(ITEM, {}))
    assert uit == {"platform_listing_id": "omv-1011", "platform_listing_url": "https://revaleur.com/products/x-1011"}
    pad, data = berichten[0]
    assert pad == "plaatsen" and data["sku"] == "1011" and data["fotos"] == ["https://x.supabase.co/a.jpg"]
    assert data["merk"] == "Ralph Lauren" and data["prijs"] == 49.95


def test_ander_account_kan_niet_op_revaleur(berichten):
    with pytest.raises(RuntimeError):
        run(get_platform("revaleur").create_listing({**ITEM, "user_id": "iemand-anders"}, {}))
    assert not berichten


def test_zonder_sku_of_foto_geen_plaatsing(berichten):
    with pytest.raises(RuntimeError, match="SKU"):
        run(get_platform("revaleur").create_listing({**ITEM, "sku": ""}, {}))
    with pytest.raises(RuntimeError, match="photo"):
        run(get_platform("revaleur").create_listing({**ITEM, "photo_urls": ["blob:x"]}, {}))
    assert not berichten


def test_afmelden_verbergt_en_status_verborgen_is_weg(berichten):
    p = get_platform("revaleur")
    assert run(p.delete_listing("omv-1011", {})) is True
    assert berichten[-1] == ("verbergen", {"id": "omv-1011"})
    assert run(p.get_listing_status("omv-1011", {})) == "not_found"
    assert run(p.delete_listing("", {})) is True and len(berichten) == 2  # nooit geplaatst: geen bericht


def test_bericht_is_ondertekend(monkeypatch):
    from backend.api import revaleur_koppeling as rk
    monkeypatch.setattr(settings, "revaleur_api_url", "https://api.voorbeeld")
    monkeypatch.setattr(settings, "revaleur_koppeling_geheim", "geheim")
    gezien = {}

    class Antw:
        status_code = 200
        def json(self): return {"ok": True}

    class Client:
        def __init__(self, **_): pass
        async def __aenter__(self): return self
        async def __aexit__(self, *_): return False
        async def post(self, url, content, headers):
            gezien.update(url=url, body=content, sig=headers["X-Revaleur-Signature"])
            return Antw()
    import httpx
    monkeypatch.setattr(httpx, "AsyncClient", Client)
    run(rk.naar_revaleur("prijs", {"id": "a", "prijs": 3}))
    assert gezien["url"] == "https://api.voorbeeld/api/revaleur/koppeling/prijs"
    assert gezien["sig"] == hmac.new(b"geheim", gezien["body"], hashlib.sha256).hexdigest()
    assert json.loads(gezien["body"]) == {"id": "a", "prijs": 3}


def test_op_shopify_geldt_de_shopify_inhoud_en_alleen_koppelen(berichten, monkeypatch):
    from backend.platforms import revaleur as rv

    async def shop(item):
        return {"shopify_id": "155", "titel": "Shopify titel", "beschrijving_html": "<p>x</p>", "merk": "RL", "type": "Vest", "prijs": 59.0,
                "retail": None, "tags": ["a"]}
    monkeypatch.setattr(rv, "shopify_inhoud", shop)
    run(get_platform("revaleur").create_listing(ITEM, {}))
    data = berichten[0][1]
    assert data["koppel_alleen"] is True and data["titel"] == "Shopify titel" and data["prijs"] == 59.0
    assert data["shopify_id"] == "155"
    assert data["fotos"] == ["https://x.supabase.co/a.jpg"]  # foto's van Omnivaleur, niet van Shopify


def test_elders_verkocht_gaat_niet_naar_revaleur(berichten, monkeypatch):
    from backend.platforms import revaleur as rv

    async def op_vinted(item):
        return "vinted"
    monkeypatch.setattr(rv, "elders_verkocht", op_vinted)
    with pytest.raises(RuntimeError, match="already sold on vinted"):
        run(get_platform("revaleur").create_listing(ITEM, {}))
    assert not berichten


def test_vreemde_foto_wordt_gekopieerd_of_niet_meegestuurd(berichten, monkeypatch):
    from backend.services import photo_mirror
    mp = "https://images.marktplaats.com/api/v1/hz-mp-pro-listing/images/abc?rule=ecg_mp_eps$_86"

    async def kopie_lukt(urls, user_id, **_):
        return ["https://x.supabase.co/kopie.jpg" if u == mp else u for u in urls]
    monkeypatch.setattr(photo_mirror, "mirror_photos", kopie_lukt)
    run(get_platform("revaleur").create_listing({**ITEM, "photo_urls": [mp, "https://x.supabase.co/a.jpg"]}, {}))
    assert berichten[-1][1]["fotos"] == ["https://x.supabase.co/kopie.jpg", "https://x.supabase.co/a.jpg"]

    async def kopie_mislukt(urls, user_id, **_):
        return list(urls)
    monkeypatch.setattr(photo_mirror, "mirror_photos", kopie_mislukt)
    run(get_platform("revaleur").create_listing({**ITEM, "photo_urls": [mp, "https://x.supabase.co/a.jpg"]}, {}))
    assert berichten[-1][1]["fotos"] == ["https://x.supabase.co/a.jpg"]
    n = len(berichten)
    with pytest.raises(RuntimeError, match="photo"):  # alleen een dode bronfoto: niets in de winkel
        run(get_platform("revaleur").create_listing({**ITEM, "photo_urls": [mp]}, {}))
    assert len(berichten) == n


def test_elders_verkocht_leest_verkochte_rijen(monkeypatch):
    from backend.platforms import revaleur as rv
    import backend.database as dbm

    class Q:
        def __init__(self, data): self.data = data
        def __getattr__(self, _): return lambda *a, **k: self
        def execute(self): return self
    monkeypatch.setattr(dbm, "get_db", lambda: type("D", (), {"table": lambda self, n: Q(
        [{"platform": "vinted"}, {"platform": "revaleur"}, {"platform": "marktplaats"}])})())
    assert run(rv.elders_verkocht({"id": "i1"})) == "marktplaats, vinted"
    monkeypatch.setattr(dbm, "get_db", lambda: type("D", (), {"table": lambda self, n: Q([])})())
    assert run(rv.elders_verkocht({"id": "i1"})) is None
