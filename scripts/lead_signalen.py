#!/usr/bin/env python3
"""Wekelijkse zoektocht naar openbare posts van mensen die een crosslist-tool zoeken of klagen over een concurrent.

Bronnen (alleen openbaar, niets omzeild):
  1. Serper (Google-index, ± €0,02 per run), zoekopdrachten in LEADVRAGEN, laatste week.
  2. Google Alerts via RSS: één feed-URL per regel in ~/.omnivaleur/google-alerts-feeds.txt (optioneel).

Elke treffer is LEAD (Europese tool of Europese markt: benaderen via openbaar antwoord) of INFO (Amerikaanse tool: alleen
voor productverbetering, gearchiveerd in data/concurrenten/inzichten.md). Lijst tools: scripts/lead_concurrenten.json.
Feeds-bestand: per regel "lead|URL" of "info|URL" (zonder voorvoegsel telt als lead).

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
INZICHTEN = ROOT / "data" / "concurrenten" / "inzichten.md"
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


LIJST = json.loads((ROOT / "scripts" / "lead_concurrenten.json").read_text())
MARKT = re.compile(LIJST["europese_markt"], re.I)


def _noemt(groep, tekst):
    return [n for n, pats in LIJST[groep].items() if any(re.search(p, tekst, re.I) for p in pats)]


def soort(t):
    """'lead' = Europese gebruiker bij een Europese tool of markt (benaderen via openbaar antwoord),
    'info' = Amerikaanse tool zonder Europese markt (alleen leren)."""
    tekst = f"{t['titel']} {t['tekst']} {t['url']}"
    eu, us = _noemt("eu", tekst), _noemt("us", tekst)
    t["tools"] = eu + us
    if eu or (MARKT.search(tekst) and not us) or (us and MARKT.search(tekst)):
        return "lead"
    return "lead" if t.get("feedtag") == "lead" and not us else "info"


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
    for regel in [r.strip() for r in ALERTS.read_text().splitlines() if r.strip() and not r.startswith("#")]:
        tag, _, feed = regel.partition("|") if "|" in regel and not regel.startswith("http") else ("lead", "", regel)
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
                        "datum": e.findtext("a:updated", "", ns), "feedtag": tag})
    return uit


def melden(n_leads, n_info):
    """Eén bericht aan Daniel via de bestaande wachtrij (Telegram, gebundeld, 'vandaag'). Zonder AI."""
    import subprocess
    week = datetime.now(timezone.utc).strftime("%G-W%V")
    tekst = f"Leadsignalen: {n_leads} mogelijke leads (Europese tools) en {n_info} informatiepunten (Amerikaanse tools)."
    vraag = ("De socialronde zet concepten klaar in data/social/laatste-rapport.txt; plaats ze zelf onder de openbare post."
             if n_leads else "Alleen informatie, geen actie nodig; die gaat naar de Te-bouwen-lijst.")
    try:
        subprocess.run([sys.executable, str(ROOT / "scripts" / "escaleren.py"), "melden", "--bron", "lead-signalen",
                        "--sleutel", f"lead-signalen-{week}", "--urgentie", "vandaag", "--tekst", tekst, "--vraag", vraag],
                       timeout=60, check=False)
    except Exception as e:
        print(f"Melden aan Daniel mislukt: {e}", file=sys.stderr)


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
    leads = [t for t in nieuw if soort(t) == "lead"]
    info = [t for t in nieuw if t not in leads]
    regel = lambda t: f"- [{', '.join(t.get('tools') or ['geen tool genoemd'])}] {t['titel']} ({t['datum'] or 'datum onbekend'}) {t['url']}\n  {t['tekst'][:200]}"
    regels = [f"# Lead-signalen {datetime.now(timezone.utc):%d-%m-%Y}", "",
              "## LEADS: Europese gebruikers bij Europese tools (reageren onder de openbare post, nooit DM of mail)",
              "Beoordeel zelf: vraagt iemand om een tool of klaagt hij? Dan lead-regel in facebook-reageren.md/ALTERNATIEF-VRAGEN.", ""]
    regels += [regel(t) for t in leads] or ["Niets nieuws deze week."]
    regels += ["", "## INFORMATIE: Amerikaanse tools, niet benaderen (ontbrekende functies, klachten: voor productverbetering)", ""]
    regels += [regel(t) for t in info] or ["Niets nieuws deze week."]
    if s is None:
        regels.insert(3, "WAARSCHUWING: Serper-tegoed is op, alleen Google Alerts is meegenomen. Meld dit aan Daniel.")
    tekst = "\n".join(regels) + "\n"
    if droog:
        print(tekst)
        return
    UIT.write_text(tekst)
    if info:
        INZICHTEN.parent.mkdir(parents=True, exist_ok=True)
        with INZICHTEN.open("a") as f:
            f.write(f"\n## {datetime.now(timezone.utc):%d-%m-%Y}\n" + "\n".join(regel(t) for t in info) + "\n")
    STATE.write_text(json.dumps(sorted(gezien)))
    if leads or info:
        melden(len(leads), len(info))
    print(f"{len(nieuw)} nieuwe treffers in {UIT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
