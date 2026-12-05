# Revaleur-herbouw: overdracht aan de andere developer (27-11-2026)

Lees eerst `revaleur/README.md` (scheiding met Omnivaleur) en dit bestand. Er staan GEEN geheimen in dit bestand of in git.

## Doel en harde eisen (Daniel)
revaleur.com (nu Shopify, €28 per maand) wordt een eigen webshop met bijna nul vaste kosten. UX en UI minstens gelijk aan nu, nooit
extra onderhoud voor Daniel, alles tweetalig (EN en NL), alles binnen gratis limieten waar mogelijk, en Revaleur staat helemaal los
van Omnivaleur (eigen database, Stripe, mail, server). Opdrachtteksten: `revaleur/docs/revaleur-ontwerp.md`, `docs/opdracht-revaleur-herbouw.md`.

## Architectuur
```
Revaleur-Supabase (producten, collecties, artikelen, reserveringen, bestellingen)
   -> catalogus_uit_db.py -> bouw.py -> statische site (614 pagina's, EN+NL)  -> Cloudflare Pages (project "revaleur")
Foto's: Cloudflare R2 bucket "revaleur-fotos" (openbaar via r2.dev)
Winkelmand (localStorage) -> POST /api/revaleur/checkout (FastAPI op Railway) -> Stripe Checkout -> webhook
   -> bestelling opslaan, product op verkocht, Omnivaleur melden (sku), bevestigingsmail (Resend), site opnieuw bouwen (deploy hook)
Omnivaleur <-> Revaleur: alleen ondertekende berichten op artikelnummer (sku), zie koppeling.md
```

## Waar staat wat (geen geheimen)
| Onderdeel | Waarde |
|---|---|
| Code | repo `danieldk04/omnivaleur`, map `revaleur/`, alles op main |
| Testsite | https://revaleur.pages.dev (Cloudflare Pages, project `revaleur`, directe upload, geen Git) |
| API | https://api-production-a52c044e.up.railway.app (Railway-project `revaleur-api`, service `api`, project-id d6e4d445-9b0d-4dcb-8f47-9b4ecbe0bfbb) |
| Database | Supabase-project `pwptworlzhgcombgearz` (https://pwptworlzhgcombgearz.supabase.co), regio Frankfurt, schema in `revaleur/sql/schema.sql` (gedraaid, incl. publiek-lezen-policies) |
| Foto's | R2-bucket `revaleur-fotos`, openbaar adres https://pub-62b872fcfc544e398968b5274d2ee45a.r2.dev |
| Cloudflare | account a6c88fb3157aa10166303cc79b163723, DNS-zone revaleur.com (nog niet actief, 28 records overgenomen, geen proxy) |
| Stripe | sandbox-account `acct_1UfIBePetYvl0Q7t` ("Revaleur sandbox", NL), webhook-endpoint op de API aangemaakt; LIVE nog niet |
| Resend | domein revaleur.com geverifieerd (Ierland), afzender `Daniel van Revaleur <info@revaleur.com>`, testmail in inbox |
| Omnivaleur-kant | `backend/api/revaleur_koppeling.py`, variabelen `REVALEUR_KOPPELING_GEHEIM` en `REVALEUR_API_URL` staan op Omnivaleurs Railway (gecontroleerd 27-11) |
| Geplande controle | taak `trig_01FhHKbakKDjyn1HujLWzAmn` (28-11 10:00 Amsterdam): controleert of de domeinoverdracht klaar is |

**Geheimen** (Supabase secret key, Stripe sandbox-sleutel, Cloudflare-token en R2-sleutels, Railway-token, Resend-sleutel, koppelingsgeheim)
stonden alleen in `~/.revaleur/env` in de cloudsessie (die verdwijnt) en als variabelen op de Railway-dienst. Ze hebben in een chat gestaan:
**draai ze allemaal om** (Supabase, Cloudflare, R2, Railway, Resend, Stripe, koppelingsgeheim aan beide kanten) zodra de site live is.
Nieuwe sleutels via de dashboards van Daniel; zet ze nooit in git. Variabelen van de API: `REVALEUR_SUPABASE_URL`, `REVALEUR_SUPABASE_SERVICE_KEY`,
`REVALEUR_STRIPE_SECRET_KEY`, `REVALEUR_STRIPE_WEBHOOK_SECRET`, `REVALEUR_RESEND_API_KEY`, `REVALEUR_MAIL_VAN`, `REVALEUR_KOPPELING_GEHEIM`,
`REVALEUR_SITE_URL`, `REVALEUR_EXTRA_ORIGINS`, optioneel `REVALEUR_DEPLOY_HOOK`.

## Wat klaar en getest is
- Inventaris (`revaleur-inventaris.md`), ontwerp, wettelijk (`revaleur-wettelijk.md`, met open punten), deploy-gids (`deploy.md`), koppeling (`koppeling.md`).
- Catalogus: 250 producten (2 verkocht), 18 collecties, 30 blogartikelen in de Revaleur-database. 8 dubbele artikelnummers zijn samengevoegd op de HOOGSTE prijs, met 301's (`site/omleidingen.json`). `sku` is dus NIET uniek in de database; een verkoop of afmelding geldt voor alle advertenties met dezelfde sku.
- Site: 614 pagina's, zelfde URL's als Shopify (alle 423 oude URL's getest, 0 fouten), zoeken, filteren, winkelmand, beleid en voorwaarden in NL, Google Merchant-feed (`/feeds/google-merchant.xml`, 248 items), sitemap, robots, bedrijfsgegevens in de voet (KvK 86792423, btw NL004117227B97).
- Foto's: alle 2130 in R2, juiste bestandstypes (43 waren PNG; het script `fotos_naar_r2.py` bepaalt het type nu uit de bytes). Nieuwe producten: draai `python3 -m revaleur.site.fotos_naar_r2`.
- Afrekenen (sandbox): Stripe Checkout met iDEAL en kaart, alleen euro (Adaptive Pricing uit), reservering per artikel 30 min, 409 bij "net verkocht" en bij prijsverschil, automatische factuur met "Bijzondere regeling - gebruikte goederen" en GEEN Stripe Tax (margeregeling), webhook idempotent, bestelling, verkocht, mail, melding aan Omnivaleur. Getest met een echte sandbox-sessie en met een ondertekende betaalmelding naar de live API. Een betaling met testkaart op Stripe's eigen pagina is NIET gedaan.
- Tests: `python3 -m pytest revaleur/tests tests/test_revaleur_koppeling.py -q` (16 groen). De rest van de Omnivaleur-suite heeft 91 rode tests die al voor mijn werk rood waren (ontbrekende pakketten in de cloudomgeving); op een volledige machine opnieuw meten.
- Mail: DNS-records toegevoegd in Shopify-DNS (resend._domainkey, rsend, send), testmail vanaf info@revaleur.com kwam in de inbox.
- Domein: registrar is Tucows via Shopify, verloopt 05-06-2027. Daniel heeft de overdracht naar Cloudflare gestart (Shopify meldt "transfer in progress"; kan tot 5 dagen duren). Cloudflare-zone bevat alle bestaande records (Shopify, Hostinger-mail, Shopify-mail, Resend, verificatie), allemaal ZONDER proxy.

## Open, in volgorde
1. **Domeinoverdracht afronden** (loopt). Controleer: NS van revaleur.com = savanna.ns.cloudflare.com en wilson.ns.cloudflare.com, registrar Cloudflare, zone actief. Mail (Hostinger) en Shopify-site moeten daarna blijven werken: controleer MX en een Shopify-pagina.
2. **Deploy hook / Git-koppeling.** Het Pages-project is aangemaakt met directe upload en kan geen deploy hook hebben. Maak het project Git-gekoppeld (Cloudflare Pages, Connect to Git, repo `danieldk04/omnivaleur`, branch main; instellingen in `deploy.md`) OF laat de API zelf na een verkoop bouwen en uploaden. Zet daarna `REVALEUR_DEPLOY_HOOK` op Railway. Tot die tijd blijft een verkocht artikel zichtbaar; de checkout vangt het af.
3. **Stripe live.** Daniel rondt de bedrijfsverificatie af. Daarna: live secret key en een live webhook (events: checkout.session.completed, async_payment_succeeded, async_payment_failed, expired) naar `<api>/api/revaleur/stripe-webhook`; zet de live waarden op Railway. Controleer in het dashboard dat iDEAL aan staat (en PayPal/Klarna als Shopify die ook had; de FAQ noemt ze).
4. **Echte proefbestelling van €1** (Daniel betaalt, later terugbetalen): volledige keten controleren: betaling, bestelling in `bestellingen` (`omnivaleur_gemeld_op` gevuld), artikel op verkocht, factuur met margeregeling-tekst, mail, en dat het artikel op de andere kanalen is afgemeld. Gebruik een testartikel dat je daarna terugzet (`producten.status` beschikbaar, bestelling verwijderen).
5. **Verzendlabels:** Sendcloud of MyParcel (de goedkoopste die bij Daniels werkwijze past), trackingmail. Nog niets gebouwd.
6. **Factuur als pdf/mail met doorlopend factuurnummer** en margeregeling-tekst is nu alleen de Stripe-factuur; bevestig met de boekhouder (`revaleur-wettelijk.md`: margeregeling-methode, 7 jaar bewaren, herroepingsformulier toevoegen).
7. **Omzetten (alleen na stap 4):** DNS van revaleur.com (nu in de Cloudflare-zone) naar de Pages-site: vervang de A/AAAA/www-records van Shopify door een Pages-koppeling (Custom domain in het Pages-project), laat MX, SPF, DKIM en Resend-records staan. Zet `REVALEUR_SITE_URL` op https://revaleur.com en `API` in `site/bouw.py` bij voorkeur op een eigen adres (`api.revaleur.com` als Custom Domain op Railway). Bouw en upload opnieuw. Houd Shopify 30 dagen aan als vangnet en zeg het pas daarna op (Daniel). Voordat Shopify stopt: controleer dat het domein niet meer van Shopify afhangt.
8. **Zoekmachines en advertenties:** Search Console (sitemap indienen, dekking bekijken), Merchant Center met de feed, Meta-catalogus (zelfde feed) en pixel (alleen met toestemmingsbanner, nu geen cookies).
9. **Sitecheck:** `docs/routines/revaleur-sitecheck.md` is al herschreven voor de nieuwe site; draai hem één keer groen en controleer dat de geplande taak `omnivaleur-revaleur-sitecheck` hem volgt.
10. **Sleutels omdraaien** (zie hierboven), en `docs/overdracht.md`, `docs/team-notes.md` en de kennisbank bijwerken na elke stap (CLAUDE.md).
11. Klaar-criteria uit `docs/opdracht-revaleur-herbouw.md`: echte bestelling van betaling tot mail met afmelding op alle kanalen, 301-steekproef (gedaan), feeds werken, sitecheck één keer groen, docs bijgewerkt, gemerged en `/health` gecontroleerd.

## Valkuilen (kostte mij tijd)
- Cloudflare weigert verzoeken met de User-Agent van kale scripts (`Python-urllib`) met een 403, ook op pages.dev en op omnivaleur.com. Gebruik een gewone browser-UA of httpx. De echte API-aanroepen (httpx) komen wel door.
- Shopify toont aan curl een bot-controle; alleen `/products.json`, `/collections.json` en `blogs/news.atom` werken zonder browser. Voor pagina's: Playwright.
- Stripe Checkout toont standaard dollars (Adaptive Pricing) en kost de klant 4% omrekenkosten; staat nu uit (`adaptive_pricing.enabled=false`). Nooit Stripe Tax aanzetten: margeregeling.
- Cloudflare Pages met directe upload: geen deploy hook, geen automatische build. Upload: `python3 -m revaleur.site.catalogus_uit_db && python3 -m revaleur.site.bouw && npx wrangler pages deploy revaleur/site/dist --project-name revaleur --branch main`.
- Railway uitrollen zonder GitHub: kopieer `revaleur/__init__.py` en `revaleur/shop_api/` naar een lege map met `requirements.txt` (zonder pytest), een `Procfile` (`web: uvicorn revaleur.shop_api.main:app --host 0.0.0.0 --port $PORT`) en `railway.json`, dan `railway up --service api`. Railpack heeft de Procfile nodig.
- Een reservering houdt een artikel 30 minuten vast; een geannuleerde of verlopen sessie geeft het vrij via de Stripe-webhook. Bij testen: laat openstaande testsessies verlopen of wacht.
- Supabase gratis pauzeert na een week zonder verkeer. Resend gratis: 100 mails per dag. Railway is niet gratis. R2 en Pages wel (ruim).
- De R2 S3-adressen werken niet vanuit de cloudsessie (proxy), op een gewone pc wel; gebruik anders de Cloudflare-API (zie `fotos_naar_r2.py`).
- Cloudflare-zone: alle records bewust zonder proxy zolang Shopify nog de site toont.

## Rollback
Zolang revaleur.com nog naar Shopify wijst, raakt niets de klanten. Na het omzetten: zet de A/AAAA/www-records in de Cloudflare-zone terug naar Shopify (A 23.227.38.70, AAAA 2620:127:f00f:a::, www CNAME shops.myshopify.com); Shopify blijft 30 dagen bestaan.

## Werkwijze (CLAUDE.md van de repo)
Rapporteer aan Daniel in vier blokjes met urgentielabels, kort. Klanttekst altijd EN en NL, nooit "sorry" in klantberichten. Merge klare, geteste wijzigingen zelf fast-forward naar main en controleer `https://omnivaleur.com/health`; Revaleur zit niet in die deploy (de API en de site rol je zelf uit). Geen pull requests nodig. Houd `docs/overdracht.md` en `docs/team-notes.md` bij.

## Stand 27-11-2026 avond (bijgewerkt)
- Stap 3 (Stripe live) KLAAR: live account `acct_1UgN3zB31GM6PwWd`, live webhook `we_1UgRj3B31GM6PwWdBaXnttyo` (4 events), live restricted key `revaleur-api-railway` (rk_live, volledige toegang behalve gevoelige bewerkingen) en de live signing secret staan op Railway (uitgerold). Test: POST /api/revaleur/checkout geeft een echte `cs_live_`-sessie. De sandbox-sleutels zijn vervangen en hoeven niet meer.
- Nog open: iDEAL aan zetten in Stripe live (Instellingen > Betaalmethoden) controleren; stap 4 (proefbestelling) vraagt een testartikel van €1 in de Revaleur-database (geen bestaand artikel kost €1); stap 1 (domein): zie team-notes, overdracht naar Porkbun loopt, controle 29-11 10:00.
- Sleutels omdraaien: nieuwe Stripe-sleutels zijn al vers; de rest (Supabase, Cloudflare, R2, Railway, Resend, koppelingsgeheim) volgt na de omzetting.

## Stand 27-11-2026 nacht (bijgewerkt)
- Stap 4 (proefbestelling) KLAAR en opgeruimd: bestelling 2 (1 euro, live) liep van betaling tot webhook, bestelling, verkocht, mail en melding aan Omnivaleur; Daniel heeft terugbetaald; testbestelling en testartikel zijn uit de database verwijderd. Mail volgt de taal van de site (EN of NL), getest. LET OP bij Supabase-SQL-editor: eerst cmd+a, anders draait de oude query mee.
- Stap 9 (sitecheck) eenmalig groen voor wat van buiten te meten is (revaleur.pages.dev: alle pagina's 200, API health ok, 409 bij onbekend artikel, 10 foto's jpeg, feed 248 items, sitemap, robots). Database- en Stripe-controles (punt 4 en 5 van de routine) draaien pas met de sleutels van de geplande taak.
- Open, wacht op Daniel of tijd: (1) domein: overdracht naar Porkbun loopt, controle 29-11 10:00, daarna nameservers naar Cloudflare en omzetten; (2) Pages-bouw na verkoop: Git-koppeling vraagt GitHub-toestemming in Cloudflare (Daniel), of zeg dat de API het zelf doet; (3) verzendlabels (Sendcloud of MyParcel, account aanmaken en betalen: Daniel); (4) Search Console, Merchant Center en Meta-catalogus (accounts: Daniel, pas nuttig na omzetten); (5) factuur met doorlopend nummer en boekhouder; (6) sleutels omdraaien na omzetten.

## Stand 27-11-2026 nacht, deel 2: Pages aan Git, deploy hook (bijgewerkt)
- Stap 2 KLAAR. De repo `omnivaleur` hangt al aan een Pages-project op een ander Cloudflare-account (Cloudflare weigert dan een tweede koppeling), dus de winkel heeft nu een eigen private repo `danieldk04/revaleur-shop` (mirror van de map `revaleur/`; sync met `revaleur/sync_naar_shoprepo.sh`, draai die na elke wijziging in revaleur/ die live moet; wijzig nooit in de mirror).
- Cloudflare Pages-project `revaleur-shop` (Git, productiebranch main, build `pip install -r revaleur/requirements-build.txt && python -m revaleur.site.catalogus_uit_db && python -m revaleur.site.bouw`, uitvoer `revaleur/site/dist`, variabelen PYTHON_VERSION, REVALEUR_SUPABASE_URL en de publishable key). Eerste bouw groen: https://revaleur-shop.pages.dev (alle pagina's 200, feed 248 items).
- Deploy hook `api-na-verkoop` (main) staat als `REVALEUR_DEPLOY_HOOK` op Railway (uitgerold); handmatig geprobeerd, bouwt de site opnieuw uit de database. De oude direct-upload-site `revaleur.pages.dev` blijft als vangnet staan.
- Voor het omzetten: Custom domain `revaleur.com` op het project `revaleur-shop` (niet op `revaleur`), en `REVALEUR_EXTRA_ORIGINS` en `REVALEUR_SITE_URL` op Railway bijwerken (nu staat daar nog revaleur.pages.dev; revaleur-shop.pages.dev erbij zetten als je daar wilt afrekenen testen).

## Stand 27-11-2026 nacht, deel 3: API vanuit Git, factuurlink, verzendlabels niet nodig
- Daniel doet verzending zelf via PostNL Zakelijk (heel weinig pakketten): stap 5 (Sendcloud/MyParcel) VERVALT. Doel is: site en landingspagina staan, bestellingen kunnen binnenkomen, mails, facturen, koppelingen en foto's kloppen.
- Bevestigingsmail bevat nu een link naar de Stripe-factuur (pdf, met "Bijzondere regeling - gebruikte goederen"); zonder link gaat de mail gewoon (`checkout.factuur_url`, 18 tests groen). NOG NIET bewezen met een echte bestelling: de eerstvolgende echte bestelling laat zien of Stripe de factuur al klaar heeft bij de webhook; zo niet, dan staat er geen link in de mail (Stripe stuurt dan nog de eigen factuurmail/bon als Daniel dat in Stripe aanzet: Instellingen > Klantmails > Succesvolle betalingen).
- De Railway-dienst `api` bouwt nu vanuit GitHub (`danieldk04/revaleur-shop`, main), niet meer met `railway up`. Wijzig in `revaleur/`, push naar main, draai `revaleur/sync_naar_shoprepo.sh`: Railway en Pages bouwen dan vanzelf. De root-`requirements.txt` in de mirror is een kopie (Railpack leest eerst alleen dat bestand) en komt uit de sync.
- Het register meldt (mail van Tucows via Shopify, 27-11 16:30 UTC): de overdracht van revaleur.com loopt en rondt uiterlijk 2026-12-02 16:30 UTC vanzelf af; reageren is niet nodig, NIET annuleren.

## Stand 03-12-2026: domein over, Revaleur is een kanaal in Omnivaleur
- Stap 1 (domein) KLAAR: registrar Porkbun, nameservers savanna/wilson.ns.cloudflare.com, de oude Tucows-MX is uit de zone verwijderd (Daniel). De site toont nog Shopify; mail via Hostinger werkt.
- Shopify is niet meer nodig om nieuwe artikelen in de winkel te krijgen: Revaleur is een kanaal in Omnivaleur (zie `docs/koppeling.md`, "Revaleur als kanaal"). Live bewezen met sku 1011 via de herstelronde (zelfde weg als de Publish-knop): het bestaande product 16267884757322 is bijgewerkt, niet verdubbeld; de pagina op revaleur-shop.pages.dev toont de foto's van img.omnivaleur.com.
- Collectiefoto's op de nieuwe site gaven 404 (`&width` zonder `?`); hersteld in `site/bouw.py`.
- Nog open voor het opzeggen van Shopify: (a) de 307 artikelen die in Omnivaleur op Shopify staan ook op Revaleur publiceren (bulk; plaatsen werkt ze bij op sku, geen dubbelingen); (b) omzetten (stap 7): Custom domain revaleur.com op Pages-project `revaleur-shop`, api.revaleur.com op Railway, `REVALEUR_SITE_URL` (staat nog op revaleur.pages.dev, dus de advertentielinks in Omnivaleur wijzen daar nu heen) en `REVALEUR_EXTRA_ORIGINS`; (c) feeds in Merchant Center en Meta omzetten; (d) bestellingen en klanten uit Shopify exporteren (7 jaar bewaren); (e) daarna 30 dagen vangnet en dan pas opzeggen; (f) sleutels vervangen.

## Stand 04-12-2026: alles wat Shopify deed, nagebouwd (omzetting voorbereid)
- **Na de betaling** (`shop_api/nazorg.py`, tests `tests/test_nazorg.py`): Daniel krijgt bij elke bestelling een mail met verzendadres; op de
  beheerpagina (`<api>/api/revaleur/beheer`, sleutel = HMAC van het koppelingsgeheim, link staat alleen in `~/.revaleur/beheer-link.txt`)
  vult hij de track & trace in -> klant krijgt de verzendmail. PostNL-bezorging wordt elke 2 uur vanzelf herkend -> bezorgmail met
  retourlink. Klant meldt retour aan via `/pages/returns` (14 dagen na bezorging) -> mail met retouradres en R-nummer, Daniel krijgt een
  melding; "Ontvangen, terugbetalen" betaalt via Stripe terug (plus verzendkosten als alles terug is) en mailt. Terugbetalen vanuit het
  Stripe-dashboard werkt ook (webhook `charge.refunded`, toegevoegd 04-12). Klant ziet status op `/pages/order-status`; contactformulier
  mailt naar info@ (reply-to klant). `/account` verwijst naar de bestelstatus (geen klantaccounts meer).
- **Database**: `sql/migratie_2026-12-04.sql` MOET nog gedraaid worden (Supabase SQL-editor van Revaleur). Daarna:
  `python3 -m revaleur.site.blogs_importeren laden ~/.revaleur/blogs_shopify_2026-12-04.json` opnieuw voor de NL-blogs en
  uitgelichte afbeeldingen (die json is van Shopify gehaald op 04-12 en staat alleen op Daniels Mac).
- **Zoekmachines**: titels/omschrijvingen van 782 Shopify-pagina's in `site/seo_shopify.json` (762 exact gelijk, rest = bewuste 301's en 2
  elders verkochte stukken). URL's zonder slash (`a/b.html`), echte 404, NL-collectienamen en nieuwe Shopify-handles als 301, og/twitter,
  Organization/Breadcrumb/WebSite/MensClothingStore/CollectionPage/Product. Verificatie-metatags Google en Facebook, IndexNow-sleutel.
  GA4 `G-66RFBFFDJ7`, Google Ads `AW-17809211600`, Klaviyo `TxjW8B`, Metricool: pas na "Accepteren" (Consent Mode v2); purchase-event op
  `/bedankt`. Blogs: 110 (was 30), afbeeldingen in Supabase-bucket `blog`.
- **Blogmachine** (`danieldk04/revaleur-blog`): schrijft naar de Revaleur-database zodra de GitHub-secrets `REVALEUR_SUPABASE_URL`,
  `REVALEUR_SUPABASE_SERVICE_KEY` en `REVALEUR_DEPLOY_HOOK` staan (zetten bij de omzetting), met NL-vertaling per artikel.
- **Omzetten, in deze volgorde**: (1) migratie draaien, blogs opnieuw laden; (2) Railway `revaleur-api`: `REVALEUR_SITE_URL=https://revaleur.com`,
  `REVALEUR_EXTRA_ORIGINS=https://revaleur-shop.pages.dev`; (3) Cloudflare Pages `revaleur-shop` > Custom domains: `revaleur.com` en
  `www.revaleur.com` (Cloudflare vervangt de A/AAAA/www-records van Shopify; MX, SPF, DKIM, Resend en verificatie-TXT blijven);
  (4) GitHub-secrets blogmachine; (5) Omnivaleur-listings met `revaleur.pages.dev` in de url naar revaleur.com; (6) Shopify-winkel op
  wachtwoord (geen bestellingen meer daar), 30 dagen vangnet. Rollback: zie hierboven.

## Stand 04-12-2026 middag: OMGEZET, revaleur.com draait op de eigen site
- Migratie gedraaid (Supabase SQL-editor), 110 blogs met NL (109) en uitgelichte afbeeldingen geladen, beheerpagina werkt.
- Railway `revaleur-api`: `REVALEUR_SITE_URL=https://revaleur.com`, `REVALEUR_EXTRA_ORIGINS=https://revaleur-shop.pages.dev,https://revaleur.pages.dev` (uitgerold; CORS voor revaleur.com en www bevestigd).
- Cloudflare Pages `revaleur-shop` > Custom domains: `revaleur.com` (A/AAAA van Shopify vervangen door CNAME naar Pages) en `www.revaleur.com` (CNAME shops.myshopify.com vervangen). Redirect Rule "WWW naar root" (301, query blijft). MX/SPF/Resend/verificatie-TXT ongewijzigd.
- Nameting live: 778/782 oude Shopify-URL's 200 (4 = 2 elders verkochte stukken, EN+NL, 404), canonical klopt, feed 283 items, reviews op de homepage.
- Omnivaleur: 302 `listings.platform_listing_url` van revaleur.pages.dev naar revaleur.com.
- Merchant Center Revaleur (5649408640, Google-login authuser=2): nieuwe bron "PRODUCTS SOURCE 131" = `https://revaleur.com/feeds/google-merchant.xml`, dagelijks, feed label REVALEUR_EIGEN_SITE, 283 producten zonder fouten. LET OP: het gekoppelde Google Ads-account 467-261-9794 is opgeschort ("Abuse of the network"), daardoor tonen er nu al geen producten op Google; los van de omzetting, alleen Daniel kan bezwaar maken. De 121 Shopify-bronnen verdwijnen vanzelf als Shopify stopt.
- Nog open: GitHub-secrets van de blogmachine (classifier blokkeerde, Daniel draait het commando), Shopify op wachtwoord en na 30 dagen opzeggen, Omnivaleur-kanaal Shopify uitzetten bij opzeggen, Meta-catalogus.

## Stand 04-12 avond: nieuw ontwerp live
- Ontwerp staat in `revaleur/site/ontwerp/site.css` en `site.js` (bouw.py schrijft ze met inhoudshash naar /assets/). Navy en goud uit het logo.
- Bewust NIET "AI-achtig" (Daniel, 04-12): geen labeltjes boven koppen, geen pil-knoppen met pijl/glans, geen gloeiende hero of zwevende foto's, geen optellende cijferblokken, geen fade-in bij scrollen, geen icoonrijen. Wel: echte producten vooraan, blok "Hoi, ik ben Daniel" met zijn foto, reviews als citatenmuur. Houd dat zo bij uitbreidingen.
- Nieuw: winkelmandlade, snelzoeken met resultaten, maatfilter, galerij met zoom en lichtbak, mobiele koopbalk, "misschien ook iets voor jou", onlangs bekeken.
- De auteursfoto stond 215 keer als data:-tekst in de artikelen; bouw.py zet hem nu als /assets/blog-<hash>.jpg.
- Foto's: `VERKLEIN = True` (Transformations aan sinds 04-12, bron R2-bucket toegestaan in Cloudflare Images > Transformations > revaleur.com) (kaarten 600px, thumbs 200px, binnen de gratis 5.000/maand; mislukt er een, dan laadt site.js het origineel).
- 04-12 later: echt logo terug (`assets/logo-navy.png` en `logo-goud.png`, vrijgesteld uit logo.jpg), "Journal" heet weer Blog. Collecties hebben een filterzijbalk (op mobiel een lade):
  - maat staat bovenaan en open, verdeeld in letter-, boord-, taille-, pak- en schoenmaat;
  - verder soort, merk, prijs en staat;
  - aantallen per optie, chips voor actieve filters, en de keuze staat in de URL.
  Afrekenen kan direct vanuit de winkelmandlade (land kiezen en Stripe), dus in 2 klikken vanaf de productpagina.
- Verkleinen: Cloudflare Transformations staat aan, met als toegestane bronnen het R2-bucket en img.omnivaleur.com. AVIF-bronnen kan Cloudflare niet verkleinen; die gaan ongewijzigd door.
- Blogfoto's: de blogmachine (danieldk04/revaleur-blog) maakt de uitgelichte foto met Gemini. Sinds ongeveer 67 artikelen gaf dat HTTP 402 (prepaid-tegoed op), dus die artikelen hebben geen foto en de site toont een navy omslag. Na opwaarderen kan de workflow backfill.yml de foto's alsnog maken.
- 04-12 avond 2: de kop heeft het logo in kleur (`assets/logo-kop.jpg`, uitsnede uit logo.jpg). Nieuw op de homepagina:
  - kopband met 4 echte nieuwe stukken;
  - "Shop op jouw maat";
  - "Zo werkt het";
  - een citaat van Daniel.
  Verder: de missiepagina heeft een eigen opbouw (`missiepagina()`) en de maattabel een meetschema (SVG, `maatpagina()`). In beleidsteksten worden korte regels tussenkopjes. Het retourbeleid (EN en NL) verwijst nu naar /pages/returns.
- Afgekapte blogs, oorzaak: bij web search knipt de Anthropic-API het antwoord op bij elke bronvermelding, en generate-blog.js nam alleen het blok met ===BODY===. Gerepareerd in danieldk04/revaleur-blog (extractOutputText). De 4 getroffen artikelen zijn opnieuw geschreven via backfill.yml. De adapter vertaalt het oude Shopify-artikelnummer nu naar de handle en vertaalt bij bijwerken ook het NL.
- Blogfoto's: Daniel wil geen nieuwe AI-banners (04-12). Het Gemini-tegoed hoeft dus niet opgewaardeerd; artikelen zonder foto houden de navy omslag.

### Stand 04-12 (avond): productpagina en NL-blogvertaling
- Productpagina (`productpagina` in `site/bouw.py`): op desktop alle foto's in een raster (eerste groot, 7 zichtbaar, knop "Toon alle n foto's"), op mobiel de veegbalk.
  Kerntegels maat/pasvorm/staat, "Direct afrekenen" naast "In winkelmand" (zet het stuk in de mand en rekent de hele mand af),
  verwachte bezorgdatum per land (verzonden binnen 1 werkdag; NL/BE +1–2, EU +2–5, buiten EU +5–10 werkdagen, in `site.js`),
  blok "Gecontroleerd door Daniel" met mailknop, Details-lijst en staatmeter (0–10) uit de vaste opbouw van de omschrijving
  (`kenmerken()`: Material, Fit, Grading, Original Retailprice, "comes in <kleur>"), links "Alles in maat X / Meer merk / Alle soort",
  rij "Ook in maat X". Nieuwprijs uit de omschrijving telt als ankerprijs als er geen retail is.
  Nieuwe stukken zonder Shopify-NL-tekst krijgen een Nederlandse omschrijving uit die velden (`nl_omschrijving`); verkooppraat en
  dubbele regels gaan uit de lopende tekst (`schone_omschrijving`). Schema: material, color, shippingDetails, hasMerchantReturnPolicy.
- Blogmachine: NL-vertaling faalde ("onvolledige vertaling") omdat de auteursfoto als base64 in de html staat; `vertaal()` houdt
  data:-afbeeldingen en JSON-LD nu apart. Workflow `backfill.yml` heeft input `nl_only` (slug mag een kommalijst zijn) die alleen de
  NL-versie opnieuw maakt via `scripts/nl-opnieuw.mjs`.

### Stand 04-12 (laat): gender, beheer, reviews, banners
- Gender: `gender()` in `site/bouw.py` (titel Men/Women/Boys, anders tags; tag `gender:<heren|dames|kinderen|unisex>` gaat voor). Filter op
  collectiepagina's en menu "Shop voor". Daniel zet het per stuk vast in de beheerpagina (`/api/revaleur/beheer`, tab "Producten (gender)",
  endpoints `GET /beheer/producten`, `POST /beheer/product/{id}/gender`); `plaatsen.py` houdt die tag bij opnieuw publiceren.
- Menu: Blog staat niet meer in de bovenbalk (wel in voet en mobiel menu); tekstlinks verdwijnen onder 1440px, tussen 901 en 1060px het hamburgermenu.
- Reviews: `/pages/reviews` met de export (`site/reviews.json`, komt van Vinted) en een knop naar het Vinted-profiel. Score en aantal staan in
  `VINTED_SCORE`/`VINTED_AANTAL` (4,9 en 790 op 04-12) en moeten met de hand bij; overal waar "5,0 · 715+" stond staat nu die Vinted-score.
- Blogbanners: workflow `banners.yml` in revaleur-blog draait dagelijks 09:30 UTC, maakt maximaal 10 banners voor artikelen met het logo
  (`ae438542f50b5c62.jpg`) als afbeelding en stopt stil bij Gemini 402/429. Op 04-12: 67 te gaan, tegoed op.
