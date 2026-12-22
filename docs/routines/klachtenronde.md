# Klachtenronde: dagelijks klagers over concurrenten vinden (Daniel, 22-12-2026)

Opdracht van Daniel: "constant op zoek naar nieuwe klanten, op basis van klachten die ze hebben op concurrenten, op de meest
betrouwbare kanalen, in de schrijfstijl die ik hanteer". Taak `omnivaleur-klachtenronde`, elke dag 15:15 op Daniels Mac.
Twee uitkomsten: (1) hooguit 3 mensen per dag met een kant-en-klaar antwoord dat **Daniel zelf plaatst**, (2) klachten die
vaker terugkomen als productles in de Te-bouwen-lijst.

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
1. `python3.13 scripts/escaleren.py routine begin omnivaleur-klachtenronde`, `escaleren.py antwoorden`. Antwoordde Daniel "1 geplaatst"
   of "2 overslaan", verwerk dat met `klachtenradar.py zet <nr> geplaatst|overgeslagen|antwoord|aangemeld`.
2. `python3.13 scripts/klachtenradar.py zoek`. Leest YouTube (16 zoekopdrachten, 6 talen), Bluesky en App Store-reviews. Lees daarna
   `data/social/klachten/kandidaten.json` helemaal; het script filtert op woorden, jij oordeelt. Klaar: `klachtenradar.py beoordeeld`.
3. **Facebook, alleen lezen**, in Daniels Chrome (Claude in Chrome, nieuw tabblad, na afloop sluiten). Hooguit 6 zoekopdrachten per
   dag, rustig achter elkaar, via de gewone zoekbalk met filter "Recente berichten". Korte termen werken, zinnen niet:
   `vinted geblokkeerd`, `vinted pro geblokkeerd`, `vinted commerciele verkoop`, `vinted beperking`, `crosslee`, `fluf vinted`,
   `vinted gesperrt`, `vinted compte bloqué`. Wissel af. Open de post, lees ook de reacties: de beste lead stond op 22-12 in de
   reacties. Bij een melding, controle of inlogscherm: stoppen, `escaleren.py melden --sleutel login-facebook`, niet opnieuw proberen.
4. Web: 2 zoekopdrachten met WebSearch, afwisselend per land (forums, tweakers, mydealz, community.ebay.de, forocoches). Serper heeft geen
   tegoed meer; dat hoeft niet bijgevuld te worden zolang deze stap draait.
5. Elke lead: `klachtenradar.py voeg --url --bron --land --tool --auteur --vraag --concept [--vertaling]`. Het script weigert dubbelen,
   VK/VS, links, gedachtestreepjes en reclame zonder afzender. Neem de link naar de reactie zelf, niet alleen naar de post.
6. `klachtenradar.py bericht` geeft hooguit 3 concepten. Is er uitvoer, stuur die dan letterlijk door:
   `escaleren.py melden --bron klachtenronde --sleutel klachten-<datum> --urgentie vandaag --tekst "<uitvoer>" --vraag "Plaats wat je goed vindt en antwoord bijvoorbeeld: 1 geplaatst, 2 overslaan."`
   Is er niets, dan geen bericht. Nooit een zwakke lead toevoegen om iets te kunnen melden.
7. Vrijdag: `klachtenradar.py stand`, en vat klachten samen bovenaan `docs/concurrent-inzichten.md` (hooguit 5 regels, geen namen van
   personen). Komt een klacht 3 keer of vaker voor: zoek hem in de Te-bouwen-lijst, teller omhoog of nieuwe regel met status Overwegen.
   Kan Omnivaleur het al, noteer het dan als argument voor koude mail en vergelijkingspagina's.
8. `escaleren.py routine klaar omnivaleur-klachtenronde "<aantallen>"`.

## Hoe je schrijft
Lees `docs/facebook-reactiebot.md` (toon en echte voorbeelden) en `docs/schrijfstijl-daniel.md`. Kort, 1 tot 4 zinnen, spreektaal, eerst
iets waar die persoon wat aan heeft, taal van de post (dan ook `--vertaling` in het Nederlands). Alleen ervaringen die Daniel echt had. Waar
gebeurd: hij kreeg zelf 5 dagen beperking wegens commerciele verkoop en werd daarna Vinted Pro; hij verkoopt zelf op Vinted, Marktplaats,
2dehands, eBay en Shopify.
- **Verbiedt de groep promotie, of weet je het niet:** noem Omnivaleur niet. Help en eindig met een echte vraag ("waar verkoop je nu nog?").
  Antwoordt iemand, dan mag Daniel in dat gesprek vertellen wat hij bouwt, met erbij dat het van hem is.
- **Vraagt iemand zelf om een tool en mag het:** antwoord eerst, dan een zin met eigen belang ("klein stukje eigen belang, ik bouw zelf
  Omnivaleur"). Nooit een tool aanraden zonder erbij te zeggen dat hij van Daniel is.
- Nooit een concurrent afkraken, nooit adviseren om een blokkade te omzeilen of een tweede Vinted-account te maken.

## Verdeling met de sociale ronde
Google Alerts (`gesprekken.md`) en posts die de sociale ronde in groepen tegenkomt, handelt die ronde zelf af, zonder Daniel. Deze ronde
zoekt gericht en zet concepten klaar. `voeg` kijkt in `data/social/gedaan.jsonl`, zodat niemand twee keer benaderd wordt. Hooguit 1 antwoord per
groep per dag: staan er twee leads in dezelfde groep, zeg er dan bij welke voor morgen is.

## Wat niet mag
Geen DM, mail of vriendschapsverzoek uit eigen beweging (Telecommunicatiewet 11.7). Niets zelf plaatsen, ook niet op YouTube. Geen tweede
account. X niet openen. Reddit alleen via gewone zoekresultaten lezen, niet reageren (account geblokkeerd). Instagram niet doorzoeken:
22-12 gemeten, onder posts van FLUF en Ruit stond geen klacht. Namen en teksten blijven in `data/social/klachten/` (buiten git) en worden na 30 dagen gewist.

## Meten en stoppen
18-01-2027: aantal leads, geplaatst, antwoord, aanmelding. Minder dan 3 goede leads per week of na 4 weken geen enkele aanmelding: voorstel aan
Daniel om de ronde naar een keer per week te brengen.
