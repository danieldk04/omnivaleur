from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import ConfigDict

_ENV_FILE = Path(__file__).parent.parent / ".env"


class Settings(BaseSettings):
    # extra='ignore': de lokale .env draagt ook sleutels voor losse scripts
    # (IMAP_HOST, MAIL_USER, MAIL_PASS voor het postvak). Met de standaard
    # 'forbid' weigerde elke import van deze module te starten zodra zo'n
    # sleutel erin stond, en lagen alle lokale routines stil (03-10-2026).
    model_config = ConfigDict(env_file=str(_ENV_FILE), env_file_encoding='utf-8',
                              extra='ignore')

    supabase_url: str = ""
    supabase_key: str = ""
    # Alleen voor onderhoudsscripts. Verwijderen uit Storage mag niet met de
    # anon-sleutel: Supabase antwoordt dan 200 met een lege lijst in plaats van
    # een fout, dus zonder deze sleutel lijkt opruimen te lukken terwijl er niets
    # gebeurt. Leeg laten is prima; dan valt alles terug op supabase_key.
    supabase_service_key: str = ""

    marktplaats_client_id: str = ""
    marktplaats_client_secret: str = ""
    marktplaats_redirect_uri: str = "http://localhost:8000/api/platforms/marktplaats/callback"

    shopify_store: str = ""
    shopify_client_id: str = ""
    shopify_client_secret: str = ""
    # write_inventory/read_locations back the stock-of-1 correction: without them a
    # product whose inventory_quantity the create call ignored stays at 0 and shows
    # as sold out. Already-connected stores keep their old scopes until they reconnect.
    shopify_scopes: str = "read_products,write_products,write_inventory,read_locations,read_publications,write_publications"
    shopify_redirect_uri: str = "https://omnivaleur.com/shopify-callback.html"

    # Etsy Personal Access (goedgekeurd 25-11-2026). Keystring = de publieke API-sleutel
    # (x-api-key en client_id), secret alleen voor het ondertekenen van de state.
    etsy_api_keystring: str = ""
    etsy_shared_secret: str = ""
    # Etsy blijft alleen voor de eigenaar tot Daniel het openzet (25-11-2026: pas als
    # het "1000% zeker" werkt). Zet ETSY_OPEN_VOOR_ULTRA=1 om Ultra-klanten en wie
    # 5 betalende vrienden heeft toe te laten.
    etsy_open_voor_ultra: bool = False
    # Testverkopers die Etsy eerder mogen (komma-gescheiden e-mailadressen), los van
    # het plan. 26-11-2026: Mieneke (voordeelsieraden.nl) test als eerste echte verkoper.
    etsy_testgebruikers: str = "info@voordeelsieraden.nl"
    etsy_redirect_uri: str = "https://omnivaleur.com/api/platforms/etsy/callback"

    ebay_app_id: str = ""
    ebay_cert_id: str = ""
    ebay_redirect_uri: str = "Daniel_de_Konin-Danielde-crossl-hnjbpa"
    ebay_marketplace_id: str = "EBAY_NL"
    ebay_sandbox: bool = False
    ebay_default_category_id: str = ""
    ebay_verification_token: str = ""
    ebay_webhook_url: str = "https://omnivaleur.com/api/webhooks/ebay"
    # eBay Inventory API requires a merchant (warehouse) location so it can derive
    # the item's ship-from country. Set your real postcode; country defaults to NL.
    ebay_location_country: str = "NL"
    ebay_location_postal_code: str = ""
    ebay_location_city: str = ""

    anthropic_api_key: str = ""
    # Eén Google-sleutel voor alles wat Gemini doet: de featured images van
    # content_pages (backend/content/images.py) en sinds 19-09-2026 het vangnet
    # voor het vertalen (backend/services/gemini_vertaling.py). Is hij leeg, dan
    # bestaat dat vangnet niet en wacht een advertentie bij een lege
    # Anthropic-rekening gewoon, precies zoals daarvoor.
    google_api_key: str = ""
    # Azure Translator (gratis laag F0, 2 miljoen tekens per maand) vertaalt vóór
    # de taalmodellen; zie backend/services/azure_vertaling.py. Leeg = uit.
    azure_translator_key: str = ""
    # West Europe nam op 02-11-2026 geen nieuwe klanten aan; de resource
    # omnivaleur-vertaler staat in Sweden Central.
    azure_translator_region: str = "swedencentral"

    # Cloudflare R2 — de opslag voor advertentiefoto's. Supabase Storage gaf
    # 1 GB en rekende ook nog verkeer; R2 geeft 10 GB en verkeer is gratis.
    # Zijn deze leeg, dan valt alles automatisch terug op Supabase Storage,
    # precies zoals het daarvoor werkte. Dat is de terugweg als R2 hapert.
    r2_account_id: str = ""
    r2_access_key_id: str = ""
    r2_secret_access_key: str = ""
    r2_bucket: str = "omnivaleur-photos"
    # Eigen domein, nooit het r2.dev-adres: dat knijpt Cloudflare af en het mag
    # niet in productie gebruikt worden.
    r2_public_base_url: str = "https://img.omnivaleur.com"

    cloudinary_cloud_name: str = ""
    cloudinary_api_key: str = ""
    cloudinary_api_secret: str = ""

    stripe_secret_key: str = ""
    # Koppeling met de losse Revaleur-webshop (revaleur/docs/koppeling.md): alleen dit geheim en het
    # gebruikers-id van Revaleur als klant van Omnivaleur. Geen Revaleur-database, -Stripe of -mail hier.
    revaleur_koppeling_geheim: str = ""
    revaleur_api_url: str = ""   # bv. https://api-production-a52c044e.up.railway.app ; leeg = geen melding aan Revaleur
    revaleur_user_id: str = "3bfbed2c-e8a7-4b28-8870-f3581d48afc5"
    stripe_publishable_key: str = ""
    stripe_webhook_secret: str = ""
    stripe_price_id: str = ""
    # Omnivaleur Light (EUR 9,99 inclusief btw, tot 20 actieve artikelen). Leeg =
    # Light staat uit: geen keuze op de betaalpagina en geen limiet voor iemand.
    stripe_price_id_light: str = ""
    # Nieuwe plannen per 01-01-2027 (besluit Daniel 09-11-2026). Leeg = bestaat nog niet.
    stripe_price_id_plus: str = ""
    stripe_price_id_ultra: str = ""
    stripe_price_id_light_jaar: str = ""
    stripe_price_id_pro_jaar: str = ""
    stripe_price_id_plus_jaar: str = ""
    stripe_price_id_ultra_jaar: str = ""
    # Grenzen per plan (250 / 1.500 artikelen). UIT = alleen Light heeft een grens.
    nieuwe_plannen_aan: bool = False
    # Uitnodigactie (besluit Daniel 09-11-2026): korting per betalende vriend en twee
    # gratis maanden tot 01-01-2027. Staat standaard UIT: pas aan na bewijs in
    # Stripe-testmodus en een controle van de eerste echte ronde.
    referral_korting_aan: bool = False
    # Het maandelijkse klassement, de niveaus en de Founding Circle (besluit Daniel
    # 09-11-2026). Staat standaard UIT, los van de korting.
    klassement_aan: bool = False
    # Het AI-pakket (bulkopdracht in gewone taal, zoekslimme titels, beschrijving per
    # kanaal; 20-11-2026). Standaard UIT: zonder deze vlag antwoorden de routes 404
    # en doet geen enkele functie iets. Nooit aanzetten zonder besluit van Daniel.
    ai_pakket_aan: bool = False
    # JouwWeb als bron (04-12-2026, Nikita Bruidsmode): elk uur de winkel lezen, nieuwe
    # artikelen, prijswijzigingen en uitverkocht volgen. Standaard UIT: zonder deze vlag
    # draait de ronde niet. Zie backend/services/jouwweb_sync.py.
    jouwweb_koppeling_aan: bool = False
    # Achtergrond verwijderen (Modal, 20-11-2026): poort en gedeelde sleutel. Leeg = de
    # functie meldt "tijdelijk niet beschikbaar" en er gaat geen foto de deur uit.
    achtergrond_url: str = ""
    achtergrond_sleutel: str = ""
    app_url: str = "https://omnivaleur.com"

    secret_key: str = "change-me"
    polling_interval: int = 300
    owner_email: str = "dkresellacademy@gmail.com"

    # Google Search Console — service account JSON (as a raw JSON string, not a file path)
    # for the content pipeline's keyword prioritization + internal-linking signal.
    # OAuth (not a service account — org policy blocks service-account key creation
    # on this Google Cloud project). Reuses the same OAuth client as Google Ads;
    # only the refresh token differs (separate consent, separate scope).
    gsc_client_id: str = ""
    gsc_client_secret: str = ""
    gsc_refresh_token: str = ""
    gsc_site_url: str = "https://omnivaleur.com"

    # Google Analytics 4 — wekelijks marketingrapport (verkeer + kanaalattributie).
    # Hergebruikt de GSC OAuth-client (gsc_client_id/secret); alleen een apart refresh
    # token met de analytics.readonly-scope + het numerieke property-ID zijn nodig.
    # Leeg = rapport draait door op alleen Search Console + signups.
    ga4_property_id: str = ""
    ga4_refresh_token: str = ""
    # Token dat het /analytics dashboard beschermt (?token=...). Leeg = dashboard uit.
    analytics_dashboard_token: str = ""

    # Apify — wekelijkse scrape van de eigen social-profielen (TikTok/Instagram/
    # YouTube/Pinterest) voor per-post prestaties in het marketingrapport.
    # Leeg = social-sectie blijft leeg / 'niet gekoppeld'. De handles zijn de
    # publieke gebruikersnamen; comma-gescheiden override kan via env.
    apify_token: str = ""
    social_tiktok: str = "omnivaleur"
    social_instagram: str = "omnivaleur"
    social_youtube: str = "@Omnivaleur"
    social_pinterest: str = "Omnivaleur"
    social_threads: str = "omnivaleur"

    # Google Ads API — search-volume check before a keyword enters the content queue.
    # Optional: pipeline runs without volume filtering if these are blank.
    google_ads_developer_token: str = ""
    google_ads_client_id: str = ""
    google_ads_client_secret: str = ""
    google_ads_refresh_token: str = ""
    google_ads_login_customer_id: str = ""

    # E-mail via de HTTP-API van Resend. Railway blokkeert uitgaand SMTP-verkeer
    # (poort 465 en 587 lopen dood in een time-out), dus dit is de weg waarlangs
    # mail het platform überhaupt kan verlaten. Staat de sleutel ingevuld, dan
    # wordt die gebruikt; anders valt alles terug op SMTP.
    # Zet op "1" op precies EEN plek: de server of de Mac, nooit allebei.
    leadgen_tick: str = ""
    resend_api_key: str = ""
    resend_from: str = ""
    # Ondertekengeheim van de Resend-webhook (Resend > Webhooks > Signing Secret,
    # begint met "whsec_"). Zonder dit weigert /api/webhooks/resend elk verzoek:
    # een open webhook laat iedereen nepgebeurtenissen in mail_events schrijven.
    resend_webhook_secret: str = ""
    # Het ontvangstdomein voor doorgestuurde Vinted-verkoopmails, bijvoorbeeld
    # "abc123.resend.app" (Resend > Emails > Receiving > Receiving address). Leeg =
    # de functie staat uit en klanten krijgen geen adres (docs/team-notes.md, 22-11-2026).
    vinted_inbound_domain: str = ""
    # Tot de eerste echte doorgestuurde Vinted-mail gemeten is (DKIM pass) ziet alleen de
    # eigenaar de kaart en het adres. Zet op true om alle klanten het te laten zien.
    vinted_mail_open_voor_klanten: bool = False
    # Waar antwoorden van klanten binnenkomen. Uitgaand heet alles Omnivaleur,
    # maar de postbus die Daniel daadwerkelijk leest is een andere.
    reply_to_email: str = "info@omnivaleur.com"
    # Naam voor de afzender als het ingestelde adres er zelf geen heeft.
    email_from_name: str = "Daniel from Omnivaleur"

    # Best-effort post-publish notification email (non-blocking — publish never waits on this).
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from_email: str = ""


settings = Settings()
