"""Producten lezen uit een Magento-exportbestand (System > Data Transfer > Export, CSV).

Echt bestand van Papa's Plectrums (29-11-2026, 9.093 rijen, 89 kolommen). Magento 2 geeft:
- prijzen zonder btw (kolom price); klanten zien en verkopen met btw, dus hier x 1,21;
- foto's als relatief pad (/import/d/a/naam.jpg); volledig adres = winkel + /media/catalog/product + pad;
- product_online 1 = zichtbaar, 2 = uitgeschakeld; is_in_stock 0 = uitverkocht;
- extra eigenschappen in 'additional_attributes' als sleutel=waarde,sleutel=waarde.
Geeft dezelfde vorm als webshop_lezer.lees_product, zodat winkel_inlezen er niets van hoeft te weten.
"""
from __future__ import annotations

import csv
import html
import re
from pathlib import Path

from backend.platforms.webshop_lezer import _tekst, normaliseer

BTW = 1.21
FOTO_PAD = "/media/catalog/product"


def _eigenschappen(tekst: str) -> dict[str, str]:
    uit: dict[str, str] = {}
    for stuk in re.split(r",(?=[A-Za-z0-9_]+=)", tekst or ""):
        if "=" in stuk:
            k, _, v = stuk.partition("=")
            uit[k.strip()] = v.strip()
    return uit


def lees_bestand(pad: str | Path, winkel: str) -> list[dict]:
    basis = normaliseer(winkel).rstrip("/")
    csv.field_size_limit(10**9)
    producten: list[dict] = []
    with open(pad, newline="", encoding="utf-8-sig") as f:
        for rij in csv.DictReader(f):
            if (rij.get("store_view_code") or "").strip():
                continue  # taalversies van hetzelfde product
            titel = html.unescape((rij.get("name") or "").strip())
            if not titel or not rij.get("sku"):
                continue
            try:
                prijs = round(float(rij.get("price") or 0) * BTW, 2)
            except ValueError:
                prijs = 0.0
            paden: list[str] = []
            for p in [rij.get("base_image", "")] + (rij.get("additional_images") or "").split(","):
                p = p.strip()
                if p and p != "no_selection" and p not in paden:
                    paden.append(p)
            fotos = [basis + FOTO_PAD + (p if p.startswith("/") else "/" + p) for p in paden]
            omschrijving = _tekst(rij.get("description") or "") or _tekst(rij.get("short_description") or "") or None
            extra = _eigenschappen(rij.get("additional_attributes", ""))
            producten.append({
                "platform_listing_id": rij["sku"].strip(),
                "platform_listing_url": f"{basis}/{rij.get('url_key', '')}",
                "title": titel,
                "price": prijs,
                "photo_url": fotos[0] if fotos else None,
                "photo_urls": fotos,
                "description": omschrijving,
                "is_closed": rij.get("product_online") != "1" or rij.get("is_in_stock") != "1",
                "sku": rij["sku"].strip(),
                "brand": extra.get("manufacturer") or None,
                "condition": "new",  # Egbert: alles wat hij verkoopt is nieuw
                "categorie": (rij.get("categories") or "").split(",")[0],
            })
    return producten
