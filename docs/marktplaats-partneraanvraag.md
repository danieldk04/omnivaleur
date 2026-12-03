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

## Antwoord aan Jay (Marktplaats Zakelijk) op 03-12-2026, concept

Jay (zakelijk@marktplaatszakelijk.nl) zette de aanvraag door en vroeg vijf gegevens. Alleen cijfers uit
de repo: ruim 20.000 Marktplaats-advertenties (gemeten 28-11), 102 abonnementen inclusief proeven,
13 betalende klanten (01-12), grootste voorraden 1.624, ~1.600 en ~6.200 artikelen. Niet uit de database
gelezen door deze sessie (geen sleutel): controleer het aantal accounts en de rubrieken voor je verstuurt.
Telefoonnummer: Daniel gaf "+1 37 45 59 91". Dat is geen volledig nummer (+1 is Amerika, 8 cijfers),
dus bewust NIET ingevuld: Daniel vult het zelf in.

Onderwerp: Re: Aanvraag API-toegang en partnerschap, Omnivaleur (OAuth, sandbox)

Hi Jay,

Dank voor je snelle reactie en voor het doorzetten van mijn aanvraag. Hieronder de gegevens die je vroeg.

Telefoonnummer: [NUMMER INVULLEN]

Revaleur: bestaat sinds augustus 2024. Revaleur verkoopt zelf tweedehands en vintage kleding en is actief op Shopify, Vinted, Marktplaats, 2dehands en eBay. Omnivaleur is de software waarmee ik de voorraad over die kanalen beheer, en die ik nu ook aan andere verkopers beschikbaar stel.

Diensten van Omnivaleur: verkopers beheren hun voorraad op één plek en plaatsen vanuit daar op Marktplaats, 2dehands, Vinted en eBay, met de juiste rubriek, kenmerken en foto's. Wordt een artikel op het ene kanaal verkocht, dan gaat het automatisch van de andere kanalen af, zodat niemand dubbel verkoopt. Daarnaast importeren we de voorraad uit Shopify en WooCommerce, herplaatsen we verlopen advertenties en controleren we na het plaatsen of de advertentie echt in de bedoelde rubriek staat. Er hebben ruim 100 verkopers een account, waarvan 13 betalend (stand 1 december), en samen staan er ruim 20.000 Marktplaats-advertenties in het systeem.

Rubrieken: kleding en schoenen (dames, heren, kinderen en baby), sieraden, tassen en horloges, wonen en huis (zoals tapijten, plaids en kussens), antiek en kunst, speelgoed en verzamelkaarten, modelauto's, muziek en games, telefoons, en audio, tv en foto. We plaatsen nooit in een rubriek die we niet kennen: dan stopt het en krijgt de verkoper een melding.

Aantal advertenties: wat de verkopers zelf in hun voorraad zetten, dus dezelfde omvang als nu, ruim 20.000 advertenties in totaal, per verkoper van enkele tientallen tot enkele duizenden, en groeiend met het aantal verkopers. Voor de sandbox en een eerste pilot begin ik graag met een klein aantal verkopers.

Ik lever op verzoek graag een demo, een technische beschrijving van de koppeling en klantreferenties.

Met vriendelijke groet,

Daniel de Koning
Oprichter, Omnivaleur
