#!/usr/bin/env python3
"""Klachtenradar: zoekt dagelijks openbare klachten en vragen over concurrenten, en beheert de wachtrij met leads.

  python3.13 scripts/klachtenradar.py zoek [--droog]     nieuwe kandidaten naar data/social/klachten/kandidaten.json
  python3.13 scripts/klachtenradar.py voeg --url U --bron youtube --land FR --tool Fluf --vraag "..." [--concept "..."]
  python3.13 scripts/klachtenradar.py lijst [--alles]    open leads met concept
  python3.13 scripts/klachtenradar.py volgende           de eerstvolgende lead om te plaatsen, binnen de dagplafonds
  python3.13 scripts/klachtenradar.py zet <nr> geplaatst|overgeslagen|antwoord|aangemeld
  python3.13 scripts/klachtenradar.py stand              aantallen per week, bron en status

Bronnen, alleen officieel en openbaar: YouTube Data API, de zoekfunctie van Bluesky, de reviewfeed van de App Store.
Het script plaatst zelf niets; de sociale ronde plaatst wat hier klaarstaat. Opdracht: docs/routines/klachtenronde.md.
Reacties worden hooguit 30 dagen bewaard (voorwaarden YouTube API); daarna blijven alleen nummer, bron en status over.
"""
import argparse
import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
MAP = Path(os.environ.get("KLACHTEN_MAP") or ROOT / "data" / "social" / "klachten")
SLEUTEL = Path.home() / ".omnivaleur" / "youtube-sleutel.txt"
YT = "https://www.googleapis.com/youtube/v3/"
LIJST = json.loads((ROOT / "scripts" / "lead_concurrenten.json").read_text())
STATUSSEN = ("open", "gemeld", "geplaatst", "overgeslagen", "antwoord", "aangemeld")
# Dagplafonds (Daniel, 22-12-2026: Facebook mag vaker dan 1 keer per dag). Telt alles mee uit gedaan.jsonl.
PLAFOND = {"facebook": 8, "youtube": 3}
PER_GROEP = 2
BEWAARDAGEN = 30

# (taal, regio, zoekopdracht). Elke zoekopdracht kost 100 van de 10.000 gratis eenheden per dag.
YT_VRAGEN = [
    ("nl", "NL", "vinted marktplaats tegelijk verkopen tool"), ("nl", "BE", "vinted 2dehands reseller tips software"),
    ("nl", "NL", "vinted reseller nederland crosslisten"), ("de", "DE", "vinted kleinanzeigen ebay gleichzeitig verkaufen tool"),
    ("de", "DE", "crosslisting tool vinted reseller deutsch"), ("fr", "FR", "vinted leboncoin crosslisting logiciel"),
    ("fr", "FR", "republier annonces vinted logiciel avis"), ("fr", "FR", "redrip OR clemz OR bleam OR stoflow vinted"),
    ("fr", "BE", "vendre vinted ebay plusieurs plateformes outil"), ("es", "ES", "vinted wallapop publicar varias plataformas"),
    ("es", "ES", "ruit reventa wallapop vinted"), ("it", "IT", "vinted ebay wallapop pubblicare insieme programma"),
    ("en", "IE", "fluf connect review"), ("en", "IE", "crosslisting app vinted europe"),
    ("en", "IE", "crosslist.com vinted discontinued alternative"), ("en", "IE", "vendoo vinted review"),
]
BSKY_VRAGEN = ["crosslisting vinted", "vinted marktplaats tool", "vinted kleinanzeigen tool", "vinted leboncoin outil",
               "fluf connect", "vendoo vinted", "crosslist vinted alternative", "vinted wallapop herramienta"]
APPS = {"Fluf": 6751919515, "Vendoo": 1612168777, "Crosslist.com": 6756124351, "Crosslisting": 1622734136,
        "Ruit.es": 6736901180, "Sellraze": 6455042085, "Secnd": 6754613112}
APP_LANDEN = ("nl", "be", "de", "fr", "es", "it", "ie", "at", "gb")

# Extra namen die in reacties voorkomen maar te algemeen of te klein zijn voor lead_concurrenten.json
EXTRA_TOOLS = {"Fluf": [r"\bfluf\b"], "Crosslist.com": [r"\bcrosslist\b(?!ing)"], "Clemz": [r"\bclemz\b"], "Bleam": [r"\bbleam\b"],
               "V-Tools": [r"\bv-?tools\b"], "Vintie": [r"\bvintie\b"], "Ruit.es": [r"\bruit\b(?=.*(app|vinted|wallapop))"]}
ONDERWERP = re.compile(r"cross.?list|crosslist|multi.?plat|plusieurs plate|varias plataformas|gleichzeitig|tegelijk|republi|relist|"
                       r"delist|vinted.*(tool|outil|logiciel|software|extension|extensie|app\b|bot)|(tool|outil|logiciel|software).*vinted", re.I)
KLACHT = re.compile(r"n['’]t work|not work|doesn|didn|issue|problem|glitch|slow|refund|cancel|expens|\bbug|crash|scam|useless|waste|regret|disappoint|"
                    r"support|duplicat|double.?s|still (up|listed)|overs[eo]l|werkt niet|doet het niet|te duur|opgezegd|dubbel|traag|storing|"
                    r"funktioniert nicht|geht nicht|zu teuer|gek[üu]ndigt|doppelt|fehler|langsam|gesperrt|"
                    r"marche (pas|plus)|fonctionne (pas|plus)|trop cher|rembours|arnaque|d[ée][çc]u|doublon|lent\b|bloqu|"
                    r"no funciona|muy caro|reembolso|estafa|duplicad|non funziona|troppo caro|rimborso|bloccat|\bban", re.I)
VRAAG = re.compile(r"alternativ|which (tool|app|one)|what (tool|app)|recommend|any (tool|app)|is there an? (tool|app|way)|does (it|this) work|"
                   r"welke (tool|app)|is er een|kan (dit|je|ik)|raad.*aan|welches|gibt es|empfehl|kann man|quel(le)? (outil|logiciel|appli)|"
                   r"existe|conseill|est.ce que|qu[ée] (herramienta|app)|recomiend|hay alguna|quale|consigli|esiste|\?", re.I)
VK_VS = re.compile(r"\buk\b|united kingdom|£|\bgbp\b|poshmark|mercari|\busa?\b|\$\d", re.I)


# Engelstalig is meestal Amerikaans. Lead zijn we pas bij een teken van Europa in de reactie zelf, of een andere taal.
EUROPA = re.compile(r"marktplaats|2dehands|2ememain|kleinanzeigen|leboncoin|wallapop|subito|€|\beuros?\b|\beu\b|europe|ireland|irish|"
                    r"netherlands|dutch|belgi|german|france|french|spain|italy|austria|portugal|poland|sweden|denmark|finland", re.I)
RECLAME = re.compile(r"https?://|www\.|utm_|referral|promo ?code|link in bio|lien en bio|omnivaleur", re.I)
_WOORDEN = {"nl": "de het een ik niet dat van maar voor zijn met ook je hebben wel", "de": "der die das ich nicht und ist ein mit auch wie man kann für",
            "fr": "le la les je pas est une pour avec mais que des sur vous merci", "es": "el los que no una para con pero por muy como está gracias",
            "it": "il che non una per con sono ma come anche gli grazie della", "en": "the and you is to for it with that have this but my do"}


def taal_van(tekst):
    w = re.findall(r"[a-zà-ÿ]+", tekst.lower())
    tel = {t: sum(x in lijst.split() for x in w) for t, lijst in _WOORDEN.items()}
    beste = max(tel, key=tel.get)
    return beste if tel[beste] else ""


def tools(tekst):
    uit = []
    for bron in (LIJST["eu"], LIJST["us"], EXTRA_TOOLS):
        for naam, pats in bron.items():
            if naam not in uit and any(re.search(p, tekst, re.I) for p in pats):
                uit.append(naam)
    return uit


def score(tekst, context=""):
    """0 = niets voor ons. Een genoemde tool telt het zwaarst; de context (videotitel) alleen als de reactie zelf klaagt of vraagt."""
    t, k, v = tools(tekst), bool(KLACHT.search(tekst)), bool(VRAAG.search(tekst))
    if not (k or v):
        return 0
    s = 3 * bool(t) + 2 * k + v + 2 * bool(ONDERWERP.search(tekst)) + bool(tools(context))
    return s if (t or ONDERWERP.search(tekst) or tools(context) or ONDERWERP.search(context)) else 0


def _nu():
    return datetime.now(timezone.utc)


def _lees(naam, leeg):
    p = MAP / naam
    return json.loads(p.read_text()) if p.exists() else leeg


def _schrijf(naam, data):
    MAP.mkdir(parents=True, exist_ok=True)
    tijdelijk = MAP / (naam + ".tmp")
    tijdelijk.write_text(json.dumps(data, ensure_ascii=False, indent=1))
    tijdelijk.replace(MAP / naam)


def youtube(http, bekend, meldingen):
    if not SLEUTEL.exists():
        meldingen.append("youtube: geen sleutel")
        return [], bekend
    kop = {"x-goog-api-key": SLEUTEL.read_text().strip()}

    def haal(pad, **q):
        try:
            r = http.get(YT + pad, params=q, headers=kop)
        except httpx.HTTPError as e:
            return {"fout": type(e).__name__}
        return r.json() if r.status_code == 200 else {"fout": r.status_code}

    sinds = (_nu() - timedelta(days=240)).strftime("%Y-%m-%dT00:00:00Z")

    def zoek(v):
        taal, regio, q = v
        return v, haal("search", part="snippet", q=q, type="video", maxResults=20, relevanceLanguage=taal, regionCode=regio,
                       publishedAfter=sinds)
    videos, fouten = dict(bekend), 0
    with ThreadPoolExecutor(5) as pool:
        for (taal, _, _), d in pool.map(zoek, YT_VRAGEN):
            fouten += "fout" in d
            for i in d.get("items", []):
                s = i["snippet"]
                if ONDERWERP.search(s["title"] + " " + s["description"]) or tools(s["title"] + " " + s["description"]):
                    videos.setdefault(i["id"]["videoId"], {"taal": taal, "gezien": f"{_nu():%Y-%m-%d}"})
    if fouten:
        meldingen.append(f"youtube: {fouten} van {len(YT_VRAGEN)} zoekopdrachten faalden")
    if fouten == len(YT_VRAGEN):
        return [], bekend

    ids = list(videos)
    titels = {}
    for n in range(0, len(ids), 50):
        for i in haal("videos", part="snippet", id=",".join(ids[n:n + 50])).get("items", []):
            titels[i["id"]] = i["snippet"]["title"]

    def reacties(vid):
        uit = []
        for i in haal("commentThreads", part="snippet", videoId=vid, maxResults=100, order="time", textFormat="plainText").get("items", []):
            s = i["snippet"]["topLevelComment"]["snippet"]
            uit.append({"id": "yt:" + i["id"], "bron": "youtube", "taal": videos[vid]["taal"], "datum": s["publishedAt"][:10],
                        "auteur": s.get("authorDisplayName", ""), "tekst": s["textDisplay"][:600], "context": titels.get(vid, ""),
                        "url": f"https://www.youtube.com/watch?v={vid}&lc={i['id']}"})
        return uit
    with ThreadPoolExecutor(6) as pool:
        alles = [r for lijst in pool.map(reacties, ids) for r in lijst]
    grens = f"{_nu() - timedelta(days=240):%Y-%m-%d}"
    return alles, {k: v for k, v in videos.items() if v["gezien"] >= grens}


def bluesky(http, meldingen):
    uit, fouten = [], 0
    for q in BSKY_VRAGEN:
        try:
            r = http.get("https://api.bsky.app/xrpc/app.bsky.feed.searchPosts", params={"q": q, "limit": 40, "sort": "latest"})
            r.raise_for_status()
            posts = r.json().get("posts", [])
        except (httpx.HTTPError, ValueError):
            fouten += 1
            continue
        for p in posts:
            rec = p.get("record", {})
            handle = p["author"]["handle"]
            uit.append({"id": "bs:" + p["uri"], "bron": "bluesky", "taal": (rec.get("langs") or [""])[0], "datum": rec.get("createdAt", "")[:10],
                        "auteur": handle, "tekst": rec.get("text", "")[:600], "context": "",
                        "url": f"https://bsky.app/profile/{handle}/post/{p['uri'].rsplit('/', 1)[-1]}"})
    if fouten:
        meldingen.append(f"bluesky: {fouten} van {len(BSKY_VRAGEN)} zoekopdrachten faalden")
    return uit


def appstore(http, meldingen):
    """Alleen voor productlessen: op een review van een ander kun je niet antwoorden."""
    def haal(x):
        naam, app, land = x
        try:
            r = http.get(f"https://itunes.apple.com/{land}/rss/customerreviews/page=1/id={app}/sortby=mostrecent/json")
            r.raise_for_status()
            e = r.json().get("feed", {}).get("entry", [])
        except (httpx.HTTPError, ValueError):
            return None
        e = [e] if isinstance(e, dict) else e
        return [{"id": "as:" + i["id"]["label"], "bron": "appstore", "taal": land, "datum": i.get("updated", {}).get("label", "")[:10], "auteur": "",
                 "sterren": int(i["im:rating"]["label"]), "tool": naam, "tekst": (i["title"]["label"] + ". " + i["content"]["label"])[:600],
                 "context": naam, "url": f"https://apps.apple.com/{land}/app/id{app}"} for i in e if "im:rating" in i]
    werk = [(n, a, l) for n, a in APPS.items() for l in APP_LANDEN]
    with ThreadPoolExecutor(6) as pool:
        res = list(pool.map(haal, werk))
    if None in res:
        meldingen.append(f"appstore: {res.count(None)} van {len(werk)} feeds faalden")
    return [r for lijst in res if lijst for r in lijst if r["sterren"] <= 3]


def beoordeel(rijen, gezien, vandaag=None):
    vandaag = vandaag or _nu()
    vers, oud = f"{vandaag - timedelta(days=30):%Y-%m-%d}", f"{vandaag - timedelta(days=365):%Y-%m-%d}"
    uit = {}
    for r in rijen:
        if r["id"] in gezien or r["id"] in uit or r["datum"] < oud:
            continue
        if RECLAME.search(r["tekst"]):
            continue
        s = 5 if r["bron"] == "appstore" else score(r["tekst"], r["context"])
        if s < 3:
            continue
        r = dict(r, score=s, tools=([r["tool"]] if r.get("tool") else tools(r["tekst"])),
                 klacht=bool(KLACHT.search(r["tekst"])) or r["bron"] == "appstore")
        # Beantwoorden kan alleen vers en niet in een review; VK en VS bedient Omnivaleur niet (Daniel, 22-12-2026)
        if r["bron"] != "appstore":
            r["taal"] = taal_van(r["tekst"])
        europees = r["taal"] not in ("en", "") or bool(EUROPA.search(r["tekst"]))
        r["mogelijk_lead"] = r["bron"] != "appstore" and r["datum"] >= vers and europees and not VK_VS.search(r["tekst"])
        uit[r["id"]] = r
    return sorted(uit.values(), key=lambda r: (not r["mogelijk_lead"], -r["score"], r["datum"]))


def zoek(droog):
    state = _lees("state.json", {"gezien": {}, "videos": {}})
    meldingen = []
    with httpx.Client(timeout=15, follow_redirects=True, transport=httpx.HTTPTransport(retries=2)) as http:
        yt, videos = youtube(http, state["videos"], meldingen)
        bs, app = bluesky(http, meldingen), appstore(http, meldingen)
    kandidaten = beoordeel(yt + bs + app, state["gezien"])
    aantallen = {"gelezen": {"youtube": len(yt), "bluesky": len(bs), "appstore (3 sterren of minder)": len(app)}, "videos": len(videos),
                 "kandidaten": len(kandidaten), "mogelijk_lead": sum(k["mogelijk_lead"] for k in kandidaten), "storingen": meldingen}
    if not droog:
        dag = f"{_nu():%Y-%m-%d}"
        state["gezien"].update({k["id"]: dag for k in kandidaten})
        grens = f"{_nu() - timedelta(days=400):%Y-%m-%d}"
        state = {"gezien": {k: v for k, v in state["gezien"].items() if v >= grens}, "videos": videos}
        # Is de vorige lijst nog niet beoordeeld, dan blijft die staan en komt de nieuwe erbij
        vorige = _lees("kandidaten.json", {})
        rest = [k for k in vorige.get("kandidaten", []) if k["datum"]] if vorige and not vorige.get("beoordeeld") else []
        _schrijf("kandidaten.json", {"gemaakt": _nu().isoformat(timespec="minutes"), "beoordeeld": False, **aantallen, "kandidaten": kandidaten + rest})
        _schrijf("state.json", state)
        opruimen()
    print(json.dumps(aantallen, ensure_ascii=False))
    return 1 if len([m for m in meldingen]) >= 3 else 0


# ── wachtrij ───────────────────────────────────────────────────────────────

def concept_fouten(concept):
    """Regels die nooit mogen sneuvelen: eigen belang erbij, geen link, geen gedachtestreepje, kort."""
    f = []
    if "omnivaleur" in concept.lower() and not re.search(r"zelf|eigen belang|full disclosure|\bi (built|build|made|run)|selbst|moi.m[êe]me|"
                                                         r"j['’]ai (cr[ée]|construit|d[ée]velopp)|yo mismo|he creado|io stesso|ho creato", concept, re.I):
        f.append("noemt Omnivaleur zonder te zeggen dat Daniel het zelf bouwt")
    if re.search(r"https?://|www\.|\.com\b|\.nl\b", concept, re.I):
        f.append("bevat een link")
    if re.search(r"[–—]| - ", concept):
        f.append("bevat een gedachtestreepje")
    if len(concept.split()) > 90:
        f.append("langer dan 90 woorden")
    return f


def _kern(url):
    """Zelfde post, zelfde sleutel, ook als er volgcodes achter staan. Bij YouTube telt de reactie (lc) mee."""
    m = re.search(r"[?&]v=([\w-]+).*?[?&]lc=([\w.-]+)", url)
    if m:
        return f"yt:{m[1]}:{m[2]}"
    m = re.search(r"facebook\.com.*[?&]comment_id=(\d+)", url)
    return f"fb:{m[1]}" if m else re.sub(r"[?#].*$", "", url).rstrip("/").lower()


def _al_gereageerd(url):
    """Heeft de sociale ronde hier al gereageerd (data/social/gedaan.jsonl), dan benaderen we niemand nog eens."""
    log = MAP.parent / "gedaan.jsonl"
    if not log.exists():
        return False
    return any(_kern(m) == _kern(url) for m in re.findall(r'"url": "([^"]+)"', log.read_text()))


def voeg(a):
    rij = _lees("wachtrij.json", [])
    if re.fullmatch(r"(uk|gb|vk|us|vs|usa)", a.land.strip(), re.I):
        print("VK en VS bedient Omnivaleur niet: geen lead, wel een productles", file=sys.stderr)
        return 1
    if any(r.get("kern") == _kern(a.url) for r in rij) or _al_gereageerd(a.url):
        print("staat er al")
        return 0
    fouten = concept_fouten(a.concept)
    if fouten:
        print("concept geweigerd: " + ", ".join(fouten), file=sys.stderr)
        return 1
    nr = max([r["nr"] for r in rij], default=0) + 1
    rij.append({"nr": nr, "datum": f"{_nu():%Y-%m-%d}", "url": a.url, "kern": _kern(a.url), "bron": a.bron, "land": a.land.upper(), "tool": a.tool,
                "auteur": a.auteur, "gepost": a.gepost, "vraag": a.vraag, "concept": a.concept, "vertaling": a.vertaling, "status": "open"})
    _schrijf("wachtrij.json", rij)
    print(f"lead {nr} toegevoegd")
    return 0


def zet(a):
    rij = _lees("wachtrij.json", [])
    for r in rij:
        if r["nr"] == a.nr:
            r["status"], r["bijgewerkt"] = a.status, f"{_nu():%Y-%m-%d}"
            _schrijf("wachtrij.json", rij)
            if a.status == "geplaatst" and not _al_gereageerd(r["url"]):
                # Zelfde logboek als de sociale ronde, zodat plafonds, meting en 'niemand twee keer' kloppen
                with (MAP.parent / "gedaan.jsonl").open("a") as f:
                    f.write(json.dumps({"datum": f"{datetime.now():%Y-%m-%d}", "tijd": f"{datetime.now():%H:%M}", "platform": r["bron"], "cat": "V", "soort": "alternatief",
                                        "bron": "klachtenronde", "url": r["url"], "auteur": r["auteur"], "tekst": a.tekst or r["concept"]}, ensure_ascii=False) + "\n")
            print(f"lead {a.nr}: {a.status}")
            return 0
    print("onbekend nummer", file=sys.stderr)
    return 1


def _groep(url):
    m = re.search(r"facebook\.com/groups/([\w.-]+)", url)
    return m[1] if m else ""


def _vandaag_gedaan():
    """Echte plaatsingen van vandaag; metingen en concepten tellen niet mee."""
    log, dag, uit, gezien = MAP.parent / "gedaan.jsonl", f"{datetime.now():%Y-%m-%d}", [], set()
    for regel in log.read_text().splitlines() if log.exists() else []:
        try:
            r = json.loads(regel)
        except ValueError:
            continue
        sleutel = (r.get("platform"), r.get("url"), r.get("tekst"))
        if r.get("datum", "")[:10] == dag and not r.get("meting") and r.get("status") != "klaargezet" and sleutel not in gezien:
            gezien.add(sleutel)
            uit.append(r)
    return uit


def volgende():
    """Vers eerst (hooguit 2 dagen oud: dan leest de vrager nog mee), daarna NL en BE. Geeft niets als het plafond van het platform of de groep bereikt is."""
    gedaan = _vandaag_gedaan()
    rij = [r for r in _lees("wachtrij.json", []) if r["status"] in ("open", "gemeld") and r["concept"]]
    vers = f"{datetime.now() - timedelta(days=2):%Y-%m-%d}"
    for r in sorted(rij, key=lambda r: (r.get("gepost", "") < vers, r["land"] not in ("NL", "BE"), r["nr"])):
        zelfde = [g for g in gedaan if g.get("platform") == r["bron"]]
        if r["bron"] not in PLAFOND or len(zelfde) >= PLAFOND[r["bron"]]:
            continue
        if _groep(r["url"]) and sum(_groep(g.get("url", "")) == _groep(r["url"]) for g in zelfde) >= PER_GROEP:
            continue
        print(json.dumps({k: r[k] for k in ("nr", "bron", "land", "auteur", "vraag", "url", "concept")}, ensure_ascii=False, indent=1))
        return 0
    print("niets te plaatsen")
    return 0


def opruimen():
    grens = f"{_nu() - timedelta(days=BEWAARDAGEN):%Y-%m-%d}"
    rij = _lees("wachtrij.json", [])
    for r in rij:
        if r["datum"] < grens:
            r.update(auteur="", vraag="", concept="", vertaling="", url="")
            if r["status"] in ("open", "gemeld"):
                r["status"] = "overgeslagen"
    if rij:
        _schrijf("wachtrij.json", rij)


def lijst(alles):
    for r in _lees("wachtrij.json", []):
        if alles or r["status"] in ("open", "gemeld"):
            print(f"{r['nr']} | {r['datum']} | {r['status']} | {r['bron']} {r['land']} | {r['tool']} | {r['vraag']} | {r['url']}\n    {r['concept']}")
    return 0


def stand():
    tel = {}
    for r in _lees("wachtrij.json", []):
        week = datetime.strptime(r["datum"], "%Y-%m-%d").strftime("%G-W%V")
        w = tel.setdefault(week, {"leads": 0, "NL/BE": 0})
        w["leads"] += 1
        w["NL/BE"] += r["land"] in ("NL", "BE")
        for k in (r["bron"], r["status"]):
            w[k] = w.get(k, 0) + 1
    print(json.dumps(tel, ensure_ascii=False, indent=1))
    return 0


def main(argv=None):
    p = argparse.ArgumentParser()
    s = p.add_subparsers(dest="wat", required=True)
    s.add_parser("zoek").add_argument("--droog", action="store_true")
    v = s.add_parser("voeg")
    for n in ("url", "bron", "land", "vraag"):
        v.add_argument("--" + n, required=True)
    for n in ("tool", "auteur", "concept", "vertaling", "gepost"):
        v.add_argument("--" + n, default="")
    s.add_parser("lijst").add_argument("--alles", action="store_true")
    s.add_parser("volgende")
    z = s.add_parser("zet")
    z.add_argument("nr", type=int)
    z.add_argument("status", choices=STATUSSEN)
    z.add_argument("--tekst", default="")
    s.add_parser("stand")
    s.add_parser("beoordeeld")
    a = p.parse_args(argv)
    if a.wat == "beoordeeld":
        k = _lees("kandidaten.json", {})
        k["beoordeeld"] = True
        k["kandidaten"] = []
        _schrijf("kandidaten.json", k)
        return 0
    return {"zoek": lambda: zoek(a.droog), "voeg": lambda: voeg(a), "lijst": lambda: lijst(a.alles), "volgende": volgende,
            "zet": lambda: zet(a), "stand": stand}[a.wat]()


if __name__ == "__main__":
    sys.exit(main())
