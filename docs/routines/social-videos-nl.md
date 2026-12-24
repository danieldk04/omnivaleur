# Social video's NL maken en inplannen (wekelijks, donderdag)

**Sinds 24-12-2026:** volg "Werkwijze sinds 24-12-2026" bovenaan `social-videos.md`; die gaat voor alles hier: stijl van `scripts/video/kast/`, 3 tot 5 per week, verplichte
variatie, rustige stem, Omnivaleur hoogstens 1 op de 3 en alleen subtiel in beeld. Run donderdag, plan alleen dagen die nog leeg zijn (kijk met `list_posts`). TikTok NL gaat via
Schedchie (uitslag 12-12). De NL-video's hoeven niet in het Engels (Daniel, 24-12). Waar hieronder een andere stijl of 7 per week staat, is dat vervallen.

Opdracht van Daniel, 26-11-2026, herzien op 03-12-2026: **"precies hetzelfde als de Engelse routine, met dezelfde nieuwste regels en skills."**
De NL-lijn volgt daarom `docs/routines/social-videos.md` VOLLEDIG: dezelfde stijl (platte poppetjes in de 3D-reseller-wereld, skill
`cartoon-3d-short`, pijplijn `docs/video-3d-pijplijn.md`), hetzelfde tempo, dezelfde ondertitels, echte muziek, promo-niveaus, het leersysteem met
backtest, de kwaliteitspoort en het zelf inplannen. Lees die routine eerst en volg hem stap voor stap. Hieronder staat ALLEEN wat voor NL anders is.
De oude NL-stijlen (lowpoly/zacht cartoon/realistisch, poppenspel-pijplijn, dialogen met meerdere stemmen) zijn vervallen; wat daaruit geleerd is
staat in `docs/social-video-leerlog-nl.md`.

## Wat voor NL anders is
- **Kanalen:** alleen Instagram, TikTok en YouTube Shorts van de Schedchie-groep "Omnivaleur NL" (accountIds onderaan). Geen Threads, Pinterest,
  Bluesky, Facebook.
- **Ritme:** run donderdag 09:00, 7 video's voor vrijdag t/m donderdag, plaatstijd 18:00 (beste NL-post stond op 18:02).
- **Inplannen:** Instagram en YouTube plant Claude zelf in via Schedchie (`scripts/social_upload.py link` -> `upload_media` met `url` ->
  `schedule_post`, daarna `opruimen`), instellingen zoals Engels. TikTok volgt de lopende NL-test (`docs/social-30-dagenplan.md` deel 5):
  "met de hand" gaat via `python3 scripts/social_dagbericht.py plan DATUM --lijn NL --video PAD --taak "..." --bijschrift "..."` naar Daniels
  dagbericht van 09:00, "via Schedchie" plant Claude zelf in. Video's voor Telegram maximaal 50 MB.
- **Taal:** alles Nederlands: gesproken tekst, ondertitels, schermteksten in `build_specs.py` (bijv. eindkaart `'l1': 'omnivaleur.com/nl', 'l2': '7 dagen gratis'`),
  bijschrift, titel. Casual, zoals een Nederlandse of Belgische reseller praat (Vinted, Marktplaats, 2dehands, euro's). Nooit een Engels script vertalen:
  een eigen verhaal met een eigen grap. Hergebruik van een Engelse winnaar mag alleen als bewust herhaald concept met een nieuw Nederlands script.
- **Scripts:** in `scripts/video/reseller3d/scripts.json` met een naam die begint met `nl-` (bijv. `nl-dubbel`), zodat ze niet botsen met de Engelse.
  Velden zoals Engels, plus `caption`, `tags`, `yt_title`, `hypothese` en `voice_id`. Leveren met `python3 scripts/video/reseller3d/deliver3d.py WW --nl`
  (naar `~/Downloads/omnivaleur-nl-week-WW/`).
- **Stem:** één stem per video, zoals Engels, maar Nederlands sprekend via eleven_v3. Josh klonk in het Nederlands het vlakst (leerlog NL); kies uit de
  expressievere stemmen (Liam, Charlie, Callum, Jessica) via `voice_id`, één vaste stem zolang er geen test loopt. Week B van het plan test een echte
  Nederlandse stem. Slop-check geeft vals rood op 'geen samentrekking' bij Nederlands: lees dan zelf na.
- **Lengte:** de korte kant van de Engelse norm, 20 tot 28 s (7 tot 8 zinnen in plaats van 10), omdat korter bij NL beter deed (tabel onderaan).
- **Meting:** zoals Engelse Stap 1 en 3, maar in `docs/social-video-metingen-nl.csv`, `python3 scripts/video/format_scores.py docs/social-video-metingen-nl.csv`
  en `python3 scripts/video/trend_scores.py docs/social-video-metingen-nl.csv --schrijf --aantal 7` (schrijft `docs/social-video-trends-nl.md`).
  Mix NL en EN niet in één tabel; een Engelse winnaar is alleen een startvermoeden. Bio-links `/ig-nl`, `/tt-nl`, `/yt-nl`.
- **Voorbeelden (Stap 2):** naast de Engelse accounts ook Nederlandse en Belgische animatie- en storytime-accounts (zoektermen: vinted tips,
  vinted verkopen, marktplaats, 2dehands, kringloop, bijverdienen) en TikTok Creative Center regio Nederland. Noteer in het leerlog NL.
- **Aanleveren:** `~/Downloads/omnivaleur-nl-week-WW/` en Drive `Omnivaleur/Social media video's Claude NL/Week WW` (NL-map id
  1TMdbJNUmxuhw4Ad6liz8axM2ceSZ8wgS; connector max ca. 7 MB, dus 720p-voorbeelden `-voorbeeld.mp4` plus `bijschriften-weekWW.txt`). Leerlog
  `docs/social-video-leerlog-nl.md`, regel in `docs/team-notes.md`, `docs/overdracht.md` bijwerken.
- **Rapport:** vier blokjes uit CLAUDE.md, zoals Engels.

## Schedchie-accounts (gecontroleerd 26-11-2026)
Groep "Omnivaleur NL" (groupId 6b07f01d87d4ece77bc618c9), alle drie verbonden en gezond:
- Instagram `danieldevs_`, accountId 17841414777576496
- TikTok `Danieldevs`, accountId -0003p2PBO-ByBdyPWD6vix3hacSBIYJf_No
- YouTube `Danieldevs`, accountId UCjKSTShsYatnNS8IRuiz_2A
De gebruikersnamen zijn dus niet "omnivaleurnl" (dat stond in de Engelse routine). Meet alleen deze drie.
TikTok is nu in Schedchie gekoppeld (ook de EN-groep: TikTok `Omnivaleur`, accountId -000jAO5295WHmDeEmPpZ_0rAz-do__Rh_46): haal TikTok-cijfers eerst via de connector, Chrome alleen als dat niet lukt.

## Wat voor Nederlandse video's anders werkt (03-12-2026, uit onze eigen NL-cijfers)
Eerste NL-ronde (3 video's, geplaatst 26 en 27-11 via Schedchie), gemeten 03-12:
| Video | Lengte | YouTube | Instagram | TikTok |
|---|---|---|---|---|
| Hoe mijn avonden eruit zagen | 20 s | 1.439 (16 likes) | 127 | 0 |
| Pov: jij als je niet snel actie onderneemt | 24 s | 734 (11 likes) | 129 | 0 |
| Elf dagen lang posten (Sven) | 27 s | 405 (2 likes) | 123 | 0 |
Wat we daaruit halen (n=3, dus vermoedens, niet bewezen):
1. YouTube Shorts is het NL-kanaal dat werkt, en dat via Schedchie. Plaatsen via de API is daar dus niet het probleem. Zet het beste werk op YouTube
   af: titel met een herkenbare situatie ("Hoe mijn avonden eruit zagen..."), Nederlandse zoekwoorden in titel en beeld.
2. Korter deed het beter (20 s > 24 s > 27 s, ook bij Instagram gelijk). Doel 15 tot 22 s; test eens per week een van 12 tot 15 s.
3. TikTok staat op 0 bij alle drie, net als de Engelse TikTok via Schedchie. Daarom de handmatige test (plan deel 5).
4. Instagram blijft hangen op ~125, 0 keer gedeeld. Zelfde knelpunt als Engels: kijktijd en delen. Elke NL-video krijgt een deel-zin in het
   Nederlands ("Stuur dit naar die vriend die alles op Vinted zet") en een eerste seconde met beweging en een bekende situatie.
5. Stem: Nederlanders horen meteen of een stem Nederlands is of een Engelse stem met accent. Dat is waarschijnlijk de grootste NL-specifieke
   hefboom (niet gemeten). Test een echte Nederlandse stem (ElevenLabs-bibliotheek, vraagt sleutelrecht `voices_read`) of Daniels eigen stem
   tegen de huidige stemmen, één ding tegelijk.
6. De markt is klein (NL en BE): plafonds liggen lager dan bij Engels; vergelijk NL alleen met NL.
Houd deze tabel elke donderdag bij in het leerlog NL; schrap een punt zodra de eigen cijfers het tegenspreken.
