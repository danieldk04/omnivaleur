# Lange YouTube-video's: drie per week, zelflerend (maandag, woensdag, vrijdag 17:30)

Opdracht Daniel, 22-12-2026: "een routine met 3 kwaliteitsvideo's per week, zoveel mogelijk A/B-testen om steeds meer een zelflerend systeem op te
bouwen, ondersteunend aan de blogs, plaatsend via Schedchie, 1000% geoptimaliseerd voor SEO". Elke run maakt één video. Kwaliteit gaat voor aantal:
haalt een video de poort niet, dan komt hij niet online en zeg je dat eerlijk.

**Zijn keuzes (22-12-2026):** de eerste 6 video's (twee weken) keurt hij goed, daarna plaats je zelf. Alles Engels. Onderwerpen: vragen van verkopers,
vergelijkingen met concurrenten en handleidingen van Omnivaleur. Een winnaar kies je op kijktijd, en op aanmeldingen zodra er genoeg zijn.
Nooit Daniels eigen gezicht of foto. Geen gegenereerde beelden of AI-mensen.

Lees eerst [docs/youtube-longform.md](../youtube-longform.md): stijl, stem, bouwen, plaatsen, Studio-valkuilen, thumbnails. Dat is het recept; dit bestand is de volgorde.

## 1. Oogsten (elke run eerst)
1. `python3.13 scripts/escaleren.py antwoorden`: staat er een antwoord op een `yt-akkoord-...`, voer dan eerst stap 6 uit voor die video.
2. `python3.13 scripts/video/long/logboek.py meet` haalt weergaven en aanmeldingen op.
3. Kijktijd: Schedchie `get_account_analytics` (kanaal Omnivaleur, 28 dagen). Zet per lange video `avgViewPercentage` en `avgWatch` erin met
   `logboek.py cijfers <id> --kijk_pct .. --kijk_s ..`. YouTube loopt een paar dagen achter; ontbreekt het, laat het leeg en vul nooit een schatting in.
4. Op vrijdag ook uit Studio (Chrome, eigen tabblad, daarna sluiten): klikpercentage, vertoningen en het deel dat na 30 seconden nog kijkt, van elke video
   die rond dag 7 of dag 28 zit. Bekijk bij de zwakste video waar de kijkers weglopen en welke zin daar staat.
5. Lopende tests in Studio ("Testrapport bekijken"): is er een uitslag, zet hem in `tests` in `logboek.json`. Geen winnaar is ook een uitslag.
6. `logboek.py advies` en schrijf op vrijdag één les bovenaan `docs/youtube-leerlog.md`: datum, cijfers, wat je anders doet, hoe zeker dat is.

## 2. Kiezen
`logboek.py volgende` geeft het onderwerp, de varianten, wat er getest wordt en de datum. Houd je eraan: er verandert één ding tegelijk, anders leer je niets.
Alleen als een onderwerp op dit moment niet eerlijk te maken is (geen bron), sla je het over, met de reden in het leerlog.
Staan er minder dan 5 onderwerpen in de rij, vul dan aan: `seo_data.py volume ... --land gb` en `--land us`, Search Console (pagina's met veel vertoningen op
positie 5 tot 20), en YouTube-suggesties. Per vier video's ongeveer twee vragen, één vergelijking en één handleiding, zolang de cijfers niets anders zeggen.
Nooit twee video's op hetzelfde zoekwoord.

## 3. Maken
- Kijk eerst naar de drie best bekeken video's op dat zoekwoord: wat beantwoorden ze, wat ontbreekt. Neem de vraag over, nooit de woorden.
- Elke bewering heeft een bron die je vandaag opende (bij voorkeur de hulppagina van het platform), in de beschrijving. Prijzen van concurrenten op de dag zelf
  nakijken; in een vergelijking zeg je dat wij Omnivaleur maken en noem je ook wanneer de ander beter past.
- Script volgens het recept. Antwoord op de zoekvraag binnen 30 seconden. Zoekwoord in de eerste gesproken zin.
- Nieuw verhaal, nieuwe beelden, nieuwe hoofdpersoon per video. Hergebruik bouwstenen (`kit2.tsx`), niet hele scènes.
- Drie thumbnails: één groot gezicht (stock of getekend), het platform leesbaar, hooguit vijf woorden. Bekijk ze op telefoonformaat naast de concurrenten.

## 4. Poort (alles ja, anders repareren)
- Minstens elke 3,5 seconde een beeld bekeken: geen leeg vlak, afgesneden tekst, leesbaar adres of naam. Ondertitels in beeld en gelijk met de stem.
- Uitgeschreven geluid klopt met het script. Geluidsniveau als bij de vorige video's.
- Elk cijfer in beeld heeft een bron of heet "example". Geen verzonnen klanten, verdiensten of reviews.
- Artikel en video zeggen hetzelfde. Spreekt het artikel de bron tegen, pas dan het artikel aan (titel en meta met rust laten, 8-wekenregel).

## 5. Klaarzetten
1. Upload via Schedchie (`create_upload_slot`, `curl -T`, `confirm_upload`, `schedule_post` met thumbnail als `cover`) op kanaal Omnivaleur, als `unlisted`.
2. Studio: ondertitels (.srt, daarna op Klaar), tags, eindscherm met een vaste video, hoofdstukken, hashtags, `utm_campaign=yt-<onderwerp>` (hooguit 40 tekens).
3. Zet de video in `logboek.json` (`routine: true`, `akkoord: false`, `varianten`, `openbaar` = de datum van `logboek.py volgende`).
4. **Moet Daniel goedkeuren:** `python3.13 scripts/escaleren.py melden --bron omnivaleur-youtube-lang --sleutel yt-akkoord-<video-id> --urgentie vandaag
   --tekst "Nieuwe video: <titel>, <link>. Gepland <dag> 18:00." --vraag "Akkoord, of wat moet anders?"`. Zonder antwoord gaat hij niet online.
   Verloopt de datum, kies dan de volgende vrije plek. Vraag niet opnieuw. **Niet meer nodig:** ga meteen door met stap 6.

## 6. Na akkoord (ook voor een sessie die door zijn antwoord start)
1. `akkoord: true`, en in Studio inplannen op de datum, 18:00 Nederlandse tijd. Kies datum en tijd uit de lijst en controleer daarna op de echte pagina.
2. Blogs: video in `backend/content/artikel_video.py` met het moment `openbaar`, bij de artikelen onder `blogs` van het onderwerp (Engels en de Nederlandse versie),
   thumbnail in `frontend/assets/blog/video/` onder een nieuwe naam. Test, merge, push, `/health`, en kijk op de pagina.
   Zet in de beschrijving van de video de link naar het artikel.
3. Escalatiepunt afhandelen met `escaleren.py afhandelen yt-akkoord-<video-id> "ingepland op ..."`.
4. Vraagt Daniel een wijziging: voer hem uit, zet de les in `docs/youtube-longform.md` en vraag opnieuw akkoord.

## 7. Testen na het plaatsen
- Dag 0 of 1 na openbaar: Studio, Experimenten, A/B-test, "Alleen thumbnail", met de drie thumbnails. Uitslag binnen twee weken.
- Daarna pas "Alleen titel", met twee titels waarin het zoekwoord vooraan staat. Nooit titel en thumbnail tegelijk, want dan weet je niet wat hielp.
- Indexering aanvragen in Search Console voor de artikelen die een video kregen (hoogstens 10 per dag, samen met de SEO-ronde).
- Dezelfde les uit drie tests of meer: schrijf hem als regel in `docs/youtube-longform.md`. Eén uitslag is een aanwijzing.

## 8. Afronden
Commit alleen eigen bestanden bij naam en push naar main. Verander je iets groots, zet het in `docs/team-notes.md`. Rapport in de vier blokjes, op vrijdag met de cijfers van de week.
Limieten: de gratis Gemini-stem heeft een daglimiet (neem de lite-versie), het ElevenLabs-tegoed is van de socialroutines. Is de stem op, bouw alles af en maak de stem de volgende run.
Kom je niet verder (login verlopen, upload geweigerd): `escaleren.py melden` met een vaste sleutel. Botcontroles nooit omzeilen.
