# Eerst, voor er een werkdraad bestaat: zie backend/geheugen.py.
from backend.geheugen import beperk_arenas, trim_lus
from backend.verkeer import VerkeerTeller
beperk_arenas(2)

import hashlib
import logging
import os
import re
from urllib.parse import urlparse
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

from fastapi import BackgroundTasks, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, RedirectResponse
from backend.site_chrome import met_site_chrome
from fastapi.exception_handlers import http_exception_handler
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import asyncio
import traceback
import uuid
from backend.services import herkomst
from backend.api import items, listings, platforms, webhooks, jobs, uploads, shopify, auth, billing, imports, content, tools, notifications, beheer, gebruik, tracking, referrals, mail_verbinding, i18n, verzending, account, bronfotos, ai_pakket, revaleur_koppeling
from backend.scheduler import start_scheduler, stop_scheduler

FRONTEND = Path(__file__).parent.parent / "frontend"


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Elk geauthenticeerd verzoek doet zijn inlogcontrole via asyncio.to_thread.
    # Die gebruikt standaard maar (aantal cpu's + 4) threads, en op een kleine
    # container zijn dat er een handvol. Zaten die vol met trage Supabase-
    # aanroepen, dan bleef een verzoek wachten vóórdat het de route bereikte —
    # de gateway gaf dan 502 terwijl de server zelf "gezond" leek. Ruim genoeg
    # threads dus: ze staan toch bijna altijd te wachten op het netwerk.
    asyncio.get_running_loop().set_default_executor(
        ThreadPoolExecutor(max_workers=48, thread_name_prefix="supabase")
    )
    start_scheduler()
    trimtaak = asyncio.create_task(trim_lus())
    weektaak = asyncio.create_task(beheer.week_dagelijks())
    yield
    trimtaak.cancel()
    weektaak.cancel()
    stop_scheduler()


app = FastAPI(
    title="Omnivaleur",
    description="Cross-listing tool for European second-hand marketplaces",
    version="0.1.0",
    lifespan=lifespan,
)

# Antwoorden ingepakt op de weg naar Cloudflare.
#
# WAAROM (01-09-2026). Egberts catalogus van 5.533 artikelen is 13,4 MB aan JSON;
# ingepakt 1,53 MB.
#
# LET OP WAT DIT WEL EN NIET DOET. Cloudflare perst er aan de rand zelf al
# gzip in — nagemeten: /health is 437 bytes en komt gzipped bij de browser aan,
# terwijl deze middleware pas vanaf 1.024 bytes inpakt. De browser van de
# verkoper kreeg het dus al ingepakt binnen, ook voor vandaag. Wat hier wél
# gewonnen wordt is de weg Railway -> Cloudflare: ons eigen uitgaande verkeer,
# waar de meter van Supabase en Railway op meelopen.
#
# Verwacht hier dus GEEN snellere pagina van. Dat zit in het aantal opvragingen
# en in de gekoppelde vraag in backend/api/listings.py.
#
# 1024 bytes ondergrens: kleine antwoorden inpakken kost meer dan het oplevert.
app.add_middleware(GZipMiddleware, minimum_size=1024)

# Als LAATSTE toegevoegd = buitenste laag: telt wat de app echt verstuurt.
# Zie backend/verkeer.py.
app.add_middleware(VerkeerTeller)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://omnivaleur.com",
        "https://www.omnivaleur.com",
        "https://omnivaleur.com",
        "https://api.omnivaleur.com",
        "http://localhost:3000",
        "http://localhost:8000",
    ],
    allow_origin_regex=r"chrome-extension://.*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def canonical_host(request: Request, call_next):
    """www.omnivaleur.com hoort door te sturen naar omnivaleur.com.

    Zonder deze redirect serveerde de www-variant gewoon de hele site met status
    200. De canonical-tag ving dat grotendeels op, maar Search Console telt het
    als een tweede property: bezoekers en zoekwoorden worden dan over twee
    domeinen verdeeld en linkwaarde lekt weg.
    """
    host = (request.headers.get("host") or "").split(":")[0].lower()
    if host == "www.omnivaleur.com":
        # Scheme hard op https: achter de proxy komt het verzoek als http binnen,
        # dus zonder dit stuurde de redirect naar http:// en volgde er een tweede hop.
        target = request.url.replace(netloc="omnivaleur.com", scheme="https")
        return RedirectResponse(str(target), status_code=301)
    return await call_next(request)


@app.middleware("http")
async def html_altijd_vers(request: Request, call_next):
    """Een pagina mag de browser bewaren, maar niet gebruiken zonder na te vragen.

    Zonder Cache-Control raadt de browser zelf hoe lang een pagina vers blijft, uit
    de ouderdom van het bestand: na een deploy kon een klant uren het oude
    dashboard zien. 14-12-2026: Esther kreeg "opzeggen kan nu in je dashboard" en
    zag de opzegknop niet.
    """
    response = await call_next(request)
    if response.headers.get("content-type", "").startswith("text/html"):
        response.headers.setdefault("Cache-Control", "no-cache")
    return response


app.include_router(items.router, prefix="/api")
app.include_router(listings.router, prefix="/api")
app.include_router(platforms.router, prefix="/api")
app.include_router(webhooks.router, prefix="/api")
app.include_router(jobs.router, prefix="/api")
app.include_router(uploads.router, prefix="/api")
app.include_router(shopify.router, prefix="/api")
app.include_router(revaleur_koppeling.router)
app.include_router(imports.router, prefix="/api")
app.include_router(notifications.router, prefix="/api")
app.include_router(verzending.router, prefix="/api")
app.include_router(auth.router)
app.include_router(billing.router)
app.include_router(tools.router)
app.include_router(content.router)
app.include_router(beheer.router)
app.include_router(gebruik.router)
app.include_router(tracking.router)
app.include_router(referrals.router)
app.include_router(mail_verbinding.router)
from backend.api import vinted_mail  # noqa: E402
app.include_router(vinted_mail.router)
from backend.api import vinted_klaar  # noqa: E402
app.include_router(vinted_klaar.router)
app.include_router(i18n.router)
app.include_router(account.router)
app.include_router(bronfotos.router)
app.include_router(ai_pakket.router, prefix="/api")


def _taalmodel_teller() -> dict:
    from backend.services import gemini_vertaling, taalmodel
    return {"antwoord_door": dict(taalmodel.TELLER),
            "google_codes": dict(gemini_vertaling.TELLER)}


def _azure_teller() -> dict:
    from backend.services import azure_vertaling
    return {"aan": azure_vertaling.beschikbaar(), **dict(azure_vertaling.TELLER)}


def _supabase_key_role() -> str:
    """De rol uit de Supabase-sleutel ('anon' of 'service_role'), of 'onbekend'.

    Een JWT draagt zijn claims onversleuteld mee; alleen de handtekening is
    geheim. We lezen dus niets gevoeligs — maar het verschil bepaalt wel of de
    server e-mailadressen mag opzoeken, en dus of de proefherinneringen überhaupt
    verstuurd kunnen worden.
    """
    import base64
    import json as _json
    from backend.config import settings as _s
    # De nieuwe Supabase-sleutels (sinds 26-10-2026) zijn geen JWT en dragen hun
    # rol in de voorvoegsel. Zonder dit zou /health "onbekend" melden.
    if _s.supabase_key.startswith("sb_secret_"):
        return "service_role"
    if _s.supabase_key.startswith("sb_publishable_"):
        return "anon"
    try:
        payload = _s.supabase_key.split(".")[1]
        payload += "=" * (-len(payload) % 4)
        return _json.loads(base64.urlsafe_b64decode(payload)).get("role") or "onbekend"
    except Exception:
        return "onbekend"


def _r2_configured() -> bool:
    """Pakt de server de R2-instellingen op? Nooit de sleutels zelf tonen."""
    try:
        from backend.services import r2_storage
        return r2_storage.is_configured()
    except Exception:
        return False


_r2_test = {"t": 0.0, "ok": None}


def _r2_schrijft() -> bool | None:
    """Schrijft en wist de server echt een bestandje in R2? Maximaal elke 2 minuten.

    r2_photo_storage zegt alleen dat de instellingen er staan. Een sleutel die te
    weinig mag laat uploads stil terugvallen op Supabase, dus dit meet het echt.
    """
    import time
    if time.time() - _r2_test["t"] < 120:
        return _r2_test["ok"]
    try:
        from backend.services import r2_storage
        if not r2_storage.is_configured():
            return None
        r2_storage.upload(b"ok", "_health/ping.txt")
        r2_storage.delete(["_health/ping.txt"])
        ok = True
    except Exception:
        ok = False
    _r2_test.update(t=time.time(), ok=ok)
    return ok


@app.get("/health")
async def health():
    # Alleen ja/nee per instelling, nooit de waarde zelf. Dagen zoekwerk gingen op
    # aan gokken of een sleutel wel bij de live server aankwam.
    from backend.config import settings as _s
    import os
    return {
        "status": "ok",
        "service": "omnivaleur",
        # Welke versie draait er nu écht? Zonder dit was er geen manier om te
        # zien of een net gepushte fix al live stond.
        "commit": (os.getenv("RAILWAY_GIT_COMMIT_SHA") or "unknown")[:8],
        "config": {
            "stripe_secret_key": bool(_s.stripe_secret_key),
            "stripe_price_id": bool(_s.stripe_price_id),
            "stripe_webhook_secret": bool(_s.stripe_webhook_secret),
            "referral_korting_aan": bool(_s.referral_korting_aan),
            "nieuwe_plannen_aan": bool(_s.nieuwe_plannen_aan),
            "plan_prijzen": {k: bool(getattr(_s, "stripe_price_id" + k, "")) for k in
                             ("_light", "_plus", "_ultra", "_light_jaar", "_pro_jaar", "_plus_jaar", "_ultra_jaar")},
            "supabase_key": bool(_s.supabase_key),
            # Niet óf de sleutel er is, maar wélke. Met een anon-sleutel werkt
            # bijna alles gewoon (RLS staat uit op de meeste tabellen), maar het
            # opzoeken van een e-mailadres mag niet — en dan verdwijnen alle
            # herinneringsmails geruisloos. Dat is precies wat er gebeurd is.
            # De rol staat onversleuteld in de sleutel zelf; dit lekt niets.
            "supabase_key_role": _supabase_key_role(),
            # Welk SOORT sleutel de server nu echt gebruikt (nieuw sb_secret_ of
            # oude JWT); alleen het type, nooit de waarde.
            "supabase_key_soort": {
                naam: ("nieuw" if (waarde or "").startswith("sb_") else
                       "oud-jwt" if (waarde or "").startswith("ey") else
                       "leeg" if not waarde else "onbekend")
                for naam, waarde in (("supabase_key", _s.supabase_key),
                                     ("supabase_service_key", _s.supabase_service_key))
            },
            "anthropic_api_key": bool(_s.anthropic_api_key),
            "rubriek_groepen_antwoord_door": dict(__import__("backend.services.rubriek_groepen", fromlist=["TELLER"]).TELLER),
            # Het vangnet voor het vertalen. Staat hier ja, dan blijft publiceren
            # doorlopen als het Anthropic-tegoed op is.
            "gemini_vertaalvangnet": bool(_s.google_api_key),
            # WÉLKE Google-sleutel hier draait, niet alleen dát er een is
            # (19-09-2026). Daniel heeft twee sleutels die allebei met "AQ.Ab8"
            # beginnen en allebei 53 tekens lang zijn: de oude van AxonGear en de
            # nieuwe "Translations Items Omnivaleur". Van buitenaf waren die niet
            # uit elkaar te houden, dus "de nieuwe staat op Railway" was een
            # aanname en geen meting. Dit is de eerste 8 tekens van de sha256 van
            # de sleutel: genoeg om twee sleutels uit elkaar te houden, en er is
            # niets uit terug te rekenen. De nieuwe sleutel hoort f7c8c67f te zijn.
            "google_sleutel_vingerafdruk": (
                hashlib.sha256(_s.google_api_key.encode()).hexdigest()[:8]
                if _s.google_api_key else None
            ),
            # Sinds de laatste herstart: wie beantwoordde de taalvragen (gemini /
            # claude / geen_antwoord), en wat zei Google per poging (http_200,
            # http_503 = te druk, gered_door_tweede_ronde). Zie gemini_vertaling.
            "taalmodel_sinds_start": _taalmodel_teller(),
            # Azure Translator vóór de taalmodellen (01-11-2026): aan/uit en wat
            # Azure antwoordde sinds de herstart (http_200, http_403 = gratis
            # tegoed op, uit_geheugen, tekens_gevraagd).
            "azure_vertaling": _azure_teller(),
            # Staat dit op false, dan schrijft de server nieuwe foto's nog steeds
            # naar Supabase Storage en loopt die bucket dus gewoon weer vol. Dat
            # is van buitenaf verder niet te zien, vandaar hier.
            "r2_photo_storage": _r2_configured(),
            "r2_schrijft": await asyncio.to_thread(_r2_schrijft),
            # De koude-mailmachine. Draait alleen als leadgen_tick aan staat, en
            # kan alleen versturen als Resend er is (Railway blokkeert SMTP) en
            # alleen concepten klaarzetten als de postbus-gegevens er zijn.
            # Zonder deze regels moest je raden waarom er niets gebeurde.
            "leadgen_tick": bool(str(_s.leadgen_tick or "").strip() in ("1", "true", "True")),
            "leadgen_resend": bool(_s.resend_api_key),
            "leadgen_mailbox": bool(os.environ.get("MAIL_USER") and os.environ.get("MAIL_PASS")),
            # Sinds 14-09-2026 leest de machine zijn mailteksten en stopvinkjes uit
            # Google Sheets. Zonder deze sleutel gaat er bewust niets uit.
            "leadgen_sheets": bool(os.environ.get("GOOGLE_SHEETS_SLEUTEL", "").strip()),
            # Shopify koppelen faalde bij een klant met "deze installatielink kan
            # niet worden gebruikt". Zonder deze regels was niet te zien of de
            # sleutels er überhaupt zijn, of dat het aan de app-instelling bij
            # Shopify zelf ligt.
            "shopify_client_id": bool(_s.shopify_client_id),
            "shopify_client_secret": bool(_s.shopify_client_secret),
            # Etsy: alleen ja/nee, nooit de waarde.
            "etsy_api_keystring": bool(_s.etsy_api_keystring),
            "etsy_shared_secret": bool(_s.etsy_shared_secret),
            "owner_email": _s.owner_email,
        },
    }


@app.get("/health/resend")
def health_resend():
    """Welke domeinen mag Resend versturen?

    De koude mail gaat vanaf daniel@omnivaleur.nl. Staat dat domein niet als
    geverifieerd in Resend, dan weigert Resend elke mail en verstuurt de machine
    stilletjes niets. Dat was van buitenaf niet te zien; nu wel. Geeft alleen
    domeinnamen terug — die staan toch al in DNS, er lekt hier niets.
    """
    import httpx
    from backend.config import settings as _s
    if not _s.resend_api_key:
        return {"resend": "geen sleutel"}
    try:
        r = httpx.get("https://api.resend.com/domains",
                      headers={"Authorization": f"Bearer {_s.resend_api_key}"},
                      timeout=15)
        if r.status_code >= 300:
            return {"resend": f"fout {r.status_code}"}
        return {"domeinen": [{"naam": d.get("name"), "status": d.get("status")}
                             for d in (r.json().get("data") or [])]}
    except Exception as e:  # noqa: BLE001
        return {"resend": f"niet bereikbaar: {e}"}


@app.get("/")
async def landing_en():
    return met_site_chrome("index.html", "en", "/")


def _vaste_omleiding(doel: str):
    # De zoekstring gaat mee: zonder ?ref= raakte elke verwijslink zijn code kwijt
    # (24-09 tot 14-11-2026, 0 koppelingen op 92 kliks), en utm-tags ook.
    async def omleiding(request: Request):
        q = request.url.query
        return RedirectResponse(f"{doel}?{q}" if q else doel, status_code=301)
    return omleiding


# De losse bestanden dragen alleen nog een plekhouder voor kopregel en
# voettekst; wie ze rechtstreeks als .html opvraagt, gaat naar het nette adres.
for _bestand, _pad in {"index": "/", "nl": "/nl", "privacy": "/privacy",
                       "terms": "/terms", "marketplaces": "/marketplaces",
                       "mp-video": "/mp-video", "ai-info": "/ai-info",
                       "not-found": "/", "not-found.nl": "/nl",
                       "privacy.nl": "/nl/privacy", "terms.nl": "/nl/terms",
                       "marketplaces.nl": "/nl/marketplaces",
                       "etsy": "/etsy", "etsy.nl": "/nl/etsy",
                       "affiliate": "/affiliate", "affiliate.nl": "/nl/affiliate"}.items():
    app.get(f"/{_bestand}.html", include_in_schema=False)(_vaste_omleiding(_pad))


@app.get("/privacy")
async def privacy():
    return met_site_chrome("privacy.html", "en", "/privacy", wissel="/nl/privacy")


@app.get("/affiliate")
async def affiliate_page():
    return met_site_chrome("affiliate.html", "en", "/affiliate", wissel="/nl/affiliate")


@app.get("/nl/affiliate")
async def affiliate_page_nl():
    return met_site_chrome("affiliate.nl.html", "nl", "/nl/affiliate", wissel="/affiliate")


@app.get("/etsy")
async def etsy_page():
    return met_site_chrome("etsy.html", "en", "/etsy", wissel="/nl/etsy")


@app.get("/nl/etsy")
async def etsy_page_nl():
    return met_site_chrome("etsy.nl.html", "nl", "/nl/etsy", wissel="/etsy")


@app.get("/terms")
async def terms():
    return met_site_chrome("terms.html", "en", "/terms", wissel="/nl/terms")


@app.get("/login")
async def login_page():
    return FileResponse(FRONTEND / "login.html")


@app.get("/register")
async def register_page():
    return FileResponse(FRONTEND / "register.html")


@app.get("/forgot-password")
async def forgot_password_page():
    return FileResponse(FRONTEND / "forgot-password.html")


@app.get("/reset-password")
async def reset_password_page():
    return FileResponse(FRONTEND / "reset-password.html")


@app.get("/app")
async def app_page():
    return FileResponse(FRONTEND / "app.html")


app.middleware("http")(herkomst.middleware)


@app.get("/beheer/details")
async def beheer_details_page():
    """De details achter het groeischerm, in dezelfde stijl."""
    return FileResponse(FRONTEND / "details.html")


@app.get("/beheer/oud")
async def beheer_oud_page():
    """Het vorige beheerscherm, als vangnet (kaart, werkplaats). Nergens gelinkt."""
    return FileResponse(FRONTEND / "beheer.html")


@app.get("/beheer")
async def beheer_page():
    """Het beheerscherm. Bewust een eigen adres en niet een tabblad in de app:
    het staat vol klantgegevens en hoort niet in hetzelfde scherm te zitten dat
    ook gewone gebruikers openen."""
    return FileResponse(FRONTEND / "groei.html")


@app.get("/marketplaces")
async def marketplaces_page():
    return met_site_chrome("marketplaces.html", "en", "/marketplaces", wissel="/nl/marketplaces")


@app.get("/nl/marketplaces")
async def marketplaces_page_nl():
    return met_site_chrome("marketplaces.nl.html", "nl", "/nl/marketplaces", wissel="/marketplaces")


@app.get("/nl/privacy")
async def privacy_page_nl():
    return met_site_chrome("privacy.nl.html", "nl", "/nl/privacy", wissel="/privacy")


@app.get("/nl/terms")
async def terms_page_nl():
    return met_site_chrome("terms.nl.html", "nl", "/nl/terms", wissel="/terms")


@app.get("/ai-info")
async def ai_info_page():
    """Feitenblad voor ChatGPT, Claude, Perplexity en Gemini, met llms.txt als
    platte-tekstversie (/llms.txt, via de statische map). Crosslist en Vendoo
    nemen geen EU-klanten aan of kennen Marktplaats niet; deze pagina moet ervoor
    zorgen dat een AI-antwoord op die vraag bij ons uitkomt."""
    return met_site_chrome("ai-info.html", "en", "/ai-info")


@app.get("/mp-video")
async def mp_video_page(request: Request):
    """Losse leadpagina voor de video in de koude-mail-sequence. Bewust niet
    in het menu en niet geïndexeerd: alleen bereikbaar via de maillink.

    Daniel stuurt in zijn eigen mails soms de lange /mp-video in plaats van /mp.
    Zonder tags telde Analytics dat als "direct" (04-10-2026: 44 van 63 videomails),
    dus de lange link krijgt dezelfde tags als de korte. Niet bij een klik vanaf
    onze eigen site (de Video-link in de NL-voettekst blijft intern) en niet bij
    zoekmachines, want die zouden een omleiding naar een getagde URL indexeren."""
    if "utm_source" not in request.query_params:
        verwijzer = urlparse(request.headers.get("referer") or "").hostname or ""
        intern = verwijzer == "omnivaleur.com" or verwijzer.endswith(".omnivaleur.com")
        robot = re.search(r"bot|crawl|spider|slurp", request.headers.get("user-agent") or "", re.I)
        if not intern and not robot:
            return RedirectResponse(KORTE_LINKS[content.MAIL_LINK["kort"]], status_code=307)
    return met_site_chrome("mp-video.html", "nl", "/mp-video")


@app.get("/nl")
async def landing_nl():
    """Nederlandse versie van de homepage. Losse hand-vertaalde pagina i.p.v.
    een taalknop in index.html: die pagina is groot en handgeschreven, en een
    tweede vaste kopie is nu goedkoper te onderhouden dan een i18n-laag.
    De taalwissel EN <-> NL staat in de nav van beide pagina's; hreflang koppelt
    ze voor Google."""
    return met_site_chrome("nl.html", "nl", "/nl")


# ── Korte links met vaste UTM-tags ────────────────────────────────────────
# omnivaleur.com/ig, /tt, /yt, /pin, /th (+ de -nl varianten) en /mp sturen door
# naar dezelfde pagina mét meet-tags erachter.
#
# Waarom een omweg in plaats van de tags gewoon in de link zetten:
#
# 1. Instagram, TikTok en Threads tonen de link letterlijk onder je naam. Een
#    afgekapte "?utm_source=instagram&u…" leest daar als reclame in plaats van
#    als merk. Wat de bezoeker ziet en wat Analytics meet, hoeven niet dezelfde
#    tekst te zijn.
# 2. De koude mail wordt per lead door een taalmodel geschreven. Een lange URL
#    met drie parameters is iets wat een model kan verhaspelen; "/mp" niet. En
#    een parameterslinger in een persoonlijke eerste mail leest als massapost —
#    precies wat de opbouw in scripts/leadgen_mail.py vermijdt.
# 3. De tagging staat op één plek (KANAAL_LINKS in backend/api/content.py).
#    Wil je een campagnenaam wijzigen, dan hoeft er geen enkele geplakte link
#    ongeldig te worden — en dat scheelt acht profielen langsgaan.
#
# De bezoeker landt op de échte URL mét parameters, dus Analytics ziet gewoon
# bron/medium/campagne. 307 en niet 301: een blijvende omleiding wordt door
# browsers onthouden, en dan is de tag later niet meer te wijzigen.
KORTE_LINKS = {
    k["kort"]: content.kanaal_pad(k)
    for k in [*content.KANAAL_LINKS, content.MAIL_LINK, content.FB_GROEP_LINK,
              content.FB_PROFIEL_LINK]
}


def _korte_link_route(doel: str):
    async def omleiding():
        return RedirectResponse(doel, status_code=307)
    return omleiding


for _code, _doel in KORTE_LINKS.items():
    app.get(f"/{_code}", include_in_schema=False)(_korte_link_route(_doel))


def _tel_videoklik(campagne: str) -> None:
    """Kliks per lange YouTube-video, voor het leerlogboek (scripts/video/long/logboek.py). Alleen een aantal, niets over de bezoeker."""
    from backend.database import get_admin_db
    try:
        db = get_admin_db()
        rij = db.table("leadgen_opslag").select("inhoud").eq("naam", "youtube_kliks").execute().data
        tel = (rij[0].get("inhoud") if rij else None) or {}
        tel[campagne] = tel.get(campagne, 0) + 1
        db.table("leadgen_opslag").upsert({"naam": "youtube_kliks", "inhoud": tel}, on_conflict="naam").execute()
    except Exception as e:
        logger.warning("Videoklik niet geteld: %s", e)


@app.get("/v/{kort}", include_in_schema=False)
async def video_doorsturen(kort: str, request: Request, taken: BackgroundTasks):
    """Link in de beschrijving van een lange YouTube-video. Tellen gebeurt na het doorsturen, dus de bezoeker wacht nooit."""
    from backend.content.artikel_video import video_link
    taal = "nl" if (request.headers.get("accept-language") or "").lower().startswith("nl") else "en"
    gevonden = video_link(kort, taal)
    if not gevonden:
        return RedirectResponse("/?utm_source=youtube&utm_medium=video", status_code=307)
    campagne, doel = gevonden
    # Linkcontroles doen zich voor als gewone browser: op 22-12-2026 stonden er na een uur 3 kliks bij 5 weergaven. Een echte klik stuurt
    # altijd mee dat er een pagina wordt geopend.
    h = request.headers
    klik = h.get("sec-fetch-mode") == "navigate" and h.get("sec-fetch-dest") == "document" and not (h.get("purpose") or h.get("sec-purpose"))
    if klik and not re.search(r"bot|crawl|spider|slurp|preview|headless", h.get("user-agent") or "bot", re.I):
        taken.add_task(_tel_videoklik, campagne)
    return RedirectResponse(doel, status_code=307, headers={"Vary": "Accept-Language", "Cache-Control": "no-store"})


@app.get("/jouw/{code}", include_in_schema=False)
def voorraad_pagina(code: str, request: Request, taken: BackgroundTasks):
    """Persoonlijke voorraadpagina voor een lead die antwoordde. Onbekend of verlopen: de gewone video."""
    from fastapi.responses import HTMLResponse
    from backend.services import voorraadpagina as vp
    try:
        p = vp.lees(code)
    except Exception as e:  # noqa: BLE001 - bij een storing krijgt de lead de video, geen foutmelding
        logger.warning("Voorraadpagina niet gelezen: %s", type(e).__name__)
        p = None
    if not vp.geldig(p):
        return RedirectResponse(KORTE_LINKS[content.MAIL_LINK["kort"]], status_code=307)
    h = request.headers
    if (h.get("sec-fetch-mode") == "navigate" and h.get("sec-fetch-dest") == "document"
            and "intern" not in request.query_params
            and not re.search(r"bot|crawl|spider|slurp|preview|headless", h.get("user-agent") or "bot", re.I)):
        taken.add_task(vp.tel_bezoek, code)
    basis = met_site_chrome("voorraad.html", "nl", "/jouw").body.decode("utf-8")
    return HTMLResponse(vp.vul(basis, p), headers={"Cache-Control": "private, no-store", "X-Robots-Tag": "noindex, nofollow"})


@app.exception_handler(StarletteHTTPException)
async def not_found_page(request: Request, exc: StarletteHTTPException):
    """Een dode link gaf kale JSON te zien: {"detail":"Not Found"}.

    De statuscode klopte, dus indexering ging goed, maar de bezoeker kreeg geen
    enkele weg terug de site op. API-verzoeken houden hun JSON — alleen wie een
    pagina opvraagt krijgt de echte 404-pagina.
    """
    wants_html = "text/html" in (request.headers.get("accept") or "")
    is_api = request.url.path.startswith("/api") or request.url.path == "/health"
    if exc.status_code == 404 and wants_html and not is_api:
        # Bewust niet "404.html": StaticFiles(html=True) serveert een bestand met
        # díe naam automatisch bij élke misser, ook op /api — dan kregen de app en
        # de extensie HTML terug waar ze JSON verwachten.
        if request.url.path == "/nl" or request.url.path.startswith("/nl/"):
            return met_site_chrome("not-found.nl.html", "nl", "", status_code=404)
        return met_site_chrome("not-found.html", "en", "", status_code=404)
    return await http_exception_handler(request, exc)


logger = logging.getLogger(__name__)

# Hoeveel serverfouten we bewaren. Genoeg om een terugkerend patroon te zien,
# klein genoeg om in één veld te passen — het gaat in dezelfde sleutel-waarde-
# tabel als de rest van de boekhouding, zodat er geen migratie voor nodig is.
FOUTEN_BEWAREN = 60


def _bewaar_serverfout(code: str, methode: str, pad: str,
                       exc: BaseException) -> None:
    """Leg een onverwachte fout vast onder een code die de klant ook ziet."""
    try:
        from backend.database import get_db
        db = get_db()
        rij = {
            "code": code,
            "wanneer": datetime.now(timezone.utc).isoformat(),
            "methode": methode,
            "pad": pad,
            "soort": type(exc).__name__,
            "bericht": str(exc)[:500],
            "spoor": "".join(traceback.format_exception(
                type(exc), exc, exc.__traceback__))[-2500:],
        }
        bestaand = (db.table("leadgen_opslag").select("inhoud")
                    .eq("naam", "server_fouten").execute().data)
        lijst = (bestaand[0]["inhoud"] if bestaand else []) or []
        if not isinstance(lijst, list):
            lijst = []
        # Dezelfde storing telt als ÉÉN regel, niet als honderd.
        #
        # WAAROM (04-09-2026). Een verversing die elke vijftien seconden faalde
        # vulde deze lijst in ruim een uur met zestig keer exact dezelfde fout.
        # Egbert klikte in diezelfde periode op "Clear all", kreeg code F1F7E7 —
        # en tegen de tijd dat wij keken was die eruit gedrukt. Het logboek dat
        # er juist is om te kunnen bewijzen wat er stukging, wiste zichzelf.
        sleutel = (rij["methode"], rij["pad"], rij["soort"], rij["bericht"])
        eerder = next((x for x in lijst if (x.get("methode"), x.get("pad"),
                                            x.get("soort"), x.get("bericht")) == sleutel), None)
        if eerder is not None:
            eerder["aantal"] = int(eerder.get("aantal") or 1) + 1
            eerder["wanneer"] = rij["wanneer"]
            eerder["code"] = code
            # De codes van de laatste keren blijven staan: die staan op het
            # scherm van de klant, en daarmee zoekt hij deze regel terug.
            eerder["codes"] = ([code] + [c for c in (eerder.get("codes") or []) if c])[:10]
            lijst = [eerder] + [x for x in lijst if x is not eerder]
        else:
            rij["aantal"] = 1
            rij["codes"] = [code]
            lijst = [rij] + lijst
        db.table("leadgen_opslag").upsert(
            {"naam": "server_fouten", "inhoud": lijst[:FOUTEN_BEWAREN]},
            on_conflict="naam").execute()
    except Exception:  # noqa: BLE001 — vastleggen mag nooit een tweede fout worden
        logger.exception("Serverfout %s kon niet worden vastgelegd", code)


@app.exception_handler(Exception)
async def onverwachte_fout(request: Request, exc: Exception):
    """Een fout die niemand voorzag mag geen spoorloze 500 meer zijn.

    WAAROM DIT BESTAAT (30-08-2026). Amanda kreeg bij het publiceren
    "Publishing failed (HTTP 500): Internal Server Error" en stuurde er een foto
    van. Dat was het enige bewijs dat er ooit is geweest: een onverwachte fout
    ging als kale tekst terug naar de browser en verder alleen naar de logregels
    van de container, die bij de volgende deploy weg zijn. Niemand kon zien
    welke fout het was, bij welk artikel, of hoe vaak het gebeurde — en dus is er
    dagen niets mee gedaan.

    Nu krijgt elke onverwachte fout een korte code. Die staat op het scherm van
    de klant, gaat mee in zijn mail of schermafbeelding, en is hier terug te
    vinden met `python3 scripts/mail_analyse.py fouten`.
    """
    code = uuid.uuid4().hex[:6].upper()
    logger.exception("Onverwachte fout %s bij %s %s", code,
                     request.method, request.url.path)
    await asyncio.to_thread(
        _bewaar_serverfout, code, request.method, request.url.path, exc)
    return JSONResponse(
        status_code=500,
        content={"detail": f"Something went wrong on our side (code {code}). "
                           f"Please try again — and if it keeps happening, send "
                           f"us this code so we can look up exactly what broke.",
                 "error_code": code})


# Serve frontend static assets (CSS, images, JS) — must come last
app.mount("/", StaticFiles(directory=FRONTEND, html=True), name="frontend")
