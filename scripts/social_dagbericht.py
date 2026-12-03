#!/usr/bin/env python3
"""Dagbericht social (Daniel, 03-12-2026): elke ochtend één Telegram-bericht met de cijfers
van gisteren, de video van vandaag als bestand en zijn ene taak.

De routine `docs/routines/social-dagbericht.md` meet via Schedchie en roept dit script aan.
De planning staat in data/social/dagplanning.json (buiten git), gevuld door de dinsdagroutine.

  python3 scripts/social_dagbericht.py plan 2026-12-04 --video PAD --taak "..." [--bijschrift "..."] [--titel "..."]
  python3 scripts/social_dagbericht.py stuur --cijfers "regel1\nregel2" [--datum 2026-12-04] [--droog]
  python3 scripts/social_dagbericht.py toon

Antwoordt Daniel op het bericht (of stuurt hij los "gedaan"), dan legt scripts/escaleren.py
dat vast via `noteer_gedaan` in data/social/dagbericht-gedaan.jsonl. Er start geen sessie.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
import uuid
from datetime import date, datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MAP = Path(os.environ.get("SOCIAL_DATA_MAP") or REPO / "data" / "social")
PLANNING = MAP / "dagplanning.json"
VERSTUURD = MAP / "dagberichten.json"
GEDAAN = MAP / "dagbericht-gedaan.jsonl"
CONFIG = Path(os.environ.get("ESCALATIE_CONFIG") or Path.home() / ".omnivaleur" / "escalatie.json")
TG_MAX_VIDEO = 50 * 1024 * 1024  # grens van de bot-API
GEDAAN_WOORDEN = {"gedaan", "klaar", "done", "geplaatst", "staat erop", "check"}


def _lees(p: Path, leeg):
    try:
        return json.loads(p.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return leeg


def _schrijf(p: Path, data) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1))
    tmp.replace(p)


def _token() -> str:
    return Path(os.path.expanduser(os.environ.get("TELEGRAM_TOKEN_BESTAND", "~/.omnivaleur/telegram-token.txt"))).read_text().strip()


def _chat() -> str:
    return str(_lees(CONFIG, {}).get("telegram_chat_id") or "")


def _tg_json(methode: str, body: dict) -> dict:
    req = urllib.request.Request(f"https://api.telegram.org/bot{_token()}/{methode}", method="POST",
                                 headers={"Content-Type": "application/json"}, data=json.dumps(body).encode())
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def _tg_video(pad: Path, bijschrift: str) -> dict:
    grens = uuid.uuid4().hex
    delen = []
    for naam, waarde in (("chat_id", _chat()), ("caption", bijschrift[:1000]), ("supports_streaming", "true")):
        delen.append(f"--{grens}\r\nContent-Disposition: form-data; name=\"{naam}\"\r\n\r\n{waarde}\r\n".encode())
    delen.append(f"--{grens}\r\nContent-Disposition: form-data; name=\"video\"; filename=\"{pad.name}\"\r\n"
                 f"Content-Type: video/mp4\r\n\r\n".encode() + pad.read_bytes() + b"\r\n")
    delen.append(f"--{grens}--\r\n".encode())
    req = urllib.request.Request(f"https://api.telegram.org/bot{_token()}/sendVideo", method="POST",
                                 headers={"Content-Type": f"multipart/form-data; boundary={grens}"}, data=b"".join(delen))
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


def plan(datum: str, video: str | None, taak: str, bijschrift: str = "", titel: str = "") -> dict:
    date.fromisoformat(datum)
    if video and not Path(video).expanduser().exists():
        raise SystemExit(f"video bestaat niet: {video}")
    p = _lees(PLANNING, {})
    p[datum] = {"video": str(Path(video).expanduser()) if video else None, "taak": taak.strip(),
                "bijschrift": bijschrift.strip(), "titel": titel.strip()}
    _schrijf(PLANNING, p)
    return p[datum]


def tekst_bericht(datum: str, cijfers: str, item: dict | None) -> str:
    dag = datetime.fromisoformat(datum).strftime("%d-%m")
    regels = [f"Social {dag}", "", "Gisteren:", cijfers.strip() or "(geen nieuwe cijfers)", ""]
    if item and item.get("taak"):
        regels += ["Jouw taak vandaag:", item["taak"], ""]
        if item.get("titel"):
            regels += ["Titel (YouTube):", item["titel"], ""]
        if item.get("bijschrift"):
            regels += ["Bijschrift om te plakken:", item["bijschrift"], ""]
        regels.append("Antwoord 'gedaan' als hij erop staat.")
    else:
        regels.append("Jouw taak vandaag: niets.")
    return "\n".join(regels)


def stuur(datum: str, cijfers: str, droog: bool = False) -> dict:
    item = _lees(PLANNING, {}).get(datum)
    tekst = tekst_bericht(datum, cijfers, item)
    video = Path(item["video"]) if item and item.get("video") and item.get("taak") else None
    if video and video.stat().st_size > TG_MAX_VIDEO:
        tekst += f"\n\n(Video is te groot voor Telegram; hij staat op de Mac: {video})"
        video = None
    if droog:
        print(tekst)
        print(f"[video: {video}]" if video else "[geen video]")
        return {"droog": True}
    if not _chat():
        raise SystemExit("geen telegram_chat_id in escalatie.json")
    uit = _tg_json("sendMessage", {"chat_id": _chat(), "text": tekst[:4000]})
    if not uit.get("ok"):
        raise SystemExit(f"telegram: {uit}")
    ids = [uit["result"]["message_id"]]
    if video:
        v = _tg_video(video, "Video van vandaag")
        if not v.get("ok"):
            raise SystemExit(f"telegram video: {v}")
        ids.append(v["result"]["message_id"])
    log = _lees(VERSTUURD, [])
    log.append({"datum": datum, "message_ids": ids, "taak": (item or {}).get("taak", ""), "gedaan": False,
                "verstuurd_op": datetime.now().isoformat(timespec="seconds")})
    _schrijf(VERSTUURD, log[-120:])
    return log[-1]


def noteer_gedaan(tekst: str, antwoord_op: int | None, vandaag: str | None = None) -> str | None:
    """Voor escaleren.py. Geeft een bevestiging als dit bericht bij het dagbericht hoort, anders None."""
    log = _lees(VERSTUURD, [])
    vandaag = vandaag or date.today().isoformat()
    doel = None
    if antwoord_op:
        doel = next((r for r in reversed(log) if antwoord_op in r.get("message_ids", [])), None)
    elif tekst.strip().lower().rstrip("!. ") in GEDAAN_WOORDEN:
        doel = next((r for r in reversed(log) if r["datum"] == vandaag and r.get("taak") and not r.get("gedaan")), None)
    if not doel:
        return None
    doel["gedaan"] = True
    doel["antwoord"] = tekst
    _schrijf(VERSTUURD, log)
    GEDAAN.parent.mkdir(parents=True, exist_ok=True)
    with GEDAAN.open("a") as f:
        f.write(json.dumps({"datum": doel["datum"], "antwoord": tekst, "op": datetime.now().isoformat(timespec="seconds")},
                           ensure_ascii=False) + "\n")
    return f"Genoteerd voor {doel['datum']}: {tekst}. Ik meet het mee in het bericht van morgen."


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan")
    p.add_argument("datum")
    p.add_argument("--video")
    p.add_argument("--taak", required=True)
    p.add_argument("--bijschrift", default="")
    p.add_argument("--titel", default="")
    s = sub.add_parser("stuur")
    s.add_argument("--datum", default=date.today().isoformat())
    s.add_argument("--cijfers", default="")
    s.add_argument("--droog", action="store_true")
    sub.add_parser("toon")
    a = ap.parse_args(argv)
    if a.cmd == "plan":
        print(json.dumps(plan(a.datum, a.video, a.taak, a.bijschrift, a.titel), ensure_ascii=False, indent=1))
    elif a.cmd == "stuur":
        cijfers = a.cijfers.replace("\\n", "\n")
        print(json.dumps(stuur(a.datum, cijfers, a.droog), ensure_ascii=False))
    else:
        print(json.dumps(_lees(PLANNING, {}), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
