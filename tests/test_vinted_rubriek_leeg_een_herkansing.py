"""Vinted "Kies een subcategorie" (rubriek nooit gekozen) gaat eenmalig terug in de wachtrij.

GEMETEN 05-12-2026, De Juiste Toon (96e30080): 6 van 28 Vinted-plaatsingen faalden zo,
dezelfde rubrieken lukten in dezelfde ronde ook. Er wordt dan niets geplaatst, dus
opnieuw proberen kan niet dubbel plaatsen.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import backend.api.jobs as J  # noqa: E402

FOUT = ('Error: Not published — complete the fields marked in red and click publish yourself. '
        'Kies een subcategorie | No field is marked invalid. | Still on /items/new, knop "Toevoegen" '
        '| Attribute fields:  | Price field: LEEG')


class _Vraag:
    def __init__(self, db):
        self.db, self.w, self.f = db, None, {}

    def update(self, w):
        self.w = w
        return self

    def eq(self, k, v):
        self.f[k] = v
        return self

    def execute(self):
        if self.w is not None:
            self.db.geschreven.append((self.f.get("id"), self.w))
        return type("R", (), {"data": []})()


class _DB:
    def __init__(self):
        self.geschreven = []

    def table(self, _n):
        return _Vraag(self)


def _job(**kw):
    return {"action": "create", "platform": "vinted", "payload": {"title": "x"}, **kw}


def test_eerste_keer_gaat_terug_in_de_wachtrij():
    db = _DB()
    assert J._vinted_rubriek_herkansing(db, "j1", _job(), {"error": FOUT}) is True
    (doel, w), = db.geschreven
    assert doel == "j1" and w["status"] == "pending" and w["claimed_at"] is None
    assert w["result"] is None and w["payload"]["_vinted_rubriek_pogingen"] == 1


def test_tweede_keer_blijft_een_gewone_fout():
    db = _DB()
    job = _job(payload={"_vinted_rubriek_pogingen": 1})
    assert J._vinted_rubriek_herkansing(db, "j1", job, {"error": FOUT}) is False
    assert db.geschreven == []


def test_andere_fouten_en_kanalen_blijven_met_rust():
    db = _DB()
    assert not J._vinted_rubriek_herkansing(db, "j", _job(), {"error": "Error: You are not signed in to Vinted"})
    assert not J._vinted_rubriek_herkansing(db, "j", _job(platform="marktplaats"), {"error": FOUT})
    assert not J._vinted_rubriek_herkansing(db, "j", _job(action="delete"), {"error": FOUT})
    assert not J._vinted_rubriek_herkansing(db, "j", None, {"error": FOUT})
    assert db.geschreven == []


def test_eigen_gok_van_vinted_telt_ook_als_rubriekfout():
    """07-12: de extensie stopt zelf als Vinteds gok uit de foto bleef staan."""
    assert jobs._VINTED_RUBRIEK_LEEG.search(
        "Error: Nothing was published: Vinted filled in its own category from the photos and it could not be changed to yours.")
