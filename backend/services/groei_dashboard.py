"""Het groeischerm op /beheer (Daniel, 22-12-2026): één scherm, gericht op strategische groei.

Pure berekeningen op de gegevens die `week_dashboard.bouw_week` al ophaalt. Twee bestanden
in `backend/content/` sturen het scherm en worden door Claude bijgehouden:
`experimenten.json` (wat we wijzigden) en `marktradar.json` (concurrenten en succesverhalen).
`groei_instellingen.json` bevat kosten en doelen uit het strategiedocument.
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from backend.services import geld_historie
from backend.services.week_dashboard import grens_ts, kanaal_naam, telt_mee_op, ts_van, week_van

# Ophogen als een cijfer bewust anders berekend wordt; anders meldt de zelfcontrole dat de
# geschiedenis veranderd is.
REKENWIJZE = 2
CONTENT = Path(__file__).resolve().parent.parent / "content"
ACTIEF_DAGEN = 2       # zelf iets gedaan op minstens zoveel dagen in de week
GEACTIVEERD_ARTIKELEN = 30
GROOT_ARTIKELEN = 100  # wie er zoveel inleest, betaalt meestal (14 van 25, daaronder 3 van 81; 23-12-2026)
PLANNEN = {999: "Light", 1999: "Pro", 2999: "Plus", 4900: "Ultra"}
EXPERIMENT_METRIEKEN = {
    "aanmeldingen": "Aanmeldingen per week", "geactiveerd_pct": "Geactiveerd (%)",
    "betalers": "Betalers erbij per week", "reactie_pct": "Reactie op koude mail (%)",
    "bezoek": "Bezoek per week", "actief": "Actieve klanten",
    "groot": "Aanmeldingen met 100+ artikelen", "google_klikken": "Klikken uit Google",
    "plaatsingen": "Advertenties geplaatst", "verkopen": "Verkopen van klanten",
}


# Waar een percentage over gaat: nodig om te zien of een verschil toeval kan zijn.
NOEMER = {"geactiveerd_pct": "aanmeldingen", "reactie_pct": "leads"}


def lees(naam: str, standaard):
    try:
        return json.loads((CONTENT / naam).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return standaard


def activiteit(oud: dict | None, jobs: list[dict] | None) -> dict:
    """Per klant de dagen (sinds 1970) waarop hij zelf iets plaatste of weghaalde ("eigen") en
    waarop een verkoop vanzelf is verwerkt ("verkocht"). Klein genoeg om voor altijd te bewaren:
    zo blijft de geschiedenis staan, ook als oude klussen niet meer opgehaald worden. Verlengen
    en verversen lopen vanzelf en tellen daarom niet."""
    uit = {u: {k: set(d.get(k) or []) for k in ("eigen", "verkocht")} for u, d in (oud or {}).items()}
    for j in jobs or []:
        ts, uid = ts_van(j.get("done_at")), j.get("user_id")
        if not ts or not uid or j.get("action") not in ("create", "delete"):
            continue
        soort = "verkocht" if j["action"] == "delete" and j.get("reden") == "elders_verkocht" else "eigen"
        uit.setdefault(uid, {"eigen": set(), "verkocht": set()})[soort].add(int(ts // 86400))
    return {u: {k: sorted(d[k]) for k in d} for u, d in uit.items()}


def _is_actief(dagen: dict | None, begin: int, eind: int) -> bool:
    """Actief = op minstens twee dagen zelf bezig, of een verkoop automatisch verwerkt."""
    if not dagen:
        return False
    return (any(begin <= d < eind for d in dagen["verkocht"])
            or sum(begin <= d < eind for d in dagen["eigen"]) >= ACTIEF_DAGEN)


def actief_per_week(act: dict, maandagen: list[date]) -> list[int]:
    begin = [int(grens_ts(m) // 86400) for m in maandagen]
    return [sum(_is_actief(d, b, b + 7) for d in act.values()) for b in begin]


def artikelen_binnen_7_dagen(gebruikers: list[dict], items: list[dict]) -> Counter:
    start = {u["id"]: u["aangemeld"] for u in gebruikers if u.get("aangemeld")}
    uit: Counter = Counter()
    for it in items:
        s, t = start.get(it.get("user_id")), ts_van(it.get("created_at"))
        if s and t and t <= s + 7 * 86400:
            uit[it["user_id"]] += 1
    return uit


def winst_per_maand(mrr: float | None, betalers: int | None, inst: dict, dag: date | None = None) -> float | None:
    """Winst = omzet zonder btw, min Stripe-kosten, min vaste kosten. De MRR is al zonder btw
    (Pro kost 19,99 exclusief); Stripe rekent zijn deel over het bedrag met btw."""
    kosten = geld_historie.kosten_op(inst, dag or date.today())
    if mrr is None or kosten is None:
        return None
    stripe = mrr * (1 + inst.get("btw", 0.21)) * inst.get("stripe_pct", 0.014) + (betalers or 0) * inst.get("stripe_vast", 0.35)
    return round(mrr - stripe - kosten, 2)


def mijlpaal(inst: dict, vandaag: date) -> dict | None:
    for d in inst.get("doelen", []):
        if date.fromisoformat(d["datum"]) >= vandaag:
            return d
    return (inst.get("doelen") or [None])[-1]


def trechter(gebruikers: list[dict], artikelen7: Counter, eerste: dict | None, klant_van_user: dict,
             subs: list[dict] | None, bezoek: dict[int, int] | None, van: float, tot: float, nu: float) -> dict:
    """Alle aanmeldingen tussen `van` en `tot`, gevolgd tot nu."""
    groep = [u for u in gebruikers if u.get("aangemeld") and van <= u["aangemeld"] < tot]
    stappen = {"bezoek": None, "aanmelding": len(groep),
               "geactiveerd": sum(1 for u in groep if artikelen7.get(u["id"], 0) >= GEACTIVEERD_ARTIKELEN),
               "betaalt": None, "blijft": None, "blijft_basis": None}
    if bezoek is not None:
        stappen["bezoek"] = sum(v for ts, v in bezoek.items() if van <= ts < tot)
    if eerste is not None and subs is not None:
        betaald = [(klant_van_user.get(u["id"]), eerste.get(klant_van_user.get(u["id"]))) for u in groep]
        betaald = [(k, t) for k, t in betaald if t]
        stappen["betaalt"] = len(betaald)
        stappen["betaalt_van_geactiveerd"] = sum(
            1 for u in groep if artikelen7.get(u["id"], 0) >= GEACTIVEERD_ARTIKELEN and eerste.get(klant_van_user.get(u["id"])))
        oud = [(k, t) for k, t in betaald if t <= nu - 30 * 86400]
        stappen["blijft_basis"] = len(oud)
        stappen["blijft"] = sum(1 for k, _ in oud
                                if any(s["klant"] == k and telt_mee_op(s, eerste, nu) for s in subs))
    return stappen


def strandt(gebruikers: list[dict], artikelen7: Counter, extensie: set | None, apparaat_oud: dict | None,
            van: float, tot: float) -> dict | None:
    """Waar aanmeldingen blijven steken voor ze 30 artikelen hebben, en of ze zich op een
    telefoon aanmeldden: daar kan de extensie niet op (24-12-2026). De vier stappen tellen
    samen op tot het aantal aanmeldingen."""
    if extensie is None:
        return None
    uit = {"geen_extensie": 0, "niets": 0, "klein": 0, "groot": 0,
           "apparaat": {a: {"n": 0, "extensie": 0} for a in ("telefoon", "computer", "onbekend")}}
    for u in gebruikers:
        if not (u.get("aangemeld") and van <= u["aangemeld"] < tot):
            continue
        n, heeft = artikelen7.get(u["id"], 0), u["id"] in extensie
        uit["groot" if n >= GEACTIVEERD_ARTIKELEN else "klein" if n else "niets" if heeft else "geen_extensie"] += 1
        a = uit["apparaat"].get(u.get("apparaat") or (apparaat_oud or {}).get(u["id"])) or uit["apparaat"]["onbekend"]
        a["n"] += 1
        a["extensie"] += heeft
    return uit


def nieuwe_klanten(gebruikers: list[dict], items: list[dict], jobs: list[dict], eerste: dict | None,
                   klant_van_user: dict, door_mail: set, verwijzingen: dict, nu: float,
                   dagen: int = 14) -> list[dict]:
    """Per nieuwe klant: hoe ver, waar vandaan, laatst bezig en waar het naartoe neigt."""
    aantal = Counter(i.get("user_id") for i in items)
    geplaatst: Counter = Counter()
    laatst: dict[str, float] = {}
    for j in jobs:
        uid, ts = j.get("user_id"), ts_van(j.get("done_at"))
        if not uid or not ts:
            continue
        laatst[uid] = max(laatst.get(uid, 0), ts)
        if j.get("action") == "create":
            geplaatst[uid] += 1
    uit = []
    for u in gebruikers:
        mail = (u.get("email") or "").lower()
        if not u.get("aangemeld") or u["aangemeld"] < nu - dagen * 86400:
            continue
        uid = u["id"]
        betaalt = bool(eerste and eerste.get(klant_van_user.get(uid)))
        n, g = aantal.get(uid, 0), geplaatst.get(uid, 0)
        stap = 4 if betaalt else 3 if g else 2 if n else 1 if u.get("bevestigd") else 0
        stil = (nu - laatst.get(uid, u["aangemeld"])) / 86400
        leeftijd = (nu - u["aangemeld"]) / 86400
        if betaalt:
            neigt, reden = "betaalt", "eerste betaling binnen"
        elif stap == 3 and n >= GEACTIVEERD_ARTIKELEN and stil <= 3:
            neigt, reden = "warm", f"{n} artikelen en deze dagen bezig"
        elif (stap < 2 and leeftijd > 2) or (stap >= 2 and stil > 4):
            neigt, reden = "haakt af", ("nog niets ingelezen" if stap < 2 else f"{int(stil)} dagen stil")
        else:
            neigt, reden = "twijfelt", ("net binnen" if leeftijd <= 2 else "nog weinig gedaan")
        bron = "Creator of vriend" if (verwijzingen.get(uid) or {}).get("code") else kanaal_naam(u, door_mail) or "Onbekend"
        uit.append({"email": u.get("email"), "stap": stap, "artikelen": n, "geplaatst": g,
                    "bron": bron, "eerste_pagina": (u.get("herkomst") or {}).get("pad"),
                    "neigt": neigt, "reden": reden, "dagen": int(leeftijd),
                    "laatst_actief": int(stil) if uid in laatst else None})
    uit.sort(key=lambda k: k["dagen"])
    return uit[:25]


def per_plan(subs: list[dict] | None) -> list[dict] | None:
    if subs is None:
        return None
    tel: dict[str, list] = defaultdict(lambda: [0, 0.0])
    for s in subs:
        if s.get("status") != "active":
            continue
        cent = s.get("maand_cent") or 0
        lijst = s.get("lijst_cent") or cent     # 99 en hoger per jaar: terug naar per maand
        lijst = lijst / (10 if lijst >= 9900 else 1)
        naam = min(PLANNEN.items(), key=lambda p: abs(p[0] - lijst))[1]
        tel[naam][0] += 1
        tel[naam][1] += cent / 100
    return [{"plan": p, "klanten": tel[p][0], "mrr": round(tel[p][1], 2)} for p in PLANNEN.values() if p in tel]


def behoud(gebruikers: list[dict], act: dict, subs: list[dict] | None, eerste: dict | None,
           klant_van_user: dict, venster_start: float, nu: float) -> list[dict]:
    """Per aanmeldmaand: hoeveel zijn in week 1, 4 en 8 nog actief, en betalen er dan nog.
    Alleen wie die week al helemaal achter de rug heeft telt mee. Actief is dezelfde regel als
    bovenaan het scherm."""
    maanden: dict[str, list[dict]] = defaultdict(list)
    for u in gebruikers:
        t = u.get("aangemeld")
        if t and t >= venster_start:
            maanden[datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m")].append(u)
    uit = []
    for maand, groep in sorted(maanden.items())[-12:]:
        rij = {"maand": maand, "aanmeldingen": len(groep), "weken": {}}
        for w in (1, 4, 8):
            rijp = [u for u in groep if u["aangemeld"] + w * 7 * 86400 <= nu]
            actief = betaalt = 0
            for u in rijp:
                begin, eind = u["aangemeld"] + (w - 1) * 7 * 86400, u["aangemeld"] + w * 7 * 86400
                actief += _is_actief(act.get(u["id"]), int(begin // 86400), int(eind // 86400))
                klant = klant_van_user.get(u["id"])
                if subs is not None and eerste is not None and klant:
                    betaalt += any(s.get("klant") == klant and telt_mee_op(s, eerste, eind) for s in subs)
            rij["weken"][str(w)] = ({"van": len(rijp), "actief": actief,
                                     "betaalt": betaalt if subs is not None else None}
                                    if rijp and act is not None else None)
        uit.append(rij)
    return uit


def mrr_nu(subs: list[dict]) -> dict[str, int]:
    """Maandbedrag (cent) per Stripe-klant die nu actief is."""
    uit: dict[str, int] = defaultdict(int)
    for s in subs or []:
        if s.get("status") == "active" and s.get("klant"):
            uit[s["klant"]] += s.get("maand_cent") or 0
    return dict(uit)


def mrr_per_klant(subs: list[dict], eerste: dict, maandag: date, standen: dict, nu: float) -> dict[str, float]:
    """Maandbedrag (cent) per klant aan het eind van die week. De lopende week is wat Stripe nu
    actief noemt. Oudere weken: de stand die we toen bewaarden, anders de laatste factuur."""
    eind = grens_ts(maandag) + 7 * 86400 - 1
    if eind >= nu:
        return mrr_nu(subs)
    bewaard = standen.get(maandag.isoformat()) or {}
    uit: dict[str, float] = defaultdict(float)
    for s in subs:
        if s.get("klant") and telt_mee_op(s, eerste, eind):
            uit[s["klant"]] += geld_historie.bedrag_op(s, eind)
    return {k: bewaard.get(k, v) for k, v in uit.items()}


def mrr_opbouw(subs: list[dict], eerste: dict, maandagen: list[date], standen: dict, nu: float) -> list[dict]:
    """Per week: MRR erbij (nieuwe klanten), eraf (vertrokken), en het verschil bij blijvers."""
    uit = []
    voor = mrr_per_klant(subs, eerste, maandagen[0] - timedelta(days=7), standen, nu)
    for m in maandagen:
        na = mrr_per_klant(subs, eerste, m, standen, nu)
        verschil = [na[k] - voor[k] for k in voor.keys() & na.keys()]
        som = lambda xs: round(sum(xs) / 100, 2)   # noqa: E731
        uit.append({"week": m.isoformat(), "nieuw": som(na[k] for k in na.keys() - voor.keys()),
                    "weg": som(voor[k] for k in voor.keys() - na.keys()),
                    "upgrade": som(v for v in verschil if v > 0), "downgrade": som(-v for v in verschil if v < 0)})
        voor = na
    return uit


def bezoek_per_week(bezoek: dict[float, int] | None, maandagen: list[date]) -> list[int | None]:
    """Weken van voor de eerste meting zijn onbekend, niet nul."""
    if not bezoek:
        return [None] * len(maandagen)
    eerste = min(bezoek)
    return [None if grens_ts(m) + 7 * 86400 <= eerste else
            sum(v for ts, v in bezoek.items() if week_van(ts, maandagen) == i) for i, m in enumerate(maandagen)]


def bouw(*, maandagen, gebruikers, items, jobs, subs, eerste, klant_van_user, verwijzingen,
         door_mail, tabel, bezoek_per_dag, mrr_standen=None, act_oud=None, geld=None,
         extensie=None, apparaat_oud=None) -> dict:
    """Alles wat het groeischerm nodig heeft. Onbekende bronnen blijven None, nooit 0."""
    inst = lees("groei_instellingen.json", {})
    nu = datetime.now(timezone.utc).timestamp()
    n = len(maandagen)
    gebruikers, items = gebruikers or [], items or []
    artikelen7 = artikelen_binnen_7_dagen(gebruikers, items)
    act = activiteit(act_oud, jobs) if jobs is not None else None
    bezoek = None
    if bezoek_per_dag:
        bezoek = {datetime.fromisoformat(d).replace(tzinfo=timezone.utc).timestamp(): v
                  for d, v in ((f"{k[:4]}-{k[4:6]}-{k[6:]}" if len(k) == 8 else k, v)
                               for k, v in bezoek_per_dag.items())}

    stand_nu = mrr_nu(subs) if subs is not None else None
    betalers, mrr = [None] * n, [None] * n
    if subs is not None and eerste is not None:
        per_klant = [mrr_per_klant(subs, eerste, m, mrr_standen or {}, nu) for m in maandagen]
        betalers = [len(p) for p in per_klant]
        mrr = [round(sum(p.values()) / 100, 2) for p in per_klant]
    geactiveerd = [None] * n
    groot = [0] * n if items else [None] * n
    for i, m in enumerate(maandagen):
        groep = [u for u in gebruikers if week_van(u.get("aangemeld"), maandagen) == i]
        if items:
            groot[i] = sum(artikelen7.get(u["id"], 0) >= GROOT_ARTIKELEN for u in groep)
        if groep:
            geactiveerd[i] = round(100 * sum(artikelen7.get(u["id"], 0) >= GEACTIVEERD_ARTIKELEN for u in groep) / len(groep), 1)
    reeksen = {
        "aanmeldingen": tabel.get("signups") or [None] * n,
        "betalers": betalers,
        "mrr": mrr,
        "winst": [winst_per_maand(mrr[i], betalers[i], inst, m + timedelta(days=6)) for i, m in enumerate(maandagen)],
        "actief": actief_per_week(act, maandagen) if act is not None else [None] * n,
        "groot": groot,
        "geactiveerd_pct": geactiveerd,
        "bezoek": bezoek_per_week(bezoek, maandagen),
        **{k: tabel.get(k) or [None] * n for k in ("reactie_pct", "plaatsingen", "verkopen", "leads", "google_klikken")},
    }
    nu_8 = nu - 56 * 86400
    return {
        "behoud": behoud(gebruikers, act, subs, eerste, klant_van_user or {}, grens_ts(maandagen[0]), nu),
        "mrr_opbouw": (mrr_opbouw(subs, eerste, maandagen, mrr_standen or {}, nu)
                       if subs is not None and eerste is not None else None),
        "mrr_stand_nu": stand_nu,
        "activiteit": act,
        "geld": geld,
        "tijd": datetime.now(timezone.utc).isoformat(),
        "rekenwijze": REKENWIJZE,
        "weken": [m.isoformat() for m in maandagen],
        "reeksen": reeksen,
        "doel": mijlpaal(inst, date.today()),
        "einddoel": inst.get("einddoel"),
        "kosten": geld_historie.kosten_op(inst, date.today()),
        "kosten_peildatum": inst.get("kosten_peildatum"),
        "trechter": {
            "nu": trechter(gebruikers, artikelen7, eerste, klant_van_user, subs, bezoek, nu_8, nu, nu),
            "eerder": trechter(gebruikers, artikelen7, eerste, klant_van_user, subs, bezoek,
                               nu_8 - 56 * 86400, nu_8, nu),
        },
        "strandt": {"nu": strandt(gebruikers, artikelen7, extensie, apparaat_oud, nu_8, nu),
                    "eerder": strandt(gebruikers, artikelen7, extensie, apparaat_oud, nu_8 - 56 * 86400, nu_8)},
        "klanten": nieuwe_klanten(gebruikers, items, jobs or [], eerste, klant_van_user,
                                  door_mail, verwijzingen, nu),
        "plannen": per_plan(subs),
    }


def _binnen_toeval(voor: list, na: list) -> bool:
    """Kleine aantallen schommelen vanzelf: 4 of 6 aanmeldingen per week zegt nog niets."""
    spreiding = (sum(voor) / len(voor) ** 2 + sum(na) / len(na) ** 2) ** 0.5
    return abs(sum(na) / len(na) - sum(voor) / len(voor)) < 1.96 * spreiding


def _pct_binnen_toeval(uit: dict, groep_voor: list, groep_na: list) -> bool:
    a, b = sum(groep_voor), sum(groep_na)
    p = (uit["voor"] * a + uit["na"] * b) / (a + b) / 100
    return abs(uit["na"] - uit["voor"]) < 196 * (max(p * (1 - p), 0) * (1 / a + 1 / b)) ** 0.5


def effect(exp: dict, weken: list[str], reeksen: dict) -> dict:
    """Gemiddelde van tot vier volle weken voor de wijziging tegen de volle weken erna."""
    metriek = exp.get("metriek", "")
    reeks = reeksen.get(metriek) or []
    if metriek == "betalers":
        # Een stand loopt vanzelf op; wat telt is hoeveel er per week bij kwam.
        reeks = [None] + [None if a is None or b is None else b - a for a, b in zip(reeks, reeks[1:])]
    noemer = reeksen.get(NOEMER.get(metriek, "")) or []
    try:
        dag = date.fromisoformat(exp["datum"])
    except (KeyError, ValueError):
        return {"status": "onbekend"}
    if dag > date.today():
        return {"status": "gepland", "voor": None, "na": None, "weken_na": 0}
    voor, na = [], []
    for i, w in enumerate(weken[:-1]):   # de lopende week telt niet mee
        start = date.fromisoformat(w)
        if i >= len(reeks) or reeks[i] is None:
            continue
        punt = (reeks[i], noemer[i] if i < len(noemer) and noemer[i] else 0)
        if start + timedelta(days=6) < dag:
            voor.append(punt)
        elif start > dag:
            na.append(punt)
    voor, na = voor[-4:], na[:4]
    (voor, groep_voor), (na, groep_na) = (([p for p, _ in x], [g for _, g in x]) for x in (voor, na))
    # Percentages wegen mee naar de grootte van de week: 1 van 2 is geen 50 procent van alles.
    gem = lambda x, g: sum(a * b for a, b in zip(x, g)) / sum(g) if noemer and sum(g) else sum(x) / len(x)   # noqa: E731
    uit = {"voor": round(gem(voor, groep_voor), 1) if voor else None,
           "na": round(gem(na, groep_na), 1) if na else None, "weken_na": len(na)}
    if not voor and na:
        uit["status"] = "geen cijfers van ervoor"
    elif not voor or len(na) < 2:
        uit["status"] = "te vroeg"
    elif noemer and min(sum(groep_voor), sum(groep_na)) < 10 or not metriek.endswith("_pct") and sum(map(abs, voor + na)) < 20:
        uit["status"] = "te weinig data"
    elif _pct_binnen_toeval(uit, groep_voor, groep_na) if noemer else not metriek.endswith("_pct") and _binnen_toeval(voor, na):
        uit["status"] = "geen duidelijk verschil"
    else:
        verschil = uit["na"] - uit["voor"]
        uit["status"] = "gelijk" if abs(verschil) < max(0.05 * abs(uit["voor"]), 0.1) else (
            "beter" if verschil > 0 else "slechter")
    return uit


def experimenten(data: dict, extra: list[dict] | None) -> list[dict]:
    alles = lees("experimenten.json", []) + (extra or [])
    uit = [{**e, "metriek_naam": EXPERIMENT_METRIEKEN.get(e.get("metriek"), e.get("metriek")),
            "effect": effect(e, data.get("weken") or [], data.get("reeksen") or {})} for e in alles]
    uit.sort(key=lambda e: e.get("datum") or "", reverse=True)
    return uit[:80]
