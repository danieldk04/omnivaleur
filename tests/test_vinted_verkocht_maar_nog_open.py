"""Verkocht geboekt "op Vinted" terwijl de advertentie daar nog openstaat.

De Juiste Toon, 11-12-2026: 47 artikelen stonden bij ons als verkocht en bij
Vinted nog gewoon te koop, omdat de verkocht-rij Vinted afsloot voor elke
verwijdering. Een daar verkochte advertentie sluit Vinted zelf, dus open = niet
daar verkocht = weghalen.
"""
import asyncio
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.api import jobs as J  # noqa: E402


class _Q:
    def __init__(self, db, tabel):
        self.db, self.tabel, self.filters, self.ins, self.nieuw = db, tabel, {}, {}, None

    def select(self, *_a): return self
    def eq(self, k, v): self.filters[k] = v; return self
    def in_(self, k, v): self.ins[k] = list(v); return self
    def limit(self, _n): return self
    def insert(self, v): self.nieuw = v; return self

    def execute(self):
        rijen = self.db[self.tabel]
        if self.nieuw is not None:
            rijen.append({**self.nieuw, "created_at": datetime.now(timezone.utc).isoformat()})
            return type("R", (), {"data": [self.nieuw]})()
        data = [r for r in rijen if all(r.get(k) == v for k, v in self.filters.items())
                and all(r.get(k) in v for k, v in self.ins.items())]
        return type("R", (), {"data": data})()


class _DB(dict):
    def table(self, naam): return _Q(self, naam)


def _oud(uren):
    return (datetime.now(timezone.utc) - timedelta(hours=uren)).isoformat()


def _draai(db, scraped, monkeypatch):
    async def _naast(fn, **_k): return fn()
    monkeypatch.setattr(J, "naast_de_lus", _naast)
    monkeypatch.setattr(J, "fetch_all_in", lambda bouw, k, v, *a, **kw: bouw().in_(k, v).execute().data)
    return asyncio.run(J._haal_verkochte_open_advertenties_weg(
        db, "u", scraped, ["a"], vanaf=datetime.now(timezone.utc) - timedelta(days=30)))


def _db(sold_at, extra=()):
    return _DB(items=[{"id": "a", "title": "Kleed"}], jobs=[], listings=[
        {"id": "1", "item_id": "a", "platform": "vinted", "platform_listing_id": "11",
         "status": "sold", "sold_at": sold_at}, *extra])


OPEN = [{"platform_listing_id": "11", "is_closed": False}]


def test_open_na_verkoop_wordt_verwijderd_en_maar_een_keer(monkeypatch):
    db = _db(_oud(7))
    assert _draai(db, OPEN, monkeypatch) == 1
    assert db["jobs"][0]["action"] == "delete"
    assert db["jobs"][0]["payload"]["platform_listing_id"] == "11"
    assert db["listings"][0]["status"] == "sold"          # de verkoop blijft geboekt
    assert _draai(db, OPEN, monkeypatch) == 0


def test_echt_op_vinted_verkocht_blijft_staan(monkeypatch):
    gesloten = [{"platform_listing_id": "11", "is_closed": True}]
    assert _draai(_db(_oud(7)), gesloten, monkeypatch) == 0


def test_net_geboekt_of_van_voor_de_ingangsdatum_blijft_staan(monkeypatch):
    assert _draai(_db(_oud(1)), OPEN, monkeypatch) == 0
    assert _draai(_db(_oud(24 * 60)), OPEN, monkeypatch) == 0


def test_levende_rij_met_hetzelfde_nummer_blijft_staan(monkeypatch):
    live = {"id": "2", "item_id": "a", "platform": "vinted", "platform_listing_id": "11",
            "status": "active"}
    assert _draai(_db(_oud(7), [live]), OPEN, monkeypatch) == 0
