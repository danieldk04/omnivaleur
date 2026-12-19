"""
Orkestreert de volledige contentpijplijn voor één keyword/pagina:
research → generatie (Engels) → evt. NL-vertaling → interne links → opslaan/updaten.

Cannibalisatie-guard: `intent_key` (region:pillar:slug) is UNIQUE in de
database. Als de intent al bestaat, wordt de bestaande rij overschreven met
de nieuwe concurrentie-inzichten in plaats van een duplicaat aan te maken —
dit is de enige plek waar dat besluit wordt genomen.
"""
import html
import logging
import re
from datetime import datetime, timezone

from backend.content.generator import generate_page_content, needs_dutch_translation, translate_to_dutch, inject_article_screenshots
from backend.content.hero import generate_hero
from backend.content.web_images import inject_platform_images
from backend.content.infographics import inject_infographics
from backend.content.visuals import inject_cards, strip_cards
from backend.content.linking import apply_internal_links, herschrijf_taallinks, herschrijf_toollinks, link_een_tool
from backend.content.research import research_competitors
from backend.content.schema_validate import validate_page
from backend.database import get_db, naast_de_lus
from backend.services.email import notify_published
from backend.services.indexnow import submit_url

logger = logging.getLogger(__name__)

SITE_URL = "https://omnivaleur.com"


def _afgekapt(generated: dict) -> list[str]:
    """De publicatienorm meldt van alles, maar afgekapte tekst is geen nalatigheid
    maar kapotte content: die mag nooit live. Daarom hier apart en blokkerend,
    terwijl de overige normpunten waarschuwingen blijven.

    Aanleiding: vijf artikelen stonden live die middenin een zin ophielden en één
    FAQ-antwoord bestond uit het woord "It"."""
    from backend.content.quality import check_article

    return [p for p in check_article(generated) if p.startswith("AFGEKAPT")]


def _word_count(body_html: str) -> int:
    return len(re.findall(r"\S+", re.sub(r"<[^>]+>", " ", body_html or "")))

# Altijd-beschikbare interne linkkandidaten, ook als er nog geen andere
# content_pages bestaan — zo heeft zelfs de allereerste pagina al zinvolle
# interne links in plaats van een orphan page.
STATIC_LINK_CANDIDATES = [
    {"intent_key": "static:home", "title": "Omnivaleur", "url_path": "/", "link_terms": ["Omnivaleur"]},
    {"intent_key": "static:register", "title": "Start gratis", "url_path": "/register", "link_terms": ["crosslist-tool", "cross-listing tool"]},
    {"intent_key": "static:marketplaces", "title": "Ondersteunde platforms", "url_path": "/marketplaces", "link_terms": ["Marktplaats", "Vinted", "eBay", "Etsy", "Shopify", "WooCommerce"]},
]


_BELANG: dict[str, float] | None = None
_BELANG_TIJD = 0.0


def belang_per_pad() -> dict[str, float]:
    """
    Hoe belangrijk elk pad is: klikken uit Search Console plus sessies en (zwaar)
    aanmeldingen uit Google Analytics, over 90 dagen. Via keyword_planner._zoekdata,
    dus ook in de GitHub-taak (die haalt het bij de server op). Zes uur bewaard:
    de server draait de evaluator wekelijks in hetzelfde proces.
    """
    import time
    global _BELANG, _BELANG_TIJD
    if _BELANG is None or time.time() - _BELANG_TIJD > 6 * 3600:
        _BELANG_TIJD = time.time()
        from urllib.parse import urlparse
        from backend.content.keyword_planner import _zoekdata
        data = _zoekdata()
        belang: dict[str, float] = {}
        for p in data.get("pages") or []:
            pad = urlparse(p.get("url", "")).path.rstrip("/") or "/"
            belang[pad] = belang.get(pad, 0) + p.get("clicks", 0)
        for r in data.get("ga4_pages") or []:
            pad = r.get("page", "").split("?")[0].rstrip("/") or "/"
            belang[pad] = belang.get(pad, 0) + r.get("sessions", 0) + 20 * r.get("signups", 0)
        _BELANG = belang
        print(f"  Belang van pagina's: {len(belang)} paden met cijfers uit Search Console en Analytics")
    return _BELANG


def _merk_profielen() -> list[str]:
    """De openbare profielen van het merk voor het sameAs-veld in de JSON-LD.

    Uit backend/content/branding.py, niet uit backend.api.content: dat laatste
    sleept de hele FastAPI-stack mee, en die is in de dagelijkse content-cron
    (alleen requirements-content.txt) niet geïnstalleerd. Sinds 30-08-2026 liet
    dat de pijplijn elke dag stil crashen op deze laatste stap (07-09-2026)."""
    from backend.content.branding import merk_profielen

    return merk_profielen()


def _url_path(language: str, pillar: str, slug: str) -> str:
    """
    English (the default) gets no URL prefix at all — /crosslisting/{slug}.
    Only a translated page gets its language as a prefix, with the folder
    name in that language too — /nl/crosslisten/{slug}.
    Translated slugs carry an internal "-{language}" DB-only suffix (to stay
    unique from the English row, since they're independently-worded Dutch
    slugs, not just the English slug with a suffix); that suffix is stripped
    for the public URL.
    """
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


def _link_terms_for(page: dict) -> list[str]:
    # Simpele, robuuste ankerwoord-set: de pagina-titel zelf plus de eerste
    # 2-3 woorden van het primaire keyword (platform/niche-namen zitten daar altijd in).
    words = re.findall(r"[A-Za-zÀ-ÿ]+", page.get("primary_keyword", ""))
    return [page["title"]] + words[:3]


def _software_json_ld() -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": "Omnivaleur",
        "applicationCategory": "BusinessApplication",
        "operatingSystem": "Web",
        "description": "Automatically cross-list and sync listings across Marktplaats, 2dehands, Vinted, eBay, Shopify, WooCommerce and Facebook Marketplace (beta), including background inventory sync.",
        # Google (Software App) eist aggregateRating of review; zelfde Trustpilot-cijfer als de homepage
        "aggregateRating": {"@type": "AggregateRating", "ratingValue": "4.1", "bestRating": "5",
                            "worstRating": "1", "reviewCount": "5"},
        "offers": {"@type": "Offer", "price": "9.99", "priceCurrency": "EUR"},  # Google eist price; vanaf-prijs (Light)
        "featureList": [
            "Automatic cross-listing to multiple platforms",
            "Background sync of sold items",
            "Bulk import of existing listings",
        ],
    }


def link_index(db) -> dict[str, dict]:
    """Alle gepubliceerde blogpaden met hun taal en de pagina in de andere taal."""
    rijen = (db.table("content_pages").select("language,pillar,slug,intent_key,translation_of,title")
             .eq("status", "published").execute().data) or []
    pad = {r["intent_key"]: _url_path(r.get("language", "en"), r["pillar"], r["slug"]) for r in rijen}
    nl_van = {r["translation_of"]: r["intent_key"] for r in rijen if r.get("translation_of")}
    index = {}
    for r in rijen:
        tegen = r.get("translation_of") or nl_van.get(r["intent_key"])
        index[pad[r["intent_key"]]] = {"lang": r.get("language", "en"), "tegenhanger": pad.get(tegen),
                                       "titel": r.get("title")}
    return index


def _inkorten(tekst: str, maximum: int) -> str:
    """Op een heel woord afbreken zodat het in de databasekolom past. Een te
    lange Nederlandse omschrijving brak op 19-12-2026 de hele blogrun."""
    tekst = (tekst or "").strip()
    if len(tekst) <= maximum:
        return tekst
    return tekst[: maximum + 1].rsplit(" ", 1)[0][:maximum].rstrip(" ,;:|-–—")


def _save_page_row(
    db,
    *,
    region: str,
    pillar: str,
    slug: str,
    keyword: str,
    language: str,
    translation_of: str | None,
    generated: dict,
    research: dict | None,
) -> dict:
    """Shared save logic for both the primary (English) row and its Dutch translation."""
    intent_key = f"{region}:{pillar}:{slug}"

    # Alleen pagina's in de eigen taal als linkdoel (zie linking.herschrijf_taallinks).
    existing = (db.table("content_pages").select("region,pillar,slug,language,title,primary_keyword")
                .eq("status", "published").eq("language", language).neq("intent_key", intent_key)
                .limit(200).execute().data) or []
    candidates = [
        {
            "intent_key": f'{p["region"]}:{p["pillar"]}:{p["slug"]}',
            "title": p["title"],
            "url_path": _url_path(p.get("language", "en"), p["pillar"], p["slug"]),
            "link_terms": _link_terms_for(p),
        }
        for p in existing
    ]
    # De belangrijkste pagina's eerst: klikken uit Search Console plus bezoeken en
    # aanmeldingen uit Analytics. Tot 03-12-2026 alleen Search Console, en dat
    # rechtstreeks, wat in de dagelijkse GitHub-taak (geen sleutels) altijd leeg was.
    belang = belang_per_pad()
    candidates.sort(key=lambda c: belang.get(c["url_path"], 0), reverse=True)
    candidates += STATIC_LINK_CANDIDATES
    body_with_links, linked_intents = apply_internal_links(generated["body_html"], candidates, intent_key)
    index = link_index(db)
    # De eigen pagina staat er bij een nieuw artikel nog niet in; een link naar
    # zichzelf is geen taalfout.
    index.setdefault(_url_path(language, pillar, slug), {"lang": language, "tegenhanger": None})
    body_with_links, omgezet, weg = herschrijf_taallinks(body_with_links, language, index)
    body_with_links = link_een_tool(herschrijf_toollinks(body_with_links, language), language)
    if omgezet or weg:
        logger.info(f"Taallinks in {intent_key}: {omgezet} omgezet, {weg} weggehaald")

    existing_row = db.table("content_pages").select("id,featured_image_url,published_at").eq("intent_key", intent_key).execute().data
    featured_image_url = existing_row[0].get("featured_image_url") if existing_row else None

    # Elke pagina krijgt een eigen hero-/deelafbeelding. Voorheen had 24 van de 25
    # pagina's helemaal geen og:image (leeg blok bij delen) en toonde de pagina
    # zelf bij iedereen hetzelfde kleurvlak. Een handmatig gezette afbeelding via
    # /api/content/set-image blijft leidend — die overschrijven we nooit.
    if not featured_image_url or "/assets/blog/hero/" in (featured_image_url or ""):
        hero = generate_hero(slug, generated["h1"], pillar, keyword)
        if hero:
            featured_image_url = f"{SITE_URL}{hero}"

    now_iso = datetime.now(timezone.utc).isoformat()
    # datePublished mag bij een herschrijving NIET meeschuiven: dat maakt van elk
    # ververst artikel een "nieuw" artikel, en Google ziet dan een pagina die
    # steeds opnieuw zogenaamd net gepubliceerd is. Alleen dateModified beweegt.
    published_iso = (existing_row[0].get("published_at") if existing_row else None) or now_iso
    canonical = f"{SITE_URL}{_url_path(language, pillar, slug)}"
    article_json_ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": generated["h1"],
        "description": generated["meta_description"],
        "image": featured_image_url or f"{SITE_URL}/logo.png",
        "author": {
            "@type": "Person",
            "name": "Daniel de Koning",
            "jobTitle": "Founder, Omnivaleur",
            "url": SITE_URL,
            "knowsAbout": ["cross-listing", "reselling", "Marktplaats", "Vinted", "eBay", "Etsy", "Shopify", "WooCommerce"],
        },
        "publisher": {
            "@type": "Organization",
            # Vast id + sameAs: hiermee is de uitgever van elk artikel dezelfde
            # entiteit als de organisatie op de homepage, inclusief haar profielen.
            # Zonder die koppeling ziet een zoekmachine per pagina een naamloos
            # bedrijfje dat toevallig ook Omnivaleur heet.
            "@id": f"{SITE_URL}/#organization",
            "name": "Omnivaleur",
            "url": SITE_URL,
            "logo": {"@type": "ImageObject", "url": f"{SITE_URL}/logo.png"},
            "sameAs": _merk_profielen(),
        },
        "mainEntityOfPage": {"@type": "WebPage", "@id": canonical},
        "inLanguage": language,
        # wordCount is een echte schema.org-eigenschap (signaal van diepgang), en
        # tegelijk de reden dat de blog-index de body_html niet meer hoeft op te
        # halen om de leestijd te tonen — dat scheelde 0,57 MB Supabase-verkeer
        # per bezoek aan /blog.
        "wordCount": _word_count(generated["body_html"]),
        "datePublished": published_iso,
        "dateModified": now_iso,
    }

    row = {
        "pillar": pillar,
        "region": region,
        "slug": slug,
        "language": language,
        "translation_of": translation_of,
        "primary_keyword": keyword,
        "title": _inkorten(generated["title"], 70),
        "meta_description": _inkorten(generated["meta_description"], 160),
        "h1": generated["h1"],
        "quick_answer": generated["quick_answer"],
        "takeaways": generated.get("takeaways") or [],
        "body_html": body_with_links,
        "faq": generated["faq"],
        "featured_image_url": featured_image_url,
        "software_application_json_ld": _software_json_ld(),
        "article_json_ld": article_json_ld,
        "related_slugs": linked_intents,
        "status": "published",
    }
    if research is not None:
        row["competitor_research"] = research

    if existing_row:
        db.table("content_pages").update(row).eq("id", existing_row[0]["id"]).execute()
        logger.info(f"Bestaande pagina bijgewerkt (cannibalisatie voorkomen): {intent_key}")
        action = "updated"
    else:
        row["published_at"] = now_iso
        db.table("content_pages").insert(row).execute()
        logger.info(f"Nieuwe pagina aangemaakt: {intent_key}")
        action = "created"

    url_path = _url_path(language, pillar, slug)
    submit_url(url_path)

    # `row` meegeven zodat de kwaliteitscontrole de pagina toetst zoals hij
    # daadwerkelijk is opgeslagen — mét interne links en hero. Die twee worden
    # hier pas toegevoegd, dus toetsen op het ruwe generatorresultaat zou altijd
    # onterecht "geen hero" en "te weinig interne links" melden.
    return {"success": True, "action": action, "url_path": url_path, "linked": linked_intents, "intent_key": intent_key, "row": row}


_TERUG_STOPWOORDEN = {
    "to", "on", "the", "a", "an", "and", "for", "how", "in", "of", "vs", "with", "your",
    "reselling", "automation", "crosslisting", "selling", "sell", "guide", "2026", "best",
    "naar", "op", "de", "het", "een", "en", "voor", "hoe", "je", "van", "met", "verkopen",
    # Te algemeen om een verwant artikel aan te herkennen.
    "vintage", "used", "second", "hand", "tools", "platforms", "crosslisten", "tweedehands",
}
_TERUG_ANKER = {"en": "Related guide", "nl": "Lees ook"}


def _kernwoorden(tekst: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9à-ÿ]+", (tekst or "").lower())
            if w not in _TERUG_STOPWOORDEN and len(w) > 2}


def link_back(db, *, language: str, url_path: str, title: str, keyword: str,
              max_sources: int = 3, dry_run: bool = False, rijen: list[dict] | None = None) -> list[str]:
    """
    Zet een link NAAR een nieuwe pagina in hooguit drie oudere pagina's in
    dezelfde taal die het meest op haar lijken. Tot 25-09-2026 linkten nieuwe
    artikelen alleen naar oude, nooit andersom: 88 van de 131 pagina's kregen
    van geen enkel ander artikel een link, en de links stapelden zich op bij de
    eerste artikelen (106 naar één vergelijking).

    De link komt als los slotregeltje achteraan de body, met string-splicing
    (nooit via BeautifulSoup opnieuw opschrijven, zie kennisbank). Idempotent:
    een pagina die al naar `url_path` linkt, wordt overgeslagen.
    """
    kern = _kernwoorden(keyword + " " + title)
    if rijen is None:
        rijen = (db.table("content_pages").select("id,slug,pillar,language,primary_keyword,title,body_html")
                 .eq("status", "published").eq("language", language).execute().data) or []
    else:
        # Meegegeven door het inhaalscript: één keer lezen in plaats van per pagina.
        rijen = [r for r in rijen if r.get("language", "en") == language]
    scores = []
    for r in rijen:
        pad = _url_path(r.get("language", "en"), r["pillar"], r["slug"])
        body = r.get("body_html") or ""
        if pad == url_path or f'href="{url_path}"' in body or f'{SITE_URL}{url_path}"' in body:
            continue
        overlap = len(kern & _kernwoorden((r.get("primary_keyword") or "") + " " + (r.get("title") or "")))
        if overlap:
            scores.append((overlap, body.count('class="related-read"') == 0, r))
    # Meeste overlap eerst; bij gelijke stand een pagina die nog geen slotlink heeft.
    scores.sort(key=lambda t: (t[0], t[1]), reverse=True)
    gelinkt = []
    for _, _, r in scores[:max_sources]:
        regel = (f'\n<p class="related-read"><strong>{_TERUG_ANKER.get(language, "Related guide")}:</strong> '
                 f'<a href="{url_path}">{html.escape(title)}</a></p>')
        if not dry_run:
            db.table("content_pages").update({"body_html": (r["body_html"] or "") + regel}).eq("id", r["id"]).execute()
        r["body_html"] = (r["body_html"] or "") + regel
        gelinkt.append(r["slug"])
    return gelinkt


async def run_pipeline(
    keyword: str,
    region: str,
    pillar: str,
    slug: str,
    nl_slug: str | None = None,
    refresh_context: dict | None = None,
    fmt: str | None = None,
) -> dict:
    """
    `fmt` is de soort artikel uit keyword_planner.FORMATS (howto, money_rules, …);
    leeg voor oudere wachtrij-items en herschrijvingen.

    `refresh_context` is alleen gezet wanneer de evaluator een bestaande, slecht
    presterende pagina laat herschrijven (backend/content/evaluator.py). De slug
    blijft dan gelijk, dus `_save_page_row` werkt de bestaande rij bij en de URL
    verandert niet — er komt geen concurrerend duplicaat bij.
    """
    db = get_db()

    logger.info(f"Research voor '{keyword}' ({region})")
    research = research_competitors(keyword, region)

    logger.info(f"Content genereren (Engels) voor '{keyword}'")
    # Alleen Engelse pagina's: dit artikel is Engels. Met beide talen door elkaar
    # linkte de generator naar Nederlandse pagina's midden in Engelse tekst.
    # De 80 belangrijkste (Search Console en Analytics), niet 80 willekeurige: tot
    # 03-12-2026 kreeg de schrijver de eerste 80 rijen uit de database.
    existing_for_prompt_rows = (await naast_de_lus(lambda: db.table("content_pages").select("title,language,pillar,slug").eq("status", "published").eq("language", "en").limit(500).execute())).data or []
    existing_for_prompt = [{"title": p["title"], "url_path": _url_path(p.get("language", "en"), p["pillar"], p["slug"])} for p in existing_for_prompt_rows]
    belang = await naast_de_lus(belang_per_pad)
    existing_for_prompt.sort(key=lambda p: belang.get(p["url_path"], 0), reverse=True)
    existing_for_prompt = existing_for_prompt[:80]

    generated = generate_page_content(keyword, region, pillar, slug, research, existing_for_prompt, refresh_context, fmt)
    if not generated:
        return {"success": False, "error": "content generation failed"}
    kapot = _afgekapt(generated)
    if kapot:
        logger.error(f"'{keyword}' is afgekapt en wordt NIET gepubliceerd: {'; '.join(kapot)}")
        return {"success": False, "error": f"afgekapte tekst: {'; '.join(kapot)}"}
    generated["body_html"] = inject_article_screenshots(
        generated["body_html"], pillar, keyword, generated["h1"], slug, language="en"
    )
    generated["body_html"] = inject_platform_images(
        generated["body_html"], keyword, language="en", title=generated["h1"]
    )
    generated["body_html"] = inject_infographics(generated["body_html"], language="en")
    generated["body_html"] = inject_cards(generated["body_html"], generated["title"], language="en")

    result = _save_page_row(
        db, region=region, pillar=pillar, slug=slug, keyword=keyword,
        language="en", translation_of=None, generated=generated, research=research,
    )

    # Toetsen ná het opslaan, tegen de rij zoals hij live gaat staan.
    schema_warnings = validate_page(result.get("row") or generated)
    if schema_warnings:
        logger.warning(f"Publicatienorm niet volledig gehaald voor '{keyword}': {'; '.join(schema_warnings)}")

    if needs_dutch_translation(keyword, region):
        nl_path = publish_dutch_companion(
            db, region=region, pillar=pillar, keyword=keyword,
            db_nl_slug=f"{nl_slug or slug}-nl", source=generated,
            source_intent_key=result["intent_key"], inject_media=True,
        )
        if nl_path:
            # No reverse pointer needed on the English row — content.py looks up the
            # NL companion by querying translation_of = <this row's intent_key>.
            result["nl_translation"] = nl_path

    # Oudere pagina's laten terugverwijzen, alleen bij een nieuw artikel (bij een
    # herschrijving bestaan die links al).
    if result.get("action") == "created":
        try:
            terug = link_back(db, language="en", url_path=result["url_path"],
                              title=generated["title"], keyword=keyword)
            nl = result.get("nl_translation")
            if nl:
                nl_rij = (db.table("content_pages").select("title,primary_keyword")
                          .eq("translation_of", result["intent_key"]).limit(1).execute().data) or []
                if nl_rij:
                    terug += link_back(db, language="nl", url_path=nl, title=nl_rij[0]["title"],
                                       keyword=keyword + " " + (nl_rij[0].get("primary_keyword") or ""))
            logger.info(f"Terugverwijzingen naar '{keyword}': {terug}")
        except Exception as e:
            logger.error(f"Terugverwijzen mislukt (niet-blokkerend): {e}")

    try:
        notify_published(keyword, result["url_path"], result["action"], schema_warnings)
    except Exception as e:
        logger.error(f"Publicatie-melding mislukt (niet-blokkerend): {e}")

    return result


def publish_dutch_companion(
    db,
    *,
    region: str,
    pillar: str,
    keyword: str,
    db_nl_slug: str,
    source: dict,
    source_intent_key: str,
    inject_media: bool,
) -> str | None:
    """Vertaalt één Engels artikel naar het Nederlands en publiceert het.

    Twee pogingen: de vertaling faalde in de praktijk vooral doordat het antwoord
    halverwege afbrak, en dat is bij een tweede poging meestal over. Lukt het dan
    nog niet, dan pakt de dagelijkse inhaalronde (`translate_missing_pages`) het
    artikel later alsnog op — vroeger bleef het voorgoed zonder NL-versie.

    `inject_media` staat alleen aan bij een vers gegenereerd artikel; bij de
    inhaalronde zitten de beelden al in de opgeslagen tekst en zou opnieuw
    injecteren ze dubbel zetten.
    """
    translated = None
    source = {**source, "body_html": strip_cards(source.get("body_html") or "")}
    for poging in (1, 2):
        kandidaat = translate_to_dutch(source)
        if kandidaat and _afgekapt(kandidaat):
            logger.error(f"NL-vertaling van '{keyword}' is afgekapt (poging {poging})")
            kandidaat = None
        if kandidaat:
            translated = kandidaat
            break

    if not translated:
        logger.warning(f"NL-vertaling mislukt voor '{keyword}' — Engelse pagina blijft voorlopig zonder companion")
        return None

    if inject_media:
        translated["body_html"] = inject_article_screenshots(
            translated["body_html"], pillar, keyword, translated["h1"], db_nl_slug, language="nl"
        )
        translated["body_html"] = inject_platform_images(
            translated["body_html"], keyword, language="nl", title=translated["h1"]
        )
        translated["body_html"] = inject_infographics(translated["body_html"], language="nl")
    translated["body_html"] = inject_cards(translated["body_html"], translated.get("title") or "", language="nl")

    nl_result = _save_page_row(
        db, region=region, pillar=pillar, slug=db_nl_slug, keyword=keyword,
        language="nl", translation_of=source_intent_key, generated=translated, research=None,
    )
    return nl_result["url_path"]


def translate_missing_pages(limit: int = 3) -> dict:
    """Inhaalronde: Engelse artikelen zonder Nederlandse tweeling alsnog vertalen.

    Elke mislukte vertaling liet tot nu toe een gat achter dat nooit meer werd
    gedicht. Deze ronde loopt dagelijks en pakt de oudste gaten eerst; `limit`
    houdt het aantal Claude-aanroepen per ronde in de hand.
    """
    db = get_db()
    rows = (
        db.table("content_pages")
        .select("*")
        .eq("status", "published")
        .eq("language", "en")
        .is_("translation_of", "null")
        .order("published_at", desc=False)
        .execute()
        .data
        or []
    )
    vertaald = (
        db.table("content_pages")
        .select("translation_of")
        .eq("status", "published")
        .eq("language", "nl")
        .execute()
        .data
        or []
    )
    heeft_nl = {r["translation_of"] for r in vertaald if r.get("translation_of")}

    ontbreekt = [r for r in rows if f'{r["region"]}:{r["pillar"]}:{r["slug"]}' not in heeft_nl]
    logger.info(f"NL-inhaalronde: {len(ontbreekt)} Engelse pagina's zonder vertaling")

    gedaan: list[str] = []
    for row in ontbreekt[:limit]:
        intent_key = f'{row["region"]}:{row["pillar"]}:{row["slug"]}'
        try:
            path = publish_dutch_companion(
                db,
                region=row["region"],
                pillar=row["pillar"],
                keyword=row.get("primary_keyword") or row["slug"],
                db_nl_slug=f'{row["slug"]}-nl',
                source=row,
                source_intent_key=intent_key,
                inject_media=False,
            )
        except Exception as e:
            logger.error(f"NL-inhaalronde mislukt voor {intent_key}: {e}")
            continue
        if path:
            gedaan.append(path)

    return {"ontbrak": len(ontbreekt), "vertaald": gedaan}
