# Social video's maken en bijsturen (wekelijks, dinsdag)

## Werkwijze sinds 24-12-2026 (gaat voor alles hieronder, EN en NL)
Daniel, 24-12: de blok-, stick-, chat- en tekstvideo's zijn "AI slop" en zijn uit de planning gehaald. Zijn eigen opnames (Revaleur, magazijn) ook niet gebruiken.
Over de stijl van "Vaste prijs": "Ik ben hier wel fan van, maar zorg er wel voor dat je variatie blijft inbouwen", "af en toe ook heel subtiel omnivaleur erin", en
"verwerk dit in de routine dat ik het in deze stijl wil".

**De stijl (vast)**
1. 3 tot 5 per week, liever een goede dan zeven matige. Alleen de pijplijn `scripts/video/kast/`. Niet meer: `poly3d`, `stick2d`, de kamer uit `reseller3d`.
2. **Alles wat gezegd wordt is te zien**, op het moment dat het gezegd wordt. De beste grappen zitten in het verschil: hij zegt "ben onderweg" en ligt in bad.
3. **Elke wending een andere plek**, elke 1 tot 2 s een nieuw shot. Handen pakken dingen echt vast. Geen twee shots met dezelfde houding.
4. **Verhaal:** herkenbaar in zin 1, elke stap volgt uit de vorige, het slot keert zin 1 om en krijgt twee seconden stilte. 22 tot 40 s. Zie `docs/social-video-humor-gids.md`.
5. **Rustig spreektempo:** 2,8 tot 3,5 woorden per seconde (`stem.py` toont het). Daniel vond 4 "heel snel". Dus `TEMPO=1.0`, bij een gehaaste opname 0,90 tot 0,95, langste stilte 0,34 s.

**De grap (verplicht, vóór alles)**: Daniel, 24-12: de humor is "nog steeds niet helemaal hoe het moet zijn" en "komt de hele tijd op hetzelfde neer". Volg "24-12-2026" bovenaan
`docs/social-video-humor-gids.md`: elke video in een week een andere motor, de hoofdfiguur doet zelf iets doms, het slot wisselt, en alles eerst op papier in `docs/social-video-grappen.md`.
Bouw eerst de ideeën die Daniel daar goedkeurde. Heeft hij niets gezegd, kies dan zelf en ga door. Zet `motor` in `scripts.json` en in de kolom `format` van het meetbestand (bijvoorbeeld
`DOCU/verkeerd-genre`), en meet per motor hoe vaak een video gedeeld wordt per weergave.

**Variatie (verplicht)**: elke video in een week verschilt van de vorige op minstens drie van deze vijf. Zet verschillende vormen na elkaar in de planning.
| Vertelvorm | Hoofdfiguur | Wereld | Stem (Gemini) | Toon |
|---|---|---|---|---|
| je-verhaal (kast, bank, mok) | verkoper tegen Henk | straat, zee, rechtbank | Achird | verontwaardigd |
| natuurdocumentaire (natuur) | "de reseller" als dier | oerwoud met kledingrekken | Algenib | fluisterend |
| voorwerp vertelt zelf (trui) | een trui met een gezicht | park, akker, sneeuw, lucht | Puck | warm, zielig |
| AFGEKEURD 25-12, niet gebruiken: gesprek met twee stemmen (schuur, oma), `sprekers` en `wie` in `scripts.json` | stel, moeder en zoon | tuin bij nacht, eetkamer | Kore met Achird of Puck | betrapt, droog |
| weekdagen, kind vertelt (mama) | moeder en vader | huis dat leger wordt | Fenrir | doodkalm |
Hoogstens een je-verhaal met Henk op elke drie video's. Bedenk elke week minstens een NIEUWE vorm en zet hem in deze tabel. Nog niet gebruikt: sportcommentaar, sprookje,
rampenfilm, rechtszaak, kookprogramma, quiz, detective, handleiding, nieuwsuitzending, brief aan een koper, dagboek van een kat, twee concurrenten.
Hergebruik figuren als running gag (Henk mag even langskomen), nooit een heel verhaal.

**Tweede lijn, alleen als Daniel erom vraagt: ik-vorm met eigen beelden en stem.** Daniel, 24-12: een video zoals zijn "Tijd om tijd te besparen", met andere beelden en een ander script, "let op de
snelheid". Hiervoor mogen zijn Drive-beelden wél (map Social Media / B Roll). Code: `scripts/video/ikvorm/` (`stem.py` maakt de stem lokaal met Chatterbox in `~/tts-lokaal`, `kies.py` kiest per zin de
duidelijkste opname, `montage.py` monteert; `voorbeeld-script.json` toont de opzet). De stem lijkt op die van Daniel en is alleen voor zijn eigen video's. Zijn verhaal moet waar zijn: hij is de maker, dus
nooit "toen kwam ik Omnivaleur tegen". Geen gezicht, geen leesbare adreslabels. Eerste versie afgekeurd (24-12): "niet menselijk genoeg", "meer enthousiasme, uitbundigheid, vooral uitdrukking in de hook". Les: gebruik als stemvoorbeeld zijn ECHTE stem
(`~/tts-lokaal/tijd/ref-echt.wav`, uit de Video Pitch van 10-08-2026), nooit de oude kloon, die lag vijf halve tonen te hoog. Schrijf spreektaal met uitroepen ("Nee joh!", "Hup!"), begin met een
emotie en niet met een uitleg, `exaggeration` 0,8 tot 1,3. Neem elke zin twee keer op en de haak drie keer, en laat Daniel de haak kiezen.
**Stem sinds 24-12-2026 (Daniel: "gebruik gewoon normale nederlandse stem ipv mijn stem"):** geen kloon van zijn stem meer, wel een gewone Nederlandse Gemini-stem (Achird). Neem de hele tekst in één
opname op met `scripts/video/ikvorm/gemini_heel.py`, haal de woordtijden op met `lijn.py` en zet `"heel": "<opname.wav>"` in het script. Modellen met een eigen gratis limiet:
`gemini-2.5-flash-preview-tts` en `gemini-3.1-flash-tts-preview`.
**Stijl sinds 25-12-2026 (Daniel stuurde "Tijd om rijk te worden" als voorbeeld: "constante captions in die style en wat minder overdreven"):** praten zoals in een spraakbericht aan een vriend, geen
uitroepen, geen zooms, geen geluidseffecten, lange rustige shots. `"stijl": "woord"` zet steeds een woord in beeld, klein en wit, de hele video door; `haak` is de donkere balk met een grapje en een emoji.
Voorbeeld: `scripts/video/ikvorm/voorbeeld-script.json`. Dit vervangt de uitbundige toon hierboven.
**Variant met een verzonnen persoon in selfiestijl (op zijn verzoek, 25-12):** Google Flow, eerst twee foto's van dezelfde persoon (kost geen tegoed), daarna clips van 8 s met zo'n foto als startbeeld (Veo 3.1
Lite, 10 van de 50 gratis dagpunten per clip, 22 tot 28 woorden per clip). Een clip als proef, dan pas de rest. Plakken met `persoon.py`, monteren met `montage.py` en `"basis": true`; voorbeeld in
`voorbeeld-persoon.json`. Regels: nooit een bestaand mens namaken, de persoon doet zich niet voor als klant en noemt geen eigen resultaten, en bij het plaatsen gaat het AI-label aan (YouTube, TikTok, Instagram).

**Omnivaleur: af en toe en heel subtiel.** Hoogstens 1 op de 3 video's. Alleen in beeld, klein en als onderdeel van de grap (het scherm van het slimme exemplaar, de tablet van
mama), nooit in de gesproken tekst, geen eindkaart, geen aanbieding. Voorbeelden: `natuur.ts` en `mama.ts`. De rest heeft geen product.

**Maken**
- `kit.ts` (figuren; `brow` + is bezorgd, - is boos), `basis.ts` (decorstukken, licht, camera, `zet` voor voorwerpen, `shot` op woordtijden), per verhaal een klasse.
- Tekst als `nl-<naam>` in `reseller3d/scripts.json` (met `stem` en een eigen `regie`) -> `mkvoice_gemini.py nl-<naam>` (weigert een verkeerd accent; `HERGEBRUIK=1` geeft een
  ander tempo zonder tegoed; gratis tegoed is 3 per minuut en 10 per dag per model, dus spaar pogingen) -> `stem.py <naam>` -> klasse, aanmelden in `Kast.tsx`, geluiden in `geluid.py` -> `proef.sh <naam>` -> `maak.sh` of `alles.sh`.
- Gesprek met twee stemmen werkt sinds 25-12: het model leest de regie vaak hardop voor, het script knipt dat weg. Controleer wie wat zegt met een stemherkenner (`VoiceEncoder` van Chatterbox in `~/tts-lokaal/.venv`),
  toonhoogte alleen is te onzeker. Schedchie-koppeling weg? Plan in via schedchie.com in Daniels Chrome: bestaande post openen, Duplicate, tekst, hashtags, video (onder 10 MB), datum en YouTube-titel wijzigen.
- Nakijken: alle contactbladen. Niemand half buiten beeld, bordjes en prijzen boven de ondertitel (69% van de hoogte), wenkbrauwen passen bij de emotie. Nooit iemand met een
  donkere huid als "dier" of als dader neerzetten. Schrijf de stem terug met faster-whisper en kijk of de zinnen kloppen.
- Hoogstens twee renders tegelijk, met drie bleef er een hangen. Daniel ziet elke nieuwe STIJL eerst; verhalen in deze stijl plan je zelf in op lege dagen.
Bewijs en cijfers: `docs/social-video-trends-onderzoek.md`, 24-12. Nooit een verzonnen verhaal "gebaseerd op een waar verhaal" noemen.

## Werkwijze sinds 13-12-2026 (deel A, het vooronderzoek, geldt nog; de mix en de blokstijl in deel B zijn VERVALLEN op 24-12-2026)

Daniel, 13-12: "nu is het concept constant hetzelfde. Meer kijken naar virale hooks, beter vooronderzoek op TikTok-trends,
Google Trends en Instagram, afwisselen tussen de beste geanimeerde video's en realistische content, en de beste content publiceren."

### A. Vooronderzoek, elke run, vóór je iets maakt (ongeveer 20 minuten, alleen lezen)
Regio NL/BE voor de Nederlandse lijn, Engels (US/UK) voor de Engelse. Noteer de uitkomst in `docs/social-video-trends-onderzoek.md`
(nieuwste bovenaan: datum, wat je zag, welke 3 tot 5 hooks je daaruit haalt, welke trend je overslaat en waarom).
1. **TikTok** (Chrome): zoek op 4 tot 6 termen (bijv. vinted verkopen, kringloop vondsten, marktplaats, thrift flip, reseller).
   Haal per resultaat weergaven, datum, lengte, tekst en geluid uit de videopagina (JSON in `__UNIVERSAL_DATA_FOR_REHYDRATION__`,
   haal links en vraagtekens uit de tekst, anders blokkeert de browsertool de uitvoer). Alleen de laatste 90 dagen telt.
2. **TikTok via Schedchie:** `lookup_platform_options` kind `tiktok_trending` en `tiktok_hashtags`, en `tiktok_music`
   (country NL of US, 7DAY) voor het geluid. De zoektermenlijst kan leeg zijn; dat is geen fout.
3. **Google:** `trends.google.com/trending?geo=NL` en de zoeksuggesties van Google en YouTube
   (`suggestqueries.google.com/complete/search?client=firefox&hl=nl&gl=nl&q=...`, met `&ds=yt` voor YouTube).
4. **Instagram** (Chrome): `instagram.com/explore/search/keyword/?q=...` en noteer de openingsteksten die je ziet.
5. Trendblogs (WebSearch) alleen als aanwijzing: ze zijn algemeen en vaak onnauwkeurig.
Neem de vorm van een hook over, nooit de woorden of het verhaal van een ander. Geen verzonnen bedragen, verdiensten of klanten.

### B. VERVALLEN op 24-12-2026: de mix van 7 per week (EN en NL)
Alle 7 zijn geanimeerd (Daniel, 17-12: twee video's met AI-beelden en AI-stem afgekeurd, "heel erg AI-achtig"). Geen
gegenereerde beelden of gegenereerde "mens"-voice-over. Realistisch komt pas terug met echt door een mens gefilmde beelden.
- **Minstens 3 van de 7 in de blokstijl** (hieronder), in beide talen, elke week. Daniel, 17-12: "deze zijn top" en "zorg er
  ook voor dat zowel deze als de Engelse routine deze soort video's meenemen". De andere 4 in de reseller-stijl of een andere
  geanimeerde vorm; om en om, nooit twee keer dezelfde vorm in een week.
- Volgorde van kiezen na meting: aanmeldingen, dan gedeeld en bewaard, kijktijd, weergaven. Wint de blokstijl, dan meer ervan.
- Elke video is een grap met een verhaal: kleine herkenbare aanleiding, elke beat erger, slot roept het begin terug. De grap
  is in beeld te zien, niet alleen gezegd. Klaar gerenderde, nooit geplaatste video's gaan eerst (niet de afgekeurde).

#### VERVALLEN: de blokstijl (goedgekeurd 17-12, afgekeurd 24-12)
- **Opzet:** één verteller die "je" / "you" zegt, geen dialoogjes. Eén avond met een inzet en een strenge tegenspeler met
  "één regel", elke zin erger, absurde concrete dingen, tijdstippen, een slechte leugen, het product midden in het verhaal,
  een slot dat terugslaat. Licht grof mag ("teringhandel", "fucking"). Elke video een nieuw verhaal; niets overnemen van
  het voorbeeldfilmpje of van onze eerdere video's. EN is een eigen verhaal, geen vertaling van NL.
- **Lengte:** 40 tot 75 s (dit gaat voor de kortere norm van de andere stijl).
- **Stem:** om en om `callum` en `dex` (Brian), in één take (`eentake`), tempo 1,2, stiltes ingekort (`maxpauze` 0,22).
  Geen achtergrondmuziek, wel geluidseffecten. Brian zegt "absoluut genie" verkeerd.
- **Maken** (`scripts/video/poly3d/`): nieuw bestand `videos<N>.py`, namen `nl-...` of `en-...`, en onderaan `videos.py`
  importeren. Voorbeelden: `videos8.py` (NL, helper `maak`), `videos_en.py` (EN, helper `blok_en`, alleen een opzet, nooit
  plaatsen). Bouwen: `/usr/local/bin/python3 build.py <naam>`, nakijken: `./stills.sh <naam>` (alle beelden bekijken),
  renderen: `./render.sh <naam>` -> `~/shorts-3d/out/p/<naam>-final.mp4`. Transcribeer de mix met faster-whisper en
  herschrijf zinnen die verkeerd uit de stem komen.
- **Telefoonschermen:** `nieuw:<emoji>|titel|tekst`, `meld:kop~regel|...`, `adv:...`. Bij `lang='en'` zijn de knoppen
  Engels. `form`, `omni`, `plat`, `verkocht` en `gratis` zijn Nederlands: niet in Engelse video's gebruiken.
- **Feiten:** NL noemt Vinted, Marktplaats, 2dehands en euro's, eindkaart "Omnivaleur. 7 dagen gratis."; EN noemt Vinted en
  eBay en ponden of dollars, eindkaart "Omnivaleur. 7 days free." Geen verzonnen klanten of verdiensten als belofte.
- **Plaatsen:** YouTube categorie 23, geen AI-label, verder de vaste instellingen. Metingen met `stijl` = `3d-blok`.

### B2. Variatie en testen (Daniel, 22-12-2026; gaat voor B als ze botsen)
Daniel: de eerste week met vijf blokvideo's was "eentonig": steeds dezelfde opzet (iemand met één regel, een telefoon, een
slot dat terugslaat). Blijf dus niet bij één vorm of één animatiestijl.
- **Per week minstens drie verschillende animatiewerelden of vormen.** De blokstijl (poly3d) is er één van, de reseller3d-wereld
  (platte poppetjes, `scripts/video/reseller3d/`, andere stem, andere plekken) een tweede. Nieuwe poppetjes, nieuwe plekken en
  nieuwe vormen (commentator, lijst, mythe, rechtszaal, kookshow, POV van een voorwerp, reeks) zijn welkom; bouw ze zelf.
- **Het "één regel"-sjabloon hoogstens twee keer per week.** Daarnaast andere verhaalvormen, andere hooks (GETAL, VRAAG, FEIT,
  RESULTAAT, ABSURD), andere pijnpunten (prijs, verzenden, foto's, overzicht) en andere CTA's (delen, volgen, proef).
- **Elke week meerdere variabelen testen, één per video** ten opzichte van de winnende combinatie: vorm, hook, stem, lengte, pijnpunt,
  CTA, wereld. Zet per video in het CSV welke variabele de test is. Alleen verschillen op één factor tellen als conclusie.
- **Lengte op data:** 30 tot 45 s scoort het best, onder 30 s slecht (week 52). Blokverhalen van 55 tot 60 s zijn te lang tenzij het
  verhaal het draagt; mik op 40 tot 45.
- **Kijk elke run bij andere kanalen** hoe zij het doen (minstens 5 accounts of video's: vorm, tempo, hook, hoe de grap landt) en noteer de
  vorm, niet de woorden. Bronnen die werken: Schedchie `lookup_platform_options` met `tiktok_trending` (query "reselling", "vinted")
  en `tiktok_hashtags` (week 53: #vintedtips, #vintedseller, #vintedhaul en #vintedfinds hebben miljarden weergaven; gebruik ze op
  TikTok), Google- en YouTube-suggesties, en de browser. De luistertools van Schedchie (`search_public_posts`, `watch_profile`) vragen
  het Ultra-abonnement en doen het nu niet. Lukt TikTok of Instagram niet (CAPTCHA), schrijf dat in het onderzoeksbestand en pak een
  andere bron; sla de stap nooit stil over.
- **Drive:** de koppeling neemt hoogstens 7 MB per bestand, dus de mp4's kunnen daar niet door Claude in. Maak de weekmap aan
  (`Social media video's Claude/Week WW`) en zet in het rapport een actiepunt dat Daniel de map `~/Downloads/omnivaleur-week-WW/` erin zet.

### B3. Nieuwe stijl: 2D-stickfiguren, gekopieerd van wat viraal gaat (Daniel, 22-12-2026: "je mag best kopiëren")
Onderzoek op Instagram (zie `docs/social-video-trends-onderzoek.md`, 22-12 later): de grootste storytime-animaties zijn 2D (stickfiguren, platte
tekeningen) en winnen met **vorm en premisse**, niet met 3D. Daarom een tweede motor: `scripts/video/stick2d/` (`Stick.tsx` in Remotion,
`stick_specs.py` voor de shotlijsten, compositie `S-<naam>`; tekst, stem en geluid via dezelfde `scripts.json`, `mkvoice3.py` en `audio3d.py`).
Renderen duurt ongeveer 30 s per video (3D: 8 minuten): `COMPPREFIX=S bash scripts/video/reseller3d/render_all.sh <naam>`.
Te kopiëren vormen (vorm, nooit woorden of verhaal van een ander), elke week minstens twee uit deze lijst:
1. **REGELS-serie** ("Night 1 of 7. Rule 2: never answer a buyer after 3 AM"; oddhourtales 216K likes): dagnummer, regel, cliffhanger; maak er een reeks van.
2. **Dilemma** ("What would you do?" / "SELL or TELL?"; Stick Motion 196K likes en 6K reacties): vraag als laatste beeld, CTA reageren; meet reacties.
3. **Why X keep Y** (Ricks Clips 377K likes): nieuwsgierigheidsvraag, uitleg, product pas in de laatste regel.
4. **Wat-als-premisse** in zin 1 ("A year in a coma, $10,000 in the bank..."; Stickfall 134K) en **getal-in-de-hook** ("He offered $85, then showed up with $40").
5. **Reactie-woord als CTA** ("comment hoodie for access", supply.mp4 28K likes): alleen als Daniel het vervolg kan sturen.
6. **Aflevering-reeks** ("Ep. 32 | Clearance Moves", Strange Shifts) en **Day 1 / This was Kevin**-voortgang.
Concurrenten die al in de niche zitten (kijk elke run wat zij nieuw doen): SaleLinx ("Sold the same hoodie twice. Again."), Dayscent, Strange Shifts, Niko.
Nieuwe poppetjes, decors en gebaren bouw je in `Stick.tsx`; je mag ook een derde motor bouwen als een vorm dat vraagt. Gebruik alle skills die helpen
(`hook-master`, `viral-scout`, `visual-match`, `cartoon-3d-short`) en laat de hooks langs `four-failures-check` lopen voor je rendert.


**TikTok in Chrome (Daniel, 22-12-2026: ja, elke run).** Naast Instagram bekijk je elke run TikTok in Daniels Chrome (`mcp__claude-in-chrome__*`, hij is ingelogd en geeft toestemming): zoek "reseller animation", "storytime animation", "vinted" en bekijk per zoekterm de bovenste 10 video's (volgers, likes, reacties, vorm, hook, lengte). Komt er een CAPTCHA, los die niet op: noteer het en ga door met Instagram. Leg de patronen vast in `docs/social-video-trends-onderzoek.md`, sluit je tabblad daarna en log nooit uit.

### C. Realistisch maken (nu niet in gebruik, zie B)
Clips: `cd ~/freefield && npm run -s app -- video-t2v --set "prompt=..." --set duration=4 --set enhance=false --set "aspect=9:16 (Portrait Widescreen)" --set seed=N --out ~/Downloads/omnivaleur-ugc/clips/<naam>`
(Freefield op Modal; 30 dollar gratis per maand, hoogstens 20 clips per run). Sluit elke prompt af met: "Vertical amateur iPhone video,
first person POV, handheld shake, quick clumsy movements, slight motion blur, no faces, nobody talks". Bekijk van elke clip een
contactsheet en gooi mislukte weg. Montage: `scripts/video/montage_vormen.py` en `montage_ugc.py` (app-opname: `ugc_app_opname.py`).
Geen leesbare schermen of merken van anderen in beeld; tekst zet je er zelf overheen.

### D. Geluid en plaatsen
- Alleen voor echt gefilmd materiaal (nu niet in gebruik). Realistisch: twee bestanden. Instagram en YouTube met vrije muziek in het bestand (`~/shorts-3d/reseller-short/music/`);
  TikTok zonder muziek, met `tiktok_music_id` uit `tiktok_music` (music_volume 80, original_volume 40). Daarom 2 posts per dag.
- Realistisch = AI-label aan: `tiktok_is_aigc`, `instagram_is_ai_generated`, `youtube_containsSyntheticMedia` true. Geanimeerd uit.
- Kijk eerst met `list_posts` welke dagen al gevuld zijn en plan alleen lege dagen, nooit dubbel.
- Meetrij per video in het CSV met `stijl` = `ugc-pov` of `3d-reseller`, zodat `trend_scores.py` de twee vergelijkt.

Opdracht van Daniel, 10-11-2026, herzien op 02-12-2026 (sinds 13-12 geldt dit voor het geanimeerde deel): **één uniforme stijl** voor de geanimeerde video's, de "platte poppetjes in een 3D-wereld"-stijl
(skill `cartoon-3d-short`, onze eigen reseller-wereld), elke dinsdag een nieuwe reeks, en een systeem dat over de lange termijn leert welke
**CTA, hook, verhaalvorm en welk pijnpunt** het best werkt en dat zichzelf teruggetoetst (backtest) op echt resultaat.
Het gaat niet om views alleen: het doel is dat mensen aanmelden en betalen. Het mag nooit als AI-slop voelen: een echt verhaal met een echt
pijnpunt, een kijker die denkt "dit is gewoon een leuke video", en pas laat het product.
Sinds 03-12-2026 (30-dagenplan, `docs/social-30-dagenplan.md`, Daniel: "ja, bouw het"): **7 video's per week, één per dag**, en Claude plant zelf in via Schedchie
(Instagram, Facebook (als reel, account 1191739840690886, sinds 17-12), Pinterest, Threads, Bluesky, en TikTok/YouTube waar de lopende test zegt "via Schedchie"). Wat met de hand moet, gaat via de dagplanning naar Daniel
(`scripts/social_dagbericht.py plan`), die het elke ochtend om 09:00 in Telegram krijgt (routine `social-dagbericht.md`). Video naar Schedchie: `scripts/social_upload.py link`
-> `upload_media` met `url` -> `schedule_post`, daarna `social_upload.py opruimen`. Instellingen zoals de vorige posts: YouTube public, Made for kids NEE, categorie 27;
TikTok privacy null en contentvermelding eigen merk aan; geen AI-labels (cartoon, geen realistische AI-beelden), Pinterest bord 1113092932843699289. Plaatstijd 16:00.

De Nederlandse routine (`social-videos-nl.md`, donderdag) volgt sinds 03-12-2026 deze routine volledig (Daniel: "allebei dezelfde nieuwste regels en skills").
Verander je hier iets aan stijl, pijplijn of regels, dan geldt het ook voor NL; zet alleen wat echt NL-specifiek is in `social-videos-nl.md`.

## Wat Daniel toestond
- Groei bijsturen waar dat nodig is (onderwerp, hoek, openingszin, tempo, vorm, plaatstijd).
- Zijn eigen dashboardaccount mag in beeld, ook met echte cijfers (10-11-2026). Niemand typt de link over: mensen gaan via de bio.
- Ondertitels altijd, in het Engels, in één vaste stijl (02-12-2026). Taal: Engels, tenzij Daniel anders zegt.

## De reseller-stijl (de tweede stijl; de blokstijl staat in Werkwijze B en heeft eigen stem, lengte en geen muziek)
**Levendig, geen telewinkel (Daniel, 03-12-2026, na NL week 49):** "heel promo-achtig en heel statisch op één plek"; hij wil dat het
entertaining is om naar te kijken en niet voelt als een Tommy Teleshopping-reclame. Regels vanaf nu, voor EN en NL:
- **Laat zien wat je zegt.** Gaat het over een foto maken, dan pakt het poppetje een telefoon, hangt de trui op, loopt naar buiten en maakt de foto.
  Gaat het over versturen, dan loopt het naar het postpunt. Geen poppetje dat op het kleed staat te vertellen terwijl er labels verschijnen.
- **Meerdere plekken per video** (minstens twee, liefst drie): kamer, straat of park, postpunt, kringloop of markt, bank of bed, keuken. Zolang er
  nog geen buitenset is: bouw die eerst (in `~/shorts-3d/src/videos/reseller/set.ts`, zelfde inktlook) voor je nieuwe video's maakt.
- **Beweging:** elke shot heeft actie (lopen, binnenkomen, zitten, iets oppakken, iets aangeven, schrikken, dansen), nooit twee shots achter elkaar
  van een stilstaand poppetje op dezelfde plek. Camera volgt de actie.
- **Verhaal boven verkoop:** de meeste video's zijn een scène of storyline (soms een reeks met vaste personages), niet altijd. Tekstpillen spaarzaam
  (hoogstens één per twee shots); schermen alleen als het verhaal er om vraagt. Promo-niveau 2 blijft hoogstens twee van de zeven.
- Kwaliteitspoort: wie de stills naast elkaar legt, moet minstens twee plekken en geen twee identieke houdingen achter elkaar zien.

- Eén wereld: de kamer van de reseller (`scripts/video/reseller3d/`, Remotion-project in `~/shorts-3d`, recept in `docs/video-3d-pijplijn.md`).
  Variatie zit in kleurenpalet van de kamer (a tot d), hoofdpersoon (Jay, Jade, Sam, Mina), schermen en verhaal, niet in de techniek.
- Eén ondertitelstijl (`captions.tsx`): witte hoofdletters, dikke donkere rand, drie tot vier woorden, het gesproken woord geel.
- Eén stem (ElevenLabs v3 "josh", emotietags per zin), muziek en geluidseffecten in code gemaakt (`audio3d.py`), -15 LUFS.
- Product pas in het laatste derde: eerst een herkenbaar verhaal, dan één scène met het echte soort scherm (listing met kanaalchips,
  margecalculator, voortgang, stale stock), dan de oproep. Nooit "Omnivaleur" als werkwoord ("crosslisten" is de actie).
- Tempo (Daniel, 02-12-2026: "mag sneller"): 25 tot 40 seconden, stem 12% sneller (`mkvoice3.py` TEMPO 1,12), pauzes 0,14 s, een snede ongeveer elke 2,5 seconde (bij een lange zin twee shots), haak in de eerste 1,5 seconde, 9:16, 1080x1920.
- Muziek (Daniel: "afwisselend en passend, niet AI-herkend", 02-12-2026): echte nummers met een vrije licentie uit `~/shorts-3d/reseller-short/music/` (lijst en regels in `docs/video-3d-pijplijn.md`, onderdeel Echte muziek), per video een ander nummer dat bij het verhaal past; de zelfgemaakte muziek van `music3d.py` alleen als noodoplossing. Nieuwe nummers downloaden alleen met Daniels toestemming: zet dan in het rapport een actiepunt met vier voorgestelde nummers. Zet het nummer in het CSV (`music`).
- Promo-niveau (Daniel: "minder promo-achtig"): kolom `promo`. 0 = puur waarde (resellertip of storytime, Omnivaleur komt niet voor, eindigt op volgen of delen), 1 = zacht (Omnivaleur komt even in beeld als oplossing, geen aanbieding), 2 = direct (proef-CTA). Van de zeven video's per week hoogstens twee met promo 2 en minstens twee met promo 0; het leersysteem meet of promo 0 volgers en bereik wint en promo 2 aanmeldingen, zodat de verhouding op data gaat in plaats van op gevoel.

## Stap 1: meten wat vorige week deed
Alleen lezen. Daniel is in Chrome ingelogd (Claude in Chrome); voer nooit wachtwoorden in.
0. Schedchie eerst via de API: `https://api.schedchie.com/v1`, sleutel in `~/.omnivaleur/schedchie-key.txt` (alleen lezen; Daniel maakt hem aan onder AI assistants, API keys,
   pas na zijn eerste betaalde factuur). Header `Authorization: Bearer <sleutel>`, `GET /v1/me` om te testen, `GET /v1/posts` voor plaatsdatums, analytics-pad in
   `https://www.schedchie.com/developers/openapi.v1.json`. Limieten 120 per minuut, 60 ongecachte leesvragen per uur, 5 minuten cache. Zonder sleutel of bij een fout: de
   Schedchie-webinterface in Daniels Chrome (Analytics per platform en per post). Ontbreekt het bestand: één actiepunt "Schedchie-sleutel aanmaken", niet doorvragen.
1. Per platform, per video van vorige week (en de weken ervoor): YouTube Studio (weergaven, gemiddelde kijkduur, percentage bekeken, abonnees), Instagram Insights (bereik,
   kijktijd, opgeslagen, gedeeld, volgers erbij), TikTok-analytics (weergaven, kijktijd, volledig bekeken, delen), Threads en Pinterest (weergaven, opslagen, lage prioriteit).
2. Verkeer en aanmeldingen per platform via de vaste korte links (`/ig`, `/tt`, `/yt`, `/pin`, `/th`): `backend/services/ga4.py` (`traffic_sources`, `by_day`,
   `keyEvents:sign_up`). Betalende klanten per `utm_source` staan bij de aanmeldingen in Supabase. Een lege of nul-uitkomst is eerst verdacht: controleer de meting zelf.
3. Koppel per video: plaatsdatum, platform, pijnpunt, vorm, hook, CTA aan de cijfers van die dagen. De link zit in de bio, dus je meet verkeer per platform en per dag, niet per
   video. Schrijf een video alleen toe aan aanmeldingen als de data dat dragen (sprong de dag na plaatsen, niet bij andere video's op dat platform). Anders "niet te bewijzen".

## Stap 2: voorbeelden en trends (alleen lezen)
Elke week in Daniels Chrome (Instagram, TikTok, YouTube Shorts, Google Trends, TikTok Creative Center): 5 tot 8 accounts met 3D- of cartoonverhalen (renno.app, semigenius,
nieuwe opkomers) en wat nu scoort: haak, tempo, onderwerp, einde. Kies één of twee trends die natuurlijk aan een reseller-pijn vast kunnen (geen geforceerde meme, geen echte
personen, niets wat Omnivaleur iets laat beloven wat niet klopt). Bruikbare extra bronnen: Search Console (`backend/services/search_console.py`) en GA4 (`ga4.py`: `top_pages`,
`social_posts`) voor wat bezoekers nu aanspreekt. Noteer in `docs/social-video-leerlog.md` wat je zag en gebruikte. Trendgeluid uit een platformbibliotheek kan alleen Daniel
onder de video zetten: noem het dan in het .txt-bestand; de video klopt ook zonder.

**Lange YouTube-video's (sinds 22-12-2026):** meet ook de video's onder "Geplaatst" in `docs/youtube-longform.md` (kijkers na 30 seconden, gemiddelde kijktijd,
klikpercentage, aanmeldingen per campagne), zet de cijfers daar neer en voer de open punten uit die er staan.

## Stap 3: meetdata vastleggen en kiezen (het leersysteem)
1. Zet elke gemeten plaatsing in `docs/social-video-metingen.csv`. Kolommen die bij het maken al zijn ingevuld: `format` (verhaalvorm), `hook_type`, `voice`, `lengte_s`,
   `cta`, `pain`, `promo`, `music`, `stijl`. Waardenlijsten: `docs/social-video-formats.md`. Een plaatsing zonder platform is een geplande, nog niet gemeten rij.
2. Draai `python3 scripts/video/format_scores.py` (score per format, hook en stem) en **`python3 scripts/video/trend_scores.py --schrijf --aantal 4`**
   (langetermijn: per factor, met tijdverval, betrouwbaarheidsinterval en **backtest**; schrijft `docs/social-video-trends.md`).
3. Lees de backtest eerst. Voorspelt het model de volgende week beter dan toeval (Spearman boven 0,2 en de als beste voorspelde video in minstens 55% van de weken boven de
   mediaan), dan telt het advies "winnaar". Zo niet: de verschillen zijn ruis, verdeel de video's over de niveaus en trek geen conclusie. Zet het oordeel in het rapport.
4. Regels voor eerlijk leren (Daniel heeft maar ca. 180 volgers op Instagram, dus aantallen zijn klein):
   - Minder dan 3 video's of minder dan 2 weken per niveau = onzeker. Nooit een conclusie uit n=1.
   - Een test verandert precies één factor ten opzichte van de winnende combinatie (CTA, hook, vorm of pijnpunt), anders weet je niet wat het deed.
   - Factoren lopen door elkaar (een CTA hoort bij een vorm): noem dat bij elke conclusie en wissel de combinaties zo af dat ze losgetrokken worden.
   - Elke week één **replicatie**: een winnende combinatie met een nieuw script. Houdt de winst stand, dan is hij echt; zo niet, dan was het toeval.
   - Meet CTA's op wat bij die CTA hoort: proef = aanmeldingen per bron, volgen = volgers erbij, delen = gedeeld per 1000 weergaven, merk = onthouden via zoekopdrachten naar
     "Omnivaleur" (Search Console). Een CTA die views wint maar geen aanmelding is geen winnaar.
   - Houd het aantal video's per week bij en of meer video's het gemiddelde per video drukken (tabel "aantal per week" in het leerlog); harde conclusie pas bij 4 weken.
5. Werk het leerlog bij: per video de hypothese, wat er gebeurde, en pas een regel als hij in minstens twee video's terugkomt. Wat je niet kon meten staat als openstaand punt.
   Optimaliseer in deze volgorde: aanmeldingen en betalende klanten, bewaard en gedeeld, kijktijd en percentage bekeken, reacties, weergaven.
6. Lange termijn: kijk maand-op-maand en op seizoen (terugkerende pieken, plaatstijd, lengte, een vermoeide reeks, een dood niveau) en meld wat beter kan onder
   "Wat beter kan", ook als niemand erom vroeg.

## Stap 4: de video's klaarzetten (aantal en stijl: zie Werkwijze sinds 24-12-2026)
Bron van de keuze: het advies onderaan `docs/social-video-trends.md`. Verdeel de zeven ongeveer half winnaars en half tests, plus de replicatie. Volg de testweek uit `docs/social-30-dagenplan.md` (deel 3): per week verandert er één ding, en de verdeling handmatig/Schedchie en kort/lang staat daar. Het eerste draaien (weinig data)
is alles proberen: een video per pijnpunt (dubbel verkocht, uren kwijt aan plaatsen, overzicht kwijt, te laag of te hoog geprijsd) met wisselende vorm, hook en CTA.
- **Pijnpunten** en echte productfeiten: `docs/klantenservice-brein.md` en het dashboard (`frontend/app.html`). Verzin geen resultaten, getuigenissen of statistieken; een som
  als voorbeeld mag, als het als voorbeeld klinkt.
- **Soorten video:** (a) resellertip in deze stijl (een concrete tip met een kort verhaal eromheen; ideeënbank in `docs/social-video-formats.md`), (b) storytime (een herkenbaar reseller-moment met keerpunt, geen product nodig), (c) pijnpunt met product erin (promo 1 of 2). Zet de wekelijkse mix zo dat het niet als reclame voelt.
- **Verhaalvormen:** mini-drama met twist, feit of mythe, dag uit het leven, reeks met vaste hoofdpersoon; nieuwe vormen mogen (een rechtszaal, een kookshow, een sportcommentator)
  zolang het in dezelfde wereld blijft.
- **Hooktypes** (eerste 2 seconden): INZET, FEIT, PIJN, VRAAG, RESULTAAT, ABSURD, GETAL. **CTA's:** proef (omnivaleur.com, 7 dagen gratis), volgen, delen ("stuur dit naar een
  reseller"), merk (alleen "List once. Sell everywhere."), reageren met een woord (alleen als Daniel een vervolg kan sturen).
- **Pijplijn:** `docs/video-3d-pijplijn.md`. Kort: script in `scripts/video/reseller3d/scripts.json` (10 zinnen, emotietags), `mkvoice3.py <naam>` (stem, woordtijden en shotlengtes
  volgen uit de stem), shotlijst in `build_specs.py` (camera, poppetjes, schermen, effecten), 10 stills nakijken, `render_all.sh <naam>` (ongeveer 8 minuten per video, muziek en
  geluidseffecten erbij, -15 LUFS). Eén voor één draaien: ElevenLabs geeft 429 bij vier tegelijk.
- Elke video krijgt een rij in het CSV (stap 3.1) en een .txt met bijschrift, hashtags, titel voor YouTube, beste plaatsmoment per platform, pijnpunt, vorm, hook, CTA, hypothese
  en wat je ermee wilt leren. Noem in het rapport welke video een test is, welke een herhaling van een winnaar, en hoeveel ElevenLabs-tekens het kostte (ca. 600 tot 800 per video).

## Kwaliteitspoort (alles groen voor je aanlevert)
1. Script: geen verzonnen cijfers of getuigenissen, geen schuld aantrekken, haak in zin 1, product pas in het laatste derde (bij promo 0 helemaal niet), CTA past bij de testvariabele, en een tip is een echte tip: bij twijfel zet je hem als claim in het rapport.
2. Beeld: minstens 10 stills per video (elk shot één): geen afgekapte tekst, geen poppetje buiten beeld of achter een scherm, schermtekst leesbaar, ondertitels niet over het scherm.
3. Geluid: ik kan niet horen. Meet luidheid (-15 LUFS), stem 8 tot 10 dB boven muziek en effecten (`audio3d.py` print het), en schrijf als openstaand punt dat Daniel eerst luistert.
4. Geen klantcijfers of namen van anderen in beeld. Platforms kunnen een label voor synthetische stemmen vragen: noem dat als Daniel plaatst.
5. Opnieuw gerenderd na elke wijziging; nooit een eerdere versie opsturen.

## Aanleveren
De eindbestanden komen ALLEEN in `~/Downloads/omnivaleur-week-<WW>/` en in Drive in `Omnivaleur/Social media video's Claude/Week WW` (Mac:
`~/Library/CloudStorage/GoogleDrive-*/Mijn Drive/Omnivaleur/`; maak de weekmap aan). Wis alle andere mp4's en de Remotion-bundels in `~/remotion-tmp` (1,3 GB per bundel) na de levering.
Bestandsnamen `omnivaleur-weekWW-<nr>-<naam>.mp4` plus `.txt`. Plan daarna alle zeven in (zie boven) en vul de dagplanning voor de dagen met een handmatige taak. Video's voor Telegram mogen niet groter zijn dan 50 MB. Stuur de mp4's met SendUserFile en zet een korte regel in `docs/team-notes.md`.

## Rapport aan Daniel
Vier blokken uit CLAUDE.md, op één scherm: wat vorige week werkte (aanmeldingen voorop, met het backtest-oordeel: telt het model of is het ruis), wat dat voor deze week
verandert (welke video is test of replicatie), zekerheid, en acties die alleen hij kan (plaatsen, Schedchie-sleutel, een beslissing).
Staat er niets open: "Niets, klaar."

## Testoverzicht bijhouden (verplicht, Daniel 22-12-2026)
`backend/content/tests.json` staat zichtbaar op `/beheer/details#tests`. Lees vóór je een nieuwe test bedenkt
alle velden `les` en herhaal geen beantwoorde vraag. Na de meting: zet bij elke social-test `status`
(`loopt`, `vermoeden`, `bewezen`, `niet bewezen`), per kant `cijfer` en onderaan `les` in gewone taal, en voeg
de nieuwe test toe (één variabele, kant `a` en `b` met `naam` en `wat`). Pas "bewezen" bij genoeg video's.
Geen namen of adressen van klanten in dit bestand.
