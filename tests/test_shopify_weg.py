from backend.services.shopify_weg import niet_meer_te_koop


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
