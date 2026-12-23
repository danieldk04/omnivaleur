"""Waar komt een nieuwe klant vandaan (Daniel, 22-12-2026).

Bij het eerste bezoek aan een openbare pagina bewaart de server in een eigen cookie
(`ov_bron`, 90 dagen) waar iemand vandaan kwam: utm-velden, de verwijzende site en de
eerste pagina. Bij het aanmelden gaat dat mee in de gebruikersgegevens. Geen derde
partij, geen volgen over sites heen, en alleen bewaard als iemand zich aanmeldt.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from urllib.parse import quote, unquote, urlparse

COOKIE = "ov_bron"
MAX_AGE = 90 * 86400
NIET_METEN = ("/api", "/app", "/beheer", "/t/", "/assets", "/health", "/login", "/reset-password")
EIGEN = ("omnivaleur.com", "omnivaleur.nl", "localhost", "127.0.0.1")

_SOCIAL = {"instagram": "Instagram", "tiktok": "TikTok", "youtube": "YouTube", "youtu.be": "YouTube",
           "facebook": "Facebook", "fb": "Facebook", "reddit": "Reddit", "pinterest": "Pinterest",
           "threads": "Threads", "bluesky": "Bluesky", "bsky": "Bluesky", "linkedin": "LinkedIn",
           "indiehackers": "Indie Hackers", "t.co": "X / Twitter", "twitter": "X / Twitter",
           "x.com": "X / Twitter", "trustpilot": "Trustpilot"}
_AI = ("chatgpt", "openai", "perplexity", "gemini.google", "claude.ai", "copilot.microsoft")


def uit_bezoek(pad: str, query: dict, referrer: str | None) -> dict:
    """De herkomst van één eerste bezoek, ingekort zodat de cookie klein blijft."""
    host = (urlparse(referrer or "").hostname or "").lower().removeprefix("www.")
    if any(host == e or host.endswith("." + e) for e in EIGEN):
        host = ""
    uit = {"pad": pad[:80], "op": datetime.now(timezone.utc).date().isoformat()}
    for kort, veld in (("source", "utm_source"), ("medium", "utm_medium"), ("campaign", "utm_campaign")):
        if query.get(veld):
            uit[kort] = str(query[veld])[:40]
    if host:
        uit["ref"] = host[:60]
    return uit


def naar_cookie(herkomst: dict) -> str:
    return quote(json.dumps(herkomst, separators=(",", ":")))


def uit_cookie(waarde: str | None) -> dict | None:
    """De cookie komt van de bezoeker: alleen bekende velden, kort, alleen tekst."""
    if not waarde or len(waarde) > 1500:
        return None
    try:
        d = json.loads(unquote(waarde))
    except ValueError:
        return None
    if not isinstance(d, dict):
        return None
    schoon = {k: str(d[k])[:80] for k in ("source", "medium", "campaign", "ref", "pad", "op") if d.get(k)}
    return schoon or None


def kanaal_van(herkomst: dict | None) -> str | None:
    """Leesbare kanaalnaam, 'Direct' als er niets te zien was, None als niet gemeten."""
    if not herkomst:
        return None
    source = (herkomst.get("source") or "").lower()
    medium = (herkomst.get("medium") or "").lower()
    ref = (herkomst.get("ref") or "").lower()
    pad = herkomst.get("pad") or ""
    if "mail" in medium or "mail" in source or pad == "/mp" or pad.startswith("/jouw/"):
        return "Koude mail"
    for tekst in (source, ref):
        if not tekst:
            continue
        if any(a in tekst for a in _AI):
            return "AI-assistent"
        for sleutel, naam in _SOCIAL.items():
            if tekst == sleutel or tekst.startswith(sleutel + ".") or ("." + sleutel + ".") in ("." + tekst + "."):
                return naam
        if "google." in tekst or tekst == "google":
            return "Google (advertentie)" if medium in ("cpc", "ppc", "paid") else "Google (zoeken)"
        if any(z in tekst for z in ("bing", "duckduckgo", "ecosia", "yahoo")):
            return "Andere zoekmachine"
    if source:
        return f"Link: {source}"
    if ref:
        return f"Website: {ref}"
    return "Direct"


async def middleware(request, call_next):
    """Zet de cookie bij het eerste bezoek aan een openbare HTML-pagina."""
    response = await call_next(request)
    try:
        pad = request.url.path
        if (request.method == "GET" and response.status_code == 200
                and COOKIE not in request.cookies
                and not pad.startswith(NIET_METEN)
                and "text/html" in response.headers.get("content-type", "")):
            h = uit_bezoek(pad, dict(request.query_params), request.headers.get("referer"))
            response.set_cookie(COOKIE, naar_cookie(h), max_age=MAX_AGE, httponly=True,
                                samesite="lax", secure=request.url.hostname not in ("localhost", "127.0.0.1"))
    except Exception:  # noqa: BLE001 - meten mag nooit een pagina breken
        pass
    return response
