#!/usr/bin/env python3
"""Dagbericht social (Daniel, 03-12-2026): elke ochtend één Telegram-bericht met de cijfers
van gisteren, de video van vandaag als bestand en zijn ene taak.

De routine `docs/routines/social-dagbericht.md` meet via Schedchie en roept dit script aan.
De planning staat in data/social/dagplanning.json (buiten git), gevuld door de dinsdagroutine.

  python3 scripts/social_dagbericht.py plan 2026-12-04 [--lijn EN|NL] --video PAD --taak "..." [--bijschrift "..."] [--titel "..."]
  python3 scripts/social_dagbericht.py stuur --cijfers "regel1\nregel2" [--datum 2026-12-04] [--droog]
  python3 scripts/social_dagbericht.py toon

Antwoordt Daniel op het bericht (of stuurt hij los "gedaan"), dan legt scripts/escaleren.py
dat vast via `noteer_gedaan` in data/social/dagbericht-gedaan.jsonl. Er start geen sessie.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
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


def _programma(naam: str) -> str:
    """ffmpeg/ffprobe, ook als de geplande taak Homebrew niet in het pad heeft."""
    pad = shutil.which(naam) or f"/opt/homebrew/bin/{naam}"
    if not Path(pad).exists():
        raise SystemExit(f"{naam} niet gevonden; zonder kan de video niet goed op Telegram")
    return pad


def video_maten(pad: Path) -> dict:
    """Breedte, hoogte en duur zoals de video op het scherm hoort te staan."""
    uit = subprocess.run([_programma("ffprobe"), "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height:stream_side_data=rotation:format=duration", "-of", "json", str(pad)],
                         capture_output=True, check=True, text=True).stdout
    d = json.loads(uit)
    s = d["streams"][0]
    b, h = int(s["width"]), int(s["height"])
    if any(abs(int(z.get("rotation", 0))) % 180 == 90 for z in s.get("side_data_list", [])):
        b, h = h, b
    return {"width": b, "height": h, "duration": round(float(d["format"]["duration"]))}


def voorbeeldplaatje(pad: Path) -> bytes:
    """Eerste beeld als JPEG van hoogstens 320 px, zoals Telegram een thumbnail wil."""
    return subprocess.run([_programma("ffmpeg"), "-v", "error", "-i", str(pad), "-frames:v", "1",
                           "-vf", "scale=320:320:force_original_aspect_ratio=decrease", "-f", "image2pipe",
                           "-vcodec", "mjpeg", "-"], capture_output=True, check=True).stdout


def _tg_video(pad: Path, bijschrift: str) -> dict:
    # Maten zelf meegeven: boven 10 MB leest Telegram ze niet uit en toont het een uitgerekt vierkant (12-12-2026).
    grens = uuid.uuid4().hex
    delen = []
    velden = {"chat_id": _chat(), "caption": bijschrift[:1000], "supports_streaming": "true", **video_maten(pad)}
    for naam, waarde in velden.items():
        delen.append(f"--{grens}\r\nContent-Disposition: form-data; name=\"{naam}\"\r\n\r\n{waarde}\r\n".encode())
    for veld, bestandsnaam, soort, inhoud in (("video", pad.name, "video/mp4", pad.read_bytes()),
                                              ("thumbnail", "thumb.jpg", "image/jpeg", voorbeeldplaatje(pad))):
        delen.append(f"--{grens}\r\nContent-Disposition: form-data; name=\"{veld}\"; filename=\"{bestandsnaam}\"\r\n"
                     f"Content-Type: {soort}\r\n\r\n".encode() + inhoud + b"\r\n")
    delen.append(f"--{grens}--\r\n".encode())
    req = urllib.request.Request(f"https://api.telegram.org/bot{_token()}/sendVideo", method="POST",
                                 headers={"Content-Type": f"multipart/form-data; boundary={grens}"}, data=b"".join(delen))
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


LIJNEN = ("EN", "NL")  # Engelse lijn (@omnivaleur) en Nederlandse lijn (Danieldevs), sinds 03-12-2026 samen in één bericht


def _dag(p: dict, datum: str) -> dict:
    """Taken van één dag per lijn. Oude vorm (één taak zonder lijn) telt als EN."""
    d = p.get(datum) or {}
    return {"EN": d} if "taak" in d else d


def plan(datum: str, video: str | None, taak: str, bijschrift: str = "", titel: str = "", lijn: str = "EN") -> dict:
    date.fromisoformat(datum)
    if lijn not in LIJNEN:
        raise SystemExit(f"lijn moet een van {LIJNEN} zijn")
    if video and not Path(video).expanduser().exists():
        raise SystemExit(f"video bestaat niet: {video}")
    p = _lees(PLANNING, {})
    d = _dag(p, datum)
    d[lijn] = {"video": str(Path(video).expanduser()) if video else None, "taak": taak.strip(),
               "bijschrift": bijschrift.strip(), "titel": titel.strip()}
    p[datum] = d
    _schrijf(PLANNING, p)
    return d[lijn]


def tekst_bericht(datum: str, cijfers: str, items: dict | None) -> str:
    """items: {lijn: taak}. Eén lijn met een taak heet gewoon 'Jouw taak vandaag'."""
    if items and "taak" in items:
        items = {"EN": items}
    taken = {l: i for l, i in (items or {}).items() if i and i.get("taak")}
    dag = datetime.fromisoformat(datum).strftime("%d-%m")
    # Opmaak (Daniel, 21-12-2026: overzichtelijker): kop, streep, cijfers per video op eigen regel,
    # dan de taak. Cijferregels mogen "EN:"/"NL:" kopjes en "- " regels bevatten; die blijven staan.
    streep = "\u2500" * 18
    regels = [f"SOCIAL {dag}", streep, "CIJFERS (laatste 3 dagen)", cijfers.strip() or "(geen nieuwe cijfers)", streep]
    if not taken:
        regels.append("JOUW TAAK VANDAAG: niets.")
        return "\n".join(regels)
    for lijn, item in taken.items():
        kop = "JOUW TAAK VANDAAG" if len(taken) == 1 else f"JOUW TAAK VANDAAG, {'Engels (@omnivaleur)' if lijn == 'EN' else 'Nederlands (Danieldevs)'}"
        regels += [kop, item["taak"], ""]
        if item.get("titel"):
            regels += ["Titel (YouTube):", item["titel"], ""]
        if item.get("bijschrift"):
            regels += ["Bijschrift om te plakken:", item["bijschrift"], ""]
    regels.append("Antwoord 'gedaan' als alles erop staat.")
    return "\n".join(regels)


def stuur(datum: str, cijfers: str, droog: bool = False) -> dict:
    items = _dag(_lees(PLANNING, {}), datum)
    taken = {l: i for l, i in items.items() if i and i.get("taak")}
    tekst = tekst_bericht(datum, cijfers, items)
    videos = []
    for lijn, item in taken.items():
        if not item.get("video"):
            continue
        v = Path(item["video"])
        if v.stat().st_size > TG_MAX_VIDEO:
            tekst += f"\n\n({lijn}: video is te groot voor Telegram; hij staat op de Mac: {v})"
        else:
            videos.append((lijn, v))
    if droog:
        print(tekst)
        print("\n".join(f"[video {l}: {v}]" for l, v in videos) or "[geen video]")
        return {"droog": True}
    if not _chat():
        raise SystemExit("geen telegram_chat_id in escalatie.json")
    uit = _tg_json("sendMessage", {"chat_id": _chat(), "text": tekst[:4000]})
    if not uit.get("ok"):
        raise SystemExit(f"telegram: {uit}")
    ids = [uit["result"]["message_id"]]
    for lijn, video in videos:
        naam = "Engelse" if lijn == "EN" else "Nederlandse"
        v = _tg_video(video, f"{naam} video van vandaag" if len(taken) > 1 else "Video van vandaag")
        if not v.get("ok"):
            raise SystemExit(f"telegram video: {v}")
        ids.append(v["result"]["message_id"])
    log = _lees(VERSTUURD, [])
    log.append({"datum": datum, "message_ids": ids, "taak": " | ".join(f"{l}: {i['taak']}" for l, i in taken.items()),
                "gedaan": False, "verstuurd_op": datetime.now().isoformat(timespec="seconds")})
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
    p.add_argument("--lijn", default="EN", choices=["EN", "NL"])
    s = sub.add_parser("stuur")
    s.add_argument("--datum", default=date.today().isoformat())
    s.add_argument("--cijfers", default="")
    s.add_argument("--droog", action="store_true")
    sub.add_parser("toon")
    a = ap.parse_args(argv)
    if a.cmd == "plan":
        print(json.dumps(plan(a.datum, a.video, a.taak, a.bijschrift, a.titel, a.lijn), ensure_ascii=False, indent=1))
    elif a.cmd == "stuur":
        cijfers = a.cijfers.replace("\\n", "\n")
        print(json.dumps(stuur(a.datum, cijfers, a.droog), ensure_ascii=False))
    else:
        print(json.dumps(_lees(PLANNING, {}), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
