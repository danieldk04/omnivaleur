# Trendrapport social video's (bijgewerkt met week 50)

8 video's, 11 plaatsingen, 2 weken. Score 1,0 = mediaan van het platform; hoger is beter.

## format

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| STORYTIME | 1.79 | 1.79 tot 1.79 | 1 | 1 | onzeker |
| MINI_DRAMA | 1.58 | 1.44 tot 1.73 | 2 | 2 | onzeker |
| FEIT_MYTHE | 1.01 | 1.01 tot 1.01 | 1 | 1 | onzeker |
| TIP | 0.99 | 0.99 tot 0.99 | 1 | 1 | onzeker |
| REEKS_HOOFDPERSOON | 0.97 | 0.97 tot 0.97 | 1 | 1 | onzeker |
| DAG_UIT_HET_LEVEN | 0.92 | 0.92 tot 0.92 | 1 | 1 | onzeker |
| SOM | 0.67 | 0.67 tot 0.67 | 1 | 1 | onzeker |

## hook_type

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| ABSURD | 1.79 | 1.79 tot 1.79 | 1 | 1 | onzeker |
| INZET | 1.58 | 1.44 tot 1.73 | 2 | 2 | onzeker |
| FEIT | 1.01 | 1.01 tot 1.01 | 1 | 1 | onzeker |
| VRAAG | 0.98 | 0.97 tot 0.99 | 2 | 2 | onzeker |
| PIJN | 0.92 | 0.92 tot 0.92 | 1 | 1 | onzeker |
| GETAL | 0.67 | 0.67 tot 0.67 | 1 | 1 | onzeker |

## cta

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| proef | 1.58 | 1.44 tot 1.73 | 2 | 2 | onzeker |
| delen | 1.38 | 0.92 tot 1.79 | 2 | 2 | onzeker |
| volgen | 1.00 | 0.99 tot 1.01 | 2 | 2 | onzeker |
| merk | 0.81 | 0.67 tot 0.97 | 2 | 2 | onzeker |

## pain

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| dubbel verkocht | 1.58 | 1.44 tot 1.73 | 2 | 2 | onzeker |
| prijs | 1.42 | 1.01 tot 1.79 | 2 | 2 | onzeker |
| fotos | 0.99 | 0.99 tot 0.99 | 1 | 1 | onzeker |
| overzicht | 0.97 | 0.97 tot 0.97 | 1 | 1 | onzeker |
| uren kwijt | 0.79 | 0.67 tot 0.92 | 2 | 2 | onzeker |

## promo

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| 2 | 1.58 | 1.44 tot 1.73 | 2 | 2 | onzeker |
| 0 | 1.39 | 0.99 tot 1.79 | 2 | 1 | onzeker |
| 1 | 0.89 | 0.80 tot 0.98 | 4 | 2 | betrouwbaar genoeg |

## music

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| mixkit-1140-funk | 1.58 | 1.44 tot 1.73 | 2 | 2 | onzeker |
| mixkit-135-lofi | 1.38 | 0.92 tot 1.79 | 2 | 2 | onzeker |
| mixkit-529-acoustic | 1.00 | 0.99 tot 1.01 | 2 | 2 | onzeker |
| mixkit-480-chill | 0.81 | 0.67 tot 0.97 | 2 | 2 | onzeker |

## voice

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| elevenlabs-josh-v3 | 1.19 | 1.02 tot 1.39 | 8 | 2 | betrouwbaar genoeg |

## lengte_bak

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| 30-45s | 1.38 | 1.21 tot 1.60 | 5 | 2 | betrouwbaar genoeg |
| 45s+ | 1.01 | 1.01 tot 1.01 | 1 | 1 | onzeker |
| <30s | 0.83 | 0.67 tot 0.99 | 2 | 1 | onzeker |

## stijl

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| 3d-reseller | 1.19 | 1.02 tot 1.39 | 8 | 2 | betrouwbaar genoeg |

## Backtest

Nog te weinig data (0 voorspelde video's, nodig 12 en minstens 3 weken met 3 video's): het model kan zichzelf nog niet toetsen. Verdeel de video's gelijk over de niveaus.

## Advies voor week 51 (4 video's)

Winnaars alleen als de backtest hierboven klopt; anders alles testen.

- **test: alleen cta verandert**: format=STORYTIME, hook_type=INZET, cta=volgen, pain=dubbel verkocht, promo=2, music=mixkit-1140-funk, voice=elevenlabs-josh-v3, lengte_bak=30-45s, stijl=3d-reseller
- **test: alleen hook_type verandert**: format=STORYTIME, hook_type=ABSURD, cta=delen, pain=dubbel verkocht, promo=2, music=mixkit-1140-funk, voice=elevenlabs-josh-v3, lengte_bak=30-45s, stijl=3d-reseller
- **test: alleen format verandert**: format=FEIT_MYTHE, hook_type=INZET, cta=delen, pain=dubbel verkocht, promo=2, music=mixkit-1140-funk, voice=elevenlabs-josh-v3, lengte_bak=30-45s, stijl=3d-reseller
- **test: alleen pain verandert**: format=STORYTIME, hook_type=INZET, cta=delen, pain=fotos, promo=2, music=mixkit-1140-funk, voice=elevenlabs-josh-v3, lengte_bak=30-45s, stijl=3d-reseller
