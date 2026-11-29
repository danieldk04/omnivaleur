"""Serper-ronde als script (29-11-2026): webshops met tweedehands/vintage-aanbod erbij.

Rondes 2 en 3 (20-10 en 19-11) waren handwerk. Dit is hetzelfde, vastgelegd:
zoektermen -> domeinen -> site lezen -> e-mail op het eigen domein -> filter op
shopsysteem en tweedehands-signaal -> schrappen van meubels, camera's, fietsen,
kringloop, goededoelen -> bij `extra_leads` in Supabase (met reservekopie).

    python3 scripts/leadgen_serper.py --ronde 4 --max 60          # droog: toont alleen
    python3 scripts/leadgen_serper.py --ronde 4 --max 60 --schrijf

Gebruikt NOOIT `leadgen_mail.py overzetten`. Schrijft alleen `extra_leads`.
Kost 1 Serper-zoekopdracht per term (saldo ~1.700 na ronde 2).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO))

import httpx  # noqa: E402

TERMEN = [
    "vintage sieraden webshop kopen", "tweedehands sieraden online winkel",
    "retro kleding webshop vintage", "vintage kleding online shop nederland",
    "tweedehands designer tassen webshop", "vintage horloges webshop",
    "antiek en brocante webshop", "brocante woonaccessoires webshop",
    "vintage speelgoed webshop", "retro vinyl en verzamelobjecten webshop",
    "second hand fashion webshop belgie", "vintage kleding online winkel belgie",
    "tweedehands boeken webshop", "vintage porselein servies webshop",
    "tweedehands kinderkleding webshop", "pre-loved fashion webshop nederland",
    "vintage schoenen tweedehands webshop", "retro gamekonsoles tweedehands webshop",
    "antieke sieraden webshop", "vintage lampen en decoratie webshop",
    "tweedehands luxe tassen online", "vintage sportkleding webshop",
    "verzamelkaarten en retro games webshop", "vintage munten en postzegels webshop",
    "tweedehands modelauto's webshop", "vintage jurken webshop",
]
BLOK_DOMEINEN = re.compile(
    r"marktplaats|2dehands|vinted|ebay|bol\.com|amazon|etsy|facebook|instagram|"
    r"pinterest|youtube|wikipedia|tiktok|linkedin|reddit|catawiki|vindz|kringloop|"
    r"leger|goededoel|werkspot|funda|google|apple\.com|zalando|wehkamp|otto\.|"
    r"hm\.com|zara|blog|nieuws|krant|\.gov|\.edu|trustpilot|kieskeurig|tweakers|"
    r"speurders|c-and-a|deslegte|museum|giftshop|ikea|gamma|praxis|coolblue|mediamarkt|beslist|marktplaats",
    re.I)
SCHRAP_WOORDEN = re.compile(
    r"meubel|bank\b|banken|fiets|camera|goudkop|goud verkopen|kringloop|goededoel|"
    r"leger des heils|auto's|occasion|tweedehands auto|brommer|motor\b|vacature|"
    r"veiling|woningontruiming|ontruiming|sloop|bouwmateriaal", re.I)
SIGNAAL = re.compile(r"tweedehands|second.?hand|vintage|pre.?loved|brocante|retro|antiek|"
                     r"antique|refurbished|gebruikt", re.I)
SHOPSYSTEMEN = [("Shopify", r"cdn\.shopify|myshopify|Shopify\.theme"),
                ("WooCommerce", r"woocommerce|wp-content/plugins/woocommerce"),
                ("Lightspeed", r"lightspeed|webshopapp\.com|seoshop"),
                ("Magento", r"Magento_|mage/cookies|Mage\.Cookies"),
                ("JouwWeb", r"jouwweb"), ("Wix", r"wixstatic|wix\.com"),
                ("CCVshop", r"ccvshop"), ("Mijnwebwinkel", r"mijnwebwinkel")]
JUNK_MAIL = re.compile(r"\.(png|jpe?g|webp|gif|svg|css|js)$|^[a-f0-9]{16,}@|sentry|example\.|"
                       r"wixpress|sentry\.io|domain\.com|jouwdomein|uwnaam|naam@|name@", re.I)
PADEN = ("", "/contact", "/pages/contact", "/contact-us", "/over-ons", "/pages/over-ons",
         "/algemene-voorwaarden", "/pages/contact-us", "/klantenservice")
KOP = {"User-Agent": "Mozilla/5.0 (compatible; omnivaleur-leadgen/1.0)"}


def _env():
    import leadgen_aanvullen as a
    a._env()
    import leadgen_mail as lm
    return lm


def serper(term: str, sleutel: str) -> list[dict]:
    r = httpx.post("https://google.serper.dev/search",
                   json={"q": term, "gl": "nl", "hl": "nl", "num": 20},
                   headers={"X-API-KEY": sleutel}, timeout=30.0)
    r.raise_for_status()
    return r.json().get("organic", [])


def lees_site(domein: str) -> dict | None:
    basis = f"https://{domein}"
    try:
        with httpx.Client(follow_redirects=True, headers=KOP, timeout=12.0) as c:
            r = c.get(basis)
            if r.status_code != 200:
                return None
            home = r.text
            host = urlparse(str(r.url)).netloc.replace("www.", "")
            systeem = next((n for n, p in SHOPSYSTEMEN if re.search(p, home, re.I)), "")
            titel = re.search(r"<title[^>]*>(.*?)</title>", home, re.I | re.S)
            tekst = (titel.group(1) if titel else "") + " " + re.sub(r"<[^>]+>", " ", home)[:6000]
            mail = ""
            for pad in PADEN:
                try:
                    p = r if pad == "" else c.get(basis + pad)
                    if p.status_code != 200:
                        continue
                except Exception:  # noqa: BLE001
                    continue
                gevonden = [e.lower() for e in re.findall(r"[\w.+-]+@[\w.-]+\.\w{2,}", p.text)
                            if not JUNK_MAIL.search(e)]
                eigen = [e for e in gevonden if host in e.split("@")[-1]]
                if eigen:
                    mail = eigen[0]
                    break
            return {"domein": host, "systeem": systeem, "tekst": tekst, "email": mail,
                    "titel": (titel.group(1).strip()[:80] if titel else host)}
    except Exception:  # noqa: BLE001
        return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ronde", default="4")
    ap.add_argument("--max", type=int, default=60)
    ap.add_argument("--schrijf", action="store_true")
    a = ap.parse_args()

    lm = _env()
    from creator_zoek import sleutel
    sl = sleutel()

    mp = lm._db_lees("mp_leads", []) or []
    dh = lm._db_lees("2dh_leads", []) or []
    ex = lm._db_lees("extra_leads", []) or []
    st = lm._db_lees("mail_state", {}) or {}
    bekend_mail = {(l.get("email") or "").lower() for l in mp + dh + ex} | {k.lower() for k in st}
    bekend_dom = set()
    for l in mp + dh + ex:
        for v in (l.get("website"), l.get("site")):
            if v:
                bekend_dom.add(urlparse(v if "//" in v else "//" + v).netloc.replace("www.", ""))
        e = (l.get("email") or "")
        if "@" in e:
            bekend_dom.add(e.split("@")[-1])

    dom: dict[str, str] = {}
    for t in TERMEN:
        try:
            for o in serper(t, sl):
                h = urlparse(o.get("link", "")).netloc.replace("www.", "")
                if h and not BLOK_DOMEINEN.search(h) and h not in bekend_dom:
                    dom.setdefault(h, (o.get("title") or "") + " " + (o.get("snippet") or ""))
        except Exception as e:  # noqa: BLE001
            print("serper fout:", t, e)
    print(f"{len(TERMEN)} zoekopdrachten, {len(dom)} nieuwe domeinen")

    with ThreadPoolExecutor(8) as pool:
        sites = [s for s in pool.map(lees_site, list(dom)) if s]
    print(f"{len(sites)} sites gelezen, {sum(1 for s in sites if s['email'])} met e-mail op eigen domein")

    keuze = []
    for s in sites:
        if not s["email"] or s["email"] in bekend_mail or not s["systeem"]:
            continue
        ctx = dom[s["domein"]] + " " + s["tekst"]
        kop = dom[s["domein"]] + " " + s["titel"]
        if SCHRAP_WOORDEN.search(ctx[:1500]) or not SIGNAAL.search(kop):
            continue
        bekend_mail.add(s["email"])
        keuze.append(s)
    keuze = keuze[:a.max]
    print(f"{len(keuze)} geschikt:", dict(Counter(s['systeem'] for s in keuze)))
    for s in keuze:
        print(" ", s["domein"], s["systeem"])

    if not (a.schrijf and keuze):
        return
    nieuw = [{"ads": 0, "bron": f"Google (Serper) ronde {a.ronde}", "name": s["domein"],
              "site": f"https://{s['domein']}", "email": s["email"],
              "ig_url": f"https://{s['domein']}", "plaats": "",
              "website": f"https://{s['domein']}", "platform": "webshop",
              "je_jullie": "Jullie", "toegevoegd": date.today().isoformat(),
              "handelsnaam": s["domein"], "shopsysteem": s["systeem"]} for s in keuze]
    kopie = Path.home() / ".omnivaleur" / "backups" / f"extra_leads-voor-ronde-{a.ronde}.json"
    kopie.write_text(json.dumps(ex, ensure_ascii=False))
    lm._db_schrijf("extra_leads", ex + nieuw)
    wacht = len(lm._wachtrij(lm._db_lees("mail_state", {}) or {}, 10 ** 6))
    print(f"geschreven: {len(nieuw)} erbij (extra_leads {len(ex)} -> {len(ex) + len(nieuw)}), wachtrij nu {wacht}. Kopie: {kopie}")


if __name__ == "__main__":
    main()
