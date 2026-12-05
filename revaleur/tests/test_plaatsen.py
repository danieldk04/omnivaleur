"""Revaleur als kanaal in Omnivaleur: plaatsen, bijwerken, verbergen, prijs en status (ondertekend)."""
import json

import pytest

from revaleur.shop_api import checkout as rs, koppeling, plaatsen as pl
from revaleur.tests.test_checkout import FakeDb, run


class R:
    def __init__(self, data, handtekening=None):
        self.body_ = json.dumps(data).encode()
        self.headers = {koppeling.KOP: handtekening if handtekening is not None else koppeling.onderteken(self.body_)}

    async def body(self):
        return self.body_


@pytest.fixture
def db(monkeypatch):
    d = FakeDb()
    d.tabellen["collecties"] = [{"handle": h, "producten": ["p2"]} for h in
                                ("all", "latest-products-1", "ralph-lauren", "outerwear", "tops-shirts", "jumpers-sweaters-1")]
    for p in d.tabellen["producten"]:
        p.setdefault("handle", "h-" + p["id"])
    monkeypatch.setattr(pl, "get_db", lambda: d)
    monkeypatch.setattr(rs, "get_db", lambda: d)
    monkeypatch.setattr(koppeling.settings, "koppeling_geheim", "geheim")
    gebouwd = []
    monkeypatch.setattr(koppeling, "bouw_site_opnieuw", lambda: gebouwd.append(1))
    d.gebouwd = gebouwd
    return d


ARTIKEL = {"sku": "1011", "titel": "Blue Ralph Lauren Zip Vest - Men XXL", "beschrijving": "Mooi.\n<b>Maat</b> XXL",
           "prijs": 49.95, "retail": 120, "merk": "Ralph Lauren", "type": "Vest",
           "fotos": ["https://x.supabase.co/a.jpg", "http://onveilig/b.jpg", "blob:c"]}


def _collectie(db, h):
    return next(c for c in db.tabellen["collecties"] if c["handle"] == h)["producten"]


def test_nieuw_artikel_komt_in_de_winkel_en_de_juiste_collecties(db):
    uit = run(pl.plaatsen(R(ARTIKEL)))
    assert uit["nieuw"] and uit["id"] == "omv-1011" and uit["handle"] == "blue-ralph-lauren-zip-vest-men-xxl-1011"
    p = next(p for p in db.tabellen["producten"] if p["id"] == "omv-1011")
    assert p["status"] == "beschikbaar" and p["prijs"] == 49.95 and p["retail"] == 120
    assert p["fotos"] == [{"src": "https://x.supabase.co/a.jpg", "b": None, "h": None}]  # alleen https
    assert p["beschrijving_html"] == "Mooi.<br>&lt;b&gt;Maat&lt;/b&gt; XXL"  # geen html van buiten
    assert sorted(uit["collecties"]) == ["all", "latest-products-1", "outerwear", "ralph-lauren"]
    assert _collectie(db, "latest-products-1")[0] == "omv-1011" and "omv-1011" not in _collectie(db, "tops-shirts")
    assert db.gebouwd


def test_bestaande_sku_uit_shopify_wordt_bijgewerkt_niet_verdubbeld(db):
    run(pl.plaatsen(R({**ARTIKEL, "sku": "2", "titel": "B nieuw"})))
    rijen = [p for p in db.tabellen["producten"] if p["sku"] == "2"]
    assert len(rijen) == 1 and rijen[0]["id"] == "p2" and rijen[0]["titel"] == "B nieuw"
    assert _collectie(db, "all").count("p2") == 1  # stond er al, niet dubbel


def test_twee_keer_plaatsen_geeft_een_artikel(db):
    run(pl.plaatsen(R(ARTIKEL)))
    run(pl.plaatsen(R({**ARTIKEL, "prijs": 39})))
    rijen = [p for p in db.tabellen["producten"] if p["sku"] == "1011"]
    assert len(rijen) == 1 and rijen[0]["prijs"] == 39 and _collectie(db, "all").count("omv-1011") == 1


def test_zonder_handtekening_of_gegevens_niets(db):
    with pytest.raises(rs.HTTPException) as e:
        run(pl.plaatsen(R(ARTIKEL, handtekening="fout")))
    assert e.value.status_code == 401
    with pytest.raises(rs.HTTPException) as e:
        run(pl.plaatsen(R({**ARTIKEL, "fotos": ["blob:x"], "prijs": 0})))
    assert e.value.status_code == 422 and "prijs" in e.value.detail and "fotos" in e.value.detail
    assert not any(p["sku"] == "1011" for p in db.tabellen["producten"])


def test_verbergen_prijs_status_en_daarna_elders_verkocht(db):
    run(pl.plaatsen(R(ARTIKEL)))
    run(pl.verbergen(R({"id": "omv-1011"})))
    assert run(pl.status(R({"id": "omv-1011"}))) == {"status": "verborgen"}
    run(pl.prijs(R({"id": "omv-1011", "prijs": 30})))
    assert next(p for p in db.tabellen["producten"] if p["id"] == "omv-1011")["prijs"] == 30
    # Elders verkocht na het verbergen: de site moet het als verkocht kennen, niet als verborgen laten staan.
    run(rs.afmelden(R({"sku": "1011"})))
    assert run(pl.status(R({"id": "omv-1011"}))) == {"status": "verkocht"}
    assert run(pl.status(R({"id": "bestaat-niet"}))) == {"status": "onbekend"}


@pytest.mark.parametrize("titel,type_,verwacht", [
    ("Grey Profuomo Half Zip - Men M", "", "jumpers-sweaters-1"),
    ("Grey Suitsupply Shirt - Men 41", "", "tops-shirts"),
    ("White Zara Polo Shirt", "", "tops-shirts"),
    ("Beige Ralph Lauren Fleece Jacket", "", "outerwear"),
    ("Navy Suitsupply Blazer", "", "suits-blazers"),
    ("Stone Island Hoodie", "", "hoodies"),
    ("Brown chino", "Trousers", "trousers"),
    ("Brown Massimo Dutti Chinos", "", "chinos"),
    ("Iets zonder soort", "", None),
])
def test_categorie_herkennen(titel, type_, verwacht):
    assert pl.categorie_van(titel, type_) == verwacht


def test_alleen_koppelen_laat_de_shopify_inhoud_staan(db):
    db.tabellen["producten"][1]["status"] = "verborgen"
    uit = run(pl.plaatsen(R({**ARTIKEL, "sku": "2", "titel": "Anders", "koppel_alleen": True})))
    p2 = next(p for p in db.tabellen["producten"] if p["id"] == "p2")
    assert uit["gekoppeld"] and uit["id"] == "p2" and p2["titel"] == "B titel" and p2["status"] == "beschikbaar"
    assert uit["status"] == "beschikbaar"


def test_alleen_koppelen_van_een_onbekend_stuk_maakt_het_aan_met_shopify_html(db):
    uit = run(pl.plaatsen(R({**ARTIKEL, "koppel_alleen": True, "beschrijving_html": "<p>Uit <b>Shopify</b></p>"})))
    p = next(p for p in db.tabellen["producten"] if p["id"] == uit["id"])
    assert uit["nieuw"] and p["beschrijving_html"] == "<p>Uit <b>Shopify</b></p>"


def test_site_bouw_wordt_gebundeld(monkeypatch):
    import importlib
    k = importlib.reload(koppeling)
    monkeypatch.setattr(k.settings, "deploy_hook", "https://hook")
    gestart = []

    class T:
        def __init__(self, sec, f): gestart.append(sec); self.f = f
        def start(self): pass
    monkeypatch.setattr(k.threading, "Timer", T)
    for _ in range(300):
        k.bouw_site_opnieuw()
    assert gestart == [k.BOUW_NA_SECONDEN]
    k._bouw_gepland = False


def test_koppelen_op_shopify_id_ook_als_het_artikelnummer_verschilt(db):
    # Eerst ging het mis: andere sku in Omnivaleur, dus een tweede stuk (omv-) aangemaakt.
    run(pl.plaatsen(R({**ARTIKEL, "sku": "IMP-1"})))
    assert any(p["id"] == "omv-imp-1" and p["status"] == "beschikbaar" for p in db.tabellen["producten"])
    uit = run(pl.plaatsen(R({**ARTIKEL, "sku": "IMP-1", "koppel_alleen": True, "shopify_id": "p2"})))
    p2 = next(p for p in db.tabellen["producten"] if p["id"] == "p2")
    tweeling = next(p for p in db.tabellen["producten"] if p["id"] == "omv-imp-1")
    assert uit["id"] == "p2" and uit["gekoppeld"] and p2["sku"] == "IMP-1" and p2["titel"] == "B titel"
    assert tweeling["status"] == "verborgen"
    # En een verkoop elders vindt het stuk nu op het Omnivaleur-nummer.
    run(rs.afmelden(R({"sku": "IMP-1"})))
    assert p2["status"] == "verkocht" or next(p for p in db.tabellen["producten"] if p["id"] == "p2")["status"] == "verkocht"


def test_vastgezet_gender_blijft_bij_opnieuw_publiceren(db):
    run(pl.plaatsen(R(ARTIKEL)))
    p = next(p for p in db.tabellen["producten"] if p["id"] == "omv-1011")
    p["tags"] = ["Vest", "gender:dames"]
    run(pl.plaatsen(R({**ARTIKEL, "prijs": 39, "tags": ["Vest", "Mens Vest"]})))
    p = next(p for p in db.tabellen["producten"] if p["id"] == "omv-1011")
    assert p["tags"] == ["Vest", "Mens Vest", "gender:dames"] and p["prijs"] == 39
