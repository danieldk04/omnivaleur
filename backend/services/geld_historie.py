"""Omzet zoals hij echt was, uit de facturen van Stripe (Daniel, 24-12-2026).

WAAROM DIT BESTAAT
Het groeischerm rekende oude weken met de prijs van vandaag, negeerde kortingen en haalde
21% btw van prijzen die al exclusief btw zijn. Op 01-01-2027 gaan vier klanten naar een
prijs van 49 met een blijvende korting naar 29,99: dan zou de hele geschiedenis meeschuiven
en de omzet te hoog staan. Hier telt per moment het bedrag van de laatste factuur, zonder
btw, min alleen de kortingen die blijven.

Alles hier is puur rekenwerk zonder netwerk; tests in tests/test_geld_historie.py.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime, timezone

BTW = 0.21
BTW_SINDS = datetime(2026, 10, 3, tzinfo=timezone.utc).timestamp()   # eerste factuur waarop Stripe btw rekende


def zonder_btw(prijs: dict) -> float:
    """Het bedrag (cent) van een Stripe-prijs zonder btw. Pro, Plus en Ultra zijn exclusief,
    Light is inclusief."""
    bedrag = prijs.get("unit_amount") or 0
    return bedrag / (1 + BTW) if prijs.get("tax_behavior") == "inclusive" else bedrag


def coupon_van(korting) -> str | None:
    """Coupon-id uit een korting; Stripe zet hem per API-versie op een andere plek."""
    if not isinstance(korting, dict):
        return None
    c = korting.get("coupon") or (korting.get("source") or {}).get("coupon")
    return c.get("id") if isinstance(c, dict) else c


def korting_cent(kortingen: list | None, coupons: dict[str, dict], bedrag: float) -> float:
    """Blijvende korting op een maandbedrag. Een korting op alleen de eerste maand telt niet:
    die verandert niets aan wat de klant per maand waard is."""
    uit = 0.0
    for k in kortingen or []:
        c = coupons.get(coupon_van(k) or "")
        if not c or c.get("duration") == "once":
            continue
        uit += c.get("amount_off") or bedrag * (c.get("percent_off") or 0) / 100
    return min(uit, bedrag)


def _abo_van(factuur: dict) -> str | None:
    s = factuur.get("subscription") or ((factuur.get("parent") or {}).get("subscription_details") or {}).get("subscription")
    return s.get("id") if isinstance(s, dict) else s


def _verrekening(regel: dict) -> bool:
    ouder = regel.get("parent") or {}
    return bool(regel.get("proration") or (ouder.get("subscription_item_details") or {}).get("proration"))


def bedragen_per_abo(facturen: list[dict], coupons: dict[str, dict]) -> dict[str, list[tuple[float, float]]]:
    """Per abonnement het maandbedrag (cent, zonder btw) vanaf elke factuur, oudste eerst."""
    uit: dict[str, list[tuple[float, float]]] = defaultdict(list)
    for f in facturen or []:
        abo = _abo_van(f)
        regels = [r for r in (f.get("lines") or {}).get("data") or [] if not _verrekening(r) and (r.get("amount") or 0) > 0]
        if not abo or not regels or not f.get("subtotal"):
            continue
        schaal = (f["subtotal_excluding_tax"] / f["subtotal"]) if f.get("subtotal_excluding_tax") is not None else 1
        bedrag = 0.0
        for r in regels:
            p = r.get("period") or {}
            jaar = (p.get("end") or 0) - (p.get("start") or 0) > 300 * 86400
            bedrag += r["amount"] * schaal / (12 if jaar else 1)
        bedrag -= korting_cent(f.get("discounts"), coupons, bedrag)
        uit[abo].append((float(f["created"]), bedrag))
    return {k: sorted(v) for k, v in uit.items()}


def bedrag_op(sub: dict, moment: float) -> float:
    """Maandbedrag van een abonnement op een moment: de laatste factuur tot dan. Zonder
    facturen het bedrag van nu."""
    reeks = sub.get("bedragen") or []
    eerder = [b for t, b in reeks if t <= moment]
    if eerder:
        return eerder[-1]
    return reeks[0][1] if reeks else (sub.get("maand_cent") or 0)


def _maand(ts: float) -> str:
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m")


def kosten_op(inst: dict, dag: date) -> float | None:
    """Vaste kosten per maand zoals ze toen waren (kosten_historie), anders die van nu.
    Van voor de eerste meting is niets bekend: None, zodat het scherm geen winst verzint."""
    rijen = sorted(inst.get("kosten_historie") or [], key=lambda r: r["vanaf"])
    if not rijen:
        return inst.get("kosten_per_maand", 0)
    geldig = [r for r in rijen if r["vanaf"] <= dag.isoformat()]
    return geldig[-1]["bedrag"] if geldig else None


def per_maand(facturen: list[dict], boekingen: list[dict], inst: dict, nu: float) -> list[dict]:
    """Wat er elke maand echt binnenkwam: betaalde facturen zonder btw, min terugbetaald en
    teruggeboekt, min wat Stripe hield, min vaste kosten."""
    rijen: dict[str, dict] = {}

    def rij(m):
        return rijen.setdefault(m, {"maand": m, "binnen": 0.0, "terug": 0.0, "stripe": 0.0, "facturen": 0})
    for f in facturen or []:
        betaald = f.get("amount_paid") or 0
        if betaald <= 0 or f.get("status") != "paid":
            continue
        r = rij(_maand((f.get("status_transitions") or {}).get("paid_at") or f["created"]))
        ex, tot = f.get("total_excluding_tax"), f.get("total")
        r["binnen"] += betaald * (ex / tot if ex is not None and tot else 1)
        r["facturen"] += 1
    for b in boekingen or []:
        soort, r = b.get("type"), rij(_maand(b["created"]))
        r["stripe"] += b.get("fee") or 0
        if soort == "stripe_fee":
            r["stripe"] -= b.get("amount") or 0
        elif soort in ("payment_refund", "refund", "adjustment", "payment_failure_refund"):
            r["terug"] -= (b.get("amount") or 0) / ((1 + BTW) if b["created"] >= BTW_SINDS else 1)
    uit = []
    for m, r in sorted(rijen.items()):
        kosten = kosten_op(inst, date.fromisoformat(m + "-01"))
        uit.append({"maand": m, "facturen": r["facturen"], "lopend": m == _maand(nu),
                    "binnen": round(r["binnen"] / 100, 2), "terug": round(r["terug"] / 100, 2),
                    "stripe": round(r["stripe"] / 100, 2), "kosten": kosten,
                    "over": None if kosten is None else round((r["binnen"] - r["terug"] - r["stripe"]) / 100 - kosten, 2)})
    return uit


def komend(subs: list[dict], schemas: list[dict], prijzen: dict[str, dict], coupons: dict[str, dict],
           nu: float, dagen: int = 100) -> list[dict]:
    """Wat er al vaststaat: opgezegde abonnementen die aflopen en geplande prijsstappen."""
    tel: dict[tuple[str, str], list] = defaultdict(lambda: [0, 0.0])

    def erbij(ts, soort, cent):
        dag = datetime.fromtimestamp(ts, timezone.utc).date().isoformat()
        tel[(dag, soort)][0] += 1
        tel[(dag, soort)][1] += cent
    actief = {s["klant"]: s for s in subs if s.get("status") == "active"}
    for s in actief.values():
        if s.get("stopt_op") and nu < s["stopt_op"] <= nu + dagen * 86400:
            erbij(s["stopt_op"], "opgezegd", -(s.get("maand_cent") or 0))
    for sch in schemas or []:
        s = actief.get(sch.get("customer"))
        if not s or sch.get("status") != "active":
            continue
        vorig = s.get("maand_cent") or 0
        for fase in sch.get("phases") or []:
            bedrag = 0.0
            for i in fase.get("items") or []:
                p = i["price"] if isinstance(i.get("price"), dict) else prijzen.get(i.get("price")) or {}
                per_jaar = (p.get("recurring") or {}).get("interval") == "year"
                bedrag += zonder_btw(p) * (i.get("quantity") or 1) / (12 if per_jaar else 1)
            bedrag -= korting_cent(fase.get("discounts"), coupons, bedrag)
            start = fase.get("start_date") or 0
            if start <= nu or not bedrag:
                continue
            if start <= nu + dagen * 86400 and abs(bedrag - vorig) >= 1:
                erbij(start, "prijsstap", bedrag - vorig)
            vorig = bedrag
    return [{"datum": d, "soort": s, "aantal": n, "bedrag": round(c / 100, 2)} for (d, s), (n, c) in sorted(tel.items())]


def vertrokken(subs: list[dict], eerste: dict[str, float], nu: float) -> list[dict]:
    """Wie betaalde en wegging of gaat, met de reden uit Stripe. Zonder naam: het gaat om de reden."""
    uit = []
    for s in subs:
        eind = s.get("ended_at") or s.get("stopt_op")
        begin = eerste.get(s.get("klant"))
        if not eind or not begin or begin > eind:
            continue
        uit.append({"datum": datetime.fromtimestamp(eind, timezone.utc).date().isoformat(), "komt_nog": eind > nu,
                    "dagen": int((eind - begin) // 86400), "reden": s.get("feedback"), "tekst": s.get("opmerking")})
    return sorted(uit, key=lambda r: r["datum"], reverse=True)


def open_posten(open_facturen: list[dict] | None, geschillen: list[dict] | None, subs: list[dict], nu: float) -> dict:
    """Wat aandacht vraagt. Een open factuur bij een lopend abonnement is meestal een incasso die
    nog onderweg is (SEPA duurt dagen); pas als Stripe het abonnement achterstallig noemt, is het mis."""
    achter = {s["klant"] for s in subs if s.get("status") in ("past_due", "unpaid")}
    echt = [f for f in open_facturen or [] if (f.get("amount_due") or 0) > 0]
    mis = [f for f in echt if f.get("customer") in achter]
    recent = [g for g in geschillen or [] if g.get("created", 0) >= nu - 60 * 86400]
    som = lambda rijen, k: round(sum(r.get(k) or 0 for r in rijen) / 100, 2)   # noqa: E731
    return {"achterstallig": len(mis), "achterstallig_eur": som(mis, "amount_due"),
            "onderweg": len(echt) - len(mis), "onderweg_eur": round(som(echt, "amount_due") - som(mis, "amount_due"), 2),
            "terugboekingen": len(recent), "teruggeboekt_eur": som(recent, "amount")}
