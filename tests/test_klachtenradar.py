"""De klachtenradar mag niemand dubbel voorstellen, geen VK/VS-leads maken en geen reclame zonder afzender doorlaten."""
import importlib
from datetime import datetime, timezone

import pytest


@pytest.fixture
def kr(tmp_path, monkeypatch):
    monkeypatch.setenv("KLACHTEN_MAP", str(tmp_path))
    import scripts.klachtenradar as m
    return importlib.reload(m)


def rij(tekst, id="yt:1", datum="2026-12-20", bron="youtube", context=""):
    return {"id": id, "bron": bron, "taal": "nl", "datum": datum, "auteur": "x", "tekst": tekst, "context": context, "url": "u"}


NU = datetime(2026, 12, 22, tzinfo=timezone.utc)
VOEG = ["voeg", "--url", "https://www.youtube.com/watch?v=a&lc=b", "--bron", "youtube", "--land", "NL", "--vraag", "zoekt tool"]


def test_klacht_over_tool_is_kandidaat_en_gewone_reactie_niet(kr):
    uit = kr.beoordeel([rij("Fluf werkt niet meer sinds de update"), rij("Leuke video!", "yt:2")], {}, NU)
    assert [k["id"] for k in uit] == ["yt:1"] and uit[0]["mogelijk_lead"] and uit[0]["tools"] == ["Fluf"]


def test_vk_oud_en_review_zijn_geen_lead(kr):
    uit = kr.beoordeel([rij("Fluf doesn't work for my UK shop"), rij("Fluf werkt niet", "yt:2", "2026-09-01"),
                        dict(rij("Slow", "as:1", bron="appstore"), sterren=1, tool="Fluf")], {}, NU)
    assert len(uit) == 3 and not any(k["mogelijk_lead"] for k in uit)


def test_engels_zonder_teken_van_europa_is_geen_lead_en_reclame_valt_weg(kr):
    uit = kr.beoordeel([rij("Vendoo is too expensive, any tool you recommend?"), rij("Vendoo is expensive here in Ireland, any alternative?", "yt:2"),
                        rij("Fluf vs Relisto? https://voorbeeld.eu", "yt:3"), rij("Fluf werkt niet, probeer Omnivaleur", "yt:4")], {}, NU)
    assert {k["id"]: k["mogelijk_lead"] for k in uit} == {"yt:1": False, "yt:2": True}


def test_al_gezien_komt_niet_terug(kr):
    assert kr.beoordeel([rij("Fluf werkt niet")], {"yt:1": "2026-12-21"}, NU) == []


def test_concept_zonder_afzender_link_of_streepje_wordt_geweigerd(kr):
    for slecht in ("Probeer Omnivaleur, echt goed", "Ik bouw zelf Omnivaleur, zie omnivaleur.com", "Ja — ik bouw zelf Omnivaleur"):
        assert kr.main(VOEG + ["--concept", slecht]) == 1
    assert kr.main(VOEG + ["--concept", "Heb ik ook gehad. Klein stukje eigen belang, ik bouw zelf Omnivaleur haha"]) == 0


def test_zelfde_post_maar_een_keer_en_vk_geweigerd(kr, capsys):
    kr.main(VOEG)
    kr.main([a.replace("&lc=b", "&lc=b&t=3") for a in VOEG])
    assert "staat er al" in capsys.readouterr().out and len(kr._lees("wachtrij.json", [])) == 1
    assert kr.main(["GB" if a == "NL" else a for a in VOEG]) == 1


def test_volgende_nl_eerst_met_plafond_en_log(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("KLACHTEN_MAP", str(tmp_path / "klachten"))
    import scripts.klachtenradar as m
    m = importlib.reload(m)
    for n, land in enumerate(["FR", "BE", "NL", "NL"]):
        groep = 1 if n < 3 else 2
        m.main(["voeg", "--url", f"https://www.facebook.com/groups/{groep}/posts/{n}/", "--bron", "facebook", "--land", land, "--vraag", "v", "--concept", f"tekst{n}"])

    def nu():
        capsys.readouterr()
        m.main(["volgende"])
        return capsys.readouterr().out
    assert "tekst1" in nu()
    m.main(["zet", "2", "geplaatst"])
    m.main(["zet", "2", "geplaatst"])
    assert (tmp_path / "gedaan.jsonl").read_text().count("tekst1") == 1
    assert "tekst2" in nu()
    m.main(["zet", "3", "geplaatst"])
    assert "tekst3" in nu()  # groep 1 zit op 2 per dag, dus eerst groep 2
    m.main(["zet", "4", "geplaatst"])
    assert "niets te plaatsen" in nu()
    monkeypatch.setitem(m.PLAFOND, "facebook", 3)
    monkeypatch.setattr(m, "PER_GROEP", 9)
    assert "niets te plaatsen" in nu()


def test_volgende_verse_post_gaat_voor(kr, capsys):
    kr.main(["voeg", "--url", "https://www.facebook.com/groups/1/posts/1/", "--bron", "facebook", "--land", "NL", "--vraag", "v", "--concept", "oud", "--gepost", "2026-01-01"])
    kr.main(["voeg", "--url", "https://www.facebook.com/groups/1/posts/2/", "--bron", "facebook", "--land", "DE", "--vraag", "v", "--concept", "vers", "--gepost", "2099-01-01"])
    capsys.readouterr()
    kr.main(["volgende"])
    assert '"vers"' in capsys.readouterr().out


def test_twee_reacties_onder_een_facebookpost_en_al_gereageerd(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("KLACHTEN_MAP", str(tmp_path / "klachten"))
    import scripts.klachtenradar as m
    m = importlib.reload(m)
    (tmp_path / "gedaan.jsonl").write_text('{"url": "https://www.facebook.com/groups/1/posts/9/", "tekst": "x"}')
    basis = "https://www.facebook.com/groups/1/posts/2/"
    for url in (basis, basis + "?comment_id=77", "https://www.facebook.com/groups/1/posts/9/"):
        m.main([url if a.startswith("https") else a for a in VOEG])
    assert len(m._lees("wachtrij.json", [])) == 2 and "staat er al" in capsys.readouterr().out
