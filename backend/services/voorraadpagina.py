"""Persoonlijke pagina voor een lead die op onze mail antwoordde (Daniel, 23-12-2026).

Wie om de video vraagt krijgt altijd deze pagina (/jouw/<code>): een werkend voorbeeld met zijn eigen
advertenties, plus de video. Hij toont alleen wat de verkoper zelf openbaar op Marktplaats of 2dehands
heeft staan. De code is willekeurig, de pagina staat niet in Google en vervalt na 60 dagen.
"""
from __future__ import annotations

import html
import json
import re
import secrets
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

from backend.services import voorraad_advertenties as va, voorraad_vragen as vv

DAGEN_GELDIG = 60
MIN_ADVERTENTIES = 20
AANTAL_VOORBEELDEN = 6
MINUTEN_PER_ADVERTENTIE = 4
CODE = re.compile(r"^[A-Za-z0-9_-]{12,32}$")
KANAALNAAM = {"marktplaats": "Marktplaats", "2dehands": "2dehands"}
FOTO_HOSTS = ("marktplaats.com", "marktplaats.nl", "2dehands.be", "2dehands.com", "2ememain.be")
# Openbare prijzen vanaf 01-01-2027 (frontend/nl.html). Light is voor particulieren en hoort hier niet.
PLANNEN = ((250, "Pro", "€ 19,99"), (1500, "Plus", "€ 29,99"), (None, "Ultra", "€ 49,00"))


def plan_voor(aantal: int) -> tuple[str, str]:
    return next((naam, prijs) for grens, naam, prijs in PLANNEN if grens is None or aantal <= grens)


def _fotos(l: dict) -> list[str]:
    from urllib.parse import urlparse
    uit = []
    for url in [(f or {}).get("largeUrl") for f in l.get("pictures") or []] or l.get("imageUrls") or []:
        url = "https:" + url if (url or "").startswith("//") else url or ""
        host = (urlparse(url).hostname or "").lower()
        if url.startswith("https://") and any(host == h or host.endswith("." + h) for h in FOTO_HOSTS):
            uit.append(url)
    return uit[:4]


def _tekst(l: dict, lengte: int = 150) -> str:
    """Begin van hun eigen omschrijving, afgekapt op een heel woord (Marktplaats knipt zelf midden in een woord)."""
    t = " ".join(html.unescape(l.get("description") or "").split())
    if len(t) < lengte and t[-1:] in ".!?":
        return t
    return (t[:lengte].rsplit(" ", 1)[0].rstrip(" .,;:-") + "…") if t else ""


def _kenmerk(l: dict, sleutel: str) -> str:
    return next((str(a.get("value") or "")[:40] for a in l.get("attributes") or [] if a.get("key") == sleutel), "")


# Wel een plek op Vinted, maar geen artikel dat een verkoper daar herkent (24-12-2026: een hygienebox voor het toilet).
GEEN_VOORBEELD = ("klussen ", "witgoed onderdelen")


@lru_cache(maxsize=1)
def rubrieken_voor_vinted() -> frozenset[int]:
    """Marktplaats-rubrieknummers die Omnivaleur ook op Vinted kan plaatsen, uit de tabellen van de extensie zelf.
    Een voorbeeld op de pagina staat op alle vier de kanalen, en Vinted is het strengst (Daniel, 24-12-2026)."""
    from backend.services.platformregels import NIET_OP_VINTED
    ext = Path(__file__).resolve().parents[2] / "extension"
    nummers = re.findall(r'"([^"\n]+)":\s*\{\s*cat1:\s*\d+,\s*cat3:\s*(\d+)', (ext / "background.js").read_text(encoding="utf-8"))
    op_vinted = set(re.findall(r'^\s*"([^"\n]+)":\s*\[', (ext / "content/vinted.js").read_text(encoding="utf-8"), re.M))
    return frozenset(int(nr) for naam, nr in nummers
                     if naam in op_vinted and naam not in NIET_OP_VINTED and not naam.startswith(GEEN_VOORBEELD))


def uit_zoekantwoord(data: dict, verkoper_id: int, zonder: list[str] | tuple = ()) -> tuple[int, list[dict]]:
    """Totaal en voorbeelden, alleen van deze verkoper en met foto.
    Alleen uit rubrieken die ook op Vinted kunnen, en niet wat in `zonder` staat (deel van de titel).
    Bieden mag ook (23-12-2026: een verkoper met 266 advertenties had alleen biedadvertenties); een prijs gaat voor."""
    voorbeelden, gezien = [], set()
    for l in data.get("listings") or []:
        if str((l.get("sellerInformation") or {}).get("sellerId")) != str(verkoper_id):
            continue
        prijs = l.get("priceInfo") or {}
        cent, titel, foto = prijs.get("priceCents"), " ".join(html.unescape(l.get("title") or "").split()), _fotos(l)
        if prijs.get("priceType") == "FAST_BID":
            cent = None
        elif prijs.get("priceType") not in ("FIXED", "MIN_BID") or not isinstance(cent, int) or cent <= 1:
            continue
        if not titel or not foto or titel.lower() in gezien:
            continue
        if l.get("categoryId") not in rubrieken_voor_vinted() or any(z.lower() in titel.lower() for z in zonder):
            continue
        gezien.add(titel.lower())
        voorbeelden.append({"titel": titel[:80], "cent": cent, "foto": foto[0], "fotos": foto, "tekst": _tekst(l),
                            "staat": _kenmerk(l, "condition"), "levering": _kenmerk(l, "delivery")})
    voorbeelden.sort(key=lambda v: v["cent"] is None)
    return int(data.get("totalResultCount") or 0), voorbeelden[:AANTAL_VOORBEELDEN]


def rubrieken(data: dict) -> list[list]:
    """De drie grootste rubrieken van deze verkoper met het aantal advertenties, zoals Marktplaats ze telt."""
    uit = [[str(c["label"]).replace(" | ", ": ")[:40], int(c["histogramCount"])] for f in data.get("facets") or []
           if f.get("type") == "CategoryTreeFacet" for c in f.get("categories") or []
           if c.get("parentId") and c.get("label") and c.get("histogramCount")]
    return sorted(uit, key=lambda x: -x[1])[:3]


def over_verkoper(data: dict, voorbeelden: list[dict]) -> dict:
    """Wat de vragen persoonlijk maakt: hoofdrubriek, werkt hij met Bieden, hoe levert hij, welke naam staat er."""
    cats = [c for f in data.get("facets") or [] if f.get("type") == "CategoryTreeFacet" for c in f.get("categories") or []]
    som: dict = {}
    for c in cats:
        if c.get("parentId"):
            som[c["parentId"]] = som.get(c["parentId"], 0) + int(c.get("histogramCount") or 0)
    top = max(som, key=som.get) if som else None
    rijen = data.get("listings") or []
    bod = sum((x.get("priceInfo") or {}).get("priceType") == "FAST_BID" for x in rijen)
    return {"hoofdrubriek": next((str(c["label"])[:50] for c in cats if c.get("id") == top and c.get("label")), ""),
            "bieden": bool(rijen) and bod * 2 >= len(rijen), "levering": voorbeelden[0]["levering"] if voorbeelden else "",
            "verkoper": str(((rijen or [{}])[0].get("sellerInformation") or {}).get("sellerName") or "")[:40]}


def nieuwe_pagina(naam: str, kanaal: str, aantal: int, voorbeelden: list[dict], voornaam: str = "",
                  rubrieken: list | None = None, over: dict | None = None) -> tuple[str, dict]:
    return secrets.token_urlsafe(12), {**(over or {}),
        "naam": naam[:80], "voornaam": voornaam.strip()[:30], "rubrieken": rubrieken or [], "kanaal": kanaal, "aantal": aantal, "voorbeelden": voorbeelden,
        "gemaakt": datetime.now(timezone.utc).isoformat(), "bezoeken": 0}


def geldig(pagina: dict | None, nu: datetime | None = None) -> bool:
    try:
        gemaakt = datetime.fromisoformat((pagina or {})["gemaakt"])
    except (KeyError, ValueError):
        return False
    return (nu or datetime.now(timezone.utc)) - gemaakt < timedelta(days=DAGEN_GELDIG)


def _getal(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def _prijs(cent: int | None) -> str:
    return "Bieden" if cent is None else f"€ {_getal(cent // 100)},{cent % 100:02d}"


def _per_stuk(aantal: int, prijs: str) -> str:
    cent = float(prijs.removeprefix("€ ").replace(",", ".")) * 100 / max(1, aantal)
    return "Minder dan 1 cent" if cent < 1 else f"Ongeveer {round(cent)} cent"


def _dagen(uren: int) -> str:
    dag = int(uren / 8 + 0.5)
    return "Ongeveer een werkdag." if dag < 2 else f"Dat zijn ongeveer {_getal(dag)} werkdagen van 8 uur."


def vul(sjabloon: str, p: dict) -> str:
    """Alles van buiten gaat door html.escape: titels en namen schrijft de verkoper zelf."""
    n, bron = int(p["aantal"]), p["kanaal"] if p["kanaal"] in KANAALNAAM else "marktplaats"
    e = lambda t: html.escape(str(t), quote=True)  # noqa: E731
    kanalen = [bron, "marktplaats" if bron == "2dehands" else "2dehands", "vinted", "ebay"]
    namen = {**KANAALNAAM, "vinted": "Vinted", "ebay": "eBay"}
    items = [{"titel": v["titel"], "prijs": _prijs(v["cent"]), "foto": v["foto"]} for v in p.get("voorbeelden") or []]
    foto = lambda v, extra="": f'<img class="pp-foto" src="{e(v["foto"])}" alt="" referrerpolicy="no-referrer"{extra}>'  # noqa: E731
    icoon = lambda k: f'<img src="/assets/site/kanaal-{k}.webp" alt="{namen[k]}">'  # noqa: E731
    lampjes = "".join(f'<i class="{"aan eigen" if k == bron else ""}" title="{namen[k]}">{icoon(k)}</i>' for k in kanalen)
    rijen = "".join(f'<div class="pp-rij">{foto(v)}<div><b>{e(v["titel"])}</b><small>{v["prijs"]}</small></div>'
                    f'<div class="pp-kan">{lampjes}</div></div>' for v in items)
    keuzes = "".join(f'<button type="button" aria-pressed="{"false" if i else "true"}" aria-label="{e(v["titel"])}">{foto(v)}</button>'
                     for i, v in enumerate(items))
    winkel = p.get("verkoper") or p.get("naam") or "Jouw winkel"
    vol = [{"fotos": [v["foto"]], "tekst": "", "staat": "", "levering": "", **v, "prijs": _prijs(v["cent"])} for v in p.get("voorbeelden") or []]
    # Per artikel een kant-en-klaar <template>: de foto's laden pas als iemand dat artikel kiest.
    platen = ["".join(va.advertentie(k, v, winkel, p.get("hoofdrubriek") or "") for k in kanalen) for v in vol]
    markt = platen[0] if platen else ""
    sjablonen = "".join(f'<template class="pp-plaat">{x}</template>' for x in platen)
    standen = "".join(f'<button type="button" data-naar="{i}">{icoon(k)}<span>Online</span></button>' for i, k in enumerate(kanalen))
    chips = "".join(f"<li><b>{_getal(int(a))}</b> {e(r)}</li>" for r, a in p.get("rubrieken") or [])
    plan, prijs = plan_voor(n)
    uren = max(1, int(n * 3 * MINUTEN_PER_ADVERTENTIE / 60 + 0.5))
    voornaam, naam = e(p.get("voornaam") or ""), e(p.get("naam") or "je winkel")
    waarden = {
        "NAAM": naam, "AANTAL": _getal(n), "KANAAL": namen[bron], "ANDERS": namen[kanalen[1]], "RIJEN": rijen, "KEUZES": keuzes, "MARKT": markt,
        "KOP": f"{voornaam}, zet {naam} op vier plekken tegelijk." if voornaam else f"Zet {naam} op vier plekken tegelijk.",
        "SLOT": f"{voornaam}, probeer het met je eigen aanbod" if voornaam else "Probeer het met je eigen aanbod",
        "CHIPS": f'<ul class="pp-chips" aria-label="Je grootste rubrieken">{chips}</ul>' if chips else "",
        "SJABLONEN": sjablonen, "STANDEN": standen,
        "VRAGENKOP": f"{voornaam}, dit wil je vast nog weten" if voornaam else "Dit wil je vast nog weten",
        "VRAGEN": "".join(f"<details{' open' if i < 2 else ''}><summary>{e(v)}</summary><div>{e(a)}</div></details>" for i, (v, a) in
                          enumerate(vv.vragen(p, bron, plan, prijs, _per_stuk(n, prijs)))),
        "PLAN": plan, "PRIJS": prijs, "PERSTUK": _per_stuk(n, prijs), "MINUTEN": str(MINUTEN_PER_ADVERTENTIE),
        "UREN": _getal(uren), "DAGEN": _dagen(uren),
        "DATA": json.dumps({"aantal": n})}
    return re.sub(r"\[\[([A-Z]+)\]\]", lambda m: waarden[m.group(1)], sjabloon)


def lees(code: str) -> dict | None:
    from backend.database import get_admin_db
    if not CODE.match(code):
        return None
    rij = get_admin_db().table("leadgen_opslag").select("inhoud").eq("naam", "voorraad:" + code).execute().data
    return rij[0].get("inhoud") if rij else None


def bewaar(code: str, pagina: dict) -> None:
    from backend.database import get_admin_db
    get_admin_db().table("leadgen_opslag").upsert(
        {"naam": "voorraad:" + code, "inhoud": pagina}, on_conflict="naam").execute()


def tel_bezoek(code: str) -> None:
    import logging
    try:
        p = lees(code)
        if p:
            nu = datetime.now(timezone.utc).isoformat()
            bewaar(code, {**p, "bezoeken": int(p.get("bezoeken") or 0) + 1,
                          "eerste_bezoek": p.get("eerste_bezoek") or nu, "laatste_bezoek": nu})
    except Exception as e:  # noqa: BLE001 - tellen mag nooit een pagina breken
        logging.getLogger(__name__).warning("Voorraadbezoek niet geteld: %s", type(e).__name__)
