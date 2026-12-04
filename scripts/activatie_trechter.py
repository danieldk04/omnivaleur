#!/usr/bin/env python3
"""Activatietrechter: hoeveel nieuwe aanmeldingen komen waar vast te zitten (alleen lezen).

Aanleiding (03-12-2026, groeionderzoek): van de laatste 4 aanmeldingen had niemand een
artikel geplaatst en de helft de extensie niet geïnstalleerd. Vier is te klein om iets te
bewijzen, dus dit script meet het over een langere periode en elke dag opnieuw.

Stappen, in volgorde (elke stap telt alleen mee als de vorige gehaald is):
  1 aangemeld          account bestaat (eigen domeinen tellen nooit mee)
  2 bevestigd          e-mailadres bevestigd, dus kan inloggen
  3 extensie           de extensie heeft zich minstens één keer gemeld (extension_heartbeat)
  4 artikel            minstens één artikel in de voorraad (ingelezen of zelf gemaakt)
  5 eerste plaatsing   minstens één plaatsopdracht (create) met status done
  6 betalend           een Stripe-abonnement met betaalmethode

"Kanaal gekoppeld" staat er bewust niet tussen: Marktplaats en Vinted werken via de
eigen ingelogde browser en laten geen rij in platform_credentials achter, dus die telling
zou een gat tonen dat er niet is. De kolom `koppelingen` toont alleen wat er is.

    python3.13 scripts/activatie_trechter.py                 # laatste 30 dagen
    python3.13 scripts/activatie_trechter.py --dagen 90
    python3.13 scripts/activatie_trechter.py --json
    python3.13 scripts/activatie_trechter.py --wekelijks     # ook per aanmeldweek
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

STAPPEN = [
    ("aangemeld", "Aangemeld"),
    ("bevestigd", "E-mail bevestigd"),
    ("extensie", "Extensie gemeld"),
    ("artikel", "Eerste artikel in voorraad"),
    ("geplaatst", "Eerste plaatsing gelukt"),
    ("betalend", "Betalend"),
]

# De laatste stap die iemand haalde bepaalt welk mailtje hij krijgt
# (docs/routines/onboarding-nieuwe-klanten.md, "Mail per laatste voltooide stap").
MAIL_BIJ_STAP = {
    "aangemeld": "bevestiging",
    "bevestigd": "extensie",
    "extensie": "voorraad",
    "artikel": "eerste_plaatsing",
    "geplaatst": "tweede_kanaal_of_meer",
    "betalend": None,
}


def _gehaald(p: dict) -> dict[str, bool]:
    """Welke stappen één profiel (uit nieuwe_klanten.profiel) gehaald heeft, ongeacht volgorde."""
    abo = p.get("abonnement") or {}
    return {
        "aangemeld": True,
        "bevestigd": bool(p.get("bevestigd", True)),
        "extensie": bool((p.get("extensie") or {}).get("laatst")),
        "artikel": (p.get("voorraad") or {}).get("aantal", 0) > 0,
        "geplaatst": bool(p.get("eerste_gelukt")),
        "betalend": bool(abo.get("kaart")),
    }


def laatste_stap(p: dict) -> str:
    """Hoogste stap waarvoor ook alle stappen daarvoor gehaald zijn."""
    h, laatste = _gehaald(p), "aangemeld"
    for sleutel, _ in STAPPEN:
        if not h[sleutel]:
            break
        laatste = sleutel
    return laatste


def trechter(profielen: list[dict]) -> list[dict]:
    """Per stap: hoeveel, percentage van het begin, en percentage van de vorige stap."""
    tellers = Counter()
    for p in profielen:
        h = _gehaald(p)
        for sleutel, _ in STAPPEN:
            if not h[sleutel]:
                break
            tellers[sleutel] += 1
    totaal = tellers["aangemeld"]
    uit, vorige = [], None
    for sleutel, naam in STAPPEN:
        n = tellers[sleutel]
        uit.append({
            "stap": sleutel, "naam": naam, "aantal": n,
            "van_begin": round(100 * n / totaal) if totaal else None,
            "van_vorige": round(100 * n / vorige) if vorige else None,
        })
        vorige = n
    return uit


def tempo(profielen: list[dict]) -> dict:
    """Mediaan aantal uren van aanmelding tot eerste artikel en tot eerste geslaagde plaatsing."""
    tot_artikel, tot_plaatsing = [], []
    for p in profielen:
        start = p.get("aangemeld")
        if not start:
            continue
        eerste = (p.get("voorraad") or {}).get("eerste")
        if eerste and eerste >= start:
            tot_artikel.append((eerste - start).total_seconds() / 3600)
        gelukt = list((p.get("eerste_gelukt") or {}).values())
        if gelukt and min(gelukt) >= start:
            tot_plaatsing.append((min(gelukt) - start).total_seconds() / 3600)

    def med(x):
        return round(statistics.median(x), 1) if x else None
    return {"uren_tot_artikel_mediaan": med(tot_artikel), "n_artikel": len(tot_artikel),
            "uren_tot_plaatsing_mediaan": med(tot_plaatsing), "n_plaatsing": len(tot_plaatsing)}


def per_week(profielen: list[dict]) -> dict[str, list[dict]]:
    groepen: dict[str, list[dict]] = defaultdict(list)
    for p in profielen:
        if p.get("aangemeld"):
            jaar, week, _ = p["aangemeld"].isocalendar()
            groepen[f"{jaar}-W{week:02d}"].append(p)
    return {w: trechter(ps) for w, ps in sorted(groepen.items())}


def tekst(profielen: list[dict], dagen: int, wekelijks: bool = False) -> str:
    n = len(profielen)
    regels = [f"Activatietrechter, aanmeldingen van de laatste {dagen} dagen (n = {n})."]
    if n < 20:
        regels.append(f"LET OP: n = {n} is te klein voor een conclusie; zie percentages als richting, niet als bewijs.")
    regels.append("")
    for r in trechter(profielen):
        vorige = f", {r['van_vorige']}% van de vorige stap" if r["van_vorige"] is not None and r["stap"] != "aangemeld" else ""
        begin = f"{r['van_begin']}%" if r["van_begin"] is not None else "-"
        regels.append(f"  {r['naam']:<30} {r['aantal']:>4}  ({begin} van het begin{vorige})")
    t = tempo(profielen)
    regels += ["", f"Mediaan tot eerste artikel: {t['uren_tot_artikel_mediaan']} uur (n={t['n_artikel']}); "
                   f"tot eerste geslaagde plaatsing: {t['uren_tot_plaatsing_mediaan']} uur (n={t['n_plaatsing']})."]
    hangen = Counter(laatste_stap(p) for p in profielen)
    regels += ["", "Waar blijven ze hangen (laatste gehaalde stap, dus wat het mailtje moet oplossen):"]
    for sleutel, naam in STAPPEN[:-1]:
        regels.append(f"  na '{naam}': {hangen.get(sleutel, 0)}")
    if wekelijks:
        regels += ["", "Per aanmeldweek (aangemeld > extensie > artikel > geplaatst > betalend):"]
        for week, tr in per_week(profielen).items():
            cijfers = " > ".join(str(r["aantal"]) for r in tr if r["stap"] != "bevestigd")
            regels.append(f"  {week}: {cijfers}")
    regels += ["", "Per klant (nieuwste eerst):"]
    for p in sorted(profielen, key=lambda x: x.get("aangemeld") or datetime.min.replace(tzinfo=timezone.utc), reverse=True):
        regels.append(f"  {p['user_id'][:8]}  {p['aangemeld']:%d-%m %H:%M}  laatste stap: {laatste_stap(p):<10}  "
                      f"mailtje: {MAIL_BIJ_STAP[laatste_stap(p)] or 'geen'}  "
                      f"koppelingen: {', '.join(p.get('koppelingen') or []) or '-'}")
    return "\n".join(regels)


def main() -> None:
    import mail_analyse as A
    import nieuwe_klanten as N

    A._omgeving_uit_env_bestand()
    ap = argparse.ArgumentParser(description="Activatietrechter van nieuwe aanmeldingen (alleen lezen).")
    ap.add_argument("--dagen", type=int, default=30)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--wekelijks", action="store_true")
    args = ap.parse_args()

    sys.path.insert(0, str(N.REPO))
    from backend.database import get_admin_db, get_db
    nu = datetime.now(timezone.utc)
    alle = N.accounts(get_admin_db())
    uids = N.nieuwe(alle, args.dagen, nu)
    db = get_db()
    profielen = [N.profiel(db, uid, alle[uid], nu) for uid in uids]
    if args.json:
        print(json.dumps({"dagen": args.dagen, "n": len(profielen), "trechter": trechter(profielen),
                          "tempo": tempo(profielen)}, ensure_ascii=False, indent=1))
        return
    print(tekst(profielen, args.dagen, args.wekelijks))


if __name__ == "__main__":
    main()
