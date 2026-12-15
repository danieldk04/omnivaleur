#!/usr/bin/env python3
"""
Echte schermafbeeldingen van openbare hulppagina's (beeld_plan.BRON_SCREENSHOTS) in artikelen zetten.

    python3.13 scripts/beeld_bronnen.py --apply --nur-beelden   # vastleggen, dan commit en deploy
    python3.13 scripts/beeld_bronnen.py --apply                 # figuur in de artikelen (EN en NL)
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.content.beeld_plan import BRON_SCREENSHOTS  # noqa: E402
from backend.database import get_db  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "frontend" / "assets" / "blog" / "bron"


def leg_vast() -> None:
    from playwright.sync_api import sync_playwright
    from PIL import Image

    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        c = b.new_context(viewport={"width": 1280, "height": 900}, locale="en-GB")
        for d in BRON_SCREENSHOTS.values():
            pg = c.new_page()
            pg.goto(d["url"], wait_until="domcontentloaded", timeout=40000)
            pg.wait_for_timeout(2500)
            for t in ("Choose essential", "Reject all", "Alleen noodzakelijk", "Weiger alles"):
                try:
                    pg.get_by_role("button", name=re.compile(t, re.I)).first.click(timeout=1200)
                    pg.wait_for_timeout(800)
                    break
                except Exception:
                    pass
            x, y, w, h = d["clip"]
            tmp = OUT / f"{d['naam']}.png"
            pg.screenshot(path=str(tmp), clip={"x": x, "y": y, "width": w, "height": h})
            im = Image.open(tmp).convert("RGB")
            im.save(OUT / f"{d['naam']}.webp", "WEBP", quality=84)
            tmp.unlink()
            d["_maat"] = im.size
        b.close()


def figuur(d: dict, taal: str) -> str:
    w, h = d.get("_maat") or Image_size(d)
    alt, cap = d[f"alt_{taal}"], d[f"cap_{taal}"]
    return (f'<figure class="bron-shot" style="margin:28px 0"><img src="/assets/blog/bron/{d["naam"]}.webp" alt="{html.escape(alt)}" '
            f'width="{w}" height="{h}" loading="lazy" decoding="async" style="width:100%;height:auto;border-radius:10px;border:1px solid #e2e8f0">'
            f'<figcaption style="font-size:13px;color:#64748b;margin-top:8px;text-align:center">{html.escape(cap)} '
            f'<a href="{d["url"]}" rel="nofollow noopener" target="_blank">{html.escape(d["bron"])}</a></figcaption></figure>')


def Image_size(d: dict) -> tuple[int, int]:
    from PIL import Image
    return Image.open(OUT / f"{d['naam']}.webp").size


def main() -> None:
    apply = "--apply" in sys.argv
    if apply and "--nur-beelden" in sys.argv:
        leg_vast()
        print("vastgelegd; commit en deploy eerst")
        return
    db = get_db()
    for en_slug, d in BRON_SCREENSHOTS.items():
        rijen = db.table("content_pages").select("id,slug,language,body_html").eq("slug", en_slug).execute().data
        rijen += db.table("content_pages").select("id,slug,language,body_html").like("translation_of", f"%:{en_slug}").execute().data
        for r in rijen:
            body = r["body_html"] or ""
            if "bron-shot" in body and d["naam"] in body:
                print("al aanwezig", r["slug"])
                continue
            fig = figuur(d, r["language"] if r["language"] in ("en", "nl") else "en")
            delen = body.split("<h2", 2)
            nieuw = (delen[0] + "<h2" + delen[1] + fig + "<h2" + delen[2]) if len(delen) == 3 else body + fig
            print("OK", r["slug"], "->", "ingevoegd" if apply else "droog")
            if apply:
                db.table("content_pages").update({"body_html": nieuw}).eq("id", r["id"]).execute()


if __name__ == "__main__":
    main()
