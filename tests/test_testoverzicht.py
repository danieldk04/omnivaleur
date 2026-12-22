import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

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
    assert (vorm["a"]["benaderd"], vorm["b"]["benaderd"]) == (1, 0)
