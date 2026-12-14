"""Twee WooCommerce-producten zijn twee stukken.

14-12-2026, Deco & Stones: zeventien unieke agaten "Agaat op standaard" werden
na doornummeren in de winkel nog steeds bij het eerste artikel voorgesteld
(bewaarde suggestie), met "Zelfde stuk, koppelen" als eerste knop. Ze koppelde
ze alle zeventien en zag ze niet meer terug.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.api.imports import _match_candidate  # noqa: E402

ITEM = {"id": "agaat-1", "title": "Agaat op standaard", "sku": "#2924", "price": 39.0}
LISTINGS = {("woocommerce", "2924"): "agaat-1"}


def _cand(titel, prijs=25.0, pid="2942", platform="woocommerce"):
    return {"platform": platform, "platform_listing_id": pid, "title": titel,
            "price": prijs, "suggested_item_id": "agaat-1"}


def test_bewaarde_suggestie_telt_niet_voor_een_ander_product():
    assert _match_candidate(_cand("Agaat op standaard # 2"), [ITEM], LISTINGS) == (None, None)


def test_ook_niet_bij_exact_dezelfde_titel_en_prijs():
    assert _match_candidate(_cand("Agaat op standaard", 39.0), [ITEM], LISTINGS) == (None, None)


def test_hetzelfde_product_blijft_gekoppeld():
    assert _match_candidate(_cand("Agaat op standaard # 1", pid="2924"), [ITEM], LISTINGS) \
        == ("agaat-1", "same_listing")


def test_ander_kanaal_koppelt_nog_op_titel():
    cand = _cand("Agaat op standaard", 39.0, pid="m1", platform="marktplaats")
    assert _match_candidate(cand, [ITEM], LISTINGS) == ("agaat-1", "same_title")
