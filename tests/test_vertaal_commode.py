"""'Commode' is al Nederlands en mag niet langs het model (ecbceba1: werd 'Comfortabel')."""
from backend.services import crosslist


def test_commode_blijft_commode(monkeypatch):
    monkeypatch.setattr(crosslist, "_vertaal_model", lambda *a, **k: "Comfortabel")
    assert crosslist._vertaal("Commode", "nl") == "Commode"
    assert crosslist._vertaal(" commode ", "nl") == " commode "


def test_andere_teksten_gaan_gewoon_naar_het_model(monkeypatch):
    monkeypatch.setattr(crosslist, "_vertaal_model", lambda *a, **k: "Ladekast")
    assert crosslist._vertaal("Dresser", "nl") == "Ladekast"
    assert crosslist._vertaal("Commode", "en") == "Ladekast"
