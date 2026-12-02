# Videoformats en hooks (catalogus)

Bijgehouden door de wekelijkse routine `docs/routines/social-videos.md`. Doel (Daniel, 12-11-2026): grote variatie, leren van de echte cijfers op Instagram, TikTok, YouTube en Facebook, en over tijd vanzelf bij de best werkende formats uitkomen. Nooit iets wat als "weer een AI-video" voelt.

## Formats (elke week minstens drie verschillende, nooit twee keer hetzelfde twee weken achter elkaar zonder reden)
| Code | Format | Wat het is | Gebouwd? |
|---|---|---|---|
| STORY | Storytime | Mens met inzet, keerpunt en einde dat telt (vA) | ja |
| DEMO | Demo eerst | Resultaat in beeld in seconde 1, echt dashboard, één functie, duidelijke oproep (vB) | ja |
| SKIT | Komedie met personage | Een ding met een gezicht of een absurde situatie rond een echte pijn (vC, rechtszaal, kookshow, ruimte) | ja |
| ANALOGIE | Vergelijking | "Crosslisten is als ..." één beeld, één vergelijking, geen poppetje nodig | nee |
| UITLEG | Uitleg in drie stappen | Eén vraag ("Waarom verkoop je dubbel?"), antwoord in drie korte beelden | nee |
| DIRECT | Directe aanspreking | Eén stem, "jij", één harde belofte of waarschuwing, snel tempo | nee |
| MYTHE | Mythe of fout | "Stop met X" of "Dit kost je geld": herkenbare fout, correctie, oplossing | nee |
| POV | Ik als jij | "POV: je bent een hoodie / je koper / je buurman die twee keer kocht" | gedeeltelijk |
| LIJST | Lijst of ranglijst | "3 dingen die elke reseller fout doet", elk één beeld | nee |
| VOORNA | Voor en na | Zelfde avond met en zonder de tool, split of snelle wissel | nee |
| ECHT | Echt gezicht of stem | Daniels eigen stem of een echt iemand (telefoonbeeld of opname), nooit gegenereerd | nee, vraagt Daniel |

## Hooktypes (de eerste 1 tot 2 seconden)
RESULTAAT (laat het eindresultaat zien), INZET (iets staat op het spel), VRAAG (een herkenbare vraag), BEWERING (stellig, een beetje fout), PIJN (de ergernis in de woorden van de kijker), ABSURD (iets wat niet kan), GETAL (concreet cijfer). Noteer per video het hooktype; de cijfers wijzen uit welke werkt.

## Hoe de routine kiest
`python3 scripts/video/format_scores.py` leest `docs/social-video-metingen.csv`, normaliseert per platform (een Facebook-weergave is iets anders dan een TikTok-weergave), weegt aanmeldingen en betalende klanten het zwaarst, dan bewaard en gedeeld, dan kijkduur en percentage bekeken, dan weergaven. Het advies: ongeveer 60% van de nieuwe video's uit de best scorende formats en hooks (alleen met minstens 3 geplaatste video's, anders staat er "onzeker"), 40% proberen: het format met de minste data, plus één mutatie van de winnaar (andere hook, andere stem, andere lengte). Zo komt de routine vanzelf bij de beste opties uit, en blijft hij verrassen.

## Menselijkheidspoort (voor elke video, zie de routine)
1. `python3 scripts/video/slop_check.py <script.json>` moet groen zijn (geen reclamewoorden, geen drie-delige opsommingen in vast ritme, geen uitroeptekens, geen gedachtestreepjes).
2. Stem: `intonatie.py` toonspreiding minstens 4,5 halve tonen en wisselende pauzes; liever Daniels eigen stem als hij die inspreekt.
3. Beeld: handheld wiebel aan, filmkorrel, minstens één hard cut, geen perfecte symmetrie, dikke duidelijke bijschriften, echt dashboard met echte cijfers van Daniel.
4. Eerlijk over wat er niet te beoordelen is: ik kan niet horen. Daniel luistert als eerste.

## Muziek en trends
Muziekstijl per video kiezen bij de setting (zie routine, 'Muziek'). Trends van nu worden elke week gezocht (stap 2b) en als hooktype, geluid of vorm gebruikt als ze bij een echte pijn passen; het gebruikte trendgeluid staat per video in het .txt-bestand.

## Sinds 02-12-2026: één stijl, dus de variatie zit in de inhoud (3D-reseller-wereld, zie `docs/video-3d-pijplijn.md`)
Kolomwaarden in `docs/social-video-metingen.csv` voor de nieuwe video's, zodat `scripts/video/trend_scores.py` er een langetermijntrend en backtest op kan draaien:
- `format` (verhaalvorm): MINI_DRAMA (inzet, keerpunt, twist), FEIT_MYTHE, DAG_UIT_HET_LEVEN, REEKS_HOOFDPERSOON; nieuwe vormen mogen, geef ze een vaste code.
- `hook_type`: INZET, FEIT, PIJN, VRAAG, RESULTAAT, ABSURD, GETAL.
- `cta`: proef (omnivaleur.com, 7 dagen gratis), volgen, delen, merk (alleen "List once. Sell everywhere."), reageren.
- `pain`: dubbel (dubbel verkocht), uren (uren kwijt aan plaatsen), overzicht (stock kwijt), prijs (te laag of te hoog geprijsd); later: verzenden, retouren, tijd tot verkoop.
- `stijl`: `3d-reseller` voor alles in deze wereld; oudere rijen (poppenspel, Flow, 3D A/B/C) houden hun eigen waarde zodat ze niet door elkaar lopen.
- `promo`: 0 puur waarde (geen woord over Omnivaleur), 1 zacht (Omnivaleur even in beeld), 2 direct (proef-CTA). `music`: lofi, funk, acoustic, jazz, tense, bounce (zie `scripts/video/reseller3d/music3d.py`).

### Ideeënbank resellertips en storytime (promo 0, in dezelfde stijl; controleer elke tip voor je hem als feit brengt)
Tips: foto's in daglicht tegen een neutrale achtergrond; elk gebrek eerlijk fotograferen (minder retouren en ruzie); maat, merk en kleur in de titel; een prijs een beetje boven je ondergrens zetten zodat er ruimte is om te onderhandelen; kijk naar verkochte, niet gevraagde prijzen; bundels voor kleine items; seizoensinkoop (jassen in de zomer kopen); binnen een dag verzenden; een verkoop altijd op alle kanalen weghalen voordat je pakt; wat na een maand niet verkoopt eerst herfotograferen, dan de prijs verlagen.
Storytime (herkenbaar, zonder product): de koper die om 3 uur 's nachts schrijft; de "is dit nog beschikbaar?" die nooit koopt; het pakket dat een week onderweg was; de vondst van 2 euro die 60 opleverde (alleen met een eerlijke, als voorbeeld herkenbare som); het kledingrek dat te vol werd; de eerste negatieve review.
