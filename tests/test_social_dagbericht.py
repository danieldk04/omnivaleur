"""Social-dagbericht: tekst, planning en 'gedaan' via Telegram zonder sessie (03-12-2026)."""
import importlib.util
import json
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"


def _laad(naam, bestand):
    spec = importlib.util.spec_from_file_location(naam, SCRIPTS / bestand)
    m = importlib.util.module_from_spec(spec)
    sys.modules[naam] = m
    spec.loader.exec_module(m)
    return m


@pytest.fixture()
def D(tmp_path, monkeypatch):
    monkeypatch.setenv("SOCIAL_DATA_MAP", str(tmp_path / "s"))
    monkeypatch.setenv("ESCALATIE_MAP", str(tmp_path / "e"))
    monkeypatch.setenv("ESCALATIE_CONFIG", str(tmp_path / "cfg.json"))
    (tmp_path / "cfg.json").write_text(json.dumps({"telegram_chat_id": 42}))
    return _laad("social_dagbericht", "social_dagbericht.py")


def test_bericht_met_taak_noemt_taak_en_bijschrift(D, tmp_path):
    v = tmp_path / "v.mp4"
    v.write_bytes(b"x")
    D.plan("2026-12-04", str(v), "Plaats met de hand op TikTok en YouTube", "double selling? not anymore", "He Sold The Same Hoodie Twice")
    t = D.tekst_bericht("2026-12-04", "TikTok 0 | YouTube 0", D._dag(D._lees(D.PLANNING, {}), "2026-12-04"))
    assert "Social 04-12" in t and "met de hand" in t and "not anymore" in t and "Hoodie" in t and "gedaan" in t


def test_bericht_zonder_taak(D):
    t = D.tekst_bericht("2026-12-05", "Instagram 130", None)
    assert "niets" in t and "gedaan" not in t


def test_plan_weigert_ontbrekende_video(D):
    with pytest.raises(SystemExit):
        D.plan("2026-12-04", "/bestaat/niet.mp4", "x")


def test_gedaan_als_antwoord_of_los_woord(D):
    D._schrijf(D.VERSTUURD, [{"datum": "2026-12-04", "message_ids": [11, 12], "taak": "plaats", "gedaan": False}])
    assert D.noteer_gedaan("hoi", None, "2026-12-04") is None
    assert D.noteer_gedaan("Gedaan!", None, "2026-12-04")
    assert D._lees(D.VERSTUURD, [])[0]["gedaan"] is True
    assert D.noteer_gedaan("staat er al op", 12, "2026-12-05")
    assert D.noteer_gedaan("x", 99, "2026-12-04") is None


def test_escaleren_start_geen_sessie_bij_gedaan(D, tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    (tmp_path / "tok.txt").write_text("123:abc")
    monkeypatch.setenv("TELEGRAM_TOKEN_BESTAND", str(tmp_path / "tok.txt"))
    E = _laad("escaleren_dagbericht_t", "escaleren.py")
    D._schrijf(D.VERSTUURD, [{"datum": "2026-12-04", "message_ids": [11], "taak": "plaats", "gedaan": False}])
    verstuurd, sessies = [], []
    nep = lambda methode, url, token, body=None: verstuurd.append(body) or {"ok": True, "result": {"message_id": 1}}  # noqa: E731
    upd = {"message": {"chat": {"id": 42}, "text": "gedaan", "reply_to_message": {"message_id": 11}}}
    assert E.verwerk_bericht(upd, E.config(), http=nep, start=lambda o, i=None: sessies.append(o) or True) == "dagbericht"
    assert not sessies and "Genoteerd" in verstuurd[0]["text"]


def test_en_en_nl_in_een_bericht(D, tmp_path, capsys):
    v = tmp_path / "v.mp4"
    v.write_bytes(b"x")
    D.plan("2026-12-10", str(v), "TikTok met de hand", lijn="EN")
    D.plan("2026-12-10", str(v), "TikTok NL met de hand", "bijschrift nl", lijn="NL")
    D.stuur("2026-12-10", "x", droog=True)
    uit = capsys.readouterr().out
    assert "Engels (@omnivaleur)" in uit and "Nederlands (Danieldevs)" in uit and "bijschrift nl" in uit
    assert uit.count("[video") == 2


def test_oude_planning_zonder_lijn_telt_als_en(D):
    D._schrijf(D.PLANNING, {"2026-12-04": {"video": None, "taak": "oud", "bijschrift": "", "titel": ""}})
    D.plan("2026-12-04", None, "nieuw nl", lijn="NL")
    d = D._dag(D._lees(D.PLANNING, {}), "2026-12-04")
    assert d["EN"]["taak"] == "oud" and d["NL"]["taak"] == "nieuw nl"


def test_video_gaat_met_eigen_maten_naar_telegram(D, tmp_path, monkeypatch):
    """Zonder width/height toont Telegram een video boven 10 MB uitgerekt (12-12-2026)."""
    v = tmp_path / "v.mp4"
    v.write_bytes(b"film")
    (tmp_path / "tok.txt").write_text("123:abc")
    monkeypatch.setenv("TELEGRAM_TOKEN_BESTAND", str(tmp_path / "tok.txt"))
    monkeypatch.setattr(D, "video_maten", lambda p: {"width": 1080, "height": 1920, "duration": 17})
    monkeypatch.setattr(D, "voorbeeldplaatje", lambda p: b"jpg")
    gezien = []

    class Antwoord:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return b'{"ok": true}'

    monkeypatch.setattr(D.urllib.request, "urlopen", lambda req, timeout: gezien.append(req.data) or Antwoord())
    D._tg_video(v, "Video van vandaag")
    for naam, waarde in (("width", b"1080"), ("height", b"1920"), ("duration", b"17")):
        assert b'name="%s"\r\n\r\n%s\r\n' % (naam.encode(), waarde) in gezien[0]
    assert b'name="thumbnail"; filename="thumb.jpg"' in gezien[0]
