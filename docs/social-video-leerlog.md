# Leerlog social video's

Bijgehouden door de wekelijkse routine `docs/routines/social-videos.md`. Nieuwste bovenaan.

## Week 50, dinsdag 08-12-2026: meting week 49 en zeven video's met meerdere plekken
**Meting (Schedchie, 08-12):** Engels, vier video's. Hoodie (mini-drama, proef, met de hand) YouTube 1.237, Instagram 294 (kijktijd 14,0 s, 4 likes, 1 bewaard). Vijf euro (via Schedchie) YouTube 855, Instagram 147 (13,9 s). Zondag en voorraad YouTube 0 en 1, Instagram 142 en 133 (9,5 en 9,7 s). TikTok 0 bij alle vier, ook met de hand. Gedeeld: 0 overal. Aanmeldingen sinds 01-12: 5 (Google 1, AI 1, anders 3), 0 met een social-bron. Bezoek per platform niet gemeten: GA4-sleutels staan niet op deze Mac.
**Backtest:** kan nog niet (1 week, 0 voorspellingen). Geen winnaar, alleen vermoeden: de hoodie (dubbel verkocht) doet het het best op twee platforms (n=1).
**Gezien (Instagram, 08-12):** semigenius en nuri.sse blijven in de tweede persoon met grote ondertitels en veel verschillende plekken; renno heeft uitschieters met een alledaagse vergelijking. Zoekresultaat (zwak bewijs): ruzies met kopers zijn een veel gebruikte storytime bij resellers; gebruikt in "lowball".
**Gemaakt (9 t/m 15 dec, 16:00):** nieuwe plekken (straat, fotomuur, pakketpunt, rolluik, markt, park, slaapkamer, keuken).
| Dag | Video | Soort | Test | Plaatsen TikTok/YouTube |
|---|---|---|---|---|
| wo 9 | jacket (33 s) | mini-drama, inzet, proef, promo 2 | herhaling van de winnaar | met de hand |
| do 10 | lowball (32 s) | storytime, absurd, delen, promo 0 | levert delen op? | Schedchie |
| vr 11 | photo (17 s) | tip, vraag, volgen, promo 0 | kort | met de hand |
| za 12 | typing (17 s) | som, getal, merk, promo 1 | kort | Schedchie |
| zo 13 | parcels (29 s) | dag uit het leven, reageren, promo 0 | vraag om reacties | met de hand |
| ma 14 | ninety (30 s) | reeks, feit, delen, promo 1 | feit als haak | Schedchie |
| di 15 | profit (31 s) | mini-drama, inzet, proef, promo 2 | alleen pijnpunt anders dan de hoodie | met de hand |
Alle voorbeelden in de scripts (bedragen, 94 dagen, 9 pakketten) zijn verzonnen verhaalcijfers, geen klantcijfers.
**Open:** stem niet beluisterd; vier muzieknummers voor zeven video's (herhaling van vorige week onvermijdelijk); nummers 872, 801, 282 en 644 van Mixkit op 08-12 gedownload (Daniel akkoord), te gebruiken vanaf de volgende reeks (NL 10-12, EN 15-12).

## Week 49, 02-12-2026 (later): poppenspel ook afgekeurd, taalfout
Daniel: de oma-video (verhaal) is goed, maar springen en schudden van stills is geen echte beweging; hij wil gevonden voorbeelden van echt bewegende video's om over te oordelen, en een snelle feedbacklus (korte proef eerst). Fout van mij: deze dinsdagroutine is Engels, de vier video's waren Nederlands (horen bij de donderdagroutine). Onderzoek (blogs, geen platformdata): Google Flow geeft gratis 50 dagcredits (Veo 3.1 Lite 10 credits per clip, ca. 5 clips per dag, bron Google-help); Kling en Hailuo hebben dagcredits (hoeveelheid verschilt per bron); Hedra Character-3 animeert een plaatje met audio tot pratend personage (freemium); gangbare werkwijze: consistente keyframes genereren, dan image-to-video, dan monteren. Nog niet geprobeerd: vereist Chrome of een account van Daniel.

## Week 49, 02-12-2026: stills afgekeurd, nieuwe pijplijn met bewegende personages (puppet)
Daniel keurde de zes still-video's af ("trage en stilstaande beelden", verhaal klopte niet, Engelse monoloog) en verwees naar zijn eigen regels: NL, eigen grap, dialoog, 19 tot 26 s, ongeveer 1 shot per seconde. Gemaakt: vier NL-dialoogvideo's, elk eigen stijl en personages: **bruiloft** (Pixar-3D, dubbel verkocht, Tim/Emma/priester), **huisarts** (vlakke 2D vector, duimkramp van plakken), **hond** (klei, Bobbie wacht op zijn wandeling), **oma** (anime/Ghibli, oma verkoopt de zolder). Dialoog met eigen stem per personage (`week49c-scripts.json`, `genvoice_multi.py`, tempo 1,2), 20 tot 22 s, -14,0 LUFS, piek -1,7 tot -2,0 dBFS. Gemeten: 8 tot 15 stilstaande frames per video (op 650 tot 690), 19 tot 22 shots per video. Tekens ElevenLabs: 417, 367, 396, 387.
**Pijplijn (alles gratis en lokaal):** `genassets.py` (mflux Z-Image-Turbo: per video 2 of 3 personages op effen achtergrond en 2 lege decors, 75 tot 90 s per beeld) -> `cutout.py` (rembg isnet in `~/cut-venv`, personages uitknippen) -> `puppet.py` (poppenspel: personage praat = springt en kantelt op het volume van de stem, ademt, schrikt bij "!" of "?", camera knipt wijd/close/reactie met zoom, pan en inslag op woordgrenzen, kaarten en echt dashboard springen veer-achtig in, bijschriften met pop, eindkaart) -> `audio2.py` + `mix2.sh`. `run_puppet.sh <naam>` doet alles achter elkaar; `deliver_c.py` maakt map en txt's. Regie per video in `week49c-direct.json` (personages, decors, kaarten op woord).
**Valkuilen:** (1) lokale image-to-video (LTX-Video 2B/LTX-2 via diffusers of mlx-video) geprobeerd: HF-download 1,3 MB/s (16 tot 20 GB, uren) en rendertijd onbekend, dus verworpen; werkt het later op snellere lijn, dan kan het bij hero-shots. (2) Z-Image-Turbo heeft geen negatieve prompt: "empty, no people" werkt niet bij "grandmother's living room" (er zat een persoon op de bank); beschrijf een stilleven ("furniture only, nobody sitting"). (3) Vector zonder gezicht voelt dood: vraag "clearly visible simple face with round eyes". (4) Personage dat full-body wordt gegenereerd: `keep` in de regie knipt tot het middel, `h` zet de grootte, `fy` waar het gezicht zit. (5) Kaarten niet midden in beeld (dekken gezichten af): boven, y 330 tot 470.
**Beperking, eerlijk:** de beweging is poppenspel (springen, kantelen, camera), geen echte lipsync of loopanimatie; mond en ogen bewegen niet. Stem niet beluisterd door mij. Dashboardbeeld is de Engelse UI. Resultaat nog niet gemeten (n=0). Plaatsing: Daniel plant via Schedchie (NL-groep), voorstel in de txt's.

## Week 49, dinsdag 01-12-2026 (automatische run): meting van de 3D-ronde, geen nieuwe video's
Gemeten via de Schedchie-connector (Chrome was niet verbonden; `list_connected_browsers` gaf een lege lijst). Er is geen `~/.omnivaleur/schedchie-key.txt`, de connector werkt wel.
Geplaatst op het Omnivaleur-account (EN) 25-27 november, alle zes platforms, vier video's:
| Video (bijschrift) | Geplaatst | Instagram likes | TikTok views | YouTube | Opmerking |
|---|---|---|---|---|---|
| "Be like Kevin dude" (C real-kevin, 41 s) | 25-11 | 0 | 0 | 0 per post | Daniels nummer 1: scoort laagst |
| "Great now the whole world is mad at you... or?" | 25-11 | 4 | 0 (kijktijd 1,8 s, retentie 0% vanaf sec. 2) | 0 | stijl A/B: mapping niet meer te herleiden (txt-bestanden zijn weg) |
| "Don't be that guy" | 26-11 | 5 | 0 | 0 | idem |
| "Make every listing scan-once..." (D ticket-doorman, 31 s) | 27-11 | 2 | 0 | 0 | |
Totaal: Instagram 176 volgers (-1 in 10 dagen), YouTube 32 (0), TikTok 21 (0), Threads 14, Bluesky 8, Pinterest 0. Alle zes EN-accounts samen 7 volgers erbij in 10 dagen, waarvan niets aan deze video's toe te schrijven. TikTok: 7 views in totaal in de week, Threads 11, Pinterest 0.
Conclusie: de 3D-ronde haalde bijna niets (n=4, elk onder 10 interacties), dus geen stijl wint en Daniels smaakvolgorde (C, B, A) is niet te bevestigen of te weerleggen. Wel: C scoorde als enige 0 likes. Niet harder trekken dan dat.
Meetgaten: Instagram geeft alleen likes en reacties (scope `instagram_business_manage_insights` ontbreekt: Schedchie vraagt een heraansluiting van het Instagram-account); YouTube-views per post staan op 0 terwijl het kanaal 161 views in de week had (vooral zoekverkeer naar oude "polo ralph lauren hoodie"-video's, 142 van 161), dus de per-postcijfers zijn onbetrouwbaar; TikTok vertraagt 24-48 uur. Aanmeldingen per platform en dag (GA4, Supabase) niet gedraaid in deze run.
**Het opvallende signaal zit bij de NL-accounts (Daniels `Danieldevs`, groep Omnivaleur NL):** YouTube Shorts "Hoe mijn avonden eruit zagen voordat ik dit ontdekte... 😂" (20 s, geplaatst 27-11 17:00) kreeg 1.432 weergaven en 16 likes, NL-YouTube samen 2.571 weergaven en +5 abonnees; Instagram NL 379 weergaven (beste reel 129 views, 1 bewaard). Dat is een orde van grootte meer dan alle EN-video's samen. Hypothese (nog n=1 tot 3): korte NL-video's van ongeveer 20 s met menselijke ontstaansverhaal-haak doen het beter dan lange 3D-storytime (30-41 s) in het Engels op een account met 176 volgers. Past ook bij de lengteregel (19-26 s).
Besluit: deze run geen nieuwe 3D-video's gemaakt. Redenen: (1) geen Chrome, dus geen verse dashboardbeelden, geen trendronde en geen TikTok Studio; (2) de 3D-stijl heeft geen enkel signaal gegeven, nog drie van dat soort erbij is meer van hetzelfde zonder leerwaarde; (3) ik kan de stem niet beluisteren. Volgende run (08-12): eerst NL-routine (`docs/routines/social-videos-nl.md`) en de 20 s-vorm als winnaar behandelen, EN-video's alleen in die lengte en met die haak als test.
Aanvulling 01-12 (Daniel stuurde de referentie "10 Animation Styles with Claude & ChatGPT", 16 s: dezelfde figuur loopt door 10 stijlen, lijst links met de actieve stijl lichter, slot "Comment 'Animation' for the Prompts"). Hij vroeg om meer video's in meer stijlen. Gebouwd: **stijltour** (`motion3d/videos/style-tour.js` met wrappers `tour-blocky/toon/real.js`): één scene (verkoper, laptop met echt platformscherm, Vinted/Marktplaats/eBay-labels) in drie engine-stijlen plus drie ffmpeg-stijlen (pixel art, noir comic, retro VHS), 2,6 s per stijl, slot met "Which one next? Comment the number". Dit is het nieuwe format van deze week en een test op reacties (3D-ronde had 0). Gemaakt in `~/omnivaleur-videos/week-2026-49/`, geleverd in `~/Downloads/omnivaleur-week-49/`. Onderzoek (WebSearch): "comment keyword"-aanzetten met DM-automatisering (ManyChat e.a.) worden door leveranciers als sterker dan link-in-bio gepresenteerd (4 tot 6 keer), maar zonder onafhankelijke metingen; voor Vinted-resellers vond ik geen data over welke formats reacties opleveren (alleen dat before/after en haul-formats in de niche als viraal gelden). Dus: testen met eigen cijfers. Let op: een crosslist.com-blog meldt nieuwe Vinted-voorwaarden (8-10-2026) die tools van derden zouden verbieden; niet geverifieerd, wel relevant voor het product. Technisch: ffmpeg heeft hier geen `drawtext`, tekstlagen maken met PIL (python3) en overlayen; `engine.js` kreeg een guard voor een ontbrekend `#title`-element.
Zesde-stijlenronde 01-12 (Daniel: "maak 5/6 video's voor Omnivaleur in deze stijlen, op basis van data en trends"; Instagram is in Schedchie nu gekoppeld): zes verhaalvideo's via `motion3d/videos/story.js` (beats op woorden) plus wrappers `s-*.js`, stem ElevenLabs v3 (1.388 tekens totaal, ca. 230 per video), muziek per video, -14,0 LUFS en piek -1,3 tot -2,0 dBFS bij allemaal. Stijlen: double-sale (A blocky, pijn), midnight-app4 (B cartoon, inzet), five-hours (C realistisch, getal), level-up (D pixel art, game-trend), case-closed (E noir comic, verhaal), tv-offer (F retro VHS, parodie) plus de stijltour. Keuze uit data: pijn- en getalhaken, 13 tot 20 s (de NL-Short van 20 s presteerde), reactievraag in elke vastgepinde reactie. Trends: alleen WebSearch en de referentievideo van Daniel; geen Chrome, dus geen TikTok Creative Center of Reels-scan. Kwaliteit: zichtbare gebreken (dichtbij-shots met wazig schermtextuur, noir erg donker, enkele labels bovenaan dicht bij de rand); stem niet beluisterd. Verplicht erbij: `motion3d.html` miste `#title` en `.tag/.sub/.note` (engine was nieuwer dan de html), nu aangevuld; `genvoice_ts.py` leest `SCRIPTS=` uit de omgeving.
Koerswijziging 01-12 (Daniel: de zes Three.js-video's zien er na filters nog steeds als dezelfde blokkerige AI-video uit; hij wil echt verschillende stijlen per video/personage, binnen het gratis limiet, product liefst erin). Uitgezocht: (1) Gemini-beeldmodellen (`gemini-2.5-flash-image`, `gemini-3.1-flash-image`) zijn zichtbaar voor de gratis sleutel maar geven 429 met `free_tier_requests limit: 0` (gemeten 01-12); gratis beeldgeneratie via deze sleutel kan dus niet. De `gemini-betaald-oud`-sleutel is niet gebruikt (geen toestemming). (2) Geen Veo, Blender of Manim beschikbaar; geen claude.ai-skills voor beeld of video gevonden (SearchSkills leeg). (3) Trendbronnen (alleen blogs van tools, geen platformdata): klei/claymation, anime/Ghibli, Pixar-achtig 3D en verhaal-formats worden het vaakst als sterk genoemd; ongeverifieerd. Plan: losse beelden in echte stijlen (klei, anime, flat vector, stripboek, sprookjesboek) plus camerabeweging, voice-over en echt dashboardbeeld; wacht op beslissing over beeldbron en kosten.
**Nieuwe werkwijze 01-12 (Daniel: echt verschillende stijlen, gratis, binnen limiet).** Gemini-beeldgeneratie is niet gratis (limiet 0). Gekozen: lokaal beelden genereren met `mflux` (`~/mflux-venv`, `mflux-generate-z-image-turbo --model filipstrand/Z-Image-Turbo-mflux-4bit`, 576x1024, 9 stappen, ca. 75 s per beeld op de M1 Max, 4,5 GB geheugen). Valkuilen: `mflux-generate --model z-image-turbo` laadt de grote Tongyi-repo niet (andere layout, 30 min verspild) en `black-forest-labs/FLUX.1-schnell` is gated; het eigen commando met de 4-bit repo werkt. Pijplijn: `week49b-shots.json` (stijl, personage, shotprompts met ankerwoorden) -> `genimg.py` (beelden) -> ElevenLabs (`SCRIPTS=week49b-scripts.json genvoice_ts.py`) -> `still_video.py` (camerabeweging, bijschriften, eindkaart met echt dashboard) -> `audio2.py` + `mix2.sh` (-14 LUFS). Zes video's: klei, anime, flat vector, stripboek, sprookjesboek, Pixar-achtig. Prompts moeten merken uitsluiten (eerste vector-beeld toonde Spotify-logo's; opgelost met "no logos, no letters"). Consistentie van het personage binnen een video is goed, tussen shots wisselen details licht. Resultaat nog niet gemeten (n=0).
Trendronde (Stap 2b en 3.3) niet gedraaid, ook niet de voorbeeldaccounts: vereist Chrome. Aantal per week: week 48 was 4 EN video's plus 3 NL; het EN-gemiddelde per video is ~0, dus aantal is niet de beperking.

## Week 48, 24-11-2026 (nacht): variatie-ronde
Daniel: de eerste storytime-ronde was te veel dezelfde kamer en hetzelfde tempo. Ronde 2 (bestandsnaam -v2): eigen omgeving per video (verlopen-nl strand en straat, margin-3 keuken en postkantoor, stale-17 zolder, import-200 magazijn; twee-kopers-nl blijft de gestapelde kamers), ander personage per video, en camerasneden (`cam()` in engine.js: close-up op het gezicht bij reacties, wijd bij uitleg, om de 1,5 tot 3 seconden). Nog niet gedaan: echt verschillende verhaalvormen buiten de kamer (achtervolging, wedstrijd, tijdsprong), en een sneller montage-ritme met meerdere shots per zin. Volgende stap als Daniel wil: eerst 2 winnaars kiezen na het plaatsen, dan die haak herhalen in nieuwe omgevingen.

## Week 48, 24-11-2026 (avond): storytime-reeks met haken op klantpijnpunten
Daniel: buyer-door was goed, meer storytime, spanning, haken, conversie, stem beter in de flow. Instagram (ingelogd, via Daniels Chrome) bekeken: hashtags vintedtips, reselling, vintedverkopen, marktplaatsverkopen en de reels die hij noemde. Reel 1 (Df35U...) is door Instagram als gevoelig geblokkeerd voor Daniels account; ik heb zijn instellingen niet aangepast. Wat werkt: (1) concrete euro's en minuten in de haak ("€1.053,30 in één maand, 10 minuten per dag"), (2) fout- of verliesframing ("Door deze fout laat je honderden euro's liggen", "3 fouten waardoor je niet verkoopt", "gebanned"), (3) renno 5 AM-reel: één poppetje, één sfeer, 56K likes en 78K shares, (4) semigenius "Your upstairs neighbor": gestapelde kamers (oorzaak boven, gevolg beneden), korte gele impactbijschriften midden in beeld, escalerende visuele grap, "send this to your upstairs neighbor" als deel-aanzet.
Gebouwd en toegepast: gestapelde kamers (twee-kopers-nl), camera-punch-ins op sleutelwoorden, gele impactwoorden, deel-aanzet "Stuur dit naar een verkoper" plus omnivaleur.com op de eindkaart, vastgepinde reactie per video, stem met compressor en lichte presence-boost, scènes starten op de woordtiming van ElevenLabs (with-timestamps). Vijf video's: twee-kopers-nl (22,2 s), verlopen-nl (22,7 s), margin-3 (26,9 s), stale-17 (18,5 s), import-200 (19,9 s), alle -14 LUFS, piek onder -1,6 dBFS. Haken komen uit echte klantpijn (dubbel verkocht, verlopen Marktplaats-advertentie, marge, stale stock, import uit Shopify).
Let op: er staan geen verzonnen resultaten of getuigenissen in; alle cijfers zijn rekensommen of voorbeelden. Niet beluisterd; geen cijfers (nog niets geplaatst).

## Week 48, 24-11-2026 (later): poppetjes erbij, concurrentie bekeken
Daniel miste poppetjes in de eerste vijf. Renno.app opnieuw bekeken via Daniels Chrome (niet ingelogd, alleen het reels-raster): de uitschieters (2,6 mln, 650K, 506K) zijn telkens ÉÉN poppetje in ÉÉN sfeervolle situatie met één groot attribuut (wekker 5:00, parkeermeter 2:00, bank plus regen), een tweede-persoonshaak over een gevoel ("You've never skipped a 5 AM flight", "you're tired. it's raining.") en schreefletters bovenin met één rood woord. De flops (0 tot 2.200) hebben meerdere poppetjes aan een tafel op een drukke achtergrond. Andere accounts nog niet bekeken (Instagram vraagt inlog voor zoeken).
Gemaakt met een nieuw 2D-poppetje (`motion/char.js`, waist-up, ogen, wenkbrauwen, mond, zweet, armen): tired-listing (14,8 s, -14,1 LUFS, 1 poppetje op een bank in de regen, na de tik blij) en buyer-door (12,4 s, -14,0 LUFS, boze koper voor de deur, ander poppetje met de hoodie, verkoper ontspannen). Nog niet beluisterd; poppetjes hebben geen benen en geen loop-animaties.

## Week 48, 24-11-2026 (avond): nieuwe stijl, vijf geanimeerde video's gemaakt
Daniel: niet hyperrealistisch, wel mooie, logische, pakkende animaties die de pijnpunten en de oplossing tonen; hij plaatst voortaan wekelijks zelf via Schedchie (TikTok erbij). Daarom een nieuwe pijplijn: 2D motion graphics (`scripts/video/motion/`) in plaats van 3D-poppetjes, stem van ElevenLabs (alleen TTS-endpoint, premade stemmen), echte logo's en een echte dashboardcrop. Gemaakt in `~/omnivaleur-videos/week-2026-48/`, opgeleverd in `~/Downloads/omnivaleur-week-48/` (mp4 en txt per video).
| Video | Format | Haak | Taal | Lengte | Luidheid / piek |
|---|---|---|---|---|---|
| sold-twice | STORY | PIJN | EN | 19,3 s | -14,1 LUFS / -1,9 dBFS |
| list-once | DEMO | RESULTAAT | EN | 22,1 s | -14,1 / -1,9 |
| midnight | SKIT | INZET | EN | 19,3 s | -14,1 / -1,6 |
| six-minutes | UITLEG | GETAL | EN | 17,0 s | -13,9 / -2,1 |
| verkocht-nl | DIRECT | VRAAG | NL | 17,8 s | -14,2 / -1,7 |
Kwaliteitspoort: slop-check groen op de vier Engelse scripts (de Nederlandse geeft vals rood op 'geen samentrekking', een Engelse regel), 10 stills per video bekeken, luidheid gemeten met ffmpeg (geen earshot-run), geen poppetjes dus `clip.mjs` niet nodig. Eigen fouten onderweg: Parakeet kent geen Nederlands (woordtiming liep lineair, vals); opgelost met de timestamps van ElevenLabs (`genvoice_ts.py`). Niet gedaan: stem beluisterd (kan ik niet), extra voorbeeldaccounts bekeken (alleen renno.app), cijfers (er is nog niets geplaatst).
Hypothesen en plaatstijden (aanname, nog geen eigen data) staan per video in de txt. Advies voor de weekmeting op 1-12: wat Daniel plaatst, per video kijktijd en profielbezoeken noteren in `docs/social-video-metingen.csv`.

## Week 48, vervolg 24-11-2026: koppeling gecontroleerd, eerste inspiratie
- Schedchie-connector werkt (whoami, list_accounts, list_posts, get_analytics_overview gedraaid). Accounts: Instagram, Facebook (geblokkeerd: Page-eigenaar moet identiteit bevestigen, fb_checkpoint_368 sinds 3-11), YouTube, Pinterest, Threads, Bluesky. TikTok is NIET gekoppeld in Schedchie, dus TikTok-cijfers komen er niet via de connector.
- Meting van de enige 2 video-posts (3-11 en 10-11, oude stijl): YouTube 1 weergave, Pinterest 1 impressie, Threads 9 weergaven, Instagram 7 likes en 1 reactie op de reel van 10-11. Volgers 30 dagen: +2 totaal. Niet toe te schrijven aan aanmeldingen. Conclusie: de oude stijl haalde niets; aanleiding om naar het renno-niveau te gaan.
- renno.app (Instagram, 6.644 volgers, gemeten via Daniels Chrome, niet ingelogd): reels met 2,6 mln, 650K, 506K, 110K weergaven; de rest tussen 100 en 2.200. Dus een paar uitschieters dragen het account: patroon voor de volgende stap is veel varianten testen en de winnaars herhalen. Nog te doen: openingszinnen, lengte en tempo van de uitschieters noteren.
- Geblokkeerd: `bash kit/setup.sh --voice` (kit, Playwright, 1 GB stemmodellen) werd door de rechtenfilter geweigerd, dus er is nog niet gerenderd.

## Week 48, dinsdag 24-11-2026 (automatische run): nog steeds geen plaatsingen, geen nieuwe video's
Schedchie (Daniels Chrome) toont nog dezelfde 2 geplaatste posts en niets ingepland: geen enkele video uit week 46 of 47 is geplaatst, dus niets te meten en alle formats 'onzeker'. Schedchie-sleutel bestaat nog niet. Besluit: geen vijf video's erbij op een stapel ongeplaatste; leren begint zodra er plaatsingen zijn. De video's van week 46 en 47 stonden op de oude Mac en zijn niet meegekomen (`~/omnivaleur-videos` en Downloads zijn leeg op deze Mac); de code staat wel in `scripts/video/` en de scripts in `week47-scripts.json`.
Omgeving hersteld op de nieuwe Mac (32 GB): `~/claude-animation-skills`, `~/huashu-art-motion`, `~/huashu-motion`, `~/earshot` opnieuw geklooid. Nog niet gedaan: `install.sh --voice` (kit, venv, modellen ongeveer 1 GB), earshot-venv, Chatterbox-venv. Spotify draait.

## Week 47, dinsdag 17-11-2026 (automatische run): geen nieuwe video's, geen cijfers
Schedchie (Daniels Chrome) toont maar 2 geplaatste posts, van 3-11 en 10-11 (tekstposts, geen van onze video's). Geen enkele video uit week 46 of 47 is ingepland of geplaatst, dus er is niets te meten en geen conclusie per format mogelijk (alles 'onzeker', minder dan 3 plaatsingen). Schedchie-sleutel bestaat nog niet. Besluit: niet nog vijf video's erbij op een stapel van acht ongeplaatste; leren begint pas zodra er plaatsingen zijn. Machine ook ongeschikt voor een render nu: vrijwel geen vrij geheugen, Spotify draait, 6,4 GB schijf vrij.

## Week 47, 13-11-2026: vijf nieuwe video's (Daniel vroeg om meer)
Eerste run besloot niets te maken; Daniel zei daarna: maak ze, meer video's. Gemaakt in `~/omnivaleur-videos/week-2026-47/` (code `src/week47.js` plus `v1.js` tot `v5.js`, tijden volgen de stem via `montage()`; geluid via `sound4.py`).
| Video | Format | Hook | Stem | Lengte | Luidheid |
|---|---|---|---|---|---|
| 1 stop-4x | MYTHE | BEWERING | man (ref_A) | 20,9 s | -13,5 LUFS |
| 2 3-manieren | LIJST (nieuw) | GETAL | vrouw (ref_B) | 20,4 s | -13,0 |
| 3 diner | ANALOGIE | ABSURD | Adam | 21,3 s | -14,6 |
| 4 hoodie-twee-keer | UITLEG | VRAAG | Puck (ref_C) | 20,3 s | -13,4 |
| 5 zelfde-avond | VOORNA | INZET | George | 21,1 s | -12,5 |
Alle vijf: doorsteken 0, piek onder -3,2 dBFS. Slop-check groen op alle scripts (twee eerst rood: te lange zin, geen samentrekking; herschreven). Geen cijfers: niets uit week 46 is geplaatst, geen Schedchie-sleutel. Dashboardbeelden zijn die van 10-11 (niet vers vastgelegd). Beeld is tekstgedreven (geen poppetje) zodat het in uren kon op een Mac van 8 GB; Chatterbox kostte 1,5 tot 90 minuten per regel door geheugendruk. Openstaand: stem niet beluisterd, trendstap en voorbeeldaccounts niet gedaan, earshot-meting niet gedraaid, geen Nederlandse versie.

## Regels die Daniel zelf gaf (10-11-2026)
- Stijl: renno.app. Een 3D blokpoppetje in uiteenlopende, creatieve situaties, schreefletters cursief in één zin, voice-over, zeer snelle sneden, echte dashboardbeelden.
- Het poppetje mag nooit door spullen heen lopen.
- Voice-over (Kokoro am_michael) is goed. Achtergrondmuziek mag blijven. Geluidjes zacht houden.
- Meetdoel: aanmeldingen en betalende klanten, daarna betrokkenheid en kijktijd, pas daarna weergaven.

## Week 46 (10-11-2026): start
Nog geen cijfers: proefvideo's 1 tot 3 zijn niet geplaatst. Eerste echte meting op dinsdag 17-11-2026 voor wat Daniel plaatst.

| Video | Hypothese | Uitkomst | Regel |
|---|---|---|---|
| proef3 (18 s, "You sell on Vinted") | Snel, veel omgevingen, echt dashboard | nog niet geplaatst | n.v.t. |

## Week 46, tweede levering (10-11-2026): drie nieuwe video's
Gemaakt in `~/omnivaleur-videos/week-2026-46/` (code `scripts/video/src/v1.js` tot `v3.js`, scenes in `week46.js`). Nog niet geplaatst, dus nog geen cijfers.

| Video | Situatie | Hypothese | Uitkomst |
|---|---|---|---|
| video1 (17,3 s) | Rechtszaal | Een aanklacht als haak houdt langer vast dan een uitspraak | nog niet geplaatst |
| video2 (18,9 s) | Kookshow | Receptformaat met stappen wordt bewaard en uitgekeken | nog niet geplaatst |
| video3 (16,5 s) | Ruimte-alarm | Drama en tempo verslaat rustige uitleg | nog niet geplaatst |

Technisch geleerd: een poppetje achter een toonbank heeft zijn handen standaard in het blad (schouder -0,9 geeft hand op 0,79 m, blad op 0,95 m); `clip.mjs` ving dat (269 frames) en nu staan de armen boven het blad. Lees clip.mjs altijd per video, niet alleen voor de eerste.
Eerste week: plaatstijden zijn een aanname (geen eigen data). Elke video heeft een ander tijdstip zodat de meting van 17-11 iets kan vergelijken.

## Voorbeeldaccounts
(Nog niet gevuld op 10-11-2026: de run ging naar de bouw van de video's. Eerstvolgende dinsdag 17-11: renno.app en 5 tot 8 andere via Daniels Chrome, plus Schedchie.)

## Openstaande punten
- Geluid van proef3 gemeten met earshot op 10-11-2026 (zie recept). De zwaardere meting (herkenning of het als echte opname klinkt) vraagt een download van ongeveer 1,1 GB modellen en is nog niet gedaan.
- Aanmeldingen per video zijn niet te bewijzen met bio-links; alleen per platform en dag.


## 3D-stijlronde (25-11-2026, Daniel: "video's zoals deze, die scoren op Instagram")
Referenties van Daniel: semigenius (upstairs neighbor), een Dale-verhaal en renno (5 uur 's ochtends). Geteld met ffmpeg: ca. 1 cut per seconde (semigenius 32 cuts in 34 s, Dale 35 in 59 s), steeds een andere kamer en camerahoek, 3D-poppetjes, korte captions, stem met veel intonatie. Renno heeft weinig cuts maar een bewegende 3D-camera. Mijn 2D-video's misten bewegende camera, wisselende kamers en tempo.
Nieuwe pijplijn: Three.js (`scripts/video/motion3d/`, pagina `motion3d.html`), dezelfde render- en geluidsstraat. Drie stijlen, elk een video, Engels:
| Video | Stijl | Referentie | Hypothese | Uitkomst |
|---|---|---|---|---|
| 3d-A-blocky-hoodie (37 s) | lowpoly blokpoppetjes, absurde escalatie, 30 shots | semigenius | meeste shares en kijktijd | nog niet geplaatst |
| 3d-B-toon-midnight (26 s) | zacht cartoon-3D, rustige camera, serif-captions, 18 shots | renno | opslaan en volgers | nog niet geplaatst |
| 3d-C-real-kevin (38 s) | realistischer licht, bewakingscamera, terugkerend personage Kevin, 33 shots | Dale | langste kijktijd en reacties | nog niet geplaatst |
Advies Opus (advisor): Three.js boven Blender (zelfde pijplijn, geen modellen nodig); shots verwijzen naar woordindexen zodat een nieuwe voice niets breekt; geen gezichtsanimatie of physics in versie 1.
Technisch: rendert op de Mac-GPU in 70 tot 90 ms per frame (37 s video in 1,5 min); `PAGE=motion3d.html V=<naam> node render2.mjs ...`; audio en mix ongewijzigd (`audio2.py`, `mix2.sh`, -14 LUFS). Elke video is een bestand in `motion3d/videos/` met `style` en `build(K)`.
Routine vanaf nu: bij elke run minstens een video per stijl, meten welke stijl wint (kijktijd, shares, opslaan, volgers), en de volgende ronde zwaarder in de winnende stijl met wisselende verhalen en hooks. Een vast personage (Kevin) mag terugkomen als de C-stijl wint.
Nog niet gedaan: stemmen beluisterd (kan ik niet), Blender-upgrade voor zachtere schaduwen, gezichtsanimatie.

### 3D v2 (25-11-2026, Daniel: "beelden lopen door elkaar, laptop widescreen, logo uitgerekt, geen dashboard, stem")
- Gefixt: hoodie door de verkoper (nu naast hem of boven zijn hoofd), kopers die elkaar vasthielden (nu tegenover elkaar met de hoodie ertussen), vechters door de menigte (menigte laat een gang vrij), hoodie in de pakketten (nu plat op de vloer), jas tegen Kevins borst. Schermen: textuur heeft nu precies de verhouding van het scherm (laptop 1,64, telefoon 0,57); logo houdt zijn eigen verhouding (176x96). Echte dashboardbeelden (`assets/dashboard-overview`, `items-crosslisted`, `platforms-connected`) staan via `coverTex` op laptops en een paneel in alle drie.
- Stem: ElevenLabs `eleven_v3` met emotietags per zin (bijv. [panicked], [whispers], [deadpan]) en stability 0,3 tot 0,4; tags worden uit de woordtijden gefilterd (`genvoice_ts.py`). v3 negeert `speed`, dus `tempo.py <naam> <factor>` versnelt de mp3 en schaalt de woordtijden (A 1,15, B 1,08, C 1,22). Controle op botsingen blijft handwerk: stills bekijken met `bash chk.sh <naam> <map> <woordindex:offset,...>`.
- Nog niet opgelost: enkele C-shots zijn heel dichtbij en donker; stemmen niet beluisterd.

### Eerste indruk Daniel op de 3D-ronde (25-11-2026)
Daniel heeft alle drie ingepland via Schedchie. Zijn voorkeur: 1) 3d-C real-kevin (storytime met terugkerend personage), 2) 3d-B toon-midnight (rustig, cinematisch), 3) 3d-A blocky-hoodie. Hij is nog niet helemaal tevreden en verwacht niet dat het volgende week in een keer goed gaat. Meting op dinsdag 01-12-2026; conclusies staan hier onder zodra er cijfers zijn.
| Video | Stijl | Daniels rang | Uitkomst |
|---|---|---|---|
| 3d-A-blocky-hoodie-v2 | lowpoly, absurd | 3 | nog niet gemeten |
| 3d-B-toon-midnight-v2 | zacht cartoon | 2 | nog niet gemeten |
| 3d-C-real-kevin-v2 | realistischer, storytime | 1 | nog niet gemeten |

### Renno als gouden standaard (27-11-2026, Daniel)
Daniel noemt "It all comes down to willpower" (@renno.app) het stereotype van wat hij wil. Volledige ontleding en principes in `docs/social-video-renno-ontleding.md`. Lees dat bestand voor elke nieuwe video en toets het script aan de negen principes.

### Video D: ticket-doorman, renno-stijl (27-11-2026)
Eerste video volgens `docs/social-video-renno-ontleding.md`: titel in de tweede persoon, analogie (concertticket, portier), spiegel (hoodie op Vinted en Marktplaats), Omnivaleur als portier, echte dashboard-UI als livebeeld, kleurboog nachtblauw naar warm, stempels als rekwisieten, terugkoppeling op het ticket, vlakke eindkaart.
- Dashboard als livebeeld: `dash-sale.html` (de echte CSS van `frontend/demo-dashboard.html`, een verkoop op Vinted haalt de andere kanalen weg als pure functie van t) wordt door `cap_dash.mjs` in drie vormen als frames opgenomen (`wide` voor de laptop, `close` als staande kaart) en in de 3D-scene als textuur getekend (`K.frames`). Geen wachtwoorden of productie-account nodig.
- Controle op fouten: `render2.mjs audit` zoekt poppetjes die elkaar of rekwisieten raken (het wijst grove botsingen aan, geen alles), daarna altijd stills bekijken met `chk.sh`. Dit vond: ticket met achterkant naar de camera, stempels die buiten beeld vallen (nu tweeregelig en kleiner), schermtextuur in de verkeerde verhouding, kaart die de tafel snijdt, armen die kruisen in de dragende pose.
- Titel bovenin vraagt een kader waarin het onderwerp lager staat (camera kijkt hoger); een staande kaart (0,94) vult een telefoonscherm beter dan een breed scherm.
- Nog niet gemeten; vergelijk met Kevin op 01-12.

### Explainer-stijl met Viral Explainers (02-12-2026, Daniel)
- Flow-personage ("papier-knipsel" prompt) afgekeurd: te AI-achtig. Het voorbeeld van Daniel (man met stropdas, papier- en kleirand, bijschrift per woord) komt uit Viral Explainers. Gemaakt: Engelse video "Stop Double Selling Your Items" (hoodie op Vinted en eBay), 19,7 s, vast personage met 6 standen, echte Omnivaleur-homepage als kaart (capture_screen), logo's, stempels en bijschriften.
- Geleerd: (1) taal vooraf vragen; Flow-credits en de ene gratis credit zijn niet terug te halen. (2) Scènes zelf schrijven gaat goed: stills komen direct terug. (3) logo.dev geeft voor Omnivaleur alleen een "O"; knip het echte logo uit de homepagina-capture. (4) Controleer in `check_finished_video` welk woord de stem zegt (Marktplaats werd "eBay"). (5) Goedkoopste route: 3 credits voor $5.
- Nog niet gemeten; Daniel plaatst en geeft oordeel over stijl en stem.

### Eigen explainer-opzet, gratis (02-12-2026, Daniel: "bouw de proef")
- Map `scripts/video/explainer/`: `gen_sheet.py` (mflux Z-Image-Turbo maakt EEN blad met 6 standen van hetzelfde klei-personage; dat houdt het gezicht gelijk, anders dan losse beelden), `cut_sheet.py` (uitknippen via vloeivlak), ElevenLabs-stem (Josh, sleutel mag alleen TTS), `timing.py` (faster-whisper woordtijden + mondenergie), `render_explainer.py` (PIL + ffmpeg, 720x1280, 30 fps, kaartjes, bijschriften per woord, mond beweegt met de audio). Remotion niet nodig.
- Gemini gratis sleutel geeft 429 op alle beeldmodellen: geen beeldquotum.
- Twee proefvideo's (hoodie 26 s, tips 40 s) per mail naar Daniel (Zoho SMTP, bijlagen 10 MB), ook in ~/Downloads/omnivaleur-explainer-proef/. Nog niet beoordeeld.
- Beperkingen: standen wisselen per zin (geen overgang tussen standen), mond alleen bij 4 van de 6 standen, scenes gebruiken eigen getekende kaartjes.

## 02-12-2026 avond: explainer proef 2 (na Daniels afkeuring: poppetje klopt niet, stem monotoon, fouten)
- Stem: nu ElevenLabs v3 per zin met emotietags en eigen pauzes (`explainer/voice_en.json` + `scripts/video/genvoice_multi.py`), daarna `timing.py`. Eerdere versie was monotoon.
- Poppetje: sprites K=1.2 zodat de brede standen niet buiten beeld vallen (handen waren afgeknipt); standen per zin handmatig gekozen (PLAN in render_explainer.py) met 0,14 s overgang; geschilderde mond vervangen door praatbeweging (squash op stemenergie).
- Fouten: whisper schreef "Omnivalor" (nu genormaliseerd), logokaart afgeknipt, bubbels overlapten tekst.
- Geen geluid door mij beluisterd. Verstuurd naar Daniels mail als proef 2. Repo mromidev/claude-animated-shorts bekeken: 3D three.js/Remotion (1,3 GB, zelfde familie als afgekeurd blokkerig 3D); alleen de geluidsmodule (SFX, muziek, ducking) is mogelijk bruikbaar.

## 02-12-2026 nacht: vergelijking explainer-pijplijn en cartoon-3d-short
- Skill `mromidev/claude-animated-shorts` geinstalleerd in `~/.claude/skills/cartoon-3d-short/` en een Remotion-project gebouwd in `~/shorts-3d/` (remotion 4.0.250, three 0.169, r3f 8, postprocessing 6, typescript 5.6; met TS 6 crasht de bundler). Het skill-pakket is geen volledig project: Root.tsx, index.ts, Kenney-props (404, optioneel) en Chrome-pad (Windows) ontbraken; zonder Kenney rendert hij toch.
- De skill is gebouwd rond een vaste brugstory: shots en geluid zijn op de seconde afgestemd op de oorspronkelijke stem. Een nieuw verhaal betekent story.ts, build.ts en cast.ts herschrijven. Daarom hebben we het meegeleverde brugverhaal gerenderd met een eigen stem (ElevenLabs v3, per zin ingepast in de shots, `~/shorts-3d/bridge-short/mkvoice.py`) en hun muziek en geluidseffecten (`mix.py`).
- Rendertijd ca. 30-50 min voor 67 s op deze Mac (10 kernen). Fix nodig: `fx.ink.dispose` bestaat niet in postprocessing 6 (`?.()`).
- Onze explainer: camera die per zin inzoomt, punch op sleutelwoorden, kleine rotatie, hop van het poppetje, plus eigen muziek en geluidseffecten (`explainer/audio_fx.py`, synthetisch, stem -9 dB boven muziek).

## 02-12-2026 avond: één vaste stijl, de 3D-reseller-wereld (Daniel: "dit is de perfecte stijl")
- Besluit Daniel: alle Engelse video's voortaan in de stijl van de cartoon-3d-short-skill (platte poppetjes in een 3D-wereld), mét Engelse ondertitels in één stijl, wekelijks op dinsdag, met langetermijnleren op CTA, hook en body en een echte backtest. Het verhaal moet voelen als een interessante video die toevallig bij reselling en Omnivaleur past.
- Gebouwd: eigen reseller-wereld (kamer met rail, schappen, bureau, pakketten, vier kleurenpaletten), 7 poppetjes met gebaren (juichen, telefoon, pakketje, schouderophalen, wijzen, handen aan het hoofd), effectkaarten (ping, check, kruis, munt, sterren, labels), productschermen (listing met kanaalchips, margecalculator, voortgang, stale stock, eindkaart), ondertitels, per-zin ElevenLabs v3 en muziek en geluidseffecten per video. Recept: `docs/video-3d-pijplijn.md`. Code: `scripts/video/reseller3d/`.
- Rendertijd: ca. 8 minuten per video van 40 tot 50 s (de brugvideo van de skill kostte 30 tot 50 minuten door zijn zware wereld).
- Vier video's, elk een ander pijnpunt, een andere vorm en een andere CTA, zodat de eerste meting meteen iets zegt over CTA, hook en vorm:
| Video | Pijnpunt | Vorm | Hook | CTA |
|---|---|---|---|---|
| double: The Hoodie That Sold Twice | dubbel verkocht | mini-drama | INZET | proef (7 dagen gratis) |
| price: The Five Euro Mistake | prijs | feit of mythe | FEIT | volgen |
| time: Seven Hours of Copy and Paste | uren kwijt | dag uit het leven | PIJN | delen |
| shelf: The Shelf That Ate Nine Hundred Euros | overzicht | reeks met hoofdpersoon | VRAAG | merk |
- Hypothese: de CTA "delen" haalt de meeste gedeelde per 1000 weergaven, "proef" de meeste aanmeldingen per bron. Dat is een gok; de vier video's verschillen op meer dan één punt, dus de eerste week bewijst niets. Bewijs komt uit herhalen met één wijziging per test (zie routine, stap 3).
- Niet gemeten: geluid beluisterd (ik kan niet horen); luidheid -16,4 LUFS gemeten. De sommen in de video's zijn voorbeelden (20 x 5 x 4 minuten, 6 + 2,40 + 4,50 + 12), geen klantcijfers; de 41 items en 900 euro in "shelf" zijn een verzonnen voorbeeldverhaal van Mina, niet van een klant.

### Feedback Daniel op de eerste vier 3D-video's (02-12-2026 avond)
"Opzich prima": sneller, afwisselende passende muziek die niet als AI klinkt, minder promo-achtig, soms gewoon resellertips of storytime in deze stijl zonder directe promotie. Doorgevoerd: stem 12% sneller en kortere pauzes (shelf 38,7 s naar 34,0 s), nieuwe muziekmotor met zes sferen en groove (`music3d.py`), kolommen `promo` (0 puur waarde, 1 zacht, 2 direct) en `music` in het CSV en in `trend_scores.py` (beide zijn nu factoren in de trend en backtest), regel in de routine: per week hoogstens één video met promo 2 en minstens één met promo 0, plus een ideeënbank voor tips en storytime in `docs/social-video-formats.md`. Niet beluisterd door mij: of de muziek echt minder AI klinkt weet alleen Daniel.
- (02-12 laat) Daniel wil niet-AI-herkende muziek: alle vier de video's opnieuw met sneller tempo (double 48,3 naar 40,6 s, price 50,9 naar 46,3 s, time 51,5 naar 42,9 s, shelf 38,7 naar 34,0 s) en echte Mixkit-nummers (Funkee Monkeee, Walking in the Park, Sleepy Cat, Curiosity; downloadtoestemming van Daniel, 13,6 MB). Muziek ca. 11 dB onder de stem; -16 LUFS gemeten. Niet beluisterd.

## Week 52, 17-12-2026: eerste Engelse blokreeks
Ingepland 18 t/m 24-12 om 16:00 op Instagram, Pinterest, Threads, Bluesky, YouTube en TikTok: vijf blokvideo's (videos9.py) plus button en sold-twice (op 15-12 al goedgekeurd). Hypothese: de blokstijl wordt langer bekeken dan de week-50-video's (YouTube 57%). Geleerd: korte uitroepen (NOTHING, lovely bike) komen soms verkeerd uit de stem, altijd transcriberen.

## 22-12-2026 EN week 53
Vijf blokverhalen, allemaal promo 0 tot 1, hook-types om en om, stemmen callum/dex om en om. Hypothese: herkenbare verkopersmomenten (still available, verkeerd adres) leveren meer gedeeld dan seizoensverhalen. Meten: gedeeld per 1000 weergaven na 31-12. Backtest nog te dun.
Extra 22-12 (variatie): drie reseller3d-video's (commentator/lijst/mythe, stemmen will/sarah/josh, 30-43 s). Test per video: vorm en stem (commentary), vorm en CTA delen (signs), hook ABSURD en pijnpunt prijs (fourminutes). Claim 'sold in minutes = te laag geprijsd' is vuistregel, niet bewezen. TikTok-tags met miljarden weergaven: #vintedtips #vintedseller #vintedhaul #vintedfinds.
