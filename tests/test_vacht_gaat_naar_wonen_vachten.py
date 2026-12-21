"""Toon, 21-12-2026: geimporteerde vachten landden in "wonen overige huis en inrichting",
een rubriek die bij hem geld kost op Marktplaats/2dehands. Draaien:
python -m pytest tests/test_vacht_gaat_naar_wonen_vachten.py"""
import asyncio
import pytest
from backend.api import imports as imp


@pytest.mark.parametrize("titel", [
    "Schapenvacht bonte bergschaap", "Tibetaans schapenvacht roze kussen",
    "2 STUKS Lamsvachten 45 EURO", "schapenvachtjes 2 stuks 35 euro",
    "Originele Schapenvacht rond 2 stuks 20 eur",
])
def test_vacht_wordt_herkend(titel):
    assert imp._is_vacht(titel) is True


@pytest.mark.parametrize("titel", ["Oosters tapijtkussen 40/40 cm", "Vachtvest dames", None])
def test_geen_vacht(titel):
    assert imp._is_vacht(titel) is False


def test_model_zegt_overige_tekst_wint(monkeypatch):
    async def nep(*a, **k):
        return {"gender": "wonen", "category": "wonen overige huis en inrichting"}
    monkeypatch.setattr(imp, "_classify_with_claude", nep)
    uit = asyncio.run(imp._infer_attributes_smart("Schapenvacht bonte bergschaap", None))
    assert uit["category"] == "wonen vachten"


def test_andere_wonen_rubriek_blijft(monkeypatch):
    async def nep(*a, **k):
        return {"gender": "wonen", "category": "wonen vazen"}
    monkeypatch.setattr(imp, "_classify_with_claude", nep)
    uit = asyncio.run(imp._infer_attributes_smart("Schapenvacht vaas", None))
    assert uit["category"] == "wonen vazen"
