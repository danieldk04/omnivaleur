"""11-12-2026: zes dubbele advertenties leken eerst op een hangende opdracht,
omdat een late /complete de eerdere fout wiste. Die blijft nu bewaard."""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import backend.api.jobs as J  # noqa: E402


class _Vraag:
    def __init__(self, rij):
        self.rij = rij

    def update(self, patch):
        self.rij.update(patch)
        return self

    def __getattr__(self, naam):
        return lambda *a, **k: self

    def execute(self):
        return type("R", (), {"data": [dict(self.rij)]})()


def test_eerdere_fout_blijft_bewaard(monkeypatch):
    rij = {"id": "a", "user_id": "u", "item_id": "i", "platform": "marktplaats",
           "action": "create", "status": "error",
           "result": {"error": "Je hebt geen advertentievorm gekozen."}}

    async def niets(*a):
        return None

    monkeypatch.setattr(J, "get_db", lambda: type("DB", (), {"table": lambda s, n: _Vraag(rij)})())
    monkeypatch.setattr(J, "_record_extension_heartbeat", lambda *a, **k: None)
    monkeypatch.setattr(J, "_advertentie_van_ander_artikel", lambda *a: None)
    monkeypatch.setattr(J, "_rond_publicatie_af", niets)
    monkeypatch.setattr(J, "_annuleer_herkansingen", lambda *a: 0)
    monkeypatch.setattr(J, "_verzending_alsnog_bijwerken", lambda *a: None)

    asyncio.run(J.complete_job("a", {"platform_listing_id": "m1"}, user_id="u"))

    assert rij["status"] == "done"
    assert "advertentievorm" in rij["result"]["_eerdere_fout"]
