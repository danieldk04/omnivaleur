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


def test_crosslee_staat_bovenaan_de_wachtrij_en_wordt_herkend():
    q = json.loads((pathlib.Path(__file__).parent.parent / "scripts/content_keywords.json").read_text())["queue"]
    pend = sorted((i for i in q if i["status"] == "pending"), key=lambda i: i["priority"])
    assert pend[0]["slug"] == "omnivaleur-vs-crosslee"
    assert _concurrent_in(pend[0]["slug"]) == "Crosslee"
    assert _concurrent_in("omnivaleur-vs-fluf-connect") == "Fluf"


def test_crosslee_blok_en_onbekend_lijst():
    blok = feitenblok("Omnivaleur vs Crosslee omnivaleur-vs-crosslee")
    assert "VERIFIED FACTS ABOUT CROSSLEE" in blok and "Prices are in euros" in blok
    assert "Nee" in blok  # Crosslee plaatst niet automatisch (letterlijk citaat)
    assert "Vinted is alleen bron" in blok


def test_crosslist_is_niet_crosslee():
    assert vind_concurrent("omnivaleur-vs-crosslist") is None
    assert vind_concurrent("omnivaleur-vs-crosslee") == "crosslee"
