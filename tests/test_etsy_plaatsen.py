"""De Etsy-plaatsstroom tegen een nagebootste Etsy (geen echt verkeer)."""
import asyncio
import json
from datetime import datetime, timedelta, timezone

import httpx
import pytest

from backend.config import settings
from backend.platforms import etsy


@pytest.fixture(autouse=True)
def sleutels(monkeypatch):
    monkeypatch.setattr(settings, "etsy_api_keystring", "ks")
    monkeypatch.setattr(settings, "etsy_shared_secret", "sec")
    etsy._taxonomie_cache.update({"tot": 0.0, "bladeren": []})


def test_jaar_uit_titel_en_decennium():
    assert etsy.jaar_uit_item({"title": "Vintage 1992 jas"}) == 1992
    assert etsy.jaar_uit_item({"title": "mooie 80s jacket"}) == 1985
    assert etsy.jaar_uit_item({"title": "jaren 70 vest"}) == 1975
    assert etsy.jaar_uit_item({"title": "Ralph Lauren vest", "description": "bijna nieuw 2019"}) is None
    assert etsy.jaar_uit_item({"title": "x", "year": 1988}) == 1988


def test_taxonomie_kiest_passend_blad():
    bladen = [(1, ("Clothing", "Men's Clothing", "Jackets & Coats")),
              (2, ("Clothing", "Women's Clothing", "Jackets & Coats")),
              (3, ("Bags & Purses", "Backpacks"))]
    assert etsy.kies_taxonomie(bladen, {"title": "Zip vest", "category": "jas", "gender": "heren"}) == 1
    assert etsy.kies_taxonomie(bladen, {"title": "Zip vest", "category": "jas", "gender": "dames"}) == 2
    assert etsy.kies_taxonomie(bladen, {"title": "iets raars", "category": "xyz"}) is None


EIGENSCHAPPEN = [
    {"property_id": 1, "name": "Gemstone type", "display_name": "Gemstone", "supports_attributes": True,
     "is_multivalued": False, "scales": [], "possible_values": [{"value_id": 99, "name": "Coral"}, {"value_id": 132, "name": "Garnet"}]},
    {"property_id": 2, "name": "Material multi", "display_name": "Materials", "supports_attributes": True,
     "is_multivalued": True, "max_values_allowed": 5, "scales": [],
     "possible_values": [{"value_id": 5261, "name": "Gold"}, {"value_id": 99, "name": "Coral"}, {"value_id": 246, "name": "Silver"}]},
    {"property_id": 3, "name": "Gold purity", "display_name": "Gold purity", "supports_attributes": True,
     "is_multivalued": True, "max_values_allowed": 5, "scales": [], "possible_values": [{"value_id": 5102, "name": "9k"}, {"value_id": 5111, "name": "14k"}]},
    {"property_id": 4, "name": "Length", "display_name": "Bracelet length", "supports_attributes": True, "is_multivalued": False,
     "scales": [{"scale_id": 7, "display_name": "Centimeters"}], "possible_values": []},
    {"property_id": 5, "name": "Adjustable", "display_name": "Adjustable", "supports_attributes": True, "is_multivalued": False,
     "scales": [], "possible_values": [{"value_id": 1066, "name": "Yes"}, {"value_id": 1067, "name": "No"}]},
    {"property_id": 6, "name": "Recipient", "display_name": "Recipient", "supports_attributes": True, "is_multivalued": True,
     "max_values_allowed": 5, "scales": [], "possible_values": [{"value_id": 2310, "name": "Women"}, {"value_id": 2311, "name": "Men"}]},
    {"property_id": 7, "name": "Jewelry style", "display_name": "Style", "supports_attributes": True, "is_multivalued": False,
     "scales": [], "possible_values": [{"value_id": 2392, "name": "Mid-century"}, {"value_id": 2399, "name": "Victorian"}]},
]


def _nep_etsy(calls):
    def handler(req: httpx.Request) -> httpx.Response:
        calls.append((req.method, req.url.path))
        p, m = req.url.path, req.method
        if not p.startswith("/photos"):
            assert req.headers["x-api-key"] == "ks:sec"
        if p.endswith("/seller-taxonomy/nodes"):
            return httpx.Response(200, json={"results": [
                {"id": 10, "name": "Clothing", "children": [
                    {"id": 11, "name": "Men's Clothing", "children": [{"id": 12, "name": "Jackets & Coats", "children": []}]}]}]})
        if p.endswith("/properties") and "/seller-taxonomy/nodes/" in p:
            return httpx.Response(200, json={"results": EIGENSCHAPPEN})
        if "/listings/777/properties/" in p and m == "PUT":
            return httpx.Response(200, json={})
        if "/users/" in p and p.endswith("/shops"):
            return httpx.Response(200, json={"shop_id": 99})
        if p.endswith("/shipping-profiles") and m == "GET":
            return httpx.Response(200, json={"results": [{"shipping_profile_id": 5}]})
        if p.endswith("/readiness-state-definitions") and m == "GET":
            return httpx.Response(200, json={"results": [{"readiness_state_id": 6}]})
        if p.endswith("/shops/99/listings") and m == "POST":
            return httpx.Response(201, json={"listing_id": 777})
        if p.endswith("/policies/return") and m == "GET":
            return httpx.Response(200, json={"results": [{"return_policy_id": 8}]})
        if p.endswith("/images"):
            return httpx.Response(201, json={})
        if p.endswith("/listings/777") and m == "PATCH":
            return httpx.Response(200, json={"state": "active"})
        if m == "GET" and p.startswith("/photos"):
            return httpx.Response(200, content=b"jpg")
        return httpx.Response(404, json={})
    return handler


def _creds():
    return {"access_token": "123.abc", "refresh_token": "r",
            "token_expires_at": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()}


def _patch_http(monkeypatch, calls):
    echt = httpx.AsyncClient
    monkeypatch.setattr(etsy.httpx, "AsyncClient",
                        lambda **kw: echt(transport=httpx.MockTransport(_nep_etsy(calls)), **kw))


ITEM = {"title": "Vintage 1990 jas", "price": 20, "category": "jas", "gender": "heren",
        "description": "mooi", "photo_urls": ["https://x.test/photos/1.jpg"]}


def test_plaatsen_activeert_na_foto_en_retourbeleid(monkeypatch):
    calls = []
    _patch_http(monkeypatch, calls)
    res = asyncio.run(etsy.EtsyPlatform().create_listing(dict(ITEM), _creds()))
    assert res["state"] == "active" and res["platform_listing_id"] == "777"
    volgorde = [c for c in calls if c[0] in ("POST", "PATCH")]
    assert volgorde[0][1].endswith("/shops/99/listings")
    assert volgorde[-1] == ("PATCH", "/v3/application/shops/99/listings/777")


def test_jonger_dan_20_jaar_wordt_geweigerd_zonder_etsy_aan_te_raken(monkeypatch):
    calls = []
    _patch_http(monkeypatch, calls)
    with pytest.raises(ValueError):
        asyncio.run(etsy.EtsyPlatform().create_listing({**ITEM, "title": "Jas 2019"}, _creds()))
    assert not [c for c in calls if c[0] == "POST"]


def test_zonder_foto_geen_listing(monkeypatch):
    calls = []
    _patch_http(monkeypatch, calls)
    with pytest.raises(RuntimeError):
        asyncio.run(etsy.EtsyPlatform().create_listing({**ITEM, "photo_urls": []}, _creds()))
    assert not [c for c in calls if c[0] == "POST"]


def test_geen_koppeling_geeft_duidelijke_fout():
    with pytest.raises(RuntimeError, match="isn't connected"):
        asyncio.run(etsy.EtsyPlatform().create_listing(dict(ITEM), {}))


def test_toegang_alleen_ultra_of_eigenaar(monkeypatch):
    from backend.services import etsy_toegang as t
    t._cache.clear()
    monkeypatch.setattr(settings, "etsy_open_voor_ultra", True)
    monkeypatch.setattr("backend.services.referral_mail.email_van", lambda u: "klant@x.nl")
    monkeypatch.setattr("backend.services.billing.is_owner_email", lambda e: e == "eigenaar@x.nl")
    monkeypatch.setattr("backend.services.light.plan_van_gebruiker", lambda u: "plus")
    assert t.etsy_toegang("u1") is False
    t._cache.clear()
    monkeypatch.setattr("backend.services.light.plan_van_gebruiker", lambda u: "ultra")
    assert t.etsy_toegang("u1") is True
    t._cache.clear()
    monkeypatch.setattr("backend.services.referral_mail.email_van", lambda u: "eigenaar@x.nl")
    monkeypatch.setattr("backend.services.light.plan_van_gebruiker", lambda u: "light")
    assert t.etsy_toegang("u2") is True


def test_jaarveld_gaat_voor_tekst_en_toegang_is_standaard_alleen_eigenaar(monkeypatch):
    assert etsy.jaar_uit_item({"title": "jas 1999", "vintage_year": 1975}) == 1975
    from backend.services import etsy_toegang as t
    t._cache.clear()
    monkeypatch.setattr("backend.services.referral_mail.email_van", lambda u: "klant@x.nl")
    monkeypatch.setattr("backend.services.billing.is_owner_email", lambda e: False)
    monkeypatch.setattr("backend.services.light.plan_van_gebruiker", lambda u: "ultra")
    assert settings.etsy_open_voor_ultra is False
    assert t.etsy_toegang("ultra-klant") is False


def test_titel_begint_met_letter_of_cijfer():
    assert etsy.etsy_titel("(1029) White Ralph Lauren Hoodie - Men XL - Very Good") == "White Ralph Lauren Hoodie - Men XL - Very Good"
    assert etsy.etsy_titel("  *** Vintage jas ") == "Vintage jas"
    assert etsy.etsy_titel("501 Levi's") == "501 Levi's"
    assert len(etsy.etsy_titel("woord " * 60)) <= 140


def test_titel_wordt_schoon_verstuurd(monkeypatch):
    calls = []
    verzonden = {}
    handler = _nep_etsy(calls)

    def vang(req):
        if req.method == "POST" and req.url.path.endswith("/shops/99/listings"):
            verzonden["body"] = req.content.decode()
        return handler(req)

    echt = httpx.AsyncClient
    monkeypatch.setattr(etsy.httpx, "AsyncClient", lambda **kw: echt(transport=httpx.MockTransport(vang), **kw))
    asyncio.run(etsy.EtsyPlatform().create_listing({**ITEM, "title": "(1029) Vintage 1990 jas"}, _creds()))
    assert "title=Vintage+1990+jas" in verzonden["body"]


def test_testverkoper_krijgt_etsy_zonder_plan(monkeypatch):
    from backend.services import etsy_toegang as t
    t._cache.clear()
    monkeypatch.setattr(settings, "etsy_open_voor_ultra", False)
    monkeypatch.setattr(settings, "etsy_testgebruikers", "Test@Winkel.nl, ander@x.nl")
    monkeypatch.setattr("backend.services.billing.is_owner_email", lambda e: False)
    monkeypatch.setattr("backend.services.light.plan_van_gebruiker", lambda u: "light")
    monkeypatch.setattr("backend.services.referral_mail.email_van", lambda u: " test@winkel.nl ")
    assert t.etsy_toegang("tester") is True
    t._cache.clear()
    monkeypatch.setattr("backend.services.referral_mail.email_van", lambda u: "iemand@x.nl")
    assert t.etsy_toegang("iemand") is False


def test_kralenarmband_wordt_geen_blanco_armband():
    bladen = [(1, ("Craft Supplies & Tools", "Jewelry Making", "Bracelet Blanks")),
              (2, ("Jewelry", "Bracelets", "Chain Bracelets")),
              (3, ("Jewelry", "Bracelets", "Beaded Bracelets")),
              (4, ("Jewelry", "Necklaces", "Beaded Necklaces"))]
    item = {"title": "Vintage 2-strand blood coral bracelet with gold clasp", "category": "Armbanden",
            "material": "bloedkoraal, goud"}
    assert etsy.kies_taxonomie(bladen, item) == 3


def test_sectie_antiek_of_vintage_naar_soort():
    secties = [{"shop_section_id": 1, "title": "Armbanden"}, {"shop_section_id": 2, "title": "Antieke Armbanden"},
               {"shop_section_id": 3, "title": "Vintage Armbanden"}, {"shop_section_id": 4, "title": "Vintage Kettingen"}]
    it = {"title": "Bloedkoraal bracelet", "category": "Armbanden"}
    assert etsy.kies_sectie(secties, it, 1980) == 3
    assert etsy.kies_sectie(secties, it, 1900) == 2
    assert etsy.kies_sectie(secties, {"title": "Vintage ring", "category": "ringen"}, 1980) is None


def test_tags_en_materialen_zijn_etsy_proof():
    assert etsy._etsy_woorden(["Antieke Armband!", "x" * 25, "antieke armband", "14k goud"], 13, 20) == ["antieke armband", "14k goud"]


def test_plaatsen_met_sku_vertaling_rank_en_zonder_slottekst(monkeypatch):
    calls, bodies = [], {}
    handler = _nep_etsy(calls)

    def vang(req):
        p, m = req.url.path, req.method
        if p == "/v3/application/shops/99" and m == "GET":
            return httpx.Response(200, json={"languages": ["nl", "en"]})
        if p.endswith("/sections"):
            return httpx.Response(200, json={"results": [{"shop_section_id": 31, "title": "Vintage Armbanden"}]})
        if p.endswith("/inventory") and m == "GET":
            return httpx.Response(200, json={"products": [{"offerings": [{"price": {"amount": 2500, "divisor": 100}, "quantity": 1}]}]})
        if p.endswith("/inventory") and m == "PUT":
            bodies["inv"] = json.loads(req.content)
            return httpx.Response(200, json={})
        if "/translations/" in p:
            bodies["vert"] = (p, req.content.decode())
            return httpx.Response(201, json={})
        if p.endswith("/shops/99/listings") and m == "POST":
            bodies["lst"] = req.content.decode()
        if p.endswith("/images"):
            bodies.setdefault("img", []).append(req.content)
        return handler(req)

    echt = httpx.AsyncClient
    monkeypatch.setattr(etsy.httpx, "AsyncClient", lambda **kw: echt(transport=httpx.MockTransport(vang), **kw))
    monkeypatch.setattr(etsy, "genereer_etsy_velden", lambda i, t: {
        "tags": {x: ["vintage"] for x in t}, "materials": ["goud"], "alt_text": {x: "alt " + x for x in t}})
    item = {**ITEM, "sku": "24-027.12", "price_markup_pct": 25, "category": "Armbanden", "title": "Vintage 1990 armband",
            "_etsy_teksten": {"nl": {"title": "Armband NL", "description": "nl tekst"},
                              "en": {"title": "Bracelet EN", "description": "en text"}}}
    item["title"] = "Vintage 1990 jas"; item["category"] = "jas"
    res = asyncio.run(etsy.EtsyPlatform().create_listing(item, _creds()))
    assert res["state"] == "active"
    assert "title=Armband+NL" in bodies["lst"] and "price=25.0" in bodies["lst"] and "should_auto_renew=true" in bodies["lst"]
    assert "shop_section_id" not in bodies["lst"]  # jas: geen sectiematch
    assert bodies["inv"]["products"][0]["sku"] == "24-027.12"
    assert bodies["inv"]["products"][0]["offerings"][0]["readiness_state_id"] == 6
    assert bodies["vert"][0].endswith("/translations/en") and "Bracelet+EN" in bodies["vert"][1]
    assert b'name="rank"' in bodies["img"][0] and b"alt nl" in bodies["img"][0]


def test_materialen_zonder_koppelteken_tags_met():
    assert etsy._etsy_woorden(["rose-goud", "14k"], 13, 45, koppelteken=False) == ["rose goud", "14k"]
    assert etsy._etsy_woorden(["rose-goud"], 13, 20) == ["rose-goud"]


def test_vertaling_valt_terug_op_winkelcode_en_us(monkeypatch):
    calls, gezien = [], []
    handler = _nep_etsy(calls)

    def vang(req):
        p, m = req.url.path, req.method
        if p == "/v3/application/shops/99" and m == "GET":
            return httpx.Response(200, json={"languages": ["nl", "en-US"]})
        if "/translations/" in p:
            gezien.append(p.rsplit("/", 1)[1])
            return httpx.Response(400 if p.endswith("/en") else 201, json={"error": "x"})
        return handler(req)

    echt = httpx.AsyncClient
    monkeypatch.setattr(etsy.httpx, "AsyncClient", lambda **kw: echt(transport=httpx.MockTransport(vang), **kw))
    monkeypatch.setattr(etsy, "genereer_etsy_velden", lambda i, t: {"tags": {x: [] for x in t}, "materials": [], "alt_text": {}})
    item = {**ITEM, "_etsy_teksten": {"nl": {"title": "NL", "description": "n"}, "en": {"title": "EN", "description": "e"}}}
    res = asyncio.run(etsy.EtsyPlatform().create_listing(item, _creds()))
    assert gezien == ["en", "en-US"] and "waarschuwingen" not in res


def test_drie_betalende_vrienden_geven_etsy_zonder_ultra(monkeypatch):
    from backend.services import etsy_toegang as t
    monkeypatch.setattr(settings, "etsy_open_voor_ultra", True)
    monkeypatch.setattr("backend.services.referral_mail.email_van", lambda u: "klant@x.nl")
    monkeypatch.setattr("backend.services.billing.is_owner_email", lambda e: False)
    monkeypatch.setattr("backend.services.light.plan_van_gebruiker", lambda u: "pro")
    for n, verwacht in ((2, False), (3, True), (5, True)):
        t._cache.clear()
        monkeypatch.setattr("backend.services.vriendenvoordeel.betalende_vrienden", lambda u, n=n: n)
        assert t.etsy_toegang("u1") is verwacht
    # Etsy zelf blijft dicht zolang de vlag uit staat, ook met genoeg vrienden.
    t._cache.clear()
    monkeypatch.setattr(settings, "etsy_open_voor_ultra", False)
    assert t.etsy_toegang("u1") is False


def test_eigenschappen_uit_artikel_mieneke():
    item = {"title": "Vintage 2-strengs bloedkoraal armband met 9 karaat gouden bloemsluiting (20 cm)",
            "description": "100% natuurlijk bloedkoraal. 9 karaat geelgouden sluiting.", "vintage_year": 1960}
    uit = {k["property_id"]: k for k in etsy.kies_eigenschappen(EIGENSCHAPPEN, item)}
    assert uit[1]["value_ids"] == [99]                      # edelsteen koraal
    assert uit[2]["values"] == ["Gold", "Coral"]            # materiaal, gewoon Gold bij geelgoud
    assert uit[3]["value_ids"] == [5102]                    # 9k
    assert uit[4]["values"] == ["20"] and uit[4]["scale_id"] == 7
    assert uit[5]["value_ids"] == [1067]                    # verstelbaar: standaard Nee
    assert uit[6]["value_ids"] == [2310]                    # ontvanger vrouw
    assert uit[7]["value_ids"] == [2392]                    # 1960 = mid-century


def test_eigenschappen_leeg_laten_als_het_niet_blijkt():
    item = {"title": "Armband", "description": "Mooi."}
    uit = {k["property_id"] for k in etsy.kies_eigenschappen(EIGENSCHAPPEN, item)}
    assert 1 not in uit and 2 not in uit and 3 not in uit and 4 not in uit and 7 not in uit
    nep = {"title": "Glaskraal armband zilver", "description": ""}
    assert 1 not in {k["property_id"] for k in etsy.kies_eigenschappen(EIGENSCHAPPEN, nep)}
    verguld = {"title": "Verguld armband 14k", "description": ""}
    assert 3 not in {k["property_id"] for k in etsy.kies_eigenschappen(EIGENSCHAPPEN, verguld)}


def test_eigen_artikelnummer_pakt_origineel(monkeypatch):
    class Q:
        def __init__(self, rijen): self.rijen = rijen
        def select(self, *a): return self
        def eq(self, *a): return self
        def limit(self, *a): return self
        def execute(self): return type("R", (), {"data": self.rijen})()
    class DB:
        def __init__(self, rijen): self.rijen = rijen
        def table(self, n): return Q(self.rijen)
    import backend.database as database
    rijen = [{"id": "a", "sku": "24-027.12", "photo_urls": ["x"]}, {"id": "b", "sku": "REV-B", "photo_urls": ["x"]}]
    monkeypatch.setattr(database, "get_db", lambda: DB(rijen))
    assert etsy.eigen_artikelnummer({"id": "b", "sku": "REV-B", "title": "t", "photo_urls": ["x"]}, "u") == "24-027.12"
    assert etsy.eigen_artikelnummer({"id": "z", "sku": "24-001", "title": "t"}, "u") == "24-001"
    rijen.append({"id": "c", "sku": "24-099", "photo_urls": ["x"]})
    assert etsy.eigen_artikelnummer({"id": "b", "sku": "REV-B", "title": "t", "photo_urls": ["x"]}, "u") == "REV-B"


# --- Mieneke, 28-11-2026: ringen, ringmaat, afgeronde prijs -----------------
def test_ring_komt_bij_statement_rings_niet_bij_art_objects():
    art_deco = {"title": "Art Deco Ring 8 Karaat Goud met Robijn en Markasiet | Voordeelsieraden", "category": "sieraden ringen"}
    antiek = {"title": "Antieke ring met robijn", "category": "sieraden antiek"}
    assert etsy.juwelen_blad(art_deco) == 1240          # Statement Rings
    assert etsy.juwelen_blad(antiek) == 1240            # categorie "antiek": soort uit de titel
    assert etsy.juwelen_blad({"title": "Signet 14k gouden zegel ring", "category": "sieraden ringen"}) == 2152
    assert etsy.juwelen_blad({"title": "Diamant solitair ring", "category": "sieraden ringen"}) == 1238


def test_oorbellen_en_kettingen_krijgen_eigen_categorie():
    assert etsy.juwelen_blad({"title": "Parel set oorbellen", "category": "sieraden oorbellen"}) == 1214
    assert etsy.juwelen_blad({"title": "Creolen antiek", "category": "sieraden oorbellen"}) == 1212
    assert etsy.juwelen_blad({"title": "Bloedkoraal ketting", "category": "sieraden kettingen"}) == 1218
    assert etsy.juwelen_blad({"title": "Anker schakel ketting 43cm", "category": "sieraden kettingen"}) == 1221
    assert etsy.juwelen_blad({"title": "Kruis ketting hanger", "category": "sieraden kettinghangers"}) == 1229
    assert etsy.juwelen_blad({"title": "Vest", "category": "kleding"}) is None


def test_us_ringmaat():
    assert etsy.us_ringmaat({"description": "Ringmaat: 17,5 (EU maat 55 / US maat 7¼)"}) == "7 1/4"
    assert etsy.us_ringmaat({"description": "De ringmaat is 16,25(51), breedte"}) == "5 3/4"
    assert etsy.us_ringmaat({"description": "Ringmaat: 17,75"}) == "7 1/2"
    assert etsy.us_ringmaat({"description": "geen maat"}) is None


def test_ringmaat_wordt_us_eigenschap():
    props = [{"property_id": 54142602013, "name": "Ring size", "supports_attributes": True, "is_multivalued": False,
              "scales": [{"scale_id": 20, "display_name": "US/CA"}, {"scale_id": 21, "display_name": "UK/AU"}],
              "possible_values": [{"value_id": 7, "name": "7 1/4"}, {"value_id": 8, "name": "7 1/2"}]}]
    keuze = etsy.kies_eigenschappen(props, {"title": "Ring", "description": "Ringmaat: 17,5 (EU maat 55 / US maat 7¼)"})
    assert keuze == [{"property_id": 54142602013, "value_ids": [7], "values": ["7 1/4"], "scale_id": 20}]


def test_etsy_prijs_hele_euros():
    assert etsy.etsy_prijs(389, 25) == 486.0
    assert etsy.etsy_prijs(299, 25) == 374.0
    assert etsy.etsy_prijs(1199, 25) == 1499.0


def test_kettinghanger_zoekt_losse_hanger_in_etsy_lijst():
    bladeren = [(1229, ("Jewelry", "Necklaces", "Pendant Necklaces")),
                (6427, ("Craft Supplies & Tools", "Beads, Gems & Cabochons", "Charms & Pendants", "Pendants")),
                (1221, ("Jewelry", "Necklaces", "Chain Necklaces"))]
    hanger = {"title": "Kruis ketting hanger", "category": "sieraden kettinghangers"}
    assert etsy.kies_taxonomie(bladeren, hanger) == 6427
    assert etsy._is_supply(6427) is True and etsy._is_supply(1229) is False
    assert etsy.kies_taxonomie(bladeren[:1], hanger) == 1229       # vangnet
    assert etsy.kies_taxonomie(bladeren, {"title": "Ketting 43cm", "category": "sieraden kettingen"}) == 1221


def test_aantal_strengen_standaard_een_en_uit_tekst():
    assert etsy.strengen_uit_tekst("bloedkoraal kralenketting") == 1
    assert etsy.strengen_uit_tekst("Vintage 2-strengs bloedkoraal armband") == 2
    assert etsy.strengen_uit_tekst("drie rijen koraal") == 3
    props = [{"property_id": 77, "name": "Number of strands", "display_name": "Number of strands", "supports_attributes": True,
              "is_multivalued": False, "possible_values": [{"value_id": 1, "name": "1"}, {"value_id": 2, "name": "2"}]}]
    uit = etsy.kies_eigenschappen(props, {"title": "Bloedkoraal kralenketting", "category": "sieraden kettingen"})
    assert [(k["property_id"], k["values"]) for k in uit if k["property_id"] == 77] == [(77, ["1"])]
    uit = etsy.kies_eigenschappen(props, {"title": "2-strengs koraal ketting", "category": "sieraden kettingen"})
    assert [k["values"] for k in uit if k["property_id"] == 77] == [["2"]]
    props[0]["possible_values"] = []
    uit = etsy.kies_eigenschappen(props, {"title": "koraal ketting", "category": "sieraden kettingen"})
    assert [k["values"] for k in uit if k["property_id"] == 77] == [["1"]]


def test_bloedkoraal_wordt_red_coral():
    from backend.services.crosslist import pas_woordenlijst_toe as w
    assert w("Blood coral necklace", "en") == "Red coral necklace"
    assert w("Vintage Blood Coral Bracelet", "en") == "Vintage Red Coral Bracelet"
    assert w("blood-coral beads, BLOOD CORAL", "en") == "red coral beads, RED CORAL"
    assert w("bloedkoraal", "nl") == "bloedkoraal"


_ECHTE_ALT = etsy.alt_tekst_uit_foto


@pytest.fixture(autouse=True)
def _geen_model_voor_foto_alt(monkeypatch):
    monkeypatch.setattr(etsy, "alt_tekst_uit_foto", lambda *a, **k: None)


def _nep_model(monkeypatch, tekst=None, fout=None):
    import types
    from backend.services import crosslist
    gezien = []

    class Berichten:
        def create(self, **kw):
            gezien.append(kw)
            if fout:
                raise fout
            return types.SimpleNamespace(content=[types.SimpleNamespace(type="text", text=tekst)])

    monkeypatch.setattr(crosslist, "_claude_client", lambda: types.SimpleNamespace(messages=Berichten()))
    return gezien


def test_alt_tekst_uit_foto_stuurt_de_foto_mee_en_past_woordenlijst_toe(monkeypatch):
    gezien = _nep_model(monkeypatch, ' "Close-up of a blood coral bead."\n')
    png = b"\x89PNG\r\n\x1a\n" + b"0" * 20
    alt = _ECHTE_ALT({"title": "Bloedkoraal ketting", "material": "koraal"}, png, "en", 2, 5)
    assert alt == "Close-up of a red coral bead."
    blok = gezien[0]["messages"][0]["content"]
    assert blok[0]["type"] == "image" and blok[0]["source"]["media_type"] == "image/png"
    assert "photo 2 of 5" in blok[1]["text"]


def test_alt_tekst_uit_foto_geeft_none_bij_fout_of_te_grote_foto(monkeypatch):
    _nep_model(monkeypatch, fout=RuntimeError("api weg"))
    assert _ECHTE_ALT({"title": "x"}, b"\xff\xd8" + b"0" * 10, "en", 1, 1) is None
    gezien = _nep_model(monkeypatch, "iets")
    assert _ECHTE_ALT({"title": "x"}, b"0" * 4_000_000, "en", 1, 1) is None and not gezien


def test_elke_foto_krijgt_eigen_alt_tekst_bij_plaatsen(monkeypatch):
    calls, bodies = [], {}
    handler = _nep_etsy(calls)

    def vang(req):
        p, m = req.url.path, req.method
        if p == "/v3/application/shops/99" and m == "GET":
            return httpx.Response(200, json={"languages": ["en"]})
        if p.endswith("/images"):
            bodies.setdefault("img", []).append(req.content)
        return handler(req)

    echt = httpx.AsyncClient
    monkeypatch.setattr(etsy.httpx, "AsyncClient", lambda **kw: echt(transport=httpx.MockTransport(vang), **kw))
    monkeypatch.setattr(etsy, "genereer_etsy_velden", lambda i, t: {
        "tags": {x: ["vintage"] for x in t}, "materials": ["goud"], "alt_text": {x: "tekstalt" for x in t}})
    monkeypatch.setattr(etsy, "alt_tekst_uit_foto", lambda item, b, taal, nr, n: f"foto{nr}van{n}" if nr != 2 else None)
    item = {**ITEM, "photo_urls": [f"https://x.test/photos/{n}.jpg" for n in (1, 2, 3)]}
    asyncio.run(etsy.EtsyPlatform().create_listing(item, _creds()))
    fotos = bodies["img"]
    assert len(fotos) == 3
    assert b"foto1van" in fotos[0] and b"tekstalt" not in fotos[0]
    # model faalde voor foto 2: reservetekst met fotonummer, nooit kaal en niet gelijk aan foto 1
    assert b"tekstalt (photo 2 of 3)" in fotos[1]
    assert b"foto3van3" in fotos[2]


def _gem_eigenschappen(multi=False):
    namen = ["Diamond", "Sapphire", "Ruby", "Garnet", "Coral", "Moissanite", "Iolite", "Amethyst", "Pearl"]
    return [{"property_id": 1, "name": "Gemstone type", "display_name": "Gemstone", "supports_attributes": True,
             "is_multivalued": multi, "max_values_allowed": 3 if multi else None, "scales": [],
             "possible_values": [{"value_id": 100 + i, "name": n} for i, n in enumerate(namen)]},
            {"property_id": 8, "name": "Stone source", "display_name": "Stone source", "supports_attributes": True,
             "is_multivalued": False, "scales": [], "possible_values": [{"value_id": 900, "name": "Natural"}]}]


def _gem(item, multi=False):
    uit = {k["property_id"]: k for k in etsy.kies_eigenschappen(_gem_eigenschappen(multi), item)}
    return uit.get(1, {}).get("values"), 8 in uit


def test_ring_met_meer_stenen_krijgt_een_edelsteen_mieneke_03_12():
    # Diamanten en saffier: de gekleurde steen is de hoofdsteen, niet de diamant.
    ring = {"title": "Diamanten saffier 14k gouden ring dame", "description": "Ring met solitair saffier geflankeerd door 6 diamantjes."}
    assert _gem(ring) == (["Sapphire"], True)
    # Middensteen genoemd: die wint.
    ring = {"title": "Robijn diamanten ring", "description": "Ring met centrale diamant omlijst door robijnen."}
    assert _gem(ring) == (["Diamond"], True)
    # Alleen diamanten: diamant.
    assert _gem({"title": "Ring met 6 diamanten", "description": ""}) == (["Diamond"], True)
    # Meerwaardig veld: alle stenen.
    assert _gem({"title": "Ring diamant saffier robijn", "description": ""}, multi=True)[0] == ["Diamond", "Sapphire", "Ruby"]


def test_ring_nieuwe_stenen_en_synthetisch_blijft_een_steen_maar_niet_natural():
    assert _gem({"title": "Ring met moissaniet", "description": "briljant geslepen moissaniet"}) == (["Moissanite"], False)
    assert _gem({"title": "Heren ring", "description": "zegelring met synthetische Robijn"}) == (["Ruby"], False)
    assert _gem({"title": "Ring met ioliet", "description": "ovale ioliet edelsteen"}) == (["Iolite"], True)


def test_ring_zonder_steen_of_met_nep_blijft_leeg():
    assert _gem({"title": "Titanium 14 karaats gouden design ring", "description": "graveerplaatje"}) == (None, False)
    assert _gem({"title": "Ring met glazen kralen en imitatie robijn", "description": ""})[0] is None


def test_alt_tekst_uit_foto_geeft_ruimte_voor_denken_en_probeert_opnieuw(monkeypatch):
    # Regressie 03-12 (Mieneke): max_tokens 200 liet bij een denkend model geen tekst over.
    from backend.services import crosslist
    import types
    gezien = []

    class Berichten:
        def create(self, **kw):
            gezien.append(kw)
            if len(gezien) == 1:  # eerste antwoord: alleen denken, geen tekst
                return types.SimpleNamespace(stop_reason="max_tokens", content=[types.SimpleNamespace(type="thinking")])
            return types.SimpleNamespace(stop_reason="end_turn", content=[types.SimpleNamespace(type="text", text="Close-up of the clasp.")])

    monkeypatch.setattr(crosslist, "_claude_client", lambda: types.SimpleNamespace(messages=Berichten()))
    assert _ECHTE_ALT({"title": "x"}, b"\xff\xd8\xff" + b"0" * 10, "en", 2, 3) == "Close-up of the clasp."
    assert len(gezien) == 2 and all(k["max_tokens"] >= 1000 for k in gezien)


def test_alt_reserve_is_nooit_kaal_en_verschilt_per_foto():
    assert etsy._alt_reserve("Gold ring", 1, 3, "en") == "Gold ring"
    assert etsy._alt_reserve("Gold ring", 2, 3, "en") == "Gold ring (photo 2 of 3)"
    assert etsy._alt_reserve("Gouden ring", 3, 3, "nl") == "Gouden ring (foto 3 van 3)"
    assert len(etsy._alt_reserve("x" * 600, 2, 3, "en")) <= 500 and etsy._alt_reserve(None, 2, 3, "en") is None


def test_foto_voor_model_zet_onbekende_formaten_om_naar_jpeg():
    # Regressie 04-12 (Mieneke): AVIF/TIFF-foto's werden als "jpeg" naar de API gestuurd en geweigerd.
    import io
    from PIL import Image
    buf = io.BytesIO()
    Image.new("RGB", (40, 40), (200, 160, 40)).save(buf, "TIFF")
    uit = etsy._foto_voor_model(buf.getvalue())
    assert uit[:3] == b"\xff\xd8\xff" and etsy._beeldtype(uit) == "image/jpeg"
    jpg = io.BytesIO()
    Image.new("RGB", (40, 40)).save(jpg, "JPEG")
    assert etsy._foto_voor_model(jpg.getvalue()) == jpg.getvalue()  # JPEG blijft ongemoeid
    assert etsy._foto_voor_model(b"geen beeld") is None


# --- Mieneke 09-12-2026: secties, hangers, aanbevolen eigenschappen, alt-tekst ---
_MIENEKE_SECTIES = [{"shop_section_id": i, "title": t} for i, t in enumerate(
    ["Antiek en Vintage Ringen", "Bracelets", "Pendants", "Earrings", "Antique Bracelets", "Vintage Bracelets",
     "Antique Necklaces", "Vintage Necklaces", "Antique Earrings", "Vintage Earrings", "Antique Brooches",
     "Vintage Brooches"], start=1)]


def _sec(titel, cat, jaar):
    sid = etsy.kies_sectie(_MIENEKE_SECTIES, {"title": titel, "category": cat}, jaar)
    return next((s["title"] for s in _MIENEKE_SECTIES if s["shop_section_id"] == sid), None)


def test_secties_engelse_en_nederlandse_namen():
    assert _sec("Gouden ring", "sieraden ringen", 1960) == "Antiek en Vintage Ringen"
    assert _sec("Gouden armband", "sieraden armbanden", 1960) == "Vintage Bracelets"
    assert _sec("Gouden armband", "sieraden armbanden", 1890) == "Antique Bracelets"
    assert _sec("Gouden ketting", "sieraden kettingen", 1960) == "Vintage Necklaces"
    assert _sec("Gouden oorbellen", "sieraden oorbellen", 1890) == "Antique Earrings"
    assert _sec("Gouden broche", "sieraden broches", 1960) == "Vintage Brooches"
    assert _sec("Gouden ketting hanger", "sieraden kettinghangers", 1960) == "Pendants"
    # "ring" mag niet in "Earrings" blijven hangen
    assert _sec("Gouden ring", "sieraden ringen", 1890) == "Antiek en Vintage Ringen"


def test_hanger_zonder_ketting_uit_omschrijving():
    it = {"title": "Gouden hanger robijn", "category": "sieraden kettingen",
          "description": "Fraaie hanger, levering exclusief collier."}
    assert etsy.jw_soort(it) == "hanger"
    assert etsy.jw_soort({**it, "description": "Mooie ketting met slot."}) == "ketting"
    assert etsy.jw_soort({"title": "Hanger", "category": "sieraden hangers"}) == "hanger"


def _prop(pid, naam, vals=(), multi=False, scales=(), mx=None):
    return {"property_id": pid, "name": naam, "display_name": naam, "supports_attributes": True, "is_multivalued": multi,
            "possible_values": [{"value_id": i + 1, "name": v} for i, v in enumerate(vals)],
            "scales": [{"scale_id": i + 1, "display_name": x} for i, x in enumerate(scales)], "max_values_allowed": mx}


def _gekozen(props, item):
    namen = {p["property_id"]: p["name"] for p in props}
    return {namen[k["property_id"]]: k["values"] + ([f"s{k['scale_id']}"] if k["scale_id"] else [])
            for k in etsy.kies_eigenschappen(props, item)}


def test_ring_aanbevolen_eigenschappen_uit_tekst():
    props = [_prop(1, "Gemstone type", ["Diamond"], True), _prop(2, "Gem color", ["Clear", "Red"]),
             _prop(3, "Band color", ["Yellow", "White"]), _prop(4, "Swivel", ["Yes", "No"]),
             _prop(5, "Raw stone", ["Yes", "No"]), _prop(6, "Gem cut", ["Brilliant", "Rose"])]
    it = {"title": "14k gouden ring met briljant geslepen diamant", "category": "sieraden ringen",
          "description": "14 karaats geelgouden ring met diamant."}
    g = _gekozen(props, it)
    assert g["Gem color"] == ["Clear"] and g["Band color"] == ["Yellow"] and g["Gem cut"] == ["Brilliant"]
    assert g["Swivel"] == ["No"] and g["Raw stone"] == ["No"]
    wit = _gekozen(props, {**it, "title": "14k witgouden ring met diamant", "description": ""})
    assert wit["Band color"] == ["White"] and "Gem cut" not in wit


def test_afmetingen_hanger_broche_oorbel_met_eenheid():
    assert etsy.afmetingen_mm("afmetingen zijn 26x15mm, gewicht 1,3 gram") == (15.0, 26.0)
    assert etsy.afmetingen_mm("lengte van dit sieraad is 53mm") == (None, 53.0)
    assert etsy.afmetingen_mm("breedte 12 mm en lengte 6 cm") == (12.0, 60.0)
    assert etsy.afmetingen_mm("gewicht 4 gram, 13x12") == (None, None)     # zonder eenheid: leeg
    props = [_prop(7, "Width", scales=["Millimeters", "Centimeters"]), _prop(8, "Length", scales=["Millimeters", "Centimeters"]),
             _prop(9, "Shape", ["Heart", "Round"]), _prop(10, "Placement", ["Earlobe"], True, mx=5),
             _prop(11, "Gem color", ["Clear", "White"]), _prop(12, "Gemstone type", ["Diamond", "Pearl"], True)]
    oor = {"title": "18k witgouden oorbellen zoetwaterparel en diamant", "category": "sieraden oorbellen",
           "description": "oorbellen met parel en 5 diamanten in hartvormige zetting, afmetingen knop 13x12mm"}
    g = _gekozen(props, oor)
    assert g["Width"] == ["12", "s1"] and g["Length"] == ["13", "s1"]
    assert g["Placement"] == ["Earlobe"] and g["Gem color"] in (["Clear"], ["White"])


def test_witgoud_uitsluitzin_telt_niet():
    props = [_prop(1, "Material multi", ["Gold", "White gold"], True)]
    it = {"title": "14k gouden broche", "category": "sieraden broches",
          "description": "witgouden uitvoeringen worden zelden aangeboden"}
    assert _gekozen(props, it)["Material multi"] == ["Gold"]


def test_alt_tekst_krijgt_specificatie_mee(monkeypatch):
    gezien = _nep_model(monkeypatch, "Oorbel van witgoud met diamant.")
    png = b"\x89PNG\r\n\x1a\n" + b"0" * 20
    it = {"title": "Oorbellen", "material": "goud", "description": "18 karaats witgouden oorbellen met diamanten"}
    assert _ECHTE_ALT(it, png, "nl", 2, 3) == "Oorbel van witgoud met diamant."
    tekst = gezien[0]["messages"][0]["content"][1]["text"]
    assert "witgouden oorbellen met diamanten" in tekst and "white gold" in tekst


def test_echte_etsy_namen_ring_oorbel_hanger():
    """Namen en waarden zoals Etsy ze op 09-12-2026 teruggaf (seller-taxonomy .../properties)."""
    ring = [_prop(1, "Gemstone type", ["Diamond"]), _prop(2, "Gem color", ["Colorless", "Red"]),
            _prop(3, "Band color", ["Gold", "Yellow", "White"]), _prop(4, "Spinner", ["Yes", "No"]),
            {**_prop(5, "Raw", ["Yes", "No"]), "display_name": "Raw stone"}, _prop(6, "Cut type", ["Brilliant", "Oval"])]
    g = _gekozen(ring, {"title": "14k geelgouden ring met briljant geslepen diamant", "category": "sieraden ringen"})
    assert g["Gem color"] == ["Colorless"] and g["Band color"] == ["Yellow"] and g["Cut type"] == ["Brilliant"]
    assert g["Spinner"] == ["No"] and g["Raw"] == ["No"]
    oor = [_prop(7, "Small jewelry width", scales=["Centimeters", "Inches", "Millimeters"]),
           _prop(8, "Small jewelry length", scales=["Centimeters", "Inches", "Millimeters"]),
           _prop(9, "Earring location", ["Cartilage", "Earlobe"], True), _prop(10, "Shape", ["Heart", "Circle"])]
    g = _gekozen(oor, {"title": "oorbellen", "category": "sieraden oorbellen", "description": "hartvormig, afmetingen knop 13x12mm"})
    assert g["Small jewelry width"] == ["12", "s3"] and g["Small jewelry length"] == ["13", "s3"]
    assert g["Earring location"] == ["Earlobe"] and g["Shape"] == ["Heart"]
    hanger = [_prop(11, "General material", ["Gold", "Silver"]), _prop(12, "Width", scales=["Centimeters", "Millimeters"]),
              _prop(13, "Small jewelry length", scales=["Centimeters", "Inches", "Millimeters"])]
    g = _gekozen(hanger, {"title": "14k gouden ketting hanger", "category": "sieraden kettinghangers",
                          "description": "Afmetingen zijn 26x15mm, levering exclusief collier."})
    assert g["General material"] == ["Gold"] and g["Width"] == ["15", "s2"] and g["Small jewelry length"] == ["26", "s3"]
