"""De openbare verkoperslijst geeft hooguit 30 advertenties per zoekvraag.

WAAROM (03-12-2026, klantfoutenronde): Marktplaats en 2dehands antwoorden op
limit=100 met 30 advertenties. Met stappen van 100 misten we 70 van elke 100
(verkoper 7081476: 330 van 1072 gezien) en haal_advertenties stopte al na de
eerste groep, omdat 30 < 100 als "laatste pagina" gold. De nacontrole meldde
daardoor dagenlang "meting mislukt" bij elke klant, en Goudlief kreeg 2394
valse 'weg'.
"""
import asyncio

from backend.services import mp_enrich

TOTAAL = 250


def _nep_zoek(params):
    off = int(params.get("offset") or 0)
    lim = min(int(params.get("limit") or 30), 30)   # zoals het platform nu doet
    rijen = [{"itemId": f"m{1000 + i}", "title": f"Artikel nummer {i}",
              "priceInfo": {"priceCents": 1000 + i, "priceType": "FIXED"},
              "vipUrl": f"/v/x/m{1000 + i}"}
             for i in range(off, min(off + lim, TOTAAL))]
    return {"listings": rijen, "totalResultCount": TOTAAL}


def test_haal_advertenties_haalt_de_hele_lijst(monkeypatch):
    async def nep_json(client, url, params=None):
        return _nep_zoek(params or {})

    async def geen_slaap(_s):
        return None

    monkeypatch.setattr(mp_enrich, "_json", nep_json)
    monkeypatch.setattr(mp_enrich.asyncio, "sleep", geen_slaap)
    per_id: dict = {}
    uit = asyncio.run(mp_enrich.haal_advertenties(None, 1, per_id=per_id))
    assert len(per_id) == TOTAAL
    assert len(uit) == TOTAAL


def test_pagina_past_binnen_de_grens_van_het_platform():
    assert mp_enrich.PAGINA <= 30
    assert mp_enrich.MAX_PAGINAS * mp_enrich.PAGINA >= 5000
