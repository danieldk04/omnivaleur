"""Escalatie: bundelen in één belletje, stiltetijd, waakhond voor vastlopers."""
import importlib.util
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

PAD = Path(__file__).resolve().parent.parent / "scripts" / "escaleren.py"


@pytest.fixture()
def E(tmp_path, monkeypatch):
    monkeypatch.setenv("ESCALATIE_MAP", str(tmp_path / "e"))
    monkeypatch.setenv("ESCALATIE_CONFIG", str(tmp_path / "cfg.json"))
    monkeypatch.setenv("TZ", "UTC")
    spec = importlib.util.spec_from_file_location("escaleren_t", PAD)
    m = importlib.util.module_from_spec(spec)
    sys.modules["escaleren_t"] = m
    spec.loader.exec_module(m)
    schema = tmp_path / "schema.json"
    schema.write_text(json.dumps({"routines": [{"id": "r1", "cron": "0 8 * * *", "max_minuten": 60}]}))
    m.SCHEMA = schema
    (tmp_path / "cfg.json").write_text(json.dumps({"agent_id": "a", "phone_number_id": "p", "to_number": "+31600000000"}))
    return m


MIDDAG = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)


class Nep:
    """Nep-ElevenLabs: onthoudt de gesprekken en geeft een vast transcript terug."""
    def __init__(self, transcript=None, status="done"):
        self.calls, self.transcript, self.status = [], transcript, status

    def __call__(self, methode, url, sleutel, body=None):
        self.calls.append((methode, url, body))
        if methode == "POST":
            return {"success": True, "conversation_id": "conv12345"}
        return {"status": self.status, "transcript": self.transcript or []}


@pytest.fixture(autouse=True)
def sleutel(E, tmp_path, monkeypatch):
    (tmp_path / "k.txt").write_text("geheim")
    cfg = json.loads((tmp_path / "cfg.json").read_text())
    cfg["sleutelbestand"] = str(tmp_path / "k.txt")
    (tmp_path / "cfg.json").write_text(json.dumps(cfg))


def test_zelfde_sleutel_telt_op_in_plaats_van_dubbel(E):
    E.melden("r", "k1", "vandaag", "a", moment=MIDDAG)
    p = E.melden("r", "k1", "nu", "b", moment=MIDDAG)
    assert p["aantal"] == 2 and p["urgentie"] == "nu"
    assert len(E._lees("wachtrij.json", [])) == 1


def test_meerdere_punten_worden_een_gesprek(E):
    for i in range(4):
        E.melden(f"r{i}", f"k{i}", "nu", f"probleem {i}", moment=MIDDAG - timedelta(minutes=20))
    nep = Nep()
    uit = E.tik(moment=MIDDAG, http=nep)
    posts = [c for c in nep.calls if c[0] == "POST"]
    assert len(posts) == 1, uit
    tekst = posts[0][2]["conversation_initiation_client_data"]["dynamic_variables"]["punten"]
    assert all(f"probleem {i}" in tekst for i in range(4))
    # Een tweede tik belt niet nog eens.
    nep2 = Nep()
    E.tik(moment=MIDDAG + timedelta(minutes=10), http=nep2)
    assert not [c for c in nep2.calls if c[0] == "POST"]


def test_verzamelvenster_wacht_even(E):
    E.melden("r", "k", "nu", "x", moment=MIDDAG - timedelta(minutes=2))
    nep = Nep()
    assert "even wachten" in E.tik(moment=MIDDAG, http=nep)
    assert not nep.calls


def test_stiltetijd_belt_niet(E):
    nacht = datetime(2026, 12, 1, 23, 30, tzinfo=timezone.utc)
    E.melden("r", "k", "nu", "x", moment=nacht - timedelta(hours=1))
    nep = Nep()
    assert "stiltetijd" in E.tik(moment=nacht, http=nep)


def test_vandaag_punten_wachten_maar_niet_eindeloos(E):
    E.melden("r", "k", "vandaag", "x", moment=MIDDAG - timedelta(hours=1))
    assert "nog niet oud" in E.tik(moment=MIDDAG, http=Nep())
    E.melden("r2", "k2", "vandaag", "y", moment=MIDDAG - timedelta(hours=7))
    nep = Nep()
    E.tik(moment=MIDDAG, http=nep)
    posts = [c for c in nep.calls if c[0] == "POST"]
    assert len(posts) == 1  # het oude punt triggert, het jonge gaat mee


def test_antwoord_komt_bij_de_punten_en_wordt_niet_opnieuw_gebeld(E):
    E.melden("r", "k", "nu", "x", moment=MIDDAG - timedelta(minutes=30), vraag="Doorgaan")
    E.tik(moment=MIDDAG, http=Nep())
    transcript = [{"role": "agent", "message": "Punt 1"}, {"role": "user", "message": "Ja, ga maar door."}]
    E.tik(moment=MIDDAG + timedelta(minutes=15), http=Nep(transcript))
    p = E._lees("wachtrij.json", [])[0]
    assert p["status"] == "beantwoord" and "ga maar door" in p["antwoord"]
    assert E.afhandelen("k", "gedaan") == 1


def test_voicemail_telt_niet_als_bereikt(E):
    E.melden("r", "k", "nu", "x", moment=MIDDAG - timedelta(minutes=30))
    E.tik(moment=MIDDAG, http=Nep())
    E.tik(moment=MIDDAG + timedelta(minutes=5), http=Nep([{"role": "user", "message": "..."}]))
    assert E._lees("wachtrij.json", [])[0]["status"] == "open"
    assert E._lees("gesprekken.json", [])[0]["uitkomst"] == "niet bereikt"


def test_maximaal_drie_keer_per_dag(E):
    for i in range(3):
        E._schrijf("gesprekken.json", E._lees("gesprekken.json", []) + [
            {"tijd": (MIDDAG - timedelta(hours=10 - 3 * i)).isoformat(), "uitkomst": "niet bereikt", "punten": []}])
    E.melden("r", "k", "nu", "x", moment=MIDDAG - timedelta(hours=1))
    assert "al 3 keer" in E.tik(moment=MIDDAG, http=Nep())


def test_vastloper_wordt_een_nu_punt_en_verdwijnt_als_hij_klaar_is(E):
    E.routine_hartslag("begin", "r1", moment=MIDDAG - timedelta(minutes=100))
    assert E.waakhond(MIDDAG) == ["vast:r1"]
    assert E._lees("wachtrij.json", [])[0]["urgentie"] == "nu"
    E.routine_hartslag("klaar", "r1", "ok", moment=MIDDAG)
    assert E._lees("wachtrij.json", [])[0]["status"] == "opgelost"


def test_routine_die_niet_begon_wordt_achterstand(E):
    E.routine_hartslag("klaar", "r1", moment=datetime(2026, 11, 29, 8, 30, tzinfo=timezone.utc))
    assert E.waakhond(datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)) == ["achter:r1"]
    # Op tijd begonnen: geen alarm.
    E.routine_hartslag("klaar", "r1", moment=datetime(2026, 12, 1, 8, 5, tzinfo=timezone.utc))
    assert E.waakhond(datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)) == []


def test_mislukt_wordt_een_punt(E):
    E.routine_hartslag("mislukt", "r1", "Chrome niet verbonden", moment=MIDDAG)
    p = E._lees("wachtrij.json", [])[0]
    assert "Chrome niet verbonden" in p["tekst"]


def test_cron_dag_van_de_maand_en_weekdag():
    spec = importlib.util.spec_from_file_location("e2", PAD)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    d = datetime(2026, 12, 3, 10, 0, tzinfo=timezone.utc)  # donderdag, dag 3
    assert m.cron_past("0 10 1-31/2 * *", d)
    assert not m.cron_past("0 10 1-31/2 * *", d.replace(day=4))
    assert m.cron_past("0 10 * * 4", d)
    assert m.cron_past("30 10,13,16 * * 1-6", d.replace(minute=30, hour=13))
    assert not m.cron_past("30 10,13,16 * * 1-6", d.replace(minute=30, hour=13, day=6))  # zondag


def test_zonder_config_belt_hij_niet(E, tmp_path):
    (tmp_path / "cfg.json").write_text("{}")
    E.melden("r", "k", "nu", "x", moment=MIDDAG - timedelta(minutes=30))
    assert "NIET GECONFIGUREERD" in E.tik(moment=MIDDAG, http=Nep())
    assert E._lees("wachtrij.json", [])[0]["status"] == "open"
