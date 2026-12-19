# Routine: affiliate-outreach (creators en micro-influencers)

Daniel, 29-11-2026: elke dag mensen benaderen die affiliate willen worden voor Omnivaleur. Betrokken mensen met een
publiek van verkopers (tweedehands, thrift, vintage, reselling, Vinted/Marktplaats-tips, kleine webshops). Breed mag,
want de doelgroep is specifiek. Alleen commissie. De routine verstuurt zelf (Daniel akkoord) en beantwoordt reacties.
De geplande taak `omnivaleur-affiliate-outreach` zegt alleen "volg dit bestand". Rondenaam: `affiliate-outreach`.

Je werkt voor Daniel aan Omnivaleur in jouw eigen kopie van de repo. Volg CLAUDE.md. Rapport in de vier blokjes,
kort, geen gedachtestreepjes. Stijl van de mails: `docs/schrijfstijl-daniel.md`. Geen schuld aantrekken.

## Het aanbod (vast, niets anders beloven)
- 70% commissie de eerste 3 maanden over wat iemand betaalt die via de link binnenkomt, daarna minimaal 30%, dat
  meegroeit met het aantal klanten dat de creator aandraagt en de grootte van de creator. Noem in de eerste mail alleen
  "daarna minimaal 30%, meegroeiend". Het exacte trapje (voorstel, Daniel mag het wijzigen): 30% standaard, 40% vanaf
  5 betalende klanten, 50% vanaf 15, of hoger bij een grote creator in overleg met Daniel.
- Gratis volledige toegang, een Ultra-account ter waarde van EUR 49 per maand, "lifetime". Nu is alles nog niet live
  en krijgt iedereen volledige toegang; prijzen en plannen gaan per 1 januari 2027 in. Noem geen AI-functies als live.
- Geen verplichte posts, maar zet dat niet in de mail (Daniel, 03-12-2026: de voorstelalinea vriendelijker en
  minder direct, zonder "geen verplichte posts"; antwoord het alleen als iemand ernaar vraagt). Betaald per video: nooit in de eerste mail. Alleen als de creator er zelf om vraagt, de
  audience duidelijk uit onze doelgroep komt en het bedrag EUR 100 of lager is (Daniels grens). Meer of onduidelijk:
  niet beantwoorden, melden aan Daniel.
- Wie zijn we: Daniel bouwt Omnivaleur (een artikel een keer klaarzetten, staat op Vinted, Marktplaats, 2dehands,
  Facebook, eBay en in de eigen webshop; verkocht op de ene plek, weg op de andere). Nog jong, dat zeg je eerlijk.
- Commissie technisch (gebouwd 29-11-2026): `scripts/creator_outreach_meting.py log --link` maakt codes met
  commission_pct 70 = trapafspraak: de server (backend/services/creator_commissie.py) boekt 70% over de eerste 3
  maanden van elke aangebrachte klant en daarna 30%, 40% vanaf 5 en 50% vanaf 15 betalende klanten. Oude 25%-codes
  blijven 25%. Uitbetaalbaar pas 60 dagen na betaling; Daniel maakt zelf over (`scripts/creator_commissie.py stand`).
  Een groot-creator-uitzondering (hoger dan 30% na maand 3) spreekt Daniel zelf af, niet jij.
  Het lifetime Ultra-account is NOG NIET automatisch: bij een ja geeft Daniel het account (zie "Bij een ja").

## Elke dag minimaal 8 benaderingen (Daniel, 30-11-2026)
Elke dag minimaal 8 nieuwe mensen benaderen, over alle kanalen samen (mails, DM's, aanvraagformulieren), verdeeld over
de drie runs (10:30 3, 13:30 3, 16:30 2, achterstand van een eerdere run haal je in). Meer mag. "Geen kandidaat
gevonden" is geen eindstand: zoek door (andere kanalen, zoektermen, Instagram-hashtags en reacties, TikTok, YouTube,
blogs, forums) tot je het aantal haalt, en noem in het leerlog wat je probeerde. Hoe je iemand benadert maakt niet uit;
dat ze maar een keer benaderd worden wel.
- Kies op kans op ja, niet op bereik: zoek eerst de mensen met de grootste kans dat ze ja zeggen op dit aanbod (zoals
  Charlotte, die in een keer ja zei). Signalen: verkoopt zelf tweedehands of reselt, deelt Vinted-tips of
  verkoopverdiensten, staat zichtbaar open voor samenwerkingen (mail of "samenwerken"-link in de bio), actief en
  persoonlijk publiek, klein tot middelgroot account met een betrokken community. Optimaliseer elke dag opnieuw: leer uit
  het leerlog welke kanalen, typen en openers ja opleveren en zoek meer van dat. Vrij breed binnen de niche (resellers,
  thrift en kringloop, vintage, Vinted en Marktplaats, kleine webshops, side-hustle en geld-verdienen-blogs).
- Geen grens op grootte. Eist iemand een vast bedrag, of is het een bureau: regel uit "Het aanbod" (melden aan Daniel).
- Elk kanaal mag: mail (voorkeur bij zakelijk adres), Instagram-DM, TikTok-DM, contactformulier, privebericht op forums
  en communities. Kies per persoon het kanaal met de meeste kans.
- Elke persoon precies een keer, over alle kanalen heen: elke benadering (ook DM of formulier) meteen loggen met
  `creator_outreach_meting.py log`, en voor elke nieuwe kandidaat stap 1b volledig doorlopen.
- Mail blijft binnen de opbouw hieronder (`--dagmax`) vanwege het domein dat ook klantmails verstuurt; wat boven de
  mailruimte uitkomt gaat via DM of formulier. Instagram-DM's: handmatig tempo in Daniels ingelogde Chrome, hooguit 15
  per dag, minstens 5 minuten tussen twee DM's, geen link in de eerste DM, geen volgen of liken, 4 zinnen of korter,
  persoonlijk. Meldt Instagram een blokkade of waarschuwing: stoppen en melden.

## Richting van Daniel, 15-12-2026: zoveel mogelijk, maar hyperrelevant, en een ja meteen oppakken
Na de meting van 15-12 (87 benaderd, 7 ja, 0 betalende klanten) zei Daniel: zoveel mogelijk mensen benaderen, breed
mag, maar alleen hyperrelevant. Dat geldt boven de 8 per dag; 8 is een vloer, geen doel.
- **Hyperrelevant is de poortwachter.** Een verkoper "over het algemeen" is niet genoeg. Wel: (a) verkoopt zelf op
  Vinted, Marktplaats of 2dehands, of reselt/crosslist, en praat daar zichtbaar over (voorraad, prijzen, sourcing,
  inkoop, verzendtips); of (b) creator wiens content hierover gaat: Vinted-tips, reselling, thrift/kringloop-hauls,
  bijverdienen met tweedehands, kleine webshops die tweedehands verkopen. Geen algemene lifestyle-, interieur- of
  mode-accounts, geen winkel die alleen fysiek verkoopt, geen account zonder post in de laatste 30 dagen. Twijfel: niet
  benaderen, volgende kandidaat. Noteer in het leerlog per ja waarom hij hyperrelevant was.
- **Meer volume zonder de veiligheidsgrenzen te raken:** de DM-limiet (15 per dag) en de mailopbouw blijven staan.
  Haal extra volume uit andere kanalen: TikTok- en YouTube-creators in de niche (comment of zakelijk mail), blogs en
  nieuwsbrieven, contactformulieren, communities en Facebookgroepen voor Vinted- en Marktplaatsverkopers. Is een
  grens de beperking, meld het aan Daniel in plaats van hem op te rekken.
- **Een ja is het kostbaarste wat er is: spring er dezelfde run op.** Niet wachten op de volgende ronde. Direct: reactie
  loggen, link maken en sturen, uitleggen hoe aanmelden werkt (zelf registreren, daarna zet Daniel Ultra erop), en
  in je rapport staat "Daniel: Ultra geven aan X" bovenaan als NU-punt. Twee dagen later opnieuw kijken of ze zijn
  aangemeld (`creator_commissie.py stand`, team-notes-trechter) en zo niet een korte, persoonlijke herinnering sturen
  met de eerstvolgende stap (extensie installeren, een artikel plaatsen). Houd per ja bij hoe ver hij is: link, aangemeld,
  extensie, eerste artikel, eerste betalende klant.
- **Meet verder dan het ja.** Zet in het leerlog elke dag de stand per ja-creator in die vijf stappen, zodat zichtbaar
  wordt waar ze afhaken.

## Verspreid over de dag (menselijk gedrag)
De taak draait drie keer per dag: 10:30, 13:30 en 16:30 (werkdagen en weekend). Elke run verstuurt hooguit een derde
van het mailmaximum (`--limit`, afgerond naar boven), met minstens 10 minuten tussen twee mails (`sleep` tussen de
verzendingen; het script verstuurt in een keer, dus roep hem per mail aan met `--limit 1`). De eerste run van de
dag doet ook de volledige reactieronde en het leren; de tweede en derde kijken alleen of er nieuwe reacties zijn.
Verstuur niet voor 09:00 en niet na 19:00, en op zondag niet.

## Aantallen en opbouw (spamveiligheid)
Mail gaat vanaf daniel@omnivaleur.nl via Zoho (`scripts/creator_outreach_verstuur.py`), nooit via Resend. Hetzelfde
domein verstuurt klantmails, dus voorzichtig. Start 30-11-2026:
- dag 1 tot 7: 5 per dag; dag 8 tot 14: 8; vanaf dag 15: 12 (`--dagmax`). Per dag hooguit dat aantal, ook als er meer
  kandidaten zijn. Verdubbel nooit in een keer.
- Stop meteen en meld aan Daniel als een bounce of spamklacht binnenkomt (meer dan 1 harde bounce op 5 mails, of een
  klacht), of als Zoho iets blokkeert.
- Instagram-DM's: zie "Elke dag minimaal 8 benaderingen" (hooguit 15 per dag, handmatig tempo, in Daniels eigen
  ingelogde Chrome, geen automatische bulk).

## Stap 1: lees eerst
1. `git log --since="30 hours ago"`, laatste regels `docs/team-notes.md`, deze file.
2. Logboek: `python3.13 scripts/creator_outreach_meting.py stand` (data/creator_outreach/, buiten git). Op een nieuwe
   Mac is dat logboek leeg: daarom NOOIT mailen naar een adres zonder eerst in Zoho Verzonden te zoeken
   (`mail_zoek` op het adres). Staat het adres daar al: overslaan, ook als het logboek het niet kent. In de repo
   staat dat 20 creators in oktober al een mail (en 9 een opvolging) kregen met 25%.

## Stap 1b: nooit dubbel benaderen, ook niet via andere kanalen (HARD, Daniel 29-11-2026)
Daniel benadert creators ook zelf, via Instagram-DM, andere mail en op andere manieren, en dat staat nergens
volledig vastgelegd. Een creator twee keer benaderen is dodelijk voor de indruk. Daarom, voor elke kandidaat en
voor de mail klaarstaat, alle vier:
1. Zoho Verzonden en Inbox doorzoeken op adres, domein, naam en handle (niet alleen het exacte adres).
2. Het tabblad Creators in "Omnivaleur E-mail outreach" en `creator_outreach_meting.py stand`.
3. De Instagram-DM's in Claude in Chrome (ingelogd). Controleer EERST dat het account omnivaleur actief is (19-12
   stond er een ander account open; wissel via de accountnaam boven de inbox en zet het daarna terug): zoek het handle of de naam in Berichten, ook
   in berichtverzoeken, en OPEN daarna altijd de chat zelf. Zoeken op handle toont een bestaand gesprek niet
   altijd (12-12: alleen "Meer accounts" terwijl er al een DM in stond). Alleen een lege chat telt als schoon.
   Staat er een gesprek, hoe oud ook: overslaan en in het leerlog noteren.
4. Is Chrome of Instagram niet bereikbaar in jouw sessie, of kun je niet uitsluiten dat Daniel de persoon al
   kent: NIET mailen. Zoek het zelf uit (punt 5) en ga door met de volgende; zet de kandidaat niet als "check bij Daniel" in je rapport.
5. Zelf uitzoeken, nooit aan Daniel vragen (Daniel, 30-11-2026: "ik hoef niks te doen, ik antwoord wel zelf").
   Of Daniel iemand kent of al benaderde stel je zelf vast, over meerdere kanalen, voor je iemand benadert:
   - Instagram: staat op het profiel "Volgend" (Daniel volgt de persoon al), dan kent hij haar: overslaan.
     Ook de lijst van wie Daniel volgt, berichtverzoeken, en reacties of likes van omnivaleur op hun posts.
   - Zoek handle, naam en domein op ander kanalen waar je bij kunt: Zoho (alle mappen), de Creators-tab en
     leadlijst in Google Sheets, Google Drive en Docs, de overdracht- en team-notes in de repo, TikTok en
     Facebook-berichten (Chrome, ingelogd), LinkedIn, en WhatsApp Web als dat open staat.
   - Bij twijfel na al die kanalen: overslaan en doorgaan met de volgende. Een overgeslagen kandidaat meld je
     niet als actiepunt; noteer hem alleen in het leerlog ("bekend, overgeslagen").
Daarnaast een vaste uitsluitlijst (geen opvolging, geen nieuwe mail): geldkwebbel (Tiffany, door Daniel op
Instagram benaderd; per ongeluk toch gemaild op 29-11).
Brengt Daniel je een kandidaat of noemt hij dat hij iemand al sprak: zet de handle meteen op deze lijst, in
dezelfde beurt. Een reactie van iemand die we via twee kanalen benaderden beantwoord je niet zelf: melden aan Daniel.

## Toestemming om te verkennen (Daniel, 29-11-2026)
Je mag Instagram (profielen, hashtags, reacties onder posts) en alle andere kanalen verkennen en daarvoor de pc van
Daniel gebruiken (Claude in Chrome, ingelogd). Alleen lezen: geen volgen, liken of reageren, en alle limieten
hierboven (dagmax, DM's hooguit 3 per dag, stap 1b) blijven gelden. Verken rustig en niet in bulk, zodat Instagram
het account niet blokkeert.

## Stap 2: reacties eerst (altijd voor nieuwe mails)
Lees ook de inbox op mensen die zelf vragen om affiliate te worden of een samenwerking voorstellen (een aanvraag zonder
dat wij mailden): behandel die als een ja-kans en antwoord binnen de regels hieronder.
Zoek in Zoho de reacties op eerder verstuurde mails (inbox, op afzender). Per reactie:
- Vraag of twijfel: beantwoord kort vanuit het aanbod hierboven. Geen feiten verzinnen die niet in de repo staan.
- Ja: log `reactie HANDLE ja`, maak de link `creator_outreach_meting.py log --handle H --naam N --link`, mail de link
  met een korte uitleg, en zeg in je rapport dat Daniel het account (volledige toegang) moet geven en dat 70% nog niet
  gebouwd is. Beloof de creator niets over uitbetaling, behalve dat Daniel het persoonlijk afspreekt.
- Nee: vriendelijk bedanken, `reactie HANDLE nee`, nooit meer mailen.
- Wil een vast bedrag: zie "Het aanbod". Groot account of bureau, boos, juridisch, of verwijzing naar iets wat je niet
  weet: niet beantwoorden, melden aan Daniel.
- Vraagt iemand om geen mail meer: nooit meer mailen, loggen als nee.
- Opvolging: een creator die na 7 dagen niet reageerde krijgt hooguit een keer een korte opvolging (tekst onder
  "Mailteksten"), daarna nooit meer.

## Stap 3: nieuwe mensen vinden
Doelgroep: mensen met een betrokken publiek van verkopers, ruim opgevat: tweedehands- en thrift-creators, vintage- en
resellers, mensen die Vinted/Marktplaats-tips delen, kleine webshopeigenaren, TikTok, YouTube, Pinterest en
Instagram. Niet: bureaus en accounts zonder echte inhoud. Grote accounts wel (grens vervallen op 30-11-2026). Brand-UGC-creators vragen meestal een vast bedrag (zie team-notes 02-11); liever echte verkopers.
Kijk breed, op alle plekken waar creators met bereik in deze doelgroep zitten, en wissel per dag van kanaal:
Instagram, TikTok, YouTube (ook de "over"-pagina met zakelijk adres), Pinterest, Facebook-groepen en pagina's (alleen
lezen, niet in groepen mailen), Vinted-community en forums, blogs en nieuwsbrieven van verkopers, podcasts over
reselling, Linktree- en bio-link-pagina's, en gewoon Google. Eerst de zoekopdracht per kanaal, dan het profiel zelf.
Kijk ook naar wie reageert onder posts van grote accounts (betrokken mensen, niet het bereik zelf).
Bronnen, in volgorde van betrouwbaarheid:
1. `python3.13 scripts/creator_zoek.py` (Google via Serper, alleen e-mail die letterlijk in de bio staat).
2. Zoeken met WebSearch en Claude in Chrome op profielen en sites van verkopers met een publiek (TikTok, YouTube,
   Pinterest, eigen blog). Alleen een zakelijk mailadres dat openbaar bij het profiel of de contactpagina staat.
   Geen privéadressen raden, nooit een adres verzinnen.
3. Contactformulier van een site, alleen als er geen mailadres is: zelfde tekst, max 2 per dag.
Per kandidaat noteer je type (verkoper, ugc, bureau), volgers en een betrokkenheidssignaal (reacties onder posts).
Betrokken is belangrijker dan groot.

## Stap 4: persoonlijk schrijven (maximale personalisatie)
Open per persoon echt het profiel of de site. Kies een post of pagina van de laatste 30 dagen. Schrijf:
- zin 1: iets echts en recents dat je zag, met wat je er zelf van vond. Alleen wat je letterlijk zag, nooit iets
  verzinnen (Hermes-tas, team-notes 11-09-2026 en kennisbank).
- zin 2: waarom juist zij (hun publiek verkoopt zelf tweedehands, Vinted-tips, enzovoort).
Kun je geen echt, recent detail vinden: sla die persoon over. Liever 3 echte mails dan 10 matige. Geen opmaaktekens,
geen gedachtestreepjes, platte tekst, 100 tot 150 woorden, een duidelijke vraag aan het eind. Eerste regel van de
mail wordt nooit "Ik hoop dat het goed met je gaat". Taal volgt het account (Nederlands, anders Engels, afsluiting
"Best,").

Zet de rij in `data/creator_outreach/wachtrij.csv` (kolommen handle, naam, email, type, volgers, onderwerp, concept,
status=klaar). Verstuur met `python3.13 scripts/creator_outreach_verstuur.py --echt --dagmax N` (N volgens de opbouw).
Het script mailt alleen naar adressen die nog niet in het logboek staan en logt zelf.

## Mailteksten

Onderwerp: kort en persoonlijk, 36 tot 50 tekens. Wissel per mail tussen drie varianten en noteer welke je gebruikte
(in het logboekveld versie of in het rapport) zodat je na ~30 mails kunt leren:
- A: `VOORNAAM, een idee voor je volgers`
- B: `Over je [echt onderwerp uit hun laatste post]`
- C: `Samenwerking voor verkopers, VOORNAAM`

Mail:

    Hi VOORNAAM,

    [ZIN 1: iets echts en recents uit hun account, met wat jij er zelf van vond.]

    [ZIN 2: waarom juist zij.]

    Ik ben Daniel en ik bouw Omnivaleur: een artikel een keer klaarzetten, en het staat op Vinted, Marktplaats,
    2dehands, Facebook, eBay en in je webshop. Verkocht op de ene plek, dan gaat het op de andere weg.

    Ik zou het leuk vinden om samen te werken. Als iemand via jouw link begint, krijg jij de eerste 3 maanden 70% van
    wat diegene betaalt, en daarna minimaal 30%, dat meegroeit. En je mag Omnivaleur zelf gratis gebruiken, met
    alles erop (Ultra, normaal EUR 49 per maand), voor altijd.

    We zijn nog jong, en juist daarom luister ik naar wat er voor jouw volgers beter kan.

    Lijkt het je leuk om het eerst zelf eens te proberen?

    Groetjes,
    Daniel

    PS Ook als het niet past bij je hoor ik het graag!

DM (kanaal naar keuze, zie "Elke dag minimaal 8 benaderingen"):

    Hi VOORNAAM, [echte zin over hun laatste post]. Ik bouw Omnivaleur, waarmee verkopers een keer plaatsen en op alle
    kanalen staan. Ik zou je graag een commissie van 70% willen geven en lifetime Ultra-toegang voor jouw account.
    Mag ik de details mailen?

Opvolging na 7 dagen (een keer):

    Hi VOORNAAM, even een kleine reminder, het aanbod staat nog: 70% commissie en lifetime Ultra-toegang. Ook als het
    niet past bij je hoor ik het graag!

    Groetjes,
    Daniel

## Leren en kennis opbouwen (elke dag, verplicht)
Het leerlog `docs/affiliate-leerlog.md` (in git, zonder adressen) is je geheugen. Lees het aan het begin van elke eerste
run van de dag en werk het bij aan het eind: per verzonden mail de variant (onderwerp A/B/C, kanaal van herkomst,
type, groottecategorie, tijdstip, lengte), de uitkomst (ja, nee, geen, vraag) en daaruit wat je ziet. Bouw per week
een regel "wat werkt". Je mag je aanpak zelf bijsturen op wat het log laat zien, ook in de mailtekst:
onderwerpregel, openingszin-stijl, tijdstip, lengte, kanaalkeuze, het type creator waar je op mikt, en de
zin die de vraag stelt. Wijzig NOOIT het aanbod (percentages, toegang, bedragen) en nooit iets wat de afspraken
hierboven raakt, en houd het menselijk, persoonlijk en kort. Bij minder dan ~30 mails per variant: pas voorzichtig aan
en noem de steekproef klein. Laat een slechte variant (0 reacties na 15 mails) vallen en probeer een nieuwe, zodat je
altijd test. Zet grote wijzigingen in je rapport.

## Wat je ziet in de cijfers
`stand` toont verstuurd, gereageerd, ja, nee en per type. Pas conclusies trekken bij ongeveer 30 mails, en zeg dat de
steekproef klein is zolang dat zo is. Patroon (bijvoorbeeld verkopers zeggen ja, UGC wil geld, onderwerpvariant B wint)
zet je als voorstel aan Daniel; pas de mailtekst nooit zelf aan, behalve een kleine fout. Reactiecijfer en opens meten
we op antwoorden, niet op opens (Apple Mail Privacy verstoort opens).

## Wat Daniel hoort
Een rapport in de vier blokjes: verstuurd vandaag en totaal, reacties (ja/nee/open), wat Daniel moet doen (account
geven, een besluit, een groot account), en of er een bounce of klacht was. Kort. Een duidelijke uitkomst komt als
dagboekregel in `docs/team-notes.md` (maximaal een keer per week, geen dagelijkse ruis), en een ja-creator in de Google Sheet "Omnivaleur te bouwen" onder de regel van
het affiliate-programma (`scripts/te_bouwen.py`). Push wijzigingen aan dit bestand.

## Bronnen waarop de aanpak rust (leveranciersblogs, richting en geen bewijs)
Persoonlijk onderwerp en tekst geven meer reactie (Backlinko, 12 miljoen mails), korte mails van 100 tot 150 woorden,
onderwerpregel 36 tot 50 tekens, een duidelijke vraag, opvolging na 7 tot 10 dagen een keer, DM's onder 4 zinnen, spamklachten
onder 0,1% en volume langzaam opbouwen (Google en Yahoo-regels).
