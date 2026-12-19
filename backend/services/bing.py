"""
Bing Webmaster API (19-12-2026): echte zoekvolumes en onze eigen cijfers uit Bing,
naast Search Console (Google) en Analytics. Sleutel: omgevingsvariabele
BING_API_KEY, anders ~/.omnivaleur/bing-sleutel.txt. Zonder sleutel of bij een
fout: None of een lege lijst, nooit een 0 die "niemand zoekt dit" lijkt te zeggen.

Bewust urllib en alleen de soort fout melden: de sleutel staat in de URL, en die
mag niet in een (openbaar) logboek belanden.
"""
import json
import os
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

BASIS = "https://ssl.bing.com/webmaster/api.svc/json/"
SITE = "https://omnivaleur.com/"
TALEN = {"nl": "nl-NL", "be": "nl-BE", "gb": "en-GB", "us": "en-US"}
DAGEN = 91


def sleutel() -> str:
    if os.environ.get("BING_API_KEY"):
        return os.environ["BING_API_KEY"].strip()
    pad = Path.home() / ".omnivaleur" / "bing-sleutel.txt"
    return pad.read_text().strip() if pad.exists() else ""


def _haal(methode: str, **params):
    if not sleutel():
        return None
    url = BASIS + methode + "?" + urllib.parse.urlencode({"apikey": sleutel(), **params})
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.load(r).get("d")
    except Exception as e:
        print(f"  Bing {methode} mislukt: {type(e).__name__}")
        return None


def _datum(rij: dict) -> float:
    m = re.search(r"\d+", rij.get("Date") or "")
    return int(m.group()) / 1000 if m else 0.0


def zoekvolume(woord: str, land: str = "nl") -> int | None:
    """Exacte Bing-vertoningen per maand, gemiddeld over de laatste drie maanden."""
    rijen = _haal("GetKeywordStats", q=woord, country=land, language=TALEN.get(land, "en-US"))
    if rijen is None:
        return None
    grens = time.time() - DAGEN * 86400
    return round(sum(r.get("Impressions") or 0 for r in rijen if _datum(r) >= grens) / 3)


def eigen_zoekvragen() -> list[dict]:
    """Waar Bing ons toont, opgeteld per zoekvraag over de laatste drie maanden."""
    grens = time.time() - DAGEN * 86400
    uit: dict[str, dict] = {}
    for r in _haal("GetQueryStats", siteUrl=SITE) or []:
        if _datum(r) < grens:
            continue
        q = uit.setdefault(r["Query"], {"query": r["Query"], "impressions": 0, "clicks": 0, "_pos": 0})
        q["impressions"] += r.get("Impressions") or 0
        q["clicks"] += r.get("Clicks") or 0
        q["_pos"] += (r.get("AvgImpressionPosition") or 0) * (r.get("Impressions") or 0)
    for q in uit.values():
        q["position"] = round(q.pop("_pos") / q["impressions"], 1) if q["impressions"] else 0
    return sorted(uit.values(), key=lambda q: -q["impressions"])
