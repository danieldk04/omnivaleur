# Routine: klantronde (Daniel, 12-12-2026)

Eén ronde per dag om 08:00 op Daniels Mac, taak `omnivaleur-klantronde`. Vervangt de losse taken voor
klantfouten (ochtend), onboarding (ochtend), schrijfstijl leren, kennisoverdracht (ochtend) en de nooit
ingeplande mailronde. Doel: Daniel hoeft geen mail meer door te plakken en niet te onthouden wie al antwoord kreeg.

## Regels die boven de deelbestanden gaan
0. **Altijd het maximale (Daniel, 12-12-2026).** Voor nieuwe en bestaande klanten: doe alles wat je zelf kunt en
   laat niets aan het toeval over. Kijk ook waar de klant nog niet over klaagde, repareer de oorzaak én de
   gevolgen, meet na tot het echt klopt, en stop niet bij "waarschijnlijk". Alleen wat echt niet zonder Daniel of
   de klant kan, blijft open, met wat je al probeerde.
1. **Eerst fixen, dan antwoorden.** Oorzaak 100% bewezen, gerepareerd, live, nagemeten op de plek waar de klant het
   ziet. Pas dan een bericht, met wat er nu werkt. Nooit "ik ga het nakijken". Niet 100% zeker: niets sturen.
2. **Alleen escaleren als Daniel nodig is** (besluit, geld, een stap die alleen hij kan):
   `escaleren.py melden`. Al het andere doe je zelf.
3. **Geen botsingen.** Pak bij de start het gedeelde slot: `python3.13 scripts/klantfouten.py ronde begin klantronde`.
   Exit 3: wacht niet en repareer niets, meld wie bezig is en stop. Sla de eigen "ronde begin/klaar", hartslag en
   eindrapport van de deelbestanden over: er is er één, die van de klantronde. Duurt de ronde langer dan 4 uur, dan
   vervalt het slot: rond af. Commit alleen je eigen bestanden, bij naam.
4. Hartslag: `python3.13 scripts/escaleren.py routine begin omnivaleur-klantronde`, eindig met `routine klaar ...`
   of `routine mislukt ...`, en lees bij het begin `escaleren.py antwoorden`.

## Vaste volgorde
Houd per klant één regel bij (wat speelde, gerepareerd, bericht ja/nee) en ga pas door als de stap af is.
1. **Begin:** CLAUDE.md "Begin elke sessie", slot, hartslag.
2. **Schrijfstijl:** `python3.13 scripts/schrijfstijl_leren.py ophalen --dagen 3`, werk `docs/schrijfstijl-daniel.md`
   bij (alleen patronen, geen namen, onder ±120 regels, een regel pas na twee keer, logregel met de cijfers), dan
   `schrijfstijl_leren.py klaar`. Faalt ophalen: storing, niet "niets nieuws".
3. **Mail:** `python3.13 scripts/klant_mail.py overzicht`. Lees elk OPEN bericht dat van een mens komt met
   `lees <uid> --map <map>`, met de hele draad (ook Verzonden, via Zoho-zoeken in `scripts/zoho_mail_mcp.py`).
   Een klant die vanaf een ander adres schrijft staat als "overig": herken hem en antwoord volgens "Antwoorden".
4. **WhatsApp:** zie hieronder.
5. **Klantfouten:** [klantfouten.md](klantfouten.md) stap 1 t/m 5, inclusief 2b en 2c. Begin met wie mailde of appte.
6. **Nieuwe klanten:** [onboarding-nieuwe-klanten.md](onboarding-nieuwe-klanten.md) stap 1 t/m 7 (de mails zoals daar,
   via `onboarding_mail.py`). Wie vandaag al antwoord kreeg, krijgt geen onboardingmail.
7. **Deco & Stones (t/m 17-12-2026):** [bewaking-deco-stones.md](bewaking-deco-stones.md), stap 2 t/m 4.
8. **Antwoorden** (pas nu, na alle reparaties en metingen).
9. **Overdracht:** [kennisoverdracht.md](kennisoverdracht.md), alle stappen.
9b. **Onderwerpbeelden (sinds 15-12-2026):** `python3.13 scripts/beeld_dagelijks.py`. Doet niets als alle pagina's al een
    beeld hebben; anders rendert, pusht, wacht op de deploy en zet de database om. Meld in het rapport hoeveel pagina's.
10. **Rapport** en slot vrijgeven: `klantfouten.py ronde klaar klantronde "..."`.

## Antwoorden
Daniel, 17-12-2026: beantwoord iedereen die hem mailde zelf, met de meest overtuigende en 100% kloppende mail.
Hij kijkt ze niet meer na. Stijl: `docs/schrijfstijl-daniel.md` en `docs/mailsjablonen.md`.
- **100% kloppend:** elk feit is deze ronde gemeten of staat in `docs/klantenservice-brein.md` (prijs, proef,
  kanalen). Niets over andermans product dat je niet weet. Meld je klant iets werkends, meet het eerst na.
- **Overtuigend:** beantwoord eerst hun vraag, dan het voordeel voor hún situatie (aantal advertenties, wat ze
  verkopen), dan precies één volgende stap. Geen druk, geen verzonnen cijfers.
- **Versturen:** eerst proef, dan `--echt`:
  `python3.13 scripts/klant_mail.py antwoord <uid> --map <map> [--echt]` met de tekst via stdin. Geldt ook voor
  niet-klanten en reacties op koude mail. Weigert het script of het programma, dan niet omzeilen: meld het.
- **Niet vanzelf (alleen Daniel):** terugbetalen, korting of een andere prijs, opzeggen, juridisch, en alles
  waarvoor eerst zijn besluit nodig is. Niet antwoorden aan wie geen mail of geen interesse meldt, spam en
  automaten.
- Draden van affiliate- en creator-outreach zijn van `omnivaleur-affiliate-outreach`: niet aanraken.
- Uitschrijfverzoek ("stop"): controleer dat het adres op de blokkadelijst van de koude mail staat en noem het.

**Lead die om de video vraagt (Daniel, 23-12-2026): altijd een persoonlijke pagina.** Draai
`python3.13 scripts/voorraadpagina.py maak <adres> --voornaam <Voornaam>` en gebruik sjabloon 1b uit `docs/mailsjablonen.md`.
Zijn eigen vragen gaan mee met `--vraag "vraag => antwoord"`.
Alleen als het script geen link geeft sjabloon 1. Lees altijd eerst de hele mailwisseling: de lijst "warm" bevat ook mensen
die nee zeiden. Koude leads blijven concept. Zet op maandag `voorraadpagina.py stand` in het rapport.

## WhatsApp: alleen klaarzetten, nooit versturen
**Standaard (Daniel, 21-12-2026): altijd zelf openen, nooit vragen.** Je hebt de toestemming van Daniel permanent. Roep elke
ronde als eerste WhatsApp-stap zelf `request_access` aan voor `net.whatsapp.WhatsApp` en ga door met lezen. Vraag Daniel
er niet om, zet het niet als actiepunt en beschrijf het niet als keuze. Alleen als het programma de toegang zelf weigert
(gemeten: dat gebeurt in geplande runs), schrijf je in het rapport één regel "WhatsApp: toegang geweigerd door het
programma" en ga je door, zonder omweg.
Daniel, 17-12-2026: je mag WhatsApp in deze routine altijd openen. Lees eerst wat er nieuw is (Toon vraagt vooral
via WhatsApp om hulp) en behandel dat als supportmail: eerst fixen, dan het antwoord klaarzetten.
Drie klanten, in Daniels contacten als "Janneke Omnivaleur", "Joannine Omnivaleur" en "Toon Omnivaleur".
Met computer use in de WhatsApp-app (`net.whatsapp.WhatsApp`), via de app_*-tools.
- Open alleen deze drie gesprekken (zoek op "Omnivaleur"); lees of noteer niets uit andere gesprekken.
- Staat er al onverstuurde tekst in het invoerveld, blijf eraf en meld het.
- Na de reparatie: typ het bericht in het invoerveld, **zonder regeleinden** (Enter verstuurt). Druk nooit op
  Enter of de verzendknop. Zet dezelfde tekst in het rapport. Daarna `app_release`.
- Geen toegang tot WhatsApp in deze run: zet de tekst alleen in het rapport en zeg dat erbij.
  Gemeten 12-12: in een geplande run (ook met de hand gestart) kan die toegang niet worden goedgekeurd. Probeer het één keer.

## Tweede account
De middagronden daar (onboarding-middag 10:00, klantfouten 14:00) repareren en sturen GEEN mail meer: alle
klantmail gaat via deze ronde, anders krijgt een klant dubbele post.

## Rapport (één scherm, vier blokjes uit CLAUDE.md)
Verstuurd (aan wie, waarover, één regel), klaargezet voor Daniel (WhatsApp en mail, volledig), nog open met
reden, en wat niet gelezen kon worden. Actiepunten alleen wat alleen Daniel kan. Niets? "Niets, klaar."

## Maandag: groeistappen uitvoeren en tests plannen (Daniel, 22-12-2026)
Daniel: "Dat je dat ook zelf gaat implementeren, want dat hoef ik niet te doen." Draai `python3 scripts/groei_stand.py`.

1. **Groeistappen uitvoeren.** Voer elke open stap zelf uit als het kan zonder akkoord: website- en landingspaginatekst,
   SEO, onboarding in het product, reparaties, de opzet van een social-test, de keuze van nieuwe leads. Test, zet live,
   voeg een regel toe aan `backend/content/experimenten.json` (met `trechter`, zie CLAUDE.md, als hij nieuwe klanten verder moet helpen) en zet de stap op gedaan
   (`week_dashboard.log_status_zetten(id, "gedaan")`). "Niet doen" van Daniel is definitief.
2. **Wel eerst akkoord:** mail of berichten naar mensen (ook nieuwe mailtekst), prijzen en voorwaarden, geld uitgeven,
   iets verwijderen. Zet die als voorstel klaar en meld het gebundeld met `escaleren.py melden`.
3. **Tests plannen.** Houd in `backend/content/tests.json` minstens één geplande test per kanaal met `status: "gepland"`,
   `start`, `waarom` (het cijfer waarop hij rust), `a` en `b`. Eén lopende test per kanaal; start de volgende pas als de
   vorige beoordeeld is (`status`, `les`). Lees eerst alle `les`-velden.
4. **Uitdager koude mail.** Heeft `mail-opening` een `winnaar` en is er geen open voorstel, schrijf dan onder die test
   `voorstel`: `{"nr": <vorige + 1>, "kant": "<verliezer a of b>", "naam": "...", "wat": "...", "mails": [mail 1 en 2 zoals
   bij de kanten], "uitslag": "<winnaar en cijfers>"}`. Precies één ding anders dan de winnaar, stijl uit
   docs/schrijfstijl-daniel.md, geen verzonnen cijfers of namen. Daniel keurt goed op `/beheer/details#tests` en zet de
   tekst zelf in de tab Mailteksten.
5. Commit en merge, en zet in het eindrapport in twee regels wat je uitvoerde en wat er gepland staat.
