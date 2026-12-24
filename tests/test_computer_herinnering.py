"""De link naar de computer op het moment dat de klant koos (24-12-2026).

Bewaakt: het juiste moment (ook bij zomertijd en na 19:30), één keer, niet als de
extensie er al is, en geen tweede mail van de stilstandroutine ernaast.
"""
import asyncio
from datetime import datetime, timedelta, timezone

import pytest

from backend.services import computer_herinnering as C
from backend.services import ga4
from backend.services import stil_na_aanmelding as S
from tests.test_stil_na_aanmelding import NU, omgeving  # noqa: F401


def _t(*a):
    return datetime(*a, tzinfo=timezone.utc)


@pytest.mark.parametrize("keuze,nu,verwacht", [
    ("vanavond", _t(2026, 12, 24, 12, 0), _t(2026, 12, 24, 18, 30)),
    ("vanavond", _t(2026, 12, 24, 19, 0), _t(2026, 12, 25, 9, 0)),    # 20:00 NL: vanavond is voorbij
    ("morgen", _t(2026, 12, 24, 23, 30), _t(2026, 12, 26, 9, 0)),     # 00:30 NL op de 25e
    ("morgen", _t(2026, 7, 1, 12, 0), _t(2026, 7, 2, 8, 0)),          # zomertijd
])
def test_moment(keuze, nu, verwacht):
    assert C.moment(keuze, nu) == verwacht


def _stuur(now):
    return asyncio.run(C.verstuur(now=now))


def test_op_tijd_en_maar_een_keer(omgeving):  # noqa: F811
    db, mails = omgeving
    op = C.zet(db, "nieuw", "vanavond", NU)
    assert _stuur(op - timedelta(minutes=1)) == 0
    assert _stuur(op) == 1 and _stuur(op + timedelta(minutes=10)) == 0
    assert [m[0] for m in mails] == ["nieuw@klant.nl"] and "omnivaleur.com/app" in mails[0][2]


def test_extensie_staat_er_al_dan_niets(omgeving):  # noqa: F811
    db, mails = omgeving
    op = C.zet(db, "nieuw", "vanavond", NU)
    db.extension_heartbeat.append({"user_id": "nieuw"})
    assert _stuur(op) == 0 and not mails


def test_mislukt_wordt_opnieuw_geprobeerd_maar_niet_eindeloos(omgeving):  # noqa: F811
    db, mails = omgeving
    op = C.zet(db, "nieuw", "vanavond", NU)
    db.mail_lukt = False
    assert _stuur(op) == 0
    db.mail_lukt = True
    assert _stuur(op + timedelta(minutes=10)) == 1
    C.zet(db, "ander", "vanavond", NU)
    assert _stuur(op + timedelta(hours=13)) == 0


def test_wie_koos_krijgt_de_stilstandmail_niet_ook(omgeving):  # noqa: F811
    db, mails = omgeving
    C.zet(db, "nieuw", "morgen", NU)
    assert asyncio.run(S.mail_wie_stil_zit(now=NU)) == 0 and not mails


def test_bezoek_telt_alleen_wie_echt_keek(monkeypatch):
    def run(**k):
        assert k["metrics"] == ["engagedSessions"]
        return [{"date": "20261201", "landingPage": p, "countryId": c, "engagedSessions": n} for p, c, n in (
            ("/", "NL", 5.0), ("/", "CN", 9.0), ("/app", "NL", 7.0), ("/nl/reseller-tools/x", "NL", 3.0),
            ("/reseller-tools/y", "US", 2.0), ("/tools/fee-calculator", "BE", 1.0))]
    monkeypatch.setattr(ga4, "_run", run)
    assert ga4.bezoek_per_dag("a", "b") == {"2026-12-01": 11}
    assert ga4.bezoek_per_dag("a", "b", zonder_blog=True) == {"2026-12-01": 6}
