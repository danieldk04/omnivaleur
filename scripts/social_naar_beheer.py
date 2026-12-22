#!/usr/bin/env python3
"""Zet wat de sociale rondes doen en leren op /beheer (twee kaarten) en /beheer/details#gesprekken (Daniel, 22-12-2026).

  python3.13 scripts/social_naar_beheer.py [--droog]     bouwt het overzicht en bewaart het in leadgen_opslag/social_log
  python3.13 scripts/social_naar_beheer.py klacht --onderwerp te_duur --over Vendoo --waar youtube --wat "..." [--datum JJJJ-MM-DD] [--url U]
  python3.13 scripts/social_naar_beheer.py onderwerpen   de vaste onderwerpen

Nooit namen van mensen: `auteur` gaat niet mee en `wat` is een samenvatting in eigen woorden, geen citaat.
De sociale ronde en de klachtenronde draaien dit aan het eind, zodat het scherm steeds de laatste stand toont.
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAP = Path(os.environ.get("SOCIAL_MAP") or ROOT / "data" / "social")
DAGEN = 60

# Vaste onderwerpen, anders telt elke ronde dezelfde klacht onder een andere naam. `wij`: wat Omnivaleur hier al aan doet.
ONDERWERPEN = {
    "geblokkeerd": ("Account geblokkeerd", "deels", "Verder verkopen op andere plekken kan met ons"),
    "bang_voor_blokkade": ("Bang voor een blokkade", "", "Een extern hulpmiddel blijft een risico op Vinted, dat zeggen we eerlijk"),
    "niet_verwijderd": ("Verkocht, maar blijft elders staan", "ja", "Wij halen verkochte artikelen vanzelf weg"),
    "dubbel": ("Dubbele advertenties", "", ""),
    "hapert": ("Tool hapert of crasht", "", ""),
    "omslachtig": ("Kost te veel stappen", "", ""),
    "te_duur": ("Te duur", "", ""),
    "verkeerd_land": ("Werkt niet in mijn land", "ja", "Wij zijn gemaakt voor Europa"),
    "kanaal_ontbreekt": ("Marktplaats ontbreekt", "", ""),
    "computer_aan": ("Computer moet aanblijven", "nee", "Dat is bij ons ook nog zo"),
    "support": ("Geen of trage hulp", "", ""),
    "anders": ("Iets anders", "", ""),
}


def _regels(pad):
    uit = []
    for regel in pad.read_text(encoding="utf-8").splitlines() if pad.exists() else []:
        try:
            uit.append(json.loads(regel))
        except ValueError:
            continue
    return uit


def _groepsnamen():
    try:
        d = json.loads((MAP / "groepen.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    uit = {}
    for lijst in d.values():
        for regel in lijst if isinstance(lijst, list) else []:
            nr = re.search(r"\b(\d{12,17})\b", regel)
            if nr:
                uit[nr[1]] = re.sub(r"^GEARCHIVEERD.*?\(19-11\)\. ", "", regel).split(" (")[0]
    return uit


def berichten(vandaag=None):
    """Elke plaatsing een keer, met de laatste meting erbij. Concepten die nooit geplaatst zijn tellen niet mee."""
    grens = f"{(vandaag or datetime.now()) - timedelta(days=DAGEN):%Y-%m-%d}"
    namen, samen = _groepsnamen(), {}
    for r in _regels(MAP / "gedaan.jsonl"):
        if r.get("status") == "klaargezet" or not r.get("tekst"):
            continue
        b = samen.setdefault((r.get("platform"), r.get("url"), r["tekst"][:60]), {})
        eerste = b.get("datum")
        b.update({k: v for k, v in r.items() if v not in (None, "")})
        b["datum"] = min(filter(None, (eerste, r.get("datum"))), default="")
    uit = []
    for r in samen.values():
        if r["datum"][:10] < grens:
            continue
        nr = re.search(r"facebook\.com/groups/([\w.-]+)", r.get("url") or "")
        soort = ("klacht" if r.get("soort") == "alternatief" else "post" if r.get("soort") == "post"
                 else "antwoord" if r.get("cat") == "antwoord" else "reactie")
        uit.append({"datum": r["datum"][:10], "tijd": r.get("tijd", ""), "platform": r.get("platform", "?"), "soort": soort,
                    "waar": (namen.get(nr[1]) or r.get("groep") or "") if nr else "", "tekst": r["tekst"], "url": r.get("url", ""),
                    "likes": r.get("likes"), "antwoorden": r.get("antwoorden"), "gemeten": bool(r.get("meting_datum")),
                    "zichtbaar": r.get("zichtbaar"), "wacht": "wacht" in str(r.get("status", ""))})
    return sorted(uit, key=lambda b: (b["datum"], b["tijd"]), reverse=True)


def klachten():
    per = {}
    for k in _regels(MAP / "klachten" / "onderwerpen.jsonl"):
        naam, kan, wij = ONDERWERPEN.get(k["onderwerp"], ONDERWERPEN["anders"])
        p = per.setdefault(k["onderwerp"], {"onderwerp": naam, "kan": kan, "wij": wij, "aantal": 0, "over": {}, "voorbeelden": []})
        p["aantal"] += 1
        p["over"][k["over"]] = p["over"].get(k["over"], 0) + 1
        p["voorbeelden"].append({"datum": k["datum"], "waar": k["waar"], "over": k["over"], "wat": k["wat"]})
    for p in per.values():
        p["over"] = [n for n, _ in sorted(p["over"].items(), key=lambda x: -x[1])][:4]
        p["voorbeelden"] = sorted(p["voorbeelden"], key=lambda v: v["datum"], reverse=True)[:6]
    return sorted(per.values(), key=lambda p: -p["aantal"])


def lessen():
    """Alleen de gemeten uitkomsten van social_leren.py, als losse feiten voor het scherm."""
    pad = MAP / "lessen.md"
    tekst = pad.read_text(encoding="utf-8") if pad.exists() else ""
    return [{"goed": m[1] == "Beter", "kenmerk": m[2], "waarde": m[3], "n": int(m[4]), "verschil": float(m[5])}
            for m in re.finditer(r"- (Beter|Slechter) dan gemiddeld: (.+?) = (.+?) \(n=(\d+), ([+-][\d.]+)\)", tekst)]


def overzicht():
    rij = MAP / "klachten" / "wachtrij.json"
    wachtrij = json.loads(rij.read_text(encoding="utf-8")) if rij.exists() else []
    return {"bijgewerkt": datetime.now(timezone.utc).isoformat(timespec="seconds"), "klachten": klachten(), "berichten": berichten(),
            "lessen": lessen(), "klaar_om_te_plaatsen": sum(r["status"] in ("open", "gemeld") for r in wachtrij),
            "antwoord_gekregen": sum(r["status"] in ("antwoord", "aangemeld") for r in wachtrij)}


def klacht(a):
    if a.onderwerp not in ONDERWERPEN:
        print("onbekend onderwerp, kies uit: " + ", ".join(ONDERWERPEN), file=sys.stderr)
        return 1
    pad = MAP / "klachten" / "onderwerpen.jsonl"
    if a.url and any(r.get("url") == a.url and r["onderwerp"] == a.onderwerp for r in _regels(pad)):
        print("staat er al")
        return 0
    pad.parent.mkdir(parents=True, exist_ok=True)
    with pad.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"datum": a.datum or f"{datetime.now():%Y-%m-%d}", "onderwerp": a.onderwerp, "over": a.over, "waar": a.waar,
                            "wat": a.wat[:200], "url": a.url}, ensure_ascii=False) + "\n")
    print("genoteerd")
    return 0


def bewaar(data):
    sys.path.insert(0, str(ROOT))
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    from backend.database import get_admin_db
    get_admin_db().table("leadgen_opslag").upsert({"naam": "social_log", "inhoud": data}, on_conflict="naam").execute()


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--droog", action="store_true")
    s = p.add_subparsers(dest="wat_doen")
    s.add_parser("onderwerpen")
    k = s.add_parser("klacht")
    for n in ("onderwerp", "over", "waar", "wat"):
        k.add_argument("--" + n, required=True)
    for n in ("datum", "url"):
        k.add_argument("--" + n, default="")
    a = p.parse_args(argv)
    if a.wat_doen == "onderwerpen":
        print("\n".join(f"{c}: {n}" for c, (n, _, _) in ONDERWERPEN.items()))
        return 0
    if a.wat_doen == "klacht":
        return klacht(a)
    data = overzicht()
    if not a.droog:
        bewaar(data)
    print(json.dumps({"klachten": sum(x["aantal"] for x in data["klachten"]), "berichten": len(data["berichten"]), "lessen": len(data["lessen"]), "bewaard": not a.droog}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
