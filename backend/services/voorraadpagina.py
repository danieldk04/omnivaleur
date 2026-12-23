"""Persoonlijke voorraadpagina voor een lead die op onze mail antwoordde (Daniel, 23-12-2026).

Proef tegen de algemene video: wie wordt vaker klant? De pagina (/jouw/<code>) toont alleen
wat de verkoper zelf openbaar op Marktplaats of 2dehands heeft staan. Alleen maken voor wie
zelf antwoordde. De code is willekeurig, de pagina staat niet in Google en vervalt na 60 dagen.
"""
from __future__ import annotations

import hashlib
import html
import re
import secrets
from datetime import datetime, timedelta, timezone

DAGEN_GELDIG = 60
MIN_ADVERTENTIES = 20
AANTAL_VOORBEELDEN = 6
MINUTEN_PER_ADVERTENTIE = 4
CODE = re.compile(r"^[A-Za-z0-9_-]{12,32}$")
KANAALNAAM = {"marktplaats": "Marktplaats", "2dehands": "2dehands"}
FOTO_HOSTS = ("marktplaats.com", "marktplaats.nl", "2dehands.be", "2dehands.com", "2ememain.be")
# Openbare prijzen vanaf 01-01-2027 (frontend/nl.html). Light is voor particulieren en hoort hier niet.
PLANNEN = ((250, "Pro", "€ 19,99"), (1500, "Plus", "€ 29,99"), (None, "Ultra", "€ 49,00"))


def groep(email: str) -> str:
    """Vaste loting per adres: dezelfde lead valt altijd in dezelfde groep."""
    h = hashlib.sha256(("voorraadproef-1:" + email.strip().lower()).encode()).digest()
    return "voorraad" if h[0] % 2 == 0 else "video"


def plan_voor(aantal: int) -> tuple[str, str]:
    return next((naam, prijs) for grens, naam, prijs in PLANNEN if grens is None or aantal <= grens)


def _foto(l: dict) -> str | None:
    from urllib.parse import urlparse
    url = ((l.get("pictures") or [{}])[0] or {}).get("largeUrl") or (l.get("imageUrls") or [""])[0] or ""
    url = "https:" + url if url.startswith("//") else url
    host = (urlparse(url).hostname or "").lower()
    ok = url.startswith("https://") and any(host == h or host.endswith("." + h) for h in FOTO_HOSTS)
    return url if ok else None


def uit_zoekantwoord(data: dict, verkoper_id: int) -> tuple[int, list[dict]]:
    """Totaal en voorbeelden, alleen van deze verkoper en met foto.
    Bieden mag ook (23-12-2026: een verkoper met 266 advertenties had alleen biedadvertenties); een prijs gaat voor."""
    voorbeelden, gezien = [], set()
    for l in data.get("listings") or []:
        if str((l.get("sellerInformation") or {}).get("sellerId")) != str(verkoper_id):
            continue
        prijs = l.get("priceInfo") or {}
        cent, titel, foto = prijs.get("priceCents"), " ".join(html.unescape(l.get("title") or "").split()), _foto(l)
        if prijs.get("priceType") == "FAST_BID":
            cent = None
        elif prijs.get("priceType") not in ("FIXED", "MIN_BID") or not isinstance(cent, int) or cent <= 1:
            continue
        if not titel or not foto or titel.lower() in gezien:
            continue
        gezien.add(titel.lower())
        voorbeelden.append({"titel": titel[:80], "cent": cent, "foto": foto})
    voorbeelden.sort(key=lambda v: v["cent"] is None)
    return int(data.get("totalResultCount") or 0), voorbeelden[:AANTAL_VOORBEELDEN]


def nieuwe_pagina(naam: str, kanaal: str, aantal: int, voorbeelden: list[dict]) -> tuple[str, dict]:
    return secrets.token_urlsafe(12), {
        "naam": naam[:80], "kanaal": kanaal, "aantal": aantal, "voorbeelden": voorbeelden,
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


def vul(sjabloon: str, p: dict) -> str:
    """Alles van buiten gaat door html.escape: titels en namen schrijft de verkoper zelf."""
    n, kanaal = int(p["aantal"]), KANAALNAAM.get(p["kanaal"], "Marktplaats")
    anders = "Marktplaats" if p["kanaal"] == "2dehands" else "2dehands"
    plan, prijs = plan_voor(n)
    kaarten = "".join(
        f'<li><img src="{html.escape(v["foto"], quote=True)}" alt="" loading="lazy" referrerpolicy="no-referrer">'
        f'<div><b>{html.escape(v["titel"])}</b><span>{_prijs(v["cent"])}</span>'
        f'<small>Staat op {kanaal}</small></div></li>' for v in p.get("voorbeelden") or [])
    waarden = {"NAAM": html.escape(p.get("naam") or "je winkel"), "AANTAL": _getal(n), "KANAAL": kanaal, "ANDERS": anders,
               "KAARTEN": kaarten, "PLAN": plan, "PRIJS": prijs, "MINUTEN": str(MINUTEN_PER_ADVERTENTIE),
               "UREN": _getal(max(1, round(n * MINUTEN_PER_ADVERTENTIE / 60)))}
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
