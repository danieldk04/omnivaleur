#!/usr/bin/env python3
"""
Dagelijkse stap voor onderwerpbeelden: artikelen zonder onderwerpbeeld (nieuw uit de blogmachine) krijgen er een.

Doet niets als alle gepubliceerde pagina's al een beeld in /assets/blog/scene/ hebben. Anders: beelden
renderen (Chrome), alleen de beeldbestanden committen en pushen, wachten tot de server die commit draait,
en dan de database omzetten (beeld_toepassen.py). Draait lokaal; Railway heeft geen Chrome.
Gebruik: python3.13 scripts/beeld_dagelijks.py
"""
from __future__ import annotations

import subprocess
import sys
import time
import urllib.request
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def run(*a: str) -> str:
    r = subprocess.run(a, cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"{' '.join(a)} mislukt: {r.stderr[-400:] or r.stdout[-400:]}")
    return r.stdout


def main() -> None:
    from backend.database import get_db
    db = get_db()
    rijen, off = [], 0
    while True:
        r = db.table("content_pages").select("slug,featured_image_url").eq("status", "published").range(off, off + 199).execute().data
        rijen += r
        if len(r) < 200:
            break
        off += 200
    zonder = [x["slug"] for x in rijen if "/assets/blog/scene/" not in (x["featured_image_url"] or "")]
    if not zonder:
        print("Alle pagina's hebben een onderwerpbeeld, niets te doen.")
        return
    print(len(zonder), "pagina's zonder onderwerpbeeld:", ", ".join(zonder[:10]))
    run("git", "pull", "--rebase", "--autostash", "origin", "main")
    run("python3.13", "scripts/beeld_toepassen.py", "--apply", "--nur-beelden")
    run("git", "add", "frontend/assets/blog/scene")
    if run("git", "status", "--porcelain", "frontend/assets/blog/scene").strip():
        run("git", "commit", "-m", f"Onderwerpbeelden voor {len(zonder)} nieuwe pagina's\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>")
        run("git", "push", "origin", "main")
    commit = run("git", "rev-parse", "--short=8", "HEAD").strip()
    for _ in range(30):
        try:
            h = json.load(urllib.request.urlopen("https://omnivaleur.com/health", timeout=20))
            if h.get("commit", "").startswith(commit[:7]) or h.get("commit") == commit:
                break
        except Exception:
            pass
        time.sleep(20)
    else:
        raise SystemExit("Server draait de commit nog niet; later opnieuw draaien, de database is niet omgezet.")
    time.sleep(30)
    print(run("python3.13", "scripts/beeld_toepassen.py", "--apply")[-600:])


if __name__ == "__main__":
    main()
