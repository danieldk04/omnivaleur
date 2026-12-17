"""Cijfers van de videopagina (omnivaleur.com/mp, die doorstuurt naar /mp-video)
voor de tab Videopagina in beheer (Daniel, 17-12-2026).

Alles telt bezoekers (totalUsers), niet klikken of weergaven: GA4 meet video's
ook zelf (verbeterde meting), dus gebeurtenissen tellen zou dubbel kunnen zijn.
China en Singapore staan eruit: dat is botverkeer (gemeten 12-12-2026).
Intern verkeer filtert GA4 zelf al weg.
"""
from __future__ import annotations

from datetime import date, timedelta

from backend.services import ga4

PAGINA = "/mp-video"
BOTLANDEN = ["CN", "SG"]
# Kijkpercentages gaan sinds deze dag als eigen gebeurtenis mee (video_25 enz.).
KIJKDIEPTE_SINDS = "2026-12-17"

TRECHTER = [
    ("bezocht", "Pagina bekeken"),
    ("video_start", "Video gestart"),
    ("video_25", "25% gekeken"),
    ("video_50", "50% gekeken"),
    ("video_75", "75% gekeken"),
    ("video_complete", "Video uitgekeken"),
    ("cta_click", "Op een aanmeldknop geklikt"),
    ("register", "Aanmeldpagina geopend"),
    ("sign_up", "Account aangemaakt"),
]
KNOPPEN = {"hero": "Bovenaan, naast de video", "calculator": "Onder de tijdrekenaar",
           "footer": "Onderaan de pagina", "sticky": "Meescrollende balk"}
APPARATEN = {"desktop": "Computer", "mobile": "Telefoon", "tablet": "Tablet"}


def herkomst(bron: str, medium: str) -> str:
    bron, medium = (bron or "").lower(), (medium or "").lower()
    if bron == "koude-mail" or medium == "cold_email":
        return "Uit onze mail (maillink)"
    if (bron, medium) == ("(direct)", "(none)") or "mail" in bron:
        return "Zonder meetcode (meestal mail)"
    return f"{bron} / {medium}"


def _filter(veld: str, *, begint: str | None = None, een_van: list[str] | None = None):
    from google.analytics.data_v1beta.types import Filter, FilterExpression
    if begint is not None:
        f = Filter(field_name=veld, string_filter=Filter.StringFilter(
            value=begint, match_type=Filter.StringFilter.MatchType.BEGINS_WITH))
    else:
        f = Filter(field_name=veld, in_list_filter=Filter.InListFilter(values=een_van))
    return FilterExpression(filter=f)


def _vraag(dims: list[str], metrics: list[str], start: str, end: str,
           veld: str = "landingPage", gebeurtenissen: list[str] | None = None,
           pad: str | None = None) -> list[dict]:
    """Eén rapport over bezoeken die op de videopagina begonnen. Fouten gaan
    omhoog: een mislukte vraag mag er niet uitzien als nul bezoekers."""
    from google.analytics.data_v1beta.types import (
        DateRange, Dimension, FilterExpression, FilterExpressionList, Metric, RunReportRequest)

    client = ga4._get_client()
    if client is None:
        raise RuntimeError("Analytics-verbinding kon niet worden opgebouwd")
    delen = [_filter(veld, begint=PAGINA),
             FilterExpression(not_expression=_filter("countryId", een_van=BOTLANDEN))]
    if gebeurtenissen:
        delen.append(_filter("eventName", een_van=gebeurtenissen))
    if pad:
        delen.append(_filter("pagePath", begint=pad))
    antwoord = client.run_report(RunReportRequest(
        property=ga4._property(),
        dimensions=[Dimension(name=d) for d in dims],
        metrics=[Metric(name=m) for m in metrics],
        date_ranges=[DateRange(start_date=start, end_date=end)],
        dimension_filter=FilterExpression(and_group=FilterExpressionList(expressions=delen)),
        limit=1000,
    ))
    uit = []
    for rij in antwoord.rows:
        r = {d: rij.dimension_values[i].value for i, d in enumerate(dims)}
        for i, m in enumerate(metrics):
            r[m] = float(rij.metric_values[i].value or 0)
        uit.append(r)
    return uit


_GEBEURT = [k for k, _ in TRECHTER if k not in ("bezocht", "register")]


def _stappen(dims: list[str], start: str, end: str, naam) -> dict[str, dict]:
    """Per groep (naam(rij)) het aantal bezoekers per trechterstap."""
    uit: dict[str, dict] = {}

    def zet(rijen, stap=None):
        for r in rijen:
            groep = uit.setdefault(naam(r), {})
            sleutel = stap or r["eventName"]
            groep[sleutel] = groep.get(sleutel, 0) + int(r["totalUsers"])

    zet(_vraag(dims, ["totalUsers"], start, end), "bezocht")
    zet(_vraag([*dims, "eventName"], ["totalUsers"], start, end, gebeurtenissen=_GEBEURT))
    zet(_vraag(dims, ["totalUsers"], start, end, pad="/register"), "register")
    return uit


def _kern(start: str, end: str) -> dict:
    stappen = _stappen([], start, end, lambda r: "alles").get("alles", {})
    totaal = _vraag([], ["sessions", "engagedSessions", "userEngagementDuration", "totalUsers"],
                    start, end)
    t = totaal[0] if totaal else {}
    bezoekers = int(t.get("totalUsers", 0))
    sessies = int(t.get("sessions", 0))
    return {
        "bezoekers": bezoekers,
        "bezoeken": sessies,
        "betrokken_pct": round(100 * t.get("engagedSessions", 0) / sessies) if sessies else None,
        "seconden": round(t.get("userEngagementDuration", 0) / bezoekers) if bezoekers else None,
        "stappen": {k: stappen.get(k, 0) for k, _ in TRECHTER},
    }


def _rijen(groepen: dict[str, dict]) -> list[dict]:
    uit = [{"naam": n, "bezoekers": s.get("bezocht", 0), "video": s.get("video_start", 0),
            "uitgekeken": s.get("video_complete", 0), "knop": s.get("cta_click", 0),
            "aangemeld": s.get("sign_up", 0)} for n, s in groepen.items()]
    return sorted(uit, key=lambda r: -r["bezoekers"])


def _elke_dag(start: str, end: str, gevonden: dict):
    """Ook dagen zonder bezoek, anders lijkt een stille week er niet te zijn."""
    dag, laatste = date.fromisoformat(start), date.fromisoformat(end)
    while dag <= laatste:
        yield dag.strftime("%Y%m%d"), gevonden.get(dag.strftime("%Y%m%d"), {})
        dag += timedelta(days=1)


def cijfers(nu: tuple[str, str], eerder: tuple[str, str]) -> dict:
    start, end = nu
    knoppen = _vraag(["customEvent:cta_location"], ["totalUsers"], start, end,
                     gebeurtenissen=["cta_click"])
    dagen: dict[str, dict] = {}
    for r in _vraag(["date"], ["totalUsers"], start, end):
        dagen.setdefault(r["date"], {})["bezoekers"] = int(r["totalUsers"])
    for r in _vraag(["date"], ["totalUsers"], start, end, gebeurtenissen=["sign_up"]):
        dagen.setdefault(r["date"], {})["aangemeld"] = int(r["totalUsers"])
    return {
        "periode": {"start": start, "eind": end},
        "nu": _kern(start, end),
        "eerder": _kern(*eerder),
        "trechter": [{"sleutel": k, "naam": n} for k, n in TRECHTER],
        "kijkdiepte_sinds": KIJKDIEPTE_SINDS,
        "herkomst": _rijen(_stappen(["sessionSource", "sessionMedium"], start, end,
                                    lambda r: herkomst(r["sessionSource"], r["sessionMedium"])))[:6],
        "apparaten": _rijen(_stappen(["deviceCategory"], start, end,
                                     lambda r: APPARATEN.get(r["deviceCategory"], r["deviceCategory"]))),
        "knoppen": sorted(({"naam": KNOPPEN.get(r["customEvent:cta_location"],
                                                r["customEvent:cta_location"]),
                            "bezoekers": int(r["totalUsers"])} for r in knoppen),
                          key=lambda r: -r["bezoekers"]),
        "per_dag": [{"dag": f"{d[:4]}-{d[4:6]}-{d[6:]}", "bezoekers": v.get("bezoekers", 0),
                     "aangemeld": v.get("aangemeld", 0)} for d, v in _elke_dag(start, end, dagen)],
    }
