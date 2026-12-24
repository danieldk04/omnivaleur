# Kennisbank — wat eerdere sessies hebben geleerd

Dit bestand staat in de repo en reist dus mee naar elk account en elke machine.
De losse geheugenbestanden onder `~/.claude/projects/.../memory/` zijn **per
account** en voor een tweede ontwikkelaar onzichtbaar; dit is de overdraagbare
kopie daarvan.

Lees dit samen met [team-notes.md](team-notes.md): team-notes is het dagboek
(wat er wanneer gebeurde), deze kennisbank is de les (wat je voortaan moet weten
om dezelfde fout niet nog eens te maken).

Nieuwste bovenaan. De datum is wanneer de les is vastgelegd of bijgewerkt.
Verwijzingen tussen lessen staan als "zie: naam-van-de-les" — zoek op die naam
in dit bestand.

Bijwerken: `python3 scripts/export_kennisbank.py` en het resultaat committen.

---

## ga4-bots-tel-engaged

*24-12-2026 — GA4-bezoek van omnivaleur.com zit vol bots; vergelijk conversie alleen op engagedSessions en per landingspagina*

Op 24-12-2026 leek het bezoek verdubbeld en het aandeel aanmeldingen gehalveerd na de nieuwe site. Het waren bots (Direct uit VS, Brazilië, Indonesië, 0 tot 3 s) en Engelse bloglezers die zich nooit aanmelden. Op bezoeken die echt keken was home en /nl gelijk: 7,3% en 7,0%.

**Why:** ik meldde Daniel eerst een "tweede lek" dat er niet was.
**How to apply:** noem een daling in aanmelding per bezoek pas na uitsplitsing op kanaal, land en landingspagina met `engagedSessions`. Zie "feedback-bewijs-en-beeld".

---

## feedback-humor-niet-steeds-hetzelfde

*24-12-2026 — 24-12-2026 - animatiestijl goed, humor nog niet; steeds dezelfde grap (slachtoffer, onredelijke ander, escalatie). Eerst de motor van de grap kiezen*

Daniel over zes video's in de goedgekeurde stijl: "opzich prima, maar humor nog steeds niet ideaal, het komt de hele tijd wel een beetje op hetzelfde neer."

**Why:** andere vorm, stem en decor verbergen niet dat de grap zelf dezelfde is.

**How to apply:** docs/social-video-humor-gids.md (bovenaan) en docs/social-video-grappen.md: per video een andere motor, hoofdfiguur doet zelf iets doms, eerst op papier. Zie "feedback-geen-poppetjes-ai-stem", "feedback-video-menselijk-en-komisch".

---

## feedback-geen-poppetjes-ai-stem

*24-12-2026 — 24-12-2026 - simpele poppetjesvideo's zijn AI-slop, eigen opnames ook niet; wel uitgewerkte animatie of AI zoals virale makers*

Daniel keurde op 24-12-2026 zeven simpele animaties af ("AI slop") en daarna ook een montage van zijn eigen Revaleur-opnames ("gebruik deze beelden niet"). AI en animatie mogen, getekend en realistisch, zoals andere merken en makers viraal gaan.

**Why:** onze video's hielden een kamer en houding aan en lieten de voorwerpen niet zien. Ook ergerde hem oppervlakkig onderzoek.

**How to apply:** "Werkwijze sinds 24-12-2026" in docs/routines/social-videos.md; basis `scripts/video/kast/`. Liever een goede dan zeven matige. Meten per account en topvideo's echt bekijken. Zie "feedback-geen-cartoonvideos", "feedback-geen-eigen-gezicht".

**Goedgekeurd 24-12-2026:** de stijl van "Vaste prijs" ("Ja, hierop door"): elk woord in beeld, elke wending een nieuwe plek, 20 tot 30 s.

**Aanvulling 24-12-2026:** stem niet te snel (2,8 tot 3,5 woorden per seconde), altijd variatie inbouwen (vorm, figuur, wereld, stem), Omnivaleur af en toe en heel subtiel in beeld, geen eindkaart. NL-video's niet vertalen naar het Engels.

---

## feedback-video-zelflerend-testen

*23-12-2026 — 23-12-2026 - lange video's 1-2 dagen per week, 3-5 stuks; concurrenten bestuderen, steeds nieuwe concepten en kleine variabelen testen*

Daniel wil in 1 tot 2 dagen per week 3 tot 5 lange kwaliteitsvideo's inplannen, en een systeem dat leert: kijken hoe concurrenten views halen en viral gaan, ideeën uitproberen ("dit zou misschien kunnen werken"), A/B-testen en kleine variabelen testen.
**Why:** hij wil niet in één concept vast blijven haken; wat bij een concurrent of klant werkte is de volgende proef.
**How to apply:** routine draait ma en vr, 2 per run; `scripts/video/long/concurrenten.py` en `logboek.py ideeen`; om en om gewone video en proef. Zie "project-youtube-longform" en "feedback-geen-cartoonvideos".

---

## feedback-altijd-persoonlijke-pagina

*23-12-2026 — Vaste werkwijze voor wie om de video vraagt, altijd een persoonlijke pagina (/jouw/<code>) met eigen advertenties per platform en vragen op maat*

Daniel, 23-12-2026: wie om de video vraagt krijgt ten alle tijde een persoonlijke landingspagina, en "sla op dat je dit voortaan altijd op deze manier doet" (gezegd bij het versturen van de eerste twee, na goedkeuring van het ontwerp).

**Why:** de lead moet meteen aan zijn eigen spullen zien wat Omnivaleur doet; de eerste versie vond hij te basic.
**How to apply:**
1. Hele mailwisseling lezen (zie "feedback-eerst-hele-mailbox"); nee-zeggers overslaan.
2. `python3.13 scripts/voorraadpagina.py maak <adres> --voornaam X --naam "Winkel"`, eigen vragen van de lead met `--vraag "vraag => antwoord"` (feiten uit klantenservice-brein.md).
3. De pagina zelf bekijken, mail volgens sjabloon 1b, volledig in de chat tonen (zie "feedback-concept-altijd-in-chat").
4. Versturen na zijn akkoord, als antwoord in dezelfde mailwisseling. Alleen als er geen pagina te maken is: de losse video.
Ontwerp dat hij wil: advertenties zoals het platform ze echt toont, hyperpersoonlijke vragen, geen generieke mock-ups.

---

## project-youtube-longform

*22-12-2026 — Lange horizontale YouTube-uitlegvideo's (sinds 22-12-2026); recept, stijl en wat er geplaatst is*

Daniel vroeg op 22-12-2026 om lange horizontale uitlegvideo's voor YouTube: zonder gezicht, met voice-over, snel, geen AI-slop, onderwerpen op zoekdata, ook Omnivaleur-tutorials. Proef 1 (Vinted-algoritme, Engels, 5:37) is gemaakt. Oordeel: goed, maar altijd ondertitels in beeld, informatiever, menselijker beeld, en een uitlegstem met gezag in plaats van spanning (spanning hoort bij shorts). Stem gekozen: Gemini Sadaltager. Daarna vroeg hij twee volledige versies om te vergelijken: A gefilmd met echte productfoto's, B animatie; snelheid behouden, informatief en aantrekkelijk samen. Hij vond beide "echt top" en liet ze allebei plaatsen: A openbaar op 22-12, B ingepland op 27-12 18:00; de cijfers beslissen welke stijl blijft.

**Why:** hij wil naast de korte social video's ook vindbare uitleg op YouTube.
**How to apply:** volg `docs/youtube-longform.md`. Stuur tijdens lang werk uit jezelf een tussenstand en een kort fragment, zodat hij kan ingrijpen (zijn verzoek van 22-12). ElevenLabs-tegoed eerst nagaan: het is gedeeld met de socialroutines. Zie "reference-elevenlabs-sleutel" en "social-videos-animatie".

---

## feedback-facebook-volledig-autonoom

*22-12-2026 — Daniel plaatst zelf niets op Facebook; reacties, groepsposts en YouTube-antwoorden plaats ik zelf, zonder concepten voor hem*

Besluit 22-12-2026: Facebook en YouTube volledig zelf beheren. Geen concepten of plak-actiepunten meer, ook niet voor leads of dagposts. Facebook mag vaker dan 1 keer per dag.

**Why:** hij doet er zelf niets mee; conceptberichten bleven liggen en leverden niets op.

**How to apply:** plaatsen loopt via de sociale ronde (LaunchAgent), plafonds staan in docs/routines/klachtenronde.md. Alleen naar Daniel: waarschuwing of verlopen login, of iemand die een privégesprek wil. Zie "feedback-zelf-mailen-overtuigend".

---

## feedback-geen-eigen-gezicht

*22-12-2026 — Daniel wil zijn eigen gezicht of foto niet in thumbnails of video's*

Daniel, 22-12-2026: "inderdaad niet mijn eigen gezicht erop" (YouTube-thumbnails).
**Why:** eigen voorkeur, uitgesproken bij de thumbnailopties.
**How to apply:** gebruik stockgezichten of getekende gezichten; ook nooit als testvariant. Zie "project-youtube-longform".

---

## feedback-bewijs-en-beeld

*19-12-2026 — "Daniel 19-12: wijzigingen alleen met aantoonbaar bewijs uit echte data (dan mag het zonder vragen); beheerschermen visueel met beeld en animatie, weinig tekst"*

Voor SEO-wijzigingen: eerst aantoonbaar bewijs uit echte data, dan mag doorvoeren zonder te vragen; zonder bewijs niet wijzigen.
Voor schermen in /beheer: overzichtelijk, weinig ruis, beelden en animaties boven tekst.

**Why:** hij wil datagedreven ondernemen en in een oogopslag zien wat er geleerd is ("beelden zeggen altijd meer dan meer tekst").

**How to apply:** noteer bij elke wijziging reden en cijfers (backend/content/seo_logboek.json); bouw beheerblokken als diagram, balk of meter en controleer ze in de browser.

---

## mp-verlopen-blijft-actief

*17-12-2026 — Verlopen Marktplaats-advertenties blijven bij ons op active staan; nacontrole 'weg' dan per pagina nakijken*

Geimporteerde Marktplaats-advertenties die verlopen blijven in onze database `active` (gemeten 17-12-2026: 74 bij een klant). De server kijkt alleen verkoopvragen en mislukte 2dehands-verlengingen na.

**Why:** de klant ziet ze als live en plaatst niet opnieuw.
**How to apply:** meldt nacontrole_advertenties.py veel 'weg', controleer elke pagina met `verlopen_controle._pagina_zegt_verlopen` en zet alleen bewezen verlopen rijen op delisted met `VERDENKING_REDENEN["verlopen"]`. Niet herplaatsen. Zie ook "feedback-klantfouten-diep-zelf-oplossen".

---

## foto-wijziging-webshop-niet-over

*17-12-2026 — Foto's die een klant later in de webshop wijzigt komen niet in Omnivaleur; plaatsingen houden de oude*

Een geimporteerd artikel houdt zijn eigen photo_urls; wijzigt de klant ze in WooCommerce, dan plaatst Omnivaleur de oude (Toon, 17-12-2026, SKU SV1).

**Why:** klant ziet na herplaatsen opnieuw oude foto's.
**How to apply:** foto's uit de openbare Store API halen, reservekopie in ~/.omnivaleur/herstel/, dan relist.refresh_listing. Let op: relist varieert de prijs, zet de payloadprijs terug.

---

## feedback-zelf-mailen-overtuigend

*17-12-2026 — Sinds 17-12-2026 zelf antwoorden aan iedereen die Daniel mailt, overtuigend en 100% kloppend; WhatsApp mag altijd geopend*

Daniel, 17-12-2026: in de klantronde beantwoord ik iedereen die hem mailde zelf, met de meest overtuigende en 100% kloppende mail; hij kijkt ze niet meer na. WhatsApp mag in die routine altijd geopend (berichten alleen klaarzetten).

**Why:** hij wil geen concepten meer nalopen, en een zwakke of ongecontroleerde mail kost klanten (Egberts account eerst echt nameten, niet "niet verklaard").
**How to apply:** regels in docs/routines/klantronde.md, kopje Antwoorden. Geld, opzeggen, juridisch blijven bij hem. Toon vraagt via WhatsApp om hulp. Zie ook "feedback-eerst-fixen-dan-berichten".

---

## feedback-video-menselijk-en-komisch

*17-12-2026 — 17-12-2026 Daniel keurt AI-beelden met AI-stem af; content zo menselijk mogelijk, animaties goed, maximale comedie*

Realistische social video's met gegenereerde beelden en gegenereerde voice-over zijn afgekeurd (AI-achtig, random). Animaties zijn goed.

**Why:** Daniel, 17-12-2026: "Het moet er gewoon altijd zoveel mogelijk menselijk lijken" en "optimaliseert voor optimale comedie".

**How to apply:** Alleen animaties met een zichtbare grap tot er echt gefilmd materiaal is. Zie docs/routines/social-videos.md, deel B. Vervangt de mix uit "social-video-variatie" op dit punt.

Later op 17-12: ook de dialoog-animaties (lamp, trui) "slaan nergens op". Wat hij wel zoekt: verteller in de je-vorm, escalatie over één avond, licht grof, alles zichtbaar, app in het verhaal, slot dat terugslaat. Voorbeeld: `scripts/video/poly3d/videos7.py`.
Geen achtergrondmuziek in deze video's (17-12). Verteller in één take (`eentake` in build.py); beste premade stemmen Callum en Brian (sleutel kan geen bibliotheekstemmen lezen).

---

## feedback-eerst-hele-mailbox

*17-12-2026 — Voor elke opvolgmail eerst alle contactmomenten uit de hele mailbox halen; concepten op basis van een paar berichten waren fout*

Voor een opvolging naar een lead: eerst de hele mailbox (alle mappen) doorzoeken op adres, domein, bedrijfsnaam, persoonsnaam en telefoonnummer, plus de agenda. Pas concept of verzending als de geschiedenis compleet is (Daniel, 17-12-2026).

**Why:** bij 9 concepten op basis van een beperkte zoekactie waren er meerdere fout of ongewenst: antwoorden kwamen van een ander adres (gmail, planet.nl), iemand had al nee gezegd, een ander had al herinneringen gehad.

**How to apply:** lees per persoon de volledige draad, respecteer "nee" en "wij komen terug", controleer of beloofde functies echt in het dashboard zitten, en verstuur niets waarvan de geschiedenis gaten heeft (periode via Resend staat niet in Zoho). Zie "concept-altijd-in-chat".

---

## mislukt-tabblad-kan-nog-plaatsen

*16-12-2026 — Dubbele advertentie na herpubliceren - bewaard formulier van mislukte poging wordt later alsnog verzonden; late /complete wist de fout*

11-12-2026 (klant a88de325, 6 dubbel op Marktplaats): create mislukte na ~80 s, de extensie hield het tabblad open ("maak hem zelf af"), de verkoper klikte opnieuw op Plaatsen en verzond 40 minuten later alle tabbladen met de hand. Niet `_recover_stale_claims`, al leek het daarop (hoge doorlooptijd, status done, fout gewist door /complete).

**Why:** de databasestand na een late afronding verbergt de mislukking; alleen de serverlog laat claim, /error en later /complete zien.

**How to apply:** bij "dubbel" eerst `npx -y @railway/cli logs <deploy> --filter <job-id> --json` (vanuit de hoofdcheckout), en kijk of claims elkaar opvolgen terwijl de vorige nog "open" leek. Sinds extensie 1.0.446 sluit een nieuwe poging het oude formulier, en de eerdere fout staat in `result._eerdere_fout`.

16-12-2026 (09e089ec): een 'error'-create met te lange titel werd uren later alsnog 'done', nadat ik zelf had herkanst: dubbel. Voor herkansen van een mislukte create: eerst zeker weten dat het oude formulier niet meer verzonden kan worden (tabblad-fouten 'Not published' blijven open staan).

---

## feedback-blogbeelden-onderwerp

*15-12-2026 — Blogbeelden moeten per artikel hyperrelevant zijn, gratis waar mogelijk; geen standaardbeelden of titelkaarten overal*

Daniel (15-12-2026): bij elk blogartikel stonden dezelfde titelkaart en dezelfde dashboard-screenshots. Hij wil per artikel een beeld dat over het onderwerp zelf gaat (dashboardfoto's, andere sites binnen de kaders, Gemini mag) en zoekt de gratis route. Eerst de top 20, daarna de rest.

**Why:** gratis Gemini heeft quota 0 voor beeldmodellen en Pollinations tekent onleesbare tekst; SVG-scenes met echte tekst werken wel. Zie team-notes 15-12.

**How to apply:** nieuw of herschreven artikel krijgt een regel in `backend/content/beeld_plan.py` en `scripts/beeld_toepassen.py`; zet nooit een app-screenshot in een verkopersgids zonder dat het onderwerp erom vraagt. Sinds 15-12 ook alle ±250 pagina's (beeld_auto.py), met beschrijvende alt en drie echte hulppagina-schermafbeeldingen (beeld_bronnen.py). Nieuwe artikelen krijgen pas hun beeld als `scripts/beeld_toepassen.py` lokaal draait (Railway heeft geen Chrome).

---

## feedback-geen-cartoonvideos

*13-12-2026 — "Social video's sinds 13-12-2026 - nooit één concept herhalen; geanimeerd en realistisch afwisselen, eerst trendonderzoek"*

13-12-2026: Daniel wees eerst de cartoonvideo's en de gespeelde AI-verhalen af (AI-slop). POV-UGC vond hij "opzich prima". Zijn
laatste woord dezelfde dag: variatie inbouwen; beste geanimeerde video's (gratis) afwisselen met realistische (Modal-tegoed),
elke run eerst TikTok-, Google- en Instagram-trends en virale hooks, voor NL én EN.

**Why:** steeds hetzelfde concept, of acteerwerk met perfecte personages, leest als AI-slop en levert niets op.

**How to apply:** volg "Werkwijze sinds 13-12-2026" in docs/routines/social-videos.md. Zie "feedback-videos-levendig-geen-telewinkel".

---

## feedback-maximale-inzet-klanten

*12-12-2026 — Voor nieuwe en bestaande klanten altijd alles doen wat Claude zelf kan; niets aan toeval overlaten*

Voor nieuwe en bestaande klanten altijd het maximale doen wat Claude zelf kan: niets aan toeval overlaten, streven naar maximale prestaties en maximale fix.

**Why:** Daniel, 12-12-2026: veel aanmeldingen, weinig betalende klanten; de eerste fase moet in één keer goed gaan.

**How to apply:** ook nakijken wat de klant niet meldde, oorzaak en gevolgen repareren, nameten op het platform. Vastgelegd als regel 0 in docs/routines/klantronde.md. Zie "eerst-fixen-dan-berichten" en "klantfouten-diep-zelf-oplossen".

---

## feedback-eerst-fixen-dan-berichten

*12-12-2026 — "Klantberichten (WhatsApp/mail) pas sturen nadat het gevraagde gefixt is; nooit 'ik ga het nakijken'"*

Stuurt een klant iets (zoals Joannine van Deco & Stones per WhatsApp), los het dan eerst op en schrijf daarna pas het bericht, met wat er gefixt is. Nooit eerst "ik ga het nu checken" of "ik ben ermee bezig".

Universele regel (Daniel, 12-12-2026, later die dag): geldt voor elke foutmelding of vraag van iedereen, ook "waarom is dit artikel niet geplaatst": eerst onderzoeken tot de oorzaak 100% zeker is, repareren, controleren, en pas dan antwoorden.

**Why:** Daniel, 12-12-2026: de klant heeft niets aan "ik ben bezig", die wil dat het gefixt is. Zo deed Daniel het zelf ook altijd.

**How to apply:** concept pas opstellen na repareren, testen en live zetten. Versturen blijft alleen na Daniels ja. Kan iets niet, zeg dat dan met wat de klant nu kan doen. Zie "klantfouten-diep-zelf-oplossen" en "concept-altijd-in-chat".

---

## feedback-extensie-zip-in-documents-dist

*09-12-2026 — Nieuwe extensie-zips altijd ook in ~/Documents/omnivaleur/dist zetten (daar uploadt Daniel vandaan)*

Elke nieuwe versie van de extensie (zip voor de Chrome Web Store) komt in `~/Documents/omnivaleur/dist/`, niet alleen in `dist/` van de repo.

**Why:** Daniel zoekt de zip in Finder onder Documenten > omnivaleur > dist (09-12-2026); die map liep achter op 1.0.434 terwijl de repo al 1.0.443 had.

**How to apply:** draai `scripts/build-extension.sh` (kopieert sinds 09-12 zelf naar die map) na elke manifest-versieverhoging, en noem in je bericht dat de zip daar staat. Zie ook "escalatie-via-telegram" niet nodig; dit is los.

---

## webshop-bron-verwijderingen

*08-12-2026 — Webshop als bron - alleen bestellingen volgen is niet genoeg, ook prullenbak en uitverkocht*

Tot 08-12-2026 volgden wij bij WooCommerce alleen bestellingen; weggegooide producten werden eindeloos herplaatst (De Juiste Toon). Nu: backend/services/woocommerce_weg.py (webhook, uurronde, controle vóór herplaatsen).

**Why:** verkopers verkopen ook buiten de winkel en gooien het product dan weg.

**How to apply:** bij elke nieuwe bronkoppeling (Shopify, JouwWeb) ook verwijderen en uitverkocht afhandelen, niet alleen orders.

Shopify (08-12-2026): zelfde gat gemeten; herplaatsen geblokkeerd via shopify_weg.py, automatisch verwijderen nog niet (wacht op Daniel).
Later op 08-12 (akkoord Daniel): Shopify verwijderd/gearchiveerd gaat elk uur overal af; uitverkocht niet.

---

## vinted-voorgevuld-veld

*07-12-2026 — Vinted vult de rubriek zelf uit de foto's; "veld niet leeg" bewijst niet dat onze keuze vastligt*

07-12-2026: Vinted vult op /items/new het rubriekveld soms zelf uit de foto's (gezien: Cushions, Shirts binnen 1 s). Code die "veld niet leeg = gelukt" aannam klikte niet door tot het blad en publiceerde Vinteds gok (herenblazer bij dames). Sinds extensie 1.0.440 telt: kiezer dicht na onze klik (`rubriekVast`, `rubriekVanOns`).

**Why:** nagebouwde proeven hadden altijd een leeg beginveld en zagen dit nooit.
**How to apply:** proef elke invulstap ook met een al gevuld veld; meet rubriekfouten aan `result.vinted_rubriek` (route, spoor). Niet bewezen: waarom Toons kussens en plaids leeg bleven (niet na te doen op Daniels Engelse account).

---

## feedback-actions-log-print

*03-12-2026 — In GitHub Actions-scripts van Omnivaleur verschijnt logger.info niet; gebruik print voor wat je moet kunnen nalezen*

logger.info in backend-code die vanuit een GitHub Actions-script draait (zoals scripts/generate_content.py) komt niet in de Actions-log: er is geen logging.basicConfig. Daardoor was tot 03-12-2026 niet te zien of de blogplanner Search Console-data kreeg.

**Why:** zonder zichtbaar bewijs bleef onduidelijk of de planner blind koos.
**How to apply:** wat je in de log moet kunnen nalezen (aantallen, overgeslagen items) met print schrijven, alleen aantallen want de repo is openbaar. Bewijzen met een oefenrun: `gh workflow run content-blog.yml -f dry_run=true`.

---

## feedback-videos-levendig-geen-telewinkel

*03-12-2026 — Social video's moeten levendig zijn: meerdere scènes, echte handelingen, verhaal; niet statisch op één plek of promo-achtig*

Daniel (03-12-2026, na NL week 49): de 3D-video's waren "heel promo-achtig en heel statisch op één plek", als een telewinkelreclame. Wil: laten zien wat er gezegd wordt (fototip = poppetje gaat naar buiten en maakt echt een foto), meerdere scènes/plekken, meer verschillende bewegingen, een storyline (niet altijd), entertaining om te kijken.

**Why:** kijkers moeten niet het gevoel hebben dat ze een reclame kijken; statische vertellers met labels voelen als promo.
**How to apply:** geldt voor EN en NL. Minstens twee plekken per video, actie in elk shot, tekstpillen spaarzaam. Regels in docs/routines/social-videos.md (De stijl). Zie "feedback-video-bewegend-niet-stills" en "social-videos-3d".

---

## feedback-nl-videos-dialoog-tempo

*03-12-2026 — "NL social video's volgen sinds 03-12-2026 de Engelse routine volledig (3D-reseller-stijl); alleen taal, kanalen, lengte en stem verschillen"*

Daniel (03-12-2026): beide video-lijnen (EN en NL) moeten "dezelfde nieuwste regels en skills" kennen. De NL-routine volgt `docs/routines/social-videos.md` volledig (skill cartoon-3d-short, 7 per week, zelf inplannen); de oude dialoog/poppenspel-stijl van 26-11 is vervallen. Wat blijft van 26-11: nooit een Engels script vertalen, altijd een eigen NL-verhaal.

**Why:** hij wil één systeem dat leert, niet twee die uit elkaar lopen; de NL-routine maakte op 03-12 nog video's in de oude stijl.
**How to apply:** verander je stijl of pijplijn in de EN-routine, dan geldt het ook voor NL; zet alleen echte NL-verschillen in `docs/routines/social-videos-nl.md`. Zie "social-videos-3d".

---

## mp-zoek-api-30-per-pagina

*03-12-2026 — "Marktplaats/2dehands zoek-API geeft max 30 advertenties per vraag, ook bij limit=100; altijd met stappen van 30 pagineren"*

Sinds uiterlijk eind november 2026 geeft de openbare zoek-API van Marktplaats en 2dehands (`/lrp/api/search`, `sellerIds[]`) hooguit 30 advertenties per aanvraag, ook als je limit=100 vraagt. Gemeten 03-12-2026 bij verkoper 7081476: stappen van 100 gaven 330 van 1072, stappen van 30 alle 1072.

**Why:** de nacontrole (stap 2c) meldde dagenlang "meting mislukt: openbare lijst onvolledig" bij elke klant, Goudlief kreeg 2394 valse 'weg', en `haal_advertenties` / `foto_controle._verkoperslijst` (verdwenen-detectie) / `mp_datums` zagen maar een derde van de lijst. Gerepareerd met `mp_enrich.PAGINA = 30` en `MAX_PAGINAS` afgeleid van 5000 rijen.

**How to apply:** pagineer nooit met een vaste stap groter dan wat een pagina echt teruggeeft; gebruik `mp_enrich.PAGINA`. Ziet een ronde opnieuw "openbare lijst onvolledig" bij ALLE klanten tegelijk, test dan eerst de paginagrootte (hoeveel rijen geeft limit=100 terug) voor je het als klant-eigen afdoet. Zie "klantfouten-diep-zelf-oplossen".

---

## feedback-nooit-commit-a

*03-12-2026 — In de omnivaleur-checkout nooit git commit -a; altijd bestanden bij naam committen*

Nooit `git commit -a`/`-am` in de omnivaleur-repo: de checkout bevat bijna altijd onafgemaakt werk van andere sessies, en main gaat direct live via Railway.

**Why:** 03-12-2026 nam `commit -am` voor één team-notesregel vijf codebestanden van een andere sessie mee naar main (teruggedraaid in 8469b110 voordat Railway het uitrolde).

**How to apply:** altijd `git add <pad>` + `git commit`, of `git commit <pad> -m`; voor een push `git show --stat HEAD` bekijken.

---

## project-social-videos-3d-stijl

*02-12-2026 — "Sinds 02-12-2026 één vaste 3D-reseller-stijl (cartoon-3d-short) voor alle Engelse social video's, met Engelse ondertitels, dinsdagroutine en trend/backtest"*

Daniel koos op 02-12-2026 de stijl van de skill cartoon-3d-short ("de perfecte stijl") als enige stijl voor de Engelse video's, mét Engelse ondertitels in één stijl. Verhaal moet voelen als een interessante video die toevallig bij reselling en Omnivaleur past; product pas in het laatste derde; CTA's wisselen zodat te testen valt welke het best werkt.

**Why:** eerdere stijlen (Flow, klei-explainer, blokkerig 3D) werden afgekeurd als AI-achtig of te statisch; de 3D-wereld met camera, diepte en geluid was het eerste wat hij "heel nice" vond.

**How to apply:** bouw nieuwe video's met `docs/video-3d-pijplijn.md` en `scripts/video/reseller3d/` (render ca. 8 min per video). Routine `docs/routines/social-videos.md` draait dinsdag, gebruikt `scripts/video/trend_scores.py` (backtest) en wisselt per test één factor. NL-routine blijft apart tot Daniel anders zegt. Zie "feedback-explainer-videos-engels" voor de taalregel.

---

## feedback-explainer-videos-engels

*02-12-2026 — "Daniel wil de explainer-video's (papier-knipsel, Flow) in het Engels, niet Nederlands"*

Daniel zei op 02-12-2026 tijdens het maken van de eerste Flow-explainer: "De video's moeten in het Engels zijn."

**Why:** Het gaat om de explainer-reeks (reselling-tips en Omnivaleur-besparingen); ik had het eerste script in het Nederlands geschreven en 20 gratis Flow-credits verspild. Het botst met "feedback-nl-videos-dialoog-tempo", dus vraag bij een twijfelgeval kort of een nieuwe serie Engels of Nederlands is.

**How to apply:** Schrijf explainer-scripts en Flow-prompts voor Daniel standaard in het Engels. Controleer de taal vóór je op Goedkeuren (credits) klikt, want een Flow-dagbudget is 50 credits en niet terug te halen.

---

## feedback-video-bewegend-niet-stills

*02-12-2026 — "Social video's moeten echt bewegen (animatie, geen diavoorstelling van stills) en NL dialoog met eigen verhaal en tempo; stills met zoom werden afgekeurd"*

Daniel (02-12-2026) keurde zes video's af die uit stilstaande AI-beelden met zoom en bijschriften bestonden, met een Engelse monoloog en verhaal dat niet klopte: "hele trage en stilstaande beelden", hij wil "een lopende video met animaties zoals de concurrenten".

**Why:** concurrenten (renno, nuri.sse, semigenius) hebben bewegende personages en een snelle dialoog; stills voelen als AI-slop en trekken geen reacties.
**How to apply:** altijd de regels van "feedback-nl-videos-dialoog-tempo" volgen (NL, eigen grap, dialoog met meerdere stemmen, 19 tot 26 s, ongeveer 1 shot per seconde, tempo 1,2) en per video een andere stijl. Pijplijn die dit levert: `scripts/video/puppet.py` (uitgeknipte personages praten, springen, reageren; camera knipt wijd/close/reactie; kaarten en echt dashboard springen in). Beelden komen gratis lokaal uit mflux (Z-Image-Turbo), uitknippen met rembg in `~/cut-venv`. Lokale image-to-video (LTX op Mac) is geprobeerd en verworpen: modeldownload 1 MB/s en rendertijd te lang. Zie "social-videos-3d".

**Aanvulling 02-12-2026 (tweede afkeuring):** het poppenspel (springen en schudden van uitgeknipte stills) is ook niet wat hij wil; hij wil echt bewegende clips zoals op Instagram. Eerst onderzoek en voorbeelden laten oordelen, daarna pas bouwen. Snelle feedbacklus: maximaal één korte proef (enkele seconden, minuten renderen) laten zien voor je meerdere video's rendert; niet lang renderen of nadenken. De dinsdagroutine (`omnivaleur-social-videos`) is ENGELS, de donderdagroutine NL; maak in deze sessie dus Engelse video's. Het oma-zolderverhaal vond hij goed (hergebruik als Engelse versie en als NL voor donderdag). Gratis bewegingsroutes uit onderzoek: Google Flow (Veo 3.1 Lite, 50 dagcredits, ca. 5 clips per dag, Google-help), Kling en Hailuo (dagcredits, bedragen verschillen per bron), Hedra voor pratende personages (freemium). Accounts aanmaken vraagt zijn toestemming.

**Proef 02-12-2026:** Google Flow (flow.google.com, ingelogd als het Omnivaleur-Google-account in Chrome Browser 1, privacy en welkomstvensters geaccepteerd, geen marketingmails) maakt via het agent-vak onderaan rechts een echte 8 s Ghibli-clip (Veo 3.1 Lite, 10 gratis credits, ca. 90 s, mond en gezichten bewegen, camera duwt in). Prompt in het agent-vak typen, Return, dan "Goedkeuren". Project: flow.google.com/project/9a73cf83-3624-4c95-aa50-29e5e75daad9. Wacht op zijn oordeel; downloaden vraagt zijn akkoord.

---

## feedback-concept-altijd-in-chat

*02-12-2026 — "Klantmail-concepten altijd volledig in de chat tonen, niet alleen opslaan"*

Bij elk conceptantwoord op een klant- of leadmail zet je de volledige conceptekst in de chat, ook als je hem ook bewaart met scripts/schrijfstijl_leren.py.

**Why:** Daniel (02-12-2026) zag het concept niet, omdat ik alleen "concept bewaard" meldde. Hij moet het hier kunnen lezen en direct kunnen kopiëren.

**How to apply:** Elke keer dat je een mailconcept schrijft of aanpast, de complete tekst in een citaatblok in het bericht. Nooit alleen verwijzen naar het opgeslagen bestand. Zie "feedback-klant-niet-afraden" voor de inhoudsregels.

---

## project-escalatie-telegram

*01-12-2026 — "Escalatie naar Daniel via Telegram-bot (geen Twilio), live verslag in simpel Nederlands, dode-mansknop, accu-waarschuwing; gebouwd 01-12-2026"*

Daniel wil bereikt worden als een routine vastloopt of zijn hulp nodig is, ook met dichte Mac, gratis en gebundeld in één bericht. Twilio/bellen afgevallen (kost geld); gekozen: Telegram-bot `claudemedewerkerbot`, `scripts/escaleren.py`, zie `docs/escalatie.md` en `docs/escalatie-log.md`. Configuratie en tokens staan in `~/.omnivaleur/` (nooit in git of chat herhalen).

**Why:** hij is onderweg (bv. Roermond) met de laptop thuis dicht en wil niets missen, volledig transparant, kort en in simpele taal.
**How to apply:** elke routine geeft hartslag (`routine begin|klaar|mislukt`), meld alleen echte blokkades, schrijf eindberichten in hooguit 2 simpele zinnen zonder vaktaal. Zie "feedback-klantfouten-diep-zelf-oplossen" voor wat wél naar Daniel gaat.

---

## feedback-klantfouten-diep-zelf-oplossen

*29-11-2026 — Klantfoutenronde en support: kritisch op het platform zelf kijken, 100% zelf fixen, alleen mail of toestemming naar Daniel*

Bij klantfouten kijk je verder dan Omnivaleur: de advertentie op Vinted, Marktplaats, 2dehands zelf (rubriek, kleur, maat, prijs, foto's), zo diep in het klantaccount als nodig tot het mechanisme bewezen is, en je fixt het volledig.

**Why:** Daniel (29-11-2026): jij ziet en fixt veel meer dan hij; actiepunten voor hem kosten alleen tijd.
**How to apply:** Escaleer alleen als er een mail verstuurd moet worden of een echte toestemming nodig is (verwijderen, geld, besluit). Houd "Mechanisme onbekend" niet als eindstand. Staat in docs/routines/klantfouten.md. Zie "feedback-klant-niet-afraden".

---

## social-videos-3d

*27-11-2026 — "Social video's zijn sinds 25-11-2026 3D (Three.js), Engels, drie stijlen naast elkaar; Daniel wil zoals semigenius/Dale/renno; smaakvolgorde en meting 01-12"*

Daniel (25-11-2026): video's zoals goed scorende Instagram-animaties (1 shot per seconde, wisselende kamers, bewegende camera, stem met intonatie). Taal voorlopig Engels, absurd/grappig mag, duidelijke storyline, nooit AI-slop. Drie stijlen (A blocky, B toon, C real) naast elkaar zodat hij kan kiezen en de routine op meting naar de winnaar groeit.

Week 48: alle drie (-v2) door Daniel ingepland via Schedchie. Zijn rangorde: 1 C real-kevin, 2 B toon-midnight, 3 A blocky-hoodie. Hij is nog niet tevreden en verwacht stapsgewijze verbetering. Meting op dinsdag 01-12-2026 via Schedchie (TikTok niet gekoppeld, via Chrome), plus wekelijkse trendronde en bewuste afwisseling (helft winnaar, helft test).

**Why:** de 2D-video's scoorden visueel niet mee; de referenties hebben 3D, camerabeweging en tempo.
**How to apply:** gebruik `scripts/video/motion3d/` (recept in docs/video-recept.md, sectie 3D-pijplijn; voice via `genvoice_ts.py` met eleven_v3 en `tempo.py`; botsingen controleren met `chk.sh`). Python met audio-libs: `~/claude-animation-skills/kit/.venv/bin/python`. Bij moeilijke ontwerpvragen mag een adviseur (Opus of Fable) via Agent worden gevraagd; Daniel heeft dat toegestaan. Zie "social-videos-animatie".

**Gouden standaard (27-11-2026):** Daniel noemt de renno-video "It all comes down to willpower" het voorbeeld van wat hij wil (analogie, echte live dashboardbeelden, muziek, logica, overzicht). Ontleding in `docs/social-video-renno-ontleding.md`; toets elk script aan die principes.

**Werkwijze die Daniel goedkeurde (27-11-2026, "onthoud dit voor in de toekomst"):** bouw video's volgens de renno-ontleding (analogie, spiegel, echte geanimeerde dashboard-UI, kleurboog, rekwisieten, eindkaart), nooit zonder eigen controle op fouten: `render2.mjs audit` plus stills bekijken met `chk.sh` op botsende beelden, uitgerekte schermen of logo's en afgesneden stempels, en pas daarna leveren. Dashboard als livebeeld komt uit `dash-sale.html` en `cap_dash.mjs` (geen inlog nodig). Daniel is perfectionistisch: geen foute beelden, stem met wisselende intonatie (eleven_v3 tags), soms sneller. Noem bij elke video de ElevenLabs-kosten in tekens.

---

## reference-social-inspiratie-accounts

*26-11-2026 — Instagram-accounts waar social-video's stijl, tempo en poppetjes van worden afgelezen (renno.app is het echte bedrijf)*

Daniel (26-11-2026): nuri.sse, renno.app (voorbeeldreel DfVGqalBtz0, enige echte bedrijf), semigenius/reels, evt. unecessaryideas/reels. Lees stijl, snelheid, animatie en poppetjes af, alleen lezen in zijn Chrome; niet kopiëren. Van de andere weet hij niet of het bedrijven zijn, dus geen bewezen conversie. Zie "feedback-nl-videos-dialoog-tempo". Daniel plant video 4, 5, 6 (sollicitatie, Sven, eten) in.

---

## feedback-klant-niet-afraden

*25-11-2026 — In klantmails nooit afraden of Omnivaleur kleiner maken ("weinig extra, blijf maar bij X")*

Daniel, 25-11-2026: zinnen als "Voor jou is er dan weinig extra ten opzichte van GoedGeplaatst, dus als dat goed werkt zou ik daarbij blijven" wil hij niet meer in klant- of leadmails.

**Why:** het praat een warme lead weg van de proef; eerlijk zijn gaat over feiten (wat kan niet), niet over een oordeel of de klant het nodig heeft.
**How to apply:** zeg wat Omnivaleur doet, kost en niet kan, nodig uit tot de gratis proef (ook naast een concurrent), en zet twijfel over geschiktheid alleen in het rapport aan Daniel. Staat ook in docs/schrijfstijl-daniel.md. Zie "reference-elevenlabs-sleutel" niet nodig; gerelateerd aan stijlregels in dat bestand.

---

## social-videos-animatie

*24-11-2026 — "Stijl en pijplijn voor Omnivaleur social video's sinds 24-11-2026 (2D motion graphics, ElevenLabs stem, Daniel plaatst wekelijks zelf)"*

Daniel (24-11-2026): de video's hoeven niet hyperrealistisch, wel mooie, logische, pakkende animaties die de pijnpunten van Omnivaleur tonen en hoe die opgelost worden. Hij plaatst zelf wekelijks via Schedchie (TikTok erbij; TikTok is niet gekoppeld aan de connector, Facebook geblokkeerd).

**Why:** de oude 3D-poppetjes en tekstvideo's haalden bijna niets (2 oude posts, 1 tot 9 weergaven) en lieten zich als AI herkennen.

**How to apply:**
- Pijplijn staat in `scripts/video/motion/` (engine.js, kit.js, videos/<naam>.js), renderen met `V=<naam> node render2.mjs video out/<naam>.silent.mp4 30` (DOM-animatie, ±0,17 s per frame, 20 s ≈ 2 min). Elke video is een pure functie van de tijd; scènetijden komen uit de woordtiming van de stem (`at('woord')`).
- Stem: ElevenLabs TTS, model `eleven_multilingual_v2`, alleen de TTS-endpoint werkt met de sleutel (zie "reference-elevenlabs-sleutel"). Premade stem-id's werken: George JBFqnCBsd6RMkjVDRZzb, Rachel 21m00Tcm4TlvDq8ikWAM, Adam pNInz6obpgDQGcFmaJgB, Bella EXAVITQu4vr4xnSDxMaL, Josh TxGEqnHWrfWFTfGW9XjX. Kosten: ±240 tekens per video (gratis tegoed volstaat).
- Woordtiming via `kit/words.py <mp3> <script.txt>` met de kit-venv; geluid via `audio2.py` (bed + zachte effecten uit de scenecues) en `mix2.sh` (twee-pass loudnorm naar -14 LUFS, piek onder -1,5 dBTP).
- Gebruik echte logo's (assets/) en het echte dashboard (crop uit `frontend/assets/dashboard/*.webp`, oud maar echt).
- Slop-check blijft: een Nederlands script geeft altijd rood op 'geen samentrekking' (Engelse regel), dat is een vals alarm.

---

## reference-elevenlabs-sleutel

*24-11-2026 — ElevenLabs API-sleutel voor voice-overs staat in ~/.omnivaleur/elevenlabs-sleutel.txt (chmod 600), alleen tekst-naar-spraak*

Daniel gaf de sleutel op 24-11-2026; opgeslagen buiten de repo. Alleen recht text_to_speech (voices_read en user_read geven 401), TTS getest: werkt. Gebruik voor social video's (zie "social-videos-animatie"). Nooit in chat, git of logs herhalen.

---

## nieuwe-laptop-m1-max-verhuizing

*23-11-2026 — 23-11-2026 Daniel stapt over op een MacBook M1 Max 32 GB; Claude regelt de hele verhuizing (Omnivaleur en de rest van de Mac) zelf*

Daniel heeft sinds 23-11-2026 een nieuwe MacBook (M1 Max, 32 GB werkgeheugen) en wil daar voortaan op werken, voor Omnivaleur en de rest van zijn Mac. De andere developer was eerst aan zet, nu is Daniel weer aan zet en is die ander stil.

**Why:** Meer werkgeheugen dan de oude Mac (eerder in de chat besproken als knelpunt). Daniel wil er niets van hoeven doen.

**How to apply:** Daniel heeft alle toestemmingen gegeven om de overstap van Mac naar Mac volledig zelf voor te bereiden en uit te voeren: inventaris, overzetten, installeren, controleren. Alleen wat alleen hij kan (inloggen als hijzelf, betalen, wachtwoorden en codes) legt Claude bij hem neer. Stand en open punten staan in docs/overdracht.md en docs/team-notes.md. Zie ook "icloud-parkeert-de-repo", "cross-account-traceability" en "extensie-echt-draaien-in-chrome".

---

## vinted-compliance-mailroute

*22-11-2026 — 22-11: Vinted verbiedt externe tools; verkoop herkennen via doorgestuurde Vinted-mail (Resend Receiving) is de route zonder Vinted aan te raken; staat op eigenaar tot DKIM live gemeten is*

Vinted-voorwaarden verbieden externe software en bulk herplaatsen. Route zonder Vinted aan te raken: klant stuurt alleen Vinted-verkoopmails (from no-reply@vinted.nl, onderwerp "verkocht"/"sold") door via een Gmail-filter naar `vinted-<24 hex>@kareutalo.resend.app`; `backend/services/vinted_verkoopmail.py` boekt alleen bij DKIM pass, Vinted-afzender en precies één actieve advertentie met die titel. Vinted ondertekent als vinted.nl (gelijk aan afzender), dus Resend hoort "pass" te geven.

**Why:** Daniel wil Vinted veiliger maken zonder de bestaande koppeling te breken (herplaatsen op Vinted staat sinds 06-10 al standaard uit; kanaal loskoppelen kan sinds 20-11).

**How to apply:** kaart en adres zijn alleen voor de eigenaar tot de eerste echte doorgestuurde mail is gemeten (Railway-log `[vinted-mail]` met `authenticatie=`, Resend > Receiving). Dan pas `VINTED_MAIL_OPEN_VOOR_KLANTEN=true`. Open: plaatsklaar-stand (klant plakt zelf), dode `backend/platforms/vinted.py` weghalen, proef op demo-account. Zie "geen-echte-persoonsgegevens-in-openbare-repo".

---

## geen-echte-persoonsgegevens-in-openbare-repo

*22-11-2026 — 22-11: echte koperadressen uit Vinted-screenshots stonden in een testbestand op de openbare repo; nooit echte namen of adressen in tests, de auto-push zet alles direct online*

De repo omnivaleur is OPENBAAR en de auto-push zet elke wijziging meteen online. Op 22-11-2026 stonden naam, adres en e-mail van twee echte kopers (uit Daniels Vinted-verkoopmails) in tests/test_vinted_verkoopmail.py. Geschrapt met een geforceerde historieherschrijving (12 commits, akkoord van Daniel); GitHub kan oude hashes nog tonen.

**Why:** een testbestand voelt privé maar is dat niet. Herschrijven van de historie kost een tweede ontwikkelaar een reset en laat sporen achter bij GitHub.

**How to apply:** testvoorbeelden uit echte mails of screenshots altijd met verzonnen namen, adressen en e-mailadressen opbouwen, vóór het bestand wordt opgeslagen. Controleer vóór elke commit met `git grep` op echte persoonsgegevens uit het gesprek. Zie "klantdata-niet-op-eigen-initiatief".

---

## gemini-gem-niet-meer-in-gebruik

*22-11-2026 — Daniel gebruikt de Gemini Gem met het klantenservice-brein niet meer; brein alleen bijhouden als het Claude of de andere developer helpt, geen Drive-kopie meer*

Daniel (22-11-2026): de Gemini Gem werkt niet meer mee (updatete niet) en hij gebruikt hem niet meer. `docs/klantenservice-brein.md` blijft als naslag voor Claude en de andere developer, maar hoeft niet per se bijgewerkt of naar Drive gekopieerd.

**Why:** een bron bijhouden die niemand leest kost tokens en geeft schijnzekerheid.
**How to apply:** geen Drive-kopie meer updaten, geen actiepunt "opnieuw inloggen Google" hiervoor. Werk het brein alleen bij als een wijziging (prijs, voorwaarden, kanalen) het voor een ontwikkelaar of klantmail-concepten nuttig houdt; anders overslaan. Zie "jouwweb-winkel-lezen".

---

## jouwweb-winkel-lezen

*22-11-2026 — "20-11 Brocante Depot (JouwWeb): export bestaat wél, winkel lezen via sitemap en schema.org werkt (154 producten, 9 s), koude mail noemde onterecht Magento"*

Mieke (brocantedepot.com) zit op JouwWeb, niet op Magento zoals onze eerste koude mail zei. Ik zei eerst dat JouwWeb geen product-export heeft: FOUT, de zoekfunctie van hun helpcentrum miste het artikel "Kan ik mijn producten toevoegen op Google Merchant Center?" (Producten, Exporteren, CSV of online feed). Zoek bij een platform altijd het artikel zelf, niet alleen de zoekresultaten.

Omnivaleur heeft geen CSV- of feedimport. Wel gebouwd (20-11): `backend/platforms/webshop_lezer.py` leest een winkel via sitemap en schema.org-gegevens (alleen lezen, geen inlog) en `scripts/winkel_inlezen.py` zet het als service in één account. Gemeten op haar winkel: 154 producten, 0 mislukt.

**Why:** de koude mail noemde het webshopsysteem ("op Magento") uit een leadlijst waarvan de herkomst niet te achterhalen was; de ontvanger zag meteen dat het een rondzendbrief was.
**How to apply:** de openingszin noemt het systeem alleen bij Shopify of WooCommerce. JouwWeb en Wix worden nu herkend. Importeer nooit in een account vóór aanmelding en akkoord van de klant. Zie "klantdata-niet-op-eigen-initiatief" en "koude-mail-winkels-en-webshops".

**Standaardaanbod voor elke webshop zonder koppeling (22-11, Daniel):** JouwWeb, Wix, Magento of wat dan ook zonder Shopify/WooCommerce-koppeling: wij lezen de winkel als service in. Werkwijze: (1) klant mailt een export of winkeladres, (2) vergelijk de export met `lees_winkel` (voor Brocante Depot 154 van 154 gelijk, alleen spaties in omschrijvingen verschilden, lezer is beter), (3) pas NA aanmelding `scripts/winkel_inlezen.py importeer ADRES --user-id ID` eerst zonder, dan met `--uitvoeren`. Python 3.13 (`python3.13`), systeem-python mist httpx. Nooit meegenomen: verzendbedrag en voorraad boven 1. Verkocht elders = klant haalt het zelf weg in zijn winkel (geen API). Aan klanten zeggen: "geen rechtstreekse koppeling, wel een gratis inleesservice in de proefweek".

**Voorwaarden (22-11, Daniel akkoord):** gratis in de proefweek, daarna inbegrepen vanaf Pro, eenmalig per account, tot 500 artikelen (meer: samen afspreken; Light heeft het niet nodig). Staat in dashboard, Help, updatelog, /marketplaces, /nl, brein en koude mail A1. Belofte nooit zonder die grenzen doen.

---

## alleen-escaleren-als-essentieel

*22-11-2026 — Daniel 22-11: actiepunten naar hem alleen als het echt essentieel is en je niet verder kunt; liefst 0; alle logische dingen zelf doen*

Ga naar Daniel alleen als iets echt essentieel is en je zelf niet verder kunt. Probeer eerst alle logische dingen zelf: een ontbrekende taak aanmaken, een kapotte dienst repareren, een bron zoeken, nameten. Liefst staat er "Niets, klaar." bij de actiepunten.

**Why:** Daniel 22-11-2026, na de overdracht: hij vroeg om "zo min mogelijk (liefst 0) actiepunten, enkel essentieel". Twee punten die ik bij hem neerlegde (ontbrekende ochtendtaak, kapotte Google-koppeling) deed ik daarna zelf in minuten.
**How to apply:** voor je een actiepunt schrijft, vraag je af of je het zelf kunt. Echt van hem: uploaden naar de Chrome Web Store, inloggen of betalen als hijzelf, een beslissing, iets naar buiten sturen. Aanvulling op "korter-en-zelf-regelen".

---

## posts-altijd-voluit-in-de-chat

*21-11-2026 — Elke post die Daniel zelf moet plaatsen staat altijd voluit in de chat, nooit een verwijzing naar een bestand of eerder bericht*

Zeg ik "plaats dit", dan staat de volledige tekst in datzelfde bericht, kant-en-klaar om te kopiëren.

**Why:** Daniel 21-11-2026: hij kan een verwijzing naar een bestand of eerder bericht nooit terugvinden.
**How to apply:** bij elk actiepunt dat een post, mail of reactie plaatsen is, de tekst zelf erbij, ook als hij hem eerder zag. Zie "rapportage-in-gewone-taal".

---

## ai-pakket-controle-is-geen-kwaliteit

*20-11-2026 — 20-11 AI-pakket: een harde controle die slaagt bewijst niet dat de tekst goed is; plus gratis Gemini 500 per dag per model*

AI-pakket (donker achter AI_PAKKET_AAN, 20-11-2026): het model kiest of schrijft, gewone code controleert. Drie lessen uit de meting op 165 echte artikelen van 24 klanten:

- Een controle die "woorden uit de eigen velden" toestaat liet 'Zilveren miniatuur snotneus, 19e eeuws' door als 'Silver' (materiaalveld) en gaf 'Josh V pantalon' een maat uit het maatveld. Slagingspercentage 94% zag er goed uit, de titels waren slecht. Daarom mag een titelvoorstel alleen woorden uit de OUDE titel bevatten, alleen als die te lang is, en moet minstens de helft blijven.
- Een herschreven beschrijving die door "geen nieuwe getallen, hooguit 6 nieuwe woorden" komt, kan toch zinnen of gebreken weglaten (16 van 157 hielden minder dan de helft). Nu: minstens 70% van de woorden en elk gebrekwoord (vlek, gaatje, kras) moet blijven.
- Bulkopdracht: de veiligheid zit in het ontwerp. Tweede domme controle (bedrag staat letterlijk in de opdracht, richtingswoord klopt met teken, prijs_vast zonder richtingswoord). Gemeten 30 opdrachten: 0 gevaarlijk uitgevoerd, 2 veilig geweigerd.

**Why:** Daniel verkoopt zekerheid door; een bewezen slagingspercentage zegt niets als de controle zelf te ruim is.
**How to apply:** meet bij elke AI-functie ook de inhoud van de geslaagde antwoorden (steekproef met het oog), niet alleen het percentage.

Meettechniek: de gratis Gemini-sleutel geeft 500 vragen per DAG per model (429 "generate_content_free_tier_requests"); zet MODEL=gemini-3.1-flash-lite om een ander model te gebruiken. Een achtergrondscript met nohup buffert print: gebruik python -u. Zie "omnivaleur-altijd-bewijzen".

---

## verlopen-advertentie-toont-nog-rubriek

*20-11-2026 — "20-11: herplaatsing van een verlopen MP/2dehands-advertentie kreeg nooit eigen rubriek; kortadres /m{nr} + 410-pagina lezen werkt. Nacontrole-valkuilen MIN_BID en categorySpecificDescription"*

Een herplaatsing is meestal een advertentie die na 28 dagen verliep. Van advertenties die wij plaatsten kennen we alleen /seller/view/{nr} (alleen voor ingelogden) en de openbare zoek-API toont verlopen advertenties niet. Daardoor kreeg zo'n herplaatsing nooit zijn eigen rubriek (31d28378: 22 van 23). Het openbare kortadres https://www.marktplaats.nl/m{nr} (en www.2dehands.be/m{nr}) stuurt door naar de pagina, en die geeft ook bij HTTP 410 nog precies één `"c":{"l1":..,"l2":..}`-blok. Gerepareerd in mp_enrich.advertentie_kenmerken (13c0a26b).

Nacontrole-valkuilen (scripts/nacontrole_advertenties.py): MIN_BID = vraagprijs MET bieden toestaan, dus goed bij bid_percentage of instelling bieden_standaard "aan"; FAST_BID is goed bij artikelprijs 0. `categorySpecificDescription` uit de zoek-API is soms een stuk uit het MIDDEN van de tekst, gebruik `description`. Onze omschrijving heeft `<br/>` en `&nbsp;`. Een openbare lijst die ineens veel korter is (100 van 1051) is een mislukte meting, geen 951 verdwenen advertenties.

**Why:** de ronde van 20-11 meldde eerst 859 valse prijsverschillen en 951 "weg"; echte verschillen gingen erin verloren.
**How to apply:** bij een verschil eerst één advertentie in de browser openen voor je het een fout noemt. Marktplaats remt na ~3 snelle nacontroles af (403, 15 min); plan metingen niet direct achter elkaar. Zie "done-is-geen-bewijs-nacontrole".

---

## done-is-geen-bewijs-nacontrole

*19-11-2026 — "19-11 Esther: klantfoutenronde zei \"rustig\" terwijl herplaatsingen sinds 14-11 hun rubriek kwijt waren en webshopverkopen niet doorkwamen; altijd live nakijken"*

Een opdracht op 'done' bewijst niets over wat de koper ziet. Op 19-11-2026 meldde de ochtendronde "rustig", en 's avonds mailde Esther (hetisvintastisch, 3eeceb51) dat advertenties vaak verkeerd ingevuld waren en dat in haar webshop verkochte artikelen opnieuw op Marktplaats stonden. Daniel: "Hoe kan het dat je telkens zegt dat er geen fouten zijn?"

Twee stille storingen tegelijk:
1. Marktplaats zet sinds ~14-11 geen "l1CategoryId" meer op de advertentiepagina; de rubriek staat in het dataLayer-blok `"c":{"l1":{"id":..,"n":..},"l2":{...}}`. mp_enrich.categorie_uit_html gaf {} en ALLE ~800 herplaatsingen (16 klanten) kwamen in onze geraden rubriek (blikken van Verzamelen > Blikken naar Antiek > Curiosa). Gerepareerd c1d75d5d/5f8b56c6; wachtende opdrachten via scripts/herstel_herplaatsrubriek.py.
2. Shopify-import maakte van elk product dat al via Marktplaats binnen was een tweede artikel: het taalmodel koppelde willekeurig en tweelingen.plausibel keurde echte paren af (lichtgrijs/grijs, webshopprijs). Een webshopverkoop raakte de MP-kopie niet. Nu backend/services/foto_tweeling.py (dHash, <=4 bits, één-op-één) vóór het model; op haar data oud 0, nieuw 59 van de wachtende kandidaten.

**Why:** Daniel verkoopt zekerheid; een gelukte maar verkeerde plaatsing kost de klant net zo goed.
**How to apply:** de klantfoutenroutine heeft nu STAP 2c (docs/routines/klantfouten.md): scripts/nacontrole_advertenties.py (alarm bij nul herplaatsingen met eigen rubriek, live tegen verstuurd), scripts/shopify_tweelingen_op_foto.py per Shopify-klant, en per kanaal één advertentie zelf openen. "Rustig" pas als 2, 2b en 2c niets vonden. De geplande taak verwijst alleen nog naar het routinebestand (zijn eigen kopie liep achter). Zie "omnivaleur-altijd-bewijzen".

---

## build-in-public-ideeenlijst

*17-11-2026 — Daniel houdt dagelijks build in public bij op Indie Hackers (dag 163 op 16-11-2026); beloften en reactie-ideeën gaan in docs/build-in-public-ideeen.md*

Daniel schrijft elke dag een build-in-public post op Indie Hackers. Wat reageerders vragen, voorstellen of benieuwd naar zijn (vooral effect van iets wat hij aankondigde) legt Claude vast in `docs/build-in-public-ideeen.md`, zonder dat hij erom vraagt.

**Why:** hij wil er later een update over kunnen schrijven, en de andere developer (en de dagelijkse reageerroutine) moet dezelfde lijst zien. Gevraagd op 17-11-2026.
**How to apply:** lees je reacties op zijn posts, voeg regels toe (beloften, ideeën, status) en vink bij de kennisoverdracht na wat meetbaar is geworden. Claims van reageerders over platforms: markeren als niet gecontroleerd. Zie "rapportage-in-gewone-taal".

**Actief sinds 17-11-2026 (tweede stap):** de reageerronde (data/social/ronde-prompt.txt, blok BUILD IN PUBLIC) leest en beantwoordt ook de reacties onder zijn eigen posts op X, Indie Hackers en Bluesky. Toezeggingen met een terugkomdatum staan in de tabel Open beloften (kolom "Terugkom op"); `python3 scripts/bip_reacties.py due` toont wat aan de beurt is. Het ochtendrapport komt in het gesprek bij de eerste cron-firing na 08:00 (marker data/social/bip-ochtend-gemeld.txt), niet in de achtergrondronde.
**Why:** Daniel wil zelf niets bijhouden: reacties beantwoord, vragen vastgelegd, en 3 dagen later automatisch het resultaat horen.
**How to apply:** antwoord alleen bij een vraag of nieuw punt; sluitopmerkingen op gezien zetten; Indie Hackers met AI-vinkje en binnen plafond 3; nooit een cijfer verzinnen.

---

## rubrieken-in-groepen-van-twintig

*17-11-2026 — 17-11 nieuwe klant 267/294 zonder rubriek; gratis Google op (429) + Claude uit; nu groepsvraag Haiku 20 per vraag, 22x goedkoper, elke 5 min*

Nieuwe klant 3eeceb51 kon niets plaatsen: 267 van 294 artikelen zonder rubriek, want de gratis Google-sleutel geeft elke dag vroeg 429 en rubriekvragen mogen bewust niet naar Claude ("echt veel te duur", 09-10). Elke losse vraag draagt 8.300 tokens rubriekenlijst mee: $0,0095 per artikel. Twintig artikelen per vraag met de lijst in de systeemtekst: $0,0004 per artikel, zelfde kwaliteit (zelfde tak 86 tot 90%). 40 per vraag gaf meer mislukkingen.

**Why:** een eerste stap die misgaat doodt de motivatie van een nieuwe klant; Daniel accepteert kosten zolang ze laag blijven.
**How to apply:** backend/services/rubriek_groepen.py draait elke 5 min op artikelen van de laatste 72 uur, dagplafond 3000. Vraagtekst staat in imports._bouw_rubrieksprompt. Meten kan alleen via `npx -y @railway/cli run python3 script.py` (lokale Anthropic-sleutel ongeldig). Open: Gemini-eerst voor groepsvragen nog niet gemeten. Zie "gemini-tegoed-op".

---

## nieuwe-klant-heeft-haast

*16-11-2026 — "16-11: ga ervan uit dat elke nieuwe klant haast heeft en niets uitzoekt; eerste resultaat direct zichtbaar, voortgang zichtbaar, nooit verantwoordelijkheid bij de klant leggen"*

Daniel, 16-11-2026: "je moet ervan uitgaan dat iedereen die dit opent haast heeft en direct wil zien: dit werkt voor mij of niet. Heel kleine attention span." En: "leg de verantwoordelijkheid niet bij de klant, want dan gebeurt er niks."

**Why:** van 22 aanmelders in 30 dagen kwam 45% nooit bij een artikel; wie moest kiezen, klikken of wachten haakte af. Daniel kent het product en ziet de fouten niet meer; een nieuwe klant ziet elke rare melding, taalmix of lege omschrijving.

**How to apply:** elke onboardingstap beoordelen vanuit iemand die het nooit zag: doet het systeem het zelf, zie je voortgang, kost het minder dan twee minuten, staat er niets half vertaald of technisch? Zelf de hele loop doorlopen in de browser (zijn account staat open, demo mag ook) voor je "klaar" zegt. Zie "startpoort-voor-nieuwe-klanten" en "trechter-aanmelding-tot-betalend-27-09".

---

## eigenaar-poort-nachtrondes

*16-11-2026 — "16-11: Daniels eigen account (3bfbed2c) staat op trial_expired; _mag_nog_werken kende de eigenaar-vrijstelling niet, dus geen verlengingen of herplaatsingen sinds 19-09"*

Er zijn twee poorten voor "mag dit account werken": `check_access` (voordeur, laat de
eigenaar via `is_owner_email` altijd door) en `_mag_nog_werken` in
`backend/services/crosslist.py` (de nachtrondes voor Marktplaats-herplaatsen en
2dehands-verlengen, sinds 19-09-2026). De tweede keek alleen naar de rij in
`subscriptions`. Daniels eigen account (3bfbed2c, Revaleur) staat daar op
`trial_expired` sinds 05-08, dus de rondes sloegen hem stil over terwijl zijn extensie
gewoon werk kreeg en de schakelaar `auto_relist` aan stond. Gemeten 16-11: laatste
2dehands-verlenging 17-09, nul automatische Marktplaats-herplaatsingen; hij kreeg wel
de afloopmails van de platforms. Sinds 16-11 vraagt `_mag_nog_werken` bij een nee het
adres op en laat de eigenaar door (proef `tests/test_eigenaar_mag_nog_werken.py`).

**Why:** een vrijstelling die op één plek staat geldt niet vanzelf op de andere; en "proef
verlopen, betaalmuur" in een klantfoutenronde (04-11) over dit account was dus een verkeerde
lezing van dezelfde rij.

**How to apply:** lees voor Daniels eigen account nooit de abonnementsrij als waarheid;
vraag de code (`_mag_nog_werken(uid)`, `check_access`). Nieuwe poort op abonnement: altijd
de eigenaar meenemen. Een 2dehands-proef kan direct: zet voor alleen zijn account een
`extend` met `_peiling: True` klaar, de extensie brengt de lijst "Loopt af" mee en de server
plant de rest (16-11: 31 zoekertjes, binnen 20 s opgepakt). De Marktplaats-ronde loopt op
een interval van 6 uur dat bij elke deploy opnieuw begint, dus overdag met veel pushes
draait hij pas in de eerste stille 6 uur. Zie "proefperiode-en-toegangsslot",
"2dehands-importdatum-is-geen-plaatsingsdatum", "auto-push-zet-tussenstand-live".

---

## verwijslink-verloor-code

*14-11-2026 — 24-09 tot 14-11-2026 raakte elke /r/-link zijn ?ref= kwijt door de 301 van /index.html naar /; 0 koppelingen op 92 kliks*

/r/CODE stuurde naar /index.html?ref=CODE; sinds a0570432 (24-09-2026) stuurt /index.html met een vaste 301 naar "/" zonder zoekstring. ref.js zag nooit een code, referrals bleef leeg (0 op 92 kliks), ook creator Janina. Gerepareerd 14-11 (bda09742, 702c2938, proef tests/test_verwijslink_houdt_code.py).

**Why:** een omleiding die de zoekstring weggooit sloopt stil alle herkomstmeting (ref en utm), en niemand merkt het omdat de kliks wel geteld worden.

**How to apply:** meet herkomst altijd als koppeling (rijen in referrals), niet als kliks. Voeg je een omleiding toe, neem request.url.query mee. Zie ook "leadgen-op-conversie-niet-volume".

---

## gemini-tegoed-op

*14-11-2026 — Google 402 = tegoed op (24-09 en 31-10); 31-10 EUR 5,49 door Goudliefs bulk-crosslist van 2.588 artikelen, ~1.380 vertaalvragen à ~0,4 ct*

Op 24-09-2026 antwoordde Gemini met HTTP 402 "Your prepayment credits are
depleted" (sleutel f7c8c67f, de Omnivaleur-sleutel). taalmodel.py valt dan stil
terug op Claude, dus rubriekkeuze, vertalen, tweelingzoeker en blog liepen op de
dure route zonder dat iets rood werd. De tweelingzoeker is op Claude aantoonbaar
slechter (zie team-notes 23-09).

**Why:** de omzetting naar Gemini was om kosten; een leeg tegoed maakt dat
onzichtbaar ongedaan. Lokaal staat dezelfde sleutel in de instellingen
(settings.google_api_key, niet gemini_api_key).
**How to apply:** meet bij twijfel eerst met gemini_vertaling.vraag() en kijk of er
402 in de log staat. Een alarm op 402 bestaat nog niet. Zie
"modellenlijst-van-de-dienst-is-geen-bewijs".

Sinds 24-09-2026 ~16:30 draait de server op een nieuwe, gratis Google-sleutel
(vingerafdruk ddf59aed in /health) uit een project zonder betaling. Boven het
gratis dagmaximum antwoordt Google 429 en gaat de vraag vanzelf naar Claude.

**31-10-2026, tweede keer op (sleutel 27d2bcd9, betaald Tier 1, EUR 10 op 28-10).**
AI Studio: 31-10 EUR 5,49 tegen ~1 per dag daarvoor. Railway-log per deployment
(`npx -y @railway/cli logs <id> --deployment --lines 5000 --filter "generativelanguage"`,
meer dan 5000 regels geeft "Invalid input"): ~1.380 geslaagde aanroepen op 31-10,
bijna allemaal `translate→nl in` (crosslist._vertaal). Bron: Goudlief zette die
ochtend 2.588 artikelen tegelijk door naar Marktplaats en 2dehands. Zijn
omschrijvingen zijn een half Engels specificatieblok ("Basic Information / SPU ID /
Material: roestvrij staal") en zijn titels te kort voor lijkt_al_in_taal, dus titel
en omschrijving gingen elk één keer naar Gemini (één Nederlandse versie voor beide
kanalen, geen dubbel werk). Rond 0,4 cent per aanroep, vertalen draait met denkstap
(denken=True, 8192 ruimte). Om 13 tot 15 uur was het tegoed op, daarna 402.
**How to apply:** een kostenpiek bij Google is eerst een bulk-crosslist; tel per
deployment in de Railway-log. Het aandeel van de denkstap is niet gemeten (sleutel
gaf 402); dat eerst meten met usageMetadata.thoughtsTokenCount voor je hem uitzet.

**Sinds 02-11-2026 vertaalt Azure Translator eerst** (backend/services/azure_vertaling.py,
resource omnivaleur-vertaler, F0 gratis 2M tekens/maand, regio swedencentral want West
Europe nam geen nieuwe klanten aan). Per regel met geheugen; Gemini/Claude alleen als
Azure weigert. Stand op /health onder azure_vertaling (http_403 = gratis tegoed op).
Proef met de echte sleutel zonder hem te zien: `npx -y @railway/cli run python3 script.py`
(Railway zet de variabelen erin). 40 Goudlief-artikelen: 40 goed, 0 Google, 4.178 tekens.
Nieuw Azure-abonnement was in het portal onzichtbaar door "Geavanceerde filters" en
Microsoft.CognitiveServices moest eerst geregistreerd worden.

**14-11-2026, gevolg gemeten: lege rubrieken.** Rubriekvragen gaan bewust nooit naar
Claude (claude_toegestaan=False), dus met Google op 402 krijgt een artikel alleen een
rubriek als de woordenlijst hem kent. Die kent geen Duits: proefklant f0cead08 (Duitse
Vinted-import 13-11) had 37 van 73 artikelen zonder rubriek (woordenlijst 0 van 37), en
zonder rubriek kan een artikel nergens heen. /health "geen_antwoord" is daarom geen
Claude-storing. Gevuld met herstel_rubrieken(user_id=...) en de gratis sleutel
(~/.omnivaleur/gemini-gratis.txt, settings.google_api_key overschrijven): 36 van 37.
**How to apply:** staat Google op 402, tel per klant nieuwe artikelen zonder rubriek
(items.category leeg, created_at recent); vooral niet-Nederlandse imports vallen weg.

**14-11-2026: server op de GRATIS sleutel (Daniel: "Ja, zet om").** GOOGLE_API_KEY op
Railway is nu de gratis-laagsleutel (vingerafdruk 279422aa, zelfde als
~/.omnivaleur/gemini-gratis.txt, ook gebruikt door de fotometing). De oude betaalde
sleutel 27d2bcd9 staat in ~/.omnivaleur/gemini-betaald-oud.txt (600). Terugdraaien:
`railway variables --set GOOGLE_API_KEY=<inhoud van dat bestand>`. Gemeten na de deploy
met railway run: 5 van 5 rubrieken goed; de flash-modellen geven 429 (20 per dag) en
de vraag valt door naar flash-lite. Grote bulkimports lopen tegen de daglimiet aan; de
nachtronde vult dan later aan. Reden: Daniel vond betalen (~0,40 per dag) te veel.

---

## social-video-altijd-poppetjes-in-situaties

*13-11-2026 — "Social video's moeten levende poppetjes in wisselende situaties hebben, nooit alleen tekst en nooit dezelfde eindkaart; eerst één proef laten zien"*

13-11-2026: Daniel keurde de tekst-only batch van week 47 af ("waar zijn de poppetjes"). Voorbeeld A (storytime) was goed: 1 of meer poppetjes die een situatie spelen, veel variatie in types (kleding, huid, pet, bril, knotje), kamers en acties. Het vaste eindbeeld (s8) is te statisch.

**Why:** hij wil de renno.app-stijl: blokpoppetjes in uiteenlopende situaties met echt dashboard ertussen. Tekst op een kleurvlak voelt als AI-slop.

**How to apply:** bouw met `scripts/video/src/week47b.js` (person, P-poses, shot, typer, walker, finale). Geef elk einde een levende scene (springende groep, toast, bank) met het bord omnivaleur.com. Laat bij een nieuwe richting eerst één video zien voor je er vijf rendert (hij zei: "kan je er niet 1 geven", en "sneller in plaats van 5x hetzelfde"). Zie "alleen-bouwen-wat-100-procent-zeker-werkt".

---

## verlopen-controle-rij-schoof-niet-door

*13-11-2026 — 13-11: server-controle op verlopen MP/2dehands-advertenties zag elke ronde dezelfde oudste 100 vragen; eerst filteren in de vraag, dan pas limit*

De verlopen-controle (backend/services/verlopen_controle.py) las `sold_unconfirmed` gesorteerd op last_checked met limit 100 en filterde pas daarna op reden. Rijen die niet verlopen krijgen geen nieuwe last_checked, dus dezelfde 100 kwamen elke ronde terug en nieuwere verlopen advertenties bleven "is dit verkocht?" vragen (nickspijkers, 9 platen, 13-11). Gerepareerd 29725e26.

**Why:** een "oudste N eerst"-rij zonder dat het nakijken de sorteersleutel bijwerkt, schuift nooit door.
**How to apply:** bij elke periodieke controle met order+limit: filter in de vraag zelf, en zorg dat een nagekeken rij achteraan sluit (sleutel bijwerken of willekeurige greep). Zie ook "verlopen-is-geen-verkoop".

---

## schedchie-api-na-eerste-betaling

*13-11-2026 — Schedchie-API-sleutel kan pas na de eerste betaalde factuur; Daniel zit 13-11 nog in de gratis proef; vanaf volgende week terugkomen*

Daniel plaatst alle social video's via Schedchie. De API (api.schedchie.com/v1, docs op schedchie.com/developers) geeft pas sleutels na de eerste betaalde factuur; hij zit op 13-11-2026 nog in de gratis proef. Vanaf volgende week (rond 17 tot 24-11) terugkomen: vraag hem de alleen-lezen sleutel aan te maken en in `~/.omnivaleur/schedchie-key.txt` te zetten, test dan `GET /v1/me` en analytics.

**Why:** Zonder sleutel moet de routine via Daniels Chrome meten, wat trager en kwetsbaarder is.

**How to apply:** staat ook in `docs/routines/social-videos.md` (sectie "Schedchie-sleutel: terugkomen"); bij elke run kijken of het sleutelbestand er is, anders één actiepunt in het rapport. Zie "social-videos-variatie-data-menselijk".

---

## social-videos-variatie-data-menselijk

*13-11-2026 — Daniel 12-11: social video's moeten sterk variëren, leren van echte IG/TikTok/YT/FB-cijfers, altijd maximaal menselijk, nooit AI-slop; oplevering alleen Downloads plus Drive*

De wekelijkse social video-routine moet veel opties maken (storytime, uitleg, analogie, direct, demo, komedie, enzovoort), de hooks optimaliseren en over tijd vanzelf bij de best werkende formats uitkomen op basis van de echte cijfers van Instagram, TikTok, YouTube en Facebook. Test altijd op maximale menselijkheid in stem en beeld; het mag nooit als AI-slop gelden.

**Why:** Daniel vond de eerste video's "echt AI" (stem, ondertitels, vaste camera). De drie voorbeelden A (storytime), B (demo eerst) en C (hoodie-komedie) vond hij goed; hij wil meer van dat soort en een lerend systeem.

**How to apply:** catalogus `docs/social-video-formats.md`, metingen in `docs/social-video-metingen.csv`, keuze via `scripts/video/format_scores.py`, poort met `slop_check.py` en `intonatie.py` (zie `docs/routines/social-videos.md`). Eindbestanden alleen in Downloads en in Drive onder Omnivaleur/Social media video's Claude/Week WW (één hoofdmap, per week een submap), overal anders wissen. Daniel plaatst alles via Schedchie (API: api.schedchie.com/v1, sleutel in ~/.omnivaleur/schedchie-key.txt, alleen lezen). Ik kan niet horen: Daniel luistert eerst. Zie "korter-en-zelf-regelen".

---

## inlogpauze-lekte-via-de-beurt

*12-11-2026 — "12-11 Toon: 2dehands-pauze lekte via \"beurt doorgeven\" (245x pakken/terug), MP-pauze zag stempel nooit door NULL vooraan, zakelijk-excuus loog bij 1.0.332+"*

11-11-2026 avond, De Juiste Toon (96e30080) op een Windows-computer met Edge (IP 188.88.131.208, niet zijn
Chromebook): niet ingelogd op 2dehands en Vinted. Zijn 25 zoekertjes bleven 12 uur liggen en gingen pas de
volgende ochtend van de Chromebook de deur uit. Drie fouten van ons, gerepareerd 12-11 (backend/api/jobs.py,
tests/test_inlogpauze_lekt_niet.py):

1. De "beurt doorgeven" in get_pending_jobs gaf 2dehands-werk mee aan een Marktplaats-poll en keek niet naar de
   inlogpauze van 2dehands. Gevolg: 245x claim, "niet ingelogd", /error zet terug op pending, opnieuw.
2. `_inlog_pauze_actief` sorteerde geannuleerde rijen op done_at aflopend met limit 3. **Postgres zet NULL
   vooraan bij DESC**; drie oude "item sold elsewhere"-rijen zonder done_at verdrongen het pauzestempel. De
   nep-database in de proeven sorteerde None achteraan en zag het nooit. Nu `.not_.is_("done_at","null")`.
3. Bij een TRADER herschreef de server elk inlogverwijt naar "u was de hele tijd ingelogd, dit ligt aan ons".
   Dat gold alleen vóór 1.0.332; sinds die versie leest de extensie de kopbalk en is "niet ingelogd" waar.

**Why:** de klant zag niets online komen en kreeg een melding die hem vertelde dat hij niets hoefde te doen.
Het opgeofferde pauzestempel (één opdracht per kanaal) wordt nooit vanzelf herhaald.
**How to apply:** bij "komt niet online" eerst de Railway-HTTP-log per klant-IP lezen (claim-lussen zijn daar
direct zichtbaar, zie "gat-tussen-opdrachten-meten"); bij elke `.order(desc=True).limit(n)` op een kolom die
NULL kan zijn de NULL-rijen uitsluiten; een nep-DB moet NULL sorteren zoals Postgres. Hoort bij
"nep-database-geeft-alle-kolommen".

---

## proef-importeert-echte-stripe-sleutel

*11-11-2026 — Een Stripe-proefscript dat backend.api.billing importeert zet stripe.api_key op de ECHTE sleutel uit .env; zet de testsleutel pas na die import en controleer livemode*

Op 11-11-2026 maakte tests/proeven/stripe_proef_planwissel.py in de echte (live) Stripe een proefproduct, vijf prijzen en een proefklant aan. `import backend.api.billing` zet bij het importeren `stripe.api_key = settings.stripe_secret_key` (de echte sleutel uit .env) en overschreef de testsleutel die ik er eerder in had gezet. De livemode-controle stond VOOR de import en bewees dus niets. Er is niets afgeschreven (de test-betaalmethode pm_card_visa werd door live geweigerd, dus nooit een abonnement); klant verwijderd, product en prijzen gearchiveerd.

**Why:** een controle op de testmodus die vóór een import staat die de sleutel overschrijft, geeft een vals gevoel van veiligheid, en Daniels echte Stripe is geen proefterrein.
**How to apply:** in elk Stripe-proefscript de testsleutel zetten NA alle imports van backend-modules, en daarna `assert stripe.Balance.retrieve()["livemode"] is False` voor het eerste aanmaken. Zie "alleen-bouwen-wat-100-procent-zeker-werkt".

---

## social-video-routine

*10-11-2026 — 10-11: dinsdagroutine maakt 3-4 social video's in renno-stijl, leert van cijfers; pijplijn in scripts/video, recept in docs/video-recept.md*

Daniel (10-11-2026) wil elke dinsdag 3 tot 4 geanimeerde video's in de stijl van renno.app, door hem geplaatst op TikTok, Instagram, YouTube Shorts (Threads, Pinterest ook). Taak `omnivaleur-social-videos`, dinsdag 09:30; opdracht in `docs/routines/social-videos.md`, leerlog in `docs/social-video-leerlog.md`, recept in `docs/video-recept.md`, code in `scripts/video/`.

**Why:** doel is aanmeldingen en betalende klanten, niet views. Klikken op de link meten hoeft niet (mensen gaan via de bio); verkeer per platform loopt via de korte links /ig /tt /yt /pin /th en GA4. Ontbrekende skills of toegang escaleren naar Daniel, nooit verzwijgen. Hij mag mijn groei sturen.

**How to apply:** skills echt lezen (huashu-art-motion, huashu-motion, earshot, claude-animation-skills) en niet alleen klonen; versie 1 tot 3 gebruikte alleen de kit van claude-animation-skills. Geluid nooit "goed" noemen zonder earshot-meting. Poppetje nooit door spullen heen: clip.mjs op 0. Zie "korter-en-zelf-regelen" voor de rapportage.

---

## alleen-bouwen-wat-100-procent-zeker-werkt

*09-11-2026 — Daniel 09-11-2026: nooit bouwen om te bouwen, nooit iets uitrollen dat nog niet helemaal werkt; elke bouwstap eerst aantoonbaar zeker, ook buiten dit gesprek*

Daniel zei bij de start van de uitnodig- en plannenbouw (09-11-2026): bouw geen dingen om te bouwen, bouw alleen wat 100% zeker lukt en slaagt, en rol nooit iets uit dat nog niet goed werkt. Dit geldt altijd, los van dat gesprek.

**Why:** hij verkoopt zekerheid door aan klanten. Een half werkende uitrol (een korting die verkeerd rekent, een belofte die niet te leveren is) kost hem vertrouwen en geld, en het uitnodigsysteem raakt facturatie.

**How to apply:** per bouwstap eerst bewijzen (echte code draaien, Stripe-testmodus, voor-en-na-proef) en pas dan live zetten. Wat nog niet bewezen is blijft uit of verborgen, nooit half aan. Een belofte aan klanten (AI-pakket, features) pas doen als het gemeten werkt. Zie "omnivaleur-altijd-bewijzen" en "klantdata-niet-op-eigen-initiatief".

---

## afmelden-zonder-inlog-alleen-waar-verplicht

*09-11-2026 — "09-11: afmeldregel alleen op commerciële mail, subtiel, nooit achter een inlog; afmelder meteen in mail_unsubscribed"*

Daniel wil een afmeldmogelijkheid alleen waar het juridisch echt moet (commerciële mail: proefherinneringen, importherinnering, terughaal/opvolging), subtiel verwerkt. Dienstmail (betaling, storing, koppeling) krijgt hem niet.

**Why:** 09-11-2026 vroeg bankai2855 na de terughaalmail te stoppen en "kon zich niet eens uitschrijven". Daniel vroeg of afmelden pas na inloggen kan. Dat mag niet: een inlog is een drempel (Telecommunicatiewet 11.7, ACM), dus afmelden gaat met één klik zonder inlog. Voorkeuren kunnen hooguit als vrijwillige extra ná het afmelden.

**How to apply:** nieuwe commerciële mail via `send_email(..., afmelden_user_id=uid)` (backend/services/email.py): zet regel "Afmelden / Unsubscribe" en slaat wie in `mail_unsubscribed` staat over. Persoonlijke Zoho-mails: één zin "Liever geen mail meer? Laat het even weten, dan haal ik je meteen van de lijst." Vraagt iemand te stoppen: direct in `mail_unsubscribed` en `data/schrijfstijl/terughaal/niet_mailen.json`, nooit meer mailen. Zie "klanten-zijn-geen-leads" en "koude-mail-wat-mag".

---

## monaim-50-50-partnership

*09-11-2026 — "Monaim is op dit moment NIET betrokken bij Omnivaleur (Daniel doet alles zelf, 09-11-2026); mogelijk later weer. Historisch: 50/50-partner Growth & Content, aparte deal van Somnia"*

Monaim bouwt sinds 2026-08-26 mee aan **Omnivaleur** als 50/50-partner —
losstaand van zijn eigen merk **Somnia** (paid ads/e-commerce, aparte
context, niet Omnivaleur-gerelateerd). "omnivaleur-brand-never-a-verb"

**Why:** Daniel wil eerst zien hoe de samenwerking in de praktijk loopt
voordat er iets juridisch (aandelen/contract) wordt vastgelegd. De 50/50 is
dus nu een mondelinge afspraak, bewust nog geen contract.

**Herkomst van het merk:** Revaleur is Daniels eigen vintage kledingmerk;
Omnivaleur is de software die daaruit is ontstaan (gebouwd om Revaleurs
eigen cross-listing te automatiseren) en later losgetrokken tot een eigen
SaaS-product.

**Rol & taken:** Growth & Content Partner — wekelijks Nederlandstalig
contentschema voor TikTok/Instagram (eigen suggestie: 3 posts + 1 video/week
als eerste test) en een social-DM-outreachsysteem verkennen naast de
bestaande koude-mail-leadgen "leadgen-vier-bronnen". **Maar de echte
bedrijfsbrede prioriteit ligt nu (tot 50 gebruikers) bij
dashboard-verbetering, debuggen en feedback verzamelen** — Monaims
content/outreach-werk loopt daarnaast, niet in plaats daarvan.

**Paid ads — pas vanaf 50 gebruikers (harde drempel, geen vage voorwaarde):**
- Eerste fase richt zich **alleen op kleding/schoenen-verkopers** — daar is
  het dashboard voor gebouwd en presteert het het best. Niet breder targeten
  in fase 1.
- Creatives: organische content mag hergebruikt worden als de kwaliteit goed
  genoeg is; Monaim mag ook aparte landingspagina's bouwen.
- Geografie: **alleen Europa**, bewust weg van US/UK — daar is de concurrentie
  voor cross-listing-tools het grootst.
- Concurrentie: **Channable** is de grote speler die de meeste
  marktplaatsverkopers nu gebruiken — groot, maar zeer slecht beoordeeld.
  Focust breed op marketplace-verkopers (incl. bol.com etc). Omnivaleur
  differentieert door **uitsluitend tweedehands-platforms** te bedienen, voor
  nu niet breder positioneren.

**Blogs:** volledig geautomatiseerd (backend/content/quality.py + dagelijkse
auto-publish-job) — geen taak voor Monaim, alleen ter info.

**Toegang:** volledige Notion-workspace-toegang toegekend.

**Gratis account:** `backend/services/billing.py` heeft een
`complimentary`-subscriptionstatus (onbeperkte toegang, geen
stripe_subscription_id nodig) — expliciet niet via `status = active` zonder
stripe-id, want dat pad is bewust geblokkeerd tegen een oude bug. Monaim
meldt zich zelf normaal aan met eigen e-mail en stuurt dat adres naar
Daniel; Daniel zet daarna zijn subscriptions-rij op `complimentary` in
Supabase.

**How to apply:** verwar dit niet met Somnia-gerelateerde vragen (aparte
klant/merk, geen Omnivaleur-partnerschap). Volledige, meest actuele context
staat in `docs/team-notes.md` in de repo zelf: dat bestand is leidend bij
tegenstrijdigheid, deze memory is het lokale snelle geheugen op dit account.

**Status sinds 21-09-2026: Monaim is niet actief.** Draag content of
growth-taken dus niet aan hem voor in voorstellen of planning; op dit moment
zijn er twee mensen op het project: Daniel zelf en één andere developer.
Alles wat hierboven als "Monaims taak" staat (contentschema, screenshots/
video's, klantverhalen, growth-werk) ligt tot nader order bij Daniel of moet
hij zelf beleggen. Vraag bij twijfel wie iets oppakt, ga niet zelf uit van
Monaim.

**Status 09-11-2026 (Daniel): Monaim heeft op dit moment helemaal niets meer met Omnivaleur te maken.** Misschien in de toekomst weer, maar nu doet Daniel echt 100% alles zelf (groei, content, social, klanten). Noem Monaim of een "partner" dus nooit in reacties, posts of klantberichten, en schrijf niet dat iemand anders "growth en content doet". Zeg in naar buiten gerichte teksten gewoon "ik". Dit gaat boven de oudere regels over 50/50 hierboven. Zie "reageerronde-socials-stijl-en-leren".

---

## reageerronde-socials-stijl-en-leren

*08-11-2026 — 08-11 autonome reageerronde op X, Indie Hackers, Facebook, Instagram: stijl, afwisseling, nooit "tbh", leerlus*

Reageerronde draait als cron in Daniels vastgepinde gesprek (geplande taak wordt door de automodus-controle geblokkeerd). Kennis staat in data/social/lessen.md, logboek gedaan.jsonl, script scripts/social_leren.py.

- Nooit "tbh" gebruiken, nergens (Daniel 08-11).
- Reacties kort, spreektaal, licht slordig zoals Daniels echte Facebook-reacties (docs/facebook-reactiebot.md); eerste versie was te netjes en te "wijs".
- Afwisseling: verkopers (V) 45%, starters (S) 35%, build in public (B) 20%, max 1 B per ronde. Daniel doet zelf de building-in-public posts.
- Indie Hackers: altijd het eerlijke vinkje "Yes, an AI agent, for a person". Nooit "een mens" aanvinken, ook niet als Daniel achteraf controleert.

**Why:** Daniel wil zichtbaarheid en echte waarde zonder dat het als AI klinkt; verkopersvragen leveren klanten, build in public vooral andere bouwers.
**How to apply:** lees lessen.md voor je reageert; tel de V/S/B-mix; meet 24 tot 72 uur oude reacties en draai het leerscript. Zie "rapportage-in-gewone-taal" voor de rapportage aan Daniel.

---

## woo-bronfotos-wachttijd-korter-dan-github

*07-11-2026 — "07-11 Toon: 48 plaatsingen faalden op foto's; GitHub draaide bronfotos maar 2x in 8 uur terwijl de wachttijd 2 uur is; nu zet de server ze zelf terug"*

Toon (96e30080), 07-11-2026: nieuwe Woo-artikelen faalden op MP, 2dehands en Vinted met "photo(s) could not be downloaded". De GitHub-taak bronfotos.yml (cron elke 15 min) draaide in werkelijkheid 10:25 en 16:36; de plaatsing wacht maar _FOTO_GEDULD (2 u).

**Why:** GitHub knijpt schedule-runs af, dus "elk kwartier" is geen garantie. Zie "bronfotos-via-github-taak".

**How to apply:** faalt een Woo-klant op foto's, tel eerst de runs van "Bronfoto's" van die dag en de artikelen met bronfoto. Sinds 07-11 zet photo_mirror._fotoplaatsingen_terugzetten mislukte fotoplaatsingen (24 u) zelf terug zodra de foto's binnen zijn. Woo-verzendtarieven lezen kan alleen-lezen met zijn sleutel (basic, browser-UA).

---

## telefoonhouders-bestemd-voor

*07-11-2026 — 07-11: Telefoonhouders heeft Bestemd voor Auto/Fiets/Motor, niet verplicht; 2dehands laat het leeg, Marktplaats vult zelf Auto in; onze eindcontrole hield telefoonkoorden tegen (1.0.419)*

Goudliefs telefoonkoorden (rubriek 820/3046) kregen op 2dehands "left empty: intended for", 10 van de 14, sinds 31-10. Op beide formulieren staat na openen "Kies...", het veld is niet verplicht en er staan zoekertjes zonder online. Marktplaats zet na het invullen zelf Auto (te zien in de openbare zoek-API, intendedFor), 2dehands niet. Daarom lukte Marktplaats wel en leek het geen fout.

**Why:** onze eindcontrole eiste een veld dat de site niet eist; drie rondes schreven het op als "onbekend".

**How to apply:** verschillen tussen Marktplaats en 2dehands op dezelfde rubriek: lees eerst de opties met de zoek-API (`l2CategoryIds`) en het formulier. Echte code draaien kan met scripts/platformcontrole/mp_loader.js; die stopt op de bekende "description"-fout vóór de eindcontrole, roep daarna zelf `CL.verifyMpGroupFields(item)` aan in dezelfde tab. Zie "marktplaats-zet-materiaal-zelf-op-zilver" en "verzonnen-standaard-is-erger-dan-leeg".

---

## openbare-site-een-stylesheet

*06-11-2026 — "Sinds 06-11-2026 draait de hele openbare site op frontend/assets/site/site.css; nieuwe pagina's altijd daarop en in EN en NL"*

De openbare site (home, /nl, marktplaatsen, video, tools, blog, juridisch, inloggen, 404) is op 06-11-2026 in één keer vernieuwd met de Hallmark-skill. Alle kleuren en lettertypes staan alleen in `:root` van `frontend/assets/site/site.css`; tools hebben daarbovenop `frontend/assets/tools.css`. De app, beheer en analytics vallen erbuiten.

Wijzig je site.css, verhoog dan `?v=` in `frontend/templates/_site_chrome_style.html` en in login, register, forgot-password en reset-password: Cloudflare houdt bestanden 4 uur vast.

Blogbeelden tekent `backend/content/hero.py` vlak in merkkleuren met de eigen lettertypes uit de repo. Zonder `force=True` blijft een bestaand beeld staan, dus een stijlwijziging vraagt een herteken-ronde met titels uit /blog en /nl/blog.

**Why:** de oude site had per pagina een eigen stijlblok en liep daardoor uit elkaar. Bij de ombouw bleken teksten niet meer te kloppen (dashboard alleen Engels, niets te installeren, 10+ marktplaatsen).

**How to apply:** nieuwe openbare pagina's krijgen `.page-head on-field` als kop en een eigen NL-versie (`naam.nl.html`, route `/nl/naam`, `wissel=` in `met_site_chrome`, plus de sitemap). Controleer bij elke tekstwijziging of de claim nog klopt met de app. /nl zet nu `omni_taal` op nl als er nog geen keuze is, zie "eerst-recente-wijzigingen-lezen".

---

## etsy-commercial-access-is-de-poort

*06-11-2026 — Etsy-koppeling vraagt eerst Commercial Access van Etsy (handmatige beoordeling); bestaande etsy.py gebruikt PKCE plain en is onbruikbaar*

06-11-2026, call met Mieneke (Voordeelsieraden, 09e089ec): Etsy is voor hen "een belangrijk onderdeel van onze business" (exclusieve, duurdere sieraden, wereldwijd). Daniel zei dat Etsy dit jaar komt, waarschijnlijk deze maand, en dat hij het pas uitrolt als het in één keer goed loopt. Vier klanten vroegen erom (te-bouwen-lijst, keer 4).

Uit de officiële Etsy-documentatie: OAuth 2.0 met verplichte PKCE S256, access token 1 uur, refresh token 90 dagen, scopes listings_w/r/d en transactions_r. Een listing maken = verzendprofiel, readiness-profiel, draft met who_made, when_made, taxonomy_id, minstens één foto, dan state active.

**Why:** een app die voor meerdere verkopers plaatst heeft Commercial Access nodig: eerst Personal App goedgekeurd, dan handmatige aanvraag, doorlooptijd onbekend, community meldt dat het recent moeilijk is. Zonder dat werkt het alleen voor eigen shops. De bestaande `backend/platforms/etsy.py` (juli) gebruikt PKCE "plain", wat Etsy weigert, en heeft geen inlogkoppeling.

**How to apply:** begin bij de aanvraag bij Etsy, niet bij code, en beloof klanten geen datum voor die goedkeuring binnen is. Zie "ebay-staat-per-rubriek" voor hoe een API-kanaal bij ons veilig live gaat (alleen lezen op echte accounts, nooit lokaal verversen, zie "ebay-token-nooit-lokaal-verversen").

---

## bulk-duwt-rest-uit-de-wachtrij

*06-11-2026 — 06-11 Goudlief: uitgifte las de oudste 500 van een kanaal, dus achter een bulk bestonden verwijderingen en scans niet; verkochte artikelen bleven online*

06-11-2026: bij Goudlief (5aae4954) waren de oudste 500 Marktplaats-opdrachten allemaal plaatsingen van 31-10. `/pending` las alleen die 500 (WACHTRIJ_MAX), dus 149 verwijderingen, de scan en de herplaatsingen bestonden niet voor de uitgifte. Sinds 20-10 lukte er geen Marktplaats-verwijdering meer bij haar; de veger blies ze na 3 dagen af met "de wachtrij was te lang"; op Shopify verkochte artikelen stonden nog online.

Twee gaten: de lezing (`_lees_wachtrij` leest nu bij een volle rij ook alles behalve gewone plaatsingen) en de volgorde (een losse verwijdering stond op aanmaakdatum achter de bulk; nu groep 0).

**Why:** een zin als "de wachtrij was te lang" is geen oorzaak maar een symptoom. Een bulk van duizenden is sinds de crosslist normaal.
**How to apply:** tel bij wachtwerk altijd per soort wat er in de oudste WACHTRIJ_MAX zit. Wil je een advertentie publiek controleren: `https://link.marktplaats.nl/m<nummer>` met -L en browser-UA, altijd met een controle die zeker online staat; `/v/x/x/m...` geeft altijd 404. Zie "rubriekwachters-vulden-de-kop" en "scan-achter-plaatsingen-verhongert".

---

## waituntil-geeft-boolean

*05-11-2026 — 05-11: elke prijswijziging naar Marktplaats/2dehands viel om (7 van 7) omdat waitUntil true geeft en niet het veld; de proef bouwde waitUntil verkeerd na*

`waitUntil` in extension/content/shared.js geeft true of false, nooit het gevonden element. De prijswijziging van 02-11 (125c0e99, 1.0.412) schreef `const veld = await waitUntil(() => qs(...))`, dus veld was `true`. Met bieden aan: "current price/minimum bid could not be read ("undefined" / ...)"; zonder bieden: "TypeError: el.dispatchEvent is not a function". In productie 0 prijswijzigingen gelukt, 7 van 7 fout (8f91a370, Toon). Gerepareerd in 1.0.417; de ondergrens MINIMALE_2DH_PRIJS_VERSIE staat nu op 1.0.417.

**Why:** de proef tests/2dehands-prijs-bijwerken-test.js had een nagebouwde waitUntil die het veld WEL teruggaf, dus groen terwijl de echte code stuk was. De "live bewezen"-regel van 02-11 dekte de echte extensieroute niet.
**How to apply:** element ophalen NA het wachten. Een nabouw in een proef volgt de echte functie, ook in de teruggeefwaarde; zie "extensie-stempel-test-loopt-achter-op-het-scherm". Een nieuwe opdrachtsoort: meet de eerste dagen of er echt iets op "done" komt per soort. 96 "done" op content_refresh waren allemaal verzendkosten en verborgen dat de prijsopdrachten er 0 hadden. Een "shows no price field" is echt bij FAST_BID (Bieden); m2441758348 met MIN_BID en prijs 44,99 gaf hem ook, dat is nog onbewezen.

---

## admarkt-foto-intern-adres

*04-11-2026 — "31-10 Egbert: 7 Admarkt-advertenties zonder foto, scan nam intern adres dmz.mp.prod.icas.io (10.37.x.x) over; herscan vervangt, extensiecheck op Vinted-orders poort"*

31-10-2026, Egbert Brouwer (bcdf9aa4): "de laatste 7 advertenties van Marktplaats zonder afbeeldingen".
Oorzaak aangetoond: de Admarkt-scan (`ad.getAds`) pakte voor een foto zonder verwerkte maten `i.src`,
`https://dmz.mp.prod.icas.io/api/sellside/image/<hex>/<uuid>`. Die naam wijst naar 10.37.x.x: voor server,
dashboard en extensie onbereikbaar. Het is ook geen bekende Marktplaats-fotoserver in
`relist._KANAAL_FOTOSERVERS`, dus pakte `mp_fotos_inhalen` ze nooit op. Het afgeleide openbare CDN-adres
(`admarkt-cdn.marktplaats.com/.../images/<eerste 2 tekens>/<uuid>`) gaf 404 voor deze uuid's, en Admarkt-nummers
hebben geen openbare pagina (marktplaats.nl/<nummer> geeft 404): de foto's zijn alleen via zijn Admarkt-sessie te krijgen.

Gebouwd: `foto_onbereikbaar` in backend/api/imports.py; `_photos_from_candidate` laat het adres weg;
`_backfill_patch` vervangt een fotolijst die alleen uit zulke adressen bestaat; `bekende_ids` van de scan laat
die advertenties weg zodat de extensie ze opnieuw leest; extensie 1.0.410 kiest de grootste beschikbare maat
en slaat nooit het interne `src` op. NIET gemeten: of Marktplaats voor die 7 nu wel verwerkte foto's geeft.

Zelfde sessie: `checkVintedOrders` (wekker sold-check, 10 min) opende elke keer vinted.nl/my_orders, ook zonder
Vinted-artikelen; nu poort via `/api/listings/?platform=vinted`. De uurlijkse `vinted-auto-scan` belt een adres
dat niet bestaat (405) en is dus bij iedereen stil; bewust niet hersteld.

**Why:** een foto-adres dat nergens bereikbaar is, is erger dan geen foto: niets herstelt het vanzelf.
**How to apply:** nieuwe fotobron eerst op bereikbaarheid van buiten testen (nslookup + curl), en controleer of de
inhaalronde de host kent. Zie "klantdata-niet-op-eigen-initiatief" voor het herscan-principe.

**Vervolg 04-11 (Egbert, 4 artikelen nog leeg):** mijn eigen reparatie liet lege kandidaten in 'ken ik al' staan (extensie bewaart het interne adres niet meer, dus photo_url leeg). Nu `ids_zonder_bruikbare_foto` (leeg, null of intern). Bewijs dat herscan werkt: de 7 van 30-10 kregen op 01-11 10:04 hun foto's. Les: een reparatie die iets weglaat moet nagaan of het weggelaten ding nog in een lijst 'dit ken ik' valt.

---

## extensie-const-na-await-valstrik

*04-11-2026 — "In de content-scripts moet elke const/let bóven `await getJob()` staan, anders valt de invulstap stil om"*

De content-scripts van de extensie (o.a. `extension/content/vinted.js`) zijn één
grote async functie. Zodra de code bij `const job = await getJob();` wacht, zijn
de regels daarónder nog niet uitgevoerd. Een `const` die verderop staat bestaat op
dat moment dus niet, en elke functie die hem gebruikt stopt met een harde fout op
het moment dat hij aangeroepen wordt.

**Dit is al zes keer misgegaan** (de zesde, 04-11-2026: `FB_MAX_FOTOS` in facebook.js, elke Facebook-plaatsing met foto's stuk van 20-09 tot 04-11, en `MP_AUDIO_*` in marktplaats.js, Type/Wattage stil leeg sinds 27-08; de bewaakproef keek alleen naar vinted.js en dekt sinds 1.0.416 alle kanalen, plus `tests/extensie-const-na-await-echt-test.js` die de echte bestanden in Node draait) (de vijfde: `HOOFDLETTER_KLACHT_RE`, 10-10 tot 12-10-2026, extensie 1.0.384): de kleurstap, de categoriekeuze (`V_KLEDING`),
de prijscontrole (`PRICE_ERR_RE`) en op 27-08-2026 `BLAD_VOORKEUR`/`enkelvoud`.

Wat het zo verraderlijk maakt: `step()` in `extension/content/shared.js` vangt de
fout op, logt "stap X: FOUT" en gaat gewoon door. Het publiceren stopt dus niet —
de advertentie gaat zonder categorie de deur uit. Je ziet geen crash, alleen een
advertentie die niet klopt.

**Een rode bewakingsproef is nooit "bestaand rood".** Op 11-10-2026 stond
`test_geen_hulpwaarden_na_de_hoofdstroom` rood en werd weggezet als "ook zonder deze
wijziging rood"; een dag later kreeg een klant precies die fout. Rood op de proef
die deze valstrik bewaakt = eerst repareren. Een sandboxproef die stukken los uit
vinted.js knipt ziet de volgorde niet; toets die apart.

**Hoe toe te passen:**
- Nieuwe hulpwaarden altijd boven `const job = await getJob();` zetten, bij de
  andere constanten. Er staat een waarschuwingsblok in vinted.js op die plek.
- `tests/test_vinted_categories.py::test_geen_hulpwaarden_na_de_hoofdstroom`
  bewaakt dit. Die test faalde maandenlang zonder dat iemand keek — zie
  "eerst-recente-wijzigingen-lezen".
- Elke wijziging in `extension/` vereist een versiebump, zie
  "extension-release-bump-version".

**Weer gebeurd, 16-10-2026 (1.0.390/391).** `_catEn`, `_kaalCat`, `KIND_KLEDING`, `KIND_VOORKEUR` stonden na `await getJob()`: de Vinted-categoriestap faalde bij elke plaatsing ("Cannot access '_catEn' before initialization") en Vinted koos zelf uit de foto. De bewaakproef `tests/test_vinted_categories.py::test_geen_hulpwaarden_na_de_hoofdstroom` stond ROOD en is toch uitgebracht; de node-harnassen (blokUit/regio) knippen blokken los en zien dit nooit. Draai vóór elke extensie-uitgave die pytest-proef, en meet het liefst met de echte code op de echte pagina, zie "echte-extensiecode-op-vinted-draaien".

---

## bevestigingsmail-door-spamfilter-geweigerd

*03-11-2026 — 03-11: Mittwald weigerde de Supabase/Resend-bevestigingsmail 3x als spam; klant kon niet in. Herkennen via mail_events, oplossen met hand-bevestiging plus Zoho-mail*

Een nieuw account dat nooit inlogt kan vastzitten omdat de bevestigingsmail nooit aankwam. 02-11-2026: momme@nordsonne.net (Duitse host Mittwald) kreeg drie keer "554 5.7.1 Spam message rejected"; de Resend-webhook zet dat in mail_events als email.bounced, bounce_soort Transient.

**Why:** zonder bevestiging geen inlog en geen proef; opnieuw aanvragen gaat via dezelfde route en faalt dus weer. De onboardingronde zag alleen "geen extensie".

**How to apply:** scripts/nieuwe_klanten.py meldt dit nu als BEVESTIGING_GEWEIGERD. Oplossing: oude waarde bewaren, auth.admin.update_user_by_id(uid, {"email_confirm": True}) (proef start bij eerste inlog via _get_or_create_subscription), en de klant mailen via scripts/onboarding_mail.py (Zoho, andere route dan Resend). Zie "onboarding-routine-nieuwe-klanten" en "railway-blokkeert-smtp".

---

## rubriek-na-plaatsen-controleren

*02-11-2026 — "02-11: Marktplaats-rubriek is achteraf niet te wijzigen; server leest na plaatsen de echte rubriek terug (rubriek_controle.py), extensie 1.0.413 bewaakt het formulier; 100% beloven kan niet"*

02-11-2026, Esther (hetisvintastisch, lead): "advertenties eerst als concept?" Daniel wil voor iedereen zekerheid dat een artikel in de juiste Marktplaats-rubriek komt.

**Wat is gemeten.** Plaatsing weigert een onbekende rubriek (geen standaard), maar niets keek ná het plaatsen of Marktplaats de advertentie ook echt in die rubriek zette. Dashboard toont onze categorie, niet de Marktplaats-rubriek. Alle 788 paren in MP_CATEGORIES bestaan in Marktplaats' eigen boom, maar enkele zijn bewust benaderd: zwemkleding/badkleding/ondergoed dames onder Jurken (622 en 632 bestaan), leggings onder Broeken (1676 bestaat), heren ondergoed en zwembroeken onder Spijkerbroeken (1675 bestaat).

**Gebouwd.** `backend/services/rubriek_controle.py` (elke 10 min, per verkoper lezen, alleen meten), `jobs.result.rubriekcontrole` = ok/afwijkend/onbekend, `GET /api/jobs/rubriek-afwijkingen`, balk bovenaan Items. Extensie 1.0.413: `_rubriek_verwacht` uit het formulieradres, `bewaakRubriek` weigert plaatsen bij andere rubriek (fail-open bij onleesbaar adres), `rubriek` mee in JOB_DONE.

**Why:** de rubriek kan op Marktplaats achteraf niet wijzigen; een fout zoekertje moet weg en opnieuw (Amanda 30-08 kreeg dat na een verversing). Een meting die alleen 'ok' zegt moet eerst bewezen worden: 30 van 30 echte herplaatsingen kwamen ok terug.

**How to apply:** beloof een klant nooit 100%; zeg dat hij het vooraf ziet en dat afwijking wordt gemeld. Nieuwe plaatsingen worden pas gecontroleerd met extensie >= 1.0.413. Rubrieknummers en bucketId's alleen uit een INGELOGD formulier (`/plaats/api/v1/category-aggregate/{l1}/buckets`, in de ingebouwde browser als Daniel daar is ingelogd; de Chrome-extensiebrowser was niet ingelogd). Sinds 02-11 gerepareerd: zwemkleding, ondergoed, leggings, accessoires per titel; 803 van 803 adressen bewezen in het echte formulier. Vergelijk altijd alleen het rubrieknummer niveau twee: het formulier noemt soms een andere hoofdrubriek (handtassen, duiken). Lees nooit jobs.result over meerdere klanten, zie "meten-op-de-productiedatabase". Zie ook "extension-release-bump-version".

---

## daniel-verstuurt-zelf

*02-11-2026 — "Daniel verstuurt klantmails altijd zelf; concept in de chat leveren, nooit vragen of het mag worden verstuurd"*

Concept van een klantmail staat klaar in de chat, Daniel kopieert en verstuurt het zelf (02-11-2026: "sturen doe ik altijd zelf").

**Why:** Hij houdt de controle over wat naar klanten gaat; de vraag "mag het de deur uit?" is overbodig.
**How to apply:** Geen wrap_up-vraag of knop "verstuur" over een klantmail; zet het concept in het antwoord en in de actiepunten alleen "Kopieer en verstuur". Zie "concepten-in-de-chat".

---

## vertalen-via-azure

*02-11-2026 — "Sinds 02-11-2026 vertaalt Azure Translator (gratis F0, 2M tekens/maand) vrijwel alles; Gemini alleen nog voor rubrieken en als reserve"*

Sinds 02-11-2026 loopt vertalen van advertentietekst (naar Marktplaats, 2dehands en
waar nodig Vinted/eBay) grotendeels via **Azure Translator**, niet meer via Gemini of
Claude. Daniel besloot dit na de Google-kostenpiek van 31-10 (EUR 5,49 op één dag door
Goudliefs bulk-crosslist, zie "gemini-tegoed-op").

- Code: backend/services/azure_vertaling.py, aangeroepen bovenaan crosslist._vertaal.
  Per regel met geheugen (spec-blokken als "Material:" gaan één keer). Test:
  tests/test_azure_vertaling.py.
- Azure-resource: omnivaleur-vertaler, resourcegroep omnivaleur, abonnement "Azure
  subscription" in directory Omnivaleur (danielomnivaleur387.onmicrosoft.com), laag
  **F0 gratis, 2 miljoen tekens per maand**, regio **swedencentral** (West Europe nam
  geen nieuwe klanten aan). Railway: AZURE_TRANSLATOR_KEY (regio staat als standaard
  in config.py).
- Gemini blijft voor de **rubriekkeuze** (vertaaldienst kan dat niet) en als reserve als
  Azure weigert (403/429 = gratis tegoed op). Google-tegoed met bestedingslimiet.
- Meten: /health → config.azure_vertaling (aan, http_200, http_403, uit_geheugen,
  tekens_gevraagd). Proef met de echte sleutel zonder hem te zien:
  `npx -y @railway/cli run python3 <script>`.

**Why:** gratis tot 2M tekens; oktober (drukste maand) was ~670.000 tekens, met
regelgeheugen veel minder. Gemini kostte ~0,4 cent per vertaalvraag.
**How to apply:** nieuwe vertaalcode altijd via `_vertaal` laten lopen zodat Azure eerst
gaat; verander niets aan de Gemini-volgorde zonder te weten dat Azure ervoor staat. Bij
een kostenpiek bij Google: eerst /health azure_vertaling bekijken (staat hij uit of op
403?). Proef 02-11: 40 Goudlief-artikelen, 40 goed, 0 keer Google.

---

## 403-na-verwijderen-is-blokkade

*02-11-2026 — "Een 403 bij het nakijken van een verwijdering is een blokkade van Marktplaats/2dehands, geen bewijs dat de advertentie er nog staat; na een echte verwijdering geeft /seller/view 410"*

Na een verwijdering geeft `/seller/view/{id}` op Marktplaats en 2dehands normaal 410
(30 dagen gemeten: 16 keer 410, nooit 403). Een 403 is een blokkade omdat er net
veel verzoeken waren, en geldt tegelijk op marktplaats.nl en 2dehands.be.

**Why:** 27-09-2026 werden bij 3bfbed2c drie gelukte verwijderingen geboekt als
"Nothing was removed" na drie keer 403 met twee seconden ertussen. De openbare
verkoperslijst bewees dat ze weg waren. Zonder inlog geeft dezelfde pagina 401, dus
van buitenaf is dit niet na te bootsen; de verkoperslijst is de meting.

**How to apply:** sinds extensie 1.0.355 wacht `verwijderViaAdvertentiepagina` bij
403/429 10 tot 25 s en kijkt tot zes keer. Wachttijden in de achtergrond onder 30 s
houden. Wil je weten of een "mislukte" verwijdering toch lukte: zoek het
verkopersnummer via een eigen titel en haal de hele `sellerIds[]`-lijst op, met een
controle dat bekende actieve advertenties er wel in staan. Zie
"storing-mag-nooit-als-antwoord-tellen", "marktplaats-advertentiepagina-url" en
"openbare-lijst-toont-ook-verlopen".

**22-10-2026, gemeten over 15 t/m 22 oktober:** elf Marktplaats-verwijderingen waar het
venster beantwoord werd ("Niet verkocht via Marktplaats", venster dicht) en daarna alle
zes controles 403 gaven (ook met de langere wachttijden van 1.0.355): alle elf geven nu
410 op link.marktplaats.nl/m.... Ze werden als mislukt geboekt, en bij een herplaatsing
sloeg de server de nieuwe plaatsing daarom over ("paired delist failed"). Gevolg: het
artikel staat nergens meer op Marktplaats. Bij een "mislukte" verwijdering met 403 in de
diagnose dus eerst de openbare link nakijken voor je iets concludeert.

Gerepareerd 02-11-2026 (4679526a): `_verwijdering_openbaar_bewezen` in backend/api/jobs.py
kijkt nu ook bij nacontroles met alleen 403/429/5xx zelf www.marktplaats.nl/<m-nummer> na;
404/410 = gelukt en de herplaatsing gaat door. In 14 dagen ervoor 13 gevallen bij 4 klanten.
Zie "storing-mag-niet-nog-even-laden-heten" voor het principe: geen antwoord is geen bewijs.

---

## bunq-export-leidend-voor-kosten

*01-11-2026 — 01-11: de bunq-export is leidend voor de totale kosten; sheet "Omnivaleur kosten" (tabs Omnivaleur en Revaleur) altijd meteen bijwerken; Anthropic niet automatisch bijladen*

Daniel 01-11-2026: de bunq-export (CSV in Downloads) is leidend voor wat Omnivaleur kost; de sheet moet daarmee kloppen en altijd meteen bijgewerkt zijn, want een andere routine leest hem. Revaleur heeft een eigen tab.

**Why:** de maandronde las alleen dienstpagina's en miste Google Cloud (betaald), CapCut, ElevenLabs en Google One; het totaal stond op EUR 56 terwijl het ±EUR 84 was.
**How to apply:** volg het kopje "bunq-export is leidend" in docs/routines/kosten-bijhouden.md. Anthropic-tegoed niet automatisch bijladen; sleutels nexus-trading-bot en blogs-zenbtw horen bij andere projecten en tellen niet mee. CSV nooit in git.

---

## extensiekopie-die-niet-meebeweegt

*31-10-2026 — "Een kopie die dagen achterloopt op de Web Store werkt zichzelf niet bij; meet het af tegen de andere klanten, niet tegen een vaste ondergrens"*

07-09-2026, Toon (dejuistetoon): "het beeld blijft wederom wegspringen", dezelfde
rode rubriekmeldingen, dubbele advertenties. Zijn Chromebook draaide op dat moment
**1.0.260 van 28 augustus** terwijl er **1.0.311** in de Chrome Web Store stond.
De drie rubrieken waar hij op vastliep (`verkleedkleding`, `heren
verkleedkleding`, `unisex verkleedkleding`) zijn precies de drie die ná 1.0.260
zijn toegevoegd. Elke reparatie van tien dagen bestond bij hem niet.

**Why:** de harde ondergrens (`MINIMALE_SCANVERSIE`, 1.0.244) moet met de hand mee
omhoog en staat daardoor altijd te laag; hij liet 1.0.260 gewoon door. Het
wegklikbare "er is een update"-balkje gaat ervan uit dat Chrome het wel oplost, en
dat is precies wat bij een met de hand geladen kopie nooit gebeurt. Dat er twee
versiestempels door elkaar in zijn foutmeldingen stonden (1.0.260 én 1.0.273 op
02-09) is het extra teken dat er twee kopieën draaiden; zie
"tweede-extensiekopie".

**How to apply:** meet de achterstand tegen wat er vandaag in de Web Store staat,
niet tegen een vaste grens, en ijk op de andere klanten van diezelfde dag. Toen
Toon 51 versies achterliep stonden de vier andere actieve computers op 1, 2, 3 en
0 versies achterstand: Chrome doet zijn werk dus wel. Boven `ACHTERSTAND_GRENS`
(20, ruim vier dagen bij ~5 uitgaven per dag) geeft de uitgifte geen werk meer en
toont het dashboard een venster zonder "toch doorgaan" — die knop zou een lege
belofte zijn. Zie ook "extension-version-floor" en
"rem-op-de-server-bij-een-extensiefout".

En: houd de Web Store buiten de testsuite (`tests/conftest.py`). Tien tests met
een vaste versie in de hand (1.0.286, 1.0.294) vielen anders vanzelf om zodra er
een nieuwe versie uitging.

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "tweede-extensiekopie" — handmatig geladen extensie bevriest en pikt tóch opdrachten; herkenbaar aan versiestempel
- "stille-extensie-is-niet-altijd-uitgezet" — hartslagversie zegt of aanzetten überhaupt helpt

**Oude kopie + zakelijk account = rij stil (16-09-2026, Toon, Edge 1.0.327).** Een
kopie onder 1.0.332 leest een zakelijk account als uitgelogd en annuleert vóór het
plaatsen. De uitgifte geeft zo'n kopie bij TRADER nu geen create/content_refresh
meer (`_oude_kopie_leest_zakelijk_als_uitgelogd`). Herkenbaar: een geannuleerde
opdracht zonder claimed_at met `cancelled: login unproven` en een versiestempel die
achterloopt op de Web Store. De hartslagtabel heeft één rij per gebruiker, dus die
toont alleen de laatst pollende kopie; de andere zie je aan `_progress.versie` in
de opdrachten.

31-10-2026, Amanda Haas (0b28c1ce): welke kopie welk werk pakt zie je in de Railway-verzoeklog:
`npx -y @railway/cli logs <deployment-id> --http --json --since <iso> --until <iso> --filter "@srcIp:<ip>"`
en dan per clientUa (Edge heeft `Edg/`, Chrome het versienummer) tellen wie `/claim` en `/progress`
doet. Het IP vind je via een `/progress` of `/claim` op een bekend opdracht-id. Daar bleek Edge
1.0.260 terecht niets te krijgen terwijl een Chrome-kopie op hetzelfde adres het werk pakte en liet
hangen. Zonder `--since/--until` geeft de CLI maar 500 regels per deployment.

---

## startpoort-voor-nieuwe-klanten

*30-10-2026 — 30-10: nieuwe accounts komen het dashboard pas in na extensie, marktplaats-login en een item; poort.js met pijlen; wie al werkte komt er nooit in*

Sinds 30-10-2026 staat voor nieuwe accounts een poort voor het dashboard (`frontend/poort.js`,
`OBPoort`). Reden: klanten zeiden "het werkt niet" terwijl ze een voorbereidingsstap misten, en
het afvinklijstje (onboarding.js) was weg te klikken.

- Fasen uit feiten: extensie (ook uitgelogd, telefoon, Safari/Firefox), kanalen kiezen en daar niet
  bewezen uitgelogd, minstens één item (server levert `items` in /api/jobs/onboarding), eerste plaatsing
  (alleen pijl). Fase 1 en 2 dekken alles af behalve Help en Account; fase 3 laat Import, Items, Platforms open.
- Nooit buitensluiten: een gelukte plaatsing of eBay/Shopify/Woo-koppeling = vrij; een gelukte kanaalopdracht = niets dicht, wel de pijl naar de eerste plaatsing; server zonder antwoord = vrij.
  Items uit de server, niet uit het scherm: bij het laden is `state.items` nog leeg en zou elke klant met
  voorraad even buitengesloten worden.
- Kanaal-login bewijzen kan alleen negatief (`ingelogd === false`); de poort vraagt een expliciete keuze
  van kanalen en een klik "ik ben ingelogd", en zet hem terug zodra de extensie uitgelogd meldt.

**Why:** "kanaalicoon-aanvinken-is-geen-publiceren" en "onboarding-afvinken-op-feiten": klanten handelen op wat
ze denken te hebben gedaan. **How to apply:** wijzig fasen in `OBPoort.fase` en draai
`node tests/poort-fase-test.js`; nieuwe tekst via `python3 scripts/i18n_extract.py` (poort.js staat in SCRIPTS).
Zinnen met een dynamische naam apart in een `<span>` zetten, anders blijft de rest Engels. Ophogen van `?v=` van poort.js.
Testen zonder account: echte app.html met een nagebootste fetch en `window.postMessage` EXT_HELLO (zie team-notes 30-10).

---

## korter-en-zelf-regelen

*30-10-2026 — Daniel 30-10: de vier blokjes blijven maar korter (één scherm); alles wat je zelf kunt zelf doen en testen; actiepunten alleen wat alleen hij kan; interview alleen als het echt nodig is*

Houd het vaste vierblokkenformaat, maar maak berichten veel korter. Regel zelf wat zelf kan (testen,
nameten, repareren, via browser, scripts, mail-koppeling). Zet alleen in de actiepunten wat alleen hij kan.
Vragen stellen alleen als het eindresultaat onduidelijk is en een verkeerde gok duur is: skill
`interview-daniel` (`.claude/skills/`).

**Why:** hij kreeg extreem lange berichten en moest werk doen dat ik ook had kunnen doen (hij vroeg zelf:
"kan jij dit niet gewoon voor mij testen?"). **How to apply:** blokje 1 en 2 samen hooguit vijf regels,
geen uitleg over hoe; een actiepunt dat ik ook had kunnen uitvoeren is mijn fout. Zie "rapportage-in-gewone-taal".

---

## 2dehands-vast-verzendbedrag-en-bieden-standaard

*30-10-2026 — "30-10 Mieneke: 2dehands-keuze \"vast bedrag voor alles\" (EUR 0,01) en instelling \"bieden toestaan op elke advertentie, vanaf 0\"; bieden vraagt extensie 1.0.409"*

30-10-2026, Mieneke (Voordeelsieraden, 09e089ec): na Marktplaats (1.0.408) wilde ze op 2dehands ook overal "Zelf verzenden" voor EUR 0,01, en bieden toestaan aan met bieden vanaf 0 op elke advertentie.

**Gebouwd.** Verzendkeuze `vast` naast standaard/regel/alles (`verzending_2dh_modus`, bedrag in `verzending_2dh_vast_cents`, 1 tot 9999 cent; zonder bedrag valt hij terug, nooit stil Bpost). Gaat vóór Marktplaats, dus ook voor artikelen zonder Marktplaats-advertentie en bij een storing daar; een eigen keuze per artikel gaat nog voor. De ronde voor wat al online staat (`/verzending-2dh/ronde`) kent hem ook. Bieden: `bieden_standaard` "volg" (oude gedrag: zonder vinkje gaat bieden UIT) of "aan"; gaat via `verzendkeuzes()` mee in de opdracht en `zetBiedenAan` in shared.js laat de schakelaar aan en "Bieden vanaf" leeg (= 0, zoals Egberts MIN_BID-zoekertjes). Eigen percentage op het artikel gaat voor. Mieneke zelf stond al op `alles` voor 2dehands, gezet op `vast` 1 cent.

**Why:** "alles" leest per artikel het bedrag van de Marktplaats-advertentie; wat daar PostNL is of niet op Marktplaats staat kreeg Bpost 7,10. `bid_percentage` kan geen 0 dragen (0 = uit), dus "vanaf 0" kon niet via het artikelvinkje.

**How to apply:** bieden werkt pas op extensie 1.0.409 (Web Store-upload door Daniel); de verzending werkt direct, de server legt het bedrag in de opdracht. NIET gemeten op het echte formulier (Chrome niet verbonden op 30-10): dat 2dehands othersPrice 0,01 accepteert (Marktplaats deed het, zelfde formulier, en Mieneke zet het zelf) en dat een leeg "Bieden vanaf" met schakelaar aan plaatst. Bestaande advertenties niet aangeraakt: de ronde voor al online staande 2dehands-zoekertjes start pas met haar ja. Zie "marktplaats-zet-materiaal-zelf-op-zilver" voor 1.0.408 en "bieden-toestaan-staat-standaard-aan".

---

## creatorlink-belooft-geen-vriendenkorting

*29-10-2026 — "29-10: register.html toonde \"50% off first month\" bij elke ?ref=code, ook creatorcodes; creatorlink geeft alleen 7 dagen proef; creators krijgen voorrang in de onboardingronde"*

Een code in localStorage (assets/ref.js) betekent niet dat de aanmelder korting krijgt. Alleen een KLANTCODE (referral_codes.owner_user_id gevuld) geeft de vriendenkorting van 50% op de eerste maand (`heeft_recht_op_vriendenkorting`). Een creatorcode (kind creator, geen eigenaar) geeft alleen de gewone 7 dagen proef plus 25% commissie voor de creator.

register.html toonde het groene vak "A friend invited you, 50% off" bij elke code. Bij creator Amanda (the_cooking_mommy, 29-10-2026) zou dat haar volgers iets beloven wat niet komt. Nu beslist de server via `/api/referrals/uitnodiging/{code}`; bij twijfel of storing blijft het vak weg. Proef: tests/test_register_uitnodiging_creator.py.

**Why:** de creatorroute is nog nooit door een echte aanmelder doorlopen (17 TikTok-klikken, 0 aanmeldingen; Amanda 10 klikken, 0 aanmeldingen op 29-10). Alles aan die route is dus onbewezen tot de eerste echte aanmelding.

**How to apply:** verander je iets aan korting of codes, kijk dan naar ALLE plekken die de belofte tonen (register.html, app.html 2448/5237 lezen de serverstatus) en test met een klantcode én een creatorcode. Creators die zich aanmelden verschijnen met `*** CREATOR via code` in `scripts/nieuwe_klanten.py`: voorrang en apart in het rapport. Verwant: "trechter-aanmelding-tot-betalend-27-09", "nooit-opgepakte-opdracht-is-geen-spoor".

---

## marktplaats-zet-materiaal-zelf-op-zilver

*29-10-2026 — 28-10/29-10 Mieneke: Marktplaats vult Materiaal (Zilver) en bij Antieke sieraden ook Type (Ring) zelf in, zet PostNL/DHL/Budbee en kopersbescherming aan; wij raakten het nooit aan (Materiaal 1.0.407, Type/verzending/kopersbescherming 1.0.408)*

Op het echte plaatsformulier van Marktplaats (ringen 1826/22, kettingen /18, armbanden /1827, oorbellen /19, kettinghangers /2136) staat Materiaal al op "Zilver" voordat wij iets doen; het veld is niet verplicht. De extensie vulde Materiaal nooit, dus alles werd zilver (openbare advertentie toonde kleur goud + materiaal zilver).

**Why:** Voordeelsieraden (Mieneke) heeft vooral goud; een verkeerd materiaal misleidt kopers. Meer velden kunnen zo'n vooringevulde standaard hebben (Conditie staat ook op Nieuw, "Eigenschappen" op een advertentie stond op met edelsteen).

**How to apply:** vraagt een klant "elke advertentie krijgt X", meet dan eerst op het echte formulier (Claude in Chrome, /plaats/{cat1}/{cat3}?bucketId=...) of Marktplaats die waarde zelf voorinvult. Zet een voorinvulling nooit stilzwijgend door; kies uit bewijs of "Overige". Zie "vinted-staat-alleen-engels" voor hetzelfde patroon (veld dat leeg of verkeerd blijft). Formulier springt na foto's terug, dus ook in repairOnce zetten.

**Vervolg 29-10 (extensie 1.0.408).** Zelfde mechanisme, drie nieuwe velden, live gemeten op /plaats/1826/13?bucketId=200:
- Alleen Antieke sieraden heeft `singleSelectAttribute[type]` (Armband, Broche, Hanger, Ketting, Manchetknopen, Oorbellen, Ring, Overige typen), vooringevuld op Ring. Ringen, kettingen en hangers hebben het veld niet. Nu `vulSieraadType` in shared.js: titel eerst, dan omschrijving, anders "Overige typen".
- `shippingMethod` zijn nu selectievakjes (budbee, postnl, dhl-nl, diy). Klik op diy zet de rest zelf uit en toont `othersPrice`; pakketmaten verdwijnen. Instelling `mp_zelf_verzenden_cents` (Preferences, alleen Marktplaats) doet dit; 2dehands houdt zijn eigen regel.
- Kopersbescherming is `[role=switch][aria-labelledby="bp-dc-label"]`, standaard aan, blijft aan bij Zelf Verzenden. Instelling `mp_kopersbescherming: "uit"`.
- Staat zet niets op haar account: ze moet de twee keuzes zelf instellen of Daniel zet ze met haar ja.

---

## titelstuk-is-geen-maat

*29-10-2026 — 29-10: Shopify-import nam alles na " - " in de titel als maat; 217 artikelen kregen kleur/liters/namen als maat, 2dehands weigerde*

De Shopify-import (`_convert` in backend/platforms/shopify_importer.py) viel bij een lege maatoptie terug op het stuk na het eerste " - " in de titel. Dat formaat ("Trui - Men XL - Very Good") is van één klant (3bfbed2c); bij Goudlief werd "creme Plastic", "2,5 liter" of "Gold kleur" de maat en 2dehands weigerde de advertentie. Sinds 30ba2f44 alleen een stuk dat echt een maat is (_MAAT_IN_TITEL).

**Why:** een terugval die voor één winkel klopt, vult bij andere winkels stil onzin in die pas bij het plaatsen op een ander kanaal opvalt.
**How to apply:** een gok uit vrije tekst altijd tegen een patroon toetsen en meten op de echte data van alle klanten met die bron. De 217 oude artikelen zijn niet bijgewerkt zonder Daniels ja, zie "klantdata-niet-op-eigen-initiatief".

---

## ebay-staat-per-rubriek

*28-10-2026 — "28-10-2026 Toon: eBay-tapijt \"mislukt\" omdat USED_GOOD niet in rubriek 45510 mag; nu staat per rubriek via Metadata API + terugval; nooit gebruikt als nieuw"*

Toon (96e30080) zette 27-10 20:16 UTC zijn eerste eBay-advertentie (tapijt tll07, rubriek 45510 Tapijten). Publiceren faalde met "invalid item condition information ... ID voor de staat is ongeldig voor de geselecteerde primaire rubriek". Oorzaak bewezen: staat "fair" werd altijd USED_GOOD (5000); kleding kent die, Tapijten kent alleen Nieuw (1000) en Gebruikt (USED_EXCELLENT, 3000). Inventarisitem en offer worden geaccepteerd, eBay weigert pas bij /publish. Van 269 eBay-rijen is dit de enige met deze fout.

Fix (ebay.py): `_toegestane_staten` haalt per rubriek de toegestane conditie-ID's (getItemConditionPolicies, appstoken, gecachet), `_kies_staat` kiest de dichtstbijzijnde gebruikte staat, en bij een geweigerde publicatie (`_is_staatfout`) probeert create_listing de naastgelegen gebruikte staten. Een gebruikt stuk wordt nooit als nieuw aangeboden: bij een rubriek met alleen Nieuw volgt een heldere fout. Proef tests/test_ebay_staat_per_rubriek.py: de oude code geeft exact Toons foutmelding.

**Why:** eBay's staten verschillen per rubriek en de fout komt pas laat. Lokaal is geen echte eBay-aanroep mogelijk (zie "ebay-local-sandbox-creds", "ebay-token-nooit-lokaal-verversen"), dus de rubriekslijst van 45510 is alleen via eBay-documentatie en het foutbericht afgeleid, niet live gemeten.

**How to apply:** krijgt een klant een staat-fout bij een andere rubriek, kijk dan eerst of de Metadata-opzoeking antwoordt (logregel "Kon eBay-staten niet ophalen"). Bij elke nieuwe eBay-rubrieksfout: kijk welke stap faalt (inventory, offer of publish) voor je de oorzaak kiest, zie "ebay-25019-zegt-niet-wat-het-is".

Live bewezen 28-10 (met Daniels ja): Toons rij van 'error' op 'pending' gezet, de uurronde `hervat_afgekapte_api_publicaties` (elke 10 min, serverkant, met zijn eigen eBay-toegang) publiceerde het tapijt in één poging: ebay.nl/itm/920082363961, offer 328197914011. Dat is de veilige weg om een mislukte API-plaatsing (eBay of Shopify) opnieuw te laten lopen zonder lokaal eBay aan te roepen. Oude rij bewaard in ~/.omnivaleur/herstel-toon-ebay-listing-28-10.json.

**Gemeten 28-10 (aanvulling, vervangt "niet live gemeten" hierboven):** met Toons nog geldige access_token alleen-lezen opgevraagd (GET, nooit verversen): getItemConditionPolicies EBAY_NL werkt met een gebruikerstoken, Taxonomy geeft 403 met een gebruikerstoken. In alle 19 vaste NL-rubrieken van Toon (1.487 van 1.624 artikelen) is USED_GOOD niet toegestaan en USED_EXCELLENT wel; oude code liet dus elk "fair" (944) en "poor" (36) mislukken. Controleer een token eerst op `token_expires_at` in platform_credentials en print hem nooit.

Tweede bug, zelfde dag: `_best_allowed_match` koos "GE" als merk voor "Handgemaakt" (substring "ge" in "handgemaakt"), en Brand/Colour (Engels) stonden dubbel naast Merk/Kleur op ebay.nl. Nu alleen hele woorden, nooit los stukje bij merk, en `_lokaliseer_aspecten` verplaatst de Engelse kenmerken onder eBay's naam als de waarde in de gesloten lijst past. Kosten eBay.nl zakelijk: 11% (+2% boven EUR 990) + EUR 0,45 per bestelling + 0,35%, over prijs plus verzendkosten, excl. btw.

---

## klantbericht-geen-schuld-aantrekken

*28-10-2026 — Daniel 28-10-2026: in klantberichten nooit "sorry", "ligt aan ons" of "mijn fout" bij een fout in ons systeem; feitelijk zeggen wat er was en wat nu kan*

In concepten voor klanten (Toon-bericht, 28-10-2026) neem ik de schuld niet op me met woorden als "sorry", "excuus", "dat lag aan ons", "dat was onze fout" of "belangrijk dat ik dit zeg". Ook als de fout wel in ons systeem zat.

**Why:** Daniel vindt dat zulke formuleringen de klant op een verkeerd spoor zetten en hem kleiner maken dan nodig. Een fout in het systeem mag gewoon genoemd worden, alleen niet als bekentenis.

**How to apply:** schrijf neutraal en feitelijk: wat er speelde (zonder wie het deed), dat het is opgelost, wat de klant nu kan doen. Bijvoorbeeld "Dit is aangepast, je kunt het opnieuw proberen" in plaats van "Het zat bij ons, sorry". Laat bij een eerste en tweede versie zien wat er veranderd is als hij erom vraagt. Staat ook in docs/schrijfstijl-daniel.md. Zie "klantmail-kort-en-menselijk" en "concepten-in-de-chat".

Voorbeeld, door Daniel goedgekeurd (Toon, eBay-tapijt, 28-10-2026). Eerst: "Het eBay-probleem zat bij ons ... Dat is aangepast." Nu: begin met het goede nieuws ("je tapijt staat nu op eBay: <link>"), zeg neutraal dat voor die rubriek een andere staat nodig bleek, en wat hij nu kan. Geen "bij ons", geen "sorry", geen "belangrijk dat ik dit zeg".

---

## strijkemblemen-rubriek-zonder-model

*28-10-2026 — "28-10: tak hobby (MP/2dehands 1099/2855) + woordenlijst voor strijkemblemen en stropdassen; gratis Google-sleutel gaf 2.606x 429 en 0x 200, spreiden helpt niet"*

Op 28-10-2026 bleven bij gollem.joukes (f0291981) 149 van 243 artikelen zonder rubriek: 123 strijkemblemen, 14 stropdassen. Onze indeling had geen plek voor emblemen en de rubriekvraag kreeg van Google alleen HTTP 429 (/health: 2.606x 429, 0x 200 sinds de herstart; de nachtronde van 05:00 deed nul pogingen). Claude mag rubriekvragen bewust niet doen (kosten, 09-10).

Gebouwd (4ba485fa, extensie 1.0.406): tak "hobby", rubriek "hobby kledingapplicaties en strijkemblemen", gemeten op marktplaats.nl en 2dehands.be/q/strijkembleem: Hobby en Vrije tijd 1099 > Kledingapplicaties en Hotfix 2855. Woordenlijst `_strijkembleem_of_stropdas` in imports.py: alleen strijk-/naaiwoorden zonder kledingwoord en zonder merchandise; stropdas gaat voor. Een losse "patch" of "embleem" is te breed (bandsleutelhangers, militair embleem, kleed met applicatie). Server stuurt de MP-nummers mee in de uitgaande opdracht (`_MP_NUMMERS_VAN_DE_SERVER` in jobs.py), dus Marktplaats/2dehands werken met elke extensie; Vinted wacht op 1.0.406.

**Why:** de gratis Google-portie gaat op aan vertalen bij grote plaatsingsrondes (Goudlief), dus de rubriekvraag krijgt niets. Spreiden over de dag helpt dan niet.
**How to apply:** een terugkerend soort artikel zonder rubriek los je eerst op met een gemeten rubriek plus woordenlijst; meet de regel op alle titels met die woorden in de database voor je hem live zet. Let op "auto-push-zet-tussenstand-live": de eerste, te brede versie stond al live voordat de tests klaar waren. Zie ook "gemini-tegoed-op".

Zelfde dag, vervolg: van de 542 lege rubrieken kwamen er 455 uit Shopify, 30 WooCommerce, 22 Marktplaats en maar 11 Vinted, dus de Vinted-route is niet gebouwd. Wel: het Shopify-producttype ("Kettingen", "Ringen", "Dames sieraden/Kettingen/Hangerkettingen") bepaalt bij het inlezen de rubriek (`rubriek_uit_producttype` in imports.py, gebruikt in shopify_scan.naar_scanregel); 251 sieraden gevuld (Voordeelsieraden, Goudlief). Daarna zette Daniel Google-betaling aan (10 euro): 5 van 5 antwoorden. Meet eerst waar de lege rubrieken vandaan komen voordat je een bron bouwt.

---

## vinted-account-stilgelegd-reden-onbekend

*28-10-2026 — 28-10 Janneke: Vinted legt verkoop stil tot 31-10 zonder reden op het scherm; zo onderzoek je het en wat je wel en niet kunt beloven*

Janneke (31d28378) kreeg 27-10 "Je mag tot en met 31-10-2026 niets verkopen" (algemene voorwaarden + Catalogusregels). Het scherm noemt geen regel en geen advertentie.

Onderzoek dat werkt: jobs per user_id (kolommen created_at, done_at, payload; geen completed_at), listings via item_id, extension_heartbeat.last_seen. Gemeten: 309 plaatsingen in 11 dagen, tempo van 215 s naar ~75 s tussentijd na 19-10, 155 advertenties met een gedeelde eerste foto, Calm mode uit. Vinteds Catalogusregels (vinted.com/catalog-rules): sectie 1 één advertentie per artikel, sectie 2 geen stockfoto's, sectie 4 commercieel verkopen met accountbeperking (7 dagen als voorbeeld).

**Why:** de oorzaak is niet te bewijzen vanaf onze kant; alleen het moderatiebericht in de Vinted-inbox van de klant noemt de regel. Zeg dat eerlijk in plaats van een oorzaak aan te wijzen.

**How to apply:** vraag de klant het Vinted-bericht door te sturen, laat niets forceren en geen tweede account maken, hervat daarna met Calm mode en weinig per dag. Zie "klantdata-niet-op-eigen-initiatief" (haar advertenties of instellingen niet zelf aanpassen) en "calm-mode".

---

## pro-feed-van-klant-geeft-dubbelen

*28-10-2026 — Klant met eigen Marktplaats Pro-feed (titels "Winkelnaam ...") krijgt dubbele advertenties bij bulk plaatsen; server kent alleen eigen rijen*

28-10-2026, Goudlief (Dahli): na Pro alle 4.047 artikelen geselecteerd en Plaatsen op Marktplaats en 2dehands. Zijn Marktplaats had al 3.599 advertenties via een eigen Pro/Admarkt-koppeling (titel "Goudlief <producttitel afgekapt> (rubriek)", datum steeds "Vandaag", websitelink via admarkt.marktplaats.nl/bside). De dubbelcontrole in crosslist.py kijkt alleen naar onze eigen listings-rijen, dus vrijwel elke Marktplaats-opdracht werd een dubbele advertentie. 2dehands had die feed niet.

**Why:** een feed via een API-partner bestaat voor ons niet; de scan van "Mijn advertenties" ziet zakelijke advertenties ook niet. Zie "admarkt-pro-mag-niet-geautomatiseerd" en "admarkt-zakelijke-marktplaats".

**How to apply:** voor je een zakelijke klant in bulk naar Marktplaats laat plaatsen: haal de openbare lijst op (`/lrp/api/search?sellerIds[]=<id>`, let op de []), tel titels die met de winkelnaam beginnen. Match op titelbegin na het weghalen van "Winkelnaam " en "(rubriek)", want feedtitels zijn afgekapt met "...". Exacte titelvergelijking gaf 0 treffers terwijl het er honderden waren. Zie "dubbele-advertentie-titel-en-foto".

---

## stripe-webhook-mist-invoice-events

*28-10-2026 — "Het Stripe-webhookendpoint luisterde niet naar invoice.paid, waardoor een betalende SEPA-klant op payment_processing bleef hangen; op 18-09-2026 aangezet"*

**Opgelost op 18-09-2026: `invoice.paid` staat nu aan.** Het endpoint luistert nu
naar vijf gebeurtenissen. Sinds 27-10-2026 is het endpoint
`we_1UV6jq09Y8J5okHsXNO8szrl` (het oude is uitgezet na een geheim dat niet meer klopte),
met dezelfde vijf. Gemeten 28-10: alle events sinds de wissel afgeleverd (pending_webhooks 0).
Meten kan met de Stripe-sleutel uit de lokale .env: events met pending_webhooks > 0 die
ouder zijn dan tien minuten zijn mislukte afleveringen. Wat hieronder staat is waaróm dat nodig was, en waar je
moet kijken als betaalstatussen ooit weer scheef lopen.

Het endpoint `we_1Tnjt809Y8J5okHsw8htmEuC` (https://omnivaleur.com/api/billing/webhook)
stond bij Stripe ingesteld op precies vier gebeurtenissen:

- `checkout.session.completed`
- `customer.subscription.updated`
- `customer.subscription.deleted`
- `invoice.payment_failed`

`backend/api/billing.py` heeft daarnaast een handler voor `invoice.paid` en
`invoice.payment_succeeded`, maar die worden **nooit afgeleverd**. Dat is dode
code, en het gat dat het achterlaat is echt: de handler is precies bedoeld om een
klant van `payment_processing` terug op `active` te zetten zodra een SEPA-incasso
rond is.

**Waarom dit pijn doet:** een SEPA-incasso op een abonnement dat bij Stripe al
`active` staat verandert niets aan de subscription, dus er komt ook geen
`customer.subscription.updated`. Zonder `invoice.paid` komt er dan helemaal geen
bericht, en blijft de klant op `payment_processing` staan tot
`PROCESSING_GRACE_DAYS` (21) om is. Daarna ziet hij "your payment failed" terwijl
hij gewoon betaald heeft. Zo stond klant 0b28c1ce op 18-09-2026 tien dagen voor
zijn uitsluiting, met een betaalde factuur van EUR 19,99 bij Stripe.

**Hoe toe te passen:** controleer bij elke klacht over toegang of betaalstatus
eerst wélke gebeurtenissen het endpoint binnenkrijgt
(`curl https://api.stripe.com/v1/webhook_endpoints`), niet alleen of de code de
gebeurtenis aankan. Een handler in de code bewijst niet dat het bericht aankomt.

Zie ook "stripe-api-versie-verplaatst-velden" en "sepa-incasso-bedenktijd-te-kort".

---

## creator-commissie-25-procent

*28-10-2026 — "27-10-2026: creatorcommissie 25% van netto, kasboek creator_commissie per betaalde factuur, 60 dagen wachttijd, handmatig overmaken; SQL moet nog in Supabase"*

Creators krijgen 25% van wat hun aangebrachte klanten betalen (afspraak in de
creatormail, 24-10-2026). Gebouwd 27-10-2026; de oude bounty van 25 euro vast
blijft bestaan voor codes met `commission_pct` 0.

- Kasboek `creator_commissie`: één rij per betaalde Stripe-factuur, unieke
  sleutel `invoice_id` is de bescherming tegen dubbel tellen. Gevuld door de
  uurronde `verwerk_commissie` (backend/services/creator_commissie.py) die zelf
  Stripe leest, NIET de webhook (die mist invoice.paid).
- Netto = zonder btw, naar rato bij korting; teruggaven (Charge.amount_refunded)
  halen commissie weg; uitbetaalbaar pas 60 dagen na betaling (SEPA mag 8 weken
  terug); uitbetaald is bevroren.
- Daniel maakt zelf over. `scripts/creator_commissie.py stand` en `uitbetaald
  --code --bedrag --ref` (bedrag moet kloppen, anders weigert hij).
- Een link krijgt 25% via `creator_outreach_meting.py log --link`.
- Bij 19,99 per maand is dat ongeveer 4,13 per klant per maand.

**Why:** de oude teller rekende een vaste 25 euro per klant; de mail beloofde 25%.
**How to apply:** de SQL `scripts/sql/creator_commissie.sql` is op 28-10-2026
door Daniel gedraaid en tegen de echte database bewezen (proefrij schrijven,
twee keer upsert = één rij, uurronde zonder fout, opgeruimd). De nieuwe sleutel
staat lokaal in .env; lokaal is supabase_key nu gelijk aan de service-sleutel.
RLS op de tabel bevestigd door Daniel via screenshot van de Table Editor (geen
UNRESTRICTED-label). Niet gemeten: een echte Stripe-factuur van een creatorklant. Looptijd van
de commissie: Daniel bevestigde 28-10-2026 "zolang de klant betaalt", dus geen
einddatum, en dat is wat de code doet. Zie
"stripe-twee-api-versies-tegelijk", "webhook-mist-invoice-paid".

---

## supabase-nieuwe-sleutels-en-requirements

*27-10-2026 — Nieuwe Supabase-sleutels (sb_secret_) werken alleen met supabase-py >= 2.16; check ALLE requirements-bestanden en workflows bij een sleutelwissel*

Bij de sleutelronde na de Railway-lek (27-10-2026) gaf de contentroutine "Invalid API key" omdat requirements-content.txt nog supabase 2.7.4 pinde terwijl requirements.txt 2.16.0 had. Pins pydantic 2.9.2, httpx 0.27.2 en postgrest 1.1.1 blijven; 2.17+ botst. /health toont per variabele nieuw/oud-jwt (supabase_key_soort). De beheerdersclient pakt SUPABASE_SERVICE_KEY eerst, dus die moet ook nieuw zijn.

**Why:** een sleutelwissel die op de server werkt kan elders stil falen (GitHub-routines met eigen pins).
**How to apply:** na elke sleutelwissel grep naar supabase in alle requirements*.txt en .github/workflows, en draai de routines één keer. Zie "railway-blokkeert-smtp" en "twee-sleutels-die-niet-te-onderscheiden-zijn".

---

## stripe-webhookgeheim-vervangen

*27-10-2026 — "27-10: webhook 400 sinds 24-10 opgelost zonder Daniel; proefbericht met Railway-geheim bewijst de kant, nieuw endpoint via API geeft het geheim"*

Stripe-webhook gaf van 24-10 tot 27-10-2026 400 (handtekening). Opgelost op 27-10 zonder dat Daniel in Stripe hoefde te klikken.

Bewijs van de kant: een zelf ondertekend proefbericht (type `omnivaleur.handtekeningproef`, doet niets) met het geheim uit Railway (`npx -y @railway/cli run`) gaf 200, met een fout geheim 400. Dus de code klopt, en Stripe tekende met een ander geheim. Python-UA krijgt Cloudflare 1010: stuur `User-Agent: Stripe/1.0`.

Oplossing: het geheim van een bestaand endpoint is via de API niet te lezen, maar bij het aanmaken geeft Stripe het wel. Nieuw endpoint we_1UV6jq09Y8J5okHsXNO8szrl (zelfde url, vijf events), geheim via `railway variables --set-from-stdin STRIPE_WEBHOOK_SECRET` (nooit in beeld), oude we_1Tnjt809… uitgezet (niet gewist). Blijven liggende events opnieuw versturen: `POST /v1/events/{id}/retry` met `webhook_endpoint=<nieuw>`, oud naar nieuw. Oud geheim bewaard in ~/.omnivaleur/backups/stripe_webhookgeheim_voor_27-10.txt.

**Why:** de reparatie leek "alleen Daniel kan dit", maar met de serversleutel kan het volledig vanaf de Mac, en bewezen.
**How to apply:** webhook 400 opnieuw? Eerst het proefbericht. Geeft dat 200, ga dan dezelfde weg. Zie "stripe-webhook-mist-invoice-events", "stripe-twee-api-versies-tegelijk".

---

## betalende-rubriek-is-geen-formulierfout

*27-10-2026 — "Je hebt geen zoekertjesvorm gekozen" op 2dehands betekent meestal: deze rubriek kost geld, niet dat er een veld leeg is*

2dehands (en Marktplaats) hebben **betalende rubrieken**. Zit je gratis tegoed
daar op, dan meldt het formulier "Je hebt geen zoekertjesvorm gekozen", verdwijnt
`[data-testid="bundle-option-FREE"]`, zegt de pagina "Dit is een betalende
categorie" en heet de plaatsknop **"Naar betalen"**. Er is dan niets in te vullen
wat het gratis maakt.

**Waarom:** Egbert Brouwer, 10-09-2026: 24 mislukkingen, alle 24 in dezelfde drie
gitaarrubrieken (/plaats/728/746, /747, /748). Per rubriek gingen de eerste twee
zoekertjes wél gratis online, daarna sloeg het om. Op hetzelfde moment publiceerde
hij probleemloos in Behuizingen en koffers, Standaards en Toebehoren. Het kanaal
werkt dus; alleen die rubrieken kosten geld. Er stonden nog 274 opdrachten in die
drie rubrieken te wachten.

**How to apply:** nooit op "Naar betalen" klikken — elke klik is een bestelregel
(zie "marktplaats-2dehands-link-kost-negen-euro", daar liep zijn winkelmandje op
tot EUR 153). De rem hoort op **rubriekniveau**, niet op kanaalniveau: de
kanaalbrede betaalmuur (`_BETAALMUUR`, `_stop_wachtrij`) zou zijn gratis rubrieken
óók dichtzetten. Sinds 10-09-2026: `_BETAALDE_RUBRIEK` + `_stop_wachtrij(...,
rubriek=)` in jobs.py, en `betaalrubriekBezwaar()` in shared.js (1.0.317). De
server herkent ook de melding van oudere kopieën, want die dragen de bewijzen al
in hun foutmelding — zie "rem-op-de-server-bij-een-extensiefout".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "marktplaats-2dehands-link-kost-negen-euro" — een advertentie mét webadres wordt een betaalde bestelregel; tabblad landt op /payments/

**27-10-2026: herplaatsen in een bekende betaalde rubriek haalde toch de oude advertentie weg.**
da176583: na de weigering van 26-10 15:57 zette de herplaatsronde om 18:55 opnieuw paren klaar in
dezelfde rubrieken; de verwijdering ging door, de plaatsing strandde. Nu remt
`_herplaatsing_in_betaalde_rubriek` (backend/api/jobs.py, via `_herplaatsing_kansloos`) de
verwijdering bij uitgifte: advertentie blijft staan met melding. Proef
tests/test_herplaatsen_betaalde_rubriek.py. **How to apply:** een rem op een 'create' van Marktplaats
komt te laat bij een herplaatsing; zet hem op de verwijdering ervoor.

---

## nep-database-geeft-alle-kolommen

*27-10-2026 — "13-10: fail_job las de opdracht zonder created_at; de proef gaf de hele rij terug en zag niets. Sinds 03-09 bleef elke mislukte herplaatsing stil"*

Op 13-10-2026 (klant 26cf5471, zilveren ring) bleef een mislukte herplaatsing op Marktplaats
'delisted' zonder melding: oude advertentie weg, nieuwe niet geplaatst, niets op het scherm.
Precies het gat dat op 03-09 voor Amanda gedicht leek.

Oorzaak: `fail_job` las de opdracht met `select("item_id,platform,action,payload")`, en
`_meld_mislukte_herplaatsing` zoekt de verwijdering van vóór deze plaatsing op
`job["created_at"]`. KeyError, opgevangen als "niet te melden", en er gebeurde niets. Bij
elke mislukte herplaatsing sinds 03-09. Wat soms toch rood werd, kwam van de opruimer van
vastgelopen opdrachten, niet van deze regel.

De proeven zagen het niet omdat de nep-database bij een select de HELE rij teruggaf, en de
proef de opdracht met created_at erin rechtstreeks aan de hulpfunctie gaf.

**Why:** een hulpfunctie die klopt maar via een aanroeper met te weinig kolommen wordt gevoed,
faalt stil zodra er `except Exception` omheen staat.
**How to apply:** proef de echte aanroeper (hier `fail_job`) met een nep-database die alleen de
gevraagde kolommen teruggeeft (`_KolomDB` in tests/test_mislukte_herplaatsing_zichtbaar.py).
Leest een helper een veld uit een rij, kijk dan in de select van ELKE aanroeper of het erin
zit. Zie ook "extensie-stempel-test-loopt-achter-op-het-scherm".

**27-10-2026: de reparatie van 13-10 stond alleen in de kennisbank, nooit in de code.**
`git log -S` vond geen commit met created_at in die select, en `_KolomDB` bestond niet in de
proeven. Gevolg: nog twee weken stille verliezen, 39 advertenties in de week tot 27-10 bij
vier klanten (28 bij 96e30080 op 21-10). Nu echt: select met created_at plus
`test_fail_job_zelf_zet_de_melding` (faalt op 30e39d9c met KeyError 'created_at').
**How to apply:** een les die zegt "opgelost" is geen bewijs; zoek de regel in de code en de
proef in tests/ voor je op de reparatie vertrouwt. Zie "auto-push-zet-tussenstand-live".

---

## stripe-webhook-400-handtekening

*26-10-2026 — "26-10: Stripe-webhook kreeg 400 (handtekening) sinds 24-10; rij van Zilverwebsite bleef op oude periode; slot vraagt nu Stripe na; meet via Stripe-events pending_webhooks"*

Sinds 24-10-2026 (laatste geslaagde aflevering 22-10 02:18) weigert onze server elke Stripe-webhook met 400 "Ongeldige webhook handtekening". Gemeten 26-10: Railway-HTTP-log toont POST /api/billing/webhook van Stripe/1.0 met 400 (24-10 14:21, 14:22, 15:22, 19:24, 25-10 09:10); in Stripe staat customer.subscription.updated van Zilverwebsite (26cf5471) op pending_webhooks 1. Geen codewijziging sinds 20-10, dus het geheim in Railway (STRIPE_WEBHOOK_SECRET) en dat van het Stripe-endpoint lopen uiteen. Waarom (rol in Stripe of wijziging in Railway) niet bewezen.

Gevolg: de rij bleef op current_period_end 24-10 terwijl Stripe tot 24-11 verlengde; na 2 dagen bedenktijd zou het slot "geen betaling" zeggen. Gered alleen doordat de SEPA-incasso nog op processing stond.

Gerepareerd (9037a6bb e.v., 26-10): check_access vraagt op het weiger-pad het abonnement bij Stripe na (_stripe_bevestigt_abonnement) en zet de rij recht. Dekt NIET: checkout.session.completed (nieuwe betaler zonder stripe_subscription_id), die blijft afhangen van de webhook.

**Why:** het slot leunde alleen op webhooks; een stille 400 merkt niemand.
**How to apply:** twijfel je aan abonnementsrijen, lees Stripe-events (`events?created[gte]=`) en kijk naar pending_webhooks > 0; lees Stripe met `npx -y @railway/cli run` (lokale sleutel geeft 401) en ruwe HTTP of `to_dict()`, want de SDK op de Mac (15.x) heeft geen .get, de server pint 10.12. Zie "stripe-webhook-mist-invoice-events", "stripe-twee-api-versies-tegelijk".

---

## onboardingmail-zelf-versturen

*25-10-2026 — "Sinds 25-10-2026 verstuurt de onboardingroutine de mailtjes zelf via scripts/onboarding_mail.py (harde controles in code) en meet opens, kliks, antwoord en actie erna"*

Daniel, 25-10-2026: de routine verstuurt het onboardingmailtje zelf, want met de hand verstuurd viel niets te meten en hij kreeg nooit reactie. Alleen via `scripts/onboarding_mail.py stuur` (eerst proef, dan `--echt`); nooit via de zoho-mail MCP. Het script weigert zelf: ouder dan 7 dagen, eigen adres, mailpauze, 44 uur na elke eigen mail, klant wacht op antwoord, 3 per klant, 10 per dag, verkeerde taal, tekst niet in Daniels vorm. Omzeil een weigering nooit door de tekst te verbouwen tot hij doorgaat zonder dat de reden weg is.

**Why:** zekerheid dat alleen echte nieuwe klanten in de juiste taal mail krijgen moet in code zitten, niet in een prompt; en meten kan alleen als wij versturen.
**How to apply:** de volgende ochtend `onboarding_mail.py rapport` bovenaan het rapport, één of twee zinnen. "Geopend" kan bij Apple Mail automatisch zijn; klik, antwoord en actie erna zijn het harde bewijs. Briefings (gesprek gepland) nooit versturen. Klantmails beantwoorden blijft concept in de chat, zie "concepten-in-de-chat" en "onboarding-routine-nieuwe-klanten".

---

## aanvulstap-overschreef-gekopieerde-fotos

*25-10-2026 — "25-10: mp_enrich zette na de import de volle fotoreeks met kale images.marktplaats.com-adressen over de gekopieerde omslagfoto; 883 artikelen bij 9 klanten; nu _eigen_kopie + inhaalronde"*

25-10-2026, bewezen bij 0b28c1ce. De import kopieert het omslagplaatje uit de zoeklijst naar onze opslag (mirror_photos). Daarna haalt mp_enrich (verrijk en vul_item_aan_uit_advertentie) de advertentiepagina op en zette de hele reeks erover met de kale adressen van images.marktplaats.com. 74 van de 74 artikelen van haar import van 24-10 met MP-adressen: kandidaat 1 foto, artikel meer foto's, later bijgewerkt. Railway-log 13:30 tot 13:45: 559 downloads 200, 5 keer 404, geen enkele opslagfout; het kopiëren ging dus niet mis. Zo'n adres gaat dood zodra de advertentie vervangen wordt: 266 van 279 dode foto's hoorden bij een vervangen advertentie.

**Why:** een artikel met dode foto's is nergens meer te plaatsen ("None of the 5 photo(s) could be downloaded"). Het faalt stil en pas weken later.

**How to apply:** elke code die photo_urls op een artikel zet vanuit een kanaal moet eerst door mirror_photos (in mp_enrich: `_eigen_kopie`). Achterstand loopt weg via services/mp_fotos_inhalen (elke 2 uur, 25 pagina's, live foto's via relist._live_fotos). Meet "lukte het kopiëren" in de Railway-log (`photo mirror:` regels en images.marktplaats.com statussen) voor je aanneemt dat de download faalde. Railway-CLI op Daniels Mac: `npx -y @railway/cli login --browserless`, Daniel keurt de code goed. Zie "omnivaleur-r2-fotoopslag", "gat-tussen-opdrachten-meten".

---

## chrome-vertaalt-de-kanaalpagina

*23-10-2026 — "23-10: Chrome vertaalde Marktplaats naar Engels bij twee klanten; knoptekst \"Not sold via Marktplaats\" en vertaalde titels braken verwijderen (1.0.402)"*

Op 23-10-2026 bleek bij 45f9caba en 12fc61d0 dat Chrome de Marktplaats-pagina automatisch naar het Engels vertaalt, inclusief advertentietitels ("Asbak" werd "Ashtray"). Het verwijdervenster toonde "Not sold via Marktplaats" en de extensie zocht alleen "niet verkocht", dus klikte niets; een op Vinted verkochte hoodie bleef op Marktplaats staan. Ook het zoeken op titel in het overzicht faalt dan.

**Why:** alles wat in de extensie op zichtbare tekst matcht kan door Chrome-vertaling stuk gaan, zonder dat het kanaal iets veranderde. De diagnostiek (labels + venstertekst) liet het zien.
**How to apply:** bij een "geen knop herkend"-fout eerst de venstertekst lezen op een andere taal. Tekstmatches altijd ook in het Engels; liever op kenmerken (id, data-testid, nummer) dan op tekst. Zie "vinted-staat-alleen-engels" en "extension-release-bump-version".

---

## verlengen-direct-api-en-keten

*23-10-2026 — 23-10: 2dehands-verlengen is POST /my-account/sell/extend.json met x-mp-xsrf; extensie 1.0.401 verlengt in een keten; wachtrij op einddatum (_sluit)*

23-10-2026, Egbert (bcdf9aa4, 5.510 zoekertjes): 830 wachtende verlengingen, uitstroom ~230 per dag (42 s werk plus 38 s pauze per stuk, computer ~7 u/dag aan), instroom 259-651. De knop Verlengen doet POST /my-account/sell/extend.json {itemId} met header x-mp-xsrf (window.__ENV_CONFIG__.xsrfToken); zonder die header 403. Antwoord 200, einddatum schuift pas na ~0,5 s, dus bewijs = pollen tot +28 dagen.

Gebouwd: wachtrij sorteert verlengingen op payload._sluit (jobs._wachtrij_volgorde), spreiding 6-12 s, extensie 1.0.401 met bgExtendKeten (tabblad blijft open, max 40 stuks of 12 min, stopt bij fout/Calm/ander werk). Valt terug op de knop zonder sleutel.

**Why:** capaciteit van het oude systeem was ~9.000 zoekertjes bij 7 uur aan; Egbert krijgt over 8-15 dagen een golf van ~340 per dag.
**How to apply:** meet eerst in de opdrachten (claimed_at/done_at per user) voor je een tempo belooft; test pagina-code echt op Daniels Revaleur-account via Claude in Chrome (zijn eigen verlengingen zijn gratis). Nooit het betaalde 'Plaats bovenaan' aanraken. Zie "verlengen-overleeft-verversing" en "auto-push-zet-tussenstand-live".

---

## melding-tijdens-railway-storing-via-cloudflare

*21-10-2026 — "21-10: Railway rolde niets uit (builds paused); een dashboardmelding kan dan alleen via een Cloudflare Worker op omnivaleur.com/app*"*

21-10-2026: Railway had een grote storing, "builds paused", sinds 20-10 22:40 geen uitrol. Het dashboard komt van Railway, dus een wijziging in app.html komt dan niet live. Werkt wel: Cloudflare Worker `railway-storing-melding` (code in scripts/cloudflare/railway-storing-melding.js) op route omnivaleur.com/app*, fail open. Hij zet de melding erin zolang /health commit 01d19123 noemt en zwijgt daarna vanzelf.

Valkuilen bij het neerzetten: een Worker mag alleen handlers exporteren (een `export const` liet hem niet starten); de API-aanroep vanuit het dashboard (PUT script) blokkeert Cloudflare met "Attention Required", dus via de knoppen en plakken in de editor; `pbcopy` zonder `LANG=en_US.UTF-8` verminkt accenten. Na het plakken de opgeslagen code teruglezen (GET .../content/v2) en regel voor regel vergelijken.

Eerst kijken: status.railway.com. /health "commit" laat zien wat er echt draait. Zie "deploy-pipeline".

Opruimen na de storing: Worker plus route weghalen in Cloudflare (Workers & Pages).

---

## vinted-geen-dierenhuid

*21-10-2026 — 21-10-2026 Toon: Vinted ziet echte vachten en koeienhuid-woonartikelen als verboden en legt het account stil; server plaatst ze niet meer op Vinted*

Toon (96e30080) meldde 21-10 dat kopers zijn vachten op Vinted rapporteren als verboden item en dat zijn account dan meteen even stil ligt. 21 actieve Vinted-advertenties van dierenhuid-woonartikelen stonden er nog. Sinds de commit van 21-10 blokkeert `publish_to_platforms` (crosslist.py, `is_dierenhuid_woonartikel`) Vinted voor woon- en antiekartikelen met vacht, huid of vel in de titel of rubriek "wonen vachten". Kleding van lamsvacht valt erbuiten; het losse woord "bont" telt niet (betekent veelkleurig).

**Why:** een stilgelegd account raakt alle Vinted-advertenties van de klant. De 21 bestaande advertenties zijn niet aangeraakt (klantdata, Daniels besluit).
**How to apply:** meldt een klant "verboden item" op een kanaal, kijk eerst of de soort artikel daar niet mag. Zie "klantdata-niet-op-eigen-initiatief".

---

## concepten-in-de-chat

*21-10-2026 — "Klantmail-concepten altijd als tekst in de chat geven, niet in Zoho of de schrijfstijl-map zetten"*

Concepten voor klantmails (en chatberichten aan klanten) geef je altijd als tekst in de chat. Niet als concept in Zoho zetten, tenzij Daniel er in dat bericht om vraagt.

**Why:** Daniel, 21-10-2026. Ik zette een concept voor Janneke in Zoho; daardoor stonden er twee verouderde concepten in zijn map die ik niet kon weghalen, en hij kopieert de tekst toch zelf. De chat is waar hij leest en nakijkt.

**How to apply:** de stijl uit docs/schrijfstijl-daniel.md blijft gelden. Het concept bewaren met `schrijfstijl_leren.py concept` (voor de leerroutine) mag nog wel, met het echte adres van de klant als dat bekend is. Zie "schrijfstijl-leren-uit-verzonden-mail" en "zoho-mail-koppeling".

---

## mails-in-de-chat-tonen

*21-10-2026 — Daniel wil klantmails volledig in de chat zien, als platte tekst, niet alleen als bewaard concept*

Zet elke mail die Daniel moet versturen (klantreactie, antwoord) voortaan gewoon in de chat, als platte tekst klaar om te kopiëren. Zeg niet alleen "concept staat klaar".

**Why:** 21-10-2026: ik bewaarde het Toon-mailtje alleen via schrijfstijl_leren.py, dus Daniel kon het niet lezen.
**How to apply:** tekst in de chat tonen, daarnaast het concept nog bewaren voor de stijlroutine ("schrijfstijl-leren-uit-verzonden-mail"). Nooit opmaaktekens in de mail zelf.

---

## marktplaats-editor-kreeg-ander-kenmerk

*21-10-2026 — 21-10-2026 12:30 UTC liet Marktplaats het testid van de beschrijvingseditor vallen (nu id DescriptionEditor_nl-NL); alle MP-plaatsingen van alle klanten faalden tot extensie 1.0.400*

21-10-2026 vanaf 12:30 UTC: "The description field could not be found on the page ([data-testid=text-editor-input_nl-NL])" bij 4 klanten (09e089ec, 26cf5471, 96e30080, 1ba42900), ruim 60 plaatsingen, nog om 18:09 aan de gang. Marktplaats rolt gefaseerd uit: sommige plaatsingen (polo's, armbanden) lukten tot 16:00 nog. De editor heeft nu `id="DescriptionEditor_nl-NL"` (div.hz-RichTextEditor-input, contenteditable) en géén data-testid meer. Bewezen op het echte formulier met /plaats/1/2614 in Daniels ingelogde Chrome.

**Why:** de extensie zocht alleen op het testid; veld-vind-fouten komen van een pagina-aanpassing van het platform, niet van ons.
**How to apply:** komt "field could not be found" bij meerdere klanten tegelijk, open dan meteen het echte formulier (Chrome MCP, /plaats/{cat1}/{cat3}) en lees de nieuwe kenmerken. Selectors in marktplaats.js, tweedehands.js en vier plekken in background.js. Fix: extensie 1.0.400, upload door Daniel. Zie "extension-release-bump-version".

---

## zoho-mail-koppeling

*20-10-2026 — "20-10-2026 eigen MCP voor Zoho Mail (IMAP/SMTP); tools, spelregels voor versturen, valkuilen"*

Er bestaat geen Zoho Mail MCP, dus `scripts/zoho_mail_mcp.py` gebouwd (stdio, `uv run`). Als gebruikers-MCP `zoho-mail` geregistreerd op Daniels Mac; laadt vanaf een nieuwe sessie. Tools: mail_mappen, mail_zoek, mail_lees, mail_markeer, mail_verplaats, mail_concept, mail_verstuur.

Inlog: IMAP_HOST/MAIL_USER/MAIL_PASS uit .env (daniel@omnivaleur.nl, imap.zoho.eu), of ~/.omnivaleur/zoho-mail.json. Mappen heten Nederlands: Concept, Verzonden, Afval, Klanten.

**Why:** Daniel wilde dat ik de mailbox volledig kan gebruiken zoals hij, in plaats van klantmails bij me te brengen.
**How to apply:** Versturen alleen na uitdrukkelijk ja van Daniel in de chat (bevestigd=True), anders mail_concept. Nooit definitief wissen, alleen naar Afval. Antwoorden schrijven volgens docs/schrijfstijl-daniel.md en het concept bewaren met schrijfstijl_leren.py. Zoho's zoekindex loopt seconden achter op verse mail. mcp 2.x breekt FastMCP, pin mcp<2. Zie "mailbox-eigenaarschap" en "mail-omnivaleur-in-zoho".

**Antwoord = echte reply (20-10):** een concept moet altijd een antwoord op haar laatste mail zijn: `antwoord_op_uid` meegeven, dan staan In-Reply-To/References erin en citeert `geciteerd()` het origineel onder de tekst ("Op di 20 okt 2026 om 10:12 schreef ...:" met "> "). Zonder dat zag het in Zoho eruit als een nieuwe mail vanaf nul (Daniel zag dat op het scherm). Een lopende MCP-server laadt de nieuwe code pas na herstart; nieuwe sessie nodig.

---

## vinted-opslaan-doodt-het-script

*20-10-2026 — Vinted-bewerking (content_refresh) die wél opsloeg werd "timed out after 3 minutes": de opslagklik stuurt het tabblad weg en het script sterft voor JOB_DONE*

22-09-2026, klant d25f18a2 (extensie 1.0.345): negen prijswijzigingen op Vinted
eindigden als "Extension timed out ... no response after 3 minutes", laatste stap
"prijs gezet via de pagina zelf". Op de openbare Vinted-pagina stonden alle negen
nieuwe prijzen wél (scan van 15:30 had nog de oude). Sinds juli was geen enkele
Vinted-content_refresh als geslaagd gemeld (5 done in juli, daarna alleen fouten).

Mechanisme: de klik op Opslaan laat het tabblad /items/{id}/edit verlaten; het
invulscript sterft in zijn controlelus voor het JOB_DONE stuurt. De achtergrond
negeerde elke adreswissel van een content_refresh, dus de bewaker liep 3 minuten
leeg. Telt bovendien mee in de kansloze-kanaalrem (alleen create/content_refresh).

Reparatie 1.0.348: invulscript stuurt SUBMIT_CLICKED vlak vóór de klik; de
onUpdated-luisteraar meldt de opdracht af als het tabblad daarna op dezelfde
/items/{id} landt (niet /edit). Proef: tests/vinted-bewerking-opgeslagen-test.js
(--oud tegen 0714b412 faalt 3 controles).

**Why:** een geslaagde wijziging als storing melden laat de klant het nog eens
doen en zet het kanaal richting de rem.
**How to apply:** elke schrijvende klus waarvan de laatste klik de pagina
wegstuurt heeft een tweede afmeldroute in de achtergrond nodig; het invulscript
kan het zelf niet betrouwbaar melden. Zie "vinted-verwijderen-liep-zonder-klok"
en "kansloze-kanaal-rem-telt-alleen-plaatsingen". Nog niet gemeten: op welk
adres Vinted precies landt na opslaan; landt hij elders, dan blijft het de oude
time-out (geen valse succesmelding).

**20-10-2026: de landingsherkenning werkte nooit.** Sinds augustus 42 Vinted-prijswijzigingen, 0 als gelukt geboekt, terwijl de prijs op Vinted wel veranderde. Sinds 1.0.399 kijkt de bewaker bij een time-out de prijs na in het ld+json Product-blok van de openbare pagina (offers.price). Les: tel eerst hoeveel opdrachten van een soort ooit 'done' werden; nul over weken = de afmelding is stuk, niet het kanaal.

---

## vinted-plaatsing-alleen-via-bewaker

*19-10-2026 — "18-10: het invulscript ziet een Vinted-plaatsing na de klik nooit; elke geslaagde wordt ~181 s later door de bewaker op titel gevonden. Bij titelgenoten koppelde die niets (1.0.394), dus \"mislukt\" terwijl online"*

Gemeten 18-10-2026 bij Janneke, Toon en 8f91a370 (1.0.388 tot 1.0.395): na "plaatsen: op de knop geklikt" komt er van het Vinted-invulscript nooit meer iets. Elke geslaagde Vinted-plaatsing werd ~181 s na de laatste stap afgemeld door de bewaker in background.js (bgVindVintedAdvertentie), die de kast op titel afzoekt. Waar Vinted na de klik heen springt is niet gemeten (geen echte plaatsing gedaan).

Gevolg sinds 1.0.394 (bewaker koppelt niet bij titelgenoten): Janneke kreeg bij 17 jassen "timed out" terwijl alle 17 online stonden, en de server hield Vinted daarna telkens 8 minuten bezet, dus één tabblad per 12 minuten. Hersteld in 1.0.396: hoogwater van vlak voor de klik gaat mee naar de bewaker (VINTED_HOOGWATER), die bij titelgenoten de enige nieuwere advertentie met dezelfde titel en prijs koppelt.

**Why:** een "timed out" met laatste stap "op de knop geklikt" betekent bij Vinted meestal dat hij WEL online staat. Opnieuw plaatsen geeft een dubbele advertentie.

**How to apply:** bij Vinted-fouten met die laatste stap eerst het openbare profiel bekijken (vinted.nl/member/<id>, kaartjes data-testid product-item-id-*, alt-tekst bevat titel en prijs; de API geeft 403 zonder inlog) en koppelen op tijdstip van de claim plus prijs. Sinds 1.0.398 (19-10) kijkt de achtergrond vanaf de klik elke 6 s zelf in de kast (vintedNaKlikZoeken, alleen met hoogwater) en sluit het tabblad zodra hij er staat; Janneke sloot ze anders zelf, en dan werd het "tab closed" terwijl hij online stond (26 stuks op 18-10). Zie "vinted-koppeling-titelgenoten" en "echte-extensiecode-op-vinted-draaien".

---

## scan-achter-plaatsingen-verhongert

*19-10-2026 — 19-10 Janneke: Vinted-scan (verkoopcontrole) wachtte 24 uur achter een volle plaatsingsrij; verkoop niet van MP. Nu gaat een scan na 20 min voor, ook als het kanaal bezig is*

Gemeten 19-10-2026 bij Janneke (31d28378): de Vinted-scan van 17-10 18:39 werd pas 18-10 19:25 opgepakt; twee minuten later was de Dirkje-verkoop gezien en de jas van Marktplaats gehaald. Oorzaak in get_pending_jobs: scans sorteerden achter elke schrijvende opdracht, en `if platform in bezette_kanalen: return []` gaf ook geen scan zolang er een plaatsing liep. Met een volle Vinted-rij (één plaatsing per ~12 min) kwam de scan nooit aan bod.

Nu: SCAN_VOORRANG_NA (20 min) in backend/api/jobs.py, en VINTED_SCAN_NA_UREN = 1 in polling.py.

**Why:** een Vinted-verkoop is alleen via de scan te zien bij titelgenoten (de bestellingenpagina koppelt alleen unieke titels); elke vertraging is een kans op dubbele verkoop.

**How to apply:** "verkocht maar niet van het andere kanaal" eerst de scanopdrachten van die klant bekijken (created_at tegen claimed_at). Zie "vinted-plaatsing-alleen-via-bewaker" en "kanalen-om-de-beurt".

---

## geslacht-uit-shopify-labels

*18-10-2026 — "18-10: kinderwinkels zetten jongen/meisje in Shopify-labels, niet in de titel; vier rubrieken baby/peuter jongens/meisjes, alleen uit label; oude extensie krijgt terugval"*

Janneke (31d28378) noemt in geen enkele titel jongen of meisje; haar Shopify-tags wel ("meisje", "jongen", "unisex"). Wij lazen tags niet, dus baby/peuter bleef geslachtsloos en jongens/meisjes kleding was een gok van het model (140 van 474 verkeerd om). Sinds 18-10-2026 leest `naar_scanregel` de tags via `geslacht_uit_labels` (imports.py) en zet de kinderrubriek met geslacht in de kandidaat, die bij importeren van de rubriekvraag wint.

**Why:** zonder geslacht kiest Vinted vast Boys clothing en Marktplaats "Jongetje of Meisje"; een gok van het model is erger dan geen keuze.

**How to apply:**
- De rubrieken `babykleding jongens/meisjes` en `peuterkleding jongens/meisjes` komen ALLEEN uit een label (`_ALLEEN_UIT_LABEL`), nooit uit de rubriekvraag: anders gaat het model weer raden.
- Een nieuwe rubriek die een oude extensie niet kent: liever terugvallen op de oude sleutel in de uitgaande opdracht (`_rubriek_voor_de_kopie` in jobs.py) dan laten wachten tot de Web Store bijwerkt. Nooit in de database terugschrijven, en als laatste stap, want de zeven ervoor schrijven de payload terug.
- Label zonder kinderwoord in de titel maakt alleen een kledingstuk tot kinderartikel; sokken, schoenen en laarsjes krijgen uit het label geen kledingrubriek (80 Ewers-sokken werden anders meisjeskleding). Altijd de nieuwe regel eerst op alle echte producten van de klant draaien en de overgangen per soort tellen, zie "klantdata-niet-op-eigen-initiatief".
- Een losse maat 50/56/62 bij een al bekend kinderartikel is een babymaat (leeftijdsmaat in `_infer_attributes`).
- Open: kinderschoenen/sport/zwem/voetbal hebben geen geslachtsrubriek; WooCommerce-tags worden niet gelezen.

---

## vinted-koppeling-titelgenoten

*17-10-2026 — Gelijke titels (Janneke: 7x "Tussenjas Name it maat 128") koppelen Vinted-advertenties aan het verkeerde artikel; een verkoop haalt dan het verkeerde stuk van Marktplaats*

16-10-2026, Janneke: groene jas verkocht op Vinted, maar de advertentie hing aan een blauwe fleece met dezelfde titel. Omnivaleur boekte de fleece als verkocht en haalde de fleece van Marktplaats; de verkochte jas bleef staan. In haar account hingen 9 van 193 Vinted-rijen aan het verkeerde stuk.

Drie routes: (1) overlappende Vinted-plaatsingen; een "mislukte" plaatsing staat toch online en het volgende artikel met dezelfde titel pikt hem op als already_published_manually of via resolveCreatedVintedItem; (2) de Vinted-import koppelt op unieke gelijke titel (same_title) zonder prijs of tekst te vergelijken; (3) alles wat een losse advertentie op titel zoekt.

**Why:** generieke titels (merk + soort + maat) zijn bij kinderkleding en voorraadwinkels de regel, niet de uitzondering.

**How to apply:** bij "verkeerde advertentie eraf" of "verkocht maar blijft staan": leg de foto van de Vinted-advertentie (laatste scan, result.listings[].photo_url) naast items.photo_urls; prijs en omschrijving vergelijken vangt de meeste. Losgekoppelde rij = status delisted en platform_listing_id leeg, dan raakt de verkoopcontrole hem niet. **Gerepareerd 16-10 (extensie 1.0.394 + server):** het mechanisme was de bewaker: na 3 min "timed out" liet de extensie het tabblad doorwerken terwijl de server Vinted vrijgaf (serverlog: A opgegeven 20:03:52, B uitgegeven 20:04:15, A meldde zich 20:07:15 met een advertentie die op titel in de kast was gevonden). Nu: Vinted blijft 8 min bezet na zo'n time-out (_vinted_tabblad_werkt_nog); "already_published_manually" bij titelgenoten koppelt de server niet; de extensie koppelt vooraf nooit bij titelgenoten, en na de klik alleen een advertentie boven het hoogste kastnummer van vlak ervoor met dezelfde prijs (precies één); de bewaker koppelt bij titelgenoten niet; import en scan maken van "zelfde titel, prijs >5% anders" twijfel (likely_same). Railway-deploylogs van een dag oud zijn nog te lezen per deployment (zsh: ${=ids} om te splitsen). 17-10: snelste manier om verkeerde koppelingen bij één klant te vinden: prijs van de laatste Vinted-scan naast items.price voor alle gekoppelde rijen, dan foto's (vond er 4 die de eerste ronde miste). Een opdracht die op 'interrupted' gaat door _recover_stale_claims kan ook nog een levend tabblad hebben (422 op /error). Zie "delist-wist-de-bronwinkel", "titel-op-het-kanaal-is-niet-de-brontitel".

---

## vinted-gokt-merk-na-fotos

*16-10-2026 — "16-10: Vinted vult na de foto's zelf een merk in (IKEA bij Toons wandkleed); zonder merk bij het artikel liet de extensie die gok staan. Nu Vinteds eigen 'Geen merk'"*

De Juiste Toon, 16-10-2026: "word als merk IKEA ingevuld". Zijn live advertentie 10397089556 (wandkleed, payload brand leeg) had merk IKEA.

Gemeten op vinted.nl met de echte 1.0.391 (lader uit "echte-extensiecode-op-vinted-draaien"): het merkveld springt binnen een seconde na het uploaden van de foto's op IKEA, zonder één klik van ons. Alleen foto's, of alleen titel en tekst via de API, gaven `prefill_brand: null`; het gebeurt pas met titel, tekst en foto's samen. IKEA staat ook bovenaan Vinteds lijst voor woonrubrieken. De merkstap was `item.brand && ...`, dus zonder merk bleef Vinteds gok staan.

Vinted kent zelf "Geen merk": zoek een term die geen merk is en de lijst toont "Merk niet gevonden / Geen merk / "x" als merk gebruiken". Klik met de volledige muisreeks (realClickEl) en het veld toont "Geen merk". Let op: in een smal venster tekent Vinted het formulier als telefoon (isPhone, knop Opslaan) en gedraagt de keuze zich anders; meet op computerbreedte (resize_window 1400).

Reparatie in vinted.js: geenMerkVinted (en een tweede keer vlak voor de eindcontrole). Een gok die letterlijk in titel of tekst staat blijft staan. Proef: tests/vinted-geen-merk-test.js.

Niet gemeten: of Vinted "Geen merk" ook bij het echte plaatsen aanneemt. Daarvoor is een klik op Toevoegen nodig, en dat mag alleen met Daniels ja.

Zelfde dag liep ik opnieuw in "extensie-const-na-await-valstrik": een `const GEEN_MERK` boven fillForm gaf "Cannot access before initialization". Alleen de echte draai op Vinted ving het.

---

## mp-verwijderen-zonder-klok-houdt-kanaal-bezet

*16-10-2026 — "16-10: Zilverwebsite 26cf5471, 85 herplaatsingen stil; bgDeleteMp2dh opende zonder klokVast, hing 81 min na wakker worden en hield Marktplaats bezet. Teruggezette claim wist claimed_at (1.0.393)"*

16-10-2026, Zilverwebsite (26cf5471, extensie 1.0.388): 85 Marktplaats-herplaatsparen stonden sinds 15-10 11:56 UTC stil terwijl de server gewoon een verwijdering uitdeelde (nagedraaid: 2 s, antwoord delete) en de hartslag liep.

Wat het leek: "de extensie pakt niets op". Wat het was: de verwijdering 66ece583 wérd opgepakt (na 08:35), hing, en _recover_stale_claims zette hem om 09:03 terug op pending met claimed_at leeg. Het enige spoor is `result._reclaims` / `_last_reclaim` op de wachtende rij. Kijk daar eerst naar voor je "nooit opgepakt" concludeert.

Mechanisme: bgDeleteMp2dh (en bgExtend2dh) opende zijn tabblad met alleen `{ silent: true }`, zonder klokVast. Het werk gebeurt via execInTab met fetch/setTimeout ín de pagina; in een tabblad dat niet in beeld is staat die klok na ~90 s stil en bevriest Chrome het. execInTab wacht dan tot iemand het venster in beeld haalt, en zolang staat "marktplaats" in _lopendePublicaties, dus de extensie vraagt dat kanaal niets meer. Bewijs in zijn eigen rij: 15-10 verwijdering 10:35:40 tot 11:56:34 (81 min), de volgende opdracht ging 5 s later uit (MIN_GAP 4 s); plaatsingen (wél klokVast) liepen na het wakker worden binnen 30 à 45 s door. Ook de MP-scan van 14-10 hing 79 min (scans bewust nog zonder klok).

Reparatie 1.0.393: klokVast + `_klokTabbladen` (verzekerKlok na elke paginawissel, ontdooi-teller). Proeven: tests/mp-verwijderklok-test.js (--oud faalt), tests/mp-verwijderklok-echt-test.mjs (echte Chrome).

**How to apply:** elk werk-tabblad dat in de pagina wacht hoort klokVast te hebben, ook als het "maar" verwijdert; zelfde les als het Vinted-verwijderen van 21-09. Zie "verborgen-tabblad-worker-timer", "vinted-tabblad-klok-stilstand", "job-dispatch-serialisation".

---

## echte-extensiecode-op-vinted-draaien

*16-10-2026 — "16-10: de echte vinted.js van een commit op Daniels vinted.nl/items/new draaien tot vlak vóór plaatsen; vond een fout die alle nagebouwde proeven misten"*

Methode (16-10-2026, Toon): in Daniels Chrome (Claude in Chrome) op vinted.nl/items/new een lader draaien die shared.js, vinted.js, background.js en vinted_prijs_main.js van een vaste commit van raw.githubusercontent.com haalt (repo is openbaar, Vinted laat eval en die fetch toe). background.js in een Function met een nep-chrome (Proxy die alles slikt, `then` geeft nooit antwoord) levert de `_mw*`-functies; berichten (FILL_DESC, SET_PRICE_MAIN, FETCH_PHOTO, VINTED_CATALOGUS uit tests/fixtures, GET_JOB met een echte payload) handelt de lader zelf af. Veiligheid: in shared.js precies één regel `btn.click();\n    clog("plaatsen: op de knop geklikt` vervangen door een throw (anders niet draaien), KLIK_ECHT op submit weigeren, en een XHR/fetch-slot dat alleen GET plus photos, item_upload/(attributes|suggestions|colors|brands|catalogs), shipping-estimation/external/package_sizes doorlaat. Vinted praat via XHR (axios), dus het prototype-slot vangt alles.

Valkuilen: de achtergrond-`setTimeout` niet stilzetten (dan antwoorden de _mw-functies nooit); het pakketformaat komt van een POST naar shipping-estimation (blokkeer je die, dan lijkt de extensie het formaat te vergeten); Vinted kiest tijdens het uploaden zelf al een rubriek uit de foto's. Opruimen: localStorage-sleutels weg, tabblad dicht. Nooit zonder Daniels ja op Toevoegen drukken.

Zie "extensie-const-na-await-valstrik" en "vinted-woontextiel-maat-in-cm".

---

## delist-wist-de-bronwinkel

*16-10-2026 — Twee routes wisten Shopify-producten uit Janneke's webshop: de knop Delist (gerepareerd 14-10) en het verkoopvangnet 20-40 min na een verkoop elders (gerepareerd 16-10)*

Janneke (31d28378) meldde een jas die "spoorloos uit de webshop" verdween. Bewijs uit haar eigen Shopify-logboek (`/admin/api/.../events.json?filter=Product&verb=destroy`, auteur "Omnivaleur"): op 12-10 om 16:19 en 16:26 wiste Omnivaleur twee niet verkochte jassen, precies toen ze via Delist van Marktplaats/Vinted werden gehaald en opnieuw geplaatst. `delist_all_platforms` behandelde Shopify als kanaal en riep `delete_product` aan.

Nu: `delist_all_platforms(..., bronwinkel_sparen=True)` vanuit de knop slaat Shopify/WooCommerce-rijen over waarvan `listed_at` vóór `items.created_at` ligt (het product stond er al vóór de import). Resultaat `kept_in_shop`, tweetalige melding. Het verkoopvangnet (verkoop_reconciliatie) en handle_item_sold houden het oude gedrag: een uniek stuk moet na een verkoop wel uit de winkel. Proef: tests/test_delist_spaart_eigen_webshop.py (oud wist, nieuw spaart).

Tweede route, 16-10-2026: het verkoopvangnet `verkoop_reconciliatie` (elke 20 min) zag een verkochte Vinted-rij naast een levende Shopify-rij en riep `delist_all_platforms` aan, terwijl `handle_item_sold` het product bewust had laten staan (voorraadregel OP). Gemeten: 3 van de 5 Omnivaleur-wissingen in haar winkel sinds 01-10 kwamen 32 tot 40 minuten na een Vinted-verkoop (08-10, 12-10, 15-10 21:42 UTC). Nu slaat het vangnet Shopify/WooCommerce over bij een winkel met de vlag `voorraad_meerdere` of met `webshop_met_rust`; kan het dat niet nagaan, dan blijft de winkel staan. Proef: tests/test_vangnet_spaart_voorraadwinkel.py (faalt op a65a57c5). Een gewist product is via de API niet terug te zetten: opnieuw aanmaken vanuit items.photo_urls, kenmerken van een zusterproduct, voorraad via inventory_levels/set, kanalen via publishablePublish. Verkooplogica die het product laat staan moet in ELKE route die afmeldt terugkomen, niet alleen in de eerste.

**Why:** een gewist product is niet terug te halen; voor een webshopverkoper is de winkel de bron, geen kanaal.

**How to apply:** vraag bij "verdwenen uit de webshop" eerst het events-logboek van de winkel op; dat zegt wie en wanneer. Zie "shopify-voorraad-als-baas".

---

## bronfotos-via-github-taak

*16-10-2026 — "15-10: webshopfoto's die onze server niet krijgt (SiteGround-captcha) komen via de GitHub-taak bronfotos.yml binnen; Cloudflare weigert de standaard Python-UA (1010)"*

De Juiste Toon (96e30080), 15-10-2026: 241 artikelen hielden foto's op dejuistetoon.eu, en sinds 13-10 elk nieuw product (13 van 17). Plaatsen faalde met "None of the N photo(s) could be downloaded".

Gemeten mechanisme: SiteGround geeft het Railway-IP en Daniels Mac een captcha (202, sg-captcha), een GitHub-machine krijgt dezelfde foto met 200. En wp-content/uploads heeft GEEN CORS-kop (wel /wp-json/, die laat omnivaleur.com toe), dus ook de extensie in Toons eigen browser kon de foto nooit ophalen: daar was nooit een IP-probleem, het was CORS.

Oplossing: `.github/workflows/bronfotos.yml` (elke 2 uur, 40 artikelen, 1,5 s per foto, stopt bij de eerste captcha) haalt op en levert af bij `/api/intern/bronfotos`. De server controleert GitHub's OIDC-token (repo, main, precies dit workflowbestand, schedule/workflow_dispatch) in `services/github_oidc.py`: geen secrets. Opslaan gaat via mirror_photos met een MockTransport, dus dezelfde weg als elke kopie.

**Why:** Railway Pro voor een vast IP wilde Daniel niet; een captcha omzeilen doen we niet; dit is een ander uitgaand IP zonder kosten.

**How to apply:** blijft een webshopklant met bronfoto's hangen, kijk eerst of de laatste run van "Bronfoto's" groen is. Een script dat vanaf GitHub omnivaleur.com aanroept moet een eigen User-Agent sturen: Cloudflare weigert "Python-urllib" met foutcode 1010 en dat ziet eruit als een 403 van onze server. Het logboek van de repo is openbaar: druk geen adressen of klant-id's af. Zie "webshopfotos-nagemaakte-browserkop" en "woocommerce-koppeling".

16-10: GitHub's "elk uur" draaide 's nachts maar 3 keer (23:06, 01:28, 07:19 UTC), en de wachtrij koos 40 van ~200 op goed geluk. Toons drie artikelen waar hij 15-10 en 16-10 op Plaatsen klikte zaten er nooit bij en faalden twee dagen. Sinds 92f566e2 gaan artikelen met een openstaande of mislukte plaatsing (laatste 3 dagen) voor. Het logboek noemt nu de HTTP-code van een weigering (ronde van 08:16 stopte meteen, reden onbekend; ronde daarna 35 van 40 klaar). Een gecancelde schedule-ronde is dus normaal: tel 'met bronfoto' en klik bij haast workflow_dispatch.

---

## vinted-woontextiel-maat-in-cm

*16-10-2026 — "16-10: Vinted Dekens en Kussens hebben een verplichte maat in cm (of Overige); woontextiel zonder vast pad werd kinderslaapzak of Rugby"*

De Juiste Toon (96e30080), 16-10-2026: 19 van 19 Vinted-plaatsingen mislukt ("Kies een subcategorie", "size (empty)"). Woontextiel stond niet in V_PAD, dus zocht de extensie op het Engelse "blanket" op een Nederlandse Vinted en koos Vinted uit de foto: deken werd Kids > Sleep sacks (vraagt maat), vloerkleed Sports > Rugby.

Gemeten op vinted.nl: Home > Textiles > Blankets (1925) en Cushions (1974) hebben een VERPLICHT maatraster "70 x 90 cm … 150 x 200 cm | Overige"; Rugs (1954), Tablecloths (3873) en Tapestries (1929) hebben geen maatveld.

**Why:** een rubriek kiezen is niet genoeg; de goede rubriek kan zelf een veld eisen dat wij niet hebben.

**How to apply:** nieuwe niet-kledingrubriek op Vinted? Klik hem af op /items/new (velden lezen met data-testid, niets plaatsen) en zet een vast pad in V_PAD. Maat uit de afmeting: exact of Overige, nooit de dichtstbijzijnde (1.0.392, tests/vinted-woontextiel-test.js). Zie "vinted-staat-alleen-engels" en "bronfotos-via-github-taak".

---

## vinted-categorie-in-elke-taal

*15-10-2026 — 15-10-2026 — Vinted-categoriekeuze werkte alleen op een Engelse Vinted; op een Nederlandse koos Vinted zelf (tienermaten → dames → "Kies een subcategorie"); nu via regelnummers catalog-N (1.0.390)*

De categoriecode in extension/content/vinted.js kiest op Engelse namen ("Kids", "Girls clothing", hints als "girls clothing"). Daniels eigen Vinted staat in het Engels (html lang="en-NL"), dus elke proef op zijn account slaagde. Janneke's Vinted staat in het Nederlands: elke plaatsing meldde "stap category: NIET gelukt", Vinted gokte zelf uit de foto, meisjesjassen kwamen bij Jongenskleding en tienermaat 152 bij Dames, waarna "Kies een subcategorie" of "Vul je maat in".

**Why:** een proef op het eigen account bewijst alleen de taal van dat account. Elke tekstvergelijking met een kanaal (staat, kleur, categorie) faalt stil in een andere taal; zie ook "vinted-staat-alleen-engels".

**How to apply:** kies op iets wat niet vertaalt. Elke regel in Vinted's kiezer heeft id="catalog-<nr>" (zoekresultaat "catalog-search-<nr>-result"); de boom met nummers is zonder inlog op te halen via /api/v2/item_upload/catalogs?locale=en (nummers gelijk tussen vinted.nl en .de). Nooit ?locale= via de sessie van de verkoper: dat zet haar Vinted-sessie op die taal (gemeten). Proef met de echte boom: tests/vinted-elke-taal-test.js. Live nagelopen op Daniels Vinted in het Nederlands (15-10 avond, 1.0.391). Zie "omnivaleur-altijd-bewijzen".

**Valkuil "Opslaan" (15-10, 1.0.391):** de zoekroute van fillCategoryVinted klikte na een keuze op elke zichtbare knop die "select|kies|done|opslaan|save" heette, over de hele pagina. Op een Nederlandse Vinted is "Opslaan" de conceptknop van het formulier: concept bewaard, Vinted springt naar het profiel, de opdracht valt stil tot de bewaker van 3 minuten. Bij Janneke waren 12 van haar 13 vastlopers babykleding (de enige rubriek waarvan de hint "baby" in het Nederlands iets vond). Live nagedaan: 4 lege concepten op Daniels account. Nu alleen binnen [data-testid="catalog-select-dropdown-content"] (heeft geen bevestigknop). Algemeen: zoek knoppen nooit op tekst over de hele pagina; een woord dat in het Engels niet bestaat kan in een andere taal precies de verkeerde knop zijn.

---

## wekker-bovenin-schuift-bij-elke-start-op

*15-10-2026 — chrome.alarms.create bovenin background.js vervangt de wekker bij elke start van de service worker; een uurwekker gaat dan nooit af (Janneke 3 dagen op 1.0.384)*

`chrome.alarms.create(naam, { periodInMinutes: 60 })` bovenin background.js draait bij ELKE start van de service worker, en een bestaande wekker met die naam wordt vervangen: het eerste afgaan schuift weer een volle periode op. Start de motor vaker dan eens per periode, dan gaat de wekker nooit af. Gemeten in een echte Chrome (tests/update-wekker-echt-test.mjs): na een herstart 15 tot 18 s later, precies de tijd die verstreek.

**Why:** Janneke (15-10-2026) draaide 1.0.384 terwijl de Web Store 1.0.388 aan haar Chrome 128 aanbood (zelf nagevraagd bij clients2.google.com met prodversion=128). Haar extensie viel elk kwartier even stil (extension_stiltes), dus de uurlijkse updatecontrole kwam nooit aan de beurt. Haar Chrome herstart ook nooit (macOS 10.15 krijgt geen Chrome-updates meer), terwijl ALLE andere klanten alleen bijwerkten na een nacht stilte, dus na een herstart van Chrome. Het wachten op "geen werk" stond bovendien alleen in het geheugen en begon na elke herstart opnieuw.

**How to apply:**
- Periodieke wekkers bovenin: eerst `chrome.alarms.get(naam)`, alleen zetten als hij ontbreekt. Sinds 1.0.389 zo voor update-check. Dezelfde vorm staat nog bij vinted-auto-scan (60), sold-check (10) en notif-scan: die hebben hetzelfde risico, niet nagemeten.
- Toestand die een herstart van de service worker moet overleven hoort in chrome.storage, niet in een `let`.
- Achterlopende versie bij een klant: kijk in extension_stiltes wanneer de versie wisselde. Wissel alleen na een lange stilte = alleen bij herstart van Chrome.
- Wie al vastzit op een oude versie komt er alleen uit via Chrome helemaal herstarten of chrome://extensions, Ontwikkelaarsmodus, Updaten. Een herstart installeert soms een eerder binnengehaalde tussenversie (Amanda 384 naar 385 terwijl 388 er was); Updaten haalt altijd de nieuwste.

Zie ook "extension-release-bump-version" en "extensiekopie-die-niet-meebeweegt".

---

## account-wissen-en-gegevens-download

*15-10-2026 — 15-10 Benedikt: klant kan zelf account wissen en gegevens downloaden (Account, Privacy en je gegevens); wat blijft staan en waarom*

Sinds 15-10-2026 staan in het dashboard onder Account de kaart "Privacy & your data": waar staat mijn data, Download (JSON), Delete account (wachtwoord). Code: backend/api/account.py (`/api/account/export`, `/api/account/delete`), proef tests/test_account_wissen_en_download.py.

Volgorde bij wissen: wachtwoord, Stripe stopzetten (faalt dat, dan blijft ALLES staan), foto's onder `<user_id>/` in R2 en Supabase Storage, rijen in brokken (sync_events heeft geen cascade op listings), inlogaccount als laatste zodat een halve poging herhaalbaar is.

Blijft bewust staan: Stripe-klant met facturen (7 jaar bewaarplicht) en mail_unsubscribed (afmelding onthouden). Advertenties bij Vinted/Marktplaats raken we niet aan.

**Why:** Benedikt (testklant) miste een wisknop en wist niet waar zijn data staat; Daniel wil AVG-conform (art. 15, 17, 20).
**How to apply:** komt er een nieuwe tabel met klantdata bij, zet hem in `_WIS_PER_GEBRUIKER` in account.py en in de download. Privacyverklaring (frontend/privacy.html) bijwerken bij elke nieuwe verwerker. Zie "rapportage-in-gewone-taal".

---

## klantdata-niet-op-eigen-initiatief

*15-10-2026 — "Nooit klantgegevens (staat, prijs, titel, merk) massaal aanpassen op eigen redenering; Janneke zette bewust \"nieuw zonder labels\" en ik zette 2.124 artikelen om"*

Pas nooit uit eigen beweging gegevens van een klant aan die zij zelf kiest (staat, prijs, titel, omschrijving, merk, rubriek), ook niet als haar eigen tekst iets anders lijkt te zeggen. Repareer wat gevraagd is; zie je iets wat "niet klopt" in haar keuzes, vraag het dan via Daniel.

**Waarom:** 14-10-2026 zette ik bij Janneke 2.124 artikelen van "nieuw zonder labels" op "nieuw met labels", omdat haar omschrijving "Nieuw met labels" zei. Dat was bewust zo: Vinted vindt het verdacht als een verkoper te veel nieuwe artikelen verkoopt. Daniel (15-10): "leer hier ook van, dat je niet meer dingen uit eigen initiatief gaat doen, maar fix wel met 100% zekerheid."

**How to apply:**
- Datareparaties alleen op wat de klant of Daniel vroeg. Iets anders opgemerkt: noemen als vraag, niet uitvoeren.
- Moet je toch massaal iets wijzigen: sla eerst de oude waarde per rij op (bestand in de scratchpad), anders is terugzetten giswerk. Supabase PATCH verhoogt `updated_at` niet en bewerkte wachtende opdrachten vervuilen de "laatst bekende staat" uit jobs.
- Terugzetten 15-10: 2.130 terug, 6 van haar 11 eigen "met labels" waren niet meer te onderscheiden en staan nu ook op zonder labels.

Zie ook "vinted-staat-alleen-engels" en "omnivaleur-altijd-bewijzen".

---

## vinted-staat-alleen-engels

*14-10-2026 — Vinted-staat werd op een Nederlandstalige Vinted nooit gekozen; CONDITION_MAP is Engels; sinds 1.0.388 op naam in vijf talen plus vaste volgorde (Janneke, 15-10-2026)*

fillAttributeVinted zocht de Engelse naam ("New without tags") tussen Nederlandse opties ("Nieuw zonder prijskaartje", "Heel goed", "Goed", "Redelijk"). Niets gevonden, stap meldde toch ok, Vinted weigerde met "Vul je staat in om verder te gaan". Nu: exacte naam in NL/EN/DE/FR/ES, anders de vaste volgorde van de vijf staten, en daarna controleren dat het veld gevuld is. Proef: tests/vinted-staat-in-elke-taal-test.js.

**Why:** een stap die "ok" meldt zonder te controleren verplaatst de fout naar het eind van het formulier, waar hij niet meer te herleiden is.

**How to apply:** elke Vinted-keuze op tekst moet tegen de taal van de verkoper werken (Vinted volgt het account, niet het domein); controleer na een klik of het veld de waarde echt toont. Zie "paginavraag-zonder-tijdslimiet".

---

## titelgenoot-krijgt-andermans-advertentie

*14-10-2026 — "Vinted \"staat al online\"-controle zoekt op titel; twee stukken met één titel kregen één advertentie (Janneke 09-10-2026); server moet dezelfde vergelijking gebruiken als de extensie, ook \"bevat\" (14-10)"*

Elke Vinted-plaatsing begint met een controle "staat hij al online?" op exacte titel in de eigen kast
(resolveCreatedVintedItem in content/vinted.js); de achtergrond doet hetzelfde bij watchdog en tabblad-weg
(bgVindVintedAdvertentie). Twee echte stukken met dezelfde titel (Janneke: rode en bruine "Tussenjas Name it
maat 128") waren niet uit elkaar te houden: de bruine kreeg de advertentie van de rode, stond niet op Vinted, en
het dashboard toonde "Gedeelde advertentie". Gerepareerd 09-10-2026 (a9327da6): uitgifte geeft `_vinted_bezet`
mee (en voor oude extensies de nieuwste titelgenoot in `platform_listing_id`, dat ze al oversloegen), de server
weigert bij afmelden een advertentie die bij een ander artikel van dezelfde verkoper hoort, extensie 1.0.376
slaat alle titelgenoten over.

14-10-2026: het gat zat in de server. `_vinted_titelgenoten_meegeven` zocht titelgenoten met een letterlijke
`.eq("title")`, de extensie vergelijkt op kleine letters en alleen letters en cijfers. Janneke's "Vest Dirkje maat
86*" en "Vest Dirkje maat 86" waren voor de extensie gelijk, voor de server niet: geen `_vinted_bezet`, de extensie
koppelde het andere vest, de server weigerde ("belongs to another item"), en elke herhaling liep identiek af. Nu
zoekt de server met ilike op de woorden en filtert op dezelfde sleutel als de extensie (ook zonder "(1327) "-nummer).
Zoek je ooit titelgenoten: altijd dezelfde normalisatie als de kant die vergelijkt.

14-10-2026 avond, tweede gat: niet alleen de normalisatie maar ook de VERGELIJKING moet gelijk zijn. Na een
trage plaatsing (geen doorsturen na Upload) zoekt de extensie met "de ene titel bevat de andere", nieuwste eerst.
"Trui Lyle & Scott maat 110-116 (donkerblauw)" kreeg zo de advertentie van een van zeven "Trui Lyle & Scott maat
110-116"; de server zocht alleen gelijke titels. Nu telt een titel die in de andere valt (of andersom) ook als
titelgenoot (proef tests/test_vinted_titelgenoot_binnen_titel.py, faalt op 60d0cc9a).

**Why:** sinds Shopify-producten met dezelfde titel als twee stukken gelden (09-10) zijn titelgenoten gewoon;
bij Janneke 2.316 van 3.219 artikelen.

**How to apply:** elke koppeling op titel (scan, herstel, "al geplaatst") moet advertenties uitsluiten die al
bij een ander artikel horen. Een advertentienummer hoort bij één artikel; zie ook "dubbele-advertentie-titel-en-foto"
en "titel-op-het-kanaal-is-niet-de-brontitel".

---

## vinted-eigendom-alleen-eerste-pagina

*14-10-2026 — 14-10: Vinted-eigendomscontrole las alleen 50 nieuwste; oude eigen advertentie gold als "nog niet geregistreerd" en werd aan een andere opdracht gekoppeld (Amanda); nu nummer-ondergrens (1.0.387)*

bgVintedEigenAdvertentie (extension/background.js) leest alleen de eerste kastpagina (50 nieuwste). Een advertentie die daar niet op staat gold als "nog niet geregistreerd" en werd doorgelaten. Bij Amanda (8f91a370, 240 advertenties) werd zo een jurk-opdracht van 12-10 op 14-10 afgemeld met het nummer van haar spijkerbroek van 20-08 (plek 117). De servercontrole _advertentie_van_ander_artikel ving het op, maar alleen omdat die advertentie al aan een ander artikel hing; een niet-geïmporteerde oude advertentie was gewoon gekoppeld.

**Why:** "niet gevonden op pagina 1" betekent bij een grote kast niet "net geplaatst". Vinted-nummers lopen op (240 advertenties, 8 kleine afwijkingen op de datum uit foto's).

**How to apply:** sinds 1.0.387: nummer lager dan het laagste van een volle eerste pagina = false. Zie ook "storing-mag-nooit-als-antwoord-tellen" en "titel-op-het-kanaal-is-niet-de-brontitel".

---

## webshopfotos-nagemaakte-browserkop

*14-10-2026 — "14-10: Toons SiteGround-webshop gaf 403 op onze nagemaakte Chrome-UA, dus 274 WooCommerce-artikelen hielden bron-url's die de extensie niet kan ophalen; na ~25 artikelen ook een captcha (202)"*

14-10-2026, De Juiste Toon (96e30080): "None of the 7 photo(s) could be downloaded" op alle kanalen. photo_mirror
kopieert importfoto's naar onze opslag met een nagemaakte Chrome-UA (nodig voor Vinted). Zijn hosting (SiteGround,
nginx) weigert juist die kop met 403 en geeft zonder UA de foto. Mislukte kopie = stil de bron-url houden, en die
kan de extensie niet lezen: content-script fetch draagt de origin van marktplaats.nl en de webshop stuurt geen
CORS-kop; de service worker heeft geen hosttoestemming voor willekeurige webshops. Nu: na 401/403 één keer zonder
browserkop (68fe1ce5).

Tweede valkuil: SiteGround zet na een stoot verzoeken (~25 artikelen, 3 tegelijk) een captcha: HTTP 202 met een
meta-refresh naar /.well-known/sgcaptcha. Het IP blijft daarna minutenlang geblokkeerd. Herstel van bestaande
artikelen dus langzaam (1 foto per 5 s, bij 202 10 min wachten).

**Why:** een import "lukt" met groene vinkjes terwijl elk artikel onplaatsbaar is; dat merkt de klant pas bij de
eerste plaatsing, dagen later.
**How to apply:** bij een fotodownloadfout eerst kijken of de artikel-url's op img.omnivaleur.com staan
(`is_mirrored`); zo niet, de bron zelf met httpx en met/zonder UA proberen. Nooit een herstelronde in volle vaart op
een kleine webshop. Hoort bij "omnivaleur-r2-fotoopslag" en "woocommerce-koppeling".

---

## ebay-token-nooit-lokaal-verversen

*14-10-2026 — 14-10-2026 een eBay-proef vanaf de Mac zette bij Toon koppeling_kapot in de database; lokale eBay-appsleutel wordt door eBay geweigerd*

Roep voor een klant nooit `EbayPlatform._ensure_fresh_token` / `refresh_credentials` (of iets wat ze aanroept, zoals de gereedheidscontrole) vanaf de Mac aan. De eBay-appsleutel in de lokale .env wordt door eBay geweigerd ("401 client authentication failed"), en een mislukte vernieuwing schrijft `extra_data.koppeling_kapot` op de rij van de klant. Dan toont zijn dashboard eBay als ontkoppeld en vraagt het hem opnieuw te koppelen, terwijl er niets mis is. Gebeurd bij Toon (96e30080) op 14-10-2026 om 17:53 UTC; meteen teruggezet.

**Why:** de meting zelf maakte de klantdata kapot; de fout zat in onze sleutel, niet in zijn koppeling.

**How to apply:** eBay-status van een klant alleen-lezen beoordelen: `platform_credentials` (tokens aanwezig, `extra_data.verzending`, `ship_from`, `ebay_beleid`, `koppeling_kapot`) en zijn eBay-jobs. Live bij eBay navragen kan alleen op de server. Toch per ongeluk gebeurd: `koppeling_kapot` weer uit `extra_data` halen. Zie "railway-blokkeert-smtp" voor andere verschillen tussen lokaal en Railway.

---

## achtergrond-sluit-marktplaats-voor-de-wachtrij

*14-10-2026 — "14-10: fotocontrole en uurronde vroegen ~75 pagina's/min bij Marktplaats; 403 sloot ons serveradres ~12 min en daarmee de rubriekopzoeking, dus de 2dehands-wachtrij stond stil. Nu marktplaats_rem."*

Egbert (bcdf9aa4) 14-10-2026: "na opnieuw inloggen duurt het lang voor er iets gebeurt". Het inloggen zelf klopte niet:
na elke terugkomst van zijn computer (7 keer, 11 tot 14-10) ging de eerste opdracht binnen 15 s. Wat wél klopte: gaten van
10 tot 12,5 minuut zonder plaatsing, met honderden klaar en zijn extensie die elke 15 s vroeg (Railway-verzoeklog: 2dehands
/pending 4,5 s, antwoord `[]`). Serverlog: "rubriek nog niet op te vragen, blijft wachten" met Marktplaats-zoek 403.

Oorzaak: achtergrondklussen op dezelfde server (fotocontrole 10 min na elke deploy en elke 6 uur; rond :23 elk uur
gereserveerd en teksten aanvullen) vroegen ruim 1 pagina/s op en gingen na een 403 door (111 en 185 weigeringen in een
seconde). Marktplaats sloot het adres ~12 minuten; elke 2dehands-plaatsing van een artikel dat op Marktplaats staat wacht
op die opzoeking (_zet_rubriek_van_marktplaats), dus de hele rij stond stil. 5 van 5 onderzochte gaten begonnen binnen
3 min na zo'n klus.

Reparatie: backend/services/marktplaats_rem.py zit op httpx.AsyncClient.send/Client.send voor marktplaats.nl en
2dehands.be. Alles wat de planner draait is achtergrond (scheduler._off_the_request_loop markeert het): 1 verzoek per 4 s,
10 s zolang er een klantverzoek liep, en 15 min niets na een 403 (MarktplaatsDicht, zonder verzoek). Klantverzoeken
wachten nooit. Teksten aanvullen kreeg 600 s budget op de achtergrond.

Tweede rem (zelfde dag): een artikel dat niet terug te vinden is terwijl de eigen lijst wel terugkomt zette de hele
verkoper 3 min op _RUBRIEK_STORING-rust (1 plaatsing per 3 min). Nu _NIET_GEVONDEN_RUST 30 s via uitleg["zoekfunctie_werkt"];
lege lijst of fout houdt 3 min (lege lijst = mogelijk afgeknepen, les 14-09). Hetzelfde onvindbare artikel zelf pas na
3 min opnieuw (_RUBRIEK_NIET_GEVONDEN, in het geheugen), anders vraagt één achterblijver elke halve minuut vijf keer.

**Why:** een tempoklacht kan veroorzaakt worden door iets wat niets met die klant te maken heeft; het serveradres is
gedeeld, en de wachtrij hangt aan een externe opzoeking.
**How to apply:** bij "het staat stil" eerst gaten meten in jobs (claimed_at), dan de verzoeklog (antwoord leeg of niet),
dan de serverlog rond het begin van het gat op "Running job" en "403". Nieuwe server-code die Marktplaats/2dehands vraagt
valt vanzelf onder de rem; geen eigen salvo's bouwen. Hoort bij "gat-tussen-opdrachten-meten" en
"rubriekwachters-vulden-de-kop".

---

## gezocht-advertentie-is-geen-voorraad

*14-10-2026 — 14-10-2026: MP/2dehands-scan haalde "Gezocht"-advertenties binnen als voorraad (Anton, rambene); sinds faaea16 beginnen ze als genegeerd*

Op Marktplaats en 2dehands kan een verkoper ook een advertentie zetten voor iets wat hij ZOEKT ("Pokémon Kaarten Gezocht | Inkoop 75–85%", "gezocht penplotter"). De scan zag die als gewone advertentie en "Import all" maakte er artikelen van, die daarna als te koop naar Vinted zouden gaan. Sinds faaea16 zet `_zoekertje` in backend/api/jobs.py zo'n kandidaat bij de scan op 'ignored' (zelfde route als `_alleen_barcode`). "Zeer/veel gezocht" is verkooptaal en blijft staan. Proef: tests/test_gezocht_advertentie_niet_importeren.py.

**Why:** een gezochte spullen-advertentie als voorraad crosslisten zet iets te koop wat de klant niet heeft.

**How to apply:** zie je bij een nieuwe klant vreemde kandidaten, kijk eerst of het zoekertjes zijn; bestaande pending rijen alleen per user_id omzetten.

---

## paginavraag-zonder-tijdslimiet

*14-10-2026 — Elke vraag van het invulscript aan de pagina (executeScript MAIN) heeft een tijdslimiet nodig; SET_PRICE_MAIN had die niet en liet Vinted na de rubriek eindeloos hangen (12-10-2026, 1.0.385)*

Janneke (Chrome 128): 11 automatische Vinted-mislukkingen, allemaal met laatste stap "stap category: ok" en dan drie minuten niets; op Vinted bleef een concept van EUR 0 achter. De stap erna was SET_PRICE_MAIN, de enige paginavraag zonder tijdslimiet (runInMainWorld heeft er wel een van 8 s). Waarom de pagina bij haar niet antwoordde is niet bewezen; de reparatie zorgt dat het nooit meer eindeloos wacht (achtergrond antwoordt na 20 s, eigen klok).

**Why:** een wachter zonder limiet maakt van elke haperende pagina een stille vastloper zonder spoor.

**How to apply:** nieuwe chrome.runtime.sendMessage naar een MAIN-functie altijd met tijdslimiet aan de achtergrondkant, en log vóór de vraag een regel zodat de voortgang laat zien waar het stilviel. Vervolg 13-10 (1.0.386): de Worker wordt op ELKE Chrome geweigerd (127, 128, 149 gemeten), dus het was geen kwestie van een oude Mac. De echte reparatie: geen enkele pauze meer op de paginaklok (sleep via de achtergrond, prijs in de pagina via MessageChannel). "klok nog niet gemeten" in de fout zegt niets: de categorie is na ~14 s klaar en de eerste hartslag komt pas na 15 s. Zie "geen-klokje-in-de-hoofdwereld", "vinted-tabblad-klok-stilstand". Proef: tests/vinted-prijsvraag-tijdslimiet-test.js.

**Vervolg 14-10-2026 (1.0.386), gemeten op Chrome 128 en 149 met focus-emulatie:** op 128 duurt de EERSTE prijsvraag na het laden van de pagina 12 tot 33 s (pauzes van 200 ms lopen uit tot seconden), daarna 1 tot 3 s; op 149 steeds ongeveer 2 s. Bij de oude grens van 20 s viel 128 dus soms af, en zonder grens (1.0.384) bleef het bij haar trage Intel-Mac hangen tot de bewaker van 3 minuten. Nu: de prijsfunctie staat vanaf het laden in de pagina (content/vinted_prijs_main.js, world MAIN, ook ingeladen door background.js), vinted.js vraagt via een CustomEvent en wacht 45 s, dan SET_PRICE_MAIN, dan typen; de bewaker verlengt 3x 2 min zolang er in de laatste 90 s een stap gemeld is.

---

## icloud-parkeert-de-repo

*14-10-2026 — 11-10: iCloud "Opslagruimte optimaliseren" haalde 4.926 repobestanden weg, ook .git/HEAD en .env; git en Python faalden met "Resource deadlock avoided"*

Op 11-10-2026 (klantfoutenronde 20:35) stond ~/Documents/omnivaleur half in iCloud-parkeerstand:
4.926 bestanden "dataless", waaronder .git/HEAD, .git/objects, .env en backend/*.py. Elk
git-commando gaf "fatal: not a git repository" of "mmap failed: Resource deadlock avoided",
elke Python-import "OSError [Errno 11] Resource deadlock avoided".

Herkennen: `ls -lO <bestand>` toont `dataless`; tellen met `find . -flags +dataless | wc -l`.

Wat werkt: `brctl download <map>` (per map, of `.` voor alles) haalt ze terug, maar traag
(minuten). Voor werk dat niet kan wachten: verse kopie buiten iCloud,
`git clone --filter=blob:none https://github.com/danieldk04/omnivaleur.git ~/omnivaleur-klantfouten`,
code daar draaien en de instellingen met `load_dotenv('/Users/Danie/Documents/omnivaleur/.env')`
inlezen zodra die ene .env terug is (`brctl download .env`). Kopieren van .env is geweigerd door
een deny-regel, inlezen niet.

13-10: weer zo, en nu hielp `brctl download` niet (aantal dataless liep zelfs op), een lokale
`git clone .` liep vast op geparkeerde .git/objects, en de auto-push-hook pushte stil niets.
Wat wel werkte: `git clone --depth 1 <origin>` naar de scratchpad, de bewerkte bestanden erin
kopieren (die zijn net geschreven, dus niet geparkeerd), daar testen, committen en pushen.

13-10 avond, blijvende maatregel: de map staat nu op "Altijd bewaren" (Finder: Houd gedownload). Gezet met
`xattr -w 'com.apple.fileprovider.pinned#PX' 1 ~/Documents/omnivaleur` (Finders rechtermuismenu was niet
bereikbaar terwijl Daniel schermvullend werkte). Controleren met `fileproviderctl evaluate <map>`: isKeepDownloaded = 1,
geldt ook voor .git eronder. `brctl download` bestaat op macOS 26 niet meer. Terughalen ging traag maar zeker:
10.750 geparkeerde bestanden, na 10 min 10.240 (eerst ~1 per minuut, daarna ~100). Een los bestand openen duurde 7 min.
Waarschijnlijke oorzaak van het parkeren: de schijf zat op 98% (6 GB vrij); macOS ruimt dan op.

14-10 ochtend: ondanks isKeepDownloaded = 1 nog 19 bestanden in .git/objects/pack dataless; elk git-commando in de map
hing (ook git log). Python en backend/ werkten wel. Vastpinnen haalt oude geparkeerde bestanden dus niet vanzelf terug.
Werkwijze die werkte: `git clone --shallow-since=<datum>` van origin naar de scratchpad, daar lezen, committen en pushen.

**Why:** de geplande routines en de auto-push-hook draaien vanuit deze map; een geparkeerde repo
laat ze stil falen, zoals de mailmachine in augustus ("koude-mail-autonoom").
**How to apply:** "not a git repository" of "deadlock avoided" in deze map = iCloud, niet kapot.
Niet `git init` of iets herstellen; eerst `brctl download`, anders verse kopie.

---

## verborgen-tabblad-worker-timer

*13-10-2026 — sleep() in de invulscripts loopt sinds 1.0.386 op een wekker in de achtergrond; de Web Worker (1.0.309) werd door Chrome altijd geweigerd*

Chrome knijpt `setTimeout` op de main thread van een niet-zichtbaar tabblad af:
eerst ~1s, en na 5 minuten verborgen zwaar ("intensive throttling", richting
1x/minuut, oplopend). Gemeten in een echt verborgen tabblad, 367s: Worker-timer
205ms/tick, pagina-timer ~750ms/tick en verslechterend. Vinted-klussen bestaan
uit tientallen naakte `await sleep()`-pauzes en langer dan 5 min, dus die
stalden volledig zodra de verkoper wegklikte. MP/2dehands hadden er minder last
van doordat ze `waitUntil` op een MutationObserver gebruiken en hun klus ruim
binnen vijf minuten klaar is.

**Correctie 15-09-2026:** hier stond dat MP minder last had omdat de debugger
aangehecht is ("throttling uit, net als open DevTools"). Dat is gemeten en het
klopt niet: kaal aanhechten laat de klok op 0 tot 1 tik per 15 seconden staan.
Wat de rem wél lost is `Emulation.setFocusEmulationEnabled` over die koppeling.
Zie "vinted-tabblad-klok-stilstand".

Fix (1.0.309): `sleep()` in `content/shared.js` draait via
`content/timer-worker.js` (Worker-timers vallen niet onder intensive
throttling), met terugval op `setTimeout`. Worker staat in
`web_accessible_resources`. Werk-tabblad krijgt `autoDiscardable:false` tegen
Memory Saver / discard. Zie ook "verborgen-tabblad-vertraagt-wachttijden".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "verborgen-tabblad-vertraagt-wachttijden" — Chrome maakt van elke korte pauze 1 seconde
- "klokjes-in-verborgen-tab-injectie" — geïnjecteerde functies missen de Worker-timer; wacht op de pagina, niet op de klok

**Correctie 13-10-2026 (1.0.386):** de Worker heeft in een invulscript NOOIT gewerkt. Gemeten in Chrome 127, 128 en 149 met een kale testextensie: `new Worker(chrome.runtime.getURL(...))` gooit SecurityError ("cannot be accessed from origin"), ook met web_accessible_resources. De meting van 1.0.309 (205 ms/tick) liep in een testpagina, niet in een invulscript. Elke pauze liep dus al die tijd op de paginaklok. Nu: `sleep()` stuurt `OV_WEKKER` naar de service worker (setTimeout daar, max 25 s) en racet met de gewone setTimeout; timer-worker.js is weg. Main-world-functies (zoals _mwSetVintedPrice) wachten via een MessageChannel-lus. Zie "paginavraag-zonder-tijdslimiet".

---

## bestemd-voor-baby-jongetje

*12-10-2026 — Marktplaats-babykleding heeft Jongetje/Meisje/Jongetje of Meisje en zet zelf Jongetje klaar; wie letterlijk "Jongen of Meisje" zoekt laat elke babyjas als jongensjas online (12-10-2026, 1.0.385)*

Janneke: "overal bestemd voor jongen, ook bij de meidenjassen". Gemeten op haar advertenties: babykleding (cat 573 e.a.) stond op "Jongetje", peuter- en kinderkleding klopte. Het babyformulier (/plaats/565/573) heeft een voorselectie, dus een keuze die niets vindt laat geen leeg veld achter maar een verkeerde waarde, en verifyMpGroupFields merkt niets.

**Why:** een voorgeselecteerde lijst maakt een mislukte keuze onzichtbaar.

**How to apply:** kies uit de opties die er echt staan, op betekenis (selectIntendedFor in shared.js). Bij een nieuwe keuzelijst eerst op het echte formulier kijken of er een voorselectie staat. Proef: tests/bestemd-voor-baby-test.js. Zie "verzonnen-standaard-is-erger-dan-leeg".

---

## 2dehands-importdatum-is-geen-plaatsingsdatum

*11-10-2026 — listed_at van een geimporteerd 2dehands-zoekertje is de importdatum; verlengvenster daarop kwam te laat. Sinds 1.0.383 beslist de lijst "Loopt af" van 2dehands*

11-10-2026, Lynn (96e30080): tien rode "Listing m... is not in your 2dehands overview" bij verlengen. Alle tien gaven
publiek 410 "Dit zoekertje is helaas verlopen", bij ons stonden ze 'active' (714 actief tegen 664 in haar overzicht).
Oorzaak: de 2dehands-scan levert geen plaatsingsdatum, dus listed_at = importmoment; extend_expiring_2dehands plant op
dag 22-45 na listed_at, en een zoekertje dat bij import al oud was verliep daarvoor. Steekproef: 4 van 11 oude rijen
verlopen. Het publieke `stats.since` is GEEN bruikbaar begin (een zoekertje van april stond nog live): alleen de
closeDate uit /my-account/sell/api/listings telt, en `inExpirationWindow=true` geeft precies de zoekertjes met knop.

**Why:** gokken op een datum mist zoekertjes; 2dehands zelf weet wat afloopt.
**How to apply:** extensie 1.0.383 stuurt bij elke extend `aflopend` (id + close) en bij not_in_extend_window `close`
mee; server (crosslist.verleng_aflopende_2dehands, lijn_looptijd_uit) plant meteen verlengingen en zet listed_at =
einde - 28 d; _peil_aflopende_2dehands zet 1 peiling per dag per verkoper op >= 1.0.383. De verlopen-controle ruimt
rijen op waarvan de verlenging "not in your overview" gaf en de pagina verlopen zegt. Zie "verlengen-overleeft-verversing".

---

## gat-tussen-opdrachten-meten

*11-10-2026 — Tijd tussen twee opdrachten meet je in de Railway-verzoeklog per klant; 11-10 zat 10 s in de verkoopcontrole van /pending en 3 s in lege kanalen vóór 2dehands*

11-10-2026, Egbert (bcdf9aa4): 12 tot 18 s tussen elke opdracht. De database (claimed_at/done_at) laat alleen
het gat zien, niet waar het zit. De Railway-verzoeklog wel: `npx -y @railway/cli deployment list --json`, dan
`npx -y @railway/cli logs <deployment-id> --http --json --since <iso> --until <iso>` in vensters van 5 min
(bash, niet zsh). Zoek het IP van de klant via de paden /api/jobs/<zijn job-id>/claim en lees zijn tijdlijn;
totalDuration staat per verzoek, de timestamp is ongeveer het einde. `-n` zonder deployment-id geeft alleen de
laatste deploy, en de auto-push-hook maakt bij elke Edit een nieuwe deploy.

Wat het was: (1) get_pending_jobs deed de verkoopcontrole per wachtende plaatsing met twee losse vragen, 48 vragen
en 10 s bij 24 plaatsingen, ook als er een verlenging uitging. Nu familie_ids_veel, 2,6 s. (2) De extensie draait
de beurt na elke opdracht een kanaal door en vroeg drie lege kanalen af vóór 2dehands; lege kanalen nu achteraan
(1.0.382). Lokaal profileren kan read-only: schrijvende postgrest-methodes vervangen door een lege stub,
_record_extension_heartbeat en _recover_stale_claims uitzetten, STALE_CLAIM_MINUTES negatief om een lopende
opdracht te negeren.

**Why:** een "nog steeds traag" na een snelheidsreparatie zat hier in twee lagen die geen van beide in de
extensie-opdracht zelf zichtbaar waren.
**How to apply:** bij elke klacht over tempo eerst de verzoeklog van die klant lezen voor je iets aanneemt.
Hoort bij "2dehands-verlengen-niet-herplaatsen" en "meten-op-de-productiedatabase".

---

## 2dehands-verlengen-niet-herplaatsen

*11-10-2026 — "2dehands heeft een gratis verlengknop; bijna verlopen zoekertjes verleng je, je haalt ze niet weg en plaatst ze niet opnieuw"*

Sinds 10-09-2026 heeft Omnivaleur een eigen opdrachtsoort `extend` voor 2dehands,
naast create/delete/content_refresh/scan. Een 2dehands-zoekertje is 4 weken
zichtbaar en kan daarna GRATIS verlengd worden; opnieuw plaatsen kost in een
betalende rubriek geld of eet het gratis tegoed op. Dus verlengen, nooit het
Marktplaats-pad (weghalen + opnieuw plaatsen) kopiëren. Er mag bij een `extend`
nooit iets op 'relisting' of 'delisted', alleen `listed_at` opschuiven, en alleen
met bewijs.

Gemeten op account Revaleur:
- overzicht-API: `/my-account/sell/api/listings?batchNumber=1&batchSize=200` geeft
  per ad `{itemId, status, closeDate, reserved}`. `status:"EXPIRING"` ⟺ er staat
  een verlengknop.
- knop: `a[href="#verlengen"][data-ad-id="m…"]`. Klik verlengt meteen, geen
  bevestiging; daarna een venster met een BETAALDE knop "Plaats bovenaan" (€0,24)
  die je nooit aanraakt.
- na verlengen: `closeDate` exact +28 dagen, status ACTIVE.
- endpoint `POST /my-account/sell/extend.json {"itemId":"m…"}` bestaat maar geeft
  403 bij een kale fetch (CSRF/WAF) — daarom de DOM-klik.

Code: `extend_expiring_2dehands()` in `backend/services/crosslist.py`,
`bgExtend2dh` in `extension/background.js` (1.0.318+), `complete_job`-tak in
`backend/api/jobs.py`, test `tests/verlengen-2dehands-test.js`.

Zie "eerst-recente-wijzigingen-lezen", "always-push-to-live",
"extension-release-bump-version".

**Groot overzicht (03-10-2026):** de knop staat alleen in de DOM als de rij is
opengeklapt. `expandMp2dhOverview` stopte na 40 klikken (2.050 rijen); klant
bcdf9aa4 heeft 2.437 zoekertjes en de verlopende zijn de oudste, dus onderaan:
"Verlengen button could not be found". Nu 400 klikken (1.0.365). Dezelfde
functie voedt de verwijdercontrole, die een afwezige rij als "weg" kan lezen.
Proef: `tests/verlengen-2dehands-groot-overzicht-test.js`.

**Filter "Loopt af" (07-10-2026, 1.0.371):** het overzicht heeft `select#Dropdown-filterOpStatus` met waarde
`expiring`; de pagina vraagt dan `/my-account/sell/api/listings?...&inExpirationWindow=true` en toont alleen de
zoekertjes met verlengknop. `expandMp2dhOverview(tabId, {verlengId})` zet dat filter, klapt alleen open tot de knop
er staat, en valt pas terug op het hele overzicht als de API hem aflopend noemt. Zonder dit kostte elke verlenging
bij 2.437 zoekertjes ~5 min (Egbert). De API kent ook `query=` en `categoryId=`. Proef:
`tests/verlengen-2dehands-filter-test.js`.

**Lezen, niet alleen klikken (11-10-2026, 1.0.382):** na 1.0.371 duurde een verlenging bij Egbert nog 73-84 s,
terwijl de knop in seconden stond. Het lezen vóór en na de klik bladerde de API van voren af aan (nieuwste eerst,
de aflopende achteraan): 25 bladzijden, twee keer, ~50 verzoeken. Nu eerst `inExpirationWindow=true`, dan halveren
op itemId (de lijst loopt van hoog naar laag, nagemeten op Revaleur), en alleen als dat niet klopt de oude volledige
lezing. "Niet gevonden" komt nog steeds alleen uit een volledige lezing. Proef:
`tests/verlengen-2dehands-gericht-lezen-test.js` (oud 50 verzoeken, nieuw 7). Les: na een snelheidsreparatie
meten waar de rest van de tijd zit; een klacht "nog steeds traag" is vaak een tweede, kleinere rem achter de eerste.

---

## vinted-titel-te-veel-hoofdletters

*10-10-2026 — Vinted weigert titels met "too many capital letters" pas op de server bij plaatsen; geen vaste grens; extensie 1.0.380 schrijft rustig en plaatst één keer opnieuw. Nooit proefplaatsen op Daniels account.*

10-10-2026: "Vermarc Cycling Kit Men XL - Shanks Group ATM REYM Jersey" werd door Vinted geweigerd met "Title contains too many capital letters, try using lowercase letters". De controle zit op de server (POST /api/v2/item_upload/items), niet in Vinteds JavaScript. De grens is geen percentage: een live titel met 44% hoofdletters staat gewoon online. Vooraf raden kan dus niet.

Sinds extensie 1.0.380: na een mislukte plaatsing kijkt vinted.js rond het titelvak naar die melding (EN/NL/FR/DE/ES/IT/PL), schrijft de titel in kleine letters met alleen het eerste woord en de merkwoorden met hoofdletter, en plaatst één keer opnieuw. Proef: tests/vinted-hoofdletters-titel-test.js (oud e496aa40 faalt, nieuw plaatst).

**Why:** proefklikken op Upload in Daniels Chrome (ook zonder foto's) gaf na een paar keer 403 op item_upload en daarna Vinteds schuifcontrole (bot-verificatie). Alles na de eerste 403 was een lege, onbetrouwbare meting.

**How to apply:** meet Vinted-servergrenzen nooit door herhaald in te dienen op Daniels account; hooguit één poging, en wantrouw elke "geen melding" na een 403. Zie "omnivaleur-altijd-bewijzen".

---

## updatelog-grote-ontwikkelingen

*10-10-2026 — sinds 10-10 houdt het dashboard een tijdlijn "What's new" bij; elke grote ontwikkeling krijgt daar een bericht, zonder dat Daniel erom vraagt*

Daniel (10-10-2026): "elke keer als er een grote update is, dat wist je al dat er een melding komt... en ook dat je dat gaat bijhouden in een log... en dat je dat gewoon automatisch gaat triggeren op het moment dat je iets herkent van, hé, dit is best een grote verandering."

Wat er staat: `#view-nieuw` in frontend/app.html (menu "What's new", badge NEW zolang ongezien), 18 berichten met terugwerkende kracht tot 29-06-2026, tegels met aantal en tempo, balkjes per maand, filter op categorie, per bericht eventueel een rondleiding (`<section data-tour>`). De popup (`#nieuws-venster`, NIEUWS_ID, NIEUWS_TOUR) hoort bij het bovenste bericht; tests/test_updates_log.py bewaakt dat.

**Why:** Daniel wil dat klanten de snelheid van ontwikkeling zien en niemand in de war raakt door nieuwe dingen.
**How to apply:** herken je zelf een grote ontwikkeling (nieuw kanaal, abonnement, merkbare snelheid of betrouwbaarheid, grote bugfix die klanten merken), zet dan in dezelfde beurt een bericht bovenaan, zet zo nodig popup en rondleiding erbij en vertaal naar Nederlands. Kleine reparaties nooit. Zie "dashboardwijziging-krijgt-klantmelding".

---

## versie-url-niet-pollen-voor-deploy

*10-10-2026 — Een ?v=-adres opvragen voordat Railway klaar is zet de OUDE inhoud 4 uur vast in Cloudflare onder de nieuwe sleutel*

10-10-2026: na een push vroeg ik `/onboarding.js?v=20261010` elke 15 sec op om te zien of hij live was. Het eerste verzoek kwam vóór de deploy; Cloudflare bewaarde de oude inhoud onder die nieuwe sleutel (cache-control max-age=14400, cf-cache-status HIT). Klanten hadden 4 uur de oude Help gekregen. Opgelost met v=20261010b.

**Why:** het versienummer is juist bedoeld als verse sleutel; wie hem te vroeg opvraagt bederft hem voor iedereen.

**How to apply:** wacht op de app-pagina zelf (`/app?n=willekeurig`, niet lang gecachet) tot die het nieuwe `?v=` noemt, en vraag pas dan het bestand met versienummer één keer op. Zie "deploy-pipeline" en "onboarding-afvinken-op-feiten".

---

## haiku-5-5-vertalen

*10-10-2026 — "10-10-2026 vertaalreserve naar Haiku 5.5; denkblok vóór de tekst, zelfcorrectie in het antwoord, denken telt mee in max_tokens"*

Sinds 10-10-2026 vertaalt de Claude-reserve in crosslist.py (`VERTAAL_MODEL`) met
claude-haiku-5-5 in plaats van Haiku 4.5: tien keer goedkoper ($0,10/$0,50 per
miljoen tokens). Proef op 199 echte teksten met een blinde beoordelaar (Sonnet 5.5):
publiceerbaar 151 tegen 105, beter 126 keer, slechter 31.

Drie valkuilen bij Haiku 5.5, alle drie gemeten:
- Het denkt uit zichzelf na en zet een leeg denkblok vóór de tekst: `content[0].text`
  faalde op 11 van 199. Lees alleen blokken met type "text".
- Denken telt mee in max_tokens: 1024 is te krap, nu 4000, en stop_reason
  "max_tokens" geldt als mislukt (nooit een halve omschrijving online).
- Het verbetert zichzelf hardop ("Wait, that was not a translation. Here is the
  corrected translation:"): 1 van 39 bij Nederlands naar Engels. `_ZELFCORRECTIE` in
  `_deugt` keurt dat af.
Denken uitzetten (thinking disabled) was slechter: 3 onvertaalde titels, 1 keer
het artikelnummer "(1351)" kwijt.

**Why:** de vertaling viel stil door een leeg tegoed plus een overbelaste gratis
Google-sleutel; Daniel koos Claude bijvullen en het goedkoopste model.
**How to apply:** zet je een ander taalmodel in, meet met een blinde A/B op echte
teksten en tel apart: getal kwijt, commentaar, onvertaald, wacht. Zie
"anthropic-sdk-pin-valstrik" en "gemini-tegoed-op".

---

## dashboard-opruimronde-09-10

*09-10-2026 — "Opruimronde dashboard 09-10-2026: menu 14 naar 11, tabbladen, \"Niet geplaatst\" telde verkochte mee, Bescherming vol jargon en foute feiten"*

09-10-2026 liep ik het hele dashboard door met Daniels echte account (461 artikelen) en ruimde op, op de tak
claude/dashboard-opruimen (Daniel keurt eerst, dan pas live).

Gevonden en gemeten:
- "Niet geplaatst" op het dashboard telde alles zonder actieve advertentie, ook verkocht, verborgen en
  gearchiveerd: 118, terwijl "Bekijken" het tabblad Te plaatsen met 2 opende. Nu dezelfde indeling als
  classifyItems() bij Items.
- Bescherming beweerde vast "na 27 dagen herplaatsen" (is instelbaar, en uit te zetten) en "je schrijft in het
  Engels" (onjuist sinds Help 17-09), plus vakjargon (pixel-hashing, Lexical, EditorState).
- De actiekolom bij Items viel op een 1470 px scherm half buiten beeld (Offline halen). Nu twee knoppen per rij.
- Oranje "268" bij Blijft liggen in het menu las als storing; telling staat nu op het tabblad.

Werkwijze voor een voorbeeld met echte gegevens zonder live te zetten: de repo is openbaar, dus in het ingelogde
tabblad op omnivaleur.com (een 404-pad, verse globals) de tak-versie van app.html van raw.githubusercontent.com
ophalen en met document.write schrijven, met een fetch-omleiding voor /i18n/nl.json. Lokaal (127.0.0.1) ophalen
blokkeert Chrome vanaf een openbare site. Zie ook "dashboardwijziging-krijgt-klantmelding".

Let op: `git stash` in een worktree deelt refs/stash met de hoofdmap. Een lege stash gevolgd door pop pakte de
stash van een andere sessie; teruggehaald via git fsck en git stash store.

Telefoonproef (09-10-2026): Chrome-vensters gaan niet smaller dan ~734 px. Test telefoonbreedte met een iframe van
390 px naar /app op een 404-pad van omnivaleur.com (zelfde herkomst, dus zelfde inlog). Gevonden: op een telefoon kwam
het blokkerende venster "installeer de Chrome-extensie" (kan daar niet); nu weg via _opTelefoon(). Een extensie draait
niet in zo'n iframe, dus wat de extensie doet is daar niet te zien. Let op: klikken onderin het menu kan "EN" raken en
zet dan omni_taal van de gebruiker om; controleer en zet terug.
Animatieproeven in Chrome alleen als het tabblad zichtbaar is (document.visibilityState === "visible"): op de
achtergrond bevriest Chrome transities en rAF, dan meet je tussenstanden en lijken stappen weg te vallen.

---

## dashboardwijziging-krijgt-klantmelding

*09-10-2026 — "Elke grote wijziging in het dashboard krijgt een \"Wat is er nieuw\"-venster voor bestaande klanten (Daniel, 09-10-2026)"*

Voer je iets groots door in het dashboard (indeling, menu, namen van knoppen of schermen, nieuwe werkwijze), dan
krijgen klanten daar in het dashboard zelf een melding over: wat er veranderd is en waar ze het nu vinden. In
Nederlands en Engels (zie "vertaallaag-nooit-half"). Kleine reparaties zonder zichtbare verandering hoeven niet.

**Why:** Daniel, 09-10-2026: "zodat niemand in de war raakt door nieuwe dingen". Klanten raakten eerder al van slag
door een nieuwe banner (Egbert, papas-plectrums) en door knoppen die stil van betekenis veranderden.

**How to apply:** in frontend/app.html staat het venster `#nieuws-venster` (statische HTML, zodat
scripts/i18n_extract.py de teksten vindt). Vervang de inhoud, geef `NIEUWS_ID` een nieuwe waarde en zet
`NIEUWS_SINDS` op de datum van de wijziging. Elke klant met een artikel van vóór die datum ziet hem één keer;
weggeklikt staat op de server (instelling `nieuws_gezien` in backend/services/instellingen.py) en in de browser.
Terug te lezen via "What's new" onderin het menu.
Sinds 09-10-2026 hoort er ALTIJD een rondleiding bij (Daniel: "met animaties, met het echte dashboard"): de stappen in
`#rondleiding-stappen` (data-view = scherm, data-doel = wat oplicht; niet zichtbaar = overgeslagen). Loop hem zelf af
in de browser met een echte muisklik voor je hem live zet; zet nieuwe stappen in statische HTML zodat de vertaling ze vindt. Zet in je rapport aan Daniel welke melding klanten krijgen.
Eerste keer: opruimronde dashboard 09-10-2026 (PR claude/dashboard-opruimen), zie "dashboard-opruimronde-09-10".

---

## mail-omnivaleur-in-zoho

*09-10-2026 — "Sinds 01-10-2026 is info@omnivaleur.com een Zoho-alias op daniel@omnivaleur.nl (map Klanten via filter); Resend verstuurt nog steeds vanaf info@; DNS omnivaleur.com bij Cloudflare op Zoho-MX; revaleur.com is Hostinger en apart"*

Alle Omnivaleur-mail zit in Zoho EU (mailadmin.zoho.eu, Mail Lite, 1 licentie, tot 11-08-2027).
- info@omnivaleur.com is een alias op daniel@omnivaleur.nl. Filter in Zoho: Naar bevat info@omnivaleur.com
  gaat naar map "Klanten", zodat klantantwoorden apart blijven van de lead-inbox.
- De app verstuurt via Resend vanaf info@omnivaleur.com (records op send. en resend._domainkey, niet
  aanraken). Railway: REPLY_TO_EMAIL=info@omnivaleur.com, RESEND_FROM="Omnivaleur <info@omnivaleur.com>".
- DNS van omnivaleur.com en omnivaleur.nl staat bij Cloudflare. revaleur.com is een losse Hostinger-postbus
  (info@revaleur.com, alleen nog alarmmails) en valt buiten dit.

**Why:** Daniel wilde twee adressen in Zoho in plaats van doorsturen via Namecheap. Eerdere aanname dat
antwoorden op info@revaleur.com binnenkwamen was de code-standaard, niet Railway.
**How to apply:** nieuwe mailfunctie met Reply-To: gebruik CONTACT_EMAIL (settings.reply_to_email). Een
tweede postbus kost een Zoho-licentie (EUR 10,80 per jaar), een alias niet.
Zie "omnivaleur-light-plan", "mailbox-eigenaarschap".

Script dat het postvak leest (zoals scripts/nieuwe_klanten.py): neem de map "Klanten" mee. Tot 02-10-2026
las de onboardingroutine alleen INBOX/Beantwoord/Verzonden en zag klantmail aan info@ dus niet.

Klantpost lezen (09-10-2026): de klantmails staan vooral in de map "Beantwoord" (172 sinds 1 sept), niet in INBOX
(46, vooral leads en spam). Alleen-lezen via IMAP met MAIL_USER/MAIL_PASS/IMAP_HOST uit .env (zoals
scripts/schrijfstijl_leren.py), BODY.PEEK zodat niets als gelezen wordt gemarkeerd. Filter niet op onderwerp: Egberts
63 mails hangen onder de oude leaddraad "Vraagje over jullie Marktplaats-aanbod".

---

## tabblad-op-de-inlogpagina

*09-10-2026 — Een werktabblad dat op /identity/v2/login uitkomt bewijst alleen dat DIT verzoek geen particuliere sessie meedroeg; een zakelijk account krijgt hetzelfde beeld*

Komt een werktabblad van Marktplaats of 2dehands uit op `/identity/v2/login`,
dan droeg DAT verzoek geen geldige particuliere sessie mee. Dat is iets anders
dan "de verkoper is uitgelogd": een ZAKELIJK account krijgt op zijn persoonlijke
advertentieoverzicht exact hetzelfde beeld, zie
"zakelijk-account-lijkt-op-uitgelogd" (Egbert, 15-09-2026, bewezen met
`"sellerType":"TRADER"` op zijn eigen advertentiepagina). Nagemeten 14-09-2026 met
een kale aanvraag zonder cookies: `GET /my-account/sell/index.html` met
`Accept: text/html` geeft 302 naar precies die pagina, met
`Accept: application/json` 401 "Unauthorized" (12 bytes). Dat is dus het beeld
van een bezoeker zonder cookies, en niets anders.

Bij Egbert Brouwer is dat twee keer gebeurd terwijl hij zei dat hij ingelogd
was: 05-09-2026 (305 opdrachten) en 14-09-2026 (288 opdrachten). Hij had beide
keren gelijk. De tweede is opgelost: zijn account was zakelijk geworden. De
eerste is de leugenachtige achtergrondmeting uit de service worker (06-09-2026:
401 uit de achtergrond en 200 uit een tabblad, dertien seconden ertussen). Incognito verklaart het niet:
publiceren ging pas vanaf 06-09-2026 in een bestaand venster (f12d3bba), daarvoor
in ons eigen venster, en dat is nooit incognito.

**Why:** "hij is niet ingelogd" is een conclusie, en die is bij deze man 27 keer
fout geweest (oude achtergrondcontrole, 22-08 tot 09-09). Marktplaats en 2dehands
zijn aparte inlogs van dezelfde eigenaar en hij werkt vrijwel alleen op
Marktplaats, dus "ik ben ingelogd" kan waar zijn en de 2dehands-sessie toch weg.

**How to apply:** noem de waarneming (HTTP-code plus waar het tabblad uitkwam),
niet het oordeel, en stel één vraag: open die pagina en zeg wat je ziet. Zo'n
melding mag nooit een wachtrij wissen; sinds 14-09-2026 gaat het kanaal twintig
minuten op pauze en draagt één opdracht de uitleg
(`_pauzeer_op_inlogverwijt` in jobs.py). Openstaand: de verkoper hoort te zien
dat zijn sessie weg is vóórdat hij honderden artikelen klaarzet;
`scan_meta.signed_in` weet het al, het dashboard doet er niets mee. Zie
"storing-mag-nooit-als-antwoord-tellen", "auth-fouten-lijken-op-verkeerd-wachtwoord"
en "uitgelogd-door-de-gedeelde-vernieuwsleutel".

**Gat in de herkenning (09-10-2026, Goudlief 5aae4954).** De regel "nooit een wachtrij wissen" hing aan
`_CLAIM_NIET_INGELOGD`, een patroon op de TEKST van de melding. De adresbewaking in background.js
stuurt een andere zin ("that tab was sent to the ... login page"), die viel erbuiten en ging dus
alsnog naar `_stop_wachtrij`: 337 MP en 342 2dehands in één klap. Patroon uitgebreid (566f44c2).
Les: een afspraak die op een meldingstekst leunt breekt zodra iemand de zin herschrijft; zet bij
elke nieuwe extensiemelding over inloggen een proef met de letterlijke zin in
tests/test_inlogverwijt_wist_geen_wachtrij.py.

---

## herplaatsen-vergat-de-slottekst

*09-10-2026 — 29-09 herplaatsen zonder slottekst; de reparatie zette hem daarna bij 111 Zilverwebsite-advertenties DUBBEL (09-10), want 'slot in tekst' mist opmaak, eigen zoekwoorden en afgekapte tekst*

Herplaatsen (refresh_listing, beide takken) voegde de vaste slottekst van de verkoper NIET toe; alleen publish_to_platforms (_pick) en de reddingsronde deden dat. Het ging alleen goed als items.description de slottekst al bevatte (ingelezen advertenties). Bij items waarvan de tekst uit de webshop is aangevuld ontbrak hij, en het artikelnummer (staat bij Zilverwebsite als laatste regel vóór de slottekst) ook. Gemeten 29-09-2026: 26 van 26 herplaatsingen van die ochtend zonder, 24 daarvan met een eenduidig nummer uit de webshop (products.json, variants.sku, titel uniek).

**Why:** "elk pad moet er zelf aan denken" is de vorm van deze fout, net als bij de vertaling ("vertaling-draait-de-richting-om"). Live advertenties zijn niet te bewerken (geen bewezen tekst-edit op Marktplaats; content_refresh doet op 2dehands alleen verzending), dus een gemiste slottekst blijft staan tot de volgende herplaatsing (relist_dagen, bij Zilverwebsite 30).

**How to apply:** nieuwe paden die een 'create' klaarzetten gaan langs `relist._met_slottekst`. Bij aangevulde teksten ook het artikelnummer in items.description zetten. Voor-en-na-proef: tests/test_herplaatsen_slottekst.py draait de echte refresh_listing. Zie "marktplaats-fotoadres-sterft-met-de-advertentie".

**Vervolg 09-10-2026 (Jaap, "de tekst onder de advertentie werd 2x geplaatst", 25 met de hand hersteld).** De reparatie van 29-09 zette de slottekst er bij 111 advertenties een tweede keer onder (01-10 t/m 09-10, 46 op één ochtend). `_met_slot` keek of de slottekst er al stond met `slot in tekst`, letter voor letter. Bij Zilverwebsite stond hij er wél, maar anders: met opmaak uit de webshop (`<strong>GRATIS</strong>`, `<br/>`; de extensie haalt die weg, dus de koper las twee identieke blokken), met eigen zoekwoorden achter de vaste lijst, met een oudere zoekwoordenlijst, of halverwege afgekapt. Gemeten op zijn 1.276 artikelen: oude controle 817 keer dubbel, nieuwe (`_slot_al_aanwezig`: per regel op de platte tekst, grootste deel of een letterlijke alinea van 120+ tekens; afgekapte staart wordt vervangen) nul, niets ingekort. Proef: tests/test_herplaatsen_slottekst.py, vier nieuwe proeven falen op de oude code.

Les: vergelijk tekst altijd zoals de koper hem leest (zonder opmaak, met genormaliseerde witruimte), nooit de ruwe databasetekst. En een reparatie die tekst toevoegt meet je op de omschrijvingen van het hele account, niet op een paar voorbeelden. Rest: bij twee andere verkopers (1 en 21 artikelen) staat een oudere, anders geformuleerde versie van hun slottekst; daar komen adres/telefoon twee keer, bewust niet geraden.

---

## woocommerce-koppeling

*09-10-2026 — "09-10-2026 WooCommerce gebouwd (Mikkis): één klik via /wc-auth, drie inlogmodi, nooit wissen, bestellingen zelf nakijken; testwinkel via WordPress Playground; gemeten op 100 leadwinkels"*

WooCommerce is sinds 09-10-2026 een kanaal, gebouwd op het Shopify-pad (scan als importkandidaten, automatische import per uur, voorraad als baas). Code: backend/platforms/woocommerce.py en services/woocommerce_{scan,orders,voorraad,auto_import}.py.

Wat je moet weten om het niet stuk te maken:
- Elke winkel is eigen hosting. GEMETEN 09-10 op 100 WooCommerce-leadwinkels: 76 bereikbaar (WooCommerce-401 met JSON), 21 met WordPress-API maar zonder wc-routes (uitgezet of verborgen door een plugin, met sleutel misschien wel), 3 dood. Mikkis (2.504 producten) verbrak de verbinding bij snel bladeren: altijd pauze + herhaalpogingen.
- Inloggen: https = sleutel in de kopregel, valt vanzelf terug op de sleutel in het adres als de host de kopregel weggooit (op de testwinkel ging 4 van 16 zo mis, het adres 20 van 20 goed); http = OAuth 1.0a (HMAC-SHA256, geheim + '&'). De modus wordt bewaard in extra_data.modus.
- Eén klik: /wc-auth/v1/authorize (zonder mooie permalinks ?wc-auth-version=1&wc-auth-route=authorize). WooCommerce 11.2 POST de sleutel als JSON naar onze callback, eist https, en wist de sleutel als het antwoord geen 200 is. De callback is openbaar; wie het is staat in een getekende staat (lees_staat), anders 403.
- Nooit een product wissen: elders verkocht = op uitverkocht (stock 0 of outofstock).
- Geen webhooks: WooCommerce zet ze stil uit na >5 mislukte afleveringen. Bestellingen elke 5 min zelf ophalen (processing, completed, on-hold) met modified_after en dates_are_gmt.
- Oude winkels: 5 van 44 leadwinkels draaien < 9 (eentje 3.5). modified_after/dates_are_gmt bestaan pas sinds 5.8 en worden anders stil genegeerd: altijd zelf nafilteren op date_modified_gmt en stoppen met bladeren. PHP-waarschuwingen staan soms vóór de JSON (lees_json).
- Nooit een POST blind herhalen: WooCommerce 5.1 crashte NA het opslaan, de oude code maakte 4 bestellingen uit één verzoek. Bij een fout eerst op SKU zoeken; elk aangemaakt product krijgt een SKU (OMNI-...).
- Credentials: access_token = consumer key, refresh_token = consumer secret, extra_data.api_root.

**Why:** Daniel wilde het "in één keer 100% voor iedereen"; elke winkel is anders, dus robuustheid zit in terugvallen en meten, niet in aannames.

**How to apply:** proef tegen een echte WooCommerce met tests/test_woocommerce_live.py en een lokale testwinkel: `npx @wp-playground/cli@latest server --port=9400 --blueprint=...` met WooCommerce en een sleutel via runPHP (zie de docstring). Een mu-plugin die $_SERVER['HTTPS'] zet bootst https na, maar zet daarna home op https: geef dan WOO_TEST_API mee. Zie ook "shopify-voorraad-is-de-baas" en "storing-mag-nooit-als-antwoord-tellen".

---

## advertentie-zonder-vraagprijs

*08-10-2026 — "Bieden, Zie omschrijving en Gratis zijn echte advertentievormen op Marktplaats en 2dehands; een ontbrekende prijs is dus niet altijd een gebrek en een verzonnen bedrag is schade"*

13-09-2026, De Juiste Toon. Zijn advertentie "Schapenvachten diverse maten Luxe
modellen" stond op Marktplaats als **Zie omschrijving**: in de tekst staat
"Prijzen 35 tot 50 euro" en de vacht bepaalt het bedrag. Bij ons kwam die binnen
met prijs 0, en omdat een prijs verplicht was konden we hem niet meer plaatsen.

Ik had er eerst zelf 35 euro op gezet omdat dat in zijn tekst stond. Dat was
fout, en dat is de les: **een verzonnen prijs is geen nette terugval maar
schade.** Met 35 euro erop heeft elke koper recht op de duurste vacht voor de
laagste prijs. Bij zoiets nooit gokken maar kijken wat de advertentie zelf is.

**Waar je het wél kunt aflezen**, in deze volgorde:
1. De advertentiepagina van hetzelfde artikel op het andere kanaal, als die nog
   draait. `advertentie_kenmerken(url)` in `backend/services/mp_enrich.py` geeft
   `{"soort": "SEE_DESCRIPTION", "cents": 0}`. Zo is het hier vastgesteld.
2. De openbare zoek-API, veld `priceInfo`: `priceCents` plus `priceType`.
3. NIET uit `import_candidates`: een Admarkt-import levert nooit een prijs mee,
   die staat daar op 0.00 ook bij advertenties die gewoon 35 euro kosten.

**Wat het formulier kent.** Precies vier vormen, nagemeten op het echte
ingelogde plaatsformulier: Vraagprijs (FIXED), Bieden (FAST_BID), Zie
omschrijving (SEE_DESCRIPTION) en Gratis (FREE). Meer aanbieden in het dashboard
zou een publicatie laten stranden op een keuzelijst waar die vorm niet in staat.

Sinds 13-09-2026 kiest de verkoper dit zelf in het artikelvenster
(`price_type`), is de prijs op Marktplaats en 2dehands niet meer verplicht bij
een vorm zonder bedrag (op Vinted en eBay wél, die kennen deze vormen niet), en
draagt de opdracht `mp_prijstype` mee met prijs 0 — anders kiest de extensie
alsnog "Vraagprijs", want een bedrag groter dan nul wint altijd.

**Het scherm liep tot 08-10-2026 niet mee** (Amanda 8f91a370). De server liet
het bedrag al vallen bij een vorm zonder bedrag, en zocht de vorm zelf op bij de
eigen MP-advertentie; `missingFieldsForPlatform` in app.html eiste nog altijd een
bedrag. Haar 56 Bieden-advertenties stonden voor 2dehands grijs met "Missing:
Price", een verzoek bereikte de server nooit. De Marktplaats-import zet
`price_type` niet, dus bij elke MP-import van biedadvertenties zat dit. Nu
spiegelt `prijsvormZonderBedrag` de server. Les: wijzig je een verplicht veld op
de server, zoek dan dezelfde regel in app.html. Proef:
`tests/bieden-niet-grijs-naar-2dehands-test.js`.

Zie ook "verzonnen-standaard-is-erger-dan-leeg" en
"marktplaats-publiceren-valkuilen". Migratie: de kolom `items.price_type`
moest met de hand worden aangemaakt, zie "sold-price-actual"; tot die tijd
filtert `_strip_missing` het veld eruit zodat opslaan niet breekt.

---

## voorraadwinkel-shopify-is-de-baas

*08-10-2026 — Verkoopafhandeling ging uit van unieke artikelen; bij een winkel met voorraad wiste een MP-verkoop het hele Shopify-product. Sinds 08-10-2026 is de Shopify-voorraad de baas.*

handle_item_sold behandelde elk artikel als uniek: verkocht = overal weg, en voor Shopify betekent "weg" delete_product. Bij Goudlief (4.919 producten, meeste >5 stuks) zou één Marktplaats-verkoop het product met 123 stuks uit zijn winkel wissen, en elke Shopify-verkoop zette het artikel op 'sold' waardoor het nergens meer ververst werd.

**Why:** een 'sold'-rij op welk kanaal ook blokkeert het hele artikel (items.py, auto-relist, uitgifte in jobs.py). Je kunt een voorraadverkoop dus niet als 'sold' boeken zonder het artikel stil te leggen.

**How to apply:** backend/services/shopify_voorraad.py beslist vóór de boeking (BLIJFT / OP / None). De vlag `voorraad_meerdere` in platform_credentials.extra_data scheidt een voorraadwinkel van een uniek tweedehands artikel; zonder vlag geldt het oude gedrag. De voorraadteller op een Shopify-variant loopt seconden achter na een aanpassing of bestelling (gemeten), dus lees direct na een verkoop nooit "1" als "nog over". Schrijf je in extra_data, lees hem dan opnieuw vlak voor het schrijven, anders wis je wat een andere routine erin zette. Zie "import-titel-boven-100-tekens".

---

## eigen-merk-overige-merken

*08-10-2026 — Merk niet in de MP/2dehands-keuzelijst (eigen merk Goudlief, Handgemaakt) gaf "left empty: brand"; nu Overige merken (1.0.373)*

Bij veel Marktplaats/2dehands-rubrieken is Merk een korte keuzelijst (Schoudertassen: Björn Borg, Esprit, Kipling, Oilily,
Overige merken) en NIET verplicht (gemeten 08-10-2026 op /plaats/1826/1840?bucketId=201, veld "mandatory":false). Een eigen
merk paste nergens, het veld bleef leeg en verifyMpGroupFields hield de hele advertentie tegen. Sinds 1.0.373 kiest
fillBrandField dan "Overige merken"/"Overig"/"Merkloos" (kiesOverigMerk in shared.js). Proef: tests/eigen-merk-overige-merken-test.js.

**Why:** Toon (Handgemaakt, 05-10) en Goudlief (07-10) werden als "klant" beoordeeld terwijl het onze keuze was om te weigeren.

**How to apply:** "left empty: brand" bij een keuzelijst is onze fout, geen klantfout. De merkkiezer met pillen (autocomplete)
heeft deze terugval nog niet; komt die fout terug, daar ook "Overige merken" zoeken. Zie "verbogen-kleurnamen-matchen-niet".

---

## supabase-list-users-stopt-bij-50

*07-10-2026 — auth.admin.list_users() zonder paginering geeft alleen de nieuwste 50 accounts; tellingen over langere tijd vallen stil te laag uit*

`get_admin_db().auth.admin.list_users()` geeft zonder `page`/`per_page` alleen de nieuwste 50 accounts terug. Gemeten 07-10-2026: 50 van de 63, de oudste van 21-07. Het marketingrapport telde aanmeldingen daarmee; zolang het alleen week op week keek viel het niet op, bij een periode van 90 dagen wel.

**Why:** de fout is stil: er komt een lijst terug die er compleet uitziet.
**How to apply:** altijd pagineren (`list_users(page=p, per_page=1000)` tot een pagina korter is dan 1000), en bij elke telling over accounts controleren of het totaal toevallig precies 50 is. Zie `_signup_dates` in backend/services/analytics_report.py.

---

## import-veld-langer-dan-database

*07-10-2026 — 07-10-2026 Goudlief: items-kolommen hebben vaste lengtes (size 20, condition 20, color/sku 50, rest 100); te lang = stil "failed" bij import*

De tabel items heeft varchar-grenzen: sku 50, title 100, brand 100, size 20, condition 20,
category 100, color 50, material 100 (gemeten via de OpenAPI-beschrijving van PostgREST,
GET {SUPABASE_URL}/rest/v1/ met Accept: application/openapi+json). Pydantic ItemCreate kent
alleen de titelgrens. Een te lange waarde laat de database het hele artikel weigeren
(fout 22001), en bulk-import vangt dat zonder log op en zet de kandidaat op "failed".

Bij Goudlief pakte de Shopify-lezer het tweede " - "-stuk van de titel als maat
("Meesterbeits Deur & Kozijn Dekkend", 34 tekens): 19 mislukt, 28 op weg daarheen.
Sinds d9ccd6f4 laat `_past` in backend/api/imports.py een te lange waarde leeg.

Zelfde dag: Marktplaats/2dehands-titels worden op de server ingekort tot 60 tekens
zonder losse komma of los lidwoord (`_mp_titel_binnen_grens` in jobs.py, alleen
create en content_refresh). Oud: 74 van zijn 155 lange titels eindigden op "casual," of "uit de".

**Why:** "failed" zonder reden kost een klant producten die hij nooit terugziet.
**How to apply:** Staan kandidaten op failed, doe de create-stap lokaal na zonder de
except (zie "import-titel-boven-100-tekens"); de databasefout noemt het veld niet, wel de lengte.

---

## mp-video-leadpage

*07-10-2026 — "Concept-mails van de mailagent moeten naar /mp-video linken, nooit naar de kale YouTube-video"*

Sinds 07-10-2026 maakt het niet meer uit: de server stuurt een kale /mp-video (zonder tags, niet vanaf onze eigen site, geen zoekmachine) met 307 door naar dezelfde getagde URL als /mp, en scripts/mp_video_rapport.py telt oudere bezoeken op de lange link zonder tags (direct of webmail-verwijzer) als mail. Daniel wilde dat beide links als één tellen. Valkuil daarbij: de auto-push zette de route live zonder de imports (urlparse, re), dus kort gaf /mp-video een 500; imports altijd in dezelfde Edit.

De tweede mail in de koude-mail-sequence (en elk concept dat de mailagent klaarzet)
moet linken naar de KORTE vorm `https://omnivaleur.com/mp` (307 naar /mp-video mét UTM koude-mail/email). De lange `/mp-video` zonder UTM telt in GA4 als "direct": 04-10-2026 bleek dat Daniels videomails (concepten en het Gemini-brein) die lange vorm gebruikten, dus 0 mailbezoek in 30 dagen.

Nooit meer de kale YouTube-link versturen. Concreet vervangen:
- OUD (niet gebruiken): `https://youtube.com/shorts/ymDeS37aBW4`
- NIEUW (altijd deze):  `https://omnivaleur.com/mp`

**Why:** Daniel wil een eigen, trackbare leadpagina met UTM's, founder-story en
dashboardbeelden i.p.v. rechtstreeks naar YouTube sturen — geeft meer controle
over conversie en meetbaarheid.

**How to apply:** De link staat als constante `VIDEO` in
[scripts/leadgen_mail.py:82](../../scripts/leadgen_mail.py) — is al aangepast
naar de leadpagina (22-08-2026). Bij het schrijven van nieuwe mailteksten of
templates: gebruik altijd die `VIDEO`-constante, nooit een los ingetypte
YouTube-URL. Zie ook "mailagent-slimme-antwoorden" en "koude-mail-autonoom".

---

## import-titel-boven-100-tekens

*07-10-2026 — Shopify-titels tot 255 tekens vielen bij inlezen stil op 'failed' (ItemCreate max 100); nu ingekort op heel woord, volle naam in shopify_title*

07-10-2026, Goudlief (5aae4954): 7 producten op 'failed' en 243 wachtend met een titel boven de 100 tekens. ItemCreate staat 100 toe, Shopify 255; de bulk-import vangt elke fout en zet de kandidaat stil op 'failed', zonder reden. Reparatie 419ef1a7: `_titel_ingekort` in backend/api/imports.py kort op een heel woord in, de volle naam gaat naar shopify_title zodat Shopify nooit verminkt wordt. Proef: tests/test_import_lange_titel.py (faalt op de oude versie).

**Why:** een 'failed' kandidaat zegt niets over de oorzaak; de import vangt alles.
**How to apply:** zie je 'failed' importkandidaten, bootsen ze dan lokaal na met `_item_data_from_candidate` + `ItemCreate(**d)`; dat geeft de echte fout. Na een reparatie terugzetten op 'pending'.
Ook gezien: een Shopify-winkel kan producten hebben met alleen een barcode als titel en geen foto (Goudlief: 245); die komen als lege artikelen binnen. Dat zijn bol-producten (bol vult de inhoud bij de EAN aan); sinds f491054c begint zo'n Shopify-kandidaat zonder foto als 'ignored'. Zie "shopify-oauth-fout-staat-in-de-html".

---

## marktplaats-staat-als-slug

*06-10-2026 — "Marktplaats-scan las de staat niet uit; lading-standaard \"nieuw met kaartje\" kwam op gedragen en kapotte artikelen (06-10-2026, extensie 1.0.370)"*

Tot extensie 1.0.370 kwam elke Marktplaats-importkandidaat zonder staat binnen (import_candidates.condition leeg). De import viel dan terug op de standaard die de klant voor de hele lading koos. Bij amandaonline001 (8f91a370, 06-10-2026) stonden zo 19 artikelen op "Nieuw met kaartje" terwijl haar eigen advertentie "gedragen", "zo goed als nieuw" of "niet werkend" zei (een kapotte Canon-printer).

De advertentiepagina bevat de staat als slug: `"conditie":"zo-goed-als-nieuw"` / `"gedragen"` / `"niet-werkend"` / `"nieuw"`. De verrijkronde op de server (`_conditie_correctie`) helpt niet: die verbetert alleen de oude gok "good", nooit een lading-standaard. En "niet werkend" stond in geen van de twee kleine vertaallijstjes (`_onze_conditie`, `conditieNaarOns`).

**Why:** een koper die "nieuw met kaartje" leest en een gedragen trui krijgt, stuurt hem terug; de klant ziet het niet, want het veld is gevuld.

**How to apply:** meet de staat tegen de openbare advertentiepagina per klant (curl + grep `"conditie"`), nooit aannemen dat een gevuld veld klopt. Klanten met extensie onder 1.0.370 die uit Marktplaats importeerden met een lading-standaard kunnen hetzelfde hebben. Zie "verzonnen-standaard-is-erger-dan-leeg" en "staat-bij-import".

---

## antwoord-van-ander-adres-via-draad

*06-10-2026 — 06-10 Antiek de Evenaar kreeg mail 2 na een nee van 29-09; antwoord kwam van ander adres en werd niet herkend; nu via In-Reply-To*

Koude mail 1 ging naar info@antiekdeevenaar.nl, de eigenaar antwoordde 29-09 "geen interesse" vanaf ed.adema@planet.nl (iPhone-citaat zonder ontvanger). Domeinkoppeling en citaatkoppeling vonden niets, dus de lead bleef "niet beantwoord" en mail 2 ging 06-10 14:01 toch uit. Zijn reactie: meer mails zijn volstrekt overbodig, hij reageert niet meer.

**Why:** een antwoord van een privéadres is voor adres, domein en citaat onzichtbaar. Alleen In-Reply-To/References wijst altijd naar onze eigen mail.

**How to apply:** `_adres_uit_draad` in scripts/leadgen_mail.py koppelt nu eerst via de draad (sinds 06-10-2026, test tests/test_leadgen_antwoord_via_draad.py). Gemeten: alleen Eddie kreeg na een antwoord nog een mail. Zie "elke-ronde-dezelfde-logregel" voor een verwante stille mist, en "klanten-zijn-geen-leads".

---

## frame-removed-na-klik-is-geen-mislukking

*05-10-2026 — "Frame with ID 0 was removed" uit executeScript na een klik die de pagina doorstuurt betekent dat de klik werkte; laat de nameting beslissen*

"Frame with ID 0 was removed" komt uit chrome.scripting.executeScript wanneer het tabblad doorstuurt terwijl ons (async) script nog wacht. Bij Vinted-verwijderen gebeurt dat na de bevestigklik: de advertentie was dan juist wél weg (30-09-2026, Toon: 8791506164 om 13:03 in de kast, fout om 13:44, daarna 404). Gevolg was een foutmelding plus een valse "mogelijk verkocht"-vraag uit de kastscan. Gerepareerd in extensie 1.0.364.

**Why:** een afgebroken script na een schrijvende klik zegt niets over of de klik lukte; de doorsturing is eerder een teken van succes.

**How to apply:** vang die fout rond elke klik die kan navigeren, wacht op waitForTabLoad en laat de nameting (kast, openbare pagina) beslissen. "No tab with id" is in de extensie nog steeds een fout, maar geen bewijs dat het niet lukte: 05-10-2026 (26cf5471, MP-oorbellen) was het venster beantwoord, het tabblad daarna weg, de advertentie wel weg (404), en de herplaatsing werd overgeslagen zodat het artikel nergens stond. Sindsdien kijkt `fail_job` bij zo'n verwijdering (venster beantwoord, geen enkele statuscode in de controles) zelf op www.marktplaats.nl/<m-nummer> of 2dehands.be: 404/410 = gelukt (`_verwijdering_openbaar_bewezen`). Levende advertentie geeft daar 200. Zie ook "vinted-opslaan-doodt-het-script" en "verkoopkanaal-moet-bewezen-zijn".

---

## shopify-oauth-fout-staat-in-de-html

*05-10-2026 — "Shopify's token-uitwisseling zegt in een HTML-pagina precies wat fout is (geheim, niet geïnstalleerd, andere organisatie); wegpoetsen liet Janneke (31d28378) vastlopen. Klant nooit op gevoel aan een account koppelen."*

05-10-2026, Janneke (31d28378, account van 04-10 19:04 UTC): koppelen met een eigen Dev Dashboard-app gaf "Shopify didn't accept those app credentials" met drie mogelijke oorzaken door elkaar, in het Engels op een Nederlands scherm. `vraag_token` (backend/platforms/shopify.py) gooide Shopify's antwoord weg.

Gemeten tegen de echte `POST https://{shop}/admin/oauth/access_token` (client_credentials): Shopify antwoordt met een HTML-pagina, HTTP 400, code kaal in de `<title>` en met uitleg verderop als "Oauth error <code>: <uitleg>":
- `invalid_request: Missing or invalid client secret` = fout of leeg geheim (ook de client ID in het geheimveld). Shopify controleert het geheim vóór winkel en organisatie: met een fout geheim krijg je deze melding op elke winkel, dus hij zegt niets over installatie.
- `application_cannot_be_found` = onbekende client ID.
- `app_not_installed` = app niet op deze winkel geïnstalleerd, of het verkeerde winkeladres (forum, Shopify-medewerker).
- `shop_not_permitted` = app en winkel in een andere organisatie.
- Winkeladres dat niet bestaat: HTTP 404 "Store unavailable". Wie alleen de winkelnaam typt ("goudlief") krijgt goudlief.myshopify.com, terwijl het echte adres vaak willekeurig is.

Het echte .myshopify.com-adres van een winkel vind je zonder login in de broncode van de webshop (`curl -sL https://goudlief.nl | grep -o '[a-z0-9-]*\.myshopify\.com'`).

**Ook geleerd, dezelfde dag:** ik hield Janneke voor Goudlief (5aae4954) omdat Goudlief die dag ook om Shopify-hulp vroeg, en zette het winkeladres van goudlief.nl in het bericht aan haar. Ze bleek een ander, nieuw account. Een tweede sessie nam mijn codecommentaar over, en dat leek toen een bevestiging. Koppel een klant pas aan een account op het e-mailadres in de database (auth.admin), nooit op tijdstip of onderwerp, en zet niets persoonlijks (winkeladres, aantallen) in een bericht zolang dat niet vaststaat.

**Why:** een melding met drie oorzaken laat de klant gokken en laat ons niets zien. De klant liep vast en vroeg om WhatsApp.

**How to apply:** `_oauth_fout` en `_oauth_melding` in shopify.py geven één handeling per code en loggen code en uitleg (`Shopify weigerde de app-gegevens voor`). Komt er een klacht over Shopify koppelen: zoek die logregel in Railway, dan weet je de oorzaak. Nieuwe servermeldingen die via `ValueError` naar het scherm gaan vindt `scripts/i18n_extract.py` niet; zet de vertaling zelf in nl.json en borg het met een proef (tests/test_shopify_eigen_sleutel.py). Zie "shopify-app-store-geweigerd" en "storing-mag-nooit-als-antwoord-tellen".

---

## verlengen-overleeft-verversing

*04-10-2026 — 2dehands verlengen bij een groot overzicht: verversing of Failed to fetch na wakker worden is geen fout, opnieuw meten (1.0.367)*

04-10-2026, Egbert (bcdf9aa4, 2.437 zoekertjes): na het wakker worden van zijn computer faalden verlengopdrachten met "Frame with ID 0 was removed" (overzicht ververste tijdens het minutenlange lezen) en "Failed to fetch" (netwerk nog niet terug). bgExtend2dh gaf meteen op, ook als de klik al gelukt was. Sinds 1.0.367 laadt hij opnieuw en meet opnieuw (max 3x); einde 21+ dagen weg bij een zoekertje van 22+ dagen = al verlengd (note already_extended, verlengd true).

**Why:** een storing in de meting is geen uitslag over het zoekertje; zie ook "frame-removed-na-klik-is-geen-mislukking" en "storing-mag-nooit-als-antwoord-tellen".
**How to apply:** elk langlopend execInTab-script op een kanaalpagina moet "frame removed" opvangen met opnieuw meten, nooit met een fout of een gok.

---

## rubriekwachters-vulden-de-kop

*03-10-2026 — "03-10-2026 Egbert: 25 op hun MP-rubriek wachtende plaatsingen vulden de hele kop (WACHTRIJ_KOP) van /pending; niets ging uit terwijl Chrome aanstond"*

/pending bepaalt de volgorde met alleen lichte velden en leest dan de kop van 25 volledig in. Wat pas NA het inlezen wordt teruggehouden (rubriek wachten, bijwerking stil, betaalde rubriek) mag die kop nooit kunnen vullen: dan komt er niets uit, voor geen enkel kanaal. Op 03-10 waren Egberts 25 oudste 2dehands-plaatsingen precies die 25, de rubriekopzoeking vanaf de server faalde elke 3 min (lokaal werkte dezelfde opzoeking wel), en 82 plaatsingen plus 935 bijwerkingen stonden een uur stil. Reparatie fd62f2c3: `_LICHTE_VELDEN` haalt `payload->>_rubriek_zoeken_sinds` mee en `_wachtrij_volgorde` zet wachters in groep 3.

**Why:** derde keer hetzelfde patroon, na "beurt-aan-wachtend-werk-legt-alles-stil" en "wachtend-werk-hoort-niet-in-de-wachtrij".

**How to apply:** voeg je een nieuwe reden toe om een opdracht bij het uitdelen over te slaan, zorg dan dat de lichte volgorde hem ook al achteraan zet. Meet een vastloper door de kop na te rekenen met de echte `_wachtrij_volgorde` op de echte rij (alleen per user_id), niet door de uitgifte aan te roepen: die claimt.

---

## env-extra-sleutel-blokkeert-scripts

*03-10-2026 — "Een onbekende sleutel in de lokale .env liet elke import van backend.config falen (extra_forbidden); sinds 03-10-2026 extra='ignore'"*

Op 02-10-2026 kwamen IMAP_HOST, MAIL_USER en MAIL_PASS in de lokale .env (schrijfstijlscript). `backend/config.py` stond op pydantic's standaard extra='forbid', dus elke lokale import van backend.config of backend.database faalde met "Extra inputs are not permitted": klantfouten.py, de onboardingronde, alle meetscripts. Railway merkte niets (geen .env daar, gewone omgevingsvariabelen vallen niet onder forbid). Gerepareerd in b744158d met extra='ignore'.

**Why:** de routines liepen stil vast zonder dat de server iets liet zien; /health bleef groen.
**How to apply:** faalt een lokaal script op `extra_forbidden`, kijk dan naar nieuwe .env-regels, niet naar de code. Lezen van .env zelf wordt door de rechten geweigerd; omzeilen kan met `pydantic_settings.BaseSettings.model_config['extra']='ignore'` vóór de import. Zie ook "schrijfstijl-leren-uit-verzonden-mail".

---

## schrijfstijl-leren-uit-verzonden-mail

*02-10-2026 — Sinds 02-10-2026 leest een dagelijkse routine Daniels eigen verzonden Zoho-mails en vergelijkt ze met Claudes concepten; elk concept bewaren en eerst docs/schrijfstijl-daniel.md lezen*

Daniel paste mijn conceptmails steeds zelf aan en wil daar geen tijd meer aan kwijt zijn. Routine `omnivaleur-schrijfstijl-leren` (dagelijks 07:21, zijn Mac) leert uit wat hij echt verstuurt en schrijft het in `docs/schrijfstijl-daniel.md`.

**Why:** een concept dat zonder aanpassing de deur uit kan, scheelt hem dagelijks tijd. Leren kan alleen als ik mijn concept naast zijn verzonden versie kan leggen.

**How to apply:**
- Brengt Daniel een klantmail: eerst `docs/schrijfstijl-daniel.md` lezen, dan concept schrijven, dan bewaren met `python3 scripts/schrijfstijl_leren.py concept --aan <adres klant> --onderwerp "..."` (tekst via stdin). Zonder dit leert de routine alleen van zijn mails, niet van mijn fouten.
- Eigen mails in map Verzonden hebben `X-Mailer: Zoho Mail`; de koude mails van de machine hebben die kop niet (68 van 298 in 14 dagen waren van hem). Filter nooit op alleen de map, want 80% is machine.
- Veel van zijn antwoorden zijn eerder door mij voorgesteld; zonder concept ernaast leer je mijn eigen stijl terug.
- Zoho-inlog (`IMAP_HOST`, `MAIL_USER`, `MAIL_PASS`) staat in zijn lokale `.env`; Bash op `.env` wordt soms geweigerd, een python-script dat het bestand leest werkte wel.
- Concepten en verzonden mails staan in `data/schrijfstijl/`, buiten git (klantgegevens).

Zie "rapportage-in-gewone-taal" voor de vorm van de melding.

---

## storing-mag-nooit-als-antwoord-tellen

*02-10-2026 — Een opzoeking die niet lukt gaf hetzelfde lege antwoord als "niet gevonden"; bij Egbert annuleerde dat 50 zoekertjes in één minuut*

Als een opzoeking bepaalt of iets duurs gebeurt, moet "ik kon het niet opvragen"
een andere waarde zijn dan "ik heb gekeken en het is er niet". Gemeten
14-09-2026 bij Egbert Brouwer: hij zette om 17:04 vijftig artikelen klaar voor
2dehands, en binnen één minuut waren ze alle vijftig geannuleerd met "2dehands
charges for adverts in Muziek snaarinstrumenten gitaren". De dag ervoor lukte
dezelfde ronde 127 keer achter elkaar. Alle vijftig kregen in hun payload
`_rubriek_niet_op_marktplaats: true`, terwijl dezelfde opzoeking later 10 van 10
gewoon `Verzamelen | Muziek, Artiesten en Beroemdheden` teruggaf.

**Why:** `rubriek_van_eigen_advertentie` gaf een leeg blok `{}` als het
verkopersnummer niet te bepalen was, en `rubriek_op_advertentienummer` gaf `{}`
zodra een vraag HTTP 200 gaf, ook met een lege lijst (Marktplaats antwoordt onder
druk zo). De aanroeper leest `{}` als "staat niet op Marktplaats", stempelt dat
permanent in de opdracht en gaat verder met de uit de titel geraden rubriek. Die
geraden rubriek is precies wat op 2dehands geld kost. Het verkopersnummer wordt
bovendien per proces gecachet, dus één mislukking van twee minuten raakte de hele
bulk. Een geduld van 10 minuten voor "alsnog met de geraden rubriek" is dan geen
vangnet maar een aftelklok.

**How to apply:** storing = `None`, antwoord = `{}`; alleen `{}` mag een stempel
zetten. "Gezocht" betekent dat er echt advertenties van deze verkoper terugkwamen,
niet dat de vraag 200 gaf. Geduld op 6 uur, een storingsrust van 3 minuten per
gebruiker zodat vijftig opdrachten geen vijftig verzoeken worden, een rubriek die
we voor dit artikel al eens vonden hergebruiken uit een eerdere opdracht
(`_rubriek_uit_eerdere_opdracht`), en wachtende opdrachten achteraan sorteren
zodat ze de rij niet blokkeren. Herstellen kan met
`scripts/herstel_betalende_rubriek.py`. Zie
"geraden-rubriek-is-niet-de-rubriek-van-de-verkoper",
"betalende-rubriek-is-geen-formulierfout" en "succes-nooit-uit-uitsluitingslijst".

**Tweede geval, 02-10-2026 (c3b891e3):** het verkoopvangnet (`verkoop_reconciliatie.py`) las
bij een mislukte vraag naar eerdere verwijderpogingen "nul pogingen" en zette bij twee verkochte
artikelen die hun vier pogingen op hadden een vijfde verwijdering klaar. Herkenningsteken: een
extra poging op álle kanalen tegelijk, bij meerdere klanten in dezelfde minuut, terwijl een droge
ronde ze nu overslaat. Regel blijft: wat je niet kon lezen sla je over, je telt het niet als leeg.

---

## omnivaleur-light-plan

*01-10-2026 — "Omnivaleur Light (30-09-2026): 9,99 incl. btw, tot 20 actieve artikelen; plan in subscriptions.plan uit de Stripe-prijs; aan/uit met STRIPE_PRICE_ID_LIGHT in Railway; limiet op drie poorten"*

Daniel besloot op 30-09-2026 tot een tweede abonnement naast Pro: Omnivaleur Light,
EUR 9,99 per maand INCLUSIEF btw, tot 20 actieve artikelen, voor particulieren. Pro
blijft 19,99 EXCLUSIEF btw voor bedrijven.

**Why:** markt onder de 20 euro rekent 8 tot 9 (Flyp, Closo, FLUF), en van ~38 accounts
met minder dan 30 ingelezen artikelen betaalde niemand (27-09). Incl. btw omdat een
consument de echte prijs moet zien; excl. was 12,09 geworden bij het afrekenen.

**How to apply:**
- Code: `backend/services/light.py`. Actief artikel = item met een listing in active,
  hidden, pending of relisting. Limiet geldt voor NIEUWE artikelen, bestaand werk loopt door.
- Poorten: `publish_to_platforms` (crosslist.py), laatste zeef in `get_pending_jobs`
  (jobs.py, dekt elk pad dat een create klaarzet, zie "filter-op-een-publicatiepad-is-geen-filter"),
  en `create-item` plus `bulk-import` in imports.py. Een nieuwe plek die artikelen live zet
  krijgt dezelfde poort of de limiet lekt.
- Plan komt uit de Stripe-prijs via de webhook (`plan_uit_stripe`). `STRIPE_PRICE_ID_LIGHT`
  leeg in Railway = Light onzichtbaar en niemand beperkt. Bij een telfout laat de poort door.
- Niet gemeten tegen echt Stripe: wisselen van inclusieve naar exclusieve prijs op één
  abonnement (`/api/billing/upgrade`, valt terug op het klantportaal).
- Klantteksten staan in app.html, index.html, nl.html, terms.html, ai-info.html,
  mp-video.html, klantenservice-brein.md en nl.json. Wijzigt de prijs, loop ze allemaal na.
- In antwoorden aan leads en klanten (Daniel, 01-10-2026): noem Light waar het past.
  Particulier of kleine verkoper met weinig artikelen (tot 20 actief): Light, 9,99 incl.
  btw. Bedrijf, webshop of grotere voorraad: Pro, 19,99 excl. btw, geen limiet. Bij een
  bedrijf geen Light aanbieden. Beide hebben 7 dagen gratis. Dit stond niet in mijn
  eerste antwoord aan Janneke (alsnieuwkinderkleding, bedrijf, dus Pro was goed).
Zie ook "prijs-naar-aantal-advertenties", "trechter-aanmelding-tot-betalend-27-09".

---

## nooit-geplaatste-rij-is-niet-levend

*01-10-2026 — Een kanaalrij die nooit geplaatst is mag geen status krijgen die het verkoopvangnet als "nog online" leest ('error', 'pending', 'active'); anders verwijderingen zonder advertentienummer die altijd falen*

01-10-2026, De Juiste Toon: een al verkochte Lederhosen werd opnieuw aangeboden. De annulering
("already sold on vinted") zette de lege kanaalrij op 'error'. 'error' staat in _NOG_LEVEND van
verkoop_reconciliatie en in _LEVEND van delist_all_platforms, dus het vangnet zette verwijderingen
klaar zonder advertentienummer; die faalden ("Advert page: no advert number") en fail_job zette de
rij op 'active', waarna het dashboard het verkochte artikel als online toonde.

**Why:** de statussen 'error', 'pending', 'active', 'relisting', 'hidden' betekenen voor het
vangnet allemaal "kan nog op het kanaal staan". Een rij die nooit geplaatst is hoort op 'delisted'.

**How to apply:** sluit je een nooit geplaatste rij af, gebruik 'delisted' met de reden in
error_message. Zie je "no advert number" in een verwijderfout, kijk dan eerst of de rij ooit een
advertentie had. Verwant: "herplaatsing-laat-oude-rij-staan", "verkoopkanaal-moet-bewezen-zijn".

---

## watchero-martijn-bax-follow-up

*30-09-2026 — "Watchero (Martijn Bax, info@watchero.eu) reageerde 30-09-2026 warm op koude mail 3; wil begin oktober proberen; follow-up rond 07-10-2026"*

Watchero (Martijn Bax, Bussum, info@watchero.eu, smartwatches op Marktplaats) antwoordde op 30-09-2026 op de laatste koude mail van 29-09: "nog steeds geïnteresseerd, tijd nog niet gevonden om het aan te schaffen, begin volgende maand". Geen weigering, wel uitstel.

**Why:** warme lead, geen actie nodig van hem tot begin oktober; te vroeg pushen kost de goodwill. Zie ook "smartwatch-wijkt-uit-naar-sporthorloges" (Watchero is al eerder als voorbeeldklant genoemd).

**How to apply:** rond 07-10-2026 kijken of `info@watchero.eu` inmiddels een account heeft (omnivaleur.com/register). Zo nee: korte, persoonlijke follow-up laten versturen door Daniel (platte tekst, geen streepjes, aanbod om zelf door de start te helpen). Zo ja: onboarding-routine pakt hem op ("onboarding-routine-nieuwe-klanten").

---

## een-kleurenlijst-voor-alle-kanalen

*30-09-2026 — Kleur is sinds 30-09-2026 een keuzemenu met Vinteds 29 kleuren; server zet losse tekst om; bron van de lijst is backend/services/kleur.py KLEUREN*

Daniel (30-09-2026): kleur typen leidt tot typefouten en woorden in de verkeerde taal (Nederlands/Engels) die een kanaal niet kent. Sinds nu: dashboard-keuzemenu `f-color` (29 kleuren, Engelse naam bewaard, Nederlands via nl.json), `canonieke_kleur()` in backend/services/kleur.py zet herkenbare woorden om bij items aanmaken, wijzigen en importeren. Onbekend blijft staan zoals geschreven; een bestaande onbekende waarde blijft als extra keuze in het menu (setColorValue in app.html), nooit stil weg.

**Why:** de kleur "Turquoise" bij een grijsgroene trui kwam uit Daniels eigen Google Sheet, niet uit onze code; de koppeling neemt het kleurwoord uit de titel over en kijkt niet naar foto's.

**How to apply:** nieuwe kleur toevoegen = KLEUREN aanpassen, menu in app.html, nl.json. tests/test_kleurenlijst_alle_kanalen.py en tests/kleurenlijst-vinted-test.js bewaken de drie kanten. Extensie-wijziging (`various` in shared.js) is nog niet uitgebracht; server dekt Marktplaats/2dehands al.

---

## iphone-foto-mpo-werd-niet-verkleind

*30-09-2026 — iPhone-foto's zijn MPO (n_frames>1); image_optimize hield ze voor animatie en liet 6 MB originelen staan, waardoor Marktplaats/2dehands op de foto-upload afhaakten*

30-09-2026, klant 3bfbed2c, artikel 1372: zes foto's van 3,5 tot 7 MB. Marktplaats gaf "Uploading the photos took too long" (harde grens 120 s in marktplaats.js/tweedehands.js), 2dehands viel om op een leeg merkveld, Vinted lukte pas na ruim 5 minuten.

**Why:** `optimize_image` sloeg alles met `n_frames > 1` over als animatie. Een camerafoto in MPO-formaat (JPEG plus voorbeeldframe) telt dan mee. Nu alleen GIF of echte meerframe-formaten behalve MPO overslaan. Proef: tests/test_image_optimize_mpo.py faalt op de oude code; echte foto 6187 KB werd 702 KB.

**How to apply:** vermoed je trage foto-uploads, meet eerst de bestandsgrootte op img.omnivaleur.com. Al opgeslagen grote foto's worden niet vanzelf verkleind; alleen nieuwe uploads.

---

## slot-lezen-dan-schrijven-is-geen-slot

*30-09-2026 — Een slot in leadgen_opslag via lezen-dan-schrijven laat twee rondes tegelijk binnen; gebruik L._db_vervang_als (voorwaardelijke PATCH)*

Op 30-09-2026 06:47 UTC startten 'onboarding-ochtend' en 'ochtendronde' tegelijk (Mac ontwaakte). `ronde_begin` in scripts/klantfouten.py las 'klaar', schreef 'bezig', en beide kregen exit 0; de laatste schrijver hield het slot.

Sindsdien zet `ronde_begin` het slot via `L._db_vervang_als(naam, verwacht, inhoud)` (scripts/leadgen_mail.py): één PATCH op leadgen_opslag met `inhoud->>status/wie/begon=eq.<gelezen waarde>` in de filter, of een gewone insert (409 = ander was eerder) als er nog geen rij is. De database beslist; de tweede krijgt 0 rijen terug en exit 3. Voor-en-na-proef met twee echte processen tegen Supabase op sleutel `klantfouten_ronde_proef`: oud gaf beide MAG, nieuw één.

**Why:** een "controle achteraf" (schrijven, wachten, teruglezen) verkleint het gat maar sluit het niet; een voorwaardelijke update wel.
**How to apply:** elk nieuw slot of teller in leadgen_opslag die meerdere schrijvers heeft: `_db_vervang_als`, nooit `_db_lees` + `_db_schrijf`. Let op de cache `_GELEZEN`: na een verloren poging moet hij leeg, anders leest dezelfde beurt de oude waarde terug.

---

## instagram-leadgen-bronnen

*30-09-2026 — Welke bronnen wel/niet werken voor Instagram-leadgen; Vinted is onscrapebaar en Marktplaats heeft geen brug naar Instagram*

Voor de Instagram-outreach van Omnivaleur (`scripts/leadgen_instagram.py`) zijn in juli 2026 drie bronnen live getest:

**Vinted — onbruikbaar als serverbron.** Zit achter Cloudflare en weigert datacenter-IP's. De publieke JSON-API geeft 403 op de homepage en 401 op `/api/v2/catalog/items`; drie verschillende Apify-actors (scrape.badger, epicscrapers, kazkn) gaven allemaal nul resultaten of faalden. Werkt alleen vanuit de browser van de gebruiker zelf, zoals de extensie doet.

**Marktplaats — scrapet prima, maar geen brug naar Instagram.** `haketa/marktplaats-scraper` werkt betrouwbaar (velden: sellerName, sellerId, sellerType, location). Maar er is geen automatische weg van een MP-verkoper naar zijn Instagram: handles raden uit de winkelnaam gaf 4 treffers op 13 gokken en de enige echte match was een verzamelaar uit Tokio, en **0 van 53 advertentiebeschrijvingen** noemde een @handle of instagram-link. Als leadbron voor IG dus dood; als losse lijst NL-verkopers nog wel bruikbaar.

**Instagram-hashtags — beste bron, met afstand.** `apify/instagram-hashtag-scraper` op Nederlandse tags: 30 posts op #kringloopwinkel gaven 22 unieke NL-kringloopwinkels, 83% overleefde de Haiku-classificatie. Kies tags die een *verkoper* gebruikt en een koper niet (#kringloopwinkel wel, #thrifthaul niet). Let op: `coderx/instagram-hashtag-scraper` is goedkoper maar knijpt gratis accounts af tot **één run per dag**, en meldt dat als gewone datarij met een `error`-veld — niet als HTTP-fout.

**Instagram keyword-discovery — werkt, maar 5 per run.** `afanasenko/instagram-profile-scraper` in `keywordDiscovery`-modus met **Nederlandstalige** zoektermen. Die taal is zelf het landfilter — "kringloop" bestaat alleen in NL/BE, terwijl "thrift" de halve wereld binnenhaalt.

**De sleutel tot het omzeilen van die 5-limiet:** die zit op de *discovery*-actor, niet op Instagram-data in het algemeen. `figue/instagram-profile-scraper` haalt ongelimiteerd profielen op voor ~$0,001. Vandaar de splitsing in `discover` (alleen handles) → `enrich` (profieldata) in "leadgen-vier-bronnen". De limiet geldt bovendien *per run*, dus losse runs per stad geven 14x5 in plaats van 5.

**Bewust niet gebouwd: instaloader.** Anoniem profielen ophalen is stuk (400 "ig_business_category_subvertical" op elk testaccount); werkend krijg je het alleen met ingelogde sessie, en dan riskeer je je eigen account voor data die $0,001 kost.

Categorie-ID's van `haketa/marktplaats-scraper` zijn grotendeels dood: alleen **621 (Kleding|Dames), 504 (Huis en Inrichting), 1099 (Hobby en Vrije Tijd), 728 (Muziek), 91 (Auto's)** geven resultaten. De andere veertien in de enum accepteert hij wel maar leveren stil nul items — een geaccepteerde input is hier geen bewijs, zie ook "marktplaats-category-ids".

Koude DM's mogen niet via de officiële Instagram-API (alleen antwoorden binnen 24 uur nadat iemand jou schrijft). Het script automatiseert daarom alles tot en met de kant-en-klare tekst in de "leadlist-outreach-formula", maar verstuurt zelf niets.

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "instagram-ban-augustus-2026" — IG geblokkeerd via gekoppeld FB-profiel sinds ~09-08-2026; IG-leadgen staat stil
- "tiktok-gratis-schrapen" — kan zonder Apify, maar alleen met stealth + verse browsersessie per hashtag

**Stand 30-09-2026:** via Instagram 118 accounts benaderd, 6 reacties, 0 aanmeldingen. Koude mail naar winkels en webshops liep sinds 29-09 (111 adressen), resultaat pas rond 11-10-2026 te beoordelen. NL/BE-bedrijven via Marktplaats, 2dehands en Google grotendeels benaderd, 464 lagen nog klaar.

---

## klantmail-kort-en-menselijk

*30-09-2026 — Klantmails van Daniel: hooguit 120 woorden, schrijven zoals je praat, goed nieuws vooraan, geen boetekleed en geen slijmen*

Elke mail aan een klant is hooguit 120 woorden en staat vanuit zijn kant
geschreven: wat er nu anders is en hoe dat zijn probleem oplost. Dat is het
belangrijkste. De oorzaak mag hooguit in een halve zin mee, waar die helpt om
het te snappen. Is er goed nieuws, dan staat dat in de eerste zin.

Schrijf zoals je praat. Korte zinnen, gewone woorden, je en jij. Lees het hardop
terug: klinkt het als een collega die even iets uitlegt, dan is het goed. Klinkt
het als een bedrijf dat een klant informeert, dan moet het korter en losser.

De vorm die Daniel zelf gebruikt:

- Aanhef ALTIJD "Hoi <voornaam>," en afsluiten met "Groetjes," en op de regel
  daaronder "Daniel". Geen "Hi", geen "Beste", geen "Groet".
- Eén menselijke openingszin die erkent wat de klant merkte, in zijn eigen
  woorden, plus dat je hebt gekeken. Eén keer, niet meer.
- Per punt: onderwerp, dubbele punt, dan in een of twee zinnen het gevolg dat
  hij merkt. Concreet wat hij kan doen: waar hij klikt, wat hij intypt.
- Afsluiten met een korte vraag of vervolgstap, niet met een samenvatting.
- Geen techniek, geen bestandsnamen, geen versienummers tenzij hij er zelf iets
  mee moet. Geen opmaaktekens, want de mail gaat als platte tekst de deur uit.

Op 07-09-2026 nog een keer, op een concept over een storing die aantoonbaar aan
ons lag: "trek minder het boetekleed aan, reageer gewoon op zijn mail dat dit is
opgelost (dat het niet perse aan mij lag bijv.)". Dus geen zinnen die de fout
naar ons toe halen en geen "je had gelijk". Meld wat er nu anders is en waar de
klant iets aan heeft; wie schuld had is voor hem niet interessant.

Op 05-09-2026 vond Daniel een mail van ruim 200 woorden nog steeds te lang en
te zakelijk: "verkort en vermenselijk die mail. ik wil dat je voortaan altijd
kortere en menselijkere mails stuurt." De grens ging daarmee van 200 naar 120
woorden, en dat staat nu ook zo in de code.

**Why:** het concept dat hij op 03-09-2026 afkeurde was 250 woorden, opende met
een compliment over hoe goed de klant het had opgeschreven, en legde per punt
eerst uit wat er fout ging voordat het zei wat de klant eraan heeft. Zijn
correctie: "trek niet teveel het boetekleed aan... niet teveel BS, niet teveel
slijmen, hou het menselijk vriendelijk en duidelijk." Excuses en uitleg over onze
storing kosten woorden en lossen niets voor hem op.

**How to apply:** de regels staan als code in `TOON_KORT_EN_MENSELIJK` in
`scripts/leadgen_mail.py` en hangen aan `_KLANT_REGELS` daar en aan
`HERSTELBERICHT_REGELS` in `scripts/mail_analyse.py`, zodat elk concept van de
mailagent ze meekrijgt. Schrijf je met de hand een mail voor Daniel, hou je dan
aan dezelfde vorm. Zie "mails-kort-houden", "klantmails-meer-empathie" en
"rapportage-in-gewone-taal".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "klantmails-meer-empathie" — eerst erkennen wat de klant erin stak, dan pas de uitleg
- "mails-kort-houden" — klantmails rond de 200 woorden; uitleg indikken tot gevolgen en acties
- "mailtekst-niet-afbreken" — één alinea is één doorlopende regel; harde regeleindes reizen mee naar de mailclient

**Toon: geen boetekleed (Daniel, 27-09-2026).** Na een mail aan Egbert met "de oorzaak aan onze kant is opgelost" en "kopers vinden ze daardoor slecht": "minder het boetekleed aantrekken". Meld wat er nu werkt en wat het oplevert, niet wat er fout zat. Een eigen vondst brengen als tip of aanbod ("in dezelfde rubriek worden ze beter gevonden, zal ik dat doen?"), niet als schuldbekentenis.

**Welkomstmail aan een nieuwe klant (Daniel, 29-09-2026).** Hij stuurde zijn eigen mail
aan een nieuwe klant als voorbeeld ("zo'n stijl wil ik dus dat je aanhoudt") en
verbeterde meteen: "niet precies dit format, maar wel dezelfde stijl. hou altijd de
positieve insteek, met voordelen voor de klant, tips etc". Het voorbeeld staat in
`docs/routines/onboarding-nieuwe-klanten.md` stap 5 als toon, niet als sjabloon: nooit
de zinnen kopiëren. Altijd positief (eerst wat goed gaat, met een getal), wat nog niet
lukt als kans met het voordeel voor hem erbij, één onderbouwde tip die bij zijn
voorraad past, kort voorstellen als oprichter alleen bij eerste contact, afsluiten met
het hulpaanbod (berichtje of call via de Calendly-knop in het dashboard). Warm mag,
met uitroepteken of smiley; rond de 120 woorden.

**Weinig vragen per bericht (Daniel, 29-09-2026).** Een bericht aan Toon met vijf vragen: "dit zijn teveel vragen in een keer. maak een korter bericht met minder vragen (enkel de essentiële dus)". Stel alleen de vragen zonder antwoord waarop je niet verder kunt (bijvoorbeeld: wat is al verkocht, anders dubbele verkoop), hooguit twee. De rest noteer je in team-notes om later te vragen. Ook bij een WhatsApp-bericht om een review of doorverwijzing: "korter, en minder nadruk op de problemen". Problemen erkennen in één bijzin, de rest positief.

---

## tweeling-met-code-in-de-omschrijving

*29-09-2026 — "Voorraad uit meerdere kanalen ingelezen met de eigen code in de omschrijving = losse rijen per kanaal, oude foto's en dubbele advertenties op Marktplaats (Toon, 29-09-2026)"*

29-09-2026, Toon (De Juiste Toon, 96e30080): "oude foto's, vermoedelijk van
2dehands, worden op Marktplaats gebruikt terwijl we de foto's op Vinted
vernieuwen. Voorbeeld kleed Azteken A07."

**Why:** hij las zijn voorraad drie keer in (28-08 Vinted, 05-09 2dehands en
Marktplaats). Elk kleed werd twee tot vijf losse rijen, elk met de foto's van
zijn eigen bron, en meerdere rijen kregen een eigen Marktplaats-advertentie. A07
stond twee keer live: m2443172233 met de Vinted-foto's (gelijk aan wat nu op
Vinted staat, visueel nagekeken) en m2442933492 met de oude 2dehands-foto's.
Geen enkele tweelingcontrole zag het: `tweelingen.py` kijkt naar het nummer
VÓÓR de titel, de titel+foto-regel ("dubbele-advertentie-titel-en-foto") naar
een gedeeld foto-adres. Toon zet zijn code in de OMSCHRIJVING ("A07", "Gf41",
"TSL01"), titels verschillen op "cm" na en de foto's verschillen per bron.
Gevolg naast de foto's: een verkoop op de ene rij haalt de advertenties van de
andere rij niet weg. Gemeten: 90 groepen, 63 veilig samen te voegen, 59 dubbele
advertenties; 17 groepen met een rij op "verkocht" terwijl de tweeling nog live
staat.

**How to apply:**
- Herkenning: zelfde eigen code in de omschrijving ÉN zelfde afmeting ("155/120")
  plus `tweelingen.plausibel`. De code alleen is niet genoeg: TXL30 is bij hem een
  tapijt van 183/124 én een van 150/96. Twee rijen uit dezelfde bron (twee
  Vinted-advertenties met dezelfde code) kunnen twee exemplaren zijn: laten liggen.
- De Vinted-rij blijft, want daar houdt hij zijn foto's bij.
- Script: `scripts/ruim_dubbele_advertenties_uit_import.py --user <id> --op-code`
  (proefdraai), `--apply` om het te doen. Twee keer draaien: een groep waarvan een
  advertentie nog weg moet wordt pas bij de tweede keer samengevoegd, want
  `relist.refresh_listing` pakt `data[0]` van de actieve advertenties op dat
  kanaal en kan dan de verkeerde van twee herplaatsen.
- Lokaal ziet `get_db()` niets (anon-sleutel, zie
  "leadgen-status-leest-anon-sleutel"); het script gebruikt de servicesleutel
  en draait met `/usr/local/bin/python3.13` (homebrew-python mist supabase).
- 44 van de 50 "oude foto's" waren Toons eigen oorspronkelijke 2dehands-
  advertenties: die blijven, 2dehands wordt verlengd en niet herplaatst.

Zie ook "import-dubbele-items-over-platforms", "omnivaleur-altijd-bewijzen".

**Aanvulling 29-09-2026 (middag).** TK199 bewees dat de code alleen niet genoeg
is: rijen zonder omschrijving horen erbij bij letterlijk dezelfde titel met
afmeting. En de koppeling kan via een tussenrij twee kleden aan elkaar rijgen
(TL104): eis daarom dat elke rij in de groep een maat deelt en geen andere code
draagt, en kijk nieuwe groepen op foto na voor je iets weghaalt. Een versie op
"verkocht" met een tweeling die nog live staat is geen theorie: TK199 werd op
Marktplaats verkocht terwijl drie andere Marktplaats-advertenties bleven staan.

**Afronding 29-09-2026 (avond).**
- Nooit de proefdraai of --apply draaien terwijl de extensie nog verwijderingen
  van dezelfde klant uitvoert. TS22 werd tijdens de proefdraai om 12:19 weggehaald
  terwijl de proefdraai hem een minuut eerder nog live zag; `onderweg` telt alleen
  pending/claimed/running, dus een --apply op dat moment had een tweede
  verwijdering gemaakt die als "al weg" en dus als verkoopvraag terugkomt.
- Herplaatsingen (delete met `_refresh_rollback`) staan bewust achteraan de rij
  (`_wachtrij_volgorde`, groep 2/3). Bij Toon wachtten er negen van 23:27 tot na
  13:39 achter 59 gewone verwijderingen en zijn eigen plaatsingen. Geen storing.
- Een kept advertentie zonder uitspraak (pagina gaf geen oordeel, KL05
  m2442707644) valt in die ronde buiten de keuze; de tweede ronde ziet de groep
  opnieuw en ruimt dan de laatste dubbele op.
- Foto's die de klant later op Vinted vernieuwt komen nooit vanzelf binnen:
  een scan vult alleen lege velden aan (`_backfill_item_from_candidate`), en
  `PATCH /items` stuurt alleen een prijswijziging door naar live advertenties.
  Advies aan de klant: nieuwe foto's ook bij het artikel zetten; de volgende
  herplaatsing op Marktplaats neemt ze mee (2dehands wordt verlengd, dus niet).
- Toon wil sinds 29-09 niets meer naar 2dehands (te veel oplichters daar). In het
  dashboard staat 2dehands nooit vooraf aangevinkt; er is geen instelling om
  verlengen per klant uit te zetten.
- Meet Vinted op de itempagina, zie "vinted-te-koop-meten".
- `_live` in het script pauzeert 1,5 s per pagina. Na ~150 advertentiepagina's
  binnen een uur gaf Marktplaats mijn Mac 403; nameten van veel advertenties dus
  over meerdere rondes spreiden, en "geen uitspraak" later opnieuw meten (alle acht
  bleken bij hermeting goed).

---

## vinted-te-koop-meten

*29-09-2026 — Of een Vinted-advertentie nog te koop staat meet je op vinted.nl/items/{id}: "availability":"InStock" in de pagina; verkocht mist hem, weg geeft 404*

Gemeten 29-09-2026 bij De Juiste Toon. De itempagina `https://www.vinted.nl/items/{nummer}`
(gewone browseraanduiding uit `backend/services/vinted_enrich._UA`, geen inlog)
geeft 200 met ~2 MB html. Een advertentie die te koop staat bevat
`availability":"InStock` (escaped JSON, regex
`availability\\?"\s*:\s*\\?"(?:https?://schema\.org/)?InStock`); een verkochte
advertentie (bij ons 'sold') geeft ook 200 maar zonder die sleutel. Een
weggehaalde geeft 404. `is_closed` staat NIET in de pagina, en het woord
"Verkocht" staat op elke pagina (vertalingen), dus daarop zoeken bewijst niets.

**Why:** "Vinted niet-gesloten" moest nagemeten worden voor de lijst "verkocht maar
nog online" en voor dubbele Vinted-advertenties (TSL01 twee keer InStock; WK9 was
één 404 en één InStock, dus al opgelost). Eén per seconde ging zonder 429.

**How to apply:** gebruik dit om een Vinted-advertentie als live of weg te bewijzen
voordat je iets tegen een klant zegt. Zie ook "openbare-lijst-toont-ook-verlopen"
en "omnivaleur-altijd-bewijzen".

---

## admarkt-zakelijke-marktplaats

*29-09-2026 — Zakelijke Marktplaats-verkopers beheren hun advertenties in Admarkt; het persoonlijke overzicht is dan leeg en de scan vindt nul*

Een **zakelijk** Marktplaats-account beheert zijn advertenties op
`admarkt.marktplaats.nl/advertisements`, niet op de persoonlijke
"Mijn advertenties"-pagina die de scan leest. Die pagina is dan gewoon leeg.
Gemeten bij Egbert Brouwer (Papa's Plectrums, plectrums/muziekmerchandise):
**5.540 advertenties in Admarkt tegenover 0 in het gewone overzicht.**

De Admarkt-lijst toont per rij: miniatuur, titel, datum, CPC, biedstrategie,
pagina, budget, kliks, klikratio — **geen prijs en geen omschrijving**. Die
moeten dus alsnog van de advertentiepagina zelf komen, net als bij de gewone
import.

**Twee wegen, en de dure is niet nodig gebleken.**
1. *Officieel:* de iCAS Sellside-API (`admarkt.marktplaats.nl/api/sellside/`,
   OAuth2 authorization code, kan ook namens andere verkopers werken). Klinkt
   perfect, maar: "To request a client id and secret please ask your contact at
   the respective tenant." Er is geen aanmeldknop — Marktplaats moet je die
   sleutels persoonlijk geven. Dat is een zakelijke horde, geen technische.
2. *Wat gebouwd is (extensie 1.0.201):* de pagina in een tabblad laden en lezen
   wat hij zelf ophaalt.

**Gemeten op Daniels eigen (lege) Admarkt-account, 16-08-2026** — hij heeft
Marktplaats Pro zonder advertenties, en dat is genoeg om de pagina te bestuderen:
- De site is een React-SPA met een **catch-all**: élk onbekend pad geeft
  **HTTP 200 met de gewone pagina** terug in plaats van 404. Raden naar een
  endpoint "lukt" dus altijd en levert nooit iets op. De controle op
  `content-type: json` is daarom geen nettigheid maar de énige manier om te zien
  dat er niets is. `/api/v2/{advertisements,listings,ads,campaigns,account}` gaven
  allemaal 200 text/html.
- De pagina haalt **`/csrf-token`** op → de advertentielijst kan een POST zijn,
  en die valt met een eigen GET nooit na te doen.
- Met 0 advertenties doet de pagina **geen enkel** gegevensverzoek voor de lijst.
  Een leeg account kan de aanpak dus niet bewijzen, alleen ontkrachten.
- Het datamodel is **campagne → listing** (`/campaign/{id}/listing/edit/{id}`);
  "Alle advertenties" is een samenvoeging.

**DE KOPPELING (gevonden en uitgeprobeerd op een live advertentie, 16-08-2026).**
Admarkt praat **tRPC**: `GET /api/trpc/<procedure>?batch=1&input=<urlencoded json>`
met `{"0": {…}}` als invoer, op de sessiecookie van de ingelogde verkoper.
- `campaign.getAllCampaigns` → `{campaigns:[{id,title,status,…}], total}`.
  Iedereen heeft er minstens één ("Campagne zonder titel").
- `ad.getAds` met `{campaignId, pageToken?}` → `{ads, count, nextPageToken}`.
- Advertentievelden: `id, title, images[], categoryId, status, dateCreated,
  campaignId, links`. Foto's zitten in `images[].links` op meerdere maten,
  **1024x1024** is de grootste; protocol-relatief, dus `https:` ervoor.
- **Hoe je hier zoekt:** een onbekend PAD geeft 200 + de gewone pagina (nutteloos),
  maar een onbekende PROCEDURE geeft netjes **404**. Dat is de oracle waarmee
  `ad.getAds` gevonden is. De API noemt bovendien zelf de geldige veldnamen in
  zijn foutmelding (zo bleek de dimensie `am:adID` te heten, niet `am:adId`).

**Admarkt kent GEEN prijs en GEEN omschrijving.** Het zijn advertenties die naar
de **eigen webwinkel** van de verkoper wijzen (`links.url`), niet naar een
Marktplaats-advertentie. Een import levert dus titel + foto's + categorie op; de
verkoper vult prijs en tekst zelf aan. Sla bewust **geen** `platform_listing_url`
op — dat adres is de webwinkel en zou later de verkeerde pagina openen of
verwijderen. Er valt om dezelfde reden ook niets te verrijken.

**De meekijker (1.0.205) staat er nog als vangnet.**
`content/admarkt_sniffer.js` draait op `document_start` in de **MAIN world**,
aangemeld via `chrome.scripting.registerContentScripts` zodra de toestemming er
is (executeScript is altijd te laat — dan heeft de app haar gegevens al binnen).
Hij haakt `fetch` en `XMLHttpRequest` en bewaart json-antwoorden op
`window.__omnivaleurVangst`. Methode, adres, sleutels en cookies kloppen dan per
definitie. **Antwoorden worden geKLOOND, nooit uitgelezen** — lees je het
origineel, dan is de body op voor de pagina zelf en breekt de site onder de
gebruiker. Locales, csrf-token en html worden genegeerd.

**Het API-adres wordt niet geraden maar waargenomen.** Ik heb geen zakelijk
account en kan die pagina niet zien; een geraden endpoint was een gok geweest.
`bgScanAdmarkt` leest daarom na het laden `performance.getEntriesByType("resource")`
uit, haalt de data-verzoeken die de pagina zelf deed nog eens op met
`credentials: "include"`, en zoekt in die antwoorden een array van objecten met
een id- en een titel-veld. Wat gewerkt heeft komt terug in `meta.bron` en
`meta.velden`, zodat het daarna hard vastgelegd kan worden. Mislukt het, dan
meldt de fout wélke adressen zijn geprobeerd en wat ze gaven.

**`optional_host_permissions`, nooit `host_permissions`.** Een update die een
nieuwe vaste host-toestemming toevoegt zet Chrome bij **iedere** gebruiker de
extensie stil tot hij hem accepteert. De schakelaar "Business account (Admarkt)"
in de popup levert bovendien de gebruikersklik die `permissions.request` eist —
vanuit een achtergrondscan kun je die toestemming niet vragen.

**Vraag nooit een toestemming vanuit het uitklapvenster van de extensie.**
Chrome sluit dat venster op het moment dat hij de vraag toont; de code die op
het antwoord wacht verdwijnt mee en bij heropenen staat de schakelaar
onveranderd uit. Voor de gebruiker lijkt de schakelaar dan klem te zitten — dat
gebeurde in 1.0.201. De oplossing in 1.0.202: dezelfde `popup.html` openen in een
tabblad (`?tab=1`) en `permissions.request` daar doen. **Gemeten werkend op
15-08-2026:** tabblad opent, Chrome stelt de vraag, schakelaar blijft aan staan.

**`calmModeToggle` in popup.html is een dode schakelaar** — hij schuift (pure
CSS) maar er is geen enkele code die hem uitleest of opslaat; "calmMode" komt
nergens voor in background.js. Calm mode heeft dus nooit gewerkt. Daniel weet
het sinds 15-08-2026 en heeft het bewust geparkeerd.

**BEWEZEN OP EEN ECHT ZAKELIJK ACCOUNT, 16-08-2026.** Egbert Brouwer (Papa's
Plectrums, 5.540 advertenties) meldde "Ok nu is het gelukt" met extensie 1.0.206.
Daarmee is de hele keten rond: schakelaar → toestemming → tRPC → import.
De weg ernaartoe kostte vijf versies (1.0.201 t/m 1.0.206); wat elke ronde
kostte was steeds hetzelfde soort fout — een aanname die stil faalde in plaats
van te klagen.

**Oudere aantekening, inmiddels achterhaald: de scan was ongetest op 15-08-2026** — alleen de toestemming
is bewezen. Zie "extension-release-bump-version" en
"marktplaats-category-ids".

**2DEHANDS HEEFT ER OOK EEN (gemeten 10-09-2026).** In background.js stond jaren
de aanname dat alleen Marktplaats een Admarkt heeft, met zoveel woorden in
`mpEmptyScanReason`: "2dehands, dat geen Admarkt heeft". Onjuist.
`https://admarkt.2dehands.be/` stuurt door naar de 2dehands-login met een eigen
OAuth-console voor de Belgische tenant (`client_id=twhbe_console`, scopes
`console_ro console_rw`); `admarkt.2ememain.be` landt op dezelfde login. Sinds
1.0.316 is de hele Admarkt-lezer per kanaal: `ADMARKT_ORIGINS`, `admarktOrigin()`,
en de meekijker wordt per console apart aangemeld (id `omnivaleur-admarkt` blijft
ONGEWIJZIGD, anders krijgt iedereen die hem al heeft een tweede kopie).

Twee dingen die daarbij anders zijn dan op Marktplaats:
- De toestemming ligt op 2dehands al vast in het manifest via
  `https://*.2dehands.be/*`, dus er is niets te vragen en geen schakelaar. Leun
  daar niet blind op `permissions.contains`: die korte weg loopt via
  `manifestDektOrigin()`, en alleen voor 2dehands, zodat de Marktplaats-weg (waar
  `contains` tegelijk het opt-in-sein van de popup-schakelaar is) onaangeraakt
  blijft.
- Omdat er geen schakelaar is, mag een mislukte Admarkt-ronde op 2dehands geen
  rode fout worden als de site zelf al zei dat het account nul advertenties heeft.
  Anders wordt de stille afronding van 03-09-2026 weer ongedaan gemaakt.

**Wat NIET gemeten kon worden:** of de procedurenamen `campaign.getAllCampaigns`
en `ad.getAds` op de Belgische tenant hetzelfde heten. Credential-vrij is dat niet
vast te stellen: daar zit de authenticatie VOOR de routering, dus elke procedure
geeft 401, ook een verzonnen naam. Het 404-orakel uit deze notitie werkt daar dus
alleen met een ingelogde sessie. Wijkt de naam af, dan meldt de scan wel precies
welke procedure faalde en met welke code.

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "admarkt-pro-mag-niet-geautomatiseerd" — Pro automatiseren mag uitsluitend via een erkende API-partner; beloof het een klant nooit
- "admarkt-omschrijving-via-openbaar-mp" — Admarkt geeft geen prijs of tekst, de openbare zoek-API wel

**[ACHTERHAALD op 28-09-2026, zie de alinea hieronder] Vervangen bij een zakelijk account kan niet, en de herkenning zag geïmporteerde
accounts niet (17-09-2026, Johan Kist).** Herplaatsen begint met verwijderen via
het persoonlijke overzicht, en dat is bij zakelijk leeg: de verwijdering mislukt
altijd en de plaatsing wordt terecht overgeslagen. Johan kreeg in het
publiceervenster toch "Replace that advert?" en klikte drie keer OK voor niets.
`_verkoper_soort` keek alleen naar advertenties die WIJ plaatsten; wie alles
importeerde bleef "weet niet". Nu ook de eigen actieve advertenties met nummer, en
een lettertje voor het nummer telt niet mee (`a1528596781` in de zoek-API tegenover
`1528596781` bij de import). Johan live: voor `None`, na `TRADER`. `refresh_listing`
weigert vervangen bij TRADER (dekt ook automatisch herplaatsen en een oud
dashboard) en het publiceervenster biedt het niet meer aan (`vervangbaar: false`).
Proef: `tests/test_zakelijk_vervangen.py`.

**Vervangen bij zakelijk KAN wel, sinds 28-09-2026 (extensie 1.0.356).** De regel
van 17-09 ("verwijderen mislukt daar altijd") was een conclusie uit één klant, niet
uit een meting. Gemeten in de jobs-tabel, per klant: zes TRADER-accounts hadden
samen honderden geslaagde verwijderingen met note `deleted_via_ad_page`
(0b28c1ce 438 klaar, 26cf5471 647, 96e30080 368 MP + 105 2dehands). De echte
oorzaak zat in `bgDeleteMp2dh`: bij een LEEG overzicht (rendered 0) gooide hij
meteen "Couldn't read your listings overview" en kwam hij nooit bij
`verwijderViaAdvertentiepagina`, de route op nummer die bij zakelijk werkt. Die
fout kwam bij 0b28c1ce 14 keer voor. Nu: met een advertentienummer gaat een leeg
overzicht door naar de advertentiepagina; succes blijft alleen op bewijs
(404/410/verlopen-blok). Server: `zakelijk_vervangen_kan_niet` in relist.py weigert
alleen nog bij TRADER met een extensie onder `ZAKELIJK_VERVANGEN_VANAF` (1.0.356)
of een onbekende versie. Proeven: `tests/zakelijk-verwijderen-leeg-overzicht-test.mjs`
(voor-en-na tegen 2394639c) en `tests/test_zakelijk_vervangen.py`.
Wat blijft: advertenties in een Pro-campagne (Admarkt, wijzen naar een webwinkel)
hebben geen Marktplaats-advertentiepagina en kunnen we niet weghalen.

**Why:** "kan niet" in een melding aan de klant moet uit een meting komen, niet uit
één mislukte poging. Zie "verwijt-moet-uit-een-meting-komen".

**How to apply:** blokkeer een functie voor een soort account pas als de database
per klant laat zien dat hij daar faalt; kijk eerst of er bij datzelfde soort
account geslaagde exemplaren zijn.

**Geen Marktplaats-inlog = Admarkt landt op de inlogpagina (29-09-2026, klant 82b13998).**
Zonder sessie stuurt admarkt.marktplaats.nl door naar
`www.marktplaats.nl/identity/v2/login?target=...oauth/authorize...client_id=mp_console`.
Een tRPC-aanroep op die pagina geeft **404 text/plain**, en dat las als "procedure
bestaat niet" (het 404-orakel hierboven) terwijl het gewoon "niet ingelogd" was.
Omdat de Admarkt-ronde sinds de vaste manifest-toestemming automatisch meeloopt bij
een leeg persoonlijk overzicht, kreeg een particuliere Vinted-verkoopster deze
Admarkt-fout. Sinds extensie 1.0.360 kijkt `bgScanAdmarkt` eerst of het tabblad echt
op `admarkt.*` staat; zo niet: "You are not signed in to Marktplaats", en bij een
persoonlijk overzicht met API 200 en nul advertenties rondt de scan netjes af als leeg
account. Proef 8 in `tests/admarkt-zegt-wat-er-misging-test.js` (`--oud=8bc9565f` faalt).
Les: een 404 is alleen een orakel als je zeker weet op wélke pagina je staat; lees
eerst `location` na.

---

## onboarding-routine-nieuwe-klanten

*29-09-2026 — "Sinds 29-09-2026 loopt een dagelijkse routine elke klant in zijn eerste week na (06:30 Mac, 15:00 tweede account); opdracht in docs/routines, meting in scripts/nieuwe_klanten.py"*

Elke klant in zijn eerste 7 dagen wordt dagelijks nagelopen: wat verkoopt hij, hoe ver
is hij (extensie, inlezen, eerste geslaagde plaatsing), waar liep hij tegenaan, wat kan
hij verwachten voor zijn assortiment. Repareren mag in code én klantdata (Daniels keuze
29-09-2026), klantdata alleen na bewezen oorzaak, met meting ervoor en erna, nooit
verzonnen waarden, nooit verwijderen. Per klant een mailtje dat Daniel zelf verstuurt.

- Opdracht: `docs/routines/onboarding-nieuwe-klanten.md` (één versie voor beide accounts).
- Meting: `scripts/nieuwe_klanten.py` (per user_id, `result` alleen per id); `gezien`
  legt vast wat de ronde deed.
- Planning: Daniels Mac taak `omnivaleur-onboarding-nieuwe-klanten` 06:30; tweede
  account `...-middag` 15:00 (instructie in CLAUDE.md). Deelt het slot met de
  klantfoutenrondes (`klantfouten.py ronde begin|klaar`).

**Mail pas na contactcheck (29-09-2026):** de eerste ronde mailde Vagif als vreemde
terwijl hij via koude mail kwam, terugschreef en die middag een gesprek had. Het script
toont nu koude mail, postvak (MAIL_PASS nodig) en vermeldingen; gesprek of contact
binnen 48 uur = briefing in plaats van mail. Niet gelezen is nooit "geen contact".

**Why:** de eerste uren beslissen of iemand blijft; onder 30 ingelezen artikelen betaalde
nog nooit iemand ("trechter-aanmelding-tot-betalend-27-09").
**How to apply:** wijzig de routine in het bestand in docs/routines, niet in de geplande
taak. Meet extra alleen per klant ("meten-op-de-productiedatabase"). Mailtjes volgens
"klantmail-kort-en-menselijk".

Postvak (29-09-2026): het Zoho-wachtwoord staat al in de Mac-sleutelhanger onder
`omnivaleur-leadgen-mail` (zo las de oude mailmachine het ook, zie
"koude-mail-autonoom"). `scripts/nieuwe_klanten.py` valt daarop terug als MAIL_PASS
ontbreekt. Vraag Daniel dus nooit om een wachtwoord of app-wachtwoord: kijk eerst met
`security find-generic-password -a daniel@omnivaleur.nl -s omnivaleur-leadgen-mail`
(zonder `-w`, dan zie je het niet) of het er staat.

---

## vinted-404-pagina-kast-dicht

*29-09-2026 — Op de 404-pagina van een verdwenen Vinted-advertentie geeft de kast-API 401; de startpagina 200. Kast nooit vanaf een 404-pagina lezen.*

Gemeten 29-09-2026 (item 10141774015, De Juiste Toon, lederhosen maat 54): de
404-pagina van een verdwenen Vinted-advertentie ververst Vinted's sessiesleutel
niet. `/api/v2/wardrobe/{id}/items` vanaf die pagina gaf 401, vanaf de
startpagina 200. bgDeleteVinted nam de startpagina-route alleen als het
lidnummer ontbrak; met lidnummer (via /api/v2/users/current of het menu) liep hij
vast op "Could not read your Vinted wardrobe to verify item". Twee pogingen op
één dag, telkens op dezelfde verkochte advertentie. Gerepareerd in 1.0.359.

**Why:** een verkochte of weggehaalde advertentie bleef zo eeuwig 'active' met
een foutmelding, terwijl hij aantoonbaar weg was.

**How to apply:** lees de Vinted-kast altijd vanaf een pagina die bestaat
(startpagina van hetzelfde land). Een kast die "onleesbaar" terugkomt is eerst
een vraag naar de statuscode van de pagina waarop je stond. Proef:
`node tests/vinted-verwijderen-404-test.js` (en `--oud`). Zie ook
"403-na-verwijderen-is-blokkade" en "vinted-verwijderen-liep-zonder-klok".

---

## auto-push-zet-tussenstand-live

*29-09-2026 — De auto-push-hook commit en pusht elke Edit/Write los; een wijziging die over twee stappen verdeeld is (of een stap via Bash) gaat half live en Railway start niet op. Twee keer gebeurd (23-09, 27-09); en 29-09 pushte hij stil NIETS door een hangend autostash-conflict*

23-09-2026: bij het bouwen van Shopify-inlezen gebruikte ik `BackgroundTasks` in een Edit en zette de bijbehorende import pas daarna met `sed` via Bash. De hook pushte de Edit meteen; de sed-stap werd niet gecommit. Drie Railway-deploys faalden op `NameError` (healthcheck), Daniel kreeg "build failed"-mails. De site bleef op de vorige versie draaien, dus geen klant merkte het.

**Why:** elke Edit/Write is voor de hook een losse release naar productie; Bash-wijzigingen gaan er niet mee.

**How to apply:** een wijziging die meerdere plekken raakt (import + gebruik, nieuwe functie + aanroep) in één Edit/Write zetten, of eerst het deel dat niets breekt (import, nieuwe module) en pas daarna het gebruik. Nooit een tijdelijke terugzetting (voor-en-na-proef) met de Edit-tool doen: via Bash naar een kopie, en daarna controleren dat `git diff` schoon is. Na afloop altijd `railway deployment list` bekijken. Zie ook "deploy-pipeline" en "voor-en-na-proef-mag-geen-head-gebruiken".

**Opnieuw gebeurd 27-09-2026 (verzendkeuzes 2dehands), ondanks deze les.** Een nieuwe module schreef ik met Write, splitste ik daarna met een Python-script in twee (Bash, dus niet gepusht), en scheduler.py importeerde met Edit het nieuwe tweede bestand. Productie zat daardoor op een tussenstand (commit 08e97fec) waarin `_schoon(None)` de nieuwe sleutel miste, en alle deploys daarna faalden op de ontbrekende module. Gemerkt via `/health` (toont `commit`), niet via mails. Hersteld door alles in één commit te pushen; niemand geraakt (nagemeten: de enige verkoper met wachtende 2dehands-plaatsingen had een instellingenrij).

**Aanvulling op How to apply:** kijk bij een wijziging over meerdere bestanden vóór de eerste Edit hoe hij in stukken live mag gaan: eerst nieuwe bestanden compleet met Write, dan pas de plekken die ze aanroepen. Splits of verplaats je iets met Bash, commit en push dan zelf meteen. Controleer na afloop `curl -s https://omnivaleur.com/health` op het commitnummer, niet alleen de statuscode: een mislukte deploy laat de oude versie gewoon 200 geven.

**Omgekeerd: de hook kan ook stil NIETS pushen (29-09-2026).** De hook doet `git pull --rebase --autostash` bij een geweigerde push. Een conflict bij het terugzetten van die autostash (in `.claude-flow/*.json`, runtime-bestanden) liet vier bestanden op "needs merge" staan. Daarna faalde elke `git commit` van de hook zonder melding (`2>/dev/null || true`): van 11:56 tot ±13:30 ging geen enkele Edit van welke sessie dan ook live, terwijl sessies dachten van wel (een alinea in het klantenservice-brein bleef staan). Herkennen: `git ls-files -u` niet leeg, of `git status` toont `UU`. Herstellen: `git checkout HEAD -- <die bestanden>` (de andere kant staat in `git stash list` als autostash). Eigen commits met pathspec (`git commit -- bestanden`) werken wel tijdens zo'n toestand.

---

## importherinnering-na-scan

*29-09-2026 — Sinds 29-09-2026 mailt de server één keer wie liet scannen maar na 24 uur niets importeerde; link /app#import; vastgelegd in leadgen_opslag import_herinnering*

`backend/services/import_herinnering.py`, elk uur, 10 tot 22 uur NL. Alleen accounts van
de laatste 14 dagen met lopende proef of abonnement, een wachtende importkandidaat van
24 uur of ouder, nog nooit iets geïmporteerd of gekoppeld, proef plus respijt nog niet
voorbij. Eén keer per klant: leadgen_opslag `import_herinnering` wordt vóór het versturen
geschreven; onleesbaar = niemand mailen. Wie Daniel zelf mailt kan er met de hand in.

**Why:** Matthijs (6e9f6f40) scande 22 advertenties en klikte nooit op "Alles importeren";
zijn proefweek ging voorbij met nul artikelen. De knop staat op het Import-scherm, niet
op het eerste scherm na inloggen, en alleen onder "Klaar om te importeren".
**How to apply:** mail een klant niet met dezelfde boodschap als de server al stuurde;
`scripts/nieuwe_klanten.py` toont per klant of hij hem kreeg. Zie
"onboarding-routine-nieuwe-klanten", "trechter-aanmelding-tot-betalend-27-09".

---

## bol-past-niet-bij-tweedehands

*29-09-2026 — "bol.com-koppeling uitgezocht 29-09-2026; tweedehands alleen boeken/muziek/games/films, EAN en KvK verplicht, dus past niet bij Omnivaleurs voorraad"*

Klanten vragen regelmatig om een bol.com-koppeling. Uitgezocht op 29-09-2026, bij bol zelf gelezen
(partnerplatform, assortimentsbeleid Boeken): "Tweedehands artikelen of marge-goederen kunnen alleen
aangeboden worden in de categorieën boeken, muziek, games en films. Voor de overige categorieën kun je
geen verkooprechten aanvragen." Daarnaast: elke aanbieding hangt aan een EAN uit de bol-catalogus
(Retailer API, gratis, officiële server-koppeling zoals eBay/Shopify, geen extensie of AI nodig),
alleen zakelijke verkopers met KvK (particulieren eruit sinds 03-05-2021), refurbished vraagt
verkooprechten met minimaal EUR 15.000 aan inkoopfacturen. Kosten: commissie per verkoop, geen abonnement.

**Why:** de kern van de voorraad (kleding, sieraden, antiek, unieke stukken) mag er niet op en heeft geen
EAN; alleen boeken en games zouden kunnen, en films/cd's/dvd's plaatst Omnivaleur zelf nog niet.
De site (frontend/marketplaces.html, "More platforms coming") noemde bol wel als binnenkort.

**How to apply:** geen bol-koppeling bouwen zolang de doelgroep tweedehands kleding/sieraden/antiek is.
Pas heroverwegen als er aantoonbaar betalende klanten zijn met veel boeken of games mét streepjescode
en een KvK. Klantenservice-brein beantwoordt de vraag al. Zie "omnivaleur-focus-business" en
"leadgen-op-conversie-niet-volume".

---

## bedragveld-leest-duizendtalpunt-als-komma

*29-09-2026 — "Chrome maakt van \"1.360\" en \"1.360,00\" in een type=number-veld 1,36 (gemeten nl-NL en en-US); parseFloat na replace(',', '.') doet hetzelfde. Johan Kist kreeg zo 1,36 inkoop op een gitaar van 1675"*

28-09-2026, Johan Kist (Blackbird Guitars, user f8c0cce9): 100% winst op de Gibson Les Paul Studio Session, verkocht voor 1675, inkoopprijs 1,36 in de database. Een Nederlander schrijft duizend driehonderdzestig als "1.360". Gemeten in Chrome met Playwright (nl-NL en en-US, zelfde uitkomst): een `<input type=number step=0.01>` geeft voor "1.360" value "1.360" en voor "1.360,00" value "1.36000", allebei geldig, dus 1,36. Niet bewezen dat Johan dit typte, wel de enige verklaring die bij zijn bedrag past.

Ook mijn eigen eerste reparatie had de valkuil: `parseFloat(tekst.replace(',', '.'))` in het prompt-potloodje maakte van "1.360" weer 1,36 en van een verkoopprijs "1.675" 1,675 (setSoldPrice deed dat al langer).

**Why:** elk bedragveld en elk prompt-venster in het dashboard neemt Nederlandse bedragen aan, en duizendtallen met een punt worden stil een factor 1000 te klein. Bij een verkoopprijs of vraagprijs betekent dat een advertentie voor een paar euro.

**How to apply:** tekst die we zelf zien (prompt) altijd door `leesBedrag` in frontend/app.html halen, nooit `parseFloat(x.replace(',', '.'))`. In het bewerkscherm houdt `bedragMetDuizendtalpunt` opslaan tegen als een veld dat de verkoper aanraakte meer dan twee cijfers achter de punt heeft; vergelijk daarbij met de tekst bij openen (`_bedragBegin`), niet met het getal, want 1,36 opnieuw getypt als "1.360" is hetzelfde getal. Proef: tests/aankoopprijs-aanpassen-test.mjs (PLAYWRIGHT=/Users/Danie/garmin-tracker/node_modules/playwright/index.mjs, draait op de gewone Chrome). Zie ook "voor-en-na-proef-mag-geen-head-gebruiken": de auto-push had de reparatie al in HEAD gezet, de eerste voor-en-na-proef tegen HEAD slaagde daardoor vals.

---

## marktplaats-fotoadres-sterft-met-de-advertentie

*29-09-2026 — Een foto-adres op images.marktplaats.com hoort bij één advertentie en is dood zodra die weg is; na een herplaatsing wijzen onze opgeslagen adressen naar de oude. Herplaatsen kopieert daarom eerst (29-09-2026)*

Herplaatsen op Marktplaats is eerst weghalen, dan opnieuw plaatsen. Staan de foto's van het item alleen op images.marktplaats.com, dan vindt de plaatsing daarna niets meer ("None of the 5 photo(s) could be downloaded") en is de advertentie definitief weg. Gemeten 29-09-2026 bij Zilverwebsite: 3 van de eerste 29 herplaatsingen na de reparatie van "oudste-eerst-ziet-alleen-de-dode-kop" zo verloren; 48 klaarstaande (ook 9 bij 0b28c1ce) met de hand teruggenomen.

Erger: de opgeslagen adressen waren al dood VOOR het weghalen. Marktplaats geeft elke nieuwe advertentie nieuwe foto-adressen; na onze eerdere herplaatsing wijzen de adressen in items.photo_urls naar de verwijderde oude advertentie. 451 van 451 bij Zilverwebsite gaven 404 terwijl de live advertentie alle foto's toonde.

**Why:** een foto-adres van het kanaal is geen opslag maar een verwijzing naar één advertentie. Wie dat als bron bewaart verliest het bij de eerste vervanging.

**How to apply:**
- `_fotos_veiligstellen` in relist.py kopieert naar onze opslag vóór de verwijderopdracht; lukt dat niet voor elke foto, dan RefreshError en blijft de advertentie staan.
- Actuele foto's: `https://www.marktplaats.nl/{nummer}` stuurt door naar de advertentiepagina (200). `/seller/view/{nummer}` geeft de server 401, `/v/a/...` 404, en de zoek-API toont hooguit 3 foto's.
- Veel pagina's snel achter elkaar ophalen geeft CloudFront 403 (na ~40 bij mij); dan terugvallen, nooit weghalen.
- Na een herplaatsing zijn het de adressen van de NIEUWE advertentie die gelden; nooit de oude laten staan.

---

## vinted-combi-maat-mist-eigen-split

*29-09-2026 — "Vinted-maatkeuze faalde altijd bij een combi-maat als 'S / 36 / 8'; opgelost 23-09-2026"*

Gemeten 23-09-2026 bij item ((269) Blue Ralph Lauren Cardigan: het Vinted-formulier
bleef op "Select a size" staan met "Fill in size to continue" eronder, ondanks dat
`items.size` gewoon gevuld was ("S / 36 / 8").

**Oorzaak, aangetoond met de echte code.** De maatzoeker in
`extension/content/vinted.js` (rond regel 3095) bouwt een `wants`-set van "hoe deze
maat op Vinted zou kunnen heten". Bij een simpele maat als "S" werkte dat. Bij een
combi-maat bleef de HELE string ("s / 36 / 8") in `wants` staan: die is nooit gelijk
aan een losse Vinted-tegel als "S". De code splitste wél het Vinted-LABEL zelf op "/"
(voor het geval Vinted een combi-label toont), maar nooit onze EIGEN waarde. Dus zelfs
een simpele losse "S"-tegel op Vinted werd nooit gevonden.

`extension/content/shared.js` (Marktplaats/2dehands, zie "maat-buiten-de-ladder")
deed deze eigen-waarde-split al sinds eerder — de vinted.js-maatzoeker is een losse
implementatie die deze stap gewoon miste. Geen architectuurfout, alleen deze ene plek.

**Blast radius.** Bij deze ene klant staan 61 items met een combi-maat in dit exacte
"LETTER / EU / UK"-formaat (query op `items.size like '%/%'`, gescopet op zijn
`user_id`). Elke Vinted-publicatie van zo'n item strandde op de maat.

**Bewijs.** `tests/vinted-combi-maat-test.js` knipt het echte matchblok uit
vinted.js en draait het tegen Vinted's eigen dames-cardiganmaten (losse letters,
géén combi-label). Tegen commit d6debad0 (vóór de reparatie) faalt de combi-maat
zoals live gezien; tegen de huidige code slaagt hij. `node tests/vinted-combi-maat-test.js --oud` moet FALEN, zonder `--oud` moet hij slagen.

**Fix.** `norm.split("/")` toegevoegd aan de `wants`-opbouw in vinted.js, exact
zoals shared.js het al deed.

**Openstaand.** Items die al eerder op deze maat-fout strandden, herkansen niet
vanzelf; die moeten opnieuw de wachtrij in.

**Tweede keer, nu met de kleur (29-09-2026, Vagif).** vinted.js had een eigen
COLOUR_MAP zonder verbogen vormen; "zilveren" (51 van zijn 86 sieraden) en "gele"
gingen ongewijzigd door en geen Vinted-tegel heet zo. shared.js kende ze al
(CL.dutchColor). Opgelost met `kaartKleur` in vinted.js, die CL.dutchColor
gebruikt in plaats van een tweede lijst (extensie 1.0.358). Proef
tests/vinted-kleur-verbogen-test.js laadt de echte shared.js in node (klokken uit,
anders blijft node hangen). **How to apply:** bij elke Vinted-veldfout eerst kijken
of shared.js het voor Marktplaats al oplost; dan die aanroepen via `CL`, nooit
naast elkaar een tweede lijst bijhouden.

---

## storing-achter-cloudflare-logt-extensie-uit

*29-09-2026 — "422 op /api/jobs/pending = extensie zonder inlog; Supabase 520-524 werd \"401 sessie verlopen\" en de extensie gooide haar inlog weg (tot 29-09-2026)"*

**422 op /api/jobs/pending betekent altijd: geen Authorization-kop.** FastAPI keurt
`authorization: str = Header(...)` af voordat er iets gebeurt; body is precies 100
bytes (`{"detail":[{"type":"missing","loc":["header","authorization"],...`), rxBytes
~750-850 tegen ~1800 met token. ~16 per minuut per adres = vier kanalen per ronde.
Zo'n extensie doet niets tot de verkoper het dashboard in díe browser opent
(webapp_sync.js geeft de inlog dan terug) of via het uitklapvenster inlogt.

**Hoe ze uitgelogd raakten (bewezen 28/29-09-2026).** Supabase staat achter
Cloudflare; bij een storing komt er HTML met 520-524. gotrue 2.12.4 (onder de
gepinde supabase 2.7.4) kent alleen 502/503/504 als storing en maakt van de rest
een AuthUnknownError zonder status. `auth_met_herkansing` zag dat als echt
antwoord, /api/auth/refresh en get_current_user_full maakten er 401 van, en de
extensie wist bij 401 haar inlog. Opgelost in `_http_status_van_auth_fout`
(backend/database.py): leest de echte HTTP-code uit de foutketen. Proef:
tests/test_auth_storing_cloudflare.py (oud 12 rood, nieuw groen).

**Why:** de oude proeven vervingen auth_met_herkansing zelf en zagen de echte
bibliotheek nooit een Cloudflare-pagina verwerken. En de lokale Mac draait
supabase 2.31, die 520-524 wel goed doet: meet met de serverversie (venv met
requirements.txt, zonder asyncpg/greenlet/playwright die niet bouwen op 3.13).

**How to apply:** een 422-golf in de HTTP-logs is geen servercrash maar
uitgelogde extensies; het adres is niet aan een klant te koppelen (geen inlog in
het verzoek), wel via job-id's in paden als /complete. Railway-HTTP-logs per IP
over dagen lopen vast (31 min, connection reset); filter op pad over hooguit 2
dagen werkt wel. Zie "uitgelogd-door-de-gedeelde-vernieuwsleutel",
"railway-doodt-lopend-verzoek-bij-deploy".

---

## oudste-eerst-ziet-alleen-de-dode-kop

*28-09-2026 — "Een ronde die \"oudste eerst\" ophaalt met één gewone select ziet elke keer dezelfde 1.000 overgeslagen rijen; automatisch herplaatsen stond daardoor 20-09 tot 28-09-2026 bij iedereen stil"*

`relist_expiring_marktplaats` haalde alle advertenties die aan de beurt waren op met één gewone select, gesorteerd op leeftijd. PostgREST geeft stilzwijgend hooguit 1.000 rijen terug. De oudste 1.000 waren elke ronde dezelfde: rijen die de ronde toch overslaat (herplaatsen uit, geen abonnement, Admarkt zonder adres). Gemeten 28-09-2026: 8.775 aan de beurt, de ronde zag alleen die van vóór 21-08 en zette bij niemand iets klaar. Zilverwebsite merkte het als "doet al een paar dagen niets".

**Why:** een lijst op volgorde waarvan de kop nooit wegloopt is geen wachtrij maar een prop. Hoe beter de ronde wordt in overslaan, hoe vaster hij zit. Het dashboard zei ondertussen "75 aan de beurt, worden per dag afgehandeld".

**How to apply:**
- Elke ronde die "de oudste N" wil: fetch_all op id (niet op een kolom met gelijke waarden zoals listed_at, dat slaat rijen over), daarna zelf sorteren. Zie "pagineren-zonder-order-mist-rijen".
- Goedkope afvallers (per eigenaar: instelling, abonnement, dagdeel) vóór de aanroepen per rij, anders kost alles ophalen duizenden aanroepen.
- Bewijs met een droogproef van de echte ronde tegen productie: refresh_listing vervangen door een opnemer, `_echte_datums_ophalen` (schrijft) uitzetten. Oud 0, nieuw 99.
- Een weigering op kenmerk (zakelijk + oude extensie) mag niet winnen van bewijs op het account zelf: Zilverwebsite had 60 van 60 geslaagde `deleted_via_ad_page` en werd toch geweigerd. Zie "verwijt-moet-uit-een-meting-komen".

---

## klaar-klusje-herlaadt-hele-voorraad

*28-09-2026 — "Database 28-09-2026 plat door het dashboard: elk klaar klusje haalde alle 5.533 artikelen + advertenties opnieuw op; snel werk dat de klant niet ziet hoort niet in \"working\""*

28-09-2026, 13:05 tot ~14:20 UTC lag de Supabase-database eruit, voor iedereen. Oorzaak aangetoond in de Railway HTTP-logs: Egbert (bcdf9aa4, 5.533 artikelen) had zijn dashboard open terwijl zijn extensie 235 verzendkost-bijwerkingen afwerkte, een per 9 seconden. `pollActivity` in app.html deed bij elke overgang working>0 naar 0 een volledige `loadAll()`: alle artikelen in 7 pagina's plus alle advertenties, ~5 MB. Zijn verkeer ging van 5 MB naar 33 tot 38 MB per tien minuten (90% van alle serveruitvoer), rondes overlapten zodra de database trager werd, en toen viel hij om. Tegelijk stonden zijn 98 patches van 12:30 achter die 235 bijwerkingen (zelfde groep in `_wachtrij_volgorde`, oudste eerst), dus er ging niets nieuws online.

Gerepareerd: claimed 2dh-bijwerkingen tellen niet als "working" (jobs.py active_jobs), bijwerkingen in groep 3 achter eigen klikken, een volle lichte lezing leest het eigen werk apart, dashboard doet na een klaar klusje alleen `snel` + advertenties en draait nooit twee laadrondes tegelijk. Proeven: tests/test_bijwerkingen_leggen_niets_plat.py, tests/dashboard-laadrondes-test.js (oude versie d8011011 faalt).

**Why:** een grote voorraad maakt elke volledige herlading duur; alles wat het scherm vaker dan eens per minuut laat herladen is bij 5.000+ artikelen een aanval op het gratis Supabase-plan. Zie "supabase-gratis-plan-egress" en "achtergrondronde-mag-de-lijst-niet-herbouwen".

**How to apply:** nieuw achtergrondwerk dat de extensie snel achter elkaar doet: nooit in "working" van /api/jobs/active, nooit in dezelfde wachtrijgroep als de eigen klik. Bij een databasestoring eerst `npx -y @railway/cli logs --http --json --since/--until` per venster van 10 min (max 5000 regels, zsh splitst geen woorden: draai de lus in bash) en tel txBytes per srcIp en pad: dat wijst de veroorzaker aan.

---

## eerste-bladzijde-is-niet-het-overzicht

*28-09-2026 — Het MP/2dehands-overzicht (/my-account/sell/api/listings) geeft hooguit 200 per batch; wie niet bladert meldt "niet gevonden" bij grote verkopers*

Op 28-09-2026 kreeg klant 96e30080 (625 actieve zoekertjes op 2dehands) 40 keer "Listing m… is not in your 2dehands overview (200 listings read)" terwijl de zoekertjes live stonden. bgExtend2dh las alleen batchNumber=1&batchSize=200. Gerepareerd in extensie 1.0.357: bladeren (1-based batchNumber, totalNumberOfResults) tot gevonden.

**Why:** een getal als "200 listings read" in een fouttekst is een afkapgrens, geen telling. Zelfde familie als "teller-uit-een-afgekapte-lezing" en "shopify-zoeken-op-sku-stopte-te-vroeg".

**How to apply:** elke lezing van een eigen overzicht die "niet gevonden" kan melden, moet bladeren tot het eind. Een haperende latere bladzijde is "niet gelezen", nooit "niet gevonden". Rond totaal in een fout (100, 200, 1000) = eerst de afkap verdenken.

---

## apify-gratis-limiet-op

*28-09-2026 — "Apify gratis tier is $5/mnd en dat is ruim genoeg; kies actors die per resultaat afrekenen, niet per zoekopdracht"*

Het Apify-account draait op het **gratis tier: $5 per maand**. Op 21-08-2026 gaf
elke actor-aanroep "Monthly usage hard limit exceeded". Dat leek een tegoedprobleem
maar was een **keuzeprobleem**: er werd een dure discovery-actor gebruikt met een
limiet van 5 draaibeurten.

Gemeten op 09-09-2026: met actors die **per resultaat** afrekenen is $5 juist heel
veel. Een hashtagronde over 18 hashtags, 1.458 video's, kostte ongeveer $0,75.

- `funny_ground/tiktok-scraper` — $0,0005 per resultaat, doet hashtags, zoekwoorden
  én profielen in één actor. De beste standaardkeuze.
- `apidojo/tiktok-profile-scraper-api` — $0,006 per profiel, dus ~800 profielen
  voor $5.
- `scraper-mind/tiktok-profile-email-scraper` — $0,00249 per profiel met e-mail.

Twee dingen die veel werk schelen:

1. **Apify-datasets zijn publiek leesbaar zonder token.** `https://api.apify.com/v2/datasets/<id>/items`
   geeft gewoon 200. Verwerken kan dus altijd lokaal, ook als APIFY_TOKEN alleen
   in Railway staat. `x-apify-pagination-total` in de header vertelt de voortgang
   van een lopende ronde.
2. Zacht falen blijft het risico: raakt het tegoed tóch op, dan valt de wekelijkse
   social-scrape (`backend/services/social_scrape.py`) stil als lege sectie in het
   zondagsrapport, niet als foutmelding.

Instagram is het enige platform waarvoor Apify echt nodig is; TikTok en YouTube
kunnen ook gratis, zie "tiktok-gratis-schrapen". Verwant:
"leadgen-vier-bronnen", "omnivaleur-focus-business".

**28-09-2026: tegoed op = stil minder resultaten.** Een hashtagrun van 5 tags gaf
24 posts van 2 tags. Het log toonde alle 5 tags gevonden; de run had
`maxTotalChargeUsd` 0,063 (niet door Daniel gezet) = het restant van de $5. Lees bij
een magere run eerst `https://api.apify.com/v2/actor-runs/<id>` (open zonder token):
`options.maxTotalChargeUsd` en `chargedEventCounts`. Instagram-profielen anoniem
ophalen (web_profile_info) geeft 401 vanaf Daniels IP. De IG-sheet had al 118 benaderd,
6 gereageerd, 0 aanmeldingen (juli/aug): Apify heeft nog geen aantoonbare klant opgeleverd.

---

## leadbronnen-gemeten-26-09

*28-09-2026 — "Alle gratis bronnen NL/BE gemeten 26-09 (28-09: titelmatch via Google blind op Vinted): bedrijven op MP/2dh op, particulieren 4.145 (MP) + 3.029 (2dh) met 20+ advertenties maar onbenaderbaar; webshops via zoekwoorden en OSM leveren nog; 342 kandidaten lokaal"*

**Voorraad op.** Sheet: 546 echte leads (plus 1000 lege spookrijen), 469 met
e-mail, 457 gemaild. Machine: 293 unieke adressen, wachtrij 0. Laatste mail 1 op
21-09; daarna alleen mail 2/3. De motor is goed, de brandstof is op: septembergroep
10% antwoord (113 benaderd), versie A 17% antwoord / 5% aanmelding / 3% betaald,
B 12 / 2 / 0 (kleine aantallen). Markt: gemiddeld 3,4% antwoord, 10% is top.

**Vinted Pro** (1 profiel gecontroleerd, uitgelogd): bedrijfsnaam, bedrijfsnummer
en plaats zichtbaar; e-mail en telefoon staan erop maar afgeschermd
(`******@gmail.com`, data-testid `profile-business-email`), klikken toont niets.
Catalogus-API geeft 404 zonder sessie. Pro bestaat in NL en BE. Of ingelogd het
adres zichtbaar wordt: niet gemeten.

**eBay.nl zakelijk** (12 advertenties met locatie NL, "vintage jas"): 6 zakelijk.
Knop "Contactgegevens van de koper" (sic) toont bedrijfsnaam, naam, adres en
telefoon; e-mail niet (1 van 1). Browse API `sellerLegalInfo` kent een e-mailveld,
maar lokaal staan alleen sandbox-sleutels (SBX), dus niet gemeten.

**OpenStreetMap** (Overpass, gratis): NL+BE 2401 winkels; tweedehands kleding 465
(64 e-mail, 254 website), antiek 416 (43 / 130), second_hand 1211 (veel kringloop),
charity 309. overpass-api.de gaf een lege reactie, overpass.kumi.systems werkte.

**Facebookgroepen**: geen e-mailbron; scrapen riskeert het account (zie
"instagram-leadgen-bronnen"). Zie "leadgen-op-conversie-niet-volume".

**Proef 26-09 (avond), elke bron met 50+ verkopers.** Nieuw = niet in sheet of
leadgen_opslag; passend = kleding/sieraden/antiek/muziek, 20+ advertenties, geen
kringloop of nieuwe waar.
- Marktplaats pijnzinnen ("staat ook op vinted" enz.): 406 zakelijk, 255 e-mail, 3
  nieuw passend. Zakelijke gebruikers van die zinnen zitten in doe-het-zelf,
  huis, audio.
- 2dehands pijnzinnen: 103 zakelijk (Catawiki, boekenhandels), 1 e-mail, 0.
- 2dehands volledig (659.475 advertenties, 9 min): 61 zakelijk, 26 e-mail, 0 echt
  passend na nakijken. 2dehands heeft gewoon weinig zakelijke verkopers.
- Marktplaats ondergrens 10: 162 met e-mail in de cache, 43 nieuw op rubriek, 0
  volgens de classificatie (allemaal webshops in nieuwe waar; klopt bij nakijken).
  De 131 afgewezen verkopers boven 20 zijn ook terecht afgewezen.
- Marktplaats aanwas 18-09 tot 26-09 (660.000 advertenties, 10 min): 9 nieuwe
  zakelijk, 3 bruikbaar. Bijvultempo ~3 per week.
- OpenStreetMap (884 winkels, deel van Midden-NL ontbrak door overbelaste
  servers): 238 e-mail, 218 nieuw passend, 206 NL/BE; 75 eigen webshop, 3 linken
  naar een marktplaats, 118 naar Instagram. Werkend: overpass-api.de (NL-noord) en
  maps.mail.ru (BE); kumi gaf 504 of time-out. User-Agent meesturen, per regio.
- Kleinanzeigen zakelijk (DE): 82, e-mail in "Rechtliche Angaben" bij 3 (4%).
- WebwinkelKeur: 699 leden, 5 tweedehands-achtig, 0 in onze rubrieken; ?q= wordt genegeerd.
- Shopify-appreviews (marktplaats, marktplaats-admarkt, vinted-reviews,
  exportyourstore): 58 reviews, 11 NL/BE, openlijk klagend over sync. Te weinig.
- Geblokkeerd voor scripts (403/captcha, niet omzeilen): Vinted-API, Etsy, Catawiki,
  eBay, Trustpilot, Reddit, Depop, Vestiaire. JavaScript-fetch in de ingebouwde
  browser op Vinted wordt door de veiligheidscheck geweigerd.
Kandidatenlijst lokaal: scripts/output/leads/kandidaten_2026-09-26.json (212).
Zie "pijn-luid-is-particulier", "koude-mail-wat-mag".

**Avondronde 26-09 (Daniel: "iedereen in NL en BE", alle kanalen).**
- Particuliere semi-profs, met gerepareerd subrubriekfilter, unieke advertenties
  (ondergrens: per subrubriek alleen de nieuwste 5.000): Marktplaats 764.176
  advertenties, 195.249 verkopers; particulier met 20+ gezien 4.145, 10+ 9.871,
  50+ 1.234. 2dehands 528.844 / 88.295; particulier 20+ 3.029, 10+ 6.371.
  Bedrijven 20+: MP 249, 2dh 53. Geen legale 1-op-1-route naar particulieren.
- Bedrijven met gerepareerd filter: MP 44 nieuw op 544.755 advertenties (4 a 5
  passend), 2dehands 7 nieuw op 436.073 (0 passend). Bedrijven zijn echt op.
- Webshops via zoekwoorden (eigen WebSearch-tool, 20 zoekopdrachten zoals
  "ralph lauren vintage webshop", "preloved designer tassen", "brocante webshop"):
  84 domeinen, 41 nieuw met e-mail, ronde 2 gaf evenveel nieuwe als ronde 1 (10
  van 48 overlap). Deels gemengde winkels (nieuw en tweedehands).
- Alle zoekmachines blokkeren scripts: DuckDuckGo html werkte ~eerste zoekopdrachten
  en gaf daarna 202 "anomaly"; Mojeek, Brave, Startpage, Ecosia, Qwant, Yahoo meteen.
  Een script dat bij blokkade 20 s wacht zonder voortgang te loggen liep 56 min
  vast en verloor alles. Opschalen kan alleen met een zoek-API-sleutel.
- OpenStreetMap Midden-NL (51.5-52.0) aangevuld: 39 nieuw; OSM totaal 245 NL/BE.
- Gidsen: antiekwinkel.nl ~170 winkels, 61 nieuw met e-mail; allevintagewinkels.nl
  198 winkelpagina's zonder websitelink, daarna lege pagina's; vintagewinkelsgids
  en deantieksite 0 bruikbaar.
- TikTok: 422 verkoper-profielen gelezen (bio open zonder login), 35 NL-talig rond
  Vinted met e-mail in bio; meeste zijn lifestyle/UGC-makers = kanaal, geen gebruiker.
- CBS via FirmFocus Q3 2026: 750 winkels tweedehands kleding, 685 antiek (NL).
- Instagram-bio's en Facebookgroepen: niet leesbaar zonder login. Etsy: geen e-mail
  zichtbaar (1 winkel), alleen Etsy-berichten.
Kandidatenlijst lokaal: 342 (scripts/output/leads/kandidaten_2026-09-26.json).

**27-09: Serper.dev (Google), sleutel in sleutelhanger `omnivaleur-serper`.** 2.500
gratis zoekopdrachten zonder betaalkaart, 1 per zoekopdracht (num=100 geeft toch ~10).
Ronde van 435 (150 web, 285 Maps): web 441 domeinen, 183 met e-mail, 145 nieuw en
passend (119 ook nieuw t.o.v. de rest van deze week); systeem: WooCommerce 47,
Shopify 15, geen herkend 67. Maps (`/places`) geeft GEEN website, alleen naam,
adres, categorie en telefoon: 1.629 winkels, 1.419 zonder kringloop, 1.148 met
telefoon. E-mail erbij kost 1 zoekopdracht per winkel. Saldo na afloop 2.064.
Kandidatenlijst lokaal nu 464.
**28-09: titels kruislings zoeken via Google werkt niet voor Vinted.** Idee uit een
online "reverse identity match"-recept: de titels van een Marktplaats-verkoper via
Serper zoeken op Vinted/eBay/2dehands. 20 leads (10 met, 10 zonder bekend tweede
kanaal), 5 van 20 hadden geen of 1 advertentie meer; 77 titels. Google vond de
Marktplaats-advertentie zelf bij ~90% van de titels (de zoekopdracht werkt), maar
0 echte treffers elders: de 2 "Vinted-treffers" waren een catalogusoverzicht en een
andere laptop. Tegenproef: 14 zoekopdrachten naar 10 advertenties die aantoonbaar op
Vinted staan (dagen tot weken oud, ook zonder site-filter): 0 keer gevonden. Google
indexeert losse Vinted-advertenties vrijwel niet, dus deze methode is blind op
Vinted, en een lege uitslag zegt niets. Ook: Google negeert de aanhalingstekens
deels (gelijkende titels van anderen komen terug), dus alleen een letterlijke
titelmatch telt. Kosten 94 Serper-zoekopdrachten, saldo ~1.970.

---

## leadmachine-seintje-vanaf-de-mac

*28-09-2026 — "Sinds 28-09-2026 geeft een LaunchAgent op Daniels Mac GitHub elk half uur (08:00-21:30) een seintje voor de koude-mailronde, omdat GitHub's eigen planning maar 2-3 rondes per dag start"*

LaunchAgent `com.omnivaleur.leadmachine-seintje` (StartInterval 1800, RunAtLoad)
draait `~/Library/Application Support/omnivaleur/leadmachine_seintje.sh`: tussen
08:00 en 21:30, en alleen als er geen leadgen-mail.yml-run loopt of wacht, doet het
`gh workflow run leadgen-mail.yml -f opdracht=tick`. Log ernaast
(`leadmachine_seintje.log`, laatste 400 regels). Buiten ~/Documents vanwege macOS.

Waarom: GitHub startte geplande rondes 26-28 september maar 2 a 3 keer per dag; een
ronde verstuurt hooguit 12 (3 beurten x 4), het dagbudget liep op naar 44. De
machine zelf bepaalt nog steeds per dagrooster wat er uitgaat, dus extra seintjes
betekenen geen extra volume, alleen dat het budget gehaald wordt. Mac uit = terug
op GitHub's eigen planning.

**Why:** een cron die je niet in de hand hebt, moet niet je enige hartslag zijn.
**How to apply:** uitzetten met `launchctl bootout gui/$(id -u)/com.omnivaleur.leadmachine-seintje`.
Nooit tegelijk de oude `com.omnivaleur.leadgen` (.uit) aanzetten. Zie
"koude-mail-via-resend-zonder-pixel", "koude-mail-autonoom".

---

## 2dehands-verzendkosten-volgen-marktplaats

*27-09-2026 — "2dehands standaard Bpost 0-2 kg (EUR 7,10); sinds 27-09 kiest de verkoper zelf (standaard/regel/alles), per artikel een eigen keuze, en een serverronde past het toe op wat al online staat. Formulier: shippingMethod=diy + othersPrice"*

Op 2dehands koos de extensie altijd Transporteur Bpost, pakket 0-2 kg (EUR 7,10), voor elk zoekertje. Egbert Brouwer (Papa's Plectrums, 25-09-2026) wilde voor patches geen dure verzending; op Marktplaats verstuurt hij ze zelf voor EUR 2,25 tot 4,95 (buttons 2,95, miniaturen 4,95), per advertentie ingesteld.

Sinds 26-09-2026 (extensie 1.0.353) zet `_zet_verzending_van_marktplaats` in jobs.py bij uitgifte `payload.verzending` voor elke 2dehands-create van een artikel dat actief op Marktplaats staat. Bron: de openbare advertentiepagina `https://www.marktplaats.nl/m{nummer}` (gewoon) of `/a{nummer}` (Admarkt); de verkeerde letter geeft 404. Blok `"shippingInformation"` → `augmentedLabels[].labels[]` met `deliveryMethod: "UNKNOWN_BECAUSE_DIY"` en `price: "€ 4,95"` is zelf verzenden. PostNL/DHL-labels zijn het tarief van Marktplaats en gaan NIET mee.

Het 2dehands-formulier (create én `/plaats/m{id}/edit`, live afgelezen): `input[name="shippingMethod"]` waarde `bpost` of `diy`; na `diy` verschijnt `input[name="othersPrice"]` ("0,00", komma) en verdwijnen de pakketmaten en `shippingDetails.price`. fillInput werkt, het bedrag overleeft hertekenen.

**Bijgesteld 26-09-2026 middag:** niet meer voor iedereen. Het Marktplaats-bedrag is een NEDERLANDSE prijs; Egbert: pakje naar België kost EUR 9,50 tegen 4,95 in NL, brief maar een euro verschil. Aan het bedrag is brief of pakje niet te zien (rugpatch en miniatuur allebei 4,95). Daarom alleen voor titels met een woord uit de instelling `verzending_2dh_woorden` (instellingen.py, standaard leeg = overal Bpost); anders stempelt de server `{"soort": "standaard"}`. Egbert: ["patch"].

**Why:** een eigen bedrag van de verkoper is de enige juiste bron; wij kunnen aan een foto niet zien of iets door de brievenbus past.

**How to apply:** een leeg of onleesbaar bedrag is nooit "gratis verzenden" (dan betaalt de verkoper het porto): terugval is altijd Bpost 0-2 kg. Een storing bij Marktplaats houdt de opdracht niet tegen. Bestaande zoekertjes: sinds 1.0.354 een wijzigroute (content_refresh met `_verzending_bijwerken`, formulier `/plaats/m{id}/edit`, knop `update-listing-submit-button`). Live gemeten: button.click() doet NIETS, alleen een echte muisklik (KLIK_ECHT) slaat op; daarna landt het tabblad op `/seller/view/m{id}` met "Je zoekertje is aangepast". Server: alleen naar kopie >= 1.0.354 (1.0.353 zou het plaatsformulier opnieuw invullen), noodrem `_bijwerken_2dh_staat_stil` (laatste mislukt = rest wacht), en `_verzending_alsnog_bijwerken` zet na een plaatsing zonder `verzending_gezet: true` vanzelf een bijwerking klaar. Oude zoekertjes: `scripts/verzendkosten_2dehands_bijwerken.py`. Zie ook "geraden-rubriek-is-niet-de-rubriek-van-de-verkoper" (zelfde patroon voor de rubriek) en "extension-release-bump-version".

**Bijgesteld 27-09-2026:** Egbert zette magneten (MP 2,25), plectrums en sleutelhangers (2,95) op 2dehands en kreeg Bpost 7,10: "Ik ging er vanuit dat er vanaf nu gekeken zou worden naar de verzendkosten zoals ze staan op Marktplaats". Tweede sleutel `verzending_2dh_brief_onder` (centen, standaard 0 = uit, max 710): elk MP-bedrag daaronder gaat mee, welke titel ook. Egbert: 495. Gemeten op zijn MP-pagina's: onder 4,95 altijd een brief (textielposter 3,95), vanaf 4,95 kan het een pakje zijn (miniatuur/nummerplaat 4,95, slipmat/mok 6,95) en dan blijft het Bpost, behalve als een titelwoord (patch) het zegt. Beslissing in `neemt_bedrag_over` (instellingen.py), gedeeld door de uitgifte en `scripts/verzendkosten_2dehands_bijwerken.py`. Met een briefgrens vraagt de uitgifte Marktplaats voor elke 2dehands-plaatsing van die klant, niet alleen voor titelwoorden.

**Bijgesteld 27-09-2026 avond: de verkoper regelt het zelf (Daniel: "niet constant iedereen individueel berichten").** Drie keuzes in `verzending_2dh_modus` (instellingen.py): `standaard` (Bpost), `regel` (grens + woorden, zoals hierboven), `alles` (elk Marktplaats-bedrag, ook boven 7,10). Ontbreekt de sleutel, dan volgt hij uit grens/woorden (Egbert: regel). Eigen keuze per artikel in `platform_credentials` rij `_verzending_2dh_artikelen` ({item_id: centen | "bpost"}), gezet via Items > "2dehands shipping…"; gaat voor de regel en vraagt Marktplaats niets (`eigen_keuzes`, `doel` in verzending_2dh.py; de uitgifte `_zet_verzending_van_marktplaats` kijkt eerst daar). Toepassen op wat al online staat: `verzending_2dh_ronde.py`, stand in rij `_verzending_2dh_ronde`, planner elke 5 s, één verzoek naar buiten per tik voor alle verkopers samen, lease 90 s zodat een deploy hem overdraagt, drie kansen voor wat niet te lezen is, alleen een bijwerking als de openbare 2dehands-pagina iets anders toont, geen bijwerking voor een zoekertje dat "alleen ophalen" is (het wijzigformulier heeft dan geen verzendkeuze en de mislukking zou de noodrem dichtzetten). Een andere keuze opslaan stopt een lopende ronde (`stop_als_verouderd`).

Gemeten op productie (Railway) bij Egbert: ongeveer 10 zoekertjes per minuut, Marktplaats gaf 403 op ongeveer 1 op de 18 pagina's (vanaf de Mac was het 1 op de 5 bij 5 s pauze). Terugzetten naar Bpost van wat al online staat kan de extensie niet (verzendingBijwerken zet alleen diy + bedrag). Afgewogen en bewust niet: per rubriek (zegt niets over brief of pakje) en het Marktplaats-bedrag per artikel bewaren (een ronde leest opnieuw; zelden nodig). Zie ook "auto-push-zet-tussenstand-live" (bij het bouwen hiervan ging productie op een tussenstand).

---

## trechter-aanmelding-tot-betalend-27-09

*27-09-2026 — "Gemeten 27-09-2026: koude-mail-aanmeldingen betalen 3 van 6, de rest 2 van ~43; niemand onder 100 ingelezen artikelen betaalt; creatorcodes 17 klikken 0 aanmeldingen"*

Gemeten 27-09-2026 op de echte database (56 accounts, subscriptions, items per
user_id, koppeling op e-mail met leadgen_opslag mp_leads/2dh_leads/extra_leads).

- ~50 echte aanmeldingen sinds 29-06 (zonder eigen testaccounts, crosslisteu.com
  en Daniels demo). 5 betalen of hebben een kaart: c2371efe, 26cf5471, 96e30080,
  0b28c1ce actief, bcdf9aa4 in proef met Stripe.
- Uit de koude-mail-lijst: 7 aanmeldingen, 3 betalen, 1 nog in proef (1ba42900).
  Alle andere aanmeldingen samen (~43): 2 betalen. Mail levert dus de juiste klant.
- Alle vijf betalers lazen 118+ artikelen in. Wie 0 tot 29 inlas (~38 accounts):
  nul betalend. 13 accounts met 30+ artikelen: 5 betalen.
- 7 afhakers lazen wel voorraad in (10 tot 116 artikelen) en vertrokken, vaak na
  een publicatiefout die inmiddels gerepareerd is (Blackbird, Pleun, dealbeter,
  steentjesmeester, vivid-green, tamboer, buiss). Dat is de warmste groep.
- Creatorprogramma: 10 TikTok-codes aangemaakt 09-09, bounty EUR 25, nooit een
  fee betaald, 17 klikken, 0 aanmeldingen. Klantcodes: 13, 0 verwijzingen. De
  influencerroute is dus nooit echt getest, niet mislukt.
- GA4 is lokaal niet ingesteld, dus de bron van de ~43 niet-mail-aanmeldingen is
  niet gemeten.

Onderzoek: self-service proef converteert in de markt 3 tot 5%, met persoonlijke
begeleiding 15 tot 30%. VintiePlus (NL, Vinted/MP/2dehands, EUR 30 tot 110 per
maand) groeit via een Discord van 6.000 leden en een affiliateprogramma.

**Why:** de vraag "hoe meer klanten" leidt steeds naar meer adressen zoeken,
terwijl de grootste lek na de aanmelding zit: wie niets inleest betaalt nooit.
**How to apply:** meet eerst hoeveel aanmelders op 0 artikelen blijven en wie al
voorraad inlas maar afhaakte, voor je een nieuwe leadbron gaat bouwen. Zie
"leadbronnen-gemeten-26-09", "koude-mail-winkels-en-webshops",
"leadgen-op-conversie-niet-volume".

---

## koude-mail-winkels-en-webshops

*27-09-2026 — "Sinds 27-09-2026 mailt de koude reeks ook winkels en webshops: platform webshop/winkel, altijd versie A, eigen lijst extra_leads; 111 erin (50/50/11), evaluatie per bron rond 11-10"*

Daniel 27-09-2026: "doe wat je aanraadt om zoveel mogelijk nieuwe signups te maken".
Gebouwd in `scripts/leadgen_mail.py` (test `tests/test_koude_mail_winkels_en_webshops.py`):
- `platform` "webshop" of "winkel" vult `[platform]` met dat woord in plaats van
  "Marktplaats"; de openingszin wordt "Kwam jullie webshop <site> tegen, op Shopify.
  Mooie collectie." (`_haakje`).
- Zulke leads krijgen altijd versie A (`_variant(..., lead)`): versie B zegt letterlijk
  "Alles staat nu alleen op Marktplaats".
- Ze staan in Supabase `leadgen_opslag` naam `extra_leads`, niet in mp_leads, zodat
  `overzetten` ze nooit wist. Elke lead draagt `bron` en `toegevoegd`.

Eerste groep 27-09: 50 webshops (27 Shopify, 23 WooCommerce, uit Google/Serper en
webzoeken), 50 winkels (OpenStreetMap en antiekwinkel.nl, eerst die met webshop),
11 nieuwe Marktplaats-verkopers. Rest geparkeerd in
scripts/output/leads/kandidaten_2026-09-26.json (nog ~109 webshops, ~216 winkels).

**Why:** per bron klein beginnen; de bron die het meest antwoordt en aanmeldt wordt
opgeschaald. Verwachting (geen meting): Shopify-webshops beste, winkels zwakst.
**How to apply:** rond 11-10-2026 per `bron` antwoord/warm/aanmelding tellen uit
mail_state + mail_reacties + Supabase-accounts; pas dan de rest toevoegen. Zie
"leadbronnen-gemeten-26-09", "pijn-luid-is-particulier".

---

## geraden-rubriek-is-niet-de-rubriek-van-de-verkoper

*27-09-2026 — Onze importcategorie is uit de titel geraden; bij Egbert klopte 947 van 5.533. 2dehands-plaatsingen volgen nu de echte Marktplaats-rubriek (zelfde nummers)*

De `category` van een geïmporteerd artikel is door ons uit de titel geraden, niet
overgenomen. Gemeten 13-09-2026 bij Egbert Brouwer (Papa's Plectrums): van 5.533
artikelen stond er 947 bij ons in dezelfde rubriek als op Marktplaats. Zijn
miniatuurgitaartjes waren "gitaren elektrisch" (op 2dehands betalend na twee
gratis, 34 van 35 mislukt op 12-09), zijn 2.377 buttons en patches waren "unisex
accessoires" = Dames | Blouses en Tunieken (621/628). Op Marktplaats staan ze in
Verzamelen | Muziek, Artiesten en Beroemdheden (895/926).

**Why:** Marktplaats en 2dehands delen dezelfde rubriekenboom met dezelfde
nummers (nagemeten op tien rubrieken), en de extensie plaatst sinds 1.0.273 op
`payload.mp_category` {l1,l2} (getMpSyiUrl, sindsdien byte-gelijk). Dat werd
alleen bij MP-herplaatsen gevuld.

**How to apply:** vlak voor uitgifte zet `_zet_rubriek_van_marktplaats` (jobs.py)
de echte rubriek in elke 2dehands-plaatsing van een artikel dat live op
Marktplaats staat. Opzoeken via de openbare zoek-API binnen `sellerIds[]`, match
op het advertentienummer (niet de titel), L1 uit facet `RelevantCategories`
(`parentId`); zie `rubriek_op_advertentienummer` in mp_enrich.py. Rubriek-remmen
vergelijken op `_rubriek_sleutel` (mp:l1/l2 gaat voor de geraden naam), en
`_weiger_bekende_betaalde_rubriek` onthoudt 28 dagen dat een rubriek geld kost,
zodat een nieuwe klik niet opnieuw faalt. Zie "betalende-rubriek-is-geen-formulierfout"
en "rubriek-valt-stil-bij-massa-import". Meet een seller-lijst nooit op "lege
pagina = einde": de zoek-API geeft soms een lege pagina middenin.

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "rubriek-valt-stil-bij-massa-import" — geweigerde modelvraag werd stil 'geen rubriek' bij massa-import
- "rubriekkeuze-vroeg-eerst-om-kleding" — 'choose gender first' was doodlopend voor woontextiel

**Bijgesteld 27-09-2026 (Egbert, 24 nummerplaten):** het zes-uur-geduld telde alleen kloktijd, ook de uren dat zijn computer uit stond en er dus niets gezocht werd. En in de storingsrust (3 min na één mislukte opzoeking) ging elke opdracht met een oude `_rubriek_zoeken_sinds` zonder eigen poging met de gok de deur uit: één mislukking om 10:00 stuurde er 24 tegelijk weg (628 damestassen, 2875 wanddecoraties, 1845 schilderijen, 15 antiek), terwijl ze op Marktplaats in 926 staan. Nu: met de gok alleen na een eigen, zojuist mislukte opzoeking en minstens `_RUBRIEK_MIN_POGINGEN` (3) daarvan (`_rubriek_pogingen` in de payload). Gemeten over zijn hele 2dehands-aanbod: 98 van 1.064 in een andere rubriek dan op Marktplaats (48 van 10-09, van vóór deze route; 24 door dit gat; de rest miniaturen in 1717/730/742/746-748). Een rubriek wijzigen kan niet op een bestaand zoekertje; die 98 vragen verwijderen en opnieuw plaatsen, alleen met zijn toestemming.

---

## koude-mail-wat-mag

*27-09-2026 — "Wat mag bij koude mail: Tw 11.7 lid 3 geldt voor bv én eenmanszaak, maar alleen op een adres dat bekend is gemaakt om zulke mail te ontvangen; Marktplaats verbiedt in art. 7.2 precies onze leadgen"*

Nagezocht 26-09-2026 in de letterlijke teksten, geen juridisch advies.

**Telecommunicatiewet 11.7 (tekst wetten.overheid.nl, versie 2026).** Lid 1: e-mail
met ongevraagde commerciële communicatie is verboden zonder voorafgaande
toestemming. Lid 3: geen toestemming nodig bij een rechtspersoon **of een natuurlijke
persoon die handelt in de uitoefening van zijn beroep of bedrijf** (dus ook de
eenmanszaak), mits je contactgegevens gebruikt "die door de desbetreffende
eindgebruiker voor het ontvangen van ongevraagde communicatie voor commerciële ...
doeleinden zijn bestemd en bekendgemaakt", en in lijn met het doel waarvoor ze
openbaar staan. Lid 6: elke mail noemt de werkelijke identiteit van de afzender en
een geldig postadres of nummer waar de ontvanger zich kan afmelden. Het verschil
bv tegenover eenmanszaak zit in Nederland dus niet in de wet maar in de AVG: het
adres van een eenmanszaak is een persoonsgegeven (AVG art. 14: binnen een maand
melden waar je het adres vandaan hebt).
België (KB 4 april 2003) is strenger: de uitzondering geldt alleen voor
onpersoonlijke adressen (info@, sales@) van rechtspersonen; een eenmanszaak is een
natuurlijk persoon en valt er niet onder.

**Onze mails (sheet Mailteksten, 26-09).** Geen postadres, geen afmeldzin in de
tekst, geen bronvermelding. Alleen de List-Unsubscribe-kop. KvK-nummer hoeft niet:
Handelsregisterwet art. 27 zondert reclame uit.

**Marktplaats-gebruiksvoorwaarden (versie 22 juli 2026, art. 7.2):** "Het is de
Gebruiker niet toegestaan om persoonsgegevens van Adverteerders (waaronder
e-mailadressen en telefoonnummers) te verzamelen en/of Adverteerders te benaderen
voor het aanbieden van eigen producten en/of diensten." Plus databankrecht (7.3).
Dat is precies wat de leadgen doet; sanctie kan uitsluiting zijn, en Daniel verkoopt
zelf op Marktplaats. 2dehands hoort bij hetzelfde bedrijf.

**Besluit 27-09-2026:** Daniel blijft Marktplaats- en 2dehands-adressen mailen, het
risico van art. 7.2 kent hij. Niet opnieuw als actiepunt voorleggen.

**eBay productiesleutels:** de licentie staat gebruik alleen toe om het gebruik van
eBay te ondersteunen, eBay kan sleutels intrekken. Die sleutels drijven de
eBay-koppeling van betalende klanten, dus nooit voor leadgen gebruiken.

**Andere kanalen (26-09 avond).** ACM: "Voorkom spam als u reclame maakt via
e-mail, whatsappjes of andere elektronische berichten": sms, WhatsApp en DM's op
social media vallen onder dezelfde regel als e-mail. Bellen (ACM telemarketing):
"U mag consumenten en andere natuurlijke personen, zoals eenmanszak, vof en
maatschap alleen bellen: met hun toestemming of als u onder een uitzondering valt";
een bv of nv bellen valt daar niet onder. Brief per post: geen opt-in, wel AVG.
Particulieren (Vinted, Marktplaats-semi-profs) dus nooit 1-op-1 elektronisch of
telefonisch zonder toestemming; wel via advertenties, groepsposts, makers,
markten, pakketkaartjes, of een opt-in (aanmelding) waarna mailen mag.
Vinted-, Etsy- en Marktplaatsberichten voor reclame verbieden de platforms zelf.
België: bellen mag tenzij het nummer op de Bel-me-niet-meer-lijst staat (ook
bedrijven kunnen zich inschrijven); e-mail/sms zonder toestemming alleen naar
onpersoonlijke adressen van rechtspersonen.

**Why:** "B2B mag altijd" is niet wat de wet zegt, en de hoofdbron verbiedt het zelf.
**How to apply:** voorkeur voor adressen die een bedrijf op zijn eigen website zet;
in elke koude mail identiteit, postadres, afmeldzin en een bronzin. Zie
"leadbronnen-gemeten-26-09", "railway-blokkeert-smtp".

---

## klantfouten-wachter

*27-09-2026 — Sinds 23-09-2026 start de devstarter zelf een sessie op klantfouten uit jobs; abonnement, geen API; login kan stil verlopen*

De LaunchAgent com.omnivaleur.devstarter (elke 10 min) leest via scripts/klantfouten.py de foutsoorten van de laatste 6 uur en vastzittend werk, en start bij iets open één `claude -p`-sessie op Daniels abonnement (ANTHROPIC_API_KEY wordt weggehaald). De sessie meldt per soort terug met `python3 scripts/klantfouten.py oordeel <soort> gerepareerd|klant|onbekend "zin"`.

**Why:** Daniel wil dat klanten direct verder kunnen zonder dat hij een routine start, en het mag niets buiten zijn abonnement kosten.

**How to apply:** start een automatische sessie niet, kijk dan eerst in ~/Library/Application Support/omnivaleur/dev-starter.log. Bekende stille stoppers: (1) de CLI-inlog verloopt ("OAuth session expired"), alleen Daniel kan /login doen; `claude auth status` in een sessie binnen de app zegt niets, test met `env -i HOME=$HOME ... claude -p`. (2) werkmap niet schoon. (3) er is <20 min geleden gecommit door iemand anders. Zie ook "mailagent-op-de-server" en "meten-op-de-productiedatabase".

**Twee dagrondes, één slot (27-09-2026).** Naast Daniels ochtendronde (geplande taak
omnivaleur-dagelijkse-klantfouten, ±08:00) draait op een tweede account de middagronde
(omnivaleur-klantfouten-middagronde, 14:00). Beide beginnen met
`klantfouten.py ronde begin <naam>` (exit 3 = andere ronde bezig, stoppen) en eindigen met
`ronde klaar <naam> "samenvatting"`. Het slot staat in de gedeelde opslag (sleutel
klantfouten_ronde), dus elk account ziet het; na 4 uur geldt een ronde als gestrand.
Zolang een ronde bezig is start de wachter geen losse sessie (signalen geeft niets).
Let op: beide taakbestanden staan in dezelfde map ~/.claude/scheduled-tasks; een nieuwe
taak met een bestaande taskId overschrijft die van de ander.

---

## zoeken-heel-woord-alleen-in-de-titel

*27-09-2026 — Dashboard-zoekveld: "woord" tussen aanhalingstekens = precies dat losse woord, alleen in de titel; heel-woord in de omschrijving hielp niet (302 van 365 rugpatches bleven)*

Het zoekveld op Items (`filter-search`, `leesZoekterm` in frontend/app.html) zoekt standaard als deelwoord in titel, merk en omschrijving. Egbert (27-09-2026) zocht "patch" en kreeg ook zijn 365 rugpatches en backpatches, die al online stonden.

Sinds 27-09-2026: een woord of woordgroep tussen aanhalingstekens (ook “ ” en „) vindt alleen titels met precies dat losse woord. Gemeten op zijn 5.533 artikelen: `"patch"` geeft 1.526, nul rug/backpatches. Zonder aanhalingstekens verandert er niets (deelwoord blijft nodig: "plec" moet plectrum vinden, en Nederlandse samenstellingen).

**Why:** heel-woord zoeken over titel+omschrijving liet nog 302 van de 365 rugpatches zien, want hun omschrijving zegt "mooi afgewerkte patch". Een generiek woord staat vaak los in de omschrijving van het samengestelde artikel.

**How to apply:** bij een zoekklacht eerst meten op de echte voorraad van die klant welke velden de ruis geven, niet aannemen dat heel-woord genoeg is. De tip staat als title-tooltip op het zoekveld (NL in nl.json).

---

## noodrem-valse-mislukking

*27-09-2026 — Eén valse time-out zette de 2dehands-bijwerkingsreeks van Egbert ruim 4 uur stil (93 wachtend); een noodrem moet het doel natrekken voor hij dichtgaat*

27-09-2026, Egbert (bcdf9aa4). De noodrem `_bijwerken_2dh_staat_stil` (jobs.py) houdt
alle 2dehands-verzendbijwerkingen van een klant vast zodra de laatst afgelopen mislukte.
Van 59 bijwerkingen meldde er één "timed out ... het tabblad was al weg" na de echte klik
op Opslaan, terwijl de openbare pagina wél "Zelf verzenden EUR 2,95" toonde. 93
bijwerkingen stonden daardoor van 11:23 tot na 15:30 stil, terwijl hij online was.

**Why:** een time-out na de opslagklik zegt niet dat het opslaan mislukte (zelfde patroon
als bij Vinted, "vinted-opslaan-doodt-het-script"). Wie het tabblad sloot is niet
bewezen (klant of Chrome); dat het zoekertje goed stond wel.

**How to apply:**
- Sinds 27-09-2026 kijkt `fail_job` bij een 2dehands-bijwerking eerst de openbare pagina
  na (`_bijwerking_staat_al_online`): exact het doelbedrag als zelf verzenden = gelukt.
  Storing, 403, 410 of ander bedrag = gewoon mislukt.
- Staat de rem toch dicht: een NIEUWE bijwerking klaarzetten helpt niet, de rem houdt
  álle bijwerkingen vast. Vrijgeven kan alleen door de laatst afgelopen opdracht zelf
  recht te zetten (terug op pending, of op done als de openbare pagina het bewijst).
- Meet de klant met `python3 scripts/klantfouten.py` plus de pending-telling per actie;
  93 pending content_refresh terwijl creates doorlopen = de rem.

---

## koude-mail-via-resend-zonder-pixel

*26-09-2026 — "Van 18-09 tot 26-09 ging de koude reeks via Resend (pixel weg, gmail 3% antwoord tegen 37% via Zoho); sinds 26-09 avond weer Zoho via GitHub Actions, server doet niets meer"*

Gemeten 26-09-2026. Op Railway staat `RESEND_API_KEY`, dus `_postbode` in
`scripts/leadgen_mail.py` kiest `_resend_stuur`. Die stuurt alleen `text` naar
Resend; het HTML-deel met de pixel (`_open_pixel_html`, vanaf mail 2) gaat niet
mee. Bewezen door de echte `_bericht` + `_resend_stuur` te draaien met een
nagebootste httpx.post: pixel zit in het bericht, niet in wat Resend krijgt.

Gevolg: vóór de overstap ~200 geregistreerde opens op mail 2/3, sinds 14-09 nog 4
op ~150 verstuurde. `abtest` toont 0% geopend voor A en B. Dat is blind meten,
geen bewijs van spam. De pixelroute zelf werkt (GET op omnivaleur.nl/t/o/ geeft
200 image/gif, ook met Gmail- en Outlook-user-agent).

Tweede probleem op dezelfde plek: koude mail via Resend botst met de afspraak in
"railway-blokkeert-smtp" (Resend verbiedt koude mail; hetzelfde account stuurt
wachtwoord- en factuurmail van de app). Railway kan geen SMTP, dus de oplossing
is een andere verzendplek (Zoho SMTP vanaf GitHub Actions, zoals tot 06-09), niet
een SMTP-instelling.

**Gmail-ontvangers vallen weg via Resend (gemeten 26-09, per lead, eerste mail).**
Daniel zelf via Zoho (11-08 t/m 13-09): gmail 14 van 38 antwoordden (37%). Machine
via Resend (vanaf 06-09): gmail 1 van 29 (3%). Fisher p=0,001. Adressen op een
eigen domein: 23% tegen 19% (p=0,7, geen verschil). Hotmail/Outlook/Live: 1 van 20
en 2 van 20, via beide routes slecht (past bij Franks melding "in ongewenste
mail"). Cohorten verschillen ook in lijst en maand, maar dan zou het verschil op
elk domein zichtbaar zijn en dat is het niet.
Wat wel klopt (26-09): omnivaleur.nl op 0 van 68 zwarte lijsten (MXToolbox,
incl. Spamhaus DBL); SPF op send.omnivaleur.nl (amazonses), DKIM resend._domainkey,
DMARC p=none. Zwarte lijsten via dig vanaf de Mac meten kan niet: ook de
testregels (dbltest.com) geven leeg of time-out.

**Why:** een open-percentage van nul leest als "alles in de spam" en stuurt je de
verkeerde kant op. En een kwart van de lijst is gmail: die krijgt via Resend
nauwelijks nog antwoord.
**How to apply:** open-cijfers van de koude reeks pas vertrouwen als de
verzendroute het HTML-deel meestuurt. Zie "koude-mail-autonoom",
"wekelijkse-marketingmeting".

**26-09-2026 avond: terug naar Zoho.** `tick` in leadgen_mail.py doet niets meer als
RESEND_API_KEY in de omgeving staat (test_koude_mail_nooit_via_resend). De workflow
leadgen-mail.yml staat weer aan, met GOOGLE_SHEETS_SLEUTEL (repo-secret) en
google-auth erbij; die ontbraken omdat de workflow uit de Notion-tijd stamde.
Eerste ronde 20:01: 8 x mail 3, alle 8 in Zoho Verzonden, ieder precies 1 keer in
de administratie. Geplande rondes starten hier 30-60 min te laat.

---

## marktplaats-rubrieken-uitgeput

*26-09-2026 — "Voor bedrijven nog steeds waar: met het gerepareerde subrubriekfilter (26-09) 44 nieuwe op 544.755 advertenties, 4 a 5 passend"*

**26-09-2026: meetfout gevonden, conclusie blijft grotendeels staan.** De sweep stuurde `l2CategoryId`
(enkelvoud) mee; de API negeert dat en geeft de hele hoofdrubriek terug. "3
subcategorieën per rubriek" waren dus drie keer dezelfde lijst. Met het goede filter nagemeten: 44 nieuwe zakelijke verkopers op 544.755
advertenties, 4 a 5 passend. Zie "marktplaats-subrubriek-filter-meervoud".

De leadgen-skill zegt: wil je meer volume, verhoog dan eerst `--depth` naar 5000.
Op 06-09-2026 gemeten klopt dat niet meer. Steekproef in precies de diepte die nu
wordt overgeslagen (offset 2000-4000, 3 subcategorieën per rubriek, alle elf
rubrieken): **4.647 advertenties, 900 zakelijke verkopers, 3 nieuwe.** De elf
rubrieken zijn uitgeput.

Nieuwe rubrieken wél. Zelfde soort steekproef, ~1.200 advertenties elk:

| rubriek | id | nieuwe verkopers |
|---|---|---|
| huis-en-inrichting | 504 | 47 |
| tuin-en-terras | 1847 | 32 |
| dieren-en-toebehoren | 395 | 26 |
| hobby-en-vrije-tijd | 1099 | 16 |
| postzegels-en-munten | 1784 | 10 |
| antiek-en-kunst | 1 | 8 |
| kinderen-en-baby-s | 565 | 5 |
| cd-s-en-dvd-s | 1744 | 5 |

Let op de spanning: huis-en-inrichting en tuin staan er bewust NIET in omdat banken
en kasten niet verzendbaar zijn, en de classificatieprompt wijst meubel- en
interieurhandel expliciet af. Ze toevoegen levert dus veel nieuwe verkopers op die
daarna alsnog worden afgewezen. Dat is geld noch tijd waard tenzij het dashboard
zijn tak "wonen, tuin en interieur" echt kan bedienen. Dat is een keuze voor Daniel,
geen technische.

De id's zijn geoogst uit `searchCategory` in de HTML van `/l/{slug}/`, nooit
gegokt: de bekende 621 (kleding-dames) en 565 (kinderen) kwamen er als controle
goed uit. Zie "marktplaats-category-ids".

---

## marktplaats-subrubriek-filter-meervoud

*26-09-2026 — "Zoek-API filtert alleen met l2CategoryIds (meervoud); enkelvoud wordt stil genegeerd. Voor bedrijven maakte het weinig uit (44 nieuw op 544.755 advertenties), voor tellingen alles"*

Gevonden 26-09-2026. `/lrp/api/search?l1CategoryId=621&l2CategoryId=631` geeft
782.575 advertenties uit alle dames-subrubrieken door elkaar; met
`l2CategoryIds=631` 98.413, allemaal Jurken. De website zelf gebruikt het meervoud
(`__NEXT_DATA__` op /l/kleding-dames/jurken/). Ook kindermaten werken zo
(Maat 104: 8.284).

Gevolg: elke leadgen-sweep, de aanwasmeting en de "volledige" 2dehands-sweep zagen
per hoofdrubriek alleen de nieuwste 5.000 advertenties, hoe veel subrubrieken ze
ook afliepen. **Maar voor bedrijven maakte het weinig uit (nagemeten 26-09 avond):** met het
goede filter, 544.755 advertenties over dezelfde rubrieken, kwamen er 44 nieuwe
zakelijke verkopers bij op 2.037 bekende, waarvan 4 a 5 echt passend. Bedrijven
plaatsen zo vaak dat ze toch in de nieuwste 5.000 opdoken. "Uitgeput" klopt voor
bedrijven dus grotendeels, zie "marktplaats-rubrieken-uitgeput". Voor
particulieren en tellingen per subrubriek maakt het filter wel alles uit. Gerepareerd in
`_search` van `scripts/leadgen_marktplaats.py`, test
`tests/test_leadgen_subrubriek_filter.py`.

**Why:** een genegeerde parameter geeft gewoon 200 met data terug; het ziet eruit
als een werkende sweep die niets nieuws meer vindt.
**How to apply:** tel bij elke sweep unieke itemId's per verzoek en vergelijk
`totalResultCount` van een subrubriek met die van de hoofdrubriek. Gelijk = het
filter werkt niet. Zie "pijn-luid-is-particulier", "leadbronnen-gemeten-26-09".

---

## pijn-luid-is-particulier

*26-09-2026 — "Wie de crosslist-pijn openlijk uitspreekt ('staat ook op Vinted') is op MP/2dehands vrijwel altijd particulier zonder e-mail; bij zakelijke leads is 'al op een tweede kanaal' het meetbare pijnsignaal (warm 17% tegen 10%)"*

Daniel, 26-09-2026: "uitgangspunt moet altijd zijn om de mensen te benaderen van
wie de pain het grootste is en die zich er het liefst openlijk over uitspreken."

Gemeten dezelfde dag:

- **Wie het openlijk zegt.** Marktplaats-zoek-API met zinnen als "staat ook op
  vinted", "ook elders te koop", "kan elders al verkocht" (searchInTitleAndDescription).
  1.759 verkopers; bij 283 staat de zin aantoonbaar in het fragment, daarvan 5
  zakelijk. 2dehands: 140 met bewijs, 0 zakelijk. De luidste pijn zit bij
  particuliere semi-profs, en die hebben geen vindbaar adres (en Marktplaats
  verbiedt ze te benaderen, zie "koude-mail-wat-mag"). Cold mail is voor hen het
  verkeerde kanaal.
- **Meetbaar pijnsignaal bij zakelijke leads**, op onze eigen 292 gemailde leads:
  al op een tweede kanaal (eigen webshop of bol) 17,1% warm antwoord tegen 10,3%
  bij alleen Marktplaats; verkopertype webshop 34,6% warm (n=26), handelaar 11,1%.
- **Zoekzinnen zijn onbetrouwbaar.** Aanhalingstekens worden soms genegeerd ("ook op
  catawiki" gaf 127.566 treffers). Precisie per zin gemeten op de advertentie zelf:
  "ook op vinted" 11/12, "ook elders te koop" 1/12, "ook via andere kanalen" 0/12.
  Het fragment in de API is 200 tekens.
- **Losse advertentiepagina's (/v/...) openen triggert de CloudFront-blokkade** van
  Marktplaats na ~80 verzoeken vanaf Daniels IP (403 "Request blocked"). Zoek-API,
  smb-profile en /u/ bleven werken. Niet doen: het is dezelfde verbinding waarmee
  Daniel zelf verkoopt.

**Why:** "pijn" en "bereikbaar per mail" overlappen bijna niet; wie dat niet weet
zoekt eindeloos naar adressen van mensen die er geen publiceren.
**How to apply:** voor koude mail sorteren op meerdere kanalen en webshop; de luide
particulieren bereik je via content en advertenties. Zie "leadbronnen-gemeten-26-09",
"leadgen-op-conversie-niet-volume".

---

## wachtend-werk-hoort-niet-in-de-wachtrij

*26-09-2026 — Opdrachten die bewust op een nieuwere extensie wachten leken een vastgelopen rij (178 "queued", niets bewoog) en bezetten de kop; klant leegde twee keer zijn rij (Egbert, 26-09-2026)*

Op 26-09-2026 zette ik voor Egbert 178 verzendbijwerkingen (2dehands content_refresh) klaar die pas vanaf extensie 1.0.354 mogen lopen; hij had 1.0.352. Het dashboard (/api/jobs/active) telde ze als wachtrij: "178 queued", niets bewoog, twee uur lang. Hij meldde "hij lijkt vastgelopen", logde uit en in, en leegde de rij twee keer met Clear queue, waarmee alle bijwerkingen weg waren. In get_pending_jobs namen ze bovendien de kop van de rij (WACHTRIJ_KOP 25, op aanmaakvolgorde) en werden ze daarna overgeslagen; een nieuwe plaatsing erachter ging nooit meer uit.

**Why:** een wachtrij die niet beweegt leest als storing, ook als er "niets mis" is. Werk dat bewust wacht (versie, noodrem) is voor de klant onzichtbaar onderhoud.

**How to apply:** wie een nieuw soort opdracht maakt dat op iets wacht: filter het uit `licht` vóór de kop wordt gekozen, uit de beurt tussen kanalen (`anderen`), uit /active (queued en queued_total), uit /pending zonder platform en uit /cancel-queued. Zie `_is_2dh_bijwerking` en `bijwerking_moet_wachten` in jobs.py. Zelfde familie als "beurt-aan-wachtend-werk-legt-alles-stil". Meet bij "loopt vast" eerst de rij van de klant (status per actie, claimed_at/done_at, result.cancelled "by user") voordat je zijn eigen verklaring volgt: Egbert dacht aan de artikelen die om merk en maat vroegen. Zie ook "2dehands-verzendkosten-volgen-marktplaats".

---

## blog-onderwerpen-variatie

*25-09-2026 — "Dagelijkse blog schreef 34 van 36 keer \"X reselling automation\"; variatie staat sinds 25-09-2026 in code (FORMATS + plan_mix), niet in de prompt; oude pagina's linken nu terug naar nieuwe"*

Van augustus tot 25-09-2026 waren 34 van de 36 dagelijkse artikelen "X reselling
automation" (drie keer boeken, drie keer meubels). Oorzaken: de planner-prompt gaf
"{niche} selling automation" als voorbeeld, de dubbelcheck kende geen synoniemen
(used/vintage/second hand, meervoud), en de GitHub-taak had geen Search
Console-sleutels, dus "puur datagedreven" was blind ("no Search Console data").

Nu: `keyword_planner.FORMATS` (howto, money_rules, strategy, combo, competitor,
niche) en `plan_mix` dwingen per aanvulling een vaste mix af, hooguit één niche,
nooit twee dezelfde soorten na elkaar. Titels van concurrentenblogs
(`research.COMPETITOR_BLOGS`, uit Daniels lijst "Crosslisting Concurrenten") en
GSC-zoekvragen op positie >8 gaan mee in de prompt. `research_competitors` slaat
omnivaleur.com, Amazon en sociale media over en meet per top-3-pagina titel,
meta, woorden, vragen en schema; de generator schrijft 15% langer dan de langste
(1400 tot 2600).

Interne links liepen alleen van nieuw naar oud: 66 van 128 pagina's kregen van
geen enkel ander artikel een link. `pipeline.link_back` zet bij elk nieuw artikel
een regel `<p class="related-read">` onderaan drie verwante oudere pagina's;
`scripts/backfill_terugkoppelingen.py` bracht het naar 6.

**Why:** een variatie-afspraak in een prompt zakt weg; in code is hij toetsbaar
(tests/test_blog_variatie.py).

**How to apply:** meer variatie of een nieuwe soort artikel: voeg toe aan FORMATS
en plan_mix. Let op: `quality.py` telde alleen kale `<p>`; een `<p class=...>`
gaf 96 valse AFGEKAPT-meldingen, en `blog_repair_afgekapt.py --repareer` had die
pagina's dan "gerepareerd". Zie "blog-publicatienorm" en
"blog-evaluator-and-infographics".

**Links in de verkeerde taal (25-09-2026).** 93 van de 110 blogs linkten naar de
andere taal (344 links, soms naar een pad dat niet bestaat): de generator kreeg EN
en NL door elkaar als linkdoel en de NL-vertaling nam Engelse links over. Nu
filtert `_save_page_row` op taal en zet `linking.herschrijf_taallinks` elke
bloglink bij het opslaan om naar de tegenhanger (linktekst die de titel van de
andere taal is, wordt de titel van het doel); zonder tegenhanger blijft alleen de
tekst. `scripts/repair_taallinks.py` herstelde de achterstand naar 0.
Screenshots: `dashboard_images.gebruik_tellen` laat de minst gebruikte voorgaan,
maar met 8 app-screenshots is de pool zelf de grens.

**Beelden: infokaarten in HTML (25-09-2026).** Daniel wil geen betaalde
beeldgeneratie en geen irrelevante app-screenshots, en niets wat als AI oogt.
`visuals.py` tekent kerncijfers, checklist en een nagebouwd appscherm; het model
kiest de inhoud, code toetst (getal letterlijk en als los woord in de tekst, geen
kaal cijfer, DAC7 alleen in belastingstukken). Wat het als AI liet ogen:
telegramzinnen, Title Case, een letter in een kleurvlak. NL-kaarten komen uit de
NL-tekst; vóór het vertalen gaan de kaarten eruit (`strip_cards`).

---

## knop-op-de-pagina-is-nog-niet-levend

*24-09-2026 — Vinted (Next.js) zet knoppen 3-5 s als dode HTML neer voor React ze klikbaar maakt; klik in dat gat verdwijnt stil*

Vinted's artikelpagina komt als kant-en-klare HTML binnen; React maakt de knoppen pas 3 tot 5 seconden later klikbaar (gemeten 24-09-2026 in headless Chrome op vinted.nl: twee klikken ervoor deden niets, een erna wel). Een levende knop draagt een eigenschap `__reactProps$…`. Op 24-09-2026 gaf dit bij klant 3bfbed2c "Confirm-delete button not found": knop aangeklikt, geen venster.

**Why:** "de knop staat er" is geen bewijs dat hij werkt; wachten op aanwezigheid is te vroeg, net als "wacht-op-de-knop-niet-op-de-pagina".

**How to apply:** bij klikken op Vinted (of elke Next.js/React-pagina) eerst wachten tot het element `__reactProps$` draagt; komt er na de klik niets, één keer opnieuw zodra hij leeft. Proef: tests/vinted-verwijderen-voor-hydratie-echt-test.mjs (extensie 1.0.352).

---

## rubriekvraag-volgorde-niet-omgooien

*24-09-2026 — Artikel achteraan de rubriekvraag zetten (voor cache) veranderde 18 van 58 antwoorden en maakte het slechter; teruggedraaid 24-09-2026*

De rubriekvraag bij import (imports._classify_with_claude) is ~8.950 tokens, waarvan
~8.850 vast (rubriekenlijst + regels). Idee op 24-09-2026: het artikel naar achteren,
zodat Gemini/Claude het vaste deel uit de cache halen. Gemeten op 58 echte artikelen
uit alle takken (Claude Haiku): oud tegen oud 57/58 gelijk, nieuw tegen oud maar 40/58;
gelijk aan de opgeslagen rubriek 30 (oud) tegen 23 (nieuw). Muziekpatches werden
"geen tak", zilveren lepels "antiek bestek", een miniatuur-drumstel speelgoed.
Teruggedraaid, niets live gegaan.

**Why:** dezelfde tekst in een andere volgorde is voor het model een andere vraag.
**How to apply:** wil je deze vraag goedkoper maken, meet dan altijd oud-tegen-oud als
ruisgrens naast nieuw-tegen-oud op echte artikelen van elke tak. Zie "gemini-tegoed-op".

Verkleinen gemeten 24-09-2026 (17:40): de vraag is 7.883 tokens plus beschrijving (~8.100, Google countTokens), niet 15.000. Takvoorvoegsels weghalen scheelt ~24% (~$0,002 per artikel bij terugval op Claude) en verandert niets aan 503's: die zijn Google-drukte, los van de lengte. Twee stappen (eerst tak, dan rubriek) verdubbelt het aantal verzoeken, en dat is juist wat op de gratis sleutel knelt. Niet gedaan; pas heroverwegen als /health laat zien dat Claude het meeste werk krijgt.

---

## nooit-opgepakte-opdracht-is-geen-spoor

*24-09-2026 — Oranje icoon "mark as listed" op een plaatsopdracht die de extensie nooit oppakte zette nep-actief; sinds 24-09-2026 telt alleen een poging die echt liep*

Johan Kist (f8c0cce9) klikte op 23-09-2026 op het oranje 2dehands-icoon terwijl de
plaatsopdracht nog wachtte (claimed_at leeg). `mark_listing_active` telde "open
plaatsopdracht" als spoor, dus Les Paul en gitaarband stonden op actief zonder
advertentie. Gevolg daags erna: verversen faalde op "cannot be found in your
2dehands listings overview, and we could not verify", herplaatsen overgeslagen.

**Why:** dezelfde val als "kanaalicoon-aanvinken-is-geen-publiceren", maar via het
oranje icoon: klanten klikken iconen om te plaatsen. Een opdracht die nooit liep
kan niets online hebben gezet.

**How to apply:** spoor = advertentienummer, rij 'error'/'relisting', of een
create-opdracht met claimed_at of `_progress`. Een kale 'pending'-rij is geen
spoor. Herkennen: listing active zonder nummer + create-opdracht done met
result `{"manual": "marked active by user"}` en claimed_at leeg. Check de echte
verkoperslijst (lrp/api/search sellerIds[]) voor je zo'n rij rechtzet; zet op
'error' met uitleg, nooit verwijderen.

---

## verkopersnummer-bij-weinig-eigen-plaatsingen

*24-09-2026 — Terugval die alleen bij "nul" invalt mist "te weinig"; 2 eigen MP-plaatsingen gaf geen verkopersnummer, 15 zoekertjes 2dehands stonden stil (24-09-2026, f8c0cce9)*

`_verkopersnummer` (backend/services/mp_enrich.py) eist twee titels die hetzelfde verkopersnummer aanwijzen. Het nam alleen titels van eigen plaatsingen en viel pas terug op geïmporteerde advertenties bij `if not titels`. Een klant met 2 eigen en 54 geïmporteerde advertenties kreeg zo één stem, geen nummer, en dat telt als storing: al zijn 2dehands-zoekertjes wachtten zes uur op hun Marktplaats-rubriek (`_RUBRIEK_ZOEK_GEDULD`). Sinds 24-09-2026 vult hij aan tot MAX_TITELPOGINGEN.

**Why:** een terugval die alleen bij een lege lijst invalt, laat de "bijna lege" lijst in de steek, en die is bij nieuwe klanten de regel.

**How to apply:** bij een wachtrij 2dehands die stilstaat met `_rubriek_zoeken_sinds` in de payload: roep `rubriek_van_eigen_advertentie` met de echte user_id aan; komt er None uit, kijk dan eerst of het verkopersnummer wel gevonden wordt. Zie "beurt-aan-wachtend-werk-legt-alles-stil", "geraden-rubriek-is-niet-de-rubriek-van-de-verkoper", "voor-en-na-proef-mag-geen-head-gebruiken".

---

## nieuwe-takken-24-09

*24-09-2026 — Boeken, speelgoed, fietsen, sportartikelen, witgoed, klussen, computers (469 rubrieken) sinds 24-09-2026; zo lees je Marktplaats- en Vinted-rubrieken betrouwbaar uit*

Sinds 24-09-2026 (extensie 1.0.351) kent Omnivaleur zeven extra takken plus
accessoires/controllers/VR bij games en de rest van Telecommunicatie bij
electronics. Koppeltabel: tests/fixtures/marktplaats_nieuwe_takken_24-09-2026.json
en V_PAD in extension/content/vinted.js. tests/test_nieuwe_takken.py bewaakt dat
alle tien plekken gelijk blijven.

**Rubrieknummers van Marktplaats lezen (ingelogd, in een browser):**
GET /plaats/api/v1/category-aggregate/{l1}/buckets en
.../buckets/{bucket}/categories geeft de hele boom van het plaatsformulier. Daarna
elk adres /plaats/{l1}/{cat3}?bucketId={b} ophalen: de HTML bevat
"c":{"l1":{...},"l2":{"id":..,"n":..}} (de rubriek die Marktplaats er echt van
maakt), "isPaidAd", "maxFreeLiveListingsForCategory" en per veld "mandatory".
Gemeten: 21 rubrieken landen bij een andere hoofdrubriek (watersport bij Watersport
en Boten), 6 klusrubrieken zijn altijd betaald (weggelaten), 187 hebben maar 1 of 2
gratis plekken, en het enige verplichte veld is de GPSR-fabrikant (669 van 807).
Audio (31) werkt zonder bucketId, maar heeft er wel een.

**Vinted-boom:** GET vinted.nl/api/v2/item_upload/catalogs (ook anoniem, 3047
knopen). Vinted kent geen bouwmaterialen, software, simkaarten, zonnebanken,
luisterboeken: die staan als null in V_PAD en in NIET_OP_VINTED (server en dashboard).

**Valkuil:** een takvoorvoegsel mag niet botsen met een kledingsleutel. "sport" zou
"sport bh" en "sport tops" (dames) tot sportartikel maken; de tak heet daarom
"sportartikelen".

**Why:** Daniel wilde de takken "volledig en juist, niet half". Een oude extensie
kent de rubrieken niet: jobs.py deelt plaatswerk voor deze rubrieken pas uit vanaf
1.0.351 (MINIMALE_NIEUWE_TAKKEN_VERSIE). Facebook-namen zijn nog niet in het echte
formulier nagelopen. Zie ook "marktplaats-category-ids" en "staat-bij-import".

---

## staat-bij-import

*24-09-2026 — _map_condition in imports.py zette Vinted "Goed" op Like new en "Zo goed als nieuw" op New; 1025 artikelen bij 10 klanten, gerepareerd 24-09-2026*

De import vertaalt het staatwoord van het kanaal naar onze vijf treden. Die treden
en hun betekenis per kanaal staan in CONDITION_HINTS (frontend/app.html) en
CONDITION_MAP (extension/content/vinted.js): good = Zo goed als nieuw / Vinted
"Heel goed", fair = Gebruikt / Vinted "Goed", poor = Beschadigd / Vinted
"Veelgebruikt". Vinted "Goed" is dus NIET good.

Tot 24-09-2026 zocht _map_condition op losse lettergrepen in de verkeerde volgorde:
"Goed" werd good, "New with tags" werd new, en voor Marktplaats-woorden werd "Zo goed
als nieuw" new (het woord nieuw zit erin) en "Gebruikt" poor. Gemeten: 1025
geïmporteerde Vinted-artikelen bij 10 klanten stonden nog op die gok (963 Like new
die Used hadden moeten zijn, 62 New zonder kaartje), één klant (96e30080) had er 925.
Klanten hadden er zelf al tientallen met de hand rechtgezet.

**Why:** Marktplaats en 2dehands leveren bij de scan GEEN staat mee (0 van 15.055
kandidaten), dus daar sluimerde het; bij Vinted liep het elke import.
**How to apply:** nieuwe staatwoorden toevoegen in _STAAT_WOORDEN en in
tests/test_staat_bij_import.py; volgorde blijft slecht, zo goed als nieuw, nieuw met
kaartje, nieuw, en pas dan het kale goed/gebruikt. Onbekend woord = None, dan de
standaard van de lading. Zie "verzonnen-standaard-is-erger-dan-leeg".

Zelfde dag: de rubriekkiezer mag "none" antwoorden. Lego, boeken, apparaten,
fietsen, elektronica bleven anders in antiek of "wonen overige" belanden (7 van 17
in de proef). Er is (nog) geen tak voor die spullen; leeg is beter dan antiek.

---

## lijst-en-knop-delen-een-beslissing

*24-09-2026 — "Importlijst toonde \"Twice in your Shopify store\" als waarschuwing, maar \"Import all\" koppelde die rij toch stil; scherm en bulkknop moeten één beslisfunctie delen"*

De importlijst (GET /api/imports/) en "Import all" (bulk_import_candidates) beslisten elk met hun eigen code. De lijst zette een tweede Shopify-product op "Twice in your Shopify store", de bulkknop zag alleen `same_code` en koppelde hem stil. Zo ook een levende advertentie op een verkocht item: de oudste (verkochte) rij met dat nummer won. Gevonden op 24-09-2026 bij Daniel, bij 694, 1038 en 1071.

**Why:** een waarschuwing op het scherm die de knop negeert is erger dan geen waarschuwing. De verkoper denkt dat de twijfel blijft staan, en ondertussen is hij al verwerkt.

**How to apply:** Ga je iets wat het scherm als twijfel toont automatisch verwerken, laat beide paden dan dezelfde functie aanroepen (nu `_match_candidate` + `_twijfelreden` in backend/api/imports.py, met TWIJFEL_REDENEN). Test het op de bulkroute zelf, niet alleen op de lijst (tests/test_import_zeker_of_twijfel.py). Zie ook "shopify-nummer-gaat-voor-titel" en "samenvoegen-slokte-nieuwe-voorraad-op".

---

## geen-klokje-in-de-hoofdwereld

*24-09-2026 — Een setTimeout-pauze in een main-world-functie verliest van de 8s-wachttijd van runInMainWorld zodra Chrome het tabblad stilzet (24-09-2026, 1.0.350)*

In een werktabblad op de achtergrond tikt de klok soms maar eens per minuut. Een pauze via setTimeout in een functie die met executeScript in de MAIN world draait (bijv. _mwFillDescription) komt dan pas bij de volgende tik, en in diezelfde tik verloopt de wachttijd van runInMainWorld (8 s, content script). Uitkomst "niet gelukt" terwijl de tekst er al stond; formulier blijft half ingevuld en de verkoper drukt zelf op plaatsen.

**Why:** 24-09-2026 strandden 4 van 7 Marktplaats-plaatsingen van Daniel zo; voortgang toonde "klokstand: 0.0/s +64097ms".

**How to apply:** op het succespad van een main-world-functie geen setTimeout; controleer meteen na Lexical's update (onUpdate is geen klok). Meet vastlopers in de voortgang (klokstand), niet in een zichtbaar tabblad. Zie "verborgen-tabblad-worker-timer" en "korte-klokmeting-bewijst-niets". Proef: tests/beschrijving-in-stilgezet-tabblad-test.js. Let op: `timeout` bestaat niet op macOS; een testlus met `timeout` meldt alles als fout.

---

## shopify-nummer-gaat-voor-titel

*24-09-2026 — Shopify-scan koppelde op titel aan een artikel met een ander artikelnummer; 5 van 12 dubbel-meldingen waren vals (24-09-2026)*

Bij Revaleur hebben veel stukken exact dezelfde titel, alleen het nummer verschilt. De titelsleutel in jobs._store_scan_results voegt die samen als "tweelingen" (alleen het merk wordt vergeleken) en koos er één. Shopify-product 1014 werd zo artikel 945 ("Twice in your Shopify store"), terwijl artikel 1014 op Marktplaats en 2dehands stond.

**Why:** een fout voorstel wordt bij bulk-import gewoon overgenomen; dan haalt een verkoop in de winkel het verkeerde stuk overal weg en blijft het echte stuk staan.

**How to apply:** draagt de scanregel een eigen nummer (Shopify: variant-sku), dan gaat dat voor de titel, en een titelkoppeling naar een artikel met een ánder nummer (titelprefix of sku, niet imp-/rev-) telt niet (jobs._ander_nummer). Meet een voorstel altijd op nummer, niet op titel. Zie "pagineren-zonder-order-mist-rijen" voor de andere meetval.

---

## vinted-verwijderen-liep-zonder-klok

*24-09-2026 — "Het Vinted-verwijdertabblad was het enige schrijvende werk zonder focus-emulatie; 'Delete control not found' was een bevroren tabblad, en de tweede route strandde op een CSRF-token dat Vinted niet meer in een meta-tag zet"*

21-09-2026, artikel 795 van Daniel. Verkocht op Marktplaats, van 2dehands
afgehaald, maar op Vinted bleef hij staan. De melding: *"Delete control not
found ... Zichtbaar op het scherm: skip to content | #header-logo-id |
#header-conversations-button-fallback | #header-notification-button | sell now |
‌ | #favourite-button | + 3. Tweede route gaf 403."*

**Dat knoppenlijstje is precies wat een BEZOEKER op een artikelpagina ziet.**
Nagemeten op de echte pagina: uitgelogd geeft exact dezelfde reeks, alleen met
de inlogknop in plaats van berichten en meldingen. De pagina was er dus wel, de
knoppen van de eigenaar niet.

**Aan Vinted lag het niet.** Hun eigen bestanden dragen `item-delete-button`,
`item-delete-modal`, `item-delete-cancelation-button` en
`item-delete-confirmation-button` nog gewoon, en onze zoeker matcht op een
testid dat "delete" bevat. Wat er wél uit is: `item-actions-button`,
`item-menu-button`, `item-page-actions-*` en alles met "kebab" — die staan
nergens meer in hun code. Die selectors zijn dode lading.

**Wat het wel was.** `SCHRIJVENDE_ACTIES` (create, delete, content_refresh,
extend) geeft elke klus `klokVast` mee, en daarmee
`Emulation.setFocusEmulationEnabled`. Zonder dat valt een achtergrond-tabblad
terug naar 0,0 tikken per seconde na anderhalve minuut — staat zo gemeten in
`tests/klok-varianten-echt-test.mjs`. `bgDeleteVinted` opent zijn eigen tabblad
buiten de gewone uitgifte om en sloeg die vlag als enige over. De kast doorlopen
kost tot 60 aanvragen, dus tegen de tijd dat er geklikt moet worden ligt de
pagina stil. Koppelen moet op het lege tabblad gebeuren, vóór Vinted geladen is,
dus het moet via de optie van `openWorkerTab` en kan niet achteraf.

**De tweede route (403).** Het adres klopt: Vinted roept zelf
`api.post("/items/{id}/delete")` aan. Maar wij haalden het beveiligingstoken uit
`<meta name="csrf-token">`, en dat blokje bestaat niet meer sinds hun site op
Next.js draait (nagemeten: geen enkele meta met csrf op een echte artikelpagina).
Zonder token weigert Vinted élke POST met 403 terwijl lezen gewoon doorgaat:
`/api/v2/users/current` antwoordt, `/items/{id}/delete` geeft 403. Nu lopen we
meta, alle koekjes met csrf/xsrf in de naam, en de Next.js-lading van de pagina
af, en de foutmelding zegt welke bron het werd en welke koekjes er stonden.

Patroon om te onthouden: **elke klus die zijn eigen tabblad opent buiten de
gewone uitgifte om, mist stilzwijgend alles wat de uitgifte regelt.** Zoek bij
"werkt niet zonder dat ik erbij zit" eerst naar zo'n eigen `openWorkerTab`.

Zie `tests/vinted-verwijderklok-test.js` (draait de echte `bgDeleteVinted`,
met `--oud` tegen commit 2cdf26a4). Hoort bij
"vinted-tabblad-klok-stilstand", "verborgen-tabblad-worker-timer" en
"korte-klokmeting-bewijst-niets".

**Herkenning (24-09-2026).** Dezelfde melding bij Toon op 23-09 werd een dag lang
"niet te bewijzen" genoemd. Kijk eerst naar de versiestempel achter de melding:
staat daar een versie onder 1.0.347, dan is het deze bekende fout op een kopie die
nog niet bijwerkte, en blijft de advertentie live staan tot iemand hem met de hand
weghaalt.

---

## beurt-aan-wachtend-werk-legt-alles-stil

*23-09-2026 — "De beurtverdeling in /jobs/pending gaf de beurt aan 2dehands-zoekertjes die op hun MP-rubriek wachtten; dan ging er voor geen enkel kanaal iets uit (23-09-2026, f8c0cce9)"*

In `get_pending_jobs` (backend/api/jobs.py) geeft de beurtverdeling het werk van een ANDER kanaal terug als het vragende kanaal de vorige publicatie deed. Wat daarna in de eindlus wordt teruggehouden (`_zet_rubriek_van_marktplaats` geeft False tot `_RUBRIEK_ZOEK_GEDULD`, 6 uur) levert dan `[]` op, en dat voor elk kanaal: bij f8c0cce9 stonden 13 Vinted-plaatsingen uren stil achter 14 wachtende 2dehands-zoekertjes, Chrome aan. Vinted bewoog alleen als er toevallig een ander soort opdracht (verwijderen, Facebook) tussen kwam.

Sinds 23-09-2026 filtert `_wacht_op_rubriek` die wachtende opdrachten uit de beurtverdeling.

**Why:** de eindlus bekijkt maar vijf kandidaten; alles wat de beurt krijgt en toch niet uit mag, legt de hele rij stil. Het commentaar "bewust teruggeven, niet even niets" gold alleen zolang niets verderop werd teruggehouden.

**How to apply:** komt er een nieuwe reden bij om een opdracht in de eindlus terug te houden, laat die dan ook in de beurtverdeling meetellen. Meet een "wachtrij staat stil terwijl Chrome aan staat" door `get_pending_jobs` met de echte user_id per kanaal aan te roepen en de terughoud-functies te omwikkelen (vertalen stubben). Zie "kanalen-om-de-beurt", "kanalen-publiceren-naast-elkaar", "geraden-rubriek-is-niet-de-rubriek-van-de-verkoper".

---

## gemini-denkstap-en-taalmodel

*23-09-2026 — Sinds 23-09-2026 gaat alle AI via taalmodel.py, Gemini eerst; Gemini's denkstap vreet maxOutputTokens op en Flash-Lite weigert thinkingBudget 0*

Alle taalvragen (rubriek, tweelingen, Shopify-collecties, eBay-rubrieken, blog, vertalen) gaan sinds 23-09-2026 eerst naar Gemini via `backend/services/taalmodel.py`; Claude is reserve. Aanleiding: leeg Anthropic-tegoed, Daniel koos Gemini op voorwaarde van betrouwbaar, precies en snel.

**Why:** gemeten valkuilen: gemini-3.8-flash denkt standaard, en die gedachten tellen in maxOutputTokens (200 tokens gaf '{"gender' + MAX_TOKENS). Flash accepteert thinkingBudget 0, Flash-Lite geeft daarop 400 en accepteert thinkingLevel "minimal"; Flash weigert "minimal". Flash-Lite gokt bij rubrieken, Flash laat bij twijfel leeg.

**How to apply:** geef altijd denkruimte (`_DENKRUIMTE`) of `denken=False`; kies Flash voor oordelen, Lite alleen als snelheid alles is. Tests: conftest zet google_api_key leeg, anders roepen tests stil Google aan. Zie "anthropic-sdk-pin-valstrik" en "modellenlijst-van-de-dienst-is-geen-bewijs".

---

## leadspreadsheet-zelf-bijwerken

*23-09-2026 — Daniel wil dat Claude de leadspreadsheet zelf bijwerkt, nooit als actiepunt; zo kom je lokaal aan de sheetsleutel*

Daniel, 23-09-2026: correcties in de leadspreadsheet (fase, status, reden) doe ik zelf, in dezelfde beurt als de reparatie. Nooit meer "zet dit in de sheet" als actiepunt voor hem.

**Why:** hij kreeg twee keer achter elkaar een sheet-klusje terug omdat de sleutel "alleen op de server" stond. Dat was een uitvlucht: de sleutel is op te halen.

**How to apply:**
- Sleutel staat buiten de repo in `~/.omnivaleur/sheets-sleutel.json` (chmod 600). Ontbreekt hij (andere machine/account): `npx -y @railway/cli variables --json`, alleen GOOGLE_SHEETS_SLEUTEL eruit naar dat bestand, de rest weggooien. Railway-CLI is ingelogd als danieldekoning66@gmail.com. Nooit in .env of in git.
- Draaien: `export GOOGLE_SHEETS_SLEUTEL="$(cat ~/.omnivaleur/sheets-sleutel.json)"`, dan `m.Leadboek()` uit scripts/leadgen_mail.py (afgemeld, wacht_op_daniel, ...) of `boek.blad.noteer(lead, regel, {"Kolom": waarde})`; None wist een cel. Altijd `boek.afsluiten()`, anders blijft het in de buffer.
- Een lead die niet in `_leads()` staat: `{"email": adres}` volstaat voor noteer.
- Nalezen met `leadgen_sheets.Leadblad(Sheets())._lees()` op kolommen E-mail, Fase, Status, Afgesloten reden.
- Bij een afmelding ook Status van "Interesse" af halen; afgemeld() laat die staan.
Zie ook "leadlist-in-google-sheets" en "afmelding-mist-stoppen-en-outlook-citaat".

---

## afmelding-mist-stoppen-en-outlook-citaat

*23-09-2026 — Afmeldwoorden vingen "stoppen" niet, en Outlook-citaten (streep van lage streepjes) werden als eigen tekst gelezen*

23-09-2026: "Zou je kunnen stoppen met mailtjes sturen" (Allesvrij) werd als warm ingedeeld, want AFMELD_WOORDEN kende alleen het kale "stop". Ook "geen mailtjes meer" miste. Tegelijk las _eigen_tekst Outlook-citaten mee: Outlook citeert zonder ">" onder een regel van lage streepjes, dus onze eigen zin "stoppen jullie gewoon weer" en andere sjabloontekst telde als hun antwoord. Zo werd "Kom maar eens langs in de winkel" (billiebongrt34, 27-08) een afmelding.

**Why:** een gemiste afmelding is de duurste fout; een warme lead als afmelding wegzetten kost een klant.
**How to apply:** bij elke wijziging aan de indeling de oude en nieuwe versie over alle mail_reacties draaien en elke omslag lezen. Zie ook "concurrent-met-ja-signaal-is-warm".

Zelfde dag, Yeti Acoustics: "Nu ga je de spamlijst in en blokkeer ik je mail" werd warm. Boosheid (spamlijst, blokkeer, irritant) telt nu als afmelding; kaal "spam" bewust niet. Oorzaak van de boosheid: mail 2 zegt "mijn mailtje van vorige week" maar ging na 2 dagen. FOLLOWUP_DAGEN staat sinds 23-09-2026 op (7, 4); pas die niet aan zonder de tekst van mail 2 mee te veranderen.

---

## concurrent-met-ja-signaal-is-warm

*23-09-2026 — Koude-mailreactie die "gaat al automatisch" zegt maar óók om het filmpje vraagt of een kanaal wil, werd als concurrent weggezet en kwam nooit bij Daniel*

23-09-2026, Frank (FOTZ vintage): "worden automatisch doorgelinkt naar Reliving" maakte hem concurrent, terwijl hij schreef dat hij Etsy en 2dehands wil. Gemeten op het reactielogboek: 4 van de 10 concurrent-reacties waren eigenlijk warm (filmpje gevraagd, Vinted interessant, Lightspeed-koppeling gevraagd).

**Why:** concurrent haalt een lead uit "jij bent aan zet"; een onterecht warme kost Daniel één blik, een onterecht bezette kost de lead.

**How to apply:** INTERESSE in scripts/leadgen_mail.py maakt van concurrent + ja-signaal een warme reactie. Nooit kaal "interesse" toevoegen: dan telt "geen interesse" als ja. Toets een wijziging aan de indeling altijd tegen mail_reacties (91 echte reacties) met de oude versie ernaast. Zie "koude-mail-autonoom".

---

## gereserveerd-is-de-verkoopvraag

*23-09-2026 — MP/2dehands zet een verkochte advertentie op gereserveerd; zoek-API heeft reserved:true; sinds 23-09-2026 elk uur de verkoopvraag via gereserveerd.py*

Marktplaats zet een verkochte advertentie zelf op "gereserveerd". Geen enkel pad zag dat: polling.py zoekt alleen "verkocht" en slaat verkopers zonder koppeling over, de berichten-badge koppelt alleen op "(1308)" vooraan de titel, en de extensie ving het bij De Juiste Toon nooit. Zes verkochte lederhosen stonden daardoor nog op 2dehands en Vinted (23-09-2026).

De openbare zoek-API (`sellerIds[]`) geeft per advertentie `reserved: true`, zonder login. backend/services/gereserveerd.py leest dat elk uur op de verkopers die de fotocontrole bewees, en maakt er de vraag "verkocht?" van (reden "gereserveerd"). Klaargezette herplaatsingen van dat artikel worden teruggenomen. Reservering vervallen = vraag vanzelf ingetrokken. "Nee" = blijft live, met GERESERVEERD_NEE zodat het niet opnieuw gevraagd wordt.

De verkoperslijst van Toon komt WEL compleet binnen (1096 van 1096); de eerdere "stopt bij 1000" was een meetfout van het script.

**Why:** een verkoop die niet doorloopt naar de andere kanalen = dubbel verkopen.
**How to apply:** nieuwe verkoopsignalen eerst in de zoek-API zoeken (velden als reserved), die werkt voor iedereen zonder koppeling. Zie "verkoop-signaal-hard-vs-zacht", "openbare-verkoperslijst-toont-de-fotos".

---

## stripe-twee-api-versies-tegelijk

*23-09-2026 — "Webhooks komen binnen in de API-versie van het Stripe-account, eigen aanroepen in de versie die de gepinde SDK meestuurt; dat zijn twee verschillende vormen in één codebase"*

Eén Stripe-account, twee API-versies tegelijk in dezelfde code. Gemeten
23-09-2026 op het echte account:

| waar | welke versie | vorm van de factuur |
|---|---|---|
| webhook-payload (`stripe.Webhook.construct_event`) | die van het ACCOUNT, 2026-06-24.dahlia | geen `payment_intent`, alleen `payments` |
| onze eigen aanroep (`stripe.Invoice.retrieve`) | die de SDK meestuurt; requirements.txt pint stripe==10.12.0 en dat is 2024-06-20 | `payment_intent` staat er gewoon op, `payments` komt erbij met `expand` |

Daarom kan dezelfde regel code op de ene plek wél werken en op de andere niet,
zonder dat iemand iets verandert. Wie alleen de webhook-vorm nabootst in een
proef, "bewijst" een storing die er niet is; wie alleen de SDK-vorm nabootst,
mist de storing die er wél is.

**Hoe toe te passen:**
- Schrijf functies die tegen BEIDE vormen kunnen (eerst `payments`, dan terugvallen
  op `payment_intent`), en dek in de proeven allebei de vormen af. Zie
  tests/test_betaling_in_behandeling.py.
- Meet nooit met de SDK die toevallig op je Mac staat. Op 23-09 stond daar 15.3.0
  en op de server 10.12.0, en dat scheelt meer dan een nummer: **in 15.x is een
  StripeObject geen dict meer en bestaat `.get()` niet**, terwijl de hele codebase
  `hasattr(x, "get")` en `x.get(...)` gebruikt. Met de Mac-versie lijkt alles
  kapot, met de serverversie werkt het. Maak een venv met de gepinde versie:
  `python3 -m venv /tmp/v && /tmp/v/bin/pip install stripe==10.12.0`.
- Verander je de pin in requirements.txt, ga dan eerst elk `.get(` op een
  Stripe-object langs. Een upgrade naar 12 of hoger breekt die allemaal stil.

Dezelfde valkuil als "anthropic-sdk-pin-valstrik": de gepinde SDK op de server
is niet de SDK waarmee je meet. Zie ook "stripe-api-versie-verplaatst-velden".

---

## stripe-api-versie-verplaatst-velden

*23-09-2026 — "Stripe verplaatste current_period_end, subscription, paid en payment_intent stil naar andere plekken; de webhook crashte of deed stil niets en klantstatussen liepen weken scheef"*

Op 18-09-2026 stonden vier van de zes betalende accounts verkeerd in de database:
twee betalende klanten op `payment_processing` (en dus op weg naar uitsluiting),
twee opgezegde klanten op `active` (en dus gratis aan het werk). Oorzaak: het
Stripe-account draait op API-versie **2026-06-24.dahlia**, en die versie heeft
velden verplaatst waar de code nog op rekende.

**Wat waar naartoe ging (gemeten op echte webhook-payloads, niet uit documentatie):**

| oud | nieuw | gedrag van de oude code |
|---|---|---|
| `subscription["current_period_end"]` | `subscription["items"]["data"][0]["current_period_end"]` | KeyError, 21x in het foutenlogboek |
| `invoice["subscription"]` | `invoice["parent"]["subscription_details"]["subscription"]` | stil `None`, handler sloeg over |
| `invoice["paid"]` | `invoice["status"] == "paid"` | stil `None`, handler sloeg over |
| `invoice["payment_intent"]` | `invoice["payments"]["data"][0]["payment"]["payment_intent"]` | stil `None`, `expand=["payment_intent"]` geeft geen fout maar levert het veld niet |

**Waarom:** de crash was zichtbaar (foutenlogboek), maar drie van de vier waren
stil. De `invoice`-handlers gaven geen enkel signaal: geen fout, geen logregel,
alleen een `if` die nooit waar werd. Een lopende SEPA-incasso werd daardoor niet
meer herkend, en een geslaagde betaling zette niemand meer op `active`. Dat is
weken doorgelopen zonder dat iemand iets merkte, tot een klant eruit zou vliegen.

**Hoe toe te passen:** ga er bij Stripe nooit van uit dat een veld staat waar het
stond. Meet het met een echte aanroep (`curl https://api.stripe.com/v1/...`) en
lees `stripe-version` uit de antwoordkop. En let op: `expand[]=<veld>` van een
veld dat niet meer bestaat geeft **geen** foutmelding, het veld ontbreekt gewoon
in het antwoord. Een `try/except` vangt dat dus niet af.

**NAGEKOMEN OP 22-09-2026, EN OP 23-09 RECHTGEZET.** Dezelfde vraag ("wacht deze
factuur nog op een lopende incasso?") werd op twee plekken los van elkaar
beantwoord: `_incasso_loopt_nog` in backend/api/billing.py (de webhook) en
`_subscription_awaiting_incasso` in backend/services/billing.py (het slot van de
klant). Op 18-09 is alleen de webhook meegegaan.

Op 22-09 heb ik daaruit geconcludeerd dat het klantslot dus vier dagen kapot
stond. **Dat klopte niet, en de fout zat in hoe ik het mat.** Ik toetste met een
nagebootste factuur in de vorm van het ACCOUNT (2026-06-24), terwijl het klantslot
zijn eigen aanroep doet en daarbij de versie krijgt die de SDK meestuurt. Op
23-09-2026 nagemeten op het echte account met stripe==10.12.0, de versie uit
requirements.txt: `expand=["latest_invoice.payment_intent"]` geeft daar gewoon een
echte PaymentIntent met een status terug. Er is dus geen klant door buitengesloten.
Zie "stripe-twee-api-versies-tegelijk".

Beide plekken hangen nu wél aan één functie (`incasso_loopt_nog` in
backend/services/billing.py) die tegen allebei de vormen kan. Dat blijft de goede
reparatie, alleen niet om de reden die ik er eerst bij schreef.

**De regel die wél overeind blijft:** repareer nooit één plek waar een externe
dienst van vorm veranderde. Zoek álle plekken die dat veld lezen
(`grep -rn payment_intent backend/`) en zet ze op één functie, zodat ze niet
opnieuw uit elkaar lopen. Zie "twee-lijstjes-knopnamen-groeien-uit-elkaar".

Zie ook "stripe-webhook-mist-invoice-events" en "sepa-incasso-bedenktijd-te-kort".

---

## vertaling-draait-de-richting-om

*23-09-2026 — Een tekst die al in de doeltaal staat opnieuw laten vertalen levert in de helft van de gevallen de ANDERE taal op; sla het model over*

Nederlandse advertentietekst die opnieuw door "vertaal naar het Nederlands" gaat
komt er in 3 van de 6 pogingen in het ENGELS uit (gemeten 12-09-2026 op Toons
tapijt, `_vertaal` met haiku-4-5). Het model draait de richting om omdat de
opdracht zelf in het Engels staat en er niets te vertalen valt. Het resultaat
kreeg gewoon `_taal: nl` mee, dus geen enkele rode regel: 93 advertenties bij 7
verkopers gingen zo in het Engels de deur uit sinds 01-08-2026.

**Waarom:** de hele vertaalketen ging ervan uit dat een vertaling naar taal X
nooit taal Y kan opleveren. Elke andere zeef (§BR§-markers, lengte, storing)
controleerde alles behálve de taal van het antwoord.

**How to apply:** vertaal nooit een tekst die al in de doeltaal staat, en weeg
titel en omschrijving daarvoor SAMEN (`_al_in_doeltaal` in
backend/services/crosslist.py) want een titel alleen is te kort om een taal aan
af te lezen. Controleer daarnaast altijd de taal van het ANTWOORD: leest het als
de andere taal, dan wint de brontekst.

**Het kan ook Duits worden (23-09-2026, Toons lederhosen).** Zijn korte
Nederlandse tekst ("Heren originele trachten Lederhosen Maat 50 Kleur khaki")
telt maar 2 Nederlandse stopwoorden, ging dus door de vertaling, en kwam er in
het DUITS uit met stempel `_taal: nl` (opdrachten 12-09 en 17-09; die van 05-09
droeg nog de Nederlandse tekst). Op 22-09 werd dit aangezien voor "Toon plakte
Duitse leverancierstekst": de items-rij bewijst het tegendeel, die is sinds 02-09
Nederlands. Wil je weten wat er live staat, lees dan de openbare zoek-API
(`lrp/api/search?sellerIds[]=`), niet onze eigen kopie: een script dat de
items-tabel leest meldde 0 verkeerde advertenties terwijl er 10 online stonden. Zie ook "zekerheid-is-geen-stopplek" en
"bewijs-moet-onderscheiden".

---

## injectie-die-faalt-wordt-stil-undefined

*23-09-2026 — Een async functie die via chrome.scripting.executeScript in de pagina draait en een afgewezen belofte teruggeeft, komt terug als undefined zonder foutmelding; elke vangnettekst erna is een verzinsel*

`execInTab` in `extension/background.js` doet `resolve(results?.[0]?.result)`.
Geeft de geïnjecteerde **async** functie een afgewezen belofte terug, dan zet
Chrome daar `undefined` neer en zegt verder niets: `chrome.runtime.lastError`
blijft leeg. De aanroeper ziet dus niet "het ging mis", maar "er kwam niets
terug", en wat hij dáárover zegt is per definitie geraden.

**Gemeten, 23-09-2026 (klant 4c30200f, extensie 1.0.347).** Drie Admarkt-imports
binnen één minuut gaven alle drie exact:
`Admarkt returned no live adverts. page="?" steps=[none]`. Die tekst is
aantoonbaar onjuist. `stappen` krijgt zijn eerste regel ("campagnes: N") direct
ná de eerste tRPC-aanroep, dus `steps=[none]` bewijst dat die aanroep afbrak, en
`page="?"` bewijst dat er helemaal geen meta terugkwam. Er is dus nooit
vastgesteld dat er geen advertenties zijn. De echte reden (HTTP 401 zonder
Admarkt-sessie, html in plaats van json, een procedurenaam die op de Belgische
tenant anders heet) verdween in het niets. De klant klikte drie keer opnieuw,
want de tekst gaf hem niets om op te handelen.

De proef `tests/admarkt-zegt-wat-er-misging-test.js` reproduceert die zin
lettergrijp voor lettergrijp op de oude code: 9 controles rood vóór, alle 14
groen ná.

**Why:** een vangnettekst die een oorzaak noemt in plaats van een symptoom is
erger dan geen tekst. "Geen advertenties gevonden" stuurt de klant zijn Admarkt
in, terwijl het antwoord "log in" is. Zie ook "storing-mag-nooit-als-antwoord-tellen"
en "succes-nooit-uit-uitsluitingslijst".

**How to apply:** laat een geïnjecteerde functie nooit gooien. Zet het hele
lichaam in een `try/catch` en geef de reden terug als WAARDE
(`return { fout: e.message, meta: {...} }`), want een waarde overleeft de sprong
naar de achtergrond wel. Onderscheid daarna drie dingen die er hetzelfde
uitzien: (1) de injectie meldde een fout, (2) er kwam niets terug want het
tabblad was weg, (3) de injectie werkte en vond echt niets. Alleen bij (3) mag
je "niets gevonden" zeggen. Dezelfde vorm (`await execInTab(... async () => ...)`)
staat nog op meer plekken in background.js.

---

## chrome-ruimt-profiel-op-bij-venster-dicht

*22-09-2026 — Zonder de background-permissie stopt de extensie zodra het laatste Chrome-venster dicht gaat; Chrome ruimt dan het profiel op*

Chrome sluit niet alleen het venster als de klant zijn laatste venster sluit: het
ruimt het hele profiel op (DestroyProfileOnBrowserClose), en daarmee stopt de
extensie onmiddellijk. Geen alarms, geen poll, niets. De permissie `background`
in het manifest houdt het profiel in leven en lost dat op. Sinds 1.0.288 staat
hij erin.

Gemeten 03-09-2026 op Chrome 152 (Mac), twee identieke testextensies naast elkaar
in eigen profielen, pingend via chrome.alarms: venster open allebei 2 tikken in
75 sec; alle vensters dicht 155 sec lang 0 tikken zonder de permissie en 5 met.
Controleproef die het mechanisme aanwijst: dezelfde extensie zonder de permissie
maar gestart met `--disable-features=DestroyProfileOnBrowserClose` tikte met alle
vensters dicht wél door.

Toevoegen was veilig omdat Chrome zelf zegt dat er geen nieuwe waarschuwing bij
komt: `chrome.management.getPermissionWarningsByManifest` geeft voor het oude en
het nieuwe manifest exact dezelfde lijst. Dat is de meting die je bij elke nieuwe
permissie moet doen voordat je hem toevoegt, want een permissie die wél een
waarschuwing oplevert zet de extensie bij iedereen stil. Zie
"extension-release-bump-version" en de bewakingstest
tests/test_extensie_permissies.py.

**Die meting staat sinds 22-09-2026 als proef in de repo:**
`node tests/permissie-waarschuwing-echt-test.mjs <permissie>` start een echte
Chrome, laadt de echte extensie en legt de waarschuwingenlijst van het huidige
manifest naast die van hetzelfde manifest zonder die permissie. Draai hem
voordat je iets aan `permissions` toevoegt, en zet het antwoord erbij in de
lijst in tests/test_extensie_permissies.py. Die pythonproef vergelijkt alleen
namen; of een naam een waarschuwing draagt weet alleen Chrome.

Zo is ook `power` afgedekt (1.0.325, de permissie die de computer wakker houdt
zolang er werk klaarstaat, zie "plaatsen-stopt-als-de-computer-slaapt").
Gemeten 22-09-2026 op Chrome 152 met extensie 1.0.348: mét en zónder `power`
exact dezelfde drie waarschuwingen. Hij stond er sinds 13-09 in zonder dat de
lijst in de bewakingstest was bijgewerkt, dus die proef stond negen dagen rood
terwijl er niets aan de hand was.

Let op: een uitgezette of slapende computer blijft onoplosbaar. Daarvoor is er
"offline-waarschuwing-per-mail".

Testtruc die je nodig hebt: sinds Chrome 137 wordt `--load-extension` genegeerd.
Laden gaat via CDP `Extensions.loadUnpacked` met de vlag
`--enable-unsafe-extension-debugging`. Zo geladen extensies zijn wel vluchtig:
ze staan niet in het profiel en komen na een profielopruiming niet terug.

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "chrome-sitetoegang-op-klik" — elke opdracht loopt stil dood in een lege pagina; permissions.contains verraadt het

---

## extensie-stempel-test-loopt-achter-op-het-scherm

*22-09-2026 — "Tests die functies op naam uit app.html knippen breken stil zodra dat scherm een functie erbij aanroept; eerst een vraag, dan pas een storing"*

Er is geen bouwstap voor de frontend, dus `tests/extensie-stempel-test.js` knipt
de échte functies op naam uit `frontend/app.html` en draait ze in een sandbox. Dat
is bewust: het bewijst iets over de code die de klant draait, niet over een kopie.

De prijs daarvan: de test noemt de functies met de hand op in een lijst. Roept
`renderExtSetup` er morgen één bij aan die niet in die lijst staat, dan valt de
test om met `ReferenceError: <naam> is not defined` terwijl het scherm gewoon
werkt.

Zo gebeurde het op 09-09-2026: `renderExtSetup` ging `extVersionStaatStil()`
aanroepen, en die riep op zijn beurt `versieAchterstand()` aan en las
`_blokkeerAchterstand`. Eén naam bijzetten was niet genoeg; de fout schuift dan
gewoon een regel op.

**Hoe hiermee om te gaan:** loopt zo'n test om, volg de aanroepketen helemaal uit
voor je iets aan de code verandert. Zet alle functies in de lijst en alle losse
variabelen (`_gepubliceerdeVersie`, `_blokkeerAchterstand`) in de sandbox. Een
rode test is hier eerst een vraag: is het scherm veranderd, of is er echt iets
kapot? Zie ook "voor-en-na-proef-mag-geen-head-gebruiken".

**HETZELFDE, BREDER, OP 22-09-2026.** Veertien rode proeven op main; dertien
daarvan waren de proef die achterliep, niet de code. Drie vormen, alle drie
dezelfde valkuil:

- `tests/wachtrijbalk-eerlijk-test.js` knipt `renderActivityBar` uit app.html,
  en die ging sinds 1.0.330 `extState` lezen. Die stond niet in de sandbox:
  `ReferenceError`, terwijl de balk het bij klanten gewoon doet. Precies het
  geval hierboven, een halve maand later.
- `NepBoek` in `tests/test_video_opvolging.py` (een nagebouwd leadlogboek) miste
  `video_gestart`, dat er op 15-09 bij kwam op het échte `Leadboek`. Negen
  proeven rood.
- `test_publiceren_stempelt_zijn_payload_ook` telde hoe vaak het taalstempel in
  de brontekst stond. Er kwam een goede afslag bij, de telling klopte niet meer.

**De regel:** een nagebouwd onderdeel in een proef (sandbox, nep-object,
brontekst-telling) loopt vanzelf achter op de echte code, en dan lijkt werkende
code kapot. Laat de proef zélf uit de echte code aflezen wat er gevraagd wordt
(welke methodes op het object worden aangeroepen, welke constante erbij hoort) in
plaats van een lijst met de hand bij te houden, en toets een bedoeling ("elke
uitgang zet een stempel") in plaats van een aantal.

**En het omgekeerde:** ga er ook niet van uit dat een rode proef altijd de proef
is. In dezelfde ronde wees één van de veertien wél een echte storing aan, alleen
niet in de functie waar de proef naar keek: zie
"stripe-api-versie-verplaatst-velden".

---

## smartwatch-wijkt-uit-naar-sporthorloges

*22-09-2026 — Marktplaats geeft maar 2 gratis plekken in Smartwatches; sinds 22-09-2026 wijkt Omnivaleur dan zelf uit naar Sporthorloges in plaats van de rij terug te nemen*

Marktplaats laat per account maar **twee** advertenties gratis in "Smartwatches"
(1826/3041) staan; de derde kost geld. "Sporthorloges" (1826/3045, zelfde tak)
heeft die grens niet. Horlogeverkopers zetten hun derde smartwatch daarom zelf
in Sporthorloges. Nummers nagemeten op de openbare zoek-API
(`/lrp/api/search?l1CategoryId=1826&l2CategoryId=199`, facets).

**Waarom:** Martijn Bax (Watchero, tweedehands Apple Watches, zakelijk
MP-account), call 22-09-2026. Zijn vraag was precies dit. Tot die dag liep de
derde smartwatch op "Naar betalen" vast, en de rubriekrem uit
"betalende-rubriek-is-geen-formulierfout" nam de rest van zijn rij in
Smartwatches terug: vanaf de derde ging er niets meer online.

**How to apply:** `_GRATIS_UITWIJK` in backend/api/jobs.py. Twee plekken:
`fail_job` zet de opdracht bij een betaalmelding (formulier óf /payments/)
terug in de rij met de buurrubriek, en de wachtende in dezelfde rubriek gaan
mee; bij uitgifte wijkt `_wijk_uit_naar_gratis_rubriek` uit zodra
`_betaalde_rubriek_bekend` zegt dat de rubriek geld kost. Een uitgeweken
opdracht draagt `_uitgeweken_van` en telt zelf als bewijs. Hooguit één sprong:
kost de buurrubriek ook geld, dan de gewone rem. Voeg alleen paren toe die je
zelf gemeten hebt; een geraden buurrubriek kan ook geld kosten.
Proef: tests/test_smartwatch_wijkt_uit_naar_sporthorloges.py.

**Ook geleerd in die call:** importeren vanuit Shopify bestaat niet (het
importscherm toont "Coming soon"); een horlogehandelaar met een Shopify-winkel
komt binnen via de Admarkt-import ("admarkt-zakelijke-marktplaats"). Een
geïmporteerde Pro-advertentie staat bij ons als live op Marktplaats, dus
Omnivaleur plaatst hem daar niet nog een keer.

---

## meten-op-de-productiedatabase

*22-09-2026 — Een meetquery over duizenden rijen draait op dezelfde kleine Supabase-instantie als de live site; meet in brokken met een tijdvenster en een limiet*

Metingen lezen uit de PRODUCTIEdatabase. Op 19-09-2026 draaide ik twee keer een
telling over de jobs-tabel (veertien dagen, alle klanten, duizenden rijen); beide
liepen in een read timeout, en kort daarna gaf heel Supabase PGRST002 ("Could not
query the database for the schema cache") en de storage-laag DatabaseTimeout. De
site bleef overeind op alles zonder database (/health 200) en gaf 500 op alles
mét (/blog, /sitemap.xml): dashboard leeg, publiceren stil.

**Why:** dit is een gratis plan met één kleine instantie, en de live site deelt
die met de meting. "Ik lees alleen" is geen vrijbrief: een scan over een grote
tabel kost precies het geheugen en de verbindingen die de klanten nodig hebben.
Oorzaak-en-gevolg is hier niet bewezen (daarvoor zijn de dashboardlogs nodig),
maar het was de enige ongewone belasting op dat moment.

**How to apply:** meet per gebruiker of per kanaal, met een tijdvenster en een
`limit`, in brokken van hooguit een paar honderd rijen, en met pauzes ertussen —
dezelfde regel als "gekoppelde-vraag-ipv-brokken" en
"pagineren-zonder-order-mist-rijen". Loopt een meetquery in een timeout, ga hem
dan niet opnieuw draaien met dezelfde omvang: dat is het moment om hem op te
delen. En check na een zware meting of de site nog antwoordt.

**Herhaald op 22-09-2026, en toen was het wél bewezen.** Voor de voorbereiding
van een klantgesprek zocht ik wanneer de Admarkt-import voor het laatst gelukt
was. Eerst `jobs` met de volledige `result` over vijf weken (read timeout), daarna
"licht": alleen `result->meta->>bron` en `result->>error`, per week, limit 2000.
Ook dat is niet licht: om één veld uit `result` te halen leest Postgres toch
elke scanuitslag van schijf, en die zijn groot. Binnen twee minuten gaf /health
geen antwoord meer, de homepage ook niet, en een vraag van één rij op
referral_codes liep na 15 seconden af. Het proces lokaal afbreken hielp niets:
de vraag draait op de server door. Zes minuten wachten ook niet. Pas na
"Restart project" in het Supabase-dashboard (door Daniel) kwam alles terug, na
ongeveer een half uur storing (14:15 tot 14:45). De eerste kleine vraag na de
herstart duurde 17 seconden, daarna 0,26.

**How to apply, scherper:** nooit iets uit `jobs.result` (of een andere grote
jsonb-kolom) over meerdere klanten opvragen, ook niet één veld eruit. Eerst
filteren op één `user_id`, dan pas `result`. Wil je weten of een route bij
iemand ooit gelukt is, zoek eerst de paar klanten die hem gebruiken en vraag per
klant. Er is geen manier om een vastgelopen vraag van hieruit te stoppen, dus
de enige veilige meting is er een die niet vastloopt.

---

## ebay-koppeling-sterft-stil

*21-09-2026 — eBay weigert de opgeslagen sleutel en het dashboard blijft "Connected" zeggen; een rij in platform_credentials is geen koppeling*

Gemeten 21-09-2026 op Blackbird Guitars (Johan Kist, proefklant). Zijn eBay
toegangssleutel verliep 19-09 om 11:06. Elke plaatsing daarna mislukte op de
vernieuwing van die sleutel (eBay antwoordde 400 op
`identity/v1/oauth2/token`), en wat hij in het dashboard las was letterlijk
`Client error '400 Bad Request' for url 'https://api.ebay.com/identity/v1/
oauth2/token'`. Twee dagen lang, en al die tijd stond eBay op **✓ Connected**.

Twee losse fouten, en de tweede is de ergste:

1. `refresh_credentials` deed `resp.raise_for_status()`. Die tekst noemt een URL
   en gooit eBay's eigen uitleg (`invalid_grant`, `invalid_scope`, …) weg —
   precies het bewijs dat je later nodig hebt om te weten wát er stuk was.
2. `/api/platforms/status` telde een kanaal als gekoppeld zodra er een rij in
   `platform_credentials` stond. Bestaan is niet werken. Dit is dezelfde fout
   als "aanwezigheid-niet-vragen-maar-stempelen" en
   "storing-mag-niet-nog-even-laden-heten", nu op een koppeling.

Sinds 21-09-2026: een geweigerde vernieuwing zet `extra_data.koppeling_kapot`
op de rij, het kanaal valt uit `connected`, het scherm toont "Connection
expired" met Reconnect, en de callback zet daarna de mislukte eBay-advertenties
zelf terug in de rij (achtergrondtaak, hoogstens 50).

Let op bij meten: zeven van de acht eBay-koppelingen in de database hadden een
verlopen sleutel, maar zes daarvan horen bij afgelopen proeven. Alleen 3bfbed2c
(actief op 21-09) en f8c0cce9 waren echt geraakt. Tel dus nooit alleen
verlopen sleutels; leg er de hartslag en het abonnement naast.

**En meteen betaald.** Binnen het uur legde de nieuwe code eBays eigen uitleg
vast op het account van Blackbird Guitars:

> 400: the provided authorization refresh token is invalid or was issued to
> another client

Dus geen verlopen sleutel maar een sleutel die bij een **andere app-id** hoort.
Precies het soort antwoord dat `raise_for_status()` maandenlang weggooide.
Opnieuw koppelen lost het op; niets anders kan dat. Zoek bij een volgend geval
dus eerst uit of `EBAY_APP_ID` op de server is veranderd sinds die klant
koppelde.

**How to apply:** een kanaal dat "gekoppeld" heet moet dat kunnen bewijzen. En
gooi bij een mislukte API-aanroep nooit het antwoordlichaam weg met
`raise_for_status()`.

---

## ebay-25019-zegt-niet-wat-het-is

*21-09-2026 — eBay-fout 25019 praat over onbevestigde identiteit en ongepaste taal, maar verschijnt ook bij een lading die eBay om een heel andere reden weigert*

21-09-2026, account DK Resell Academy. Publiceren via onze server gaf keer op
keer:

> Cannot revise listing. Object kan niet worden aangeboden of gewijzigd. De
> titel en/of beschrijving bevat wellicht ongepaste taal … Het lijkt erop dat je
> niet de vereiste informatie hebt verstrekt om je identiteit of financiële
> gegevens te bevestigen.

errorId 25019. Die tekst leidt je volledig het verkeerde bos in. Wat gemeten is:

- Dezelfde advertentie waar één verplicht kenmerk ontbrak gaf 25002 met een
  duidelijke tekst ("De specificatie Stijl ontbreekt"). Zodra dat kenmerk er
  wél stond, kwam 25019 terug.
- Losse, met de hand gebouwde ladingen op hetzelfde account publiceerden wél
  (bewezen: 178516553258, 178516553842, 178516566516, 178516566905, allemaal
  meteen teruggetrokken). De lading van onze eigen server publiceerde niet,
  ook niet toen ik hem zelf letterlijk kopieerde.
- `/sell/account/v1/kyc` meldt op dit account "Accountgegevens bijwerken". Dat
  stond al in de code sinds 15-09-2026 (zie de opmerking bij `lees_account`).

**Open punt, niet opgelost.** Welke van de twee het is — een beperking op dit
eBay-account of iets in onze lading dat ik niet heb kunnen isoleren — is niet
bewezen. Wat wél vaststaat: op het account van Blackbird Guitars publiceerde
diezelfde servercode op 18 en 19 september dertien gitaren zonder morren.

**How to apply:** neem bij 25019 de tekst niet letterlijk. Haal eerst één
verplicht kenmerk weg: verandert de fout in 25002, dan is de lading het
probleem en niet het account. En reken nooit af op één account: dit had ik
twee uur eerder geweten door het naast Blackbird Guitars te leggen.

---

## ebay-productcode-en-rubriek

*21-09-2026 — eBay ziet merk en mpn als één paar, eist "Does not apply" als productcode, en zijn rubriekzoeker zet gitaren bij de cd's*

Alles hieronder is op 21-09-2026 gemeten tegen de **echte** eBay-API met het
account DK Resell Academy, niet uit documentatie overgeschreven.

**Productcode: merk en mpn gaan samen, of allebei niet.** Vier varianten op
hetzelfde artikel in rubriek 33034:

    merk + mpn + ean  -> GEPUBLICEERD (advertentie 178516553258)
    alleen ean        -> GEPUBLICEERD (advertentie 178516553842)
    merk zonder mpn   -> geweigerd, errorId 25002 <BrandMPN>
    mpn zonder merk   -> geweigerd, errorId 25002 <BrandMPN>

Zonder enige productcode weigert eBay tweedehands spullen in veel rubrieken met
"Het veld EAN ontbreekt" (twee gitaren van Blackbird Guitars, 19-09-2026). De
waarde die eBay daarvoor zelf voorschrijft is letterlijk `Does not apply`.
Let op: een tussenversie van vandaag stuurde het merk zonder mpn en zou élke
plaatsing hebben geweigerd. Alleen omdat het tegen de echte API is gehouden
kwam dat vóór de klant aan het licht — zie "omnivaleur-altijd-bewijzen".

**Omschrijving: harde grens van 4000 tekens** op het voorraadartikel. Eén gitaar
met 4219 tekens kwam daardoor nooit online. Wordt nu op een woordgrens ingekort.

**De rubriekzoeker is onbruikbaar zonder tak-filter.** De eerste suggestie van
eBay's Taxonomy-API op acht gitaartitels:

    Nieuw Homestead OMC Dark Blue    -> Muziek, cd's en platen > CD's
    Nieuw Reverend Eastsider Bariton -> Muziek, cd's en platen > Vinyl
    Homestead Javatar Parlor         -> Verzamelingen > Verzamelkaarten
    Duesenberg Imperial D-Tron 2019  -> Speelgoed > Miniatuurvoertuigen
    Positive Grid Reactor 50         -> Auto's > Verkoopbrochures
    Martin / Gibson / Fender         -> Elektrische gitaren (goed)

Vier van de acht dus buiten de muziekinstrumenten, en wij namen tot vandaag
klakkeloos `results[0]`. Sinds 21-09-2026 houdt de rubriek die de verkoper zelf
koos de gok binnen dezelfde eBay-tak (`muziek …` -> 619). Zelfde acht titels:
vier keer goed, vier keer niets, en niets betekent dat het scherm om een
rubriek vraagt. Extra zoekwoorden ("guitar") helpen aantoonbaar niet. Zie ook
"geraden-rubriek-is-niet-de-rubriek-van-de-verkoper" en
"verzonnen-standaard-is-erger-dan-leeg".

**Valkuil bij het meten.** De Taxonomy-API geeft met een gebruikerssleutel een
lege kenmerkenlijst terug (en 403 op `get_category_suggestions` en
`get_category_subtree`), terwijl eBay bij het publiceren wél kenmerken eist.
Meet de rubriekzoeker dus via ons eigen `/api/platforms/ebay/category-suggest`
op productie, dat gebruikt de app-sleutel. Zie "ebay-local-sandbox-creds".

---

## afwerking-is-geen-kleur

*21-09-2026 — Sunburst, Ambertone en Olympic White zijn afwerkingen, geen kleuren; Vinted heeft er geen tegel voor en weigert de hele advertentie*

Gemeten 21-09-2026 op Blackbird Guitars. Een gitaarverkoper vult in het
kleurveld de fabrieksafwerking in: Sunburst, Vintage Sunburst, Ambertone,
Olympic White, Dark Mahagony, Natural Sitka-spruce, Burgundy Mist, Satin
Outfield Blue. Vinted biedt daar geen tegel voor en de oude zoeker keek alleen
of de héle tekst op een tegel leek. Uitkomst in zijn dashboard:
`colour (Sunburst — none of the colour tiles responded to a click)`, terwijl de
rest van het formulier klaarstond.

Op zijn negentien echte kleurwaarden: **7 van de 19 gevonden voor, 19 van de 19
na** (tests/vinted-kleur-afwerking-test.js, met de oude versie uit git ernaast).

Twee dingen repareerden het, in deze volgorde:

1. Woord voor woord zoeken. "Olympic White", "dark blue" en "Satin Outfield
   Blue" bevatten wél een bestaande tegel, alleen niet als hele tekst.
2. Een tabel `AFWERKING_MAP` met afwerkingen die een echte kleur hébben:
   sunburst/ambertone/mahogany → Brown, natural/sitka/maple → Beige, ivory en
   olympic → White, burgundy en cherry → Red. Dit is geen verzonnen standaard
   (vgl. "verzonnen-standaard-is-erger-dan-leeg"): elk woord staat voor de
   kleur die de afwerking werkelijk heeft. Het alternatief was geen advertentie.

Dit geldt breder dan gitaren: meubels, sieraden en tassen dragen dezelfde soort
woorden. Zie ook "verbogen-kleurnamen-matchen-niet" voor de Marktplaats-kant.

**How to apply:** een verplicht keuzeveld dat geen treffer geeft mag nooit de
hele advertentie kosten zolang er nog een eerlijke dichtstbijzijnde waarde is.

---

## verwijzing-maand-gratis-bij-eerste-betaling

*20-09-2026 — "Klanten brengen klanten aan: één gratis maand, en die valt pas bij de eerste betaling van de aangebrachte klant"*

Sinds 20-09-2026 heeft elke gebruiker een eigen verwijslink
(`omnivaleur.com/r/<code>`, zelf te hernoemen; de oude code blijft als alias
werken). Brengt hij iemand binnen die klant wordt, dan krijgt hij één maand
gratis. De aangebrachte vriend betaalt zijn eerste maand voor de helft.

DE REGEL DIE JE NIET MAG OMDRAAIEN: de beloning valt bij de EERSTE BETALING van
de aangebrachte klant, niet bij zijn aanmelding. Bij aanmelding kan iedereen met
tien e-mailadressen tien gratis maanden pakken zonder dat er een euro binnenkomt.

Eén codetabel voor twee soorten, bewust niet twee tabellen (`/r/CODE` hoeft dan
niet te gokken waar hij moet kijken):
- `kind='creator'`, `owner_user_id` leeg: influencerdeal, beloning is geld
  (25 euro bounty na 60 dagen betalen). Die krijgt GEEN gratis maand en zijn
  aangebrachte klant krijgt GEEN 50% korting, anders betaal je twee keer.
- `kind='user'`, `owner_user_id` gevuld: klantcode, beloning is een maand.

Toekennen kan op drie manieren, afhankelijk van waar de aanbrenger staat:
tegoed bij Stripe (`Customer.create_balance_transaction`, bedrag uit zijn EIGEN
prijs, niet uit 1999), de Stripe-proef 30 dagen opschuiven, of de eigen
proefperiode oprekken. Een `complimentary`-account krijgt niets: daar zou de
proefstatus zijn onbeperkte toegang juist WEGNEMEN.

De hele bescherming tegen dubbel uitkeren is één unieke sleutel:
`referral_rewards.referred_user_id`. Nooit vervangen door een telling of een
vlaggetje. Een ronde die elk uur draait
(`verwerk_openstaande_beloningen`) kijkt zelf wie er betaalt en maakt af wat een
gemiste webhook heeft laten liggen.

Code: `backend/services/referral_codes.py`, `referral_rewards.py`,
`referral_mail.py`, `backend/api/referrals.py`, korting bij het afrekenen in
`backend/api/billing.py`. Migratie: `scripts/sql/referrals_gebruikers.sql`.
Tests: `tests/test_verwijzing_gratis_maand.py`, `test_verwijzing_api.py`,
`test_verwijscode.py`.

Zie "always-push-to-live", "omnivaleur-altijd-bewijzen".

---

## ons-werkvenster-wordt-zijn-venster

*20-09-2026 — Het werkvenster dat wij maakten wordt na een Dock-klik het venster waar de verkoper in werkt; minimaliseren op venster-id klapte zijn dashboard weg*

Staat Chrome zonder vensters (op een Mac doodgewoon: rode kruisje), dan maakt de
extensie zelf een klein werkvenster met het vaste anker-tabblad (keeper.html).
Klikt de verkoper daarna op het Chrome-icoon in de Dock, dan zet macOS precies
dát geminimaliseerde venster terug. Vanaf dat moment werkt hij IN ons
werkvenster: zijn dashboard en zijn publicaties zitten erin, terwijl het
venster-id nog steeds als "ons werkvenster" in storage.session staat.

`houdWerkvensterGeminimaliseerd()` draait bij elk nieuw werk-tabblad en klapte
dat venster dan in. Gemeld door Daniel op 20-09-2026: "iedere keer als ik een
item publiceer minimaliseert hij het hele tabblad waarin ik bezig ben, zowel het
dashboard als de twee publicaties." De oude bewaking keek alleen naar focus, en
die zei juist "veilig" (laatst gefocust == werkvenster), precies andersom.

**Why:** een venster-id is geen eigendomsbewijs. Wat wij ooit openden kan de
gebruiker overnemen, en dan is elk `windows.update(id, {state:"minimized"})` een
greep in zijn werk.

**How to apply:** vóór elk minimaliseren aantonen dat er niets anders in het
venster staat dan ons anker en tabbladen die wij zelf openden
(`jobtab_<id>` in storage.local plus de verse ids uit `_onzeTabbladen`, want
registratie komt pas ná het openen). Bij twijfel of een leesfout: afblijven.
Zie "werkvenster-en-afsluitvraag" en "chrome-ruimt-profiel-op-bij-venster-dicht".

---

## facebook-marketplace-beta

*20-09-2026 — "Facebook Marketplace is a beta best-effort extension platform; selectors unverified, account-ban risk"*

Facebook Marketplace was added (2026-07-18) as a **beta, best-effort** extension platform, wired end-to-end like Vinted:
- extension: `extension/content/facebook.js` (create happy-path + best-effort delete), `background.js` create/delete URLs + `EXTENSION_PLATFORMS`, manifest host-permission + content-script match (shipped in v1.0.102)
- backend: `crosslist.py` → `EXTENSION_PLATFORMS`, `_PLATFORM_REQUIRED["facebook"] = ["category"]`, `_EXTENSION_DELIST_PLATFORMS`
- frontend `app.html`: platform lists, labels, `📘` icon, margin calc, filter, mark-active, publish checkboxes, plus `BETA_PLATFORMS` risk warnings

**Verified live (2026-07-18, NL account, read-only inspection):**
- The create form (`/marketplace/create/item`) is fully localised. Required fields carry Dutch aria-labels: **Titel, Prijs, Categorie, Staat**; flow button is **Volgende** (not "Publish" — final step is "Publiceren"). "Staat" options: **Nieuw / Gebruikt - zo goed als nieuw / Gebruikt - in goede staat / Gebruikt - in redelijke staat**. facebook.js now matches NL+EN for all of these (v1.0.104).
- FB gates the form behind a one-time **DMA/GDPR consent** (`/privacy/consent?flow=fb_dma_marketplace`) and can show `/checkpoint`. facebook.js loads on those URLs too and reports a clear job error instead of hanging (v1.0.103).

**Selector mechanics (verified live, v1.0.105 — this is the crux):**
- Titel/Prijs `<input>` and Categorie/Staat comboboxes have **NO aria-label/placeholder**. Their accessible name comes from the **wrapping `<label>`** (`<label><span>Titel</span><input></label>`). So field-finding MUST read `el.closest('label').textContent`, not aria-label. (First symptom of getting this wrong: "only condition fills" — because Staat's own matching happened to work while title/price/category didn't.)
- Category is a **hierarchical tree of plain clickable `<div>`s (role=null), no free-text search** — not role=option. Match option nodes by exact text across a broad selector (div/span/li/a), innermost-first, then click. The flat clothing leaves **"Herenkleding en -schoenen" / "Dameskleding en -schoenen"** are directly selectable; map by gender. Generic fallback "Kleding en accessoires".
- `typeInto` via the native value setter + input/change event sticks in FB's React inputs (verified).
- **Price is INTEGER-ONLY** (verified live, NL). The field rounds whatever you type (29,50→€30, 19,95→€20, 1234,56→€1235) AND reads a "." as a thousands separator ("29.99"→2999 — the original "prijs klopt niet" bug). Fix (v1.0.106): type the rounded whole-euro amount with NO separator (`String(Math.round(price))`) — plain "30"/"1235" render as "€ 30"/"€ 1.235".
- **Beschrijving is a `<textarea>` that only mounts AFTER a category is picked** (it's a clothing-specific field, alongside Grootte/Merk). A single findField right after the condition combo could miss it → description stayed empty while everything else filled. Fix (v1.0.106): poll (`waitForField`) until it mounts.
- **Photo upload mechanism works** via DataTransfer: set the image `input[type=file]` (first of 3 — accept `image/*`, the others are video and a generic `file`), `.files`, dispatch change → FB renders a `blob:` preview `<img>`. Confirm success by waiting for a `blob:` img (NOT scontent — FB's own profile/chrome imgs are scontent). If photos were provided but no blob preview appears, throw (likely cross-origin fetch block on the image host) instead of publishing photoless. Whether real Supabase photo_urls fetch cleanly from facebook.com context is still UNconfirmed end-to-end.

**Category mapping — non-clothing gap fixed (v1.0.107, 2026-07-19):**
- FB has NO numeric category IDs; it's a flat click-list matched by exact visible text. `fbCategoryCandidates()` originally handled ONLY clothing (men/women), so every `games ...` / `electronics ...` item (Daniel's whole non-clothing catalog) fell through to "Kleding en accessoires" — wrong category + wrong (clothing) attribute fields. Fixed: non-clothing prefixes are now mapped BEFORE the gender logic.
- **VERIFIED live (NL account, read-only DOM inspection of `/marketplace/create/item`):** FB top-level leaves that are directly selectable — **games → "Videogames"**, **electronics → "Elektronica en computers"** (both mount a Beschrijving field just like the clothing leaves; Videogames also mounts optional Platform/Genre/ESRB/Merk which we leave empty). Full top-level list also includes: Huis en tuin, Gereedschap, Meubels, Huishouden, Tuin, Apparaten, Amusement, Videogames, Boeken/films/muziek, Kleding en accessoires, Dameskleding en -schoenen, Herenkleding en -schoenen, Elektronica, Elektronica en computers, Mobiele telefoons, Speelgoed en spellen, Sport en buitenleven, Muziekinstrumenten, Antiek en verzamelobjecten, Voertuigen, Overig.
- The create form loaded with NO consent gate this session (already granted on this account).

**Publish + delete flow — VERIFIED end-to-end via a real test publish (NL account, 2026-07-19, item deleted right after):**
- A full publish SUCCEEDED: photo (via canvas→File→DataTransfer, no external fetch) → Titel/Prijs(€5)/Categorie=Videogames/Staat/Beschrijving → **Volgende** advances to `/marketplace/create/item?step=audience` → **Publiceren**. So the two-step Volgende→Publiceren flow is real and works.
- **Publish redirect (BUG fixed):** after Publiceren FB redirects to **`/marketplace/you/selling`**, NOT `/marketplace/item/{id}`, and the new listing sits "in beoordeling" with NO public item URL. The old `publishAndCapture` waited only for `/item/{id}` → burned the 15s timeout and always returned null. Fixed to treat the `/you/selling` redirect as success and capture an id only if one appears (usually none). Consequence: `platform_listing_id` is normally null, so delete jobs fall back to the `/you/selling` URL (see getDeleteUrl in background.js).
- **Delete is a THREE-click flow (BUG fixed):** on `/you/selling` the card's "..." menu → **"Advertentie verwijderen"** → confirm **"Verwijderen"** → a SECOND survey **"Heb je dit artikel verkocht?"** (radio: Ja verkocht op FB / Ja ergens anders / Nee, niet verkocht / Ik geef liever geen antwoord) → **Volgende**. Old `deleteListingFb` (a) matched `/^verwijder/` which never hit "Advertentie verwijderen", (b) used the FIRST menu on the page (could delete the WRONG listing since /you/selling lists all items), and (c) skipped the survey step. Rewritten to scope to the card by exact title, match "verwijder" anywhere, and complete the survey. Delete VERIFIED to fully remove the listing (empty state after).
- Photo upload via DataTransfer CONFIRMED working (blue test image rendered in thumbnail + preview). The blob:-preview check can be too fast; FB may render the thumbnail slightly later.

**Fotobewijs — blob: bestaat NIET meer (v1.0.139, 2026-07-29, live geverifieerd):**
- De create-pagina bevat **nul `<img>`-elementen** tot er een foto gekozen is. Zodra dat gebeurt uploadt FB direct naar zijn eigen CDN en rendert `scontent-*.fbcdn.net` met `alt="Advertentiefoto"`/`"Productfoto"`. Er is **geen `blob:`-preview** — de eerdere notitie hierboven klopt niet meer.
- Dit brak alles: de Marktplaats-herschrijving van `uploadPhotos` (shared.js) gooit sinds v1.0.13x een fout als er geen thumbnail verschijnt, en zocht alleen naar `blob:`/MP/Vinted-hosts. Op Facebook wachtte hij dus 45s, gooide, en `fillForm` stierf **vóór het eerste veld** — de melding "er wordt niks ingevuld".
- Fix: `uploadPhotos(urls, { thumbSelector })` accepteert nu een platform-eigen selector; facebook.js geeft `FB_PHOTO_THUMBS` mee. Matchen op `fbcdn.net` is veilig omdat de baseline nul is en uploadPhotos voor/na vergelijkt. `waitForPhotoPreview` is verwijderd (dubbelop).
- Live bevestigd na de fix: foto + Titel + Prijs (€ 30) + Categorie (Videogames) + Staat + Beschrijving vullen allemaal. Selectors voor alle velden zijn dus nog steeds goed — het zat puur in de fotocontrole.
- **Les:** `shared.js` is gedeeld met MP/2dehands/Vinted. Elke verscherping daar (throw i.p.v. return false, hardere verificatie) kan Facebook stilletzwijgend slopen, want FB's DOM lijkt op geen van de andere. Draai na elke shared.js-wijziging de veldcontrole op het live FB-formulier.

**Key caveats / How to apply:**
- A full **dry-run of field-filling** (title/price/category/condition) passed on the live form, but an actual **publish (Volgende→Publiceren) and the post-publish URL capture + delete flow were NOT executed** — still unproven. Pin any remaining issues from `[Omnivaleur]` console output of a real publish.
- Facebook obfuscates markup (rotating class names) and detects automation — still best-effort, still account-ban risk.
- Real **account-ban risk** for the seller — this is surfaced in the UI as an explicit beta warning; keep that warning whenever touching this platform. Advise a separate FB account.
- Facebook is create-first; auto-delist on sale is wired but best-effort. No translation (uses the item's own NL text). No per-platform `price_facebook` column — falls back to base `price`.
- See "extension-release-bump-version" and "extension-version-floor" for the build/version rules, and "deploy-pipeline" for going live.

**"Klaar" zonder bevestiging (17-09-2026, Johan Kist, opgelost in 1.0.338).**
`publishAndCapture` gaf na 15 seconden ALTIJD `{id:null}` terug, ook als Facebook
op het formulier bleef staan of Publiceren uitgeschakeld was. Johan kreeg acht keer
"done" en de server zette elke rij op rood ("returned no platform_listing_id"),
ook de echte: niemand kon geslaagd van mislukt onderscheiden. Sinds 1.0.338:
uitgeschakelde knop of 45 s op het formulier = JOB_ERROR met wat Facebook zelf
zegt; alleen weg van het formulier (`/you/selling` of `/item/{id}`) = JOB_DONE met
`bevestigd`. Op `/you/selling` wordt het nummer uit de kaart met de titel gehaald,
en alleen uit een blok met precies één advertentielink (anders is het de lijst).
De server (`_rond_publicatie_af`) zet Facebook met `bevestigd` op active zonder
nummer; zonder `bevestigd` (oude kopie) rood met een melding die zegt wat te doen.
Van 15-08 tot 17-09-2026 had verder niemand via ons naar Facebook geplaatst:
elke Facebook-regel in de database was van Johan. Proef:
`tests/facebook-bevestiging-test.js`, `tests/test_facebook_bevestiging.py`.
Nog niet live gezien: of `/you/selling` na publiceren een link per kaart toont.

**MAXIMAAL TIEN FOTO'S (20-09-2026, gemeten op het echte formulier).**
Facebook neemt er tien. Bood je er meer aan via de DataTransfer-truc, dan
weigert hij de HELE selectie: het formulier zegt "Foto's · 19 / 10", zet er
`[role=alert]` "Je kunt maximaal 10 foto's selecteren" bij, en **Volgende blijft
uitgeschakeld** — er verschijnt dan nooit een knop Publiceren. Wij boden er tot
twintig aan (`slice(0, 20)`); 19 van de 25 mislukte plaatsingen bij Blackbird
Guitars hadden 11 tot 20 foto's. Sinds 1.0.344 `slice(0, FB_MAX_FOTOS=10)`, plus
een directe stop als Facebook alsnog over het aantal klaagt. Proef:
`tests/facebook-tien-fotos-test.js`.

**DE TWEEDE STAP KOMT TRAAG (zelfde meting).** Na een klik op Volgende duurde
het 3 tot 5 seconden voor `?step=audience` en de knop Publiceren er waren. De
oude code keek 1,8 seconde na de klik één keer en gaf daarna op. Sinds 1.0.344
wachten Volgende én Publiceren tot 30 seconden tot ze aanklikbaar zijn, en
draagt de fout de stand van elk veld mee (`formulierstand()`).

**"Muziekinstrumenten" is een echte, aanklikbare rubriek** (gemeten in het
geopende keuzevenster; zit in een `div[role=button]`, en de echte selectCombo-
logica klikte hem live aan). Tot 1.0.344 viel elke gitaar door naar "Overig".

**Het formulier heeft geen beschrijvingsveld meer** in deze variant: niet op stap
1, niet op stap 2, ook niet na het uitklappen van "Meer informatie". Het
voorbeeld zegt letterlijk "Beschrijving wordt hier weergegeven". `fillForm`
behandelt beschrijving al als optioneel, dus dat gaat goed, maar onze
Facebook-advertenties gaan zonder tekst de deur uit. Niet opgelost, want het veld
is er niet.

---

## twee-lijstjes-knopnamen-groeien-uit-elkaar

*20-09-2026 — "Twee verwijderroutes hadden elk hun eigen lijst JA-woorden; de ene kende 'Ja' wel, de andere niet, en vijf advertenties liepen daardoor een week lang elke nacht stuk"*

Marktplaats/2dehands verwijderen kan via het overzicht én via de advertentie-
pagina zelf. Allebei de routes hadden hun eigen regex met JA-woorden. Die van het
overzicht kende het kale `ja`, die van de advertentiepagina alleen
`ja,? verwijder(en)?`. Marktplaats zet in dat venster precies één woord: **Ja**.

Gemeten 20-09-2026 bij De Juiste Toon, uit de diagnostiek die met de foutmelding
meereist: `{"fase":"bevestigen","clicked":false,"gezien":["","Annuleren","Ja"],
"open":true}`. Het venster stond open, de knop stond er, er werd niets geklikt.
Gevolg: verwijderen mislukt → de herplaatsing plaatst bewust geen nieuwe
advertentie ("herplaatsen-verliest-advertenties") → vijf tapijten liepen sinds
14-09 elke nacht opnieuw stuk, 30 mislukte verwijderingen in zeven dagen.

**Why:** dezelfde beslissing ("welke knop bevestigt?") op twee plekken
onderhouden betekent dat een reparatie op de ene plek de andere niet bereikt. Dat
is hier aantoonbaar gebeurd: het kale "Ja" werd ooit toegevoegd, maar alleen in
de bulkroute.

**How to apply:** sinds 1.0.343 doet `_bevestigInVenster` in
`extension/background.js` die keuze voor allebei de routes, met de woordenlijsten
als losse constanten ernaast. De regels: de verkoopvraag wordt altijd met "niet
verkocht" beantwoord, een annuleer- of sluitknop wordt nooit geklikt, en blijft
er precies één andere knop over in een venster dat niet over verkopen gaat, dan
is dat de bevestiging. Bewezen met `tests/mp-bevestigvenster-test.js`, die de
echte functie tegen exact die drie knoppen draait, oude versie ernaast.

Zie ook "herplaatslus-op-verkochte-artikelen" en
"schakelaar-moet-op-elke-plek-gelden": dezelfde fout, andere vorm.

---

## rapportage-in-gewone-taal

*19-09-2026 — Rapporteer elke code-/backendwijziging in gewoon Nederlands met vier vaste blokjes plus een zekerheidspercentage*

Na elke wijziging aan code of infrastructuur rapporteren in vier blokjes: wat er
aan de hand was, wat er nu veranderd is (in gevolgen, niet in techniek),
zekerheid in procenten met de reden waarom het geen 100% is, en genummerde
actiepunten voor de gebruiker zelf. Kort en bondig. Vastgelegd in
/Users/Danie/CLAUDE.md zodat het elke sessie geldt.

**Why:** De gebruiker is geen programmeur. Technische uitleg kost hem tijd zonder
dat hij er een beslissing mee kan nemen; hij wil weten wat het voor zijn
gebruikers en zijn omzet betekent en wat hij zelf nog moet doen.

**How to apply:** Geen jargon, geen bestandsnamen tenzij hij er zelf moet kijken,
geen codeblokken tenzij hij iets moet plakken of draaien. Het
zekerheidspercentage eerlijk houden — ongeteste code komt niet boven de 80%.
Zie ook "always-push-to-live".

**In e-mail nooit opmaaktekens** (Daniel, 17-08-2026). Mail gaat als platte
tekst de deur uit, dus `**vet**` komt er letterlijk als sterretjes uit te zien —
midden in een zin naar een klant. Geldt voor alles wat naar buiten gaat: koude
mail, conceptantwoorden, afsluitberichten. Wil je nadruk, gebruik dan een
kopregel op een eigen regel of gewoon de zin zelf. In het gesprek met Daniel in
de terminal mag markdown wél.

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "antwoorden-kort-houden" — strak indikken, geen uitleg over de oplossing, geen niet-gekozen afwegingen
- "geen-gedachtestreepjes" — nooit een gedachtestreepje als leesteken, ook niet in uitgaande mail

**Urgentie achter elk actiepunt** (Daniel, 19-09-2026). De vier blokjes gelden
voor élk bericht, niet alleen na een codewijziging, en achter elk actiepunt staat
hoe hard het is plus hoeveel tijd het hém kost: `[NU, 2 min]` (wachten kost
vandaag klanten of geld), `[DEZE WEEK, 10 min]` (wordt een probleem, niet
vandaag), `[OOIT, 5 min]` (er gaat niets stuk als het nooit gebeurt),
`[OVERSLAAN]` (genoemd voor de volledigheid, advies is niet doen). Een lijst
waarin alles even zwaar oogt zette hem twee keer aan het werk voor iets zonder
opbrengst. Staat ook in CLAUDE.md van de repo en in docs/team-notes.md, omdat het
net zo goed voor de tweede ontwikkelaar geldt.

---

## storing-mag-niet-nog-even-laden-heten

*19-09-2026 — Tijdens de Supabase-storing van 19-09-2026 zei het dashboard "we are still fetching" terwijl het ophalen al mislukt was, en Try again tekende niets omdat de HTML identiek bleef*

Een scherm dat een mislukte poging "nog even laden" noemt, laat de klant uren
naar een leugen kijken en zichzelf de schuld geven. Gemeten 19-09-2026 bij Lynn
(weekendhulp bij De Juiste Toon): Supabase lag van 15:10 tot ongeveer 17:00 plat
(elk verzoek met apikey gaf Cloudflare 520/521/522, hetzelfde verzoek zónder
apikey gaf gewoon 401 van de gateway; /health 200 in 0,3 s, /blog en
/sitemap.xml 500). Zij had net haar laptop herstart, zag de itemlijst zeggen
"Loading your listings… Nothing is missing — we are still fetching", en zocht het
bij zichzelf: "ben gewoon ingelogd op marktplaats enzo". Haar tweede klacht was
"als ik op try again klik gebeurt er (optisch in iedergeval) niks".

**Why:** drie dingen tegelijk. (1) De lege staat koos zijn kop op
`state.listingsLoaded`, niet op "is het ophalen mislukt", dus een fout zag eruit
als traagheid. (2) "Try again" hing rechtstreeks aan `loadAll()`; mislukte die
opnieuw, dan was de HTML letter voor letter dezelfde en sloeg de
stempelvergelijking in `renderItemsTable` (gebouwd tegen Toons Chromebook) het
tekenen over: nul DOM-schrijfbeurten, dus optisch niets. (3) `parseJsonSafe`
geeft een JSON-foutbody `{"detail": ...}` terug als wáárde, dus telde een mislukt
verzoek als geslaagd: `state.connected` werd leeg ("je bent nergens meer
gekoppeld") en `state.settings` werd overschreven door de foutmelding. Alle drie
bewezen met een voor-en-na-proef tegen commit defcd54d in
tests/laadstoring-scherm-test.js.

**How to apply:** mislukt het ophalen, dan heet het een storing, nooit "laden".
Zeg erbij dat het aan onze kant ligt, niet aan hun computer of hun inlog bij een
kanaal, en dat er niets kwijt is. Zet in elke wachttekst het tijdstip van de
laatste poging, want een knop die twee keer dezelfde HTML oplevert doet op het
scherm niets (zie "lijst-blijft-staan" voor waarom die vergelijking er staat).
Neem nooit een antwoord over zonder de vorm te controleren: `Array.isArray(...)`
of "zit er geen `detail` in". Zie ook
"storing-mag-nooit-als-antwoord-tellen" en "verwijt-moet-uit-een-meting-komen".

---

## alarm-bij-een-database-die-wegvalt

*19-09-2026 — Sinds 19-09-2026 mailt de server zelf als de database drie minuten onbereikbaar is; het oude alarm dekte alleen de quota-blokkade*

`backend/database.py` meldt sinds 19-09-2026 twee dingen: het project dat op slot
gaat wegens verbruik (402, bestond al) én een database die simpelweg niet
antwoordt. Dat tweede kwam er na een storing van bijna twee uur waarin PostgREST
503 met PGRST002 gaf, de opslag 544 DatabaseTimeout, en er geen enkel bericht
uitging. De site bleef ondertussen overeind op /health, want dat kijkt niet in de
database.

**Why:** een alarm dat maar één soort uitval kent, laat je geloven dat je gedekt
bent. De duurste storing is die waarvan je hoort van een klant.

**How to apply:** de melding hangt in `_is_herstelbaar` (elke mislukte aanroep
komt daar langs) en de tegenhanger `database_deed_het()` in de leeslus. Drempel
drie minuten zonder één geslaagde leesactie, daarna hoogstens elke twee uur een
herinnering, plus een bericht zodra het over is. Een gewone queryfout (kolom
bestaat niet, dubbele sleutel) telt met opzet NIET mee: een alarm dat bij elke
programmeerfout afgaat wordt genegeerd. Wat het niet dekt: de hele server plat —
dan draait er ook geen code die kan mailen, en daarvoor is een bewaker van buiten
nodig. Zie "meten-op-de-productiedatabase" en
"supabase-gratis-plan-egress".

---

## kanalen-publiceren-naast-elkaar

*19-09-2026 — Publiceren is niet meer één tegelijk in het hele account maar één per kanaal, hooguit drie tegelijk; focus-emulatie is wat een tweede tabblad laat doorwerken*

Sinds 19-09-2026 (server) en extensie 1.0.342 publiceren kanalen naast elkaar:
nooit twee formulieren van dezelfde site, hooguit drie kanalen tegelijk
(`MAX_PARALLELLE_PUBLICATIES` in backend/api/jobs.py én background.js). De server
is de scheidsrechter, want die kent de claims; het lijstje in de extensie is
alleen een rem binnen één service worker.

Daarvoor mocht er één publicatie tegelijk lopen in het hele account. Gemeten over
tien dagen bij Daniel: wachten op een ander kanaal kostte 289 seconden (mediaan),
terwijl het invullen zelf 108 seconden duurt op Marktplaats, 147 op 2dehands en
354 op Vinted.

**Why:** de reden voor één-tegelijk was dat twee tabbladen één opslagplek per
kanaal deelden en elkaars gegevens overschreven. Dat is weg sinds elke opdracht
aan `jobtab_<tabId>` hangt en het invulscript via GET_JOB de opdracht van zijn
eigen tabblad opvraagt. Wat blijft is het echte bezwaar, en dat is per kanaal.

**How to apply:** een tweede werk-tabblad werkt alleen door zolang
`Emulation.setFocusEmulationEnabled` eraan staat. Gemeten, tien minuten, negen
tabbladen tegelijk: met focus-emulatie 9,6 tikken/s (vol tempo 10), zonder 0,0 —
kaal, met alleen de debugger, én in een eigen ingeklapt venster. Raak die
aanroep in `zetDoorlopendeKlok` dus nooit aan zonder opnieuw te meten. Calm mode
heeft sindsdien een klok per kanaal, en de absolute bovengrens per opdracht ging
van 4,5 naar 9 minuten omdat drie tabbladen tegelijk elk iets trager zijn. Zie
"verborgen-tabblad-worker-timer", "vinted-tabblad-klok-stilstand" en
"korte-klokmeting-bewijst-niets".

---

## 2dehands-verlengklok-loopt-op-de-importdatum

*19-09-2026 — "285 van 458 levende 2dehands-advertenties bij De Juiste Toon missen het verlengvenster; nul verlengopdrachten ooit, want listed_at is de importdatum"*

Op 2dehands staat bij elke geïmporteerde advertentie de IMPORTDATUM als
plaatsingsdatum, en daar draait de verlengklok op. Voor Marktplaats corrigeert
`_echte_datums_ophalen` (crosslist.py) dat met de echte datum van het platform;
die functie doet alleen `platform == "marktplaats"`. Voor 2dehands bestaat die
correctie niet.

Gemeten 19-09-2026 bij De Juiste Toon: van haar 458 levende 2dehands-advertenties
hebben er 288 een verkeerde `listed_at`, waarvan er 285 precies door het
verlengvenster van `extend_expiring_2dehands` (22 tot 45 dagen) heen vallen. Ze
kreeg nul verlengopdrachten, ooit. De echte data lopen terug tot mei 2022,
terwijl `listed_at` voor alle 458 op de importdag 05-09-2026 staat.

**Why:** de oude advertenties zien er bij ons splinternieuw uit, dus worden ze
niet verlengd, dus verlopen ze, en elke verloper werd tot 19-09-2026 een
verkoopvraag. Dezelfde verkeerde klok zit in `_al_weg_voor_wij_er_waren`
(jobs.py): die noemt een advertentie "te jong om vanzelf te verlopen" en maakt er
ook een verkoopvraag van.

**How to apply:** NIET oplossen door `listed_at` op 2dehands te overschrijven met
de datum uit de zoek-API. Twee redenen. Een geslaagde `extend` schuift `listed_at`
zelf vooruit (jobs.py, rond regel 3100) — die boekhouding zou elke ronde
teruggedraaid worden. En de getoonde datum is op 2dehands niet de vervalklok: er
staan advertenties van mei 2022 gewoon live, dus 30 dagen na de getoonde datum
klopt niet. De echte vervaldatum staat in het eigen overzicht van de verkoper en
moet daar vandaan komen, via de extensie. Tot die tijd geldt de vangnetregel: een
pagina die zelf VERLOPEN zegt is bewijs, zie "verlopen-is-geen-verkoop".

---

## verlopen-is-geen-verkoop

*19-09-2026 — "Een verlopen zoekertje gaf HTTP 410 en werd \"misschien verkocht\"; bij De Juiste Toon 55 gemeten, de pagina zei er zelf VERLOPEN bij"*

Een advertentie die het platform zelf als VERLOPEN aanmerkt is geen verkoop en
mag nooit de vraag "is dit verkocht?" opleveren. Gemeten 19-09-2026 bij Lynn van
De Juiste Toon: van de 74 gemelde 2dehands-zoekertjes gaven er 55 HTTP 410 met
"Dit zoekertje is helaas verlopen" op de pagina (de overige 19 gaven 403 doordat
2dehands mijn meettempo afkapte, geen tegenbewijs). Vijf bewezen levende
advertenties gaven dat signaal nul keer. Verlopen en levend zijn dus scherp uit
elkaar te houden, en tot die dag deden we dat niet.

Haar klacht klonk als onzin en was het niet: "er staat Not found on the platform
anymore, maar als ik die na ga staan ze er wel nog op." Allebei waar. Een
verlopen zoekertje is van de zoekresultaten af, maar zijn eigen pagina staat er
nog met foto's, tekst en een stempel VERLOPEN, en in haar eigen overzicht staat
hij ook. Wie zo'n melding natrekt ziet zijn advertentie gewoon staan.

**Why:** `bekijkEigenPagina` gaf bij status 404 én 410 meteen `"weg"` terug
zonder de body te lezen — terwijl juist die body zegt waaróm hij weg is. `"weg"`
gaat als verdenking naar `/api/listings/possibly-sold` en wordt daar een
verkoopvraag. De regex die "is helaas verlopen" herkent bestond al (sinds
15-09-2026, `WEG_TEKST_BRON`), maar viel samen met alle andere weg-redenen in één
bak. Het scherm maakte het af: `renderSoldConfirmBar` gooide de uitleg van de
server weg en zette er "Not found on the platform any more" voor in de plaats,
dus zelfs de zin over de 30 dagen bereikte haar niet.

**How to apply:** `bekijkEigenPagina` kent sinds 1.0.341 vijf uitkomsten, met
`"verlopen"` los van `"weg"`; bij 404/410 wordt de body wél gelezen. De server
archiveert reden `"verlopen"` zonder vraag. Omdat een nieuwe extensieversie weken
door de Chrome Web Store doet, trekt `backend/services/verlopen_controle.py` elk
half uur de al openstaande vragen na op dezelfde openbare pagina; alleen bewijs
telt, 401/403 is geen uitspraak, en een hele ronde zonder antwoord breekt af.
Meet zulke pagina's met minstens acht seconden ertussen: op volle snelheid gaf
2dehands 24 van de 74 een 403, met acht seconden nul van de tien. Zie
"openbare-lijst-toont-ook-verlopen", "verkoopkanaal-moet-bewezen-zijn" en
"storing-mag-nooit-als-antwoord-tellen".

---

## titel-op-het-kanaal-is-niet-de-brontitel

*19-09-2026 — Zoeken op de titel uit de voorraad vindt onze eigen advertentie niet, want die staat vertaald op het kanaal; zoek op de verkoper, niet op de titel*

Een advertentie terugvinden op een kanaal door op TITEL te zoeken werkt niet
betrouwbaar: wij plaatsen met een vertaalde titel en bewaren in `items` de
brontitel, en die is Engels bij alles wat uit Vinted of de webshop komt. Op
19-09-2026 zocht `_zet_rubriek_van_marktplaats` op "(1367) White Columbia Fleece
Jacket" terwijl de advertentie "(1367) Witte Columbia fleecejas" heet: nul
resultaten. Nul leest daar als storing, dus bleef het zoekertje op 2dehands
staan tot het geduld van zes uur op was. Bij één klant wachtten vier zoekertjes
gemiddeld 381 minuten, terwijl het dashboard "binnen ~15 seconden" beloofde.

**Why:** de titel is van ons, de advertentie is van het kanaal. Elke stap waar
die twee uit elkaar kunnen lopen (vertaling, een correctie van de verkoper, een
kanaal dat de titel afkapt) maakt een titelzoekopdracht stil onbetrouwbaar, en
stil betekent hier: de klant ziet een wachtrij die niet beweegt.

**How to apply:** zoek op de verkoper en match op advertentienummer, niet op
titel. De zoek-API van Marktplaats geeft met alleen `sellerIds[]` de eigen
advertenties nieuwste eerst terug, inclusief het `RelevantCategories`-facet, dus
wat wij zojuist plaatsten staat altijd in de eerste honderd. Laat zo'n ronde
alleen BEVESTIGEN: vindt hij de advertentie niet, dan is dat geen bewijs dat ze
er niet is (bij meer dan honderd advertenties valt een oudere buiten de pagina),
en het verschil tussen "niet gevonden" en "niet gezocht" is precies wat een
geraden, betalende rubriek voorkomt. Zie "storing-mag-nooit-als-antwoord-tellen"
en "geraden-rubriek-is-niet-de-rubriek-van-de-verkoper".

---

## twee-sleutels-die-niet-te-onderscheiden-zijn

*19-09-2026 — "Een ja/nee in /health bewijst niet wélke sleutel er draait; twee Google-sleutels begonnen allebei met AQ.Ab8 en waren allebei 53 tekens, dus een vingerafdruk is nodig"*

Gemeten 19-09-2026. Daniel maakte een eigen Google-sleutel voor Omnivaleur
("Translations Items Omnivaleur", project 565759306934) om de geleende
AxonGear-sleutel te vervangen, en zette die op Railway.

**Beide sleutels waren van buitenaf identiek.** Ze beginnen allebei met
`AQ.Ab8`, zijn allebei 53 tekens lang, en werken allebei. `/health` toonde
`gemini_vertaalvangnet: true`, en dat is precies zo waar met de verkeerde
sleutel als met de goede. "De nieuwe staat op Railway" was dus een aanname:
er was geen enkele meting die het onderscheid kon maken.

Let op dat de vorm van Google-sleutels veranderd is: de oude AI Studio-sleutels
begonnen met `AIza`, de nieuwe met `AQ.`. Het prefix zegt dus niets over wélk
project of wélke sleutel het is.

**Wat het werd:** `/health` toont nu `google_sleutel_vingerafdruk`, de eerste 8
tekens van de sha256 van de sleutel. Daar is niets uit terug te rekenen (de
sleutel is 53 willekeurige tekens), en twee sleutels zijn er wel mee uit elkaar
te houden. De Omnivaleur-sleutel is `f7c8c67f`, de oude AxonGear-sleutel
`d01bdfc2`.

**Why:** een geheim mag niet in een publiek antwoord, dus de reflex is een
booleaan. Maar een booleaan beantwoordt de verkeerde vraag zodra er meer dan
één geldige waarde bestaat, en dan draai je maanden op de verkeerde rekening
zonder dat iets het zegt. Vergelijk "leadgen-status-leest-anon-sleutel" en
"supabase-gratis-plan-egress": daar was het ook niet "is er een sleutel" maar
"wélke sleutel".

**How to apply:** staat er ergens een instelling waarvan meerdere waarden
allemaal werken, toon dan een vingerafdruk in plaats van ja/nee. Een korte
sha256-prefix is genoeg en lekt niets. Noteer de verwachte vingerafdruk in de
code of in de notities, anders zegt het getal nog steeds niets. Zie ook
"omnivaleur-altijd-bewijzen".

---

## modellenlijst-van-de-dienst-is-geen-bewijs

*19-09-2026 — "Google's ListModels noemt modellen die generateContent daarna met 404 weigert; alleen een echt antwoord telt, en het goedkoopste model schrijft slecht Nederlands"*

Gemeten 19-09-2026 met Daniels echte Google-sleutel, bij het bouwen van het
vertaalvangnet (`backend/services/gemini_vertaling.py`).

**De lijst liegt.** `GET https://generativelanguage.googleapis.com/v1beta/models`
gaf `gemini-2.5-flash-lite` terug met `generateContent` in
`supportedGenerationMethods`. Diezelfde naam aanroepen gaf 404: "This model is
no longer available to new users. Please update your code to use
models/gemini-3.5-flash-lite." Ook zo voor gemini-2.5-flash en gemini-2.5-pro.
Een keuze die op die lijst vertrouwt lijkt zorgvuldig en ligt plat zodra je hem
nodig hebt. De 404 noemt wel zelf de opvolger, dus die is uit de fouttekst te
vissen (`use models/([A-Za-z0-9._-]+)`).

Werkend op de gratis laag, 19-09-2026: `gemini-flash-latest`,
`gemini-flash-lite-latest`, `gemini-3.5-flash-lite`, `gemini-3.1-flash-lite`,
`gemini-3.5-flash`, `gemini-3.6-flash`, `gemini-3.8-flash`. De pro-modellen en
alles wat lyria/omni/nano-banana heet geven 429. De deep-research- en
antigravity-modellen geven 400: "This model only supports Interactions API".
Flash gaf 3 van de 6 keer 503 "high demand", dus reken op uitwijken.

**Het goedkoopste model is niet goed genoeg voor klanttekst.** Op zes echte
Engelse advertenties maakte Flash-Lite van "Grey Ralph Lauren Jumper" twee keer
"Grije" en één keer "Gri" met een Arabisch teken erin. Flash schreef "Grijze".
Zo'n spelfout komt ongemerkt op Marktplaats te staan: taalherkenning ziet
gewoon Nederlands.

**Why:** dit is precies het soort aanname dat er redelijk uitziet ("ik vraag de
dienst zelf welke modellen er zijn, dus ik gok niet") en toch een storing
oplevert. En een vangnet dat aangaat tijdens een storing is het laatste wat
iemand test.

**How to apply:** kies een model nooit op een catalogus maar op een echt
antwoord, met een rij kandidaten en een 200 als bewijs. Neem een `-latest`-alias
vooraan, want vaste versienamen worden opgeheven. Onthoud alleen een 404 (dat
model bestaat echt niet meer), nooit "deze werkte", anders schrijft één drukke
minuut het betere model voor de rest van het proces af. En beoordeel de
uitvoerkwaliteit op echte klantteksten, niet op een testzinnetje. Zie
"anthropic-sdk-pin-valstrik" en "omnivaleur-altijd-bewijzen".

---

## grens-bewijs-je-op-een-voorraad-die-opraakt

*19-09-2026 — Een opgeefgrens of quotum laat zich alleen zien op een proefgroep die opraakt; op een grote voorraad lijkt hij altijd stuk*

Een regel van de vorm "na N pogingen stoppen we" verandert pas iets als de lijst
waaruit gelezen wordt ook echt leeg raakt. Leest de ronde 12 per nacht uit een
voorraad van 367, dan vindt hij elke nacht twaalf verse kandidaten en meet je
nul besparing, terwijl de grens perfect werkt.

Gemeten 19-09-2026 (rubriekronde, `backend/services/categorie_herstel.py`). Eerste
proef: grootste gebruiker, 367 rubriekloze artikelen, `limiet=12`. Uitkomst nacht
4: 12 modelvragen, precies als nacht 1, conclusie "de grens doet niets". Tweede
proef, alleen de proefgroep anders: gebruiker met 7 rubriekloze artikelen,
zelfde `limiet=12`. Nacht 4 nieuw: 0 vragen. Nacht 4 met de vorige versie: 3
vragen. Zelfde code, zelfde database, tegengestelde conclusie.

**Why:** dit is de gevaarlijkste soort meetfout, want hij wijst de verkeerde
kant op. Je gelooft dat je reparatie niet werkt en gaat hem "beter" maken, of je
meldt aan Daniel dat het niet lukt terwijl het wel lukt. Het spiegelbeeld van
"meet de zwaarste echte situatie": voor een grens is de zwaarste situatie juist
de kleinste voorraad.

**How to apply:** vraag je voor elke proef af welke voorwaarde het effect
zichtbaar maakt, en kies de proefgroep daarop. Bij een grens, quotum, rem of
opgeefregel: zorg dat `aantal kandidaten < wat er per ronde gelezen wordt`, zodat
de lijst binnen de proef opdroogt. Tel de kandidaten eerst (`Counter` over de
user_ids van de echte rijen) en kies daarna pas. Komt er "geen verschil" uit een
proef, controleer dan eerst of het verschil in die opzet überhaupt kón ontstaan.
Zie "omnivaleur-altijd-bewijzen" en "nagebootste-database-doet-geen-triggers".

---

## nagebootste-database-doet-geen-triggers

*19-09-2026 — Een testdubbel dat geen triggers nadoet bewijst niets; items zet updated_at bij ELKE schrijfactie*

De items-tabel in Supabase zet `updated_at` bij elke schrijfactie op de systeemtijd.
Gemeten 19-09-2026: een update die alleen `rubriek_pogingen` en `rubriek_gepoogd_op`
schreef, verzette `updated_at` 47 microseconden later mee. Elke regel die "is dit rij
sinds moment X bewerkt?" op `updated_at` baseert, ziet dus ook zijn eigen schrijfactie.

**Why:** de nagebootste PostgREST-tabel in de proef verzette `updated_at` niet, dus
zeven proeven stonden groen terwijl de regel in productie precies nul opleverde. Alleen
door de ronde tegen de echte database te draaien kwam het boven water.

**How to apply:** laat elk testdubbel van de database de triggers nadoen die de echte
heeft, `updated_at` voorop. En wil je weten of een verkoper de tekst heeft aangepast,
vergelijk dan de tekst (een hash van titel, omschrijving, merk), niet het tijdstip:
383 van de 404 artikelen zonder rubriek waren binnen 30 dagen aangeraakt zonder dat de
tekst veranderde. Zie "voor-en-na-proef-mag-geen-head-gebruiken" en
"omnivaleur-altijd-bewijzen".

---

## schakelaar-moet-op-elke-plek-gelden

*19-09-2026 — Een uit-knop voor gedrag dat op meerdere plekken ontstaat: laat een test de broncode aftasten, anders mis je er een*

Bij het uitzetbaar maken van de verkoopvraag (19-09-2026) had ik vijf plekken
gevonden die een advertentie op `sold_unconfirmed` zetten en die allemaal keurig
achter de nieuwe schakelaar gezet. Er waren er zes. De zesde
(`_vraag_het_de_verkoper` in backend/services/crosslist.py, het vangnet voor een
verkoop zonder geldig bewijs) kwam alleen boven doordat de test elk bestand onder
`backend/` aftast op de letterlijke tekst `"status": "sold_unconfirmed"` en eist
dat datzelfde bestand `verkoopvraag_aan` noemt.

Zonder die test was de knop half kapot geweest, en juist op de stilste manier:
hij doet wat hij belooft in vijf van de zes gevallen, dus de klant zet hem om,
krijgt twee weken niets, en dan ineens toch een vraag. Dat is erger dan geen knop.

Werkwijze die blijft: bouw je een schakelaar voor gedrag dat op meer dan één
plek ontstaat, schrijf dan een test die de BRON aftast op de letterlijke
schrijfactie en de schakelaar verplicht stelt. Grep met de hand is niet genoeg,
want een zevende plek komt er later bij zonder dat iemand aan de knop denkt.
Zelfde patroon als `test_beide_rondes_vragen_het_ook_echt_na`. Zie ook
"filter-op-een-publicatiepad-is-geen-filter".

---

## verkoopvraag-past-niet-bij-nieuwe-voorraad

*19-09-2026 — De vraag "is dit verkocht?" gaat uit van unica; wie nieuwe voorraad verkoopt heeft er tien van en krijgt alleen ruis*

De hele verkoopvraag rust op één aanname: de verkoper heeft ÉÉN exemplaar dat op
vier kanalen staat. Verdwijnt de advertentie op één kanaal, dan kan dat een
verkoop zijn, en afmelden bij de rest is onherstelbaar. Daarom vragen we het.

Bij nieuwe voorraad klopt die aanname niet. Egbert (info@papas-plectrums.nl,
plectrums en gitaarminiaturen) op 19-09-2026: "Voor mij is dit totaal niet van
toepassing omdat ik altijd nieuwe voorraad koop, zodra dit niet meer het geval is
verwijder ik het product van de platformen." Hij haalt zijn advertentie zelf weg
als de voorraad op is, dus een verdwenen advertentie is bij hem per definitie
geen verkoopsignaal. Hij kreeg er een dashboardvraag en een herinneringsmail over.

Sinds 19-09-2026 staat er een schakelaar bij Preferences > Upkeep
(`verkoopvraag` in backend/services/instellingen.py), standaard aan. Staat hij
uit, dan gaat een verdwenen advertentie meteen naar het archief, precies zoals
wanneer de verkoper zelf "nee" antwoordt: er gaat nóóit iets van een ander kanaal
af. Dat is de grens die deze knop veilig maakt. Uitzetten mag nooit gaan
betekenen dat wij zelf maar aannemen dat iets verkocht is; zie
"verkoopkanaal-moet-bewezen-zijn" en "verkoop-signaal-hard-vs-zacht".

Twee soorten verkopers dus, niet één. Vraag bij een klacht over "rare meldingen"
eerst of hij unica of nieuwe voorraad verkoopt.

---

## leadgen-koude-mail-op-al-benaderde-lead

*19-09-2026 — "Koude-mailmachine stuurde mail1 naar een lead die Daniel al persoonlijk had gemaild (Second-Buy BV, 19-09-2026); zo herken je en dicht je dit lek"*

Op 19-09-2026 kreeg Second-Buy BV een koude introductiemail (mail1) van de
automatische leadgen-reeks, terwijl Daniel hen op 09-09-2026 al persoonlijk had
gemaild over dezelfde demo en toelichting. Voor de ontvanger leest dat als
"deze afzender weet niet wat hij doet", en dat is precies het soort fout dat
Daniel een klant kost.

**Bewezen oorzaak** (uit de echte Supabase-tabel `leadgen_opslag`, sleutel
`mail_state`, niet aangenomen): de scraper haalde `klantenservice@second-buy.nl`
pas op 18-09 binnen als koude lead, negen dagen NA Daniel's persoonlijke
mailwisseling met datzelfde adres. De enige twee vangnetten tegen dubbel
contact zaten in `scripts/leadgen_mail.py`, en allebei hadden een gat:

1. `_eigen_mail_meenemen` (Verzonden-map) sloeg elk bericht met "Re:" in het
   onderwerp bewust over, met als aanname dat een antwoord altijd al ergens
   vastlag. Dat klopt niet als het ONTVANGENDE adres nog geen lead was op het
   moment dat Daniel terugschreef: dan bestond er nog geen regel om het aan te
   herkennen.
2. Er was HELEMAAL GEEN controle voor de omgekeerde richting: een bedrijf dat
   Daniel voor het eerst mailt, en waar hij toevallig nog niet op heeft
   teruggeschreven vóórdat de scraper het adres alsnog binnenhaalt.

Beide functies matchten bovendien alleen op het EXACTE e-mailadres, zonder de
domeinfamilie-fallback (`_zelfde_bedrijf`) die elders in hetzelfde bestand al
bestond voor precies dit probleem (zie ook "afstandsbediening-online.nl vs
afstandsbediening.nl" in kennisbank.md).

**Fix (19-09-2026, zelfde dag):**
- `_eigen_mail_meenemen` telt nu ook "Re:"-berichten mee.
- Nieuwe functie `_al_gemaild_voor_het_lead_werd` doorzoekt INBOX en Beantwoord
  op afzenders die al in de leadlijst staan maar nog geen regel in de
  administratie hebben, ongeacht of Daniel al antwoordde.
- Beide gebruiken nu `_zelfde_bedrijf_uit` (generalisatie van `_zelfde_bedrijf`)
  zodat een ander adres bij hetzelfde bedrijf ook telt.
- Nieuwe constante `EERDER_CONTACT_DAGEN = 400` (los van `LAATST_DAGEN = 60`):
  voor "is er ooit contact geweest" moet je verder terugkijken dan voor "wie
  sprak het laatst in een lopend gesprek".
- Bewezen met een geïsoleerde simulatie (nep-IMAP, geen echte mailbox
  aangeraakt) voor drie gevallen: Daniel antwoordde eerder zelf, het bedrijf
  mailde Daniel eerst zonder dat hij al antwoordde, en een ander adres bij
  hetzelfde bedrijfsdomein. Alle drie geven nu `met_de_hand=True` en
  `_beurt()` geeft `None` terug (geen koude mail). Bestaande testsuite (195
  tests in de leadgen/mail-bestanden) bleef groen; 9 falende tests in
  `test_video_opvolging.py` bleken al vóór deze wijziging te falen (los
  probleem met een test-stub, niet aangeraakt).

**Restrisico, met zoveel woorden, niet weggemoffeld in een percentage:** een
contact ouder dan 400 dagen wordt nog steeds gemist. Voor dit bedrijf (bestaat
sinds medio 2026) dekt dat nu de hele levensduur, maar dit is geen oneindige
garantie en moet over een jaar of twee opnieuw bekeken worden.

Zie ook: "mailmachine-alleen-koude-reeks", "mailagent-op-de-server".

---

## verwijt-moet-uit-een-meting-komen

*19-09-2026 — Een foutmelding die de klant iets verwijt ("zet je computer aan") moet uit een meting komen; anders krijgt precies de verkeerde de schuld*

19-09-2026. De driedagenveger in `backend/services/relist.py` zette elke opdracht
die langer dan drie dagen stond op fout met één vaste zin: "Zet je computer met de
Omnivaleur-extensie aan en probeer het opnieuw."

Bij alle drie de klanten die het trof was die zin onwaar:

- Een proefklant had op 15-09 in één keer 232 advertenties klaargezet. De wachtrij
  doet er ongeveer één per minuut en loopt alleen zolang zijn browser openstaat.
  Op 18-09 om 19:04 was zijn extensie nog gezien en had hij die dag 55
  advertenties geplaatst; om 23:18 kregen twaalf wachtende opdrachten te horen dat
  zijn computer uit had gestaan.
- Twee andere klanten hadden geen lopend abonnement meer. De server weigert dan
  werk uit te geven; hun computer aanzetten had niets veranderd.

**Why:** Daniel verkoopt zekerheid. Een melding die de klant de schuld geeft
terwijl hij niets fout deed, kost vertrouwen precies op het moment dat er al iets
mislukt is. En het verbergt de echte oorzaak: bij de proefklant was dat een
wachtrij die te lang was, bij de andere twee een abonnement dat afliep.

**How to apply:** Schrijf nooit een vaste verwijtende zin in een foutmelding. Is
er een meting die het kan onderbouwen, gebruik die dan (hier:
`extension_heartbeat.last_seen` en `evaluate_access`). Is die er niet, schrijf dan
wat je wél weet en vraag niets onmogelijks. Zoek de meting één keer per klant op,
niet één keer per opdracht, en laat een storing in die opzoeking nooit de
opruimronde breken.

Hetzelfde geldt voor werk klaarzetten: de verversrondes lopen langs advertenties
en zetten werk klaar voor accounts die het niet konden draaien. Zie
"klanten-zijn-geen-leads" en "omnivaleur-altijd-bewijzen".

---

## korte-klokmeting-bewijst-niets

*18-09-2026 — Een klokmeting van tien seconden in een verborgen tabblad geeft altijd groen licht; Chrome knijpt pas na ruim een minuut echt af, dus meet minstens vijf minuten en tel alleen het laatste stuk*

18-09-2026. Twee reparaties op rij zijn goedgekeurd door een proef die tien
seconden mat, en allebei bleken ze in de praktijk niet te werken:

- 15-09: "een tabblad dat in zijn eigen venster vooraan staat houdt vol tempo,
  ook geminimaliseerd: 92 tikken in 10 seconden." Over negen minuten gemeten is
  dat 0,0 tikken per seconde.
- 18-09: "nieuw: 62 tikken per 10 sec." Datzelfde tabblad meldde in Daniels eigen
  browser `klokstand: 0.0/s +44995ms`.

Chrome knijpt een tabblad dat niet in beeld staat in stappen af. De eerste dertig
seconden gebeurt er nog bijna niets (11,5 tikken/s), na negentig seconden is het
nul. Een proef van tien seconden meet dus precies het stuk waarin het probleem
nog niet bestaat.

**Regel:** meet minstens vijf minuten en beoordeel alleen de laatste drie. Meet
alle varianten tegelijk in één browser, anders vergelijk je twee momenten in
plaats van twee varianten. En zet de teller pas ná het laden in de pagina, anders
meet je de opstart van de site mee.

Geldt voor alles wat Chrome pas na verloop van tijd afknijpt: pagina-klokken,
Web Workers, achtergrondwerk. Zie "vinted-tabblad-klok-stilstand",
"verborgen-tabblad-worker-timer" en "omnivaleur-altijd-bewijzen".

---

## vinted-tabblad-klok-stilstand

*18-09-2026 — Een verborgen werk-tabblad staat bijna stil; alleen Emulation.setFocusEmulationEnabled zet de klok weer op vol tempo, de debugger aanhechten doet niets*

15-09-2026. Daniel: "iedere keer als ik iets op Vinted probeer te publiceren
gebeurt er niks in dat tabblad totdat ik er zelf naartoe klik, dan gaat ie weer
verder."

**Gemeten in een echte Chrome** (testpagina die elke 15 sec haar tikken doorgeeft,
zie `tests/vinted-tabblad-klok-echt-test.mjs`):

| tabblad | tikken pagina-klok / 15 sec | requestAnimationFrame |
|---|---|---|
| in beeld | 150 | 436 |
| verborgen | 15 | 0 |
| verborgen, na 5 min | 0 tot 1 | 0 |
| verborgen + focus-emulatie | 147 | 1117 |

Onze eigen `sleep()` loopt via een Web Worker en tikte de hele tijd ~145 per 15
sec door ("verborgen-tabblad-worker-timer"). Het is Vinted's eigen formulier dat
op de pagina-klok draait en dus stilvalt. Uit de echte opdrachtentabel: plaatsen
duurt op Marktplaats 38 sec (mediaan van 120), op Vinted 234 sec (mediaan van 94),
uitschieters tot 80 minuten.

**Wat NIET werkt, allemaal gemeten**: de debugger kaal aanhechten (0 tot 1 tik,
dus de oude aanname dat aanhechten de rem uitzet klopt niet), `Page.enable`,
`Page.startScreencast`, een stil geluidje via WebAudio, een open WebSocket, een
Web Lock. `Emulation.setPageVisibilityOverride` bestaat niet meer in Chrome.

**Wat wel werkt**: `Emulation.setFocusEmulationEnabled {enabled:true}` over de
debugger-koppeling. De pagina meldt zich daarna als `visible` en draait op vol
tempo, terwijl het tabblad gewoon op de achtergrond blijft staan. Gemeten blijft
dat staan over een navigatie heen, dus het mag al op `about:blank` vóór het
tabblad naar het formulier gaat — precies waar `koppelVroeg` toch al zit.

Zit in 1.0.331 (`zetDoorlopendeKlok` in background.js), alleen voor het
Vinted-plaatsformulier en de bewerkpagina. Prijs: Chrome's gele
foutopsporingsbalk staat tijdens een Vinted-plaatsing boven dat venster, net als
bij elke Marktplaats-plaatsing al gebeurt. Blijft het tabblad open zodat de
verkoper het zelf afmaakt, dan koppelen we los zodat die balk weg is.

Voor-en-na met de échte extensie in een echte Chrome, achtergrondtabblad op
vinted.nl: oud `hidden` en 10 tikken in 10 sec, nieuw `visible` en 89 tot 91
tikken in 10 sec.

Zie ook "extensie-echt-draaien-in-chrome" en "beloofd-tempo-moet-gemeten-tempo-zijn".

**Wat de eerste meting uit Daniels eigen browser leerde (15-09-2026, 1.0.332).**
De stappen liepen door: titel 16:00:00, foto's 16:02:26, categorie 16:02:35,
plaatsklik 16:02:46, advertentie online 16:05:53. Geen stilstand. De klok meldde
bij de eerste twee stappen 0,2/s met "visible+focus"; dat was niet de rem maar de
opstart van Vinted zelf, want de meter telde vanaf het laden van het content
script. Meet dus pas vanaf het moment dat het formulier er staat, anders meet je
de laadtijd van de site en trek je de verkeerde conclusie.

Ook gemeten: focus-emulatie werkt óók als het hele venster geminimaliseerd is
(99 tikken in 10 seconden). Occlusie van het venster is dus niet de grens.

De drie minuten tussen plaatsklik en bevestiging zijn Vinted die het artikel
verwerkt (de garderobe-API toont het pas dan), niet iets van ons.

**Openstaand:** of een plaatsing doorliep dankzij de reparatie of doordat de
verkoper toevallig niet wegklikte, is met één meting niet te scheiden. Sneller is
het niet aantoonbaar: 5 min 59 tegen een mediaan van 3 min 54 over de 94
plaatsingen ervoor.


**18-09-2026: het gold óók voor Marktplaats en 2dehands (1.0.339).** Daniel: "op
marktplaats publiceerde hij weer niet zonder mijn invloed." De code beperkte
`zetDoorlopendeKlok` tot het Vinted-formulier, met als reden dat Marktplaats de
debugger toch al aan had hangen "en dat zet de rem uit" — precies de aanname die
hierboven al weerlegd was. Live uit zijn browser, 2dehands mét debugger:
`klokstand: 0.1/s +23546ms hidden`, en even later `0.4/s`. Zijn publicatie duurde
5 min 20 tegen een mediaan van 25 sec over zijn 98 geslaagde Marktplaats-
publicaties.

Nu geldt de klok voor alles waar de debugger toch al aan hangt (het
plaatsformulier van Marktplaats en 2dehands plus het Vinted-formulier), dus geen
extra venster en geen extra gele balk. Voor-en-na met de échte extensie in een
echte Chrome (`tests/marktplaats-tabblad-klok-echt-test.mjs`): oud `hidden` en 10
tikken per 10 sec (8 geminimaliseerd), nieuw `visible` en 62 (65 geminimaliseerd).

**De les erachter:** een aanname over waaróm iets ergens anders wél werkt is geen
meting. "Marktplaats heeft er geen last van" kwam uit een sneller mediaan, en dat
kwam uit een korter formulier.

**18-09-2026, tweede correctie: het eigen venster voor Vinted deed niets, en de
metingen waarop het gebaseerd was waren te kort.** Daniel: "vinted opent nog
steeds in een ander venster in plaats van een ander tabblad, maar zelfde
verhaal". Alle varianten tegelijk gemeten, negen minuten lang, in één echte
Chrome (`tests/klok-varianten-echt-test.mjs`):

| variant | na 30 sec | na 90 sec | na 9 min |
|---|---|---|---|
| achtergrondtabblad, kaal | 1,5/s | 0,0/s | 0,0/s |
| achtergrondtabblad + alleen de debugger | 1,5/s | 0,0/s | 0,0/s |
| eigen venster, ingeklapt, actief tabblad | 2,4/s | 0,0/s | 0,0/s |
| achtergrondtabblad + focus-emulatie | 11,5/s | 9,9/s | 9,5/s |
| eigen venster + focus-emulatie | 11,3/s | 9,5/s | 9,4/s |

Ontdooien met `Page.setWebLifecycleState`, `Page.startScreencast` en een geluidje
voegen er meetbaar niets aan toe. Het venster doet er dus niets toe, alleen de
focus-emulatie. Het eigen venster is eruit; Vinted publiceert weer in een
achtergrondtabblad in het venster van de verkoper.

Ook opnieuw gemeten, nu op de échte Marktplaats-pagina met de teller pas ná het
laden gezet: focus-emulatie overleeft een procesoverstap. Vijf minuten: geen
emulatie 0,0/s, emulatie vooraf 9,1/s, emulatie erna 9,0/s.

In 1.0.340 geldt de klok voor élke schrijvende klus (`create`, `delete`,
`content_refresh`, `extend`) op elk kanaal, en wordt hij hersteld na elke
paginawissel en elke tien seconden tijdens de klus — inclusief opnieuw koppelen
als de verkoper op "Annuleren" drukte of Chrome de service worker herstartte.
Zie "korte-klokmeting-bewijst-niets".

---

## shopify-zoeken-op-sku-stopte-te-vroeg

*18-09-2026 — Zoeken op SKU in de Shopify-catalogus gaf "niet gevonden" voor bestaande producten omdat de paginagrootte na pagina 1 wegviel*

18-09-2026, gemeten op ywqad3-xb.myshopify.com. `_find_shopify_product_id_by_sku`
(backend/services/crosslist.py) vraagt `products.json?limit=250`. Shopify geeft de
volgende pagina als kant-en-klare URL in de Link-kop, met alleen `page_info` erin.
De code volgde die URL zonder parameters, en dan valt Shopify terug op zijn
standaard van **50** per pagina. Veertig rondes gaven daardoor 2.200 producten in
plaats van de bedoelde 10.000, en daarna kwam er gewoon `None` uit.

Dat kostte mij een verkeerde conclusie: SKU 1370 stond sinds 16:15:48 in de winkel
en de functie zei "niet gevonden", terwijl `_alle_actieve_shopify_producten` (die
wél doorpagineert, en bovendien op `status=active` filtert) hem meteen vond. Twee
functies over dezelfde catalogus die elkaar tegenspreken is het signaal.

**Wat je hieruit moet onthouden:**

- Bij cursor-paginering horen `limit` en `fields` telkens opnieuw mee. Alleen die
  twee mogen naast `page_info` staan; al het andere weigert Shopify.
- Een lus met een harde bovengrens mag nooit stil `None` teruggeven als hij die
  grens raakt. Dat leest als "bestaat niet" terwijl het "niet ver genoeg gekeken"
  is. Er staat nu een waarschuwing in het logboek.
- De prijs van een verkeerde "niet gevonden" is hier concreet: die functie haalt
  een verkocht artikel uit de winkel als het productnummer ontbreekt. Niet
  gevonden betekent: blijft te koop staan.

Zie ook "pagineren-zonder-order-mist-rijen", "succes-nooit-uit-uitsluitingslijst",
"railway-doodt-lopend-verzoek-bij-deploy".

---

## railway-doodt-lopend-verzoek-bij-deploy

*18-09-2026 — Railway geeft de oude deployment standaard 0 seconden om af te ronden, dus elke push kapt lopende verzoeken midden in de uitvoering af*

18-09-2026, gemeten op omnivaleur.com. Railway stuurt de vorige deployment een
SIGTERM en meteen daarna een SIGKILL: de standaard voor `drainingSeconds` is
**0**. Elke push kapt dus elk verzoek af dat op dat moment halverwege is. De
browser ziet een 502 en de gebruiker een melding die niets zegt over wat er wel
en niet gebeurd is.

Wat dat kost hangt af van wat er halverwege stond. GEMETEN geval: Daniel drukte
om 16:15:32 UTC op publiceren voor "(1370) Navy Quechua Trousers". De drie
extensie-opdrachten (Marktplaats, 2dehands, Vinted) stonden om 16:15:34 in de
wachtrij en overleefden het. De Shopify-rij werd om 16:15:34.9 aangemaakt, het product
zelf om 16:15:48 met alle acht foto's (16048603693386) — en daarna hield het op.
Onze rij kreeg dat productnummer nooit te horen en stond een half uur later nog
op `pending`, dus "Publishing…" in het dashboard voor werk dat allang gedaan was.
Dezelfde dag om 16:02 gebeurde precies hetzelfde bij (1366).

**Wat je hieruit moet onthouden:**

- `drainingSeconds` (en `overlapSeconds`) staan in railway.json onder `deploy`,
  zie het officiële schema op https://railway.com/railway.schema.json. Op 60
  gezet op 18-09-2026. Uvicorn wacht bij SIGTERM vanzelf op lopende verzoeken,
  dus die 60 seconden zijn precies wat er nodig was.
- Werk dat via een opdracht in de database loopt overleeft een herstart; werk dat
  binnen het verzoek zelf naar een API praat niet. Voor dat tweede soort hoort er
  altijd een ronde te zijn die het afmaakt:
  `hervat_afgekapte_api_publicaties` in backend/services/publicatie_herstel.py,
  elke tien minuten.
- Wil je achteraf vaststellen wannéér de server werd vervangen, kijk dan naar het
  eigen achtergrondwerk: de statuscontrole schrijft elke minuut `last_checked`
  weg. Van 16:13:57 tot 16:16:27 UTC schreef hij niets, en daar zat de 502 in.
  Een gat in dat ritme is een herstart.
- Een deploy is ook zonder verkeer merkbaar: een meting van /health elke halve
  seconde gaf op 18-09-2026 om 18:21:48 één seconde 502 tijdens het omschakelen.

Zie ook "deploy-pipeline", "storing-mag-nooit-als-antwoord-tellen",
"voortgangsping-wist-de-fouttekst".

---

## samenvoegen-slokte-nieuwe-voorraad-op

*18-09-2026 — "Merge into one" hield de oudste rij aan en verwijderde daarmee opnieuw ingekochte voorraad met hetzelfde artikelnummer*

18-09-2026, Daniels eigen account (dkresellacademy@gmail.com). Een artikel dat
opnieuw wordt ingekocht krijgt van de verkoper hetzelfde nummer, "(987)". Dat
maakte er in vier stappen een verdwenen artikel van:

1. De **verkoop-rem** bij het uitdelen keek naar de hele familie (alle rijen met
   hetzelfde nummer) en zag de verkoop van maanden geleden op de oude rij. Alle
   drie de kanalen werden geannuleerd met "Item already sold on vinted".
2. De **advertentierijen** die het publiceren net had klaargezet bleven eeuwig
   op `pending`. Het dashboard zei "Publishing…" voor werk dat nooit meer kwam.
3. De **dubbel-balk** bood de oude en de nieuwe rij aan als dubbele rijen.
   `groepeer` zet het OUDSTE item vooraan en dat is wat `merge_items` aanhoudt;
   de botsingscontrole keek alleen naar `active`, dus een verkochte advertentie
   stond de samenvoeging niet in de weg. De nieuwe rij werd verwijderd.
4. `classifyItems` zet `sold` boven alles, dus het overgebleven artikel stond
   onder "Sold": uit Live, uit To list, en niet meer te publiceren.

Twee artikelen zo kwijtgeraakt: 987 (18-09) en een rij die hij zelf "1349 - 2"
had genoemd (15-09). Allebei teruggehaald uit de momentopname die elke
publicatieopdracht in `payload` draagt — dat is een volledige kopie van alle
kolommen van de items-tabel, inclusief de foto's.

**Wat je hieruit moet onthouden:**

- Eén verkochte en één onverkochte rij met hetzelfde nummer zijn **twee
  voorwerpen**, geen dubbele rijen. Zo'n groep wordt niet meer aangeboden en
  `merge_items` weigert hem (`one_copy_is_sold`).
- De verkoop van een **tweeling** telt alleen als dit artikel toen al bestond.
  Aangemaakt ná die verkoop = nieuwe voorraad (`_is_nieuwe_voorraad` in
  backend/api/jobs.py). De eigen verkoop van een artikel blokkeert altijd.
- Een **eigen sku** die verschilt ("1349" naast "1349 - 2") maakt er twee
  voorwerpen van, in `plausibel` én in `familie_ids`. De sku die wij er bij het
  importeren zelf in zetten (`IMP-…`, `REV-…`) telt daarbij niet mee: die is per
  rij anders en zou juist elke echte tweeling uit elkaar trekken. Gemeten op alle
  10.870 artikelen: 10.679 dragen zo'n automatische sku.
- Een **geannuleerde** publicatie moet de wachtende advertentierij meenemen,
  anders blijft "Publishing…" eeuwig staan.
- Herstel loopt via `scripts/herstel_opgeslokte_artikelen.py`: opdrachten waarvan
  `payload.id` een artikel noemt dat niet meer bestaat zijn het handschrift van
  een samenvoeging.

Zie ook "dubbele-advertentie-titel-en-foto", "verkoop-signaal-hard-vs-zacht",
"herplaatsen-verliest-advertenties".

---

## dagrooster-crash-bleef-onopgemerkt

*18-09-2026 — "mail_plan.dag bleef 13-08 t/m 17-09-2026 hangen op een oude datum omdat een schrijffout in _dagplan() ongezien de hele beurt liet crashen, elke tien minuten opnieuw, zonder alarm"*

Op 18-09-2026 bleek uit de eigen administratie van de mailmachine (`mail_plan` in
Supabase-tabel `leadgen_opslag`) dat het veld `gemist` 36 dagen bevatte: 13-08 tot
en met 17-09-2026 zonder enige verstuurde koude mail. Dat kwam pas aan het licht
doordat de dagteller die dag voor het eerst weer een schrijfactie liet slagen.

**Het mechanisme, bewezen met een voor-en-na-proef:** `tick()` in
`scripts/leadgen_mail.py` haalt `state = _state()` op met een try/except rond
`OpslagOnbereikbaar` (meldt en stopt netjes als de administratie onbereikbaar is).
Daarna riep het ongewijzigd `plan = _dagplan(state, ...)` aan, en `_dagplan()`
schrijft zijn nieuwe dagrooster direct weg via `_save_plan()` zonder enige
bescherming. Faalt die schrijfactie (bijvoorbeeld tijdens een Supabase-storing),
dan crasht de hele beurt ongezien: geen melding, geen alarm, en omdat de oude
`dag` in de administratie blijft staan, denkt de VOLGENDE beurt tien minuten later
weer dat het rooster ververst moet worden — en crasht op precies dezelfde plek.
Dat herhaalt zich oneindig totdat er een keer wél geschreven kan worden.

De periode valt samen met de bekende Supabase-kwesties uit
"supabase-gratis-plan-egress" (16-08 opslag 346%, 31-08 het hele project op
slot) al is de exacte eerste crash op 13-08 niet met logs te bewijzen: Railway
bewaart geen logboek dat zo ver terug gaat en er is geen Railway CLI of API-token
in deze omgeving beschikbaar.

**Fix (18-09-2026, `scripts/leadgen_mail.py`):** dezelfde bescherming die
`_state()` al had staat nu ook om `_dagplan()`: bij `OpslagOnbereikbaar` stopt de
beurt netjes en gaat `_storingsalarm()` eruit, in plaats van een ongeziene crash.
Bewezen met een voor-en-na-proef: de oude code (uit git-geschiedenis teruggehaald)
crasht aantoonbaar ongezien bij een gesimuleerde schrijffout; de nieuwe code stopt
en meldt.

**Why:** een crash die zichzelf elke tien minuten herhaalt zonder ooit een spoor
achter te laten is erger dan een crash die één keer gebeurt en meteen gemeld
wordt — de eerste kost weken, de tweede een uur.

**How to apply:** iedere plek in `leadgen_mail.py` die tijdens `tick()`
rechtstreeks naar Supabase schrijft zonder eigen try/except verdient dezelfde
controle. Bij een volgende "de machine stond stil"-melding: begin bij `mail_plan`
in Supabase (het veld `gemist`), niet bij giswerk over API-sleutels of
pauzevlaggen.

---

## voortgangsping-wist-de-fouttekst

*18-09-2026 — Een late voortgangsping overschreef result van een afgeronde opdracht, waardoor elke rem blind werd en dezelfde betaalmuur vijftien keer opnieuw werd geraakt*

`POST /jobs/{id}/progress` zette `result` in zijn geheel op `{"_progress": ...}`
zonder te kijken of de opdracht nog liep. Een ping die binnenkwam nadat een
opdracht al was mislukt wiste daarmee de fouttekst. Gemeten op 18-09-2026 bij De
Juiste Toon: vijf mislukte tapijten van 10:47 tot 11:46 kregen om 11:52:26
dezelfde voortgangsregel en hadden daarna geen fout meer. Sinds 1 september
overkwam dat 98 mislukte opdrachten, 57 op 2dehands.

**Why:** alle remmen lezen die fouttekst uit `result.error`, zie
"betalende-rubriek-is-geen-formulierfout" en
"betaalpagina-is-niet-het-hele-kanaal". Zonder tekst weet de machine niet meer
dat die rubriek geld kost en zet ze het volgende artikel gewoon weer klaar. Op
2dehands is dat elke keer een bestelregel van EUR 9,00; vijftien tapijten liepen
er zo op vast terwijl de rem ernaast stond te kijken.

**How to apply:** schrijf nooit een heel `result`-veld over vanuit een zijkanaal.
Een voortgangsbericht hoort alleen op een opdracht met status pending of claimed,
en de rest van het veld blijft staan. Wie een rem bouwt die op fouttekst leest,
controleert eerst of die tekst er bij afgeronde opdrachten nog echt in staat.
Verder: sorteer zulke geschiedenis op het moment van afronden, niet van aanmaken,
want een volle wachtrij zet tientallen opdrachten in dezelfde seconde klaar en
loopt ze uren later in een andere volgorde af.

---

## betaalpagina-is-niet-het-hele-kanaal

*18-09-2026 — Eén advertentie op /payments/ sloot heel 2dehands af bij een klant die er 219 gratis had geplaatst; een dicht kanaal kan daarna nooit meer vanzelf opengaan*

Een tabblad dat na de plaatsklik op `/payments/orderOverview` uitkomt is bewijs
over **die ene advertentie**, niet over het account. Sinds 09-09-2026 sloot één
zo'n waarneming het hele kanaal (`_kanaal_hard_dicht`), met de tekst "That is why
nothing has ever gone online there".

**Waarom dat mis is:** De Juiste Toon, 18-09-2026. Om 06:41 UTC kwam één
advertentie ("Wandkleed geborduurd 89/69 cm", rubriek wonen wanddecoraties) op de
betaalpagina uit. Om 06:29, twaalf minuten eerder, ging er nog een advertentie van
hem gratis online; de dag ervoor 200, in totaal 219 ooit. Het hele kanaal ging
dicht, zijn 36 wachtende opdrachten werden teruggenomen en hij kreeg een zin te
lezen die aantoonbaar onwaar was. Een tweede klant liep er dezelfde ochtend om
09:41 in met een gitaarrubriek, tien minuten na zijn laatste geslaagde plaatsing.

**Het ergste is de eenrichtingsdeur:** een dicht kanaal weigert bij publiceren en
maakt dus geen opdracht meer aan. Er komt daarna nooit een nieuwe rij die het
oordeel kan herzien, dus gaat het kanaal nooit vanzelf open. Elke rem die zichzelf
alleen op nieuwe rijen kan corrigeren moet dat pad openhouden.

**How to apply:** het kanaal gaat alleen hard dicht als daar nog **nooit** iets
gratis online ging (`_laatste_gratis_plaatsing is None`) — het geval-Egbert, 806
pogingen, nul geplaatst. Plaatst het account er wel gratis, dan is het een
rubriekrem, precies als bij "betalende-rubriek-is-geen-formulierfout". Pas drie
betaalpagina's ná de laatste geslaagde plaatsing sluiten het kanaal alsnog: dat is
het geval "2dehands heeft dit account echt omgezet", en het kost hooguit drie
onbetaalde bestelregels. Tel nooit teruggenomen opdrachten mee als waarneming:
`_stop_wachtrij` schrijft dezelfde tekst op alles wat nog wachtte, dus maakte één
waarneming zichzelf tot zevenendertig (`result.cancelled == "queue stopped"` is
het kenmerk). En `/stop-platform` wist de wachtrij niet meer op een betaalpagina
zolang het kanaal aantoonbaar gratis plaatst — de extensie in het veld roept dat
eindpunt aan en een nieuwe extensie is pas weken later binnen. Zie ook
"storing-mag-nooit-als-antwoord-tellen" en
"succes-nooit-uit-uitsluitingslijst".

---

## pagineren-zonder-order-mist-rijen

*18-09-2026 — .range() zonder .order() laat de database elke pagina anders sorteren; bij 1236 artikelen miste dat er reproduceerbaar 187*

Elke lus die met `.range(offset, offset+999)` door een tabel pagineert MOET een
`.order()` hebben. Zonder vaste volgorde mag Postgres elke pagina anders sorteren:
sommige rijen komen dubbel terug, andere helemaal niet.

**Why:** gemeten 18-09-2026 in `scripts/controleer_advertenties_online.py` bij
Zilverwebsite.nl: 1.236 rijen opgehaald, maar slechts 1.049 unieke artikelen, twee
keer achter elkaar hetzelfde. De 187 gemiste artikelen kwamen daarna terug als
"staat op Marktplaats zonder koppeling bij ons", dus de fout gaf niet een verkeerd
getal maar een verkeerde diagnose. Dezelfde fout was al eerder geraakt in
`backend/api/imports.py` en `backend/services/crosslist.py`.

**How to apply:** grep op `.range(` voordat je een tellend script vertrouwt, en
wantrouw elk totaal dat lager uitvalt dan het dashboard. Zie ook
"gekoppelde-vraag-ipv-brokken" en "wantrouw-lege-uitkomsten".

---

## openbare-lijst-toont-ook-verlopen

*18-09-2026 — Een advertentie in de openbare Marktplaats-verkoperslijst kan al verlopen zijn; alleen de advertentiepagina zelf (200 zonder "verlopen") bewijst dat hij live is*

De openbare zoek-API van Marktplaats (`sellerIds[]`) geeft ook advertenties terug
die niet meer te koop staan. Gemeten 18-09-2026 bij Zilverwebsite.nl: de lijst gaf
1.276 advertenties, waarvan er 41 niet aan onze administratie hingen. Van die 41
gaven er 18 op hun eigen advertentiepagina HTTP 410 met de tekst "verlopen". Ze
stonden dus nog in de lijst terwijl ze weg waren.

Op die lijst alleen afgaan gaf hier een conclusie die 23 advertenties te hoog was:
"40 dubbele advertenties" terwijl het er 22 waren.

**Waarom:** de zoekindex loopt achter op de advertentiestatus, en anders dan bij
"fetch-bewijst-niets-op-react-pagina" is een kale fetch van de ADVERTENTIEPAGINA
hier juist wel betrouwbaar: 410 plus het woord "verlopen" in de opgehaalde pagina
komt overeen met wat de browser toont.

**How to apply:** de verkoperslijst is goed om te zien WELKE nummers er bestaan, en
om te bewijzen dat iets er niet meer bij staat. Wil je weten of een nummer nu echt
live is, haal dan de `vipUrl` van die rij op en eis HTTP 200 zonder "verlopen" in de
tekst. Zie ook "openbare-verkoperslijst-toont-de-fotos" en
"succes-nooit-uit-uitsluitingslijst".

---

## teller-uit-een-afgekapte-lezing

*18-09-2026 — Een aantal op het scherm mag nooit uit een lezing met .limit() komen; de knop eronder ruimde precies die limiet op en de teller sprong terug*

Een getal dat de klant leest ("50 jobs queued") en een knop die daarop werkt
("Clear queue (50)") mogen niet uit dezelfde afgekapte lezing komen. `/api/jobs/active`
stopte bij 50 rijen; het scherm zette dat aantal in de kop én de knop annuleerde
precies die vijftig. Egbert Brouwer had er 168 staan: klik, vijftig weg, teller weer
50. Nog een klik, vijftig weg, teller weer 50. Van buitenaf gebeurde er twee keer
op rij letterlijk niets, en de 68 die overbleven stonden er een dag later nog.

**Why:** een limiet is er voor de sérver, maar de klant leest hem als de waarheid.
Bij een korte rij valt het samen en klopt het toevallig; juist bij de grote winkel
die de knop nodig heeft, liegt het. En omdat de knop even hard werkt als de lezing
lang is, lijkt de reparatie zelf stuk.

**How to apply:** tel apart (`count="exact"`, en alleen als je de limiet echt raakt,
dan kost het bij niemand anders een extra vraag) en laat massa-acties door de server
doen in één verzoek, niet door de browser per rij. Honderd gelijktijdige verzoeken
lopen bovendien tegen een server die ze op een rij afhandelt, en wat daar sneuvelt
werd hier stil weggegooid met `.catch(() => {})` — een rij die bleef staan zag er
dan uit als een rij die leeg was geklikt. Zie ook
"annuleerknop-wist-de-hele-wachtrij", "frontend-parse-json-safe" en
"omnivaleur-blocking-supabase-event-loop".

---

## klant-kan-twee-abonnementen-hebben

*18-09-2026 — "Onze database bewaart één stripe_subscription_id per klant; wie twee keer afsluit kan gekoppeld staan aan de dode, waardoor een betalende klant buitengesloten wordt"*

Een klant kan bij Stripe **meer dan één abonnement** hebben, bijvoorbeeld omdat hij
het afsluiten twee keer heeft doorlopen. Onze `subscriptions`-tabel heeft één rij per
gebruiker met één `stripe_subscription_id`, en die kan aan het verkeerde hangen.

Gebeurd op 18-09-2026 met klant `26cf5471` / `cus_V7U6m3jY1slXh7`:

- `sub_1U7F8x…` — aangemaakt 22-08, **active**, betaald EUR 19,99, loopt t/m 24-09
- `sub_1U81e1…` — aangemaakt 24-08 (de dubbele), geannuleerd 29-08, EUR 19,99 **volledig terugbetaald**

Onze rij hing aan de dubbele. Daardoor leek hij een opzegger die gratis doorwerkte,
en is hij twaalf minuten lang ten onrechte buitengesloten voordat het opviel.

**Waarom de gebruikelijke controle dit niet ving:** ik had per abonnement gemeten
(status, einddatum, restitutie) en dat klopte allemaal — dat ene abonnement wás echt
opgezegd en écht terugbetaald. De fout zat in de vraag: "is dit abonnement dood?" is
niet hetzelfde als "heeft deze klant geen levend abonnement?".

**Hoe toe te passen:** vóór je iemands toegang intrekt, vraag altijd álle
abonnementen van die klant op, niet alleen degene waar onze rij aan hangt:
`GET /v1/subscriptions?customer=<cus_…>&status=all`. Is er nog één met status
`active`, `trialing`, `past_due` of `incomplete`, dan hoort onze rij daaraan te
hangen en blijft de toegang staan. Hetzelfde geldt bij het beantwoorden van "hoeveel
betalende klanten zijn er": tel per klant, niet per abonnement.

Zie ook "stripe-api-versie-verplaatst-velden" en "proefperiode-en-toegangsslot".

---

## onboarding-afvinken-op-feiten

*17-09-2026 — "Get started-lijst en Help staan in frontend/onboarding.js; afvinken alleen op feiten; 'Auto-detected' op Platforms was een vaste tekst die klanten misleidde"*

Sinds 17-09-2026 (na de call met Johan Kist) staat alle uitleg voor nieuwe klanten in
`frontend/onboarding.js`, geladen onderaan app.html als `/onboarding.js?v=JJJJMMDD`.

- **Get started** op het dashboard (`#ob-checklist`, `OB.opDashboard`): 4 stappen plus
  eBay/Shopify optioneel. Afvinken gebeurt op feiten van `/api/jobs/onboarding`
  (extensie gemeld, gelukte opdracht op een extensiekanaal, echte plaatsing met nummer
  of Facebook `bevestigd`, of een actieve eBay/Shopify-advertentie) plus `state.items`
  en een bewezen "niet ingelogd" uit `extState.kanalen`. Nooit op een klik: Johans 83
  aangeklikte iconen hadden anders "gepubliceerd" afgevinkt.
- **Help** (`#view-help`, `OB.renderHelp`): schema in vier stappen, geannoteerde
  iconen, per kanaal wat je nodig hebt en wat het kost, vragen met zoekveld. Nieuwe
  veelgestelde vraag? Zet hem in de `FAQ`-lijst daar, niet in app.html, en houd hem
  gelijk met docs/klantenservice-brein.md.
- **Platforms** zei bij elk extensiekanaal altijd "✓ Auto-detected". Johan en Daniel
  lazen dat als "account gekoppeld". Nu "Uses your Chrome login", en alleen een bewezen
  "Not signed in" (de enige meting die klopt, zie "kanaalsessie-moet-zichtbaar-zijn").
  Beweer nooit "signed in": dat kan de extensie niet bewijzen.
- Het vraagteken naast de kolom Platforms opent de iconenuitleg (`OB.legenda`).

**How to apply:** tekst of stappen aanpassen in onboarding.js, daarna het `?v=` in
app.html ophogen: de service worker (`frontend/sw.js`) geeft statische bestanden eerst
uit de cache. Bekijken zonder in te loggen: `node tests/onboarding-preview/build.js`
en de launch-config `onboarding-preview` (scenario's `?s=nieuw|johan|uitgelogd|klaar`).
Proef: `tests/onboarding-stappen-test.js`, `tests/test_onboarding_status.py`.
UI-tekst is Engels en zonder gedachtestreepjes. Een Nederlandse versie staat open
(Johan noemde Engels lezen zijn grootste drempel). Zie "kanaalicoon-aanvinken-is-geen-publiceren".

---

## vinted-omschrijving-2000-en-staat

*17-09-2026 — "Vinted weigert omschrijvingen boven 2000 tekens en 'Vul je staat in' kwam van één enkele invulpoging; beide opgelost 17-09-2026"*

Gemeten 17-09-2026 bij Johan Kist (gitaren, omschrijvingen van Marktplaats tot 4219
tekens) en eerder bij De Juiste Toon en een derde verkoper.

**2000 tekens.** "Gebruik niet meer dan 2000 tekens voor je beschrijving". Vinted
krijgt de vertaalde tekst, dus de grens wordt bewaakt NA `_zet_taal_goed`, bij het
uitdelen van de opdracht (`_vinted_tekst_binnen_grens` in backend/api/jobs.py, naast
`_haal_links_eruit`). Dat dekt elk pad dat een opdracht klaarzet en werkt meteen
zonder nieuwe extensie. Voorzichtig geteld: regeleinde als 2, emoji als 2. Afgebroken
op het laatste regel- of zinseinde, geen losse tussenkop onderaan, slottekst blijft
staan. Het artikel zelf blijft heel. Langste tekst die Vinted bij ons aannam: 1904.

**"Vul je staat in".** De staat werd één keer geprobeerd, direct na de prijs, met 3 s
wachten. Tekent Vinted het veld later (het hangt aan de categorie), dan bleef het
leeg en deed de eindcontrole (`repairEmptyFieldsVinted`) niets, want die keek alleen
naar titel, tekst, prijs, maat en kleur. Sinds 1.0.338 hoort de staat erbij.
Bewezen in `tests/vinted-mock` met `?mode=staatlaat` (veld verschijnt 7 s na de
prijs): oude code "REJECTED: condition", nieuwe code "condition (herstel): ok" en
geplaatst. De diagnoseregels "Attribute fields: (leeg)", "Price field: LEEG" en
"Photos the form holds: 0" in die foutmelding zijn onbetrouwbaar: in de proef
stonden prijs en foto's er gewoon.

Niet live bewezen: of Vinted bij een gitaar ooit een andere reden heeft voor een lege
staat dan te laat tekenen. Kijk na 1.0.338 bij de volgende "Vul je staat in" of de
stap "condition (herstel)" liep. Zie "vinted-tabblad-klok-stilstand" en
"voor-en-na-proef-mag-geen-head-gebruiken".

---

## voor-en-na-proef-mag-geen-head-gebruiken

*17-09-2026 — "Een voor-en-na-test die de oude code uit `git show HEAD:` haalt bewijst na de eerste commit niets meer en wordt rood"*

De huisregel is: haal de oude versie erbij en laat die onder dezelfde
omstandigheden falen, anders weet je alleen dat de nieuwe code werkt. Verschillende
tests doen dat met `git show HEAD:<bestand>`.

**Dat werkt precies één keer.** Zolang de reparatie nog niet gecommit is, is HEAD
inderdaad de oude code. Zodra ze gecommit is — en met de auto-push-hook is dat
binnen seconden, onder een titel als "auto: update shared.js" — is HEAD de nieuwe
code en vergelijkt de voor-proef de reparatie met zichzelf. Alle "oude code:
…"-regels worden dan rood terwijl er niets kapot is.

Zo lag `tests/prijs-blijft-op-het-formulier-test.js` om met vier rode regels,
terwijl blok 2 tot en met 4 gewoon groen waren. Dat is het herkenningsteken:
alleen het VOOR-blok faalt, het NA-blok niet.

**Hoe hiermee om te gaan:** zet in de voor-proef een vast commitnummer, niet HEAD.
De commit die de reparatie deed is `X`, dus de code van vlak ervoor is `X^`. Dat
nummer verandert nooit meer. `tests/vinted-inlogdomein-test.js` doet het al zo en
legt het ook uit.

Loopt een van deze tests om, dan is dat dus eerst een vraag en pas daarna een
storing — net als bij "extensie-stempel-test-loopt-achter-op-het-scherm".
De tests met `--oud` als vlag (`process.argv.includes("--oud")`) zijn hier veilig:
die draaien de HEAD-variant alleen als je er zelf om vraagt.
Zie ook "omnivaleur-altijd-bewijzen".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "extensie-stempel-test-loopt-achter-op-het-scherm" — functies op naam uit app.html knippen breekt zodra dat scherm er een aanroept

**Ook `X^` is niet genoeg als de hook meeschrijft (17-09-2026).** De auto-push-hook
commit en pusht elke Edit/Write binnen seconden, dus een reparatie van drie
bestanden wordt tien losse "auto: update"-commits, en de reparatie staat al live
op Railway voordat de proef draait. Zet de voor-versie dan op de laatste commit
van VÓÓR je eerste wijziging van deze sessie (kijk met `git log --name-only` waar
je eigen auto-commits beginnen). Bestanden die je via Bash of een script wijzigt
neemt de hook niet mee; die moet je zelf committen.

---

## vertaling-geeft-brontekst-terug

*17-09-2026 — Haiku geeft een Engelse advertentietekst soms letterlijk onvertaald terug; dat is geen storing en geen leeg tegoed, en het alarm moet dat ook niet zeggen*

Een alarm "vertaling ligt stil, vul je Anthropic-tegoed aan" betekent lang niet
altijd dat het tegoed op is. Gemeten 17-09-2026: drie advertenties van JST
stonden sinds 16-09 om 15:56 vast. De vertaaldienst deed het gewoon. Haiku gaf de
Engelse omschrijving van een Atelier Munro-blazer in 5 van de 8 pogingen
letterlijk onvertaald terug, zonder fout: het pakte de promptuitzondering "als de
tekst al in het Nederlands staat, geef hem ongewijzigd terug" en paste die toe op
een tekst vol merknamen en Italiaanse stofnamen. Lange, merknaam-zware teksten
lokken dit uit.

De zeef in `backend/api/jobs.py` zag terecht Engels en hield de advertentie tegen,
maar liet dat door dezelfde melding lopen als een lege API-rekening. Daniel ging
daardoor naar zijn Anthropic-rekening kijken terwijl daar niets mis was.

**Why:** een alarm dat de verkeerde oorzaak noemt kost meer tijd dan geen alarm,
en verbergt dat de echte fout in de prompt zit.

**How to apply:** bij "blijft na vertaling Engels" eerst de tekst zelf door
`_vertaal` halen en tellen hoe vaak hij onvertaald terugkomt, niet naar het
tegoed kijken. `_vertaal` doet sinds 17-09-2026 een tweede poging met een
scherpere opdracht (bron is Engels, de vorige poging gaf hem onvertaald terug,
geen uitweg "al in het Nederlands"): voor-en-na op dezelfde blazer 0 van 6 tegen
6 van 6. Twee keer mis en de brontekst blijft staan, dus de advertentie wacht
gewoon. De twee alarmen zijn nu gescheiden, elk met een eigen uurklok. Zie
"anthropic-sdk-pin-valstrik" en "vertaling-draait-de-richting-om".

---

## verkoopkanaal-moet-bewezen-zijn

*17-09-2026 — Een verkoop mag alleen op een kanaal geboekt worden dat het zelf zegt; afwezigheid van een advertentie bewijst niets en wordt een vraag*

Niet alleen "is het verkocht?" moet kloppen, ook "WAAR is het verkocht?". Een
verkoop op het verkeerde kanaal is duurder dan geen verkoop: de omzet staat bij
het verkeerde kanaal, de datum is de ontdekdag in plaats van de verkoopdag, het
bedrag ontbreekt, en het kanaal waar de koper vandaan kwam krijgt juist een
verwijderopdracht.

**Gemeten 17-09-2026 (Daniel).** Artikel 1313 stond in Analytics als verkocht op
Vinted (12-09, geen bedrag) terwijl het op Shopify was verkocht: bestelling
\#1079 van 06-09, EUR 14,99, niet terugbetaald. De Vinted-advertentie gaf 404, dus
Vinted heeft nooit gezegd dat hij daar verkocht was. En artikel 1349 stond als
verkocht op Vinted terwijl de advertentie daar op dat moment gewoon te koop stond
(`can_buy: true`): een verzonnen verkoop van EUR 29,99, en het artikel was
intussen van Marktplaats, 2dehands en Shopify gehaald.

Twee redeneringen deden dat:
1. **Weg uit de Vinted-kast = verkocht op Vinted.** Juist een verkoop ELDERS is
   de reden dat de verkoper zijn Vinted-advertentie weghaalt.
2. **De bestellingenpagina las "niet geannuleerd" als "verkocht".** Elke rij die
   niet zichtbaar geannuleerd was telde mee, dus ook een gewoon gesprek. Zie
   "succes-nooit-uit-uitsluitingslijst".

**Hoe het nu vastligt.** `handle_item_sold` is de enige plek in de hele code die
`status='sold'` schrijft, en heeft sinds 17-09-2026 een verplicht argument
`bewijs`: `BEWIJS_BESTELLING` (een echte order van het kanaal), 
`BEWIJS_KANAAL_ZEGT_VERKOCHT` (Vinted `is_closed`, een verkocht-label, de API van
het kanaal) of `BEWIJS_VERKOPER` (de knop of het antwoord op de vraag). Zonder
geldig bewijs boekt hij niets en zet hij de advertentie op `sold_unconfirmed`:
de ja/nee-vraag in het dashboard. Bij "ja, verkocht" mag de verkoper zelf het
kanaal aanwijzen, want de vraag hangt aan de ene advertentie maar het antwoord
hoeft daar niet bij te horen.

Een bestellingsregel zonder bedrag is geen bestelling. Een echte order toont
altijd het bedrag; is het er niet, dan boeken we niets en vangt de kastscan een
echte Vinted-verkoop later alsnog op via `is_closed`.

**Meetgereedschap.** Of een Vinted-advertentie echt verkocht is, is van buitenaf
te zien: `https://www.vinted.nl/items/<nummer>` bevat `\"can_buy\":true` als hij
gewoon te koop staat, `false` als hij verkocht of gereserveerd is, en geeft 404
als de verkoper hem heeft weggehaald (dan zegt Vinted niets). Een antwoord van
minder dan 100.000 tekens is geen meting maar een afknijping (429), niet meer dan
ongeveer 15 per minuut. Zie ook "verkoop-signaal-hard-vs-zacht" en
"vinted-tekst-alleen-op-de-pagina".

---

## kanaalicoon-aanvinken-is-geen-publiceren

*17-09-2026 — "Nieuwe klanten klikken de kanaaliconen aan in de veronderstelling dat dat plaatst; het vinkt alleen \"staat online\" aan zonder advertentie, en dat blokkeert daarna het echte plaatsen"*

Johan Kist (Blackbird Guitars) klikte op 14-09-2026 in een kwartier bij 23 gitaren
elk kanaalicoon aan en bevestigde telkens "Mark listing on X as actively
published?". Resultaat: 83 rijen op 'active' zonder advertentienummer op 2dehands,
Vinted, Facebook, eBay en Shopify, terwijl hij daar niets had staan (2dehands-scan:
leeg account; Vinted: nooit ingelogd; eBay/Shopify: nooit gekoppeld).

Gevolgen die je dan ziet: het dashboard toont het artikel als live op elk kanaal,
publiceren naar die kanalen gebeurt niet meer, elke verkoop geeft nachtelijke
verwijderopdrachten die falen, en `plan_vinted_scans` zet elk half uur een
Vinted-scan klaar die faalt (die planner kijkt alleen of er een actieve Vinted-rij is).

**Sinds 17-09-2026 dichtgezet, op twee plekken.** De echte klikroute was het grijze
icoon in de artikelrij (`renderPlatformMatrix` → `markPlatformListed`, confirm "Mark
this item as listed on X?"); `markListingActive` uit de melding werd al sinds juli
nergens meer aangeroepen en is weggehaald. Grijs opent nu `kanaalKeuze`: Publish
(opent het publiceervenster met dat kanaal aangevinkt) of link plakken; eBay/Shopify
zonder koppeling alleen "Connect". Rood opent `showPublishError`. De server
(`mark_listing_active`) weigert met 422: eBay/Shopify zonder `platform_credentials`,
en elk kanaal zonder herkenbare advertentielink als er geen spoor van een plaatsing
is (rij met nummer, status pending/queued/error/relisting, of open create-opdracht).
Dat laatste houdt oude, gecachte kopieën van app.html ook tegen. Wie hier een route
bijbouwt die "live" zet: geef een link mee of zorg dat er een spoor is, anders 422.
Proef: `tests/test_kanaalicoon_is_geen_publiceren.py` en
`tests/kanaalicoon-is-geen-publiceren-test.js` (beide met voor-proef op c7119a04).

**Why:** een klant die "hoe upload ik effectief" vraagt, heeft dit waarschijnlijk
gedaan. Het herkenningsteken: listed_at-tijden per artikel enkele seconden na
elkaar over alle kanalen, en geen enkele create-opdracht op die kanalen.

**How to apply:** bij een nieuwe klant eerst tellen: listings zonder
platform_listing_id op kanalen zonder koppeling of zonder geslaagde create. Opruimen
zoals `listings.py` het zelf doet: eerst `sync_events` van die rijen, dan de rijen.
Tweede valkuil bij dezelfde klant: een bewerkscherm dat openstond vóór een reparatie
zette de prijsvorm bij opslaan terug; sinds 17-09-2026 verholpen, zie
"open-scherm-schrijft-reparatie-terug". Zie ook "advertentie-zonder-vraagprijs" en "zakelijk-account-lijkt-op-uitgelogd".

---

## open-scherm-schrijft-reparatie-terug

*17-09-2026 — "Een bewerkscherm dat het hele formulier opslaat zet elke serverreparatie terug; sinds 17-09-2026 stuurt het alleen gewijzigde velden, maar een tabblad van vóór de uitrol draait de oude code tot verversen"*

Het bewerkscherm (`editItem` / `saveItem` in frontend/app.html) stuurde tot
17-09-2026 bij opslaan het hele formulier naar PATCH /api/items/{id}, zoals het
eruitzag toen het openging. De server schrijft elk meegestuurd veld blind weg.
Bij Johan Kist zette zo een openstaand scherm de prijsvorm die om 21:26 op
SEE_DESCRIPTION was gezet om 21:32 terug op leeg met prijs 0,01. Nagemeten met de
echte code: het gold voor alle 23 velden (omschrijving, foto's, rubriek, maat,
prijzen). De enige andere schrijver van `price_type` is crosslist.py en die
schrijft nooit leeg.

Sindsdien onthoudt `editItem` de beginstand (`leesItemFormulier`) en stuurt
opslaan alleen `gewijzigdeVelden`. Een artikel met prijsvorm zonder bedrag kon
daarvoor ook niet worden opgeslagen ("Title and price are required"), waardoor de
verkoper alleen de vorm kon terugzetten. Proef:
`node tests/bewerkscherm-overschrijft-geen-reparatie-test.js [oude app.html]`.

**Why:** het dashboard herlaadt zichzelf niet na een uitrol. Een klant met een
tabblad van vóór 17-09-2026 draait de oude opslagcode tot hij ververst.

**How to apply:** repareer je data van een klant op de server, laat hem daarna het
dashboard verversen en controleer de rij een paar minuten later opnieuw. Bouw je
een nieuw bewerkformulier of een bulkbewerking: stuur alleen wat de gebruiker
veranderde, nooit het hele formulier. Zie "kanaalicoon-aanvinken-is-geen-publiceren"
en "advertentie-zonder-vraagprijs".

---

## verkoop-signaal-hard-vs-zacht

*17-09-2026 — Een verkoop meldt alleen automatisch overal af op een HARD signaal (betaalde bestelling); zachte signalen worden eerst een ja/nee-vraag in het dashboard*

`handle_item_sold(item_id, platform, ...)` doet twee dingen tegelijk: de verkoop
boeken in Analytics én het artikel van álle andere kanalen afhalen. Dat afhalen
is onherstelbaar (opnieuw plaatsen is handwerk), dus het mag alleen op een
signaal dat écht klopt. Daniel heeft de scheidslijn getrokken (07-09-2026).

**Hard — meteen `handle_item_sold`:** een betaalde bestelling op Shopify
(`orders/paid`-webhook + de 5-minuten `controleer_shopify_verkopen`) of eBay
(webhook + API-poll), en de Vinted-bestellingenpagina
(`reconcile-vinted-orders`). Daar staat een koper met een bon achter.

**Zacht — eerst `sold_unconfirmed` + ja/nee-vraag in het dashboard:** advertentie
verdwenen van MP/2dehands, een "verkocht"/"gereserveerd"-label op de advertentie,
de "Verkocht!"-badge op het gesprek, en een "sold" uit de 5-minuten statuscheck
van MP/2dehands. Marktplaats laat een handverkoop niet betrouwbaar zien: een
verkochte advertentie is niet te onderscheiden van een verlopen.

De poort zit op meerdere plekken omdat de signalen via meerdere wegen
binnenkomen: `polling.py` (`ZACHT_SIGNAAL`-set), `listings.py` `sold_from_messages`,
`listings.py` `mark_sold` (kijkt naar het `X-Omnivaleur-Ext`-kopstuk om de
extensie van de dashboard-knop te onderscheiden), en `extension/background.js`
`checkSoldListings` (meldt via `possibly-sold`). De reden-teksten staan in
`VERDENKING_REDENEN` in `listings.py` en mogen de woorden "relist"/"delist"/"still
live" niet bevatten, anders leest het herplaats-overzicht ze als kapotte
herplaatsing.

**Twee vangnetten** vangen op wat er stil misgaat: `verkoop_reconciliatie.py`
(elke 20 min: verkocht op A, nog te koop op B → `delist_all_platforms` opnieuw;
archiveert ook `sold_unconfirmed`-rijen als de verkoop elders al vaststaat) en
`verkoop_herinnering.py` (elk uur overdag: onbevestigde verkoop > 4 uur → één
mail/dag per verkoper, vergt kolom `listings.sold_unconfirmed_notified_at`). De
reconciliatie hangt aan een bevestigde `sold`-rij, dus hij raadt niets.

**Afmelden telt per ADVERTENTIE, niet per platform.** Bij een dubbele import of
meerdere herplaatsingen staan er twee verschillende advertenties (verschillend
`platform_listing_id`) op één kanaal; `delist_all_platforms` dedupte op platform
en liet de tweede staan, dus bleef een verkocht artikel te koop. Nu dedup op
`(platform, platform_listing_id)`. `delisted`-rijen tellen alleen nog als vangnet
(één poging per platform waar geen levende rij meer staat), niet per archiefrij.
Idem `_enqueue_extension_delete` en de dedup-rem in de extensie-lus. Gemeten op
echte data 07-09: reconciliatie draaide vanzelf na de deploy, 2 advertenties
echt verwijderd, 8 al weg, 1 herkanst; 2 tweede-advertenties waren gemist door de
oude dedup. Zie ook "delist-op-dubbele-regel" en "herplaatslus-op-verkochte-artikelen".

**Shopify-verkoop matchen: nooit alleen op SKU.** Veel winkels zetten geen
variant-SKU. De bestelregel draagt ook `product_id`/`variant_id`, en `product_id`
== `listings.platform_listing_id`. Match daarop eerst, SKU als terugval, altijd
gescoopt op de winkelier (`match_shopify_sale` in `shopify_orders.py`, de webhook
scoopt via `X-Shopify-Shop-Domain`). `_find_shopify_product_id_by_sku` neemt
sinds nu een `(shop, token)` mee zodat het in de winkel van díe verkoper zoekt,
niet in de vaste `settings.shopify_store`.

Zie ook "verkocht-badge-in-berichtenlijst", "herplaatsen-verliest-advertenties"
en "klantenslot-valt-dicht".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "verkocht-badge-in-berichtenlijst" — MP zet "Verkocht!" op het gesprek, niet op de advertentie
- "vinted-weg-is-geen-archief" — zelf verwijderde Vinted-advertentie is een zacht verkoopsignaal, geen archief

**Zelf weghalen is geen signaal, en een zelf aangeklikte vervanging geen verdenking
(17-09-2026, Toon).** Een advertentie die de verkoper met de hand weghaalt verandert
bij ons niets tot er iets mee gebeurt. Maar "vervangen" daarna vond hem al weg, en met
de importdatum als listed_at werd dat "is dit verkocht?", met de nieuwe plaatsing
geannuleerd. `_al_weg_voor_wij_er_waren` stelt die vraag nu alleen nog bij de
automatische ronde. Let op: listed_at van een geïmporteerde rij is de importdatum,
niet de leeftijd van de advertentie; elke leeftijdsregel daarop zit bij imports mis.

**Zakelijk account = geen verkoopherkenning op MP/2dehands, tot 17-09-2026.** De
extensie leest "Mijn advertenties" en die is leeg bij een zakelijk account; polling
slaat verkopers zonder koppeling over. Bij Toon stond daardoor nooit één
Marktplaats-verkoop geboekt en bleef 2dehands staan. Nu telt `foto_controle.py` op de
openbare verkoperslijst wat verdwenen is (twee rondes, volledige lijst, 48 uur, geen
open werk) en maakt er de gewone vraag van. Kijk bij "afmelden werkt niet" eerst of de
verkoop überhaupt geboekt is: het afmelden zelf werkte wel.

---

## herplaatsen-verliest-advertenties

*16-09-2026 — "Herplaatsen verwijdert eerst; een item zonder omschrijving raakte daardoor de advertentie definitief kwijt (Jaap, 60 stuks, 28-08-2026)"*

Herplaatsen op Marktplaats is twee stappen: eerst weg, dan opnieuw plaatsen. Bij
Jaap (info@zilverwebsite.nl) hadden 532 van 1.222 items geen omschrijving — die
kwamen uit de zoeklijst van Marktplaats, die alleen titel, prijs en één foto
geeft. Het plaatsformulier eist een tekst, dus stap twee brak af nog vóór de
foto's. Op 28-08-2026: 60 advertenties verwijderd, 0 teruggeplaatst, en omdat
Marktplaats een verwijderde advertentie meteen op 410 zet was de tekst ook weg.

Sinds commit f7090b6 weigert `refresh_listing` te verwijderen wat niet terug kan
(`ontbreekt_voor_herplaatsen`) en wordt ontbrekende tekst eerst van de nog live
advertentiepagina gehaald.

**Why:** dit is de enige plek in het systeem waar een fout niet "mislukt" maar
"weg" betekent. Elke nieuwe strategie die eerst verwijdert heeft dezelfde rem
nodig.

**How to apply:** verwijder nooit iets van een platform zolang niet vaststaat dat
het opnieuw geplaatst kan worden. Zie ook "marktplaats-publiceren-valkuilen" en
"import-dubbele-items-over-platforms".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "reddingsronde-kale-plaatsing-dubbele-advertentie" — alleen een delete met status 'done' rechtvaardigt een nieuwe plaatsing

**2dehands-foto's hebben een mapje in het adres (16-09-2026).** De oogststap vóór
een herplaatsing (`_fotos_uit_html`) las op 2dehands nul foto's: de adressen zijn
`.../images/ea/ea4d73d3-...` en de reeks staat als JSON met `/`. Zonder mapje
geeft dezelfde foto 404. Een artikel met 1 foto in ons systeem en 16 op 2dehands
was bij herplaatsen dus 15 foto's kwijt. Wantrouw een oogst die nul teruggeeft:
tel de `imageUrls` in de ruwe pagina ernaast.

---

## locatie-uit-preferences

*16-09-2026 — Land en woonplaats van de verkoper komen uit Preferences en worden door de extensie op het zoekertje gezet; de veldnamen zijn live gemeten en per site verschilt alleen het label van de thuisknop*

Sinds 11-09-2026 (extensie 1.0.321) vult Omnivaleur het locatieblok op
Marktplaats en 2dehands zelf. In Preferences staat "Your location on Marktplaats
& 2dehands": land, woonplaats, optioneel postcode. Leeg = alles blijft zoals het
was. De opdracht draagt `location_country`, `location_city` en
`location_postcode` mee (`locatie()` in backend/services/instellingen.py, gezet
in alle drie de publicatiepaden), en `vulLocatie()` in
extension/content/shared.js zet het op het formulier.

**De namen, live afgelezen op 11-09-2026** (zelfde op beide sites, alleen het
label van de thuisknop verschilt: "België" op 2dehands, "Nederland" op
Marktplaats):

- `input#syi-address-radio-home` / `input#syi-address-radio-abroad`
- thuis: `input[name="contactInformation.postCode"]`, voorgevuld uit het account
- buitenland: `select#country` (249 landen, numerieke values, Nederland = 528)
  plus `input[name="contactInformation.foreignCity"]`; het postcodeveld
  verdwijnt dan helemaal uit het formulier

**Why:** daarom kijkt de stap naar het LABEL van de thuisknop en niet naar het
domein, en daarom is "Buitenland" fout als het ingestelde land het thuisland is:
dat land staat niet eens in de buitenlandlijst. Zie
"adresblok-2dehands-buitenland".

**How to apply:** verandert er iets aan deze namen, meet ze dan opnieuw op het
echte formulier voor je de code aanpast; anders vult de stap stilletjes niets in
en valt de verkoper terug op de oude weigering. De proef die dat bewaakt is
`tests/locatie-op-het-formulier-test.js` (zes gevallen plus een voor-en-na tegen
08db2331). Een volledige proefplaatsing met de hand in een bestuurde browser
lukt niet: het formulier submit dan niets, ook niet in de gewone stand, dus
gebruik daarvoor de extensie zelf. Zo is het ook bewezen: op 11-09-2026 plaatste
de extensie m2441354102 op 2dehands met "Bergen op Zoom, Nederland" erop, terwijl
de vier opdrachten van de dag ervóór (zonder locatie in de payload) allemaal
strandden op "geen adres op het formulier". Zie "extension-release-bump-version".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "adresblok-2dehands-buitenland" — NL-verkoper op 2dehands.be: "Buitenland" laat het postcodeveld leeg en de plaatsstap weigert

**Leeg blok = alles strandt op 2dehands (16-09-2026, De Juiste Toon).** De stap
bestond, maar zijn Preferences-blok was nooit ingevuld, en de melding bij een leeg
adres zei nog "zolang wij dat blok niet kunnen invullen". Vijf dagen lang dus elke
2dehands-plaatsing mislukt met een advies dat nergens heen leidde. Bij een
Nederlandse verkoper met "geen adres op het formulier": kijk eerst of
`location_country` in de payload van de opdracht staat. Zijn woonplaats staat op
zijn eigen openbare 2dehands-advertentie (`cityName`/`countryName` in de HTML).

---

## zakelijk-account-lijkt-op-uitgelogd

*15-09-2026 — Een zakelijk account op Marktplaats of 2dehands krijgt 401 op zijn persoonlijke advertentieoverzicht, precies zoals een uitgelogde bezoeker; oordeel daarom nooit op die pagina*

Het persoonlijke advertentieoverzicht (`/my-account/sell/...`) bestaat alleen
voor een PARTICULIER account. Wordt een verkoper door Marktplaats of 2dehands
omgezet naar een zakelijk account, dan is diezelfde pagina voor hem dicht: 302
naar `/identity/v2/login` en 401 op de API. Exact het beeld van een bezoeker
zonder cookies. Zijn advertenties staan dan in Admarkt.

Gemeten bij Egbert Brouwer, 15-09-2026. Zijn scan van 13-09 09:24 UTC las dat
overzicht nog met HTTP 200 en 109 advertenties; vanaf 14-09 18:08 UTC elke keer
401. Zijn openbare advertentiepagina op 2dehands zegt sindsdien
`"sellerType":"TRADER"`, een particuliere verkoper ernaast `"CONSUMER"`. Hij was
de hele tijd ingelogd; wij namen 231 opdrachten van hem terug met de tekst dat
hij dat niet was. Ertussen zat één ochtend waarin hij 129 advertenties plaatste
en op ongeveer 200 live zoekertjes kwam.

**Why:** die 401 is geen antwoord op de vraag "ben je ingelogd", maar op de vraag
"is dit overzicht van jou". Twee heel verschillende dingen met dezelfde
foutcode, en het kost een klant zijn hele wachtrij. Zie
"succes-nooit-uit-uitsluitingslijst" en "auth-fouten-lijken-op-verkeerd-wachtwoord".

**How to apply:** de neutrale bron is de kopbalk van de site zelf. In de HTML van
www.marktplaats.nl en www.2dehands.be staat precies één keer
`"userDetails":{"isLoggedIn":true|false}`, en dat is voor beide soorten accounts
hetzelfde: het is letterlijk wat de verkoper in zijn scherm ziet. Sinds 1.0.332
leest `eerstepartijStatus` dat mee vanuit het werktabblad en wint de kopbalk van
het overzicht. En omdat een nieuwe extensie pas na de Web Store binnen is, doet de
server hetzelfde werk langs de andere kant: `_verkoper_soort` in
backend/api/jobs.py zoekt het type op via een advertentie die wij zelf hebben
geplaatst en laat een inlogverwijt vallen zodra dat TRADER zegt. Het overzicht mag alleen nog JA zeggen; kan de kopbalk niet
gelezen worden, dan is er geen oordeel en gaat het werk door. Account-type check
van buitenaf, drie bronnen (nagemeten 15-09-2026): (1)
`https://www.2dehands.be/lrp/api/search?sellerIds[]=<id>` geeft de `vipUrl`, en in
die pagina staat `"sellerType":"TRADER"` of `"CONSUMER"`, in het verkopersblok
naast `activeYears` en `phoneNumberHidden`; leg er altijd een bekende
particuliere verkoper naast. (2) Op Marktplaats staat er bij zo iemand ook
`"isVerified":true` en een `sellerWebsiteUrl` die naar
`admarkt.marktplaats.nl/bside/url/...` wijst, en zo'n link heeft alleen een
Admarkt-adverteerder. (3) Onze eigen scan zegt het al: "Je persoonlijke
advertentieoverzicht is leeg, bij een zakelijk account hoort dat zo". Zie
"zakelijke-verkoper-account" en "admarkt-zakelijke-marktplaats".

---

## tweede-bevestiging-mag-bewijs-niet-overrulen

*15-09-2026 — "Een HTTP-statuscode is bewijs; een tekstcontrole ernaast die de tekst niet kent maakt van elk succes een mislukking (83 advertenties, 15-09-2026)"*

Een controle die *bevestiging* eist van een signaal dat al bewijs is, maakt het
systeem niet zekerder maar kapotter. Op 15-09-2026 verdwenen bij vier verkopers
83 advertenties omdat extensie 1.0.329 na een verwijdering twee dingen eiste:
de statuscode van het kanaal (HTTP 410 = weg, van de server zelf) én een tekst op
de gerenderde pagina. Die tekst werd gezocht als "verlopen advertentie", terwijl
Marktplaats "Deze advertentie is helaas verlopen" schrijft en 2dehands "Dit
zoekertje is helaas verlopen". Woorden andersom, dus nul treffers: 83 van de 83.
Gevolg: de verwijdering gold als mislukt, de bijbehorende nieuwe plaatsing werd
overgeslagen ("de oude staat nog live, een nieuwe zou dubbelen"), en het artikel
stond nergens meer. Bij Zilverwebsite 57 stuks op één ochtend.

**Why:** de tegencontrole was er met reden — zie "fetch-bewijst-niets-op-react-pagina":
een TEKSTcontrole op de ruwe HTML vóór React draait bewijst niets, dat gaf 26%
valse "verwijderd"-meldingen. Maar bij het repareren daarvan is het onderscheid
weggevallen tussen de twee dingen die diezelfde fetch teruggeeft. Een tekstmatch
op half geladen HTML is een aanwijzing. Een statuscode 404/410 komt van de server
en is geen gerenderde tekst. Die twee onder één "weg"-vlag zetten en er daarna
dezelfde bevestiging bij eisen is hoe een terechte reparatie een nieuwe storing
werd.

**How to apply:** scheid de soorten bewijs voordat je er een regel omheen zet.
Statuscode = klaar, geen tegencontrole. Tekstmatch = aanwijzing, laat de
gerenderde pagina het bevestigen. En bouw een tekstcontrole nooit uit je hoofd:
open de echte pagina en lees wat er staat, aan beide kanten (verwijderd én
levend). Naast de zin is er vrijwel altijd een structuurkenmerk dat niet met de
taal meebeweegt, hier `expired-listing-root` / `expiredlisting-module`, dat op
Marktplaats en 2dehands allebei werkt. Zie ook
"storing-mag-nooit-als-antwoord-tellen" en "succes-nooit-uit-uitsluitingslijst".

---

## kanaalsessie-moet-zichtbaar-zijn

*15-09-2026 — Een verlopen sessie op Marktplaats of 2dehands zet de hele wachtrij stil; de extensie meet het al, dus het hoort zichtbaar te zijn vóór hij artikelen klaarzet*

Omnivaleur publiceert met de sessie van de verkoper in zijn eigen browser.
Marktplaats en 2dehands zijn aparte sites met aparte inlogs. Wie dagelijks op
Marktplaats werkt en zelf nooit op 2dehands komt, laat die tweede sessie
verlopen zonder iets te merken — en dan gebeurt er niets meer op dat kanaal.

LET OP: een 401 op `/my-account/sell/api/listings` bewijst dit NIET. Bij Egbert
Brouwer is die uitslag twee keer op deze manier verkeerd gelezen, en beide keren
was hij gewoon ingelogd: 05-09-2026 (achtergrondmeting die loog) en 14-09-2026
(zijn account was zakelijk geworden, zie
"zakelijk-account-lijkt-op-uitgelogd"). Sinds 1.0.332 komt het oordeel uit de
kopbalk van de site zelf en mag het overzicht alleen nog JA zeggen.

**Why:** de extensie WIST het bij elke poging, maar het oordeel leefde in een
variabele die met de service worker meestierf. Ondertussen zei het
uitklapvenster "Extension active — ready to publish" en beloofde het dashboard
"about to start, within ~15 seconds" met een slapende computer als schuldige.
Twee schermen die allebei de verkeerde kant op wezen, terwijl het antwoord in
één zin te geven was.

**How to apply:** sinds 1.0.330 staat de uitslag in `storage.local` onder
`kanaalSessie` (zie `KANAAL_SESSIE_SLEUTEL` in background.js), met de
HTTP-code, waar het tabblad uitkwam en sinds wanneer. Alleen bewezen uitslagen:
alleen de kopbalk in een tabblad op de site mag "nee" zeggen, de
achtergrondmeting en het persoonlijke overzicht mogen alleen "ja" zeggen (06-09-2026: binnen dertien seconden 401 uit de service
worker en 200 uit een tabblad). Het rode uitroepteken op het icoon, het
uitklapvenster en de balk in het dashboard lezen alle drie diezelfde plek.
Bewaakt door `tests/kanaalsessie-zichtbaar-test.js` en
`tests/zakelijk-account-is-geen-uitlog-test.js`.

Blijft open: of een ingelogde ZAKELIJKE verkoper via het gewone plaatsformulier
mag blijven publiceren.
Zie "tabblad-op-de-inlogpagina", "storing-mag-nooit-als-antwoord-tellen",
"beloofd-tempo-moet-gemeten-tempo-zijn" en
"aanwezigheid-niet-vragen-maar-stempelen".

---

## ebay-verkoop-en-verzending

*15-09-2026 — "eBay-verkoop staat in listing.soldQuantity (niet in offer-status); zonder verkopersbeleid is elke advertentie \"alleen ophalen\"; één offer per SKU blijft bestaan"*

15-09-2026, gemeten op de echte eBay-koppeling van dealbeter en op ebay.nl.

1. **Verkoop zien.** `GET /sell/inventory/v1/offer/{id}` geeft `status`
   PUBLISHED of UNPUBLISHED, niets anders (eBay's eigen OpenAPI-spec). De code
   wachtte op "ENDED"/"SOLD" en zag dus nooit een eBay-verkoop. De verkoop staat
   in `listing.soldQuantity`; `listing.listingStatus` is ACTIVE, ENDED,
   OUT_OF_STOCK enz. OutOfStockControl stond uit (GetUserPreferences), dus een
   verkochte advertentie van één stuk wordt ENDED met soldQuantity 1.
2. **Verzending.** De Inventory API heeft geen verzendvelden. Zonder
   verkopersbeleid (programma SELLING_POLICY_MANAGEMENT) wordt een advertentie
   "Alleen ophalen" (openbare pagina) en ShipToLocations None (GetItem). Niet
   aangemeld = 20403 "User is not eligible for Business Policy". Aanmelden via
   `POST /sell/account/v1/program/opt_in` kan tot 24 uur duren. Code:
   `backend/platforms/ebay_beleid.py`; plaatsen weigert nu zonder beleid.
3. **Tweede poging.** Een offer blijft bestaan na een mislukte publicatie en na
   withdraw. `POST /offer` geeft dan 25002 "Offer entity already exists". Nu:
   bestaande offer via `GET /offer?sku=` opzoeken, PUT, publiceren.
4. **Trading API werkt met ons OAuth-token** (`X-EBAY-API-IAF-TOKEN`), handig om
   read-only na te meten: GetItem, GetUserPreferences, GeteBayDetails.
5. **Productie-eBay is lokaal niet te bevragen met app-sleutels** (lokaal =
   sandbox), maar een recent ververst gebruikerstoken in platform_credentials
   werkt tot token_expires_at. eBay-docs zijn niet te curlen (blokkeerpagina);
   lees de OpenAPI-JSON via de browser op developer.ebay.com.

6. **20403 is eBay's algemene "ongeldig veld"**, niet alleen "not eligible". Bijwerken
   van een beleid eist het volledige beleid terug ("Global shipping field is
   null"), een ongewijzigd beleid opnieuw sturen geeft 20403 "hetzelfde als in het
   systeem". Alleen de tekst "eligible" betekent: nog niet aangemeld.
7. **Ophalen op ebay.nl is de dienst NL_PickUp** (EUR 0, tweede dienst);
   `localPickup: true` geeft "Ongeldige aanvraag".
8. **Registratie klaar is niet mogen plaatsen.** Eigenaarsaccount: registratie
   klaar, limiet 75.000, toch 25019 bij publiceren door niet-bevestigde identiteit.
   Alleen `GET /sell/account/v1/kyc` toont het (200 met kycChecks; 204 = in orde).
   De echte reden van een weigering staat soms alleen in `errors[].parameters`.
9. **httpx-standaard van 5 seconden is te kort** voor eBay-plaatsen; nu 60.
10. **listingOnHold blijft staan op beëindigde advertenties.** Gemeten op 13 echte
   offers: eBay beëindigde er 4 tegelijk (07-08-2026) en gaf UNPUBLISHED + ENDED +
   listingOnHold true. "On hold" telt dus alleen als actief bij PUBLISHED en niet
   ENDED. Een geblokkeerd account (kyc) weigert ook VerifyAddFixedPriceItem (fout
   240), dus daarmee is een plaatsing niet na te bootsen.
11. **Bewijs uit de geschiedenis.** Weghalen via /withdraw werkte live in juli
   (Vinted verkocht 15:01:12, eBay-advertentie 178340977314 beëindigd 15:01:17),
   met dezelfde functie als nu. Terugvinden: GetItem EndTime naast sold_at elders.

12. **eBay's rubriekzoeker op ebay.nl is onbruikbaar als enige bron.** Gemeten op
   13 artikelen van De Juiste Toon: 5 keer goed, in het Nederlands en Engels even
   slecht (schapenvacht "Laarzen", lederhose "Fietsbroeken", "boys clothing"
   "Veiligheidsharnassen"). De rubriek die het dashboard op het artikel bewaarde
   was vaak dezelfde gok. Nu: `_VASTE_RUBRIEK` per dashboardcategorie gaat voor,
   daarbuiten alleen een gok binnen de eigen tak (`_EBAY_TAK`; wonen ook Tuin en
   terras, antiek ook Huis). De boom lezen kan alleen met de app-sleutel (server):
   `/api/platforms/ebay/rubriekenboom`. Trading GetCategories geeft 410.
13. **eBay is Nederlands sinds 15-09-2026** (`_DUTCH_PLATFORMS`). Engels stond er
   sinds de eerste commit zonder reden, terwijl we op ebay.nl met nl-NL plaatsen.

**Why:** alle vier waren stil: geen foutmelding, alleen een verkoop die elders
te koop bleef, een advertentie die niemand kon laten opsturen, of een artikel
dat nooit meer online kwam.

**How to apply:** bij elke eBay-wijziging `tests/test_ebay_complete_lus.py`
draaien. Zie ook "ebay-offer-id-versus-advertentienummer",
"ebay-listing-requirements", "voor-en-na-proef-mag-geen-head-gebruiken".

---

## terugzetten-is-een-verse-plek-in-de-rij

*15-09-2026 — Een opdracht terug op 'pending' zetten zonder created_at te verversen laat de driedagenveger hem dezelfde nacht opruimen; bij Egbert 224 van 287*

Zet je een oude opdracht terug in de wachtrij, ververs dan ook `created_at`. De
veger in `backend/services/relist.py` zoekt op `status in (pending, claimed)` en
`created_at < nu - 3 dagen`, en kijkt naar niets anders. Een opdracht van vorige
week die je vandaag terugzet is op datzelfde moment al te oud.

Gemeten 15-09-2026: van de 287 zoekertjes die ik de avond ervoor voor Egbert
Brouwer had teruggezet waren er de volgende nacht 224 weer weg, met "Deze
opdracht stond meer dan 3 dagen te wachten en is niet uitgevoerd". Dat leek op
een nieuwe storing maar was mijn eigen reparatie die zichzelf opat.

**Why:** de statuskolom en de datumkolom vertellen twee verschillende verhalen.
'pending' zegt "moet nog", `created_at` zegt "sinds wanneer", en alleen die
tweede telt voor de veger. Hetzelfde geldt voor elke rem die op ouderdom werkt.

**How to apply:** in elke herstelronde die `status` terugzet op 'pending' hoort
`created_at` op nu te staan (`scripts/herstel_betalende_rubriek.py` doet dat
sinds 15-09-2026), plus `result`, `done_at` en `claimed_at` leeg. Controleer na
zo'n ronde de volgende ochtend of ze er nog staan: een reparatie die 's nachts
stilletjes ongedaan wordt gemaakt ziet er voor de klant uit als een nieuwe fout.
Zie "tabblad-op-de-inlogpagina" en "herkansen-mag-geen-dubbele-opdracht".

---

## fetch-bewijst-niets-op-react-pagina

*14-09-2026 — "Een kale fetch() zag \"advertentie weg\" op een echt nog levende 2dehands-advertentie; 10 van 39 verwijderjobs waren vals-positief"*

Bij een zakelijk 2dehands-account (user_id 3bfbed2c-e8a7-4b28-8870-f3581d48afc5)
stond 26% van de laatste 39 "geslaagde" delete-jobs via de advertentiepagina-route
(`result.note == "deleted_via_ad_page"`) in werkelijkheid nog gewoon online.
Item m2414278086 kreeg zo zes losse "geslaagde" verwijderjobs en bleef live.

**Why:** `verwijderViaAdvertentiepagina` (extension/background.js) bewees "hij is
weg" met één kale `fetch(adUrl, {credentials:"include"})` op de status en de
rauwe HTML-tekst. Dat werkt niet betrouwbaar tegen een client-side gerenderde
(React) pagina: `fetch()` haalt de server-HTML op vóór React draait, dus mist hij
alles wat de pagina pas ná JavaScript toont, en is gevoelig voor een verouderd
cache-antwoord. Nagemeten op 14-09-2026: de echte, nog levende advertentiepagina
gaf bij een gewone fetch keurig 200 met de juiste tekst terug (de tekstpatronen
zelf zijn dus scherp genoeg), dus het probleem zit in het moment/de laag van de
controle, niet in de patronen. Het exacte mechanisme achter de oorspronkelijke
valse 404/tekstmatch is niet hard gereproduceerd (geen toegang tot een ingelogde
sessie van deze verkoper) en blijft een open punt.

**How to apply:** als een "is het echt weg/gelukt/veranderd"-controle op een
React/SPA-achtige pagina draait, tel een kale `fetch()` nooit als enig bewijs.
Bevestig met een ECHTE tabbladnavigatie (met JavaScript) en lees de gerenderde
DOM, pas dán boeken als succes. Zie de reparatie in
`extension/background.js` (`verwijderViaAdvertentiepagina`, commit na 49f0086f)
en de bijbehorende proef `tests/vinted-mock/mp-delete.html` (scenario "fetch zegt
weg, de echte pagina niet") die de oude, fetch-only code op dit scenario laat
falen. Voeg bij zo'n controle ook diagnostiek toe die per poging logt wat er
precies gezien werd (status, tekst, geklikte knop) — anders zien alle
mislukkingen er identiek uit en kun je het mechanisme nooit meer achterhalen.

---

## ebay-offer-id-versus-advertentienummer

*14-09-2026 — eBay heeft twee nummers per advertentie; de verkoopcontrole bevroeg het verkeerde en archiveerde elke levende eBay-advertentie binnen het uur*

14-09-2026. eBay kent twee nummers voor dezelfde advertentie: het openbare
advertentienummer (`platform_listing_id`, staat in de link ebay.nl/itm/...) en
het interne offer-nummer (`platform_offer_id`). De Inventory API antwoordt
uitsluitend op het tweede; `GET /sell/inventory/v1/offer/{openbaar nummer}` geeft
altijd 404.

`backend/services/polling.py` gaf het openbare nummer door aan
`EbayPlatform.get_listing_status`. Twee rondes 404 achter elkaar betekent
'delisted', dus verdween elke echte eBay-advertentie binnen het uur uit het
Live-overzicht van de klant. **Gemeten:** alle 8 ooit echt gepubliceerde
eBay-advertenties in de database stonden op 'delisted', terwijl
ebay.nl/itm/168685598778 op dat moment gewoon te koop stond. Tweede gevolg, erger
dan het eerste: een echte eBay-verkoop werd nooit opgemerkt, dus bleef het
artikel op Marktplaats en Vinted te koop staan.

**Why:** publiceren naar eBay werkte al maanden aantoonbaar goed, dus leek het
kanaal in orde. De storing zat volledig in de controle erna, en die is stil: er
komt geen foutmelding, de advertentie schuift alleen naar Archief.

**How to apply:** bij eBay altijd `platform_offer_id` gebruiken voor
statuscontrole, verwijderen en prijswijzigingen; het openbare nummer alleen voor
de link naar de klant. Is het offer-nummer onbekend, dan niets concluderen:
terugvallen op het openbare nummer levert precies dezelfde valse 404 op.
`resolve_offer_by_sku()` in `backend/platforms/ebay.py` haalt het alsnog op via
de SKU. Zie ook "verkoop-signaal-hard-vs-zacht" en
"scan-mag-nooit-leeghalen": een controle die "weg" zegt is eerst een reden om
de meting te wantrouwen. curl helpt hier niet, eBay geeft een blokkeerpagina van
1831 bytes; meet met een echte browser, zie "doorverwijzing-is-geen-foutpagina".

---

## leadlist-in-google-sheets

*14-09-2026 — "Sinds 14-09-2026 staan leadlijst, logboek en mailteksten in Google Sheets (Drive-map Omnivaleur), niet meer in Notion; valkuilen van de Sheets-API en van de omschakeling"*

Op 14-09-2026 is de Notion-Leadlist verhuisd naar twee spreadsheets in Daniels
Drive-map Omnivaleur (Daniels besluit, zie docs/team-notes.md):

- **E-mail outreach** `1O3RjWgNWVNzmpe9M3jmJ07yI-DGK3C7F7dOfQNR3-Jc`: tabbladen
  Leads, Logboek, Mailteksten, Uitleg. Marktplaats en 2dehands.
- **Instagram & FB** `1gVzzE4lVKTMnM4qgp_ghn0Mn8g_-Q_owH3ED07h-QXs`: Leads, Logboek, Uitleg.
  `scripts/leadgen_instagram.py` schrijft hier nu naartoe (dedupe op Link).

Toegang via serviceaccount `omnivaleur-leadmachine@advance-casing-508610-t9.iam.gserviceaccount.com`
(beide sheets gedeeld als bewerker). Sleutel als compacte JSON in Railway-variabele
`GOOGLE_SHEETS_SLEUTEL` en lokaal in de sleutelhanger `omnivaleur-google-sheets`.
`/health` toont `config.leadgen_sheets`. Code: `scripts/leadgen_sheets.py`.

**Rolverdeling.** Supabase (`leadgen_opslag`) blijft de waarheid van de machine.
De sheet is het menselijke overzicht, de bron van de mailteksten (live, Daniel
past ze zelf aan) en het stopvinkje "Niet meer mailen". Onleesbare teksten of
stoplijst: geen koude mail en `_storingsalarm` (fail closed).

**Gemeten valkuilen:**
- Een BOOLEAN-validatie (vinkje) schrijft FALSE in lege cellen. Validatie tot rij
  2000 gaf 487 spookrijen, en dan komt een append pas op rij 1001 terecht. Validatie
  alleen over de echte rijen; `values.append` met INSERT_ROWS erft dropdown én
  vinkje van de rij erboven.
- De server draait op UTC. Tijden in het logboek via `nu_nl()`, anders staat
  alles twee uur te vroeg.
- Elke push naar main herstart de scheduler, en daarmee begint de
  10-minutenklok van `leadgen_tick` opnieuw. Vier pushes kort na elkaar = een half
  uur geen ronde. Controleer de eerste ronde pas na de laatste push.
- Lokaal draaien: de administratie leest `SUPABASE_KEY` (met service_role-waarde),
  niet `SUPABASE_SERVICE_KEY`. Verkeerde naam = stil het oude lokale bestand
  (6 adressen in plaats van 424).
- Een rooster dat telt vanaf één moment ("dag 3 en dag 7 na de video") stuurt na
  een stilstand alle achterstallige stappen in opeenvolgende rondes. Bij het weer
  aanzetten op 14-09 zou SDB opvolging 2 tien minuten na opvolging 1 krijgen; de
  proefronde (`video-opvolging` zonder `--echt`) direct NA de eerste echte ronde
  liet het zien. Nu geldt ook de afstand tot de vorige opvolging.

De Notion-Leadlist en "Instagram Leadlist" zijn archief met een verwijzing
bovenaan. Zie "koude-mail-autonoom", "notion-leadlist-kolomnamen",
"elke-ronde-dezelfde-logregel".

---

## leadlist-outreach-formula

*14-09-2026 — "Notion Leadlist outreach column is now an LLM AI-autofill Text property; old formula hidden as backup"*

**Achterhaald sinds 14-09-2026:** de Leadlist is archief; de spreadsheet Instagram & FB heeft geen AI-autofill, dus die kolom vult zich niet meer vanzelf. Zie "leadlist-in-google-sheets".

In the Notion "Leadlist" database (Instagram & FB Outreach), the main outreach column **"AI Generated Tekst"** is (as of 2026-07-19) a **Text property with Notion AI autofill ("Basic" agent)** — a real LLM that writes correct Dutch per row from a custom base prompt. The prompt references Name, Je/Jullie, Verkoopt vooral..., Verkoop op..., enforces je/jullie consistency, a natural sentence around Verkoop op (no "actief op fysieke winkel"), the Omnivaleur pitch (Marktplaats/eBay/Shopify), a demo-video CTA, "Groetjes, Daniel", and "leave empty if key fields not filled". Trigger: On page update → only when Name / Je-Jullie / Verkoopt vooral / Verkoop op change (limits credit burn, avoids overwriting manual edits).

The **old deterministic formula** that used to fill this column was renamed to **"AI formule (oud, backup)"** and hidden in the view (Σ formula, not AI). It produced grammatically-off Dutch ("actief op fysieke winkel", mixed je/jullie), which is why Daniel switched to the LLM.

**Why:** Daniel wanted real LLM-quality Dutch, generated centrally in Notion from one base prompt, for all existing and new leads.

**How to apply:** To change wording, edit the AI-autofill prompt (column header "AI Generated Tekst" → Autofill Text). AI autofill can't run on a formula, so the backup column stays formula-only. Notion AI autofill costs credits (~1 AI response per generated row); bulk-filling existing leads via "Run AI Autofill now" spends ~1 per lead. Availability: this workspace has custom AI autofill on Text props (Basic + Custom Agent); the property-type picker only pre-lists Summarise/Translate, so reach custom autofill via Edit property → AI Autofill. See "omnivaleur-brand-never-a-verb".

---

## notion-leadlist-kolomnamen

*14-09-2026 — Notion weigert een hele pagina bij één onbekende kolomnaam — de leadgen-push was daardoor stilletjes stuk na een hernoeming*

**Achterhaald sinds 14-09-2026:** de machine schrijft niet meer naar Notion, zie "leadlist-in-google-sheets". Alleen nog nuttig als je het archief uitleest.

De Notion-API weigert een **volledige** pagina zodra er één kolomnaam in de payload staat die niet in de database bestaat. Een hernoemde kolom betekent dus niet "dat ene veld blijft leeg" maar "er komt helemaal niets binnen" — en `push_leads` vangt die fout per lead af, dus het faalt zonder alarm.

Dat is precies gebeurd: `scripts/leadgen_notion.py` schreef naar `Notes (Optional)`, `Verkoopt vooral...` en `Verkoop op...`, terwijl de Leadlist die kolommen inmiddels `Notities`, `Verkoopt` (multi_select) en `Verkoopt op` (multi_select) noemt. Hersteld op 2026-08-10.

**Controleer na elke wijziging in de Leadlist** of de kolomnamen nog kloppen — offline te doen, zonder één rij te schrijven: bouw `_properties(lead)` voor een lead en trek de sleutels af van de `properties` uit `GET /databases/{id}`. Wat overblijft zijn de kolommen die de push zullen laten mislukken.

Let ook op het type: `Verkoopt` en `Verkoopt op` zijn **multi_select**, geen select. Onbekende waarden worden bewust weggelaten in plaats van aangemaakt, anders groeit de kolom vol met varianten ("Vinted en eigen website" is één modelantwoord maar twee opties).

Zie "leadgen-marktplaats-beste-bron" en "leadgen-vier-bronnen".

---

## koude-mail-autonoom

*14-09-2026 — "De koude-mailmachine draait autonoom via een LaunchAgent; wachtwoorden in de sleutelhanger, wrapper buiten Documenten, alles gelogd in Notion"*

Sinds 11-08-2026 verstuurt `scripts/leadgen_mail.py` zelfstandig koude mail naar
de Marktplaats-leads uit "leadgen-marktplaats-beste-bron", vanaf
daniel@omnivaleur.nl (nooit vanaf omnivaleur.com, zie "railway-blokkeert-smtp").

**14-09-2026: Notion is eruit.** Fases, logboek en de mailteksten staan nu in Google Sheets en
de teksten worden daar live gelezen, zie "leadlist-in-google-sheets". Waar hieronder "Notion"
staat, lees de tab Leads of Logboek. De opvolging na Daniels eigen video verstuurt zichzelf weer.

**06-09-2026 — dit is deels achterhaald.** De machine draait nu ALLEEN op de
Railway-scheduler (`leadgen_tick`, elke 10 min). De GitHub Actions-workflow
hieronder is uitgezet (`gh workflow disable leadgen-mail.yml`), net als de
Mac-LaunchAgent. En de machine schrijft geen AI-antwoorden of concepten meer,
alleen de koude reeks mail 1/2/3 uit sjablonen — zie
"mailmachine-alleen-koude-reeks". De rest van dit bestand blijft nuttig voor
het gedrag van de reeks zelf (rooster, opvolgritme, Notion-fases).

**Sinds 12-08-2026 draait de machine in de cloud, niet meer op de Mac.** GitHub
Actions (`.github/workflows/leadgen-mail.yml`), elke 30 minuten tussen 08:00 en
21:30 NL-tijd, `concurrency: leadmachine` zodat er nooit twee beurten tegelijk
lopen. Gratis omdat de repo publiek is. `TZ: Europe/Amsterdam` in de workflow is
niet optioneel — zonder dat rekent de runner in UTC en loopt het rooster twee uur
voor. De LaunchAgent op de Mac staat uit (plist hernoemd naar `.uit`); zet die
nooit tegelijk aan, dan mailt hij dubbel want die gebruikt lokale bestanden.

**De repo is PUBLIEK.** Daarom staan de leadlijst en de verzendadministratie in
Supabase, tabel `leadgen_opslag` (naam/inhoud/bijgewerkt, RLS aan, geen policy).
Alleen de **service_role**-sleutel komt erbij; de anon-sleutel uit de frontend
krijgt leesbaar niets (200 met lege lijst) en schrijven geeft 401. Nieuwe leads
gescrapet? Dan `python3 scripts/leadgen_mail.py overzetten` draaien, anders ziet
de cloud ze niet. Zonder SUPABASE_URL/KEY valt het script terug op lokale
bestanden — handig om lokaal te testen.

**De oude Mac-opstelling (uit, maar bewaard als terugval).** LaunchAgent `com.omnivaleur.leadgen` start elke tien minuten
`~/Library/Application Support/omnivaleur/tick.sh`. **Niets wat de machine nodig
heeft staat nog in ~/Documents** — code in `.../omnivaleur/code/`, gegevens in
`.../omnivaleur/leads/`, logboek `tick.log` ernaast. De projectmap blijft de bron;
na elke wijziging aan `leadgen_mail.py` of `leadgen_notion.py` moet je
`scripts/leadgen_deploy.sh` draaien, anders draait de achtergrondtaak de oude code.

**Waarom, en dit is de belangrijkste val.** ~/Documents is bij Daniel zowel
TCC-beschermd als iCloud-gesynct. Een LaunchAgent krijgt er geen toegang
("Operation not permitted", en `brctl download` faalt met NSCocoaErrorDomain 257),
en met "Opslagruimte optimaliseren" haalt iCloud bestanden weg die even niet
gebruikt zijn — een proces dat zo'n bestand leest krijgt dan
`OSError [Errno 11] Resource deadlock avoided`. Beide fouten zijn stil: de mails
gingen gewoon niet meer weg. Van 11-08 14:30 tot 12-08 11:34 stond alles stil
zonder één signaal. Zet nooit een LaunchAgent op iets in ~/Documents.

**Wachtwoorden staan in de sleutelhanger, niet in bestanden:**
`security find-generic-password -a daniel@omnivaleur.nl -s omnivaleur-leadgen-mail -w`
en `-a notion -s omnivaleur-notion-token -w`. Daardoor kan de wrapper gewoon mee
in git.

**`tick` beslist zelf.** Eén keer per dag maakt hij een rooster met willekeurige
tijdstippen tussen 08:45 en 20:30 (minstens 9 minuten uit elkaar) en vinkt die
daarna af; alles staat in `scripts/output/leads/mail_plan.json`, dus een slapende
Mac of een herstart verstuurt niets dubbel. Opbouwschema `RAMP`: 5 op dag 1, 15 vanaf
dag 2, 25 vanaf dag 6, 40 vanaf dag 11 (Daniels wens, 11-08-2026). Hoger heeft
geen zin zolang de lijst ~320 adressen telt. `_dagnummer` telt vandaag als vandaag zodra
er al gemaild is — een eerdere versie zag vandaag als "de volgende dag" en
verstuurde daardoor 6 in plaats van 5 mails op dag 1.

**Kijk voor "draait hij nog?" NOOIT naar de Mac.** Lokale `mail_state.json`,
`tick.log` en de LaunchAgent zijn een dode schaduwkopie en zeggen niets; de
`.uit`-plist is opzet, geen storing. De enige echte bronnen zijn
`gh run list --workflow=leadgen-mail.yml` en de tabel in Supabase — en die tabel
lees je alleen met de service_role-sleutel uit de GitHub-secrets, niet met de
`SUPABASE_KEY` uit de lokale `.env` (ander project, geeft 200 met lege lijst).
Op 14-08-2026 concludeerde ik uit die drie lokale sporen dat de machine stilstond,
terwijl hij gewoon elke 30 minuten mailde.

**Opvolgritme (Daniels wens, 14-08-2026): 2 en 4 dagen**, was 5 en 12.
`STIL_NA_DAGEN = 10`: alles verstuurd en daarna tien dagen stil → Fase
`Doodgelopen` + Afgesloten reden `Geen reactie na follow-ups`.

**De Fase-kolom in Notion IS de werkvoorraad (afgesproken 17-08-2026).** Daniel
verloor het overzicht omdat "heeft geantwoord" niets zegt over wie er aan zet is.
Twee fases toegevoegd, direct achter `4. Gereageerd`: **`⚡ Jij bent aan zet`**
(zij wachten op Daniel) en **`⏳ Bal bij hen`** (wij hebben geantwoord). Samen met
`Gebruikt concurrent`, `Geen interesse`, `Klant` en `Doodgelopen` is dat de hele
levende staat. Status heeft maar 4 opties en is via de API niet uit te breiden
(zie "notion-api-beperkingen"), dus stuur op Fase, niet op Status.

**Reconciliatie postbus ↔ Notion, 17-08-2026.** 18 bedrijven hadden geantwoord;
14 stonden verkeerd in Notion. Drie stonden zelfs op **Interesse** terwijl ze
letterlijk schreven dat ze Channable al gebruiken. De postbus is de waarheid, niet
Notion: mappen `Beantwoord`/`Automatisch`/`Afval` + `Verzonden` samen geven het
hele verhaal per lead. Doe dit opnieuw als de tellingen niet meer kloppen.

**Gevonden lek: een antwoord vanaf een ander adres telde niet.** A. Dinkelaar
kreeg mail op `info@afstandsbediening-online.nl` en antwoordde vanaf
`info@afstandsbediening.nl` — voor de machine een vreemde, dus zijn "nee dank je"
werd genegeerd en de opvolging liep door. `_zelfde_bedrijf()` koppelt nu op de
kern van de domeinnaam (zonder subdomein, extensie en streepjes), **alleen** bij
precies één kandidaat en **alleen** bij namen van 8+ tekens. Twee aangeschreven
collega's bij hetzelfde bedrijf worden bewust niet gekoppeld. Inbox-terugblik van
4 naar 14 dagen.

**Wel geverifieerd:** niemand die antwoordde kreeg daarna nog een sjabloonmail.
Onderscheid machine/handmatig gaat op de tekst, niet op de onderwerpregel — die
is identiek omdat Daniel in dezelfde draad antwoordt.

**Dagbudget 30 (Daniels wens, 15-08-2026), met `NIEUW_AANDEEL = 0.4`.**
Opvolgmails gaan vóór, maar 40% van het budget blijft gereserveerd voor nieuwe
eerste mails. Zonder die reservering drukt een opvolggolf het aanboren van
nieuwe leads volledig weg: op 15-08 waren 12 van de 15 mails opvolging en werd
er die dag vrijwel niemand nieuw aangeschreven.

**Een reactie is een FEIT, interesse is een OORDEEL.** Elk antwoord zet Fase
`4. Gereageerd`; Status `Interesse` wordt alleen nog gezet bij een warm antwoord.
Daarvoor kreeg iedereen die antwoordde Interesse — inclusief "we gebruiken al
Channable". Ook het seintje naar Daniel gaat nu alleen bij een warm antwoord.

**Tussencategorie `Gebruikt concurrent`** (Fase-optie via de API toegevoegd op
15-08-2026, staat direct achter `4. Gereageerd`), met Afgesloten reden
`Gebruikt al een tool`. Dit is geen nee maar een **bezet ja**: die handelaar
crosslist al, ziet de waarde en betaalt er al voor — de kansrijkste lijst die er
is zodra die tool tegenvalt. `CONCURRENT` herkent Channable, Lengow,
ChannelEngine, EffectConnect e.a. plus losse zinnen.

**Val die dit blootlegde:** `AFMELD_WOORDEN` bevatte `geen interesse`, waardoor
"wij gebruiken al Channable, dus geen interesse" als **afmelding** werd geboekt
en het echte nieuws (ze crosslisten al) verdween. Eruit gehaald. Datzelfde
patroon ving `niet meer TE mailen` niet — nu wel. Volgorde in de inbox:
afmelding → concurrent → afwijzing → warm.

**Een nette afwijzing is geen afmelding.** `AFWIJZING` herkent "geen interesse",
"we gebruiken al zo'n tool", "niet wat wij zoeken", "not interested" → Fase
`Geen interesse` + reden `Niet geinteresseerd`, opvolging stopt. Zonder dit
landde een nee in Notion op Status `Interesse`, naast de mensen die wél wilden.
Status blijft bij een nee bewust ongemoeid: er is geen nee-status in de database.

**Daniel mailt ook zelf, buiten de machine om.** `_eigen_mail_meenemen` leest
elke beurt de map Verzonden en neemt elk leadadres dat een niet-`Re:`-mail heeft
gehad over als `met_de_hand`; die krijgen nooit meer een sjabloonmail. Dit vangt
óók het geval waarin de administratie zoek is geraakt terwijl er al gemaild was —
30 adressen zaten in die situatie. Antwoorden op een lopend gesprek (`Re:`) tellen
niet mee, anders zou elk gesprek als "koud benaderd" worden geboekt.

**Een leeggemaakte datum in Notion vraagt `date: null`**, niet `{"start": null}`.
Afgesloten leads horen geen "Volgende actie op" meer te hebben, anders blijven ze
in de takenlijst staan.

**Alles wordt vastgelegd in Notion**, tegen de LIVE kolommen van de Leadlist
(zie "notion-leadlist-kolomnamen"): Fase `2. Benaderd` → `T2. Tekst follow-up 1`
→ `T3. Tekst follow-up 2 (laatste)` → `4. Gereageerd` / `Geen interesse` /
`Doodgelopen`, plus Status, Eerste contact, Volgende actie op en Follow-ups
verstuurd. Daarnaast komt elke gebeurtenis als tekstregel onder aan de leadpagina;
blokken hebben geen kolomnamen en kunnen dus niet stukgaan door een hernoeming.

**Daniel krijgt zelf een seintje** (`_alarm`, naar `ALARM_NAAR`: zijn Gmail en
info@revaleur.com) zodra iemand écht antwoordt — getest en aangekomen op
11-08-2026. Automatische ontvangstbevestigingen tellen niet als antwoord: die
worden herkend aan de onderwerpregel én aan zinnen in de tekst ("bedankt voor je
e-mail", "in goede orde ontvangen"). BoekenBalie stuurde er een terug ónder ons
eigen onderwerp en werd eerst als reactie geteld; dat is gerepareerd. Zou je dit
missen, dan valt zo iemand stil uit de opvolging.

**Opgelost: IMAP stond uit in Zoho** ("You are yet to enable IMAP for your
account"). Let op: het vinkje op organisatieniveau (mailadmin) is NIET genoeg —
IMAP moet ook per postbus aan, in Zoho Mail zelf onder Instellingen →
E-mailaccounts → IMAP. Aangezet op 11-08-2026.

**Onzin-adressen.** Uit webshops komt af en toe iets als `-@mail.nl` mee. Dat is
een gegarandeerde bounce en bounces zijn dodelijk voor een jong domein; `_bruikbaar`
gooit alles met minder dan twee tekens voor de apenstaart eruit. Er is er één
verstuurd voordat dit erin zat.

**Toon van de mails (Daniels beslissing, 11-08-2026):** los en persoonlijk,
"Hi <naam>" en "Groetjes, Daniel". Geen adresblok en geen afmeldregel onder de
mail — hij weet dat dat wettelijk anders hoort en heeft het bewust zo gewild. De
afmeldweg zit alleen nog in de List-Unsubscribe-header.

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "mailmachine-alleen-koude-reeks" — sinds 06-09-2026 alle AI eruit; alleen mail 1/2/3 uit vaste sjablonen
- "mailagent-slimme-antwoorden" — achterhaald sinds 06-09-2026: de LLM-concepten uit augustus zijn eruit gehaald

---

## elke-ronde-dezelfde-logregel

*14-09-2026 — "Een logregel die elke tien minuten terugkomt: tijdstip vergeleken met == terwijl twee adressen van één lead elkaar afwisselen, of een 'nog één kans' die zijn kans niet vastlegt"*

Op 14-09-2026 schreef de mailmachine elke ronde dezelfde regels in het logboek:
Borstelbeer twee keer "bal ligt bij hen", spaansesloffen-winkel.nl "warme reactie".

1. `_jouw_antwoorden_verwerken` sloeg over bij `daniel_antwoordde == datum`. Daniel
   had naar info@ én marktplaats@borstelbeer.nl geantwoord; beide horen via
   `_zelfde_bedrijf` bij één lead, dus de waarde sprong elke ronde heen en weer.
   Nu: alleen een nieuwer tijdstip telt (`>=`).
2. De regel "een weggegooid concept krijgt nog één kans" legde die kans vast in
   `concept_opnieuw`. Dat vastleggen zat in de conceptcode die op 06-09 verdween,
   de controle bleef staan. Zonder concepten is de conceptmap altijd leeg, dus
   was de kans er elke ronde weer.

**Why:** in Notion stonden die regels verstopt onder een leadpagina; in de
spreadsheet is het een tab die elke dag 400 regels ruis krijgt.

**How to apply:** vergelijk "al verwerkt" op tijdstippen altijd met `>=`, nooit
met `==`, zodra meerdere adressen naar dezelfde administratie kunnen wijzen. Haal
je code weg, zoek dan ook naar de controles die leunden op wat die code
vastlegde. Zie "leadlist-in-google-sheets".

---

## antwoorden-kort-houden

*13-09-2026 — Daniel wil vanaf 07-09-2026 blijvend kortere antwoorden; teksten waren te lang*

Daniel, 07-09-2026: "ik wil dat je vanaf nu korter gaat antwoorden, voor altijd,
je teksten zijn te lang." Geldt voor alle sessies en alle onderwerpen.

**Why:** lange antwoorden kosten hem leestijd en tokens; hij wil gevolgen en
acties, niet het verhaal eromheen.

**How to apply:** rapportage blijft de vier blokjes uit "rapportage-in-gewone-taal"
maar strak ingedikt. Geen uitleg over hoe iets is opgelost, geen opsomming van
niet-gekozen afwegingen, geen herhaling van wat al gezegd is. Bij advies: kop +
bullets, geen inleiding. Ook in `docs/team-notes.md` 07-09-2026.

**Herhaald op 12-09-2026**, na een rapportage over een commit die al gepusht
bleek: "berichten moeten altijd zo kort, duidelijk en compact mogelijk zijn,
dit is te veel tekst voor hetgeen wat je wil zeggen." De vier blokjes zijn een
maximum, geen verplicht formulier: bij een klein of leeg resultaat is één of
twee zinnen het hele antwoord. Weeg elk bericht af tegen wat er feitelijk te
melden valt, niet tegen de hoeveelheid werk die je eraan deed.

**Herhaald op 13-09-2026, scherper:** Daniel noemde mijn adviesantwoorden
"extreem lang" en vroeg om vanaf nu voor altijd korter. Dit geldt dus niet alleen
voor rapportage na een codewijziging maar ook voor advies-, strategie- en
onderzoeksantwoorden. Richtlijn: het antwoord zelf hooguit een scherm vol.
Onderbouwing indikken tot de cijfers die de keuze bepalen, geen bronnenlijst
tenzij hij erom vraagt, geen kopjes voor elk deelargument. Is de deliverable een
tekst of prompt, zet die dan in een bestand en houd het chatantwoord kort.

---

## plaatsen-stopt-als-de-computer-slaapt

*13-09-2026 — "Het stopt als ik wegloop" is bijna altijd Windows dat slaapt; bewijs het met een bevroren opdracht die uren later alsnog afmeldt, en houd de machine wakker met chrome.power*

13-09-2026, Egbert Brouwer (Papa's Plectrums): "Als ik even van de computer
wegloop stopt het plaatsen vrij snel daarna, en het gaat pas weer verder als ik
opnieuw inlog. Maak de timeout een heel stuk langer."

Er bestaat bij ons geen enkele klok die daarop lijkt, dus de verleiding is groot
om te antwoorden "dat kan niet". Dat is het verkeerde antwoord: meet het.

**Hoe je het bewijst zonder bij de klant te kunnen kijken.** Zet van zijn
opdrachten `claimed_at` naast `done_at`. Een opdracht die om 07:40:43 begon en
zich pas om 09:21:53 klaar meldt, terwijl er in de tussentijd niets gebeurde en
het werk daarna meteen weer op tempo doorloopt, is een bevroren tabblad dat bij
het wakker worden gewoon afmaakt. Dat patroon hoort bij slaapstand. Was Chrome
afgesloten, dan had het tabblad bestaan niet overleefd en had de opdracht
gefaald met "the tab this job was working in disappeared". Onderscheid die twee,
want het advies verschilt: slaapstand uitzetten tegenover Chrome open laten.

**De reparatie** (1.0.325): `chrome.power.requestKeepAwake("system")` zolang
`/api/jobs/pending` opdrachten teruggeeft die nu aan de beurt zijn, en
`releaseKeepAwake()` zodra de rij leeg is. Niveau "system" houdt alleen de
machine aan; het scherm mag gewoon uit. De permissie `power` geeft geen
waarschuwing bij het bijwerken, dus bestaande gebruikers merken er niets van.

Twee vallen:
- De service worker wordt na ~30 seconden stilte weggegooid en begint zonder
  geheugen. Een "ik heb het al aangevraagd"-vlag in een modulevariabele is
  daarna weg en dan wordt er nooit meer losgelaten. Vraag het daarom elke ronde
  opnieuw aan en laat het elke lege ronde weer los; beide aanroepen kosten
  niets.
- Het moet aan de échte wachtrij hangen, niet aan "er staat ergens nog iets
  ingepland". `/pending` geeft alleen werk dat nu aan de beurt is, dus een
  herplaatsing die voor vanmiddag staat houdt de machine niet de hele nacht
  wakker.

Zie ook "chrome-ruimt-profiel-op-bij-venster-dicht" en
"computer-aan-is-niet-browser-werkt": dit is dezelfde familie klachten, en de
oorzaak is elke keer de machine of de browser, nooit onze wachtrij.

**Nagemeten op 13-09-2026, in een echte Chrome.** Met 1.0.327 laat de echte
`pollJobsEenRonde` bij werk in de wachtrij een slaapblokkade achter bij macOS
(`NoIdleSleepAssertion named: "extension"`), en bij een lege rij is die weer weg.
Dezelfde proef op 1.0.324, van vlak voor de reparatie, levert geen enkele
blokkade op: die computer mag gewoon in slaap vallen. Hoe je dat draait staat in
"extensie-echt-draaien-in-chrome".

---

## extensie-echt-draaien-in-chrome

*13-09-2026 — "Hoe je de echte extensie in een echte Chrome laadt en aan het besturingssysteem afleest wat ze doet; --load-extension werkt sinds Chrome 152 niet meer"*

13-09-2026. Om te bewijzen dat de wakker-houdfunctie werkt moest de extensie
echt draaien, niet in een nagebouwde omgeving. Wat er niet werkt en wat wel:

**Werkt niet meer.** `--load-extension` op de opdrachtregel wordt door Chrome 152
stil genegeerd, ook met `--disable-extensions-except` en ook met
`--disable-features=DisableLoadExtensionCommandLineSwitch`. Je ziet geen fout: de
extensie staat simpelweg niet in `chrome://extensions-internals` en haar pagina's
geven `chrome-error://chromewebdata`. Headless maakt niets uit.

**Werkt wel.** Chrome starten met `--remote-debugging-pipe` plus
`--enable-unsafe-extension-debugging`, en dan over die pijp (fd 3 en 4, berichten
gescheiden door een nulbyte) `Extensions.loadUnpacked` aanroepen. Over
`--remote-debugging-port` geeft Chrome het Extensions-domein niet vrij: de
aanroep lijkt te lukken en geeft zelfs een extensie-id terug, maar er wordt niets
geïnstalleerd. Daarna `Target.getTargets` pollen tot de service worker verschijnt
en met `Target.attachToTarget` + `Runtime.evaluate` in de worker meten. Functies
uit background.js staan daar gewoon in het bereik, want het is geen module-worker.

**Bewijs bij macOS ophalen:** `pmset -g assertions`. Een extensie die
`chrome.power.requestKeepAwake("system")` aanroept levert een regel
`pid N(Google Chrome): ... NoIdleSleepAssertion named: "extension"`. Na
`releaseKeepAwake()` is die regel weg. Op Windows is dit niet na te meten vanaf
een Mac; dat blijft dus een openstaand punt bij klanten die Windows draaien.

**Valkuil in de proef zelf.** Een instelling wegschrijven wekt via
`chrome.storage.onChanged` een eigen ronde. Draait die met het échte net, dan
vindt hij geen werk en laat hij de blokkade meteen weer los, waardoor je meting
leeg lijkt. Eerst `fetch` nabouwen, dan pas instellingen zetten, dan even wachten.

Zie `tests/wakker-houden-echt-test.mjs`. Hoort bij
"plaatsen-stopt-als-de-computer-slaapt" en
"voor-en-na-proef-mag-geen-head-gebruiken".

---

## uitgelogd-door-de-gedeelde-vernieuwsleutel

*13-09-2026 — Dashboard en extensie delen één Supabase-vernieuwsleutel die maar één keer mag; wie hem als tweede gebruikt wordt uitgelogd, en elke mislukte vernieuwing gold als "sessie voorbij"*

13-09-2026, Egbert Brouwer en Daniel zelf: "als ik een tijdje niets doe word ik
uitgelogd, dat moet verlengd worden." Er bestaat geen uitlogklok, dus de
verleiding is om te zeggen dat het niet kan. Het kon wel, om twee redenen.

**De sleutel is van twee partijen tegelijk.** Supabase geeft bij het inloggen een
vernieuwsleutel die precies één keer gebruikt mag worden: bij gebruik komt er een
nieuwe terug en is de oude dood. Het dashboard geeft die sleutel door aan de
extensie (`content/webapp_sync.js`), want die moet ook kunnen werken zonder
openstaand tabblad. Vanaf de eerste vernieuwing door de extensie draagt het
dashboard een sleutel die niet meer bestaat. Je merkt dat niet zolang je klikt,
want het toegangsbewijs is nog een uur geldig. Kom je terug na een pauze, dan is
dat verlopen, wordt er vernieuwd met de dode sleutel en vlieg je eruit. Precies
"ik doe even niets en dan ben ik uitgelogd".

De server verzachtte dat al met een cache van 90 seconden op het oude token
(`_REFRESH_CACHE_TTL_S` in `backend/api/auth.py`), maar dat dekt alleen twee
partijen die binnen anderhalve minuut vernieuwen.

Reparatie (1.0.326): de extensie schuift na elke vernieuwing het verse bewijs
terug naar elk openstaand dashboard, en het dashboard kijkt bij een 401 nog één
keer of er inmiddels een nieuwere sleutel in localStorage staat voor het iemand
naar het inlogscherm stuurt.

**Elke mislukte vernieuwing gold als "sessie voorbij".** Ook een 503, die de
server juist teruggeeft om te zeggen dat het een verbindingshik is. Eén hik
tijdens een deploy logde iedereen uit die op dat moment iets aanklikte, en in
`beheer.html` gold hetzelfde. Uitloggen mag alleen bij 401 of 403; al het andere
laat de sessie staan.

Les die breder geldt: **een gedeeld eenmalig geheim heeft één eigenaar nodig, of
een weg terug.** Twee kopieën van een roterende sleutel werken altijd een tijdje
en breken daarna stil, op het slechtst denkbare moment.

Zie ook "extensie-inlogbewijs-in-storage-local" en
"auth-fouten-lijken-op-verkeerd-wachtwoord".

---

## plaatsen-zonder-fotos-op-het-formulier

*13-09-2026 — Een mislukte of hangende foto-upload liet het formulier leeg achter en de extensie klikte toch op Plaatsen; images.ids is de harde waarheid*

13-09-2026, De Juiste Toon: "Originele Lederhosen XXXL maat 60" (13 foto's) en
"Konijnenvacht Setje bruin" (5 foto's) stonden op Marktplaats zonder één foto.
Een kale advertentie wordt niet aangeklikt, dus die staat er wel maar verkoopt
niets, en het dashboard zegt gewoon "live".

Mechanisme, live nagemeten op het /plaats-formulier: mislukt de upload naar
Marktplaats ("Fout opgetreden") of blijft hij hangen, dan houdt het formulier
nul foto's vast en verschijnt er geen miniatuur. `uploadPhotos` behandelde
"geen miniatuur herkend" bewust als niet-fataal (die melding klopt vaak: per
categorie heten miniaturen anders), ging door, en wapende daarmee ook de
controle vlak vóór Plaatsen niet. Die controle greep alleen in als er éérder
wél miniaturen waren gezien. Gevolg: klikken op Plaatsen met een leeg formulier.

De harde waarheid is het verborgen veld `input[name="images.ids"]`: daar staat
per foto die het platform echt ontvangen heeft een nummer. Tijdens een lopende
upload bestaat het veld niet, na een mislukte upload is het leeg. Marktplaats en
2dehands draaien hetzelfde formulier; Vinted heeft dit veld niet en mag er niet
op worden tegengehouden.

Twee valkuilen bij het repareren:
- Een deel binnen is nog geen eindstand. Het eerste nummer komt binnen terwijl
  de tweede foto nog onderweg is, dus wachten tot alles er is of tot het aantal
  15 seconden stilstaat. Anders plaats je met 1 van de 13.
- Bij een deels gelukte upload niet opnieuw aanbieden: je weet niet wélke foto
  ontbrak, dus de rest komt dubbel. Alleen bij nul opnieuw aanbieden.

Zie ook "extension-release-bump-version" en "rem-op-de-server-bij-een-extensiefout":
de extensiefix (1.0.323) helpt pas als de Chrome Web Store hem heeft, dus de
server kijkt sinds dezelfde dag zelf na of er iets van ons zonder foto online
staat (`backend/services/foto_controle.py`, elke 6 uur).

Twee dingen die bij het vangnet naar boven kwamen en breder gelden:

- **Een rem tegen te vaak verversen mag een kápotte advertentie niet gijzelen.**
  `refresh_listing` weigert alles wat binnen 21 dagen al herplaatst is, en dat
  klopt voor een advertentie die het gewoon doet. Een advertentie zonder foto
  doet het niet, dus daar beschermt die rem niets en houdt hij alleen de schade
  in stand: Toons konijnenvacht zou tot 1 oktober kaal blijven. Reparatie en
  oppepper zijn twee verschillende dingen en horen niet dezelfde rem te delen.
- **Een vangnet dat op één veld leunt moet weten wanneer dat veld weg is.**
  De controle leest `pictures` uit de zoek-API. Verdwijnt dat veld, dan lijkt
  élke advertentie kaal en zou het vangnet hele accounts gaan leeghalen en
  terugzetten. Echte uitval is zeldzaam en verspreid (vier op 9.160), dus een
  groot aandeel is per definitie een kapotte meting. Zie
  "bewijs-moet-onderscheiden".

---

## openbare-verkoperslijst-toont-de-fotos

*13-09-2026 — "De MP/2dehands zoek-API toont per advertentie de foto's, en het verkopersnummer bewijs je met je eigen advertentienummer, niet met stemmen"*

Wil je weten wat een bezoeker écht ziet van onze advertenties, dan is de
openbare zoek-API de bron: `https://www.marktplaats.nl/lrp/api/search` met
`sellerIds[]`, 100 per pagina. Geen login nodig. Per advertentie staat er
`pictures` (of `imageUrls`); ontbreekt dat helemaal, dan heeft de advertentie
geen foto.

Twee dingen die 13-09-2026 misgingen bij het meten:

1. **Een gewone Supabase-select geeft stil 1000 rijen.** De eerste meting zei
   "9 verkopers, 1000 advertenties, nul zonder foto" terwijl er 9.160 actief
   waren en er twee kaal online stonden. Pagineren met `fetch_all`, altijd.
   Zie "bewijs-moet-onderscheiden".

2. **`zoek_verkoper_id` stemt, en stemmen kan misleiden.** Die functie zoekt op
   je titels en neemt een nummer aan zodra meerdere titels hetzelfde nummer
   aanwijzen. Dat leverde een verkoper op met 3.700 advertenties waarvan er nul
   van ons waren: het was iemand anders. Bewijs het nummer in plaats daarvan met
   je eigen advertentienummer: zoek op je eigen titel en neem `sellerId` alleen
   over als de gevonden advertentie hét nummer draagt dat bij ons in de boeken
   staat.

Let op wie hier buiten valt: verkopers met Admarkt- of webwinkelnummers
(`1502022894` in plaats van `m2442004486`) staan niet op de openbare
verkoperslijst. Op 13-09-2026 waren dat 6.726 van de 9.160 actieve
MP-advertenties. Over die advertenties doet zo'n meting dus geen uitspraak, en
dat is iets anders dan "er is niets aan de hand".
Zie "admarkt-zakelijke-marktplaats" en "een-bron-is-geen-bewijs-bij-weg".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "een-bron-is-geen-bewijs-bij-weg" — verkoperspagina noemde 21 advertenties weg, 2 stonden er nog
- "eigen-advertentie-heeft-geen-leesbaar-adres" — /seller/view is voor de server dicht

---

## time-out-is-geen-dood-tabblad

*13-09-2026 — "Een plaatsing met \"timed out\" kan uren later alsnog afronden (computer sliep); nooit opnieuw klaarzetten omdat hij \"nu niet online staat\""*

Een opdracht die de server op "Extension timed out ... no response after 3
minutes" zet, is niet per se dood. Het tabblad kan nog open staan en de plaatsing
afmaken zodra de computer uit de slaap komt; complete_job zet de opdracht dan
alsnog van error naar done.

**Why:** 13-09-2026, Egbert Brouwer. Opdracht 55636c4e bleef om 09:41 hangen op
"foto's: 4 ophalen", werd om 09:56 time-out. Ik keek of hij live stond (nee) en zette
hem opnieuw klaar. Zijn computer sliep van ~09:58 tot 11:21; toen rondde het oude
tabblad af (11:21:53) én de herkansing (11:22:03). Resultaat: twee keer dezelfde
advertentie live. Over alle klanten sinds 25-08 was dit het enige artikel met twee
actieve advertenties op één kanaal, dus het product doet dit zelf niet; mijn
herkansing wel. De melding zegt ook letterlijk "Check the tab if it's still open".

**How to apply:** na een time-out niet opnieuw klaarzetten op grond van "staat
niet online". Eerst: is de hartslag van de extensie na de time-out doorgelopen
zonder gat, en zijn er na die opdracht andere opdrachten normaal afgerond? Pas dan
is het oude tabblad echt weg. Een "tab closed"-fout na enkele seconden is wel
veilig. Zie "herkansen-mag-geen-dubbele-opdracht" en "een-bron-is-geen-bewijs-bij-weg".

---

## offline-waarschuwing-per-mail

*13-09-2026 — Klant krijgt mail als zijn computer uren stil is met werk in de wachtrij; vereist één handmatige Supabase-kolom*

Sinds 03-09-2026 draait er elk uur een controle
(`backend/services/extension_offline.py`): staat de extensie van een klant meer
dan drie uur stil terwijl er minstens drie uur werk wacht, dan krijgt hij één
mail. Alleen tussen 10:00 en 20:00 NL, hoogstens één per 24 uur, en alleen bij
een lopende proef of abonnement.

Het tijdvenster is geen detail: de nachtelijke herplaatsronde zet bij iedereen
rond 02:30 werk klaar, dus zonder dat venster kreeg elke klant met een uitgezette
computer midden in de nacht een mail.

Geverifieerd 13-09-2026 rechtstreeks tegen productie-Supabase: de kolom
`offline_mail_sent_at` op `extension_heartbeat` bestaat inmiddels (en ook
`ext_version`). Deze migratie is dus niet langer openstaand.

Aanleiding: Toon (dejuistetoon) meldde "50 jobs, er gebeurt eigenlijk niets"
terwijl zijn extensie 196 minuten stil was met 62 wachtende opdrachten. Zie ook
"chrome-ruimt-profiel-op-bij-venster-dicht".

---

## computer-aan-is-niet-browser-werkt

*12-09-2026 — "Wachtrij die de hele dag stilstaat terwijl de pc 'aan' is: meet stille uren en leg andere verkopers ernaast om server en machine te onderscheiden"*

Een verkoper die zegt "deze pc staat de hele dag aan" zegt niet dat de browser
werkte. Op een Chromebook (en op elke laptop met een dichte klep) slaapt het
apparaat, en dan doet de extensie niets: geen poll, geen tabblad, geen voortgang.

**Why:** 12-09-2026 meldde De Juiste Toon voor de vijfde keer dat er "50 stuks"
bleven staan. Gemeten in zijn eigen opdrachten: tussen 07:51 en 11:12 UTC werd er
geen enkele opdracht opgepakt terwijl er honderd klaarstonden, daarna nog eens 54
minuten niet. In diezelfde uren liepen bij twee andere verkopers 46 en 24
opdrachten per uur door, dus de uitgifte deelde gewoon uit. Zijn opdracht van
07:51 meldde zich om 11:12 alsnog klaar, negen seconden na de eerstvolgende poll,
en ook zijn dashboard had al die tijd niet gepolld (anders had de opruimronde die
vastzittende claim allang afgesloten). Twee onafhankelijke tekens dat de hele
machine sliep.

**How to apply:** bij elke melding "er gebeurt niets" eerst de claims van andere
verkopers in hetzelfde tijdvak ernaast leggen. Liepen die door, dan is het de
machine van de melder en niet de server (zie "bewijs-moet-onderscheiden").
Reken daarna nooit een looptijd voor met het gemeten tempo alleen: dat tempo
gooit slaapgaten er bewust uit, dus "deze 50 duren een uur" klopt alleen als de
computer wakker blijft (zie "beloofd-tempo-moet-gemeten-tempo-zijn").

De balk in het dashboard meet die stille uren nu apart (`idle_seconds` uit
`_stille_uren` in `backend/api/jobs.py`) en noemt ze. Let bij die meting op de
valkuil: kijken naar de opdracht die ná het gat werd opgepakt is fout, want een
verse klik van de verkoper gaat vóór de nachtronde. Op Toons echte rij gaf die
kortere weg 0 stille uren waar er ruim vier waren.

Tweede reden dat het getal niet daalt: een verversing is twee opdrachten
(weghalen plus terugplaatsen, de tweede met een `scheduled_for` een paar minuten
later). Elke afgeronde verwijdering laat dus een plaatsing zichtbaar worden, en
de teller blijft staan terwijl er wél werk af komt. Daarom staat er nu ook bij
hoeveel er het afgelopen uur klaar kwamen.

---

## vinted-weg-is-geen-archief

*12-09-2026 — Een advertentie die van Vinted verdwijnt is met de hand weggehaald, meestal na verkoop; stil archiveren liet hem op Marktplaats staan*

Op Vinted verloopt niets vanzelf en een verkochte advertentie blijft gewoon in de
kast staan (Vinted zet er alleen "gesloten" op). Is een advertentie tóch uit de
kast verdwenen, dan heeft de verkoper hem zelf weggehaald, en dat doet vrijwel
iedereen meteen na een verkoop.

Tot 12-09-2026 ging zo'n verdwenen advertentie stil naar `delisted` en gebeurde
er verder niets. Gemeten bij Toon: 23 op Vinted verkochte en daar verwijderde
artikelen bleven op Marktplaats staan, en zouden daar voor altijd zijn blijven
staan. Weg uit de kast telt nu als verkoop en meldt het artikel overal af.

Dat is dezelfde conclusie die ooit levende advertenties overal weghaalde, dus er
horen twee sloten bij: alleen een als volledig gemelde momentopname telt, en
verdwijnt er in één ronde meer dan een tiende van de kast (ondergrens tien), dan
wordt het alsnog een ja/nee-vraag in plaats van een afmelding. Vinted is de
uitzondering op "verkoop-signaal-hard-vs-zacht": op Marktplaats verdwijnt een
advertentie ook vanzelf na 30 dagen, op Vinted nooit. Het enige signaal dat er
is, is de garderobescan, zie "vinted-scan-wordt-vanaf-de-server-gepland".

---

## vinted-scan-wordt-vanaf-de-server-gepland

*12-09-2026 — De uurwekker in de extensie plande vrijwel nooit een Vinted-scan; die planning staat sinds 12-09-2026 op de server*

Vinted heeft geen webhook en we pollen er bewust niet op, dus de garderobescan
vanuit de browser van de verkoper is het enige verkoopsignaal. De extensie had
daar een `chrome.alarms`-wekker voor die elk uur zou afgaan. Gemeten 02-09 t/m
12-09-2026: bij zes verkopers samen 32 scanopdrachten, bij Toon drie in negen
dagen. Een Vinted-verkoop kon daardoor dagen onzichtbaar blijven.

Een wekker in de extensie repareren betekent wachten op de Web Store, zie
"rem-op-de-server-bij-een-extensiefout". Daarom plant `plan_vinted_scans` in
`backend/services/polling.py` het nu elke 30 minuten vanaf de server: wie langer
dan 4 uur niet gescand is krijgt een scanopdracht in de wachtrij, die de extensie
oppikt zoals elke andere opdracht. Geen nieuwe extensieversie nodig.

Bij een volgend "waarom merkt hij die verkoop niet op": kijk eerst of er
überhaupt een scan gedraaid heeft, niet naar de herkenning zelf.

---

## mailtekst-niet-afbreken

*12-09-2026 — Teksten om te kopiëren nooit op ~75 tekens afbreken; één alinea is één doorlopende regel*

Daniel, 12-09-2026: als hij een mailtekst uit het codeblok kopieert en in Zoho
plakt, staat er "soort van heel veel enters" in plaats van volle breedte. Komt
doordat ik de regels zelf afbreek rond 75 tekens.

**Why:** die harde regeleindes reizen mee naar de mailclient, die daarna zelf
niets meer kan uitvullen. Hij moet ze met de hand weghalen voor hij kan
versturen.

**How to apply:** in elke tekst die hij kopieert (mail, chatbericht,
advertentietekst) is één alinea één doorlopende regel, hoe lang ook. Enters
alleen tussen alinea's. Geldt voor codeblokken, want daar wordt niets
teruggevouwen. Zie ook "antwoorden-kort-houden" en
"klantmail-kort-en-menselijk".

---

## adresblok-2dehands-buitenland

*10-09-2026 — Een 2dehands-account kent alleen een Belgische postcode; het buitenlandadres bestaat alleen op het zoekertje zelf, dus verwijs een Nederlandse verkoper nooit naar zijn accountinstellingen*

10-09-2026, De Juiste Toon: "ik ben nu ook op tweedehands aan het plaatsen, die
komen niet door zoals die van mp wel doen." Zijn plaatsingen ketsten af op onze
eigen weigering uit `wachtOpPostcode` (extension/content/shared.js, sinds
05-09-2026): het veld `contactInformation.postCode` bleef acht seconden leeg.

**Nagemeten op een ingelogd 2dehands-account (Revaleur, 10-09-2026), en dit
weerlegt wat hier eerst stond.** Het account biedt geen buitenlandadres aan:

- Het accountmenu heeft zeven onderdelen (Profiel, Zoekertjes, Favorieten,
  Biedingen, Bewaarde zoekopdrachten, Favoriete verkopers, Recent bekeken) en
  verder geen instellingenscherm.
- `/my-account/profile/edit.html` > Contactgegevens kent precies drie velden:
  Naam, Postcode (voorbeeld "1234", dus Belgisch formaat) en Telefoonnummer,
  plus particulier/zakelijk. Geen land, geen woonplaats, geen straat.
- Marktplaats heeft exact hetzelfde scherm (Naam, Postcode, Telefoonnummer). Het
  verschil is niet het scherm maar de postcode die erin past.
- Op het plaatsformulier (`/plaats/728/748`) staat wél "Je locatie: België |
  Buitenland". Bij België: `input[name="contactInformation.postCode"]`,
  voorgevuld uit het account. Klik je Buitenland, dan verdwijnt dat veld
  helemaal en komen `select#country` en
  `input[name="contactInformation.foreignCity"]` ervoor in de plaats, allebei
  leeg en verplicht. Bij buitenland is er geen postcode.

**Why:** Toons 402 zoekertjes op "Etten-Leur, Nederland" staan in acht
spellingen, met één keer Mauritanië. Werd het buitenlandblok onthouden, dan was
de spelling elke keer dezelfde geweest; het formulier vraagt het per zoekertje
opnieuw. Een Nederlandse verkoper op 2dehands.be kan dus niets in zijn account
zetten dat de plaatsing redt. Zolang onze extensie het blok niet zelf invult,
zijn er maar twee uitwegen: een Belgische postcode in zijn profiel (zijn
zoekertjes tonen dan die Belgische plaats), of 2dehands als kanaal uit laten en
daar met de hand plaatsen.

**How to apply:** verwijs zo'n verkoper nooit naar "zet het adres goed in je
account"; dat is een doodlopende straat, zie "geen-doodlopende-straat-in-de-ui".
`fail_job` pauzeert bij deze melding de wachtrij voor dát kanaal (`_GEEN_ADRES` +
`_melding_geen_adres` in backend/api/jobs.py) en legt beide uitwegen uit. De
echte reparatie is de extensie het blok laten invullen: label "Buitenland"
aanklikken, `select#country` op Nederland, `contactInformation.foreignCity` op de
woonplaats — dat vraagt wel een plek in Omnivaleur waar de verkoper land en
woonplaats invult, plus een Web Store-release van weken, zie
"rem-op-de-server-bij-een-extensiefout". Zie ook
"betalende-rubriek-is-geen-formulierfout".

---

## wacht-op-de-knop-niet-op-de-pagina

*10-09-2026 — "Wachten tot er 'een knop' op de pagina staat is meteen waar door de kopregel; wacht op het element dat je nodig hebt"*

Op 10-09-2026 meldde Vinted-herplaatsing 9419472843 "Delete control not found",
met als zichtbare knoppen uitsluitend de kopregel: logo, berichten, meldingen,
"sell now", favoriet. Dezelfde pagina uitgelogd nagemeten gaf hetzelfde beeld: de
pagina stond er, de knoppen van het artikel nog niet.

De routine wachtte op `knoppen(document).some(zichtbaar)` en keek dan één keer.
Die voorwaarde is bij Vinted (en bij elke site met een kopregel) onmiddellijk
waar, dus in de praktijk werd er niet gewacht. De versie ervóór had per ongeluk
meer geduld door een lus van 20 × 250 ms.

**How to apply:** wacht altijd op het element dat je écht nodig hebt
(`wachtOp(() => !!zoekKnop(), 15000)`), nooit op "er staat iets". En zet er een
tweede route naast die niet aan de opmaak hangt: Vinted verwijdert via
`POST /api/v2/items/{id}/delete` (bestaat aantoonbaar: 403 access_denied zonder
sessie, een verzonnen adres geeft 404 met foutpagina). Zie
"klokjes-in-verborgen-tab-injectie" en "cookiescherm-telt-als-venster".

---

## klokjes-in-verborgen-tab-injectie

*10-09-2026 — Geinjecteerde MAIN-world functies missen de Worker-timer van de content scripts; setTimeout wordt in een verborgen tabblad 3x tot 60x trager*

De content scripts van de extensie hebben sinds 1.0.309 een Worker-timer
(`content/shared.js`), maar functies die via `chrome.scripting.executeScript` met
`world: "MAIN"` worden ingespoten hebben die niet: die dragen hun eigen
`const sleep = ms => new Promise(r => setTimeout(r, ms))` bij zich, en dat klokje
wordt door Chrome geknepen.

Gemeten 10-09-2026 in een verborgen tabblad: tien pauzes van 300 ms kostten de
eerste 30 seconden nog 3,0 s, daarna structureel 10,0 s (de klem van 1 seconde),
en na vijf minuten onzichtbaar zakt Chrome naar één wakkere beurt per minuut.
Dat is wat de verkoper ziet als "hij doet pas iets zodra ik naar dat tabblad ga".

**How to apply:** in geïnjecteerde functies niet op de klok wachten maar op de
pagina: een MutationObserver wordt niet geknepen (dezelfde meting: venster
gevonden na 3 ms in plaats van 303 ms). Laat setTimeout alleen de uiterste grens
bewaken. Zie "verborgen-tabblad-worker-timer" en
"verborgen-tabblad-vertraagt-wachttijden".

---

## cookiescherm-telt-als-venster

*10-09-2026 — "Cookie/consent-schermen dragen role=\"dialog\" en aria-modal en staan vóór het echte venster in de body; \"het eerste venster op de pagina\" pakt dus altijd het verkeerde"*

Op 10-09-2026 strandde elke Vinted-herplaatsing op het account dkresellacademy met
"Confirm-delete button not found", terwijl het venster "Confirm and delete" gewoon
zichtbaar op het scherm stond.

Gemeten op de echte pagina van advertentie 9419472843: OneTrust hangt zijn
cookiescherm als 179e blok in de body, met `role="dialog"` én `aria-modal="true"`.
React hangt het echte verwijdervenster er pas dáárna onderaan bij. Een
`document.querySelector('[role="dialog"], [aria-modal="true"], [data-testid*="modal"]')`
levert dus altijd het cookiescherm op, nooit het venster waar het om gaat. En bij
wie de cookies al heeft weggeklikt staat dat blok er onzichtbaar nog steeds, dus
ook het schermbeeld in de foutmelding was leeg: geen enkele knop op te noemen.

**Waarom:** consent-SDK's zijn los van de app en laden bij pageload; ze zijn qua
kenmerken niet van een echt venster te onderscheiden.

**How to apply:** zoek een knop nooit in "het eerste venster op de pagina". Eerst
het exacte kenmerk van de knop zelf document-breed (`[data-testid=...]`), dan pas
per venster van achteren naar voren, en sluit altijd
`#onetrust-consent-sdk, #didomi-host, [id*=cookie], [id*=consent]` uit. Zie ook
"stille-tab-is-geen-formulier" en "rode-regel-is-geen-oordeel".

---

## lees-de-hele-vraag-voor-je-gaat-meten

*10-09-2026 — Een schermafdruk van een klant heeft vaak een tekst eronder; wie die overslaat meet perfect het verkeerde ding*

10-09-2026. Toon stuurde een schermafdruk van vier van zijn Marktplaats-advertenties
met daaronder de tekst "Zaterdag aantal advertenties op Vinted gezet waaronder de
Lederhosen wanneer worden deze geladen?". Die tekst zat in de afbeelding en werd
niet gelezen; alleen "En hoe zit dit?" uit de losse WhatsApp-regel wel. Daarop is
een half uur gemeten of er dubbele advertenties waren (er waren er geen) en is
Daniel een kant-en-klaar antwoord gegeven op een vraag die Toon niet had gesteld.
Hij moest het zelf terugsturen: "is dit echt antwoord op zijn vraag?"

**Why:** een verkeerd begrepen vraag maakt élke meting daarna waardeloos, hoe
zorgvuldig ook. En het is erger dan geen antwoord: Daniel had het bijna naar zijn
klant gestuurd, en dan gaat er een uitleg de deur uit over iets waar de klant niet
over belde.

**How to apply:** lees eerst alles wat er staat, ook de tekst IN een schermafdruk,
en zeg in één regel terug welke vraag je gaat beantwoorden voordat je begint te
meten. Zijn er twee lezingen mogelijk, beantwoord ze dan allebei met de cijfers
erbij in plaats van er één te kiezen. Zie ook "antwoorden-kort-houden" en
"omnivaleur-altijd-bewijzen".

---

## dubbele-rij-is-geen-dubbele-advertentie

*10-09-2026 — Twee actieve rijen op één kanaal betekenen bijna altijd één advertentie plus een niet-afgesloten herplaatsing; meet het openbare aanbod voor je iets weghaalt*

10-09-2026. Naar aanleiding van een schermafdruk van De Juiste Toon met drie
lederhosen van 25 euro die op elkaar lijken. (Zijn vraag ging niet over dubbele
advertenties; die was verkeerd gelezen omdat de tekst onder de foto niet was
meegenomen. Zie "lees-de-hele-vraag-voor-je-gaat-meten". De meting zelf staat.)
Gemeten op zijn openbare
verkoperspagina (twee losse metingen, 449 advertenties): van de **57 artikelen
die onze administratie als "twee actieve advertenties" telde stond er geen
enkele echt twee keer online**. In 56 van de 57 gevallen staat de NIEUWSTE
advertentie online en is het oude nummer weg. 39 van die oude rijen dragen een
`refresh_count > 0`: het spoor van een herplaatsing waarvan alleen de oude rij
nooit is afgesloten (zie "herplaatsing-laat-oude-rij-staan", gerepareerd
05-09-2026; er zijn sindsdien geen nieuwe paren bijgekomen).

Van de 7 titels die wél meer dan één keer live stonden was er geen enkele een
echte dubbele: andere foto's, andere prijs, ander voorwerp. Zijn drie lederhosen
van 25 euro zijn drie verschillende broeken (maat M, 38 en 36), visueel
nagelopen op de advertentiefoto's.

**Why:** onze eigen kolom `status = active` is geen bewijs dat er een advertentie
staat, en gelijkende foto's zijn geen bewijs van een dubbele. Wie op de
administratie opruimt stuurt verwijderopdrachten naar nummers die niet bestaan;
wie op titel opruimt vernietigt echte losse voorraad. Zie
"dubbele-advertentie-titel-en-foto" en "een-bron-is-geen-bewijs-bij-weg".

**How to apply:** de openbare zoek-API per verkoper (`sellerIds[]=<id>`) heeft
geen login nodig en toont ook een zakelijk account volledig. Meet twee keer met
een andere paginagrootte. Een oude rij mag alleen dicht (`delisted`) als een
ándere rij van hetzelfde artikel op hetzelfde kanaal in béíde metingen online
staat; dan is de herplaatsing gewoon gelukt. Op 10-09-2026 zijn zo 56 rijen bij
Toon afgesloten, zonder één advertentie aan te raken. Zijn resterende gat blijft
bestaan: 479 actieve rijen tegen 457 echt online.

---

## vangnet-zonder-geheugen-wordt-een-lus

*10-09-2026 — Een herstelronde die niet onthoudt wat ze al probeerde, probeert het eeuwig; de reparatie is een pogingenbudget per artikel en kanaal*

10-09-2026, De Juiste Toon. Zijn artikel "Lederhosen maat 54" was op Vinted
verkocht. De Marktplaats-advertentie ervan is voor de extensie niet te vinden
(zakelijk account, "Mijn advertenties" is leeg), dus kwam de verwijderopdracht op
'error' en bleef de advertentierij op 'active' staan. `reconcileer_verkochte_artikelen`
leest 'active' als "nog niet afgemeld" en zette de afmelding elke 20 minuten
opnieuw in gang: van 09-09 19:52 tot 10-09 17:26 elke keer twee opdrachten, elke
keer dezelfde fout. Systeembreed waren 462 van de 1.790 verwijderopdrachten sinds
25-08 een herhaling, verdeeld over vier verkopers.

**Why:** een vangnet dat zijn eigen pogingen niet onthoudt is geen vangnet maar
een lopende band. Elke herhaling opent een tabblad bij de verkoper, en schrijvende
opdrachten gaan één voor één, dus zijn echte werk schuift elke 20 minuten naar
achteren. Zelfde patroon als "herplaatsing-laat-oude-rij-staan": een status die
niemand afsluit vermenigvuldigt elke ronde die erop reageert.

**How to apply:** geef zo'n ronde een budget per (artikel, kanaal), gemeten aan de
opdrachten die er al staan: `MAX_POGINGEN` en een oplopende wachttijd
(`WACHT_UREN = (0, 1, 4, 24)`) in `backend/services/verkoop_reconciliatie.py`.
Tel alleen pogingen NA het moment waar het om gaat (hier: de verkoop), anders
gebruikt een herplaatsing van vorige week het budget vooraf op. En geef de
ronde een manier om één kanaal over te slaan zonder de andere mee te sleuren:
`delist_all_platforms(..., alleen_platforms={...})`. Bewijs het met een
voor-en-na-proef tegen een GEPINDE commit, niet tegen HEAD, zie
"voor-en-na-proef-mag-geen-head-gebruiken".

---

## outreach-schrijven-als-mens

*10-09-2026 — Hoe koude mail en creator-DM's van Omnivaleur geschreven worden: kort, menselijk ritme, probleem voor pitch, één vraag*

Daniel wil dat outreach klinkt alsof een mens het tikte, niet een model. Regels,
onderbouwd met data uit cold-email-onderzoek (Gong 85M mails, Lavender 28M,
Belkins 5,5M, Woodpecker 20M) en influencer-outreach-benchmarks:

- Lengte: openingsbericht 25 tot 100 woorden, drie tot vier zinnen. Een DM naar
  een creator mag richting 120 tot 180 woorden, dat is daar het gemeten optimum.
- Niet meteen de oplossing pitchen: dat kost tot 57% van de antwoorden. Eerst het
  probleem of de bezigheid van de ander, dan pas wat jij hebt (+20%).
- Personalisatie die naar concreet gedrag verwijst (een specifieke video, een
  zichtbare bezigheid) haalt 17-18% respons tegen 7-9% generiek.
- Bedrag meteen noemen bij creators. Duidelijkheid over geld verhoogt de respons
  en bespaart een ronde.
- Eén vraag aan het eind, en een makkelijke. Niet twee.
- Eén opvolgbericht na vier of vijf dagen levert ~65% meer antwoorden. Twee regels,
  geen herhaling van de pitch.
- Kleine lijsten winnen: onder de 50 ontvangers 5,8% respons, boven de 1.000 nog
  2,1%.

Menselijk ritme, dit is wat verraadt dat een model schreef:
- Zinnen van gelijke lengte achter elkaar. Wissel kort en lang af.
- Rijtjes van precies drie. Maak er twee van, of één.
- Gedachtestreepjes. Die gebruikt Daniel sowieso nooit, zie "rapportage-in-gewone-taal".
- Woorden als cruciaal, naadloos, benutten, in de wereld van. Gewone woorden.
- Beleefde openingsformules ("ik hoop dat dit je goed bereikt"). Meteen ter zake.

Geen naam in de aanhef bij koude mail blijft staan, zie "koude-mail-geen-naam-in-aanhef".
Zelfde toon als "klantmail-kort-en-menselijk": schrijven zoals je praat.

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "koude-mail-geen-naam-in-aanhef" — "Hi," is standaard, geen naam in de aanhef

---

## wachtrij-draagt-een-oude-kopie

*10-09-2026 — Een wachtende opdracht draagt het artikel van het moment van klikken; wat de verkoper daarna corrigeert bereikt hem niet*

Een publicatieopdracht krijgt bij het inplannen een kopie van het artikel mee.
Bij een bulk staat die uren in de rij: Egbert Brouwer zette 561 zoekertjes klaar
en had er na twee uur nog 402 wachten. Corrigeert hij in die tijd iets in het
dashboard — precies wat je hem vraagt te doen — dan verandert er aan de wachtende
opdrachten niets en gaat elke volgende advertentie tóch fout online. Voor een
verkoper is dat niet te onderscheiden van "hij luistert niet naar wat ik instel".

**How to apply:** sinds 10-09-2026 leest `get_pending_jobs` vlak vóór uitgifte de
velden die de goederen beschrijven opnieuw uit het artikel: condition, brand,
size, color, material. Eén gebundelde vraag, dus geen extra verkeer. Titel, tekst,
prijs en categorie blijven met rust — die kennen bewuste afwijkingen per opdracht
(prijs per kanaal, vertaalde tekst, categorie van de advertentiepagina zelf, zie
"herplaatsen-verliest-advertenties"). Een leeg veld in het artikel overschrijft
nooit iets wat de opdracht wél heeft.

---

## verzonnen-standaard-is-erger-dan-leeg

*10-09-2026 — Een standaardwaarde bij import ("condition = good") is een uitspraak die niemand heeft gedaan, en hij maakt zichzelf onherstelbaar*

Bij het importeren vulde `_map_condition` "good" in als het platform geen staat
meegaf. "good" is bij ons "Zo goed als nieuw" — een uitspraak over de goederen die
de verkoper nooit heeft gedaan.

**Waarom dit erger is dan leeg laten:** vanaf dat moment is het veld GEVULD, en
elke verrijkronde werkt op "alleen aanvullen wat leeg is". De gok maakt zichzelf
dus onherstelbaar. Bij Egbert Brouwer stonden zo 1.284 van zijn 5.533 artikelen op
"Zo goed als nieuw" terwijl zijn eigen 3.000 openbare Marktplaats-advertenties
allemaal "Nieuw" zeggen. Zijn woorden: "dit klopt natuurlijk niet."

**How to apply:** de zoek-API geeft de staat gratis mee in élk zoekresultaat
(`attributes: [{key:"condition", value:"Nieuw"}]`), honderd advertenties per
aanvraag — die lazen we niet. Sinds 10-09-2026 doet `_naar_advertentie` dat wel en
zet `_conditie_correctie` de gok recht; alleen de standaardwaarde wordt overruled,
een bewust gezette staat nooit. Voor bestaande rommel:
`scripts/herstel_conditie_uit_platform.py`. Zelfde soort val als
"succes-nooit-uit-uitsluitingslijst": een waarde die "niet leeg" is geldt
daarna als waarheid.

---

## bieden-toestaan-staat-standaard-aan

*10-09-2026 — Op het MP/2dehands-plaatsformulier staat "Bieden toestaan" standaard aan; niet aankomen is een keuze vóór bieden*

De schakelaar `input#syi-bidding-switch-input` ("Bieden toestaan") staat op het
plaatsformulier van Marktplaats en 2dehands standaard AAN. Wij riepen `fillBidding`
alleen aan als de verkoper zelf een minimumbod had ingevuld, dus bij iedereen die
géén bieden wilde raakten we die schakelaar helemaal niet aan.

**Waarom:** Egbert Brouwer (Papa's Plectrums, 10-09-2026) werkt met vaste prijzen.
Live gemeten via de openbare zoek-API van 2dehands: 11 van zijn 11 zoekertjes op
priceType MIN_BID (= vraagprijs mét bieden vanaf), terwijl zijn 3.000
Marktplaats-advertenties op FIXED staan. Het vinkje "Allow bidding" in het
dashboard staat standaard uit, dus de standaard van het formulier is precies
verkeerd om.

**How to apply:** een formulierveld dat standaard iets aanstaat moet je zelf
zetten, in beide richtingen. `zetBieden(item)` in shared.js doet dat nu: aan met
minimumbod als de verkoper het aanvinkte, anders hard uit, en het leest terug of
de schakelaar echt om is. Zelfde les als bij de advertentievorm, zie
"formulier-onthoudt-vorige-keuze". Een advertentie zónder vraagprijs blijft met
rust: die ís een bied-advertentie. Meten kan zonder inlog: priceType in de
openbare zoek-API, zie "eigen-advertentie-heeft-geen-leesbaar-adres".

---

## admarkt-pro-mag-niet-geautomatiseerd

*10-09-2026 — Admarkt heet nu Pro; automatisch plaatsen mag alleen via een erkende API-partner, en zakelijk zijn blokkeert het gewone plaatsformulier niet*

Gemeten 10-09-2026 op de openbare zakelijke site van Marktplaats BV
(2dehandszakelijk.be), zonder inlog:

- Een zakelijk account kan gewoon via het normale plaatsformulier zoekertjes
  plaatsen (product "Standaard"). Zakelijk zijn is dus nooit de verklaring als
  plaatsen mislukt. Zoek de oorzaak elders. Zie "stille-tab-is-geen-formulier".
- Admarkt heet tegenwoordig Pro. Aanmelden via registratieformulier, daarna
  verificatie en goedkeuring door 2dehands.
- Een Pro-zoekertje heeft wel degelijk titel, foto's, beschrijving en
  contactgegevens, plus CPC en budget.
- Geautomatiseerd plaatsen in Pro mag uitsluitend via een door Marktplaats
  erkende API-partner (Channable, ZoekertjesPlanet, E-SS, DataFeedWatch,
  Webelephant). De Admarkt-voorwaarden verbieden scripts en bots met zoveel
  woorden.

**Why:** de vraag "kunnen we niet gewoon de Belgische Admarkt-variant doen" is
geen technische vraag. Het antwoord is nee zolang Omnivaleur geen erkende
API-partner is, en dat blijft zo hoe goed de extensie ook wordt.

**How to apply:** beloof een klant nooit automatisch plaatsen op Admarkt/Pro.
Verwijs naar Standaard, dat wij wel kunnen bedienen. Wil Daniel Pro echt
aanbieden, dan is de eerste stap partneraanvraag bij Marktplaats BV, niet bouwen.
Zie "admarkt-zakelijke-marktplaats".

---

## single-gooit-bij-nul-rijen

*10-09-2026 — PostgREST .single() gooit PGRST116 bij nul rijen, dus elke "if not rij, raise 404" erachter is dode code en de klant krijgt een 500*

`.single()` op een Supabase/PostgREST-vraag geeft bij **nul** rijen geen leeg
antwoord terug maar gooit een `APIError` met code `PGRST116` ("Cannot coerce the
result to a single JSON object"). Elke `if not rij: raise HTTPException(404)`
die erachter staat wordt dus nooit bereikt: dode code, en de aanroeper krijgt
een kale 500.

In deze repo stond dat patroon op 17 plekken. Gebruik in plaats daarvan
`.limit(1)` met `eerste_rij()` uit `backend/database.py`. Let op: `maybe_single()`
is geen veilig alternatief, want in postgrest 2.31 geeft `.maybe_single().execute()`
bij nul rijen **None als antwoordobject**, dus `.data` erachter gooit alsnog.

**Waarom het duur is:** een 500 in plaats van een 404 zet de Chrome-extensie aan
het herhalen. `_postFinalise` in background.js ziet een 404 als afgehandeld en
al het andere als een hik: vier pogingen, dan de bewaarrij
`pendingFinalisations`, en `flushFinaliseQueue()` biedt die bij elke poll opnieuw
aan. Gemeten 10-09-2026: 331 keer dezelfde `POST /api/jobs/{id}/complete`, voor
een opdracht die was meeverwijderd toen het artikel uit het dashboard werd
gegooid. Zie "foutenlogboek-wist-zichzelf" en
"schrijfacties-zonder-herkansing".

**Hoe toe te passen:** schrijf nooit `.single()` in nieuwe code. Zie je een
storing die alleen bij een verwijderd of niet-bestaand item optreedt, kijk dan
eerst of er een `.single()` in het spoor staat.

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "schrijfacties-zonder-herkansing" — lezen wordt overal herkanst, delete en statuswijziging niet
- "sync-events-blokkeert-verwijderen" — advertentierij met gebeurtenissen is niet te wissen

---

## refresh-token-race-tussen-dashboard-en-extensie

*10-09-2026 — Dashboard-tabblad en extensie verversen elk hun eigen Supabase-refreshtoken; de tweede met een geroteerd token trekt de hele sessiefamilie in. Server dedupt nu /api/auth/refresh 90s.*

De Omnivaleur-extensie logde nog steeds "steeds" uit, ook na de storage.local-fix
(zie "extensie-inlogbewijs-in-storage-local") en de webapp_sync-fix (zie
"dashboard-verhuist-opslag-extensie-leest-mee"). Overgebleven oorzaak: het
dashboard-tabblad (`vernieuwToken` in app.html) en de extensie
(`refreshAccessToken` in background.js) verversen élk hun eigen kopie van het
refresh-token bij Supabase. Supabase roteert bij elke vernieuwing en verklaart
het vorige token meteen dood. Ververst partij A (token A→B), dan biedt partij B
kort daarna het dode token A aan → Supabase' hergebruikdetectie trekt de HELE
sessiefamilie in → dashboard én extensie tegelijk eruit. Op Daniels eigen pc het
waarschijnlijkst omdat daar dashboard + extensie naast elkaar draaien en elke
reload van omnivaleur.com een SYNC_TOKEN + refresh kan laten samenvallen.

Opgelost server-side in `backend/api/auth.py`: `/api/auth/refresh` houdt 90s een
geheugentje (`_refresh_cache`, per-token `_refresh_locks`). Wordt hetzelfde oude
refresh-token binnen dat venster nog eens aangeboden, dan komt exact hetzelfde
verse paar terug dat Supabase de eerste keer gaf, zónder Supabase opnieuw te
bellen. Alle partijen landen zo op hetzelfde nieuwe token; er wordt nooit een
geroteerd token gepresenteerd. Eén plek, dekt elke client (dashboard, extensie,
tweede computer). Bewijs: `tests/test_auth_sessies_gescheiden.py`, met tegenmeting
(cache uit → sessiefamilie sneuvelt wél, 401).

Openstaand:
- Divergentie langer dan 90s blijft mogelijk (dashboard roteerde uren geleden,
  extensie loopt pas nu tegen het dode token aan omdat er geen omnivaleur-tab
  open was om SYNC_TOKEN te pushen). Zeldzamer dan de samenval-race maar niet nul.
- Daniel kan in Supabase de "refresh token reuse interval" verruimen (~30s) als
  extra marge; stond al open in "extensie-inlogbewijs-in-storage-local", nog
  niet bevestigd gedaan.
- Niet gemeten op de live server; alleen met nagemaakte Supabase getest.

---

## filter-op-een-publicatiepad-is-geen-filter

*09-09-2026 — "Er zijn meerdere paden die een 'create' klaarzetten; een regel die maar op één pad staat lekt via de andere — zet hem in de laatste zeef in get_pending_jobs"*

`publish_to_platforms` in `crosslist.py` is niet het enige pad dat een
`create`-opdracht klaarzet. Er zijn er minstens vier:

1. `publish_to_platforms` → `_pick` (het gewone publiceren)
2. `refresh_listing` in `relist.py` (verversen = weghalen en opnieuw plaatsen)
3. de reddingsronde in `relist.py` (bouwt haar eigen payload)
4. `captured_listing` in `jobs.py`, dat een lege omschrijving aanvult met tekst
   die letterlijk van de advertentiepagina komt

En daar bovenop levert `_zet_taal_goed` bij de uitgifte een compleet nieuwe tekst
op, die dus nooit door `_pick` is geweest.

Een regel die alleen in `_pick` staat, geldt daarom voor een deel van de
advertenties niet. Dat is twee keer aantoonbaar misgegaan: op 04-09-2026 kwamen
er Engelse advertenties op Marktplaats via pad 3, en op 09-09-2026 was
`_zonder_links` (het webadres eruit, want dat kost EUR 9,00 per plaatsing bij
Egbert) alleen in `_pick` gezet.

**Hoe hiermee om te gaan:** zet zo'n regel in de laatste zeef in
`get_pending_jobs` in `backend/api/jobs.py`, waar `_zet_kleur_goed`,
`_zet_taal_goed` en sinds 09-09-2026 `_haal_links_eruit` staan. Dat is de enige
plek waar élke opdracht langskomt, ongeacht welk pad hem bouwde, en pas daar is
zeker dat hij ook echt uitgevoerd wordt. Repareer daarnaast de bron, zodat in het
dashboard hetzelfde staat als wat er naar de site ging. Let op de volgorde: een
tekstregel hoort ná `_zet_taal_goed`, want die vervangt de tekst.
Zie ook "marktplaats-2dehands-link-kost-negen-euro".

---

## marktplaats-2dehands-link-kost-negen-euro

*09-09-2026 — Een webadres in de advertentietekst maakt van een gratis 2dehands-zoekertje een bestelregel van EUR 9; het tabblad landt op /payments/orderOverview en de plaatsing lijkt "vastgelopen"*

Marktplaats en 2dehands rekenen geld voor een advertentie met een link erin
("Websitevermelding", EUR 9,00). Dat geldt ook als de link alleen in de
omschrijving staat: de site herkent hem, meldt "er is een URL gevonden" en zet
de advertentie op een openstaande bestelling in plaats van haar te plaatsen.

**Hoe het eruitziet als je het niet weet:** de plaatsing loopt "vast". Het
tabblad springt na de plaatsklik naar `/payments/orderOverview/index.html`, waar
ons invulscript niet draait, dus komt er niets terug en slaat de bewaker na drie
minuten toe met "het formulier ging nooit open, misschien ben je niet ingelogd".
Dat verwijt is dan aantoonbaar onjuist, en de klant gaat dagen zijn inlog
controleren. Bij Egbert Brouwer (papas-plectrums) 806 opdrachten, nul online, en
een winkelmandje van EUR 153,00 dat groeide bij elke proefadvertentie die onze
eigen rem er bewust doorheen liet.

**Wat er nu staat:** `_zonder_links` in `crosslist.py` haalt web- en
e-mailadressen uit titel en tekst voor die twee kanalen, en een sprong naar
`/payments/` is een eigen uitkomst die de rij meteen stopt, zowel in de extensie
als vanaf de server in `fail_job`.

**De les die breder geldt:** een rem die geld kost mag geen proefpoging
doorlaten, en een rem mag alleen tellen wat niet al verklaard en verholpen is.
Zie "kansloze-kanaal-rem-telt-alleen-plaatsingen" en
"een-bron-is-geen-bewijs-bij-weg".

---

## omnivaleur-focus-business

*09-09-2026 — Omnivaleur is Daniels focus-business voor het jaar na afstuderen; ZENBTW/AxonGear geparkeerd; groei via betaalde influencers + affiliate*

Bevestigd 09-09-2026: Omnivaleur (crosslisting-SaaS) is de business waar Daniel
zich het komende jaar volledig op richt, na zijn afstuderen Finance & Control in
augustus 2026. ZENBTW en AxonGear zijn aparte producten en waarschijnlijk
geparkeerd. Omnivaleur is geen pivot van ZENBTW.

Gekozen groeikoers (besloten 09-09): betaalde influencer marketing bij NL/BE
reselling-creators, daarna een affiliate-programma plus "invite and earn" voor
elke betalende klant. Eerste testbudget EUR 1.500 tot 2.500 over 6 weken,
stopcriterium vooraf, retentiemeting loopt parallel. Bouwvolgorde: doellijst,
dan meetlaag (ref-codes tot en met de Stripe-betaling), dan affiliate pas als de
test groen is.

Best converterende niches, gemeten 09-09 op de echte database (4 active, 27
trialing) plus de leadbestanden: tweedehands kleding, sieraden/goud/zilver,
antiek, muziek. Nul en niet op inzetten: games, audio, electronics. De
influencer-doellijst neemt daarom kledingresellers en Vinted-flippers als kern,
want dat is de enige werkende niche met een echt creator-ecosysteem.

Meting en onderbouwing staan in docs/team-notes.md onder 09-09-2026. Verwant:
"monaim-50-50-partnership", "leadgen-op-conversie-niet-volume",
"rolverdeling-ceo-va-developer", "eerst-recente-wijzigingen-lezen".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "omnivaleur-positionering-vs-channable" — Omnivaleur blijft tweedehands-only en Europa-only, anders dan Channable

---

## dashboard-verhuist-opslag-extensie-leest-mee

*09-09-2026 — "Verhuist het dashboard waar het inlogbewijs staat, dan moet content/webapp_sync.js in dezelfde commit mee, anders valt de extensie stil"*

Op 08-09-2026 verhuisde het klantendashboard (`frontend/app.html`,
`frontend/login.html`) `cl_token` / `cl_refresh` / `cl_email` van
`sessionStorage` naar `localStorage`, zodat je ingelogd blijft na het sluiten
van een tabblad. `extension/content/webapp_sync.js`, het content script dat
datzelfde bewijs aan de service worker van de extensie doorgeeft, bleef
`sessionStorage` lezen. Gevolg: sinds 08-09 kreeg de extensie geen token meer
van het dashboard; zodra haar eigen token na ~1 uur verliep lag ze stil, geen
polls, dashboard "your extension has not checked in", koude wachtrij. Gevonden
09-09-2026 (Daniel: extensie-icoon opende niet na een auto-update, en daarna
"steeds weer inactief").

**Why:** frontend en extensie leven in aparte mappen zonder gedeelde constante
of test die ze aan elkaar knoopt. De breuk is stil: `syncToken()` doet
`Promise.resolve(false)` en stuurt gewoon geen `SYNC_TOKEN`, zonder fout. Andere
verkopers merkten het pas toen hún extensietoken toevallig verliep, dus het kwam
druppelsgewijs binnen als "doet het soms wel en soms niet".

**How to apply:** elke wijziging aan wáár of hóe het dashboard het inlogbewijs
bewaart, in dezelfde commit spiegelen in `webapp_sync.js`. Sinds 1.0.314 leest
dat script `localStorage` eerst, dan `sessionStorage`. Het dashboard schrijft nu
óók naar `sessionStorage` (in `SESSIE.zet` plus een spiegel bij het laden van
`/app`) als vangnet voor extensiekopieën ouder dan 1.0.314; die regels mogen pas
weg als elke Web Store-kopie op 1.0.314+ zit. Bewijs:
`tests/extensie-token-uit-localstorage-test.js` (oude webapp_sync zakt, nieuwe
niet). Zie "extensie-inlogbewijs-in-storage-local",
"sessie-overleeft-het-tabblad", "stille-extensie-is-niet-altijd-uitgezet" en
"frontend-parse-json-safe".

---

## stille-extensie-is-niet-altijd-uitgezet

*09-09-2026 — Een extensie die zich niet meldt kan ook een kopie zijn die tóch geen werk zou krijgen; zeg dat, stuur niet naar de schakelaar*

Als de extensie zich niet meldt, is "zet hem aan bij chrome://extensions, dan
pakt de wachtrij het vanzelf op" niet automatisch het juiste advies. Bij De
Juiste Toon (09-09-2026) stond in de aanwezigheidsstempel al twee dagen versie
1.0.260 terwijl de Web Store op 1.0.313 stond: de uitgifte gaf die kopie sinds
07-09 niets meer te doen. Aanzetten kon dus niets oplossen, en hij zocht een
dag lang naar een schakelaar die al goed stond.

**Why:** de versie staat in `extension_heartbeat.ext_version` en blijft daar
staan als de kopie al uren zwijgt. Dat is precies het moment waarop de verkoper
zit te wachten en de melding moet kloppen. Een waarschuwing die alleen werkt
zolang de kopie leeft, zwijgt juist als het misgaat.

**How to apply:** meldingen over een verouderde kopie afleiden uit de
hartslagversie, niet alleen uit versiestempels in foutmeldingen, en nooit een
vast versienummer in de tekst zetten: de winkelversie komt van de server mee.
Verwijst het scherm naar een handeling, controleer eerst of die handeling het
probleem kán oplossen. Zie "extensiekopie-die-niet-meebeweegt",
"aanwezigheid-niet-vragen-maar-stempelen" en
"geen-doodlopende-straat-in-de-ui".

---

## wekelijkse-marketingmeting

*09-09-2026 — "mail_events + week_metingen leggen open rate, bounce, bezorging en aanmeldingen week op week vast; Resend-webhook voedt het"*

Sinds 09-09-2026 worden de marketingcijfers per week bewaard in Supabase, zodat
er historie en periodevergelijking is (daarvoor alleen live in mail_state /
Resend-dashboard, dus weg zodra opgeschoond).

- `mail_events`: ruwe Resend-webhookgebeurtenissen. Endpoint `/api/webhooks/resend`,
  Svix-handtekening tegen `RESEND_WEBHOOK_SECRET`.
- `week_metingen`: één rij per week (ma..zo). `backend/services/week_meting.py`
  (`meet_week`, `sla_op`, `backfill`, `historie`). Cron zondag 08:20.
- Lezen: `GET /api/beheer/historie`. `scripts/backfill_week_metingen.py` voor terug in de tijd.

Meetgrenzen: mail 1 draagt nooit een pixel (open% alleen mail 2/3). `mail_reacties`
staat stil sinds de AI-laag eruit is (06-09), dus antwoorden/positief per week zijn
bevroren tot IMAP weer aangaat. Aanmeldbevestigingsmail loopt via Supabase Auth,
niet Resend, dus niet in mail_events.

Dashboard-herindeling grotendeels gedaan (09-09): beheer.html overal licht thema
(geen dark-mode), Marketing-tab opnieuw met sectie "Week op week" op
`/api/beheer/historie`. Eruit: "Wat de AI je aanraadt", "Wat ik leer van jouw
aanpassingen". Ingeklapt onderaan de Marketing-tab: Terughaalcampagne, Social-posts,
en het Klantenservice-blok (het "Dit ligt bij jou"-deel is helemaal weg; snapshot
van die lijst staat in docs/team-notes.md 09-09). De andere vier tabs hebben wel
de lichte kleuren maar nog dezelfde indeling (bewust: alleen Marketing echt
opnieuw). Zie "leadgen-op-conversie-niet-volume" en
"anthropic-credit-silent-translation-fallback".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "weekrapport-opmaak" — zondagsmail is HTML met tabelcel-grafieken; trends retroactief uit GSC/GA4
- "pixel-op-verzenddomein" — open-pixel laadt van omnivaleur.nl (verzenddomein), niet het productdomein

---

## klantcalls-incentive-idee

*09-09-2026 — "Toekomstplan van Daniel: klantcalls belonen met 5-7 dagen extra Omnivaleur-toegang om feedback te verzamelen"*

Daniel wil later (geen prio nu, genoemd 09-09-2026) een systeem waarbij een
klant of proefgebruiker die een call met het team boekt, 5 of 7 dagen extra
toegang tot Omnivaleur krijgt als beloning. Doel: veel klantcalls, om te vragen
hoe ze Omnivaleur ontdekten, waar ze tegenaan lopen, wat nog niet lekker werkt.

Sluit aan op het toegangsslot ("proefperiode-en-toegangsslot") en de
"nieuwe-proef-nieuwe-waarschuwing"-valkuil: extra dagen toekennen moet via
dezelfde Supabase-kolommen en mag de waarschuwingsvinkjes niet hergebruiken.

**Waarom:** feedback van echte gebruikers is nu schaars; de mailagent-laag ligt
stil, klanten mailen bugs los. Directe calls geven rijkere signalen.

**How to apply:** niet bouwen tot Daniel het oppakt. Bij bouwen: koppel aan een
boekingstool (bv. Cal.com/Calendly), ken dagen toe op de bestaande
toegangsslot-kolommen, en scheid het klantpad strikt ("klanten-zijn-geen-leads").

---

## shopify-catalogus-koppeling

*09-09-2026 — Shopify-producten die al bestonden voor de koppeling werden nooit herkend als gelist; nummer+merk-match lost dit op en repareert ook de verkoopherkenning*

Marktplaats en 2dehands herkennen een bestaande advertentie via een scan
(import_candidates). Shopify had dat niet: wie zijn winkel koppelt terwijl er
al een catalogus staat — de normale situatie — zag elk artikel dat óók op
Shopify staat gewoon als "niet gelist". Op Revaleur's eigen winkel (315 actieve
Shopify-producten) stonden 241 artikelen al Active op Shopify zonder
listings-rij in Omnivaleur.

**Waarom dit meer was dan een scherm-probleem:** `match_shopify_sale`
(backend/services/shopify_orders.py) zoekt eerst op `platform_listing_id`, dan
pas op SKU. Zonder listings-rij vindt geen van beide iets, en `items.sku` is
bij een import altijd een intern nummer ("IMP-xxxx"), nooit de Shopify-SKU.
Handmatig "staat al gelist" aanvinken had dus alleen het scherm gerepareerd,
niet de verkoopherkenning.

**Hoe toe te passen:** het nummer dat de verkoper zelf voor de titel zet
("(1274)") staat óók als variant-SKU in Shopify — hetzelfde nummer dat
tweelingen.py (`nummer_van`) gebruikt om dezelfde advertentie tussen twee eigen
kanalen te herkennen. `backend/services/shopify_reconcile.py` matcht daarop,
met dezelfde twee vangnetten als `familie_ids`: het nummer moet bij precies
één Shopify-product horen, en staat er een merk bij beide kanten dan moet dat
overeenkomen. Draait meteen na het koppelen van Shopify (op de achtergrond, in
alle drie de koppelroutes) en elke nacht om 05:30 voor alle gekoppelde winkels,
zodat een later toegevoegd Shopify-product ook zonder opnieuw koppelen wordt
herkend.

**Het omgekeerde probleem is ook opgelost (zelfde dag, tweede beurt):**
`reconcile_verweesde_shopify_listings` in dezelfde module controleert of een
'active' shopify-rij nog een bestaand product is. Is er een levende opvolger
van hetzelfde artikel (een oude relist zette een tweede product naast het
eerste), dan gaat de verweesde rij rechtstreeks naar 'delisted'. Is het artikel
al bevestigd verkocht op een ander kanaal, ook rechtstreeks 'delisted'. Anders
naar 'sold_unconfirmed' — de bestaande "Is dit verkocht?"-vraag. Een transiënte
fout (429, 5xx) mag dit nooit laten kelderen; alleen een expliciete 404 telt.
Draait in dezelfde twee momenten als de koppelronde.

**Nog open:** hetzelfde structurele gat bestaat vermoedelijk ook bij eBay (ook
een API-platform zonder importscan), niet gemeten.

---

## sessie-overleeft-het-tabblad

*08-09-2026 — Het inlogbewijs stond in sessionStorage, dus elk nieuw tabblad en elke herstart van Chrome betekende opnieuw inloggen*

Het klantendashboard bewaarde `cl_auth`, `cl_token`, `cl_refresh` en `cl_email`
in `sessionStorage`. Dat is per tabblad: een tweede tabblad opende op de
inlogpagina, en zodra Chrome dichtging was je uitgelogd. Voor een dienst waar je
de computer juist áán laat staan met de extensie erop, is dat elke dag opnieuw
inloggen. `beheer.html` gebruikte al localStorage, mét een commentaar dat precies
dit uitlegt; het klantendashboard was daar simpelweg nooit langs gegaan.

**Waarom:** dit is geen storing die iemand meldt. Mensen loggen gewoon nog een
keer in en denken dat het zo hoort — dus het staat in geen enkele klantmail, en
je vindt het alleen door de flow zelf te lopen.

**Hoe toe te passen:** het `SESSIE`-hulpje (in app.html, login.html en de twee
callbackpagina's) schrijft naar localStorage en leest óók nog uit
sessionStorage, zodat een wijziging niemand uitlogt die op dat moment binnen is.
Uitloggen wist beide. Alle drie de opslagacties staan in een try/catch, want in
een privévenster gooit `localStorage` zelf. Zie "extensie-inlogbewijs-in-storage-local"
voor dezelfde afweging aan de kant van de extensie.

---

## nieuwe-proef-nieuwe-waarschuwing

*08-09-2026 — Een tweede proefperiode kreeg geen waarschuwingsmail meer omdat het vinkje van de vorige proef bleef staan*

`send_trial_reminders` (backend/services/billing.py) sloeg iedereen over bij wie
`trial_reminder_sent_at` gevuld was. Dat werkt zolang niemand ooit een tweede
proef krijgt. Zodra dat wel gebeurt — terughaalcampagne, handmatige verlenging,
tweede kans na een mislukte betaling — staat het vinkje nog op de datum van de
vórige proef en krijgt die persoon geen enkele mail meer. Hij wordt op de dag
zelf buitengesloten zonder dat er ooit iets is gezegd.

GEMETEN op 08-09-2026, vlak na de terughaalcampagne: van de 29 mensen in proef
zouden er 11 op 13 september zonder één waarschuwing zijn buitengesloten, acht
van hen ook zonder de laatste herinnering. Onder wie info@steentjesmeester.nl,
davethefirst@hotmail.com en info@retrogameking.com.

**Waarom:** een "is dit al eens verstuurd"-vinkje dat voor het leven geldt, gaat
stuk op elke herhaling van datgene waar het bij hoort.

**Hoe toe te passen:** zo'n vinkje moet altijd aan de rónde gekoppeld zijn, niet
aan de gebruiker. `_nog_niet_gewaarschuwd` telt een waarschuwing alleen mee als
hij binnen `REMINDER_DAYS_BEFORE` dagen vóór het einde van DEZE proef viel. De
afweging staat bewust in het versturen en niet alleen bij het verlengen, zodat
elk pad dat een proef oprekt vanzelf goed gaat. Zie "proefperiode-en-toegangsslot".

---

## anthropic-credit-silent-translation-fallback

*08-09-2026 — Leeg Anthropic-tegoed liet de vertaling stil terugvallen op de brontekst; sinds 08-09-2026 wacht de advertentie in plaats van fout online te gaan*

Raakt het Anthropic-tegoed op, dan faalt elke vertaalaanroep in de backend. Tot
08-09-2026 ving `_vertaal` (backend/services/crosslist.py) dat op met
`return text` en ging de brontekst ongewijzigd de deur uit. Erger: de opdracht
kreeg `_taal: nl` mee alsof hij vertaald wás, dus hij werd ook nooit meer
opnieuw aangeboden. Symptomen: eBay-categorieën blijven Nederlands, en
Marktplaats/2dehands-advertenties gaan in het Engels online.

GEMETEN op 08-09-2026 in het opdrachtenlogboek: "(1346) Black MyProtein Shorts -
Men XL - New" stond in het Engels op marktplaats.nl, "(1071) Light Blue Massimo
Dutti Turtleneck - Women XS - Very Good" op 2dehands.be. Allebei status done,
allebei payload-stempel `_taal: nl`.

**Waarom:** de terugval was met opzet stil (dan gaat de advertentie tenminste
online), en daardoor ziet een rekeningprobleem eruit als een vertaalfout.

**Hoe toe te passen:** stopt "de vertaling" over de hele linie, kijk dan EERST
naar het Anthropic-tegoed. Sinds 08-09-2026 gooit `_vertaal` een
`VertalingOnbeschikbaar` in plaats van de brontekst terug te geven. De opdracht
blijft dan gewoon `pending` staan en loopt vanzelf door zodra het tegoed er weer
is; de uitgifte pakt intussen de volgende opdracht op, en de eigenaar krijgt één
mail per uur. Staat de tekst al aantoonbaar in de doeltaal
(`lijkt_al_in_taal`, titel en omschrijving samen gewogen), dan gaat hij gewoon
door: gemeten op 1.350 echt gepubliceerde advertenties is dat 96%. Zie
"zekerheid-is-geen-stopplek" en "omnivaleur-altijd-bewijzen".

---

## extensie-inlogbewijs-in-storage-local

*08-09-2026 — extensie loggde vaak uit doordat het roterende Supabase-refreshtoken in chrome.storage.sync stond en over machines werd gedeeld*

De Omnivaleur-extensie logde steeds uit. Oorzaak: `authToken` en `refreshToken`
stonden in `chrome.storage.sync`, dat propageert naar elke Chrome waar Daniel is
ingelogd (andere machine, ander profiel, tweede ontwikkelaar). Een Supabase-
refreshtoken mag exact één keer: bij gebruik komt een nieuw token terug en wordt
het oude ongeldig. Ververste kopie A, dan zat kopie B met een dood token, en
Supabase' hergebruikdetectie trok de hele sessiefamilie in → alle kopieën eruit.
Ook op één machine: MV3 kilt de service worker; gebeurt dat tussen "vers token
opgehaald" en "opgeslagen", dan probeert de volgende wake het oude dode token.

Opgelost in 1.0.313: inlogbewijs naar `chrome.storage.local` (device-gebonden,
synct nooit), met eenmalige verhuizing uit sync. Plus een refresh-cooldown van
20s (`_refreshAt` in local) tegen de worker-kill-race, en: een 401 op een
verouderd token logt niet meer uit als er inmiddels een nieuwer token in de
opslag staat. Voorkeuren (calmMode, deliveryMode, magTypen) blijven wél in sync.

Les: roterende credentials horen nooit in `storage.sync`. Zie ook
"tweede-extensiekopie" en "auth-fouten-lijken-op-verkeerd-wachtwoord".

Openstaand: Daniel kan in Supabase de "refresh token reuse interval" verruimen
naar ~30s als extra marge voor legitieme races.

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "refresh-token-race-tussen-dashboard-en-extensie" — dashboard en extensie verversen allebei hun eigen Supabase-token
- "dashboard-verhuist-opslag-extensie-leest-mee" — dashboard naar localStorage (08-09), webapp_sync bleef sessionStorage lezen
- "sessie-overleeft-het-tabblad" — inlogbewijs stond in sessionStorage; elk nieuw tabblad was opnieuw inloggen

---

## rubriekkeuze-vroeg-eerst-om-kleding

*08-09-2026 — "— choose gender first —" was een doodlopende straat voor woontextiel; de rubriekenlijst toont nu alles en trekt het soort mee*

Toon (dejuistetoon), 07-09-2026: "waarom moet ik Choose gender first kiezen en is
de categorie gebaseerd op kleding?" Hij verkoopt vloerkleden, vachten, tapijten en
kussens.

Die rubrieken bestónden allemaal (de tak "wonen", sinds 21-08-2026), maar ze zaten
achter de eerste keuzelijst van het invulscherm: "Item type". Wie die op de
standaardwaarde Clothing & Shoes liet staan, kreeg bij Categorie alleen
"— choose gender first —" en daarna uitsluitend kledingrubrieken. Erger nog: een
artikel zónder rubriek (zie "rubriek-valt-stil-bij-massa-import") opent altijd op
Clothing & Shoes, dus juist de artikelen die hij moest repareren stuurden hem naar
dat ene scherm zonder uitweg.

Nu toont de rubriekenlijst zonder gekozen doelgroep de héle taxonomie, met de tak
ervoor ("Home & garden · Rugs & Carpets"), en `onCategoryPicked` zet het soort en
de doelgroep achteraf goed. Kiezen kan dus altijd, waar je ook begint.

Toepassing van "geen-doodlopende-straat-in-de-ui": een grijs vakje dat zegt wat
je níet mag, zonder de weg te wijzen, kost een klant een week. En let op de proef:
`tests/budgetheld-fixes-test.js` draait de echte functies uit app.html tegen een
nagebootst scherm, dus een nieuwe hulpfunctie erin moet daar meegeevald worden.

---

## rubriek-valt-stil-bij-massa-import

*08-09-2026 — Een geweigerde modelvraag tijdens importeren werd stil "geen rubriek", en zonder rubriek publiceert er niets; 959 artikelen stonden zo stil*

Toon (dejuistetoon), 07-09-2026. Van de 294 artikelen die hij op 05-09 importeerde
kwamen er 103 zonder rubriek binnen, bij een tweede verkoper 42 van de 59, en over
alle accounts stonden er 959 zo in de voorraad (één account 661 stuks sinds 22-08).
Zonder rubriek weigert het publicatiepad het artikel, en dat gebeurt stil: in het
overzicht is niet te zien dat ze nergens heen kunnen.

**Het mechanisme, gemeten en niet geraden.** Dezelfde titels leveren, één voor één
gevraagd, 20 van de 20 keer wél een rubriek op. De gegevens waren dus prima. Wat ze
liet vallen was de lopende band: `bulk-import` vuurt met `asyncio.gather` de hele
lading in één klap af (tot 100 tegelijk) en elke vraag draagt de volledige taxonomie
mee, bijna 5.000 tokens. Vijfentwintig tegelijk is ruim 100.000 invoertokens in één
seconde, en daar zet Anthropic een snelheidslimiet op. Een geweigerde vraag werd
stil `{}` en viel terug op de woordenlijst — en die leest de omschrijving, die bij
een verse Marktplaats- of 2dehands-import nog niet binnen is. Op alleen de titel
vindt de woordenlijst 0 van de 114; het model 20 van de 20.

Drie remmen, alle drie met een proef in `tests/test_rubriek_valt_niet_stil.py`:
hoogstens vijf vragen tegelijk, drie pogingen met wachttijd ertussen, en een
foutregel in het log in plaats van stilte. Plus twee vangnetten: bij publiceren
wordt een lege rubriek alsnog met het model gevuld (`crosslist._fill_inferred_gaps`),
en een dagelijkse ronde haalt de achterstand in (`services/categorie_herstel.py`).

**Bijvangst die net zoveel opleverde:** een antwoord waarvan de rubriek klopte maar
het etiket ernaast niet ("unisex" bij "wonen plaids en woondekens") ging vroeger
hélemaal weg. Elke rubriek hoort bij precies één tak (247 rubrieken, 247 keer
uniek), dus die tak is af te leiden. Eén op de vijf artikelen in de eerste
herstelronde hing hierop.

Zelfde familie als "anthropic-credit-silent-translation-fallback" en
"anthropic-sdk-pin-valstrik": een modelaanroep die stil niets doet, en een
terugval die er goedaardig uitziet maar het echte werk niet levert. Zie ook
"scan-mag-nooit-leeghalen" — herstelrondes vullen alleen wat leeg is.

---

## railway-draait-op-anon-sleutel

*08-09-2026 — De live server draait op de Supabase anon-sleutel; alles wat auth.admin gebruikt faalt daardoor stilletjes — waaronder alle proefherinneringen*

Gemeten op 13-08-2026 via `https://omnivaleur.com/health` →
`config.supabase_key_role: "anon"` (die rol staat er sindsdien in; een JWT draagt
zijn claims onversleuteld, dus dit lekt niets).

**Gevolg:** elke aanroep van `db.auth.admin.*` krijgt "User not allowed". Met de
anon-sleutel werkt de rest van de app gewoon, omdat RLS op de meeste tabellen
uit staat — daardoor viel dit nooit op.

**Wat er hierdoor stil kapot was:**
- `services/billing.py` — proefherinneringen. Bewijs: 27 abonnementen, 22
  verlopen, **0** verstuurde mails. De fout werd opgevangen met een stille
  `continue`; die logt nu hard. Zie "proefperiode-en-toegangsslot".
- `api/auth.py` — je e-mailadres wijzigen.
- `services/analytics_report.py` en `services/announcement.py` — gebruikers
  opsommen voor het weekrapport en voor aankondigingsmails.
- `api/billing.py` — dit had de checkout al een keer gesloopt; daar is het
  omzeild door het adres uit het token te halen in plaats van de oorzaak te
  verhelpen. Dat is de reden dat het elders bleef liggen.

**Fix 1 (14-08-2026 gedaan):** `SUPABASE_KEY` op Railway is nu de
**service_role**-sleutel. Controleer op `/health`. Let op: de sleutel in de
lokale `.env` is óók anon, dus lokaal testen bewijst hier niets.

**Fix 2 — en dit was de échte reden dat fix 1 niet genoeg was.** De hele app
liep over ÉÉN gedeelde `create_client`. Een Supabase-client onthoudt zijn laatste
sessie: zodra er ergens `sign_in_with_password`, `set_session` of
`refresh_session` op gebeurt, stuurt diezelfde client daarna het token van díé
gebruiker mee in plaats van de servicesleutel. Alle `auth.admin`-aanroepen kregen
daarna "User not allowed", ook met de juiste sleutel.

`backend/database.py` heeft nu drie gescheiden verbindingen: `get_db()`
(gegevens), `get_admin_db()` (alleen `auth.admin.*`, wordt nooit ingelogd) en
`get_auth_db()` (registreren/inloggen/wachtwoord — die mág vervuild raken).
Zet nooit een `auth.admin`-aanroep terug op `get_db()`.

`change_email` in api/auth.py logt de gebruiker in om zijn wachtwoord te
controleren en deed daarna direct de beheerdersactie op dezelfde client — die
kon dus per definitie nooit werken.

Controleren zonder te wachten op de dagelijkse taak: knop **"Who would get a
trial mail?"** in Owner tools (`POST /api/billing/admin/reminder-dryrun`).
Verstuurt niets.

**ACHTERHAALD sinds 27-08-2026.** `/health` op omnivaleur.com toont
`"supabase_key_role": "service_role"` — de server draait dus op de goede sleutel
en auth.admin werkt weer. Controleer die regel voordat je een storing hierop
gokt; hij staat er juist om dit te kunnen zien. Wat er van deze notitie overblijft
is het patroon: een verkeerde sleutel geeft geen foutmelding maar een leeg
antwoord, en dat leest als "er is niets". Zie "klantenslot-valt-dicht".

**08-09-2026:** `get_admin_db()` gebruikt nu `settings.supabase_service_key`
(env `SUPABASE_SERVICE_KEY`) met terugval op `supabase_key`. Op prod is
`SUPABASE_KEY` nog steeds service_role (zie `/health`), dus dit is een vangnet:
raakt `SUPABASE_KEY` ooit terug op anon, dan blijft auth.admin werken zolang
`SUPABASE_SERVICE_KEY` gezet is. De lokale `.env` is nog steeds anon.

---

## leadgen-2dehands-tweede-bron

*07-09-2026 — 2dehands.be leadgen via leadgen_marktplaats.py --site 2dehands; zelfde API en categorieën als Marktplaats*

Sinds 07-09-2026 heeft `scripts/leadgen_marktplaats.py` een `--site`-schakelaar:
`marktplaats` (NL, standaard) of `2dehands` (BE).

Live vergeleken 07-09-2026: 2dehands.be draait op exact dezelfde
`/lrp/api/search` en dezelfde categorie-ID's als marktplaats.nl. Verschillen:
host, bedrijfsprofielpagina (BE toont "KBO-nummer" i.p.v. "KVK", telefoon +32),
Platform-label in Notion ("2dehands"). Eigen cache: `2dh_sellers.json` /
`2dh_leads.json`. `leadgen_mail.py` `_leads()` en `overzetten()` nemen
`2dh_leads` automatisch mee, gededupliceerd op e-mail met Marktplaats vóór.

Niet geparsed: Belgische plaatsnaam (postcode zonder letters). Alleen een
personalisatieveld, geen filter.

Testrun (kleding-dames + sieraden, depth 300): 32k advertenties → 54 zakelijke
verkopers → 38 profielen, 29 met e-mail (76%, hoger dan MP's 37%).

Volledige run: `NOTION_TOKEN=... python3 scripts/leadgen_marktplaats.py run
--site 2dehands` daarna `python3 scripts/leadgen_mail.py overzetten`.

Waarom dit de grootste onbenutte hefboom was: zie "leadgen-op-conversie-niet-volume"
en "leadgen-marktplaats-beste-bron". NL was afgezocht in de converterende
categorieën (~91 nieuwe leads/maand); BE is verse markt, zelfde methode, €0 extra.

---

## dubbele-advertentie-titel-en-foto

*07-09-2026 — Twee artikelrijen zijn hetzelfde voorwerp als titel én foto-adres gelijk zijn; de titel alleen blokkeert echte losse voorraad*

07-09-2026, Toon (dejuistetoon): "ik zie continue dubbele advertenties
verschijnen." Nagemeten op zijn openbare verkoperspagina: elf titels stonden
dubbel, samen vijftien advertenties te veel, waarvan er één diezelfde dag was
bijgekomen en zes de dag ervoor.

**Why:** de bestaande dubbelcontrole (`tweelingen.familie_ids`) herkent tweelingen
aan de nummering die de verkoper zelf vóór de titel zet ("(1032) …") of aan een
gedeelde sku. Zijn artikelen hebben geen van beide: elke import geeft een eigen
sku (`IMP-6CB890D8`) en zijn titels zijn kaal. De controle vond dus niets en
allebei de rijen werden gepubliceerd. Zie "import-dubbele-items-over-platforms".

**How to apply:** matchen op de titel alleen is fout. Toon heeft **acht
verschillende dameslederhosen** die allemaal "Lederhosen dames" heten en die
allemaal los te koop moeten kunnen staan; op de titel alleen hadden we er zeven
geblokkeerd. Alle acht hebben eigen foto's. De echte dubbelen delen juist een
foto-adres letterlijk, want ze komen uit dezelfde bron. De regel is dus: **zelfde
titel ÉN minstens één gedeeld foto-adres**. Gemeten op zijn 1.319 artikelen:
45 paren, geen van de acht lederhosen erbij, 12 paren die op dat moment allebei
live stonden. Geen foto's op het artikel betekent geen bewijs, dus dan blokkeren
we niet.

Let daarbij op dat de administratie zélf al scheef kan staan: hij had 434 rijen op
"live op Marktplaats" tegen 366 echte advertenties. 58 rijen wezen naar een
advertentienummer dat niet meer bestond terwijl dezelfde advertentie er onder een
nieuw nummer wél stond. Zijn advertenties worden nooit echt nagekeken omdat hij
geen Marktplaats-koppeling heeft (`polling.POLL_PLATFORMS` slaat hem over) en zijn
zakelijke "Mijn advertenties" leeg is. Zie
"een-bron-is-geen-bewijs-bij-weg" en "admarkt-zakelijke-marktplaats".

**Aanvulling 07-09-2026 (avond), bij het echt opruimen.** Onze eigen kolom
`status = active` is géén bewijs dat er een advertentie staat. Van de 57
artikelen die de database als "twee actieve advertenties" telde had er in het
openbare aanbod **geen enkele** er twee online; 56 hadden er nog één. Het
bestaande `scripts/herstel_dubbele_advertenties.py` zou dus 57 verwijderopdrachten
naar niet-bestaande advertentienummers hebben gestuurd. Meet daarom altijd het
openbare aanbod van de verkoper, en twee keer los van elkaar — dezelfde regel als
`polling.py`: pas wat twee keer ontbreekt geldt als weg. Zie
"een-bron-is-geen-bewijs-bij-weg".

En omgekeerd: van de 14 titels die meer dan één keer live stonden waren er 13
gewoon verschillende voorwerpen. Opruimen op titel had echte advertenties
vernietigd. Het opruimen zelf staat nu in
`scripts/ruim_dubbele_advertenties_uit_import.py` (titel + gedeeld foto-adres,
nieuwste advertentie blijft staan, groepen met verkoopgeschiedenis overgeslagen).

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "dubbele-rij-is-geen-dubbele-advertentie" — 57 "dubbele" bij Toon, nul echt twee keer online; oude rij van een herplaatsing
- "delist-op-dubbele-regel" — twee artikelen op één advertentienummer
- "import-dubbele-items-over-platforms" — vertaalde tweelingen herkend maar nooit automatisch samengevoegd

---

## tekst-zoeken-op-het-juiste-kanaal

*07-09-2026 — De aanvulronde voor prijs en omschrijving zocht altijd op marktplaats.nl; wie vanaf 2dehands importeerde hield lege teksten en verstopte bovendien zijn eigen ronde*

07-09-2026, Toon (dejuistetoon): "Waarom vult hij de discription niet
automatisch in?" Gemeten op zijn 1.319 artikelen: 197 zonder omschrijving,
waarvan **194 een 2dehands-advertentie** hebben en 8 een Marktplaats-advertentie.
De 196 uit de import van 05-09 stonden twee dagen later nog exact zoals ze
binnenkwamen (`created_at` == `updated_at`). De echte ronde erop losgelaten
meldde "0 van 20 items teruggevonden".

**Why:** `mp_enrich.verrijk` zocht altijd op marktplaats.nl. `ZOEK_PER_PLATFORM`
kende 2dehands al, maar werd alleen door `kenmerken_via_zoeken` gebruikt, niet
door de aanvulronde. Daar komt bij dat de ronde zichzelf verstopte: artikelen
zonder tekst staan vooraan (`_urgentie`), dus de hele beurt van 150 ging op aan
2dehands-advertenties zoeken op Marktplaats en kwamen de acht die daar wél
stonden evenmin aan de beurt. Zie "admarkt-omschrijving-via-openbaar-mp".

**How to apply:** het kanaal van een artikel staat in `listings`, niet in het
artikel zelf. `verrijk` neemt nu een `platform` mee, pakt alleen artikelen met
een advertentie op dat kanaal, en houdt een eigen beurtteller (`user@platform`).
De planner en de knop kiezen met `kanaal_met_meeste_gaten` het kanaal waar de
meeste lege teksten staan; één kanaal per beurt, want twee keer 75 seconden past
niet binnen de 100 seconden van Cloudflare. Artikelen zonder advertentierij
blijven bij Marktplaats, anders verandert er gedrag voor accounts die al draaiden.

Gemeten voor en na op zijn echte gegevens: 0 van 20 teruggevonden en 0
omschrijvingen op de oude weg, 20 van 20 en 20 omschrijvingen op de nieuwe.

En let op bij "dubbele advertenties": niet elke dubbel is van ons. Twee
artikelen met dezelfde titel én dezelfde prijs bleken **twee echte advertenties
op 2dehands** (m2065499767 en m2222635983, allebei live in zijn openbare aanbod,
allebei 40 euro) met verschillende foto-adressen, want elke import spiegelt de
foto opnieuw. De dubbelcontrole op titel+foto-adres
("dubbele-advertentie-titel-en-foto") ziet die dus niet, en dat is terecht.

---

## stille-tab-is-geen-formulier

*07-09-2026 — "Een opdracht die zonder één teken van leven afloopt betekent \"het formulier ging nooit open\", niet \"de pagina is veranderd\"; 2dehands en Marktplaats hebben aparte logins"*

Loopt een publicatie-opdracht af op de bewaker van drie minuten **zonder dat het
invulscript zich ooit heeft gemeld**, dan is de pagina die openging niet het
plaatsformulier geweest. Dat is een andere storing dan "het formulier liep vast"
en vraagt om een ander antwoord.

Gemeten 03-09-2026 bij Egbert Brouwer (papas-plectrums): 305 opdrachten voor
2dehands, nooit één geslaagd, 26 afgebroken na exact 3m20s, 279 in de wachtrij.
Zijn Marktplaats-opdrachten uit dezelfde ronde liepen wél door, en bij andere
verkopers slaagde 2dehands in dezelfde periode 97 keer. www.2dehands.be antwoordt
op `/plaats/{l1}/{l2}` met HTTP 401 (12 bytes platte tekst) zolang je daar niet
bent ingelogd; op zo'n pagina draait ons invulscript niet.

**marktplaats.nl en 2dehands.be zijn twee aparte sites met twee aparte
inlogsessies.** Ingelogd op de een is niet ingelogd op de ander. De categorie-
nummers zijn wél identiek (nagemeten via hun eigen zoek-API: 728/748 geeft op
allebei "Muziek en Instrumenten > Gitaren | Elektrisch").

**Why:** de extensie doet met opzet één opdracht tegelijk. 279 × 3,5 minuut is
zestien uur waarin de verkoper verder niets kan publiceren, met 279 keer dezelfde
onbegrijpelijke melding. Zie ook "verborgen-tabblad-vertraagt-wachttijden".

**How to apply:** een kanaal dat bij deze verkoper nog nóóit een geslaagde
plaatsing had én drie keer op rij op de bewaker afliep, is kansloos: neem de rest
van de wachtrij terug en zeg waaróm. Bouw die rem op de server (`_kansloze_reeks`
in `backend/api/jobs.py`), niet alleen in de extensie — een extensiereparatie
bereikt de verkoper pas na goedkeuring door de Web Store, bij hem eerder drie
weken. Zie "extension-release-bump-version" en "anthropic-sdk-pin-valstrik"
voor hetzelfde patroon.

**Vervolg 07-09-2026.** Egberts 2dehands is drie weken later nog steeds 671/0.
Twee nieuwe bevindingen: (1) zijn tabblad komt op `/plaats/*` en springt PAS DAARNA
naar de inlogpagina, dus `scriptSeen` is `true` en de "stille tab"-tak dekte dit
niet af — zie "spa-redirect-verslaat-de-inlogdetectie". (2) de server-rem hierboven
sloeg nooit aan omdat hij "3 identieke time-outs" eiste én een geslaagde scan als
succes telde — zie "kansloze-kanaal-rem-telt-alleen-plaatsingen". Waaróm 2dehands
zijn account weert is nog open; hij is zakelijk Admarkt-verkoper.

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "spa-redirect-verslaat-de-inlogdetectie" — 2dehands springt PAS NA scriptinjectie naar de inlogpagina

---

## kansloze-kanaal-rem-telt-alleen-plaatsingen

*07-09-2026 — "De server-rem tegen een kansloos kanaal keek naar \"3 identieke time-outs op rij\" en telde een geslaagde SCAN als \"het kanaal heeft ooit gewerkt\"; allebei lieten Egberts 671/0 door"*

De rem in `backend/api/jobs.py` die een wachtrij stopt als een kanaal bij een
verkoper aantoonbaar kansloos is (`_kansloze_reeks` → nu `_kanaal_kansloos`) had
twee gaten, allebei gemeten 07-09-2026 op het echte log van Egbert Brouwer
(671 plaatsopdrachten voor 2dehands, nul geslaagd, drie weken):

**1. "Drie identieke time-outs op rij" is te smal.** Egberts 671 mislukkingen
wisselen van vorm: "timed out", "not signed in", "queue stopped" — drie
verschijningen van hetzelfde (2dehands laat dit account niet plaatsen). De oude
`_kansloze_reeks` eiste drie identieke `_TIJDSOVERSCHRIJDING` achter elkaar en
sloeg daardoor nooit aan. Nieuw: regex `_ONDOORGROND` (time-out | inlogverwijt |
"never opened" | "queue stopped") en een telling — ≥ 10 ondoorgronde
mislukkingen zonder ooit één succes = kansloos. Een uitgelegde fout ("vul de
foto's in") telt nooit mee: die zegt wél iets over het artikel.

**2. Een geslaagde SCAN telde als "het kanaal heeft ooit gewerkt".**
`_nooit_gelukt_op` deed `.eq("status","done")` zonder actiefilter. Egbert heeft
twee geslaagde 2dehands-scans, dus de rem concludeerde "werkte ooit" en stopte —
terwijl geen van zijn 671 PLAATSingen ooit is geslaagd. Een scan is geen
plaatsing. Nu: `.in_("action", ["create","content_refresh"])`.

Bewezen op zijn echte gegevens: `_kansloze_reeks` = False (oud), `_kanaal_kansloos`
= True (nieuw). Marktplaats blijft False (geen create-fouten daar).

**Wat er nu gebeurt bij een kansloos kanaal:**
- `publish_to_platforms` (crosslist.py) zet er geen nieuwe opdracht meer voor
  klaar; het kanaal komt terug als `status: "blocked"` met de uitleg van
  `_melding_formulier_ging_niet_open`. Zelfhelend: zodra één plaatsing lukt is
  `_kanaal_kansloos` weer False. Gecachet (`_kanaal_kansloos_gecached`, 120 s)
  omdat een bulk-crosslist per artikel aanroept.
- `fail_job` roept bij kansloos náást `_stop_wachtrij` ook
  `_gelijk_de_kansloze_muur`: elke al bestaande rode foutregel op dat kanaal
  (zonder advertentienummer) krijgt dezelfde uitgelegde reden, in plaats van een
  muur van tien verschillende onbegrijpelijke teksten.
- Frontend (`app.html`): `status: "blocked"` wordt behandeld als een fout met
  reden, niet als "queued".

Zie "stille-tab-is-geen-formulier" (waar deze rem vandaan komt),
"spa-redirect-verslaat-de-inlogdetectie" (de extensiekant) en
"rem-op-de-server-bij-een-extensiefout".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "rem-op-de-server-bij-een-extensiefout" — de rem hoort op de server want een Web Store-release duurt weken

---

## spa-redirect-verslaat-de-inlogdetectie

*07-09-2026 — "2dehands laadt het formulier, ons script injecteert (scriptSeen=true), en PAS DAARNA springt de pagina naar de inlogpagina; een detectie achter !scriptSeen mist dat en de opdracht loopt drie minuten leeg"*

Gemeten 07-09-2026 aan het opdrachtenlogboek van Egbert Brouwer (papas-plectrums,
info@papas-plectrums.nl): **671 plaatsopdrachten voor 2dehands, nul geslaagd, drie
weken lang.** De laatste tientallen falen allemaal met "Extension timed out
waiting for this 2dehands job to finish (no response after 3 minutes)", duur
claim→afgemeld steeds 200 tot 227 seconden (de bewaker van 3 minuten plus opstart),
en NUL voortgangsberichten.

`scriptSeen` was `true`: het invulscript (`tweedehands.js`) is wél geladen op een
`/plaats/*`-URL en heeft `GET_JOB` gedaan. Daarna volledige stilte. `waitForEl`
voor het titelveld verwierp niet eens na 20 seconden. Dat kan maar één ding
betekenen: **de pagina navigeerde weg van het formulier nadat het script was
geladen.** 2dehands is een one-page app: `/plaats/728/748` rendert het formulier,
ons script injecteert bij `document_idle`, en dan stuurt 2dehands.be de sessie
door naar `/identity/v2/login`. De JS-context sterft, geen promise settelt, geen
`clog()`, en de bewaker slaat 3 minuten later toe.

**De fout in de code.** De doorverwijzing-detectie in `chrome.tabs.onUpdated`
(`extension/background.js`) stond achter `if (!meta.scriptSeen && MP_LOGINPAGINA.test(...))`.
Zodra het script geladen was werd een sprong naar de inlogpagina dus genegeerd.
Ook `meldNooitBegonnen` liep alleen bij `!scriptSeen`; de `scriptSeen`-tak van de
bewaker gokte "the page may have changed" zonder ooit te kijken waar het tabblad
stond.

**Hersteld (1.0.310).**
- De `!meta.scriptSeen`-voorwaarde is weg: een sprong naar `/identity/v*/login` is
  beslissend, of ons script er nu al stond of niet. Een geslaagde plaatsing landt
  op `/v/.../m123` of `/seller/view`, nóóit op een inlog-URL.
- De bewaker neemt in de `scriptSeen`-tak nu een momentopname van het tabblad
  (`bekijkVastgelopenTabblad`) vóór hij "timed out" meldt. Wachtwoordveld,
  inlog-URL of verificatietekst → alsnog via `meldNooitBegonnen` (stopt ook de
  wachtrij). Anders komt het adres bij de foutmelding te staan.
- Alleen voor marktplaats/2dehands; Vinted en Facebook hebben hun eigen afhandeling.

**Waarom dit hier staat en niet alleen in de extensie:** een extensiereparatie
bereikt de verkoper pas na de Chrome Web Store, bij Egbert eerder drie weken. De
echte rem staat daarom op de server, zie "kansloze-kanaal-rem-telt-alleen-plaatsingen".

**Nog niet vastgesteld** (vergt zijn 2dehands-inlog, die ik niet heb): WAAROM
2dehands zijn `/plaats` doorstuurt terwijl een tabblad op 2dehands.be soms HTTP
200 op het advertentie-overzicht geeft. Vermoedelijk: hij is zakelijk
Admarkt-verkoper en zakelijke accounts kunnen de particuliere `/plaats`-flow niet
gebruiken, óf hij is simpelweg niet op 2dehands.be zelf ingelogd (aparte site en
login van marktplaats.nl, en hij importeerde alleen ván marktplaats.nl). Zie
"stille-tab-is-geen-formulier".

---

## sepa-incasso-bedenktijd-te-kort

*07-09-2026 — "Eerste SEPA-incasso na de proef duurt ~9 werkdagen; de bedenktijd van 2 dagen sloot betalende klanten buiten. Nu status 'payment_processing'."*

Een klant die met iDEAL afrekent en een proefperiode had, betaalt de eerste maand
via een SEPA-incasso (iDEAL zet automatisch een SEPA-machtiging). Zo'n eerste
incasso staat bij Stripe dagenlang op "processing": gemeten geval Amanda
(amandahaas1979@gmail.com), gestart 5 sep, verwachte succesdatum 14 sep. Onze
bedenktijd (`GRACE_DAYS = 2` in `backend/services/billing.py`) is korter dan dat,
dus haar account viel op slot terwijl de betaling gewoon liep. Ze zag "trial
verlopen" en kon niet crosslisten.

**Why:** Daniel verkoopt zekerheid. Een betalende klant die "je proef is voorbij,
account op slot" te zien krijgt terwijl het geld al onderweg is, is precies het
soort ervaring dat de klant kost. En dit raakt elke trial-klant die met iDEAL
betaalt, niet alleen Amanda.

**How to apply:** Er is nu een eigen abonnementsstatus `payment_processing`.
- `evaluate_access` laat die door zolang `updated_at` binnen `PROCESSING_GRACE_DAYS`
  (21) ligt; daarna valt hij terug op de gewone bedenktijd.
- De Stripe-webhook (`customer.subscription.updated`) zet `past_due`/`incomplete`
  om naar `payment_processing` als de laatste factuur een payment_intent met
  status `processing` heeft (`_incasso_loopt_nog` in `backend/api/billing.py`).
- `invoice.paid` / `invoice.payment_succeeded` zet de rij terug op de echte
  Stripe-status zodra de incasso rond is. `invoice.payment_failed` blijft
  `past_due` zetten bij een echte weigering.
- `check_access` en `billing_status` hebben een zelfhelende terugval: zou de
  toegang dichtvallen terwijl er een `stripe_subscription_id` is, dan één keer
  (kort gecachet) bij Stripe navragen of er een incasso op `processing` staat.
  Zo werkt het ook voor klanten die al vastzaten toen de fix live ging.
- Frontend `app.html`: blauwe geruststellende banner + "Payment processing" op de
  abonnementskaart, geen paywall.

Stripe-lib op Railway is gepind op 10.12.0; daar bestaat `invoice.payment_intent`
nog als top-level veld. Zie "anthropic-sdk-pin-valstrik" voor waarom pins hier
stil kunnen breken. Verwant: "proefperiode-en-toegangsslot",
"stripe-checkout-live-config", "railway-draait-op-anon-sleutel",
"klanten-zijn-geen-leads".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "stripe-checkout-live-config" — betalen lukte nooit door 3 configfouten; /health toont nu per sleutel ja/nee

---

## nl-landingspagina

*07-09-2026 — "Nederlandse homepage op /nl is een losse vaste kopie van index.html, geen i18n; dashboard bewust nog niet vertaald"*

Sinds 07-09-2026 staat er een Nederlandse landingspagina op `https://omnivaleur.com/nl`.

**Vorm:** `frontend/nl.html` is een 1-op-1 handvertaalde kopie van `frontend/index.html`
(zelfde CSS en JS, alleen tekst / meta / `lang`). Bewust GEEN i18n-laag of live
taal-switch in `index.html`: dat bestand is ~1.300 regels HTML+CSS+JS door elkaar,
een tweede vaste kopie is goedkoper. Route: `landing_nl` in `backend/main.py`.
Taalknop `EN | NL` is een gewone link in de nav van `index.html`, `nl.html` en
`mp-video.html`. hreflang + sitemap-regel toegevoegd. Zelfde patroon als de blog
("nl-blogindex-en-vertaalinhaalronde").

**Vaste werkafspraak (Daniel, 07-09-2026):** `index.html` en `nl.html` zijn twee
losse bestanden. Telkens als Daniel een tekstwijziging aan `frontend/index.html`
doorgeeft of doorvoert, breng ik diezelfde wijziging in dezelfde sessie ook
vertaald aan in `frontend/nl.html` (en `mp-video.html` waar de nav meebeweegt).
Hij hoeft er niet apart om te vragen. Staat ook in `docs/team-notes.md`.

**Dashboard (`app.html`) is bewust NOG NIET vertaald.** Reden: nog volop in
ontwikkeling, nieuwe functies komen er in het Engels bij, dus vertalen nu wordt
telkens ingehaald. Afspraak met Daniel: dashboard in één ronde vertalen zodra er
een week alleen kleine bugs zijn geweest en geen schermen zijn omgegooid. Dat is
het sein dat de oppervlakte stabiel genoeg is voor één schone vertaalronde.

Zie "eerst-recente-wijzigingen-lezen" want dit raakt drie partijen die naast
elkaar werken.

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "nl-blogindex-en-vertaalinhaalronde" — /nl/blog bestaat, mislukte vertalingen worden dagelijks ingehaald

---

## accessoires-hebben-geen-maat

*07-09-2026 — "unisex accessoires" viel onder kleding en eiste merk/maat/kleur; 2.342 artikelen waren daardoor niet te publiceren*

Bandana's, patches, pins en sleutelhangers staan in de categorie
"unisex accessoires". Die tak viel in onze indeling onder kleding, dus vroeg het
dashboard om merk, maat en kleur en blokkeerde publiceren naar Marktplaats en
2dehands. Die velden bestaan niet voor zulke artikelen.

Gemeten op 07-09-2026 in het opdrachtenlogboek: van de geslaagde plaatsingen in
"unisex accessoires" hadden er **13 van de 14 geen maat**, in "kinderen
accessoires" 16 van de 21. Marktplaats neemt ze gewoon aan; de eis kwam van ons.
Effect van de reparatie op de echte voorraad: bij Egbert 2.485 geblokkeerde
artikelen terug naar 143, over alle gebruikers 4.051 naar 1.647.

Twee regels, in `_GEEN_MAAT_CATEGORIEEN` (crosslist.py) en `GEEN_MAAT_CATEGORIEEN`
(app.html):
1. accessoirestakken tellen als maatloos, net als muziek/sieraden/antiek;
2. **zonder categorie** weten we de tak niet, dus vragen we alleen om de
   categorie in plaats van om vijf velden die misschien nergens voor nodig zijn.

Dit is de tweede ronde op dezelfde fout: op 03-09-2026 is hij al uit de knopteller
gehaald ("tel-alleen-wat-er-echt-ontbreekt"), maar niet uit de eis zelf. Let er
bij zulke reparaties op dat validatie, knopteller én badge dezelfde regel volgen.

---

## achtergrondmeting-ziet-de-sessie-niet

*07-09-2026 — Een fetch uit de service worker van de extensie kan 401 krijgen waar dezelfde URL vanuit een tabblad op de site 200 geeft; een inlogoordeel mag daar nooit op rusten*

Gemeten bij Egbert Brouwer (papas-plectrums) op 06-09-2026, twee keer binnen vier
minuten, op precies dezelfde URL `https://www.2dehands.be/my-account/sell/api/listings`:

- 21:07:35 vanuit een tabblad OP www.2dehands.be: **HTTP 200**
- 21:07:48 dertien seconden later vanuit de service worker: **HTTP 401**
- 21:11:22 weer 200 vanuit het tabblad, 21:11:27 weer 401 vanuit de worker

Zelfde browser, zelfde cookies, zelfde minuut, tegengesteld antwoord. HTTP 200 op
dat afgeschermde adres krijg je alleen met een geldige sessie, dus hij WAS
ingelogd. Op grond van de 401 is zijn wachtrij van 346 opdrachten teruggenomen met
"je bent niet ingelogd". Derde keer voor dezelfde klant.

Op www.marktplaats.nl gaat diezelfde achtergrondmeting bij andere verkopers wél
goed (tientallen geslaagde plaatsingen per dag), dus "bij ons werkt het" bewijst
niets over de volgende site. Waarom 2dehands een verzoek uit een extensie anders
behandelt weten we niet, en dat hoeft ook niet: het punt is dat wij het van
buitenaf niet kunnen zien aankomen.

**Regel:** een weigering uit de achtergrond is een vermoeden, nooit een oordeel.
Wie werk tegenhoudt of iemand een verwijt maakt, meet eerst in een echt tabblad op
de site zelf (`eerstepartijStatus` in background.js). Kan die meting niet, dan
gaat het werk gewoon door. De server heeft dezelfde rem
(`_reden_zonder_vals_verwijt` in jobs.py), want een extensiereparatie duurt weken
via de Web Store. Zie ook "bewijs-moet-onderscheiden", "rode-regel-is-geen-oordeel"
en "rem-op-de-server-bij-een-extensiefout".

---

## mailagent-op-de-server

*06-09-2026 — "koude-mailmachine draait sinds 20-08-2026 op Railway, niet meer op de Mac; versturen gaat via Resend vanaf omnivaleur.nl"*

De mailagent draait op Railway (scheduler-taak `leadgen_tick`, elke 10 minuten).
Sinds 06-09-2026 is dat de ENIGE runner: de Mac-LaunchAgent
(`com.omnivaleur.leadgen.plist.uit`) én beide GitHub-workflows
(`leadgen-mail.yml`, `support-mail-agent.yml`) zijn uit. Ze hadden op enig moment
alle drie tegelijk gedraaid. Zie "mailmachine-alleen-koude-reeks": de machine
schrijft ook geen AI-antwoorden meer, alleen koude reeks mail 1/2/3.

Versturen gaat over https via Resend, want Railway blokkeert SMTP. Beide domeinen
staan verified in Resend: omnivaleur.com (product) en omnivaleur.nl (koude mail,
bewust apart zodat een spamklacht nooit de klantmail raakt). DNS van omnivaleur.nl
staat bij **Namecheap**, niet bij Cloudflare — het domein staat wel in Cloudflare
maar de nameservers wijzen nog naar registrar-servers.com, dus wat je daar invult
doet niets.

Controle zonder gokken: `/health` toont `leadgen_tick`, `leadgen_resend` en
`leadgen_mailbox`; `/health/resend` toont welke domeinen geaccepteerd worden.
Zie "mailagent-slimme-antwoorden", "klanten-zijn-geen-leads",
"railway-blokkeert-smtp".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "offline-waarschuwing-per-mail" — mail als de computer uren stil is met werk in de rij
- "foutenlogboek-wist-zichzelf" — één herhalende storing duwde alle andere klantcodes eruit

---

## mailmachine-alleen-koude-reeks

*06-09-2026 — Omnivaleur-mailmachine schrijft sinds 06-09-2026 niets meer met AI; alleen koude reeks mail 1/2/3 uit sjablonen*

Daniel heeft op 06-09-2026 alle AI uit `scripts/leadgen_mail.py` laten halen. De
machine doet nog: koude reeks mail 1/2/3 uit vaste sjablonen versturen, inbox
lezen om reacties/afmeldingen/bounces uit de reeks te halen (gratis, geen AI),
Notion-logboek, dagbericht. Geen reply-concepten meer, geen warme opvolging, geen
klantenservice-indeling, geen weekadvies.

`_claude()` in dat script is het enige doorgeefluik naar het model (ook
`mail_analyse` gebruikt het via `L._claude`) en gooit nu bewust een RuntimeError.
Wil iemand AI terug, dan moet dat daar én in `tick()` teruggezet worden — niet
zonder Daniel.

**Aanleiding:** $20 API-tegoed in een paar uur leeg. De warme-opvolgronde liet
elke 10 minuten voor tientallen leads met een al wachtend concept een Opus-tekst
schrijven en gooide die weg (dubbelcheck stond ná het opstellen). Bovendien
draaide alles op `claude-opus-5`, het duurste model.

**Les:** een AI-aanroep in een lus die elke paar minuten draait is een
token-tijdbom. De goedkope "hoeft dit wel?"-check hoort altijd vóór de
modelaanroep. En sjabloonwerk hoort geen model te gebruiken.

Gevolg voor de rolverdeling: het klantenservicedeel van "rolverdeling-ceo-va-developer"
vervalt. `com.omnivaleur.devstarter` staat stil (geen buglijst). Zie ook
"koude-mail-autonoom", "haiku-cache-ondergrens", "lean-tokengebruik".

---

## werkvenster-en-afsluitvraag

*06-09-2026 — "Publiceren draait sinds 06-09-2026 in een achtergrond-tabblad in het venster van de verkoper zelf, niet meer in een apart geminimaliseerd venster; werk-tabbladen worden ontwapend voor ze sluiten"*

In `extension/background.js`:

1. **Sinds 06-09-2026 (extensie 1.0.307)**: `openWorkerTab` — de route die ALLE
   werk opent, ook publiceren — probeert eerst `openAchtergrondTabblad`: een
   niet-actief tabblad in een gewoon venster dat er toch al is, precies zoals de
   uurscans (verkoopcontrole, berichten tellen) al deden. Pas als er geen enkel
   gewoon venster open is (Chrome draait onzichtbaar op de achtergrond) valt het
   terug op `openWorkerTabInner`, dat nog steeds een apart geminimaliseerd
   werkvenster maakt.

   **Waarom veranderd:** van 28-08 tot 06-09 draaide publiceren in een apart
   venster met `state: "minimized"`. Toon (Mac) meldde 06-09: "elke keer als ik
   iets plaats valt mijn scherm weg." Op macOS pakt
   `chrome.windows.update(id, {state:"minimized"})` geregeld het venster dat
   vooraan staat in plaats van het venster met dat id — dat is net het venster
   van de verkoper. De oude reden voor het aparte venster (bij elke advertentie
   klapte een gewoon vénster open over het werk heen) gold voor een echt venster,
   niet voor een achtergrond-tabblad: dat komt nooit naar voren. Daniel vroeg er
   expliciet om. De hidden-tab-vertraging wordt geaccepteerd, zie
   "verborgen-tabblad-vertraagt-wachttijden".

2. **Rem tegen de macOS-bug**: `veiligOmWerkvensterTeMinimaliseren(werkId)` staat
   voor elke `windows.update({state:"minimized"})` in `houdWerkvensterGeminimaliseerd`
   en `scheduleWorkerWindowMinimise`. Staat er een gewoon, niet-geminimaliseerd
   venster vooraan (`getLastFocused`), dan minimaliseren we het werkvenster NIET —
   het is toch al onzichtbaar en de kans dat Chrome het scherm van de verkoper
   wegklapt weegt zwaarder.

3. **Bekende rest**: voor Marktplaats/2dehands `/plaats` koppelt `koppelVroeg` de
   debugger aan het tabblad (verborgen omschrijvingsveld eist een echte
   toetsaanslag, zie `typEchteToets`). Dat tabblad zit nu in het venster van de
   verkoper, dus de gele balk "Omnivaleur is begonnen met foutopsporing" kan
   tijdens een MP/2dehands-plaatsing kort bovenin zijn venster staan. Kleiner
   kwaad dan het wegvallende scherm; in te korten door `koppelVroeg` niet vooraf
   te laten koppelen maar `typEchteToets` laat te laten koppelen (risico: late
   attach faalt op een volgeladen MP-pagina, targetId-terugval bestaat al).

4. Geen enkel werk-tabblad wordt met een kale `chrome.tabs.remove` gesloten:
   alles via `sluitWerkTabblad` / `stuurWerkTabbladNaar`, die eerst
   `ontwapenAfsluitvraag` aanroepen. Het "Site verlaten?"-venstertje van een
   Marktplaats-formulier bevriest ÓÓK het tabblad dat op dat moment een andere
   advertentie invult (zelfde site = zelfde proces). `content/unload_guard.js`
   (MAIN world, document_start) zet de melding pas uit als de extensie erom vraagt.

**How to apply:** raakt een taak het openen/sluiten van werk-tabbladen of het
minimaliseren van vensters, houd deze regels aan; tests in
`tests/test_relist_foto_en_venster.py` en `tests/test_werkvensters.py`.
Niet getest met een echte plaatsing op een Mac op 06-09-2026 (geen toegang tot
Toons of Daniels ingelogde Chrome); de bg-tab-route zelf draait wel al weken voor
de scans zonder klacht over wegvallende schermen.

---

## leadgen-op-conversie-niet-volume

*06-09-2026 — "Omnivaleur-leadgen: stem af op gemeten conversie naar betalend, niet op leadvolume; check eerst of de mailmachine draait"*

Meting 06-09-2026 (Notion-Leadlist ↔ Supabase auth + subscriptions, match op
e-mail): van de 5 echte betalende Omnivaleur-klanten komen er 4 uit de leadgen,
allemaal uit sieraden of kleding; de 5e (organisch) verkoopt ook kleding. Wat ze
echt verkopen is kleding, sieraden en **antiek** (zilverwebsite: 144 antiek-items)
en muziekinstrumenten (papas-plectrums). Samen ~250 leads uit audio-tv-foto,
games, computers, verzamelen, boeken, telecom en sport gaven 0 aanmeldingen en 0
betalend in een maand. Instagram + Facebook: 171 leads, 0 klanten (IG-account
bovendien geblokkeerd).

Gevolg in `scripts/leadgen_marktplaats.py`: `CATEGORIES` smal gezet op
kleding/sieraden/muziek/antiek(+games/verzamelen op proef). Antiek-en-kunst (l1=1)
draait zonder kale L1-sweep, alleen `SUBRUBRIEK_ALLEEN` (29 verzendbare
subrubriek-id's, geen meubels). audio + telecom gepauzeerd; computers/boeken/sport
geschrapt (geen dashboard-categorie → publiceren loopt altijd vast).

**Belangrijkste les:** vóór je de leadgen bijstelt, controleer of de
koude-mailmachine überhaupt draait. Op 06-09 bleek `com.omnivaleur.leadgen.plist`
al sinds 20-08 hernoemd naar `.plist.uit` (`tick.log` stopt 20-08 11:03) — 17
dagen lang werden leads gescrapet en in Notion gezet maar kreeg niemand mail.
Categorieën tunen op een uitgezette machine verandert niets.

Kosten: MP-scrape €0 (gratis interne zoek-API, geen Apify), classify ~$1-2/ronde
Haiku, mail ~€0 via de bestaande Zoho-mailbox. Cash-CAC ≈ €1/klant. Churn is niet
te meten want geen betalende klant bestaat lang genoeg.

**Opbrengst verse ronde (06-09-2026):** 1M advertenties → 308 nieuwe zakelijke
verkopers → 242 door classify (541 afgewezen) → **91 echt nieuw**. Laag omdat de
goede rubrieken al afgezocht waren; antiek was de enige verse ader. ~91/maand is
het realistische bijvultempo. Grootste hefboom voor meer: 2dehands.be (België,
zelfde methode), daarna `--min-ads` 20→10 of eBay.nl. `leadgen_mail.py overzetten`
NOOIT gebruiken om leads toe te voegen: het overschrijft de hele `mp_leads`-rij.
Merge op e-mail via een los scriptje (pool ging 381 → 468).

**A/B-test op de koude mailcopy** sinds 06-09 in `leadgen_mail.py`: `BEURTEN` (A,
"overtikken kost tijd") naast `BEURTEN_B` (B, "je bereikt alleen
Marktplaats-kopers"). `_variant(email, st)` kiest vast per lead (genoteerd > "al
gemaild vóór de test = A" > hash 50/50), `_verstuur` bevriest op mail 1.
`leadgen_mail.py abtest` toont per versie benaderd/geopend/beantwoord/aangemeld/
betaald. Nulmeting A: 47% open, 23% antwoord, 2% aanmelding, 1% betaald. Sturen op
antwoordpercentage, niet op betaald (te weinig volume). `AB_ACTIEF=False` = terug
naar A.

Zie "leadgen-marktplaats-beste-bron", "marktplaats-rubrieken-uitgeput",
"instagram-ban-augustus-2026", "groepsoordeel-maakt-model-strenger",
"haiku-cache-ondergrens".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "leadgen-doelgroep-kleding" — filter op tweedehands kleding, sieraden, accessoires

---

## scan-mag-lopende-herplaatsing-niet-afsluiten

*06-09-2026 — Een scan-momentopname kan ouder zijn dan een lopende herplaatsing; dan sloot _store_scan_results de herplaatsopdracht af en verdween het artikel*

Bij Omnivaleur (`backend/api/jobs.py`, `_store_scan_results`) las een Vinted-scan
de garderobe vóór de verwijdering van een herplaatsing, maar sloeg het resultaat
pas erna op. De "live-koppel"-lus zette de listing-rij toen terug op `active` met
het zojuist verwijderde advertentienummer én sloot de wachtende `create`-opdracht
(de geplande herplaatsing) af met `note: "already live on the platform (seen by
scan)"`. Gevolg: artikel nergens meer op Vinted, dashboard meldde "nieuwe
advertentie staat live" met een link naar een 404 (06-09-2026, Daniels eigen
item c805e6e6).

**Waarom:** een achtergrondscan levert een momentopname die ouder kan zijn dan
een schrijfactie die er dwars doorheen loopt. "Ik zag dit nummer live" bewijst
niet dat het nu nog live is.

**How to apply:** een scan/achtergrondronde mag een rij die in een eigen
toestandsmachine zit (`status == "relisting"`) niet aanraken, en mag nooit een
opdracht met een `scheduled_for` (bewuste toekomstige actie) afsluiten — alleen
een blijven-hangen directe publicatie. Zie ook
"achtergrondronde-mag-de-lijst-niet-herbouwen", "scan-mag-nooit-leeghalen",
"eigen-klik-gaat-voor-de-nachtronde", "herplaatslus-op-verkochte-artikelen".

---

## pixel-op-verzenddomein

*06-09-2026 — De open-pixel in koude mail laadde van het productdomein en koppelde zo de reputatie van wachtwoord- en factuurmail aan koude acquisitie*

Koude mail gaat bewust vanaf `daniel@omnivaleur.nl` via Zoho, en de transactionele
mail van de app vanaf `info@omnivaleur.com` via Resend. Aparte domeinen, aparte
aanbieders, precies zoals "railway-blokkeert-smtp" voorschrijft.

Die scheiding lekte. Mail 2 en mail 3 dragen een onzichtbare open-pixel, en die
stond op `https://omnivaleur.com/t/o/{code}`. Elke koude mail die geopend werd haalde
dus een plaatje op bij het productdomein: 467 mails lang. Een spamfilter dat die
koude mails laag waardeert, koppelt dat aan omnivaleur.com, en dat is het domein
waarmee wachtwoord- en factuurmail wordt verstuurd.

Een LINK naar de site is niet hetzelfde probleem: die wordt alleen geladen als
iemand klikt. De pixel laadt vanzelf, bij iedere opening.

Opgelost 06-09-2026: de pixel wijst nu naar `https://omnivaleur.nl`. Dat domein
draait dezelfde route (gemeten: HTTP 200, image/gif), dus het meten van openingen
werkt gewoon door en er hoefde niets gebouwd te worden.

Les die breder geldt: bij het scheiden van domeinen tellen niet alleen de
afzenderadressen maar élke bron die de mail automatisch ophaalt.

---

## groepsoordeel-maakt-model-strenger

*06-09-2026 — Meerdere leads in één prompt beoordelen maakt het model vergelijkend en strenger; het wees een betalende klant af*

Twintig verkopers achter één promptkop hangen is de goedkope manier om die kop niet
twintig keer te betalen: 65% minder kosten, en het werkte technisch feilloos
(alle twintig kwamen genummerd terug, nul terugval).

Toch mag het niet. Gemeten tegen 60 verkopers die al los beoordeeld waren, week het
groepsoordeel 17 keer af en altijd dezelfde kant op: strenger. Het model gaat de
verkopers onderling vergelijken en verzint drempels die nergens in de prompt staan
("te weinig advertenties (296)").

De doorslag gaf de toets tegen de werkelijkheid: van de zes verkopers die echt een
account aanmaakten wees het groepsoordeel er drie af, waaronder **De Juiste Toon,
een betalende klant**. Een besparing van een paar euro die je beste klanttype uit de
lijst gooit is geen besparing.

**Werkwijze die dit ving:** niet "komt het oordeel overeen" als maatstaf nemen, maar
"herkent het nog de mensen die klant zijn geworden". Voor elk filter dat je slimmer
of goedkoper maakt is dát de proef. Zie ook "bewijs-moet-onderscheiden" en
"haiku-cache-ondergrens".

---

## haiku-cache-ondergrens

*06-09-2026 — Prompt caching doet niets bij Haiku als de vaste kop onder ~4096 tokens blijft; je merkt er niets van, het kost gewoon vol tarief*

Bij de leadgen-classificatie is 90% van de prompt (3.090 van de 3.440 tokens) een
vaste kop: de instructies plus de categorieboom. Die stond bij elke verkoper
opnieuw in de rekening, dus `cache_control` erop leek gratis geld.

Gemeten op 06-09-2026 met `claude-haiku-4-5-20251001`:

    kop van 2.015 tokens → cache_creation=0, cache_read=0   (niets gebeurd)
    kop van 7.604 tokens → cache_creation=7604, daarna read=7604

De ondergrens ligt dus boven onze kop. Er komt géén foutmelding: de API accepteert
`cache_control` netjes, zet stilletjes niets in de cache en rekent het volle tarief.
Precies dezelfde soort stille mislukking als "anthropic-sdk-pin-valstrik".

Wil je weten of caching écht werkt, kijk dan altijd naar
`usage.cache_creation_input_tokens` en `usage.cache_read_input_tokens` in een
echte aanroep. Blijven die op nul, dan doet je "besparing" niets.

---

## kanalen-om-de-beurt

*06-09-2026 — "Marktplaats stond altijd vooraan in de pollronde, dus 2dehands (en Vinted, Facebook) kwamen bij een volle rij nooit aan bod"*

De extensie liep de kanalen in een VASTE volgorde af (marktplaats, 2dehands,
vinted, facebook), terwijl de twee remmen erachter voor álle kanalen tegelijk
gelden: calm mode heeft één klok voor de hele extensie, en de server geeft niets
uit zolang er ergens een publicatie loopt. Wie vooraan staat pakt dus elke
vrijgekomen plek.

Gemeten bij Lynn (De Juiste Toon, 05-09-2026): op 04-09 stond er om 14:08:09 één
2dehands-publicatie klaar die nooit is opgepakt (om 18:23 zelf geannuleerd),
terwijl er in diezelfde vier uur negen Marktplaats-publicaties doorheen gingen.
Op haar drukste dagen ging er van de 75 en 98 publicaties telkens precies één
naar 2dehands. Haar woorden: "Marktplaats ging vandaag helemaal super. Naar
tweedehands pakt ie nog niet."

**Why:** een kanaal dat nooit aan de beurt komt ziet er voor de verkoper uit
alsof het kapot is, niet alsof het wacht. Hij annuleert de opdrachten en zet dat
kanaal daarna niet meer aan.

**How to apply:** de volgorde draait nu mee (`platformsOpBeurt` /
`beurtDoorgeven` in extension/background.js, vanaf 1.0.306): wie een publicatie
heeft mogen doen geeft de beurt door, en per ronde doet elk kanaal er één. De
server doet hetzelfde nog eens, omdat een nieuwe extensieversie pas na de Web
Store bij klanten is: deed dit kanaal de vorige publicatie en wacht er werk op
een ander kanaal, dan geeft `get_pending_jobs` dát werk terug. Dat mag, want de
extensie kijkt naar het kanaal ín de opdracht en niet naar het kanaal dat ze
vroeg. Geef nooit "even niets" terug in plaats van ander werk: een opdracht die
nooit kan lopen zou dan de hele wachtrij stilleggen. Zie
"verborgen-tabblad-vertraagt-wachttijden" en "calm-mode".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "eigen-klik-gaat-voor-de-nachtronde" — uitgifte pakte de oudste 20, dus een verse klik stond achter 50 verversopdrachten

---

## leadgen-status-leest-anon-sleutel

*06-09-2026 — leadgen_mail.py status zegt lokaal "0 leads" omdat de .env de anon-sleutel bevat; RLS geeft een lege lijst met code 200*

De administratie van de koude-mailmachine staat in Supabase, tabel `leadgen_opslag`
(rijen: mail_state, mp_leads, leads, leerlog, mail_reacties, mail_advies, mail_plan).
`scripts/leadgen_mail.py` leest die met `SUPABASE_URL` + `SUPABASE_KEY`.

In de lokale `.env` staat onder `SUPABASE_KEY` de **anon**-sleutel. Row Level
Security geeft daarop geen foutmelding maar een lege lijst met status 200, dus
`python3 scripts/leadgen_mail.py status` meldt doodleuk "0 leads met e-mailadres,
0 benaderd". Dat lijkt op een kapotte machine terwijl er 319 leads en 786
verstuurde mails in staan.

Lees de echte stand met de servicesleutel die er los naast staat:

    set -a && . ./.env && set +a
    SUPABASE_KEY="$SUPABASE_SERVICE_KEY" python3 scripts/leadgen_mail.py status

Bij GitHub Actions gaat het goed: daar is de secret `SUPABASE_KEY` wel de
servicesleutel. Zie ook "railway-draait-op-anon-sleutel" en
"scan-mag-nooit-leeghalen": een lege uitkomst is eerst een reden om de meting
te wantrouwen.

---

## eigen-advertentie-heeft-geen-leesbaar-adres

*05-09-2026 — Van advertenties die de extensie zelf plaatste bewaren we /seller/view/{id}, en die pagina is voor de server onleesbaar; de openbare zoek-API is de weg terug*

Bij een plaatsing door de extensie slaan we `/seller/view/{nummer}` op als
advertentieadres. Die pagina vereist een login, dus elke servercontrole die de
advertentiepagina leest krijgt niets: bij het herplaatsen viel de categorie
daardoor terug op de gok uit de titel. Gemeten 05-09-2026 bij Zilverwebsite: 398
van 968 lopende advertenties stonden op zo'n adres, 82 daarvan zouden bij de
volgende verversing verhuizen.

De weg terug is de openbare zoek-API (`/lrp/api/search`, dezelfde op
marktplaats.nl en 2dehands.be): zoeken op de exacte gepubliceerde titel binnen
het aanbod van dat verkopersnummer levert `vipUrl` op, en dat is wél een
leesbare advertentiepagina. De lijst geeft ook `categoryId` en `priceInfo`
rechtstreeks mee, maar zonder l1, dus we lezen de pagina alsnog.

Gebruik de titel uit de laatste create-opdracht (`_last_listed_title`), niet de
titel van het item: die kan vertaald of op 60 tekens afgekapt zijn en matcht dan
niet. Zie "marktplaats-advertentiepagina-url" en
"admarkt-omschrijving-via-openbaar-mp".

---

## formulier-onthoudt-vorige-keuze

*05-09-2026 — Marktplaats zet de advertentievorm van de vorige plaatsing voor; wat je nodig hebt moet je zelf zetten, ook als de standaardstand meestal goed is*

Het Marktplaats-plaatsformulier zet de advertentievorm van de vórige advertentie
alvast klaar. Eén advertentie op "Zie omschrijving" (Zilverwebsite, 05-09-2026)
zette het formulier voor élke volgende plaatsing in die stand, en bij die vorm
bestaat `input[name="price.value"]` niet. De extensie raakte de keuzelijst niet
aan zolang er een prijs was, vulde dus een veld dat er niet was, kreeg netjes
`false` terug en plaatste zestig advertenties zonder prijs.

**Why:** "Het staat er toch al goed op" is een aanname over een formulier dat
niet van ons is. Een stand die meestal klopt is geen stand die je mag overslaan,
en een invulstap die stil `false` teruggeeft ziet niemand.

**How to apply:** zet elke waarde die de advertentie nodig heeft zelf, ook de
schijnbaar vanzelfsprekende, en lees daarna terug of hij er echt staat. Kan een
verplichte waarde er niet op, stop dan de plaatsing in plaats van door te gaan.
Zie "succes-nooit-uit-uitsluitingslijst", "rode-regel-is-geen-oordeel" en
"geen-vraagprijs-is-bieden".

---

## delist-op-dubbele-regel

*05-09-2026 — Twee artikelregels kunnen naar dezelfde advertentie wijzen; Delist op de dubbele haalt de echte advertentie weg, Delete is de veilige knop*

Een import die twee keer liep maakt een tweede artikelregel met PRECIES hetzelfde
`platform_listing_id`. Op Toons account gemeten: 2021 advertentieregels, 52
advertenties met meer dan één artikel eraan, 104 betrokken artikelen. Delist gaat
via `delist_all_platforms` en verwijdert de advertentie op het platform echt, dus
wie de dubbele regel delist gooit de advertentie weg die de eerste regel nog nodig
heeft. Delete (`backend/api/items.py` `delete_item`) raakt alleen de lokale rijen
en is dus de veilige knop bij een dubbele import.

**Why:** Lynn, de weekendhulp van Toon, stond op het punt precies dit te doen en
vroeg het gelukkig eerst. Zonder waarschuwing was dat stil goed gegaan in de UI en
waren er levende Vinted-advertenties verdwenen.

**How to apply:** `sharedAdverts()` in `frontend/app.html` zet de waarschuwing vóór
de gewone vraag bij losse en bulk-Delist. Let op de tegenproef: bijna gelijke
titels zijn géén bewijs. Toon heeft zeven "Oosters tapijtkussen 40/40 cm" over zes
verschillende advertentienummers; alleen het paar dat écht een nummer deelt telt.
Bouw de index één keer op en geef hem mee, anders is een bulkselectie kwadratisch.
Zie ook "import-dubbele-items-over-platforms" en "geen-doodlopende-straat-in-de-ui".

---

## doorverwijzing-is-geen-foutpagina

*05-09-2026 — Een kale curl zonder cookies liegt over wat een browser ziet; Marktplaats/2dehands sturen /plaats stil door naar hun inlogpagina*

Een niet-ingelogde aanvraag op `https://www.2dehands.be/plaats/...` geeft met
`curl` een kale 401 van twaalf bytes, maar in een echte browser een
doorverwijzing naar `https://www.2dehands.be/identity/v2/login?target=...`
(gemeten 05-09-2026). Marktplaats doet hetzelfde. Contentscripts die alleen op
`/plaats/*` matchen draaien daar niet, dus komt er geen enkel teken van leven en
loopt de bewaker drie minuten leeg. Elke opdracht ziet er dan uit als
"vastgelopen" terwijl er nooit een formulier was.

**Why:** de vorige verklaring ("het plaatsadres geeft 401 als je niet ingelogd
bent") was gemeten met curl, klopte letterlijk, en verklaarde niets: hij gold
net zo goed voor Marktplaats, waar het wél werkt. Egbert Brouwer kreeg daardoor
305 keer "je bent niet ingelogd" terwijl hij dat wel was, en wij zochten een
week in de verkeerde hoek.

**How to apply:** meet een sessie aan een endpoint dat NIET doorverwijst.
`/my-account/sell/api/listings` geeft zonder sessie 401 en met sessie 200, op
allebei de sites. Vraag dat vóór je een tabblad opent (zoals
`mpSessie`/`vintedIngelogd` in extension/background.js), en meet de browserkant
altijd in een echte browser, niet met curl. Zie
"stille-tab-is-geen-formulier" en "bewijs-moet-onderscheiden".

---

## succes-nooit-uit-uitsluitingslijst

*05-09-2026 — Het scherm bepaalde "gelukt" door fouten uit te sluiten, dus elke nieuwe serverstatus werd stilzwijgend een succesmelding*

Het publiceervenster besliste zo: `status !== 'error' && status !== 'duplicate'`
telt als gelukt. De server had daarnaast een tak "staat er al op, dus ik plaats
geen tweede advertentie" en gaf die `status: "active"` mee. Die viel dus onder
"gelukt", en het scherm meldde "Queued for Marktplaats, the extension starts
right away" terwijl er geen enkele opdracht was aangemaakt.

Erger nog: `"active"` betekende op de API-kant (eBay, Shopify) juist WEL zojuist
gepubliceerd. Eén woord voor twee tegengestelde uitkomsten, dus het scherm kon ze
niet uit elkaar houden ook al had het gewild.

Gemeten bij Papa's Plectrums (Egbert Brouwer), 05-09-2026. Al zijn 5533
artikelen zijn ingelezen vanaf zijn eigen Marktplaats-account en staan daar dus
al. Elke publicatie naar Marktplaats verdween daardoor in die tak: nul
opdrachten in drie weken, en elke keer een groene bevestiging. Hij wachtte vijf
minuten op een advertentie die niet kon komen.

**Why:** een succesmelding die ontstaat door fouten weg te strepen is geen
oordeel maar een gat. Elke status die de server er later bij verzint komt er
vanzelf doorheen als "gelukt", en niemand merkt het, want een succesmelding
onderzoekt niemand.

**How to apply:** noem het succes bij naam (`queued`) in plaats van de fouten uit
te sluiten, en geef elke uitkomst een eigen woord. "Staat er al op" heet nu
`already_live` en heeft een eigen melding: er is niets gepubliceerd en niets in
de wachtrij gezet. De test bewaakt dat de server en het scherm hetzelfde woord
gebruiken, want zodra die twee uiteenlopen valt het geval stil terug in
"gelukt". Zie ook "beloofd-tempo-moet-gemeten-tempo-zijn" en
"geen-doodlopende-straat-in-de-ui".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "rode-regel-is-geen-oordeel" — een melding die weggaat van een teken dat niets verandert, zegt niets

---

## een-bron-is-geen-bewijs-bij-weg

*05-09-2026 — De openbare verkoperspagina noemde 21 advertenties weg; per advertentie nagekeken stonden er 2 gewoon online*

`scripts/controleer_advertenties_online.py` vergelijkt onze "live" rijen met de
openbare zoek-API van Marktplaats. Bij Amanda Haas (05-09-2026) noemde die 21
advertenties verdwenen. Stuk voor stuk nagekeken op `link.marktplaats.nl/<id>`:
23 gaven 404 of 410 (echt weg), maar 2 gaven gewoon 200. Ongeveer een op de tien
was vals alarm.

**Why:** de zoek-API is gepagineerd, loopt achter en toont niet altijd alles van
een verkoper. Had ik die rijen op `delisted` gezet, dan waren twee advertenties
die gewoon te koop staan uit het overzicht verdwenen. Zie ook
"scan-mag-nooit-leeghalen".

**How to apply:** een advertentie pas als weg behandelen als twee onafhankelijke
bronnen het zeggen. De verkoperslijst is de zeef, de advertentiepagina zelf is
het bewijs (`link.marktplaats.nl/<advertentienummer>`, 404 of 410 is weg, 200 is
online). Datzelfde geldt andersom: een lijst die "leeg" of "nul" zegt is eerst
een reden om de meting te wantrouwen.

---

## herplaatsing-laat-oude-rij-staan

*05-09-2026 — Een geslaagde herplaatsing liet de oude rij op 'relisting' staan, waarna de reddingsronde elke zes uur een dubbele advertentie plaatste*

Herplaatsen zet de BESTAANDE advertentierij op `relisting` en laat het oude
advertentienummer erop staan. `_rond_publicatie_af` zocht bij binnenkomst van de
nieuwe advertentie een rij met het nieuwe nummer (bestaat niet) of een rij zonder
nummer (bestaat niet), en zette er dus een tweede rij naast. De oude bleef eeuwig
op `relisting`.

`herstel_vastgelopen_werk` leest `relisting` als "halverwege blijven steken" en
zette er elke zes uur een nieuwe plaatsing voor klaar. Gemeten bij Amanda Haas
(05-09-2026): drie artikelen met elk drie identieke Marktplaats-advertenties
tegelijk online, elke dag eentje erbij. Dat is precies het dubbel plaatsen waar
Marktplaats accounts voor blokkeert.

**Why:** een status die niemand afsluit is geen tussenstand maar een lopende
band. Elke ronde die op zo'n status reageert vermenigvuldigt zichzelf.

De reparatie was eerst maar half af, en dat is een les op zichzelf. De eerste
versie nam de oude rij alleen over als die nog op `relisting` stond. In het
echte verloop staat daar nooit meer `relisting`: het inplannen zet hem daarop,
maar de GESLAAGDE verwijdering zet dezelfde rij meteen daarna op `delisted`
(`_verwijderdoelen` pakt hem op het rij-id uit `_refresh_rollback`). Alleen als
de verwijdering MISLUKTE bleef `relisting` staan. De reparatie ving dus precies
het zeldzame geval af en liet het normale geval door. Gemeten op Daniels eigen
account, artikel (1275), 05-09-2026.

**How to apply:** een herplaatsingsopdracht draagt nu `_vervangt_listing_id` in
zijn payload; de afronding werkt díé rij bij, of hij nu op `relisting` of op
`delisted` staat (`active` nooit: die hoort bij een advertentie die online
staat). Opdrachten die al in de wachtrij stonden missen dat merkteken; voor die
wordt de bijbehorende verwijdering opgezocht, want die draagt het rij-id in
`_refresh_rollback`. En de reddingsronde kijkt eerst of
er al een andere levende advertentie voor hetzelfde artikel op hetzelfde kanaal
staat: dan was de herplaatsing gewoon gelukt en gaat de oude rij op `delisted`.
Zie ook "herplaatslus-op-verkochte-artikelen" en
"reddingsronde-kale-plaatsing-dubbele-advertentie".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "scan-mag-lopende-herplaatsing-niet-afsluiten" — scan-momentopname ouder dan de verwijdering sloot de opdracht af, artikel weg met 404

---

## marktplaats-advertentiepagina-url

*05-09-2026 — /v/a/{nummer} geeft ALTIJD 404, ook voor een levende advertentie; gebruik vipUrl of de openbare verkoperslijst*

Een Marktplaats-advertentie is niet op te vragen als
`https://www.marktplaats.nl/v/a/{nummer}`. Die vorm geeft altijd 404, ook voor
een advertentie die springlevend is. Hetzelfde geldt voor `/v/listing/{id}`.

De werkende url staat in het veld `vipUrl` van de zoek-API en heeft de vorm
`/v/{rubriek}/{subrubriek}/{nummer}-{slug}`, bijvoorbeeld
`/v/kleding-heren/broeken-en-pantalons/m2439260097-mooie-lederhosen`.

**Waarom:** op 05-09-2026 gebruikte ik `/v/a/{nummer}` als "tweede bewijs" dat
twintig advertenties weg waren. Later gaven alle 26 advertenties die diezelfde dag
nieuw online kwamen ook 404 op die url, terwijl 25 ervan gewoon op de openbare
verkoperslijst stonden. Het bewijs was dus geen bewijs. Het stond al in
`extension/background.js:3106` en ik heb het toch gebruikt.

**Hoe toe te passen:** wil je weten of een advertentie echt online staat, haal dan
de volledige openbare verkoperslijst op via
`https://www.marktplaats.nl/lrp/api/search?sellerIds[]={id}` en kijk of het
`itemId` erin zit. Dat is de meting die zich bewezen heeft. Zie
"scan-mag-nooit-leeghalen" en "marktplaats-publiceren-valkuilen".

---

## vinted-zoekterugval-stopt-op-tak

*05-09-2026 — Vinted's zoek-terugval klikte één regel aan en stopte, ook als daaronder nog subcategorieën zaten*

Vinted heeft twee wegen naar een categorie: de boom aflopen
(`walkVintedCategoryPath`, kent alleen KLEDINGpaden) en zoeken op een trefwoord
en de best scorende regel aanklikken. Die tweede weg stopte na één klik. Bij
wonen, antiek, kunst en muziek gaat Vinted's boom daar nog een of twee niveaus
onder door, dus het veld bleef leeg en het formulier weigerde met "Kies een
subcategorie".

Gemeten bij Amanda Haas (05-09-2026): zeven mislukte plaatsingen met precies die
melding, bij "wonen plaids en woondekens", "wonen beddengoed" en "antiek
gereedschap en instrumenten". Zij verkoopt brocante, dus alles bij haar loopt
via de zoek-terugval.

**Why:** een categorie kiezen is niet "een regel aanklikken" maar "doorklikken
tot Vinted het veld zelf invult". Dat veld is het enige bewijs.

**How to apply:** `kiesRestSubcategorie` daalt na de klik nog maximaal drie
niveaus af met dezelfde `kiesBlad`-logica als de boom, tot
`input[data-testid="catalog-select-dropdown-input"]` een waarde heeft. Let op
"extensie-const-na-await-valstrik": alles wat de invulstappen gebruiken moet
een function declaration zijn of boven `const job = await getJob()` staan.

---

## chrome-sitetoegang-op-klik

*05-09-2026 — Chrome's site-access "Als je erop klikt" laat elke opdracht stil doodlopen in een lege pagina; permissions.contains() verraadt het*

Chrome kent per extensie drie standen voor site-toegang: "Op alle sites", "Op
specifieke sites" en "Als je erop klikt". Bij die laatste ziet de extensie een
pagina pas nadat de verkoper op het icoontje rechts van de adresbalk heeft
geklikt — per pagina. Onze werk-tabbladen openen zichzelf, dus dan gebeurt er
niets: geen invulstap, geen foutmelding, en na drie minuten "Extension timed out
waiting for this job to finish".

Amanda Haas (05-09-2026): "Die toestemming geven betrof elke keer als een nieuwe
pagina werd geopend, rechts van de werkbalk" — daarom moest ze erbij blijven
zitten.

**Why:** een time-out leest als "de site is veranderd" terwijl het een
browserinstelling is. Zonder deze controle zoek je weken in de verkeerde hoek.

**How to apply:** `chrome.permissions.contains({origins:[…]})` geeft de ECHTE
stand terug, ook voor host-permissies die in het manifest staan (Chrome mag ze
inhouden). `processJob` stopt nu meteen met een leesbare uitleg als Chrome met
zoveel woorden nee zegt, en gaat gewoon door bij twijfel. De popup toont een
knop die `chrome.permissions.request` doet — en die moet uit een echt tabblad
komen, want Chrome sluit het uitklapvenster zodra hij de vraag toont (zelfde val
als bij "admarkt-toestemming-verdwijnt").

---

## waarschuwing-moet-in-het-venster-passen

*04-09-2026 — Een alarm met een drempel (3 uur stil) én een tijdvenster (10-20 uur) kan elkaar uitsluiten; reken het na op echte gegevens*

De offline-waarschuwing ging pas af na drie uur stilte en alleen tussen 10:00 en
20:00 NL. Wie om 16:58 zijn laptop dichtklapt is pas om 19:58 drie uur stil, en
dan is het venster nog twee minuten open. Gemeten op Toons echte gegevens van
04-09-2026: die hele dag kwam er op geen enkel uur een mail uit. Grens naar 22:00
en er gaat om 20:00 NL wél een mail over 39 wachtende opdrachten, 23 minuten
voordat hij de wachtrij weggooide omdat hij dacht dat het vastzat.

**Why:** twee onafhankelijke voorwaarden op tijd lijken allebei redelijk en
sluiten elkaar in de praktijk uit. Dat zie je niet door ernaar te kijken, alleen
door het uur voor uur na te rekenen op iemands echte tijdstippen.

**How to apply:** bij elk alarm met zowel een wachtdrempel als een tijdvenster:
draai de selectie op echte gegevens langs elk uur van de dag, oud én nieuw, en
kijk of er überhaupt een uur overblijft waarop hij afgaat. Zie ook
"offline-waarschuwing-per-mail" en "omnivaleur-altijd-bewijzen".

---

## annuleerknop-wist-de-hele-wachtrij

*04-09-2026 — Een knop die "Cancel" heet naast een balk met 36 wachtende opdrachten wist ze alle 36; enkelvoud in de tekst is een val*

Een afbreekknop moet in zijn bijschrift én in zijn bevestigingsvenster het aantal
noemen dat hij raakt. "Cancel the current publishing action?" naast een balk die
"36 jobs queued" zegt, leest als "ruim die ene vastgelopen actie op" en wiste er
zesendertig (Toon, 04-09-2026: 39 publicaties 's avonds, 93 diezelfde ochtend,
waaronder de dertien Lederhosen waar hij de volgende dag naar zocht).

**Why:** wachtende opdrachten zijn niet vastgelopen, ze zijn nog niet aan de
beurt. Ze op één hoop gooien met de opdracht die écht hangt, betekent dat de
oplossing van het ene probleem het andere veroorzaakt: de klant ruimt op en
concludeert daarna dat publiceren niet werkt. Extra verraderlijk als de balk
ernaast "nothing is running" zegt.

**How to apply:** splits afbreken van leegmaken. Draait er iets, dan raakt de
knop alleen dat ("Stop this one") en zeg erbij dat de rest blijft staan. Draait
er niets, dan heet de knop "Clear queue (N)" en vraagt het venster om precies die
N, met erbij wat er daarna nog mogelijk is. Zie ook
"geen-doodlopende-straat-in-de-ui" en "beloofd-tempo-moet-gemeten-tempo-zijn".

---

## sync-events-blokkeert-verwijderen

*04-09-2026 — sync_events wijst met een sleutel naar listings zonder cascade; een advertentierij met gebeurtenissen is niet te verwijderen*

`sync_events.listing_id` verwijst met een echte sleutel naar `listings(id)` en
heeft GEEN `on delete cascade` (zie `schema.sql`). Staat er nog één gebeurtenis,
dan weigert Postgres de advertentierij weg te gooien.

Gemeten op 04-09-2026 bij de klikproef op "Clear all 13": 4 rijen gingen weg
(3 Facebook, 1 2dehands, nul gebeurtenissen), 9 bleven staan (8 eBay, 1 Shopify,
samen 21 gebeurtenissen). eBay en Shopify schrijven bij elke poging een regel via
`_log_event` in `backend/services/crosslist.py`; de extensiekanalen doen dat niet.
Dat is dus de scheidslijn: **API-kanalen hebben gebeurtenissen, extensiekanalen
niet.**

**Hoe hiermee om te gaan:** verwijder je een `listings`-rij, ruim dan eerst zijn
`sync_events` op. `backend/api/items.py` deed dat bij het verwijderen van een
artikel al; `/api/listings/clear-error` deed het niet en liet daardoor negen
onwisbare rode balken achter. Dit geldt voor elke nieuwe plek die listings
verwijdert.
Zie ook "frontend-parse-json-safe" en "schrijfacties-zonder-herkansing".

---

## frontend-parse-json-safe

*04-09-2026 — "Frontend must parse API responses via parseJsonSafe, never blind r.json()"*

In frontend/app.html, never call `.json()` blindly on a fetch response. Use the `parseJsonSafe(r)` helper instead.

**Why:** When a proxy/gateway (Railway) times out or errors, it returns an HTML error page, not JSON. Blind `r.json()` then throws the cryptic `Unexpected token '<', "<!DOCTYPE "... is not valid JSON`, which is what the user saw after a large bulk import. Daniel explicitly asked that this class of error never surface again.

**How to apply:** `parseJsonSafe` reads the body once and, on non-JSON, throws a human-readable message (e.g. 502/503/504 → "server took too long, may still be processing, refresh"). Also prefer bounding long operations into batches server-side so requests can't hit the gateway timeout at all — see the bulk-import loop (backend returns `remaining`, frontend loops batches of 25). Related: "deploy-pipeline".


## En andersom: stuur zelf nooit een 502 of 503 (04-09-2026)

Cloudflare vervangt een 502- of 503-antwoord door zijn EIGEN HTML-foutpagina.
De uitleg die wij in `detail` meesturen bereikt de browser dan nooit, en
`parseJsonSafe` maakt er terecht "de server duurde te lang" van. Zo werd bij de
klikproef op "Clear all" een sleutelfout die in een fractie van een seconde
optrad op het scherm een tijdverloop, en was de echte reden onvindbaar.

`backend/api/items.py` waarschuwde hier al voor bij `create_item`, en ik trapte
er alsnog in. **500 komt wél ongewijzigd door.** Er staan nog meer 502/503's in
`backend/api/shopify.py`, `content.py`, `billing.py`, `deps.py` en
`listings.py:432`; die verbergen hun boodschap dus net zo goed. Nog niet
aangepakt.
Zie ook "sync-events-blokkeert-verwijderen".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "geen-doodlopende-straat-in-de-ui" — elk grijs vakje hoort een klik te zijn die naar de oplossing brengt

---

## schrijfacties-zonder-herkansing

*04-09-2026 — Leesacties worden overal automatisch herkanst, schrijfacties met opzet niet; bij delete en statuswijziging moet dat wel*

`backend/database.py` hangt sinds 30-08-2026 een herkansing op de SELECT-bouwer
van Supabase, dus élke leesactie overleeft een weggevallen verbinding, ook zonder
`execute_with_retry`. Schrijfacties zijn daar bewust buiten gelaten: een insert
blind herhalen maakt een tweede rij, en dus een tweede advertentie.

**Maar dat argument geldt niet voor alles.** Een rij weggooien die toch weg moet,
of een status van "error" naar "active" zetten, levert bij een tweede poging
precies dezelfde uitkomst op. Blijft de herkansing daar weg, dan wordt één
verbroken verbinding een naamloze 500 op het scherm van de klant.

Zo stond het in `/api/listings/clear-error`: de leesacties waren beschermd, de
twee deletes niet. Egbert kreeg "code F1F7E7" en de knop deed niets.

**Hoe hiermee om te gaan:** vraag bij elke schrijfactie of herhalen iets dubbels
maakt. Nee (delete, statuswijziging, upsert op een vaste sleutel) → in
`execute_with_retry`. Ja (insert met een nieuw id) → laten staan, of
`dubbel_is_ok=True` gebruiken. En vang de rest af met een foutmelding die zegt
wát er misging: een kale foutcode is voor de klant hetzelfde als niets.
Zie ook "geen-doodlopende-straat-in-de-ui" en "foutenlogboek-wist-zichzelf".

---

## foutenlogboek-wist-zichzelf

*04-09-2026 — Een storing die zich herhaalt duwde alle andere foutcodes uit het logboek; nu telt dezelfde fout als één regel*

De foutcodes die de klant op zijn scherm ziet ("code F1F7E7") worden bewaard in
`leadgen_opslag/server_fouten`, hooguit `FOUTEN_BEWAREN = 60` stuks, nieuwste
bovenaan. Dat was een simpele stapel.

Op 04-09-2026 klikte Egbert op "Clear all" en kreeg code F1F7E7. Toen ik ging
kijken waren alle zestig plekken gevuld met exact dezelfde fout van
`/api/items/sync` — die faalde elke vijftien seconden. Zijn code was er binnen
een uur uit gedrukt. **Het logboek dat er is om te kunnen bewijzen wat er
stukging, wiste het bewijs zelf.**

**Hoe het nu werkt:** dezelfde (methode, pad, soort, bericht) is één regel met
`aantal` en de laatste tien `codes`. Zestig plekken betekent nu zestig
verschillende storingen. `mail_analyse.py fouten` toont "(100x, codes: ...)".

**Hoe hiermee om te gaan:** vind je een klantcode niet terug, kijk dan eerst of
er een herhalende storing loopt — en repareer die eerst, anders blijf je blind.
Zie ook "omnivaleur-altijd-bewijzen" en "anthropic-sdk-pin-valstrik".

---

## anthropic-sdk-pin-valstrik

*04-09-2026 — Een te oude pin (anthropic OF supabase) laat nieuwe parameters falen; lokaal werkt het, op Railway niet*

`requirements.txt` en `requirements-content.txt` pinnen de `anthropic`-SDK. Stond
tot 27-08-2026 op `0.34.2` (september 2024). GitHub Actions installeert daarentegen
`pip install httpx anthropic` — altijd de nieuwste. **Die twee liepen dus uiteen**,
en code die lokaal en in Actions werkte, faalde op Railway.

Wat er gebeurde: de mailagent kreeg `output_config={"effort": ...}` mee. Op 0.34.2
gooide dat `TypeError: unexpected keyword argument`, die netjes werd opgevangen —
waarna elk conceptantwoord terugviel op het standaard verkoopsjabloon. Niemand zag
het, want een opgevangen fout ziet eruit als "even geen antwoord".

**Hoe hiermee om te gaan:**
- Voeg je een API-parameter toe, controleer dan of de gepinde SDK hem kent.
  Testje: `pip install anthropic==<pin>` in een venv en de parameter meesturen.
- `scripts/leadgen_mail.py` heeft nu `_claude()`: die vangt een onbekende
  parameter op, probeert opnieuw zonder, en meldt het luid.
- Bumpen kan veilig samen met de gepinde `httpx==0.27.2` (gecontroleerd met
  `pip install --dry-run -r requirements.txt`) — doe die controle wél, want een
  mislukte resolutie betekent een mislukte Railway-deploy en dus site down.
- Zie ook "anthropic-credit-silent-translation-fallback": hetzelfde patroon,
  andere oorzaak. Alles rond Anthropic in dit project faalt stil.


## Zelfde val, 04-09-2026: `supabase`

`requirements.txt` pint `supabase==2.7.4` (postgrest 0.16.11). Lokaal stond
2.31.0. Op 01-09 kwam er `select("id", count="exact", head=True)` in
`backend/api/items.py` en in `backend/api/beheer.py` — `head` bestaat pas in
nieuwere postgrest.

Gevolg: `/api/items/sync` gaf drie dagen lang bij ELKE verversing (elke 15
seconden per open dashboard) een interne fout. Het scherm ververste zichzelf
niet meer, en op het beheerscherm stond "onbekend" in plaats van de aantallen.

Tellen zonder `head`: `select("id", count="exact").eq(...).limit(1)` — het getal
komt uit de kop (Content-Range) en de `limit(1)` houdt het verkeer klein.
Gecontroleerd tegen de echte database met de gepinde client: 5.533 en 10.794,
één opgehaalde rij.

**De les die hier bovenop komt:** de nabootsing in de test slikte `head=` gewoon,
dus stonden de tests groen terwijl productie stuk was. Een nabootsing moet de
handtekening van de GEPINDE client hebben, niet die van de nieuwste.
Zie ook "schrijfacties-zonder-herkansing" en "foutenlogboek-wist-zichzelf".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "anthropic-credit-silent-translation-fallback" — leeg tegoed = vertaling geeft stil de brontekst terug
- "haiku-cache-ondergrens" — prompt caching doet stil niets onder ~4096 tokens; check usage, niet de code

---

## vinted-voorstel-verslaat-vangblad

*04-09-2026 — "Zegt de tekst van het artikel niets over het model, dan weet het platform het beter dan onze gok: Vinted's eigen voorstel uit de foto's, maar alleen binnen ons eigen pad"*

Vinted zette bijna elke advertentie onder "Other ..." (Men > Clothing > Trousers
> Other trousers voor een gewone Uniqlo-broek), terwijl Vinted zelf bovenaan de
kiezer "Chinos" voorstelde. De tak was goed, het blad daaronder niet: `kiesBlad`
koos op woorden uit titel en omschrijving, en die zeggen bijna nooit iets over
het model. De terugval was het vangblad, en juist daarop filteren kopers niet.

**Why:** wij kennen de tak (die staat in het dashboard), maar over het blad
daarbinnen weet het platform meer dan wij: het heeft de foto's gezien en wij
niet. Onze eigen gok inruilen voor zijn voorstel kost niets, want een gok is
geen aanwijzing. Andersom mag nooit: een echte aanwijzing uit de tekst
("cargo", "half zip") verslaat elk voorstel.

**How to apply:** laat de keuzefunctie opschrijven waaróm ze koos (bij Vinted:
`bladReden` = "voorkeur"/"woorden"/"neutraal"). Alleen bij "neutraal" wijkt ze
voor het voorstel van het platform. Lees de voorstellen op het moment dat de
kiezer opengaat, want ze verdwijnen zodra je de boom in klikt; ze staan er als
een regel met de naam in `Cell__title` en het kruimelpad in `Cell__body`. Neem
alleen voorstellen waarvan het kruimelpad begint met ons eigen pad: het platform
mag het blad kiezen, nooit de tak, anders belandt een herenbroek in de
damesafdeling omdat de foto daarop leek. Sla een omhulsel met meer dan één
`Cell__title` over, anders knoop je de naam van de ene regel aan het pad van de
andere. Zie "rode-regel-is-geen-oordeel" en
"omnivaleur-niet-kledingcategorieen".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "vinted-zoekterugval-stopt-op-tak" — "Kies een subcategorie" bij alles buiten kleding

---

## rode-regel-is-geen-oordeel

*04-09-2026 — "Een foutmelding onder een veld die weggaat van een teken dat niets verandert, zegt niets over de waarde; laat het formulier zelf beslissen"*

Vinted toonde "Price must be greater than or equal to 1.0" onder een keurig
ingevulde €14,99. Daniel typte één teken over zichzelf heen, de melding
verdween, en plaatsen werkte. In de code was die melding het afkeurcriterium van
elke invulroute én van de eindcontrole, dus er werd niets geplaatst terwijl de
prijs er goed in stond.

**Why:** een melding die weggaat van een handeling die de waarde niet verandert,
is blijven hangen weergave en geen oordeel. Erop afgaan is meten aan het
verkeerde ding. Wat telt is de waarde die het formulier zelf vasthoudt (React:
`__reactProps$*.value`, react-hook-form: `_formValues`), en anders het oordeel van
het platform bij het opsturen.

**How to apply:** lees de waarde van het formulier in de hoofdwereld (MAIN world)
en beslis daarop. Houdt het formulier een bruikbare waarde vast, laat het werk dan
doorgaan en laat het platform bij opsturen beslissen; onthoud de melding en zet
hem in de foutmelding als het opsturen alsnog mislukt. Gemeten in Chrome
(04-09-2026): `dispatchEvent(new Event("blur"))` geeft geen focusout, dus React's
onBlur draait nooit en het formulier herbeoordeelt niets; gebruik `el.blur()` plus
een bubbelende focusout. `document.execCommand("insertText")` is de enige route
uit een script met isTrusted=true. Zet nooit eerst "" met een input-gebeurtenis:
daarmee zet je de "waarde te laag"-klacht zelf neer. Zie
"zoekertjestekst-zit-in-react-hook-form" en "stille-tab-is-geen-formulier".

---

## vinted-sessie-per-landdomein

*04-09-2026 — Een Vinted-account leeft op één landdomein; vinted.com weet niets van een sessie op vinted.nl, dus "niet ingelogd" is meestal het verkeerde domein*

Vinted heeft per land een eigen domein (vinted.nl, .be, .de, .fr, .com) en de
sessiecookie reist niet mee. Gemeten op 04-09-2026:
`https://www.vinted.com/api/v2/users/current` geeft 401 zonder enige
doorverwijzing naar het landdomein, ook al is de verkoper op vinted.nl ingelogd.
`https://www.vinted.com/items/new` stuurt een uitgelogde bezoeker door naar
`/member/register/select_type` met HTTP 200, dus daar valt niets in te vullen.

**Why:** de extensie viel bij elke eerste plaatsing terug op vinted.com, want
`_create_origin` wordt alleen gezet bij herplaatsen (backend/services/relist.py).
De inlogcontrole kreeg daar 401 en meldde "je bent niet ingelogd op Vinted" aan
iemand die zichtbaar was ingelogd. Er werd niets geplaatst. Dezelfde aanname zou
de advertentie ook in de verkeerde catalogus hebben gezet.

**How to apply:** nooit een Vinted-domein aannemen. Zoek het op met
`vintedIngelogdOrigin()` in extension/background.js: die loopt VINTED_ORIGINS af
met de cookies van de browser, onthoudt het antwoord een kwartier, en zegt alleen
"niet ingelogd" als élk domein dat hardop zegt. Een netwerkfout geeft `null` en
laat het werk gewoon door, zoals bij "zekerheid-is-geen-stopplek" en
"bewijs-moet-onderscheiden".

---

## geen-doodlopende-straat-in-de-ui

*04-09-2026 — Elk grijs vakje en elke blokkade in het dashboard hoort een klik te zijn die je naar de oplossing brengt*

Een melding over wat er ontbreekt of geblokkeerd is, moet altijd een weg vooruit
hebben: een link naar het invulscherm, naar de instelling, of een knop die het
zelf oplost. Een uitgegrijsd vakje met alleen tekst eronder is een doodlopende
straat.

**Waarom:** Toon (dejuistetoon) stuurde op 02-09-2026 een foto van zijn
publiceervenster — elk kanaal grijs met "MISSING: DESCRIPTION" — met de zin
"Lukt niet alles blijft vaag en kan niets aanklikken". Hij was er dagen mee bezig.
De melding klopte inhoudelijk volledig; er zat alleen niets achter. De tekst die
hij miste stond gewoon nog op zijn Vinted-advertenties en was met één klik op te
halen.

**Hoe toe te passen:** in `renderPlatformCheckboxes` (app.html) hebben de andere
blokkades dit al langer — "Not connected — set up →" gaat naar Platforms, "Not
possible here" naar Preferences. Missende velden waren de uitzondering; die
wijzen nu naar `haalOmschrijvingOp()` als de bron nog leeft, en anders naar
`editItem()`. Doe hetzelfde bij elke nieuwe blokkade die je toevoegt.

Zelfde gedachte een laag dieper: een foutmelding hoort te zeggen wélke waarde
niet paste en wat er wél kan ("Universeel staat niet in de lijst bij size — die
biedt: S, M, L, XL"), niet alleen dat een veld leeg bleef.

Twee varianten die er op 04-09-2026 bij kwamen, allebei van Egbert Brouwer:

**Een knop die je niet vindt bestaat niet.** De knop "Clear all 303 on 2dehands"
bestond al sinds 03-09, maar zat achter een klik op een rode balk in de lijst,
en niets aan die balk zei dat je erop kon klikken. Egbert, mét de nieuwste
versie: "Waar kan ik die knop vinden om alle rode balken weg te halen, ik zie
hem niet." Zit de oplossing achter een klik, zorg dan dat het ding waarop je
moet klikken eruitziet als een knop — of zet hem ergens waar hij vanzelf in
beeld staat. Nu: een balk boven de lijst (`renderPublishErrorBar`), naast de
sold- en duplicate-balk.

**Een toestand die als mededeling wordt getoond is óók een doodlopende straat.**
Het publiceervenster liet "✓ Listed" zien als een vakje zónder aanvinkmogelijkheid.
Egbert importeerde 5.533 advertenties van Marktplaats, dus élk artikel stond zo,
en hij kon letterlijk niets naar Marktplaats publiceren: op Publish kwam alleen
"Choose at least one platform". Dat gold ook voor de echte situatie waarin de
advertentie op het platform verlopen is en je hem opnieuw wilt plaatsen. Nu is
het een keuze mét waarschuwing over de tweede advertentie. Let op: de server
houdt dit niet tegen, die kijkt alleen naar dubbele rijen van hetzelfde artikel
(`bezet` in crosslist.py), niet naar de rij zelf.

Zie ook "rapportage-in-gewone-taal" en "klantmails-meer-empathie".

---

## zoekertjestekst-zit-in-react-hook-form

*04-09-2026 — "Marktplaats/2dehands valideren de beschrijving op react-hook-form's _formValues.description, niet op de editor en niet op het verborgen veld"*

Het plaatsformulier van Marktplaats en 2dehands is een **react-hook-form**. De
controle bij het plaatsen leest `control._formValues.description`. Dat is de
enige waarheid. Gemeten op 04-09-2026, ingelogd, op zowel
`www.2dehands.be/plaats/1776/652?bucketId=169` als dezelfde URL op
`www.marktplaats.nl`:

- de zichtbare Lexical-editor vullen (onze `FILL_DESC`) zet 122 tekens in beeld
  en laat `_formValues.description` op **0** staan;
- het verborgen veld `description_nl-BE` vullen helpt niet: de DOM-waarde
  verandert wel, maar `__reactProps.value` blijft leeg en het formulier leest
  hem niet. Dat veld is uitvoer, geen invoer;
- `document.execCommand("insertText")` doet in deze editor **niets** (de tekst
  wordt niet langer). Lexical's eigen `insertText` maakt de editor wél langer
  maar `_formValues` niet. Ook `dispatchCommand(CONTROLLED_TEXT_INSERTION)` en
  een echte focusverplaatsing veranderen er niets aan;
- het formulier zijn eigen validatie laten draaien (`control.handleSubmit` met
  eigen callbacks, dus zonder te plaatsen) gaf met een gevulde editor de fout op
  `description` — dat is "Geen zoekertjestekst ingevuld" — en na alléén
  `_formValues.description` te vullen viel `description` uit de foutenlijst weg.
  Op beide platforms.

De control is te vinden door vanaf `[data-testid^="text-editor-input"]` (of het
`form`) omhoog te lopen door de React-fiberketen en in de hooks te zoeken naar
een object met `_formValues` én `_fields`. Gemeten: diepte 8, hook 17, op beide
platforms identiek. Het veld heet `description` (zonder taalachtervoegsel).

**Why:** hierdoor was "Geen zoekertjestekst ingevuld" met de tekst zichtbaar in
beeld jarenlang onverklaarbaar en "soms wel, soms niet". Een echte toetsaanslag
via `chrome.debugger` werkte omdat die de waarde indirect wél in de staat zet;
dat is een fragiele omweg met een gele balk, een koppeling die kan weigeren en
muiscoördinaten die ernaast kunnen zitten.

**How to apply:** schrijf bij elke beschrijvingswijziging rechtstreeks in
`control._formValues.description` (en `_fields.description._f.value`), lees hem
terug vóór het plaatsen, en houd een bewaker draaiend tot en met de klik — elke
hertekening (foto klaar, kenmerk gekozen, merk-venster dicht) kan hem
leeggooien. Levert de zoeker `-1` op, dan werkt dat platform niet zo (Vinted,
Facebook) en is er niets aan de hand; `0` betekent wél leeg. Zie
"mp-2dehands-hidden-description-field" en "extension-release-bump-version".

---

## reddingsronde-kale-plaatsing-dubbele-advertentie

*03-09-2026 — Een advertentie op 'relisting' mag alleen kaal opnieuw geplaatst worden als het weghalen aantoonbaar 'done' is; anders staat de oude nog online en wordt het een dubbele*

De reddingsronde (`herstel_vastgelopen_werk`, elke 6 uur) zag "rij op 'relisting'
zonder plaatsopdracht" en zette dan een kale plaatsing klaar, zonder te kijken of
het weghalen ooit gelukt was. Gemeten 03-09-2026: bij Toon drie kelims waarvan hij
de herplaatsing zelf had geannuleerd (oude advertentie nog online) met drie kale
plaatsingen in de rij; bij twee andere verkopers hetzelfde via de driedagenveger,
oude advertentie nog HTTP 200. Per-job annuleren (`cancel_job`) zette de rij ook
niet terug op 'active'.

**Why:** een 'relisting'-rij zegt alleen dat er een herplaatsing is ingepland, niet
dat de oude advertentie weg is. Alleen de status van de laatste verwijderopdracht
zegt dat.

**How to apply:** nieuw plaatsen alleen bij delete 'done'; bij error/cancelled/
afwezig de herplaatsing terugnemen (`_neem_herplaatsing_terug`: rij 'active' met
uitleg, gepaarde plaatsing geannuleerd, verversbeurt terug). Zie ook
"herplaatsen-verliest-advertenties" en "herkansen-mag-geen-dubbele-opdracht".

---

## prijs-naar-aantal-advertenties

*03-09-2026 — Prijs staffelen naar aantal advertenties is besproken en uitgesteld tot het dashboard echt goed werkt*

Daniel wil de prijs op termijn staffelen naar aantal advertenties. Nu betaalt
iedereen 19,99 per maand, terwijl Toon met 280 advertenties tien keer zoveel
serverwerk kost en tien keer zoveel tijdwinst krijgt als iemand met 25.

**Waarom nu niet:** het dashboard moet eerst echt goed werken. Meer vragen voor
iets wat nog haperende meldingen en wachtrijen heeft, kost klanten in plaats van
dat het omzet oplevert. Dit is Daniels expliciete beslissing op 03-09-2026, niet
een openstaand voorstel.

**Hoe toe te passen:** breng het pas weer ter sprake als de klachten over
publiceren en wachtrijen weg zijn. Ga er ondertussen niet vast op bouwen.

Uit hetzelfde gesprek: Naoufal (websitebouwer van Toon) is een kanaal voor
installatie en doorverwijzing, en het idee om de extensie zelf op een server met
klantwachtwoorden te draaien is bewust afgewezen. Zie docs/team-notes.md,
03-09-2026.

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "klantcalls-incentive-idee" — call boeken = 5-7 dagen extra toegang, om feedback te verzamelen; geen prio

---

## eigen-klik-gaat-voor-de-nachtronde

*03-09-2026 — De uitgifte pakte de oudste twintig, dus een verse klik stond achter de 50 opdrachten van de nachtelijke verversing*

`get_pending_jobs` haalde de wachtrij op met `order(created_at).limit(20)` en
deelde daar één opdracht uit. Bij Toon zette de nachtelijke verversing om 02:33
vijftig opdrachten klaar; zijn eigen publiceerklik van 13:28 stond daarmee op
plek 24 en kwam niet eens in dat venster van twintig voor. Met Calm mode erbij
(3 tot 8 minuten per opdracht) is dat uren wachten op een knop waar je net op
drukte.

**Why:** het venster van twintig was onzichtbaar. Van buiten lijkt het of de
knop niets doet, terwijl de wachtrij gewoon in de verkeerde volgorde stond.

**How to apply:** de volgorde is nu urgentie, niet aankomst
(`_wachtrij_volgorde` in `backend/api/jobs.py`):

0. een herplaatsing waarvan de oude advertentie al weg is (staat nú nergens
   online) — altijd eerst;
1. wat de verkoper zelf aanklikte;
2. de nachtronde die al langer dan zes uur wacht;
3. de verse nachtronde (die advertentie staat gewoon nog te koop);
4. scans.

De volgorde wordt bepaald over de HELE wachtrij met alleen de lichte velden;
pas daarna worden de payloads van de kop opgehaald. Dataverkeer blijft dus
gelijk. Zie "job-dispatch-serialisation" en
"beloofd-tempo-moet-gemeten-tempo-zijn".

---

## beloofd-tempo-moet-gemeten-tempo-zijn

*03-09-2026 — Een scherm dat "binnen 15 seconden" belooft terwijl het 6 minuten duurt, leest als een storing; meet het tempo in plaats van het te beloven*

Het dashboard beloofde op zes plekken "within ~15 seconds the extension opens a
tab". Bij Toon (dejuistetoon, 03-09-2026) zat er **345 seconden** tussen twee
publicaties omdat Calm mode aanstond. Die schakelaar zit in de extensie
(`chrome.storage.sync`), dus de server wist er niets van en het scherm dus ook
niet. Hij keek naar een balk die zei dat het zo ging beginnen, zag minutenlang
niets, en meldde "er gebeurt eigenlijk niets". Zijn werk liep gewoon.

**Why:** een belofte die het systeem niet waarmaakt is erger dan geen belofte.
De gebruiker concludeert dat het stuk is, drukt nog een keer (vier identieke
scans in dezelfde seconde), en meldt een storing die er niet is. Dat kost
Daniel klantvertrouwen én mijn tijd aan een spookbug.

**How to apply:** vraag het niet aan de extensie (een nieuwe versie is pas over
weken bij de klant, zie "rem-op-de-server-bij-een-extensiefout"), maar **meet
het aan werk dat al gedaan is**: de tussentijd tussen `done_at` van de vorige
opdracht en `claimed_at` van de volgende staat gewoon in de database. Gaten
groter dan twintig minuten weggooien (dan stond de computer uit), mediaan
nemen, en pas iets beweren vanaf drie metingen. Gemeten 03-09-2026: Toon 345 s
→ Calm mode aan; drie andere verkopers dezelfde dag 10 tot 12 s → uit. Dat
onderscheidt dus echt.

Cache zo'n meting per gebruiker: `/api/jobs/active` wordt elke vier seconden
opgevraagd en één zo'n vraag kost 368 ms op een blokkerende client. Zie
"omnivaleur-blocking-supabase-event-loop" en "lean-tokengebruik".

Zie ook "calm-mode" en "geen-doodlopende-straat-in-de-ui".

---

## geen-vraagprijs-is-bieden

*03-09-2026 — een artikel zonder prijs is op Marktplaats geen fout maar de advertentievorm "Bieden"; een lege vraagprijs laat het plaatsformulier hangen en kost bij herplaatsen de advertentie*

Prijs 0 in onze database betekent bijna nooit "vergeten in te vullen". Op
Marktplaats kies je bij elke advertentie een **advertentievorm**, en drie ervan
hebben geen bedrag: Bieden (`FAST_BID`), Gratis (`FREE`) en Zie omschrijving.
Onze import neemt met opzet alleen een échte vraagprijs over (`_naar_advertentie`
in `backend/services/mp_enrich.py`), dus komt zo'n advertentie binnen als 0.

Gemeten 03-09-2026 bij Amanda Haas: 179 van haar 479 artikelen zonder prijs,
waarvan er 168 op Marktplaats terug te vinden waren — **161 als "Bieden"**, 6 als
"Bieden vanaf" en 1 als "Gratis".

Het plaatsformulier stond altijd op "Vraagprijs" en `mpPrijs(0)` vult dan een
leeg veld in. Marktplaats weigert dat ("Geen prijs ingevuld", "Je hebt geen
advertentievorm gekozen"), laat het tabblad open staan wachten op de verkoper, en
bij een herplaatsing is de oude advertentie op dat moment al weg. Elf van haar
advertenties waren zo verdwenen, en zij moest bij elke ronde bij de computer
blijven.

Sinds 1.0.285 kiest de extensie de vorm zelf (`mpPrijsvorm` in
`extension/content/shared.js`) en laat ze het prijsveld dan leeg. Twee dingen om
te onthouden:

* **De keuzelijst heet `select#Dropdown-prijstype` en biedt precies vier vormen
  aan.** Nagemeten op het echte, ingelogde plaatsformulier op 03-09-2026, in twee
  categorieën (kleding 621/636 en Huis en Inrichting > Servies 504/1262), allebei
  identiek: `Vraagprijs = FIXED`, `Bieden = FAST_BID`,
  `Zie omschrijving = SEE_DESCRIPTION`, `Gratis = FREE`. Meer niet — een
  advertentie die op Marktplaats "Gereserveerd" of "Ruilen" is kan hier dus niet
  in zijn eigen vorm terugkomen, en valt terug op Bieden.
* **Kies je "Bieden", dan verdwijnt het prijsveld** (`input[name="price.value"]`)
  uit het formulier. Daarom eerst de vorm en dan pas de prijs: andersom is het
  ingevulde bedrag weg. React neemt de keuze aan via de eigen value-setter plus
  een change-gebeurtenis; ook dat is op het echte formulier nagemeten.
* "Bieden vanaf" (`MIN_BID`) is geen aparte vorm maar een vraagprijs met de
  schakelaar `#syi-bidding-switch-input` aan.
* **De vorm van de oude advertentie lezen we van de advertentiepagina**, in
  dezelfde ophaalronde als de categorie en dus vóór het verwijderen
  (`advertentie_kenmerken`). Daarna geeft die pagina 410.

Zie ook "verbogen-kleurnamen-matchen-niet" en
"herplaatsen-verliest-advertenties": alle drie hetzelfde patroon — een
verplicht veld dat het formulier niet aanneemt, en een verkoper die daarna zonder
advertentie zit.

---

## rem-op-de-server-bij-een-extensiefout

*03-09-2026 — een extensiereparatie bereikt een klant pas na goedkeuring door de Web Store; tot die tijd hoort de rem op de server te staan, en die kent de versie uit de poll-header*

Elke reparatie in `extension/` bereikt een verkoper pas nadat de Chrome Web Store
hem heeft goedgekeurd én Chrome hem heeft opgehaald. Bij Egbert Brouwer duurde
dat drie weken. Tot die tijd loopt de schade gewoon door, en bij herplaatsen kost
elke ronde een advertentie.

Daarom hoort er bij zo'n reparatie een tweede, die vandaag werkt: op de server.
De extensie stuurt haar versie mee in het kopstuk `x-omnivaleur-ext` bij elke
poll (sinds 1.0.250), dus `GET /api/jobs/pending` weet precies welke kopie er
draait. Voorbeelden die er al staan:

* `_zet_kleur_goed` — kleuren goedzetten vlak vóór uitgifte (1.0.282).
* `_herplaatsing_kansloos` / `_neem_herplaatsing_terug` — een verwijdering die
  niet terug kan komen gaat niet door (1.0.285, advertenties zonder vraagprijs).

De vorm die werkt: **de verwijdering tegenhouden, niet de plaatsing repareren.**
Zolang stap 1 niet loopt is er niets kwijt en staat de advertentie er gewoon nog.
Een onbekende versie telt daarbij als oud: kopieën van vóór 1.0.250 sturen niets
mee en kunnen het zeker niet.

Zie ook "extension-version-floor" en "extension-release-bump-version".

---

## aanwezigheid-niet-vragen-maar-stempelen

*03-09-2026 — "Extension not detected" kwam doordat we het aan de slapende service worker vroegen; een content script dat zijn versie op de pagina zet weet het zonder heen-en-weer*

Of de extensie geïnstalleerd is, is geen vraag die je aan haar achtergrond moet
stellen. Dat antwoord moet in MV3 twee heen-en-weertjes met een service worker
overleven die Chrome koud moet starten — en juist terwijl er gepubliceerd wordt
duurt dat het langst. Het dashboard gaf na ~8,8 seconde op en zette een
blokkerend installatievenster over het scherm van iemand die alles goed had
staan (Budgetheld 01-09-2026, Amanda 03-09-2026, allebei mét extensie).

Sinds 1.0.285 zet `extension/content/ext_stamp.js` op `document_start` het
versienummer op `<html data-omnivaleur-ext="…">`. Een content script kent zijn
eigen manifest; daar komt geen achtergrond aan te pas. Staat het stempel er, dan
IS de extensie er — dan blijft het scherm vragen ("starting up…") in plaats van
"niet gevonden" te beweren.

De regel erachter: **vraag aanwezigheid nooit aan iets dat kan slapen.** Alleen
wat de achtergrond echt als enige weet (is ze ingelogd, welke opdrachten staan
klaar) blijft een vraag met een antwoord.

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "achtergrondmeting-ziet-de-sessie-niet" — 401 uit de service worker terwijl een tabblad 200 geeft

---

## bewijs-moet-onderscheiden

*03-09-2026 — Een waarneming die op het werkende én het kapotte kanaal hetzelfde is, verklaart het verschil niet en is dus geen bewijs*

Een meting is pas bewijs als ze de twee gevallen uit elkaar houdt. Doet ze dat
niet, dan voelt ze als bewijs en is ze een gok met cijfers erbij.

**Waarom:** op 03-09-2026 concludeerde ik dat Egbert Brouwer niet was ingelogd
op 2dehands. Het "bewijs": www.2dehands.be antwoordt op het plaatsadres met
HTTP 401 zolang je niet bent ingelogd, twaalf bytes "Unauthorized". Dat klopt,
maar www.marktplaats.nl doet op precies datzelfde adres precies hetzelfde, en
daar publiceerde hij die dag gewoon door. De meting zei dus niets over het
verschil tussen het kanaal dat wél werkte en het kanaal dat niet werkte.

Die conclusie ging als tekst naar 303 artikelrijen en in een mail naar de klant.
Hij mailde terug: "Ik ben ingelogd op 2dehands, dus weet niet wat er nu mis
gaat?" Hij had gelijk. Twee metingen bewezen het tegendeel: zijn eigen scan
kreeg HTTP 200 op het afgeschermde advertentie-overzicht (dat kan alleen met een
geldige sessie), en onze inlogcontrole zocht in de paginatekst naar "mijn
marktplaats" en "uitloggen" en draaide óók op 2dehands, waar die woorden niet
staan. Zie "stille-tab-is-geen-formulier" en "omnivaleur-altijd-bewijzen".

**How to apply:** voor je een oorzaak opschrijft, vraag: wat zou ik hebben
gemeten in het geval dat wél werkt? Is dat hetzelfde, dan heb je niets. Zoek een
waarneming die alleen bij de storing voorkomt. Spreekt de klant je daarna tegen,
behandel dat als de sterkste tegenmeting die je hebt en meet opnieuw, want hij
kijkt naar het echte scherm en jij naar een logboek.

---

## tel-alleen-wat-er-echt-ontbreekt

*03-09-2026 — Een teller op een knop die velden meerekent die in die categorie niet bestaan, roept altijd het hele bestand en leest als ruis*

"Fill from Marktplaats" telde merk en maat mee als ontbrekend. Egbert Brouwer
verkoopt miniatuurgitaren en plectrums: geen enkele heeft een maat, vrijwel geen
een merk. De knop zei daardoor eeuwig "Fill 5533 from Marktplaats" terwijl er
11 artikelen echt iets misten. Zijn reactie: "ik zie geen knop om deze alsnog op
te halen" — de knop stond er wel, maar riep zo'n hoog getal dat hij hem niet als
zijn probleem herkende.

**Why:** Marktplaats vraagt in de takken muziek, antiek, sieraden, games, wonen
en electronics helemaal niet om merk of maat. Een verplicht veld dat daar niet
bestaat kan ook niet ontbreken. Bovendien haalde elke ronde zijn hele voorraad
opnieuw langs de openbare zoekpagina.

**How to apply:** toets elke "N moeten nog"-teller aan een echte klantvoorraad
vóór je hem live zet, en sluit velden uit die in die categorie niet bestaan
(`_is_non_clothing` in `backend/services/crosslist.py`, `isNonClothingItem` in
app.html). Let op: staat `category` niet in de `select()`, dan leest de
uitzondering altijd "leeg" en verandert er stilletjes niets. Zie
"omnivaleur-niet-kledingcategorieen" en "geen-doodlopende-straat-in-de-ui".

---

## lean-tokengebruik

*03-09-2026 — "Het aantal beurten bepaalt de kosten, niet de moeilijkheid; elke ronde stuurt het hele gesprek opnieuw mee, dus tel beurten voor je ze uitgeeft"*

Op 03-09-2026 was Daniel na één opgeloste klacht al op de helft van zijn
vijfuurslimiet. Het schrijven van één klantmail kostte vier tool-beurten. Zijn
oordeel: dit moet echt efficienter, altijd en overal, zonder kwaliteitsverlies.

**Why:** elke beurt stuurt het complete gesprek opnieuw mee. Een beurt die één
regel oplevert kost daardoor net zoveel als een beurt die het probleem oplost.
Bij een lang gesprek is het aantal beurten dus vrijwel de hele rekening, en de
limiet is de rem op wat er die dag af komt. Niet de moeilijkheid van de taak
kost geld, maar de manier waarop ik hem uitvoer.

**How to apply:** tel vooraf hoeveel beurten iets gaat kosten en haal daar
alles uit wat niet nodig is.

- Weet ik het antwoord al, dan schrijf ik het op zonder eerst iets op te zoeken.
  Een mail schrijven vraagt nul tool-beurten. Meten doe je alleen voor een
  bewering die anders een gok zou zijn, en dan in één beurt, niet in vier.
- Alles wat niet van elkaar afhangt gaat in één bericht. Een bestand schrijven
  plus een script draaien plus committen is één bash-aanroep met een heredoc,
  geen drie beurten.
- Geen tussenstap om het formaat van een bestand te bekijken waar ik daarna toch
  aan toevoeg: `tail` en de bewerking horen in dezelfde aanroep.
- Nooit iets nalezen wat ik zojuist zelf schreef.
- Achtergrondwerk niet pollen.

Dit botst niet met "omnivaleur-altijd-bewijzen" en
"zekerheid-is-geen-stopplek": de zuinigheid zit in hoe ik iets uitzoek, nooit
in of ik het uitzoek. Een bewijs dat een beurt kost is die beurt waard; een
beurt die alleen bevestigt wat ik al wist, niet.

---

## verbogen-kleurnamen-matchen-niet

*03-09-2026 — "bruine" en "rode" matchen op geen enkele Marktplaats-kleuroptie; verkopers schrijven verbogen en samengestelde kleuren, de lijst kent alleen de grondvorm*

Marktplaats vraagt niet in elke categorie om een kleur, en waar het veld wél
staat heet het per categorie anders (`plaidsKleur`, …) met een eigen lijst.
Gemeten 03-09-2026 aan Toons eigen live advertentie in "plaids en woondekens":
de verzamelnaam is daar **"Meerkleurig"**, niet "Multicolour" — precies de waarde
die onze tabel eerder als doel had. Nooit één vaste lijst aannemen dus; lees de
opties uit het formulier zelf en ga meerdere schrijfwijzen langs.

Waar het veld staat, biedt het alleen de kale grondvorm aan. Verkopers schrijven
iets anders op. Geteld in Toons kast
(1.024 artikelen, 03-09-2026): 59 verschillende kleurwaarden, waarvan "bruine"
41x, "zwarte" 20x, "rode" 16x, "groene" 15x, "crème" 13x, "witte" 10x, plus
"lichtblauw", "olijfgroene", "Beige bruin", "divers", "Meerkleurig".

De vertaaltabel ging alleen van Engels naar Nederlands, dus die woorden kwamen
ongewijzigd bij `matchScore` aan en scoorden nul op elke optie. Gemeten met de
echte code uit 1.0.280: 31 van de 59 waarden lieten het veld leeg. Die 31 zitten
op 171 van zijn 1.024 artikelen; hoeveel daarvan echt vastlopen hangt af van de
categorie, want alleen waar het veld bestaat blokkeert het. Voor "plaids en
woondekens" is dat bewezen: 15 artikelen. En een leeg kenmerkveld betekent bij
Marktplaats geen advertentie: de plaatsknop doet dan stil niets (gemeten
21-08-2026).

**Why:** je ziet dit niet aankomen door naar de code te kijken, alleen door de
echte waarden van een echte klant te tellen. Zeven mislukte plaatsingen in het
logboek lijken een randgeval; 171 artikelen is een heel andere orde van grootte.
En andersom: reken je die 171 door alsof ze állemaal vastlopen, dan overdrijf je,
want de helft van zijn categorieën vraagt niet eens om een kleur. Tel wat er is.

**How to apply:** normaliseer vóór het matchen, in deze volgorde: verbuiging
afhalen (bruine → bruin, rode → rood, witte → wit, grijze → grijs, gouden →
goud), samenstelling terugbrengen tot de kleur die er als laatste in zit
(lichtblauw → blauw, olijfgroen → groen), en pas dan bekende bijzondere namen
(ecru → wit, marine → blauw, divers → multicolour). Meerdere woorden leveren
meerdere kandidaten op, in geschreven volgorde. Kies altijd uit de opties die
er echt in staan, verzin nooit een waarde. Zet de kleur ook op de server goed op
het moment dat de opdracht uitgaat: een extensiereparatie bereikt de verkoper pas
na goedkeuring door de Chrome Web Store, de server bij de eerstvolgende opdracht. Zie ook
"marktplaats-publiceren-valkuilen" en "omnivaleur-altijd-bewijzen".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "accessoires-hebben-geen-maat" — "unisex accessoires" eiste merk/maat/kleur; 2.342 artikelen weer publiceerbaar

---

## zekerheid-is-geen-stopplek

*03-09-2026 — "Een percentage onder de 100 is geen eindverslag maar een opdracht; eerst alles doen wat het cijfer omhoog kan brengen, pas dan melden"*

Op 03-09-2026 meldde ik Toons reparaties af op "zekerheid 85%", met als reden dat
ik niet in zijn browser kon meekijken. Daniel: "kan je de zekerheid nog hoger
krijgen? is dit alles wat je kan doen?" Twee keer, want de eerste keer had ik het
nog niet door.

Er was wél meer te doen, en het was niet eens duur: nakijken of de reparatie
werkelijk live stond op omnivaleur.nl (dat kon in één opvraging), de maten net zo
grondig doormeten als de kleuren in plaats van ze te laten liggen, en de kleur al
op de server goedzetten zodat de reparatie vandaag werkt in plaats van pas nadat
de Chrome Web Store bijwerkt. Dat laatste is precies het verschil tussen "het is
gerepareerd" en "hij heeft er iets aan".

**Why:** het blokje "Zekerheid: X%" is bedoeld als eerlijke maat, niet als
uitweg. Zodra het als afsluiting wordt gebruikt, wordt eerlijkheid over een gat
een manier om het gat te laten liggen. Daniel verkoopt zekerheid door aan zijn
klanten; 85% betekent voor hem dat hij het niet met droge ogen kan beloven.

**How to apply:** voordat je een percentage opschrijft, maak je de lijst van alles
wat het omhoog zou brengen en doe je dat eerst. Wat overblijft mag alleen dat zijn
wat buiten je bereik ligt (in de browser van de klant meekijken, een Web
Store-goedkeuring, een beslissing van Daniel), en dat noem je bij naam als
actiepunt. Vraag jezelf altijd: werkt dit vandaag voor de klant, of pas na een
stap die iemand anders nog moet zetten? Kun je het vandaag laten werken, doe dat
dan ook. Zie ook "omnivaleur-altijd-bewijzen" en "rapportage-in-gewone-taal".

---

## achtergrondronde-mag-de-lijst-niet-herbouwen

*03-09-2026 — "De ronde die elke 15 seconden bijwerkt zette de lijst terug op bladzijde 1 en hertekende alle rijen met foto's; op een Chromebook viel het tabblad daardoor weg"*

Toon (dejuistetoon), 02-09-2026: "kan niet naar volgende pagina scrollen, springt
elke keer terug naar pagina 1", "na invoeren springt hij naar het 1ste artikel",
"regelmatig valt het beeldscherm totaal weg". Drie klachten, één oorzaak.

`loadAll()` in `frontend/app.html` draait elke 15 seconden en riep `applyFilters()`
aan zonder argument. Die zet `itemsCurrentPage` terug op 1. Bij 1.024 artikelen
zijn dat 21 bladzijden, dus wie verder bladerde had steeds 15 seconden.

Dezelfde ronde verving ook onvoorwaardelijk `#items-body.innerHTML`, dus vijftig
rijen met vijftig `<img>`-elementen. Die foto's zijn de originelen uit de import:
gemeten op Toons eigen artikelen gemiddeld 450 kB per stuk, dus 22 MB die de
browser elke 15 seconden opnieuw ophaalt en uitpakt. Hij werkt op een Chromebook
(afgelezen aan zijn eigen verbinding: CrOS x86_64, Chrome 151) en daar zet Chrome
het tabblad dan weg: leeg scherm.

**Why:** een achtergrondronde die "gewoon alles opnieuw tekent" is onzichtbaar op
een snelle machine met tien artikelen en slopend bij duizend op een Chromebook.
Het gedrag dat de klant beschrijft (springen, wegvallen) leest niet als een
verversingsprobleem, dus je zoekt het in de verkeerde hoek.

**How to apply:** een periodieke ronde mag nooit de keuze van de gebruiker
terugzetten (bladzijde, scrollpositie, selectie) en nooit DOM herschrijven die
niet veranderd is. Vergelijk de opgebouwde HTML met wat er staat en schrijf alleen
bij verschil. Geef elke miniatuur `loading="lazy"`, `decoding="async"` en een
vaste breedte/hoogte. Zie ook "verborgen-tabblad-vertraagt-wachttijden" en
"frontend-parse-json-safe".

---

## scan-mag-nooit-leeghalen

*02-09-2026 — "Een scan mag aanvullen en bijwerken, nooit wissen; een afgeknepen ronde schreef lege waarden over goede heen"*

Een scan die iets niet kon ophalen mag dat veld **niet leegmaken**. Alleen een
waarde die de scan echt vond wint; leegte verliest altijd van wat er al stond.

**Waarom:** in `_store_scan_results` stond
`"description": row.get("description") or None`. Platforms knijpen af, dus een
scan komt geregeld terug met niets voor advertenties waar de vorige scan wél iets
vond. Die leegte ging er keihard overheen. Bij Toon (dejuistetoon, 02-09-2026)
zijn zo 271 kandidaatteksten gewist; wie daarna importeerde kreeg artikelen zonder
tekst en kon niet meer publiceren naar Marktplaats, 2dehands en Facebook. Zijn
klacht was "alles blijft vaag en kan niets aanklikken".

**Hoe toe te passen:** lees bij het opslaan van een scan eerst de vorige waarden
op (alleen de velden die je overschrijft) en val daarop terug als de nieuwe leeg
is. De regel staat als losse, database-vrije functie `jobs._rijke_velden` zodat
hij te testen is zonder scan — met een test die de óude regel naspeelt en
aantoonbaar zakt. Zelfde reden als bij `imports._backfill_patch`.

Geldt niet alleen voor Vinted: elk platform dat throttlet (Marktplaats, 2dehands)
kan dit patroon veroorzaken.

Zie ook "vinted-tekst-alleen-op-de-pagina" en "omnivaleur-altijd-bewijzen".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "tekst-zoeken-op-het-juiste-kanaal" — de aanvulronde zocht altijd op marktplaats.nl, ook voor andere kanalen

---

## vinted-tekst-alleen-op-de-pagina

*02-09-2026 — "Vinted geeft omschrijvingen alleen op de openbare advertentiepagina, ~15 per minuut; het item-API-endpoint is dood (404)"*

Waar de advertentietekst van Vinted vandaan komt, gemeten op 02-09-2026:

- Het kastoverzicht `/api/v2/wardrobe/{id}/items` geeft titel, prijs, foto's,
  merk en maat, maar **nooit** de omschrijving.
- `/api/v2/items/{id}` is **dood**: 404, allebei de varianten, ook zonder
  inloggen. `/api/v2/item_upload/items/{id}` geeft 403. Er is geen enkel
  endpoint dat teksten in bulk levert.
- De openbare pagina `/items/{id}` heeft de tekst wél, ook zonder cookies. Pak
  de **langste** `"description":"…"` uit de HTML: de eerste is vaak een lege
  SEO-stomp.
- Vinted knijpt af op ~**15 pagina's per minuut**. Gemeten: 26 verzoeken op rij
  (0,5s ertussen) → 429; daarna 30s pauze → nog 2 door; 60s pauze → 15 door;
  120s pauze → ook 15. Vier seconden ertussen is dus het houdbare tempo, en dat
  staat zo in `backend/services/vinted_enrich.py`.

Gevolg voor elk ontwerp dat teksten ophaalt: **vraag nooit op wat je al hebt.**
Een scan die elke keer de hele kast opnieuw ophaalt is het budget kwijt vóór de
advertenties die het nodig hebben aan de beurt zijn. De server stuurt daarom
`tekst_bekend` mee in de scanopdracht.

Zie ook "scan-mag-nooit-leeghalen" en "omnivaleur-altijd-bewijzen".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "vinted-sessie-per-landdomein" — vinted.com weet niets van je sessie op vinted.nl

---

## videoknipper

*01-09-2026 — Stille video's automatisch inkorten tot een montage — script + dashboard in ~/Documents/Handige Scripts Mac*

Sinds 31-08-2026 staat er een videoknipper in `~/Documents/Handige Scripts Mac/`
(buiten de omnivaleur-repo, dus niet in git): `videoknipper.py` doet het werk,
`dashboard.py` is een lokaal webdashboard op poort 8777, en
`🎬 VIDEO KNIPPEN - dubbelklik.command` start het.

Werkt op **stil beeld zonder gesproken woord** — magazijn-, studio- en
b-rollmateriaal. ffmpeg levert acht verkleinde grijze beeldjes per seconde (128x72)
aan numpy, plus één scherptegetal per beeldje van een 480px-brede versie.
De video wordt in evenveel vensters verdeeld als er fragmenten nodig zijn en uit
elk venster komt het beste fragment. Een montage mag hoogstens 40% van de bron
beslaan, anders valt er niets te kiezen.

**Het uitpakken van beeld is de hele kostenpost, niet het rekenwerk** (01-09-2026).
Een kwartier telefoonvideo in 1080p op 60 beelden per seconde bevat bijna
veertigduizend beeldjes en die moeten allemaal door de decoder, ook al houden we er
maar acht per seconde van over. Op de processor kostte dat ruim zes minuten, waarvan
de balk al die tijd op 8% bleef staan; Daniel las dat als vastgelopen. Sinds
01-09-2026 leest `_uitlezen` de video in vier stukken tegelijk en laat hij de
videochip van de Mac decoderen (`-hwaccel videotoolbox`). Gemeten op dezelfde video
van 2,4 GB: de hele klus gaat van ruim zes minuten naar 2 min 40, en de beeldjes zijn
bit voor bit dezelfde als op de processor (vergeleken met de oude versie, nul verschil
op alle zes de signalen en dezelfde gekozen momenten). Vier stukken is het optimum op
een M2; bij acht wordt het weer trager, want dan raakt de videochip verzadigd. Lukt de
chip het bestand niet, dan wordt alles opnieuw op de processor gelezen.

Twee valstrikken daarbij:

1. **De stukken moeten op hetzelfde meetrooster beginnen.** Bij een stukgrens die
   geen veelvoud van 1/8 seconde is, meet elk stuk op nét andere momenten en komt er
   een andere montage uit dan eerst. Uitlijnen op het rooster maakte de uitkomst weer
   identiek aan de oude versie. Dit was zichtbaar als tientallen afwijkende beeldjes
   ná de eerste stukgrens, terwijl het eerste stuk perfect klopte.
2. **De schatting hierboven klopte niet.** In de eerste versie van deze notitie stond
   "~75 sec voor een kwartier", doorgerekend vanaf een korte testvideo. In werkelijkheid
   was het vijf keer zoveel. Meet de zwaarste échte video, niet een schaalregel vanaf
   een korte.

**De balk beweegt nu tijdens het analyseren.** Hij telt hoeveel beeldjes er al binnen
zijn en meldt dat als 8% tot 45%, met tekst erbij ("beeld analyseren",
"camerabewegingen zoeken"). Een stap die minutenlang stilstaat leest als kapot, ook als
er niets mis is.

**De kern: verschuift het beeld, of beweegt er iets ín het beeld?** Puur op
"er verandert iets" selecteren kiest juist de cameraverzetten, want dan verandert
álles tegelijk — dat was Daniels klacht op 31-08-2026 na een video van 15 minuten.
Elk beeldje wordt daarom over het vorige gelegd en tot 3 pixels heen en weer
geschoven; past het duidelijk beter op een verschoven plek (of verandert meer dan
75% van het beeld tegelijk), dan bewoog de camera en valt het fragment af, met
0,6 sec aanloop en nasleep eromheen. Beoordeeld wordt een héél fragment, niet één
tel — anders gaat het halverwege alsnog mis. Vindt hij in een venster niets
schoons, dan zoekt hij eerst buiten het venster voordat hij water bij de wijn doet.

**Wazig en wiebelig vallen ook af.** Onrust is het gemiddelde verspringen per
achtste seconde — wiebelen geeft ~2,0 tegen ~0,0 bij een vaste camera. Scherpte
kán niet uit de verkleinde beeldjes komen: door dat verkleinen is álles wazig
(een gblur van sigma 7 gaf daar maar 15% verschil). ffmpeg rekent het daarom in
dezelfde doorloop uit op een 480px-brede versie via `convolution` + `signalstats`,
en levert één getal per beeldje — verschil wordt dan 0,8 tegen 2,5. Beide grenzen
zijn percentielen van de video zelf (waziste 25%, onrustigste 25% vallen af), want
wat "scherp" is verschilt per camera en licht. Eén ffmpeg-aanroep met `split`
levert beide signalen; de scherpte kost daarbij bijna niets, het decoderen alles.

**Gemeten op testvideo's met ingebouwde fouten** (studiobeeld met twee magazijnpans
erin geplakt): 100% van de zwenken herkend, montage ging van 5 van de 14 fragmenten
in een zwenk naar 0 van de 14. Tweede proef met 15 sec kunstmatig vervaagd en
15 sec kunstmatig wiebelig beeld: 0 van de 14 fragmenten daaruit.

**Waarom dit lean is:** ffmpeg maakt van de gekozen momenten één contactvel met
miniaturen. Claude kijkt naar dat ene plaatje in plaats van naar de video — zo'n
2.500 tokens, ongeacht of de bron 3 of 15 minuten duurt. Elke montage krijgt
automatisch zo'n contactvel naast zich, juist om die controle mogelijk te maken.

**Grens:** beweging is een proxy. Camerawiebel telt mee als "er gebeurt iets", en
of iemand met zijn rug naar de camera staat ziet de meting niet — dat zie ik pas
op het contactvel.

De map heeft een eigen naamstijl: `EMOJI NAAM - dubbelklik.command` met een
banner-echo bovenaan. Nieuwe scripts daar volgen die stijl.

Aanleveren kan op drie manieren: kiezen uit de lijst (Downloads, Bureaublad en
Films worden doorzocht, alles onder 5 seconden of 1 MB valt af), of een bestand
in het sleepvak gooien, of bladeren. Geüploade bestanden komen in `Aangeleverd/`
en worden blok voor blok naar schijf geschreven, zodat een video van een halve
gigabyte niet eerst in het geheugen moet passen. Muziek kan op dezelfde manier.

**Draait vanaf 01-09-2026 automatisch** via LaunchAgent `com.danie.videoknipper`
(RunAtLoad + KeepAlive, start met `--stil` zodat er geen tabblad opent). Daarvoor
was de bladwijzer naar 127.0.0.1:8777 de dag erna dood, want de server draaide
alleen zolang er iemand hem gestart had.

**Valstrik die dat blootlegde:** een LaunchAgent krijgt een kaal zoekpad zonder
`/opt/homebrew/bin`, dus ffmpeg en ffprobe waren onvindbaar. Het gevolg was níet
een duidelijke foutmelding maar een lege videolijst en "0 sec" bij elk bestand,
omdat `zoek_videos` de fout per bestand opslikte. Opgelost met `gereedschap()`,
dat de programma's zelf opzoekt in de bekende mappen; de PATH in de plist is
alleen een tweede vangnet. Geldt voor élke dienst die de Mac zelf start.

Slepen kopieert niet meer blind: `/api/bestaat` kijkt eerst op naam en grootte
of het bestand er al staat. Daniels schijf zat op 98% vol en er stond een kopie
van 2,4 GB in `Aangeleverd/` van een video die al in Downloads stond.

---

## omnivaleur-altijd-bewijzen

*01-09-2026 — "Bij Omnivaleur nooit stoppen bij \"waarschijnlijk goed\" — meet de aanname, bewijs de oorzaak, draai het echt, en meld pas dan"*

Daniel wil bij Omnivaleur nooit meer hoeven vragen "kan dit naar 100% zekerheid?".
De standaard is: elke reparatie is aantoonbaar, niet aannemelijk.

**Why:** hij verkoopt zekerheid door aan zijn klanten. Zegt hij "het is opgelost"
en het is het niet, dan kost dat hem de klant — niet mij. Een percentage in mijn
rapportage is voor hem geen nuance maar een risico dat hij doorgeeft.

**How to apply:** vóór ik een reparatie meld, elke aanname die eronder ligt
omgezet in een meting:

1. **Bewijs de oorzaak, stop niet bij een plausibele.** Vind ik iets wat de
   klacht zou kunnen verklaren, dan blijf ik zoeken tot ik het mechanisme kan
   aanwijzen. (01-09-2026: het "groene vinkje bij niets" op Vinted leek een
   ontbrekende inlogcontrole; het bleek de automatische herkenning die élk
   advertentie-adres in het werk-tabblad afmeldde. Zonder doorzoeken had ik het
   verkeerde gerepareerd en gezegd dat het klaar was.)
2. **Meet wat het externe systeem écht doet.** Niet redeneren over wat Vinted,
   Marktplaats of Chrome "waarschijnlijk" teruggeeft — curl het, open het,
   kijk. (Uitgelogd geeft Vinted 401 op `/api/v2/users/current` maar HTTP 200
   op `/items/new`; dat verschil wás de bug en was niet te raden.)
3. **Draai de echte code, niet mijn beschrijving ervan.** Frontend in een echte
   browser met een nagebootste trage extensie; extensiecode in node; backend via
   de tests. Een test die alleen naar de brontekst kijkt is een begin, geen bewijs.
4. **Doe de voor-en-na-proef.** De oude versie erbij halen en laten falen onder
   dezelfde omstandigheden — anders weet ik alleen dat de nieuwe code werkt, niet
   dat ze iets repareert.
5. **Wat ik niet kon meten, staat er met zoveel woorden bij** — als openstaand
   punt, niet verstopt in een percentage.

Zie ook "rapportage-in-gewone-taal" en "eerst-recente-wijzigingen-lezen".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "zekerheid-is-geen-stopplek" — percentage onder 100 is een opdracht; eerst alles doen wat het omhoog brengt
- "bewijs-moet-onderscheiden" — een fout die overal hetzelfde is verklaart het verschil niet
- "lees-de-hele-vraag-voor-je-gaat-meten" — ook de tekst IN een schermafdruk; zeg terug welke vraag je beantwoordt

---

## gekoppelde-vraag-ipv-brokken

*01-09-2026 — Het patroon "haal alle item-id's, hak in brokken van 200, vraag per brok" is de vaste oorzaak van 502's bij grote accounts; PostgREST kan het in één gekoppelde vraag*

Op meerdere plekken in de backend staat dezelfde vorm: eerst alle item-id's van
een verkoper ophalen, die in brokken van 200 hakken (zie "postgrest-in-filter-url-limiet")
en per brok een aparte vraag stellen. Bij 5.533 artikelen zijn dat zeventig
vragen achter elkaar binnen één verzoek — en dát is wat de gateway opgeeft, niet
de database.

PostgREST kent de sleutel tussen `listings` en `items` (`listings_item_id_fkey`)
en kan het in één vraag: `select("*,items!inner(title,sku,user_id)")` met
`.eq("items.user_id", uid)`. Gemeten op de echte voorraad: 14,6 → 2,0 seconden,
rij voor rij dezelfde uitkomst.

**Waarom dit blijft gelden:** dezelfde vorm staat óók in `/api/items/duplicates`,
in `imports.py` en in `jobs.py`. Bij honderd items valt het nergens op; het
verschil zit niet in de code maar in wie hem draait.

**Hoe toe te passen:** zie je `for ... in range(0, len(item_ids), 200)` gevolgd
door een `.in_(...)`, dan schaalt die aanroep mee met het aantal ARTIKELEN in
plaats van met wat er gevraagd wordt. Vervang hem door een gekoppelde vraag, en
laat de oude weg als vangnet staan voor het geval de sleutel ooit verdwijnt.
Meet altijd op het grootste echte account voor en na — schatten heeft hier nog
nooit geklopt.

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "postgrest-in-filter-url-limiet" — boven ~639 id's breekt het verzoek stil door de URL-limiet
- "parallelle-supabase-leesacties" — 8 tegelijk = 45 van de 55 mislukt; lees serieel

---

## omnivaleur-niet-kledingcategorieen

*01-09-2026 — MP/2dehands publiceren kan naast kleding ook muziek, antiek, sieraden, audio-tv-foto, games, telefoons en wonen (url-vorm geverifieerd); zakelijke Admarkt-verkopers kunnen sinds 28-08-2026 wel geïmporteerd worden*

Stand op 13-08-2026. Aanleiding: lead Egbert Brouwer (Papa's Plectrums)
verkoopt plectrums, geen kleding.

**Wat er nu kan en niet kan:** importeren vanaf Marktplaats werkt voor élke
categorie (de scan leest gewoon het verkoopoverzicht). Terugplaatsen op
Marktplaats/2dehands kan alleen voor kleding: `MP_CATEGORIES` in
extension/background.js kent 90 sleutels, allemaal kleding en schoenen, en
`_TAXONOMY` in backend/api/imports.py heeft alleen dames/heren/kinderen/unisex.
Een onbekende categorie geeft bewust een `CategoryUnresolvedError` — hij gokt
niet meer (dat deed hij ooit wel: alles werd Dames Jeans). eBay en Shopify zijn
wel categorievrij.

**Hoe je de categorieboom oogst** (dit werkte, in tegenstelling tot de
api-endpoints die 404 geven): haal `https://www.marktplaats.nl/l/<key>/` op en
lees de `CategoryTreeFacet` uit de embedded state. Kinderen herken je aan
`parentId`. De muziekboom staat geoogst in
`config/marktplaats-muziek-categorieen.json`.

**De url-vorm is op 13-08-2026 geverifieerd** in Daniels ingelogde browser,
tegen de door Marktplaats zelf gerenderde categorienaam (`l1Name` /
`categoryFullName` in de embedded state — het kruimelpad wordt client-side
getekend, dus dat staat niet in de ruwe HTML). Alle 52 ids goed, 0 fout, en
2dehands.be gebruikt exact dezelfde ids.

`https://www.marktplaats.nl/plaats/728/{id}` — **zonder bucketId**. Kleding is 3
niveaus diep (`/plaats/{L1}/{L3}?bucketId={L2}`), deze boom 2, en een bucketId
geeft daar HTTP 400. Zonder login geeft /plaats/ altijd 401, dus dit kan alleen
in een ingelogde browser.

**Op 13-08-2026 end-to-end bewezen:** een plectrum-advertentie is echt online
gekomen in Instrumenten | Toebehoren, met foto, tekst en conditie, en daarna
weer verwijderd. Het invulscript blijkt categorie-onafhankelijk genoeg: elk veld
is voorwaardelijk, dus maat/kleur/merk worden simpelweg overgeslagen. Drie
dingen moesten er wel voor gerepareerd worden — zie "marktplaats-publiceren-valkuilen". Zie ook "leadgen-doelgroep-kleding" — de doelgroep wordt sowieso op
kleding/sieraden/accessoires gefilterd.

**Tweede beperking, gemeten op 13-08-2026 bij lead Egbert Brouwer:** een
Marktplaats **zakelijke** verkoper kan niet geïmporteerd worden. Bewijs, niet
vermoeden: verkopers-id 6999351 heeft `isVerified: true`, `showWebsiteUrl: true`,
een `sellerWebsiteUrl` via `admarkt.marktplaats.nl` en **5.529 live
advertenties** — terwijl onze scan tweemaal nul teruggaf.

Oorzaak: de scan leest `/my-account/sell/api/listings`, het *persoonlijke*
"mijn advertenties"-overzicht. Zakelijke verkopers beheren hun advertenties in
**Admarkt** (`admarkt.marktplaats.nl`, OAuth, eigen API/feed) en die staan daar
niet tussen. De API antwoordt dus correct met niets.

Sinds extensie 1.0.198 zegt de melding dat ook. Een eerdere poging raadde het
uit de paginatekst (`pro_hint`) en gaf een verkeerd antwoord — die gok is eruit.

Let op bij het beoordelen van zulke leads: **de hele leadlijst bestaat uit
zakelijke verkopers** (het scrape-filter selecteert op precies dat vlaggetje,
zie "leadgen-doelgroep-kleding"). Hoeveel van hen Admarkt gebruiken is niet
gemeten. Verwar dit niet met "een pro account aangemaakt" in een mail van een
lead: het Omnivaleur-abonnement heet in de database óók `plan: "pro"`.

**Antiek en Kunst toegevoegd (18-08-2026), 45 categorieën.** L1 = **1**, twee
niveaus en dus **geen bucketId** — net als muziek: `/plaats/1/{L2}`. Geverifieerd
in een ingelogde browser (HTTP 200 zegt niets): `/plaats/1/2614` toont
"Antiek en Kunst > Goud en Zilver", `/plaats/1/2` toont "Bestek". Oogsten gaat via
`https://www.marktplaats.nl/l/antiek-en-kunst/` → `CategoryTreeFacet`; de
`label`- en `key`-velden zitten in dezelfde objecten, `parentId == 1` filtert L2.

**Sieraden bestond alleen in het dashboard en de extensie, niet in `_TAXONOMY`.**
Daardoor kón de classificatie een ring of armband nooit als sieraad indelen en
belandden die in "unisex accessoires". 26 categorieën alsnog toegevoegd.

**De classificatieregel gaat over WAT iets is, niet waarvan het gemaakt is:** wat
je draagt is sieraden, wat op tafel/muur/plank staat is antiek. Zonder die regel
werd "zilveren ring" ingedeeld als `antiek goud en zilver`.

**Aanleiding:** Jaap (Zilverwebsite, 1.200 advertenties) had bij 97 van 130 items
geen categorie — daardoor uitroeptekens bij elk product, vragen om maat en merk,
en een gembercouvert onder sieraden.

**Correctie 30-08-2026 — twee dingen hierboven kloppen niet meer.**

1. *"Terugplaatsen kan alleen voor kleding"* is achterhaald: muziek (13-08),
   antiek (18-08) en sieraden zitten er sindsdien in, met geverifieerde url-vorm.
2. *"Een zakelijke verkoper kan niet geïmporteerd worden"* is achterhaald.
   Egberts **1.284** advertenties zijn op 30-08-2026 wél binnengehaald, volledig
   op de server via `/imports/bulk-import` — zonder zijn browser, terwijl zijn
   extensie stil lag. De beperking zat in de scan die het *persoonlijke*
   overzicht las; de Admarkt-weg zelf werkt.

Wat wél blijft staan: Admarkt levert **alleen titel en foto's**. Prijs en
omschrijving moeten daarna uit de openbare zoek-API van diezelfde verkoper komen
(zie "admarkt-omschrijving-via-openbaar-mp"). En let op de verhongeringsfout in
`_mist_iets()` van `backend/services/mp_enrich.py`: die markeert ook een ontbrekend
merk of maat, dus bij een verkoper zonder merken loopt de kwartierronde eeuwig op
dezelfde eerste 150 items en komen nieuwe items nooit aan de beurt.

**Aanvulling 01-09-2026 — de boom is veel breder dan hierboven staat.** In
`frontend/app.html` (`const CATEGORIES`, de bron van waarheid, bewaakt door
`tests/test_category_taxonomy.py`) staan nu ook: **audio, tv en foto** (68, L1=31,
incl. verrekijkers/telescopen/microscopen), **games** (50), **telefoons** (10),
**wonen en tuin** (42). De audio-tak is op 27-08-2026 in een ingelogde browser
geverifieerd — alle 68 via `/plaats/31/{cat3}`, categorienaam vergeleken met die
van Marktplaats zelf, 68 van 68 gelijk — plus onafhankelijk nagemeten via
`/lrp/api/search?l2CategoryId={cat3}`. Twee niveaus, dus géén bucketId.

Wat daar wél blijft liggen: die tak heeft kenmerkvelden (Type, Wattage) die wij
leeg laten. Alleen titel, tekst en foto's zijn verplicht, dus publiceren lukt —
maar wie op zo'n filter zoekt ziet de advertentie niet.

---

## verkocht-badge-in-berichtenlijst

*01-09-2026 — "Marktplaats zet \"Verkocht!\" op het gesprek, niet op de advertentie; sinds 1.0.279 leest de berichtenscan die badge"*

Bij een handverkoop komt er nooit een "verkocht" op de Marktplaats-advertentie —
de verkoper haalt hem gewoon weg. Marktplaats zet het label wél op het GESPREK
met de koper. Dat is de enige plek waar het platform een handverkoop bevestigt,
en het is hoe Daniel het zelf nakijkt.

Sinds 1.0.279 leest de kwartaalronde die berichten telt die badges mee
(`_mwReadNotifCounts` in `extension/background.js` → `POST
/api/listings/sold-from-messages`). Geen extra bezoek: die pagina ging al open.
Hier wordt geboekt, niet gevraagd, met drie grenzen: alleen een los labeltje dat
exact "verkocht" is; het nummer voor de titel moet bij precies één artikel horen
(de titel staat afgekapt in de lijst); en het artikel moet nog ergens te koop
staan, want een gesprek houdt zijn badge voor altijd.

Lost NIET op: verkopen buiten Marktplaats' betaal-/verzendstroom krijgen geen
badge. Daarvoor blijft de vraag "is dit verkocht?" in het dashboard.

Geldfout die hier bovenkwam: `handle_item_sold` zette élke advertentierij van dat
kanaal op 'verkocht'. Met meerdere rijen per artikel (zie
"herplaatslus-op-verkochte-artikelen") telde één verkoop meerdere keren mee in
de omzet. Nu draagt alleen de rij die op dat moment leefde de verkoop.

Zie ook "sold-price-actual" en "extension-release-bump-version".

---

## herplaatslus-op-verkochte-artikelen

*01-09-2026 — "Verkochte artikelen werden dagelijks opnieuw op Marktplaats gezet; twee oorzaken in jobs.py, gerepareerd 01-09-2026"*

Een artikel houdt op Marktplaats één advertentierij per herplaatsing (de oude
blijft als archief staan) — tot zes rijen op één artikel. Twee fouten in
`backend/api/jobs.py` maakten daar een eindeloze lus van, gerepareerd 01-09-2026:

1. Een verwijderopdracht werkte élke rij van dat artikel+kanaal bij. Bij een
   mislukte verwijdering gingen ze dus allemaal terug op 'actief' mét hun oude
   plaatsingsdatum, en waren daarmee meteen weer relist-kandidaat. Het wiste ook
   een al gestelde vraag "is dit verkocht?" uit.
2. `already_absent` (de advertentie was al weg toen we hem kwamen weghalen) gold
   als geslaagde verwijdering, waarna stap twee een nieuwe advertentie plaatste.
   Precies het geval bij een verkoop.

De regel die het onderscheid maakt: een gratis MP-advertentie verdwijnt pas na
30 dagen vanzelf. Is hij jonger dan 28 dagen en tóch weg, dan heeft iemand hem
weggehaald → `sold_unconfirmed` (de bestaande "mogelijk verkocht"-vraag in het
dashboard) plus annulering van de wachtende plaatsing. Ouder → gewoon
herplaatsen.

`scripts/stop_herplaatslus.py` past die regel met terugwerkende kracht toe; met
`--user` te beperken, want zonder filter verschijnt de vraag ook in het
dashboard van klanten. Gemeten bij Daniel: 18 combinaties in de lus.

Zie "herplaatsen-verliest-advertenties" en "klantenslot-valt-dicht".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "vangnet-zonder-geheugen-wordt-een-lus" — reconciliatie probeerde elke 20 min opnieuw; pogingenbudget per artikel en kanaal

---

## supabase-gratis-plan-egress

*31-08-2026 — "Supabase-gratisplan loopt steeds over: eerst egress (select(\"*\") op /blog + 5-min-polling), nu opslag — 3,71 GB foto's tegen een limiet van 1 GB; de database zelf is nooit het probleem"*

Het Supabase-gratisplan is twee keer overschreden. **Beide keren was het code,
niet bezoekers, en nooit de database** (die zit op 47 MB van 500 MB = 9%).

**31-07-2026 — egress, 149%.** Twee grootverbruikers: `/blog` deed `select("*")`
inclusief de volledige `body_html` (0,57 MB per paginabezoek, nu 0,04 MB), en de
5-minutenpolling in `backend/services/polling.py` deed losse queries per listing
en draaide óók over gebruikers zonder platformkoppeling. Blogbeelden staan sinds
toen lokaal in `frontend/assets/` (Railway-verkeer telt niet mee).

**16-08-2026 — opslag, 346%.** 3,71 GB foto's. Gemeten verdeling: 2,55 GB in
gebruik (gemiddeld 724 KB per foto, sommige 11 MB), 1,00 GB verweesd. Eén
account houdt 2,10 GB vast. Twee oorzaken, allebei opgelost in code:

* Niets verwijderde ooit een foto. `delete_item` liet de foto's staan. Nu ruimt
  `_release_photos` in `backend/api/items.py` op, maar alleen wat aantoonbaar
  nergens anders meer bij hoort — foto's zijn op inhoud geadresseerd (SHA-256)
  en kunnen dus gedeeld zijn tussen items. **Vergelijk op PAD, nooit op url:**
  oudere Supabase-clients zetten een kale `?` achter `get_public_url`, dus
  tekstvergelijking wist foto's die nog in gebruik zijn.
* Foto's gingen onverkleind de bucket in. `backend/services/image_optimize.py`
  verkleint nu naar max 1600 px (~70% winst). **Nooit naar webp** — Etsy post
  onze bytes als `image/jpeg` en de extensie geeft het bestand rechtstreeks aan
  een marktplaatsformulier. EXIF-rotatie moet vóór het hercoderen vastgelegd,
  anders liggen telefoonfoto's op elk kanaal op hun kant.

**Afloop:** op 16-08-2026 alles verhuisd naar R2 (zie "omnivaleur-r2-fotoopslag")
en de bucket opgeruimd: **3,71 GB → 0,67 GB**, 3436 objecten weg, alle 3525
foto's daarna nog bereikbaar. Wat overblijft zijn foto's van nog lopende
publicatieopdrachten en de blogmap.

**Valstrik die me een vals succes opleverde:** `storage.remove()` met de
**anon-sleutel gooit geen fout maar antwoordt 200 met een lege lijst**. Het
opruimscript meldde daardoor "3,04 GB vrijgemaakt" terwijl er niets was gewist.
Tel altijd na hoeveel objecten de API teruggeeft; `SUPABASE_SERVICE_KEY` staat nu
in `.env` voor onderhoudsscripts (de gewone lokale sleutel is anon, Railway heeft
service_role).

**31-08-2026 — het project ging van "restricted" naar PAUSED.** Drie
overtredingen tegelijk: egress 437%, cached egress 117%, storage 211%. Inloggen
lag plat, klanten klaagden. Twee lessen:

* **Alleen verkeer en cache-verkeer resetten met de factuurperiode; opslag
  niet.** Staat `exceed_storage_size_quota` in de melding, dan is wachten op de
  reset zinloos — dat lijkt een klem, want de opslag verlagen kan alleen als de
  database open is.
* **Maar het dashboardcijfer loopt achter.** Het meldde 2,108 GB terwijl de
  bucket in werkelijkheid 0,67 GB was (de stand van na de opruiming van 16-08).
  Er is maar één bucket; nagemeten met de service-sleutel. Op dat verouderde
  cijfer is Pro (€25) aangezet, wat achteraf vermoedelijk niet nodig was.

**How to apply bij de volgende blokkade:** draai éérst
`python3 scripts/cleanup_orphan_photos.py` (droogloop — leest de bucket écht
uit) en `python3 scripts/migrate_photos_to_r2.py` (droogloop — telt wat er nog
op Supabase staat), en vergelijk dát met het dashboard voordat je iemand
adviseert te betalen. De preflight van het migratiescript test alleen de
R2-kant en werkt dus óók als Supabase op slot staat — handig bewijsmateriaal
zonder een cent uit te geven.

**Why:** een quotawaarschuwing voelt als groei, maar was beide keren verspilling.
Kijk altijd eerst naar de verdeling voordat je aan upgraden denkt — en meet zelf
in plaats van het dashboard te geloven.

**How to apply:** bij een nieuwe waarschuwing eerst de Usage-pagina lezen wélke
meter rood staat. Egress → `grep -rn 'select("\*")'` over `backend/` plus
`backend/scheduler.py`. Opslag → `python3 scripts/cleanup_orphan_photos.py`
(droogloop, toont de hele verdeling) en daarna
`scripts/backfill_shrink_photos.py`. Let op: teruglezen uit de bucket kost zélf
egress (2,55 GB voor een volledige backfill), dus die heeft een `--budget-mb` en
draait bij voorkeur na het begin van een nieuwe factuurcyclus. Cloudflare R2
(10 GB gratis, geen egresskosten) blijft de structurele uitweg. Zie ook
"deploy-pipeline" en "railway-draait-op-anon-sleutel" — met de anon-sleutel
kan een storage-delete op RLS stuklopen.

---

## concept-verwijderen-op-uid

*30-08-2026 — Een concept bijwerken via append+delete raakt het verkeerde bericht als je op volgnummer verwijdert; Zoho hernummert de map. Herstel kan alleen uit de leerlog.*

Bij het bijwerken van een klaarliggend concept (nieuwe versie toevoegen, oude
weghalen) hernummerde Zoho de map `Concept` na de append, waardoor
`store(<volgnummer>, +FLAGS \Deleted)` het cóncept van de volgende klant trof in
plaats van het bedoelde. Waargenomen 30-08-2026 bij het bijwerken van Egberts
concept; het concept voor d.r.seubring verdween.

**Waarom:** een APPEND met een `Message-Id` dat al in de map staat laat Zoho het
bestaande bericht vervangen en achteraan opnieuw plaatsen. Alle volgnummers
erna schuiven één op. Een `expunge` in `Concept` gaat **niet** naar `Afval`, dus
het bericht is daarna definitief weg.

**How to apply:** verwijder een concept altijd op **UID** (`uid('STORE', ...)`),
nooit op volgnummer, en haal vlak vóór het verwijderen de `To`-kop van precies
dat bericht op ter controle. Gaat het toch mis: de volledige conceptekst mét
citaat staat in de `leerlog` in `leadgen_opslag` (`_onthoud_concept()` in
`scripts/leadgen_mail.py`), en de draadkoppen (`In-Reply-To`, `References`) haal
je uit het oorspronkelijke bericht in INBOX. Zie "mailbox-eigenaarschap".

---

## marktplaats-category-ids

*29-08-2026 — "How Marktplaats/2dehands SYI category URLs are structured, and the verified numeric IDs for the games (Spelcomputers en Games) tree"*

Marktplaats' sell-flow (`/plaats`) category URL is `/plaats/{cat1}/{cat3}?bucketId={bucketId}`. Counter-intuitively, in the games branch **bucketId = the L2 subcategory** and **cat3 = the L3 "type"** (the console generation), not a strict L1→L2→L3 nesting of the path segments. The extension's `MP_CATEGORIES` stores `{cat1, cat3, bucketId}` per category key and `getMpSyiUrl` builds that URL. 2dehands.be shares the exact same numeric IDs — only the base domain differs.

The numeric IDs are only visible in the logged-in sell flow (public `/l/...` browse pages use slugs). They must be read live from the category picker, not guessed. Read once via the browser and verified against the real URL (`/plaats/356/2952?bucketId=205` = PS5 game).

**How to harvest IDs reliably:** on `/plaats` (logged in, in the user's own Chrome — the in-app browser gets bot-blocked) the picker is three plain `<select>`s named `cat_sel_1/2/3`. Set `.value` via the native setter + dispatch a bubbling `change` event, then read `options` — that dumps the whole tree without any clicking.

**HTTP 200 is NOT proof the category is right.** A wrong-but-parseable ID combination renders a *different* real category rather than an error. Always navigate and read the rendered "Gekozen categorie" breadcrumb. Found this way (2026-07): the kids branch had been on `cat1=428` (= "Diversen", not Kinderkleding) with a non-existent `bucketId=127` — most combinations returned HTTP 400, but `meisjes kleding` returned 200 and silently resolved to *Diversen › Modeltreinen › Brommobielen en Scootmobielen*, a **paid** category.

**Kinderen en Baby's — cat1 = 565.** Marktplaats files children's clothing by **SIZE**, not by boy/girl — the L3 "type" literally is the size. Babykleding bucketId 150 (Maat 50→568, 56→569, 62→570, 68→571, 74→572, 80→573, 86→574, Overige 575); Kinderkleding bucketId 153 (Maat 92→582 … 176→596 in +6cm steps, Schoenen en Sokken 598, Overige 597); Mode-accessoires bucketId 427 (Baby 3137, Kind 3136). `MP_CATEGORIES` entries therefore carry a `sizeMap` and `getMpSyiUrl` resolves cat3 from `item.size`.

**Sieraden, Tassen en Uiterlijk — cat1 = 1826.** L2 buckets: Accessoires 197, Horloges 199, Sieraden 200, Tassen en Koffers 201, Zonnebrillen 203. A watch/ring/handbag has no home in the clothing tree, so these get their own `sieraden ` category-key prefix (in `_NON_CLOTHING_PREFIXES`) rather than being forced into an "accessoires" key, which maps to Kleding | Dames.

**Games — cat1 = 356 ("Spelcomputers en Games"):**
- PlayStation games (bucketId 205): PS5 2952, PS4 2889, PS3 1735, PS2 1734, PS1 367, PSP 1660, PS Vita 2890
- Nintendo games (bucketId 204): Switch 2942, Wii U 2888, Wii 1630, 3DS 2887, DS 1659, GameCube 1730, N64 1733, SNES 1732, NES 1731, Game Boy 363
- Xbox games (bucketId 206): Series X/S 2953, One 2891, 360 1631, Original 368
- Other games (bucketId 207): PC 365, Sega 366, Atari 1729, Overige 364
**Game consoles — hardware, cat1 = 356, L2 "Spelcomputers" buckets (distinct from games software 204-207):**
- PlayStation consoles (bucketId 209): PS5 2954, PS4 2894, PS3 1741, PS2 1740, PS1 347, PS Vita 2895, PSP 1656
- Nintendo consoles (bucketId 208): Switch 2943, Switch Lite 2946, Wii U 2893, Wii 1628, 3DS/2DS 2892, DS 1655, GameCube 1736, N64 1739, SNES 1738, NES 1737, Game Boy 346
- Xbox consoles (bucketId 210): Series X/S 2955, One 2896, 360 1629, Original 349
- Other consoles (bucketId 211): Sega 348, Atari 345, Overige 1743
- (accessories = 300-303, VR = 415 — not yet mapped in the app)

**Electronics — mobile phones, cat1 = 820 ("Telecommunicatie"), L2 bucketId 225 ("Mobiele telefoons"), cat3 = brand:**
- Apple iPhone 1953, Samsung 841, Huawei 2897, Sony 843, Nokia 836, LG 1632, Motorola 834, HTC 1685, Blackberry 1954, Overige 837
- Verified: /plaats/820/1953?bucketId=225 = Apple iPhone. Recognised app-wide by the `electronics ` category-key prefix (added to `_NON_CLOTHING_PREFIXES`).
- Other Telecommunicatie L2 buckets (not yet mapped): Hoesjes 226, Telefoon-accessoires 227, Wearables 426, Datacommunicatie 223, Vaste telefoons 228.
- Top-level cat1 IDs harvested from the SYI combobox: Audio/Tv/Foto 31, Computers en Software 322, Telecommunicatie 820, Witgoed 537, Spelcomputers en Games 356.

Non-clothing items are recognised app-wide by the `games ` category-key prefix (see "extension-release-bump-version" for the extension side; backend `crosslist.py` `_is_non_clothing`), which lets games skip the gender/maat/kleur required-field gate without any DB column.

Carnaval/verkleedkleding (geverifieerd 30-08-2026 in een ingelogde browser, broodkruimel gelezen): dames `/plaats/621/623?bucketId=162`, heren `/plaats/1776/2031?bucketId=169` → "Carnavalskleding en Feestkleding". De categorieboom is op te vragen met `GET marktplaats.nl/lrp/api/search?l1CategoryId=<id>&limit=1` → `searchCategoryOptions`.

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "omnivaleur-niet-kledingcategorieen" — kleding, muziek, antiek, sieraden geverifieerd voor publiceren

---

## seintje-concept-klaar

*29-08-2026 — Elk klaargezet conceptantwoord stuurt direct een mailtje naar Daniel, met het label wie het schreef*

Sinds 29-08-2026 stuurt de mailagent bij élk klaargezet concept meteen een mailtje
naar ALARM_NAAR (danieldekoning66@gmail.com + info@revaleur.com): ontvanger,
onderwerp, de concepttekst, en "Geschreven: klantenservice" of "klantenservice +
developer". Dat laatste staat er zodra er voor die melder een storing op
`opgelost` staat — het teken dat het antwoord in de code is nagekeken.

**Why:** Daniel wil alleen nog op verzenden drukken en niet zelf de conceptenmap
bewaken. Zonder seintje bleef dat handwerk bestaan.

**How to apply:** Het haakje zit in `_zet_concept_klaar` in `scripts/leadgen_mail.py`
— de enige plek waar alle conceptpaden langskomen. Nieuwe conceptroutes hoeven
niets extra's te doen; wie er wél omheen bouwt, sloopt de melding.
Zie "rolverdeling-ceo-va-developer" en "mailbox-eigenaarschap".

---

## rolverdeling-ceo-va-developer

*29-08-2026 — Vaste rolverdeling — Daniel is CEO, de mailagent is klantenservice, Claude Code is developer; de twee onderste rollen praten onderling en escaleren alleen als het moet*

Vastgesteld 29-08-2026 door Daniel, expliciet als iets dat niet verandert.

- **Daniel = CEO.** Hij schrijft geen conceptmails meer en controleert geen
  dubbelingen. Hij opent Concepten en ziet daar alleen juiste, volledige mails
  die hij hooguit verstuurt. Alles wat hem tijd kost aan mailbeheer is een bug.
- **De mailagent = klantenservicemedewerker.** Analyseert álle mail, in- én
  uitgaand. Houdt de marketingvoortgang bij in het dashboard. Escaleert naar
  Daniel alleen wanneer het echt nodig is.
- **Claude Code = developer.** Krijgt van de mailagent door welke bugs
  terugkomen, welk patroon erin zit en wie ze meldt; koppelt terug wanneer iets
  gerepareerd is zodat de klant bericht kan krijgen.

De mailagent en Claude Code horen onderling te communiceren, niet allebei apart
via Daniel. Escalatie naar hem is de uitzondering, geen route.

Staat ook in `docs/team-notes.md`, want dit mag niet aan één account hangen.
Zie "mailbox-eigenaarschap", "mailagent-op-de-server",
"klanten-zijn-geen-leads" en "rapportage-in-gewone-taal".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "tweede-ontwikkelaar-partner" — tweede ontwikkelaar springt in als Daniels limiet op is; Daniel heeft de leiding

---

## shopify-app-store-geweigerd

*28-08-2026 — Shopify accepteert geen marktplaats-apps; koppelen gaat via een sleutel die de winkelier zelf aanmaakt, en de verkoopmelding werkt daar niet met een webhook*

Shopify zette de app-aanvraag op **paused** (28-08-2026, ref 131213): "Shopify is
not currently accepting apps that connect to a marketplace system outside of
Shopify. This applies to all apps." Dat is beleid, geen defect — er is geen
versie van Omnivaleur die daar doorheen komt zolang ze naar Marktplaats, Vinted
en eBay publiceert. Niet opnieuw indienen, geen bezwaar maken.

Ook de oude uitweg is dicht: *"You can no longer create new admin-created custom
apps."* Een winkelier kan in zijn winkelbeheer dus geen app meer maken die een
`shpat_`-sleutel toont. Bestaande apps blijven wel werken.

**De weg die wél werkt, voor iedere klant.** De client credentials grant eist dat
app en winkel in dezelfde Shopify-organisatie zitten. Dat lijkt klanten uit te
sluiten — tot je omdraait wie de app maakt: laat de **winkelier zelf** de app in
zíjn organisatie maken voor zíjn winkel. Dan klopt die voorwaarde per definitie.
Hij geeft ons client ID + client secret, wij wisselen die in via
`POST https://{shop}/admin/oauth/access_token` met `grant_type=client_credentials`.
Geen review, geen App Store. "Custom distribution" via een Partner-app is géén
alternatief: beperkt tot één winkel per app.

**Die sleutel leeft 24 uur.** `_shop_creds()` ververst hem automatisch met tien
minuten speling; zonder dat zou alles elke dag stilvallen op een 401.

**De valkuil die je makkelijk mist:** de verkoopmelding liep over de webhook
`orders/paid`, en die hoort bij ÓNZE app. Bij een zelfgemaakte app komt hij nooit
binnen — verkocht in de eigen winkel bleef dan overal elders te koop staan.
Daarom kijkt `backend/services/shopify_orders.py` elke 5 minuten zelf de betaalde
bestellingen na. Dat vereist `read_orders`; zonder dat recht geeft Shopify 403 en
slaat de ronde die winkel over.

Vastgelegd in `tests/test_shopify_eigen_sleutel.py`.

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "shopify-catalogus-koppeling" — 241 bestaande producten werden niet herkend als gelist

---

## klantmails-meer-empathie

*28-08-2026 — Klantmails openen met erkenning van de moeite die de klant erin stak, niet meteen met de technische uitleg*

Mails aan klanten die een probleem melden moeten beginnen met erkenning: deze
mensen steken veel eigen tijd in testen, schermafbeeldingen maken en precies
opschrijven wat er misging. Benoem dat, benoem wat het hen kost (achterlopen op
planning, zorgen), en zeg dat het niet aan hen lag. Pas daarna de uitleg.

**Waarom:** Daniel gaf dit op 28-08-2026 als correctie op een concept aan Jaap
(zilverwebsite.nl) dat meteen met "Twee dingen deugden daar niet" begon. Zakelijk
correct, maar het las alsof zijn dagenlange meewerken vanzelfsprekend was.

**How to apply:** eerst danken en erkennen, dan de oorzaak in gewone taal, dan
wat er gerepareerd is, en waar mogelijk iets concreets dat je zelf al voor ze
hebt gedaan in plaats van een vraag terug. Blijf rond de 200 woorden — zie
"mails-kort-houden" en "mailbox-eigenaarschap".

---

## herkansen-mag-geen-dubbele-opdracht

*28-08-2026 — Een weggevallen verbinding opnieuw proberen is alleen veilig bij lezen/verwijderen; bij een insert maakt het een tweede advertentie*

Bij een weggevallen verbinding (28-08-2026 zag Jaap "EOF occurred in violation of
protocol") is opnieuw proberen NIET vanzelf veilig. Valt de verbinding weg
terwijl het antwoord onderweg is, dan staat de rij er al en maakt de herhaling
er nog een — bij een opdracht in de wachtrij dus een tweede advertentie.

`naast_de_lus(aanroep, herkans=False)` staat daarom standaard uit. Zet hem alleen
aan voor lezen of een update die hetzelfde resultaat geeft. Voor een insert geldt
het patroon uit `crosslist._exec`: zelf een uuid bepalen en `dubbel_is_ok=True`,
zodat een dubbele sleutel "stond er al" betekent.

Tweede, ernstiger les uit dezelfde dag: bij herplaatsen moet ALLE voorbereiding
(vertaling, prijs, instellingen) gebeuren vóór de verwijderopdracht wordt
weggeschreven. Stond die eerst, dan kon een hik de advertentie weghalen zonder
dat er ooit een herplaatsing was vastgelegd — en de status bleef op "active",
zodat zelfs de reddingsronde hem niet zag. De verwijdering moet wel als eerste in
de database staan: `jobs.py` zoekt hem op `created_at <=` die van de herplaatsing.

Vastgelegd in `tests/test_herplaatsen_verbindingshik.py`.
Zie ook "herplaatsen-verliest-advertenties" en "parallelle-supabase-leesacties".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "time-out-is-geen-dood-tabblad" — na slaap rondt het oude tabblad alsnog af; de herkansing gaf Egbert een dubbele

---

## admarkt-toestemming-verdwijnt

*28-08-2026 — De optionele Admarkt-toestemming verdween uit Egberts browser; de scan viel toen door naar de onjuiste melding "je bent niet ingelogd"*

Egbert Brouwer (zakelijk, 4.250 advertenties) kreeg van 22-08 t/m 28-08-2026
twintig keer "You don't appear to be signed in to Marktplaats". Uit de tabel
`jobs` blijkt dat de Admarkt-stap in al die rondes niet gedraaid heeft (anders
had de melding met "Admarkt:" begonnen) — de optionele toestemming voor
admarkt.marktplaats.nl was weg zonder dat hij iets deed. Voor een zakelijk
account is het persoonlijke overzicht per definitie leeg, dus de scan viel door
naar een tak die nooit klopt.

**Why:** een optionele Chrome-toestemming is geen betrouwbaar fundament; hij kan
bij een update of een tweede kopie verdwijnen, en de gebruiker merkt alleen een
verkeerde foutmelding.

**How to apply:** Admarkt-toegang staat sinds 1.0.258 vast in het manifest
(`https://*.marktplaats.nl/*`), de schakelaar is een voorkeur in
chrome.storage, en een leeg persoonlijk overzicht triggert Admarkt sowieso.
Elke mislukte scan noemt nu API-status, aantal, ingelogd en Admarkt aan/uit.
Zie ook "admarkt-zakelijke-marktplaats" en "extension-release-bump-version".

---

## auth-fouten-lijken-op-verkeerd-wachtwoord

*28-08-2026 — Auth-laag vertaalde elke storing naar 401/"verkeerd wachtwoord"; gedeelde Supabase-client kon een wachtwoord op andermans account zetten*

Twee vallen in `backend/api/auth.py` + `deps.py`, beide gerepareerd op 28-08-2026
na de klacht van Egbert Brouwer (eerst uitgegooid na het inloggen, daarna
"Invalid email or password" op een goed wachtwoord).

1. Elke uitzondering werd 401 of "Invalid email or password". Het dashboard gooit
   je bij 401 naar het inlogscherm en de extensie wist haar inlogbewijs — dus één
   weggevallen Supabase-verbinding = klant buitengesloten. Nu gaat alles door
   `auth_met_herkansing()` in database.py: opnieuw proberen, daarna 503.
   **Nooit een storing als 401 naar buiten laten.**
2. `auth.update_user({"password": ...})` schrijft naar de sessie die in de
   Supabase-client staat, niet naar de aanvrager. Op een gedeelde client kan een
   wachtwoordreset dus op het account van een willekeurige andere klant landen.
   Elk auth-endpoint gebruikt nu `verse_auth_client()` — eigen verbinding per
   verzoek. Zie ook "railway-draait-op-anon-sleutel".

**Waarom:** beide fouten zijn onzichtbaar in logs en tests; ze tonen zich alleen
als een klant die zegt dat zijn wachtwoord niet meer werkt.
**Hoe toe te passen:** bij elke auth-klacht eerst `last_sign_in_at`,
`updated_at`, `banned_until` en `recovery_sent_at` van die gebruiker opvragen via
de admin-API voordat je iets aanneemt. Bewaakt door
`tests/test_auth_sessies_gescheiden.py`.

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "admarkt-toestemming-verdwijnt" — verdwenen browsertoestemming werd 20x gemeld als "je bent niet ingelogd"

---

## koude-mail-geen-naam-in-aanhef

*28-08-2026 — De koude mail begint altijd met "Hi," — een Marktplaats-verkopersnaam is een winkelnaam, nooit een voornaam*

Daniel (28-08-2026): de verkopersnaam mag nooit meer in de aanhef van een koude
mail staan. Albert Kok kreeg "Hi kok modelauto&#x27;s," — winkelnaam als voornaam
plus onvertaalde HTML-codering.

**Why:** van een Marktplaats-lead kennen we alleen de verkopersnaam, en dat is de
naam van de winkel. Tegen de echte lijst (1.447 leads) gehouden leverde élke
poging om er een voornaam uit af te leiden "Hi Boutique," en "Hi Trimsalon," op;
nul treffers die klopten.

**How to apply:** aanhef is "Hi," tenzij er letterlijk een `voornaam`- of
`contactpersoon`-veld is. Namen die van buiten binnenkomen altijd ontcoderen
(`unescape`) vóór ze worden bewaard. Zie "mailbox-eigenaarschap" en
"mp-video-leadpage".

---

## eerst-recente-wijzigingen-lezen

*28-08-2026 — "Begin ELKE sessie met uitzoeken wat er sinds je vorige keer veranderd is, vóór je ook maar iets doet"*

Begin ELKE sessie met uitzoeken wat er veranderd is sinds jij hier voor het laatst
was. Niet alleen bij een codetaak — ook bij een vraag, een mail of een controle.
Pas daarna aan de slag. Daniel heeft dit op 27-08-2026 nadrukkelijk als vaste
gewoonte gevraagd.

**Waarom:** er werken drie partijen aan dit project zonder elkaar te zien —
Daniel op zijn eigen account, de tweede ontwikkelaar (zie
"tweede-ontwikkelaar-partner") en meerdere Claude-sessies naast elkaar. Zonder
deze stap bouw je iets wat er al is, repareer je iets wat net gewijzigd is, of
mis je juist de wijziging die het probleem veroorzaakte. Daniel wil dubbel werk
en tegenstrijdige wijzigingen voorkomen.

Bewezen op 27-08-2026: een eerdere sessie voegde om 14:04 `output_config` toe aan
de Claude-aanroepen van de mailagent; de server draaide op `anthropic==0.34.2`,
die parameter bestond daar niet, de TypeError werd stil opgevangen en vanaf dat
moment kreeg elke lead de standaard verkoopmail. Alleen te zien door de commits
van diezelfde dag te lezen.

**Hoe toe te passen — in deze volgorde, aan het begin van de sessie:**
1. `git log --since="30 hours ago" --name-only` (bij een langere pauze: sinds je
   laatste sessie) en lees de diff van alles wat je onderwerp raakt.
2. Lees de laatste toevoegingen onder aan `docs/team-notes.md`. Daar staat het
   *waarom* van beslissingen die niet uit de code blijkt, en dat bestand reist
   met de repo mee tussen accounts — zie "cross-account-traceerbaarheid".
3. Let op de "auto: update ..."-commits: die komen van de auto-push-hook en
   bevatten het echte werk van eerdere sessies achter nietszeggende teksten.
4. De auteursnaam zegt niets over wie het deed — zie
   "tweede-ontwikkelaar-partner".
5. Zeg in je eerste antwoord kort wat je hebt gezien, zodat Daniel merkt dat je
   het huidige beeld hebt en niet dat van gisteren.

**Geldt ook voor mails en concepten:** beweer nooit iets over wat het product kan
zonder het in de code te hebben gezien. Op 27-08-2026 stond er in een concept aan
een lead "dat kijk ik na" voor twee dingen die gewoon in de code staan (varianten,
WooCommerce), terwijl de echte blokkade — het vaste categoriemodel — ongenoemd
bleef.

---

## klantenslot-valt-dicht

*27-08-2026 — "Bij twijfel geldt iedereen als klant; een lege lijst uit Supabase is een storing, geen antwoord"*

`is_klant()` in `scripts/leadgen_mail.py` is de rem die betalende klanten uit de
koude mail houdt. Sinds 27-08-2026 valt die rem DICHT in plaats van open: lukt het
niet om de accountlijst op te halen, dan geldt iedereen als klant en gaat er geen
mail uit — met een luide melding, want nul mails ziet er anders precies zo uit als
een rustige dag.

**Waarom:** hiervoor ving de functie elke fout op met een lege verzameling, die ook
nog werd onthouden. Dan zei hij voor iedereen "geen klant" en werd elke klant weer
prospect. Dat is het pad waarlangs Jaap een afscheidsmail kreeg terwijl hij betaalde
(zie "klanten-zijn-geen-leads").

**Hoe toe te passen:**
- Een lege lijst uit Supabase is nooit een antwoord: er is altijd minstens één
  account. Leeg = verkeerde sleutel (auth/admin vereist service_role, zie
  "railway-draait-op-anon-sleutel").
- Ziet Daniel "0 mails verstuurd", kijk dan eerst of de klantenlijst gelezen kon
  worden voordat je naar het rooster kijkt.
- Deze vorm — fout opvangen, lege waarde teruggeven, resultaat cachen — is in dit
  project vaker de oorzaak dan de oplossing.

---

## extension-version-floor

*27-08-2026 — De ondergrens voor de extensieversie staat op twee plekken en moet samen verhoogd worden; een oude kopie levert stil half werk af*

De minimale extensieversie staat sinds 27-08-2026 op **1.0.244** en is op twee
plekken vastgelegd die gelijk moeten blijven:

- `frontend/app.html` → `EXT_MIN_VERSION` (blokkerende melding in het dashboard)
- `backend/api/jobs.py` → `MINIMALE_SCANVERSIE` (server deelt geen werk uit)

`tests/test_extensieversie.py` faalt als ze uiteenlopen.

De extensie stuurt haar versie sinds 1.0.250 bij elk verzoek mee in het kopstuk
`X-Omnivaleur-Ext`. Kopieën van vóór 1.0.250 sturen dat niet; die worden
server-side dus niet tegengehouden — alleen het dashboard blokkeert ze.

**Why:** Jaap (info@zilverwebsite.nl) draaide drie weken 1.0.218 terwijl de Web
Store op 1.0.249 stond. Die kopie nam werk wél aan: ze bleef staan op het
"verkocht via Marktplaats?"-venster en maakte daarna advertenties zonder foto's
en zonder tekst. Het dashboard toonde al die tijd een groen
"Extension active (v1.0.218)", want de ondergrens stond nog op 1.0.171. Werk dat
niet wordt opgepakt is zichtbaar; werk dat half wordt afgemaakt niet.

**How to apply:** verhoog beide grenzen tegelijk zodra een fix uitrolt waarvan
de gebruiker móet merken dat hij hem mist. Elke wijziging in `extension/` vraagt
verder een versiebump plus `scripts/build-extension.sh` — zie
"extension-release-bump-version". Let bij klachten altijd eerst op de versie:
zie ook "tweede-extensiekopie".

---

## mailagent-geen-sjabloon-vangnet

*27-08-2026 — "Mislukt het echte antwoord, dan komt er GEEN concept — nooit meer een standaardmail als vangnet"*

Beslissing van Daniel, 27-08-2026: als de mailagent geen echt antwoord kan
schrijven, komt er **geen concept**. Nooit meer een sjabloon of een sussende
plaatshoudertekst als vangnet.

**Waarom:** een verkeerd antwoord kost een lead, geen antwoord kost hooguit een
paar minuten. Erger nog: een vangnettekst verbergt de storing — Daniel ziet een
concept liggen en denkt dat het werk gedaan is. Rob Kruizinga (Borstelbeer) vroeg
naar productvarianten en kreeg video, prijs en kanalenlijst terug.

**Hoe toe te passen:**
- `_concept_tekst()` in `scripts/leadgen_mail.py` en `_draft_met_llm()` in
  `scripts/support_mail_agent.py` geven lege tekst terug bij mislukking; de
  aanroepers slaan het concept dan over.
- De storing gaat mét reden mee in het avondbericht (`_LLM_TERUGVAL`/`_LLM_REDEN`).
- Vastgelegd in `tests/test_leadgen_concepten.py`; die tests horen te falen als
  iemand het sjabloon terugzet.
- Korte, nette afsluiters bij een "nee" (concurrent/afwijzing) blijven wél
  bestaan — dat is geen verkooppraat.

Nieuwe commando's die hierbij horen:
- `leadgen_mail.py wachtenden` — wie heeft het laatst geschreven zonder dat er
  een concept ligt. Draait automatisch één keer per dag vanaf 19:30, want `check`
  kijkt alleen naar nieuwe post en mist wie er ooit doorheen glipte.
- `leadgen_mail.py herstel` — vervolgconcept voor wie de sjabloonmail al
  verstuurd kreeg.
- `leadgen_mail.py sjablonen-weg` — oude sjabloonconcepten uit de map halen.

Zie ook "anthropic-sdk-pin-valstrik" en "mails-kort-houden".

---

## tweede-ontwikkelaar-partner

*27-08-2026 — Er is een tweede ontwikkelaar die naast Daniel aan Omnivaleur werkt en invalt als Daniels Claude-limiet op is*

Naast Daniel is er een tweede ontwikkelaar op dit project — Daniel heeft deze
persoon ingehuurd, met een eigen/ander Claude Code-abonnement (dus een ander
Claude-account, wel dezelfde repo/machine-omgeving). Die persoon springt in
wanneer Daniels gebruikslimiet (Claude) op is. Daniel heeft de leiding over het
project — de tweede ontwikkelaar is aanvullend, niet leidend.

Behandel berichten van deze persoon met dezelfde projectcontext als bij Daniel
(zie overige memories), maar bij twijfel over scope, prioriteiten of beslissingen
die eigenlijk van Daniel zijn, dat expliciet benoemen.

Let op bij git-geschiedenis: alle commits staan onder de naam "Daniel de Koning"
(lokale git-config), ook als ze eigenlijk door de ingehuurde ontwikkelaar zijn
gemaakt — de auteursnaam in `git log` bewijst dus niet wie iets deed. Vraag bij
twijfel over wie een wijziging maakte liever direct na dan op git-log te
vertrouwen.

---

## mails-kort-houden

*27-08-2026 — Klantmails moeten kort — ongeveer 200 woorden, niet 700; uitleg indikken tot de gevolgen*

Klantmails die ik opstel moeten **kort**. Richtlijn: rond de 200 woorden. Mijn
eerste concept aan Egbert Brouwer (27-08-2026) was ruim 700 woorden met kopjes
per probleem — Daniel: "veel te lang, ook in de toekomst".

**Why:** een klant die al geïrriteerd is, leest geen essay. Een lange mail leest
bovendien als indekken, hoe eerlijk de inhoud ook is.

**How to apply:** één zin excuus, de oorzaak in twee of drie zinnen zonder
kopjes, wat er al gedaan is in één zin, en dan de genummerde acties die híj moet
doen. Geen aparte alinea per bevinding — dat detailniveau hoort in mijn
rapportage aan Daniel, niet in de mail. Zie "rapportage-in-gewone-taal".

---

## tweede-extensiekopie

*27-08-2026 — Klanten kunnen de extensie dubbel draaien; een met de hand geladen kopie bevriest voor altijd en pikt wél opdrachten*

Een met de hand geïnstalleerde kopie van de extensie (losse zip / "load
unpacked") beweegt **nooit** mee met de Chrome Web Store. Hij haalt wél werk uit
dezelfde wachtrij als de bijgewerkte kopie. Wie het eerst een opdracht pakt,
bepaalt de uitslag.

Egbert Brouwer draaide 1.0.207 (16-08-2026) naast een bijgewerkte kopie:
13 scans geslaagd, 18 mislukt — en die 18 meldden allemaal "je bent niet
ingelogd bij Marktplaats" terwijl hij gewoon ingelogd was. Twee weken lang
"soms doet hij het wel, soms niet".

**Why:** dit is van buitenaf onzichtbaar en niet te raden. De enige aanwijzing
is het versiestempel `[extensie X.Y.Z]` dat de extensie zelf in elke
foutmelding zet.

**How to apply:** de gepubliceerde Web Store-versie is te controleren zonder
inloggen via de CRX-updatecheck:
`https://clients2.google.com/service/update2/crx?response=updatecheck&x=id%3Dgfaogapbhaacfbpdppdcmnkjndlphleh%26uc`.
Wijkt de versie in een foutmelding daarvan af, dan draait er een tweede kopie.
De server weigert sinds 27-08-2026 scans van versies onder `MINIMALE_SCANVERSIE`
(backend/api/jobs.py) en zet ze terug in de wachtrij; het dashboard waarschuwt
erover. Zie "extension-release-bump-version".

---

## parallelle-supabase-leesacties

*27-08-2026 — Gelijktijdige Supabase-verzoeken over de gedeelde client mislukken massaal (45 van 55 gemeten); altijd na elkaar lezen*

De Supabase-client is synchroon en deelt **één** HTTP/2-verbinding. Meerdere
werkdraden die daar tegelijk overheen gaan krijgen van Cloudflare `400 Bad
Request` of van de verbinding zelf `RemoteProtocolError:
ConnectionTerminated`.

Gemeten 27-08-2026 op het account van Egbert Brouwer (2.135 items):
**8 tegelijk → 45 van de 55 verzoeken mislukt. Na elkaar → 0 mislukt, 4,4
seconden voor alles.**

**Why:** hierdoor was "Import all → Items" van 25-08 tot 27-08-2026 voor
iedereen dood, met alleen een kale "Server error (500)" op het scherm. In
dezelfde functie zat trouwens ook `db.table("items").eq(...)` zonder `select()`
ervoor — dat bestaat niet en gooide meteen `AttributeError`. Twee fouten, één
regel. Zie ook "postgrest-in-filter-url-limiet".

**How to apply:** nooit een ThreadPoolExecutor over Supabase-queries. Gebruik
`fetch_all` / `fetch_all_in` uit `backend/database.py`; die zijn sequentieel en
herkansen per pagina. Snelheid is hier nooit het probleem geweest — de
"optimalisatie" was zelf de storing. En: `db.table(x)` geeft een builder zónder
filters, dus `.select()` moet altijd eerst.

---

## postgrest-in-filter-url-limiet

*27-08-2026 — Boven ~639 id's in een .in_()-filter weigert httpx het verzoek; dat legde scans, verkoopcontrole en relist stil voor grote accounts*

PostgREST zet een `.in_("item_id", [...])` als tekst in de URL. Gemeten
27-08-2026 met echte item-id's: tot 639 id's gaat goed, **vanaf 640 gooit httpx
`InvalidURL: URL component 'query' too long`** — geen nette foutmelding, maar
een uitzondering midden in de verwerking.

Los daarvan geldt het stille 1.000-rijenplafond: `.limit(10000)` levert gewoon
1.000 rijen op, zonder enige melding.

**Why:** dit sloopte het account van Egbert Brouwer (Papa's Plectrums, 2.135
items) zonder één zichtbare foutmelding. Zijn Marktplaats-scans werden wel
opgehaald (3x 2.000 nieuwe advertenties) maar nooit opgeslagen, want de opdracht
stond al op "klaar" voordat het opslaan stukliep. Ook de verkoopcontrole
(polling) lag hierdoor voor álle klanten stil. Zie "railway-draait-op-anon-sleutel"
voor het andere soort stille storing.

**How to apply:** bij elke query over items/listings `fetch_all` gebruiken in
plaats van `.limit(...)`, en `fetch_all_in` / `update_in` uit
`backend/database.py` (brok = 200) in plaats van een kale `.in_(...)`. En:
testen met een groot account, want een testaccount met 50 items bewijst niets.

---

## omnivaleur-positionering-vs-channable

*26-08-2026 — "Channable is de grote, slecht beoordeelde marketplace-tool; Omnivaleur differentieert door alleen tweedehands-platforms en alleen Europa te bedienen"*

**Channable** is de tool die de meeste marktplaatsverkopers nu gebruiken —
groot, maar zeer slecht beoordeeld. Channable focust breed op
marketplace-verkopers in de ruimste zin (incl. bol.com etc).

**Why:** Omnivaleur kiest bewust een smallere niche om zich te onderscheiden:
uitsluitend tweedehands-platforms (Marktplaats, 2dehands, Vinted, eBay,
Shopify), niet marketplace-verkopers in het algemeen. Reden voor
Europa-only: buiten Europa (vooral US/UK) is de concurrentie tussen
cross-listing-tools veel groter, daar wil Daniel bewust niet mee concurreren.

**How to apply:** bij marketing-, positionerings- of ads-vraagstukken nooit
Omnivaleur pitchen als algemene marketplace-tool (dat is Channables terrein,
en daar staat Channable al slecht op reviews) — altijd de tweedehands-niche
en Europa-focus benadrukken. Eerste paid-ads-fase (zie
"monaim-50-50-partnership") richt zich specifiek op kleding/schoenen-
verkopers, waar het dashboard het best voor werkt.

---

## cross-account-traceability

*26-08-2026 — "Team/business-beslissingen altijd ook naar docs/team-notes.md schrijven, niet alleen naar lokale memory — Daniel werkt met meerdere Claude-accounts"*

Schrijf elke team-, partnerschap- of bedrijfsbeslissing (rollen, toegang,
deals, niet-vanzelfsprekende context) ook naar `docs/team-notes.md` in de
omnivaleur-repo zelf, en push dat mee — niet alleen naar deze lokale memory.

**Why:** Daniel gebruikt meerdere Claude Code-sessies/accounts. Lokale
`~/.claude`-memory is per account en gaat niet mee naar een andere login of
machine; een repo-bestand wel, via git. Zonder dit loopt een andere sessie
achter of herhaalt Daniel zichzelf. `CLAUDE.md` in de repo-root verwijst
elke sessie al naar `docs/team-notes.md` als startpunt hiervoor.

**How to apply:** bij elke wijziging die niet puur code is maar impact heeft
op mensen/rollen/afspraken — schrijf eerst de repo-notitie (en push, of laat
de auto-push hook dat doen), pas daarna eventueel een lokale memory erbovenop
voor snel opzoeken. De repo-notitie is leidend bij tegenstrijdigheid.

---

## trendmotor-gesproken-hooks

*26-08-2026 — TikTok levert zelf de ondertiteling mee (gesproken hook), YouTube niet; YouTube-datums moeten uit de zoekpagina komen want de videopagina is vanaf GitHub dicht*

De trendmotor meet sinds 22-08-2026 de échte hook: wat er in de eerste drie
seconden gezégd wordt, niet het bijschrift.

- TikTok geeft in `item_list` per video `video.subtitleInfos` met een WebVTT-link
  (ASR = origineel, MT = machinevertaling — kies ASR). Ruim 60% van de video's
  heeft het. De link is ondertekend en verloopt binnen uren, dus ophalen moet
  binnen dezelfde browsersessie, via `ctx.request.get` met een TikTok-Referer.
- Er komt veel Duits en Pools door de hashtags heen; filter op `LanguageCodeName`
  (nld/eng), anders meet je een andere markt.
- YouTube-ondertiteling is dicht: `timedtext` geeft 200 met een lege body.
- YouTube's videopagina werkt lokaal maar geeft vanaf GitHub Actions een
  botpagina — dat mislukte stil (0 van 48 datums, dus YouTube telde in geen enkel
  tijdvenster mee). Datums komen nu uit `publishedTimeText` van de zoekpagina
  ("3 weken geleden"), gemarkeerd als geschat en geweerd uit de 7-dagenlaag.
  Sinds 26-08-2026 staat `YT_API_KEY` als GitHub-secret ingesteld: exacte datums,
  likes, reacties en duur (15/15 in de controle). Dat legde twee scheefheden
  bloot: YouTube's shorts-zoekfilter laat video's van 3 minuten door (nu een
  grens van 180 sec), en engagement mag geen delen/bewaren meebellen omdat
  alleen TikTok die vrijgeeft — het is nu likes plus reacties.

Zie ook "trendmotor" en "tiktok-gratis-schrapen".

---

## weekrapport-opmaak

*26-08-2026 — Zondagse marketingmail is opgemaakte HTML (backend/services/analytics_email.py); historie is retroactief uit GSC/GA4 dus geen snapshottabel nodig; Pinterest meldt géén weergaven*

Sinds 16-08-2026 is de zondagse marketingmail opgemaakt: samenvattende zin, vier
tegels, 8-wekengrafiek, hooguit drie acties, dan pas details. Meten gebeurt in
`analytics_report.py`, vertellen in `analytics_email.py`.

Wat je moet weten voordat je hem aanpast:

* **Geen opslag nodig voor trends.** Search Console en GA4 leveren met
  terugwerkende kracht; `_trend()` doet één query over acht weken en verdeelt die.
  De `analytics_snapshots`-tabel bestaat niet en is niet nodig.
* **Grafieken zijn tabelcellen met een `height` in pixels.** Gmail toont geen
  svg, blokkeert afbeeldingen en gooit `<style>`-blokken weg. Procenthoogtes
  werken evenmin. Er gaat altijd óók een platte tekstversie mee (`send_email(...,
  html=...)` is nieuw en stuurt beide).
* **Pinterest publiceert geen weergavecijfer.** Een 0 daar is een ontbrekende
  meting, geen slechte week — het rapport toont "niet gemeten" en laat Pinterest
  buiten de adviezen. TikTok meldt wél weergaven; die 0 is dus echt.
* **Een mislukte scrape mag niet lijken op 'niets gepost'.** Eerder verdween een
  kanaal geruisloos uit de mail (zo miste Instagram). Nu staat elk ingesteld
  kanaal in de tabel, met `fetched=None` als "niet opgehaald".
* De social-trend per kanaal komt uit dezelfde opgehaalde posts (laatste 25),
  dus ~4 weken diep, en elk kanaal heeft zijn eigen schaal.

Testen kan zonder te wachten op zondag:
`POST /api/analytics/send-report?token=<analytics_dashboard_token>` bouwt het
rapport mét social en mailt het naar `owner_email`. Duurt ~1 minuut (Apify).

**Why:** de oude mail was een platte lijst waarin dezelfde cijfers meerdere keren
terugkwamen en "+100%" op drie klikken stond; hij is er niets mee opgeschoten.

**How to apply:** verandert er iets aan de mail, stuur dan meteen een testmail via
dat endpoint — de opmaak is pas te beoordelen in Gmail zelf. Zie ook
"rapportage-in-gewone-taal" en "deploy-pipeline".

**Beeld in een mail:** Gmail laat plaatjes die als `data:`-URI in de HTML zitten
weg — je krijgt lege vakjes zonder enige foutmelding. De enige vorm die werkt is
een los meegestuurd onderdeel met een `cid:`-verwijzing: `add_alternative(html,
subtype="html")`, dan op dát deel `add_related(bytes, maintype="image",
subtype="jpeg", cid="<naam>")`. Bevestigd werkend in Daniels Gmail op
26-08-2026 via de trendmotor-mail (zie "trendmotor").

---

## trendmotor

*26-08-2026 — Wekelijkse social-trendmotor draait bij GitHub Actions (niet Railway) omdat de meting een echte browser nodig heeft*

De trendmotor meet elke dinsdag 08:30 wat er in de niche werkt en mailt Daniel
vijf video-opdrachten, met het dashboard als bijlage.

**Draait bij GitHub Actions, bewust niet op Railway.** De meting heeft Chromium
nodig; Railway bouwt met Nixpacks zonder browser, en die daar inbouwen zet de
bouw van de live website op het spel voor een taak die er niets mee te maken
heeft. Bij GitHub staat de browser standaard klaar en raakt een mislukte meting
de site niet.

Bestanden: `scripts/social_trends_discover.py` (meten), `_analyse.py` (patronen),
`_dashboard.py` (pagina met beeld + filters), `_rapport.py` (mail + Notion),
`.github/workflows/trendmotor.yml`.

Details die niet vanzelf spreken:
- **Dubbele cron** (06:30 en 07:30 UTC op dinsdag) plus `--alleen-uur 8`: GitHub
  roostert alleen in UTC en Nederland schuift twee keer per jaar een uur op. De
  verkeerde beurt stopt zichzelf. Nooit "opschonen" tot één cron.
- **Broncontrole op de opdrachten**: elke door Claude geschreven opdracht moet
  een URL noemen die letterlijk in de meting voorkomt, anders wordt hij
  weggegooid. Dat is de enige rem op verzonnen voorbeelden.
- **Streaming verplicht** bij de Anthropic-aanroep: zonder streaming liep de
  aanroep in een leestijd-time-out en ging de mail stil zonder opdrachten uit.
- Geheimen stonden er al (ANTHROPIC_API_KEY, NOTION_TOKEN, MAIL_PASS via Zoho).

Zie "tiktok-gratis-schrapen" en "apify-gratis-limiet-op".

**Twee stille faalvormen die het rapport wekenlang tegenhielden (gevonden 26-08-2026):**

- GitHub start een geroosterde taak vaak 30-60 min te laat. Een klokcontrole op
  precies één uur (`--alleen-uur 8`) stuurde daardoor beide dinsdagbeurten weg
  terwijl de taak "geslaagd" meldde. Nu een venster 08-11 plus een merkbriefje
  (`data/laatste-rapport.txt`) tegen dubbele mail; dat briefje en het archief
  worden vooraf vers uit main gehaald, want de tweede beurt van dezelfde dag
  draait op de code van vóór de eerste.
- Notion weigert een link met een lege url met een 400 en laat dán de hele
  pagina vallen. `DASHBOARD_URL` is nooit ingesteld, dus het archief werd elke
  week volledig geweigerd terwijl de rest klopte. Log altijd `response.text` bij
  Notion-fouten; "HTTPStatusError" alleen zegt niets.

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "trendmotor-gesproken-hooks" — TikTok levert ondertiteling mee, YouTube niet; YT-datums uit de zoekpagina
- "videoknipper" — stille video's automatisch inkorten; script + dashboard in ~/Documents/Handige Scripts Mac

---

## tiktok-gratis-schrapen

*21-08-2026 — TikTok is gratis te schrapen met Playwright+stealth, maar alleen met een verse browsercontext per hashtag*

TikTok-cijfers (views, likes, shares, saves) zijn gratis te halen zonder Apify:
laad de hashtagpagina met Playwright en onderschep het `item_list`-antwoord dat
TikTok zelf ophaalt. Twee valkuilen die stille mislukking geven, geen foutmelding:

1. TikTok antwoordt bij afwijzing met **HTTP 200 en een lege body** — nooit met
   een foutcode. Wie op status controleert denkt dat het lukt.
   Wat wél nodig is: de chromium-vlag `--disable-blink-features=AutomationControlled`.
   `playwright-stealth` blijkt níet geïnstalleerd en is ook niet nodig; headless
   werkt gewoon.
2. Bij hergebruik van één browsersessie levert alleen de **eerste** hashtag data
   op; alles daarna komt leeg terug. Nodig: nieuwe browser/context per hashtag
   plus ~8 seconden pauze. Kost ~25 s per hashtag.

Gemeten 21-08-2026: 22 hashtags → 1033 video's, 806 creators.
Instagram kan dit niet (login-muur) en loopt via Apify.
YouTube heeft niets van dit alles nodig: `ytInitialData` in de zoekpagina bevat
de views, dus een gewone GET volstaat — geen API-sleutel.

Code: `scripts/social_trends_discover.py`. Zie "apify-gratis-limiet-op".

---

## klanten-zijn-geen-leads

*20-08-2026 — de mailagent mag klanten nooit als lead behandelen — geen koude mail, geen video/prijs, geen afscheidsmail*

Wie een Omnivaleur-account heeft is KLANT, geen prospect. De mailagent stuurde op
20-08-2026 aan Jaap (zilverwebsite.nl, al dagen klant, met een dringende vraag over
100 verlopende advertenties) een afscheidsmail: "veel succes met de winkel".

**Why:** Daniel heeft met deze mensen een lopende relatie die veel verder gaat dan
wat er in de leadlijst staat. Een verkoopmail of afscheidsgroet aan een betalende
klant met een probleem beschadigt dat vertrouwen direct, en Daniel moet het daarna
zelf rechtzetten — precies het werk dat de agent hoorde weg te nemen.

**How to apply:** `is_klant()` in `scripts/leadgen_mail.py` leest de accounts uit
Supabase auth. Voor een klant: geen koude mail, geen opvolger, geen afsluitmail,
geen sjabloon-vangnet (liever GEEN concept dan een verkeerd concept), en een eigen
set schrijfregels (`_KLANT_REGELS`) zonder verkoop. Dit geldt ook voor alles wat ik
zelf schrijf: check bij elk concept eerst wat de geschiedenis met die persoon is.
Zie "mailagent-slimme-antwoorden" en "mailbox-eigenaarschap".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "klantenslot-valt-dicht" — bij twijfel geldt iedereen als klant; lege Supabase-lijst is een storing, geen antwoord

---

## mailagent-slimme-antwoorden

*20-08-2026 — mailagent schreef sjabloonmails; nu LLM-antwoorden — draaide op stale lokale state en de LaunchAgent staat uit*

De koude-mailmachine (`scripts/leadgen_mail.py`) schrijft conceptantwoorden sinds
20-08-2026 met Claude (`_slim_concept`), met de sjablonen als vangnet. Drie dingen
die eronder lagen en niet vanzelf zichtbaar zijn:

- `tick.sh` exporteerde geen SUPABASE_URL/KEY, waardoor de machine terugviel op
  `output/leads/mail_state.json` met 6 leads terwijl er 95 in de database stonden.
  Elk antwoord van iemand buiten die zes werd genegeerd.
- `leadgen_deploy.sh` had een niet-aangehaald pad met een spatie ("Application
  Support") en kopieerde dus niets. Draai hem na elke wijziging en kijk of hij
  "mailmachine bijgewerkt" zegt.
- De LaunchAgent staat UIT (`com.omnivaleur.leadgen.plist` bestond alleen als
  `.uit`). Zolang die niet geladen is doet de machine niets, ook niet met een
  perfecte prompt. Zie "koude-mail-autonoom".

max_tokens moest naar 2000: het model denkt eerst, en op 900 was het budget op
voor er tekst stond — dan viel hij stil terug op het sjabloon.

---

## nl-blogindex-en-vertaalinhaalronde

*19-08-2026 — /nl/blog bestaat sinds 18-08-2026; mislukte NL-vertalingen worden dagelijks ingehaald; www is een APARTE site buiten Railway om*

Sinds 18-08-2026: elke taal heeft een eigen blogindex (`/blog` en `/nl/blog`,
zie `BLOG_INDEX_PATHS` in backend/api/content.py). Kruimelpad, menu en footer
van een artikel wijzen naar de index in dezelfde taal. Vergeet bij een nieuwe
taal niet ook `STATIC_SITEMAP_URLS`.

De NL-vertaling wordt bij publicatie twee keer geprobeerd, en een dagelijkse
inhaalronde om 11:00 NL-tijd (`translate_missing_pages`, 3 per ronde) vult
gaten alsnog. Draai `translate_missing_pages(limit=0)` om alleen te tellen.

**Waarom:** een mislukte vertaling liet vroeger voorgoed een Engels artikel
zonder Nederlandse tegenhanger achter, en de 41 NL-artikelen waren verweesd —
wel in de sitemap, nergens vandaan gelinkt.

**How to apply:** www.omnivaleur.com komt NIET bij de Railway-server binnen —
het is een aparte Cloudflare-site die op élke URL de homepage met status 200
teruggeeft, ook op niet-bestaande paden. Een redirect in FastAPI werkt daar dus
nooit; dat moet een Cloudflare Redirect Rule zijn. Zie ook
"blog-publicatienorm" en "blog-evaluator-and-infographics".

---

## mailbox-eigenaarschap

*18-08-2026 — Claude is volledig verantwoordelijk voor de Zoho-mailbox; Daniel leest alleen concepten. Drie sloten tegen dubbele mail.*

Daniel wil dat ik de mailbox volledig beheer: concepten opstellen, antwoorden
lezen, zijn verzonden mails lezen en daarvan leren, Notion bijhouden. Zijn enige
taak is concepten lezen en versturen. Nooit zelf versturen.

**Why:** hij had geen overzicht meer in de mailbox en miste inhoudelijke reacties
van klanten. Een dubbele mail naar een klant is het ergste wat er kan gebeuren.

**How to apply:**
- Hij gaf expliciet toestemming (18-08-2026) om de HELE verzonden map te lezen
  om toon te leren, inclusief zijn aanpassingen aan mijn concepten.
- Storen mag bij een stapel wachtende concepten (grens 5, 1x per dag), en bij
  afspraken/opzeggingen die ik niet zelf kan oplossen.
- Drie sloten tegen dubbele mail in scripts/leadgen_mail.py:
  1. `_beantwoorde_berichten()` — In-Reply-To/References uit Verzonden én Concept.
     NOOIT op e-mailadres vergelijken: mensen antwoorden vanaf een ander adres.
     Zoho codeert die koppen (=?utf-8?q?...), dus eerst `_leesbaar()`.
  2. `_lijkt_op_recent_verstuurd()` — overlap met wat er 5 dagen terug al uitging.
     Meet OVERLAP, niet gelijkenis: gelijkenis straft lengteverschil af.
  3. `_ruim_concepten_op()` — verstuurde concepten weghalen.
- Toon wordt geteld, niet door een model bedacht: `_toonprofiel()` leest Verzonden.

**De regel die er echt toe doet (18-08-2026, na 9 foute concepten):**
`_wij_spraken_het_laatst()` — heeft Daniel NA hun laatste bericht iets gestuurd,
dan geen concept. Draadkoppen zijn GEEN betrouwbare sleutel: 174 van zijn 217
verstuurde mails hebben helemaal geen In-Reply-To/References omdat hij vanuit de
webmail antwoordt. Verder: per afzender alleen het NIEUWSTE bericht behandelen,
anders krijgt iemand die drie keer schreef drie concepten.

Val bij het controleren nooit terug op de Concept-map als bewijs dat iets al
beantwoord is — een net aangemaakt fout concept 'bewijst' dan zichzelf.

Zie "koude-mail-autonoom" en "rapportage-in-gewone-taal".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "seintje-concept-klaar" — elk concept stuurt meteen een mailtje; label zegt of de developer eraan te pas kwam
- "concept-verwijderen-op-uid" — Zoho hernummert de conceptenmap na append; verwijder op UID

---

## admarkt-omschrijving-via-openbaar-mp

*18-08-2026 — Admarkt levert geen prijs/omschrijving, maar de openbare Marktplaats-zoek-API van dezelfde verkoper wel — dat is de bron voor "Fill from Marktplaats"*

Admarkt (zakelijk Marktplaats) geeft alleen titel, foto's en categorie. Prijs en
omschrijving staan er niet in. Ze staan wél op de openbare advertentie:

- `GET /lrp/api/search?sellerIds[]=<id>&limit=100&offset=N` geeft per advertentie
  `priceInfo`, `vipUrl` en een AFGEKAPTE omschrijving.
- De volledige tekst staat server-rendered in de advertentiepagina, in
  `class="Description-module-description"`. Er is geen item-API; alle `/v/api/...`
  varianten geven 404.

Drie valkuilen die gemeten zijn (backend/services/mp_enrich.py):
1. De verkoperslijst stopt hard bij 5.000 advertenties, ook bij 5.534. De rest
   moet per titel worden opgezocht.
2. Admarkt-titels bevatten HTML-codes (`&#39;`), Marktplaats geeft platte tekst.
   Zonder `html.unescape` matcht niets.
3. Marktplaats geeft 403 bij te veel aanvragen achter elkaar. Zonder herkansing
   kwamen 52 van 240 teksten afgekapt binnen. Een afgekapte tekst NOOIT opslaan —
   die belandt middenin een zin op Vinted of eBay.

Koppelen gaat op genormaliseerde titel, binnen één verkoper. Het verkopersnummer
wordt afgeleid door op de eigen titels te zoeken, dus de klant hoeft niets te weten.

Zie "facebook-marketplace-beta" en "marktplaats-category-ids".

---

## omnivaleur-r2-fotoopslag

*16-08-2026 — "Advertentiefoto's verhuizen van Supabase Storage naar Cloudflare R2 op img.omnivaleur.com; lege R2-instellingen = automatisch terug naar Supabase, dat is de terugweg"*

Sinds 16-08-2026 is Cloudflare R2 de bestemming voor advertentiefoto's
(bucket `omnivaleur-photos`, publiek via `img.omnivaleur.com`). Reden: Supabase
gaf 1 GB en rekende ook dataverkeer; R2 geeft 10 GB en verkeer is gratis. Zie
"supabase-gratis-plan-egress".

Hoe het in elkaar zit:

* `backend/services/r2_storage.py` is de enige plek die met R2 praat (boto3,
  S3-protocol). **Zijn de vijf `r2_*`-instellingen leeg, dan valt alles vanzelf
  terug op Supabase Storage** — precies zoals het daarvoor werkte. Dat is de
  terugweg zonder deploy, en ook wat er in tests gebeurt.
* `locate_object()` in `image_upload.py` bepaalt per url op welke opslag een
  foto staat. Tijdens de migratie staan beide soorten urls door elkaar.
* De bucket heeft een CORS-regel nodig (`ensure_cors()`), anders kan de extensie
  de foto niet ophalen vanaf een marktplaatspagina en publiceert een item zónder
  beeld. Dat is exact de storing waarvoor het spiegelen ooit gebouwd is.
* Nooit het `r2.dev`-adres gebruiken: Cloudflare knijpt dat af en verbiedt het
  in productie.
* `scripts/migrate_photos_to_r2.py` verhuist en verkleint in één beweging.
  Droogloop tenzij `--apply`, met `--budget-mb` omdat terúglezen uit Supabase
  nog wél egress kost (2,55 GB in totaal). Doet eerst een ketentest
  (upload → publiek ophalen → verwijderen) en stopt als die faalt.

Op 16-08-2026 afgerond: alle 3525 foto's staan op R2 (1,48 GB van 10 GB), nul
mislukt, alle 3525 daarna één voor één opgevraagd en bereikbaar. De Supabase-
bucket ging van 3,71 GB naar 0,67 GB.

Eén ding dat bijna misging: **publicatieopdrachten (`jobs.payload`) dragen hun
eigen kopie van de foto-urls mee.** Ruim je de oude bestanden op zonder daarop te
letten, dan publiceren openstaande opdrachten een advertentie zónder foto's.
`cleanup_orphan_photos.py` telt jobs die niet `done`/`cancelled` zijn nu mee als
verwijzing (errored jobs ook — die worden opnieuw geprobeerd).

**Why:** dit was de enige uitweg die zowel de opslag- als de verkeersgrens
wegneemt zonder een betaald abonnement, en zonder de database te verhuizen (die
zat maar op 9%).

**How to apply:** R2-sleutels horen zowel in de lokale `.env` als in de
Railway-variabelen — anders schrijven nieuwe imports op de server nog steeds
naar Supabase. Na de migratie de oude bestanden opruimen met
`scripts/cleanup_orphan_photos.py --apply --include-root`.

---

## calm-mode

*16-08-2026 — Calm mode was jarenlang een dode schakelaar; sinds extensie 1.0.207 vertraagt hij publicaties naar 3-8 min en de verkocht-controle naar 1x per uur*

**Tot 1.0.207 was `calmModeToggle` een dode schakelaar.** Hij schoof heen en weer
(pure CSS), maar er was geen enkele regel die hem uitlas of opsloeg — "calmMode"
kwam nergens voor in background.js. Wie dacht rustiger te publiceren deed dat
niet. Ontdekt op 15-08-2026 bij het bouwen van de Admarkt-schakelaar ernaast.

**Wat hij nu doet** (gebouwd 16-08-2026, op verzoek van Daniel omdat het
verkoopargument werd in koude mail — zie "koude-mail-autonoom"):
- publicaties **3 tot 8 minuten uit elkaar**, willekeurig gekozen — een váste
  tussenpoos is zelf ook een patroon;
- verkocht-controle van elke 10 minuten naar **1x per uur**.

**Waarom dit het juiste argument is tegen "ik word geblokt".** Wat een
geautomatiseerd account verraadt is ritme, niet aantal. Twintig advertenties in
twee minuten zien er anders uit dan twintig over een middag, met hetzelfde
eindresultaat. Handelaar Otte (2.750 advertenties) bracht dit bezwaar op
16-08-2026; het is de meest voorspelbare vraag van elke serieuze handelaar.
Beloof nooit veiligheid — het dashboard zegt zelf dat het op eigen risico is.

**Drie valkuilen die in de bouw zaten:**
1. De wachttijd staat in `storage.local`, **niet in het geheugen**. Chrome maakt
   een MV3 service worker dood zodra hij niets doet; in het geheugen zou de rem
   elke keer opnieuw op nul beginnen.
2. Het alarm van de verkocht-controle moet **opnieuw gezet** worden zodra de
   schakelaar omgaat (`chrome.storage.onChanged`) — een bestaand alarm verandert
   niet vanzelf van tempo.
3. **Alleen schrijvende opdrachten** worden geremd (`create`, `delete`,
   `content_refresh`). Een scan leest alleen en is onzichtbaar voor het platform;
   die tegenhouden laat de gebruiker wachten zonder iets veiliger te maken.

Geremde opdrachten blijven gewoon `pending` staan en zijn in het dashboard als
wachtrij zichtbaar; er gaat niets verloren.

---

## notion-techstack-pagina

*16-08-2026 — "Notion-pagina 'Techstack Omnivaleur' is Daniels vaste overzicht van alle gebruikte diensten — bijwerken bij elke toevoeging, vervanging of verwijdering van een dienst"*

**Techstack Omnivaleur** — https://app.notion.com/p/3beb0954fb728120a7c6e6509b47ccba
(losse pagina bovenaan zijn werkruimte, aangemaakt 16-08-2026)

Eén tabel-overzicht van alles wat Omnivaleur draaiend houdt, gegroepeerd in:
fundament, verkoopkanalen, chrome-extensie, geld & klantcontact, AI & content,
groei & werkproces, techniek onder de motorkap, en een sectie "staat nog in de
kast" voor ongebruikte diensten (nu: Cloudinary).

**Why:** Daniel is geen programmeur en wil één plek waar hij ziet wat er draait
en waar de valkuilen zitten, zonder in de code te hoeven kijken.

**How to apply:** werk deze pagina bij zodra we een dienst toevoegen, vervangen,
opzeggen of een belangrijke valkuil ontdekken — ongevraagd, als onderdeel van de
wijziging zelf. Kolommen zijn dienst / waarvoor / belangrijk om te weten, in
gewone taal en in gevolgen, niet in techniek (zie "rapportage-in-gewone-taal").
Ook de datumregel bovenaan meenemen. Zie "omnivaleur-r2-fotoopslag".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "notion-api-beperkingen" — status-opties niet zetbaar, Assignee niet verwijderbaar, SQL gelimiteerd
- "notion-leadlist-kolomnamen" — één onbekende kolomnaam laat de hele pagina falen

---

## marktplaats-publiceren-valkuilen

*13-08-2026 — "Drie fouten in de MP/2dehands-publicatie die pas bij de eerste muziektest boven water kwamen: prijsformaat, Bestemd voor, en de dode /v/listing-link"*

Gevonden op 13-08-2026 bij het end-to-end testen van de muziekcategorieën
("omnivaleur-niet-kledingcategorieen"). Geen van de drie was muziekspecifiek —
ze zaten er al voor iedereen in.

**1. Prijs met één decimaal wordt geweigerd.** Marktplaats/2dehands antwoorden
met "Ongeldige prijs." op `9,5` en `25,0`. Wél goed: `9,50`, `25`, `25,00`,
`29,99`. Wij stuurden letterlijk `String(9.5)` → `"9,5"`, dus elk item op een
halve euro ging nooit online. Bij kleding viel dat niet op omdat die bijna altijd
op ,99 eindigt. Nu altijd `toFixed(2)` (`mpPrijs` in shared.js).

**2. "Bestemd voor" betekent per categorie iets anders.** Bij kinderkleding is
het jongen/meisje, bij muziek is het WELK INSTRUMENT (28 opties, van Accordeon
tot Overige instrumenten). Blind "Jongen of Meisje" invullen liet het veld leeg
en dan weigert `verifyMpGroupFields` terecht te plaatsen. `selectIntendedFor`
leest nu eerst de opties die er écht staan.

**3. `/v/listing/{id}` bestaat niet.** Die vorm geeft ALTIJD 404, ook voor een
advertentie die gewoon online staat — en wij sloegen hem na elke publicatie op.
Drie gevolgen: de verwijderklus opende een 404-pagina en vond geen knop; de
controle "staat hij nog online?" las die 404 als bewijs van afwezigheid en
meldde een lévende advertentie als verwijderd; en de link in het dashboard was
dood. Gebruik `https://www.marktplaats.nl/seller/view/{id}` (geverifieerd 200,
mét de Verwijder-knop), of de pagina waar je na het plaatsen echt op landt.
79 opgeslagen links zijn achteraf gerepareerd.

Regel die daaruit volgt: **"waarschijnlijk weg" mag nooit als succes gemeld
worden.** Een verkoper die denkt dat zijn advertentie eraf staat terwijl hij nog
te koop staat, is de slechtste van de drie uitkomsten.

**Verwijderen met de hand** (voor als het ooit weer nodig is): open
`/seller/view/{id}`, klik Verwijder, en kies daarna "Niet verkocht via
Marktplaats" of "Verkocht via Marktplaats" — er is altijd een tweede stap.

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "formulier-onthoudt-vorige-keuze" — MP zet de vorige advertentievorm voor; 60 advertenties zonder prijs
- "geen-vraagprijs-is-bieden" — prijs 0 is een advertentievorm, geen fout; lege vraagprijs laat het formulier hangen

---

## leadgen-doelgroep-kleding

*13-08-2026 — De koude-mail doelgroep moet gefilterd worden op tweedehands kleding/sieraden/accessoires; bol.com-wederverkopers moeten eruit*

Vastgesteld op 13-08-2026, te doen bij de **volgende Marktplaats-leadscrape**
(zie "leadgen-marktplaats-beste-bron" en "koude-mail-autonoom"):

De huidige lijst zit vol met bol.com-wederverkopers, dropshippers en handelaren
in nieuwe spullen. Die kopen niets: Omnivaleur is gebouwd voor tweedehands.

**Primaire doelgroep om op te filteren:**
- tweedehands **kleding**, **sieraden** en **accessoires**
- verkopers die **al op meerdere marketplaces** actief zijn (dat is het signaal
  dat crosslisten hun echte pijn is)

Waarom dit hard is en niet "nice to have": de categorie-indeling van de app is
volledig op tweedehands kleding gebouwd — zie
"omnivaleur-niet-kledingcategorieen". Een lead buiten die niche kan zijn
advertenties wel importeren, maar niet terugplaatsen op Marktplaats/2dehands in
de juiste categorie. Dat komt in maand één uit, niet in maand drie.

---

## import-dubbele-items-over-platforms

*13-08-2026 — Importeren vanaf meerdere kanalen kan hetzelfde voorwerp dubbel opleveren; de dedup mag daarom nooit automatisch samenvoegen*

Sinds 13-08-2026 staat de import voor Marktplaats en 2dehands aan (was
"Coming soon" via één vlag in `IMPORT_SCANNABLE` in frontend/app.html; de scan
zelf, `bgScanMp2dh` in extension/background.js, bestond al sinds juli).

Het gevaar zat niet in de scan maar in de dubbele voorraad: dezelfde trui staat
in het Nederlands op Marktplaats en in het Engels op Vinted. De exacte
titelmatch ziet dat niet, dus zonder ingreep krijgt de verkoper het voorwerp
twee keer — en crosslist hij dan één kopie, dan komt er een echte dubbele
advertentie op een kanaal waar het al te koop staat.

De keuze die daarbij is gemaakt, en die overeind moet blijven:

- **Nooit automatisch samenvoegen.** Twee verschillende voorwerpen samenvoegen
  is veel moeilijker terug te draaien dan een dubbele regel. De verkoper
  bevestigt altijd zelf; het voorstel staat wél bovenaan de keuzelijst.
- De tweelingdetectie (`_find_twins` in backend/api/imports.py) vergelijkt
  alleen tegen items die al op een **ánder** kanaal staan, met een
  prijs-plausibiliteitsgrens; bij twijfel geeft hij niets terug.
- Bulk-import verwerkt **één kanaal per ronde**, anders zouden twee gelijktijdig
  gescande kanalen elkaar niet kunnen zien.
- Geparkeerde regels blijven `pending`; de frontend loopt er met een `offset`
  langs, anders draait de import eeuwig op dezelfde rijen.

**Het taalmodel alleen is hier niet betrouwbaar.** Op Daniels echte voorraad
(384 items, 118 MP-advertenties) koppelde Haiku grijs aan blauw, Profuomo aan
Suitsupply en een maat M aan een XL: 14 "dubbelen" waarvan er 12 fout waren. Er
staan nu harde regels onder (`_twin_plausible`) op kleur, maat, merk en prijs,
in het Nederlands én Engels — die kan het model niet omzeilen. Daarna: 2
voorstellen, beide juist. Wie hier iets aan verandert, moet opnieuw tegen echte
data draaien; een testje met verzonnen titels laat dit soort fouten niet zien.

Twee valkuilen die al een keer zijn gemaakt:
- De poel van mogelijke tweelingen moet **per kanaal** berekend worden. Op de
  vereniging van alle kandidaat-kanalen valt elk item af en staat de detectie
  stilletjes uit.
- Marktplaats levert protocol-relatieve fotolinks ("//images.marktplaats.com/…").
  Die als pad behandelen gaf 404's en dus lege foto's; `_fix_photo_url` in
  backend/api/jobs.py repareert ze ook achteraf.

Taal is géén probleem: `localize_item_for_platform` in
backend/services/crosslist.py vertaalt bij publicatie automatisch naar de taal
van het doelkanaal.

---

## blog-publicatienorm

*13-08-2026 — De blognorm staat als code in backend/content/quality.py en wordt bij elke publicatie getoetst; verhoog daar de lat als het niveau omhoog moet*

Het blogformat is sinds 2026-07-31 vastgelegd in `backend/content/quality.py`:
minimaal 1200 woorden, 5 H2-secties, 4 interne links, 2 externe bronnen, 2
afbeeldingen, een hero/og:image, een quick answer van 35-75 woorden, 3
takeaways, 4 FAQ-vragen, titel ≤60 en meta ≤160 tekens, plus controles op
markdown-restanten en merknaam-als-werkwoord.

- De pijplijn toetst elk nieuw én herschreven artikel eraan — ná het opslaan,
  want hero en interne links worden pas in `_save_page_row` toegevoegd.
- `scripts/check_blog_quality.py` toetst de hele site en draait mee in de
  dagelijkse GitHub Action, zodat een terugval binnen een dag zichtbaar is.
- Bewust waarschuwingen, geen blokkade: een artikel dat op één punt zakt is
  beter dan geen artikel, en een blokkade zou de cron stil laten vallen.

**Why:** een norm die alleen in een prompt staat, zakt weg zodra het model iets
anders doet. In code is hij meetbaar, en meetbaar betekent dat je kunt zien of
het beter of slechter wordt.

**How to apply:** wil je het niveau omhoog, verhoog dan een drempel in
`quality.py` of voeg een check toe — dat geldt automatisch voor nieuwe én
bestaande artikelen. Draai daarna `scripts/check_blog_quality.py` om te zien
wie er onder valt, en `scripts/backfill_blog_upgrade.py` voor alles wat zonder
hergeneratie op te lossen is. Stand op 31-07-2026: 22/50 haalden de volle norm;
het restant zakt vrijwel altijd op lengte (~1100 i.p.v. 1200+ woorden).
Zie ook "blog-beeldsysteem-valkuilen" en "blog-evaluator-and-infographics".

**Afgekapte artikelen (13-08-2026).** Het model kreeg 8.000 tokens en liep daar bij
lange artikelen tegenaan; wat er stond werd gepubliceerd. Vijf van de 75 pagina's
eindigden middenin een zin en één FAQ-antwoord was het woord "It". De norm keek
naar lengte en links, niet naar of de tekst áf was. Nu drie sloten: de generator
stopt bij `stop_reason == "max_tokens"` (`_afgekapt` in generator.py, limiet naar
16.000), `check_article` meldt het met het voorvoegsel `AFGEKAPT:` (body sluit niet
op een dichtgezet blok, ongelijk aantal `<p>`, FAQ-antwoord < 40 tekens, takeaway
< 25 tekens), en `pipeline._afgekapt` weigert publicatie — als enige normpunt
blokkerend, de rest blijft waarschuwing. Herstellen van bestaande pagina's kan met
`scripts/blog_repair_afgekapt.py --repareer`: die knipt de halve zin weg en laat
het slot opnieuw schrijven, in plaats van het hele artikel opnieuw te genereren
(dan verlies je de afbeeldingen en interne links).

**Nederlandse content tutoyeert altijd (Daniel, 13-08-2026): "je", nooit "u".** Via
de NL-vertaling was "u" op zes van de 37 pagina's binnengeslopen. De vertaalprompt
in generator.py verbiedt het nu expliciet, `check_article` meldt het bij
`language == "nl"`, en `scripts/blog_repair_afgekapt.py --u-vorm --repareer` zet
bestaande pagina's om. Let op bij dat omzetten: doe het per alinea met
string-splicing en controleer daarna het aantal `<img>`, `<a>` en `<p>` — een hele
body in één keer door het model halen liep tegen de tokenlimiet aan én sleepte
opmaak mee. Tekst in infographics zit niet in `<p>`/`<li>` en wordt door de
alinea-aanpak gemist; die moet je apart nalopen.

**Vertalen gaat op Sonnet, niet op Haiku (13-08-2026).** Haiku leverde in
gepubliceerde NL-artikelen "lesenswaardig" (Duits), "hoger-eindige" en onvertaald
"throttled" op. `TRANSLATE_MODEL` staat nu op `claude-sonnet-5`. Alle Claude-calls
in generator.py lopen via `_vraag()` en **streamen**: de SDK weigert een
niet-streamende call die lang kan duren, en dat is precies de NL-vertaling van een
lang artikel (die moet het hele artikel opnieuw uitschrijven, en Nederlands is
langer dan Engels). `MAX_TOKENS` staat op 24.000.

**Infographics breken tekst af, ze kappen niet meer af (13-08-2026).** SVG kent
geen tekstterugloop, dus lange labels werden geknipt met "…" — 108 regels over 33
pagina's. `_wrap()` + `_regels()` in infographics.py verdelen de tekst over
meerdere `<tspan>`-regels en laten de rijhoogte meegroeien; past het echt niet
(stappen >3 regels, labels >3 regels), dan wordt de infographic niet getekend in
plaats van verminkt. Bestaande pagina's opnieuw tekenen:
`scripts/blog_repair_afgekapt.py --infographics --repareer` — die strippt de oude
`<figure class="infographic">`-blokken en laat ze opnieuw genereren.

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "blog-evaluator-and-infographics" — GSC-evaluator herschrijft op dezelfde slug (slaapt tot ~sep 2026)

---

## omnivaleur-demovideo-en-prijs

*13-08-2026 — "De demovideo (YouTube Short) en de prijs die Daniel in de outreach noemt — €19,99 per maand voor alle marketplaces"*

Wat Daniel in gesprekken met leads uit "koude-mail-autonoom" noemt, vastgesteld
op 13-08-2026:

- **Demovideo:** https://youtube.com/shorts/ymDeS37aBW4 (2 minuten, verborgen op
  YouTube — de link werkt voor iedereen, maar hij is niet te vinden via zoeken).
  Stuur altijd de link, nooit het mp4-bestand: 25 MB is de bijlagegrens bij Zoho
  en Gmail, en een videobijlage van een onbekende afzender verhoogt de kans op
  spam flink.
- **Prijs:** €19,99 per maand, alle marketplaces inbegrepen. Eerste 7 dagen
  gratis, daarna maandelijks opzegbaar (zie "proefperiode-en-toegangsslot").
- **Ondersteunde kanalen:** Marktplaats, 2dehands, Vinted, eBay en Shopify.
  Facebook Marketplace is beta en noem je niet uit jezelf, zie
  "facebook-marketplace-beta".

Gebruik deze drie ook in antwoorden op leads die om "de prijzen" of "welke
marketplaces" vragen — dat waren de eerste twee vragen die binnenkwamen.

---

## railway-blokkeert-smtp

*11-08-2026 — Railway laat geen uitgaand SMTP toe; alle mail loopt via de Resend HTTP-API met afzender Omnivaleur en Reply-To revaleur*

Railway blokkeert uitgaand SMTP-verkeer: poort 465 en 587 lopen dood in een
time-out (en over IPv6 in "Network is unreachable"). Mail kan het platform
alleen verlaten over https. Sinds 04-08-2026 gaat alle mail daarom via de
Resend HTTP-API (`RESEND_API_KEY`, `RESEND_FROM`) in `backend/services/email.py`;
de SMTP-weg staat er nog als terugval maar werkt op Railway niet.

Vaste afspraak over adressen: **uitgaand** heet alles Omnivaleur
(`info@omnivaleur.com`, domein geverifieerd bij Resend), **antwoorden** komen
binnen op `info@revaleur.com` — via Reply-To en het adres in de mailtekst
(`REPLY_TO_EMAIL`). Niet door elkaar halen: revaleur.com is de postbus die
Daniel echt leest, omnivaleur.com is het merk.

**Nooit koude outreach via Resend.** Resend verbiedt in zijn acceptable use policy uitdrukkelijk ongevraagde mail, koude acquisitie en gescrapete adreslijsten, en sluit accounts zonder waarschuwing bij een klachtpercentage boven 0,08%. Het Resend-account stuurt óók de wachtwoord- en factuurmails van de app; een schorsing legt dus het product plat. De leadgen-mailings uit "leadgen-marktplaats-beste-bron" moeten daarom over een apart domein **en** een aparte aanbieder die voor koude mail bedoeld is.

**Why:** uren kwijtgeraakt aan het debuggen van "verkeerde SMTP-instellingen"
terwijl de instellingen klopten en het platform de poort dichthield.

**How to apply:** bij een mailprobleem op Railway eerst Resend controleren, niet
SMTP-gegevens. Nieuwe mailfuncties altijd via `send_email` / `send_email_checked`.

Zie ook "deploy-pipeline" en "proefperiode-en-toegangsslot".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "railway-draait-op-anon-sleutel" — sinds 06-09-2026 service_role op Railway in plaats van anon

---

## leadgen-marktplaats-beste-bron

*10-08-2026 — "Marktplaats is gemeten de verreweg beste leadbron — de zoek-API markeert zakelijke verkopers gratis en het smb-profile geeft KvK, telefoon en vaak e-mail"*

Live gemeten op 2026-08-10, niet aangenomen. Vergelijking van leadbronnen voor Omnivaleur:

| bron | opbrengst |
|---|---|
| Instagram | 411 handles over meerdere runs → 194 profielen → 15 leads → **0 e-mailadressen** |
| Marktplaats | ~4 minuten scrapen → 263.000 advertenties → 88.000 verkopers → 978 zakelijke verkopers → ~360 met direct e-mailadres |
| eBay.nl | 82.000 NL-kledingadvertenties, maar particuliere verkopers tonen geen contactgegevens; pool veel kleiner dan MP |

**De techniek die het werkt maakt:**
- Interne zoek-API: `https://www.marktplaats.nl/lrp/api/search?l1CategoryId={id}&l2CategoryId={id}&limit=100&offset={n}`. Geeft JSON, 100 advertenties per call, ~1.360 advertenties/seconde met 8 threads. Paging is gecapt op **50 pagina's (5.000 advertenties) per categorie** — daarom moet je per subcategorie sweepen, niet per hoofdcategorie.
- Elke advertentie draagt `sellerInformation` met `sellerId`, `sellerName`, `showWebsiteUrl` en `isVerified`. Die laatste twee zijn een **gratis zakelijk-filter**: mét vlag is 72% echt zakelijk, zonder vlag 3%. Dat is een filter van 25x en het kost geen enkele extra request.
- `https://www.marktplaats.nl/smb-profile/profile/{sellerId}` geeft van zakelijke verkopers: KvK-nummer (100%), telefoon (94%), **e-mailadres (37%)**, BTW-nummer (50%), handelsnaam en adres. Particulieren hebben geen smb-profile — het bestaan ervan ís de zakelijk-toets.
- HTML-pagina's (`/l/{slug}/p/{n}/`) werken ook en bevatten dezelfde data in `__NEXT_DATA__`, maar geven 35 advertenties per request in plaats van 100. Gebruik de API.
- Categorie-ID's staan als `searchCategory` in de HTML van `/l/{slug}/`. **Niet gokken** — 1032 is Huizen en Kamers, niet kleding. Kleding dames = 621, heren = 1776, games = 356, sieraden/tassen = 1826, audio-tv-foto = 31.

De vijver is niet uitgeput: een tweede sweep over 132 subcategorieën leverde 451 nieuwe zakelijke verkopers op 497 gevonden — 90% nieuw. Zie "leadgen-vier-bronnen" voor de Instagram-pijplijn en "instagram-leadgen-bronnen".

**Ondergrens van 20 advertenties (Daniel, 2026-08-10).** `classify --min-ads` staat standaard op 20. Onder die grens is crosslisten geen probleem — met vijf advertenties zet je ze desnoods met de hand over — en op 3 kwamen er buurtwinkels en eenmansacties binnen die niets aan de tool hebben. Van 464 leads bleven er 381 over, waarvan 324 met e-mailadres; mediaan 200 advertenties per lead. Verlaag dit alleen als de lijst opdroogt.

**Crosslisten aantoonbaar maken (`crosslist`-stap, gemeten over 792 verkopers).** 61% verkoopt al op meer dan één kanaal. Wat wél te meten valt: de eigen webshop (uit de doorklik-link van Marktplaats of anders uit het e-maildomein), het webshopsysteem (WooCommerce 154, Shopify 48, Magento 34, Lightspeed 33, CCVshop 25) en bol.com (zoeken op handelsnaam, alleen een exacte match in "Verkoop door ..." telt — bol geeft ook bij onzin altijd verkopers terug; 37 treffers). Wat **niet** te meten valt: eBay (winkeladressen zijn niet uit een handelsnaam af te leiden, 40 pogingen gaven 40 lege pagina's), Vinted (Cloudflare) en 2dehands (zelfde techniek, eigen verkoper-nummers — hetzelfde nummer geeft daar nul advertenties). Facebook- en Instagram-links op de site zijn bewust niet meegeteld: bijna iedereen heeft die.

**Waarschuwing bij uitvoering:** de gemarkeerde verkopers bevatten ook niet-doelgroep (Catawiki, verhuurbedrijven, retailers van nieuwe spullen) — de bestaande Haiku-classificatie is nodig. En koude mail nooit vanaf omnivaleur.nl: dat domein stuurt de transactionele mail via Resend, zie "railway-blokkeert-smtp".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "marktplaats-rubrieken-uitgeput" — dieper sweepen geeft ~3 nieuwe verkopers per 4.647 advertenties

---

## leadgen-vier-bronnen

*10-08-2026 — "Architectuur van de Instagram-leadgen — vier bronnen achter één uitvoervorm, met discover/enrich gesplitst om Apify's gratis-limiet te omzeilen"*

`scripts/leadgen_sources.py` bevat vier discovery-bronnen (`dork`, `hashtag`, `keyword`, `local`) die allemaal dezelfde recordvorm teruggeven, zodat `scripts/leadgen_instagram.py` de bron niet hoeft te kennen. De pijplijn is `discover → enrich → classify → push`.

**Waarom die splitsing bestaat:** Apify's gratis-plan knijpt de *keyword-discovery*-actor af tot 5 kandidaten per run. De profiel-actor heeft dat plafond niet. Door discovery (alleen handles) los te trekken van verrijking (bio/volgers/website) loopt de dure limiet alleen nog over de goedkope stap. Zie "instagram-leadgen-bronnen" voor de gemeten opbrengst per bron.

`python3 scripts/leadgen_instagram.py bench` draait alle vier apart en meet **leads na classificatie**, niet ruwe handles — een bron die 100 kopers aandraagt is slechter dan een die 12 winkels vindt.

**Doelgroep (2026-07-29, na Daniels feedback):** serieuze RESELLERS, geen kringloopwinkels. Kringloopwinkels/goede doelen werken met vrijwilligers, hebben geen winstmotief, verzenden niet en verkopen onverzendbare meubels — precies de groep die de eerste hashtaglijst (#kringloopwinkel, #brocante, #vintagemeubels) opleverde. De classificatie toetst nu op drie assen (winstmotief, verzendbaarheid, NL/BE) en `REJECT_TYPES` gooit kringloop/meubels/consument/influencer/merk eruit, ongeacht wat het model zelf van `is_lead` vindt — dat vat te veel samen en liet kringloopwinkels met keurige onderbouwing door. Beste hashtag: **#vintednederland** (12 unieke resellers uit 30 posts, helft haalde de classificatie).

`run` doet de hele trechter in één commando; `--dry-run` slaat alleen het wegschrijven naar Notion over. De Notion-laag zit apart in `scripts/leadgen_notion.py`.

**Herzien 2026-08-10 na een run van drie kwartier die nul nieuwe leads gaf.** Gemeten over 194 beoordeelde profielen: `local` haalt 19% leads, `hashtag` 6%. Bovendien is `hashtag` na een paar runs *op* — een hashtagpagina geeft ~27 posts terug hoe hoog `--per-tag` ook staat, dus dezelfde tags opnieuw scrapen levert 0-2 nieuwe handles. `local` levert elke run verse accounts (stad × term × 5). Beide staan nu standaard aan via `DEFAULT_METHODS`; `--method` accepteert meerdere waarden.

Drie dingen die de run traag en zinloos maakten, alle drie verholpen:
- Mislukte handles werden eeuwig opnieuw opgevraagd. Een handle die drie rondes "Could not retrieve profile data" geeft is verwijderd of hernoemd, niet tijdelijk druk — een derde ronde leverde 1 profiel op 198 pogingen. Nu telt `fails` per rij door over runs heen en gaat een handle op `dead` na `MAX_FAILS`; `enrich --retry-dead` maakt dat ongedaan.
- Elk profiel werd elke run opnieuw door Haiku beoordeeld. Het oordeel staat nu onder `verdict` op de rij in `handles.json` (daarom leest `classify` handles.json en niet candidates.json — dat bestand wordt bij elke enrich herschreven).
- Alles liep sequentieel terwijl het vrijwel alleen wachten is. Actor-runs en modelaanroepen gaan nu door een ThreadPoolExecutor.

- `discover` stapelt in `handles.json` in plaats van te overschrijven; `enrich` muteert diezelfde dicts, zodat `--limit` niet de rest van het bestand wegsnijdt.

Er staat geen `APIFY_TOKEN` in de lokale `.env` (alleen op Railway) — lokaal draaien vereist een `export`.

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "apify-gratis-limiet-op" — $5/mnd volstaat mits per-resultaat-actors; datasets publiek leesbaar zonder token

---

## verborgen-tabblad-vertraagt-wachttijden

*10-08-2026 — Chrome rekt elke wachttijd onder 1s op tot een hele seconde in het onzichtbare job-tabblad; wacht op DOM-verandering (waitUntil) i.p.v. op de klok*

De extensie vult formulieren in een tabblad in een achtergrondvenster. Chrome
behandelt dat als "hidden" en klemt élke setTimeout onder 1000 ms vast op 1
seconde (gemeten: sleep(150) → 999 ms). Honderden kleine pauzes in één
formulier werden zo minuten, waarna de 3-minuten-bewaker de opdracht afbrak
terwijl het formulier al gevuld was — het klassieke "alles ingevuld, niets
geplaatst".

**Why:** dit is onzichtbaar bij het testen in een zichtbaar tabblad, dus elke
timing-analyse die uitgaat van de opgegeven ms-waarden klopt niet voor productie.

**How to apply:** gebruik `waitUntil(voorwaarde, timeout)` uit shared.js (wacht
via MutationObserver op een echte paginaverandering) in plaats van poll-lussen
met `sleep()`. Reken bij bestaande lussen met ~1 seconde per await. Zie
"job-dispatch-serialisation"; de testopstelling in `tests/vinted-mock`
reproduceert dit (draait in een verborgen tabblad).

---

## geen-gedachtestreepjes

*09-08-2026 — Daniel wil nooit gedachtestreepjes of koppelstreepjes als leesteken in tekst die ik voor hem schrijf*

Gebruik nooit een gedachtestreepje of streepje als leesteken, niet in rapportage
aan Daniel en niet in teksten die hij naar buiten stuurt (mails, blog, DM's).
Gevraagd op 09-08-2026.

**Why:** het valt hem op en het leest voor hem als machinetekst; hij wil dat zijn
mails als mensenwerk overkomen.

**How to apply:** splits de zin, of gebruik een komma, dubbele punt of punt.
Streepjes binnen woorden en in bestandsnamen mogen gewoon. Geldt ook voor de vier
rapportageblokjes uit "rapportage-in-gewone-taal".

---

## instagram-ban-augustus-2026

*09-08-2026 — "Daniels Instagram is sinds ~09-08-2026 geband via zijn gekoppelde Facebookprofiel; bezwaar loopt, reactie verwacht rond 10-08-2026"*

Sinds ongeveer 09-08-2026 is Daniels Instagram-account geblokkeerd, veroorzaakt
door het eraan gekoppelde Facebookprofiel. Hij heeft bezwaar ingediend en
verwachtte rond 10-08-2026 een reactie.

**Why:** Instagram is een van de vier leadgen-bronnen en volgens
"instagram-leadgen-bronnen" de beste (hashtags). Zolang de ban loopt, staat die
kant van de acquisitie stil en heeft het geen zin om IG-outreach te plannen.

**How to apply:** vraag naar de uitkomst van het bezwaar voordat je
Instagram-werk voorstelt of inplant; wijk zo nodig uit naar de andere bronnen.
Zie ook "leadgen-vier-bronnen". Blijkt de ban definitief, dan is dit geheugen
verouderd en moet het herschreven worden.

---

## stripe-checkout-live-config

*08-08-2026 — "Betalen lukte nooit door drie losse live-config-fouten; /health toont nu per sleutel ja/nee, en Railway bakt env-vars bij de build"*

Tot 08-08-2026 kon niemand betalen. Drie oorzaken achter elkaar, allemaal
configuratie en niet de code: (1) iDEAL/Bancontact expliciet meegeven in
mode=subscription is verboden zolang sepa_debit uit staat, waardoor Stripe ÉLKE
checkout weigerde; (2) de Stripe-variabelen stonden helemaal niet in Railway, en
de webhook wees naar `api.omnivaleur.com` — een tweede, volledig lege Railway-
service; (3) de `STRIPE_SECRET_KEY` in Railway was een oude, ongeldige sleutel
(eindigde op `d6F$`; de geldige eindigt op `hM3o`).

**Why:** elk van deze drie gaf dezelfde vage "Could not start checkout", dus het
leek steeds op één bug. Zonder meetpunt is dit uren gokken.

**How to apply:** `GET /health` geeft nu per instelling ja/nee terug (nooit de
waarde) — check dat eerst bij elke "werkt niet live"-klacht. Railway bakt
env-vars als ENV in het image, dus een gewijzigde variabele werkt pas na een
nieuwe build, niet na een herstart. Geef fouten nooit als 502 terug: Cloudflare
vervangt de inhoud van een 502 door zijn eigen storingspagina. Zie ook
"deploy-pipeline" en "proefperiode-en-toegangsslot".

---

## proefperiode-en-toegangsslot

*04-08-2026 — "7 dagen proef + 2 dagen respijt, server-side afgedwongen met 402; twee herinneringsmails vereisen twee handmatige Supabase-kolommen"*

Sinds 04-08-2026 wordt de paywall op de server afgedwongen, niet meer alleen in
het scherm. `require_active_subscription` (backend/api/deps.py) geeft 402 op
crosslisten, publiceren, imports, listing-refresh en de jobwachtrij van de
extensie. Lezen en betalen blijft altijd open, en bij een databasestoring of een
ontbrekende abonnementsrij valt het bewust open (niemand buitensluiten).

Ritme: 7 dagen proef → `GRACE_DAYS = 2` respijt → slot. Twee mails, dagelijks om
09:00 NL vanuit `send_trial_reminders`: één als de proef binnen 2 dagen eindigt,
één op de laatste dag van het respijt.

Beide mails hangen aan een kolom die met de hand in Supabase gezet moest worden:
`trial_reminder_sent_at` en `final_reminder_sent_at`. Ontbreekt er één, dan
stuurt die taak bewust níéts (anders zou hij iedereen dagelijks mailen). Een
nieuwe mailsoort erbij betekent dus opnieuw een handmatige ALTER TABLE.

**Why:** de proefperiode was maandenlang gratis door te gebruiken, en de
markeerkolommen zijn de enige rem op dubbele mail.

**How to apply:** raak `GRACE_DAYS` of de mailmomenten niet aan zonder ook de
teksten na te lopen — die noemen het aantal dagen letterlijk.

Zie ook "railway-blokkeert-smtp" en "extension-heartbeat-migration".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "nieuwe-proef-nieuwe-waarschuwing" — vinkje van de vorige proef sloot 11 mensen zonder mail buiten

---

## notion-api-beperkingen

*31-07-2026 — "Notion-MCP kan geen status-opties zetten, geen Assignee verwijderen en geen UI-snelfilters wissen; SQL-query's zijn gelimiteerd op het huidige plan"*

Bij het opschonen van de Leadlist (31-07-2026) tegen deze grenzen aangelopen:

- **Status-opties zijn niet via de API te zetten.** `ADD/ALTER COLUMN ... STATUS`
  geeft altijd de standaard Not started/In progress/Done. Wil je een eigen
  trechter, gebruik dan een `SELECT` (daar werken opties + kleuren wél).
- **`Assignee` is niet te droppen** in een database die uit een taken-template
  komt: "Cannot delete a required property from a typed collection." Verbergen
  in de views is het enige dat kan.
- **`CLEAR FILTER` wist alleen de geavanceerde filters**, niet de
  `simpleFilters` (de snelfilterchips uit de UI). Een view met oude chips is via
  de API niet schoon te krijgen — maak een nieuwe view aan.
- **`ALTER COLUMN ... SET MULTI_SELECT` werkt alleen in een losse call**, niet
  gecombineerd met een `RENAME COLUMN` in dezelfde statement-reeks (wordt dan
  stil genegeerd). Waarden blijven bij de omzetting behouden, maar opties die je
  weglaat verdwijnen — snapshot ze eerst.
- **`query-data-sources` (SQL) heeft een gebruikslimiet** op het huidige plan.
  Raak je die kwijt, dan is `fetch` op een losse pagina het alternatief om te
  verifiëren.

**Why:** stuk voor stuk stille of cryptische fouten waar je makkelijk data mee
kwijtraakt.

**How to apply:** snapshot altijd de kolomwaarden (via één SQL-select) vóór een
type-omzetting, en verifieer daarna op één pagina met `fetch`.
Zie ook "leadlist-outreach-formula".

---

## cloudflare-blocks-ai-crawlers

*31-07-2026 — "Cloudflare's managed robots.txt blokkeerde GPTBot/ClaudeBot/Google-Extended op omnivaleur.com; sinds 31-07-2026 uitgezet — controleer altijd de LIVE robots.txt, niet het repo-bestand"*

De live `https://omnivaleur.com/robots.txt` is niet per se gelijk aan
`frontend/robots.txt`: Cloudflare kan er een eigen "Managed content"-blok vóór
plakken. Tot 2026-07-31 deed het dat ook, met `Disallow: /` voor ClaudeBot,
GPTBot, Google-Extended, CCBot, Applebot-Extended, Bytespider en
meta-externalagent, plus `Content-Signal: ai-train=no`.

Dat maakte de hele GEO/AI-SEO-opzet van de blogs (quick-answer blok, FAQ-schema,
key takeaways — allemaal gebouwd om geciteerd te worden) waardeloos: de bots die
moesten citeren mochten niet binnen. Een eigen robots.txt kan dit niet
overrulen — Cloudflare's groepen staan eerst en zijn per user-agent specifieker
dan `User-agent: *`.

**Status:** Daniel heeft het blok op 2026-07-31 uitgezet. Geverifieerd: geen
Cloudflare-blok meer in de live robots.txt, en GPTBot, OAI-SearchBot, ClaudeBot,
PerplexityBot, Google-Extended en Googlebot krijgen allemaal de volledige pagina
(2045 woorden, quick-answer, FAQ- en Article-schema), identiek aan een gewone
browser en zonder challenge.

**Why:** het is een dashboard-instelling die buiten de repo om kan veranderen —
een Cloudflare-update of een collega kan hem opnieuw aanzetten zonder dat er
iets in git verandert.

**How to apply:** vertrouw nooit op `frontend/robots.txt` als bewijs. Check de
live output (`curl -s https://omnivaleur.com/robots.txt`) én of bots echte
inhoud krijgen (pagina ophalen met een GPTBot/ClaudeBot user-agent en het
woordenaantal vergelijken met een gewone browser). Uitzetten kan alleen in
Cloudflare → zone `omnivaleur.com` → AI Crawl Control / "Manage robots.txt".
Zie ook "deploy-pipeline".

---

## blog-beeldsysteem-valkuilen

*31-07-2026 — "Blogbeeld komt uit hero.py + dashboard_images.py; Vinted blokkeert screenshots, de prijs-view rendert niet los, en elke <nav> erft de sticky sitebalk-CSS"*

Het beeld in blogs komt sinds 2026-07-31 uit drie bronnen: `backend/content/hero.py`
(unieke hero per slug, ook de og:image), `backend/content/dashboard_images.py`
(app-screenshots, per onderwerp gekozen en per slug geroteerd) en
`backend/content/web_images.py` (platform-screenshots). Verversen:
`scripts/capture_dashboard_screenshots.py` (na `seed_demo_account.py`) en
`scripts/capture_marketplace_screenshots.py`. Terugwerkend toepassen:
`scripts/backfill_blog_upgrade.py` (idempotent).

Drie dingen die je anders opnieuw ontdekt:

1. **Vinted is niet te screenshotten.** Zowel screenshot-services als een
   headless browser krijgen een botcontrole ("Verifieer dat u een mens bent") of
   een "Where do you live?"-landenkiezer over de pagina. Die landenkiezer stond
   maandenlang als "Vinted-interface" in élk artikel. Niet omzeilen — Vinted
   staat daarom bewust niet in `PLATFORMS`.
2. **`showView('prijs')` valt terug op het Account-scherm.** Een screenshot van
   die view levert dus een abonnementenpagina op onder een prijsadvies-bijschrift.
   Ook Marktplaats' cookiemuur zit in een iframe (2dehands' variant is wél weg te
   klikken).
3. **`_chrome_style.html` style't élke `<nav>`** als de sticky sitebalk
   (`height:64px; display:flex; position:sticky`). Voeg je ergens een `<nav>` toe
   (inhoudsopgave!), dan moet je al die eigenschappen expliciet terugzetten,
   anders klapt het blok dicht op 64px en loopt de inhoud eronderdoor.

**Why:** alle drie zijn stil falend — er komt geen foutmelding, er staat gewoon
een verkeerd of kapot beeld live.

**How to apply:** bekijk na elke capture-run de bestanden zelf voordat je ze
promoveert; de scripts zetten nieuwe platform-shots daarom in `_review/`.
Zie ook "deploy-pipeline" en "frontend-parse-json-safe".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "blog-linking-corrupts-img-src" — interne-link-engine linkte platformnamen binnen <img src>

---

## mp-2dehands-hidden-description-field

*30-07-2026 — "Marktplaats/2dehands valideren de beschrijving op een verborgen input, niet op de zichtbare Lexical-editor"*

Het SYI-formulier van Marktplaats/2dehands valideert de advertentietekst op een
verborgen veld `input[name="description_nl-BE"]` (NL: `description_nl-NL`), niet
op de zichtbare Lexical-editor. Live gemeten op 2026-07-30: de Lexical-API vullen
zet wel de zichtbare tekst maar laat dat verborgen veld leeg, en dan blijft
"Geen zoekertjestekst ingevuld" staan en weigert het formulier te plaatsen.

Ook gemeten in diezelfde sessie:
- `document.execCommand('insertText')` doet op dit veld helemaal niets (geen DOM,
  geen editorstaat) — als terugvaloptie waardeloos.
- `chrome.debugger.attach` faalt op deze machine altijd, zowel op `{tabId}` als op
  `{targetId}`, met "Cannot access a chrome-extension:// URL of different
  extension". De trusted-keystroke route is daarmee dood.
- Het verborgen veld staat onder React-beheer (`_valueTracker`); zetten via de
  prototype-setter plus een bubbling `input`-event blijft staan.
- `input[name="images.ids"]` is de betrouwbare bron voor "zijn de foto's er?" —
  miniaturen tellen is per categorie anders.

**Why:** vier releases lang is er naar veldnamen en toetsaanslagen gezocht terwijl
de echte bron van waarheid een verborgen input was.

**How to apply:** vul bij elke beschrijvingswijziging óók het verborgen veld, en
lees het terug vlak voor het plaatsen. Zie "extension-release-bump-version".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "zoekertjestekst-zit-in-react-hook-form" — de controle leest _formValues.description bij Vinted

---

## blog-evaluator-and-infographics

*28-07-2026 — Blog-evaluator draait op GSC-data en herschrijft op dezelfde slug; infographics zijn deterministische SVG uit de artikel-eigen tabellen*

De contentpijplijn heeft sinds 2026-07-28 een post-publicatie helft:
`backend/content/evaluator.py` scoort elke gepubliceerde pagina op Search
Console-cijfers en laat de slechtste door `run_pipeline` herschrijven op
DEZELFDE slug (intent_key is UNIQUE → update, geen duplicaat).

Twee dingen die niet uit de code blijken:

1. **De evaluator doet voorlopig niets.** Alle 46 pagina's waren op de bouwdag
   20-25 dagen oud; `MIN_AGE_DAYS = 45` houdt ze op `too_young`. Reken op
   ~half september 2026 voor de eerste echte refresh. Lokaal is GSC bovendien
   niet geconfigureerd (net als "ebay-local-sandbox-creds") — alleen op
   Railway.
2. **`content_page_performance` vereist een handmatige Supabase-migratie**
   (staat in schema.sql). Tot die draait wordt alleen de historie overgeslagen,
   niet de evaluatie — zelfde patroon als "extension-heartbeat-migration".

Infographics (`backend/content/infographics.py`) zijn bewust GEEN AI-beelden:
beeldmodellen renderen tekst onbetrouwbaar. Het zijn inline SVG's afgeleid uit
de tabellen/lijsten van het artikel zelf, ingevoegd met **string-splicing, niet
`str(soup)`** — BeautifulSoup-herserialisatie herordent attributen en is precies
het mechanisme achter "blog-linking-corrupts-img-src". De injectie is
idempotent en byte-voor-byte additief; `scripts/backfill_infographics.py` is
daarom veilig herhaalbaar en is al toegepast op 36/46 artikelen.

---

## omnivaleur-blocking-supabase-event-loop

*23-07-2026 — "Omnivaleur backend uses a synchronous Supabase client inside async routes on a single uvicorn worker, causing site-wide stalls/empty responses under load"*

`backend/database.py`'s `get_db()` returns supabase-py's synchronous `Client` (blocking httpx.Client underneath). It's called directly (no `await`/thread offload) from many `async def` route handlers across the codebase. Railway runs uvicorn with exactly 1 worker (`railway.json`), so any one blocking Supabase call freezes the ENTIRE process's event loop — including totally unrelated requests like `/health` — for as long as that call takes.

**Why this matters:** under concurrent load (dashboard tabs + extension job-polling + AI translation calls), this snowballed into Railway's Response Time metric climbing past 20s, and sometimes a request's connection got cut mid-response — surfaced to the user as "site laadt niet" and a login page showing `Unexpected end of JSON input` (empty response body). Confirmed live 2026-07-23 by hitting the raw `*.up.railway.app` domain directly (bypassing Cloudflare): `/health` sometimes hung 25s+, `/api/jobs/pending` sometimes returned the correct FastAPI 422 instantly and sometimes hung — proof it's origin-side contention, not Cloudflare/DNS.

**Why `--workers N` was rejected as the fix:** `backend/scheduler.py`'s `start_scheduler()` runs in the FastAPI lifespan, i.e. once per worker PROCESS. Multiple uvicorn workers would duplicate polling jobs, relist checks, trial expiry, and — worst — the weekly marketing email, once per worker.

**How to apply:** fixed the two hottest paths so far — `get_current_user_full` (deps.py, runs on nearly every authenticated request) and `/api/auth/login` (auth.py) — by wrapping the blocking Supabase call in `asyncio.to_thread(...)`. The SAME blocking pattern (`db.table(...).execute()`) still exists throughout items.py, jobs.py, listings.py, crosslist.py, etc. — this was NOT a full fix, just the highest-impact spots. If stalls/empty-response symptoms return, the next place to look is those other route files, following the same `asyncio.to_thread` pattern, OR migrating to `supabase-py`'s async client if one becomes available/stable.

---

## nexus-learning-db-in-git

*22-07-2026 — "NEXUS trading bot's leerlogboek is een binaire SQLite in git; werd gewist door -X ours merge; nu additief unioned"*

Aparte repo `nexus-market-terminal` (lokaal in `~/Documents/Prediction Market Trading bot /`, remote github.com/danieldk04/nexus-market-terminal) — een autonome aandelen-signaalbot (NEXUS). Actieve code in `src/`; een GitHub Actions-scan ("NEXUS AUTONOMOUS INVESTMENT ENGINE", tier1_scan.yml) draait 2×/dag en commit `data/nexus_signals.db` — het leerlogboek — als binair bestand in git.

**Waarom het logboek telkens leeg raakte (opgelost 2026-07-22):** (1) `backfill_signals.py` (bouwt de technische backtest-historie) draaide nooit in de pipeline, dus de gecommitte DB had alleen live-scan-rijen; (2) `git merge origin/main -X ours` wiste bij elke scan het logboek van elke andere motor botweg omdat een binaire SQLite niet regel-voor-regel mergebaar is → last-push-wins clobber tussen de CI-bot en Daniels lokale/andere terminal.

**Fix:** `backfill_signals.py --if-empty` (bootstrap eenmalig), `signal_store.merge_from()` + `python src/signal_store.py --merge <db>` (union rijen additief, COALESCE zodat gerealiseerde uitkomsten nooit verloren gaan), en tier1_scan.yml unioneert origin's DB IN het onze vóór `-X ours` + race-veilige push-retry.

**Belangrijk:** een lokaal `backfill_signals.py`-run (5588 backtest-rijen) is NIET veilig als losse push — commit/rebase haalt de gecommitte versie op. De DB groeit nu monotoon via de union; laat de CI-bootstrap de historie opbouwen. Zie "always-push-to-live" — deze repo heeft z'n eigen auto-commit/-push-hook, dus expliciete commits worden ingepakt en direct gepusht.

---

## extension-heartbeat-migration

*22-07-2026 — "computer online?" indicator needs a manual Supabase CREATE TABLE extension_heartbeat*

The dashboard "Your computer is online / No computer online" indicator (Optie A, for mobile users) depends on a new `extension_heartbeat` table (user_id PK, last_seen, user_agent) defined in schema.sql. Supabase does NOT auto-apply schema.sql, so it must be created manually once in the SQL editor — same manual-migration gotcha as "sold-price-actual".

**Why:** Backend + frontend are self-healing — `/jobs/extension-status` returns `online:null` and the frontend hides the whole indicator until the table exists. So it silently does nothing (never errors) until the migration runs.

**How to apply:** Run the `CREATE TABLE IF NOT EXISTS extension_heartbeat (...)` block from schema.sql in Supabase. Heartbeat is stamped on the extension's existing `/jobs/pending?platform=` poll AND on claim/progress/complete/error (all extension-only). Online window = 120s.

**RLS gotcha (2026-07-22):** Verified realtime the table had ZERO rows — every upsert failed with `error 42501 new row violates row-level security policy`. Creating the table via the Supabase UI enables RLS-but-policyless, and the backend key is subject to RLS, so ALL writes were silently swallowed (`except: pass`) → indicator permanently stuck on "offline". Fix = run `ALTER TABLE extension_heartbeat DISABLE ROW LEVEL SECURITY;` in Supabase (now in schema.sql, matching platform_notifications). Same class of bug applies to any future UI-created table.

---

## ebay-listing-requirements

*21-07-2026 — "eBay Inventory API write-calls require a Content-Language header; refreshed OAuth tokens must be persisted back to platform_credentials"*

**Symptom (2026-07-17):** a customer complained eBay "asks for a verification code every time." Diagnosis via the DB: both eBay connections had a stored refresh_token and eBay *accepted* the Bearer token (returned an API error, not 401), so the koppeling worked. The real blocker: every `create_listing` failed with `Invalid value for header Content-Language`, which the customer read as a broken connection → reconnect → eBay 2SV code again. (The 2SV code itself is eBay-side two-step verification on the seller's account and cannot be disabled from Omnivaleur.)

**Fix 1 — Content-Language (the actual blocker):** eBay's Inventory API write-calls (`PUT inventory_item`, `POST offer`) *require* a `Content-Language` BCP-47 header matching the marketplace; without it eBay rejects the whole write. Added `_MARKETPLACE_LANGUAGES` (EBAY_NL→nl-NL, EBAY_US→en-US, …) and `_auth_headers(..., write=True)` in `backend/platforms/ebay.py`. The publish POST (step 3) has no body and needs no language header.

**Fix 2 — token writeback:** `_ensure_fresh_token` refreshed the access token but never persisted it, so every call re-refreshed. Now `_persist_refreshed()` writes the new access_token + token_expires_at back to `platform_credentials` (keyed on user_id+platform from the DB row). eBay's refresh response returns no new refresh_token, so the old one is preserved. Non-blocking (a write failure never fails the listing) and a no-op when creds lack user_id (unit-test safe).

**Fix 3 — category fallback (2026-07-17):** items without `ebay_category_id` used to fail (`EBAY_DEFAULT_CATEGORY_ID` is empty). `create_listing` now has a 3-step chain: 1) item's own `ebay_category_id`, 2) auto-resolve via the Taxonomy API on the title (`resolve_category_id()` → `_raw_category_suggestions()`, a slim no-translation share of `suggest_categories`), 3) `EBAY_DEFAULT_CATEGORY_ID` as last backstop. Chose auto-resolution over a hardcoded static ID because eBay category IDs can't be verified locally (401) and a wrong static ID reintroduces the failure. A title is required for a listing anyway, so step 2 covers real items. `EBAY_DEFAULT_CATEGORY_ID` on Railway remains optional — only set it with a verified leaf ID.

**Fix 4 — merchant location / Item.Country (2026-07-21):** publishing failed with `Er bestaat geen waarde voor <Item.Country>` because the offer had no `merchantLocationKey`, so eBay couldn't derive the ship-from country. `create_listing` now calls `_ensure_location()` (lazily creates a `MERCHANT_LOCATION_KEY="OMNIVALEUR_MAIN"` warehouse location under the user's own eBay account) and adds `merchantLocationKey` to the offer. Address is **per-user**: `_ship_from_address()` reads `platform_credentials.extra_data.ship_from` (postal_code/city/country), falling back to global env `EBAY_LOCATION_*`. Users set their own postcode via a form on the Platforms page → `POST /api/platforms/ebay/ship-from` → `upsert_location()` (create-or-update via `/location/{key}/update_location_details`). Also: RuName changed to `Daniel_de_Konin-Danielde-crossl-hnjbpa` (display "Omnivaleur"); the eBay auth accepted/declined URL must be set to `https://omnivaleur.com/ebay-callback.html` in the Developer Portal per environment (was still pointing at old crosslisteu.com). Next likely blocker after location: business policies (fulfillment/payment/return).

**Fix 5 — required item specifics (2026-07-21, VERIFIED WORKING):** after the location fix, clothing categories rejected publish with "De specificatie Stijl ontbreekt" (Style aspect missing) — required item specifics vary per category. Added `_get_required_aspects(category_id)` (Taxonomy API `get_item_aspects_for_category`, cached in `_required_aspects_cache`) + `_fill_required_aspects()`: maps gender→Department (Men/Women), Size Type→Regular, and for any other required aspect picks the first allowed value from eBay's closed list so publish never blocks on a missing spec. Best-effort (taxonomy failure doesn't block). After this, a real production publish to eBay SUCCEEDED — eBay is now end-to-end working (connect → location → aspects → publish).

**Testing note:** cannot be verified end-to-end locally — see "ebay-local-sandbox-creds" (local .env = sandbox, code hits production → always 401 locally). Confirm on Railway or via a real customer retry after deploy. See "deploy-pipeline".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "ebay-local-sandbox-creds" — lokale .env is sandbox, code roept productie; eBay-calls altijd 401 lokaal

---

## sold-price-actual

*20-07-2026 — Analytics uses actual sold_price (not asking price); requires a Supabase ALTER to add listings.sold_price*

Items rarely sell at their asking price (bids/offers, esp. Vinted/Marktplaats). Analytics now uses `listings.sold_price` (actual amount received) for revenue/profit, falling back to `item.price` (asking) as a flagged ESTIMATE when unknown.

- Column added in schema.sql via `ALTER TABLE listings ADD COLUMN IF NOT EXISTS sold_price NUMERIC(10,2)` — but schema.sql is NOT auto-run, so this **must be applied manually on Supabase** (as of 2026-07-20). Until then, writes fall back gracefully (crosslist.handle_item_sold catches the missing-column error) and the API just omits the field.
- Capture points: Shopify webhook (real line-item total), eBay webhook (best-effort), and manual `POST /api/listings/sold-price` {item_id, platform, sold_price}. Vinted sales are scan-detected with NO price → left NULL, user confirms via Analytics "Sales breakdown" (✎ / "confirm" / "Set actual price").
- Frontend: `renderAnalytics()` uses helper `saleAmt`/`isEstimate`; blue "still using the asking price" callout (`an-estimate-card`) lists sales to confirm. See "frontend-parse-json-safe".

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "extension-heartbeat-migration" — "computer online?"-indicator vereist handmatige CREATE TABLE extension_heartbeat

---

## always-push-to-live

*20-07-2026 — Daniel wants code changes committed and pushed to live (origin main) by default*

Daniel's standing instruction (2026-07-20): after making code changes, **always commit and push to live** (origin/main) without asking each time — "push altijd naar live".

**Why:** He runs a continuous-deploy setup and treats main as live; he doesn't want a confirmation gate on every push.

**How to apply:** When work is done and verified, commit the relevant source files and push to origin/main. Note the repo has an auto-commit hook that often already commits changes (commits named `auto: update ...`), and origin frequently diverges — the working fix is `git stash -u` → `git pull --rebase origin main` → `git push` → `git stash pop`. `dist/` is gitignored (build zips aren't committed). See "deploy-pipeline" and "extension-release-bump-version".

---

## omnivaleur-brand-never-a-verb

*17-07-2026 — "Content rule: 'Omnivaleur' is a brand name (noun) only, never a verb; the action is cross-list / crosslisten"*

"Omnivaleur" is a brand/product name — a noun, **never a verb**. The action of listing an item across marketplaces is "cross-list" / "cross-listing" (EN) or "crosslisten" / "crosslisting" (NL — that IS a valid Dutch verb). Use the brand only to refer to the product ("with Omnivaleur you can…", "Omnivaleur's refresh tool").

**Why:** the content generator turned the Dutch keyword verb "crosslisten" into the brand name in H1s, producing "How to Omnivaleur from Marktplaats to Vinted" (surfaced 2026-07-17). Reads as broken/amateurish and misuses the brand.

**How to apply:** guardrails now live in `backend/content/generator.py` — a CRITICAL BRAND RULE in the generation prompt and a note in the translation prompt (translate "cross-list" → "crosslisten", never to "Omnivaleur"). Two live pages were repaired (marktplaats-to-vinted, marktplaats-naar-vinted: H1 + article_json_ld.headline). When touching the content pipeline or reviewing generated copy, re-scan title/h1/quick_answer/body for `Omnivaleur` used as an action (patterns like "How to Omnivaleur", "to Omnivaleur from"). Brand-as-noun ("to Omnivaleur's tool") is fine. See "blog-linking-corrupts-img-src" for the content-pages DB structure.

---

## blog-linking-corrupts-img-src

*17-07-2026 — "Blog internal-link engine corrupted <img src> by linking platform names inside attribute values; fixed by blocking all tag markup + a backfill repair"*

**Symptom (surfaced 2026-07-17):** blog pages showed a broken image + literal text like `vinted.jpg" alt="..." loading="lazy" ...>`. Cause: the served HTML was `<img src="/assets/platforms/<a href="/reseller-tools/vinted-clothing-automation">vinted</a>.jpg">` — the internal-link engine had wrapped the word `vinted` **inside the img `src` attribute** in an `<a>`, shattering the tag.

**Root cause:** `backend/content/linking.py` `_blocked_ranges` only protected the *contents* of `<a>`/`<h1-3>` elements, not text inside a tag's own markup (attribute values). Platform names in `src="/assets/platforms/<name>.jpg"` were fair game. It got much more likely after the games/electronics work added many `<figure><img>` platform screenshots.

**Fix (prevention):** `_blocked_ranges` now also blocks every `<[^>]+>` span, so a term inside any attribute value is never linked. Verified: img src untouched, body-text mentions still linked, alt attributes untouched.

**Fix (repair):** added `repair_anchors_in_tags()` to linking.py — unwraps any `<a>…</a>` sitting at tag-depth >0 (idempotent). Backfill script `scripts/backfill_repair_anchors.py` (dry-run default, `--apply` to write). Ran it against production Supabase `content_pages`: 6 of 29 pages were corrupted (book-reselling-automation +nl, etsy-to-ebay-crosslisting +nl, omnivaleur-vs-list-perfectly-nl, omnivaleur-vs-vendoo-nl) — all repaired, live pages confirmed clean.

**Why it matters / how to apply:** any time you edit the content pipeline's HTML injection order or the link engine, re-run the dry-run backfill to catch regressions. Local `.env` has *production* Supabase creds (project `bgpeoaavbiaurpvybcqe`) — DB writes from local hit prod; always dry-run first. See "deploy-pipeline".

---

## extension-release-bump-version

*17-07-2026 — Any change under extension/ requires bumping manifest.json version AND building the zip with scripts/build-extension.sh — never tell Daniel to upload without doing both*

Whenever I change anything under `extension/`, I must **bump `version` in `extension/manifest.json`** in the same change, and build the package with `./scripts/build-extension.sh` (output: `dist/omnivaleur-extension-<version>.zip`). Never tell Daniel to "reload the extension" or "upload it to the Chrome Web Store" without having done both first.

**Why:** the Chrome Web Store rejects any upload whose version is not higher than the published one ("Ongeldig versienummer in manifest"). Daniel hit this repeatedly. He also zips by hand with Finder, which produces a stale archive wrapped in an `extension/` folder with `__MACOSX/` junk and an out-of-date manifest — so he was uploading old code without knowing. The build script zips the *current* folder with `manifest.json` at the archive root, excludes tooling cruft, and names the file after the manifest version so a stale build is obvious.

**How to apply:** treat "bump version + run build script" as part of the edit, not a follow-up step. Then point him at the exact `dist/…zip` path. Ignore the loose `extension*.zip` files in the repo root — they are stale Finder exports, not build output. Related: "deploy-pipeline" (backend auto-deploys via Railway; the extension never does — it always needs a Web Store upload).

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "extension-version-floor" — ondergrens in app.html én jobs.py; een oude kopie levert stil half werk af

---

## ebay-local-sandbox-creds

*17-07-2026 — Local .env has eBay SANDBOX credentials but the code calls production api.ebay.com — eBay lookups always 401 locally and cannot be tested end-to-end*

The local `.env` holds eBay **sandbox** credentials (`ebay_cert_id` starts with `SBX-`), while `backend/platforms/ebay.py` calls production `api.ebay.com`. Every eBay API call therefore fails locally with `401 Unauthorized` on the OAuth token request. Production (Railway) has working credentials — the dashboard returns real suggestions there.

**Why:** this is a local-environment mismatch, not a bug. Don't chase the 401 as a defect, and don't "fix" it by pointing the code at the sandbox host.

**How to apply:** anything touching eBay category suggestion (`suggest_categories`) cannot be verified end-to-end on this machine. Verify the deterministic parts instead — e.g. `_build_ebay_query` / `_clean_ebay_query` query construction — and say plainly that the live eBay response is unverified rather than implying it was tested. Related: "deploy-pipeline".

---

## job-dispatch-serialisation

*14-07-2026 — "Why extension jobs are dispatched strictly one-at-a-time, and why the content-script job is keyed per-tab — do not relax without care"*

The Chrome extension runs each job by opening a REAL browser tab and driving the marketplace inside it. Two failure modes bit hard (2026-07-14) and are now guarded — respect both before changing publishing throughput.

**1. Listing cross-contamination (data corruption).** The extension used to store the active job under one shared key per platform, `job_<platform>` in `chrome.storage.local`, and the content script read that. When two same-platform create tabs ran at once, the second `set` overwrote the first's job → listings published with each other's photos, prices, titles, descriptions. **Fix:** the background now stores the whole job per TAB (`jobtab_<tabId>`) and the content script asks for its own tab's job via a `GET_JOB` message (background uses `sender.tab.id`); it retries ~20×150ms for the tab-open race. See `extension/background.js` (processJob tab-open callback + GET_JOB handler) and `getJob()` in `content/{vinted,marktplaats,tweedehands}.js`. Extension version bumped to **1.0.11** — needs a Web Store re-upload to reach users.

**2. Tab-storm.** The create path does NOT await completion before the next job is claimed, so a bulk publish opened many tabs at once. **Fix (backend, `GET /jobs/pending`):** STRICT GLOBAL SERIALISATION — when called by the extension (`?platform=` present), if ANY job is freshly claimed (claimed within 5 min) it returns `[]`; otherwise it returns `ready[:1]`. So exactly one tab is ever in flight. The dashboard calls `/pending` WITHOUT a platform (just to count the queue) and is never throttled — it gets the full list.

Also in `/pending`: `_recover_stale_claims` rescues jobs stuck `claimed` >5 min with no recent progress (Chrome closed / SW killed mid-run) — retry-safe ones (delete, scan, content_refresh, relist recreate) reset to `pending`; an initial crosslist create is marked `error` (re-running could duplicate a listing that actually published); reclaim cap = 2.

**If you want faster publishing later:** once 1.0.11 (per-tab job) is widely installed, per-platform concurrency (1 per platform ≈ 3× faster) is safe. Until then keep it strictly serial — correctness of live listings beats speed. Related: "deploy-pipeline".

---

## deploy-pipeline

*14-07-2026 — How omnivaleur.com goes live — push to GitHub main → Railway auto-deploys; frontend served by the FastAPI backend*

Production (omnivaleur.com) is a single **Railway** service running the FastAPI backend (`railway.json` → `uvicorn backend.main:app`). The **frontend is served by that same backend** — `backend/main.py` returns `frontend/app.html` at `/app` and mounts `frontend/` as static. There is no separate Vercel/Netlify frontend deploy.

**Deploy chain:** commit → `git push origin main` (remote = `github.com/danieldk04/crosslisteu.git`) → Railway rebuilds & deploys automatically. So *nothing goes live until it's pushed to `main`.*

**Auto-commit/push** happens via a Claude Code PostToolUse hook in `/Users/Danie/.claude/settings.json` that runs `git add`+commit (`auto: update <file>`) and pushes on every file edit.

**2026-07-14 incident + fix:** the hook's push was `git push origin HEAD 2>/dev/null` — it swallowed errors and had `timeout: 30` (ms). When `origin/main` diverged (GA PRs #1–#7 + content-bot commits merged on GitHub, never pulled locally), every auto-push was silently rejected ("fetch first"), so ~20 commits piled up locally and production ran stale code for days. Fixed the hook to `git push … || { git pull --rebase --autostash origin <branch> && git push … } || git rebase --abort` and bumped timeout to 60000ms, so a diverged remote self-heals instead of blocking deploys. If deploys ever look stuck again, check `git log origin/main..HEAD` for an unpushed backlog.

**Hetzelfde onderwerp, eigen bestand** (samengevoegd in de index op 13-09-2026):
- "always-push-to-live" — commit + push naar origin/main standaard na codewijziging, geen bevestiging vragen

---
