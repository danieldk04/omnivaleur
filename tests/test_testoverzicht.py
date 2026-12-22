import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from backend.services import test_rondes
from backend.services import week_dashboard as wd

BESTAND = Path(__file__).resolve().parent.parent / "backend" / "content" / "tests.json"


def test_register_is_volledig():
    tests = json.loads(BESTAND.read_text(encoding="utf-8"))
    ids = [t["id"] for t in tests]
    assert len(ids) == len(set(ids)) and {"mail-opening", "mail-vorm"} <= set(ids)
    for t in tests:
        assert t["titel"] and t["vraag"] and t["soort"]
        for kant in ("a", "b"):
            assert t[kant]["naam"] and t[kant]["wat"]


def test_mailtest_telt_alleen_gelote_leads():
    t0 = datetime(2026, 11, 1, tzinfo=timezone.utc)
    op = lambda d: [{"beurt": "mail1", "op": (t0 + timedelta(days=d)).isoformat()}]
    state = {"oud": {"variant": "A", "verstuurd": op(0)},      # vóór de test: telt niet
             "nieuw-b": {"variant": "B", "verstuurd": op(5)},
             "nieuw-a": {"variant": "A", "verstuurd": op(6), "vorm": "je"},
             "winkel": {"variant": "A", "verstuurd": op(7)}}   # altijd A: telt niet
    lead = {"winkel": {"platform": "webshop"}, "nieuw-a": {"je_jullie": "Jullie"}}
    opening, vorm = wd.mail_tests(state, lead, {"nieuw-a", "oud"}, set(), set())
    assert (opening["a"]["benaderd"], opening["a"]["reacties"], opening["b"]["benaderd"]) == (1, 1, 1)
    assert opening["winnaar"] is None          # veel te weinig om iets te beweren
    assert opening["genoeg"] is False
    assert (vorm["a"]["benaderd"], vorm["b"]["benaderd"]) == (1, 0)


def test_winnaar_op_warm_en_pas_bij_genoeg():
    t0 = datetime(2026, 11, 1, tzinfo=timezone.utc)
    mail = [{"beurt": "mail1", "op": t0.isoformat()}]
    state = {f"{k}{i}": {"variant": k.upper(), "verstuurd": mail} for k in "ab" for i in range(400)}
    reacties = {f"a{i}" for i in range(80)} | {f"b{i}" for i in range(20)}   # A lokt meer antwoord uit
    warm = {f"a{i}" for i in range(4)} | {f"b{i}" for i in range(20)}        # B meer warm
    nu = (t0 + timedelta(days=20)).timestamp()
    assert wd.mail_tests(state, {}, reacties, warm, set(), nu=nu)[0]["winnaar"] == "b"
    vroeg = (t0 + timedelta(days=5)).timestamp()
    assert wd.mail_tests(state, {}, reacties, warm, set(), nu=vroeg)[0]["winnaar"] is None
    # een nieuwe ronde telt oude mails niet meer mee
    later = (t0 + timedelta(days=1)).timestamp()
    assert wd.mail_tests(state, {}, reacties, warm, set(), {"mail-opening": later}, nu)[0]["a"]["benaderd"] == 0


def test_uitdager_gaat_nooit_live_zonder_akkoord():
    tests = [{"id": "t", "a": {"naam": "oud", "wat": "x"}, "b": {"naam": "b", "wat": "y"},
              "voorstel": {"nr": 1, "kant": "a", "naam": "nieuw", "wat": "z", "uitslag": "B won van A."}}]
    with pytest.raises(ValueError):
        test_rondes.besluit([], tests, "t", "live", "2026-12-22")
    akkoord = test_rondes.besluit([], tests, "t", "akkoord", "2026-12-22")
    assert test_rondes.samenvoegen(tests, akkoord)[0]["a"]["naam"] == "oud"
    live = test_rondes.besluit(akkoord, tests, "t", "live", "2026-12-23")
    toon = test_rondes.samenvoegen(tests, live)[0]
    assert toon["a"]["naam"] == "nieuw" and "voorstel" not in toon and toon["lessen_rondes"] == ["B won van A."]
    assert test_rondes.ronde_sinds(live)["t"] > 0
    with pytest.raises(ValueError):
        test_rondes.besluit(live, tests, "t", "akkoord", "2026-12-24")


def test_besluit_endpoint_bewaart_en_weigert(monkeypatch):
    from types import SimpleNamespace
    from fastapi import HTTPException
    from backend.api import beheer
    from backend.services import groei_dashboard as gd

    opslag = {}

    class Tabel:
        def select(self, *a): return self
        def eq(self, *a): return self
        def upsert(self, rij, **kw): opslag[rij["naam"]] = rij["inhoud"]; return self
        def execute(self): return SimpleNamespace(data=[])

    monkeypatch.setattr(beheer, "_eigenaar", lambda u: None)
    monkeypatch.setattr(beheer, "get_admin_db", lambda: SimpleNamespace(table=lambda n: Tabel()))
    monkeypatch.setattr(beheer, "execute_with_retry",
                        lambda q: SimpleNamespace(data=[{"inhoud": opslag["test_besluiten"]}] if opslag else []))
    monkeypatch.setattr(gd, "lees", lambda n, s: [{"id": "t", "voorstel": {"nr": 1, "kant": "a", "naam": "n", "wat": "w"}}])
    assert beheer.test_besluit({"test": "t", "status": "akkoord"}, user=None) == {"ok": True}
    assert opslag["test_besluiten"][0]["status"] == "akkoord"
    with pytest.raises(HTTPException):
        beheer.test_besluit({"test": "t", "status": "akkoord"}, user=None)
