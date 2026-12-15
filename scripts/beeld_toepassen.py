#!/usr/bin/env python3
"""
Zet de onderwerpbeelden (backend/content/scene_hero.py + beeld_plan.py) op artikelen.

Per artikel in PLAN (en de Nederlandse tweeling): beeld renderen, `featured_image_url`
omzetten, de oude afbeelding in het Article-schema meenemen, en in verkopersgidsen
(pillar B) de app-screenshots weghalen die niets met het onderwerp te maken hebben.
Wat blijft staat in beeld_plan.APP_SCREENSHOTS.

    python3.13 scripts/beeld_toepassen.py              # droog: toont wat er zou gebeuren
    python3.13 scripts/beeld_toepassen.py --apply --nur-beelden   # eerst alleen renderen, dan commit en deploy
    python3.13 scripts/beeld_toepassen.py --apply      # daarna: database omzetten
    python3.13 scripts/beeld_toepassen.py --apply slug1 slug2
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.config import settings  # noqa: E402
from backend.content.beeld_plan import APP_SCREENSHOTS, PLAN  # noqa: E402
from backend.content.scene_hero import render_batch, scene_path  # noqa: E402
from backend.database import get_db  # noqa: E402

SITE = "https://omnivaleur.com"
APP_SHOT = re.compile(r'<figure class="app-shot".*?</figure>', re.S)


def _schoon_screenshots(rij: dict, en_slug: str) -> tuple[str, int]:
    body = rij.get("body_html") or ""
    if rij.get("pillar") != "B":
        return body, 0
    toegestaan = set(APP_SCREENSHOTS.get(en_slug, []))
    weg = 0

    def vervang(m):
        nonlocal weg
        src = re.search(r'src="([^"]+)"', m.group(0))
        if src and src.group(1) in toegestaan:
            return m.group(0)
        weg += 1
        return ""

    return APP_SHOT.sub(vervang, body), weg


def main() -> None:
    apply = "--apply" in sys.argv
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    db = get_db()
    opdrachten, werk = [], []
    for slug, (scene, en, nl) in PLAN.items():
        if only and slug not in only:
            continue
        rijen = db.table("content_pages").select("*").eq("slug", slug).eq("language", "en").execute().data
        tweelingen = db.table("content_pages").select("*").like("translation_of", f"%:{slug}").execute().data
        for rij, par in [(r, en) for r in rijen] + [(r, nl) for r in tweelingen]:
            opdrachten.append((rij["slug"], scene, par))
            werk.append((rij, slug))

    for rij, en_slug in werk:
        _, weg = _schoon_screenshots(rij, en_slug)
        print(f"{rij['language']} {rij['slug']}: beeld nieuw, {weg} app-screenshot(s) weg")
    if not apply:
        print("\nDroog. Met --apply schrijven.")
        return

    gelukt = set(render_batch(opdrachten))
    if "--nur-beelden" in sys.argv:
        print(len(gelukt), "beelden gerenderd; commit en deploy eerst, schrijf daarna zonder --nur-beelden")
        return
    for rij, en_slug in werk:
        if rij["slug"] not in gelukt:
            print("MISLUKT", rij["slug"])
            continue
        nieuw = f"{SITE}/assets/blog/scene/{rij['slug']}.jpg"
        oud = rij.get("featured_image_url")
        body, _ = _schoon_screenshots(rij, en_slug)
        wijz = {"featured_image_url": nieuw, "body_html": body}
        if oud and rij.get("article_json_ld"):
            wijz["article_json_ld"] = json.loads(json.dumps(rij["article_json_ld"]).replace(oud, nieuw))
        db.table("content_pages").update(wijz).eq("id", rij["id"]).execute()
        print("OK", rij["slug"], scene_path(rij["slug"]).stat().st_size // 1000, "kB")


if __name__ == "__main__":
    main()
