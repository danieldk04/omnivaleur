# Klaargezet antwoord: verkoper-blog die "ja" zei op de affiliate-mail (29-11-2026)

Zonder mailadres (dat staat in Zoho). Ze reageerde op variant C ("Samenwerking voor verkopers, Charlotte") met "I am in!"
en vroeg om meer uitleg over Omnivaleur. Waarschijnlijk de blog `mijnpassiefinkomen` (enige C-mail in het leerlog), niet bewezen.

## Wat Daniel doet (5 minuten, op de Mac)

1. `git pull`, dan de link maken. Code = haar handle, bij de blog dus `mijnpassiefinkomen` (is het niet haar handle,
   vervang het door de juiste):

   python3.13 scripts/creator_outreach_meting.py log --handle charlotte --naam Charlotte --link
   python3.13 scripts/creator_outreach_meting.py reactie charlotte ja

   Het eerste commando print `Link: https://omnivaleur.com/r/<code>`. Zet die link op de plek van LINK hieronder.
   Print het "Let op: commissie niet gekoppeld", draai dan eerst `scripts/sql/creator_commissie.sql` in Supabase en maak de link opnieuw.
2. Geef haar account Ultra-toegang (alleen jij kunt dat; lifetime is nog niet automatisch).
3. Verstuur het antwoord hieronder in dezelfde Zoho-draad, vanaf daniel@omnivaleur.nl.

## Antwoord (platte tekst)

Onderwerp: Re: Samenwerking voor verkopers, Charlotte

Hi Charlotte,

Leuk dat je erbij wilt zijn! Met Omnivaleur zet je een artikel één keer klaar en staat het op Vinted, Marktplaats, 2dehands, Facebook Marketplace, eBay en in je webshop (Shopify of WooCommerce). Verkoop je het op de ene plek, dan gaat het op de andere automatisch weg. Daardoor hoef je niet meer overal los te plaatsen en te verwijderen.

Je account heeft volledige toegang (Ultra) en dit is je persoonlijke link: https://omnivaleur.com/r/charlotte . Via die link krijg je 3 maanden lang 70% van wat iedereen betaalt die via jou binnenkomt, daarna minimaal 30%, meegroeiend met wat je aandraagt. Hoe en wanneer ik uitbetaal spreek ik persoonlijk met je af.

Heb je vragen, laat het gerust weten!

Fijn weekend nog!

Groetjes,
Daniel

(Vervolg nog niet gebouwd: automatisch lifetime-account en uitbetaling. Daarom "persoonlijk afspreken" en geen bedragen of data noemen.)


## Stand 29-11 avond
Link bestaat al in Supabase: code `charlotte`, kind creator, commission_pct 70, actief (aangemaakt door Claude met de service-sleutel). Daniel hoeft alleen nog het logboek op de Mac te vullen: `python3.13 scripts/creator_outreach_meting.py log --handle charlotte --naam Charlotte --link` (idempotent, maakt dezelfde code opnieuw) en `... reactie charlotte ja`, daarna versturen en Ultra-toegang geven.
