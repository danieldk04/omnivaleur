# Trendrapport social video's (bijgewerkt met week 49)

7 video's, 12 plaatsingen, 1 weken. Score 1,0 = mediaan van het platform; hoger is beter.

## format

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| FEIT_MYTHE | 2.57 | 2.57 tot 2.57 | 1 | 1 | onzeker |
| STORYTIME | 1.49 | 1.49 tot 1.49 | 1 | 1 | onzeker |
| DAG_UIT_HET_LEVEN | 1.10 | 1.10 tot 1.10 | 1 | 1 | onzeker |
| VRAAG | 0.99 | 0.99 tot 0.99 | 1 | 1 | onzeker |
| SOM | 0.89 | 0.89 tot 0.89 | 1 | 1 | onzeker |
| TIP | 0.75 | 0.75 tot 0.75 | 1 | 1 | onzeker |
| MINI_DRAMA | 0.56 | 0.56 tot 0.56 | 1 | 1 | onzeker |

## hook_type

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| FEIT | 2.57 | 2.57 tot 2.57 | 1 | 1 | onzeker |
| ABSURD | 1.49 | 1.49 tot 1.49 | 1 | 1 | onzeker |
| GETAL | 0.89 | 0.89 tot 0.89 | 1 | 1 | onzeker |
| VRAAG | 0.87 | 0.75 tot 0.99 | 2 | 1 | onzeker |
| PIJN | 0.83 | 0.56 tot 1.10 | 2 | 1 | onzeker |

## cta

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| volgen | 1.83 | 1.10 tot 2.57 | 2 | 1 | onzeker |
| delen | 1.12 | 0.75 tot 1.49 | 2 | 1 | onzeker |
| merk | 0.99 | 0.99 tot 0.99 | 1 | 1 | onzeker |
| proef | 0.72 | 0.56 tot 0.89 | 2 | 1 | onzeker |

## pain

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| prijs | 1.60 | 1.00 tot 2.21 | 3 | 1 | onzeker |
| uren kwijt | 0.99 | 0.89 tot 1.10 | 2 | 1 | onzeker |
| overzicht | 0.99 | 0.99 tot 0.99 | 1 | 1 | onzeker |
| dubbel verkocht | 0.56 | 0.56 tot 0.56 | 1 | 1 | onzeker |

## promo

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| 0 | 1.60 | 1.00 tot 2.21 | 3 | 1 | onzeker |
| 1 | 1.04 | 0.99 tot 1.10 | 2 | 1 | onzeker |
| 2 | 0.72 | 0.56 tot 0.89 | 2 | 1 | onzeker |

## music

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| mixkit-529-acoustic | 1.66 | 0.75 tot 2.57 | 2 | 1 | onzeker |
| mixkit-135-lofi | 1.10 | 1.10 tot 1.10 | 1 | 1 | onzeker |
| mixkit-1140-funk | 1.02 | 0.56 tot 1.49 | 2 | 1 | onzeker |
| mixkit-480-chill | 0.94 | 0.89 tot 0.99 | 2 | 1 | onzeker |

## voice

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| elevenlabs-charlie-v3 | 1.19 | 0.91 tot 1.49 | 7 | 1 | onzeker |

## lengte_bak

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| <30s | 1.19 | 0.91 tot 1.49 | 7 | 1 | onzeker |

## Backtest

Nog te weinig data (0 voorspelde video's, nodig 12 en minstens 3 weken met 3 video's): het model kan zichzelf nog niet toetsen. Verdeel de video's gelijk over de niveaus.

## Advies voor week 50 (7 video's)

Winnaars alleen als de backtest hierboven klopt; anders alles testen.

- **test: alleen cta verandert**: format=FEIT_MYTHE, hook_type=FEIT, cta=merk, pain=prijs, promo=0, music=mixkit-529-acoustic, voice=elevenlabs-charlie-v3, lengte_bak=<30s
- **test: alleen promo verandert**: format=FEIT_MYTHE, hook_type=FEIT, cta=volgen, pain=prijs, promo=1, music=mixkit-529-acoustic, voice=elevenlabs-charlie-v3, lengte_bak=<30s
- **test: alleen format verandert**: format=SOM, hook_type=FEIT, cta=volgen, pain=prijs, promo=0, music=mixkit-529-acoustic, voice=elevenlabs-charlie-v3, lengte_bak=<30s
- **test: alleen pain verandert**: format=FEIT_MYTHE, hook_type=FEIT, cta=volgen, pain=overzicht, promo=0, music=mixkit-529-acoustic, voice=elevenlabs-charlie-v3, lengte_bak=<30s
- **test: alleen music verandert**: format=FEIT_MYTHE, hook_type=FEIT, cta=volgen, pain=prijs, promo=0, music=mixkit-135-lofi, voice=elevenlabs-charlie-v3, lengte_bak=<30s
- **test: alleen cta verandert**: format=FEIT_MYTHE, hook_type=FEIT, cta=merk, pain=prijs, promo=0, music=mixkit-529-acoustic, voice=elevenlabs-charlie-v3, lengte_bak=<30s
- **test: alleen promo verandert**: format=FEIT_MYTHE, hook_type=FEIT, cta=volgen, pain=prijs, promo=1, music=mixkit-529-acoustic, voice=elevenlabs-charlie-v3, lengte_bak=<30s
