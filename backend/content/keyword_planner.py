"""
Autonomous keyword expansion — runs whenever scripts/content_keywords.json
has no pending items left, so the daily publish cron never runs dry. Claude
proposes new topic ideas, grounded in Omnivaleur's actual supported platforms
(never invents unsupported ones), and avoids duplicating any keyword/slug
already in the queue.

Variatie wordt sinds 25-09-2026 in code afgedwongen, niet aan het model
overgelaten. De oude prompt kende drie soorten (platformcombinatie, niche,
vergelijking) en gaf "{niche} selling automation" als voorbeeld; vanaf augustus
waren 34 van de 36 artikelen "X reselling automation", waaronder drie keer
boeken en drie keer meubels. Concurrenten (crosslist.com, vendoo, nifty, zipsale,
selleraider) schrijven vooral praktische gidsen: kosten, verzenden, prijzen,
"is X legit", "how to increase sales on Vinted". Daarom:
- `FORMATS` beschrijft zes soorten artikelen; elke aanvulling vraagt een vaste mix;
- de titels van de concurrentenblogs gaan als inspiratie mee in de prompt;
- zoekvragen uit Search Console waarop we half zichtbaar zijn gaan mee;
- `_intent_fingerprint` vangt synoniemen (used/vintage/second hand, meervoud).
"""
import json
import logging
import re
from datetime import date, timedelta

import anthropic

from backend.config import settings
from backend.services import google_ads
from backend.services import search_console

ZOEKDATA_URL = "https://omnivaleur.com/api/content/zoekdata"

logger = logging.getLogger(__name__)

# Keyword planning is simple structured output — Haiku is plenty and much cheaper.
MODEL = "claude-haiku-4-5-20251001"

# The only platforms Omnivaleur actually supports — keeps suggestions grounded,
# never invents a "Wallapop" or "Facebook Marketplace" combo we can't back up.
PLATFORMS = ["Marktplaats", "2dehands", "Vinted", "eBay", "Etsy", "Shopify", "WooCommerce"]
NL_PLATFORM_TERMS = ("marktplaats", "2dehands")

# Real competing cross-listing tools — used only for honest comparison pages.
# Uit Daniels lijst "Crosslisting Concurrenten" (25-09-2026) plus de al
# gepubliceerde vergelijkingen. Never invent a competitor name outside this list.
COMPETITORS = [
    "Vendoo", "List Perfectly", "Crosslist", "Flyp", "SellRaze", "Nifty",
    "Resylr", "Zeedrop", "Evriwhere", "Zipsale", "Fluf", "Foxtail",
    "Ruit.es", "Zenlister", "OneShop", "Export Your Store", "Crosslee",
    "Relistly",
]

# Soort artikel → (pijler in de database, beschrijving voor het model).
# De pijler bepaalt alleen de map in de URL; B heet op /blog "Verkopersgidsen".
FORMATS = {
    "howto": ("B", "Practical platform guide a seller searches for, e.g. \"how to sell faster on Vinted\", \"Marktplaats fees explained\", \"how to ship a parcel via 2dehands\", \"best time to post on Vinted\", \"how to photograph clothes for Vinted\". One platform, one concrete task or question."),
    "money_rules": ("B", "Money, law and rules for sellers in the Netherlands and Belgium, e.g. \"DAC7 Vinted reporting\", \"do I pay tax when selling on Marktplaats\", \"when does reselling become a business (KvK)\", \"return rights on second-hand sales\". Factual, EU/NL/BE-specific."),
    "strategy": ("B", "Reseller business strategy not tied to one niche, e.g. \"how to price second-hand items\", \"where to source stock to resell\", \"how to avoid selling the same item twice\", \"relisting vs bumping\", \"how many listings do you need\"."),
    "combo": ("A", "Platform-to-platform crosslisting, e.g. \"vinted to ebay crosslisting\". Only pairs of the supported platforms."),
    "competitor": ("C", "Honest comparison \"Omnivaleur vs {competitor}\" or \"best {competitor} alternative\", against one competitor from the allowed list only."),
    "niche": ("B", "Niche/audience page, e.g. \"sneaker reselling automation\". Use sparingly: many already exist."),
}
_PILLAR_DEFAULT_FORMAT = {"A": "combo", "C": "competitor", "B": "niche"}


def _slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    text = re.sub(r"\s+", "-", text)
    return re.sub(r"-+", "-", text).strip("-")


# Woorden die niets aan de zoekintentie toevoegen maar wél een tweede URL
# opleveren voor dezelfde vraag. "omnivaleur-vs-list-perfectly" en
# "omnivaleur-vs-list-perfectly-comparison-2026" gingen zo allebei live en
# vochten om exact dezelfde zoekopdracht.
_FILLER_SLUG_WORDS = {
    "comparison", "compare", "vergelijking", "guide", "gids", "review",
    "crosslisting", "crosslisten", "cross", "listing", "automation", "tool",
    "tools", "platforms", "platform", "best", "beste", "full", "complete",
    "2024", "2025", "2026", "2027",
    # Synoniemen voor "tweedehands": used-book, second-hand-book en vintage-books
    # gingen alle drie live (augustus/september 2026). Idem voor meubels.
    "used", "vintage", "second", "hand", "secondhand", "preowned", "pre", "owned",
    "antique", "retro", "reselling", "resale", "selling", "reseller",
    # Vraagwoorden: "Omnivaleur vs Vendoo: which crosslisting tool is better"
    # werd op 25-09-2026 opnieuw voorgesteld naast het bestaande omnivaleur-vs-vendoo.
    "how", "to", "from", "which", "is", "better", "the", "a", "an", "for", "on",
    "in", "of", "do", "i", "you", "your", "vs", "and", "with", "can", "what",
    # "how-to-create-a-bundle-on-ebay" (19-11) en "how-to-bundle-items-on-ebay"
    # (02-12-2026) gingen allebei live: werkwoorden en "item" zeggen niets over
    # de vraag.
    "create", "make", "item", "set", "up", "get", "use",
}


def _stam(woord: str) -> str:
    """Meervoud weg, zodat 'books' en 'book' dezelfde vingerafdruk geven."""
    if len(woord) > 4 and woord.endswith("ies"):
        return woord[:-3] + "y"
    if len(woord) > 4 and woord.endswith("s") and not woord.endswith("ss"):
        return woord[:-1]
    return woord


def _intent_fingerprint(slug: str) -> str:
    """
    De betekenisdragende kern van een slug, als vergelijkingssleutel. Twee slugs
    met dezelfde vingerafdruk beantwoorden dezelfde vraag en mogen niet allebei
    bestaan — welke van de twee formuleringen het model toevallig koos, maakt
    voor de zoeker niets uit.
    """
    # Eerst de stam, dan pas filteren: "resellers" werd vóór 03-12-2026 eerst
    # getoetst (geen vulwoord) en daarna tot "reseller" gestamd, waardoor
    # "omnivaleur-vs-flyp-...-for-resellers" naast "omnivaleur-vs-flyp-crosslisting"
    # live ging.
    words = sorted({_stam(w) for w in slug.split("-") if w} - _FILLER_SLUG_WORDS - {""})
    return "-".join(words)


def _concurrent_in(slug: str) -> str | None:
    """De concurrent uit COMPETITORS die als hele woorden in de slug staat."""
    woorden = slug.split("-")
    for naam in COMPETITORS:
        n = _slugify(naam).split("-")
        if any(woorden[i:i + len(n)] == n for i in range(len(woorden) - len(n) + 1)):
            return naam
    return None


def _concurrent_al_behandeld(slug: str, existing_slugs: list[str]) -> bool:
    """Eén vergelijkingspagina per concurrent is genoeg. Op 03-12-2026 stond Flyp
    er drie keer: best-flyp-alternative, omnivaleur-vs-flyp-crosslisting en
    omnivaleur-vs-flyp-which-crosslisting-tool-is-better-for-resellers."""
    naam = _concurrent_in(slug)
    return bool(naam) and any(_concurrent_in(s) == naam for s in existing_slugs)


def _is_duplicate_intent(slug: str, existing_slugs: list[str]) -> bool:
    fingerprint = _intent_fingerprint(slug)
    return any(fingerprint == _intent_fingerprint(s) for s in existing_slugs)


def _zoekdata() -> dict:
    """
    Search Console-cijfers: rechtstreeks als de sleutels hier staan (Railway),
    anders via de server met het dashboardtoken (de dagelijkse GitHub-taak).
    Tot 25-09-2026 had die taak geen van beide en kreeg de prompt elke dag
    "no Search Console data". Faalt zacht: lege lijsten.
    """
    if search_console.is_configured():
        eind = date.today() - timedelta(days=3)
        return {
            "pages": search_console.get_top_pages(days=90, row_limit=300),
            "queries": search_console.query_window(
                ["query"], (eind - timedelta(days=90)).isoformat(), eind.isoformat(), row_limit=500),
            "ga4_pages": ga4_landingspaginas(),
        }
    if settings.analytics_dashboard_token:
        try:
            import httpx
            r = httpx.get(ZOEKDATA_URL, params={"token": settings.analytics_dashboard_token}, timeout=60)
            r.raise_for_status()
            return r.json()
        except Exception as e:
            logger.error(f"Zoekdata van de server niet opgehaald: {e}")
            print(f"  Zoekdata van de server niet opgehaald: {type(e).__name__}")
    return {"pages": [], "queries": [], "ga4_pages": []}


def ga4_landingspaginas(days: int = 90, limit: int = 60) -> list[dict]:
    """
    Google Analytics: waar bezoekers binnenkomen, met aanmeldingen erbij (03-12-2026).
    Search Console zegt waar Google ons toont, Analytics wat bezoekers daarna doen:
    een pagina die aanmeldingen of toolgebruik oplevert is een onderwerp om op
    voort te bouwen, ook als hij weinig klikken uit Google haalt. Faalt zacht.
    """
    try:
        from backend.services import ga4
        if not ga4.is_configured():
            return []
        eind = date.today() - timedelta(days=1)
        rijen = ga4._run(["landingPage"], ["sessions", "engagementRate", "keyEvents:sign_up"],
                         (eind - timedelta(days=days)).isoformat(), eind.isoformat(), limit=limit)
    except Exception as e:
        logger.error(f"GA4-landingspagina's niet opgehaald: {e}")
        return []
    return [{"page": r.get("landingPage") or "", "sessions": int(r.get("sessions") or 0),
             "engagement": float(r.get("engagementRate") or 0),
             "signups": int(float(r.get("keyEvents:sign_up") or 0))}
            for r in rijen if (r.get("landingPage") or "").startswith("/")]


def _volume_block(data: dict, aantal: int = 25) -> str:
    """Gemeten zoekvolume (Google Keyword Planner en Bing) bij de zoekvragen
    waar Google ons het vaakst toont."""
    from backend.services import bing
    vragen = sorted(data.get("queries") or [], key=lambda q: -q.get("impressions", 0))[:aantal]
    woorden = [w for w in (q.get("query") or (q.get("keys") or [""])[0] for q in vragen) if w]
    google = google_ads.zoekvolumes(woorden, ("nl", "be"))
    regels = []
    for w in woorden:
        delen = []
        if google.get(w):
            delen.append(f"{google[w]} Google searches per month (NL+BE)")
        b = bing.zoekvolume(w) if bing.sleutel() else None
        if b:
            delen.append(f"{b} Bing searches per month (NL)")
        if delen:
            regels.append(f"- {w}: " + ", ".join(delen))
    print(f"  Zoekvolume: Google bij {sum(1 for w in woorden if google.get(w))}, "
          f"totaal bij {len(regels)} van {len(woorden)} zoekvragen")
    return "\n".join(regels) or "(no search volume data available)"


def _performance_block(data: dict) -> str:
    """Real GSC performance data on already-published pages, if configured — biases new
    suggestions toward topics that are actually getting impressions/clicks."""
    top_pages = sorted(data.get("pages") or [], key=lambda p: -p.get("clicks", 0))[:10]
    if not top_pages:
        return "(no Search Console data available)"
    return "\n".join(
        f"- {p['url']}: {p['clicks']} clicks, {p['impressions']} impressions, avg position {p['position']:.1f}"
        for p in top_pages
    )


def _query_block(data: dict) -> str:
    """Zoekvragen waarop Google ons al toont maar niet bovenaan: bewezen vraag
    waar we nog geen goed antwoord op hebben. Dit is het sterkste signaal voor
    een nieuw onderwerp, sterker dan wat al klikken krijgt."""
    rijen = data.get("queries") or []
    kansen = [r for r in rijen if r.get("impressions", 0) >= 5 and r.get("position", 0) > 8]
    kansen.sort(key=lambda r: -r["impressions"])
    if not kansen:
        return "(no Search Console query data available)"
    return "\n".join(
        f"- \"{r['keys'][0]}\": {r['impressions']} impressions, position {r['position']:.1f}"
        for r in kansen[:25]
    )


def _ga4_block(data: dict) -> str:
    """Pagina's die echte bezoekers en aanmeldingen opleveren (Google Analytics)."""
    rijen = sorted(data.get("ga4_pages") or [], key=lambda r: (-r.get("signups", 0), -r.get("sessions", 0)))
    rijen = [r for r in rijen if r.get("sessions", 0) >= 3][:20]
    if not rijen:
        return "(no Google Analytics data available)"
    return "\n".join(
        f"- {r['page']}: {r['sessions']} sessions, {r.get('signups', 0)} sign-ups, "
        f"{r.get('engagement', 0):.0%} engaged" for r in rijen
    )


def _tools_block() -> str:
    """Onze gratis tools (backend/tools_data.py): een artikel dat een vraag behandelt
    die een tool beantwoordt, stuurt de lezer naar die tool."""
    from backend.tools_data import TOOLS, tool_pad
    return "\n".join(f"- {t['en']['naam']} ({tool_pad(t, 'en')}): {t['en']['kort']}" for t in TOOLS)


def _recent_formats(published: list[dict], n: int = 12) -> list[str]:
    return [p.get("format") or _PILLAR_DEFAULT_FORMAT.get(p.get("pillar", "B"), "niche")
            for p in published[-n:]]


def plan_mix(published: list[dict]) -> list[str]:
    """
    De vaste mix voor één aanvulling (zes artikelen = zes dagen), in de volgorde
    waarin ze verschijnen, zodat nooit twee dezelfde soorten na elkaar komen.
    Het zesde plekje wisselt tussen platformcombinatie en niche, naar wat de
    laatste twaalf artikelen het minst hadden; een niche alleen als er in de
    laatste vijf geen zat.
    """
    recent = _recent_formats(published)
    laatste_vijf = recent[-5:]
    zesde = "niche" if (recent.count("niche") < recent.count("combo") and "niche" not in laatste_vijf) else "combo"
    return ["howto", "competitor", "money_rules", "howto", "strategy", zesde]


def _build_prompt(existing_keywords: list[str], mix: list[str], competitor_titles: list[str],
                  data: dict | None = None) -> str:
    data = data or {}
    existing_block = "\n".join(f"- {k}" for k in existing_keywords) or "(none yet)"
    formats_block = "\n".join(f"- {f}: {FORMATS[f][1]}" for f in dict.fromkeys(mix))
    mix_block = ", ".join(f"{mix.count(f)}x {f}" for f in dict.fromkeys(mix))
    titles_block = "\n".join(f"- {t}" for t in competitor_titles[:80]) or "(not available)"
    return f"""You are an SEO content strategist for Omnivaleur, a SaaS for second-hand sellers in the Netherlands and Belgium that cross-lists items across exactly these platforms: {', '.join(PLATFORMS)}. Never propose a topic about any other marketplace (no Poshmark, Mercari, Depop, Whatnot, Facebook Marketplace).

Propose exactly {len(mix)} new article ideas with this mix: {mix_block}. The article types:
{formats_block}

Allowed competitors for comparison articles (never invent another): {', '.join(COMPETITORS)}.

WHAT COMPETING CROSSLISTING TOOLS PUBLISH ON THEIR BLOGS (recent titles). These show what resellers search for. Adapt the best ideas to OUR platforms and the Dutch/Belgian market; never copy a title, never pick a US-only platform:
{titles_block}

SEARCH QUERIES WHERE GOOGLE ALREADY SHOWS US BUT NOT AT THE TOP (last 90 days). Proven demand: prefer topics that answer these directly:
{_query_block(data)}

MEASURED SEARCH VOLUME (Google Keyword Planner and Bing Webmaster data; prefer topics people really search for):
{_volume_block(data)}

OUR BEST-PERFORMING PAGES IN GOOGLE SEARCH (Search Console, last 90 days):
{_performance_block(data)}

PAGES WHERE VISITORS ARRIVE AND SIGN UP (Google Analytics, last 90 days; tool pages live under /tools). Topics close to pages that bring sign-ups or tool users are worth more than topics that only bring clicks:
{_ga4_block(data)}

OUR FREE TOOLS. Prefer article ideas where one of these tools genuinely helps the reader (the article will link to it), and never propose an article that only repeats what a tool page already does:
{_tools_block()}

ALREADY COVERED (do not repeat these or close variants; "used", "vintage" and "second-hand" versions of the same niche count as the same topic):
{existing_block}

Keywords must be what a real person types into Google: short, natural, in English. For every idea also give the natural Dutch search phrase a Dutch or Belgian seller would type for the same question (every article also gets a Dutch version).

Return ONLY a JSON array, no prose, no markdown fences, in this exact shape:
[
  {{"format": "howto", "keyword": "natural English search phrase", "nl_keyword": "natural Dutch search phrase"}},
  ...
]
"""


def suggest_keywords(
    existing_keywords: list[str],
    existing_slugs: list[str] | None = None,
    published: list[dict] | None = None,
) -> list[dict]:
    from backend.content.research import competitor_blog_topics

    mix = plan_mix(published or [])
    data = _zoekdata()
    # print, geen logger.info: dat niveau verschijnt niet in de Actions-log, en tot
    # 03-12-2026 was daardoor nergens te zien of de planner echt data kreeg.
    # Alleen aantallen: de repo en dus het logboek zijn openbaar.
    print(f"  Zoekdata: {len(data.get('pages') or [])} pagina's en {len(data.get('queries') or [])} "
          f"zoekvragen uit Search Console, {len(data.get('ga4_pages') or [])} landingspagina's uit Analytics")
    prompt = _build_prompt(existing_keywords, mix, competitor_blog_topics(), data)

    try:
        # Sinds 23-09-2026 eerst Gemini, dan Claude (backend/services/taalmodel.py).
        from backend.services import taalmodel
        raw = taalmodel.vraag(prompt, max_tokens=2000, claude_model=MODEL,
                              tijdslimiet=120.0, wat="trefwoordplanner")
        raw = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        ideas = json.loads(raw)
    except Exception as e:
        logger.error(f"Keyword-suggestie mislukt: {e}")
        return []

    # Gemeten volume bepaalt wie eerst een plek in de mix krijgt. Geen drempel:
    # lange zinnen meet Google vaak als 0 en die leveren toch bezoekers op.
    volumes = google_ads.zoekvolumes(
        [w for i in ideas for w in (i.get("keyword"), i.get("nl_keyword")) if w], ("nl", "be"))
    ideas.sort(key=lambda i: -((volumes.get(i.get("keyword")) or 0) + (volumes.get(i.get("nl_keyword")) or 0)))

    known_slugs = list(existing_slugs or []) + [_slugify(k) for k in existing_keywords]
    # Het model houdt zich niet altijd aan de mix; per soort nooit meer dan gevraagd.
    ruimte = {f: mix.count(f) for f in mix}

    queue_items = []
    for idea in ideas:
        keyword = idea.get("keyword", "").strip()
        fmt = idea.get("format")
        if not keyword or fmt not in FORMATS:
            continue
        if ruimte.get(fmt, 0) <= 0:
            logger.info(f"Keyword overgeslagen (soort {fmt} is al vol in deze ronde): {keyword}")
            continue
        slug = _slugify(keyword)
        if _is_duplicate_intent(slug, known_slugs):
            print(f"  Overgeslagen (bestaande pagina beantwoordt dezelfde vraag): {keyword}")
            continue
        # Alleen bij vergelijkingen: "how to crosslist from WooCommerce" bevat ook
        # het woord van de concurrent Crosslist.
        if fmt == "competitor" and _concurrent_al_behandeld(slug, known_slugs):
            print(f"  Overgeslagen (deze concurrent heeft al een vergelijkingspagina): {keyword}")
            continue
        known_slugs.append(slug)
        ruimte[fmt] -= 1
        item = {
            "keyword": keyword,
            "region": "nl",
            "pillar": FORMATS[fmt][0],
            "format": fmt,
            "slug": slug,
            "status": "pending",
        }
        if idea.get("nl_keyword"):
            item["nl_slug"] = _slugify(idea["nl_keyword"])
        queue_items.append(item)
    # In de volgorde van de mix, zodat de soorten elkaar dag na dag afwisselen.
    volgorde = {f: i for i, f in enumerate(dict.fromkeys(mix))}
    queue_items.sort(key=lambda it: volgorde.get(it["format"], 99))
    return _afwisselen(queue_items)


def _afwisselen(items: list[dict]) -> list[dict]:
    """Zet de ideeën zo neer dat twee opeenvolgende nooit dezelfde soort zijn,
    als dat kan."""
    uit: list[dict] = []
    rest = list(items)
    while rest:
        keuze = next((i for i in rest if not uit or i["format"] != uit[-1]["format"]), rest[0])
        uit.append(keuze)
        rest.remove(keuze)
    return uit
