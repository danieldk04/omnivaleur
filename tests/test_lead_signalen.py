"""Wachtrij met gesprekken uit Google Alerts: juiste actie per plek, niets dubbel, niets kwijt."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("ls", Path(__file__).resolve().parent.parent / "scripts" / "lead_signalen.py")
ls = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ls)


def t(url, titel="Tool for vinted and ebay?", tag="forum"):
    return {"url": url, "titel": titel, "tekst": "", "datum": "2026-12-22", "feedtag": tag}


def test_actie_per_plek():
    assert ls.plek("https://www.indiehackers.com/post/abc")[0] == "reageren"
    assert ls.plek("https://www.facebook.com/groups/1/posts/2")[0] == "reageren"
    for dicht in ("https://www.reddit.com/r/x/comments/1/a", "https://news.ycombinator.com/item?id=1",
                  "https://x.com/a/status/1", "https://www.facebook.com/pagina/posts/1", "https://gathering.tweakers.net/1",
                  "https://nietindiehackers.com/post/1", "https://netflix.com/a"):
        assert ls.plek(dicht)[0] == "leren", dicht


def test_niets_dubbel_en_draad_herkend():
    w = {"serper": "", "items": {}}
    a = "https://www.reddit.com/r/reselling/comments/1yq/titel_een/"
    b = "https://www.reddit.com/r/reselling/comments/1yq/andere_titel/?tl=nl"
    assert len(ls.verwerk(w, [t(a), t(b)], "2026-12-22")) == 1
    assert ls.verwerk(w, [t(a)], "2026-12-23") == []
    assert len(ls.verwerk(w, [t("https://news.ycombinator.com/item?id=1"), t("https://news.ycombinator.com/item?id=2")], "x")) == 2


def test_amerikaanse_tool_nooit_benaderen():
    w = {"serper": "", "items": {}}
    i, = ls.verwerk(w, [t("https://www.indiehackers.com/post/x", "Selleraider review", "info")], "2026-12-22")
    assert w["items"][i]["actie"] == "leren"


def test_eigen_kanalen_zijn_geen_vermelding():
    w = {"serper": "", "items": {}}
    assert ls.verwerk(w, [t("https://www.youtube.com/watch?v=1", "Omnivaleur", "merk")], "x") == []
    i, = ls.verwerk(w, [t("https://blog.example/omnivaleur", "Omnivaleur", "merk")], "x")
    assert w["items"][i]["soort"] == "merk"
