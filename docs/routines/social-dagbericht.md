# Routine: social-dagbericht (dagelijks 09:00, sinds 03-12-2026)

Daniel, 03-12-2026: "Ja, bouw het." Elke ochtend één Telegram-bericht met de cijfers van gisteren,
de video van vandaag als bestand en zijn ene taak. Onderdeel van `docs/social-30-dagenplan.md`
(4 december 2026 t/m 2 januari 2027). Taak: `omnivaleur-social-dagbericht`.

## Stappen (kort, geen subagents)
1. `python3.13 scripts/escaleren.py routine begin omnivaleur-social-dagbericht`.
   `git pull --rebase --autostash origin main`. Lees `docs/social-30-dagenplan.md`, deel 3 en het logboek onderaan.
2. Meet via de Schedchie-MCP (`get_account_analytics`, days 3) voor TikTok @omnivaleur
   (`-000jAO5295WHmDeEmPpZ_0rAz-do__Rh_46`), YouTube (`UC-TqsClx1-qQbjn41MBmzrA`) en Instagram
   (`17841472299270905`), en sinds 03-12 ook de NL-lijn Danieldevs: Instagram `17841414777576496`, TikTok
   `-0003p2PBO-ByBdyPWD6vix3hacSBIYJf_No`, YouTube `UCjKSTShsYatnNS8IRuiz_2A`. Grote uitvoer: lees het opgeslagen bestand met een klein Python-script, nooit alles in beeld.
   Handmatig geplaatste video's staan er ook in (`viaSchedchie` false bij `list_live_posts`).
3. Opmaak (Daniel, 21-12-2026: overzichtelijker): kopjes ENGELS (@omnivaleur) en NEDERLANDS (Danieldevs), per video één regel
   `- Naam (datum): IG x | YT y | TT z` met eronder hooguit één regel kijktijd/afhakers, en onderaan één regel GELEERD (wat de
   metingen laten zien, met getal). Maak hoogstens 6 regels "Gisteren" (begin met "EN:" of "NL:"): per platform de video('s) van de laatste 3 dagen met weergaven,
   en bij Instagram gemiddelde kijktijd en overslaan. Op een uitslagdag (zie logboek in het plan) één regel
   met de uitslag van de lopende test in gewone taal (Engels: logboek deel 3, Nederlands: logboek NL deel 5). Geen jargon, geen procenten zonder getal erbij.
4. `python3 scripts/social_dagbericht.py stuur --cijfers "regel1\nregel2"`. Staat er voor vandaag niets in
   de planning (`toon`, per dag een EN- en/of NL-taak; het script zet ze samen in één bericht met beide video's), dan gaat alleen de cijferregel met "Jouw taak vandaag: niets".
5. Zet de cijfers in `docs/social-video-metingen.csv` (bestaande rij per video bijwerken: platform,
   geplaatst_op, weergaven, gem_kijktijd_s, overslaan als opmerking) en bij een uitslag een regel in het
   logboek van het plan. Commit alleen die bestanden bij naam (nooit `commit -a`), push.
6. `python3.13 scripts/escaleren.py routine klaar omnivaleur-social-dagbericht`. Lukt verzenden niet:
   `routine mislukt` en `melden` (dat is een echte blokkade: Daniel mist anders zijn taak).

## Regels
- Daniels "gedaan" (antwoord op het bericht of los woord) komt vanzelf in `data/social/dagbericht-gedaan.jsonl`.
  Kijk daar of de handmatige plaatsing van gisteren gebeurde; zo niet, noem dat in de cijferregel, niet als verwijt.
- Inplannen in Schedchie mag Claude zelf (Daniel, 03-12-2026: "inplannen doe ik zelf" -> "ja"). Video's gaan via
  `scripts/social_upload.py link` (privé Supabase-emmer, link 1 uur geldig) naar `upload_media` met `url`, daarna `opruimen`.
- Wat met de hand moet (TikTok/YouTube volgens de lopende test) gaat via de planning naar Daniel, nooit via Schedchie.
