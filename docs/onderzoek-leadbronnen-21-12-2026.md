# Onderzoek leadbronnen: mensen die een andere crosslist- of Vinted/Marktplaats-tool zoeken (21-12-2026)

Opdracht: zo goedkoop en betrouwbaar mogelijk een stroom NL/BE (daarna Europese) mensen vinden die openlijk een alternatief
zoeken, klagen over een concurrent of een slechte review lieten. Alleen openbare posts waar we onder reageren
(blok ALTERNATIEF-VRAGEN in `docs/routines/social-reageren.md`), geen mailadressen van particulieren (kennisbank 26-09,
"koude-mail-wat-mag"). Voorgaand onderzoek: `docs/onderzoek-concurrentleads-20-12-2026.md`.

## Wat gemeten is en wat niet (lees dit eerst)
- **Gemeten (21-12):** 20 Serper-zoekopdrachten (Google, laatste maand, landen nl/be/gb/de/fr), 124 resultaten, alle
  titels gelezen. Kosten 20 credits van het gratis saldo. Ruwe uitvoer: niet bewaard in git; reproduceerbaar met de
  zoektermen onder "Zoeken".
- **Gemeten uit eigen logs:** `data/social/gedaan.jsonl` (220 regels sinds begin november) en `data/social/lessen.md`.
- **Niet gemeten:** wat in Daniels 48 Facebookgroepen staat (alleen leesbaar ingelogd; ingelogd scrapen mag niet),
  Reddit (voor ons geblokkeerd, niet omzeild), betaalde social-listening (geen proefaccount aangemaakt: aanmaken van een
  account is aan Daniel, zie onder). Cijfers uit webbronnen zijn van leveranciers en blogs en staan als "ongecontroleerd".
- **Eerlijk eindcijfer:** van 124 zoekresultaten was er **geen enkele verifieerbare NL/BE-post van iemand die om een tool
  vraagt**. Er is dus geen bron gevonden die per week meetbaar NL/BE-leads levert.

## Tabel per bron
Leads per week = echte openbare posts van een NL/BE-verkoper die om een tool vraagt of klaagt, waar we onder mogen reageren.

| # | Bron | Leads/week NL/BE | Kosten per lead | Toegestaan? | Wat is publiek |
|---|---|---|---|---|---|
| 1 | **Facebook, Graph API** | 0 (geen toegang) | n.v.t. | Nee: Meta sloot de Groups API voor derden in 2024 (v19, ± april 2024; TechCrunch feb 2024, Ayrshare; Metas eigen changelog niet gevonden). Geen lezen van groepsposts of reacties meer. | n.v.t. |
| 1b | Facebook, betaalde scrapers (Apify e.a.) | Niet gemeten | Onbekend (niet geprijsd) | Grijs. Meta v. Bright Data (jan 2024) zei dat uitgelogd scrapen van openbare data niet onder Metas voorwaarden viel, maar Meta liet de zaak vallen, het is geen precedent, en het gaat niet over besloten groepen. De NL-groepen met vragen zijn bijna allemaal besloten. Opdracht verbiedt ingelogd scrapen. **Niet doen.** | Naam en profiel van de poster |
| 1c | Facebook, Daniels eigen Chrome (bestaat al) | Niet gemeten; 0 gelogde `soort: alternatief` sinds 21-12 | Nul euro, wel Claude-tijd | Ja, zoals nu: Daniel leest zelf, reageert onder eigen naam (`facebook-reageren.md`). | Naam, groep, posttekst |
| 2 | **Reddit** | 2 Engelse r/reselling-posts in een maand, land onbekend; 0 NL/BE | Onbekend | Gratis API alleen na goedkeuring en alleen niet-commercieel (limiet 100 vragen/min); commercieel vraagt een contract, geen openbaar tarief (alleen een ongecontroleerde 2023-schatting van $0,24 per 1.000 aanroepen). Daniels account is geblokkeerd: **niet omzeilen**. Een zakelijk account zou een nieuwe aanvraag vragen die niet gegarandeerd wordt. | Gebruikersnaam, post |
| 3a | Vinted-community (forum) | Niet gemeten, geen API gevonden | n.v.t. | Onbekend | Gebruikersnaam |
| 3b | Marktplaats-forum | Niet gevonden: zoekopdracht vond niets | n.v.t. | Onbekend | n.v.t. |
| 3c | Tweakers | 0 (1 resultaat, een netwerkreview) | n.v.t. | Geen API of RSS voor zoeken gevonden | n.v.t. |
| 3d | AVROTROS Radar-forum | Bestaat, over Vinted-blokkades en oplichting; 0 tooldiscussies gevonden | n.v.t. | Openbaar leesbaar, geen API | Gebruikersnaam |
| 3e | Kleinanzeigen / Leboncoin | 0 gevonden; Frans: alleen Instagram-posts van concurrenten (StoFlow) | n.v.t. | Leboncoin verbiedt robots in zijn voorwaarden, Kleinanzeigen heeft geen officiële API | n.v.t. |
| 4a | Chrome Web Store-reviews (Crosslee, FLUF, Vendoo) | Crosslee heeft in de winkel **4 gebruikers**; reviewvolume verwaarloosbaar. FLUF/Vendoo niet geteld | n.v.t. | Reviews zijn openbaar, je kunt er niet onder reageren als bedrijf zonder dev-account | Weergavenaam |
| 4b | Shopify App Store | 58 reviews, 11 NL/BE (meting 26-09, kennisbank) | Te weinig om te meten | Alleen winkelnaam; eenmanszaak is particulier, niet mailen | Winkelnaam |
| 4c | Trustpilot, G2, Capterra | Vooral VS; Trustpilot blokkeert scripts (kennisbank) | n.v.t. | Je kunt niet reageren op andermans review | Voornaam |
| 5a | **Serper (Google)** | 0 verifieerbare NL/BE-leads in 124 resultaten | **€0,001 per zoekopdracht** (ongecontroleerd: $1 per 1.000 bij het kleinste pakket, $0,30 bij het grootste; 2.500 gratis; kennisbank 27-09). Oneindig per lead, want 0 leads | Ja, betaalde API | Titel, URL |
| 5b | Bing-API | n.v.t. | n.v.t. | **Bestaat niet meer**: Microsoft zette de Bing Search API uit op 11-08-2025. Opvolger "Grounding with Bing" is volgens bronnen ± $35 per 1.000, en geeft geen ruwe resultaten. Het sleutelbestand `~/.omnivaleur/bing-sleutel.txt` is dus waarschijnlijk dood. | n.v.t. |
| 5c | Google Alerts (gratis, RSS of mail) | Kon ik niet meten zonder alert aan te maken (account van Daniel). Zelfde Google-index als Serper, dus verwachting ± 0 | €0 | Ja | Titel, URL |
| 6 | Social listening (Brand24, Mention) | Niet gemeten, geen proefaccount | Brand24 vanaf ± $199 per maand (Capterra, ongecontroleerd) | Ja, maar of Facebookgroepen en NL/BE gedekt zijn is niet te vinden; Facebook staat alleen als "Facebook tracking" genoemd | Naam en post, wat de tool toont |

## Wat de Serper-meting wel liet zien
- De zoekresultaten rond "crosslisten Vinted Marktplaats" worden gevuld door **concurrenten die zelf content maken**: Redrip
  (met een Nederlandse pagina "Redrip voor Marktplaats" en een artikel dat Crosslist Vinted niet meer ondersteunt),
  tissuco.fr, StoFlow, Sell AI, PassOn, SellerAgent, Easycrosspost. Die zijn geen leads, wel marktintelligentie:
  **Redrip is een nieuwe NL-gerichte concurrent die nog niet in `docs/concurrentenonderzoek-28-10-2026.md` staat.**
- Instagram- en TikTok-posts over "Vinted en Marktplaats tegelijk plaatsen" zijn reclame van verkopers van tools, geen vragen.
- Eén Facebook-groepspost ("Navigating Marktplaats' terms for automated crosslisting tools") kwam drie keer terug. Het staat in
  de groep #BuildInPublic (1393553939167315) en is waarschijnlijk Daniels eigen post: niet nagekeken, telt niet als lead.
- Google indexeert besloten groepen en Vinted-advertenties bijna niet (zie ook kennisbank 28-09), dus een lege uitslag
  zegt niets over de echte hoeveelheid vragen in de groepen.
- Crosslist stopt met Vinted voor nieuwe gebruikers (hun eigen pagina). Dat maakt "welke tool werkt nog met Vinted?"
  een vraag die in de komende maanden vaker kan komen, maar die staat dan weer in Facebookgroepen, niet in Google.

## Aanbeveling: hooguit twee bronnen, en geen geld
1. **Facebook-groepen in Daniels eigen Chrome, via de bestaande reageerronde (€0).** Het enige kanaal waar NL/BE-verkopers
   echt vragen stellen en waar we legaal onder kunnen reageren. Er is niets nieuws voor nodig behalve een filter in
   dezelfde ronde (zie "Facebook-routines" onder). Meetlat voor de proef tot 18-01-2027: aantal posts met `soort: alternatief`
   en hoeveel daarvan een reactie of aanmelding gaf.
2. **Een wekelijkse Serper-pols van 20 zoekopdrachten (± €0,02 per week, binnen het gratis saldo)** als meetlat, niet als
   leadbron: telt hoe vaak een NL/BE-vraag publiek en indexeerbaar opduikt, en volgt nieuwe concurrenten zoals Redrip.
   Alleen doen als het met weinig werk kan; anders overslaan, dan verlies je niets.

**Niet doen:** betaalde social listening (onbewezen dekking, ± $199 per maand), Reddit-API of tweede Reddit-account, Facebook-scrapers,
Bing-API (bestaat niet meer), Prisma Reviews en Trustpilot (geen NL/BE-volume, niet reageerbaar).

## Vraag aan Daniel (geld)
Er hoeft nu **geen geld** uitgegeven te worden. Alleen als je later wilt dat ik Brand24 of Mention test: dat vraagt een
proefaccount op jouw naam en een betaalmethode, en ik zou dan eerst 50 resultaten meten voor je iets betaalt.

## Facebook-routines: wat er al is, wat het oplevert, hoe samenvoegen (laatste stap)
Er draaien vijf losse dingen rond Facebook. Gemeten uit `data/social/gedaan.jsonl`, `lessen.md` en git (21-12).

| Onderdeel | Hoe het draait | Wat het oplevert (gemeten) | Oordeel |
|---|---|---|---|
| `omnivaleur-facebook-reactiebot-verversen` (`docs/routines/facebook-reactiebot.md`) | Geplande taak, om de dag 09:30, leest Daniels eigen reacties en zoekt platformnieuws, herschrijft `docs/facebook-actueel.md` (37 commits in 45 dagen) | Voedt de reactiebot en de reageerronde met feiten ("platformfeiten alleen uit facebook-actueel.md"). Waarde: ja, maar om de dag is meer dan platformnieuws nodig heeft | **Houden, naar wekelijks** |
| Autonome Facebook-reacties (`docs/routines/facebook-reageren.md`) | Geen eigen geplande taak: draait binnen de LaunchAgent `com.omnivaleur.socialronde` (opdracht `data/social/ronde-prompt.txt`, `social-reageren.md`) | 57 Facebookregels sinds november, 36 zichtbaar bevestigd, 47 in december. Meting: 9 gemeten, 4 met antwoord. Score 1,8 tegen 4,0 gemiddeld (-2,2): `lessen.md` zegt zelf "doe dit minder". Instagram scoort 5,6, Vinted-vragen (cat V) 5,3 | **Houden, maar als lead-ingang gebruiken in plaats van meer reacties** |
| DAGPOST FACEBOOK (`docs/facebook-posts.md`, `facebook-lessenbank.md`, `facebook-groepsscan.md`) | Blok in de ronde schrijft 2 conceptposts per dag; Daniel plaatst zelf (298 regels, 11 wijzigingen in 30 dagen) | Niet gemeten of Daniel ze plaatst of wat ze opleveren | **Eerst meten voor je meer toevoegt** |
| ALTERNATIEF-VRAGEN (`social-reageren.md`) | Sinds 21-12, X en Indie Hackers; Facebook alleen concept voor Daniel | Nul gelogde `soort: alternatief` sinds start | Proef loopt tot 18-01-2027 |
| `trendkanaal-engagement` en affiliate-DM's | Eigen accounts, geen Facebook | n.v.t. | Los laten |

**Dubbel werk:** (1) `facebook-reactiebot-verversen` leest Daniels reactielogboek en de ronde schrijft dezelfde reacties naar
`gedaan.jsonl`: de verversroutine moet ze al overslaan (staat in `facebook-reageren.md` stap 6), dus de ene bron is
overbodig voor de andere. (2) Er zijn drie documenten over groepen (`groepen.json`, `facebook-groepsscan.md`,
`facebook-brein.md`) die elkaar overlappen.

**Aanbeveling samenvoegen:**
1. **Geen vijfde routine.** De lead-scan komt als extra regel in de bestaande Facebook-stap van de ronde. Die bezoekt de
   groepen toch al in Daniels Chrome: één bezoek per groep, drie uitkomsten (reageren, lead noteren, feiten verversen).
   Een lead is een regel in `data/social/gedaan.jsonl` met `soort: alternatief`, de groep en de posturl, plus een concept in
   Daniels stijl met de disclosure-zin. Daniel plaatst het zelf, zoals nu afgesproken voor Facebook.
2. **Facebook-reacties niet uitbreiden**, wel de groepen kiezen waar vragen staan: Vinted Tips&Tricks Promoties BE/NL
   (33 duizend leden, echte vragen; is sinds 16-11 gearchiveerd en niet meer reageerbaar volgens `groepen.json`, dus alleen lezen
   als de groep weer open gaat), Startende Ondernemers (44 duizend), I Sell On Vinted, The Reseller Community. De
   advertentieborden (Vinted NL & BE, Resellers Community, Vinted PRO) blijven overgeslagen.
3. **Verversroutine naar wekelijks** (maandag), met alleen platformnieuws en de laatste reacties. Bespaart de helft van de
   sessies zonder dat de ronde verouderde feiten krijgt. Aanpassen in de geplande taak én `docs/routines/schema.json`.
4. **Wegen na vier weken (18-01-2027):** als Facebook onder de gemiddelde score blijft en er nul leads uit komen, schrap de
   autonome Facebook-reacties en houd alleen lezen voor leads en feiten. Dagposten alleen houden als blijkt dat Daniel ze plaatst.

Niets hiervan is al aangepast: een wijziging aan geplande taken en aan Daniels Facebookgedrag vraagt zijn akkoord.
