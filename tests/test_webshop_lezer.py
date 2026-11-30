"""Producten lezen uit een JouwWeb-winkel via de openbare pagina (echte pagina van 19-11-2026)."""
from pathlib import Path

import pytest

from backend.platforms.webshop_lezer import WinkelFout, lees_product, normaliseer

PAGINA = (Path(__file__).parent / "fixtures" / "jouwweb_productpagina.html").read_text()
URL = "https://www.brocantedepot.com/product/24969399/aardewerk-vergiet"


def test_echte_productpagina_wordt_gelezen():
    p = lees_product(PAGINA, URL)
    assert p["platform_listing_id"] == "24969399"
    assert p["title"] == "Aardewerk vergiet"
    assert p["price"] == 55.0
    assert p["sku"] == "261109"
    assert p["is_closed"] is False
    assert p["description"] == ("Prachtig vergiet van Frans aardewerk\n"
                                "13 cm hoog, 21 cm doorsnede aan de bovenkant")
    assert len(p["photo_urls"]) == 8 and p["photo_url"] == p["photo_urls"][0]


def test_geen_productpagina_geeft_none():
    assert lees_product("<html><body>Over ons</body></html>", "https://x.nl/over-ons") is None


def test_uitverkocht_wordt_herkend():
    html = PAGINA.replace("schema.org/InStock", "schema.org/OutOfStock")
    assert lees_product(html, URL)["is_closed"] is True


@pytest.mark.parametrize("adres,uit", [("brocantedepot.com", "https://brocantedepot.com"),
                                        ("https://www.x.nl/pad/?a=1", "https://www.x.nl")])
def test_adres_wordt_schoon(adres, uit):
    assert normaliseer(adres) == uit


@pytest.mark.parametrize("slecht", ["", "   ", "geenpunt"])
def test_slecht_adres_geeft_fout(slecht):
    with pytest.raises(WinkelFout):
        normaliseer(slecht)


def test_magento_export_wordt_gelezen(tmp_path):
    from backend.platforms.magento_csv import lees_bestand

    kop = "sku,store_view_code,name,description,short_description,price,url_key,base_image,additional_images,product_online,is_in_stock,additional_attributes,categories"
    rij1 = '12,,Dava Rock Control plectrum,"<p>Mooi</p><p>plectrum</p>",kort,1.446281,dava-12,/import/d/a/x-1.jpg,"/import/d/a/x-1.jpg,/import/d/a/x-2.jpg",1,1,"manufacturer=Dava,color=Rood",Default Category/Plectrums'
    rij2 = "13,,Weg,,,2.0,weg-13,/import/w.jpg,,2,1,,Default Category/X"
    f = tmp_path / "e.csv"
    f.write_text("\n".join([kop, rij1, rij2]) + "\n", encoding="utf-8")
    p = lees_bestand(f, "https://www.papas-plectrums.nl")
    assert p[0]["price"] == 1.75 and p[0]["brand"] == "Dava" and not p[0]["is_closed"]
    assert p[0]["photo_urls"] == ["https://www.papas-plectrums.nl/media/catalog/product/import/d/a/x-1.jpg",
                                  "https://www.papas-plectrums.nl/media/catalog/product/import/d/a/x-2.jpg"]
    assert p[0]["description"] == "Mooi\nplectrum"
    assert p[1]["is_closed"] is True
