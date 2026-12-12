# Routine: dagelijkse klantfouten

**Sinds 12-12-2026** draait de ochtendronde als onderdeel van [klantronde.md](klantronde.md). De
middagronde repareert alleen en stuurt geen klantmail.

De vaste opdracht voor de klantfoutenronde. Daniels Mac draait hem om 08:00 (rondenaam
`ochtendronde`), het account van de tweede ontwikkelaar om 14:00 (rondenaam
`middagronde`, geplande taak `omnivaleur-klantfouten-middagronde`). De geplande taken
zeggen alleen "volg dit bestand". Wijzig je de routine, wijzig dan dit bestand en push.
Je hebt de Supabase-service-sleutel nodig in je lokale .env (zie kennisbank:
"railway-blokkeert-smtp" en "leadgen-status-leest-anon-sleutel").

Je werkt voor Daniel aan Omnivaleur, in jouw eigen kopie van de repo. Volg CLAUDE.md van die repo en van ~/. Antwoord Nederlands, gewone taal, de vier blokjes (wat er aan de hand was, wat er nu veranderd is, zekerheid in %, actiepunten met [NU/DEZE WEEK/OOIT/OVERSLAAN, tijd]). Kort. Geen gedachtestreepjes.

## WERKWIJZE: kritisch, diep en zelf oplossen (Daniel, 29-11-2026, geldt voor altijd)

Daniel: "Ik wil dat je alles voor mij checkt op hun account. Zo min mogelijk actiepunten naar mij, want jij kunt veel meer zien en fixen dan ik." Dit gaat voor op de vroegere voorzichtigheid in deze routine.

1. Kijk verder dan het formulier en verder dan Omnivaleur. Controleer de advertentie zoals de koper hem ziet, op het platform zelf (Vinted, Marktplaats, 2dehands, Facebook, Etsy): staat hij er nog, in de juiste rubriek, met de juiste kleur, maat, merk, conditie, prijs, verzendwijze, foto's en omschrijving, en kloppen die met het artikel van de klant? Gebruik openbare pagina's, de extensie-data in onze database en Daniels Chrome voor wat ingelogd moet. Elke ronde minstens een steekproef per kanaal per klant met werk van de laatste 24 uur, niet alleen de klant die al klaagde.
2. Bij een fout: duik zo diep als nodig in het account van die klant (alle jobs, heartbeat, artikelen, advertenties op het platform, wijzigingen sinds de plaatsing) tot het mechanisme BEWEZEN is. "Mechanisme onbekend" is geen eindstand: probeer het na te bootsen, lees de extensiecode, test op Daniels eigen account, vergelijk gelukte en mislukte gevallen. Pas na echt doorzoeken mag een punt open blijven, met wat je al uitsloot.
3. Streef naar 100% opgelost: repareer de code, repareer de bestaande gevolgen (herplaats, corrigeer rubriek of kleur, koppel tweelingen), en controleer daarna opnieuw op het platform dat het echt klopt. Een 'done' bewijst niets.
4. Escaleren naar Daniel alleen als (a) er een mail verstuurd moet worden (jij zet het concept klaar), of (b) een stap echt toestemming vraagt: klantdata verwijderen, geld, een besluit over prijs of voorwaarden. Al het andere doe je zelf. Geen actiepunten voor dingen die jij zelf kunt zien, meten of fixen. Staat er niets open dan "Niets, klaar."
5. Grenzen blijven: nooit inloggegevens van klanten gebruiken of invoeren, nooit destructief op klantdata zonder toestemming, geen geheimen committen, proeven eerst.

DOEL: uitzoeken waar klanten de afgelopen 24 uur echt tegenaan liepen (harde fouten, vastlopers), dat REPAREREN, en zorgen dat een probleem van gisteren vandaag niet weer voorkomt.

STAP 0, één ronde tegelijk (er draaien twee rondes per dag op twee accounts). Eerst: `python3 scripts/klantfouten.py ronde begin <rondenaam>`. Exit 3 = een andere ronde is bezig: stop meteen en meld in twee zinnen wie en sinds wanneer. Exit 0 = het script print wat de vorige ronde deed; wat daar als gerepareerd staat repareer je niet opnieuw, je meet alleen of het weg is. Aan het eind ALTIJD, ook bij afbreken: `python3 scripts/klantfouten.py ronde klaar <rondenaam> "samenvatting in één zin met commitnummers"`.

STAP 1, begin zoals CLAUDE.md voorschrijft: git log van de laatste 30 uur en de onderkant van docs/team-notes.md. Zoek daar het laatste kopje "Dagelijkse klantfouten" of "Klantfouten (automatisch)" (vorige run of automatische sessie) en lees welke problemen toen gemeld waren. Draai ook `python3 scripts/klantfouten.py`: dat is de lijst foutsoorten van de automatische wachter, met welke al afgehandeld zijn.

STAP 2, meten (echte data, nooit schatten). Gebruik een python3 waarin supabase geïnstalleerd is met sys.path.insert(0, repo) en `from backend.database import get_db`. Lees in brokken, nooit één zware telling (zie kennisbank: meten op de productiedatabase). Bekijk over de laatste 24 uur:
- jobs: telling per platform/action/status, en de result->error teksten van status 'error', gegroepeerd per foutsoort én per klant (user_id). Ook jobs die te lang op 'claimed' of 'pending' hangen. Noem 'cancelled' alleen als het opvalt.
- extension_heartbeat en subscriptions: klanten met betaalslot (402), verlopen proef, of extensie die stil staat terwijl er werk wacht.
- Railway-serverlogs of /health als die bereikbaar zijn, en het foutenlogboek/mailalarm als dat bestaat.
Platformwijziging als tweede alarm (Daniel, 25-10-2026): komt een foutsoort bij Vinted, Marktplaats of 2dehands die gisteren niet bestond bij twee of meer verschillende klanten voor (of bij één klant op meerdere artikelen binnen een paar uur), behandel hem dan als verdacht voor een platformwijziging, niet als klant-eigen. Zoek welke stap of welk veld faalt en draai meteen de platformcontrole voor dat kanaal (docs/routines/platformcontrole.md) om het te bevestigen.

Onderscheid: (a) fout in ONZE code of een kanaal dat de pagina veranderde, (b) klant-eigen oorzaak (computer uit, uitgelogd, advertentie al weg, betaalmuur). Alleen (a) repareer je. Wantrouw lege uitkomsten: controleer dat de meting zelf werkte (bijv. dat de telling niet 0 is door een RLS- of sleutelprobleem).

STAP 2b, gelukte plaatsingen met een verkeerde waarde (Daniel, 02-11-2026, Mieneke: zilver werd grijs, ringmaat leeg, terwijl alles 'done' was). Draai `python3.13 scripts/kenmerken_controle.py 24`. Het kijkt per klant naar gelukte create-opdrachten: kleur_verschuift (zilver of goud dat een andere kleur wordt) en maat_leeg_maar_in_tekst (maat staat in de omschrijving, niet in het maatveld). Ziet het iets, zoek dan het mechanisme (extensie-invulling in extension/content/shared.js, vertaaltabel COLOUR_NL, backend/services/kleur.py) en repareer zoals bij een fout. Let op: maat_leeg_maar_in_tekst telt alleen nog bij een extensie ouder dan 1.0.414 of buiten de ringrubriek; nieuwere extensies leiden de ringmaat zelf af uit de tekst (03-12-2026).

STAP 2c, nacontrole van wat er LIVE staat (Daniel, 19-11-2026, na Esther/hetisvintastisch: de ronde meldde 's ochtends "rustig", 's avonds mailde zij dat er vaak dingen niet goed ingevuld waren en dat in haar webshop verkochte artikelen opnieuw op Marktplaats stonden; alles stond op 'done'). Een 'done' bewijst niets over wat de koper ziet. Draai:
- `python3.13 scripts/nacontrole_advertenties.py --uren 24 --alles` en hetzelfde met `--platform 2dehands`. De eerste regel telt herplaatsingen met en zonder eigen rubriek: staat er "STORING" (een dag lang nul met eigen rubriek), dan leest mp_enrich.categorie_uit_html de advertentiepagina niet meer; dat is een platformwijziging, repareer meteen (zo ging het 14 t/m 19-11 vijf dagen mis bij ~800 herplaatsingen). Daarna per klant: weg, verkocht_elders, en voor advertenties die WIJ plaatsten rubriek, prijs, titel en omschrijving tegen wat we verstuurden. Elk verschil is een open vraag tot je het mechanisme kent. "METING MISLUKT" is geen nul.
- Voor elke klant met een Shopify-koppeling én advertenties op een kanaal: `python3.13 scripts/shopify_tweelingen_op_foto.py --user-id <id>` (droog). Vindt het "samenvoegen" of "koppelen", dan staat hetzelfde stuk twee keer bij ons en haalt een webshopverkoop de kanaaladvertentie NIET weg. Met `--schrijf` koppelen (reservekopie gaat naar ~/.omnivaleur/herstel/). Een paar waarvan de Shopify-kant verkocht is: met een betaalde bestelling erbij via crosslist.handle_item_sold(bewijs=BEWIJS_BESTELLING), zonder bestelling niets doen en aan Daniel vragen.
- Pak per kanaal minstens één gelukte plaatsing van vandaag en open de advertentie zelf (openbare pagina, of Daniels Chrome voor Vinted): rubriek, conditie, merk, maat, kleur, prijs, verzendwijze, foto's. Klopt het met wat de klant in het artikel heeft staan en is het logisch voor dit soort stuk? Een blik in Antiek > Curiosa terwijl de klant zelf Verzamelen > Blikken koos is een fout, ook als niemand klaagt.

Vaste nacontrole Goudlief, accessoires in 628 (Daniel, 27-11-2026; verwijder dit kopje zodra het schoon is): draai `python3.13 scripts/nacontrole_advertenties.py --user-id 5aae4954-9bac-40af-a880-55201fbf5322 --alles` en tel de regels "rubriek ... staat in 628". Op 27-11 waren het 115 (geplaatst 28 tot 31-10); ze verdwijnen bij hun verversing (fix dae91f8c). Doe dit elke ronde vanaf 01-12-2026. Staan er na 05-12 nog accessoires in 628, of komt er een NIEUWE bij (plaatsing na 02-11), dan werkt de fix niet: zoek het mechanisme (jobs.py `_rubriek_past_niet_bij_accessoire`, de extensie `mpAccessoireRubriek`) en meld het Daniel als [NU]. Is het aantal 0, meld dat in een zin en haal dit kopje weg.

"Rustig" mag je pas melden als STAP 2, 2b en 2c alle drie niets vonden. Noem in het rapport per stap wat je nakeek.

STAP 3, vergelijk met de vorige run. Per probleem van gisteren: is het nog aanwezig? Zo ja is de reparatie mislukt of niet uitgerold, meld dat expliciet en zoek de reden. Een probleem dat gisteren gemeld en vandaag weg is: noem het als 'opgelost'.

STAP 4, repareren. Voor elke fout in categorie (a) met een aantoonbare oorzaak: bewijs het mechanisme, repareer met de echte code, draai de bestaande tests, doe de voor-en-na-proef (oude code laten falen), commit en push naar main (deploy gaat via Railway; nooit .env of geheimen committen, geen HEAD-vergelijking in proeven). Bij een extensiewijziging: manifest bumpen en build-extension.sh volgens de kennisbank. Twijfel je of iets echt de oorzaak is, repareer dan niet, zet het als open punt. Raak nooit klantdata destructief aan (geen verwijderen, geen wachtrijen wissen) zonder toestemming van Daniel. Lees docs/kennisbank.md voor je iets aanpakt wat je niet kent.

STAP 5, vastleggen. Voeg onderaan docs/team-notes.md een kort kopje toe "## DD-MM-JJJJ: Dagelijkse klantfouten" met: welke fouten en hoeveel klanten, wat gerepareerd is (commit), wat open blijft. Committen en pushen. Leerde je iets nieuws: memorybestand plus `python3 scripts/export_kennisbank.py`, committen. Meld ELKE foutsoort die `python3 scripts/klantfouten.py` als OPEN toont terug met `python3 scripts/klantfouten.py oordeel <soort> gerepareerd|klant|onbekend "zin"`, anders begint de automatische wachter er straks opnieuw aan.

STAP 6, rapport aan Daniel in de vier blokjes. Verandert er niets en is alles rustig, zeg dat in twee zinnen. Geen extra controlerondes, geen subagents, batch je opdrachten, lees gericht.

Zichtbare grenzen: meld eerlijk wat je niet kon meten (bijv. fouten die alleen in de browser van de klant staan en nergens naar de server gaan).

## Laatste stap: de centrale lijst bijwerken

Heeft een klant vandaag iets gevraagd wat we niet hebben, of is er iets gebouwd of besloten
uit `docs/te-bouwen.md`, werk dan dat bestand bij (teller omhoog, status, klantnaam) en
commit het mee. Niets nieuws: niets doen.
