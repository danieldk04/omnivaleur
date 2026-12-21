#!/usr/bin/env python3
"""Wekelijkse zoektocht naar openbare posts van mensen die een crosslist-tool zoeken of klagen over een concurrent.

Bronnen (alleen openbaar, niets omzeild):
  1. Serper (Google-index, ± €0,02 per run), zoekopdrachten in LEADVRAGEN, laatste week.
  2. Google Alerts via RSS: één feed-URL per regel in ~/.omnivaleur/google-alerts-feeds.txt (optioneel).

Uitvoer: data/social/lead-signalen.md (nieuwe treffers, nooit twee keer dezelfde) en data/social/lead-signalen-state.json.
Dit script reageert nergens en haalt geen contactgegevens op: een lead is een openbare post waar de socialronde onder
kan reageren (blok ALTERNATIEF-VRAGEN in social-reageren.md). Geen DM of mail (Telecommunicatiewet 11.7).

Gebruik: python3 scripts/lead_signalen.py [--droog]
"""
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import httpx

ROOT = Path(__file__).resolve().parent.parent
UIT = ROOT / "data" / "social" / "lead-signalen.md"
STATE = ROOT / "data" / "social" / "lead-signalen-state.json"
SERPER_SLEUTEL = Path.home() / ".omnivaleur" / "serper-sleutel.txt"
ALERTS = Path.home() / ".omnivaleur" / "google-alerts-feeds.txt"

# (zoekopdracht, land)
LEADVRAGEN = [
    ("crosslee alternatief", "nl"), ("fluf alternatief vinted", "nl"), ("vendoo alternatief europa vinted", "nl"),
    ("crosslee klacht OR probleem OR werkt niet", "nl"), ("fluf klacht OR probleem OR duur", "nl"),
    ("welke tool vinted marktplaats tegelijk plaatsen", "nl"), ("tool vinted en marktplaats tegelijk adverteren", "be"),
    ("automatisch delisten vinted marktplaats", "nl"), ("site:reddit.com crosslist vinted tool", "nl"),
    ("site:facebook.com/groups vinted marktplaats tool crosslisten", "nl"),
    ("site:tweakers.net vinted marktplaats tool", "nl"), ("alternative to crosslee", "gb"),
    ("crosslisting tool vinted ebay europe recommend", "gb"), ("redrip alternatief OR review", "nl"),
]
# Eigen sites en verkoopsites van concurrenten tellen niet als lead
NEGEER = {"omnivaleur.com", "www.omnivaleur.com", "fluf.io", "crosslee.app", "relistly.io", "www.redrip.app",
          "redrip.app", "www.vendoo.co", "vendoo.co", "crosslist.com", "www.crosslist.com", "www.google.com", "google.com",
          "play.google.com", "apps.apple.com", "apps.garmin.com", "selleragent.co", "fillsell.app"}
# Een treffer moet over verkopen/crosslisten gaan EN om een tool of een klacht draaien
ONDERWERP = re.compile(r"vinted|marktplaats|2dehands|2ememain|crosslist|cross.list|crosslee|\bfluf\b|vendoo|redrip|relistly|delist", re.I)
VRAAG = re.compile(r"tool|alternatie|app\b|software|klacht|probleem|werkt niet|duur|recommend|advies|ervaring|welke|which|best|review|\?", re.I)


def relevant(t):
    tekst = f"{t['titel']} {t['tekst']}"
    return bool(ONDERWERP.search(tekst) and VRAAG.search(tekst))


def serper():
    if not SERPER_SLEUTEL.exists():
        print("Geen serper-sleutel, Serper overgeslagen", file=sys.stderr)
        return []
    sleutel = SERPER_SLEUTEL.read_text().strip()
    uit = []
    for q, gl in LEADVRAGEN:
        try:
            r = httpx.post("https://google.serper.dev/search", headers={"X-API-KEY": sleutel}, timeout=30,
                           json={"q": q, "gl": gl, "hl": "nl" if gl in ("nl", "be") else "en", "num": 10, "tbs": "qdr:w"})
            if r.status_code == 400 and "credits" in r.text:
                print("SERPER-TEGOED OP: waarde bijvullen op serper.dev (Daniel), zoeken gestopt", file=sys.stderr)
                return None
            r.raise_for_status()
        except Exception as e:
            print(f"Serper faalde voor '{q}': {e}", file=sys.stderr)
            continue
        for o in r.json().get("organic", []):
            uit.append({"bron": f"serper:{q}", "titel": o.get("title", ""), "url": o.get("link", ""),
                        "tekst": o.get("snippet", ""), "datum": o.get("date", "")})
    return uit


def alerts():
    if not ALERTS.exists():
        return []
    uit = []
    for feed in [r.strip() for r in ALERTS.read_text().splitlines() if r.strip() and not r.startswith("#")]:
        try:
            x = httpx.get(feed, timeout=30, follow_redirects=True)
            x.raise_for_status()
            root = ET.fromstring(x.text)
        except Exception as e:
            print(f"Alert-feed faalde ({feed[:40]}…): {e}", file=sys.stderr)
            continue
        ns = {"a": "http://www.w3.org/2005/Atom"}
        for e in root.findall("a:entry", ns):
            link = e.find("a:link", ns)
            href = link.get("href", "") if link is not None else ""
            m = re.search(r"[?&]url=([^&]+)", href)  # Google verpakt de echte URL
            if m:
                from urllib.parse import unquote
                href = unquote(m.group(1))
            titel = re.sub(r"<[^>]+>", "", (e.findtext("a:title", "", ns) or ""))
            tekst = re.sub(r"<[^>]+>", "", (e.findtext("a:content", "", ns) or ""))
            uit.append({"bron": "google-alert", "titel": titel, "url": href, "tekst": tekst[:300],
                        "datum": e.findtext("a:updated", "", ns)})
    return uit


def main():
    droog = "--droog" in sys.argv
    gezien = set(json.loads(STATE.read_text())) if STATE.exists() else set()
    nieuw = []
    s = serper()
    for t in (s or []) + alerts():
        url = t["url"].split("#")[0]
        if not url or url in gezien or urlparse(url).netloc in NEGEER or not relevant(t):
            continue
        gezien.add(url)
        nieuw.append(t)
    regels = [f"# Lead-signalen {datetime.now(timezone.utc):%d-%m-%Y}",
              "Nieuwe openbare treffers. Beoordeel zelf: vraagt iemand om een tool of klaagt hij over een concurrent",
              "(NL/BE eerst)? Dan lead-regel in facebook-reageren.md/ALTERNATIEF-VRAGEN. Anders negeren.", ""]
    for t in nieuw:
        regels.append(f"- {t['titel']} ({t['datum'] or 'datum onbekend'}) {t['url']}\n  {t['tekst'][:200]}")
    if not nieuw:
        regels.append("Niets nieuws deze week.")
    if s is None:
        regels.insert(3, "WAARSCHUWING: Serper-tegoed is op, alleen Google Alerts is meegenomen. Meld dit aan Daniel.")
    tekst = "\n".join(regels) + "\n"
    if droog:
        print(tekst)
        return
    UIT.write_text(tekst)
    STATE.write_text(json.dumps(sorted(gezien)))
    print(f"{len(nieuw)} nieuwe treffers in {UIT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
