#!/usr/bin/env python3
"""Leerlogboek van de lange YouTube-video's (python 3.13). Gegevens: logboek.json. Uitleg: docs/routines/youtube-lang.md

  logboek.py meet                         weergaven, likes en aanmeldingen van elke openbare video ophalen
  logboek.py cijfers <video-id> --kijk_pct 41 --kijk_s 175 --pct30 68 --ctr 4.2 --vertoningen 900
  logboek.py advies                       wat werkt, eerlijk over te weinig gegevens
  logboek.py volgende                     volgend onderwerp, varianten, plek in de week en of Daniel moet goedkeuren
"""
import argparse
import json
import statistics
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BESTAND = Path(__file__).with_name("logboek.json")
SLEUTEL = Path.home() / ".omnivaleur" / "youtube-sleutel.txt"
# Wat per video verschilt. Er verandert één ding tegelijk ten opzichte van de vorige video.
FACTOREN = {"stijl": ("gefilmd", "animatie"), "opening": ("probleem", "antwoord"), "lengte": ("5-7", "8-10")}
MIN_PER_VARIANT = 4      # minder video's per kant: geen conclusie
MIN_WEERGAVEN = 50       # onder dit aantal zegt een kijktijdpercentage niets
MIN_VERSCHIL = 0.15      # kleiner verschil dan 15% noemen we gelijk
GOEDKEUREN_TOT = 6       # Daniel, 22-12-2026: de eerste twee weken keurt hij goed
PLEKKEN = (1, 3, 6)      # dinsdag, donderdag, zondag, 18:00


def lees() -> dict:
    return json.loads(BESTAND.read_text())


def schrijf(d: dict) -> None:
    tijdelijk = BESTAND.with_suffix(".tmp")
    tijdelijk.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    tijdelijk.replace(BESTAND)


def leeftijd(video: dict, op: date) -> int:
    return (op - date.fromisoformat(video["openbaar"])).days


def meting_van_vandaag(video: dict, op: date) -> dict:
    """Eén meting per dag; cijfers uit verschillende bronnen komen in dezelfde regel."""
    for m in video["metingen"]:
        if m["datum"] == op.isoformat():
            return m
    m = {"datum": op.isoformat(), "dagen": leeftijd(video, op)}
    video["metingen"].append(m)
    return m


def bij_leeftijd(video: dict, dagen: int = 7) -> dict | None:
    """De meting het dichtst bij `dagen`, met cijfers: alleen gelijke leeftijden zijn te vergelijken."""
    ruimte = max(3, dagen // 4)
    goed = [m for m in video["metingen"] if abs(m["dagen"] - dagen) <= ruimte and m.get("kijk_pct") is not None]
    return min(goed, key=lambda m: abs(m["dagen"] - dagen)) if goed else None


def advies(d: dict, dagen: int = 7) -> dict:
    """Per factor: winnaar, of waarom er nog geen is. Kijktijd beslist, aanmeldingen staan erbij."""
    uit = {}
    for factor, varianten in FACTOREN.items():
        rij = {}
        for v in varianten:
            punten = [(x, m) for x in d["videos"] if x["varianten"].get(factor) == v
                      and (m := bij_leeftijd(x, dagen)) and m.get("weergaven", 0) >= MIN_WEERGAVEN]
            rij[v] = {"videos": len(punten),
                      "kijk_pct": round(statistics.median(m["kijk_pct"] for _, m in punten), 1) if punten else None,
                      "aanmeldingen": sum(m.get("aanmeldingen", 0) for _, m in punten)}
        a, b = varianten
        winnaar, reden = None, ""
        if min(rij[a]["videos"], rij[b]["videos"]) < MIN_PER_VARIANT:
            reden = f"te weinig video's (nodig: {MIN_PER_VARIANT} per kant met {MIN_WEERGAVEN}+ weergaven)"
        else:
            hoog, laag = sorted((a, b), key=lambda v: -rij[v]["kijk_pct"])
            verschil = rij[hoog]["kijk_pct"] / max(rij[laag]["kijk_pct"], 0.1) - 1
            if verschil < MIN_VERSCHIL:
                reden = "geen duidelijk verschil"
            elif rij[hoog]["aanmeldingen"] < rij[laag]["aanmeldingen"] and rij[laag]["aanmeldingen"] >= 5:
                winnaar, reden = laag, "minder kijktijd, maar aantoonbaar meer aanmeldingen"
            else:
                winnaar, reden = hoog, f"{verschil:.0%} meer kijktijd (aanwijzing, onderwerpen verschillen)"
        uit[factor] = {"varianten": rij, "winnaar": winnaar, "reden": reden}
    return uit


def volgende_varianten(d: dict) -> tuple[dict, str]:
    """Winnaars staan vast; van de rest krijgt één factor de minst gebruikte kant, de andere blijven gelijk aan de vorige video."""
    adv = advies(d)
    vorige = d["videos"][-1]["varianten"]
    keus = {f: adv[f]["winnaar"] or vorige.get(f, v[0]) for f, v in FACTOREN.items()}
    open_ = [f for f in FACTOREN if not adv[f]["winnaar"]]
    if not open_:
        return keus, "geen (alles heeft een winnaar: voeg een nieuwe factor toe)"

    def scheef(f):
        n = [sum(x["varianten"].get(f) == v for x in d["videos"]) for v in FACTOREN[f]]
        return abs(n[0] - n[1]), -list(FACTOREN).index(f)
    test = max(open_, key=scheef)
    a, b = FACTOREN[test]
    keus[test] = b if keus[test] == a else a
    return keus, test


def volgende_plek(d: dict, vandaag: date) -> str:
    """Eerste vrije dinsdag, donderdag of zondag, minstens drie dagen vooruit zodat goedkeuren kan."""
    bezet = {x["openbaar"] for x in d["videos"]}
    dag = vandaag + timedelta(days=3)
    while dag.weekday() not in PLEKKEN or dag.isoformat() in bezet:
        dag += timedelta(days=1)
    return dag.isoformat()


def moet_goedkeuren(d: dict) -> bool:
    return sum(bool(x.get("routine")) and bool(x.get("akkoord")) for x in d["videos"]) < GOEDKEUREN_TOT


def aanmeldingen_per_campagne() -> dict:
    sys.path.insert(0, str(ROOT))
    from backend.database import get_admin_db
    tel, pagina = {}, 1
    while True:
        gebruikers = get_admin_db().auth.admin.list_users(page=pagina, per_page=1000)
        for u in gebruikers:
            c = ((u.user_metadata or {}).get("herkomst") or {}).get("campaign")
            if c:
                tel[c] = tel.get(c, 0) + 1
        if len(gebruikers) < 1000:
            return tel
        pagina += 1


def meet(d: dict, vandaag: date) -> None:
    live = [x for x in d["videos"] if x["openbaar"] <= vandaag.isoformat()]
    if not live:
        return
    stats = {}
    for i in range(0, len(live), 50):       # YouTube geeft hoogstens 50 video's per vraag
        q = urllib.parse.urlencode({"part": "statistics", "id": ",".join(x["id"] for x in live[i:i + 50]), "key": SLEUTEL.read_text().strip()})
        try:
            with urllib.request.urlopen(f"https://www.googleapis.com/youtube/v3/videos?{q}", timeout=20) as r:
                stats |= {i["id"]: i["statistics"] for i in json.load(r)["items"]}
        except urllib.error.HTTPError as e:
            sys.exit(f"YouTube gaf fout {e.code}")   # nooit de link tonen: daar staat de sleutel in
    try:
        aanm = aanmeldingen_per_campagne()
    except Exception as e:
        aanm = None
        print("aanmeldingen niet gelezen:", type(e).__name__)
    for x in live:
        s = stats.get(x["id"])
        if not s:
            print("niet gevonden op YouTube:", x["id"], x["titel"])
            continue
        m = meting_van_vandaag(x, vandaag)
        m |= {"weergaven": int(s.get("viewCount", 0)), "likes": int(s.get("likeCount", 0)), "reacties": int(s.get("commentCount", 0))}
        if aanm is not None:
            m["aanmeldingen"] = aanm.get(x["campagne"], 0)
        print(f"{m['dagen']:>4} dagen {m['weergaven']:>6} weergaven {m.get('aanmeldingen', '?'):>3} aanmeldingen  {x['titel']}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="wat", required=True)
    for n in ("meet", "advies", "volgende"):
        s.add_parser(n)
    c = s.add_parser("cijfers")
    c.add_argument("id")
    for k in ("kijk_pct", "kijk_s", "pct30", "ctr", "vertoningen"):
        c.add_argument("--" + k, type=float)
    o = p.parse_args()
    d, vandaag = lees(), datetime.now(timezone.utc).date()
    if o.wat == "meet":
        meet(d, vandaag)
        schrijf(d)
    elif o.wat == "cijfers":
        x = next((x for x in d["videos"] if x["id"] == o.id), None) or sys.exit("onbekende video")
        m = meting_van_vandaag(x, vandaag)
        m |= {k: v for k, v in vars(o).items() if k not in ("wat", "id") and v is not None}
        schrijf(d)
        print("opgeslagen:", m)
    elif o.wat == "advies":
        for f, r in advies(d).items():
            print(f"{f}: {r['winnaar'] or 'nog geen winnaar'} ({r['reden']})  {r['varianten']}")
    else:
        gedaan = {x["zoekwoord"] for x in d["videos"]}
        rij = [t for t in d["onderwerpen"] if t["zoekwoord"] not in gedaan]
        keus, test = volgende_varianten(d)
        print("onderwerp:", json.dumps(rij[0], ensure_ascii=False) if rij else "LEEG: vul de lijst aan")
        print("nog in de rij:", len(rij))
        print("varianten:", keus, "| getest:", test)
        print("openbaar op:", volgende_plek(d, vandaag), "18:00")
        print("Daniel moet goedkeuren:", "ja" if moet_goedkeuren(d) else "nee")


if __name__ == "__main__":
    main()
