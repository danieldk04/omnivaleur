from backend.content.pipeline import _inkorten


def test_lange_omschrijving_past_en_breekt_op_een_woord():
    uit = _inkorten("woord " * 40, 160)
    assert len(uit) <= 160 and uit.endswith("woord")


def test_korte_tekst_blijft_gelijk():
    assert _inkorten("Kort en goed.", 70) == "Kort en goed."
