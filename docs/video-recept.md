# Recept: Omnivaleur-video's in de stijl van renno.app

Gebouwd op 10-11-2026 (versie 1 tot 3). Code staat in `scripts/video/`. Werkmap per video: kopie daarvan.

## Opzet
- Basis: `~/claude-animation-skills/` (kit met stem, woordtiming, node_modules met three en playwright, .venv met python 3.13).
  Herstel: `gh repo clone artemnovitckii/claude-animation-skills ~/claude-animation-skills`, daarna `install.sh --voice`.
  Op deze Mac faalde python 3.14 bij `ensurepip`: maak de venv met `/usr/local/bin/python3.13`.
- Aanvullende skills (geklooid naar de thuismap): `~/huashu-art-motion`, `~/huashu-motion`, `~/earshot`.
- Stappen: `script.json` (voice-overregels) → Kokoro stem (`am_michael`, snelheid 1.05) → `words.py` (Parakeet, woordtiming)
  → `captions.py` print CAPTIONS en DURATION → shots in `src/shots.js` getimed op de voice-over → `node render.mjs video silent.mp4 30`
  (720x1280, ongeveer 0,55 s per frame, 18 s kost 5 minuten, in de achtergrond draaien) → `sound.py` (muziek en geluidjes) → ffmpeg mixen
  (amix, loudnorm I=-14, schalen naar 1080x1920).
- Poppetje: `src/blocky.js`. Armen worden met `solveArms` op de toetsen gezet, zodat handen precies op het toetsenbord zitten.

## Wat Daniel afkeurde en hoe het is opgelost
- Te statisch (alleen een laptop): 17 snelle shots in uiteenlopende omgevingen met whip-overgangen.
- Poppetje door de laptop: deksel aan de verkeerde kant, stoel te ver weg, handhoeken fout. Gemeten met `clip.mjs` (kogel tegen kist, drempel 0,3):
  388 doorsteken naar 0. Draai `clip.mjs` na elke wijziging.
- Oude dashboardbeelden met "6 dagen proef" en "Coming soon": vers vastleggen uit het ingelogde dashboard.
- Geluidjes te luid en piepend: zachte druppel en zoef, bed eerst normaliseren, geluidjes erna op piek 0,16.

## Valkuilen
- Eén hulp uit het skill kan stil falen: controleer dat `silent.mp4` echt de verwachte lengte heeft.
- Een patch in een python-script dat stilvalt laat het oude bestand staan: draai na elke patch de test opnieuw.
- Geluid is nooit beluisterd door mij: gebruik earshot om te meten (luidheid, verstaanbaarheid), niet "klinkt goed".

## Geluid meten met earshot (10-11-2026)
Installeren: `cd ~/earshot && python3.13 -m venv .venv && .venv/bin/pip install -e ".[mcp]"` (duurt even, torch).
Gebruik: `.venv/bin/python -m earshot measure film.mp4` en `... critique film.mp4 --fast`.
Meting proef3: -12,0 LUFS (doel was -14, loudnorm kwam hoger uit), top -1,5 dBTP, bijna alles groen, geluid valt in 84% op een beeldwissel.
Zwak: de luidste 3 seconden zijn maar 0,6 LU luider dan de rest (vlak, geen uitschieter), geen stilte vlak voor de grote klap
(4 van 7 referentiefilms hebben die), klank wat dof (1012 Hz tegen 1183 tot 3030 Hz bij de referenties), en volledig mono.
Verbeterpunten voor de volgende video's: een stop-down van 0,2 tot 1 s vóór de grote wissel, een duidelijker piek in de laatste klap,
iets helderder muziek, en mix op -14 LUFS controleren in plaats van aannemen.

## Menselijker maken (12-11-2026, Daniel: "het lijken echt AI video's")
Onderzocht: AI-video's verraden zich door een monotone stem zonder emotie, sjabloonopbouw, beelden die op elkaar lijken en een perfect vaste camera (bronnen zijn blogs, geen studies). Wat nu in de pijplijn zit:
- Stem: Chatterbox (`~/chatterbox-venv`, `stemtest/gen.py`; vraagt `setuptools<81`) in plaats van Kokoro: toonspreiding 5,7 tot 6,1 halve tonen tegen 3,3, meer beweging. Op een Mac met 8 GB is hij zwaar: 2 tot 4 min per zin als er niets anders draait, uren bij geheugentekort. Eerst Spotify en andere zware programma's sluiten, nooit gelijk renderen of librosa draaien.
- Script casual ("Okay, ...", "And honestly?"), `assemble.py` plakt de regels met wisselende pauzes (geen vaste 0,22 s) en bouwt bijschriften en `LINES` voor `retime`.
- Beeld: dikke vette bijschriften met pop, handheld camerawiebel, meer filmkorrel, om de derde cut hard in plaats van zwiep, geen bijschrift over de eindkaart.
- Geluid: `sound3.py` (bed zachter, geen blip per bijschrift, kamertoon), `mix.sh`, daarna limiter-ronde tot -14 LUFS en piek onder -3 dBFS.
- Meten: `intonatie.py` (toonbereik, tempo, pauzes). Toonhoogte alleen zegt niet of het menselijk klinkt; ik kan niet horen. Stemgelijkheid tussen regels: cosinus 0,74 tot 0,91 (Chatterbox VoiceEncoder).
- Echt menselijk blijft Daniels eigen stem. Opleveren: Downloads plus Drive-map `Omnivaleur/Social video's week 46`, nergens anders.

## Drie totaal verschillende formats (12-11-2026, Daniel: "duidelijkere story, sterkere haak")
Uit het onderzoek (blogs, geen studies): resultaat of inzet in de eerste 1 tot 2 seconden, één functie per video, het echte scherm laten zien, een terugkerend personage (Duolingo-aanpak), en een verhaal met inzet, draai en einde. Gebouwd als `vA.js` (storytime met vriendin en samen eten), `vB.js` (demo eerst, geen poppetje, getallen en echt dashboard, 7 dagen gratis) en `vC.js` (hoodie met gezicht die twee keer verkocht is). Per video een andere stem: Chatterbox met een referentieclip van Kokoro (`stemtest/gen2.py`, `ref_X.wav`), dat houdt de stem gelijk binnen een video. Daniel kiest welke het wordt; de keuze en de meting van 17-11 horen in het leerlog.

## Nieuwe pijplijn: geanimeerde uitleg (24-11-2026, Daniel: "niet hyperrealistisch, wel mooie, logische animaties")
Eerst de oude 3D-route gelaten (zwaar, leek op AI). Nu 2D motion graphics: `scripts/video/motion/engine.js` (tijdlijn, bijschriften uit de woordtiming, audiocues), `kit.js` (logo-chips, stempels, telefoon, laptop, klok) en een bestand per video in `motion/videos/`. Alles is een pure functie van de tijd; scènes starten op `at('woord')` uit de stem, dus nieuwe tekst betekent nieuwe timing zonder handwerk.
- Stem: `genvoice.py` (ElevenLabs `eleven_multilingual_v2`, premade stem-id's, scripts in `week48-scripts.json`), `words.py` voor woordtiming. Voor Nederlands `genvoice_ts.py` (with-timestamps), want Parakeet is Engels en geeft dan nepwaarden.
- Beeld: `V=<naam> node render2.mjs video out/<naam>.silent.mp4 30` (±0,17 s per frame, 20 s in 2 minuten, vijf tegelijk kan). Eerst `stills` bekijken met `sheet.py`.
- Geluid: `render2.mjs cues`, `audio2.py <naam> <stijl>`, `mix2.sh <naam>` (twee-pass loudnorm, doel -14 LUFS, piek onder -1,5 dBTP). Let op: `alimiter` zet het niveau zelf terug omhoog tenzij `level=0`.
- Assets in `scripts/video/assets/` (logo's en dashboardcrop uit `frontend/assets`). Het dashboardbeeld is oud maar echt; vers vastleggen kan alleen ingelogd.
- Valkuil: bij scènes met een grote bijschrifttekst die hetzelfde zegt, bijschrift uitzetten met `capOff(a, b)`.


## 3D-pijplijn (25-11-2026, Daniel: "zoals deze video's die op Instagram scoren")
- Map `scripts/video/motion3d/`: `engine.js` (shots, camera, captions, eindkaart), `rig.js` (poppetje in drie stijlen: blocky, toon, real; animaties idle, walk, run, wave, panic, type, angry, cheer, point, shock, think, shrug, carry, phone, fight, sad, laugh, sleep, clap, lie, sneak), `sets.js` (kamers, straat, tuin, ruimte, studio, mensenmassa, props zoals hoodie, jas, telefoon, laptop met echte schermtextuur). Video's staan in `motion3d/videos/<naam>.js`.
- Werkvolgorde: script in `week48-scripts.json` (voice, lines), `python3 genvoice_ts.py <naam>` (ElevenLabs met woordtimings), dan de shotlijst schrijven met woordindexen (`W(i)` uit `vo/<naam>.words.json`), stills controleren (`PAGE=motion3d.html V=<naam> node render2.mjs stills 1,3,5 stills/x` en `python3 sheet.py stills/x`), `render2.mjs cues`, `render2.mjs video`, `audio2.py <naam> <warm|lofi|speels>`, `mix2.sh <naam>`.
- Shotregels: 1 shot per 1 tot 1,5 s, elke cut een andere camerabeweging (dolly, orbit, schuin, handheld via `shake`), steeds een andere kamer, cut op het woord (minus 0,05 s), captions 2 tot 3 woorden.
- Valkuilen: tekst op een muur op z-fighting (zet 0,04 voor de muur); een label dicht bij de camera wordt enorm (labels zijn al 0,62 geschaald); `material.map` wisselen vraagt `needsUpdate`; zware shots met veel instanced mensen blijven snel; donkere nachtsets worden zwart zonder extra puntlicht en een lichte `hemi`.
- Python met soundfile en scipy: `~/claude-animation-skills/kit/.venv/bin/python`.


## Poppenspel-pijplijn: bewegende personages uit stills (02-12-2026, Daniel: "ik wil een lopende video met animaties")
Gebruik dit in plaats van stills met zoom. Stappen en bestanden staan in het leerlog (Week 49, 02-12-2026). Kort: `genassets.py` (personages en lege decors, mflux) -> `cutout.py` (rembg, `~/cut-venv`) -> `puppet.py <naam>` (regie in `week49c-direct.json`, stem uit `genvoice_multi.py` + `tempo.py 1.2`) -> `audio2.py <naam> <stijl>` -> `mix2.sh <naam>` -> `deliver_c.py`. Alles in een werkmap met de scripts, `assets/` en `assets_c/<naam>/`. Eerst verhaal en dialoog (eigen NL-grap, 19 tot 26 s), dan beelden. Controle: contactblad van frames (ffmpeg, elke 2 s) en per video tellen hoeveel frames stilstaan.
