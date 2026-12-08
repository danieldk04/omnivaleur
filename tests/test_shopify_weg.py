from backend.services.shopify_weg import (niet_meer_te_koop, te_veel_tegelijk,
                                          weg_uit_winkel, winkelproducten)


def _p(status="active", *varianten):
    return {"status": status, "variants": [
        {"inventory_management": m, "inventory_policy": p, "inventory_quantity": n}
        for m, p, n in varianten]}


def test_wat_niet_meer_te_koop_is():
    assert niet_meer_te_koop(None)
    assert niet_meer_te_koop(_p("archived", ("shopify", "deny", 5)))
    assert niet_meer_te_koop(_p("active", ("shopify", "deny", 0), ("shopify", "deny", -1)))


def test_wat_gewoon_te_koop_blijft():
    assert not niet_meer_te_koop(_p("active", ("shopify", "deny", 0), ("shopify", "deny", 2)))
    assert not niet_meer_te_koop(_p("active", ("shopify", "continue", 0)))
    assert not niet_meer_te_koop(_p("active", (None, "deny", 0)))
    assert not niet_meer_te_koop(_p("draft", ("shopify", "deny", 1)))
    assert not niet_meer_te_koop(_p("active"))


def test_alleen_verwijderd_of_gearchiveerd_gaat_overal_af():
    assert weg_uit_winkel(None)
    assert weg_uit_winkel(_p("archived", ("shopify", "deny", 5)))
    assert not weg_uit_winkel(_p("active", ("shopify", "deny", 0)))
    assert not weg_uit_winkel(_p("draft", ("shopify", "deny", 0)))


def test_zelf_geplaatst_en_weer_weggehaald_telt_niet():
    def rij(status, gezet, nummer="1"):
        return {"platform": "shopify", "platform_listing_id": nummer, "status": status, "listed_at": gezet}
    artikel = "2026-09-01T10:00:00+00:00"
    assert winkelproducten([rij("delisted", "2026-10-01T10:00:00+00:00")], artikel) == []
    assert winkelproducten([rij("delisted", "2026-05-01T10:00:00+00:00")], artikel) == ["1"]
    assert winkelproducten([rij("active", "2026-10-01T10:00:00+00:00")], artikel) == ["1"]


def test_rem_bij_een_halve_winkel_kwijt():
    assert not te_veel_tegelijk(14, 272)
    assert te_veel_tegelijk(600, 3800)
