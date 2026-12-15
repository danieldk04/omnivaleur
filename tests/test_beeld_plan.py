"""Elk onderwerpbeeld in beeld_plan.PLAN moet een bestaande scene hebben, in beide talen
tekenen en dezelfde sleutels per taal hebben (15-12-2026)."""
from backend.content.beeld_plan import APP_SCREENSHOTS, PLAN
from backend.content.scene_hero import SCENES, svg_voor


def test_elke_scene_tekent_in_beide_talen():
    for slug, (scene, en, nl) in PLAN.items():
        assert scene in SCENES, slug
        assert set(en) == set(nl), slug
        assert svg_voor(scene, en).startswith("<svg"), slug
        assert svg_voor(scene, nl).startswith("<svg"), slug


def test_screenshots_bestaan():
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent / "frontend"
    for slug, srcs in APP_SCREENSHOTS.items():
        assert slug in PLAN
        for s in srcs:
            assert (root / s.lstrip("/")).is_file(), s


def test_automatische_keuze_geeft_beeld_en_alt():
    from backend.content.beeld_auto import kies
    from backend.content.scene_hero import svg_voor
    rijen = [
        ({"language": "en", "pillar": "A", "title": "eBay to Shopify Crosslisting 2026", "quick_answer": "Push listings. Second."}, "ebay-to-shopify-crosslisting", "koppeling"),
        ({"language": "nl", "pillar": "C", "title": "Omnivaleur vs Vendoo", "quick_answer": "Omnivaleur is gebouwd voor Europa."}, "omnivaleur-vs-vendoo", "vs"),
        ({"language": "en", "pillar": "B", "title": "Vintage Camera Reselling Automation 2026", "quick_answer": "Cross-list cameras."}, "vintage-camera-reselling-automation", "artikel"),
        ({"language": "en", "pillar": "B", "title": "Vintage Camera Pricing: how to price and list on eBay and Etsy", "quick_answer": "x."}, "vintage-camera-reselling-how-to-price-and-list-on-ebay-and-etsy", "artikel"),
    ]
    for rij, slug, verwacht in rijen:
        scene, params, alt = kies(rij, slug)
        assert scene == verwacht, slug
        assert alt and svg_voor(scene, params).startswith("<svg")
