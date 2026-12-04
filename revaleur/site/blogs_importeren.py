"""Blogartikelen (EN en NL) van de Shopify-winkel naar de Revaleur-database, met de afbeeldingen naar eigen opslag.

Eenmalig bij de omzetting (04-12-2026): Shopify had 110 artikelen, de database 30. Daarna schrijft de blogmachine
(repo danieldk04/revaleur-blog) rechtstreeks in de database.

Stap 1, zolang revaleur.com nog Shopify is (Shopify weigert kale scripts, dus via een browser):
    python3 -m revaleur.site.blogs_importeren ophalen <uitvoer.json>
Stap 2:
    python3 -m revaleur.site.blogs_importeren laden <uitvoer.json>
Vraagt REVALEUR_SUPABASE_URL en REVALEUR_SUPABASE_SERVICE_KEY. Afbeeldingen gaan naar de openbare bucket `blog` van het
Revaleur-Supabaseproject. Zonder de NL-kolommen (sql/migratie_2026-12-04.sql) laadt hij alleen het Engels.
"""
import hashlib
import json
import mimetypes
import os
import re
import sys

import httpx

BUCKET = "blog"
SHOPIFY_CDN = "https://cdn.shopify.com/s/files/1/0936/4157/2682/"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

_JS = """async(prefix)=>{
 const idx=await (await fetch(prefix+'/sitemap_articles_1.xml')).text();
 const urls=[...idx.matchAll(/<loc>([^<]+)<\\/loc>/g)].map(m=>m[1]).filter(u=>u.includes('/blogs/news/'));
 const out=[];
 for (let i=0;i<urls.length;i+=8){ await Promise.all(urls.slice(i,i+8).map(async u=>{
   const path=new URL(u).pathname; const t=await (await fetch(path)).text();
   const d=new DOMParser().parseFromString(t,'text/html'); const c=d.querySelector('.article-template__content');
   out.push({handle:path.split('/').pop(), titel:d.querySelector('h1')?.textContent.trim(),
     datum:(d.querySelector('time')?.getAttribute('datetime')||'').slice(0,10),
     beschrijving:d.querySelector('meta[name=description]')?.content||'',
     beeld:d.querySelector('meta[property="og:image"]')?.content||'', html:c?c.innerHTML.trim():null});
 }));}
 return out;}"""


def ophalen(pad: str, chromium: str | None = None) -> None:
    import asyncio

    from playwright.async_api import async_playwright

    async def _gaan():
        async with async_playwright() as p:
            b = await p.chromium.launch(**({"executable_path": chromium} if chromium else {}))
            res = {}
            for taal, pre, loc in (("en", "", "en-US"), ("nl", "/nl", "nl-NL")):
                ctx = await b.new_context(locale=loc, user_agent=UA)
                pg = await ctx.new_page()
                await pg.goto(f"https://revaleur.com{pre}/blogs/news", wait_until="domcontentloaded")
                await pg.wait_for_timeout(4000)
                res[taal] = await pg.evaluate(_JS, pre)
            await b.close()
            return res
    res = asyncio.run(_gaan())
    json.dump(res, open(pad, "w"), ensure_ascii=False)
    print({t: len(v) for t, v in res.items()}, "artikelen opgehaald")


def _kop() -> dict:
    k = os.environ["REVALEUR_SUPABASE_SERVICE_KEY"]
    return {"apikey": k, "Authorization": f"Bearer {k}"}


def _basis() -> str:
    return os.environ["REVALEUR_SUPABASE_URL"].rstrip("/")


def _zorg_voor_bucket(c: httpx.Client) -> None:
    r = c.get(f"{_basis()}/storage/v1/bucket/{BUCKET}", headers=_kop())
    if r.status_code == 200:
        return
    r = c.post(f"{_basis()}/storage/v1/bucket", headers=_kop(), json={"id": BUCKET, "name": BUCKET, "public": True})
    if r.status_code >= 300 and "already exists" not in r.text:
        raise RuntimeError(f"bucket {BUCKET} niet aangemaakt: {r.status_code} {r.text[:200]}")


def _bron(url: str) -> str:
    """revaleur.com/cdn/shop/... werkt na de omzetting niet meer; cdn.shopify.com wel zolang de winkel bestaat."""
    url = ("https:" + url) if url.startswith("//") else url
    m = re.match(r"https?://(?:www\.)?revaleur\.com/cdn/shop/(.+)", url)
    return SHOPIFY_CDN + m.group(1) if m else url


def _kopieer(c: httpx.Client, url: str, cache: dict) -> str:
    if url in cache:
        return cache[url]
    bron = _bron(url)
    r = c.get(bron, headers={"User-Agent": UA}, follow_redirects=True, timeout=60)
    r.raise_for_status()
    soort = (r.headers.get("content-type") or "image/jpeg").split(";")[0]
    ext = mimetypes.guess_extension(soort) or ".jpg"
    naam = hashlib.sha1(re.sub(r"[?&](v|width)=\d+", "", bron).encode()).hexdigest()[:16] + ext
    up = c.post(f"{_basis()}/storage/v1/object/{BUCKET}/{naam}", headers={**_kop(), "Content-Type": soort, "x-upsert": "true"},
                content=r.content, timeout=60)
    if up.status_code >= 300:
        raise RuntimeError(f"upload {naam}: {up.status_code} {up.text[:200]}")
    cache[url] = f"{_basis()}/storage/v1/object/public/{BUCKET}/{naam}"
    return cache[url]


_SHOPIFY_BEELD = re.compile(r"""(?:https?:)?//(?:cdn\.shopify\.com|(?:www\.)?revaleur\.com/cdn/shop)/[^"'\s)<>]+""")


def _herschrijf(c: httpx.Client, html: str, cache: dict) -> str:
    return _SHOPIFY_BEELD.sub(lambda m: _kopieer(c, m.group(0).replace("&amp;", "&"), cache), html or "")


def laden(pad: str) -> None:
    res = json.load(open(pad))
    nl = {a["handle"]: a for a in res.get("nl", [])}
    cache: dict = {}
    with httpx.Client(timeout=60) as c:
        _zorg_voor_bucket(c)
        rijen = []
        for a in res["en"]:
            n = nl.get(a["handle"], {})
            rijen.append({"handle": a["handle"], "titel": a["titel"], "datum": a["datum"] or None,
                          "html": _herschrijf(c, a["html"], cache), "beschrijving": a.get("beschrijving") or None,
                          "beeld": _kopieer(c, a["beeld"], cache) if a.get("beeld") else None,
                          "titel_nl": n.get("titel") if n.get("titel") != a["titel"] or n.get("html") != a["html"] else None,
                          "html_nl": _herschrijf(c, n["html"], cache) if n.get("html") and n.get("html") != a["html"] else None,
                          "beschrijving_nl": n.get("beschrijving") or None})
        url = f"{_basis()}/rest/v1/artikelen?on_conflict=handle"
        kop = {**_kop(), "Prefer": "resolution=merge-duplicates"}
        r = c.post(url, headers=kop, json=rijen)
        if r.status_code >= 300 and "column" in r.text:
            print("NL-kolommen ontbreken nog (draai sql/migratie_2026-12-04.sql); alleen Engels geladen")
            r = c.post(url, headers=kop, json=[{k: x[k] for k in ("handle", "titel", "datum", "html")} for x in rijen])
        if r.status_code >= 300:
            raise RuntimeError(f"artikelen niet geladen: {r.status_code} {r.text[:300]}")
    print(len(rijen), "artikelen geladen,", len(cache), "afbeeldingen gekopieerd")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "ophalen":
        ophalen(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    elif len(sys.argv) >= 3 and sys.argv[1] == "laden":
        laden(sys.argv[2])
    else:
        print(__doc__)
