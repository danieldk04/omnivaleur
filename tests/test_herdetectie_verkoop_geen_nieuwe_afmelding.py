"""Een verkoop die opnieuw binnenkomt zet geen nieuwe verwijderopdrachten klaar.

WAAROM DIT ER IS (05-12-2026, klant 96e30080, gemeten op productie). Een
tafelkleed werd op 04-12 om 13:32 in de WooCommerce-winkel verkocht. De
verkoopcontrole kijkt met overlap terug en zag de bestelling zes keer; elke
keer zette handle_item_sold opnieuw verwijderopdrachten klaar voor Marktplaats,
2dehands en Vinted, ook al stonden die al op 'delisted'. Achttien opdrachten
voor één verkoop, en de laatste gaf op Vinted een fout in het overzicht.

Draait de ECHTE handle_item_sold, nu en van vóór de reparatie.
"""
import asyncio
import importlib.util
import subprocess
import tempfile
from pathlib import Path

from tests.test_voorraadwinkel_verkoop import ROOT, _situatie, _verkoop
from backend.services import crosslist as cl

VOOR = "68129c06"


def _eerste_ronde_klaar(db):
    """Wat de extensie na de eerste ronde deed: de andere kanalen staan op afgemeld."""
    for r in db.t["listings"]:
        if r["platform"] != "shopify":
            r["status"] = "delisted"


def test_eerste_verkoop_meldt_overal_af(monkeypatch):
    db, winkel = _situatie(1, vlag=False)
    g = _verkoop(cl, monkeypatch, db, winkel, "shopify")
    assert sorted(g["extensie_weg"]) == ["2dehands", "marktplaats"]


def test_dezelfde_bestelling_nog_eens_zet_niets_klaar(monkeypatch):
    db, winkel = _situatie(1, vlag=False)
    _verkoop(cl, monkeypatch, db, winkel, "shopify")
    _eerste_ronde_klaar(db)
    g = _verkoop(cl, monkeypatch, db, winkel, "shopify")
    assert g["extensie_weg"] == []


def test_herdetectie_pakt_een_advertentie_die_nog_leeft_wel(monkeypatch):
    db, winkel = _situatie(1, vlag=False)
    _verkoop(cl, monkeypatch, db, winkel, "shopify")
    _eerste_ronde_klaar(db)
    for r in db.t["listings"]:
        if r["platform"] == "2dehands":
            r["status"] = "error"          # afmelden mislukte: opnieuw proberen
    g = _verkoop(cl, monkeypatch, db, winkel, "shopify")
    assert g["extensie_weg"] == ["2dehands"]


def test_knop_van_de_verkoper_loopt_alles_opnieuw_na(monkeypatch):
    db, winkel = _situatie(1, vlag=False)
    _verkoop(cl, monkeypatch, db, winkel, "shopify")
    _eerste_ronde_klaar(db)
    weg = []
    monkeypatch.setattr(cl, "_enqueue_extension_delete",
                        lambda _db, _u, _i, l, _r: weg.append(l["platform"]))
    asyncio.run(cl.handle_item_sold("i1", "shopify", bewijs=cl.BEWIJS_VERKOPER))
    assert sorted(weg) == ["2dehands", "marktplaats"]


def test_de_oude_code_zette_ze_opnieuw_klaar(monkeypatch):
    """Voor-en-na: dezelfde tweede melding op de code van vóór de reparatie."""
    bron = subprocess.run(["git", "show", f"{VOOR}:backend/services/crosslist.py"],
                          cwd=ROOT, capture_output=True, text=True, check=True).stdout
    assert "al_geboekt" not in bron, "verkeerd commitnummer gepind"
    with tempfile.TemporaryDirectory() as map_:
        pad = Path(map_) / "oude_crosslist_herdetectie.py"
        pad.write_text(bron)
        spec = importlib.util.spec_from_file_location("oude_crosslist_herdetectie", pad)
        oud = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(oud)
    db, winkel = _situatie(1, vlag=False)
    _verkoop(oud, monkeypatch, db, winkel, "shopify")
    _eerste_ronde_klaar(db)
    g = _verkoop(oud, monkeypatch, db, winkel, "shopify")
    assert sorted(g["extensie_weg"]) == ["2dehands", "marktplaats"]
