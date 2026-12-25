# Leerlog social video's NL

Bijgehouden door de wekelijkse donderdagroutine `docs/routines/social-videos-nl.md`. Nieuwste bovenaan.
Metingen: `docs/social-video-metingen-nl.csv`. Het Engelse leerlog (`docs/social-video-leerlog.md`) is startvermoeden, geen bewijs voor NL.

## 25-12-2026 (later): Daniel keurt schuur en oma af
"Laat die 2 video's maar zitten want die slaan nergens op." Uit de planning, nooit geplaatst. 31-12 en 1-1 zijn weer leeg op de NL-groep. Les: zijn ja op papier voorspelde zijn oordeel over de video niet.

## 25-12-2026: schuur en oma af, met twee echte stemmen (vervallen, zie hierboven)
Ingepland: "Wat zit er in de schuur?" (31-12, 21,1 s, 3,45 woorden per seconde) en "De tafel van oma" (1-1, 17,3 s, 3,2), 18:00 op de NL-groep. Te meten: worden deze dialogen vaker gedeeld per weergave dan de je-verhalen?
Techniek: twee stemmen in een opname werkt, maar het model leest de regieaanwijzing meestal hardop voor. `mkvoice_gemini.py` knipt die nu weg en controleert of het gesprek erna compleet is. Wie wat zegt is
nagemeten met een stemherkenner (alle 25 zinnen goed). In schuur stond zij in het eerste beeld half buiten beeld; gerepareerd. Niet met het oor beoordeeld.

## 24-12-2026 (avond, later): ik-vorm met eigen beelden, "te lui om te typen"
Op verzoek van Daniel, naar zijn eigen eerdere video (48 s, 4,4 woorden per seconde, presteerde matig). Nieuw: 41 s, 2,9 woorden per seconde, zelfspot in plaats van aanprijzing, product pas na 27 s, beelden die
elk woord tonen. Wacht op zijn oordeel, niet ingepland.

## 24-12-2026 (avond): Daniel kiest twee grappen, schuur en oma
Van negen grappen op papier koos hij er twee: allebei een gesprek met een slechte leugenaar. Gebouwd in `scripts/video/kast/` (`schuur.ts`, `oma.ts`); de echte stemmen volgen op 25-12 omdat het
dagtegoed op was (eenmalige taak `omnivaleur-schuur-en-oma-afmaken`), daarna ingepland op 31-12 en 1-1.

## 24-12-2026 (einde middag): Daniel over de zes video's
"Opzich prima, maar humor nog steeds niet ideaal, het komt de hele tijd wel een beetje op hetzelfde neer." Ze mogen geplaatst worden. Oorzaak: vorm verschilde, de grap niet (slachtoffer,
onredelijke ander, steeds groter, zuur slot). Humorgids en routine aangepast, vier ideeën met een andere motor in `docs/social-video-grappen.md`.

## 24-12-2026 (namiddag): zes verhalen ingepland, vier vormen, rustigere stem
Daniel: stem "heel snel", stijl goed ("ik ben hier wel fan van"), wel variatie en af en toe heel subtiel Omnivaleur. De 15 oude video's (12 EN, 3 NL) zijn verwijderd uit Schedchie.
NL 18:00: Vaste prijs (25-12), Ik ben een trui (26-12), De reseller in het wild (27-12), Ik ben er om acht uur (28-12), Mijn moeder heeft Marktplaats ontdekt (29-12), Wel goed inpakken (30-12).
Tempo van ruim 4 naar 3,0 tot 3,55 woorden per seconde. Omnivaleur alleen in beeld bij natuur (laptop) en mama (tablet); de eindkaarten zijn weg.
Te vergelijken: vertelvorm (je-verhaal, voorwerp, docu, weekdagen) op percentage bekeken en gedeeld. Let op: stem en vorm veranderen samen, dus dit wijst een richting en bewijst niets.
Fout hersteld: wenkbrauwen stonden in alle video's omgekeerd (bezorgd leek boos).

## 24-12-2026 (middag): stijl "Vaste prijs" goedgekeurd, drie verhalen ingepland
Daniel: "Ja, hierop door". Ingepland op de NL-groep, 18:00: Vaste prijs (27-12, afdingen), Ik ben er om acht uur (28-12, niet komen opdagen), Wel goed inpakken, hè? (29-12, verzenden).
Zelfde stijl, stem en slot; alleen de ergernis en de lengte (29,7 / 21,6 / 21,6 s) verschillen. Te meten: percentage bekeken en gedeeld, tegen de blokvideo's van week 51 en 52.
Fout onderweg: Gemini las het mok-script met een zwaar Engels accent. Opgemerkt doordat de herkenner Engels hoorde; `mkvoice_gemini.py` meet dit nu en weigert onder 90% Nederlands.

## 24-12-2026 (later): zeven animaties afgekeurd, eigen opnames ook niet, nieuwe basis gebouwd
Daniel keurde de blok-, stick-, chat- en tekstvideo's af (AI-slop) en wil ook geen video's van zijn eigen opnames. Wel animatie op het niveau van makers die viraal gaan.
Nieuw: "Vaste prijs" (29,7 s, 27 shots, 12 plekken, stem Gemini Achird, `scripts/video/kast/`). Nog niet ingepland, wacht op zijn oordeel. Niets hiervan is beluisterd.

## 24-12-2026: run afgebroken, ElevenLabs-tegoed op (55 credits, nodig ongeveer 6.000)
Geen video's gemaakt voor 27-12 t/m 02-01. De NL-posts staan alleen tot en met 26-12 ingepland, dus vanaf 27-12 is het kanaal leeg tot dit is opgelost.
Gedaan: onderzoek (`docs/social-video-trends-onderzoek.md`), meting van YouTube NL (zie onderzoek: korter dan 40 s wint, 73 s verliest) en drie nieuwe NL-blokverhalen geschreven en geregistreerd: `scripts/video/poly3d/videos11.py` (nl-kerstboom, nl-video, nl-oudnieuw). Ze zijn nog niet gebouwd (de stem faalde bij `build.py` met 401 quota_exceeded).
Geen noodstem gebruikt: de Gemini-stem is alleen voor lange video's goedgekeurd, een Nederlandse Kokoro-stem bestaat niet, en ik kan niet horen of een andere stem werkt.
Plan zodra er tegoed is: `build.py` en `render.sh` voor de drie blokken (callum, dex, callum), daarna stick2d (regels, dilemma) en een reseller3d-video, zelfde week, plaatsen 18:00 op de dan nog lege dagen.

## 17-12-2026: feedback Daniel op week 51
Drie 3D-animaties goed bevonden. Twee realistische POV-video's (checken, kerstavond) afgekeurd: beeld en stem klinken AI, verhaal random.
Vervangen door twee animaties zonder product: lamp (vijf euro, "Kun je dat bewijzen?") en trui (tante Ria koopt haar eigen trui terug).
Les: menselijk gevoel en comedie gaan boven afwisseling in soort; de grap moet zichtbaar zijn.

## Week 51, donderdag 17-12-2026: vijf video's (19, 21, 22, 23, 24 dec, 18:00)
Vijf en niet zeven: 18 en 20 dec waren al gevuld.
Meting (Schedchie, 8 t/m 16 dec): kringloop (3D, 16-12) Instagram 800 weergaven, 14,6 s, overslaan 34,5%, 2 bewaard, 5 likes; YouTube 491 na een dag. ergernissen (realistisch zonder stem) YouTube 1.157, Instagram 114 met 2,8 s en 69% overslaan. maat YouTube 953, Instagram 113. TikTok via Schedchie 0 op de laatste drie. n=1 per vorm: vermoeden, geen bewijs.
Gemaakt: nl-bank, nl-oma, nl-kalkoen (poly3d, meerdere stemmen, humorpoort: ketting met terugslag, oma is de enige met product) en nl-checken, nl-kerstavond (bestaande POV-clips, nu MET voice-over, na Daniels afkeuring van stille realistische video's; `scripts/video/montage_vo.py`, geen nieuw Modal-tegoed, AI-label aan).
Test: realistisch met stem tegenover eerder zonder stem (kijktijd Instagram). Gecontroleerd met faster-whisper: alle vijf herkend als Nederlands (0,93 tot 0,98); 'föhn' en 'typt' klonken vreemd en zijn vervangen. Uitspraak en accent niet beluisterd.
Open: TikTok NL via Schedchie haalt vrijwel niets; opnieuw beslissen of met de hand.

## Week 50, zondag 13-12-2026: ronde gestopt, niets gemaakt of ingepland
Daniel wees op 13-12 de cartoonstijl af; render gestopt, onderstaande volgorde vervalt. Zie `docs/social-video-onderzoek-2026-12.md`.
De ronde van donderdag 10-12 brak af (API onbereikbaar) met scripts en twee stemmen klaar; op 13-12 op Daniels verzoek afgemaakt. De donderdagronde van 17-12 plant daarom vanaf 20-12.
Meting 13-12: YouTube 942 (laatsteprijs), 872 (avond), 732 (foto), 562 (dubbel), 536 (prijs), 505 (overzicht), 149 (uren, 3 dagen oud); Instagram 109 tot 219; TikTok 0 op alles behalve overzicht (159, via Schedchie).
Backtest: te weinig data, alle verschillen zijn ruis. Vermoeden: koper-humor (laatsteprijs) doet het op YouTube goed, de som (uren) slecht.
Gemaakt (stem Charlie, 15 tot 22 s, meerdere plekken): nogerbij (13-12, herhaling koper-storytime), kringloop (14-12, promo 2), maat (15-12, tip), ophalen (16-12, koper-storytime), tape (17-12, vraag aan het eind), honderddagen (18-12, promo 1), laarzen (19-12, promo 2). Shotlijsten in `nl_week50.py`, nieuwe plek `kringloop`.
Week B van het plan (echte Nederlandse stem tegenover huidige) is NIET uitgevoerd: de ElevenLabs-sleutel mag geen stemmenbibliotheek lezen (voices_read).
Geen voorbeeldaccounts of TikTok Creative Center bekeken. Stem en muziek niet beluisterd.

## Feedback Daniel op week 49 (03-12-2026)
Goedgekeurd en ingepland, maar: te promo-achtig en te statisch op één plek. Volgende keer laten zien wat er gezegd wordt (foto maken = naar buiten en echt fotograferen), meerdere scènes, meer bewegingen, verhaal in plaats van telewinkel. Vastgelegd in `docs/routines/social-videos.md` onder De stijl.

## Week 49, donderdag 03-12-2026: eerste NL-reeks in de 3D-reseller-stijl (7 video's, 4 t/m 10 dec, 18:00)
Meting: alleen de beginstand (YouTube 1.439 / 734 / 405, Instagram ~125, TikTok 0), nu in `social-video-metingen-nl.csv`. Backtest kan nog niet (n=3, één week): alles 'onzeker', verdeeld over de niveaus. Geen voorbeeldaccounts of TikTok Creative Center bekeken (geen tijd naast zeven video's); eerste punt voor 10-12.
Gemaakt (stem Charlie, eleven_v3, Nederlands, één stem voor de hele week): avond (replicatie van de beste NL-video, dag uit het leven, promo 1, 25,7 s), laatsteprijs (Marktplaats-afdinger, storytime, promo 0, 21,7 s), foto (fototip, promo 0, 23,6 s), dubbel (mini-drama, promo 2, 21,3 s), prijs (snel verkocht = te goedkoop, promo 0, 21,8 s), overzicht (korte test met merk-CTA, promo 1, 19,9 s), uren (som 20x4x4, promo 2, 18,3 s).
Testweek A: TikTok met de hand op 4, 6, 8 en 10 dec (avond, foto, prijs, uren), via Schedchie op 5, 7 en 9 dec. Uitslag 12-12.
Gevonden en gerepareerd: emotietags stonden als eerste ondertitelwoord in beeld (ook in de Engelse video's van week 49); pillen vielen bij dichte camera's buiten beeld; schermteksten waren Engels. Alle drie opgelost in de pijplijn.
Open: kortste video 18 s, de 12 tot 15 s-test haalde ik niet (6 zinnen geeft al 18 tot 20 s); volgende keer 5 korte zinnen. Stem niet beluisterd. Muziek: 4 nummers voor 7 video's, dus funk, akoestisch en chill twee keer.

## 03-12-2026: NL volgt nu de Engelse routine volledig
Daniel: beide lijnen dezelfde nieuwste regels en skills. Vanaf nu de 3D-reseller-stijl (skill `cartoon-3d-short`), één stem per video, 7 per week, zelf inplannen.
De dialoog- en poppenspelstijl hieronder is vervallen. Eerste NL-cijfers (via Schedchie): YouTube 1.439 / 734 / 405, Instagram ~125, TikTok 0; korter deed beter.

## Keuze van Daniel, 26-11-2026
Hij plant 4, 5 en 6 in en vond die het leukst (alle drie de dialoog- en grapvideo's boven de vertaalde ronde 1). Inspiratieaccounts voor de komende weken: nuri.sse, renno.app, semigenius, eventueel unecessaryideas (zie routine). Nog niet bekeken, dat is de eerste taak van de run van 03-12 naast het meten.

## Week 48, donderdag 26-11-2026 (ronde 2): echt nieuwe verhalen, snellere video's, menselijkere stem
Daniel over de vertaalde ronde: Kevin (C) beviel, maar te langzaam en de stem klonk te veel AI; en het waren vertalingen. Nu drie nieuwe NL-verhalen, elk een nieuw format: sollicitatie (dialoog, A), Sven en de elf dagen (tijdsprong met droge verteller, B), eten staat klaar (relatiesketch, kruisgesneden, C).
Stem: alleen premade stemmen beschikbaar (sleutel kan geen bibliotheek lezen); acht stemmen en twee instellingen gemeten op toonspreiding. Josh (de stem van de eerste ronde) was het vlakst (sd 3,9 halve tonen); Liam, Charlie, Callum, Jessica waren expressiever (sd 5 tot 7). Nu per personage een eigen stem (`genvoice_multi.py`), korte zinnen met herstarts en aarzelingen, stabiliteit 0,25 tot 0,5, tempo 1,18 tot 1,22 en stiltes ingekort. Gemeten: sd 4,9 / 5,6 / 7,1 halve tonen. Ik kan niet horen of het Nederlands natuurlijk klinkt: Engelse premade stemmen kunnen een accent hebben. Echte oplossing: Daniels eigen stem, of een Nederlandse stem uit de ElevenLabs-bibliotheek (vraagt een sleutel met voices_read).
Snelheid: lengte nu 24 / 26 / 19 s (was 33 tot 45), ca. 1 shot per seconde, snijden op het woord, kruissneden tussen twee kamers. Lengte per video is de testvariabele naast het format.
Open: de beweging van de poppetjes bij dialoog is beperkt (profielshots); gesproken tekst beweegt de mond, geen gebaren per zin. Baard van Sven is een grijs blok. Zelf geen voorbeeldaccounts bekeken in deze ronde.
Eerlijke afweging: hypothese is dat dialoog en herkenbare humor beter scoort dan voice-over; zonder NL-data blijft dat een hypothese.

## Week 48, donderdag 26-11-2026: eerste NL-ronde (3 video's, 3 stijlen)
Meting: er is nog niets op het NL-subaccount geplaatst (alleen EN-posts van 25 en 26-11 in Schedchie), dus geen cijfers en alle formats 'onzeker'. Trendronde, voorbeeldaccounts en GSC/GA4-hoeken niet gedaan in deze run (alleen de bouw); eerste echte NL-onderzoek volgt op 03-12.
Gemaakt met de 3D-pijplijn, NL-versies van de drie EN-verhalen (zelfde shotlijst, woordindex automatisch omgezet per zin): hoodie-stad (A lowpoly, 36 s, 626 tekens ElevenLabs), vannacht-twaalf-uur-veertig (B toon, 33 s, 501 tekens), kevin-twee-kopers (C realistisch, 45 s, 769 tekens). Luidheid -14,1/-14,0/-14,0 LUFS, piek -1,7/-1,0/-1,2 dBFS. Stills en tegelsheet per video bekeken. Stem niet beluisterd.
Eigen fout onderweg: eerst drie 2D-tekstvideo's gemaakt (757 tekens verspild) terwijl de EN-routine sinds 25-11 poppetjes in 3D gebruikt; door Daniel gecorrigeerd en weggegooid. Les: lees bij een NL-routine eerst wat de EN-routine DEZE week levert, niet het oudere recept.
Open: lengte 33 tot 45 s ligt boven de 15 tot 25 s uit de routine (EN is ook ~35 s); dashboard in beeld is Engels; Drive-upload niet gedaan (geen lokale Drive-map, connector kan geen grote video's).

## Start, 26-11-2026
Daniel startte een NL-lijn: eigen Schedchie-subaccount "Omnivaleur NL", alleen Instagram, TikTok en YouTube, plaatsing elke donderdag.
Nog geen NL-data en geen NL-voorbeeldaccounts bekeken. Eerste run: donderdag 03-12-2026.

- 24-12-2026: video in ik-vorm "Nee, nee, nee" (eigen beelden) klaar in twee stemopnames, wacht op keuze van Daniel, niet ingepland. Daniel wil hiervoor een gewone Nederlandse stem, geen kloon van zijn eigen stem. Werkwijze in docs/routines/social-videos.md.

- 25-12-2026: "Nee, nee, nee" was Daniel te overdreven. Twee nieuwe naar zijn voorbeeld "Tijd om rijk te worden": "zoveel kleding" (eigen beelden, 41 s) en "derde keer overtypen" (verzonnen persoon via Flow, 28 s, 40 gratis punten). Wachten op zijn oordeel, niet ingepland.
