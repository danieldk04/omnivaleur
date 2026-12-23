#!/usr/bin/env python3
"""Proef: persoonlijke voorraadpagina tegen de algemene video (Daniel, 23-12-2026).

  maak ADRES [--opvolging]   loot de lead en geeft de link voor de mail (verstuurt niets)
  stand                      aantallen per groep, zonder adressen
  weg ADRES                  haalt de pagina van deze lead weg

Alleen voor leads die zelf antwoordden. --opvolging: de lead kreeg de video al, dus die telt niet mee in de loting.
"""
import argparse
import asyncio
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.services import voorraadpagina as vp  # noqa: E402
from backend.services import week_dashboard as wd  # noqa: E402

SITE = "https://omnivaleur.com"
PROEF = "voorraad_proef"


def _bewaar_proef(proef: dict) -> None:
    from backend.database import get_admin_db
    get_admin_db().table("leadgen_opslag").upsert({"naam": PROEF, "inhoud": proef}, on_conflict="naam").execute()


async def _haal(verkoper: int, kanaal: str) -> dict:
    import httpx
    from backend.services import mp_enrich as m
    async with httpx.AsyncClient(timeout=15) as c:
        return await m._json(c, m.ZOEK_PER_PLATFORM[kanaal][0], {"sellerIds[]": verkoper, "limit": 30, "offset": 0})


def maak(adres: str, opvolging: bool = False) -> dict:
    adres = adres.strip().lower()
    proef = wd._leadgen(PROEF) or {}
    if adres in proef:
        return proef[adres]
    reacties = [r for r in wd._leadgen("mail_reacties") or [] if str(r.get("adres", "")).lower() == adres]
    if not reacties:
        return {"groep": "geen", "reden": "heeft niet zelf geantwoord"}
    if any(r.get("soort") in ("afwijzing", "afmelding") for r in reacties):
        return {"groep": "geen", "reden": "zei nee of meldde zich af"}
    lead, kanaal = None, None
    for lijst, k in (("mp_leads", "marktplaats"), ("2dh_leads", "2dehands")):
        lead = next((x for x in wd._leadgen(lijst) or [] if str(x.get("email") or "").lower() == adres), None)
        if lead:
            kanaal = k
            break
    if not lead or not lead.get("seller_id"):
        return {"groep": "geen", "reden": "geen verkopersnummer, stuur de video"}
    aantal, voorbeelden = vp.uit_zoekantwoord(asyncio.run(_haal(lead["seller_id"], kanaal)), lead["seller_id"])
    if aantal < vp.MIN_ADVERTENTIES or len(voorbeelden) < 3:
        return {"groep": "geen", "reden": f"te weinig om te tonen ({aantal} advertenties), stuur de video"}
    # Pas na deze keuring loten: anders verschillen de groepen al voor de proef begint.
    uit = {"groep": "opvolging" if opvolging else vp.groep(adres), "aantal": aantal,
           "op": datetime.now(timezone.utc).isoformat()}
    if uit["groep"] != "video":
        naam = lead.get("handelsnaam") or lead.get("name") or lead.get("full_name") or ""
        code, pagina = vp.nieuwe_pagina(naam, kanaal, aantal, voorbeelden)
        vp.bewaar(code, pagina)
        uit.update(code=code, link=f"{SITE}/jouw/{code}")
    else:
        uit["link"] = f"{SITE}/mp"
    proef[adres] = uit
    _bewaar_proef(proef)
    return uit


def stand() -> dict:
    proef = wd._leadgen(PROEF) or {}
    adressen = {(u["email"] or "").lower(): u["id"] for u in wd._gebruikers()} if proef else {}
    uit: dict[str, dict] = {}
    for adres, r in proef.items():
        g = uit.setdefault(r["groep"], {"leads": 0, "bekeken": 0, "account": 0, "account_100plus": 0})
        g["leads"] += 1
        if r.get("code"):
            g["bekeken"] += bool((vp.lees(r["code"]) or {}).get("bezoeken"))
        if adres in adressen:
            g["account"] += 1
            n = wd._db().table("items").select("id", count="exact").eq("user_id", adressen[adres]).limit(1).execute().count
            g["account_100plus"] += (n or 0) >= 100
    return uit


def weg(adres: str) -> str:
    proef = wd._leadgen(PROEF) or {}
    code = (proef.get(adres.strip().lower()) or {}).get("code")
    if not code:
        return "geen pagina voor dit adres"
    wd._db().table("leadgen_opslag").delete().eq("naam", "voorraad:" + code).execute()
    return "pagina weg"


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = a.add_subparsers(dest="wat", required=True)
    m = s.add_parser("maak")
    m.add_argument("adres")
    m.add_argument("--opvolging", action="store_true")
    s.add_parser("stand")
    s.add_parser("weg").add_argument("adres")
    x = a.parse_args()
    print(maak(x.adres, x.opvolging) if x.wat == "maak" else stand() if x.wat == "stand" else weg(x.adres))
