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


# ---------------------------------------------------------------- Telegram
class TgNep:
    def __init__(self):
        self.verstuurd = []

    def __call__(self, methode, url, sleutel, body=None):
        self.verstuurd.append(body)
        return {"ok": True, "result": {"message_id": 7}}


@pytest.fixture()
def tg(E, tmp_path, monkeypatch):
    (tmp_path / "tok.txt").write_text("123:abc")
    monkeypatch.setenv("TELEGRAM_TOKEN_BESTAND", str(tmp_path / "tok.txt"))
    (tmp_path / "cfg.json").write_text(json.dumps({"telegram_chat_id": 42}))
    E._accu_echt = E.accu_check
    monkeypatch.setattr(E, "accu_check", lambda *a, **k: "geen accu-info")  # echte pmset-stand mag de test niet beïnvloeden
    return E


def test_telegram_bundelt_alles_in_een_bericht(tg):
    for i in range(3):
        tg.melden(f"r{i}", f"k{i}", "nu", f"probleem {i}", moment=MIDDAG - timedelta(minutes=20))
    nep = TgNep()
    tg.tik(moment=MIDDAG, http=nep)
    assert len(nep.verstuurd) == 1
    assert all(f"probleem {i}" in nep.verstuurd[0]["text"] for i in range(3))
    assert {p["status"] for p in tg._lees("wachtrij.json", [])} == {"gebeld"}


def test_antwoord_op_bericht_start_sessie_en_sluit_punten(tg):
    tg.melden("r", "k", "nu", "x", moment=MIDDAG - timedelta(minutes=20))
    tg.tik(moment=MIDDAG, http=TgNep())
    sessies = []
    upd = {"message": {"chat": {"id": 42}, "text": "Ja, doorgaan", "reply_to_message": {"message_id": 7}}}
    uit = tg.verwerk_bericht(upd, tg.config(), http=TgNep(), start=lambda o, i=None: sessies.append(o) or True)
    assert uit == "sessie gestart" and "Ja, doorgaan" in sessies[0]
    assert tg._lees("wachtrij.json", [])[0]["status"] == "beantwoord"


@pytest.mark.parametrize("commando,verwacht", [("/beheer", "omnivaleur.com/beheer"), ("/onzin", "ken ik niet")])
def test_commando_is_nooit_een_antwoord_op_open_punten(tg, commando, verwacht):
    tg.melden("r", "k", "nu", "x", moment=MIDDAG - timedelta(minutes=20))
    tg.tik(moment=MIDDAG, http=TgNep())
    sessies, nep = [], TgNep()
    upd = {"message": {"chat": {"id": 42}, "text": commando, "reply_to_message": {"message_id": 7}}}
    tg.verwerk_bericht(upd, tg.config(), http=nep, start=lambda o, i=None: sessies.append(o) or True)
    assert not sessies and verwacht in nep.verstuurd[0]["text"]
    assert tg._lees("wachtrij.json", [])[0]["status"] == "gebeld"


def test_vreemde_afzender_wordt_genegeerd(tg):
    sessies = []
    upd = {"message": {"chat": {"id": 999}, "text": "!verwijder alles"}}
    assert tg.verwerk_bericht(upd, tg.config(), http=TgNep(), start=lambda o, i=None: sessies.append(o)) == "genegeerd"
    assert not sessies


def test_losse_opdracht_met_uitroepteken_start_sessie(tg):
    sessies = []
    upd = {"message": {"chat": {"id": 42}, "text": "!kijk naar de leads"}}
    tg.verwerk_bericht(upd, tg.config(), http=TgNep(), start=lambda o, i=None: sessies.append(o) or True)
    assert "kijk naar de leads" in sessies[0]


def test_onbeantwoord_bericht_komt_een_keer_terug(tg):
    tg.melden("r", "k", "nu", "x", moment=MIDDAG - timedelta(minutes=20))
    tg.tik(moment=MIDDAG, http=TgNep())
    nep = TgNep()
    tg.tik(moment=MIDDAG + timedelta(hours=5), http=nep)
    assert len(nep.verstuurd) == 1  # opnieuw verstuurd
    tg.tik(moment=MIDDAG + timedelta(hours=11), http=nep)
    assert len(nep.verstuurd) == 1  # maar niet eindeloos


def test_logboek_krijgt_aanleiding_antwoord_en_uitkomst(E, tmp_path):
    E.LOG = tmp_path / "log.md"
    info = {"antwoord": "stop hem en draai opnieuw", "punten": [{"bron": "r1", "sleutel": "vast:r1", "tekst": "Routine r1 liep vast", "aantal": 2}]}
    stand = E.schrijf_logboek(info, "Routine gestopt en opnieuw gestart, nu klaar.", True, 3, "20261201-120000", push=False)
    t = E.LOG.read_text()
    assert stand == "niet gepusht"
    assert "r1: gelukt" in t and "Routine r1 liep vast (2x)" in t and "stop hem en draai opnieuw" in t and "3 acties" in t


def test_stap_lekt_geen_sleutels_en_slaat_lezen_over(E):
    assert E._stap({"name": "Read", "input": {"file_path": "x"}}) is None
    r = E._stap({"name": "Bash", "input": {"command": "curl -H sk-ant-api03-AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA https://x"}})
    assert "AAAAAAAAAA" not in r


def test_draai_meldt_start_voortgang_en_eind(E, tmp_path, monkeypatch):
    E.LOG = tmp_path / "log.md"
    monkeypatch.setattr(E, "schrijf_logboek", lambda *a, **k: "niet gepusht")
    (tmp_path / "tok.txt").write_text("1:a")
    monkeypatch.setenv("TELEGRAM_TOKEN_BESTAND", str(tmp_path / "tok.txt"))
    (tmp_path / "cfg.json").write_text(json.dumps({"telegram_chat_id": 42}))
    nep_claude = tmp_path / "claude"
    nep_claude.write_text("#!/bin/sh\n"
        'echo \'{"type":"assistant","message":{"content":[{"type":"tool_use","name":"Bash","input":{"description":"routine stoppen"}}]}}\'\n'
        'echo \'{"type":"result","result":"Gestopt en herstart.","is_error":false}\'\n')
    nep_claude.chmod(0o755)
    pad = tmp_path / "s.json"
    pad.write_text(json.dumps({"opdracht": "x", "exe": str(nep_claude), "stempel": "t1",
                               "info": {"antwoord": "ja", "punten": [{"bron": "r1", "sleutel": "k", "tekst": "vast", "aantal": 1}]}}))
    (E.MAP / "sessies").mkdir(parents=True, exist_ok=True)
    nep = TgNep()
    assert E.draai(str(pad), http=nep) == 0
    teksten = [b["text"] for b in nep.verstuurd]
    assert teksten[0].startswith("▶ Bezig met") and "vast" in teksten[0]
    assert any("routine stoppen" in t for t in teksten)
    assert teksten[-1].startswith("✔ Klaar") and "Gestopt en herstart" in teksten[-1]


def test_kort_ja_zonder_open_punt_start_geen_sessie(tg):
    sessies = []
    upd = {"message": {"chat": {"id": 42}, "text": "ja"}}
    assert tg.verwerk_bericht(upd, tg.config(), http=TgNep(), start=lambda o, i=None: sessies.append(o)) == "niets open"
    assert not sessies


def test_accu_meldt_overstap_en_drempels_een_keer(tg):
    nep = TgNep()
    cfg = tg.config()
    aan = "Now drawing from 'AC Power'\n -InternalBattery-0\t80%; charging"
    accu = lambda p: f"Now drawing from 'Battery Power'\n -InternalBattery-0\t{p}%; discharging"
    assert tg._accu_echt(cfg, nep, aan) == "accu ok"
    assert tg._accu_echt(cfg, nep, accu(79)) == "accu begonnen"
    assert tg._accu_echt(cfg, nep, accu(50)) == "accu ok"
    assert tg._accu_echt(cfg, nep, accu(29)) == "waarschuwing 30%"
    assert tg._accu_echt(cfg, nep, accu(28)) == "accu ok"          # niet nog eens
    assert tg._accu_echt(cfg, nep, accu(14)) == "waarschuwing 15%"
    assert tg._accu_echt(cfg, nep, accu(4)) == "waarschuwing 5%"
    assert tg._accu_echt(cfg, nep, accu(1)) == "waarschuwing 1%"
    assert tg._accu_echt(cfg, nep, accu(1)) == "accu ok"
    assert tg._accu_echt(cfg, nep, aan) == "stroom terug"
    assert len(nep.verstuurd) == 6


def test_dagverslag_een_keer_per_dag_na_19_uur(tg):
    avond = datetime.now().astimezone().replace(hour=19, minute=30, second=0, microsecond=0).astimezone(timezone.utc)
    tg.routine_hartslag("klaar", "omnivaleur-a", "ok", moment=avond - timedelta(hours=5))
    tg.routine_hartslag("mislukt", "omnivaleur-b", "stuk", moment=avond - timedelta(hours=4))
    nep = TgNep()
    assert tg.dagrapport(tg.config(), avond - timedelta(hours=1), nep) == ""   # te vroeg
    assert tg.dagrapport(tg.config(), avond, nep) == "dagverslag verstuurd"
    assert tg.dagrapport(tg.config(), avond + timedelta(minutes=10), nep) == ""  # niet nog eens
    tekst = nep.verstuurd[0]["text"]
    assert "1 routine(s) gelukt" in tekst and "1 mislukt (b)" in tekst
    assert len(nep.verstuurd) == 1
