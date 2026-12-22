#!/usr/bin/env python3
"""Kan een klein kanaal op YouTube scoren met dit zoekwoord? Meet de eerste tien resultaten (python 3.13).

  kansen.py "vinted bundle" "vinted fees"      één zoekopdracht per woord; de sleutel mag er 100 per dag en de klachtenradar gebruikt dezelfde
  kansen.py --lijst bestand                    regels "zoekwoord: id id id" (uit de zoekpagina in Chrome); kost geen zoekopdrachten
Uitkomst per zoekwoord:
  vraag   middelste aantal weergaven per dag van de video's die er nu staan
  klein   hoeveel van de tien van een kanaal onder 10.000 abonnees zijn (bewijs dat het zonder groot kanaal kan)
  raak    hoeveel titels het zoekwoord echt noemen (weinig = de vraag is nog slecht beantwoord)
  oud     middelste leeftijd in maanden (oud = ruimte voor iets nieuws)
  kans    0 tot 100, om onderwerpen onderling te sorteren; geen voorspelling
"""
import json
import math
import re
import statistics
import sys
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

SLEUTEL = Path.home() / ".omnivaleur" / "youtube-sleutel.txt"
BEWAAR = Path(__file__).resolve().parents[3] / "data" / "youtube" / "kansen.json"
KLEIN = 10_000
VUL = {"how", "to", "on", "a", "the", "in", "for", "is", "it", "of", "and", "your", "do", "what"}


def _vraag(pad, **q):
    q["key"] = SLEUTEL.read_text().strip()
    try:
        with urllib.request.urlopen(f"https://www.googleapis.com/youtube/v3/{pad}?{urllib.parse.urlencode(q)}", timeout=20) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"YouTube gaf fout {e.code}") from None      # nooit de link tonen: daar staat de sleutel in


def raakt(titel: str, zoekwoord: str) -> bool:
    woorden = [w for w in re.findall(r"[a-z0-9]+", zoekwoord.lower()) if w not in VUL]
    t = titel.lower()
    return all(w.rstrip("s") in t for w in woorden)


def score(rijen: list[dict]) -> dict:
    """rijen: titel_raak, per_dag, abonnees, maanden. Vraag telt half, haalbaarheid half."""
    if not rijen:
        return {"kans": 0, "vraag": 0, "klein": 0, "raak": 0, "oud": 0}
    n = len(rijen)
    vraag = statistics.median(r["per_dag"] for r in rijen)
    klein = sum(r["abonnees"] < KLEIN for r in rijen)
    # een klein kanaal dat er staat én bekeken wordt, is het beste bewijs
    bewijs = sum(r["abonnees"] < KLEIN and r["per_dag"] >= 5 for r in rijen)
    raak = sum(r["titel_raak"] for r in rijen)
    oud = statistics.median(r["maanden"] for r in rijen)
    v = min(math.log10(1 + vraag) / 2.5, 1)                              # ongeveer 300 per dag is vol
    if raak < 2:
        v *= 0.6      # YouTube toont dan vooral andere onderwerpen: hun weergaven bewijzen deze vraag niet
    h = 0.6 * bewijs / n + 0.25 * (1 - raak / n) + 0.15 * min(oud / 24, 1)
    return {"kans": round(100 * (0.5 * v + 0.5 * h)), "vraag": round(vraag, 1), "klein": klein, "raak": raak, "oud": round(oud)}


def meet(zoekwoord: str, land: str = "GB", ids: list[str] | None = None) -> dict:
    nu = datetime.now(timezone.utc)
    ids = ids or [i["id"]["videoId"] for i in _vraag("search", part="id", type="video", maxResults=10, q=zoekwoord, regionCode=land,
                                               relevanceLanguage="en", videoDuration="medium")["items"]]
    if not ids:
        return {"zoekwoord": zoekwoord, **score([]), "top": []}
    vids = _vraag("videos", part="snippet,statistics", id=",".join(ids))["items"]      # 4 tot 20 minuten, dus geen Shorts
    if not vids:
        return {"zoekwoord": zoekwoord, **score([]), "top": []}
    kan = {c["id"]: int(c["statistics"].get("subscriberCount", 10**9)) for c in
           _vraag("channels", part="statistics", id=",".join({v["snippet"]["channelId"] for v in vids}), maxResults=50)["items"]}
    rijen = []
    for v in vids:
        dagen = max((nu - datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))).days, 1)
        w = int(v["statistics"].get("viewCount", 0))
        rijen.append({"titel": v["snippet"]["title"], "id": v["id"], "weergaven": w, "per_dag": w / dagen, "maanden": dagen / 30,
                      "abonnees": kan.get(v["snippet"]["channelId"], 10**9), "titel_raak": raakt(v["snippet"]["title"], zoekwoord)})
    return {"zoekwoord": zoekwoord, **score(rijen), "top": rijen}


def bewaard(zoekwoord: str) -> dict:
    """Een meting blijft 14 dagen staan; het dagtegoed is klein en YouTube wil geen oudere kopieën dan 30 dagen."""
    d = json.loads(BEWAAR.read_text()) if BEWAAR.exists() else {}
    r = d.get(zoekwoord)
    return r if r and (datetime.now(timezone.utc).date() - date.fromisoformat(r["op"])).days < 14 else {}


def main() -> None:
    woorden = sys.argv[1:] or sys.exit(__doc__)
    lijst = {}
    if woorden[0] == "--lijst":
        lijst = {k.strip(): v.split() for k, v in (r.split(":", 1) for r in Path(woorden[1]).read_text().splitlines() if ":" in r)}
        woorden = list(lijst)

    def veilig(w):
        try:
            return (not lijst and bewaard(w)) or {**meet(w, ids=lijst.get(w)), "op": datetime.now(timezone.utc).date().isoformat()}
        except RuntimeError as e:
            return {"zoekwoord": w, "fout": str(e)}
    with ThreadPoolExecutor(4) as ex:
        uit = list(ex.map(veilig, woorden))
    BEWAAR.parent.mkdir(parents=True, exist_ok=True)
    oud = json.loads(BEWAAR.read_text()) if BEWAAR.exists() else {}
    grens = (datetime.now(timezone.utc).date() - timedelta(days=30)).isoformat()
    BEWAAR.write_text(json.dumps({k: v for k, v in (oud | {r["zoekwoord"]: r for r in uit if "fout" not in r}).items() if v["op"] > grens},
                                 ensure_ascii=False, indent=1))
    print("kans  vraag/dag  klein  raak  oud  zoekwoord")
    for r in sorted(uit, key=lambda r: -r.get("kans", -1)):
        if "fout" in r:
            print(f"   ?  {r['fout']}  {r['zoekwoord']}")
            continue
        print(f"{r['kans']:>4}  {r['vraag']:>9}  {r['klein']:>5}  {r['raak']:>4}  {r['oud']:>3}  {r['zoekwoord']}")
        best = max((t for t in r["top"] if t["abonnees"] < KLEIN), key=lambda t: t["per_dag"], default=None)
        if best:
            print(f"        klein kanaal: {best['weergaven']} weergaven bij {best['abonnees']} abonnees, {best['maanden']:.0f} mnd: {best['titel'][:80]}")


if __name__ == "__main__":
    main()
