#!/usr/bin/env python3
"""Leerlogboek van de lange YouTube-video's (python 3.13). Gegevens: logboek.json. Uitleg: docs/routines/youtube-lang.md

  logboek.py meet                         weergaven, likes en aanmeldingen van elke openbare video ophalen
  logboek.py cijfers <video-id> --kijk_pct 41 --kijk_s 175 --pct30 68 --ctr 4.2 --vertoningen 900
  logboek.py advies                       wat werkt, eerlijk over te weinig gegevens
  logboek.py volgende                     volgend onderwerp, varianten of proefidee, plek in de week en of Daniel moet goedkeuren
  logboek.py idee "wat we proberen" --soort vorm --bron <video-id of klant> --bewijs "wat het daar deed" --verwacht "wat we hopen"
  logboek.py ideeen                       alle ideeën met hun oordeel
"""
import argparse
import json
import math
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
# Elke factor op het cijfer dat hij echt beïnvloedt. Een langere video verliest altijd op percentage, dus lengte telt in seconden;
# een opening beoordeel je op wie er na 30 seconden nog is.
MAAT = {"stijl": "kijk_pct", "opening": "pct30", "lengte": "kijk_s"}
SOORTEN = ("vorm", "titel", "thumbnail", "opening", "onderwerp", "verhaal", "lengte")   # wat een proefidee verandert
MIN_PER_VARIANT = 4      # minder video's per kant: geen conclusie
MIN_WEERGAVEN = 50       # onder dit aantal zegt een kijktijdpercentage niets
MIN_VERSCHIL = 0.15      # kleiner verschil dan 15% noemen we gelijk
GOEDKEUREN_TOT = 6       # Daniel, 22-12-2026: de eerste twee weken keurt hij goed
PLEKKEN = (1, 3, 5, 6)   # dinsdag, donderdag, zaterdag, zondag, 18:00 (Daniel, 23-12-2026: 3 tot 5 per week)
BETER, SLECHTER = 1.5, 0.7   # een proef slaat aan boven 1,5 keer het midden van de andere video's, en valt af onder 0,7 keer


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


def bij_leeftijd(video: dict, dagen: int = 7, maat: str = "kijk_pct") -> dict | None:
    """De meting het dichtst bij `dagen`, met cijfers: alleen gelijke leeftijden zijn te vergelijken."""
    ruimte = max(3, dagen // 4)
    goed = [m for m in video["metingen"] if abs(m["dagen"] - dagen) <= ruimte and m.get(maat) is not None]
    return min(goed, key=lambda m: abs(m["dagen"] - dagen)) if goed else None


def advies(d: dict, dagen: int = 7) -> dict:
    """Per factor: winnaar, of waarom er nog geen is. Kijkgedrag beslist, kliks en aanmeldingen staan erbij."""
    uit = {}
    for factor, varianten in FACTOREN.items():
        maat = MAAT[factor]
        rij = {}
        for v in varianten:
            punten = [(x, m) for x in d["videos"] if x["varianten"].get(factor) == v and not (factor == "lengte" and x.get("buiten_lengte"))
                      and (m := bij_leeftijd(x, dagen, maat)) and m.get("weergaven", 0) >= MIN_WEERGAVEN]
            rij[v] = {"videos": len(punten),
                      maat: round(statistics.median(m[maat] for _, m in punten), 1) if punten else None,
                      "kliks_per_100": round(100 * sum(m.get("kliks", 0) for _, m in punten) / sum(m["weergaven"] for _, m in punten), 1) if punten else None,
                      "aanmeldingen": sum(m.get("aanmeldingen", 0) for _, m in punten)}
        a, b = varianten
        winnaar, reden = None, ""
        if min(rij[a]["videos"], rij[b]["videos"]) < MIN_PER_VARIANT:
            reden = f"te weinig video's (nodig: {MIN_PER_VARIANT} per kant met {MIN_WEERGAVEN}+ weergaven)"
        else:
            hoog, laag = sorted((a, b), key=lambda v: -rij[v][maat])
            verschil = rij[hoog][maat] / max(rij[laag][maat], 0.1) - 1
            if verschil < MIN_VERSCHIL:
                reden = "geen duidelijk verschil"
            elif rij[hoog]["aanmeldingen"] < rij[laag]["aanmeldingen"] and rij[laag]["aanmeldingen"] >= 5:
                winnaar, reden = laag, "minder kijktijd, maar aantoonbaar meer aanmeldingen"
            else:
                winnaar, reden = hoog, f"{verschil:.0%} beter op {maat} (aanwijzing, onderwerpen verschillen)"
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


def oordeel(d: dict, idee: dict, dagen: int = 7) -> tuple[str, str]:
    """Wat een proefidee opleverde, tegen het midden van de andere video's op dezelfde leeftijd. Weergaven tellen (daar gaat een nieuw concept over);
    kijktijd mag niet duidelijk slechter zijn. Eén goede uitslag is een aanwijzing: dan volgt een tweede proef. Pas twee keer goed is een regel."""
    def punt(x):
        m = bij_leeftijd(x, dagen, "weergaven")
        return (x, m) if m else None
    eigen = [p for x in d["videos"] if x.get("idee") == idee["id"] and (p := punt(x))]
    rest = [p for x in d["videos"] if x.get("idee") != idee["id"] and (p := punt(x))]
    if not any(x.get("idee") == idee["id"] for x in d["videos"]):
        return "open", "nog niet geprobeerd"
    if not eigen:
        return "loopt", f"wacht op cijfers van dag {dagen}"
    if len(rest) < 3:
        return "loopt", "nog geen 3 andere video's om mee te vergelijken"
    midden = max(statistics.median(m["weergaven"] for _, m in rest), 1)
    keer = [round(m["weergaven"] / midden, 1) for _, m in eigen]
    pct = [m["kijk_pct"] for _, m in eigen if m.get("kijk_pct") is not None]
    pct_rest = [m["kijk_pct"] for _, m in rest if m.get("kijk_pct") is not None]
    slecht_gekeken = bool(pct and pct_rest) and statistics.median(pct) < 0.7 * statistics.median(pct_rest)
    goed = sum(k >= BETER for k in keer) if not slecht_gekeken else 0
    uitleg = f"{keer} keer het midden van {round(midden)} weergaven" + (", maar veel korter bekeken" if slecht_gekeken else "")
    if goed >= 2:
        return "regel", uitleg
    if len(keer) >= 2:
        return "af", uitleg
    if goed:
        return "herhalen", uitleg
    return ("af", uitleg) if slecht_gekeken or keer[0] < SLECHTER else ("herhalen", uitleg + " (onduidelijk)")


def kies_idee(d: dict) -> dict | None:
    """Om en om: na een gewone video een proef, na een proef een gewone. Eerst wat een tweede keer moet, dan een open idee van een andere
    soort dan de vorige proef, zodat we niet in één concept blijven hangen. Een idee met `wacht` heeft eerst iets van Daniel nodig."""
    routine = [x for x in d["videos"] if x.get("routine")]
    if not routine or routine[-1].get("idee"):
        return None
    vorige = next((x["idee"] for x in reversed(routine) if x.get("idee")), None)
    soort = next((i["soort"] for i in d.get("ideeen", []) if i["id"] == vorige), None)
    stand = [(i, oordeel(d, i)[0]) for i in d.get("ideeen", []) if not i.get("wacht")]
    nog = [i for i, s in stand if s == "herhalen" and i["id"] != vorige] or [i for i, s in stand if s == "open"]
    return next((i for i in nog if i["soort"] != soort), nog[0] if nog else None)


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


def kliks_per_campagne() -> dict:
    from backend.database import get_admin_db
    rij = get_admin_db().table("leadgen_opslag").select("inhoud").eq("naam", "youtube_kliks").execute().data
    return (rij[0]["inhoud"] if rij else None) or {}


def rang(t: dict) -> float:
    """Volgorde van de onderwerpen. Kans op YouTube telt het zwaarst; daarna vertoningen van ons eigen artikel (daar komt de video
    meteen in te staan) en de zoekvraag in Google. Logaritmisch, zodat één groot woord niet alles wint."""
    return round(t.get("kans", 40) + 8 * math.log10(1 + t.get("blog_vert", 0)) + 5 * math.log10(1 + t["gb"] + t["us"]) + t.get("bij", 0), 1)


def vorige_in_serie(d: dict, serie: str) -> dict | None:
    """De nieuwste video uit dezelfde serie: daar wijst het eindscherm van de nieuwe video naar, en andersom."""
    return next((x for x in reversed(d["videos"]) if x.get("serie") == serie), None)


def kies_onderwerp(d: dict) -> tuple[dict | None, list[dict]]:
    """Hoogste rang, maar elke vierde video is geen zoekvraag: Daniel wil ook vergelijkingen en handleidingen (22-12-2026)."""
    gedaan = {x["zoekwoord"] for x in d["videos"]}
    rij = sorted((t for t in d["onderwerpen"] if t["zoekwoord"] not in gedaan), key=rang, reverse=True)
    eigen = [x.get("soort", "vraag") for x in d["videos"] if x.get("routine")]
    if len(eigen) >= 3 and set(eigen[-3:]) == {"vraag"}:
        anders = [t for t in rij if t["soort"] != "vraag"]
        if anders:
            return anders[0], rij
    return (rij[0] if rij else None), rij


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
        aanm, kliks = aanmeldingen_per_campagne(), kliks_per_campagne()
    except Exception as e:
        aanm = kliks = None
        print("kliks en aanmeldingen niet gelezen:", type(e).__name__)
    for x in live:
        s = stats.get(x["id"])
        if not s:
            print("niet gevonden op YouTube:", x["id"], x["titel"])
            continue
        m = meting_van_vandaag(x, vandaag)
        m |= {"weergaven": int(s.get("viewCount", 0)), "likes": int(s.get("likeCount", 0)), "reacties": int(s.get("commentCount", 0))}
        if aanm is not None:
            m["aanmeldingen"], m["kliks"] = aanm.get(x["campagne"], 0), kliks.get(x["campagne"], 0)
        print(f"{m['dagen']:>4} dagen {m['weergaven']:>6} weergaven {m.get('kliks', '?'):>3} kliks {m.get('aanmeldingen', '?'):>3} aanmeldingen  {x['titel']}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="wat", required=True)
    for n in ("meet", "advies", "volgende", "ideeen"):
        s.add_parser(n)
    c = s.add_parser("cijfers")
    c.add_argument("id")
    for k in ("kijk_pct", "kijk_s", "pct30", "ctr", "vertoningen"):
        c.add_argument("--" + k, type=float)
    n = s.add_parser("idee")
    n.add_argument("tekst")
    n.add_argument("--soort", required=True, choices=SOORTEN)
    for k in ("bron", "bewijs", "verwacht"):
        n.add_argument("--" + k, required=True)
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
    elif o.wat == "idee":
        rij = d.setdefault("ideeen", [])
        rij.append({"id": f"i{len(rij) + 1}", "idee": o.tekst, "soort": o.soort, "bron": o.bron, "bewijs": o.bewijs, "verwacht": o.verwacht, "op": vandaag.isoformat()})
        schrijf(d)
        print("opgeslagen als", rij[-1]["id"])
    elif o.wat == "ideeen":
        for i in d.get("ideeen", []):
            s_, u = oordeel(d, i)
            print(f"{i['id']:>4} {s_:<9} {i['soort']:<9} {i['idee']} | {u}" + (f" | WACHT: {i['wacht']}" if i.get("wacht") else ""))
    elif o.wat == "advies":
        for f, r in advies(d).items():
            print(f"{f}: {r['winnaar'] or 'nog geen winnaar'} ({r['reden']})  {r['varianten']}")
    else:
        keuze, rij = kies_onderwerp(d)
        for t in rij[:6]:
            print(f"{rang(t):>6}  {t['soort']:<12} {t['zoekwoord']}")
        keus, test = volgende_varianten(d)
        idee = kies_idee(d)
        if idee:      # het idee is dan het ene ding dat verandert
            adv = advies(d)
            keus = {f: adv[f]["winnaar"] or d["videos"][-1]["varianten"].get(f, v[0]) for f, v in FACTOREN.items()}
            test = f"idee {idee['id']} ({idee['soort']}): {idee['idee']} | bewijs: {idee['bewijs']} ({idee['bron']}) | verwacht: {idee['verwacht']}"
        elif any(x.get("routine") and x.get("idee") for x in d["videos"][-1:]):
            pass
        elif not any(not i.get("wacht") and oordeel(d, i)[0] in ("open", "herhalen") for i in d.get("ideeen", [])):
            print("LET OP: geen open ideeën meer, haal er minstens drie uit concurrenten.py meet")
        print("onderwerp:", json.dumps(keuze, ensure_ascii=False) if keuze else "LEEG: vul de lijst aan")
        if keuze:
            v = vorige_in_serie(d, keuze["serie"])
            print("serie:", d["series"][keuze["serie"]]["naam"], "| eindscherm en vastgezette reactie naar:", f"{v['id']} ({v['titel']})" if v else "de playlist, dit is de eerste")
            print("volgende stap voor de kijker:", keuze.get("naar", "/"))
        print("nog in de rij:", len(rij))
        print("varianten:", keus, "| getest:", test)
        print("openbaar op:", volgende_plek(d, vandaag), "18:00")
        print("Daniel moet goedkeuren:", "ja" if moet_goedkeuren(d) else "nee")


if __name__ == "__main__":
    main()
