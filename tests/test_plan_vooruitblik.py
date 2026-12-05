"""De persoonlijke regel 'wat verandert er per 1 januari voor jou' (dashboard, Account).

Rekent alleen uit; niemand wisselt vanzelf van plan. Grenzen als in mail B:
Pro tot 250, Plus tot 1.500, daarboven Ultra.
"""
from backend.services.plannen import passend_plan, vooruitblik


def test_pro_tot_250_verandert_niets():
    assert vooruitblik("pro", 180)["soort"] == "zelfde"
    assert vooruitblik("pro", 250)["soort"] == "zelfde"
    assert vooruitblik("pro", 250)["prijs"] == "19.99"


def test_pro_boven_250_krijgt_plus():
    v = vooruitblik("pro", 600)
    assert (v["soort"], v["volgend"], v["prijs"]) == ("hoger", "plus", "29.99")


def test_boven_1500_is_groot_en_persoonlijk():
    assert vooruitblik("pro", 3200)["soort"] == "groot"


def test_pro_met_hooguit_20_mag_naar_light():
    v = vooruitblik("pro", 12)
    assert (v["soort"], v["volgend"]) == ("light", "light")


def test_light_en_ultra_blijven():
    assert vooruitblik("light", 15)["soort"] == "zelfde"
    assert vooruitblik("ultra", 5000)["soort"] == "zelfde"
    assert vooruitblik(None, 100)["volgend"] == "pro"


def test_plus_blijft_plus_en_zakt_niet():
    assert vooruitblik("plus", 400)["soort"] == "zelfde"
    assert passend_plan(1501) == "ultra"
