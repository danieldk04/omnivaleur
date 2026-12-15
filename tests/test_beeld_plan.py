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
