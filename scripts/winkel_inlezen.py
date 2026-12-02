#!/usr/bin/env python3
"""Een webshop zonder koppeling (JouwWeb e.d.) inlezen als service voor één klant.

  lijst ADRES                      toont wat er gelezen wordt, schrijft niets
  importeer ADRES --user-id UUID   zelfde, en zet de artikelen in dat account
                                   (alleen met --uitvoeren; zonder is het een proef)
  csv BESTAND --winkel ADRES --user-id UUID [--max-prijs 5] [--max-aantal 500] [--categorie TEKST]
                                   Magento-exportbestand van de klant (zie platforms/magento_csv.py);
                                   titels die al in het account staan worden overgeslagen

Alleen voor een klant die erom gevraagd heeft en alleen NA zijn aanmelding. Wat al
in het account staat (zelfde artikelnummer) wordt nooit overschreven of dubbel gemaakt.
Verkochte producten (uitverkocht in de winkel) worden niet meegenomen.
"""
from __future__ import annotations

import argparse
import asyncio
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.models import ItemCreate  # noqa: E402
from backend.platforms.webshop_lezer import WinkelFout, lees_winkel  # noqa: E402


def naar_artikel(p: dict) -> dict:
    """Een gelezen product in de vorm van een Omnivaleur-artikel.

    Staat en rubriek weten we niet uit de winkel; de staat blijft de standaard
    ("good") en de rubriek bepaalt de plaatsing zelf, zoals bij elk ander artikel."""
    return ItemCreate(
        title=(p["title"] or "")[:100],
        description=p.get("description"),
        price=p["price"],
        sku=p.get("sku") or p["platform_listing_id"],
        photo_urls=p.get("photo_urls") or [],
        brand=p.get("brand"),
        condition=p.get("condition") or "good",
    ).model_dump()


def lees(adres: str) -> tuple[list[dict], list[dict]]:
    producten, mislukt = lees_winkel(adres)
    if mislukt:
        print(f"LET OP: {len(mislukt)} pagina's niet gelezen, bijvoorbeeld {mislukt[0]}")
    te_koop = [p for p in producten if not p["is_closed"] and p.get("price")]
    overgeslagen = [p for p in producten if p not in te_koop]
    return te_koop, overgeslagen


def lees_csv(a) -> tuple[list[dict], list[dict]]:
    import re

    from backend.database import get_db
    from backend.platforms.magento_csv import lees_bestand

    norm = lambda t: re.sub(r"\W+", " ", (t or "").lower()).strip()  # noqa: E731
    db = get_db()
    titels: set[str] = set()
    van = 0
    while True:
        blok = db.table("items").select("title").eq("user_id", a.user_id).range(van, van + 999).execute().data or []
        titels |= {norm(r["title"]) for r in blok}
        van += 1000
        if len(blok) < 1000:
            break
    alles = lees_bestand(a.adres, a.winkel)
    te_koop = [p for p in alles if not p["is_closed"] and p.get("price")]
    nieuw = [p for p in te_koop if norm(p["title"]) not in titels]
    print(f"{len(alles)} in het bestand, {len(te_koop)} te koop, {len(te_koop) - len(nieuw)} staan al in het account (zelfde titel)")
    if a.max_prijs is not None:
        nieuw = [p for p in nieuw if p["price"] <= a.max_prijs]
    if a.categorie:
        nieuw = [p for p in nieuw if a.categorie.lower() in p["categorie"].lower()]
    print(f"{len(nieuw)} voldoen aan de gekozen grenzen, hoogstens {a.max_aantal} worden genomen")
    nieuw = nieuw[: a.max_aantal]
    return nieuw, [p for p in alles if p not in nieuw]


def rapport(te_koop: list[dict], overgeslagen: list[dict]) -> list[dict]:
    artikelen = [naar_artikel(p) for p in te_koop]
    # Twee producten met hetzelfde artikelnummer (haar eigen vergissing, 2 van 154):
    # een nummer is per account uniek, dus het tweede krijgt het productnummer erachter.
    gezien: set[str] = set()
    dubbel = 0
    for a, p in zip(artikelen, te_koop):
        if a["sku"] in gezien:
            a["sku"] = f"{a['sku']}-{p['platform_listing_id']}"
            dubbel += 1
        gezien.add(a["sku"])
    print(f"{len(artikelen)} artikelen klaar, {len(overgeslagen)} overgeslagen (uitverkocht of zonder prijs)")
    print(f"foto's: {sum(len(a['photo_urls']) for a in artikelen)} in totaal, "
          f"min {min(len(a['photo_urls']) for a in artikelen)} per artikel")
    print(f"dubbele artikelnummers hernoemd: {dubbel}; unieke nummers: {len({a['sku'] for a in artikelen})}")
    return artikelen


async def zet_in_account(artikelen: list[dict], user_id: str) -> None:
    from backend.database import get_db
    from backend.services.photo_mirror import mirror_photos_bulk

    db = get_db()
    bestaand = {r["sku"] for r in (db.table("items").select("sku").eq("user_id", user_id).execute().data or [])}
    nieuw = [a for a in artikelen if a["sku"] not in bestaand]
    print(f"{len(artikelen) - len(nieuw)} staan er al (zelfde artikelnummer), {len(nieuw)} komen erbij")
    fotos = await mirror_photos_bulk([a["photo_urls"] for a in nieuw], user_id)
    for a, f in zip(nieuw, fotos):
        a["photo_urls"] = f or a["photo_urls"]
        a["id"] = str(uuid.uuid4())
        a["user_id"] = user_id
    for i in range(0, len(nieuw), 50):
        db.table("items").insert(nieuw[i:i + 50]).execute()
    print(f"klaar: {len(nieuw)} artikelen aangemaakt")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("opdracht", choices=["lijst", "importeer", "csv"])
    ap.add_argument("adres", help="webshopadres, of bij csv het bestand")
    ap.add_argument("--user-id")
    ap.add_argument("--uitvoeren", action="store_true")
    ap.add_argument("--winkel", help="alleen csv: adres van de webshop (voor de foto's)")
    ap.add_argument("--max-prijs", type=float, help="alleen csv: verkoopprijs incl. btw tot en met dit bedrag")
    ap.add_argument("--max-aantal", type=int, default=500, help="alleen csv: ten hoogste zoveel artikelen (standaard 500)")
    ap.add_argument("--categorie", help="alleen csv: tekst die in de categorie moet voorkomen")
    a = ap.parse_args()
    if a.opdracht == "csv":
        if not (a.winkel and a.user_id):
            sys.exit("--winkel en --user-id ontbreken")
        te_koop, overgeslagen = lees_csv(a)
        artikelen = rapport(te_koop, overgeslagen)
        if not a.uitvoeren:
            print("PROEF: niets geschreven. Voeg --uitvoeren toe om echt te importeren.")
            return
        asyncio.run(zet_in_account(artikelen, a.user_id))
        return
    try:
        te_koop, overgeslagen = lees(a.adres)
    except WinkelFout as e:
        sys.exit(f"Mislukt: {e}")
    artikelen = rapport(te_koop, overgeslagen)
    if a.opdracht == "importeer":
        if not a.user_id:
            sys.exit("--user-id ontbreekt")
        if not a.uitvoeren:
            print("PROEF: niets geschreven. Voeg --uitvoeren toe om echt te importeren.")
            return
        asyncio.run(zet_in_account(artikelen, a.user_id))


if __name__ == "__main__":
    main()
