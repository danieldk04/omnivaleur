"""Nieuwe accounts herplaatsen pas na een eigen keuze (07-12-2026).

Bij spieddy stond 12 uur na aanmelding een geïmporteerde advertentie klaar om weg te
halen, zonder dat hij iets had gekozen. Oude accounts houden het oude gedrag.
"""
from datetime import datetime, timedelta, timezone

import pytest

from backend.services import instellingen as inst

OUD = inst.EIGEN_KEUZE_VANAF - timedelta(days=30)
NIEUW = inst.EIGEN_KEUZE_VANAF + timedelta(hours=1)


class _Db:
    def __init__(self):
        self.rijen = {}
        self._uid = None

    def table(self, _n):
        return self

    def select(self, *_a):
        return self

    def eq(self, kolom, waarde):
        if kolom == "user_id":
            self._uid = waarde
        return self

    def limit(self, _n):
        return self

    def upsert(self, rij, **_kw):
        self.rijen[rij["user_id"]] = rij["extra_data"]
        self._uid = rij["user_id"]
        return self

    def execute(self):
        data = [{"extra_data": self.rijen[self._uid]}] if self._uid in self.rijen else []
        return type("R", (), {"data": data})()


@pytest.fixture
def db(monkeypatch):
    nep = _Db()
    datums = {"oud": OUD, "nieuw": NIEUW}
    monkeypatch.setattr(inst, "get_db", lambda: nep)
    monkeypatch.setattr(inst, "_aangemeld_op", lambda uid: datums.get(uid))
    return nep


def test_oud_account_houdt_herplaatsen_aan(db):
    assert inst.lees("oud")["auto_relist"] is True


def test_nieuw_account_herplaatst_niet_uit_zichzelf_maar_verlengt_wel(db):
    s = inst.lees("nieuw")
    assert s["auto_relist"] is False
    assert s["verlengen_aan"] is True


def test_iets_anders_opslaan_is_geen_keuze(db):
    assert inst.schrijf("nieuw", {"relist_dagen": 40})["auto_relist"] is False
    assert inst.lees("nieuw")["auto_relist"] is False
    assert inst.lees("nieuw")["verlengen_aan"] is True


def test_zelf_aanzetten_werkt_en_blijft_staan(db):
    assert inst.schrijf("nieuw", {"auto_relist": True})["auto_relist"] is True
    inst.schrijf("nieuw", {"relist_dagen": 40})
    assert inst.lees("nieuw")["auto_relist"] is True


def test_zelf_uitzetten_stopt_ook_het_verlengen(db):
    for uid in ("oud", "nieuw"):
        inst.schrijf(uid, {"auto_relist": False})
        s = inst.lees(uid)
        assert (s["auto_relist"], s["verlengen_aan"]) == (False, False)


def test_merkje_is_niet_van_buiten_te_zetten(db):
    inst.schrijf("nieuw", {inst.AUTO_RELIST_GEKOZEN: True})
    assert inst.lees("nieuw")["auto_relist"] is False


def test_onbekende_aanmelddatum_wacht(db):
    assert inst.lees("onbekend")["auto_relist"] is False


_ECHTE_AANGEMELD_OP = inst._aangemeld_op


def test_auth_stuk_dan_telt_de_abonnementsrij(monkeypatch):
    class _Abo(_Db):
        def execute(self):
            return type("R", (), {"data": [{"created_at": "2026-10-01T10:00:00+00:00"}]})()

    def kapot():
        raise RuntimeError("User not allowed")

    monkeypatch.setattr(inst, "get_admin_db", kapot)
    monkeypatch.setattr(inst, "get_db", lambda: _Abo())
    monkeypatch.setattr(inst, "_AANGEMELD", {})
    assert _ECHTE_AANGEMELD_OP("x") == datetime(2026, 10, 1, 10, tzinfo=timezone.utc)
