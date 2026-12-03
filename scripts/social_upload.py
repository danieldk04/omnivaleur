#!/usr/bin/env python3
"""Tijdelijke link naar een video, zodat Schedchie (upload_media met `url`) hem kan ophalen.

Schedchie draait gehost en kan geen lokale bestanden lezen. Dit zet de video in een PRIVÉ
emmer van ons eigen Supabaseproject en geeft een ondertekende link die na een uur verloopt.
Na het inplannen: `opruimen` (Schedchie heeft dan zijn eigen kopie).

  /usr/local/bin/python3 scripts/social_upload.py link ~/Downloads/video.mp4
  /usr/local/bin/python3 scripts/social_upload.py opruimen
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from backend.database import get_db  # noqa: E402

EMMER = "social-tijdelijk"
GELDIG_S = 3600


def _emmer():
    db = get_db()
    if EMMER not in [b.name for b in db.storage.list_buckets()]:
        db.storage.create_bucket(EMMER, options={"public": False})
    return db.storage.from_(EMMER)


def link(pad: str) -> str:
    p = Path(pad).expanduser()
    naam = f"{int(time.time())}-{p.name}"
    e = _emmer()
    e.upload(naam, p.read_bytes(), {"content-type": "video/mp4"})
    uit = e.create_signed_url(naam, GELDIG_S)
    return uit.get("signedURL") or uit.get("signedUrl")


def opruimen() -> int:
    e = _emmer()
    namen = [o["name"] for o in (e.list() or [])]
    if namen:
        e.remove(namen)
    return len(namen)


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "link":
        print(link(sys.argv[2]))
    elif len(sys.argv) == 2 and sys.argv[1] == "opruimen":
        print(f"{opruimen()} verwijderd")
    else:
        print(__doc__)
        sys.exit(1)
