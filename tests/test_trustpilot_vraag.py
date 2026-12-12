"""De review-vraag in het dashboard: wegklikken moet bewaard blijven (Daniel, 12-12-2026)."""
from pathlib import Path

from backend.services import instellingen

APP = (Path(__file__).resolve().parents[1] / "frontend" / "app.html").read_text(encoding="utf-8")


def test_stand_wordt_bewaard_en_begrensd():
    stand = instellingen._schoon({"trustpilot_vraag": {"keer": 1, "klaar": False, "tot": "2027-02-10"}})
    assert stand["trustpilot_vraag"] == {"keer": 1, "klaar": False, "tot": "2027-02-10"}
    # Een opslag van iets anders mag het antwoord niet wissen.
    assert instellingen._schoon(stand)["trustpilot_vraag"]["keer"] == 1
    assert instellingen._schoon({})["trustpilot_vraag"] is None
    raar = instellingen._schoon({"trustpilot_vraag": {"keer": "x", "klaar": "ja", "tot": "morgen"}})
    assert raar["trustpilot_vraag"] == {"keer": 0, "klaar": False, "tot": None}


def test_alleen_betalende_klanten_en_zonder_beloning():
    assert "_billingStatus.status !== 'active'" in APP
    assert "trustpilot.com/evaluate/omnivaleur.com" in APP
    assert 'onclick="trustpilotLater()"' in APP
