# Klachtenronde: dagelijks klagers over concurrenten vinden (Daniel, 22-12-2026)

Opdracht van Daniel: "constant op zoek naar nieuwe klanten, op basis van klachten die ze hebben op concurrenten, op de meest
betrouwbare kanalen, in de schrijfstijl die ik hanteer". Tweede besluit, zelfde dag: "Ik plaats op Facebook helemaal niks zelf. Dat doe
jij. Volledig autonoom", ook YouTube, ook onder tutorials van concurrenten, en "Facebook mag wel vaker dan 1 keer per dag".
**Daniel krijgt geen concepten en plaatst niets.** Twee delen:
- **Zoeken:** taak `omnivaleur-klachtenronde`, elke dag 15:15, vult de wachtrij en leert van klachten.
- **Plaatsen:** de sociale ronde (LaunchAgent, tot 3 keer per dag) plaatst wat in de wachtrij staat. Een geplande taak in de app mag in
  automodus niet plaatsen (gemeten 08-11), daarom staat dit hier gescheiden.

## Wie telt als lead
- Zit in Europa, NL en BE eerst. **VK en VS nooit** (Daniel 22-12): daar werkt Omnivaleur niet voor. Wel bruikbaar als productles.
- En een van deze twee:
  1. **Tool**: klaagt over of zoekt een alternatief voor een crosslisttool (FLUF, Crosslee, Crosslist, Vendoo, Relistly, Redrip,
     StoFlow, Ruit). Crosslist neemt sinds najaar 2026 geen nieuwe Vinted-gebruikers meer aan: wie dat merkt, zoekt nu iets anders.
  2. **Blokkade**: verkoper van wie het Vinted-account beperkt of dicht is en die duidelijk meer dan een kast leeghaalt (Pro,
     webshop, eigen merk, veel artikelen). Die heeft vandaag een ander kanaal nodig. Gemeten 22-12: dit is op Facebook veel
     vaker te vinden dan een klacht over een tool.
- Post van hooguit 30 dagen oud. Overslaan: namaak of andere verboden spullen, reclame, ruzie, iemand die alleen zijn kast opruimt.

## Stappen
1. `python3.13 scripts/escaleren.py routine begin omnivaleur-klachtenronde`, `escaleren.py antwoorden`.
2. `python3.13 scripts/klachtenradar.py zoek`. Leest YouTube (16 zoekopdrachten, 6 talen), Bluesky en App Store-reviews. Lees daarna
   `data/social/klachten/kandidaten.json` helemaal; het script filtert op woorden, jij oordeelt. Klaar: `klachtenradar.py beoordeeld`.
3. **Facebook, alleen lezen**, in Daniels Chrome (Claude in Chrome, nieuw tabblad, na afloop sluiten). Hooguit 4 zoekopdrachten in
   deze taak (de sociale ronde zoekt zelf 2 keer per ronde naar verse blokkades), rustig achter elkaar, via de gewone zoekbalk met filter "Recente berichten". Korte termen werken, zinnen niet:
   `vinted geblokkeerd`, `vinted pro geblokkeerd`, `vinted commerciele verkoop`, `vinted beperking`, `crosslee`, `fluf vinted`,
   `vinted gesperrt`, `vinted compte bloqué`. Wissel af. Gemeten 23-12: `vinted commerciele verkoop` gaf de beste posts; `crosslee` gaf
   alleen een hondentrimsalon en `vinted gesperrt` alleen Amerikaanse posts, dus die twee hooguit eens per twee weken. Gemeten 24-12: `vinted compte bloqué` gaf twee leads van
   een dag oud in één draad; `vinted pro geblokkeerd` gaf alleen Amerikaanse kledingposts en `vinted beperking` alleen boostspelletjes, dus ook
   die twee hooguit eens per twee weken. Let op: bij een nieuwe zoekterm blijft de schakelaar Recente berichten aan staan maar werkt hij niet; zet
   hem uit en weer aan. Gemeten 26-12: `fluf vinted` (alleen boostspelletjes en VK/VS) en `vinted compte bloqué` (alleen kopersvragen, geen blokkade) gaven niets;
   de lead kwam uit de ingeklapte antwoorden onder een post bij `vinted geblokkeerd`. Klap die antwoorden dus altijd uit. Gemeten 26-12 middag: `vinted account geblokkeerd` en
   `vinted compte suspendu pro` gaven niets; de lead zat weer in de reacties, onder een post van 13-12 met 57 reacties bij `vinted geblokkeerd`. Lees dus
   vooral oudere posts (tot 30 dagen) met veel reacties, dat levert meer op dan een extra zoekterm. Open de post, lees ook de reacties: de beste lead stond op 22-12 in de
   reacties. Bij een melding, controle of inlogscherm: stoppen, `escaleren.py melden --sleutel login-facebook`, niet opnieuw proberen.
4. Web: 2 zoekopdrachten met WebSearch, afwisselend per land (forums, tweakers, mydealz, community.ebay.de, forocoches). Serper heeft geen
   tegoed meer; dat hoeft niet bijgevuld te worden zolang deze stap draait.
5. Elke lead: `klachtenradar.py voeg --url --bron --land --tool --auteur --vraag --concept --gepost JJJJ-MM-DD [--vertaling]`. Het script weigert dubbelen,
   VK/VS, links, gedachtestreepjes en reclame zonder afzender. Neem de link naar de reactie zelf, niet alleen naar de post.
   **Elke echte klacht** (ook uit VK/VS en ook zonder antwoord) noteer je voor Gesprekken op `/beheer`:
   `python3.13 scripts/social_naar_beheer.py klacht --onderwerp <code> --over <tool of platform> --waar <bron> --wat "<een zin in eigen woorden>" --datum <datum> --url <url>`.
   Codes: `social_naar_beheer.py onderwerpen`. Nooit een naam of letterlijk citaat. Lof, vragen over verzendkosten en gepraat tellen niet.
6. YouTube, tutorials en vergelijkingen van concurrenten (FLUF, Crosslist, Vendoo, Crosslee, StoFlow, Bleam, Redrip, Relisto, Ruit): kijk in
   `kandidaten.json` en onder video's van de laatste 60 dagen naar kijkers met een echte vraag waar nog geen goed antwoord onder staat, en
   zet die in de wachtrij. Staat er geen vraag, dan hooguit 1 losse reactie per dag die iets toevoegt aan de video zelf (een ervaring, een
   aanvulling, een vraag aan de maker). Nooit "gebruik liever Omnivaleur" onder andermans tutorial: dat is reclame en wordt verwijderd.
   Geen concept voor Daniel, geen bericht als er niets is. Nooit een zwakke lead toevoegen om iets te kunnen plaatsen.
7. Vrijdag: `klachtenradar.py stand`, en vat klachten samen bovenaan `docs/concurrent-inzichten.md` (hooguit 5 regels, geen namen van
   personen). Komt een klacht 3 keer of vaker voor: zoek hem in de Te-bouwen-lijst, teller omhoog of nieuwe regel met status Overwegen.
   Kan Omnivaleur het al, noteer het dan als argument voor koude mail en vergelijkingspagina's.
8. `python3.13 scripts/social_naar_beheer.py` (zet de stand op `/beheer`), dan `escaleren.py routine klaar omnivaleur-klachtenronde "<aantallen>"`.

## Hoe je schrijft
Lees `docs/facebook-reactiebot.md` (toon en echte voorbeelden) en `docs/schrijfstijl-daniel.md`. Kort, 1 tot 4 zinnen, spreektaal, eerst
iets waar die persoon wat aan heeft, taal van de post (dan ook `--vertaling` in het Nederlands). Alleen ervaringen die Daniel echt had. Waar
gebeurd: hij kreeg zelf 5 dagen beperking wegens commerciele verkoop en werd daarna Vinted Pro; hij verkoopt zelf op Vinted, Marktplaats,
2dehands, eBay en Shopify.
- **Verbiedt de groep promotie, of weet je het niet:** noem Omnivaleur niet. Help en eindig met een echte vraag ("waar verkoop je nu nog?").
  Antwoordt iemand en vraagt die door, dan mag je in dat gesprek vertellen wat Daniel bouwt, met erbij dat het van hem is.
- **Vraagt iemand zelf om een tool en mag het:** antwoord eerst, dan een zin met eigen belang ("klein stukje eigen belang, ik bouw zelf
  Omnivaleur"). Nooit een tool aanraden zonder erbij te zeggen dat hij van Daniel is.
- Nooit een concurrent afkraken, nooit adviseren om een blokkade te omzeilen of een tweede Vinted-account te maken.

## Plaatsen (blok KLACHTENWACHTRIJ in de sociale ronde)
0. **Eerst vers zoeken** (Daniel 22-12: sneller reageren). Elke ronde 2 zoekopdrachten op Facebook, filter Recente berichten, afwisselend
   `vinted geblokkeerd`, `vinted pro geblokkeerd`, `vinted account geblokkeerd`, `vinted beperking`, `crosslee`, `fluf vinted`. Alleen posts
   van hooguit 2 dagen oud die aan 'Wie telt als lead' voldoen: `voeg ... --gepost <datum>`. Verse leads gaan in `volgende` voor.
1. `python3.13 scripts/klachtenradar.py volgende` geeft de volgende lead en bewaakt de plafonds: Facebook 8 per dag (alle reacties samen),
   hooguit 2 per groep, YouTube 3 per dag. Maximaal 3 leads per ronde, minstens 5 minuten ertussen; doe intussen een ander platform.
2. Open de link en lees post en reacties opnieuw. Is het intussen opgelost, staat er al een reactie van Daniel of Omnivaleur, of klopt het
   concept niet meer: `zet <nr> overgeslagen` of pas de tekst aan. Twee keer dezelfde tekst plaatsen mag nooit.
3. Plaats. YouTube gaat als kanaal **Omnivaleur**, dus schrijf daar "wij". Facebook gaat als Daniel, dus "ik".
4. Herlaad en kijk of de reactie er staat, dan `zet <nr> geplaatst --tekst "<wat er echt staat>"`. Dat logt hem ook in `gedaan.jsonl`.
5. Antwoordt iemand terug (blok BUILD IN PUBLIC leest Facebookmeldingen en YouTubemeldingen): antwoord dezelfde ronde in dezelfde draad en
   `zet <nr> antwoord`. Vraagt iemand hoe Daniel het zelf doet, vertel dan kort over Omnivaleur, met erbij dat het van hem is. Vraagt iemand
   om een privébericht of een afspraak: `escaleren.py melden --urgentie vandaag`, dat is het enige dat naar Daniel gaat.
6. Weigert Facebook of YouTube iets, of komt er een controle, waarschuwing of verwijderde reactie: dat platform de rest van de dag dicht,
   melden met sleutel `login-facebook` of `login-youtube`, niet omzeilen.

Google Alerts (`gesprekken.md`) loopt in dezelfde ronde en telt mee in dezelfde plafonds. `voeg` kijkt in `data/social/gedaan.jsonl`, zodat
niemand twee keer benaderd wordt.

## Wat niet mag
Geen DM, mail of vriendschapsverzoek uit eigen beweging (Telecommunicatiewet 11.7). Geen tweede account. Geen lid worden van groepen of
vragenlijsten invullen. X niet openen. Reddit alleen via gewone zoekresultaten lezen, niet reageren (account geblokkeerd). Bluesky alleen
lezen: bots mogen daar alleen reageren als ze getagd zijn. Instagram niet doorzoeken: 22-12 gemeten, onder posts van FLUF en Ruit stond geen
klacht. Namen en teksten blijven in `data/social/klachten/` (buiten git) en worden na 30 dagen gewist.

## Leren van wat werkt
Metingen gaan via het blok LEREN van de sociale ronde (`scripts/social_leren.py`): dat vergelijkt nu ook per Facebookgroep en per bron.
Vanaf 5 gemeten reacties in een groep: geen enkele like of antwoord, dan 4 weken overslaan (zet het in `groepen.json`). Een groep of
vorm die beter scoort, krijgt voorrang. Klanten: op `/beheer` staat Facebook als herkomst; de link op Daniels profiel is
`omnivaleur.com/fb-nl` (campagne `profiel-nl`).

## Meten en stoppen
18-01-2027: aantal leads, geplaatst, antwoord, aanmelding. Minder dan 3 goede leads per week of na 4 weken geen enkele aanmelding: voorstel aan
Daniel om de ronde naar een keer per week te brengen.
