# Marktplaats API-partneraanvraag (opgesteld 28-11-2026)

Er is geen openbaar aanmeldformulier en geen gepubliceerd e-mailadres voor partnerschap.
Gelezen en gevraagd (28-11): de API-documentatie zegt "contact Marktplaats, geen geautomatiseerde
procedure"; de AI-chat op marktplaatszakelijk.nl verwijst naar de Ondernemersdesk, die doorzet
naar de zakelijke lijn voor partnerships. Het contactformulier op help.marktplaats.nl heeft een
robot-controle en de Ondernemersdesk is telefonisch: dat kan alleen Daniel.

## Route met de meeste kans

1. Maandag 30-11 om 09:00 bellen: 088 008 26 26 (ma t/m vr 09:00 tot 17:00). Vraag niet "hoe word ik
   partner" aan de eerste de beste, maar: "Ik wil doorverbonden met de zakelijke lijn voor
   partnerships / API-integraties, en ik wil een naam en een e-mailadres." Schrijf de naam op.
2. Meteen daarna dezelfde dag de mail hieronder naar dat adres sturen, met de naam erin ("zoals
   besproken met ..."). Een mail na een telefoontje wordt opgepakt, een koude mail niet.
3. Lukt bellen niet: formulier op https://help.marktplaats.nl/s/contact-us (robot-vinkje zelf doen),
   zelfde tekst plakken, onderwerp "API-partnerschap / OAuth-toegang".
4. Na 5 werkdagen zonder antwoord: nog een keer bellen met het kenmerk uit stap 1.

## Wat de kans groter maakt (eerlijk ingeschat)

- Wij zijn geen webshop-koppeling maar een tool voor verkopers van tweedehands en vintage. Marktplaats
  heeft ~15 partners, allemaal webshop-feedpartijen. De kans is dus niet groot; noem daarom wat wij
  Marktplaats opleveren: aanbod van Vinted, Etsy en Shopify-verkopers dat NAAR Marktplaats komt.
- Wij vragen toegang via OAuth waarbij de verkoper zelf toestemming geeft (dat model is al in hun API:
  authorization code, client_id, redirect_uri). Geen wachtwoorden, geen scraping.
- Wij bieden aan: sandbox eerst, certificering, afspraken over limieten, categorieën en verboden
  artikelen, en een vaste technische contactpersoon.
- Zeg eerlijk dat klanten nu via een browserextensie plaatsen en dat de officiële API dat vervangt.
  Dat is Daniels keuze (zie onder): ze vinden het toch, en eerlijk begin telt zwaarder dan verzwijgen.
- Noem alleen cijfers die kloppen. Gemeten 28-11-2026 in de database: ruim 20.000 Marktplaats-
  advertenties geregistreerd, 102 abonnementen (inclusief proeven, controleer voor je het als
  "betalende klanten" noemt).

## Mail (voorstel, Daniel past aan en verstuurt)

Onderwerp: Aanvraag API-toegang en partnerschap, Omnivaleur (OAuth, sandbox)

Beste [naam],

Zoals besproken aan de telefoon (of: Naar aanleiding van het advies van de Ondernemersdesk) stuur ik
u onze aanvraag voor toegang tot de Marktplaats API als technisch partner.

Wie wij zijn
Omnivaleur (omnivaleur.com) is software waarmee verkopers van tweedehands, vintage en antiek hun
voorraad op één plek beheren en op meerdere kanalen plaatsen, waaronder Marktplaats, Vinted, Etsy en
Shopify. Wij zijn een Nederlands bedrijf (Revaleur, Bergen op Zoom, KvK 86792423). Op dit moment
staan er ruim 20.000 Marktplaats-advertenties in ons systeem, van [aantal] verkopers.

Wat wij vragen
- Toegang tot de Marktplaats API (v2) via OAuth2, eerst in de sandbox, daarna productie.
- Registratie van onze applicatie: redirect_uri [https://omnivaleur.com/... invullen], gewenste
  scopes: advertenties aanmaken, wijzigen, verwijderen en status lezen, voor het eigen account van de
  verkoper die ons toestemming geeft.
- Uw advies over certificering, en welke eisen u aan partners stelt.

Waarom dit goed is voor Marktplaats
Onze klanten halen hun aanbod vaak van Vinted, Etsy of hun eigen winkel. Wij brengen dat aanbod naar
Marktplaats in plaats van ernaartoe te halen, met de juiste rubriek, kenmerken en foto's.
Verkopers geven per account zelf toestemming en kunnen die intrekken.

Hoe wij met de regels omgaan
Wij houden ons aan de gebruiksvoorwaarden: geen wachtwoorden van derden, geen advertenties voor
verboden artikelen, geen scraping van andermans advertenties. Klanten plaatsen nu via een
browserextensie in hun eigen account; wij willen dat vervangen door de officiële API en zijn bereid
om dat per verkoper te laten overstappen zodra toegang er is.

Praktisch
Privacyverklaring: https://omnivaleur.com/privacy.html. Voorwaarden: https://omnivaleur.com/terms.html.
Technisch en commercieel contact: Daniel de Koning, daniel@omnivaleur.nl, [telefoonnummer].
Wij leveren graag een demo, een technische beschrijving van de koppeling en referenties van klanten.

Met vriendelijke groet,

Daniel de Koning
Founder, Omnivaleur

## Keuzes die alleen Daniel kan maken

- Mag de mail zeggen dat klanten nu via een extensie plaatsen (zie boven)? Mijn advies: ja.
- Welke rechtspersoon staat erop? De privacyverklaring noemt Revaleur (KvK 86792423) als
  verwerkingsverantwoordelijke voor Omnivaleur. Klopt dat zo voor een contract met Marktplaats?
- Aantal verkopers en telefoonnummer invullen.
