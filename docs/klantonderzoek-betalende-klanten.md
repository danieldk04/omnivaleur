# Klantonderzoek: waarom hebben de betalende klanten Omnivaleur nodig?

Opgesteld 14-12-2026 (Claude, vraag Daniel). Geen namen of adressen in dit bestand: je kunt het zo in ChatGPT plakken.
Bron: wat eerdere sessies al maten (team-notes 12 t/m 14-12 en 03/04-12). Een verse meting per klant doet `scripts/klantonderzoek.py`
(zie onderaan); die kon ik hier niet draaien, want de cloudsessie heeft geen Supabase- of Stripe-sleutel.

## 1. Wat hard gemeten is

| Feit | Cijfer | Bron |
|---|---|---|
| Actieve abonnementen | 15 (19,99), 2 zeggen op per einde periode; 18 betaalden ooit | Stripe, 14-12 |
| Maandomzet excl. btw | 260 nu | idem |
| Betalers per omvang van de voorraad | 100+ artikelen ingelezen: ongeveer de helft betaalt. Onder 100: 1 van 81 | meting 14-12 |
| Verdeling van de 13 doorlopende klanten op actieve artikelen | 5 Pro (95 tot 216), 4 Plus (632 tot 1.309), 4 Ultra (2.919 tot 5.733) | 14-12 |
| Hoe ze binnenkwamen | 14 van 15 betalers zonder verwijslink | 14-12 |
| Trechter 30 dagen (n=20) | aangemeld 20, bevestigd 19, extensie 12, artikel 11, geplaatst 9, betalend 2 | 13-12 |
| Tijd tot eerste plaatsing | mediaan 3,4 uur | 13-12 |
| Verkocht via Omnivaleur-klanten | 2.360 artikelen, 24 verkopers, 3 verkopers = 65%, 46% via Shopify | 12-12 |
| Wat een aanmelding oplevert | Google organisch 23 van 32 sign-ups; overstappagina's 43 bezoeken en 4 aanmeldingen, gidsen 201 bezoeken en 0 | GA4, 12-12 |
| Verwijzingen | 62 klantcodes, 1 betalende vriend; 14 creatorcodes, 0 betalend | 14-12 |

## 2. Het patroon dat eruit springt (hypothese, n is klein)

**De betalers zijn geen hobbyverkopers met een paar spullen, maar verkopers met een grote voorraad die op meerdere kanalen staat.**
Wie weinig artikelen heeft betaalt vrijwel nooit; wie een winkel inleest betaalt in de helft van de gevallen. Vier accounts hebben
duizenden artikelen. Dat past bij een product dat vooral *handwerk wegneemt dat met volume groeit*, niet bij een product dat
iets nieuws mogelijk maakt.

De klachten en vragen die klanten via mail en WhatsApp stellen (team-notes) zeggen welk handwerk dat is:

1. **Overal weg als het verkocht is.** Dubbel verkocht worden is de grootste angst; "verwijderen haalt niets van Vinted" en
   "verkocht op Shopify maar nog live op Marktplaats" zijn terugkerende meldingen.
2. **Marktplaats-advertenties vers houden** (verlengen na 27 dagen, herplaatsen), en dat zonder dat er een duplicaat of een
   verloren prijs ontstaat.
3. **Een voorraad in één keer binnenhalen** (import uit eigen webshop of kanaal) in plaats van opnieuw typen.
4. **Per kanaal de verplichte velden goed krijgen** (rubriek, staat, maat, pakketgrootte, "advertentievorm"). Hier zit het meeste
   foutwerk: de meeste klantmeldingen zijn een geweigerd veld op één kanaal.
5. **Eigen prijs of verzendkosten per kanaal** (vaste 3,95 op 2dehands, pakjes apart, eigen prijs op Marktplaats).

Verkopersprofiel: antiek en brocante, mineralen en sieraden, boeken, speelgoed, kleding (Vinted), muziek-accessoires, een
Revaleur-eigen kanaal. Dus *niche met veel unieke stuks*, waar elk stuk apart geplaatst moet worden (geen vaste SKU's zoals een
gewone webshop).

## 3. Wat dit niet bewijst

- n is 15 betalers. Elk percentage is richting, geen bewijs.
- "Verband tussen voorraadgrootte en betalen" is geen oorzaak: grote verkopers zijn misschien gewoon vaker serieus ondernemer.
- De redenen hierboven komen uit wat klanten *meldden als er iets misging*. Wat ze waardevol vinden terwijl alles gewoon werkt,
  staat nergens: tevreden klanten mailen niet. Dat is precies het gat dat gesprekken moeten vullen.
- Er is geen enkel antwoord op de vraag "wat deed je daarvoor?" (spreadsheet, losse tools, een concurrent, handwerk?).

## 4. Wat ik zou meten voor je het gesprek in gaat

`python3.13 scripts/klantonderzoek.py --csv` (alleen lezen, pseudoniemen K01 enz., geen e-mailadressen) geeft per betalende klant:
plan en status, weken klant, dagen tot eerste artikel, via verwijslink, aantal artikelen, categorieën en merken, mediane prijs,
of de inkoopprijs is ingevuld, import, op welke kanalen live, verkocht (aantal, omzet, kanaal), opdrachten van de laatste 30
dagen met foutpercentage, extensie laatst gezien, laatste login. Daaronder staan patronen: concentratie, slapers, wie op drie of
meer kanalen staat, wie marge bijhoudt.

Wat je er direct uit haalt: **wie gebruikt het dagelijks** (betalen om te gebruiken) en **wie niet** (betalen uit gewoonte, risico
op opzeggen); en of de klanten die het meest gebruiken ook de klanten zijn met de meeste foutmeldingen (kritisch maar loyaal).
Met `--met-namen` krijg je de lijst voor je eigen opvolging; die niet in ChatGPT plakken.

## 5. Gesprekken: wat ik zou vragen (15 tot 20 minuten, per mail of bel)

Eerst de vijftien in drie groepen: de vier grote accounts, de Plus-groep, de Pro-groep. Plus de twee opzeggers (de waardevolste groep).

1. "Hoe deed je dit voor je Omnivaleur had? Loop me door een gewone dag met nieuwe spullen." (de oude oplossing)
2. "Wat was de aanleiding dat je ging zoeken?" (het moment waarop het pijn deed)
3. "Wat zou je missen als het morgen weg was? En wat zou je dan doen?" (echte waarde en alternatief)
4. "Hoeveel uur per week kost het je nog, en waarmee?" (resterend handwerk)
5. "Wat is het laatste dat misging, en wat deed je toen?" (vertrouwen)
6. "Hoe kwam je bij ons uit, en wie raadde je het aan, of had je het zelf gezocht?" (kanaal)
7. Opzeggers: "Wat had er moeten gebeuren om te blijven?"

Niet vragen: "Zou je X willen?" of "Wat zou je betalen?" (hypothetisch, onbruikbaar). Vraag naar het laatste concrete geval.

## 6. Voor je ChatGPT-onderzoek

Plak sectie 1 en 2 plus de uitvoer van het script zonder namen, en vraag nadrukkelijk om: (a) segmenten op *gedrag*, niet op
branche, (b) per segment de taak die ze Omnivaleur inhuren (jobs-to-be-done), (c) welke aanname uit sectie 2 het meest
onzeker is en welke vraag die oplost, en (d) niet om nieuwe functies. Het doel is begrip, niet een verlanglijst.

## 7. Eerste meting per klant (14-12-2026 21:40, scripts/klantonderzoek.py, n=15, pseudoniemen op volgorde van voorraad)

Gemeten door Daniel op zijn Mac. Plafond: het script leest maximaal 5.000 rijen per tabel, dus K01 (artikelen en opdrachten), K06 en K02 (opdrachten) zijn ondergrenzen.

- **Importeren is de eerste handeling:** 14 van 15 importeerden 20+ artikelen; mediaan 0 dagen tot het eerste artikel. Ze komen met een bestaande voorraad.
- **Meerdere kanalen is de norm:** 12 van 15 staan op 3+ kanalen (Marktplaats 14, 2dehands 11, Vinted 10, Shopify 5).
- **Goedkope unieke stukken:** bij 10 van 15 is de mediane prijs 25 euro of lager. Handmatig plaatsen loont daar niet.
- **Verwijderen ongeveer gelijk aan plaatsen** bij K03, K05, K06, K07, K10, K11, K13 (bijv. 1.406 plaatsingen, 1.427 verwijderingen): dat is verversen/herplaatsen, geen verkoop. Het herplaatsen is de zwaarste dagelijkse handeling.
- **Verkoop is geconcentreerd:** K03, K04, K05 en K06 hebben 87% van de gemeten verkoopomzet (€ 86,8k van € 99,4k, alle tijd). Webshop-klanten (K02, K03, K04, K06, K08) verkopen 72 tot 100% op Shopify; Vinted-klanten (K10, K13, K14) 67 tot 100% op Vinted.
- **Twee grote accounts zonder zichtbare verkoop:** K01 (5.000+ artikelen) 0 verkocht, K02 (4.429) 17 verkocht. Beide worden per 1-1 het duurste plan. Meetfout of echt weinig verkoop is niet uitgezocht.
- **Foutpercentage zit bij nieuwe klanten:** K08 13%, K09 14%, K12 11%, K15 10%, K11 8% tegen 0 tot 6% bij de rest. Onboarding-wrijving, hypothese.
- **Slapers (extensie stil, betalend):** K14 (76 dagen, versie 1.0.355, 0 opdrachten), K03 (12 dagen, 24k omzet), K15 (10 dagen, 0 verkocht).
- **Inkoopprijs ingevuld:** alleen K10 en K14 (beide Vinted-kleding). De rest gebruikt het niet als margetool.
- Via verwijslink: 1 van 15.
