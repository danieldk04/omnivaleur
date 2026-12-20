# Onderzoek: ontevreden klanten van concurrenten vinden en benaderen (20-12-2026)

Aanleiding: Daniel plakte een ChatGPT-onderzoek ("Competitor Lead Monitor": Reddit, Facebook, reviewplatforms,
social listening, AI-agents). Hier staat wat daarvan klopt, wat botst met wat we al besloten hebben, en wat ik adviseer.
Niet zelf gemeten: Reddit is voor ons geblokkeerd (403, kennisbank), de twee Redditlinks uit het onderzoek zijn niet geopend.

## Wat al besloten of gemeten is
- Particulieren nooit 1-op-1 elektronisch benaderen zonder toestemming; DM's, WhatsApp en sms vallen onder dezelfde
  ACM-regel als mail (kennisbank, 26-09). Een eenmanszaak telt als particulier. Vinted-, Etsy- en Marktplaatsberichten
  voor reclame verbieden de platforms zelf. Het onderzoek zegt "aangescherpt per 1 juli 2026": dat kon ik niet bevestigen,
  en het maakt niets uit: de regel gold al.
- Reageren op X/Indie Hackers: `docs/routines/social-reageren.md` zegt "wie klaagt over Vendoo, List Perfectly of
  Crosslist: niets negatiefs zeggen". Dit onderzoek vraagt daar iets anders: een bewuste, aparte uitzondering voor
  mensen die zelf om een alternatief vragen. Dat is Daniels keuze.
- Reddit, Trustpilot, Etsy, eBay, Vinted-API: geblokkeerd voor scripts, niet omzeilen (kennisbank, team-notes 03-12).
- Shopify-appreviews zijn al gelezen (26-09): 58 reviews, 11 NL/BE. Te weinig om een kanaal van te maken.

## Het grote punt dat het onderzoek mist
De klachtenmarkt zit grotendeels in de VS. Vendoo heeft geen Marktplaats, Crosslist sluit de EU uit, Nifty en List
Perfectly zijn Amerikaans (docs/concurrentenonderzoek-28-10-2026.md). Een ontevreden Vendoo-gebruiker in Ohio is geen
lead. De lead is de Nederlandse of Belgische verkoper die op Marktplaats/2dehands/Vinted staat en vraagt "welke tool?".
Die vragen staan in Nederlandstalige Facebookgroepen (Daniel zit in 48) en op Reddit (r/nederlands, r/Vinted,
r/BelgieSelling-achtig), niet op G2.

## Per bron
| Bron | Bruikbaar? | Waarom |
|---|---|---|
| Reddit | Handmatig, ja | API vraagt goedkeuring en commercieel contract; publieke toegang wordt dichtgedraaid (bronnen noemen 31-10-2026 voor nieuwe toegang, RSS 13-11, API uit maart 2027; datums lopen uiteen, nog niet bij Reddit zelf nagelezen). Zelf scrapen kan niet. Automatisch reageren: nee, subreddits verbieden promotie en een bot-account wordt gebanned. |
| Facebook-groepen | Ja, het beste | Bestaat al: Daniel leest en plakt, `facebook-reactiebot` schrijft drie varianten. Graph API geeft geen groepsreacties; browserautomatisering tegen de voorwaarden en met banrisico (IG-ban aug 2026). Dus alleen lezen in Daniels eigen Chrome, plaatsen door Daniel. |
| Prisma Reviews (review-API + MCP) | Bestaat, nu niet nodig | Echt product (Sopa Lab, EU; MCP via Composio). Prijs en dekking niet geverifeerd, G2-profiel niet gevonden. Het leest reviews van bedrijven, geen Marktplaats-vragen. Alleen zinvol voor een eenmalige klachtenanalyse van FLUF, Vendoo en Crosslist als vergelijkingspagina-materiaal. |
| G2 / Capterra / Trustpilot | Nee voor leads | Reviewers zijn vooral Amerikaans, anoniem of met alleen voornaam; je kunt niet reageren op andermans review. Wel goed om klachten te lezen voor de vergelijkingspagina's. |
| Shopify App Store | Alleen NL/BE-winkels | Reviews noemen een winkelnaam: die winkel mag je als bedrijf via zijn eigen contactpagina mailen als het een rechtspersoon is; eenmanszaak niet. Weinig volume. |
| YouTube-reacties | Beperkt | Openbaar reageren onder vergelijkingsvideo's kan, maar de video's zijn Engels/Amerikaans. |
| Social listening (Brand24, Mention) | Nee | Betaald, dekt Nederlandse Facebookgroepen niet, en hetzelfde kan gratis. |
| TinyFish / browseragent | Nee | Zou geblokkeerde sites omzeilen: bewust niet gedaan. |

## Advies
1. Geen "Lead Monitor" met scoring en AI-agent bouwen. De bron is te klein en deels geblokkeerd; de kosten zijn hoger dan de opbrengst.
2. Wel een kleine proef, 4 weken, zonder nieuwe tools: elke week 15 minuten zoeken op Reddit (door Daniel, in zijn browser)
   en in zijn Facebookgroepen op "alternatief voor / welke tool / crosslisten Marktplaats / Vinted automatiseren / 2dehands".
   Google Alerts (gratis) op "vendoo alternatief", "crosslisten marktplaats", "fluf alternatief" en dezelfde in het Engels.
   Serper (44 zoekopdrachten over) alleen voor een eenmalige meting hoeveel zulke vragen er per maand opduiken.
3. Alleen openbaar reageren, nooit DM, nooit mail. Alleen op posts waar iemand zelf om een tool vraagt (leadscore 9-10), met
   eerst een echt antwoord, daarna "full disclosure, ik bouw Omnivaleur". Geen links in Reddit-reacties; maximaal 1 per dag.
   De facebook-reactiebot schrijft de concepten; Daniel plaatst. Reageert iemand terug, dan mag je vanaf dan wel in DM
   antwoorden: die persoon begon het gesprek.
4. Meet na 4 weken: aantal gevonden vragen, aantal reacties, aanmeldingen via `?ref=` of "hoe ken je ons"-vraag. Pas dan beslissen over bouwen.
5. Alleen als Daniel dat wil: een eenmalige klachtenanalyse van FLUF/Vendoo/Crosslist-reviews (Prisma of handmatig) voor de vergelijkingspagina's.

## Open vraag aan Daniel
Mag de uitzondering op "niets negatiefs over concurrenten" er komen voor mensen die zelf om een alternatief vragen
(neutraal blijven, geen concurrent afkraken)? Zonder dat besluit pas ik social-reageren.md niet aan.
