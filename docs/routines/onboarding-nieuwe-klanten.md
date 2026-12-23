# Routine: onboarding nieuwe klanten

De vaste opdracht voor de ochtendronde (Daniels Mac, 11:00) en de middagronde (account
van de tweede ontwikkelaar, 10:00, tot 02-10-2026 was dat 15:00). Beide geplande taken zeggen alleen "volg dit bestand",
zodat er één versie is. Wijzig je de routine, wijzig dan dit bestand en push.

Waarom (Daniel, 29-09-2026): de eerste uren beslissen of een nieuwe klant blijft. Wie
meteen vastloopt sluit het af en komt niet terug. Gemeten 27-09: wie onder de 30
artikelen inlas betaalde nooit, en de afhakers met voorraad vertrokken vaak na een
publicatiefout. Doel: elke nieuwe klant ziet bij de volgende keer opstarten dat alles
loopt, en weet wat hij kan verwachten.

Werk volgens CLAUDE.md (repo en ~). Antwoord Nederlands, gewone taal, vier blokjes,
geen gedachtestreepjes, geen subagents, batch je opdrachten, lees gericht.

## Houding (Daniel, 29-09-2026: "streef altijd naar 1000% zekerheid en pak alles aan")

- Elk signaal eindigt in deze ronde als: gerepareerd met bewijs, of iets wat alleen de
  klant kan (dan staat het in zijn mailtje of in de briefing), of een beslissing die
  echt van Daniel is. Nooit als "wil je dat ik dit bouw?" of een OOIT-punt voor iets wat
  binnen deze routine past.
- Zit er achter het probleem van één klant een oorzaak die ook de volgende klant raakt
  (voorbeeld 29-09: scan gedaan, nooit op Alles importeren geklikt, een week nul
  artikelen), repareer dan die oorzaak in het product, in dezelfde ronde. Alleen
  automatische berichten aan klanten, prijs en proeftermijnen, en geld uitgeven zijn
  Daniels beslissing: vraag die met jouw advies erbij.
- "Kan ik niet zien" is geen eindpunt. Probeer eerst elke route: de flow van de klant
  nadoen in de ingebouwde browser (live dashboard of lokale server, met een testaccount),
  het codepad lezen, de serverlogs. Pas als alles geprobeerd is, schrijf je op wat je
  precies probeerde en wat open blijft.
- Geef Daniel geen actiepunt dat al gedaan of onderweg is. Kijk eerst in de laatste drie
  dagen van team-notes, en meet waar het kan in plaats van het hem te vragen (de Web
  Store-versie staat bovenaan de uitvoer van het script).

Python: gebruik er een die `supabase` kan importeren. Op Daniels Mac is dat
`/Library/Frameworks/Python.framework/Versions/3.13/bin/python3` (homebrew-python mist
supabase). Hieronder staat `PY` voor die python.

**Sinds 12-12-2026** draait de ochtendronde als onderdeel van [klantronde.md](klantronde.md).
De middagronde (`onboarding-middag`) repareert alleen en verstuurt GEEN mail meer: sla stap 5 en de
mailsjablonen over, anders krijgt een klant dubbele post.

## Stap 0: één ronde tegelijk

`PY scripts/klantfouten.py ronde begin <rondenaam>` met rondenaam `onboarding-ochtend` of
`onboarding-middag` (staat in de geplande taak). Dit is hetzelfde slot als de
klantfoutenrondes: nooit twee sessies die in dezelfde map of aan dezelfde fouten werken.
- Exit 3: een andere ronde is bezig. Stop meteen, meld in twee zinnen wie en sinds wanneer.
- Exit 0: lees wat de vorige ronde deed. Wat daar gerepareerd heet repareer je niet
  opnieuw, je meet alleen of het weg is.

Aan het eind ALTIJD, ook bij afbreken:
`PY scripts/klantfouten.py ronde klaar <rondenaam> "samenvatting in één zin met commitnummers"`.

## Stap 1: huidig beeld

`git log --since="30 hours ago" --name-only` en de onderkant van `docs/team-notes.md`.
Zoek het laatste kopje "Onboarding nieuwe klanten" en lees wat toen per klant speelde.

## Creators krijgen voorrang (Daniel, 29-10-2026)

Staat er in de uitvoer van `nieuwe_klanten.py` een regel `*** CREATOR via code ...`, dan is dat
een creator die Omnivaleur ook op haar eigen kanaal gaat laten zien. Haar eerste ervaring is haar
demo aan volgers. Eerste creator: Amanda, code `the_cooking_mommy` (Instagram, 16.100 volgers,
mama van twee jongens, UGC; verkoopt waarschijnlijk kinder- en damesmode, beauty, keuken).
- Elke ronde volgen, ook als er geen signaal is, en haar apart bovenaan het rapport zetten.
- Elke fout bij haar repareer je dezelfde ronde, ook als het bij een gewone klant een OOIT-punt zou zijn.
- Daniel besliste op 29-10-2026: Amanda blijft gratis (geen einddatum). Zodra haar account in de
  lijst staat (bevestigde mail), draai je `python3.13 scripts/gratis_toegang.py <haar adres>` en
  daarna met `--doe-het`; het script weigert bij een Stripe-abonnement. Meld het in het rapport.
  Alleen voor haar: een andere creator zet je nooit zelf op complimentary, dat beslist Daniel.
- Zij staat niet in de lijst met "aanmeldingen zonder voorraad die nooit betalen": ze hoeft niet te
  betalen om waarde te hebben.

## Vrienden van klanten krijgen voorrang (Daniel, 18-11-2026)

Draai elke ronde `python3.13 scripts/nieuwe_vrienden.py` (alleen lezen, laatste 48 uur). Elke regel is
iemand die via de uitnodiging van een klant binnenkwam. Aan hen is in de vriendenactie beloofd: "ik zet je
eerste 100 artikelen in". Daniel zei op 18-11: "Jij gaat dit checken zodra je de melding krijgt."
- Zet ze apart bovenaan het rapport, met wie hen uitnodigde.
- Loop ze door volgens Stap 3 en repareer vast wat vastzit. Het doel is dat hun eerste 100 artikelen
  daadwerkelijk online komen. Het inlezen (scan of import) doe je voor ze klaar zodat hun voorraad er is,
  zoals bij elke nieuwe klant. Het plaatsen zelf draait in hun eigen browser met de extensie: dat kun
  je niet voor ze doen. Zit daar de rem (extensie niet geïnstalleerd, niet ingelogd), dan staat dat in
  hun mailtje, met de stap die ze moeten zetten.
- Beloof in het mailtje nooit meer dan er staat: een aantal artikelen dat wij zelf plaatsen is niet
  gebouwd. Zeg wat wij wel doen (inlezen, nalopen, hulp bij een stilstand).
- Staat er geen vriend in de uitvoer, schrijf dat in een regel in het rapport en ga door.

## Mail per laatste voltooide stap (Daniel, 03-12-2026: "doe punt 2, ja toestemming")

Waarom: van de laatste 4 aanmeldingen had niemand een artikel geplaatst en de helft de extensie niet
geïnstalleerd, terwijl de algemene onboardingmail 0 klikken gaf. Een mail die zegt wat er al klaar is en
precies één volgende stap noemt, past bij waar iemand hangt. De stand per klant staat in
`python3.13 scripts/activatie_trechter.py --wekelijks` (kolom "mailtje"); het verzenden, de grenzen (hooguit
drie per klant, tien per dag, 44 uur rust, nooit na Daniels eigen contact) en het meten blijven die van
`scripts/onboarding_mail.py`. Draai de trechter ook één keer per ronde en zet de regel
"Trechter 30 dagen: aangemeld > extensie > artikel > geplaatst" in het rapport, met n erbij.

Kies het sjabloon op de laatste gehaalde stap, vul aantallen en kanalen uit de meting, en schrijf in Daniels stijl
(`docs/schrijfstijl-daniel.md`: geen opmaak, geen gedachtestreepjes, nooit schuld aantrekken, beperkingen met "nog",
links los met een spatie voor de punt, slot "Groetjes," en "Daniel"). Eén stap per mail, nooit twee.

- `bevestiging` (e-mail nog niet bevestigd): "Hi {voornaam}, je account staat klaar, alleen je e-mailadres is nog niet
  bevestigd. In je inbox (kijk ook even bij ongewenste mail) staat een mail van Omnivaleur met een bevestigingsknop.
  Daarna kun je meteen inloggen en zijn de eerste 7 dagen gratis. Lukt het niet, laat het me dan even weten."
  Bij `BEVESTIGING_GEWEIGERD`: geen mail, dat is een briefing (het adres kan de mail niet ontvangen).
- `extensie` (bevestigd, extensie nooit gemeld): "Hi {voornaam}, je account is aangemaakt, alleen de Chrome-extensie
  staat er nog niet op. Omnivaleur plaatst via je eigen ingelogde Chrome op een computer, dus zonder de extensie kan er
  niets geplaatst worden. Open https://omnivaleur.com/app in Chrome op je computer, dan wijst de eerste stap je naar de
  extensie. Het duurt ongeveer 2 minuten. Op een telefoon, in Safari of in Firefox lukt het nog niet."
- `voorraad` (extensie draait, nul artikelen): "Hi {voornaam}, je extensie draait, nu nog je eerste artikelen erin.
  Onder Import lees je in één keer in wat je al op Marktplaats, 2dehands of Vinted hebt staan, of je voegt één artikel
  zelf toe. Dan zie je meteen hoe het eruit komt te zien op de andere kanalen."
- `eerste_plaatsing` (artikelen, nog niets geplaatst): "Hi {voornaam}, je hebt {aantal} artikelen staan, alleen nog niets
  geplaatst. Kies er één, kies twee kanalen en laat het plaatsen. Houd Chrome open tot het klaar is, dan zie je zelf dat het
  werk uit handen wordt genomen." Bij `EXTENSIE_STIL` of `OUDE_EXTENSIE` eerst dat noemen met het versienummer.
- `tweede_kanaal_of_meer` (eerste plaatsing gelukt): "Hi {voornaam}, je eerste artikel staat online op {kanaal}. Zet
  hetzelfde artikel nu ook op een tweede kanaal: verkoop je het ergens, dan haalt Omnivaleur het op de andere kanalen weg,
  zodat je het niet dubbel verkoopt." Alleen als er ook echt een tweede kanaal beschikbaar is voor die klant.

Vóór elk sjabloon geldt de stap-3-controle (contact met Daniel, gesprek, wachten op antwoord): dan is er geen mail maar
een briefing. Liever geen mail meer? Zet die zin (schrijfstijl regel 8) vlak voor de groet, alleen bij de eerste mail
van een klant. Wat de klant antwoordt telt als gesprek: de volgende mail wacht tot Daniel gereageerd heeft.

## Stap 1b: eenmalige controles (alleen op de genoemde datum, daarna laten staan als afgevinkt)

- **09-10-2026, automatische Shopify-import (Daniel: "check dit morgen voor mij").** Sinds
  08-10 ~11:45 draait elk uur `backend/services/shopify_auto_import.py` (PR 15, main 5be1191c).
  Lees alleen-lezen, voor Janneke (31d28378) en elke andere winkel in `platform_credentials`
  met platform `shopify`: de rij met platform `_settings`, veld
  `extra_data.shopify_auto_import_stand`, plus het aantal `import_candidates` (platform shopify)
  per status. Goed = `gecontroleerd` heeft een tijd van vandaag en `fout` is leeg. Leg vast in
  team-notes onder een kopje "09-10-2026: controle automatische Shopify-import": per winkel
  `gecontroleerd`, `laatst_toegevoegd_om`, `totaal_toegevoegd`, `te_controleren`, `fout`, en
  of hij aan staat (bij None: aan zodra er een kandidaat met status `imported` is). Geen
  `gecontroleerd` bij Janneke terwijl ze `imported`-kandidaten heeft = de ronde draait niet:
  zoek de oorzaak (draait main 5be1191c of nieuwer op Railway, staat `shopify_auto_import`
  in de scheduler) en repareer volgens Stap 4. Zet het resultaat ook in het rapport aan Daniel.
- **09-10-2026, Janneke kan "Schoenen | Regenlaarzen Bergstein schoenmaat 24" niet vinden** (Shopify,
  actief, voorraad 6). Zoek alleen-lezen in `import_candidates` (user 31d28378, platform shopify) op die
  titel: status, `suggested_item_id`, `match_reason`, en of er een item met die titel is. Zet in hetzelfde
  team-notes-kopje waarom hij ontbrak (te controleren, nooit gescand, gekoppeld aan een ander artikel) en
  repareer volgens Stap 4 als het een fout van ons is. Tel ook hoeveel van haar artikelen nog zonder maat
  of merk zijn (de maat-en-merkronde van 08-10 vult die uit de titel).
- **09-10-2026, rubrieken bij Janneke na opladen tegoed.** Daniel laadde 08-10 ~12:00 het
  Anthropic-tegoed op (automatisch opladen staat aan). Tel alleen-lezen hoeveel van Jannekes
  (31d28378) artikelen nog geen rubriek hebben (gisteren 1.755) en zet het getal in hetzelfde
  team-notes-kopje. Daalt het niet duidelijk, zoek dan in de Railway-logs naar fouten van de
  rubriekvraag (`TELLER_RUBRIEKVRAAG`, 429, credit) en repareer volgens Stap 4.

## Stap 2: meten

`PY scripts/nieuwe_klanten.py`. Dat geeft per klant in zijn eerste 7 dagen: abonnement,
extensie en versie, wat hij inlas en waaruit, wat hij verkoopt (groepen, rubrieken,
merken, prijzen), advertenties per kanaal, opdrachten, eerste geslaagde plaatsing,
fouten met tekst en job-id, vastgelopen werk, signalen, en wat Daniel al met hem had
(koude mail, postvak, vermeldingen in team-notes, kennisbank en geheugen). Bij `[volgen, ronde N]` staat
wat de vorige ronde deed. `--klant <user_id>` voor één klant, `--json` voor alles.

Nul klanten in het venster: meld dat in twee zinnen en ga naar stap 6. Het script weigert
zelf bij nul accounts, dus nul nieuwe klanten is echt nul.

Extra meten doe je per user_id, nooit over meerdere klanten, nooit `jobs.result` over
een bereik (kennisbank: meten-op-de-productiedatabase). Na een zware meting: /health.

## Stap 3: per klant begrijpen

Voor elke klant, eerst de rode:
0. Wie is hij voor Daniel? Het script geeft per klant `koude mail` (wat de mailmachine
   stuurde, wat hij terugschreef, of Daniel antwoordde), `postvak` (mail heen en weer)
   en `genoemd in` (kopjes in team-notes en kennisbank, geheugenbestanden). Lees elk
   genoemd team-notes-kopje en geheugenbestand echt. Zijn de agenda-tools er, zoek dan
   zijn naam en adres in Daniels agenda voor vandaag en de komende twee dagen. Staat er
   een gesprek, of had Daniel de laatste 48 uur persoonlijk contact, dan krijgt hij geen
   mailtje maar een briefing (stap 5). Zegt het script "niet gelezen", dan weet je niet
   of er contact was: zeg dat erbij, schrijf nooit alsof het de eerste keer is.
1. Hoe ver is hij? Extensie geïnstalleerd, voorraad ingelezen, eerste plaatsing gelukt,
   op welke kanalen. Een klant die na een dag nog nul artikelen of nul geslaagde
   plaatsingen heeft is de belangrijkste van de dag.
2. Wat verkoopt hij? Zoek in `docs/kennisbank.md` gericht op zijn rubrieken, merken en
   kanalen (bijvoorbeeld sieraden, kleding, vloerkleden, gitaren, zakelijk account,
   2dehands, Vinted). Dat is "wat kan hij verwachten": de valkuilen die andere klanten
   met hetzelfde assortiment al tegenkwamen.
3. Vooruitkijken: loop zijn nog niet geplaatste artikelen na op wat bekend is dat
   weigert (maat Overige, geen kleur voor Vinted, betaalde rubrieken, prijs die als
   duizendtal verkeerd gelezen wordt, geen foto, geen prijs). Gebruik waar het kan de
   echte code die de kanaalvelden bepaalt, niet je eigen inschatting.
4. Elke fout: onderscheid (a) onze code of een kanaal dat zijn pagina veranderde,
   (b) iets wat alleen de klant kan (computer uit, uitgelogd, maat kiezen, extensie
   installeren), (c) de Web Store die achterloopt. Bewijs het mechanisme voor je iets
   een oorzaak noemt.

## Stap 4: repareren

Daniel koos op 29-09-2026: code én klantdata mag rechtgezet worden.

Code (a): bewijs de oorzaak, repareer in de echte code, draai de bestaande tests, doe de
voor-en-na-proef (oude code laten falen), commit en push naar main (Railway deployt).
Extensiewijziging: manifest ophogen en `build-extension.sh` volgens de kennisbank; de
upload naar de Web Store is een actiepunt voor Daniel. Klanttekst gewijzigd: ook
`nl.json` (zie CLAUDE.md, vertaallaag). Twijfel je of iets de oorzaak is: zoek door
tot je het weet (zie Houding). Lukt dat niet, dan niet repareren en opschrijven wat je probeerde.

Klantdata: toegestaan, onder deze voorwaarden.
- Alleen na een bewezen oorzaak, en met een meting ervoor en erna die je in team-notes zet.
- Opnieuw klaarzetten van mislukt of vastgelopen werk mag pas als de oorzaak weg is.
  Let op herkansen zonder dubbele opdracht (kennisbank: herkansen-mag-geen-dubbele-opdracht)
  en op een verse plek in de rij (terugzetten-is-een-verse-plek-in-de-rij).
- Een veld vul je alleen met een waarde die aantoonbaar klopt, uit een bron: de
  advertentie op het kanaal of de importkandidaat. Nooit een standaard verzinnen
  (kennisbank: verzonnen-standaard-is-erger-dan-leeg). Kan alleen de klant het weten,
  dan hoort het in het mailtje.
- Nooit verwijderen: geen artikelen, geen advertenties, geen wachtrij leeghalen, geen
  opdrachten annuleren.

Meld elke foutsoort die je behandelde terug met
`PY scripts/klantfouten.py oordeel <soort> gerepareerd|klant|onbekend "zin"` (de soort
staat tussen haken achter de fout), zodat de klantfoutenronde hetzelfde niet opnieuw doet.

## Stap 5: mailtje of briefing per klant klaarzetten

Sinds 25-10-2026 verstuur JIJ het mailtje zelf (Daniel: "dat jij die mail verstuurt",
zodat het te meten is). Alleen via het script, nooit via de Zoho-koppeling of anders:

    PY scripts/onboarding_mail.py stuur <user_id> --taal nl --onderwerp "<onderwerp>" < tekst
    PY scripts/onboarding_mail.py stuur <user_id> --taal nl --onderwerp "<onderwerp>" --echt < tekst

Eerst zonder `--echt` (proef), dan met. Het adres komt uit het account, nooit van jou.
Het script weigert zelf bij: account ouder dan 7 dagen, eigen adres, mailpauze, binnen 44
uur al gemaild (door jou of Daniel), klant die nog op antwoord wacht, drie mails per klant,
tien per dag, verkeerde taal, en tekst die niet in Daniels vorm is (aanhef Hoi/Hi, slot
Daniel, geen streepjes of opmaaktekens, het woord dashboard erin, want daar komt de meetlink
op). Weigert het, stuur dan niet en probeer niet om de weigering heen te schrijven: zet de
reden in het rapport, en alleen als de reden "postvak niet te controleren" is zet je het
mailtje klaar zoals vroeger (`nieuwe_klanten.py mailtje`) voor Daniel. Een briefing (zie
hieronder) wordt nooit verstuurd, die is voor Daniel. Onderwerp kort en persoonlijk, zoals
"Je account op Omnivaleur", geen uitroeptekens of verkoopwoorden. Taal: Nederlands tenzij
de klant duidelijk Engelstalig is (titels, berichten); het script dwingt Nederlands af bij
een .nl of .be adres of wie op Marktplaats of 2dehands verkoopt.

Wat er gestuurd wordt hangt af van stap 3.0:
- Gesprek gepland of de laatste 48 uur persoonlijk contact: geen mailtje. Een briefing
  van hooguit vijf regels: wat hij verkoopt, waar hij staat, wat we rechtzetten, het ene
  ding om hem te zeggen, en een open vraag van hem als die er is.
- Eerder contact (koude mail, antwoord, mail heen en weer): sluit daarop aan, geen
  nieuwe introductie. Stond er een vraag van hem open, beantwoord die als Daniel dat nog
  niet deed.
- Nooit contact: begin met de introductie uit het voorbeeld hieronder.
- Geen mailtje voor een klant bij wie niets veranderde en de vorige ronde er al een had.
- Heeft Daniel het vorige mailtje echt verstuurd? Het script kijkt in Verzonden (sinds
  24-10-2026, Daniel: "kijken of ik dat bericht al daadwerkelijk gestuurd heb"). Staat er
  `! MAILTJE_NIET_VERSTUURD`, schrijf dan geen tweede mailtje: zet het bewaarde mailtje
  opnieuw onder de actiepunten, bijgewerkt waar de stand veranderde, met erbij "nog niet
  verstuurd sinds <datum>". Staat er "verstuurd", dan sluit je daar later op aan.
- Vraagt de klant waarom iets niet verkoopt, of staat zijn voorraad er wel maar krijgt hij weinig weergaven (Daniel, 23-12-2026): dan mag er één zin
  met de passende uitlegvideo in, met de YouTube-link los (`VIDEOS` in `backend/content/artikel_video.py`, alleen als hij al openbaar is). Zeg erbij dat hij Engels
  is met ondertitels. Hooguit één video per klant, nooit in plaats van het antwoord, en niet bij een klant met een storing.
- De server stuurt zelf één herinnering aan wie liet scannen en na 24 uur nog niets
  importeerde (sinds 29-09-2026). Staat bij de klant "automatische importherinnering"
  met een datum, herhaal die boodschap dan niet.

Stijl: zo schrijft Daniel het zelf (29-09-2026, verstuurd aan een nieuwe klant, "zo'n
stijl wil ik dus dat je aanhoudt"). Dit is een voorbeeld van de toon, geen sjabloon
("niet precies dit format, maar wel dezelfde stijl"): schrijf per klant een eigen mail
die past bij wat hij verkoopt en waar hij staat, en kopieer de zinnen niet.

```text
Hoi Anneloes,

Ik ben Daniel, de oprichter van Omnivaleur. Ik kijk zelf naar elk nieuw account om te zorgen dat er geen onduidelijkheden of problemen zijn; super leuk dat je een account hebt aangemaakt!

Goed nieuws: je voorraad is binnen en 38 artikelen staan netjes op Vinted.

Op Marktplaats is het nog niet gelukt, omdat je in Chrome niet bent ingelogd op marktplaats.nl. Als je daar wilt publiceren, log je eenmaal in en kies je daarna in je dashboard de artikelen en zet ze op Marktplaats. Dan ben je met dezelfde voorraad op twee plekken zichtbaar.

Loop je ergens tegenaan, stuur me gerust een berichtje of, als je dat liever hebt, kun je ook via het dashboard een call inplannen.

Ik kijk er naar uit om je te helpen om meer tijd te besparen :)!
Groetjes,
Daniel
```

Wat de stijl is (Daniel, 29-09-2026: "hou altijd de positieve insteek, met voordelen
voor de klant, tips etc"):
- Altijd positief. Begin met wat al goed gaat, met een concreet getal uit de meting.
  Wat nog niet lukt breng je als kans: wat hij doet en wat het hem oplevert (meer
  zichtbaar, meer verkopen, tijd die hij terugwint), niet als probleem of fout.
- Voordelen voor hem, niet functies van ons. Niet "je kunt ook op 2dehands plaatsen"
  maar "met dezelfde voorraad ben je dan ook in België zichtbaar, zonder extra werk".
- Een tip die bij zijn voorraad past, uit de kennisbank of uit zijn eigen meting (wat
  andere verkopers van kleding, sieraden of meubels hielp), met het voordeel erbij.
  Liever één sterke tip dan drie halve. Nooit een tip die je niet kunt onderbouwen.
- Warm en persoonlijk: kort voorstellen als oprichter die zelf naar elk nieuw account
  kijkt (alleen bij eerste contact, in eigen woorden), enthousiasme mag, een
  uitroepteken of smiley ook. Geen boetekleed, geen uitleg van hoe wij iets repareerden.
- Sluit af met het hulpaanbod: een berichtje terug, of een call inplannen via het
  dashboard (de Calendly-knop in het dashboard bestaat).
- Aanhef "Hoi <voornaam>,", slot "Groetjes," met op de regel eronder "Daniel".
- Rond de 120 woorden (kennisbank: klantmail-kort-en-menselijk). Platte tekst, geen
  opmaaktekens, geen streepjes als leesteken, elke alinea één doorlopende regel.
- Nederlands, tenzij hij duidelijk Engelstalig is; dan dezelfde opbouw in het Engels.
- Schrijf nooit iets wat je niet gemeten hebt ("staan netjes op Vinted" alleen als het script
  ze daar als actief telt; "komt vanzelf binnen" alleen als de Web Store die versie al
  levert).

## Stap 6: vastleggen

- Per bekeken klant: `PY scripts/nieuwe_klanten.py gezien <user_id> "één zin: stand, wat
  gedaan, mailtje ja/nee"`. Dat ziet de volgende ronde als "vorige ronde".
- Een verstuurd mailtje legt het script zelf vast (tekst, tijd, stand van de klant op dat
  moment). Alleen een mailtje dat je voor Daniel klaarzet: `PY scripts/nieuwe_klanten.py
  mailtje <user_id>` met de tekst via stdin.
- Onderaan `docs/team-notes.md`: `## DD-MM-JJJJ: Onboarding nieuwe klanten (ochtend|middag)`
  met per klant één of twee regels, wat gerepareerd is (commit), wat open blijft.
  Commit en push.
- Iets nieuws geleerd: geheugenbestand plus `python3 scripts/export_kennisbank.py`, commit.

## Stap 7: rapport aan Daniel

Begin met `PY scripts/onboarding_mail.py rapport` en zet bovenaan in "Wat er aan de hand
was" in één of twee zinnen wat de mails van de vorige dagen deden: hoeveel echt geopend,
geklikt, beantwoord, en wie daarna iets deed (inloggen, extensie, artikelen). Zeg erbij dat
"geopend" bij Apple Mail ook automatisch kan zijn; een klik, antwoord of actie is het harde
bewijs. Daarna de vier blokjes. In "Wat er aan de hand was" per klant één regel: e-mailadres, wat hij
verkoopt, stand (loopt / let op / vast), en of Daniel al contact had. Verstuurde mailtjes
noem je met adres en onderwerp (niet de hele tekst). Alleen briefings en mailtjes die het
script weigerde omdat het postvak niet te lezen was zet je kant-en-klaar onder de actiepunten. Rustige dag zonder
nieuwe klanten of problemen: twee zinnen.

Meld eerlijk wat je niet kon zien: fouten die alleen in de browser van de klant staan en
nooit naar de server gaan, en alles wat de Web Store nog niet heeft uitgeleverd.

## Stap 6b: tempo van de onboarding meten (elke maandag, Daniel 17-11-2026)

Draai `python3.13 scripts/onboarding_tempo.py` en zet de regels VOOR en NA in je rapport en
in `docs/team-notes.md` (één regel met datum). Het meet de tijd van aanmelding tot eerste
opdracht, eerste artikel en eerste live advertentie, voor en na de versnelde onboarding van
16-11-2026 14:51 UTC. Beginstand (17-11, 57 klanten ervoor): eerste live mediaan 1,6 uur bij
19 van 57 die dat bereikten; binnen 24 uur live 28%, binnen 72 uur 29%. Zolang NA minder dan
10 klanten heeft staat er "weinig klanten": meld dat, trek geen conclusie. Pas bij 10 of
meer klanten na de wijziging de vergelijking als uitkomst geven, en altijd de percentages
"binnen 24 uur" naast de mediaan, want de mediaan telt alleen wie het haalde.

## Laatste stap: de centrale lijst bijwerken

Heeft een klant vandaag iets gevraagd wat we niet hebben, of is er iets gebouwd of besloten
uit `docs/te-bouwen.md`, werk dan dat bestand bij (teller omhoog, status, klantnaam) en
commit het mee. Niets nieuws: niets doen.
