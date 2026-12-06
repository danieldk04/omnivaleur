# Kennisbank overig: geheugen uit Daniels andere mappen

Automatisch gemaakt door `scripts/export_kennisbank.py`. Per kopje staat de map waaruit de les komt. Bevat Downloads (hier schrijft de nachtelijke Dreaming-taak), Documents, crosslist-eu en de andere projecten.

---

## -Users-danieldekoning-Downloads / feedback-prijsverhoging-brengen

*06-12-2026*

Moet een klant iets minder leuks horen, zoals de prijswijziging van Omnivaleur per 01-01-2027, dan wil Daniel dat het rustig en mooi wordt gebracht: niet opvallend of schreeuwerig, en niet kortaf ("succes ermee"). Zeg altijd wat de klant ervoor terugkrijgt, geef een eerlijke reden (bijvoorbeeld "we zijn gegroeid") en beloof niets wat niet waar is. Persoonlijk (per klant uitgerekend) heeft de voorkeur, maar is geen eis als dat te veel werk is.

**Why:** Daniel, 05-12-2026: na mail B kwamen veel nieuwe klanten bij die de prijswijziging misschien niet kennen; hij wil geen boze klanten en geen valse beloftes.

**How to apply:** Bij dashboardmeldingen, mails en sjablonen over prijs, limieten of het wegvallen van iets: eerst wat er goed is of wat ze krijgen, dan de verandering, dan de reden. Past bij [[feedback-klantmail-niet-afraden]]; geen schuld aantrekken staat in CLAUDE.md van Omnivaleur.

---

## -Users-danieldekoning-Downloads / project-revaleur-shopify-verlaten

*05-12-2026*

Daniel (27-11-2026): revaleur.com draaide op Shopify voor ca. €28/maand met weinig sales. De site is herbouwd in `revaleur/` (losstaand van Omnivaleur) en op 04-12-2026 is het domein overgezet naar de nieuwe site ("100% volledig en veilig, alles meegenomen"), inclusief reviews (Judge.me-export) en Merchant Center.

**Why:** €28 per maand is te duur voor te weinig omzet; er zijn zeer weinig pakketten.

**How to apply:** geen Sendcloud/MyParcel voorstellen; Daniel maakt zelf zendingen aan in PostNL zakelijk. Stripe-klantmail voor geslaagde betalingen moet aan staan. Ontwerpvoorkeuren (04-12-2026): het mag niet kaal ogen (animaties, rijke home-, product- en missiepagina), logo rond of in elk geval niet blokkerig en minder prominent, in de merkkleuren; geen nummers boven artikelen in de eerste beelden; genderfilter en genderkeuze in het menu; blogbanners zijn niet belangrijk, dus geen AI-tegoed aan banners besteden. Zie ook [[feedback-ontwerpkeuze-als-beelden]].

---

## -Users-danieldekoning-Downloads / feedback-ontwerpkeuze-als-beelden

*05-12-2026*

Daniel (04-12-2026, Revaleur-homepagina): "geef me verschillende designs ... als foto, als screenshot". Hij koos daarna ontwerp E (bewegend rek) en zei "deze bewegend".

**Why:** hij beoordeelt ontwerp visueel en snel; tekstbeschrijvingen van opties werken niet voor hem. Past bij [[feedback-browservenster-zelf-kiezen]] (genummerde keuzes, Daniel kiest).

**How to apply:** bij een ontwerpkeuze die niet vastligt: maak 3–5 echte varianten, toon ze als screenshots met letter/nummer, laat hem kiezen en bouw dan de gekozen variant af. Niet zelf één variant doorvoeren als hij om opties vraagt.

---

## -Users-danieldekoning-Downloads / reference-bing-indexering-sitemap

*05-12-2026*

Daniel (04-12-2026): ongeveer elke twee weken (14–17 dagen) zet hij de nieuw verschenen URL's van omnivaleur.com (blogs, NL- en EN-pagina's, vergelijkingen, tools) uit de sitemap in Bing Webmaster Tools om ze te laten indexeren. Hij weet zelf niet meer welke URL's sinds de vorige keer zijn bijgekomen.

**How to apply:** vraagt hij om "de nieuwe URL's", neem voor de zekerheid de laatste 17 dagen en lever alleen de URL's, één per regel, zonder datums of kopjes, klaar om 1-op-1 te plakken (copy.txt-formaat). De lijst van 04-12-2026 staat in `scripts/output/bing-nieuwe-urls-2026-12-04.txt`; de volgende ronde rond 18-12-2026 kan vanaf die datum rekenen.

---

## -Users-danieldekoning-Downloads / project-marktplaats-api-partner

*04-12-2026*

Stand 28-11-2026: Daniel wil Marktplaats API (v2, OAuth2, multi-tenant) als technisch partner. De Marktplaats-chatbot kent alleen twee routes (gecertificeerde integratiepartner of XML-feed per verkoper) en zet niets door naar een mens. Aanvraag loopt via help.marktplaats.nl/s/contact-us (tekst staat in docs/marktplaats-partneraanvraag.md); plan B is bellen met de Ondernemersdesk (088 008 26 26). Bedrijf staat bij de KvK als Revaleur (Bergen op Zoom), niet als Omnivaleur.

**Why:** zonder directe API blijft Marktplaats-plaatsen afhankelijk van de extensie.

**How to apply:** noem in aanvragen geen aantallen die je niet kon meten; Daniel wil een concept eerst zien en kort toestemming geven voor versturen. Zie ook [[feedback-maximale-autonomie]].

Stand 03-12-2026: de aanvraag is opnieuw gemaild naar admarkt@marktplaats.nl; Marktplaats zet hem door naar de juiste afdeling (geen garantie) en vraagt om aanvulling: telefoonnummer, hoe lang Revaleur bestaat, welke diensten Omnivaleur biedt en aantallen klanten. Daniel levert het telefoonnummer zelf aan.

---

## -Users-danieldekoning-Downloads / project-creator-outreach-70-procent

*04-12-2026*

Daniel (27-11-2026): Claude in zijn browser moet op Instagram zoeken naar passende creators voor Omnivaleur aan wie hij 70% commissie wil bieden, en ze een cold-outreachbericht sturen. Het tempo moet menselijk zijn en het mag niet als AI of bot herkenbaar zijn; het bericht moet pakkend zijn, hoge open rate hebben en reacties uitlokken. De opdracht aan de browser-Claude moet alle context bevatten, want die weet niets.

**Why:** creators zijn een goedkoop distributiekanaal; detectie als bot kost accounts.
**How to apply:** geef de browser-Claude een volledige, zelfstandige opdracht (wat Omnivaleur is, de 70%-aanbieding, toon, tempo met willekeurige pauzes, dagmaximum, wanneer stoppen). Zie ook de skill creator-outreach en [[feedback-maximale-autonomie]].

Aanvulling 29-11-2026: de aanbieding is 70% commissie de eerste 3 maanden, daarna 30% (hoger bij meer aangedragen accounts of een grotere creator). De routine moet automatisch en autonoom lopen: zoeken via mail, alle socialmediakanalen en andere plekken met creators met bereik, mikken op de hoogste kans op een ja, en leren van hoe mensen op mails reageren. Technisch verfijnen kan later; eerst mensen benaderen.

Aanvulling 01-12-2026: de routine moet elke ronde zeker mensen benaderen, minimaal 8 per dag (DM's, mails of aanvragen, mix mag), zonder bovengrens zolang de kans op een ja groot is. Kanaal maakt niet uit (mail, Instagram, forums), de niche mag breed zijn, iedereen maar één keer ([[feedback-geen-dubbel-benaderen]]). Optimaliseer voor de plekken met de grootste kans op ja. Aanleiding: Charlotte Bonder zei in één keer ja (gratis toegang gegeven, account aangemaakt 30-11-2026).

Aanvulling 03-12-2026 (toon van de affiliatemail): het voorstel moet vriendelijker en minder direct. Geen "Mijn voorstel:", geen "Geen verplichte posts" en geen harde slotvraag als "Zal ik je account klaarzetten?". Liever iets als "ik zou het leuk vinden om samen...". De tekst in de routine is aangepast.

---

## -Users-danieldekoning-Downloads / social-video-feedback-storytime

*04-12-2026*

Daniel (24-11-2026): de "buyer door video" is goed. Wil meer storytime, meer spanning en meer invalshoeken (hooks op alle bekende klantpijnpunten), kijken naar voorbeelden van andere accounts op Instagram (ingelogd) en optimaliseren voor conversie, plus een realistischere flow tussen stem en beeld.

**Why:** de eerdere video's haalden nauwelijks weergaven.

**How to apply:** bij nieuwe video's: haak in de eerste seconde per pijnpunt, verhaalopbouw, stemtiming strak op beeld. Aanvulling op [[social-videos-animatie]].

Aanvulling 26-11-2026: let op beeldfouten (kleding die door een persoon heen gaat, laptop in widescreen-vervorming, uitgerekt Omnivaleur-logo) en verwerk echt dashboardbeeld in de video's. Ranking van de week: video met Kevin eerst, daarna 3d-B-toon-midnight-v2. Resultaten van de ingeplande posts ophalen op dinsdag 01-12-2026 en die lijn voortzetten. Build-in-public posts: kort voor X, langer voor Indie Hackers, in de stijl van zijn eerdere posts op beide platforms.

Aanvulling 03-12-2026: "opzich prima", maar voortaan sneller tempo en afwisselende, passende muziek die niet als AI herkend wordt (geen zelf gegenereerde of code-achtige muziek; echte tracks, zoals van Mixkit, gebruikt met zijn toestemming). Minder promo-achtig: ook gewoon resellertips of storytime zonder directe promotie. Zie ook de omnivaleur-notitie feedback-videos-levendig-geen-telewinkel.

---

## -Users-danieldekoning-Downloads / project-prijsafspraken-grote-verkopers

*03-12-2026*

Daniel (02-12-2026, mail aan Luuk Bron, drie Marktplaats-accounts met samen ±2500 advertenties): "qua prijs kunnen we wel prijsafspraken maken ... niet een uitzondering, maar gewoon dat we met hem mee kunnen denken."

**Why:** grote accounts zijn waardevol; een vaste korting beloven bindt hem, meedenken houdt het open.

**How to apply:** vraagt een verkoper met heel veel advertenties naar de prijs, schrijf in het mailconcept dat we samen naar een passende prijs kunnen kijken, zonder een bedrag of "uitzondering" te noemen. Daarnaast: Marktplaats-only is ook al de moeite waard dankzij het automatisch opnieuw plaatsen. Zie [[feedback-klantmail-niet-afraden]].

---

## -Users-danieldekoning-Downloads / feedback-browservenster-zelf-kiezen

*03-12-2026*

Daniel (02-12-2026, twee sessies): "open alle vensters, ik kies" en "ik wil het tabblad kiezen, geef de keuze, dan vink ik de juiste browser aan". Hij koos daarna zelf het juiste venster (bijv. "Sell an item | Vinted" als werkvenster voor de reageerronde).

**Why:** Claude gokte eerder het verkeerde venster of de verkeerde browser (Browser 1 uitgelogd, Browser 2 ingelogd), wat tijd kostte.

**How to apply:** zijn er meerdere verbonden browsers of vensters en is niet zeker welke de juiste is, toon dan een korte genummerde lijst (titel en wat erop open staat) en laat hem kiezen in plaats van zelf te gokken. In een achtergrondroutine zonder Daniel: kies het ingelogde venster en noem de keuze in het rapport. Zie ook [[feedback-maximale-autonomie]].

---

## -Users-danieldekoning-Downloads / feedback-routines-succesbericht

*02-12-2026*

Daniel (01-12-2026): na de escalatie-bouw vroeg hij "dus alle routines liepen gewoon? Ook dan zou ik graag horen af en toe dat het gelukt is". Daarop kwam een kort dagverslag in Telegram (aantal gelukt, zonder bericht, niets open, accustand).

**Why:** stilte betekent voor hem onzeker: is er niets mis of draait er niets? Bevestiging geeft rust zonder dat hij hoeft te controleren.
**How to apply:** blijf meldingen bundelen (niet per routine pingen) maar zorg dat er dagelijks één kort "gelukt"-overzicht komt; rondes die niets deden (bv. 0 van 8 outreach) horen daar zichtbaar in en gelden als te herstellen fout, zie [[project-creator-outreach-70-procent]]. Zie ook [[project-escalatie-telegram]].

---

## -Users-danieldekoning-Downloads / feedback-klantronde-kritisch-op-platform

*30-11-2026*

Daniel (29-11-2026): de klantfoutenronde moet verder kijken dan het Omnivaleur-formulier: ook de dashboards en listings op Vinted, Marktplaats of tweedehands zelf. Staat de listing goed, in de juiste categorie, juiste kleur, enzovoort. Fouten die in de ronde van die dag zichtbaar werden, horen daarbij.

**Why:** een formulier dat klopt zegt niets als de plaatsing op het platform fout staat; de klant merkt dat.
**How to apply:** neem per klant de echte listing op het platform door en vergelijk met de invoer; herstel zelf wat kan. Zie [[feedback-maximale-autonomie]].

---

## -Users-danieldekoning-Downloads / feedback-geen-dubbel-benaderen

*30-11-2026*

Daniel (29-11-2026): een routine mag niemand opnieuw benaderen die hij al via een ander kanaal gesproken heeft, bijvoorbeeld Tiffany van Geldkwebbel, met wie hij al via Instagram contact had. Hij noemde dit "dodelijk" als het misgaat.

**Why:** dubbel contact oogt amateuristisch en kan een lead of creator kosten.
**How to apply:** vergelijk elke nieuwe lead of creator eerst over alle kanalen heen (Instagram-gesprekken, Zoho Mail verzonden, de outreach-sheet) voordat je iets klaarzet. Zie [[project-creator-outreach-70-procent]] en [[feedback-klantmail-niet-afraden]].

---

## -Users-danieldekoning-Downloads / feedback-maximale-autonomie

*30-11-2026*

Daniel (24-11-2026, meerdere sessies): "doe alles maximaal wat je voor mij kan doen, alleen de essentiële dingen voor mij", "je mag alles testen, ook op mijn PC", doel is zekerheid richting 100% en geen actiepunten meer voor hem. Bij een voorgesteld actiepunt dat Claude zelf kon uitvoeren zei hij gewoon "doe dit voor me".

**Why:** zijn tijd is de schaarse resource; een actiepunt dat Claude zelf kan doen is verspilde tijd.

**How to apply:** voer zelf uit, test en meet na (ook lokaal, ook via Chrome), en zet alleen in actiepunten wat echt alleen Daniel kan. Zie ook [[nieuwe-mac-routines-herstellen]].

Aanvulling 26-11-2026 (BTW/OSS-routines): bij routines altijd 100% zeker zijn; weet je iets niet, zoek het zelf uit en escaleer alleen in de uiterste situatie. Daniel stelt steeds de vraag "weet je 100% zeker dat het klopt?"; geef dan bewijs uit de data, geen aannames. Items zonder verkoopdatum uit het verleden negeren, niet meetellen in kwartalen.

Aanvulling 27-11-2026 (klantmailconcepten): bij een concept dat hij nog niet verstuurd heeft vraagt hij expliciet "check met 1000% zekerheid", bijvoorbeeld of een koppeling of export van een extern pakket (zoals ShopFactory) echt bestaat. Zoek dat zelf uit in documentatie en bron, voer pas daarna het concept aan, en bewaar geen aannames als feit.

Aanvulling 28-11-2026: bij openstaande punten (mislukte Vinted-plaatsingen, klantfouten, Stripe-instelling) zegt hij "fix alles met 1000% zekerheid, je mag mn pc besturen"; alle openstaande punten oplossen tot er geen meer zijn.

Aanvulling 29-11-2026 (leadgeneratie): "doe wat je aanraadt, escaleer niet meer naar mij tenzij je echt niet meer weet wat je moet doen". Geldt voor het zoeken naar betrouwbare, relevante leads (digitale aanwezigheid of marktplaatsen). Daniel gaf ook toestemming om zijn pc te besturen (Instagram, mail, forums verkennen) om meer mensen te benaderen.

---

## -Users-danieldekoning-Downloads / reference-icloud-documenten

*29-11-2026*

Daniel (27-11-2026) wil iCloud-sync aan op zijn Mac; Downloads hoeven niet mee (wegwerp), het gaat om documenten.

---

## -Users-danieldekoning-Downloads / feedback-social-rondes-zelf-plaatsen

*29-11-2026*

Daniel (28-11-2026): als de AI-vinkje-stap geen goedkeuring krijgt, mag de ronde toch plaatsen, liefst zonder vinkje. Liefst zelf plaatsen; lukt dat niet, dan concepten klaarzetten. Handmatige herstart van een ronde is toegestaan, en na zijn publish-klik (bijv. Indie Hackers) moet Claude automatisch zelf verder. Build-in-public-posts voor X: iets genuanceerder dan eerste opzet.

**Why:** een ronde die niets plaatst door een vinkje levert niets op.

**How to apply:** nooit stoppen op het vinkje; plaats, of laat een concept achter. Zie [[feedback-instagram-reacties-populaire-posts]].

---

## -Users-danieldekoning-Downloads / feedback-instagram-reacties-populaire-posts

*28-11-2026*

Daniel (26-11-2026): de reageerronde reageert op Instagram te vaak op posts zonder reacties. Wissel af met populaire posts en optimaliseer reacties om bovenaan de comment-sectie te komen (kijk wat de bovenste reacties doen). Reacties op Indie Hackers terugkijken op bruikbare inzichten, alleen implementeren als het echt waarde toevoegt.

**Why:** reacties onder posts zonder bereik leveren weinig zichtbaarheid op.

**How to apply:** meng in elke ronde posts zonder reacties en populaire posts. Zie ook [[social-video-feedback-storytime]] voor de stijl van build-in-public posts.

---

## -Users-danieldekoning-Downloads / reference-sleutel-in-chat-roteren

*27-11-2026*

Daniel plakte op 27-11-2026 in een Omnivaleur-sessie een Gemini-API-sleutel in de chat (waarde hier bewust niet bewaard). Omdat hij in een transcript staat, hoort hij geroteerd te worden zodra dat kan.

**How to apply:** vraag bij gelegenheid of de sleutel al vervangen is; sla sleutels nooit in geheugen op, alleen in het daarvoor bedoelde sleutelbestand buiten git.

---

## -Users-danieldekoning-Downloads / feedback-klantmail-niet-afraden

*26-11-2026*

Daniel (26-11-2026), bij concepten voor leads/klanten: zinnen zoals "voor jou is er weinig extra ten opzichte van GoedGeplaatst, dus ik zou daarbij blijven" wil hij niet meer. Ook bij leads zonder budget zoekt hij een manier om waarde te bieden (bijv. referenties van andere verkopers die ze kennen) in plaats van af te haken.

**Why:** hij wil de klant niet wegsturen; elke lead is potentiële omzet of een referentie.
**How to apply:** schrijf nooit een mail die afraadt of naar een concurrent verwijst. Antwoord op de vraag, benoem wat Omnivaleur wel oplevert, en bied zo nodig een proefrol of testgebruiker aan. Zie ook [[feedback-maximale-autonomie]].

---

## -Users-danieldekoning-Downloads / nieuwe-mac-routines-herstellen

*25-11-2026*

Sinds 24-11-2026 werkt Daniel op een nieuwe Mac. Wat hij van de oude terug wil, in exact dezelfde vorm: de rechterbalk in de chat met lopende routines, de vastgezette chat die 3 tot 4 keer per dag reageert/engaget op Indie Hackers en Bluesky (X hoeft niet), en alle LaunchAgents/geplande taken. Hij wil dat Claude de volgende dag controleert of alles gedraaid heeft. Bekende hapering: reactieronde faalde 24-11 14:56 met "Chrome niet verbonden"; Chrome moet ingelogd en verbonden zijn.

**Why:** de migratie liet stil dingen wegvallen die hij niet zelf merkt.

**How to apply:** check na elke nieuwe-Mac-vraag of taken, LaunchAgents en Chrome-verbinding draaien en meld faalrondes. Zie [[feedback-maximale-autonomie]].

---

## -Users-danieldekoning-Projects-omnivaleur / feedback-actions-log-print

*03-12-2026*

logger.info in backend-code die vanuit een GitHub Actions-script draait (zoals scripts/generate_content.py) komt niet in de Actions-log: er is geen logging.basicConfig. Daardoor was tot 03-12-2026 niet te zien of de blogplanner Search Console-data kreeg.

**Why:** zonder zichtbaar bewijs bleef onduidelijk of de planner blind koos.
**How to apply:** wat je in de log moet kunnen nalezen (aantallen, overgeslagen items) met print schrijven, alleen aantallen want de repo is openbaar. Bewijzen met een oefenrun: `gh workflow run content-blog.yml -f dry_run=true`.

---

## -Users-danieldekoning-Projects-omnivaleur / feedback-videos-levendig-geen-telewinkel

*03-12-2026*

Daniel (03-12-2026, na NL week 49): de 3D-video's waren "heel promo-achtig en heel statisch op één plek", als een telewinkelreclame. Wil: laten zien wat er gezegd wordt (fototip = poppetje gaat naar buiten en maakt echt een foto), meerdere scènes/plekken, meer verschillende bewegingen, een storyline (niet altijd), entertaining om te kijken.

**Why:** kijkers moeten niet het gevoel hebben dat ze een reclame kijken; statische vertellers met labels voelen als promo.
**How to apply:** geldt voor EN en NL. Minstens twee plekken per video, actie in elk shot, tekstpillen spaarzaam. Regels in docs/routines/social-videos.md (De stijl). Zie [[feedback-video-bewegend-niet-stills]] en [[social-videos-3d]].

---

## -Users-danieldekoning-Projects-omnivaleur / feedback-nl-videos-dialoog-tempo

*03-12-2026*

Daniel (03-12-2026): beide video-lijnen (EN en NL) moeten "dezelfde nieuwste regels en skills" kennen. De NL-routine volgt `docs/routines/social-videos.md` volledig (skill cartoon-3d-short, 7 per week, zelf inplannen); de oude dialoog/poppenspel-stijl van 26-11 is vervallen. Wat blijft van 26-11: nooit een Engels script vertalen, altijd een eigen NL-verhaal.

**Why:** hij wil één systeem dat leert, niet twee die uit elkaar lopen; de NL-routine maakte op 03-12 nog video's in de oude stijl.
**How to apply:** verander je stijl of pijplijn in de EN-routine, dan geldt het ook voor NL; zet alleen echte NL-verschillen in `docs/routines/social-videos-nl.md`. Zie [[social-videos-3d]].

---

## -Users-danieldekoning-Projects-omnivaleur / mp-zoek-api-30-per-pagina

*03-12-2026*

Sinds uiterlijk eind november 2026 geeft de openbare zoek-API van Marktplaats en 2dehands (`/lrp/api/search`, `sellerIds[]`) hooguit 30 advertenties per aanvraag, ook als je limit=100 vraagt. Gemeten 03-12-2026 bij verkoper 7081476: stappen van 100 gaven 330 van 1072, stappen van 30 alle 1072.

**Why:** de nacontrole (stap 2c) meldde dagenlang "meting mislukt: openbare lijst onvolledig" bij elke klant, Goudlief kreeg 2394 valse 'weg', en `haal_advertenties` / `foto_controle._verkoperslijst` (verdwenen-detectie) / `mp_datums` zagen maar een derde van de lijst. Gerepareerd met `mp_enrich.PAGINA = 30` en `MAX_PAGINAS` afgeleid van 5000 rijen.

**How to apply:** pagineer nooit met een vaste stap groter dan wat een pagina echt teruggeeft; gebruik `mp_enrich.PAGINA`. Ziet een ronde opnieuw "openbare lijst onvolledig" bij ALLE klanten tegelijk, test dan eerst de paginagrootte (hoeveel rijen geeft limit=100 terug) voor je het als klant-eigen afdoet. Zie [[klantfouten-diep-zelf-oplossen]].

---

## -Users-danieldekoning-Projects-omnivaleur / feedback-nooit-commit-a

*03-12-2026*

Nooit `git commit -a`/`-am` in de omnivaleur-repo: de checkout bevat bijna altijd onafgemaakt werk van andere sessies, en main gaat direct live via Railway.

**Why:** 03-12-2026 nam `commit -am` voor één team-notesregel vijf codebestanden van een andere sessie mee naar main (teruggedraaid in 8469b110 voordat Railway het uitrolde).

**How to apply:** altijd `git add <pad>` + `git commit`, of `git commit <pad> -m`; voor een push `git show --stat HEAD` bekijken.

---

## -Users-danieldekoning-Projects-omnivaleur / project-social-videos-3d-stijl

*02-12-2026*

Daniel koos op 02-12-2026 de stijl van de skill cartoon-3d-short ("de perfecte stijl") als enige stijl voor de Engelse video's, mét Engelse ondertitels in één stijl. Verhaal moet voelen als een interessante video die toevallig bij reselling en Omnivaleur past; product pas in het laatste derde; CTA's wisselen zodat te testen valt welke het best werkt.

**Why:** eerdere stijlen (Flow, klei-explainer, blokkerig 3D) werden afgekeurd als AI-achtig of te statisch; de 3D-wereld met camera, diepte en geluid was het eerste wat hij "heel nice" vond.

**How to apply:** bouw nieuwe video's met `docs/video-3d-pijplijn.md` en `scripts/video/reseller3d/` (render ca. 8 min per video). Routine `docs/routines/social-videos.md` draait dinsdag, gebruikt `scripts/video/trend_scores.py` (backtest) en wisselt per test één factor. NL-routine blijft apart tot Daniel anders zegt. Zie [[feedback-explainer-videos-engels]] voor de taalregel.

---

## -Users-danieldekoning-Projects-omnivaleur / feedback-explainer-videos-engels

*02-12-2026*

Daniel zei op 02-12-2026 tijdens het maken van de eerste Flow-explainer: "De video's moeten in het Engels zijn."

**Why:** Het gaat om de explainer-reeks (reselling-tips en Omnivaleur-besparingen); ik had het eerste script in het Nederlands geschreven en 20 gratis Flow-credits verspild. Het botst met [[feedback-nl-videos-dialoog-tempo]], dus vraag bij een twijfelgeval kort of een nieuwe serie Engels of Nederlands is.

**How to apply:** Schrijf explainer-scripts en Flow-prompts voor Daniel standaard in het Engels. Controleer de taal vóór je op Goedkeuren (credits) klikt, want een Flow-dagbudget is 50 credits en niet terug te halen.

---

## -Users-danieldekoning-Projects-omnivaleur / feedback-video-bewegend-niet-stills

*02-12-2026*

Daniel (02-12-2026) keurde zes video's af die uit stilstaande AI-beelden met zoom en bijschriften bestonden, met een Engelse monoloog en verhaal dat niet klopte: "hele trage en stilstaande beelden", hij wil "een lopende video met animaties zoals de concurrenten".

**Why:** concurrenten (renno, nuri.sse, semigenius) hebben bewegende personages en een snelle dialoog; stills voelen als AI-slop en trekken geen reacties.
**How to apply:** altijd de regels van [[feedback-nl-videos-dialoog-tempo]] volgen (NL, eigen grap, dialoog met meerdere stemmen, 19 tot 26 s, ongeveer 1 shot per seconde, tempo 1,2) en per video een andere stijl. Pijplijn die dit levert: `scripts/video/puppet.py` (uitgeknipte personages praten, springen, reageren; camera knipt wijd/close/reactie; kaarten en echt dashboard springen in). Beelden komen gratis lokaal uit mflux (Z-Image-Turbo), uitknippen met rembg in `~/cut-venv`. Lokale image-to-video (LTX op Mac) is geprobeerd en verworpen: modeldownload 1 MB/s en rendertijd te lang. Zie [[social-videos-3d]].

**Aanvulling 02-12-2026 (tweede afkeuring):** het poppenspel (springen en schudden van uitgeknipte stills) is ook niet wat hij wil; hij wil echt bewegende clips zoals op Instagram. Eerst onderzoek en voorbeelden laten oordelen, daarna pas bouwen. Snelle feedbacklus: maximaal één korte proef (enkele seconden, minuten renderen) laten zien voor je meerdere video's rendert; niet lang renderen of nadenken. De dinsdagroutine (`omnivaleur-social-videos`) is ENGELS, de donderdagroutine NL; maak in deze sessie dus Engelse video's. Het oma-zolderverhaal vond hij goed (hergebruik als Engelse versie en als NL voor donderdag). Gratis bewegingsroutes uit onderzoek: Google Flow (Veo 3.1 Lite, 50 dagcredits, ca. 5 clips per dag, Google-help), Kling en Hailuo (dagcredits, bedragen verschillen per bron), Hedra voor pratende personages (freemium). Accounts aanmaken vraagt zijn toestemming.

**Proef 02-12-2026:** Google Flow (flow.google.com, ingelogd als het Omnivaleur-Google-account in Chrome Browser 1, privacy en welkomstvensters geaccepteerd, geen marketingmails) maakt via het agent-vak onderaan rechts een echte 8 s Ghibli-clip (Veo 3.1 Lite, 10 gratis credits, ca. 90 s, mond en gezichten bewegen, camera duwt in). Prompt in het agent-vak typen, Return, dan "Goedkeuren". Project: flow.google.com/project/9a73cf83-3624-4c95-aa50-29e5e75daad9. Wacht op zijn oordeel; downloaden vraagt zijn akkoord.

---

## -Users-danieldekoning-Projects-omnivaleur / feedback-concept-altijd-in-chat

*02-12-2026*

Bij elk conceptantwoord op een klant- of leadmail zet je de volledige conceptekst in de chat, ook als je hem ook bewaart met scripts/schrijfstijl_leren.py.

**Why:** Daniel (02-12-2026) zag het concept niet, omdat ik alleen "concept bewaard" meldde. Hij moet het hier kunnen lezen en direct kunnen kopiëren.

**How to apply:** Elke keer dat je een mailconcept schrijft of aanpast, de complete tekst in een citaatblok in het bericht. Nooit alleen verwijzen naar het opgeslagen bestand. Zie [[feedback-klant-niet-afraden]] voor de inhoudsregels.

---

## -Users-danieldekoning-Projects-omnivaleur / project-escalatie-telegram

*01-12-2026*

Daniel wil bereikt worden als een routine vastloopt of zijn hulp nodig is, ook met dichte Mac, gratis en gebundeld in één bericht. Twilio/bellen afgevallen (kost geld); gekozen: Telegram-bot `claudemedewerkerbot`, `scripts/escaleren.py`, zie `docs/escalatie.md` en `docs/escalatie-log.md`. Configuratie en tokens staan in `~/.omnivaleur/` (nooit in git of chat herhalen).

**Why:** hij is onderweg (bv. Roermond) met de laptop thuis dicht en wil niets missen, volledig transparant, kort en in simpele taal.
**How to apply:** elke routine geeft hartslag (`routine begin|klaar|mislukt`), meld alleen echte blokkades, schrijf eindberichten in hooguit 2 simpele zinnen zonder vaktaal. Zie [[feedback-klantfouten-diep-zelf-oplossen]] voor wat wél naar Daniel gaat.

---

## -Users-danieldekoning-Projects-omnivaleur / feedback-klantfouten-diep-zelf-oplossen

*29-11-2026*

Bij klantfouten kijk je verder dan Omnivaleur: de advertentie op Vinted, Marktplaats, 2dehands zelf (rubriek, kleur, maat, prijs, foto's), zo diep in het klantaccount als nodig tot het mechanisme bewezen is, en je fixt het volledig.

**Why:** Daniel (29-11-2026): jij ziet en fixt veel meer dan hij; actiepunten voor hem kosten alleen tijd.
**How to apply:** Escaleer alleen als er een mail verstuurd moet worden of een echte toestemming nodig is (verwijderen, geld, besluit). Houd "Mechanisme onbekend" niet als eindstand. Staat in docs/routines/klantfouten.md. Zie [[feedback-klant-niet-afraden]].

---

## -Users-danieldekoning-Projects-omnivaleur / social-videos-3d

*27-11-2026*

Daniel (25-11-2026): video's zoals goed scorende Instagram-animaties (1 shot per seconde, wisselende kamers, bewegende camera, stem met intonatie). Taal voorlopig Engels, absurd/grappig mag, duidelijke storyline, nooit AI-slop. Drie stijlen (A blocky, B toon, C real) naast elkaar zodat hij kan kiezen en de routine op meting naar de winnaar groeit.

Week 48: alle drie (-v2) door Daniel ingepland via Schedchie. Zijn rangorde: 1 C real-kevin, 2 B toon-midnight, 3 A blocky-hoodie. Hij is nog niet tevreden en verwacht stapsgewijze verbetering. Meting op dinsdag 01-12-2026 via Schedchie (TikTok niet gekoppeld, via Chrome), plus wekelijkse trendronde en bewuste afwisseling (helft winnaar, helft test).

**Why:** de 2D-video's scoorden visueel niet mee; de referenties hebben 3D, camerabeweging en tempo.
**How to apply:** gebruik `scripts/video/motion3d/` (recept in docs/video-recept.md, sectie 3D-pijplijn; voice via `genvoice_ts.py` met eleven_v3 en `tempo.py`; botsingen controleren met `chk.sh`). Python met audio-libs: `~/claude-animation-skills/kit/.venv/bin/python`. Bij moeilijke ontwerpvragen mag een adviseur (Opus of Fable) via Agent worden gevraagd; Daniel heeft dat toegestaan. Zie [[social-videos-animatie]].

**Gouden standaard (27-11-2026):** Daniel noemt de renno-video "It all comes down to willpower" het voorbeeld van wat hij wil (analogie, echte live dashboardbeelden, muziek, logica, overzicht). Ontleding in `docs/social-video-renno-ontleding.md`; toets elk script aan die principes.

**Werkwijze die Daniel goedkeurde (27-11-2026, "onthoud dit voor in de toekomst"):** bouw video's volgens de renno-ontleding (analogie, spiegel, echte geanimeerde dashboard-UI, kleurboog, rekwisieten, eindkaart), nooit zonder eigen controle op fouten: `render2.mjs audit` plus stills bekijken met `chk.sh` op botsende beelden, uitgerekte schermen of logo's en afgesneden stempels, en pas daarna leveren. Dashboard als livebeeld komt uit `dash-sale.html` en `cap_dash.mjs` (geen inlog nodig). Daniel is perfectionistisch: geen foute beelden, stem met wisselende intonatie (eleven_v3 tags), soms sneller. Noem bij elke video de ElevenLabs-kosten in tekens.

---

## -Users-danieldekoning-Projects-omnivaleur / reference-social-inspiratie-accounts

*26-11-2026*

Daniel (26-11-2026): nuri.sse, renno.app (voorbeeldreel DfVGqalBtz0, enige echte bedrijf), semigenius/reels, evt. unecessaryideas/reels. Lees stijl, snelheid, animatie en poppetjes af, alleen lezen in zijn Chrome; niet kopiëren. Van de andere weet hij niet of het bedrijven zijn, dus geen bewezen conversie. Zie [[feedback-nl-videos-dialoog-tempo]]. Daniel plant video 4, 5, 6 (sollicitatie, Sven, eten) in.

---

## -Users-danieldekoning-Projects-omnivaleur / feedback-klant-niet-afraden

*25-11-2026*

Daniel, 25-11-2026: zinnen als "Voor jou is er dan weinig extra ten opzichte van GoedGeplaatst, dus als dat goed werkt zou ik daarbij blijven" wil hij niet meer in klant- of leadmails.

**Why:** het praat een warme lead weg van de proef; eerlijk zijn gaat over feiten (wat kan niet), niet over een oordeel of de klant het nodig heeft.
**How to apply:** zeg wat Omnivaleur doet, kost en niet kan, nodig uit tot de gratis proef (ook naast een concurrent), en zet twijfel over geschiktheid alleen in het rapport aan Daniel. Staat ook in docs/schrijfstijl-daniel.md. Zie [[reference-elevenlabs-sleutel]] niet nodig; gerelateerd aan stijlregels in dat bestand.

---

## -Users-danieldekoning-Projects-omnivaleur / social-videos-animatie

*24-11-2026*

Daniel (24-11-2026): de video's hoeven niet hyperrealistisch, wel mooie, logische, pakkende animaties die de pijnpunten van Omnivaleur tonen en hoe die opgelost worden. Hij plaatst zelf wekelijks via Schedchie (TikTok erbij; TikTok is niet gekoppeld aan de connector, Facebook geblokkeerd).

**Why:** de oude 3D-poppetjes en tekstvideo's haalden bijna niets (2 oude posts, 1 tot 9 weergaven) en lieten zich als AI herkennen.

**How to apply:**
- Pijplijn staat in `scripts/video/motion/` (engine.js, kit.js, videos/<naam>.js), renderen met `V=<naam> node render2.mjs video out/<naam>.silent.mp4 30` (DOM-animatie, ±0,17 s per frame, 20 s ≈ 2 min). Elke video is een pure functie van de tijd; scènetijden komen uit de woordtiming van de stem (`at('woord')`).
- Stem: ElevenLabs TTS, model `eleven_multilingual_v2`, alleen de TTS-endpoint werkt met de sleutel (zie [[reference-elevenlabs-sleutel]]). Premade stem-id's werken: George JBFqnCBsd6RMkjVDRZzb, Rachel 21m00Tcm4TlvDq8ikWAM, Adam pNInz6obpgDQGcFmaJgB, Bella EXAVITQu4vr4xnSDxMaL, Josh TxGEqnHWrfWFTfGW9XjX. Kosten: ±240 tekens per video (gratis tegoed volstaat).
- Woordtiming via `kit/words.py <mp3> <script.txt>` met de kit-venv; geluid via `audio2.py` (bed + zachte effecten uit de scenecues) en `mix2.sh` (twee-pass loudnorm naar -14 LUFS, piek onder -1,5 dBTP).
- Gebruik echte logo's (assets/) en het echte dashboard (crop uit `frontend/assets/dashboard/*.webp`, oud maar echt).
- Slop-check blijft: een Nederlands script geeft altijd rood op 'geen samentrekking' (Engelse regel), dat is een vals alarm.

---

## -Users-danieldekoning-Projects-omnivaleur / reference-elevenlabs-sleutel

*24-11-2026*

Daniel gaf de sleutel op 24-11-2026; opgeslagen buiten de repo. Alleen recht text_to_speech (voices_read en user_read geven 401), TTS getest: werkt. Gebruik voor social video's (zie [[social-videos-animatie]]). Nooit in chat, git of logs herhalen.

---
