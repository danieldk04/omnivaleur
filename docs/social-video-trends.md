# Trendrapport social video's (bijgewerkt met week 49)

4 video's, 5 plaatsingen, 1 weken. Score 1,0 = mediaan van het platform; hoger is beter.

## format

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| MINI_DRAMA | 1.73 | 1.73 tot 1.73 | 1 | 1 | onzeker |
| FEIT_MYTHE | 1.01 | 1.01 tot 1.01 | 1 | 1 | onzeker |
| REEKS_HOOFDPERSOON | 0.97 | 0.97 tot 0.97 | 1 | 1 | onzeker |
| DAG_UIT_HET_LEVEN | 0.92 | 0.92 tot 0.92 | 1 | 1 | onzeker |

## hook_type

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| INZET | 1.73 | 1.73 tot 1.73 | 1 | 1 | onzeker |
| FEIT | 1.01 | 1.01 tot 1.01 | 1 | 1 | onzeker |
| VRAAG | 0.97 | 0.97 tot 0.97 | 1 | 1 | onzeker |
| PIJN | 0.92 | 0.92 tot 0.92 | 1 | 1 | onzeker |

## cta

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| proef | 1.73 | 1.73 tot 1.73 | 1 | 1 | onzeker |
| volgen | 1.01 | 1.01 tot 1.01 | 1 | 1 | onzeker |
| merk | 0.97 | 0.97 tot 0.97 | 1 | 1 | onzeker |
| delen | 0.92 | 0.92 tot 0.92 | 1 | 1 | onzeker |

## pain

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| dubbel verkocht | 1.73 | 1.73 tot 1.73 | 1 | 1 | onzeker |
| prijs | 1.01 | 1.01 tot 1.01 | 1 | 1 | onzeker |
| overzicht | 0.97 | 0.97 tot 0.97 | 1 | 1 | onzeker |
| uren kwijt | 0.92 | 0.92 tot 0.92 | 1 | 1 | onzeker |

## promo

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| 2 | 1.73 | 1.73 tot 1.73 | 1 | 1 | onzeker |
| 1 | 0.97 | 0.94 tot 1.00 | 3 | 1 | onzeker |

## music

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| mixkit-1140-funk | 1.73 | 1.73 tot 1.73 | 1 | 1 | onzeker |
| mixkit-529-acoustic | 1.01 | 1.01 tot 1.01 | 1 | 1 | onzeker |
| mixkit-480-chill | 0.97 | 0.97 tot 0.97 | 1 | 1 | onzeker |
| mixkit-135-lofi | 0.92 | 0.92 tot 0.92 | 1 | 1 | onzeker |

## voice

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| elevenlabs-josh-v3 | 1.16 | 0.97 tot 1.36 | 4 | 1 | onzeker |

## lengte_bak

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| 30-45s | 1.21 | 0.94 tot 1.48 | 3 | 1 | onzeker |
| 45s+ | 1.01 | 1.01 tot 1.01 | 1 | 1 | onzeker |

## Backtest

Nog te weinig data (0 voorspelde video's, nodig 12 en minstens 3 weken met 3 video's): het model kan zichzelf nog niet toetsen. Verdeel de video's gelijk over de niveaus.

## Advies voor week 50 (4 video's)

Winnaars alleen als de backtest hierboven klopt; anders alles testen.

- **test: alleen cta verandert**: format=MINI_DRAMA, hook_type=INZET, cta=delen, pain=prijs, promo=2, music=mixkit-1140-funk, voice=elevenlabs-josh-v3, lengte_bak=30-45s
- **test: alleen hook_type verandert**: format=MINI_DRAMA, hook_type=FEIT, cta=proef, pain=prijs, promo=2, music=mixkit-1140-funk, voice=elevenlabs-josh-v3, lengte_bak=30-45s
- **test: alleen format verandert**: format=DAG_UIT_HET_LEVEN, hook_type=INZET, cta=proef, pain=prijs, promo=2, music=mixkit-1140-funk, voice=elevenlabs-josh-v3, lengte_bak=30-45s
- **test: alleen pain verandert**: format=MINI_DRAMA, hook_type=INZET, cta=proef, pain=overzicht, promo=2, music=mixkit-1140-funk, voice=elevenlabs-josh-v3, lengte_bak=30-45s
