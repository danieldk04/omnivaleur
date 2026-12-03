from backend.content.concurrent_feiten import feitenblok, vind_concurrent, FEITEN
from backend.content.keyword_planner import _concurrent_in
import json, pathlib


def test_fluf_wordt_herkend_en_geeft_blok():
    blok = feitenblok("Omnivaleur vs FLUF Connect omnivaleur-vs-fluf-connect")
    assert "VERIFIED FACTS ABOUT FLUF CONNECT" in blok
    assert "NOT established" in blok and "2dehands" in blok  # 2dehands staat ook bij FLUF (kanalenpagina 03-12)


def test_andere_concurrent_geeft_geen_blok():
    assert feitenblok("Omnivaleur vs Vendoo") == ""
    assert vind_concurrent("zonder naam") is None


def test_geen_onbewezen_claims_als_feit():
    zeker = " ".join(FEITEN["fluf"]["zeker"]).lower()
    assert "2dehands" in zeker  # bevestigd op fluf.io/channels
    assert "40%" not in zeker and "21%" not in zeker


def test_fluf_staat_bovenaan_de_wachtrij():
    q = json.loads((pathlib.Path(__file__).parent.parent / "scripts/content_keywords.json").read_text())["queue"]
    pend = sorted((i for i in q if i["status"] == "pending"), key=lambda i: i["priority"])
    assert pend[0]["slug"] == "omnivaleur-vs-fluf-connect"
    assert _concurrent_in(pend[0]["slug"]) == "Fluf"
