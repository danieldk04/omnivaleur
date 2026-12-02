"""Esther (02-12-2026): Vinted losgekoppeld, advertenties telden nog als actief."""
from backend.services import light, instellingen


def _zet(monkeypatch, uit):
    monkeypatch.setattr(light, "fetch_all", lambda *a, **k: [{"id": "a"}, {"id": "b"}, {"id": "c"}])
    monkeypatch.setattr(light, "fetch_all_in", lambda *a, **k: [
        {"id": "1", "item_id": "a", "platform": "vinted"},
        {"id": "2", "item_id": "b", "platform": "vinted"},
        {"id": "3", "item_id": "b", "platform": "marktplaats"},
        {"id": "4", "item_id": "c", "platform": "marktplaats"},
    ])
    monkeypatch.setattr(instellingen, "lees", lambda uid: {instellingen.KANALEN_UIT: uit})


def test_losgekoppeld_kanaal_telt_niet(monkeypatch):
    _zet(monkeypatch, ["vinted"])
    assert light.actieve_artikelen(None, "u") == {"b", "c"}


def test_zonder_loskoppelen_telt_alles(monkeypatch):
    _zet(monkeypatch, [])
    assert light.actieve_artikelen(None, "u") == {"a", "b", "c"}


def test_instelling_onleesbaar_telt_alles(monkeypatch):
    _zet(monkeypatch, ["vinted"])
    def stuk(uid): raise RuntimeError("db weg")
    monkeypatch.setattr(instellingen, "lees", stuk)
    assert light.actieve_artikelen(None, "u") == {"a", "b", "c"}
