"""GET /api/listings/ met ETag (03-12-2026): ongewijzigde lijst = 304 zonder inhoud.

Het dashboard vraagt de lijst elke 60 s op; dit scheelt Railway-uitgaand verkeer.
"""
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.api import listings as listings_api
from backend.api.deps import get_current_user


def _client(monkeypatch, rijen):
    monkeypatch.setattr(listings_api, "list_all_listings",
                        lambda **k: rijen["nu"])
    app = FastAPI()
    app.include_router(listings_api.router, prefix="/api")
    app.dependency_overrides[get_current_user] = lambda: "u1"
    return TestClient(app)


def test_zelfde_lijst_geeft_304_en_een_wijziging_weer_200(monkeypatch):
    rijen = {"nu": [{"id": "a", "platform": "vinted", "status": "active", "title": "Jas é"}]}
    c = _client(monkeypatch, rijen)

    eerste = c.get("/api/listings/")
    assert eerste.status_code == 200
    assert eerste.json() == rijen["nu"]
    etag = eerste.headers["etag"]
    assert etag.startswith('W/"')
    assert "no-cache" in eerste.headers["cache-control"]

    tweede = c.get("/api/listings/", headers={"If-None-Match": etag})
    assert tweede.status_code == 304
    assert tweede.content == b""

    rijen["nu"] = rijen["nu"] + [{"id": "b", "platform": "marktplaats", "status": "active"}]
    derde = c.get("/api/listings/", headers={"If-None-Match": etag})
    assert derde.status_code == 200
    assert len(derde.json()) == 2
    assert derde.headers["etag"] != etag


def test_filters_gaan_door_naar_de_lijst(monkeypatch):
    gezien = {}
    monkeypatch.setattr(listings_api, "list_all_listings",
                        lambda **k: gezien.update(k) or [])
    app = FastAPI()
    app.include_router(listings_api.router, prefix="/api")
    app.dependency_overrides[get_current_user] = lambda: "u9"
    r = TestClient(app).get("/api/listings/?platform=vinted&status=active")
    assert r.status_code == 200 and r.json() == []
    assert gezien["platform"] == "vinted" and gezien["status"] == "active"
    assert gezien["user_id"] == "u9"


def test_alleen_het_controlestempel_op_een_levende_advertentie_geeft_304(monkeypatch):
    """05-12-2026: de statuscontrole zet elke ronde `last_checked` op honderden
    advertenties; daardoor gaf de volle lijst bijna altijd 200. Het dashboard leest
    dat stempel alleen bij weggehaalde advertenties, dus alleen daar telt het mee."""
    rijen = {"nu": [
        {"id": "a", "status": "active", "last_checked": "2026-12-05T10:00:00"},
        {"id": "b", "status": "delisted", "last_checked": "2026-12-01T09:00:00",
         "error_message": "Verlopen op het platform"},
    ]}
    c = _client(monkeypatch, rijen)
    etag = c.get("/api/listings/").headers["etag"]

    rijen["nu"] = [dict(rijen["nu"][0], last_checked="2026-12-05T10:01:00"), rijen["nu"][1]]
    assert c.get("/api/listings/", headers={"If-None-Match": etag}).status_code == 304

    # Bij een weggehaalde advertentie toont het dashboard de datum: die telt wel.
    rijen["nu"] = [rijen["nu"][0], dict(rijen["nu"][1], last_checked="2026-12-05T10:02:00")]
    r = c.get("/api/listings/", headers={"If-None-Match": etag})
    assert r.status_code == 200 and r.json()[1]["last_checked"] == "2026-12-05T10:02:00"

    # Een echte wijziging aan een levende advertentie blijft gewoon een 200.
    etag2 = r.headers["etag"]
    rijen["nu"] = [dict(rijen["nu"][0], status="sold"), rijen["nu"][1]]
    assert c.get("/api/listings/", headers={"If-None-Match": etag2}).status_code == 200
