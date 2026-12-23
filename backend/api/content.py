"""
Server-side rendered programmatic SEO/GEO pages. All content and metadata
must be in the initial HTML — no client-side rendering — so these routes
render Jinja2 templates directly from `content_pages`, no JS involved.

URL scheme is LANGUAGE-based, not region-based: English (the default) has no
prefix (/crosslisten/{slug}), only a genuine translation gets a language
prefix (/nl/crosslisten/{slug}). See backend/content/pipeline.py's
`_url_path()` for the canonical implementation this mirrors.
"""
from pathlib import Path

from fastapi import APIRouter, Header, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from backend.content.artikel_video import artikel_video
from backend.content.landing_routes import landingsblok
from backend.config import settings
from backend.content.branding import (  # noqa: F401  (her-geëxporteerd voor de rest van de codebase)
    KANAAL_LINKS,
    TRUSTPILOT_URL,
    WEBSTORE_URL,
    merk_profielen,
    auteur_json_ld,
)
from backend.content.pipeline import run_pipeline, _software_json_ld
from backend.database import get_db, naast_de_lus
from backend import functies_data, gidsen_data, kanalen_data, tools_data
from backend.menu_data import menu
from backend.tools_data import TOOLS, sitemap_paden, tool_pad

router = APIRouter(tags=["content"])


def _require_admin(x_admin_secret: str | None) -> None:
    """
    These two endpoints publish/modify live site content, so they must not be
    left wide open — anyone who found the URL could otherwise overwrite a
    published page. Uses the existing SECRET_KEY env var as a shared secret,
    passed as the X-Admin-Secret header.
    """
    if not settings.secret_key or settings.secret_key == "change-me" or x_admin_secret != settings.secret_key:
        raise HTTPException(status_code=401, detail="unauthorized")


templates = Jinja2Templates(directory=str(Path(__file__).parent.parent.parent / "frontend" / "templates"))
templates.env.globals["menu"] = menu                     # uitklapmenu's in _nav.html
templates.env.globals["nav_v"] = int((Path(__file__).parent.parent.parent / "frontend" / "assets" / "nav.js").stat().st_mtime)

import re as _re

_HTML_TAG_RE = _re.compile(r"<[^>]+>")
# A bare URL NOT already part of an attribute (href="…") or an anchor's text
# (>…<). Anything preceded by " ' > or = is inside markup already.
_BARE_URL_RE = _re.compile(r'(?<![\"\'>=])(https?://[^\s<>"\']+)')


def _answer_plain(text: str) -> str:
    """Plain-text form of an FAQ answer, for JSON-LD structured data — no tags."""
    return _HTML_TAG_RE.sub("", text or "").strip()


def _answer_html(text: str) -> str:
    """FAQ answers may carry authority-source links from the generator. These
    must render as real anchors, never as escaped raw ``<a href…>`` tags shown
    to the reader. Existing ``<a>`` tags are kept as-is; a bare URL the model
    emitted without an anchor is wrapped so a raw URL is never printed either.

    Rendered with ``| safe`` in the template — the same trust level as
    ``body_html`` (both come from our own admin-gated generator, not visitors)."""
    return _BARE_URL_RE.sub(r'<a href="\1">\1</a>', text or "")


REGIONS = {"nl", "be-nl", "be-fr", "fr", "de"}
LANGUAGES = {"nl", "fr", "de"}  # non-English language prefixes this site currently serves
SITE_URL = "https://omnivaleur.com"


def _url_path(language: str, pillar: str, slug: str) -> str:
    if pillar == "A":
        folder = "crosslisten" if language and language != "en" else "crosslisting"
    elif pillar == "C":
        folder = "vergelijking" if language and language != "en" else "vs"
    else:
        folder = "reseller-tools"
    if language and language != "en":
        suffix = f"-{language}"
        public_slug = slug[: -len(suffix)] if slug.endswith(suffix) else slug
        return f"/{language}/{folder}/{public_slug}"
    return f"/{folder}/{slug}"



# Korte geheugencache voor publieke contentpagina's (26-11-2026). Elke pagina deed drie
# synchrone database-aanroepen; bij een crawler die tien pagina's tegelijk opvraagt gaf
# dat 502's na 6 tot 16 seconden (Ahrefs-crawl). Gegevens blijven 5 minuten staan.
import copy as _copy
import time as _time
import threading as _threading

_PAGINA_CACHE: dict = {}
_PAGINA_CACHE_TTL = 300
_PAGINA_CACHE_LOCK = _threading.Lock()


def _gecached(sleutel, laad):
    nu = _time.monotonic()
    with _PAGINA_CACHE_LOCK:
        hit = _PAGINA_CACHE.get(sleutel)
    if hit and nu - hit[0] < _PAGINA_CACHE_TTL:
        return _copy.deepcopy(hit[1])
    waarde = laad()
    with _PAGINA_CACHE_LOCK:
        if len(_PAGINA_CACHE) > 600:
            _PAGINA_CACHE.clear()
        _PAGINA_CACHE[sleutel] = (nu, _copy.deepcopy(waarde))
    return waarde


def wis_pagina_cache() -> None:
    with _PAGINA_CACHE_LOCK:
        _PAGINA_CACHE.clear()


def _get_page(language: str, pillar: str, slug: str) -> dict | None:
    return _gecached(("page", language, pillar, slug), lambda: _get_page_uit_db(language, pillar, slug))


def _get_page_uit_db(language: str, pillar: str, slug: str) -> dict | None:
    db = get_db()
    db_slug = slug if language == "en" else f"{slug}-{language}"
    result = (
        db.table("content_pages")
        .select("*")
        .eq("pillar", pillar)
        .eq("slug", db_slug)
        .eq("language", language)
        .eq("status", "published")
        .execute()
    )
    return result.data[0] if result.data else None


def _language_switch(page: dict) -> dict | None:
    """
    Returns the URL of the sibling-language page if one exists, so the
    template can render an EN/NL toggle. Works in both directions: an
    English row finds its Dutch companion via translation_of pointing at it;
    a translated row finds its English source directly via its own translation_of.
    """
    db = get_db()

    if page.get("translation_of"):
        source_region, source_pillar, source_slug = page["translation_of"].split(":")
        # Samengevoegde Engelse pagina: de knop EN gaat meteen naar de pagina die bleef, maar hreflang niet
        # (die hoort alleen tussen twee pagina's die elkaars vertaling zijn).
        doel = SAMENGEVOEGD.get(source_pillar, {}).get(source_slug)
        doel = doel.get("en") if isinstance(doel, dict) else doel
        if doel:
            return {"language": "en", "url": _url_path("en", source_pillar, doel), "omgeleid": True}
        return {"language": "en", "url": _url_path("en", source_pillar, source_slug)}

    own_intent = f"{page['region']}:{page['pillar']}:{page['slug']}"
    sibling = db.table("content_pages").select("pillar,slug,language").eq("translation_of", own_intent).eq("status", "published").execute().data
    if sibling:
        s = sibling[0]
        return {"language": s["language"], "url": _url_path(s["language"], s["pillar"], s["slug"])}
    return None


def _table_of_contents(body_html: str) -> list[dict]:
    """
    Bouwt een inhoudsopgave uit de H2's, en geeft de body terug met id's erop.
    Twee redenen: lezers kunnen springen naar wat ze zoeken (scheelt bounces op
    artikelen van 2000 woorden), en Google gebruikt zulke ankers voor sitelinks
    onder het zoekresultaat.
    """
    items = []
    for match in _re.finditer(r"<h2[^>]*>(.*?)</h2>", body_html or "", _re.S | _re.I):
        text = _HTML_TAG_RE.sub("", match.group(1)).strip()
        if not text:
            continue
        anchor = _re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60]
        if anchor and anchor not in {i["anchor"] for i in items}:
            items.append({"anchor": anchor, "text": text})
    return items


def _body_with_anchors(body_html: str, toc: list[dict]) -> str:
    """Zet id="…" op de H2's die in de inhoudsopgave staan, in dezelfde volgorde.
    Bewust string-splicing i.p.v. een HTML-parser — herserialiseren van de body
    heeft in dit project al eens img-src'en beschadigd."""
    if not toc:
        return body_html

    result, cursor, index = [], 0, 0
    for match in _re.finditer(r"<h2([^>]*)>(.*?)</h2>", body_html, _re.S | _re.I):
        if index >= len(toc):
            break
        text = _HTML_TAG_RE.sub("", match.group(2)).strip()
        if text != toc[index]["text"]:
            continue
        attrs = match.group(1)
        if "id=" in attrs:
            index += 1
            continue
        result.append(body_html[cursor:match.start()])
        result.append(f'<h2 id="{toc[index]["anchor"]}"{attrs}>{match.group(2)}</h2>')
        cursor = match.end()
        index += 1
    result.append(body_html[cursor:])
    return "".join(result)


def _related_pages(page: dict, limit: int = 3) -> list[dict]:
    return _gecached(("verwant", page.get("language", "en"), page["pillar"], page["slug"], limit), lambda: _related_pages_uit_db(page, limit))


def _related_pages_uit_db(page: dict, limit: int = 3) -> list[dict]:
    """
    Drie verwante artikelen voor onderaan de pagina. Eerst uit dezelfde pillar
    (die gaan over hetzelfde type vraag), aangevuld met andere. Zonder zo'n blok
    hing elk artikel aan alleen zijn inline links, en dat is te dun om pagina's
    elkaar te laten versterken.
    """
    db = get_db()
    language = page.get("language", "en")
    rows = (
        db.table("content_pages")
        .select("pillar,slug,title,h1,language,primary_keyword,featured_image_url")
        .eq("status", "published")
        .eq("language", language)
        .neq("slug", page["slug"])
        .limit(60)
        .execute()
        .data
        or []
    )
    same_pillar = [r for r in rows if r["pillar"] == page["pillar"]]
    other = [r for r in rows if r["pillar"] != page["pillar"]]
    picked = (same_pillar + other)[:limit]
    for r in picked:
        r["url_path"] = _url_path(r.get("language", "en"), r["pillar"], r["slug"])
    return picked


# Samengevoegde dubbele blogs (25-09-2026): oude publieke slug -> slug die bleef,
# per pijler, voor elke taal. De dagelijkse planner schreef hetzelfde onderwerp
# meerdere keren (used/vintage/second-hand books) en die pagina's vochten om
# dezelfde zoekopdracht. De verliezer staat in de database op 'redirected'.
# Winnaar is de oudste, algemeenste pagina: die had de meeste inkomende links en
# staat het langst in Google.
SAMENGEVOEGD: dict[str, dict] = {
    # 19-12-2026: dubbele overstappagina's. Per taal, want het Nederlandse doel
    # heeft een ander adres dan het Engelse.
    "A": {
        "how-to-crosslist-from-etsy-to-ebay-automatically-for-resellers": {"en": "etsy-to-ebay-crosslisting"},
        "how-to-crosslist-from-marktplaats-to-shopify": {"en": "marktplaats-to-shopify-crosslisting", "nl": "marktplaats-naar-shopify-crosslisting"},
        "marktplaats-naar-etsy-crosslisting": {"nl": "marktplaats-naar-etsy-crosslisten"},
        "marktplaats-to-etsy-crosslisting-2026": {"en": "cross-list-from-marktplaats-to-etsy"},
    },
    "B": {
        "vintage-book-reselling-automation": "book-reselling-automation",
        "vintage-books-reselling-automation": "book-reselling-automation",
        "used-book-reselling-automation": "book-reselling-automation",
        "second-hand-book-reselling-automation": "book-reselling-automation",
        "used-clothing-reselling-automation": "clothing-reselling-automation-tools",
        "used-furniture-reselling-automation": "vintage-furniture-reselling-automation",
        "vintage-jewelry-reselling-automation": "jewelry-reselling-automation",
        "used-phone-reselling-automation": "mobile-phone-reselling-automation",
        "vintage-records-reselling-automation-platforms": "vinyl-record-reselling-automation",
        "vintage-decor-reselling-automation": "home-decor-reselling-automation",
    },
    "C": {
        # 03-12-2026: de planner schreef Flyp een tweede keer (EN en NL).
        "omnivaleur-vs-flyp-which-crosslisting-tool-is-better-for-resellers": "omnivaleur-vs-flyp-crosslisting",
        "omnivaleur-vs-flyp-welke-crosslisting-tool-is-beter-voor-verkopers": "omnivaleur-versus-flyp-vergelijking",
    },
}
# 03-12-2026: eBay-bundels stond er twee keer (19-11 en 02-12).
SAMENGEVOEGD["B"]["how-to-bundle-items-on-ebay-for-resellers"] = "how-to-create-a-bundle-on-ebay-for-resellers"


# Gratis tool die bij een artikel past (12-12-2026). De tools kregen in 90 dagen
# 9 klikken uit Google, de artikelen erboven tienduizenden vertoningen.
TOOL_BIJ_ARTIKEL: dict[str, tuple[str, str]] = {
    "best-time-to-post-on-vinted": ("advertentietekst", "at-kanaal=vinted&at-taal=en"),
    "how-to-use-marktplaats-in-english": ("advertentietekst", "at-kanaal=marktplaats&at-taal=nl"),
    "how-to-get-more-views-on-vinted": ("titelchecker", ""),
    "marktplaats-fees-explained": ("kostenrekenaar", ""),
    "how-does-marktplaats-buyer-protection-work": ("kostenrekenaar", ""),
    "marktplaats-kosten-overzicht-nl": ("kostenrekenaar", ""),
    "how-to-price-second-hand-items": ("afprijsplanner", ""),
    "how-to-avoid-selling-the-same-item-twice": ("voorraadsheet", ""),
    "how-to-organize-inventory-for-reselling": ("voorraadsheet", ""),
    "reseller-voorraad-organiseren-nl": ("voorraadsheet", ""),
    "voorraadbeheer-opbouwen-voor-wederverkoop-nl": ("voorraadsheet", ""),
    "how-to-calculate-profit-margin-reselling": ("winstmarge", ""),
    "winstmarge-berekenen-tweedehands-verkoop-nl": ("winstmarge", ""),
    "margin-scheme-vat-second-hand-goods": ("margeregeling", ""),
    "btw-margeregeling-tweedehands-nl": ("margeregeling", ""),
    "dac7-vinted-reporting-rules-netherlands": ("dac7", ""),
    "dac7-vinted-belastingdienst-regels-nl": ("dac7", ""),
    "belastingdienst-second-hand-selling-rules-netherlands": ("belastingcheck", ""),
    "belastingdienst-regels-tweedehands-verkopen-nl": ("belastingcheck", ""),
    "relisting-vs-bumping-second-hand": ("afprijsplanner", ""),
}


def _tool_kaart(slug: str, language: str) -> dict | None:
    keuze = TOOL_BIJ_ARTIKEL.get(slug) or TOOL_BIJ_ARTIKEL.get(slug.removesuffix("-nl"))
    if not keuze or language not in ("en", "nl"):
        return None
    tool = next((t for t in TOOLS if t["key"] == keuze[0]), None)
    if not tool:
        return None
    pad = tool_pad(tool, language) + (f"?{keuze[1]}" if keuze[1] else "")
    return {"naam": tool[language]["naam"], "kort": tool[language]["kort"], "pad": pad}


def _render_page(request: Request, language: str, pillar: str, slug: str) -> HTMLResponse:
    doel = SAMENGEVOEGD.get(pillar, {}).get(slug)
    if isinstance(doel, dict):
        doel = doel.get(language)
    if doel:
        return RedirectResponse(url=_url_path(language, pillar, doel), status_code=301)
    page = _get_page(language, pillar, slug)
    if not page:
        raise HTTPException(status_code=404, detail="Page not found")

    canonical = f"{SITE_URL}{_url_path(language, pillar, slug)}"

    from backend.content.scene_hero import hero_alt
    page["hero_alt"] = hero_alt(page["slug"]) if "/assets/blog/scene/" in (page.get("featured_image_url") or "") else ""

    toc = _table_of_contents(page.get("body_html"))
    page["body_html"] = _body_with_anchors(page.get("body_html") or "", toc)

    # Pre-render FAQ answers so embedded/authority links show as real anchors
    # instead of escaped raw tags, and keep a tag-free version for JSON-LD.
    for item in (page.get("faq") or []):
        item["answer_html"] = _answer_html(item.get("answer", ""))

    faq_json_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": item["question"],
                "acceptedAnswer": {"@type": "Answer", "text": _answer_plain(item["answer"])},
            }
            for item in (page.get("faq") or [])
        ],
    }

    language_switch = _language_switch(page)
    hreflang_variants = [{"region": page.get("language", "en"), "url": canonical}]
    if language_switch and not language_switch.get("omgeleid"):
        hreflang_variants.append({"region": language_switch["language"], "url": f"{SITE_URL}{language_switch['url']}"})

    # x-default hoort naar de ENGELSE versie te wijzen, altijd. Voorheen zette
    # elke taalversie zichzelf als x-default, dus de NL- en de EN-pagina claimden
    # allebei de standaardversie te zijn — een tegenstrijdig signaal waar Google
    # er willekeurig één van kiest.
    if page.get("translation_of") and language_switch and not language_switch.get("omgeleid"):
        x_default = f"{SITE_URL}{language_switch['url']}"
    else:
        x_default = canonical

    # Het kruimelpad hoort naar de index in dezelfde taal te wijzen: een
    # Nederlands artikel dat "Blog" naar de Engelse index laat wijzen stuurt de
    # lezer (en Google) de verkeerde taal in.
    blog_index_path = BLOG_INDEX_PATHS.get(page.get("language", "en"), "/blog")

    breadcrumb_json_ld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE_URL},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": f"{SITE_URL}{blog_index_path}"},
            {"@type": "ListItem", "position": 3, "name": page["h1"], "item": canonical},
        ],
    }

    article_json_ld = dict(page.get("article_json_ld") or {})
    if article_json_ld:
        article_json_ld["author"] = auteur_json_ld()  # opgeslagen kopieen wezen naar de homepage in plaats van Over ons
    og_image = page.get("featured_image_url") or article_json_ld.get("image") or f"{SITE_URL}/logo.png"

    return templates.TemplateResponse(
        request,
        "content_page.html",
        {
            "page": page,
            "canonical": canonical,
            "blog_index_path": blog_index_path,
            "hreflang_variants": hreflang_variants,
            "x_default": x_default,
            "org_json_ld": merk_json_ld(),
            "merk_links": MERK_LINKS,
            "faq_json_ld": faq_json_ld,
            "software_json_ld": _software_json_ld(),  # altijd vers: opgeslagen kopieen misten price (Ahrefs, 26-11)
            "article_json_ld": article_json_ld,
            "breadcrumb_json_ld": breadcrumb_json_ld,
            "language_switch": language_switch,
            "toc": toc,
            "tool_kaart": _tool_kaart(page["slug"], page.get("language", "en")),
            "landing": landingsblok(language, slug),
            "video": artikel_video(language, slug),
            "related_pages": _related_pages(page),
            "og_image": og_image,
            "published_at": (article_json_ld.get("datePublished") or page.get("published_at") or "")[:10],
            "modified_at": (article_json_ld.get("dateModified") or page.get("updated_at") or "")[:10],
        },
    )


@router.get("/crosslisting/{slug}", response_class=HTMLResponse)
def combo_page_en(request: Request, slug: str):
    return _render_page(request, "en", "A", slug)


@router.get("/reseller-tools/{slug}", response_class=HTMLResponse)
def niche_page_en(request: Request, slug: str):
    return _render_page(request, "en", "B", slug)


@router.get("/{language}/crosslisten/{slug}", response_class=HTMLResponse)
def combo_page_lang(request: Request, language: str, slug: str):
    if language not in LANGUAGES:
        raise HTTPException(status_code=404, detail="Unknown language")
    return _render_page(request, language, "A", slug)


@router.get("/{language}/reseller-tools/{slug}", response_class=HTMLResponse)
def niche_page_lang(request: Request, language: str, slug: str):
    if language not in LANGUAGES:
        raise HTTPException(status_code=404, detail="Unknown language")
    return _render_page(request, language, "B", slug)


# 301 redirects for comparison slugs that were renamed during the Omnivaleur
# rebrand (old public slug -> new public slug). Keeps indexed URLs and external
# links alive after the brand name left the slug.
_COMPARISON_SLUG_REDIRECTS = {
    "crosslisteu-vs-vendoo": "omnivaleur-vs-vendoo",
    "crosslisteu-vs-list-perfectly": "omnivaleur-vs-list-perfectly",
    # Kannibalisatie opgeruimd: de keyword-planner stelde "Omnivaleur vs List
    # Perfectly comparison 2026" voor terwijl "crosslist eu vs list perfectly" al
    # gepubliceerd was. Twee pagina's om exact dezelfde zoekopdracht laten
    # vechten kost ze allebei posities. De oudste, schoonste URL blijft; de
    # jongere duplicaat wijst er permanent naartoe.
    "omnivaleur-vs-list-perfectly-comparison-2026": "omnivaleur-vs-list-perfectly",
}


@router.get("/vs/{slug}", response_class=HTMLResponse)
def comparison_page_en(request: Request, slug: str):
    new_slug = _COMPARISON_SLUG_REDIRECTS.get(slug)
    if new_slug:
        return RedirectResponse(url=f"/vs/{new_slug}", status_code=301)
    return _render_page(request, "en", "C", slug)


@router.get("/{language}/vergelijking/{slug}", response_class=HTMLResponse)
def comparison_page_lang(request: Request, language: str, slug: str):
    if language not in LANGUAGES:
        raise HTTPException(status_code=404, detail="Unknown language")
    new_slug = _COMPARISON_SLUG_REDIRECTS.get(slug)
    if new_slug:
        return RedirectResponse(url=f"/{language}/vergelijking/{new_slug}", status_code=301)
    return _render_page(request, language, "C", slug)


def word_count(body_html: str) -> int:
    return len(_re.findall(r"\S+", _re.sub(r"<[^>]+>", " ", body_html or "")))


def _reading_minutes(words: int) -> int:
    return max(1, round((words or 0) / 200))


BLOG_INDEX_COPY = {
    "en": {
        "title": "Reselling guides and platform comparisons | Omnivaleur",
        "meta": "Guides on cross-listing across Marktplaats, 2dehands, Vinted, eBay, Etsy, Shopify and WooCommerce.",
        "h1": "Cross-listing guides",
        "subtitle": "Platform comparisons, DAC7 rules and reselling tips, updated for 2026.",
        "filters": {"all": "All guides", "A": "Platform comparisons", "B": "Reseller guides", "C": "Vs. competitors"},
        "read": "Read article",
        "read_time": "min read",
        "empty": "No guides published yet.",
        "no_match": "No guides in this category yet.",
        "switch": "Lees deze gidsen in het Nederlands",
    },
    "nl": {
        "title": "Gidsen over tweedehands verkopen en crosslisten | Omnivaleur",
        "meta": "Gidsen over crosslisten naar Marktplaats, 2dehands, Vinted, eBay, Etsy, Shopify en WooCommerce.",
        "h1": "Crosslist-gidsen",
        "subtitle": "Platformvergelijkingen, DAC7-regels en verkooptips, bijgewerkt voor 2026.",
        "filters": {"all": "Alle gidsen", "A": "Platformvergelijkingen", "B": "Verkopersgidsen", "C": "Vs. concurrenten"},
        "read": "Lees het artikel",
        "read_time": "min lezen",
        "empty": "Nog geen gidsen gepubliceerd.",
        "no_match": "Nog geen gidsen in deze categorie.",
        "switch": "Read these guides in English",
    },
}

# Elke taal heeft zijn eigen indexpagina. Zonder de Nederlandse index stonden de
# 40+ vertaalde artikelen wel in de sitemap, maar linkte geen enkele pagina op de
# site ernaartoe — verweesde pagina's, die Google structureel lager zet.
BLOG_INDEX_PATHS = {"en": "/blog", "nl": "/nl/blog"}


def _render_blog_index(request: Request, language: str = "en") -> HTMLResponse:
    db = get_db()
    # Bewust GEEN select("*"): dat haalde van elke pagina de volledige body_html
    # op — 0,57 MB per bezoek aan deze pagina, terwijl er alleen een titel, datum
    # en samenvatting van getoond wordt. Het aantal woorden (voor de leestijd)
    # staat in article_json_ld als `wordCount`, dat is een paar honderd bytes.
    query = (
        db.table("content_pages")
        .select("pillar,slug,language,title,h1,meta_description,published_at,featured_image_url,article_json_ld")
        .eq("status", "published")
        .eq("language", language)
    )
    if language == "en":
        # Engelse rijen zijn altijd de bron, nooit een vertaling.
        query = query.is_("translation_of", "null")
    rows = query.order("published_at", desc=True).execute().data or []

    for r in rows:
        r["url_path"] = _url_path(r.get("language", "en"), r["pillar"], r["slug"])
        r["reading_minutes"] = _reading_minutes((r.get("article_json_ld") or {}).get("wordCount"))

    canonical = f"{SITE_URL}{BLOG_INDEX_PATHS[language]}"
    item_list_json_ld = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "url": f"{SITE_URL}{r['url_path']}", "name": r["h1"]}
            for i, r in enumerate(rows)
        ],
    }
    hreflang_variants = [{"region": lang, "url": f"{SITE_URL}{path}"} for lang, path in BLOG_INDEX_PATHS.items()]
    other = "nl" if language == "en" else "en"

    return templates.TemplateResponse(
        request,
        "blog_index.html",
        {
            "pages": rows,
            "region": language,
            "blog_index_path": BLOG_INDEX_PATHS[language],
            "language": language,
            "canonical": canonical,
            "hreflang_variants": hreflang_variants,
            # x-default wijst altijd naar de Engelse index, net als bij de artikelen.
            "x_default": f"{SITE_URL}{BLOG_INDEX_PATHS['en']}",
            "language_switch": {"language": other, "url": BLOG_INDEX_PATHS[other]},
            "copy": BLOG_INDEX_COPY[language],
            "gidsen": [{"pad": gidsen_data.gids_pad(g, language), **g[language]} for g in gidsen_data.GIDSEN],
            "item_list_json_ld": item_list_json_ld,
            "org_json_ld": merk_json_ld(),
            "merk_links": MERK_LINKS,
        },
    )


@router.get("/blog", response_class=HTMLResponse)
def blog_index_default(request: Request):
    return _render_blog_index(request, "en")


@router.get("/{language}/blog", response_class=HTMLResponse)
def blog_index_lang(request: Request, language: str):
    if language not in BLOG_INDEX_PATHS or language == "en":
        raise HTTPException(status_code=404, detail="Page not found")
    return _render_blog_index(request, language)


STATIC_SITEMAP_URLS = [
    ("/", "weekly", "1.0"),
    ("/nl", "weekly", "0.9"),
    ("/blog", "daily", "0.9"),
    ("/nl/blog", "daily", "0.8"),
    ("/marketplaces", "monthly", "0.8"),
    ("/nl/marketplaces", "monthly", "0.7"),
    ("/ai-info", "monthly", "0.6"),
    ("/register", "monthly", "0.9"),
    ("/privacy", "yearly", "0.3"),
    ("/terms", "yearly", "0.3"),
    ("/nl/privacy", "yearly", "0.3"),
    ("/nl/terms", "yearly", "0.3"),
    ("/affiliate", "monthly", "0.4"),
    ("/nl/affiliate", "monthly", "0.4"),
]


STATIC_SITEMAP_URLS += sitemap_paden()
STATIC_SITEMAP_URLS += kanalen_data.sitemap_paden()   # functie- en kanaalpagina's
STATIC_SITEMAP_URLS += gidsen_data.sitemap_paden()
# Datum van de laatste echte wijziging, voor de vaste pagina's waarvan we die bijhouden.
LASTMOD = {p: tools_data.GEWIJZIGD for p, _, _ in sitemap_paden()}
LASTMOD |= {p: functies_data.GEWIJZIGD for p, _, _ in kanalen_data.sitemap_paden()}
LASTMOD |= {p: gidsen_data.GELEZEN for p, _, _ in gidsen_data.sitemap_paden()}


@router.get("/sitemap.xml")
def content_sitemap():
    db = get_db()
    rows = db.table("content_pages").select("language,pillar,slug,updated_at").eq("status", "published").execute().data or []
    urls = [
        f"<url><loc>{SITE_URL}{path}</loc>{f"<lastmod>{LASTMOD[path]}</lastmod>" if path in LASTMOD else ""}<changefreq>{freq}</changefreq><priority>{prio}</priority></url>"
        for path, freq, prio in STATIC_SITEMAP_URLS
    ]
    for r in rows:
        loc = f"{SITE_URL}{_url_path(r.get('language', 'en'), r['pillar'], r['slug'])}"
        urls.append(f"<url><loc>{loc}</loc><lastmod>{r['updated_at']}</lastmod></url>")
    xml = f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{"".join(urls)}</urlset>'
    return HTMLResponse(content=xml, media_type="application/xml")


@router.post("/api/content/generate")
async def generate_content_page(body: dict, x_admin_secret: str | None = Header(default=None)):
    """
    Internal trigger for the content pipeline — called by the scheduled
    generation script (scripts/generate_content.py / GitHub Actions cron),
    not exposed to end users.
    """
    _require_admin(x_admin_secret)
    keyword = body.get("keyword")
    region = body.get("region")
    pillar = body.get("pillar")
    slug = body.get("slug")
    if not all([keyword, region, pillar, slug]):
        raise HTTPException(status_code=400, detail="keyword, region, pillar and slug are required")
    if region not in REGIONS or pillar not in {"A", "B", "C"}:
        raise HTTPException(status_code=400, detail="invalid region or pillar")

    result = await run_pipeline(keyword, region, pillar, slug)
    wis_pagina_cache()
    if not result["success"]:
        raise HTTPException(status_code=502, detail=result.get("error", "generation failed"))
    return result


@router.post("/api/content/set-image")
def set_content_image(body: dict, x_admin_secret: str | None = Header(default=None)):
    """
    Attaches a manually-designed featured image to an existing page — the
    pipeline no longer generates images itself (see pipeline.py docstring).
    """
    _require_admin(x_admin_secret)
    region = body.get("region")
    pillar = body.get("pillar")
    slug = body.get("slug")
    image_url = body.get("image_url")
    if not all([region, pillar, slug, image_url]):
        raise HTTPException(status_code=400, detail="region, pillar, slug and image_url are required")

    db = get_db()
    intent_key = f"{region}:{pillar}:{slug}"
    existing = db.table("content_pages").select("id").eq("intent_key", intent_key).execute().data
    if not existing:
        raise HTTPException(status_code=404, detail="page not found")

    db.table("content_pages").update({"featured_image_url": image_url}).eq("id", existing[0]["id"]).execute()
    wis_pagina_cache()
    return {"success": True, "intent_key": intent_key, "image_url": image_url}


# ---------------------------------------------------------------------------
# Wekelijks marketing-dashboard
# ---------------------------------------------------------------------------
def _require_dashboard_token(token: str | None) -> None:
    """Beschermt het dashboard + de handmatige rapport-trigger met een los token
    (?token=...), zodat de URL niet publiek te openen is. Leeg token = uit."""
    if not settings.analytics_dashboard_token or token != settings.analytics_dashboard_token:
        raise HTTPException(status_code=401, detail="unauthorized")


# ── De vaste links per kanaal + de merkkoppeling ─────────────────────────
# KANAAL_LINKS, WEBSTORE_URL en merk_profielen() staan sinds 07-09-2026 in
# backend/content/branding.py (een bestandje zonder FastAPI-import), zodat de
# content-cron ze kan gebruiken zonder de hele weblaag mee te slepen. Ze worden
# hierboven geïmporteerd en blijven zo ook via backend.api.content bereikbaar;
# de betekenis en de afspraken staan in dat bestand.


def merk_json_ld() -> dict:
    """De organisatie achter de site, met alle profielen eraan vastgeknoopt.
    Staat op élke pagina (homepage + alle blogpagina's): een merkentiteit wordt
    sterker naarmate dezelfde claim vanaf meer pagina's van hetzelfde domein komt."""
    return {
        "@context": "https://schema.org",
        "@type": "Organization",
        "@id": f"{SITE_URL}/#organization",
        "name": "Omnivaleur",
        "legalName": "Revaleur",
        "url": f"{SITE_URL}/",
        "logo": f"{SITE_URL}/logo.png",
        "description": (
            "Omnivaleur cross-lists second-hand items to Marktplaats, 2dehands, "
            "Vinted, eBay, Shopify and WooCommerce from one dashboard, each in the right language."
        ),
        "email": "info@omnivaleur.com",
        "vatID": "NL004117227B97",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "Kleine Melanen 5",
            "postalCode": "4614RG",
            "addressLocality": "Bergen op Zoom",
            "addressCountry": "NL",
        },
        "sameAs": merk_profielen(),
    }


# Dezelfde profielen, maar dan als zichtbare links onder aan elke pagina. Alleen
# sameAs in de broncode is een claim zonder bewijs; een echte link met rel="me"
# is de kant van de koppeling die een crawler zelf kan volgen. Het label zegt er
# de taal bij, anders staat er twee keer "Instagram" zonder verschil.
MERK_LINKS: list[dict] = [
    {"label": k["kanaal"] + (" (NL)" if k["taal"] == "NL" else ""), "url": k["profiel"]}
    for k in KANAAL_LINKS
    if k.get("profiel")
] + [{"label": "Chrome Web Store", "url": WEBSTORE_URL},
     {"label": "Trustpilot", "url": TRUSTPILOT_URL}]


# De koude mail staat er apart bij: die link wordt niet ergens geplakt maar door
# het script verstuurd, en hij is kort omdat een taalmodel hem overtypt. De tags
# hangen aan de omleiding (KORTE_LINKS in backend/main.py).
MAIL_LINK = {
    "kanaal": "Koude mail (Marktplaats)", "taal": "NL",
    "profiel": "", "kort": "mp",
    "pad": "/mp-video", "source": "koude-mail", "medium": "email",
    "campagne": "marktplaats-nl",
}


# De vastgepinde post in de eigen Facebookgroep (EU Resellers Community, 02-10-2026).
# Net als de maillink staat hij hier los van KANAAL_LINKS: er is geen profiel dat
# als sameAs op elke pagina hoort (de groep is besloten), alleen een korte link
# met tags. Zo is na een paar weken te zien hoeveel bezoek en aanmeldingen de
# groep opleverde.
FB_GROEP_LINK = {
    "kanaal": "Facebookgroep (EU Resellers Community)", "taal": "EN",
    "profiel": "", "kort": "fb",
    "pad": "/", "source": "facebook", "medium": "social",
    "campagne": "groep-en",
}

# De link op Daniels eigen Facebookprofiel (Daniel, 22-12-2026). In de meeste groepen mag
# Omnivaleur niet genoemd worden; wie door een reactie nieuwsgierig wordt, klikt op zijn naam.
# Geen onderdeel van KANAAL_LINKS: dat zijn merkprofielen (sameAs), dit is een persoon.
FB_PROFIEL_LINK = {
    "kanaal": "Facebookprofiel van Daniel", "taal": "NL",
    "profiel": "", "kort": "fb-nl",
    "pad": "/nl", "source": "facebook", "medium": "social",
    "campagne": "profiel-nl",
}


def kanaal_pad(k: dict) -> str:
    """Het pad met tags, opgebouwd uit één afspraak in plaats van uit het hoofd.
    Volgorde vast (source, medium, campaign) zodat twee links naar hetzelfde
    kanaal er ook echt hetzelfde uitzien."""
    return (f"{k['pad']}?utm_source={k['source']}"
            f"&utm_medium={k['medium']}&utm_campaign={k['campagne']}")


def kanaal_link(k: dict, site_url: str = "") -> str:
    """De volledige, getagde link. Dit is wat er in de rapporten terechtkomt."""
    return (site_url or SITE_URL).rstrip("/") + kanaal_pad(k)


def korte_link(k: dict, site_url: str = "") -> str:
    """De link zoals hij in een profiel geplakt wordt.

    Waarom kort: Instagram, TikTok en Threads tonen de link letterlijk onder je
    naam. `omnivaleur.com/?utm_source=instagram&utm_medium=social&...` staat daar
    als een afgekapte parameterslinger — dat leest als reclame, niet als merk.
    `omnivaleur.com/ig` is net zo meetbaar en oogt als een gewone link. De tags
    hangen aan de omleiding (zie backend/main.py), niet aan wat de bezoeker ziet.
    """
    return (site_url or SITE_URL).rstrip("/") + "/" + k["kort"]


@router.get("/analytics", response_class=HTMLResponse)
async def analytics_dashboard(request: Request, token: str | None = None, dagen: int = 7):
    _require_dashboard_token(token)
    import asyncio
    from backend.services.analytics_report import PERIODES, build_report
    dagen = dagen if dagen in PERIODES else 7
    # Een twintigtal vragen aan Google achter elkaar: in een eigen draad, zodat
    # de rest van de site niet stilstaat zolang dit dashboard laadt.
    report = await asyncio.to_thread(build_report, None, False, dagen)
    mailvideo = await asyncio.to_thread(_mail_naar_videopagina, report["period"])
    warm = await asyncio.to_thread(_warme_leads)
    kanalen = [{**k, "link": kanaal_link(k, SITE_URL),
                "kortelink": korte_link(k, SITE_URL)} for k in KANAAL_LINKS]
    mail = {**MAIL_LINK, "link": kanaal_link(MAIL_LINK, SITE_URL),
            "kortelink": korte_link(MAIL_LINK, SITE_URL)}
    return templates.TemplateResponse(
        "analytics_dashboard.html",
        {"request": request, "report": report, "token": token, "site_url": SITE_URL,
         "kanalen": kanalen, "maillink": mail, "mailvideo": mailvideo, "warm": warm, "periodes": PERIODES},
    )


def _warme_leads() -> dict | None:
    """De momentopname van scripts/warme_leads.py (draait in de leadmachine, want
    alleen die kan bij de mailbox). None als die er nog niet is of niet te lezen is."""
    from datetime import datetime
    try:
        from backend.database import execute_with_retry, get_admin_db
        rijen = execute_with_retry(get_admin_db().table("leadgen_opslag")
                                   .select("inhoud").eq("naam", "warme_leads")).data or []
        snap = rijen[0]["inhoud"] if rijen else None
    except Exception:  # noqa: BLE001 — een dashboardblok mag de rest niet breken
        return None
    if not snap:
        return None
    dag = lambda t: datetime.fromtimestamp(t).strftime("%d-%m") if t else "–"
    snap["leads"] = [{**l, "video_dag": dag(l.get("video_op")), "in_dag": dag(l.get("laatst_in")),
                      "uit_dag": dag(l.get("laatst_uit"))} for l in snap.get("leads", [])]
    snap["wacht"] = [l for l in snap["leads"] if l["status"].startswith("Wacht op jou")]
    telling: dict = {}
    for l in snap["leads"]:
        telling[l["status"]] = telling.get(l["status"], 0) + 1
    snap["staan"] = sorted(telling.items(), key=lambda x: -x[1])
    return snap


def _mail_naar_videopagina(periode: dict) -> list[dict]:
    """Mailbezoek op de videopagina, /mp en /mp-video samen (Daniel, 07-10-2026).
    Dezelfde twee perioden als de rest van het dashboard, plus alles sinds de
    pagina bestaat."""
    from backend.services import ga4
    n = periode["dagen"]
    uit = []
    for label, (start, eind) in ((f"Laatste {n} dagen", periode["this"]),
                                 (periode["vorige"].capitalize(), periode["prev"]),
                                 ("Sinds 1 juni 2026", ("2026-06-01", periode["this"][1]))):
        cijfers = ga4.mail_naar_videopagina(start, eind)
        if cijfers is not None:
            uit.append({"label": label, **cijfers})
    return uit


# Het trenddashboard (wekelijkse social-meting) staat als één gezipt HTML-bestand
# in de repo; de trendmotor schrijft het daar elke dinsdag opnieuw naartoe. Het
# ging tot nu toe alleen als bijlage mee in de mail, en een bijlage van twee
# megabyte is geen dashboard dat je even openslaat.
TRENDS_DASHBOARD = Path(__file__).parent.parent.parent / "data" / "trends-dashboard.html.gz"


@router.get("/trends", response_class=HTMLResponse)
async def trends_dashboard(token: str | None = None):
    _require_dashboard_token(token)
    if not TRENDS_DASHBOARD.exists():
        raise HTTPException(
            status_code=404,
            detail="nog geen trenddashboard — dit verschijnt na de eerstvolgende "
                   "dinsdagmeting van de trendmotor",
        )
    import gzip
    return HTMLResponse(gzip.open(TRENDS_DASHBOARD, "rt", encoding="utf-8").read())


@router.get("/api/content/zoekdata")
async def zoekdata(token: str | None = None, days: int = 90):
    """Search Console-cijfers voor de dagelijkse blogtaak in GitHub. De
    GSC-sleutels staan alleen op Railway; zo hoeven ze niet gekopieerd te
    worden en gebruikt GitHub het token dat het al had (25-09-2026)."""
    _require_dashboard_token(token)
    from datetime import date, timedelta
    from backend.services import search_console as gsc
    from backend.content.keyword_planner import ga4_landingspaginas
    # Sinds 03-12-2026 ook Google Analytics: welke pagina's bezoekers en
    # aanmeldingen opleveren (planner en interne links van de blog).
    ga4_pages = await naast_de_lus(lambda: ga4_landingspaginas(days=max(7, min(days, 480))))
    if not gsc.is_configured():
        return {"configured": False, "pages": [], "queries": [], "ga4_pages": ga4_pages}
    eind = date.today() - timedelta(days=3)
    begin = eind - timedelta(days=max(7, min(days, 480)))
    return {
        "configured": True,
        "pages": await naast_de_lus(lambda: gsc.get_top_pages(days=days, row_limit=300)),
        "queries": await naast_de_lus(lambda: gsc.query_window(["query"], begin.isoformat(), eind.isoformat(), row_limit=500)),
        "ga4_pages": ga4_pages,
    }


@router.get("/api/content/zoekvenster")
async def zoekvenster(start: str, end: str, token: str | None = None, dimensions: str = "page"):
    """Search Console over een vast venster, voor het SEO-logboek in GitHub
    (scripts/seo_test.py, 19-12-2026)."""
    _require_dashboard_token(token)
    from datetime import date
    from backend.services import search_console as gsc
    date.fromisoformat(start), date.fromisoformat(end)
    wat = ["page", "query"] if dimensions == "page,query" else ["page"]
    return {"pages": await naast_de_lus(
        lambda: gsc.query_window(wat, start, end, row_limit=25000 if len(wat) == 2 else 2000))}


@router.get("/api/content/seo-kennis")
async def seo_kennis(token: str | None = None):
    """Het SEO-logboek met verse metingen, om in het logboek te bewaren."""
    _require_dashboard_token(token)
    from backend.content import seo_kennis as sk
    return await naast_de_lus(lambda: sk.overzicht(sk.live_venster()))


@router.get("/api/analytics/diag")
async def analytics_diagnostics(token: str | None = None, property: str | None = None):
    """Definitieve koppelingscheck (auth vs geen-data) voor GSC + GA4."""
    _require_dashboard_token(token)
    from backend.services import search_console as gsc
    from backend.services import ga4
    from datetime import date, timedelta
    dag = lambda n: (date.today() - timedelta(days=n)).isoformat()

    # Niet alleen "is hij gekoppeld", maar ook "wat komt er dan uit". Een lege
    # grafiek op het beheerscherm kan twee dingen betekenen — geen verkeer, of
    # een geweigerde metriek — en dat verschil was van buitenaf niet te zien.
    ga4_uit: dict = {"configured": ga4.is_configured()}
    if ga4.is_configured():
        # Met ?property=... is een andere property te bekijken zonder de server
        # om te zetten. Nodig om vóór een verhuizing te zien of daar wél cijfers
        # in zitten, in plaats van te wisselen en te hopen. Bewust alleen binnen
        # dit verzoek: settings aanpassen zou de hele draaiende server omzetten.
        prop = property or settings.ga4_property_id
        ga4_uit["property"] = prop
        try:
            ga4_uit["totals_7d"] = ga4.totals(dag(7), dag(1))
            ga4_uit["sessies_zonder_conversies"] = ga4._run(
                dimensions=[], metrics=["sessions"], start=dag(7), end=dag(1), limit=1)
            ga4_uit["dagen"] = len(ga4.sessions_by_day(dag(29), dag(0)))
            # Rechtstreeks, zonder de zachte val van _run: die vangt elke fout af
            # en geeft een lege lijst terug, waardoor "geen toegang" er precies
            # zo uitziet als "geen bezoekers".
            try:
                from google.analytics.data_v1beta.types import (
                    DateRange, Metric, RunReportRequest,
                )
                client = ga4._get_client()
                if client is None:
                    ga4_uit["rauw"] = "client kon niet worden opgebouwd"
                else:
                    antwoord = client.run_report(RunReportRequest(
                        property=f"properties/{prop}",
                        metrics=[Metric(name="sessions")],
                        date_ranges=[DateRange(start_date=dag(7), end_date=dag(1))],
                    ))
                    ga4_uit["rauw"] = [r.metric_values[0].value for r in antwoord.rows] or "geen rijen"
                    # Nul sessies kan twee dingen zijn: een stille website, of
                    # de verkeerde property. Een ruim venster maakt dat verschil
                    # zichtbaar zonder te hoeven gokken.
                    lang = client.run_report(RunReportRequest(
                        property=f"properties/{prop}",
                        metrics=[Metric(name="sessions")],
                        date_ranges=[DateRange(start_date=dag(365), end_date=dag(0))],
                    ))
                    ga4_uit["sessies_365d"] = (
                        int(lang.rows[0].metric_values[0].value) if lang.rows else 0)
            except Exception as e:  # noqa: BLE001
                ga4_uit["rauw"] = f"{type(e).__name__}: {e}"[:400]
            # Welke properties horen er eigenlijk bij deze koppeling? Via de kale
            # REST-API, zodat hier geen extra pakket voor nodig is.
            try:
                import httpx as _httpx
                cid, csec = ga4._oauth_client()
                bewijs = _httpx.post("https://oauth2.googleapis.com/token", data={
                    "client_id": cid, "client_secret": csec,
                    "refresh_token": settings.ga4_refresh_token,
                    "grant_type": "refresh_token"}, timeout=20).json()
                sleutel = bewijs.get("access_token")
                if not sleutel:
                    ga4_uit["properties"] = f"geen toegangstoken: {bewijs}"
                else:
                    r = _httpx.get(
                        "https://analyticsadmin.googleapis.com/v1beta/accountSummaries",
                        headers={"Authorization": f"Bearer {sleutel}"}, timeout=20)
                    if r.status_code >= 300:
                        ga4_uit["properties"] = f"fout {r.status_code}: {r.text[:200]}"
                    else:
                        ga4_uit["properties"] = [
                            {"property": p.get("property"), "titel": p.get("displayName")}
                            for a in (r.json().get("accountSummaries") or [])
                            for p in (a.get("propertySummaries") or [])][:20]
            except Exception as e:  # noqa: BLE001
                ga4_uit["properties"] = f"{type(e).__name__}: {e}"[:300]
        except Exception as e:  # noqa: BLE001
            ga4_uit["fout"] = f"{type(e).__name__}: {e}"

    gsc_uit = gsc.diagnostics()
    try:
        for naam, (a, b) in {"laatste_7": (dag(10), dag(3)),
                             "laatste_30": (dag(33), dag(3))}.items():
            rijen = gsc.query_window(["query"], a, b, row_limit=500)
            gsc_uit[naam] = {
                "venster": [a, b],
                "klikken": sum(r.get("clicks", 0) for r in rijen),
                "vertoningen": sum(r.get("impressions", 0) for r in rijen),
                "termen": len(rijen),
            }
    except Exception as e:  # noqa: BLE001
        gsc_uit["venster_fout"] = f"{type(e).__name__}: {e}"

    return {"gsc": gsc_uit, "ga4": ga4_uit, "ga4_configured": ga4.is_configured()}


@router.get("/api/analytics/social")
async def analytics_social(token: str | None = None):
    """On-demand social-scrape (traag: ~10-30s). Los endpoint zodat de dashboard-pagina
    zelf snel blijft — de social-tabel wordt via een knop async geladen."""
    _require_dashboard_token(token)
    from backend.services import social_scrape
    from backend.services.analytics_report import _windows
    if not social_scrape.is_configured():
        return {"connected": False}
    win = _windows()
    section = social_scrape.weekly(*win["this"])
    section["insights"] = social_scrape.patterns(section)
    return section


@router.post("/api/analytics/send-report")
async def analytics_send_report_now(token: str | None = None):
    """Handmatig het wekelijkse rapport nu opbouwen + mailen (om te testen)."""
    _require_dashboard_token(token)
    from backend.services.analytics_report import build_report
    from backend.services.analytics_email import render
    from backend.services.email import send_email
    # Mét social: anders test je een andere mail dan er zondag verstuurd wordt.
    report = build_report(include_social=True)
    subject, body, html = render(report)
    sent = send_email(subject, body, html=html)
    return {"ok": True, "emailed": sent, "actions": report["actions"]}
