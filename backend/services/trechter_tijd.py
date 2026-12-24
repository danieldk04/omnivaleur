"""De trechter door de tijd op /beheer (Daniel, 24-12-2026: "hoe het verloopt, met de zaken die
we aanpassen"): per aanmeldmaand hoe ver mensen komen, en per belangrijke wijziging de stap die
hij moest verbeteren, vier weken ervoor tegen vier weken erna.

Eerlijk vergelijken betekent dat iedereen evenveel tijd kreeg: iemand telt pas mee als hij die
tijd gehad heeft (7 dagen, voor betalen 30), en we kijken alleen naar wat binnen die tijd
gebeurde. Een stap is altijd [gehaald, van hoeveel], of None als hij niet gemeten is.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from math import comb

GEACTIVEERD_ARTIKELEN = 30
EXTENSIE_SINDS = "2026-07-26"   # daarvoor legden we niet vast of de extensie draaide
DAG = 86400
RIJP = {"extensie": 7, "artikelen": 7, "groot": 7, "betaalt": 30}   # dagen die iemand krijgt
VENSTER = 28     # dagen voor en na een wijziging
MINSTENS = 10    # minder mensen: geen conclusie


def _ts(dag: date) -> float:
    return datetime(dag.year, dag.month, dag.day, tzinfo=timezone.utc).timestamp()


def stappen(groep: list[dict], b: dict) -> dict:
    """Hoeveel aanmelders uit `groep` elke stap haalden. `b` zijn de bronnen (zie `bouw`)."""
    def tel(stap, gehaald, sinds=0.0):
        rijp = [u for u in groep if sinds <= u["aangemeld"] <= b["nu"] - RIJP[stap] * DAG]
        return [sum(1 for u in rijp if gehaald(u)), len(rijp)]

    n = b["artikelen7"]
    eerste, klant = b["eerste"], b["klant_van_user"]

    def betaald(u):
        t = eerste.get(klant.get(u["id"]))
        return bool(t) and t - u["aangemeld"] <= RIJP["betaalt"] * DAG

    return {
        # Wie artikelen heeft, is voorbij deze stap, ook als die via een webshop binnenkwamen.
        "extensie": None if b["extensie"] is None else tel(
            "extensie", lambda u: u["id"] in b["extensie"] or n.get(u["id"], 0) > 0, _ts(date.fromisoformat(EXTENSIE_SINDS))),
        "artikelen": tel("artikelen", lambda u: n.get(u["id"], 0) > 0),
        "groot": tel("groot", lambda u: n.get(u["id"], 0) >= GEACTIVEERD_ARTIKELEN),
        "betaalt": None if eerste is None else tel("betaalt", betaald),
    }


def _bezoek(groep: list[dict], bezoek: dict | None, van: float, tot: float) -> dict:
    """Bezoek in het venster, en aanmeldingen per bezoek over de dagen dat we bezoek maten."""
    sinds = max(van, min(bezoek)) if bezoek else tot
    if sinds >= tot:
        return {"bezoek": None, "aanmelding": None}
    totaal = sum(v for ts, v in bezoek.items() if van <= ts < tot)
    return {"bezoek": totaal, "aanmelding": [sum(1 for u in groep if u["aangemeld"] >= sinds), totaal] if totaal else None}


def _venster(b: dict, van: float, tot: float) -> dict:
    groep = [u for u in b["gebruikers"] if van <= u["aangemeld"] < tot]
    return {"aanmeldingen": len(groep), **_bezoek(groep, b["bezoek"], van, tot), **stappen(groep, b)}


def per_maand(b: dict) -> list[dict]:
    if not b["gebruikers"]:
        return []
    m = datetime.fromtimestamp(min(u["aangemeld"] for u in b["gebruikers"]), timezone.utc).date().replace(day=1)
    uit = []
    while _ts(m) <= b["nu"]:
        volgende = (m + timedelta(days=32)).replace(day=1)
        uit.append({"maand": m.isoformat()[:7], "lopend": _ts(volgende) > b["nu"], **_venster(b, _ts(m), _ts(volgende))})
        m = volgende
    return uit


def lek(stand: dict) -> str | None:
    """De stap waar de meeste aanmelders wegvallen; None als een stap onbekend of te klein is."""
    hoogte, verlies = 1.0, {}
    for k in RIJP:
        if not stand[k] or stand[k][1] < MINSTENS:
            continue
        deel = stand[k][0] / stand[k][1]
        verlies[k], hoogte = hoogte - deel, deel
    return max(verlies, key=verlies.get) if verlies and max(verlies.values()) > 0 else None


def toeval(voor: list, na: list) -> float:
    """Fishers exacte toets (tweezijdig): de kans op zo'n verschil als er niets veranderd was."""
    a, n1, c, n2 = voor[0], voor[1], na[0], na[1]
    k = a + c
    totaal = comb(n1 + n2, k)
    kans = [comb(n1, i) * comb(n2, k - i) for i in range(max(0, k - n2), min(k, n1) + 1)]
    eigen = comb(n1, a) * comb(n2, c)
    return sum(p for p in kans if p <= eigen) / totaal


def oordeel(voor: list | None, na: list | None, vroeg: bool = False) -> str:
    if voor is None or not voor[1]:
        return "geen cijfers van ervoor"
    if vroeg or not na or not na[1]:
        return "te vroeg"
    if min(voor[1], na[1]) < MINSTENS:
        return "te weinig data"
    if toeval(voor, na) >= 0.05:
        return "geen duidelijk verschil"
    return "beter" if na[0] / na[1] > voor[0] / voor[1] else "slechter"


def wijzigingen(b: dict, lijst: list[dict]) -> list[dict]:
    """Alleen wijzigingen met een `trechter`-stap in experimenten.json: de belangrijke."""
    vandaag = datetime.fromtimestamp(b["nu"], timezone.utc).date()
    keuze = sorted((e for e in lijst if e.get("trechter") and e["datum"] <= vandaag.isoformat()), key=lambda e: e["datum"])
    uit = []
    for nr, e in enumerate(keuze, 1):
        dag, stap = date.fromisoformat(e["datum"]), e["trechter"]
        # De dag zelf telt niet mee: deels voor, deels na de wijziging.
        begin, eind = _ts(dag) - VENSTER * DAG, _ts(dag) + (1 + VENSTER) * DAG
        voor = _venster(b, begin, _ts(dag))[stap]
        na = _venster(b, _ts(dag) + DAG, min(eind, b["nu"]))[stap]
        if stap == "aanmelding" and b["bezoek"] and min(b["bezoek"]) > begin + 14 * DAG:
            voor = None   # nog geen twee weken bezoek gemeten voor de wijziging
        # Andere wijzigingen aan dezelfde stap in hetzelfde venster: dan is niet te zeggen welke het deed.
        ook = [n for n, x in enumerate(keuze, 1) if x is not e and x["trechter"] == stap
               and abs((date.fromisoformat(x["datum"]) - dag).days) <= VENSTER]
        uit.append({"nr": nr, "datum": e["datum"], "titel": e["titel"], "stap": stap, "voor": voor, "na": na, "ook": ook,
                    # Eerst twee volle weken aanmelders die hun tijd gehad hebben.
                    "status": oordeel(voor, na, b["nu"] < _ts(dag) + (1 + 14 + RIJP.get(stap, 0)) * DAG)})
    return uit


def bouw(*, gebruikers, artikelen7, extensie, eerste, klant_van_user, bezoek, apparaat_oud, lijst, nu) -> dict:
    b = {"gebruikers": [u for u in gebruikers if u.get("aangemeld")], "artikelen7": artikelen7, "extensie": extensie,
         "eerste": eerste, "klant_van_user": klant_van_user or {}, "bezoek": bezoek, "nu": nu}
    acht = 56 * DAG
    stand = _venster(b, nu - acht, nu + 1)
    apparaat = None
    if extensie is not None:
        apparaat = {}
        for naam in ("telefoon", "computer"):
            groep = [u for u in b["gebruikers"] if u["aangemeld"] >= nu - acht
                     and (u.get("apparaat") or (apparaat_oud or {}).get(u["id"])) == naam]
            apparaat[naam] = stappen(groep, b)["extensie"]
    eerder = _venster(b, nu - 2 * acht, nu - acht)
    return {"maanden": per_maand(b), "nu": stand, "eerder": eerder,
            "trend": {k: oordeel(eerder[k], stand[k]) for k in ("aanmelding", *RIJP)},
            "lek": lek(stand), "apparaat": apparaat, "wijzigingen": wijzigingen(b, lijst)}
