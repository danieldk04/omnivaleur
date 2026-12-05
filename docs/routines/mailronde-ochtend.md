# Routine: mailronde ochtend (Daniel, 05-12-2026)

Taak `omnivaleur-mailronde-ochtend`, dagelijks 07:35 lokale tijd, alleen op Daniels hoofdaccount
(Mac): de Zoho-koppeling (`zoho-mail`, `scripts/zoho_mail_mcp.py`, inlog in `~/.omnivaleur/zoho-mail.json`)
bestaat alleen daar. Draait na `omnivaleur-schrijfstijl-leren` (07:15), dus `docs/schrijfstijl-daniel.md`
is dan al bijgewerkt. De geplande taak zegt alleen: "Je werkt aan Omnivaleur in <repomap>. Lees
docs/routines/mailronde-ochtend.md in die repo en volg het precies."

Doel: Daniel opent de chat en ziet per mail wat er binnenkwam, wat al beantwoord is, wat niet, en
een kant-en-klaar concept in zijn stijl. Niets wordt verstuurd.

## Begin
1. `python3.13 scripts/escaleren.py routine begin omnivaleur-mailronde-ochtend` en `escaleren.py antwoorden`.
2. Volg CLAUDE.md "Begin elke sessie": git log 30 uur, onderkant team-notes. Lees `docs/schrijfstijl-daniel.md`
   en `docs/mailsjablonen.md`.
3. Eind ALTIJD (ook bij afbreken): `escaleren.py routine klaar omnivaleur-mailronde-ochtend "<één zin>"`, of `mislukt` met reden.

## Lezen: secuur, niets missen
Gebruik alleen `mail_mappen`, `mail_zoek`, `mail_lees` (laat `markeer_gelezen` uit: Daniels gelezen-status blijft
zoals hij is). Nooit `mail_verstuur`, `mail_markeer`, `mail_verplaats`, `mail_concept`.
1. `mail_mappen`: ken de mappen (INBOX, Verzonden, Spam, eventuele submappen). Controleer dat de koppeling werkt;
   een lege uitkomst is geen "geen post": test eerst met een zoekopdracht waarvan je weet dat hij iets vindt.
2. Venster: vanaf de datum in `data/mailronde/laatste.json` (veld `tot`), minstens 3 dagen terug bij de eerste
   run of als het bestand ontbreekt. Overlap is bedoeld: liever iets dubbel bekijken dan missen.
3. Lees INBOX in het venster, ook gelezen mail, plus de Spam-map (echte klanten belanden daar soms; alleen noemen
   wat een klant of partner lijkt). Lees elk bericht volledig met `mail_lees`, geen gokken op het onderwerp.
4. Lees Verzonden over hetzelfde venster plus 7 dagen eerder, voor de koppeling per gesprek.

## Wel of niet gestuurd (het hart van de ronde)
Per gesprek (zelfde afzender, zelfde onderwerp zonder Re:/Fwd:, of In-Reply-To) bepaal je de stand uit Verzonden:
- BEANTWOORD: Daniel stuurde ná de laatste klantmail iets terug. Noem alleen in één regel, geen concept.
- OPEN: laatste bericht is van de klant, Daniel stuurde nog niets. Dit krijgt een concept.
- WACHT OP KLANT: Daniels laatste mail is van meer dan 3 dagen geleden zonder antwoord: noem het, concept alleen
  als een korte herinnering zinvol is.
- AUTOMATISCH of ruis (nieuwsbrieven, bevestigingen, bounces): één regel per soort, geen concept. Een bounce of
  weigering op een van onze mails telt WEL mee (adres fout, mail 1/2/3 bleef hangen).
- Twijfel (stuurde Daniel het vanaf een ander apparaat, staat het in een andere map?) zoek dan `mail_zoek` op
  afzender in alle mappen voor je "OPEN" zegt. Zeg niet "niet beantwoord" op gevoel.
Controleer ook de mailmachine: staat er in INBOX of Verzonden iets van onze koude reeks (mail 1/2/3) wat afwijkt,
bv. een boze reactie of "uitschrijven"? Dat is een open punt, geen ruis.

## Concepten
Alleen voor OPEN gesprekken. Per concept:
1. Past er een sjabloon uit `docs/mailsjablonen.md`, schrijf dan daaruit; anders vrij in de stijl van `docs/schrijfstijl-daniel.md`
   (aanhef, afsluiting, lengte, toon). Geen schuld aantrekken (geen "sorry", "ligt aan ons", "onze fout"): goed nieuws eerst.
2. Kost het antwoord onderzoek (klant meldt een fout, vraagt of iets kan), zoek het eerst zelf uit: kijk in de database,
   `docs/kennisbank.md`, `docs/klantenservice-brein.md`, de te-bouwen-sheet. Noem geen feit dat je niet gemeten of gelezen hebt.
   Een bug van een klant die jij kunt repareren: repareer hem en zeg in het concept wat nu kan. Vraagt de klant om iets wat we
   niet hebben: te-bouwen-lijst bijwerken zoals CLAUDE.md voorschrijft.
3. Bewaar elk concept: `python3 scripts/schrijfstijl_leren.py concept --aan <adres> --onderwerp "<onderwerp>"` met de tekst via stdin.
4. Zet het concept in de chat, in een eigen blok met Aan, Onderwerp en tekst, zodat Daniel het kan kopiëren.
   Niet in de Zoho-conceptenmap zetten (dat dubbelt met wat hij uit de chat plakt).

## Uitkomst in de chat (kort, één scherm waar het kan)
Volg de vier blokjes uit CLAUDE.md. Daarbinnen, in deze volgorde:
- Eén regel telling: "N mails sinds <tijd>: X open, Y beantwoord, Z ruis, W wachten op klant", met de gelezen mappen.
- OPEN: per mail afzender, onderwerp, in één zin wat hij wil, dan het concept.
- BEANTWOORD en WACHT OP KLANT: één regel per stuk.
- Wat niet gelezen of niet bereikbaar was, zonder te verdoezelen.
Actiepunten alleen wat alleen Daniel kan: concept versturen, een besluit, een betaling. Geen mails, dan "Niets, klaar."

## Escaleren: alleen als het moet
Niet bellen voor gewone klantmail: concepten in de chat zijn het kanaal. `escaleren.py melden --bron omnivaleur-mailronde-ochtend`
met vaste sleutel alleen voor:
- `mailronde-koppeling` (urgentie vandaag): Zoho niet bereikbaar of inlog verlopen, de ronde kon niet lezen.
- `mailronde-klant-schade` (urgentie nu): klant dreigt op te zeggen of te betalen terug te vragen, betaling mislukt,
  of een fout die klanten nu geld of verkoop kost en die jij niet zelf kunt oplossen.
Al het andere hoort in de chat en in `docs/overdracht.md`.

## Afsluiten
1. Schrijf `data/mailronde/laatste.json` (`tot` = nu, `open` = lijst afzender+onderwerp+datum van wat nog open staat).
   De map staat buiten git. Een volgende ronde noemt wat van gisteren nog open staat en niet is beantwoord als "nog open sinds <datum>".
2. Zet in `docs/team-notes.md` een kort dagboekblok alleen als er iets besloten of gerepareerd is, geen klantinhoud of adressen.
3. Heb je aan code of docs iets veranderd: commit, merge naar main (fast-forward) en controleer `/health` zoals CLAUDE.md zegt.
