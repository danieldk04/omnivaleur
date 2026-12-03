"""Vaste foto's per verkoper (Mieneke, 02-12-2026): achteraan, niet op de eigen webshops."""
from backend.services import crosslist, instellingen

V = ["https://x.test/vast/1.jpg", "https://x.test/vast/2.jpg"]


def test_vaste_fotos_komen_achteraan_op_marktplaatsen_niet_op_shopify():
    item = {"title": "t", "photo_urls": ["a", "b"]}
    for kanaal in ("marktplaats", "2dehands", "vinted", "etsy", "ebay", "woocommerce"):
        assert crosslist.met_vaste_fotos(item, kanaal, V)["photo_urls"] == ["a", "b"] + V
    for kanaal in ("shopify", "revaleur"):
        assert crosslist.met_vaste_fotos(item, kanaal, V)["photo_urls"] == ["a", "b"]
    assert item["photo_urls"] == ["a", "b"]  # invoer blijft heel


def test_vaste_fotos_twee_keer_toepassen_geeft_hetzelfde_en_haalt_ze_van_shopify():
    item = {"photo_urls": ["a"] + V}
    eenmaal = crosslist.met_vaste_fotos(item, "vinted", V)
    assert eenmaal["photo_urls"] == ["a"] + V
    assert crosslist.met_vaste_fotos(eenmaal, "vinted", V) == eenmaal
    assert crosslist.met_vaste_fotos(item, "shopify", V)["photo_urls"] == ["a"]


def test_vaste_fotos_gaan_voor_bij_het_maximum():
    item = {"photo_urls": [f"f{i}" for i in range(15)]}
    etsy = crosslist.met_vaste_fotos(item, "etsy", V)["photo_urls"]
    assert len(etsy) == 10 and etsy[-2:] == V and etsy[0] == "f0"
    mp = crosslist.met_vaste_fotos(item, "marktplaats", V)["photo_urls"]
    assert len(mp) == 12 and mp[-2:] == V


def test_zonder_vaste_fotos_verandert_er_niets():
    item = {"photo_urls": ["a"]}
    assert crosslist.met_vaste_fotos(item, "vinted", []) is item


def test_instelling_houdt_alleen_https_en_hooguit_drie():
    s = instellingen._schoon({"vaste_fotos": ["https://a/1.jpg", "http://a/2.jpg", 5, " https://a/3.jpg ",
                                              "https://a/4.jpg", "https://a/5.jpg"]})
    assert s["vaste_fotos"] == ["https://a/1.jpg", "https://a/3.jpg", "https://a/4.jpg"]
    assert instellingen._schoon({})["vaste_fotos"] == []
