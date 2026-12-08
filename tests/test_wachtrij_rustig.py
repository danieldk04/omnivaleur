"""Onderhoud wacht terwijl de verkoper zelf werkt (08-12-2026).

Nikita Bruidsmode stopte mede door balken boven haar andere websites. Deze proef
draait de echte filterfunctie van de uitgifte.
"""
from datetime import datetime, timedelta, timezone

import backend.api.jobs as J

NU = datetime(2026, 12, 8, 14, 0, tzinfo=timezone.utc)


def _job(jid, actie, uren=1.0, item="a", gepland=False, platform="2dehands", **extra):
    t = (NU - timedelta(hours=uren)).isoformat()
    return {"id": jid, "action": actie, "platform": platform, "item_id": item,
            "created_at": t, "scheduled_for": t if gepland else None, **extra}


def test_onderhoud_wacht():
    jobs = [_job("verleng", "extend", sluit=(NU + timedelta(days=5)).isoformat()),
            _job("weg", "delete", item="h"),
            _job("opnieuw", "create", item="h", gepland=True),
            _job("verzend", "content_refresh")]
    assert J._kan_wachten_tot_rust(jobs, NU) == {"verleng", "weg", "opnieuw", "verzend"}


def test_dit_wacht_nooit():
    jobs = [_job("klik", "create", item="k"),
            _job("verkocht", "delete", item="v"),
            _job("al-weg", "create", item="x", gepland=True),
            _job("prijs", "content_refresh", prijs_bijwerken="true"),
            _job("scan", "scan"),
            _job("bijna", "extend", sluit=(NU + timedelta(hours=3)).isoformat())]
    assert J._kan_wachten_tot_rust(jobs, NU) == set()


def test_niets_verhongert():
    jobs = [_job("oud", "extend", uren=7, sluit=(NU + timedelta(days=5)).isoformat())]
    assert J._kan_wachten_tot_rust(jobs, NU) == set()


def test_uitgifte_houdt_onderhoud_vast_zolang_hij_achter_de_computer_zit(monkeypatch):
    from tests.test_verlengen_2dehands_backend import _pending_db

    nu = datetime.now(timezone.utc).isoformat()
    job = {"id": "j1", "user_id": "u1", "item_id": "it1", "platform": "2dehands",
           "action": "extend", "status": "pending", "payload": {"platform_listing_id": "m1"},
           "created_at": nu, "claimed_at": None, "done_at": None, "scheduled_for": None}
    db = _pending_db(job)
    monkeypatch.setattr(J, "get_db", lambda: db)
    for naam in ("_record_extension_heartbeat", "_recover_stale_claims", "_zet_kleur_goed"):
        monkeypatch.setattr(J, naam, lambda *a, **k: None)
    monkeypatch.setattr(J, "execute_with_retry", lambda q, *a, **k: q.execute())
    monkeypatch.setattr(J, "_zet_taal_goed", lambda db, js: list(js))
    monkeypatch.setattr(J, "_haal_links_eruit", lambda db, js: 0)
    verzoek = type("R", (), {"headers": {"x-omnivaleur-ext": "1.0.443"}})()

    assert J.get_pending_jobs(request=verzoek, platform="2dehands", user_id="u1", actief=1) == []
    assert J.get_pending_jobs(request=verzoek, platform="2dehands", user_id="u1", actief=0)
