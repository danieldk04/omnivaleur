from backend.api.gebruik import samenvoegen
from backend.services.live_beeld import functie_gebruik, naam


def test_naam_neemt_domein_bij_algemeen_adres():
    assert naam("info@winkel.nl") == "winkel"
    assert naam("piet@gmail.com") == "piet"


def test_scherm_telt_per_dag_en_ruimt_oud_op():
    uit = samenvoegen({"2026-01-01": {"a": {"n": {"items": 1}}}},
                      [("a", "items", "2026-12-17T10:00:00"), ("a", "import", "2026-12-17T10:05:00"),
                       ("a", "items", "2026-12-17T09:00:00")], "2026-12-17")
    rij = uit["2026-12-17"]["a"]
    assert rij["n"] == {"items": 2, "import": 1}
    assert rij["nu"] == "import"
    assert "2026-01-01" not in uit


def test_functies_splitsen_nieuw_en_vorige_week():
    banen = [{"user_id": "a", "action": "create", "done_at": "2026-12-16"},
             {"user_id": "b", "action": "create", "done_at": "2026-12-16"},
             {"user_id": "b", "action": "create", "done_at": "2026-12-05"}]
    eerste = functie_gebruik(banen, {"a"}, "2026-12-10")[0]
    assert (eerste["klanten"], eerste["nieuw"], eerste["vorige_week"], eerste["klussen"]) == (2, 1, 1, 2)
