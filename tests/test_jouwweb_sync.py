"""JouwWeb als bron (services/jouwweb_sync.py): beslissingen, leesronde en uitvoerder."""
from pathlib import Path

import httpx
import pytest

from backend.platforms import webshop_lezer as wl
from backend.services import jouwweb_sync as js

PAGINA = (Path(__file__).parent / "fixtures" / "jouwweb_productpagina.html").read_text()
BASIS = "https://www.winkel.nl"


def prod(nr, prijs=100.0, dicht=False, titel="Jurk"):
    return {"platform_listing_id": str(nr), "title": titel, "price": prijs, "is_closed": dicht,
            "photo_urls": ["https://x/f.jpg"], "description": "tekst", "sku": None}


def ronde(gelezen=(), sitemap=None, mislukt=(), verdwenen=()):
    r = wl.Ronde()
    r.gelezen = list(gelezen)
    r.in_sitemap = set(sitemap) if sitemap is not None else {p["platform_listing_id"] for p in gelezen}
    r.in_sitemap |= set(mislukt) | set(verdwenen)
    r.mislukt = set(mislukt)
    r.verdwenen = set(verdwenen)
    return r


# ── plan(): pure beslissingen ────────────────────────────────────────────────

def test_nieuw_product_te_koop_met_prijs_wordt_artikel():
    snap = {}
    a = js.plan(snap, ronde([prod(1)]))
    assert [p["platform_listing_id"] for p in a["nieuw"]] == ["1"]
    assert snap["1"]["i"] is None          # pas gevuld door de uitvoerder, na succes


def test_uitverkocht_of_zonder_prijs_komt_niet_binnen_maar_later_wel():
    snap = {}
    a = js.plan(snap, ronde([prod(1, dicht=True), prod(2, prijs=0)]))
    assert a["nieuw"] == []
    a = js.plan(snap, ronde([prod(1), prod(2, prijs=450)]))
    assert sorted(p["platform_listing_id"] for p in a["nieuw"]) == ["1", "2"]


def test_prijswijziging_wordt_gemeld_en_kleine_ruis_niet():
    snap = {"1": {"i": "a", "p": 100.0, "d": False, "w": 0},
            "2": {"i": "b", "p": 100.0, "d": False, "w": 0}}
    a = js.plan(snap, ronde([prod(1, 120.0), prod(2, 100.001)]))
    assert a["prijs"] == [("1", "a", 100.0, 120.0)]
    assert snap["1"]["p"] == 100.0         # niet voor de uitvoerder gelukt is


def test_prijs_nul_of_leeg_is_nooit_een_wijziging():
    snap = {"1": {"i": "a", "p": 100.0, "d": False, "w": 0}}
    assert js.plan(snap, ronde([prod(1, prijs=0)]))["prijs"] == []


def test_uitverkocht_wordt_een_verkoop_een_keer():
    snap = {"1": {"i": "a", "p": 100.0, "d": False, "w": 0}}
    a = js.plan(snap, ronde([prod(1, dicht=True)]))
    assert a["dicht"] == [("1", "a")]
    snap["1"]["d"] = True                  # de uitvoerder zette het na succes
    assert js.plan(snap, ronde([prod(1, dicht=True)]))["dicht"] == []


def test_weer_te_koop_haalt_niets_terug_maar_wordt_onthouden():
    snap = {"1": {"i": "a", "p": 100.0, "d": True, "w": 0}}
    a = js.plan(snap, ronde([prod(1)]))
    assert a["heropend"] == 1 and a["dicht"] == [] and snap["1"]["d"] is False


def test_verdwenen_product_krijgt_pas_na_twee_rondes_de_vraag_en_maar_een_keer():
    snap = {str(i): {"i": f"it{i}", "p": 10.0, "d": False, "w": 0} for i in range(1, 4)}
    rest = [prod(2), prod(3)]
    a1 = js.plan(snap, ronde(rest, sitemap={"2", "3"}))
    assert a1["vraag"] == [] and snap["1"]["w"] == 1
    a2 = js.plan(snap, ronde(rest, sitemap={"2", "3"}))
    assert a2["vraag"] == [("1", "it1")]
    snap["1"]["q"] = True                  # uitvoerder na succes
    a3 = js.plan(snap, ronde(rest, sitemap={"2", "3"}))
    assert a3["vraag"] == []


def test_terugkomend_product_wist_de_teller():
    snap = {"1": {"i": "a", "p": 10.0, "d": False, "w": 1, "q": True}}
    js.plan(snap, ronde([prod(1, 10.0)]))
    assert snap["1"]["w"] == 0 and "q" not in snap["1"]


def test_pagina_die_niet_lukte_is_niet_weg():
    snap = {"1": {"i": "a", "p": 10.0, "d": False, "w": 0}}
    for _ in range(3):
        a = js.plan(snap, ronde([], sitemap={"1"}, mislukt={"1"}))
    assert a["vraag"] == [] and snap["1"]["w"] == 0


def test_404_telt_als_weg():
    snap = {"1": {"i": "a", "p": 10.0, "d": False, "w": 0}}
    js.plan(snap, ronde([], sitemap={"1"}, verdwenen={"1"}))
    a = js.plan(snap, ronde([], sitemap={"1"}, verdwenen={"1"}))
    assert a["vraag"] == [("1", "a")]


def test_ingestorte_sitemap_telt_niet_als_weg():
    snap = {str(i): {"i": f"it{i}", "p": 10.0, "d": False, "w": 0} for i in range(40)}
    r = ronde([prod(0, 10.0)], sitemap={"0", "1"})
    a = js.plan(snap, r)
    assert a["weg_betrouwbaar"] is False and a["vraag"] == []
    assert all(e["w"] == 0 for e in snap.values())


def test_massaal_uitverkocht_is_verdacht():
    snap = {str(i): {"i": f"it{i}", "p": 10.0, "d": False, "w": 0} for i in range(20)}
    r = ronde([prod(i, 10.0, dicht=(i < 10)) for i in range(20)])
    a = js.plan(snap, r)
    assert a["verdacht"] is True and len(a["dicht"]) == 10


def test_enkele_verkopen_zijn_niet_verdacht():
    snap = {str(i): {"i": f"it{i}", "p": 10.0, "d": False, "w": 0} for i in range(20)}
    a = js.plan(snap, ronde([prod(i, 10.0, dicht=(i < 3)) for i in range(20)]))
    assert a["verdacht"] is False and len(a["dicht"]) == 3


def test_korte_titel_kapt_op_een_heel_woord():
    t = "Bohemian Bruidsjurk " + "Amethyst " * 20
    k = js.kort_titel(t, 60)
    assert len(k) <= 60 and not k.endswith("Ameth") and k.startswith("Bohemian")
    assert js.kort_titel("kort") == "kort"


# ── lees_ronde(): een nagebootste winkel ─────────────────────────────────────

def _winkel(monkeypatch, pagina_per_nr, sitemap_nrs, status_per_nr=None):
    status_per_nr = status_per_nr or {}

    def handler(request: httpx.Request) -> httpx.Response:
        pad = request.url.path
        if pad == "/sitemap.xml":
            locs = "".join(f"<url><loc>{BASIS}/product/{n}/jurk</loc></url>" for n in sitemap_nrs)
            return httpx.Response(200, text=f"<urlset>{locs}</urlset>")
        nr = pad.split("/")[2]
        st = status_per_nr.get(nr, 200)
        if st != 200:
            return httpx.Response(st)
        return httpx.Response(200, text=pagina_per_nr(nr))

    echte = httpx.Client
    monkeypatch.setattr(wl.httpx, "Client",
                        lambda **kw: echte(transport=httpx.MockTransport(handler), **kw))


def test_lees_ronde_scheidt_gelezen_mislukt_en_verdwenen(monkeypatch):
    _winkel(monkeypatch, lambda nr: PAGINA, ["10", "11", "12"], {"11": 410, "12": 503})
    r = wl.lees_ronde(BASIS)
    assert [p["platform_listing_id"] for p in r.gelezen] == ["10"]
    assert r.verdwenen == {"11"} and r.mislukt == {"12"}
    assert r.in_sitemap == {"10", "11", "12"}


def test_lees_ronde_ziet_uitverkocht(monkeypatch):
    dicht = PAGINA.replace("schema.org/InStock", "schema.org/OutOfStock")
    _winkel(monkeypatch, lambda nr: dicht, ["10"])
    assert wl.lees_ronde(BASIS).gelezen[0]["is_closed"] is True


def test_lees_ronde_zonder_producten_geeft_een_fout(monkeypatch):
    _winkel(monkeypatch, lambda nr: PAGINA, [])
    with pytest.raises(wl.WinkelFout):
        wl.lees_ronde(BASIS)


# ── de uitvoerder, met een nagebootste database ──────────────────────────────

class _Tabel:
    def __init__(self, db, naam):
        self.db, self.naam, self.f, self.op = db, naam, {}, None

    def select(self, *_a, **_k):
        self.op = "select"
        return self

    def insert(self, rijen):
        self.op = "insert"
        self.db.ingevoegd.setdefault(self.naam, []).extend(rijen if isinstance(rijen, list) else [rijen])
        return self

    def update(self, waarden):
        self.op, self.w = "update", waarden
        return self

    def eq(self, k, v):
        self.f[k] = v
        return self

    def in_(self, k, v):
        self.f[k] = tuple(v)
        return self

    def execute(self):
        if self.op == "update":
            self.db.bijgewerkt.append((self.naam, dict(self.f), self.w))
            return type("R", (), {"data": []})()
        if self.op == "select":
            return type("R", (), {"data": list(self.db.rijen.get(self.naam, []))})()
        return type("R", (), {"data": []})()


class _DB:
    def __init__(self, **rijen):
        self.rijen, self.ingevoegd, self.bijgewerkt = rijen, {}, []

    def table(self, naam):
        return _Tabel(self, naam)


@pytest.fixture
def nep(monkeypatch):
    from backend.services import crosslist
    db = _DB(items=[{"id": "bestaand", "sku": "S-9", "title": "Oude jurk"}])
    monkeypatch.setattr(js, "get_db", lambda: db)
    monkeypatch.setattr(js, "fetch_all", lambda f: f().execute().data)
    log = {"prijs": [], "verkocht": [], "vraag": []}

    async def sync(item_id, user_id):
        log["prijs"].append(item_id)

    async def verkocht(item_id, platform, sold_price=None, sold_at=None, bewijs=None):
        log["verkocht"].append((item_id, platform, bewijs))

    async def vraag(db_, item_id, platform):
        log["vraag"].append((item_id, platform))

    async def spiegel(lijsten, user_id):
        return [[u.replace("https://x/", "https://eigen/") for u in l] for l in lijsten]

    monkeypatch.setattr(crosslist, "sync_price_to_platforms", sync)
    monkeypatch.setattr(crosslist, "handle_item_sold", verkocht)
    monkeypatch.setattr(crosslist, "_vraag_het_de_verkoper", vraag)
    from backend.services import photo_mirror
    monkeypatch.setattr(photo_mirror, "mirror_photos_bulk", spiegel)
    return db, log


def _uitvoeren(snap, acties):
    import asyncio
    return asyncio.run(js.voer_uit("u1", snap, acties, "good"))


def _leeg():
    return {"nieuw": [], "prijs": [], "dicht": [], "vraag": [], "heropend": 0,
            "weg_betrouwbaar": True, "verdacht": False}


def test_nieuw_maakt_artikel_koppelt_bestaande_en_onthoudt_het(nep):
    db, _ = nep
    snap = {"1": {"i": None, "p": 100.0, "d": False, "w": 0},
            "2": {"i": None, "p": 50.0, "d": False, "w": 0}}
    a = _leeg()
    a["nieuw"] = [prod(1, 100.0, titel="Nieuwe jurk"), {**prod(2, 50.0, titel="Oude jurk")}]
    uit = _uitvoeren(snap, a)
    assert uit["nieuw"] == 1 and uit["gekoppeld"] == 1
    aangemaakt = db.ingevoegd["items"]
    assert len(aangemaakt) == 1 and aangemaakt[0]["user_id"] == "u1"
    assert aangemaakt[0]["sku"] == "1" and aangemaakt[0]["photo_urls"] == ["https://eigen/f.jpg"]
    assert snap["2"]["i"] == "bestaand" and snap["1"]["i"] == aangemaakt[0]["id"]


def test_nieuw_dubbel_nummer_in_de_winkel_krijgt_een_eigen_artikelnummer(nep):
    db, _ = nep
    snap = {"1": {"i": None, "p": 1.0, "d": False, "w": 0}, "2": {"i": None, "p": 2.0, "d": False, "w": 0}}
    a = _leeg()
    a["nieuw"] = [{**prod(1, 1.0, titel="A"), "sku": "X"}, {**prod(2, 2.0, titel="B"), "sku": "X"}]
    _uitvoeren(snap, a)
    assert sorted(r["sku"] for r in db.ingevoegd["items"]) == ["X", "X-2"]


def test_per_ronde_hoogstens_zoveel_nieuwe_artikelen(nep, monkeypatch):
    db, _ = nep
    monkeypatch.setattr(js, "MAX_NIEUW_PER_RONDE", 2)
    snap = {str(i): {"i": None, "p": 5.0, "d": False, "w": 0} for i in range(5)}
    a = _leeg()
    a["nieuw"] = [prod(i, 5.0, titel=f"Jurk {i}") for i in range(5)]
    uit = _uitvoeren(snap, a)
    assert uit["nieuw"] == 2 and uit["uitgesteld"] == 3
    assert sum(1 for e in snap.values() if e["i"]) == 2     # de rest volgt volgend uur


def test_prijs_gaat_naar_het_artikel_en_naar_de_kanalen(nep):
    db, log = nep
    snap = {"1": {"i": "a", "p": 100.0, "d": False, "w": 0}}
    a = _leeg()
    a["prijs"] = [("1", "a", 100.0, 120.0)]
    uit = _uitvoeren(snap, a)
    assert uit["prijs"] == 1 and snap["1"]["p"] == 120.0 and log["prijs"] == ["a"]
    assert ("items", {"id": "a", "user_id": "u1"}, {"price": 120.0}) in db.bijgewerkt


def test_uitverkocht_boekt_een_verkoop_met_bewijs_van_het_kanaal(nep):
    from backend.services import crosslist
    _, log = nep
    snap = {"1": {"i": "a", "p": 100.0, "d": False, "w": 0}}
    a = _leeg()
    a["dicht"] = [("1", "a")]
    uit = _uitvoeren(snap, a)
    assert uit["verkocht"] == 1 and snap["1"]["d"] is True
    assert log["verkocht"] == [("a", "jouwweb", crosslist.BEWIJS_KANAAL_ZEGT_VERKOCHT)]


def test_verdacht_doet_geen_verkoop_en_geen_vraag(nep):
    _, log = nep
    snap = {"1": {"i": "a", "p": 100.0, "d": False, "w": 0}}
    a = _leeg()
    a.update(dicht=[("1", "a")], vraag=[("1", "a")], verdacht=True)
    uit = _uitvoeren(snap, a)
    assert uit["verdacht"] is True and log["verkocht"] == [] and log["vraag"] == []
    assert snap["1"]["d"] is False


def test_mislukte_verkoop_wordt_niet_onthouden(nep, monkeypatch):
    from backend.services import crosslist

    async def kapot(*a, **k):
        raise RuntimeError("stuk")

    monkeypatch.setattr(crosslist, "handle_item_sold", kapot)
    snap = {"1": {"i": "a", "p": 100.0, "d": False, "w": 0}}
    a = _leeg()
    a["dicht"] = [("1", "a")]
    uit = _uitvoeren(snap, a)
    assert uit["mislukt"] == 1 and snap["1"]["d"] is False       # volgend uur opnieuw


def test_vraag_gaat_naar_elk_kanaal_waar_het_artikel_live_staat(nep):
    db, log = nep
    db.rijen["listings"] = [{"platform": "marktplaats", "status": "active"},
                            {"platform": "vinted", "status": "active"},
                            {"platform": "marktplaats", "status": "active"}]
    snap = {"1": {"i": "a", "p": 100.0, "d": False, "w": 2}}
    a = _leeg()
    a["vraag"] = [("1", "a")]
    uit = _uitvoeren(snap, a)
    assert uit["gevraagd"] == 1 and snap["1"]["q"] is True
    assert sorted(log["vraag"]) == [("a", "marktplaats"), ("a", "vinted")]


def test_vlag_uit_doet_niets(monkeypatch):
    import asyncio
    monkeypatch.setattr(js.settings, "jouwweb_koppeling_aan", False, raising=False)
    assert asyncio.run(js.ronde_alle_winkels()) == {"overgeslagen": "vlag uit"}
    assert asyncio.run(js.ronde_voor("u1")) == {"overgeslagen": "vlag uit"}


def test_trouwrubriek_is_bekend_bij_de_server():
    from backend.api import jobs
    job = {"platform": "2dehands", "payload": {"category": "kleding trouwkleding"}}
    assert jobs._mp_nummers_van_de_server([job]) == 1
    assert job["payload"]["mp_category"]["l2"] == 639
    assert jobs._minimale_versie_voor_rubriek(job) is None


def test_artikel_krijgt_gekozen_categorie():
    from backend.services import jouwweb_sync as js
    p = {"platform_listing_id": "1", "title": "Jurk", "price": 100}
    assert js._artikel(p, "good", js.CATEGORIE_TROUW)["category"] == "kleding trouwkleding"
    assert js._artikel(p, "good")["category"] is None


def test_plaatsen_slaat_artikel_met_ontbrekend_veld_over(monkeypatch):
    import asyncio
    from backend.services import crosslist, instellingen, jouwweb_sync as js

    async def publiceer(item_id, kanalen, user_id):
        if item_id == "slecht":
            raise crosslist.CrosslistValidationError({"size": ["mist"]})
        return [{"platform": k, "status": "queued"} for k in kanalen]

    monkeypatch.setattr(crosslist, "publish_to_platforms", publiceer)
    monkeypatch.setattr(instellingen, "kanalen_uit", lambda u: ["2dehands"])
    uit = {"geplaatst": 0, "niet_geplaatst": 0}
    asyncio.run(js._plaats("u", ["goed", "slecht"], ["marktplaats", "2dehands", "ebay"], uit))
    assert uit == {"geplaatst": 1, "niet_geplaatst": 1}


def test_koppel_bewaart_titelfilter(monkeypatch):
    opgeslagen = {}
    monkeypatch.setattr(js, "get_db", lambda: object())
    monkeypatch.setattr(js, "lees_rij", lambda db, u: {})
    monkeypatch.setattr(js, "bewaar_rij", lambda db, u, d: opgeslagen.update(d))
    js.koppel("u1", "https://www.voorbeeld.nl", None, None, "tweedehands")
    assert opgeslagen["alleen_titel"] == "tweedehands"
    js.koppel("u1", "https://www.voorbeeld.nl")
    assert opgeslagen["alleen_titel"] is None


def test_trouwjurk_krijgt_merk_maat_kleur_geslacht():
    from backend.services.jouwweb_sync import _artikel, CATEGORIE_TROUW
    p = {"platform_listing_id": "1", "title": "Tweedehands Lillian West trouwjurk maat 40-42 – ivory code 1",
         "description": "mooi", "price": 1000, "photo_urls": ["x"]}
    a = _artikel(p, "good", CATEGORIE_TROUW)
    assert (a["brand"], a["size"], a["color"], a["gender"]) == ("Lilian West", "40", "Beige", "dames")
    b = _artikel({**p, "title": "Tweedehands trouwjurk code 2", "description": "Maat 38 gedragen"}, "good", CATEGORIE_TROUW)
    assert (b["brand"], b["size"], b["color"]) == ("Overige merken", "38", "White")
    c = _artikel(p, "good", None)
    assert not c.get("brand") and not c.get("size")
