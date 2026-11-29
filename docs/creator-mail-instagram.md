# Standaardmail aan creators die Daniel op Instagram vindt

**Vervangen op 29-11-2026** door `docs/routines/affiliate-outreach.md` (70% de eerste 3 maanden, daarna minimaal 30%, lifetime Ultra). Onderstaande 25%-versie is alleen nog historie van de oktoberronde.

Vastgelegd 24-10-2026, door Daniel aangepast op dezelfde dag (onderwerp, kanalen, afsluiting). Versie A. Verstuurd door Daniel zelf vanaf daniel@omnivaleur.nl
(Zoho), nooit via Resend. Platte tekst, geen opmaaktekens, geen gedachtestreepjes.

Afspraak in de mail: alleen commissie, 25% over wat klanten betalen die via de eigen
link van de creator komen. Gratis toegang om het eerst zelf te proberen. Aantal posts en
timing in overleg. Geen vast bedrag.

## Voor het versturen

1. Zoek bij de creator iets echts uit het account voor de openingszin. Nooit iets
   verzinnen, zie team-notes 11-09-2026 (de Hermes-tas).
2. Na het versturen: `python3.13 scripts/creator_outreach_meting.py log --handle HANDLE --naam NAAM --email EMAIL`
3. Gemeten wordt de eerste reactie. Claude zoekt die op in de Zoho-inbox (adres van de
   creator) en legt hem vast met `reactie HANDLE ja|nee|geen`. Stand: `stand`.
4. Pas na een ja komt er een eigen link: `log --handle HANDLE --naam NAAM --link`
   (maakt een creatorcode, dan zijn kliks, aanmeldingen en betalingen te volgen).

## De mail

Onderwerp: Ik voorzie een samenwerking, VOORNAAM

Hi VOORNAAM,

[ÉÉN ECHTE ZIN OVER IETS UIT HUN ACCOUNT, eindigend op een korte reactie van jou zoals "looks good!" als dat past]

Daarna: "Daar sluit wat ik doe goed op aan."

Ik ben Daniel van Omnivaleur. Met Omnivaleur zet je een artikel één keer klaar en staat het op Vinted, Marktplaats, 2dehands, Facebook, eBay en in je webshop. Verkoop je het op de ene plek, dan gaat het op de andere weg. Dat scheelt verkopers uren plakwerk per week.

Ik zoek Nederlandse creators die er op hun eigen kanaal over willen vertellen. Het is een betaalde samenwerking op commissie: je krijgt 25% van wat klanten betalen die via jouw link komen. Je krijgt gratis toegang om het eerst zelf te proberen, en hoeveel posts en wanneer bepalen we samen.

Lijkt je dit wat, laat het me dan even weten, dan zet ik je account en je persoonlijke link klaar :)

Groetjes,
Daniel
