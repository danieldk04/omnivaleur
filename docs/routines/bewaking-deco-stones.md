# Bewaking Deco & Stones (Joannine), proefweek 08-12 t/m 17-12-2026

Daniel, 08-12-2026: haar status continu volgen en zorgen dat het vlekkeloos loopt, met een snelle
eerste winst. Ze is niet technisch (whiplash, moeite met onthouden). Draait elk uur van 08 tot 22 (taak aangemaakt 08-12 na akkoord Daniel).

- Account `a88de325-7aa6-4a84-89cb-df7f4405f695` (adres en telefoon staan in de maildraad). Webshop decoandstones.nl (WooCommerce, gekoppeld),
  Marktplaats 552 advertenties (zakelijk pakket). Proef tot 15-12.

Sinds 12-12-2026: de ochtendcontrole zit in [klantronde.md](klantronde.md); de losse taak draait nog om 14:00 en
19:00. Repareer je code, pak dan eerst het slot (`python3.13 scripts/klantfouten.py ronde begin bewaking-deco`) en
geef het vrij met `ronde klaar`; is het bezet, noteer de fout dan alleen.

## Elke ronde
1. `python3.13 scripts/escaleren.py routine begin omnivaleur-bewaking-deco-stones`
2. `python3.13 scripts/klant_bewaken.py a88de325-7aa6-4a84-89cb-df7f4405f695`
3. Nieuwe fout: oorzaak uitzoeken en repareren (code: testen, live zetten volgens CLAUDE.md).
4. Controleer dat er geen artikel dubbel staat (zelfde product uit webshop en Marktplaats als twee
   artikelen) en dat geen advertentie zonder dat zij het vroeg is verwijderd of herplaatst.
5. Niets nieuws: stil afsluiten, geen bericht. `... routine klaar omnivaleur-bewaking-deco-stones`

## Haar berichten (Daniel, 12-12-2026)
- Stuurt zij iets: eerst repareren, testen en live zetten, daarna pas een bericht met wat er gefixt is.
  Nooit "ik ga het nakijken". Versturen alleen na Daniels ja.

## Grenzen
- Niets plaatsen, verwijderen of herplaatsen op haar kanalen zonder dat Daniel zegt dat zij akkoord is
  (Marktplaats kan per advertentie geld kosten). Automatisch herplaatsen blijft uit.
- Geen mail of appje naar haar sturen; zet een concept klaar (stijl: docs/schrijfstijl-daniel.md).
- Alleen echte blokkades escaleren (docs/escalatie.md).

Na 17-12-2026: zet de taak uit.

## Bekend op 08-12
- 2dehands-scan faalde: ze is niet ingelogd op 2dehands. Alleen relevant als ze 2dehands wil.
- Startpoort handmatig geopend (lege marktplaats-scan, job bc075951).
- Bij 456 van 552 Marktplaats-advertenties haalde de scan geen omschrijving op.

- 08-12 avond: 34 Marktplaats-advertenties gekoppeld aan webshopproducten (zelfde fotobestand, op oog
  nagekeken, webshop houdt voorraad bij). Niet gekoppeld: 13 advertenties van 6 producten met meerdere
  losse stukken (1 artikel kan hier maar 1 Marktplaats-advertentie dragen), de Magnetiet bol en
  Ruwe Sodaliet (server vond ze niet hetzelfde). De lijst data/deco-stones-paren.html is vervallen.

- 09-12 18:00: Joannine koppelde zelf 15 paren extra (nu 49 met beide kanalen) en negeerde 19 advertenties. 11 hadden
  een andere eerste foto; bij 9 is de voorraad in de webshop meer dan 1 (koppeling dan onschadelijk). Bergkristal
  schedel was gekoppeld aan Rookkwarts schedel (nr. 03), voorraad 1: losgekoppeld. Chrome Web Store heeft 1.0.443;
  1.0.444 (rubriek Mineralen en Fossielen) moet nog geupload worden, anders blijft Tijgerijzer punt falen (job dd1db579).
- 09-12 18:2x, met akkoord Daniel ("Ja, zet klaar"): Zilveren Mosagaat hanger uit Australië (EUR 49,95, sieraden kettinghangers) klaargezet voor Marktplaats, job b2373cc5, als eerste plaatsing in een rubriek zonder het Mineralen-probleem. Nameten na plaatsing: online, rubriek, prijs, geen betaalpagina. Tijgerijzer punt (dd1db579) wacht op extensie 1.0.444 in de Web Store.
