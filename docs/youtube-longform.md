# Lange YouTube-video's (horizontaal, sinds 22-12-2026)

Vaste routine: `docs/routines/youtube-lang.md` (ma en vr 17:30). Dit bestand is het recept.

Opdracht Daniel: uitlegvideo's van een paar minuten of langer, 1920x1080, Engels, met voice-over en zonder gezicht. Echte beelden, veel beweging,
geen AI-slop, onderwerpen op basis van zoekdata. Eerste twee video's: 22-12-2026, zie "Geplaatst".

## Oordeel van Daniel op proef 1 (22-12-2026): dit gaat voor op de stijl hieronder
- Goed begin, maar: altijd ondertitels in beeld, informatiever, en beeld en stem minder AI-achtig, liefst met echte beelden (hoeft geen eigen materiaal te zijn).
- De stem legt rustig uit met gezag, zonder spanning; spanning hoort bij de shorts. Gekozen stem: Gemini `Sadaltager` (`gemini-3.8-flash-tts`, gratis sleutel).
- Nieuw script: `vinted-algorithm-v2.json`. Drie stijlproeven in `remotion/proef.tsx` (gefilmd, echte productfoto's, animatie). Hij koos daarna voor twee volledige versies, zie hieronder.
- Deze stem leest de regieaanwijzing hardop voor: zoek met de spraakherkenning waar de echte tekst begint en knip alles ervoor weg.
- Stockclips: Mixkit, 720p (1080p geeft 403). Dozen in Daniels eigen filmpjes tonen verzendlabels: niet gebruiken zonder die weg te snijden.

## A/B: twee stijlen, zelfde verhaal (Daniel, 22-12-2026)
Daniel vond de proefjes "top" en vroeg twee volledige video's: stijl 1 en 2 gecombineerd, en stijl 3. Eisen: snelheid en gezag behouden, informatief en aantrekkelijk samen.
- A (`VA`, `remotion/va.tsx`): gefilmd beeld (Mixkit) en echte productfoto's. B (`VB`, `remotion/vb.tsx`): getekend, met een marineblauwe fleecejas als hoofdpersoon.
- Zelfde script, stem, muziek en ondertitels, zodat alleen de stijl verschilt. Gedeelde uitlegscenes (som, weekschema, grafiek, markten) staan in `kit2.tsx` met een thema per stijl.
- `Cuts` in `kit2.tsx`: een lijst shots met begintijd op het gesproken woord; elk shot loopt tot het volgende.
- YouTube kan titels en thumbnails testen, geen hele video's. Vergelijk stijlen dus op het percentage dat na 30 seconden nog kijkt en de gemiddelde kijktijd.
- Stem: `voice.py <naam> gemini`. Het gratis model heeft een daglimiet (op 22-12 na ongeveer tien aanvragen); `gemini-3.8-flash-lite-tts` heeft dezelfde stem en een eigen limiet (samenvatting van v2).
  De stem leest soms de hele tekst twee keer: het script neemt de laatste keer. Let altijd op de regel "gehoord anders".
- Controleer stockclips op leesbare adressen of namen (42136 toont verderop een bezorgadres: alleen de eerste 2 seconden gebruiken).

## Plaatsen (Daniel, 22-12-2026: "plaats ze allebei, optimaliseer voor SEO")
- Elke video krijgt een eigen zoekwoord uit `seo_data.py volume` (gb en us). Zoekwoord vooraan in titel (max 60 tekens) en eerste zin van de beschrijving. Nooit twee video's op hetzelfde woord.
- Hoofdstukken: eerste regel 0:00, minstens 3, elk minstens 10 seconden, met zoekwoorden in de namen. Drie hashtags onderaan. Categorie 27 (Education), geen Made for kids.
- Hoofdlink is `omnivaleur.com/v/<kort>`, in de tweede alinea: die telt de klik en geeft `utm_campaign=yt-<onderwerp>` mee. Links naar artikelen houden de lange vorm.
- Upload: bestanden boven ongeveer 50 MB weigert onze Supabase-emmer. Gebruik Schedchie `create_upload_slot`, `curl -T` naar de link, `confirm_upload`, dan `schedule_post` als private met de thumbnail als `cover`.
  Daarna in Studio ondertitels (.srt), tags en eindscherm, en pas dan openbaar of ingepland. Chrome kan zelf hoogstens 10 MB uploaden.

### Geplaatst
| Video | Zoekwoord (gb+us per maand) | Stand | Campagne |
|---|---|---|---|
| A gefilmd: [How the Vinted Algorithm Works](https://youtu.be/Ve_EFmNLO7Y) | vinted algorithm (280) | openbaar 22-12-2026 | `yt-vinted-algorithm` |
| B animatie: [How to Get More Views on Vinted](https://youtu.be/xrKj73uzkYM) | how to get more views on vinted (800) | gepland zo 27-12-2026 18:00 | `yt-vinted-views` |

- Beide video's hebben hetzelfde verhaal; daarom vijf dagen ertussen en een eigen titel, beschrijving, hoofdstukken en thumbnail.
- Vanaf di 29-12: zet in Studio het rechtervak van het eindscherm van A op video B (nu tijdelijk een Short), en meet beide video's met de dinsdagroutine.
  Vergelijk op gelijke leeftijd (eerste 7 en 28 dagen): percentage dat na 30 seconden nog kijkt, gemiddelde kijktijd, klikpercentage, aanmeldingen per campagne.
  Zoekwoord, titel, thumbnail en dag verschillen ook, dus het verschil is een aanwijzing en geen bewijs voor de stijl.

### Op de website
- Elke nieuwe lange video komt ook in de artikelen die hetzelfde uitleggen: `backend/content/artikel_video.py` (video, moment van openbaar worden, artikelen). Thumbnail als jpg in `frontend/assets/blog/video/`.
- Een ingeplande video verschijnt vanzelf op het tijdstip `openbaar`; tot dan toont het artikel de volgende in de rij. Verschuif je de datum in Studio, pas hem hier ook aan.
- YouTube laadt pas na een klik (snelheid en cookies). De YouTube-ondertitels gaan uit, omdat ze al in beeld staan. Afspelen telt in GA4 als `artikel_video`.
- Controleer eerst of het artikel hetzelfde zegt als de video. `relisting-vs-bumping-second-hand` beloofde dat opnieuw plaatsen de rangschikking reset; dat is op 22-12-2026 aangepast en daarna kreeg het artikel de video.

- De klikteller telt alleen een echte paginaklik. Linkcontroles tellen niet, en ook niet wie het dashboard al eens opende (de service worker verandert het verzoek): je eigen Chrome telt dus niet mee, test in een schone browser.

### Nagesproken geluid (23-12-2026)
- Daniel keurde de Nederlandse stem goed (23-12-2026, Sadaltager via `gemini-3.8-flash-tts`): zo houden. Duits en Frans heeft hij niet beoordeeld.
- `dub.py <naam> <nl|de|fr>`: zelfde stem, op de tijden van de Engelse video. Bij exitcode 0 past alles en is elke zin teruggehoord. Kortere spreektekst: `<naam>.dub.json`.
- De stem leest de regieaanwijzing vaak hardop mee. Het script zoekt daarom de eerste echte woorden van elke alinea en knipt daar. Nooit een spoor plaatsen zonder die controle.
- Gemini geeft een lang antwoord soms in twee delen: plak alle delen aan elkaar, anders lijkt het alsof er zinnen ontbreken.
- Studio, Talen, klik op de taalnaam: beschrijving en Audio staan in één venster. Bestand kiezen, Publiceren, daarna Updaten. Het verwerken duurt even ("Verwerken 95%").
- A en B delen script en tijden, dus dezelfde drie bestanden staan bij allebei.

### Nieuwe video zonder oude mee te slepen (23-12-2026)
- Elke video een eigen scènebestand met eigen woordtijden (voorbeeld `remotion/ship.tsx`), eigen ingang en eigen kleine bestandenmap. Bundelen duurt dan 5 seconden, een hele render ongeveer 3,5 minuut:
  `BUNDEL=remotion-tmp/ship-bundle INGANG=src/videos/long/index-c.ts PUBLIEK=public-ship COMP=VC node scripts/long.mjs bundle|stills|video`.
- `zIndex` in een scène blijft zichtbaar in het volgende beeld als dat in dezelfde scène met een veeg binnenkomt. Gebruik de tekenvolgorde, niet `zIndex`. Bouwstenen met `zIndex: -1` krijgen `isolation: isolate`.
- Kaarten die pas op hun woord verschijnen laten het beeld seconden leeg: zet ze meteen gedimd neer en laat ze oplichten.
- `voice.py`: werd het eerste woord anders verstaan ("vintage"), dan bleef de regieaanwijzing in alinea 1 staan. Hersteld. Kijk altijd of alinea 1 niet veel langer duurt dan de tekst.
- Wacht de video op akkoord, zet hem dan in `artikel_video.py` met `openbaar: None`: de korte link werkt, geen artikel of dashboard toont hem.
- Vinteds hulppagina's hebben dichtgeklapte stukken: klik alle knoppen in het artikel open voor je leest. Bedragen verschillen per land (.com, .co.uk, .nl).
- Studio, ondertitelbestand: vang de klik op het bestandsveld op, maar verander het id van dat veld niet, anders gebeurt er na het kiezen niets.

### Lessen van 26-12-2026
- Geen woorden als "this week" of "last year" in de stem: de video staat er jaren. Een datum hoort in beeld.
- Een woord uit de stem knippen kan als de daglimiet op is: knip op het stilste punt, laat het terugluisteren, en sla het op onder de naam die bij de nieuwe tekst hoort.
- `at('alinea', 'woord')` pakt het eerste voorkomen. Bij "in", "and", "says" en "find" altijd het volgnummer controleren, anders wisselt een scène te vroeg.
- Vier Shorts uit twee video's in een bestand: `remotion/kort.tsx`. Thumbnails met tekeningen uit de video zelf: `thumbs/annuleer_tijd.py`.
- Studio, eindscherm: "Importeren uit meest recente video" neemt de juiste tijd en vakken over. Studio, taal van de video: wacht tot de video verwerkt is, anders wordt de keuze niet bewaard.

### Talen en Shorts (22-12-2026)
- Studio, Talen, Taal toevoegen: eerst titel en beschrijving, dan "Handmatige ondertiteling", Bestand uploaden, Met timing. Na Publiceren staat er "1 gepubliceerd".
  De bestandskiezer opent een venster van de Mac: vang `HTMLInputElement.prototype.click` op en vul het invoerveld met `file_upload`.
- Een kijker met een Nederlandse, Duitse of Franse YouTube ziet daarna vanzelf de vertaalde titel. Controleer dus de Engelse titel in Studio, niet op de pagina.
- Shorts uit de lange video: `remotion/short.tsx` (`SH1`, `SH2`), zelfde stem en woordtijden. Bouwen in een eigen bundel: `BUNDEL=remotion-tmp/short-bundle`.

### Studio, wat eerder misging
- Een geüploade .srt is eerst een concept: open Ondertiteling en klik op Klaar, anders ziet de kijker hem niet. Controle: de speler meldt dan een eigen `en`-spoor.
- Eindscherm "Meest recente upload" pakt ook een ingeplande video en toont dan "niet beschikbaar". Kies een specifieke video. Vakken: 7:02:15 tot het eind (minimaal 5 seconden).
- Enter in het datumveld klapt het inplannen dicht: kies datum en tijd uit de lijst. Kijk na het opslaan altijd op de echte pagina.
- De browser kan alleen bestanden uit de projectmap uploaden, niet uit Downloads.
- AI-label: niet nodig voor een algemene AI-stem zonder echte personen of realistische scènes.

## Stijl
- De huisstijl van omnivaleur.com: kobalt, mint, inkt, papier, letter Clash Grotesk. Geen poppetjes en geen gegenereerde beelden. Een spijkerjas is de hoofdpersoon van begin tot eind.
- Elke scène is een pure functie van de tijd. Beelden starten op het gesproken woord: `at('alinea', 'woord')`. Een andere stem of tekst vraagt dus geen handwerk aan de timing.
- Elke bewering heeft een bron, of de video zegt dat het onze lezing is. Voorbeeldbedragen heten "example amounts", het dashboard "demo account".
- Omnivaleur komt pas laat en kort (hier vanaf 4:43, ongeveer 13 seconden).

## Maken (werkmap `~/shorts-3d`, code in `scripts/video/long/`)
1. Script in `<naam>.json`: `lines` (alinea-id en tekst; een nieuw voorvoegsel is een nieuw hoofdstuk), `geluid`, `youtube`.
2. `~/claude-animation-skills/kit/.venv/bin/python voice.py <naam>` (Kokoro, gratis) of `... <naam> elevenlabs` (ongeveer 5.400 credits per video van 5,5 minuut).
   Het script print waar de spraakherkenning iets anders hoorde dan de tekst.
3. `cap_ui.mjs` neemt de bewegende dashboard-demo op. Draai het in een map met `demo-dashboard.html`, `dash-sale.html` en `assets/`.
4. Scènes: `remotion/a.tsx`, `b.tsx`, `c.tsx`, bouwstenen in `kit.tsx`. Werkkopie: `~/shorts-3d/src/videos/long/`.
5. `node scripts/long.mjs bundle`, dan `stills <map> 0.333 t1,t2,...`. Bekijk minstens elke 3,5 seconde een beeld. Bij proef 1 vond dat zo'n twintig fouten (lege stukken, afgesneden tekst).
   Eerst `cp -R public/long public-long/long`: de bundel gebruikt `public-long`.
6. `audio.py <naam>`, `node scripts/long.mjs video out/long/<naam>.silent.mp4`, daarna samenvoegen met ffmpeg. `teksten.py <naam>` maakt ondertitels, beschrijving en hoofdstukken.

## Valkuilen
- Vinted toont een botcontrole aan een geautomatiseerde browser. Niet omzeilen: maak een eigen citaatkaart met de bron erbij.
- Het ElevenLabs-tegoed (45.633 per maand) raakte op 22-12 leeg tijdens deze proef. De socialroutines gebruiken hetzelfde tegoed.
- Ik kan de stem en de muziek niet beluisteren, alleen meten.

## Onderwerpen, op vraag (YouTube Data API en Search Console, 22-12-2026)
Vervangen door de rij in `logboek.json` (kans, vertoningen, volume). De tabel blijft staan als bewijs.
Vergelijk weergaven met abonnees: een klein kanaal met veel weergaven betekent dat het onderwerp trekt.

| Volgorde | Onderwerp | Bewijs |
|---|---|---|
| 1 (proef) | How the Vinted algorithm works | 39.659 weergaven bij 4.100 abonnees, in 11 weken |
| 2 | If I started on Vinted in 2027 | 109.089 weergaven bij 6.010 abonnees |
| 3 | Selling tips I wish I knew sooner | 99.788 weergaven bij 3.860 abonnees, in 2 maanden |
| 4 | How to make a bundle on Vinted | 13.273 vertoningen van ons artikel in Google, positie 9 |
| 5 | Marktplaats in English | 6.794 vertoningen op "marktplaats english", positie 6 |
| 6 | Is crosslisting worth it (eerlijk, met rekensom) | 68.185 weergaven op "Exposing the Truth About Cross-Listing Tools" (161.000 abonnees) |
| 7 | How to price second-hand clothes | ons artikel: 1.601 vertoningen, positie 6 |
| 8 | Omnivaleur-handleidingen (starten, eerste artikel, verkoop) | weinig zoekvraag; bedoeld voor klanten en de proefperiode |

Nederlands: op "marktplaats verkopen tips" haalde maar een lange video veel weergaven (177.696), de rest bleef laag.

## Thumbnails: wat werkt (onderzoek 22-12-2026, Daniel: "mogen wel aantrekkelijker")
- vidIQ, 500 doorgebroken video's (juli 2026): gezicht in 69% van alle en 80% van de top 50, contrast 56% en 46%; 28% geen tekst, 24% één tot drie woorden; overdreven gezicht maar 5%. Samenhang, geen bewijs van oorzaak.
- Eigen telling, 26 best bekeken Vinted-video's op YouTube: bijna altijd een groot gezicht, het woord Vinted groot in beeld en een telefoon, scherm of geld als bewijs. Onze eerste twee hadden niets daarvan.
- Dus: één groot gezicht (mag getekend zijn), Vinted leesbaar, hooguit vier of vijf woorden, één beeld van het probleem. Bekijk hem altijd op telefoonformaat naast de concurrenten. Geen verzonnen bedragen of cijfers als resultaat.
- Loopt sinds 22-12-2026: video A, A/B-test "alleen thumbnail", A1 tegen A2 (uitslag binnen 2 weken). Studio kan ook titels testen, of titel en thumbnail samen: test er steeds één tegelijk. Video B: B3 tegen B1 en B2 starten na 27-12.
- YouTube Studio test drie thumbnails tegen elkaar ("Test & compare", alleen op de computer, niet bij privé-video's) en kiest op kijktijd. Bij weinig vertoningen komt er geen winnaar.
- `maak.py` zoekt zijn beelden in een map `src` ernaast: zet voor het bouwen een kopie van `~/shorts-3d/thumbs-src` klaar in een werkmap buiten de repo, samen met het script.
- **Nooit Daniels eigen gezicht of foto in een thumbnail of video** (Daniel, 22-12-2026).
- Opties A1, A2 en B1-B3 met bouwscript: `scripts/video/long/thumbs/`. Daniel koos op 22-12-2026 A1 (video A) en B3 (video B); de rest is testmateriaal. Een nieuw plaatje op de site krijgt een nieuwe bestandsnaam, anders toont de browser het oude.
