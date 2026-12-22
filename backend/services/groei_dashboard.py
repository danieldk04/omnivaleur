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

from backend.services import herkomst
from backend.services.week_dashboard import grens_ts, telt_mee_op, ts_van, week_van

CONTENT = Path(__file__).resolve().parent.parent / "content"
ACTIEF_DAGEN = 2       # zelf iets gedaan op minstens zoveel dagen in de week
GEACTIVEERD_ARTIKELEN = 30
PLANNEN = {999: "Light", 1999: "Pro", 2999: "Plus", 4900: "Ultra"}
EXPERIMENT_METRIEKEN = {
    "aanmeldingen": "Aanmeldingen per week", "geactiveerd_pct": "Geactiveerd (%)",
    "betalers": "Betalers", "reactie_pct": "Reactie op koude mail (%)",
    "bezoek": "Bezoek per week", "actief": "Actieve klanten",
}


def lees(naam: str, standaard):
    try:
        return json.loads((CONTENT / naam).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return standaard


def actief_per_week(jobs: list[dict], maandagen: list[date]) -> list[int]:
    """Actief = in die week op minstens twee dagen zelf geplaatst of verwijderd, of een verkoop
    automatisch verwerkt. Verlengen en verversen lopen vanzelf en tellen daarom niet."""
    dagen = [defaultdict(set) for _ in maandagen]
    verwerkt = [set() for _ in maandagen]
    for j in jobs:
        ts = ts_van(j.get("done_at"))
        i = week_van(ts, maandagen)
        uid = j.get("user_id")
        if i is None or not uid or j.get("action") not in ("create", "delete"):
            continue
        if j.get("action") == "delete" and j.get("reden") == "elders_verkocht":
            verwerkt[i].add(uid)
        else:
            dagen[i][uid].add(int(ts // 86400))
    return [len(verwerkt[i] | {u for u, d in dagen[i].items() if len(d) >= ACTIEF_DAGEN})
            for i in range(len(maandagen))]


def artikelen_binnen_7_dagen(gebruikers: list[dict], items: list[dict]) -> Counter:
    start = {u["id"]: u["aangemeld"] for u in gebruikers if u.get("aangemeld")}
    uit: Counter = Counter()
    for it in items:
        s, t = start.get(it.get("user_id")), ts_van(it.get("created_at"))
        if s and t and t <= s + 7 * 86400:
            uit[it["user_id"]] += 1
    return uit


def winst_per_maand(mrr: float | None, betalers: int | None, inst: dict) -> float | None:
    """Winst = omzet zonder btw, min Stripe-kosten, min vaste kosten (strategiedocument)."""
    if mrr is None:
        return None
    stripe = mrr * inst.get("stripe_pct", 0.015) + (betalers or 0) * inst.get("stripe_vast", 0.25)
    return round(mrr / (1 + inst.get("btw", 0.21)) - stripe - inst.get("kosten_per_maand", 0), 2)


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
        oud = [(k, t) for k, t in betaald if t <= nu - 30 * 86400]
        stappen["blijft_basis"] = len(oud)
        stappen["blijft"] = sum(1 for k, _ in oud
                                if any(s["klant"] == k and telt_mee_op(s, eerste, nu) for s in subs))
    return stappen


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
        if (not u.get("aangemeld") or u["aangemeld"] < nu - dagen * 86400
                or mail.endswith(("@omnivaleur.com", "@omnivaleur.nl", "@revaleur.com"))):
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
        if (verwijzingen.get(uid) or {}).get("code"):
            bron = "Creator of vriend"
        elif u.get("bron"):
            bron = u["bron"].capitalize()
        elif mail in door_mail:
            bron = "Koude mail"
        else:
            bron = herkomst.kanaal_van(u.get("herkomst")) or "Onbekend"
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
        naam = min(PLANNEN.items(), key=lambda p: abs(p[0] - cent))[1]
        tel[naam][0] += 1
        tel[naam][1] += cent / 100
    return [{"plan": p, "klanten": tel[p][0], "mrr": round(tel[p][1], 2)} for p in PLANNEN.values() if p in tel]


def behoud(gebruikers: list[dict], jobs: list[dict], subs: list[dict] | None, eerste: dict | None,
           klant_van_user: dict, venster_start: float, nu: float) -> list[dict]:
    """Per aanmeldmaand: hoeveel zijn in week 1, 4 en 8 nog actief, en betalen er dan nog.
    Alleen wie die week al helemaal achter de rug heeft telt mee. Actief is dezelfde regel als
    bovenaan het scherm. Aanmeldingen van vóór het venster van de klussen tellen niet."""
    klussen: dict[str, list[tuple[float, bool]]] = defaultdict(list)
    for j in jobs or []:
        ts = ts_van(j.get("done_at"))
        if ts and j.get("user_id") and j.get("action") in ("create", "delete"):
            klussen[j["user_id"]].append((ts, j.get("action") == "delete" and j.get("reden") == "elders_verkocht"))
    maanden: dict[str, list[dict]] = defaultdict(list)
    for u in gebruikers:
        t = u.get("aangemeld")
        if t and t >= venster_start:
            maanden[datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m")].append(u)
    uit = []
    for maand, groep in sorted(maanden.items())[-4:]:
        rij = {"maand": maand, "aanmeldingen": len(groep), "weken": {}}
        for w in (1, 4, 8):
            rijp = [u for u in groep if u["aangemeld"] + w * 7 * 86400 <= nu]
            actief = betaalt = 0
            for u in rijp:
                begin, eind = u["aangemeld"] + (w - 1) * 7 * 86400, u["aangemeld"] + w * 7 * 86400
                eigen = [(t, v) for t, v in klussen.get(u["id"], []) if begin <= t < eind]
                actief += any(v for _, v in eigen) or len({int(t // 86400) for t, v in eigen if not v}) >= ACTIEF_DAGEN
                klant = klant_van_user.get(u["id"])
                if subs is not None and eerste is not None and klant:
                    betaalt += any(s.get("klant") == klant and telt_mee_op(s, eerste, eind) for s in subs)
            rij["weken"][str(w)] = ({"van": len(rijp), "actief": actief,
                                     "betaalt": betaalt if subs is not None else None}
                                    if rijp and jobs is not None else None)
        uit.append(rij)
    return uit


def mrr_nu(subs: list[dict]) -> dict[str, int]:
    """Maandbedrag (cent) per Stripe-klant die nu actief is."""
    uit: dict[str, int] = defaultdict(int)
    for s in subs or []:
        if s.get("status") == "active" and s.get("klant"):
            uit[s["klant"]] += s.get("maand_cent") or 0
    return dict(uit)


def mrr_opbouw(subs: list[dict], eerste: dict, maandagen: list[date], standen: dict, nu: float) -> list[dict]:
    """Per week: MRR erbij (nieuwe klanten), eraf (vertrokken), en het verschil bij blijvers.
    Upgrades en downgrades zijn niet uit Stripe terug te halen; die komen uit de weekstanden
    die we zelf bewaren, en zijn None zolang er geen twee opeenvolgende standen zijn."""
    def op(moment):
        uit: dict[str, int] = defaultdict(int)
        for s in subs:
            if s.get("klant") and telt_mee_op(s, eerste, moment):
                uit[s["klant"]] += s.get("maand_cent") or 0
        return uit
    uit = []
    for i, m in enumerate(maandagen):
        begin = grens_ts(m)
        voor, na = op(begin - 1), op(min(begin + 7 * 86400 - 1, nu))
        oud = standen.get((m - timedelta(days=7)).isoformat())
        nieuw_st = standen.get(m.isoformat())
        meer = minder = None
        if oud is not None and nieuw_st is not None:
            verschil = [nieuw_st[k] - oud[k] for k in oud.keys() & nieuw_st.keys()]
            meer = round(sum(v for v in verschil if v > 0) / 100, 2)
            minder = round(-sum(v for v in verschil if v < 0) / 100, 2)
        uit.append({"week": m.isoformat(),
                    "nieuw": round(sum(na[k] for k in na.keys() - voor.keys()) / 100, 2),
                    "weg": round(sum(voor[k] for k in voor.keys() - na.keys()) / 100, 2),
                    "upgrade": meer, "downgrade": minder})
    return uit


def bouw(*, maandagen, gebruikers, items, jobs, subs, eerste, klant_van_user, verwijzingen,
         door_mail, tabel, bezoek_per_dag, mrr_standen=None) -> dict:
    """Alles wat het groeischerm nodig heeft. Onbekende bronnen blijven None, nooit 0."""
    inst = lees("groei_instellingen.json", {})
    nu = datetime.now(timezone.utc).timestamp()
    n = len(maandagen)
    gebruikers, items = gebruikers or [], items or []
    artikelen7 = artikelen_binnen_7_dagen(gebruikers, items)
    bezoek = None
    if bezoek_per_dag:
        bezoek = {datetime.fromisoformat(d).replace(tzinfo=timezone.utc).timestamp(): v
                  for d, v in ((f"{k[:4]}-{k[4:6]}-{k[6:]}" if len(k) == 8 else k, v)
                               for k, v in bezoek_per_dag.items())}

    betalers = [None] * n
    if subs is not None and eerste is not None:
        betalers = [sum(1 for s in subs if telt_mee_op(s, eerste, grens_ts(m) + 7 * 86400 - 1))
                    for m in maandagen[:-1]]
        betalers.append(sum(1 for s in subs if s.get("status") == "active"))
    mrr = tabel.get("mrr") or [None] * n
    act = [None] * n
    for i, m in enumerate(maandagen):
        groep = [u for u in gebruikers if week_van(u.get("aangemeld"), maandagen) == i]
        if groep:
            act[i] = round(100 * sum(artikelen7.get(u["id"], 0) >= GEACTIVEERD_ARTIKELEN for u in groep) / len(groep), 1)
    mails, antw = tabel.get("mails") or [], tabel.get("antwoorden") or []
    reeksen = {
        "aanmeldingen": tabel.get("signups") or [None] * n,
        "betalers": betalers,
        "mrr": mrr,
        "winst": [winst_per_maand(mrr[i], betalers[i], inst) for i in range(n)],
        "actief": actief_per_week(jobs, maandagen) if jobs is not None else [None] * n,
        "geactiveerd_pct": act,
        "bezoek": ([sum(v for ts, v in bezoek.items() if week_van(ts, maandagen) == i) for i in range(n)]
                   if bezoek is not None else [None] * n),
        "reactie_pct": [round(100 * antw[i] / mails[i], 1) if len(mails) == n and mails[i] else None
                        for i in range(n)],
    }
    nu_8 = nu - 56 * 86400
    stand_nu = mrr_nu(subs) if subs is not None else None
    standen = dict(mrr_standen or {})
    if stand_nu is not None:
        standen[maandagen[-1].isoformat()] = stand_nu
    return {
        "behoud": behoud(gebruikers, jobs, subs, eerste, klant_van_user or {}, grens_ts(maandagen[0]), nu),
        "mrr_opbouw": (mrr_opbouw(subs, eerste, maandagen, standen, nu)
                       if subs is not None and eerste is not None else None),
        "mrr_stand_nu": stand_nu,
        "tijd": datetime.now(timezone.utc).isoformat(),
        "weken": [m.isoformat() for m in maandagen],
        "reeksen": reeksen,
        "doel": mijlpaal(inst, date.today()),
        "einddoel": inst.get("einddoel"),
        "kosten": inst.get("kosten_per_maand"),
        "kosten_peildatum": inst.get("kosten_peildatum"),
        "trechter": {
            "nu": trechter(gebruikers, artikelen7, eerste, klant_van_user, subs, bezoek, nu_8, nu, nu),
            "eerder": trechter(gebruikers, artikelen7, eerste, klant_van_user, subs, bezoek,
                               nu_8 - 56 * 86400, nu_8, nu),
        },
        "klanten": nieuwe_klanten(gebruikers, items, jobs or [], eerste, klant_van_user,
                                  door_mail, verwijzingen, nu),
        "plannen": per_plan(subs),
    }


def effect(exp: dict, weken: list[str], reeksen: dict) -> dict:
    """Gemiddelde van tot vier volle weken voor de wijziging tegen de volle weken erna."""
    reeks = reeksen.get(exp.get("metriek")) or []
    try:
        dag = date.fromisoformat(exp["datum"])
    except (KeyError, ValueError):
        return {"status": "onbekend"}
    voor, na = [], []
    for i, w in enumerate(weken[:-1]):   # de lopende week telt niet mee
        start = date.fromisoformat(w)
        if i >= len(reeks) or reeks[i] is None:
            continue
        if start + timedelta(days=6) < dag:
            voor.append(reeks[i])
        elif start > dag:
            na.append(reeks[i])
    voor = voor[-4:]
    uit = {"voor": round(sum(voor) / len(voor), 1) if voor else None,
           "na": round(sum(na) / len(na), 1) if na else None, "weken_na": len(na)}
    if not voor or len(na) < 2:
        uit["status"] = "te vroeg"
    elif not exp.get("metriek", "").endswith("_pct") and sum(voor) + sum(na) < 20:
        uit["status"] = "te weinig data"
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
    return uit[:12]
