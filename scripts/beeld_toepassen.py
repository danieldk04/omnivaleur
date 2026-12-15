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

import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.config import settings  # noqa: E402
from backend.content.beeld_plan import APP_SCREENSHOTS, PLAN  # noqa: E402
from backend.content.beeld_auto import alt_uit_params, kies  # noqa: E402
from backend.content.scene_hero import render_batch, scene_path, schrijf_alt  # noqa: E402
from backend.database import get_db  # noqa: E402

SITE = "https://omnivaleur.com"
APP_SHOT = re.compile(r'<figure class="app-shot".*?</figure>', re.S)


D = "/assets/dashboard/"


def _toegestaan(en_slug: str) -> list[str]:
    """Welke app-screenshots passen bij dit verkopersgidsartikel (leeg = geen)."""
    if en_slug in APP_SCREENSHOTS:
        return APP_SCREENSHOTS[en_slug]
    regels = [
        (("margin", "profit", "price", "pricing"), ["margin-calculator"]),
        (("tax", "vat", "kvk", "dac7", "income", "business", "register"), ["analytics-revenue"]),
        (("relist", "bump"), ["stale-listings"]),
        (("inventory", "how-many", "sell-through", "source", "sourcing"), ["items-crosslisted"]),
        (("same-item-twice",), ["platforms-connected"]),
    ]
    for sleutels, shots in regels:
        if any(k in en_slug for k in sleutels):
            return [D + x + ".webp" for x in shots]
    if any(k in en_slug for k in ("automation", "crosslist", "tools", "cross-list")):
        keuze = ["items-crosslisted", "platforms-connected", "bulk-import", "dashboard-overview"]
        return [D + keuze[int(hashlib.sha256(en_slug.encode()).hexdigest()[:4], 16) % 4] + ".webp"]
    return []


def _schoon_screenshots(rij: dict, en_slug: str) -> tuple[str, int]:
    body = rij.get("body_html") or ""
    if rij.get("pillar") != "B":
        return body, 0
    toegestaan = set(_toegestaan(en_slug))
    weg = 0

    def vervang(m):
        nonlocal weg
        src = re.search(r'src="([^"]+)"', m.group(0))
        if src and src.group(1) in toegestaan:
            return m.group(0)
        weg += 1
        return ""

    return APP_SHOT.sub(vervang, body), weg


def _alle_rijen(db) -> list[dict]:
    rijen, off = [], 0
    while True:
        r = db.table("content_pages").select("*").eq("status", "published").range(off, off + 199).execute().data
        rijen += r
        if len(r) < 200:
            return rijen
        off += 200


def main() -> None:
    apply = "--apply" in sys.argv
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    db = get_db()
    opdrachten, werk = [], []
    for rij in _alle_rijen(db):
        en_slug = rij["slug"] if rij["language"] == "en" else ((rij.get("translation_of") or "").split(":")[-1] or rij["slug"])
        if not en_slug or (only and en_slug not in only):
            continue
        taal = rij["language"]
        if en_slug in PLAN:
            scene, en, nl = PLAN[en_slug]
            par = en if taal == "en" else nl
            alt = alt_uit_params(scene, par, taal, rij.get("h1") or rij["title"])
        else:
            scene, par, alt = kies(rij, en_slug)
        opdrachten.append((rij["slug"], scene, par))
        werk.append((rij, en_slug, alt))

    for rij, en_slug, alt in werk:
        _, weg = _schoon_screenshots(rij, en_slug)
        print(f"{rij['language']} {rij['pillar']} {rij['slug']}: {weg} screenshot(s) weg | {alt[:90]}")
    if not apply:
        print("\nDroog. Met --apply schrijven.")
        return

    gelukt = set(render_batch(opdrachten))
    for rij, en_slug, alt in werk:
        if rij["slug"] in gelukt:
            schrijf_alt(rij["slug"], alt)
    if "--nur-beelden" in sys.argv:
        print(len(gelukt), "beelden gerenderd; commit en deploy eerst, schrijf daarna zonder --nur-beelden")
        return
    for rij, en_slug, alt in werk:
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
