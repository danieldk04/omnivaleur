"""
Rekenwerk voor de SEO-tests (19-12-2026): een testgroep pagina's met dezelfde
soort wijziging tegenover een vergelijkbare controlegroep die niet wordt
aangeraakt. Zo vallen seizoen en Google-updates er grotendeels tegen weg.
"""
import math
import random
from datetime import date, timedelta

# Dagen na de wijziging; het voorvenster is steeds even lang. Na een week heeft
# Google de meeste pagina's opnieuw gelezen.
VENSTERS = {28: (1, 28), 56: (8, 56), 90: (42, 90), 180: (91, 180)}


def per_slug(rijen: list[dict]) -> dict:
    """GSC-paginarijen optellen per slug (laatste stuk van het adres)."""
    uit: dict = {}
    for r in rijen:
        url = r.get("url") or (r.get("keys") or [""])[0]
        slug = url.split("#")[0].split("?")[0].rstrip("/").rsplit("/", 1)[-1]
        t = uit.setdefault(slug, {"clicks": 0, "impressions": 0, "pos_som": 0.0, "nl": "/nl" in url})
        t["clicks"] += r.get("clicks", 0)
        t["impressions"] += r.get("impressions", 0)
        t["pos_som"] += r.get("position", 0) * r.get("impressions", 0)
    return uit


def verdeel(paginas: list[dict], naam: str) -> tuple[list[dict], list[dict]]:
    """Paren van even drukke pagina's in dezelfde taal; per paar loot wie getest wordt."""
    lot = random.Random(naam)
    test, controle = [], []
    for taal in sorted({p["language"] for p in paginas}):
        rij = sorted((p for p in paginas if p["language"] == taal),
                     key=lambda p: (-p["impressions"], p["slug"]))
        for i in range(0, len(rij) - 1, 2):
            paar = rij[i:i + 2]
            lot.shuffle(paar)
            test.append(paar[0])
            controle.append(paar[1])
    return test, controle


def _som(data: dict, slugs: list[str]) -> tuple[int, int, float]:
    r = [data[s] for s in slugs if s in data]
    return (sum(x["clicks"] for x in r), sum(x["impressions"] for x in r),
            sum(x["pos_som"] for x in r))


def _verschil(voor: dict, na: dict, slugs: list[str]) -> tuple[float, float] | None:
    """(verandering in CTR-procentpunten, verandering in positie) van een groep."""
    cv, iv, pv = _som(voor, slugs)
    cn, ineu, pn = _som(na, slugs)
    if not iv or not ineu:
        return None
    return 100 * (cn / ineu - cv / iv), pn / ineu - pv / iv


def meet(voor: dict, na: dict, test: list[str], controle: list[str], rondes: int = 2000) -> dict:
    """Testgroep min controlegroep, met een 90%-marge door pagina's opnieuw te loten."""
    t, c = _verschil(voor, na, test), _verschil(voor, na, controle)
    if t is None or c is None:
        return {"oordeel": "te weinig cijfers"}
    lot = random.Random(1)
    uitkomsten = []
    for _ in range(rondes):
        a = _verschil(voor, na, lot.choices(test, k=len(test)))
        b = _verschil(voor, na, lot.choices(controle, k=len(controle)))
        if a and b:
            uitkomsten.append(a[0] - b[0])
    uitkomsten.sort()
    laag, hoog = uitkomsten[int(.05 * len(uitkomsten))], uitkomsten[int(.95 * len(uitkomsten)) - 1]
    oordeel = "werkt" if laag > 0 else "werkt averechts" if hoog < 0 else "niet aantoonbaar"
    kans = round(100 * sum(u > 0 for u in uitkomsten) / len(uitkomsten))
    return {"kans": kans, "vertoningen": _som(voor, test)[1] + _som(na, test)[1],
            "ctr_test": round(t[0], 3), "ctr_controle": round(c[0], 3),
            "ctr_effect": round(t[0] - c[0], 3), "marge": [round(laag, 3), round(hoog, 3)],
            "positie_effect": round(t[1] - c[1], 2),
            "klikken_test": [_som(voor, test)[0], _som(na, test)[0]],
            "klikken_controle": [_som(voor, controle)[0], _som(na, controle)[0]],
            "oordeel": oordeel}


def vensters(start: date, vandaag: date) -> dict:
    """{meetmoment: (voorvenster, navenster)} voor de momenten waarvan de cijfers
    al binnen zijn (Search Console loopt drie dagen achter)."""
    return {dag: ((start - timedelta(days=b - a + 1), start - timedelta(days=1)),
                  (start + timedelta(days=a), start + timedelta(days=b)))
            for dag, (a, b) in VENSTERS.items()
            if start + timedelta(days=b) <= vandaag - timedelta(days=3)}


GROEPEN = [(3, "1 tot 3"), (6, "4 tot 6"), (10, "7 tot 10"), (20, "11 tot 20"), (999, "boven 20")]


def _groep(positie: float) -> str:
    return next(naam for grens, naam in GROEPEN if positie <= grens + .5)


def ctr_kromme(data: dict) -> dict:
    """Onze eigen klikkans per positiegroep, uit alle pagina's behalve de startpagina's."""
    som: dict = {}
    for slug, d in data.items():
        if slug in ("", "nl", "omnivaleur.com") or not d["impressions"]:
            continue
        t = som.setdefault(_groep(d["pos_som"] / d["impressions"]), [0, 0])
        t[0] += d["clicks"]
        t[1] += d["impressions"]
    return {k: c / i for k, (c, i) in som.items()}


def bewijs(d: dict, kromme: dict) -> dict:
    """Haalt deze pagina aantoonbaar minder klikken dan onze pagina's op dezelfde
    positie? p is de kans dat zo weinig klikken toeval is (Poisson)."""
    positie = d["pos_som"] / d["impressions"]
    verwacht = d["impressions"] * kromme.get(_groep(positie), 0)
    term = som = math.exp(-verwacht)
    for k in range(1, int(d["clicks"]) + 1):
        term *= verwacht / k
        som += term
    return {"vertoningen": d["impressions"], "klikken": d["clicks"], "positie": round(positie, 1),
            "verwacht": round(verwacht, 1), "p": round(min(som, 1.0), 4),
            "bewezen": verwacht >= 3 and som < 0.05}


def week_totaal(data: dict) -> dict | None:
    """Alle pagina's samen: de lange lijn. Geen vertoningen = niets gemeten."""
    c, i, p = _som(data, list(data))
    if not i:
        return None
    return {"klikken": c, "vertoningen": i, "ctr": round(100 * c / i, 2), "positie": round(p / i, 1)}


def dalers(nu: dict, toen: dict, minimum: int) -> list[dict]:
    """Wat zakte tegenover een eerder venster van 28 dagen: twee plekken of meer
    naar beneden, of de helft van de klikken kwijt. Kleine aantallen zijn ruis."""
    uit = []
    for naam, v in toen.items():
        if v["impressions"] < minimum:
            continue
        n = nu.get(naam) or {"clicks": 0, "impressions": 0, "pos_som": 0.0}
        pv = v["pos_som"] / v["impressions"]
        pn = n["pos_som"] / n["impressions"] if n["impressions"] else None
        gezakt = pn is not None and pn - pv >= 2 and pn >= 1.25 * pv
        kwijt = v["clicks"] >= 8 and n["clicks"] <= v["clicks"] / 2
        if gezakt or kwijt or (n["impressions"] == 0):
            uit.append({"naam": naam, "klikken": [v["clicks"], n["clicks"]],
                        "vertoningen": [v["impressions"], n["impressions"]],
                        "positie": [round(pv, 1), None if pn is None else round(pn, 1)]})
    return sorted(uit, key=lambda x: (x["klikken"][1] - x["klikken"][0], -x["vertoningen"][0]))
