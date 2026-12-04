"""Legt per Shopify-URL de zoekmachinegegevens vast, zodat de eigen site precies hetzelfde toont (ranking blijft gelijk).

Per pad: title, description, og:image (Shopify-plaatjes niet, die verdwijnen), en voor NL-productpagina's de vertaalde
titel en omschrijving (Shopify's Translate & Adapt). Eenmalig bij de omzetting, zolang revaleur.com nog Shopify is:
    python3 -m revaleur.site.seo_uit_shopify [chromium-pad]
Schrijft revaleur/site/seo_shopify.json (in git). bouw.py gebruikt het waar een pad erin staat.
"""
import asyncio
import json
import sys
from pathlib import Path

UIT = Path(__file__).parent / "seo_shopify.json"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

JS = """async()=>{
 const idx=await (await fetch('/sitemap.xml')).text();
 const subs=[...idx.matchAll(/<loc>([^<]+)<\\/loc>/g)].map(m=>m[1].replace(/&amp;/g,'&')).filter(u=>!u.includes('agentic'));
 let paden=[];
 for(const s of subs){const t=await (await fetch(s)).text();paden.push(...[...t.matchAll(/<loc>([^<]+)<\\/loc>/g)].map(m=>m[1]).filter(u=>!u.includes('cdn.shopify')).map(u=>new URL(u).pathname))}
 const uit={};
 for(let i=0;i<paden.length;i+=10){await Promise.all(paden.slice(i,i+10).map(async p=>{
  const r=await fetch(p);if(!r.ok)return;const t=await r.text();const d=new DOMParser().parseFromString(t,'text/html');
  const m=n=>d.querySelector(`meta[name="${n}"],meta[property="${n}"]`)?.content||'';
  const o={title:d.title.trim(),description:m('description')};
  if(p.startsWith('/nl/products/')){o.h1=d.querySelector('h1')?.textContent.trim()||'';
   const b=d.querySelector('.accordion__content.rte');if(b)o.body=b.innerHTML.trim()}
  uit[p.replace(/\\/$/,'')||'/']=o}))}
 return uit}"""


async def _gaan(chromium):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(**({"executable_path": chromium} if chromium else {}))
        pg = await (await b.new_context(locale="en-US", user_agent=UA)).new_page()
        await pg.goto("https://revaleur.com/", wait_until="domcontentloaded")
        await pg.wait_for_timeout(4000)
        uit = await pg.evaluate(JS)
        await b.close()
        return uit


if __name__ == "__main__":
    uit = asyncio.run(_gaan(sys.argv[1] if len(sys.argv) > 1 else None))
    UIT.write_text(json.dumps(dict(sorted(uit.items())), ensure_ascii=False, indent=0))
    print(len(uit), "pagina's vastgelegd in", UIT)
