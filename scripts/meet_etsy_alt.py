"""Meet de Etsy alt-tekst per foto tegen de ECHTE API's (alleen lezen, plaatst niets).

Draaien met de productiesleutels:  npx -y @railway/cli run python3.13 scripts/meet_etsy_alt.py [user-id-begin]
1. Leest van de laatste 5 Etsy-advertenties van de klant welke alt-tekst elke foto NU heeft.
2. Laat voor de foto's van het nieuwste artikel het model per foto een alt-tekst schrijven
   (zelfde functie als bij het plaatsen) en toont de uitkomst of de reden van falen.
Standaard klant: Mieneke (09e089ec)."""
import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import httpx

from backend.database import get_db
from backend.platforms import etsy

logging.basicConfig(level=logging.WARNING)


async def main(begin: str):
    db = get_db()
    uid = next(r["user_id"] for r in db.table("platform_credentials").select("user_id").eq("platform", "etsy").execute().data
               if r["user_id"].startswith(begin))
    cred = db.table("platform_credentials").select("*").eq("user_id", uid).eq("platform", "etsy").execute().data[0]
    artikelen = {i["id"]: i for i in db.table("items").select("*").eq("user_id", uid).execute().data}
    ls = [l for l in db.table("listings").select("*").eq("platform", "etsy").order("created_at", desc=True).limit(400).execute().data
          if l["item_id"] in artikelen and l["platform_listing_id"]][:5]
    p = etsy.EtsyPlatform()
    tok = p._token(await p._vers(cred))
    async with httpx.AsyncClient(timeout=60) as c:
        for l in ls:
            r = await c.get(f"{etsy.ETSY_BASE}/application/listings/{l['platform_listing_id']}/images", headers=p._headers(tok))
            print(f"\nEtsy {l['platform_listing_id']} ({l['created_at'][:16]}) status {r.status_code}")
            for im in (r.json().get("results") or []):
                print(f"  foto {im.get('rank')}: {(im.get('alt_text') or '(LEEG)')[:120]}")
        item = artikelen[ls[0]["item_id"]]
        fotos = (item.get("photo_urls") or [])[:10]
        print(f"\nNieuwe proef met de {len(fotos)} foto's van '{item.get('title')}':")
        for n, url in enumerate(fotos, 1):
            b = (await c.get(url)).content
            print(f"  foto {n}: {len(b) // 1024} KB ->", etsy.alt_tekst_uit_foto(item, b, "nl", n, len(fotos)) or "(NIETS: zie waarschuwing hierboven)")


asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "09e089ec"))
