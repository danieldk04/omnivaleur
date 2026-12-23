"""Functiepagina's, kanaalpagina's, het marktplaatsoverzicht en de stemming op het volgende kanaal.

Inhoud: backend/functies_data.py en backend/kanalen_data.py. Sjabloon: frontend/templates/functies/.

De stemming (Daniel, 23-12-2026): iedereen mag stemmen, één stem per marktplaats per bezoeker, e-mail is
vrijwillig. Elke stem is een eigen rij in leadgen_opslag: `stem:<kanaal>:b-<willekeurig nummer>` voor een
bezoeker en `stem:<kanaal>:k-<account>` voor een ingelogde klant. Een eigen rij per stem betekent dat twee
stemmen tegelijk elkaar niet overschrijven en dat dubbel stemmen vanzelf op dezelfde rij uitkomt.
Het e-mailadres staat los van de stem (`stemmail:...`) en komt er pas in na de bevestigingslink.
"""
from __future__ import annotations

import hashlib
import hmac
import html
import json
import logging
import re
import threading
import time
from collections import defaultdict
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlencode

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import BaseModel

from backend.api.content import MERK_LINKS, templates
from backend.api.deps import get_current_user_full
from backend.api.tools import EMAIL_RE, _te_vaak_lijst, _token
from backend.database import execute_with_retry, get_admin_db
from backend.functies_data import (BEELD_ALT, FUNCTIE_MATRIX, FUNCTIES, GEWIJZIGD, GROEPEN, KANAAL_LOGO, KANAAL_NAAM,
                                   KANALEN, SITE, functie_pad, vind_functie)
from backend.kanalen_data import (KANAAL_KORT, KANAAL_SLUG, KANAALPAGINAS, LANDEN, SOORTEN, STEM_NAAM, STEMLIJST,
                                  kanaal_pad)
from backend.services.email import send_email
from backend.site_chrome import met_site_chrome

logger = logging.getLogger(__name__)
router = APIRouter()
FRONTEND = Path(__file__).resolve().parent.parent.parent / "frontend"
HUB = {
    "en": {"pad": "/features", "titel": "Cross-Listing Software Features | Omnivaleur", "h1": "Everything Omnivaleur does for people who sell second-hand",
           "meta": "All Omnivaleur features on one page: cross-listing, importing, auto-delist, relisting, stock sync and profit, with a table of what works per marketplace."},
    "nl": {"pad": "/nl/functies", "titel": "Functies van onze crosslisting-software | Omnivaleur", "h1": "Alles wat Omnivaleur doet voor wie tweedehands verkoopt",
           "meta": "Alle functies van Omnivaleur op een rij: crosslisten, importeren, weghalen na verkoop, herplaatsen, voorraad en winst. Met een tabel per marktplaats."},
}
ALTIJD_LINK = re.compile(r"<details><summary>(.*?)</summary>\s*<(?:div|p)>(.*?)</(?:div|p)></details>", re.S)


def _faq(vragen) -> dict:
    plat = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s)).strip()  # noqa: E731
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": plat(q), "acceptedAnswer": {"@type": "Answer", "text": plat(a)}} for q, a in vragen]}


def _kruimels(*stappen) -> dict:
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + p} for i, (n, p) in enumerate(stappen)]}


def _ld(grafiek: list[dict]) -> str:
    # "<" ontsnappen: anders zou een "</script>" in een tekst het blok afsluiten.
    return json.dumps({"@context": "https://schema.org", "@graph": grafiek}, ensure_ascii=False).replace("<", "\\u003c")


def _cel(waarde, i: int, nl: bool) -> dict:
    if waarde is True:
        return {"soort": "ja", "tekst": "Ja" if nl else "Yes"}
    if waarde is False:
        return {"soort": "nee", "tekst": "Nee" if nl else "No"}
    return {"soort": "tekst", "tekst": waarde[i]}


def _matrix(taal: str) -> dict:
    nl = taal == "nl"
    i = 1 if nl else 0
    return {"kanalen": [{"naam": KANAAL_NAAM[k], "pad": kanaal_pad(k, taal)} for k in KANALEN],
            "rijen": [{"naam": naam[i], "cellen": [_cel(w[k], i, nl) for k in KANALEN]} for naam, w in FUNCTIE_MATRIX.values()]}


def _functiekaart(f: dict, taal: str) -> dict:
    return {"naam": f[taal]["naam"], "kort": f[taal]["kort"], "pad": functie_pad(f, taal)}


@lru_cache(maxsize=80)
def _pagina(soort: str, taal: str, sleutel: str) -> str:
    """De tekst verandert alleen met een deploy, dus één keer opbouwen is genoeg."""
    nl, i = taal == "nl", 1 if taal == "nl" else 0
    hub, thuis = HUB[taal], ("Omnivaleur", "/nl" if nl else "/")
    ctx: dict = {"taal": taal, "nl": nl, "merk_links": MERK_LINKS, "soort": soort, "hub_pad": hub["pad"],
                 "mp_pad": "/nl/marketplaces" if nl else "/marketplaces"}
    if soort == "hub":
        pad, wissel, t = hub["pad"], HUB["en" if nl else "nl"]["pad"], hub
        ctx["groepen"] = [{"naam": g[i + 1], "functies": [_functiekaart(f, taal) for f in FUNCTIES if f["groep"] == g[0]]} for g in GROEPEN]
        ctx["matrix"] = _matrix(taal)
        grafiek = [
            {"@type": "CollectionPage", "name": t["h1"], "url": SITE + pad, "inLanguage": taal, "dateModified": GEWIJZIGD, "description": t["meta"],
             "mainEntity": {"@type": "ItemList", "itemListElement": [
                 {"@type": "ListItem", "position": n + 1, "name": f[taal]["naam"], "url": SITE + functie_pad(f, taal)} for n, f in enumerate(FUNCTIES)]}},
            _kruimels(thuis, ("Functies" if nl else "Features", pad))]
    elif soort == "functie":
        f = next(x for x in FUNCTIES if x["key"] == sleutel)
        pad, wissel, t = functie_pad(f, taal), functie_pad(f, "en" if nl else "nl"), f[taal]
        zelfde = [x for x in FUNCTIES if x is not f and x["groep"] == f["groep"]]
        rest = [x for x in FUNCTIES if x is not f and x["groep"] != f["groep"]]
        ctx["verwant"] = [_functiekaart(x, taal) for x in (zelfde + rest)[:4]]
        ctx["lees"] = f["lees_nl"] if nl else f["lees"]
        ctx["beeld"] = f["beeld"] and {"naam": f["beeld"], "alt": BEELD_ALT[f["beeld"]][i], "h": 1356 if f["beeld"] == "hero" else 1050, "w": 2460 if f["beeld"] == "hero" else 1680}
        if f["rij"]:
            w = FUNCTIE_MATRIX[f["rij"]][1]
            ctx["per_kanaal"] = [{"naam": KANAAL_NAAM[k], "pad": kanaal_pad(k, taal), "logo": KANAAL_LOGO[k], **_cel(w[k], i, nl)} for k in KANALEN]
        grafiek = [_webpagina(t, pad, taal), _kruimels(thuis, ("Functies" if nl else "Features", hub["pad"]), (t["naam"], pad)), _faq(t["faq"])]
    else:
        k = KANAALPAGINAS[sleutel]
        t = k[taal]
        pad, wissel = kanaal_pad(sleutel, taal), kanaal_pad(sleutel, "en" if nl else "nl")
        per_key = {f["key"]: f for f in FUNCTIES}
        ctx["verwant"] = [_functiekaart(per_key[x], taal) for x in k["functies"]]
        ctx["lees"] = k["lees_nl"] if nl else k["lees"]
        ctx["kanaal"] = {"naam": KANAAL_NAAM[sleutel], "logo": KANAAL_LOGO[sleutel], "waar": KANAAL_KORT[sleutel][1][i]}
        ctx["wat_werkt"] = [{"naam": naam[i], **_cel(w[sleutel], i, nl)} for naam, w in FUNCTIE_MATRIX.values()]
        ctx["andere"] = [{"naam": KANAAL_NAAM[x], "pad": kanaal_pad(x, taal)} for x in KANALEN if x != sleutel]
        grafiek = [_webpagina(t, pad, taal), _kruimels(thuis, ("Marktplaatsen" if nl else "Marketplaces", ctx["mp_pad"]), (KANAAL_NAAM[sleutel], pad)), _faq(t["faq"])]
    en_pad, nl_pad = (wissel, pad) if nl else (pad, wissel)
    return templates.env.get_template("functies/_pagina.html").render({
        **ctx, "t": t, "pad": pad, "wissel": wissel, "canonical": SITE + pad, "en_url": SITE + en_pad, "nl_url": SITE + nl_pad,
        "json_ld": _ld(grafiek)})


def _webpagina(t: dict, pad: str, taal: str) -> dict:
    return {"@type": "WebPage", "name": t["titel"], "url": SITE + pad, "inLanguage": taal, "dateModified": GEWIJZIGD, "description": t["meta"],
            "about": {"@type": "SoftwareApplication", "name": "Omnivaleur", "applicationCategory": "BusinessApplication", "operatingSystem": "Web, Chrome", "url": SITE + "/"},
            "publisher": {"@type": "Organization", "name": "Omnivaleur", "url": SITE + "/", "logo": SITE + "/logo.png"}}


def _niet_gevonden():
    raise HTTPException(status_code=404, detail="Page not found")


@router.get("/features", include_in_schema=False)
def hub_en():
    return HTMLResponse(_pagina("hub", "en", ""))


@router.get("/nl/functies", include_in_schema=False)
def hub_nl():
    return HTMLResponse(_pagina("hub", "nl", ""))


@router.get("/features/{slug}", include_in_schema=False)
def functie_en(slug: str):
    f = vind_functie("en", slug) or _niet_gevonden()
    return HTMLResponse(_pagina("functie", "en", f["key"]))


@router.get("/nl/functies/{slug}", include_in_schema=False)
def functie_nl(slug: str):
    f = vind_functie("nl", slug) or _niet_gevonden()
    return HTMLResponse(_pagina("functie", "nl", f["key"]))


@router.get("/nl/features", include_in_schema=False)
def oud_nl_features():
    return RedirectResponse("/nl/functies", status_code=301)


def _kanaal(slug: str, taal: str) -> HTMLResponse:
    k = next((k for k, s in KANAAL_SLUG.items() if s == slug), None) or _niet_gevonden()
    return HTMLResponse(_pagina("kanaal", taal, k))


@router.get("/marketplaces/{slug}", include_in_schema=False)
def kanaal_en(slug: str):
    return _kanaal(slug, "en")


@router.get("/nl/marketplaces/{slug}", include_in_schema=False)
def kanaal_nl(slug: str):
    return _kanaal(slug, "nl")


# ── Het overzicht met de stemming ─────────────────────────────────────────
def _overzicht(taal: str) -> HTMLResponse:
    nl, i = taal == "nl", 1 if taal == "nl" else 0
    bestand = "marketplaces.nl.html" if nl else "marketplaces.html"
    pad = "/nl/marketplaces" if nl else "/marketplaces"
    basis = met_site_chrome(bestand, taal, pad, wissel="/marketplaces" if nl else "/nl/marketplaces").body.decode("utf-8")
    env = templates.env
    live = [{"key": k, "naam": KANAAL_NAAM[k], "logo": KANAAL_LOGO[k], "pad": kanaal_pad(k, taal), "tekst": KANAAL_KORT[k][0][i],
             "waar": KANAAL_KORT[k][1][i]} for k in KANALEN]
    keuzes = [{"key": k, "naam": n, "landen": landen, "waar": ", ".join(LANDEN[l][i] for l in landen), "soort": s,
               "soortnaam": SOORTEN[s][i], "gepland": st == "gepland"} for k, n, landen, s, st in STEMLIJST]
    gebruikt = sorted({l for k in keuzes for l in k["landen"] if l != "INT"}, key=lambda l: LANDEN[l][i])
    js = FRONTEND / "assets" / "stemmen.js"
    stukken = {"nl": nl, "taal": taal, "live": live, "keuzes": keuzes, "landen": [(l, LANDEN[l][i]) for l in gebruikt] + [("INT", LANDEN["INT"][i])],
               "soorten": [(s, n[i]) for s, n in SOORTEN.items()], "js_v": int(js.stat().st_mtime), "functies_pad": HUB[taal]["pad"]}
    grafiek = [
        {"@type": "CollectionPage", "name": "Tweedehands websites in Europa" if nl else "Second-hand marketplaces in Europe", "url": SITE + pad, "inLanguage": taal, "dateModified": GEWIJZIGD,
         "mainEntity": {"@type": "ItemList", "itemListElement": [
             {"@type": "ListItem", "position": n + 1, "name": l["naam"], "url": SITE + l["pad"]} for n, l in enumerate(live)]}},
        _kruimels(("Omnivaleur", "/nl" if nl else "/"), ("Marktplaatsen" if nl else "Marketplaces", pad)),
        _faq(ALTIJD_LINK.findall(basis))]
    basis = basis.replace("<!--live-kanalen-->", env.get_template("functies/_live.html").render(stukken), 1)
    basis = basis.replace("<!--stemming-->", env.get_template("functies/_stemming.html").render(stukken), 1)
    return HTMLResponse(basis.replace("</head>", f'<script type="application/ld+json">{_ld(grafiek)}</script>\n</head>', 1))


@router.get("/marketplaces", include_in_schema=False)
def overzicht_en():
    return _overzicht("en")


@router.get("/nl/marketplaces", include_in_schema=False)
def overzicht_nl():
    return _overzicht("nl")


# ── Stemmen ───────────────────────────────────────────────────────────────
TOON_VANAF = 3            # onder dit aantal tonen we geen getal: "1 stem" zegt niemand iets
KIEZER_RE = re.compile(r"^[a-z0-9]{16,40}$")
_tel_slot = threading.Lock()
_tel_cache: tuple[float, dict[str, dict[str, int]]] = (0.0, {})
_per_ip: dict[str, list[float]] = defaultdict(list)
_kiezers_per_ip: dict[str, dict[str, float]] = defaultdict(dict)
_mail_ip: dict[str, list[float]] = defaultdict(list)
_mail_adres: dict[str, list[float]] = defaultdict(list)


class Stem(BaseModel):
    kanaal: str
    kiezer: str = ""
    aan: bool = True


class Bericht(BaseModel):
    kanaal: str
    email: str
    taal: str = "en"
    website: str = ""     # lokveld: een mens laat dit leeg


def _ip(request: Request) -> str:
    return (request.headers.get("cf-connecting-ip") or request.headers.get("x-forwarded-for", "").split(",")[0].strip()
            or (request.client.host if request.client else "-"))


async def _klant_id(authorization: str | None = Header(default=None)) -> str:
    """Het account van een ingelogde klant, of leeg. Een verlopen inlog mag stemmen nooit tegenhouden."""
    if not authorization:
        return ""
    try:
        return str((await get_current_user_full(authorization)).id)
    except Exception:  # noqa: BLE001
        return ""


def _namen(voorvoegsel: str) -> list[str]:
    """Alle rijnamen met dit voorvoegsel; Supabase geeft er hoogstens 1000 per keer."""
    uit: list[str] = []
    while True:
        deel = execute_with_retry(get_admin_db().table("leadgen_opslag").select("naam").like("naam", voorvoegsel + "%")
                                  .order("naam").range(len(uit), len(uit) + 999)).data or []
        uit += [r["naam"] for r in deel]
        if len(deel) < 1000:
            return uit


def tel_stemmen(vers: bool = False) -> dict[str, dict[str, int]]:
    """{kanaal: {"totaal": n, "klanten": n}}, vijf minuten onthouden."""
    global _tel_cache
    with _tel_slot:
        if not vers and time.time() - _tel_cache[0] < 300:
            return _tel_cache[1]
        uit: dict[str, dict[str, int]] = {}
        for naam in _namen("stem:"):
            delen = naam.split(":")
            if len(delen) == 3 and delen[1] in STEM_NAAM:
                r = uit.setdefault(delen[1], {"totaal": 0, "klanten": 0})
                r["totaal"] += 1
                r["klanten"] += delen[2].startswith("k-")
        _tel_cache = (time.time(), uit)
        return uit


def _openbaar(tel: dict) -> dict[str, int]:
    return {k: v["totaal"] for k, v in tel.items() if v["totaal"] >= TOON_VANAF}


@router.get("/api/stem")
def stemmen_lezen():
    try:
        return {"stemmen": _openbaar(tel_stemmen())}
    except Exception as e:  # noqa: BLE001, zonder getallen werkt de pagina ook
        logger.warning("stemmen: tellen mislukt (%s)", e)
        return {"stemmen": {}}


@router.post("/api/stem")
def stemmen(body: Stem, request: Request, klant: str = Depends(_klant_id)):
    if body.kanaal not in STEM_NAAM:
        raise HTTPException(status_code=422, detail="kanaal")
    if not klant and not KIEZER_RE.match(body.kiezer):
        raise HTTPException(status_code=422, detail="kiezer")
    ip, nu = _ip(request), time.time()
    if _te_vaak_lijst(ip, _per_ip, 3600, 80):
        raise HTTPException(status_code=429, detail="te vaak")
    if not klant:
        # Een huishouden of kantoor deelt een adres; meer dan vijf verschillende "bezoekers" per dag is opvullen.
        bekend = _kiezers_per_ip[ip] = {k: t for k, t in _kiezers_per_ip[ip].items() if nu - t < 86400}
        if body.kiezer not in bekend and len(bekend) >= 5:
            raise HTTPException(status_code=429, detail="te vaak")
        bekend[body.kiezer] = nu
    naam = f"stem:{body.kanaal}:" + (f"k-{klant}" if klant else f"b-{body.kiezer}")
    tabel = get_admin_db().table("leadgen_opslag")
    try:
        if body.aan:
            execute_with_retry(tabel.upsert({"naam": naam, "inhoud": {"op": datetime.now(timezone.utc).isoformat()}}, on_conflict="naam"))
        else:
            execute_with_retry(tabel.delete().eq("naam", naam))
    except Exception as e:  # noqa: BLE001
        logger.error("stemmen: opslaan mislukt (%s)", e)
        raise HTTPException(status_code=503, detail="opslaan")
    return {"ok": True, "aan": body.aan}


def _stemmail(taal: str, naam: str, url: str) -> tuple[str, str]:
    if taal == "nl":
        return (f"Bevestig: bericht als {naam} op Omnivaleur komt",
                f"Je stemde op {naam} en vroeg om een bericht als we die marktplaats toevoegen.\n\n"
                f"Klik hier om je e-mailadres te bevestigen:\n{url}\n\n"
                f"We gebruiken je adres alleen voor dit ene bericht. Er is nog geen datum. Afmelden kan altijd via info@omnivaleur.com.\n\n"
                "Was jij dit niet? Dan kun je deze mail negeren en bewaren we niets.")
    return (f"Confirm: a message when {naam} comes to Omnivaleur",
            f"You voted for {naam} and asked for a message when we add that marketplace.\n\n"
            f"Click here to confirm your email address:\n{url}\n\n"
            "We only use your address for this one message. There is no date yet. You can opt out any time at info@omnivaleur.com.\n\n"
            "Was this not you? Then you can ignore this email and we store nothing.")


@router.post("/api/stem/bericht")
def bericht_aanvragen(body: Bericht, request: Request):
    if body.website:
        return {"ok": True}
    email, taal = body.email.strip().lower(), "nl" if body.taal == "nl" else "en"
    if body.kanaal not in STEM_NAAM or not EMAIL_RE.match(email):
        raise HTTPException(status_code=422, detail="email")
    if _te_vaak_lijst(_ip(request), _mail_ip, 3600, 6) or _te_vaak_lijst(email, _mail_adres, 86400, 3):
        raise HTTPException(status_code=429, detail="te vaak")
    url = f"{SITE}/api/stem/bevestig?" + urlencode({"k": body.kanaal, "e": email, "l": taal, "t": _token(email, "stem-" + body.kanaal)})
    onderwerp, tekst = _stemmail(taal, STEM_NAAM[body.kanaal], url)
    if not send_email(onderwerp, tekst, to=email):
        raise HTTPException(status_code=503, detail="mail")
    return {"ok": True}


@router.get("/api/stem/bevestig", include_in_schema=False)
def bericht_bevestigen(k: str = "", e: str = "", l: str = "en", t: str = ""):
    email, taal = e.strip().lower(), "nl" if l == "nl" else "en"
    if k not in STEM_NAAM or not hmac.compare_digest(t.encode(), _token(email, "stem-" + k).encode()):
        _niet_gevonden()
    naam = f"stemmail:{k}:{hashlib.sha256(email.encode()).hexdigest()[:24]}"
    execute_with_retry(get_admin_db().table("leadgen_opslag").upsert(
        {"naam": naam, "inhoud": {"email": email, "taal": taal, "op": datetime.now(timezone.utc).isoformat()}}, on_conflict="naam"))
    return RedirectResponse(("/nl" if taal == "nl" else "") + "/marketplaces?bevestigd=1#vote", status_code=303)

