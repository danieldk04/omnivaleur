"""De verkeersteller telt bytes per routegroep en blijft klein."""
import asyncio

from backend import verkeer
from backend.verkeer import VerkeerTeller, groep


def test_groep_vervangt_ids_en_kapt_af():
    assert groep("/api/jobs/9f2e22ab-59ff-4884-b73f-0884fa0201ec/claim") == "/api/jobs/{id}/claim"
    assert groep("/api/items/123") == "/api/items/{id}"
    assert groep("/a/b/c/d/e/f") == "/a/b/c/d"


def _draai(teller, pad, body):
    async def app(scope, receive, send):
        await send({"type": "http.response.start", "status": 200, "headers": []})
        await send({"type": "http.response.body", "body": body})
    t = teller(app)
    uitkomst = []

    async def send(b):
        uitkomst.append(b)
    asyncio.run(t({"type": "http", "method": "GET", "path": pad}, None, send))
    return t


def test_telt_bytes_en_logt_top(caplog, monkeypatch):
    monkeypatch.setattr(verkeer, "_ELKE_SECONDEN", 0)
    with caplog.at_level("INFO", logger="backend.verkeer"):
        t = _draai(VerkeerTeller, "/api/items/sync", b"x" * 1000)
    assert any("GET /api/items/sync" in r.message for r in caplog.records)
    assert t.bytes == {}  # na het loggen weer leeg


def test_sleutels_blijven_begrensd(monkeypatch):
    monkeypatch.setattr(verkeer, "_ELKE_SECONDEN", 10**9)
    t = VerkeerTeller(None)
    for i in range(500):
        t._tel(f"GET /p{i}", 1)
    assert len(t.bytes) <= verkeer._MAX_SLEUTELS + 1
