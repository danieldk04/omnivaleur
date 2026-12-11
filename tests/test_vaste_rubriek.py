"""Deco & Stones plaatst mineralen in haar eigen rubriek (11-12-2026)."""
from backend.api.jobs import _MINERALEN, _zet_vaste_rubriek

ZIJ = "a88de325-7aa6-4a84-89cb-df7f4405f695"


def _job(categorie, **extra):
    return {"action": "create", "platform": "marktplaats", "payload": {"category": categorie, **extra}}


def test_mineralen_voor_haar_webshopartikelen():
    for categorie in ("antiek woonaccessoires", "kunst beelden en houtsnijwerken",
                      "sieraden kettinghangers", "wonen overige huis en inrichting"):
        job = _job(categorie)
        assert _zet_vaste_rubriek(ZIJ, [job]) == 1
        assert job["payload"]["mp_category"] == _MINERALEN


def test_armbanden_lampen_en_bestaande_rubriek_blijven():
    jobs = [_job("sieraden armbanden"), _job("wonen tafellampen"),
            _job("antiek woonaccessoires", mp_category={"l1": 1, "l2": 2}),
            _job("wonen vazen", _uitgeweken_van="mp:895/1387")]
    assert _zet_vaste_rubriek(ZIJ, jobs) == 0


def test_andere_verkopers_en_andere_acties_niet():
    assert _zet_vaste_rubriek("iemand-anders", [_job("antiek woonaccessoires")]) == 0
    verwijderen = {**_job("antiek woonaccessoires"), "action": "delete"}
    assert _zet_vaste_rubriek(ZIJ, [verwijderen]) == 0
