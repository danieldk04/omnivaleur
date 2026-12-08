# 3D-pijplijn voor de social video's (sinds 02-12-2026)

Eén stijl voor alle Engelse video's: platte poppetjes (bean-hoofd, inktrand) in een 3D-wereld, met inktlijnen, scherptediepte, kleurgrade, geluid en ondertitels.
Techniek en uiterlijk komen uit de skill `cartoon-3d-short` (`github.com/mromidev/claude-animated-shorts`, MIT, lokaal in `~/.claude/skills/cartoon-3d-short/`).
De skill levert alleen de brug-video; de **reseller-wereld** is door ons gebouwd bovenop de look-bestanden van de skill.

## Waar staat wat
| Wat | Waar |
|---|---|
| Scripts per video (10 zinnen met emotietags) | `scripts/video/reseller3d/scripts.json` |
| Stem, woordtijden, shotlengtes | `scripts/video/reseller3d/mkvoice3.py <naam>` (schrijft naar `~/shorts-3d/reseller-short/voice/`) |
| Shotlijst per video (camera, poppetjes, schermen, effecten) | `scripts/video/reseller3d/build_specs.py` (een functie per video; tijden volgen uit de stem via `tw(shot, 'woord')`) |
| Geluid (muziek per video, effecten, ducking) | `scripts/video/reseller3d/audio3d.py <naam>` |
| Render en mux | `scripts/video/reseller3d/render_all.sh <naam>` (uitvoer `~/shorts-3d/out/r/<naam>-final.mp4`) |
| Remotion-project (kamer, poppetjes, schermen, ondertitels) | kopie in `scripts/video/reseller3d/remotion/`; werkkopie `~/shorts-3d` |

## Het Remotion-project opnieuw opzetten (nieuwe Mac)
1. `~/.claude/skills/cartoon-3d-short/` (skill) en `git clone` ervan; Node 24, `ffmpeg`, Python 3.13 met numpy en scipy, ElevenLabs-sleutel in `~/.omnivaleur/elevenlabs-sleutel.txt` (alleen TTS).
2. `mkdir ~/shorts-3d && cp -r scripts/video/reseller3d/remotion/* ~/shorts-3d/`, dan de look-bestanden uit de skill erbij: `ink.ts lensblur.ts grade.ts lights.ts shade.ts paint.ts cardshade.ts toon.ts`
   uit `templates/bridge/` naar `src/videos/reseller/` (toon.ts is bij ons uitgebreid met gebaren en effectkaarten: gebruik de kopie in `remotion/`, die wint).
3. `npm install` met exact: remotion 4.0.250, three 0.169, @react-three/fiber 8, @react-three/postprocessing 2, postprocessing 6, **typescript 5.6** (TypeScript 6 breekt de bundler).
4. Zet `REMOTION_TMP=~/remotion-tmp` (elke bundel is ca. 1,3 GB; ruim op na elke run).

## Meerdere plekken per video (sinds 08-12-2026)
Naast de kamer zijn er `street`, `wall` (straat met effen fotomuur), `parcel`, `closed` (pakketpunt met rolluik), `market`, `park`, `bedroom` en `kitchen`
(`remotion/src/videos/reseller/places.ts`). Shotlijsten staan in `week_specs.py`: `b.go('street', cam, cast, screens, fx)` verschuift alles naar die plek en
zet de plek vanzelf in `room.places` (vergeet je dat, dan is het beeld leeg blauw). Gebruik voor nieuwe video's `week_specs.py`, niet meer `build_specs.py`.
Leveren: `deliver3d.py <week> --only naam1,naam2,...` (in plaatsvolgorde).

## Een nieuwe video maken (ongeveer 45 minuten werk plus 8 minuten renderen)
1. Voeg een blok toe aan `scripts.json` (`title`, `pain`, `form`, `hook`, `cta`, `lines`: 10 zinnen, korte gesproken Engelse zinnen, emotietag vooraan waar het past:
   `[curious] [serious] [sighs] [excited]`). Product pas in zin 7 tot 9, CTA in de laatste zin.
2. `python3 mkvoice3.py <naam>` (ca. 600 tot 800 tekens; geeft HTTP 429 als je er meer dan twee tegelijk draait).
3. Schrijf een functie in `build_specs.py` en registreer hem onderaan. Hulpjes: `K` (camerasleutel), `P` (poppetje met `ex` uitdrukkingen, `g` gebaren, `hop`, `x1/z1` lopen),
   `FX` (effectkaart: pill, ping, check, cross, coin, question, exclaim, sweat, stars, burst, note), `SCR` (scherm in de wereld: `listing`, `calc`, `progress`, `stale`, `cta`, `ping`).
   Poppetjes: `jay jade sam mina buyerA buyerB buyerC` (`OUTFITS` in `world.ts`). Kamerpalet `a` tot `d` en welke rekwisieten in `room`. Draai `python3 build_specs.py <naam>`.
   Registreer de nieuwe naam ook in `src/videos/reseller/specs/index.ts` en `audio3d.py` (`STYLE`).
4. Stills: `cd ~/shorts-3d && REMOTION_TMP=~/remotion-tmp COMP=R-<naam> node scripts/bridge-stills.mjs out/r/x_ 60,200,330 0.4` en bekijk ze (framing, afkapping, leesbaarheid).
5. `render_all.sh <naam>`.

## Regels die we al leerden
- **Emotietags niet in de ondertitels (03-12-2026):** tot 03-12 kwam `[serious]` als woord "SERIOUS" in beeld (alle EN-video's van week 49). `mkvoice3.py` slaat tekst tussen [ ] nu over en `build_specs.load()` filtert oude woordlijsten. Kijk bij elke video naar een frame op 0,35 s.
- **NL-video's:** shotlijsten in `nl_specs.py` (eigen klasse `B` die tekstpillen uit het camerabeeld plaatst: midden boven, halve beeldbreedte, één tegelijk). Schermen krijgen vanzelf `nl: true` (vaste teksten in `ui.ts` via `NLT`). Licht kent alleen `day` en `golden` (geen `dusk`: dat geeft een zwart beeld met 'sky'-fout).
- **Stills in één bundel:** `node scripts/multi-stills.mjs jobs.json` in `~/shorts-3d` (lijst `{comp, frames, prefix}`), scheelt 1,3 GB en een minuut per video.
- **Pillen:** lange tekst krimpt nu in `fxPill` (toon.ts); daarvoor liep tekst boven 11 tekens buiten de pil.
- Poppetjes zijn kaarten die naar de camera kijken: ze hebben een vast front. Acteren gaat via uitdrukking, gebaar, hop, lopen en camera, niet via draaien.
- Het beeld is smal (9:16): twee personen plus een scherm vragen een brede lens (fov 48 tot 52) en `pos` ver genoeg weg; `build_specs.py` forceert dat bij effecten en schermen.
- Schermkaarten mogen niet onder de ondertitels vallen: de camera kijkt lager dan de kaart zodat de kaart in de bovenste twee derde staat.
- Eén ondertitelstijl voor alles (`captions.tsx`), op 69% van de hoogte (vrij van de platformknoppen).
- ElevenLabs v3: per zin één aanvraag; woordtijden zonder de tags; shots volgen de stem, niet andersom (de brug-versie met versnelde stem klonk gehaast).
- Muziek ca. 9 dB onder de stem (`audio3d.py` print het); ik kan niet horen, dus Daniel luistert eerst.

## Leren
Elke video krijgt een rij in `docs/social-video-metingen.csv` met `format`, `hook_type`, `cta`, `pain`, `stijl`; `scripts/video/trend_scores.py` doet de langetermijnanalyse en backtest.
Zie `docs/routines/social-videos.md`, stap 3.

## Afleveren
`python3 scripts/video/reseller3d/deliver3d.py <weeknummer> [--mail]` maakt kleine versies (540 breed, ca. 4 MB), schrijft een .txt per video (titel, bijschrift, hashtags, plaatsmoment, hypothese) en zet alles in `~/Downloads/omnivaleur-week-<WW>/`; met `--mail` gaan de kleine versies in twee mails naar Daniel (Gmail-limiet 25 MB). Pas de teksten in `META` aan per nieuwe video.

## Tempo, muziek en promo-niveau (feedback Daniel, 02-12-2026 avond)
- **Sneller:** `mkvoice3.py` versnelt de stem met `TEMPO` (standaard 1,12, `TEMPO=1.2 python3 mkvoice3.py <naam>` voor sneller) en laat 0,14 s pauze (`GAP`). Shots volgen de stem, dus de hele video wordt vanzelf korter (shelf: 38,7 s naar 34,0 s). Wil je nog sneller: schrijf kortere zinnen en splits lange zinnen in twee shots (extra `b.shot(...)` met `K(..., cut=True)`).
- **Muziek:** `music3d.py` maakt zes sferen (lofi, funk, acoustic, jazz, tense, bounce) met swing, menselijke timing, FM-elektrisch piano, Karplus-Strong gitaar, bas, drums en een korte kamerhal. Kies per video `"music"` in `scripts.json`; `audio3d.py` mengt het ca. 10 dB onder de stem. Ik kan het niet horen: Daniel beoordeelt. Wil hij nog minder synthetisch: een vrij-van-rechten nummer dat hij kiest (YouTube Audio Library, Pixabay) vervangt de muziekstem in `audio3d.py` (zet het bestand in `mus`).
- **Promo-niveau** (`"promo"` in `scripts.json`, kolom `promo` in het CSV): 0 puur waarde (resellertip of storytime, geen Omnivaleur), 1 zacht, 2 direct. Een video zonder product laat je schermen en de proef-CTA weg en eindigt op volgen of delen.

## Echte muziek (Daniel, 02-12-2026: "niet AI-herkend, gebruik passende muziek")
De zelfgemaakte muziek van `music3d.py` blijft alleen als noodoplossing. Voor alle video's gebruiken we echte nummers met een vrije licentie, in `~/shorts-3d/reseller-short/music/` (buiten de repo).
- Bron: Mixkit (mixkit.co/free-stock-music, Mixkit-licentie: gratis voor commercieel gebruik in video's, geen vermelding nodig; licentietekst vooraf nalopen). Daniel gaf op 02-12-2026 toestemming voor deze vier nummers:
| Bestand | Titel | Sfeer | Gebruikt voor |
|---|---|---|---|
| mixkit-1140-funk.mp3 | Funkee Monkeee | funk, speels | double (mini-drama) |
| mixkit-529-acoustic.mp3 | Walking in the Park | akoestisch, luchtig | price (tip) |
| mixkit-135-lofi.mp3 | Sleepy Cat | lo-fi, rustig | time (dag uit het leven) |
| mixkit-480-chill.mp3 | Curiosity | chill, nieuwsgierig | shelf |
| mixkit-872-funk.mp3 | Gimme that Groove! | funk | nog niet gebruikt (toestemming 08-12) |
| mixkit-801-acoustic.mp3 | Happy Home | akoestisch | nog niet gebruikt (toestemming 08-12) |
| mixkit-282-lofi.mp3 | Sweet September | lo-fi | nog niet gebruikt (toestemming 08-12) |
| mixkit-644-jazz.mp3 | Upbeat Jazz | jazz | nog niet gebruikt (toestemming 08-12) |

Licentie nagelopen op 08-12-2026 (mixkit.co/license): Stock Music Free License staat social video's en advertenties toe, ook commercieel; niet voor tv, radio of games, niet remixen of claimen.
- Koppeling: `"track": {"file", "title", "source", "start"}` in `scripts.json`; `audio3d.py` knipt het stuk, zet het op een vaste luidheid en ducked het onder de stem (ca. 11 dB onder de stem in de spraakmomenten).
- **Nieuwe nummers downloaden mag alleen met Daniels toestemming per download** (bestandsnaam, bron, grootte noemen). De routine kiest dus uit deze bibliotheek en zet in het rapport een actiepunt als er meer variatie nodig is, met 4 voorgestelde nummers (Mixkit-ID's, titels, sfeer, grootte). Hetzelfde nummer niet twee weken achter elkaar op hetzelfde platform.
- Kandidaten voor later (alleen genoemd, niet gedownload): funk 1141 Funky Triplets; akoestisch 963 Just Keep Walking; lo-fi 766 Lo-Fi 04; jazz 502 Smooth Like Jazz; chill 695 Pop 05.
