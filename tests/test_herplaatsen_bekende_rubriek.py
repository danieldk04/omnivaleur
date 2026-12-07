"""Herplaatsen onthoudt de rubriek als Marktplaats onze server weigert.

GEMETEN 07-12-2026. Na een 403 vraagt de server 15 minuten niets, en elke
herplaatsing in dat venster ging zonder mp_category de deur uit (06-12 18:00:
81 van 81). Van 108 nagekeken stonden er 16 daarna in een andere rubriek.

Draaien: python3 -m pytest tests/test_herplaatsen_bekende_rubriek.py
"""
import asyncio
from types import SimpleNamespace

import pytest

from backend.services import crosslist, mp_enrich, relist as R
from tests.test_herplaatsen_slottekst import ITEM, _DB

NATUUR = {"l1": 201, "l2": 220, "l1_naam": "Boeken", "l2_naam": "Natuur"}
GERADEN = {"l1": 1, "l2": 3, "l1_naam": "Antiek", "l2_naam": "Boeken en Bijbels"}
BOEK = {**ITEM, "category": "antiek boeken en bijbels"}


class _Jobs(_DB):
    def __init__(self, item, eerder):
        super().__init__(item)
        self.eerder = eerder

    def table(self, naam):
        q = super().table(naam)
        if naam != "jobs":
            return q
        eerder, oud = self.eerder, q.execute
        vraag = {}

        def select(kolommen="", *a, **k):
            vraag["kolommen"] = kolommen
            return q

        def execute():
            # Alleen de vraag van _bekende_rubriek; de rest (loopt er al een?) is leeg.
            if q.op == "select" and "payload->mp_category" in vraag.get("kolommen", ""):
                return SimpleNamespace(data=list(eerder), count=0)
            return oud()
        q.select = select
        q.execute = execute
        return q


def _rij(mc, categorie="antiek boeken en bijbels", vervangt=None):
    return {"mp_category": mc, "category": categorie, "_vervangt_listing_id": vervangt,
            "payload": {"title": "t"}, "created_at": "2026-11-01T00:00:00+00:00"}


@pytest.fixture
def herplaats(monkeypatch):
    async def vertaling(item, platform):
        return dict(item)
    monkeypatch.setattr(crosslist, "localize_item_for_platform", vertaling)
    monkeypatch.setattr(crosslist, "slotteksten_van", lambda uid: ("", ""))

    def doe(eerder, live=None):
        async def pagina(url):
            return {"mp_category": live} if live else {}

        async def zoek(*a, **k):
            return {}
        monkeypatch.setattr(mp_enrich, "advertentie_kenmerken", pagina)
        monkeypatch.setattr(mp_enrich, "kenmerken_via_zoeken", zoek)
        db = _Jobs(dict(BOEK), eerder)
        monkeypatch.setattr(R, "get_db", lambda: db)
        asyncio.run(R.refresh_listing("i1", "marktplaats", "u1", "relist"))
        return next(r for t, r in db.ingevoegd
                    if t == "jobs" and r.get("action") == "create")["payload"].get("mp_category")
    return doe


def test_geweigerd_dan_de_rubriek_van_de_vorige_plaatsing(herplaats):
    assert herplaats([_rij(NATUUR)]) == NATUUR


def test_leesbaar_dan_wint_de_advertentie_zelf(herplaats):
    assert herplaats([_rij(NATUUR)], live=GERADEN) == GERADEN


def test_na_een_geraden_herplaatsing_terug_naar_de_oude_rubriek(herplaats):
    assert herplaats([_rij(None, vervangt="l0"), _rij(NATUUR)], live=GERADEN) == NATUUR


def test_andere_eigen_categorie_dan_niets_overnemen(herplaats):
    assert herplaats([_rij(NATUUR, categorie="boeken natuur")]) is None


def test_nooit_eerder_geplaatst_verandert_niets(herplaats):
    assert herplaats([]) is None
