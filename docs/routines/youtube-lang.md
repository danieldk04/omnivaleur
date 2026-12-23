# Lange YouTube-video's: 3 tot 5 per week, zelflerend (maandag en vrijdag 17:30)

Opdracht Daniel, 22-12-2026: "een routine met 3 kwaliteitsvideo's per week, zoveel mogelijk A/B-testen om steeds meer een zelflerend systeem op te
bouwen, ondersteunend aan de blogs, plaatsend via Schedchie, 1000% geoptimaliseerd voor SEO". Sinds 23-12-2026 (Daniel): twee dagen per week, 2 video's per run, 3 tot 5 per week. Kwaliteit gaat voor aantal:
haalt een video de poort niet, dan komt hij niet online en zeg je dat eerlijk.

**Zijn keuzes (22-12-2026):** de eerste 6 video's (twee weken) keurt hij goed, daarna plaats je zelf. Alles Engels. Onderwerpen: vragen van verkopers,
vergelijkingen met concurrenten en handleidingen van Omnivaleur. Een winnaar kies je op kijktijd, en op aanmeldingen zodra er genoeg zijn.
Nooit Daniels eigen gezicht of foto. Geen gegenereerde beelden of AI-mensen.

Lees eerst [docs/youtube-longform.md](../youtube-longform.md): stijl, stem, bouwen, plaatsen, Studio-valkuilen, thumbnails. Dat is het recept; dit bestand is de volgorde.

## 1. Oogsten (elke run eerst)
1. `python3.13 scripts/escaleren.py antwoorden`: staat er een antwoord op een `yt-akkoord-...`, voer dan eerst stap 6 uit voor die video.
2. `python3.13 scripts/video/long/logboek.py meet` haalt weergaven, kliks naar de site en aanmeldingen op.
3. Kijktijd: Schedchie `get_account_analytics` (kanaal Omnivaleur, 28 dagen). Zet per lange video `avgViewPercentage` en `avgWatch` erin met
   `logboek.py cijfers <id> --kijk_pct .. --kijk_s ..`. YouTube loopt een paar dagen achter; ontbreekt het, laat het leeg en vul nooit een schatting in.
4. Op vrijdag ook uit Studio (Chrome, eigen tabblad, daarna sluiten): klikpercentage, vertoningen en het deel dat na 30 seconden nog kijkt, van elke video
   die rond dag 7 of dag 28 zit. Bekijk bij de zwakste video waar de kijkers weglopen en welke zin daar staat.
5. Lopende tests in Studio ("Testrapport bekijken"): is er een uitslag, zet hem in `tests` in `logboek.json`. Geen winnaar is ook een uitslag.
   Zet het deel na 30 seconden er altijd bij (`--pct30`): zonder dat cijfer krijgt "opening" nooit een winnaar.
6. `logboek.py advies` (stijl telt op percentage bekeken, opening op wie er na 30 seconden nog is, lengte op bekeken seconden) en schrijf op vrijdag één les bovenaan `docs/youtube-leerlog.md`: datum, cijfers, wat je anders doet, hoe zeker dat is.

## 1b. Afkijken bij anderen (elke run; Daniel, 23-12-2026)
"Dat je ook gaat kijken naar concurrenten, hoe zij views behalen. Dat je niet vast blijft haken in één concept, maar blijft testen."
1. `python3.13 scripts/video/long/concurrenten.py meet`: welke lange video's komen minstens 3 keer boven het normaal van hun eigen kanaal uit (`concurrenten.json`). Nieuwe
   kanalen uit de zoekresultaten: `concurrenten.py voeg <video-id>`.
2. Bekijk van de 3 beste die je nog niet kende de titel, de thumbnail, de eerste 30 seconden en de 10 populairste reacties. Vraag je af waarom juist deze: vorm, gevaar, echt resultaat,
   lengte, onderwerp. Kijk ook wat bij klanten van ons aansloeg (klantmail, Shorts, EU Resellers).
3. Leg per run minstens één nieuw idee vast: `logboek.py idee "..." --soort .. --bron .. --bewijs .. --verwacht ..`. Zonder bron en getal is het geen idee maar een gok; een gok mag ook, noem
   hem dan zo in `--bewijs`. Er staan altijd minstens 3 open ideeën van verschillende soorten.
4. `logboek.py ideeen` geeft het oordeel op dag 7: `herhalen` (sloeg aan of onduidelijk, nog een keer), `regel` (twee keer goed: schrijf hem in `docs/youtube-longform.md`), `af`.
   Een uitschieter bij een ander is een aanwijzing, geen bewijs: hun kanaal heeft een ander publiek. Wat bij ons gebeurt telt.
Neem het patroon over, nooit de woorden, beelden of een resultaat dat wij niet hebben. Een ik-verhaal mag alleen als het echt gebeurd is.

**Om en om.** `logboek.py volgende` geeft na elke gewone video een proefvideo met één idee. Bij een proef blijft de rest gelijk, dus het idee is het enige wat verandert. Bij een gewone video wisselt één
kleine variabele (stijl, opening of lengte). Thumbnail en titel test je daarna nog in Studio. Zet bij een proefvideo `idee: "<id>"` in `logboek.json`. Draai `volgende` opnieuw nadat je de eerste
video van de run in het logboek hebt gezet, dan klopt de tweede.
**Proefidee dat niet bij het onderwerp past:** kies het hoogste onderwerp waar het wel bij past en noteer dat.

## 2. Kiezen
`logboek.py volgende` geeft het onderwerp, de varianten, wat er getest wordt en de datum. Houd je eraan: er verandert één ding tegelijk, anders leer je niets.
Alleen als een onderwerp op dit moment niet eerlijk te maken is (geen bron), sla je het over, met de reden in het leerlog.
Staan er minder dan 5 onderwerpen in de rij, vul dan aan: `seo_data.py volume ... --land gb` en `--land us`, Search Console (pagina's met veel vertoningen op
positie 5 tot 20), en YouTube-suggesties. Per vier video's ongeveer twee vragen, één vergelijking en één handleiding, zolang de cijfers niets anders zeggen.
Nooit twee video's op hetzelfde zoekwoord.

**Eerst haalbaar, dan groot.** De volgorde komt uit `rang()` in `logboek.py`: kans op YouTube (`kansen.py`), vertoningen van ons artikel, dan pas Google-volume.
Meet het gekozen onderwerp opnieuw als de meting ouder is dan 14 dagen: `python3.13 scripts/video/long/kansen.py "<zoekwoord>"` en zet `kans` in
`logboek.json`. Hoogstens 5 zoekwoorden per run: de sleutel mag 100 keer per dag zoeken en de klachtenradar (15:15) gebruikt hem ook. Bij fout 429: zoekpagina's in
Chrome openen en `--lijst` gebruiken (uitleg bovenin het script). Een kans onder 45 sla je over, behalve bij een handleiding.
Elke vierde video is vanzelf een vergelijking of handleiding.

## 2b. Klikpoort: eerst titel en thumbnail, dan pas de video (Daniel, 23-12-2026)
Schrijf voor er één regel script is vijf ideeën: titel (max 60 tekens, zoekwoord vooraan), wat er op de thumbnail staat en in één zin wat de kijker eraan heeft.
Leg ze naast de tien video's die nu op dat zoekwoord staan. Het beste idee gaat door als alle vier waar zijn:
- het belooft iets wat geen van die tien zo zegt (een uitkomst, een rekensom, een fout die geld kost), niet alleen "uitleg over";
- de video kan het binnen de eerste minuut laten zien, met een bron of een eigen proef;
- je begrijpt het op telefoonformaat in één oogopslag;
- een verkoper heeft er vandaag iets aan.
Haalt geen idee het, neem dan het volgende onderwerp uit de rij en noteer de reden. Zet de vijf in `klikideeen` en de gekozen zin in `belofte` in `logboek.json`
(een test faalt zonder). De twee beste verliezers bewaar je voor de titel- en thumbnailtest.
**Eigen proeven gaan voor.** Staat er een afgeronde proef van Daniel klaar (bijvoorbeeld 20 artikelen met en zonder bump), dan is dat de volgende video, ongeacht de rang.

## 3. Maken
- Kijk eerst naar de drie best bekeken video's op dat zoekwoord: wat beantwoorden ze, wat ontbreekt. Neem de vraag over, nooit de woorden.
- Elke bewering heeft een bron die je vandaag opende (bij voorkeur de hulppagina van het platform), in de beschrijving. Prijzen van concurrenten op de dag zelf
  nakijken; in een vergelijking zeg je dat wij Omnivaleur maken en noem je ook wanneer de ander beter past.
- Script volgens het recept. Antwoord op de zoekvraag binnen 30 seconden. Zoekwoord in de eerste gesproken zin.
- Nieuw verhaal, nieuwe beelden, nieuwe hoofdpersoon per video. Hergebruik bouwstenen (`kit2.tsx`), niet hele scènes.
- Titelvormen die bij kleine kanalen ver boven hun abonnees uitkwamen: een getal met uitkomst, beginnersgids met jaartal, "wat ik eerder had willen weten", fouten en
  waarschuwingen. Neem de vorm, nooit de woorden, en verzin nooit een eigen resultaat ("I sold 45 items") dat er niet is.
- Serie: `logboek.py volgende` noemt de serie en de video waar deze op volgt. De laatste twintig seconden zeggen welke vraag de volgende video beantwoordt, zonder een datum.
- Drie thumbnails: één groot gezicht (stock of getekend), het platform leesbaar, hooguit vijf woorden. Bekijk ze op telefoonformaat naast de concurrenten.

## 4. Poort (alles ja, anders repareren)
- Minstens elke 3,5 seconde een beeld bekeken: geen leeg vlak, afgesneden tekst, leesbaar adres of naam. Ondertitels in beeld en gelijk met de stem.
- Uitgeschreven geluid klopt met het script. Geluidsniveau als bij de vorige video's.
- Elk cijfer in beeld heeft een bron of heet "example". Geen verzonnen klanten, verdiensten of reviews.
- Artikel en video zeggen hetzelfde. Spreekt het artikel de bron tegen, pas dan het artikel aan (titel en meta met rust laten, 8-wekenregel).

## 5. Klaarzetten
1. Upload via Schedchie (`create_upload_slot`, `curl -T`, `confirm_upload`, `schedule_post` met thumbnail als `cover`) op kanaal Omnivaleur, als `unlisted`.
2. Studio: ondertitels (.srt, daarna op Klaar), tags, eindscherm met een vaste video, hoofdstukken, hashtags.
   Tweede alinea van de beschrijving is de link `https://omnivaleur.com/v/<kort>`. Voeg `kort` en `campagne` (`yt-<onderwerp>`, hooguit 40 tekens) eerst toe in
   `backend/content/artikel_video.py` en controleer dat de link live doorstuurt. `naar` is de volgende stap uit het onderwerp (een gratis
   hulpmiddel of een vergelijking, nooit zomaar de homepage), per taal. De zin voor de link zegt wat de kijker daar kan, daarna pas een regel over Omnivaleur met `/register`.
3. **Nederlands, Duits en Frans** (Studio, Talen): ondertitels, titel (max 60 tekens) en beschrijving. Vertaal zelf, in hele zinnen, in een `.vertaling.tsv`;
   `vertaal_srt.py` zet de tijden erbij en stopt als er een regel mist. De titel vooraan het zoekwoord in die taal. Zeg in de beschrijving dat de stem Engels is.
   **Nagesproken versie** in dezelfde drie talen: `~/claude-animation-skills/kit/.venv/bin/python scripts/video/long/dub.py <naam> <nl|de|fr>` (na de .srt's). Exitcode 0 betekent:
   past op de beelden en elke zin is teruggehoord. Te lang: kortere spreektekst in `<naam>.dub.json`. Upload in Studio, Talen, kolom Audio. Drie talen kosten ongeveer
   negen aanvragen en `gemini-3.8-flash-tts` mag er tien per dag: is de limiet op, doe de rest de volgende dag. Laat "Engels gesproken" weg uit de beschrijving zodra het geluid erop staat.
4. **Twee Shorts** uit de sterkste stukken: elk te begrijpen zonder de video, 20 tot 35 seconden, opnieuw opgebouwd in 1080x1920 (`remotion/short.tsx`), nooit een
   uitsnede van het liggende beeld. Upload als `private`, koppel in Studio bij "Gerelateerde video" de lange video, plan daarna in om 12:00 op dag 2 en dag 6 na de
   lange video (16:00 is van de dagelijkse Shorts). De Shorts gaan alleen online als de lange video openbaar is.
5. Zet de video in `logboek.json` (`routine: true`, `akkoord: false`, `varianten`, `openbaar` = de datum van `logboek.py volgende`).
6. **Moet Daniel goedkeuren:** `python3.13 scripts/escaleren.py melden --bron omnivaleur-youtube-lang --sleutel yt-akkoord-<video-id> --urgentie vandaag
   --tekst "Nieuwe video: <titel>, <link>. Gepland <dag> 18:00." --vraag "Akkoord, of wat moet anders?"`. Zonder antwoord gaat hij niet online.
   Verloopt de datum, kies dan de volgende vrije plek. Vraag niet opnieuw. **Niet meer nodig:** ga meteen door met stap 6.

## 6. Na akkoord (ook voor een sessie die door zijn antwoord start)
1. `akkoord: true`, en in Studio inplannen op de datum, 18:00 Nederlandse tijd. Kies datum en tijd uit de lijst en controleer daarna op de echte pagina.
2. Blogs: video in `backend/content/artikel_video.py` met het moment `openbaar`, bij de artikelen onder `blogs` van het onderwerp (Engels en de Nederlandse versie),
   thumbnail in `frontend/assets/blog/video/` onder een nieuwe naam. Test, merge, push, `/health`, en kijk op de pagina.
   Zet in de beschrijving van de video de link naar het artikel.
3. Escalatiepunt afhandelen met `escaleren.py afhandelen yt-akkoord-<video-id> "ingepland op ..."`.
4. Vraagt Daniel een wijziging: voer hem uit, zet de les in `docs/youtube-longform.md` en vraag opnieuw akkoord.

5. **Eerste kijkers van onszelf**, zodra hij openbaar is: (a) `VIDEOS` in `frontend/onboarding.js` als hij gaat over iets waar klanten vastlopen (met `vanaf`, `beeld`, tekst ook in `nl.json`); het
   scherm Stale stock toont de bovenste. (b) De sociale ronde zet hem één keer in Daniels eigen groep EU Resellers. (c) De onboardingmail mag hem noemen als hij het probleem van die klant beantwoordt.
   Vraag nooit om likes of abonneren en ruil geen weergaven.
6. **Serie:** in Studio in de playlist van de serie (maak hem bij de eerste video, zet het id in `series` in `logboek.json`), eindscherm op de vorige video uit de serie, en
   bij die vorige video het eindscherm op deze.

## 7. Testen na het plaatsen
- Dag 0 of 1 na openbaar: Studio, Experimenten, A/B-test, "Alleen thumbnail", met de drie thumbnails. Uitslag binnen twee weken.
- Daarna pas "Alleen titel", met twee titels waarin het zoekwoord vooraan staat. Nooit titel en thumbnail tegelijk, want dan weet je niet wat hielp.
- Zodra hij openbaar is: een reactie van het kanaal met een echte vraag aan de kijker en de link naar het artikel, en die vastzetten. Beloof niet dat iemand antwoord krijgt.
- Na 6 routinevideo's: haalt de mediaan de vorige zes niet, of lukt de poort steeds nipt, maak dan minder video's en meld Daniel dat.
- Drie proeven op rij `af`: zoek ideeën bij andere soorten kanalen (geld besparen, rommelmarkt, klussen) in plaats van meer van hetzelfde.
- Indexering aanvragen in Search Console voor de artikelen die een video kregen (hoogstens 10 per dag, samen met de SEO-ronde).
- Dezelfde les uit drie tests of meer: schrijf hem als regel in `docs/youtube-longform.md`. Eén uitslag is een aanwijzing.

## 8. Afronden
Commit alleen eigen bestanden bij naam en push naar main. Verander je iets groots, zet het in `docs/team-notes.md`. Rapport in de vier blokjes, op vrijdag met de cijfers van de week.
Limieten: de gratis Gemini-stem heeft een daglimiet (neem de lite-versie), het ElevenLabs-tegoed is van de socialroutines. Is de stem op, bouw alles af en maak de stem de volgende run.
Kom je niet verder (login verlopen, upload geweigerd): `escaleren.py melden` met een vaste sleutel. Botcontroles nooit omzeilen.

## Waarom deze keuzes (bron erbij, zodat we geen fabels volgen)
- YouTube zoekt op relevantie (titel, tags, beschrijving, wat er in de video zit), kijktijd bij die zoekvraag en kwaliteit: support.google.com/youtube/answer/16090438.
- Reacties hangen in 1,3 miljoen zoekresultaten sterk samen met een hoge plek (samenhang, geen bewijs van oorzaak): backlinko.com/how-to-rank-youtube-videos.
- Vertaalde titels en beschrijvingen maken een video vindbaar in die taal: support.google.com/youtube/answer/13338784. Het cijfer van 25% kijktijd daar gaat over nagesynchroniseerd geluid.
- Gerelateerde video bij een Short: advies van YouTube zelf (blog.youtube, 14-07-2026), zonder cijfer voor kleine kanalen. Meet het dus zelf in Studio.
- Voor alle andere "wegingsfactoren" uit SEO-blogs is geen bron te vinden: niet op bouwen.
