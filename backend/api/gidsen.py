"""De vaste gidsen (/guides, /nl/gidsen) en de pagina Over ons. Inhoud: backend/gidsen_data.py."""
from __future__ import annotations

import re
from functools import lru_cache

from fastapi import APIRouter
from fastapi.responses import HTMLResponse, RedirectResponse

from backend.api.content import MERK_LINKS, merk_json_ld, templates
from backend.api.functies import _faq, _kruimels, _ld, _niet_gevonden
from backend.content.branding import AUTEUR_ID, auteur_json_ld
from backend.gidsen_data import GELEZEN, GIDSEN, OVER, SITE, gids_pad, vind_gids

router = APIRouter()
ORG = {"@id": f"{SITE}/#organization"}
MAANDEN = {"en": "January February March April May June July August September October November December".split(),
           "nl": "januari februari maart april mei juni juli augustus september oktober november december".split()}


def _datum(iso: str, taal: str) -> str:
    j, m, d = iso.split("-")
    return f"{int(d)} {MAANDEN[taal][int(m) - 1]} {j}"


def _render(ctx: dict, t: dict, taal: str, pad: str, wissel: str, grafiek: list[dict]) -> str:
    en_pad, nl_pad = (wissel, pad) if taal == "nl" else (pad, wissel)
    return templates.env.get_template("functies/_gids.html").render({
        **ctx, "t": t, "taal": taal, "nl": taal == "nl", "pad": pad, "wissel": wissel, "merk_links": MERK_LINKS,
        "canonical": SITE + pad, "en_url": SITE + en_pad, "nl_url": SITE + nl_pad, "json_ld": _ld(grafiek), "over_pad": OVER[taal]["pad"]})


@lru_cache(maxsize=40)
def _gids(taal: str, sleutel: str) -> str:
    g = next(x for x in GIDSEN if x["key"] == sleutel)
    nl, t = taal == "nl", g[taal]
    pad, wissel = gids_pad(g, taal), gids_pad(g, "en" if nl else "nl")
    blog = "/nl/blog" if nl else "/blog"
    woorden = len(re.sub(r"<[^>]+>", " ", t["antwoord"] + " ".join(h for _, _, h in t["delen"])).split())
    grafiek = [
        {"@type": "Article", "headline": t["h1"], "description": t["meta"], "url": SITE + pad, "mainEntityOfPage": SITE + pad, "inLanguage": taal,
         "datePublished": GELEZEN, "dateModified": g.get("gewijzigd", GELEZEN), "author": {"@id": AUTEUR_ID}, "publisher": ORG, "image": SITE + "/logo.png"},
        auteur_json_ld(), {k: v for k, v in merk_json_ld().items() if k != "@context"},
        _kruimels(("Omnivaleur", "/nl" if nl else "/"), ("Blog", blog), (t["naam"], pad)), _faq(t["faq"])]
    ctx = {"soort": "gids", "blog_pad": blog, "datum": _datum(g.get("gewijzigd", GELEZEN), taal), "minuten": max(2, round(woorden / 220)), "bronnen": g["bronnen"]}
    return _render(ctx, t, taal, pad, wissel, grafiek)


@lru_cache(maxsize=2)
def _over(taal: str) -> str:
    nl, t = taal == "nl", OVER[taal]
    grafiek = [{"@type": "AboutPage", "name": t["h1"], "url": SITE + t["pad"], "inLanguage": taal, "description": t["meta"], "about": ORG, "mainEntity": {"@id": AUTEUR_ID}},
               auteur_json_ld(), {k: v for k, v in merk_json_ld().items() if k != "@context"},
               _kruimels(("Omnivaleur", "/nl" if nl else "/"), (t["naam"], t["pad"]))]
    return _render({"soort": "over", "stuk_maat": (900, 900)}, t, taal, t["pad"], OVER["en" if nl else "nl"]["pad"], grafiek)


@router.get("/guides/{slug}", include_in_schema=False)
def gids_en(slug: str):
    return HTMLResponse(_gids("en", (vind_gids("en", slug) or _niet_gevonden())["key"]))


@router.get("/nl/gidsen/{slug}", include_in_schema=False)
def gids_nl(slug: str):
    return HTMLResponse(_gids("nl", (vind_gids("nl", slug) or _niet_gevonden())["key"]))


@router.get("/guides", include_in_schema=False)
def gidsen_en():
    return RedirectResponse("/blog", status_code=301)


@router.get("/nl/gidsen", include_in_schema=False)
def gidsen_nl():
    return RedirectResponse("/nl/blog", status_code=301)


@router.get("/about", include_in_schema=False)
def over_en():
    return HTMLResponse(_over("en"))


@router.get("/nl/over-ons", include_in_schema=False)
def over_nl():
    return HTMLResponse(_over("nl"))


@router.get("/over-ons", include_in_schema=False)
@router.get("/nl/about", include_in_schema=False)
def over_oud():
    return RedirectResponse(OVER["nl"]["pad"], status_code=301)
