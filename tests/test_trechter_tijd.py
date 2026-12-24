"""De trechter door de tijd op /beheer: iedereen evenveel tijd, en geen conclusie uit toeval."""
import json
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path

from backend.services import trechter_tijd as tt

DAG = 86400


def ts(d: str) -> float:
    return datetime.fromisoformat(d).replace(tzinfo=timezone.utc).timestamp()


def bronnen(**x):
    return {"gebruikers": [], "artikelen7": Counter(), "extensie": set(), "eerste": {}, "klant_van_user": {},
            "bezoek": None, "nu": ts("2026-12-20"), **x}


def mens(i, dag):
    return {"id": i, "aangemeld": ts(dag)}


def test_alleen_wie_genoeg_tijd_had_telt_mee():
    b = bronnen(gebruikers=[mens("oud", "2026-11-01"), mens("traag", "2026-11-01"), mens("vers", "2026-12-18"), mens("half", "2026-12-01")],
                artikelen7=Counter({"oud": 30, "vers": 50}), extensie={"oud", "half"},
                eerste={"k1": ts("2026-11-08"), "k2": ts("2026-12-15")}, klant_van_user={"oud": "k1", "traag": "k2"})
    s = tt.stappen(b["gebruikers"], b)
    assert s["extensie"] == [2, 3] and s["artikelen"] == [1, 3] and s["groot"] == [1, 3]   # "vers" is er pas 2 dagen
    assert s["betaalt"] == [1, 2]   # "traag" betaalde pas na 44 dagen, anders winnen oude maanden vanzelf


def test_niet_gemeten_is_onbekend():
    b = bronnen(gebruikers=[mens("a", "2026-07-02")], extensie=None, eerste=None)
    s = tt.stappen(b["gebruikers"], b)
    assert s["extensie"] is None and s["betaalt"] is None
    # van voor de meting van de extensie: niemand om over te oordelen, geen nul procent
    assert tt.stappen(b["gebruikers"], {**b, "extensie": set()})["extensie"] == [0, 0]


def test_maanden_tellen_op_en_bezoek_telt_alleen_gemeten_dagen():
    b = bronnen(gebruikers=[mens("a", "2026-10-31"), mens("b", "2026-11-01"), mens("c", "2026-11-20"), mens("d", "2026-12-19")],
                bezoek={ts("2026-11-15"): 40, ts("2026-12-19"): 10})
    m = tt.per_maand(b)
    assert [x["maand"] for x in m] == ["2026-10", "2026-11", "2026-12"] and [x["aanmeldingen"] for x in m] == [1, 2, 1]
    assert m[0]["bezoek"] is None and m[0]["aanmelding"] is None
    assert m[1]["aanmelding"] == [1, 40]   # "b" meldde zich aan voor we bezoek maten
    assert [x["lopend"] for x in m] == [False, False, True]


def test_lek_is_de_grootste_val_en_nooit_uit_een_handvol():
    s = {"extensie": [11, 20], "artikelen": [9, 20], "groot": [4, 20], "betaalt": [0, 5]}
    assert tt.lek(s) == "extensie"      # 45 procentpunt; betaalt heeft te weinig mensen
    assert tt.lek({**s, "extensie": None}) == "artikelen"
    assert tt.lek({k: [0, 3] for k in s}) is None


def test_oordeel_houdt_toeval_en_verschil_uit_elkaar():
    assert round(tt.toeval([1, 10], [9, 10]), 4) == 0.0011      # bekende uitkomst van Fishers toets
    assert tt.oordeel([4, 20], [16, 20]) == "beter" and tt.oordeel([16, 20], [4, 20]) == "slechter"
    assert tt.oordeel([10, 20], [12, 20]) == "geen duidelijk verschil"
    assert tt.oordeel([1, 9], [9, 9]) == "te weinig data" and tt.oordeel(None, [9, 9]) == "geen cijfers van ervoor"
    assert tt.oordeel([1, 20], [20, 20], vroeg=True) == "te vroeg"


def test_wijziging_vergelijkt_vier_weken_en_slaat_de_dag_zelf_over():
    voor = [mens(f"v{i}", "2026-10-20") for i in range(12)] + [mens("te_oud", "2026-10-01")]
    na = [mens(f"n{i}", "2026-11-05") for i in range(12)] + [mens("dag", "2026-11-01")]
    b = bronnen(gebruikers=voor + na, extensie={f"n{i}" for i in range(12)} | {"dag"})
    lijst = [{"datum": "2026-11-01", "titel": "A", "trechter": "extensie"}, {"datum": "2026-11-10", "titel": "B", "trechter": "extensie"},
             {"datum": "2026-11-02", "titel": "klein"}, {"datum": "2026-12-29", "titel": "gepland", "trechter": "extensie"}]
    w = tt.wijzigingen(b, lijst)
    assert [x["titel"] for x in w] == ["A", "B"] and w[0]["ook"] == [2] and w[1]["ook"] == [1]
    assert w[0]["voor"] == [0, 12] and w[0]["na"] == [12, 12] and w[0]["status"] == "beter"


def test_stappen_in_experimenten_bestaan():
    lijst = json.loads((Path(tt.__file__).parent.parent / "content" / "experimenten.json").read_text(encoding="utf-8"))
    assert {e["trechter"] for e in lijst if "trechter" in e} <= {"aanmelding", *tt.RIJP}
    assert all(date.fromisoformat(e["datum"]) for e in lijst)
