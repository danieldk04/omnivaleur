# Trendrapport social video's (bijgewerkt met week 49)

3 video's, 3 plaatsingen, 1 weken. Score 1,0 = mediaan van het platform; hoger is beter.

## format

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| STORYTIME | 1.06 | 1.06 tot 1.06 | 1 | 1 | onzeker |
| TIP | 1.00 | 1.00 tot 1.00 | 1 | 1 | onzeker |
| DAG_UIT_HET_LEVEN | 0.94 | 0.94 tot 0.94 | 1 | 1 | onzeker |

## hook_type

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| ABSURD | 1.06 | 1.06 tot 1.06 | 1 | 1 | onzeker |
| VRAAG | 1.00 | 1.00 tot 1.00 | 1 | 1 | onzeker |
| PIJN | 0.94 | 0.94 tot 0.94 | 1 | 1 | onzeker |

## cta

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| delen | 1.03 | 1.00 tot 1.06 | 2 | 1 | onzeker |
| volgen | 0.94 | 0.94 tot 0.94 | 1 | 1 | onzeker |

## pain

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| prijs | 1.03 | 1.00 tot 1.06 | 2 | 1 | onzeker |
| uren kwijt | 0.94 | 0.94 tot 0.94 | 1 | 1 | onzeker |

## promo

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| 0 | 1.03 | 1.00 tot 1.06 | 2 | 1 | onzeker |
| 1 | 0.94 | 0.94 tot 0.94 | 1 | 1 | onzeker |

## music

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| mixkit-1140-funk | 1.06 | 1.06 tot 1.06 | 1 | 1 | onzeker |
| mixkit-529-acoustic | 1.00 | 1.00 tot 1.00 | 1 | 1 | onzeker |
| mixkit-135-lofi | 0.94 | 0.94 tot 0.94 | 1 | 1 | onzeker |

## voice

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| elevenlabs-charlie-v3 | 1.00 | 0.96 tot 1.04 | 3 | 1 | onzeker |

## lengte_bak

| niveau | score | 80%-interval | video's | weken | oordeel |
|---|---|---|---|---|---|
| <30s | 1.00 | 0.96 tot 1.04 | 3 | 1 | onzeker |

## Backtest

Nog te weinig data (0 voorspelde video's, nodig 12 en minstens 3 weken met 3 video's): het model kan zichzelf nog niet toetsen. Verdeel de video's gelijk over de niveaus.

## Advies voor week 50 (4 video's)

Winnaars alleen als de backtest hierboven klopt; anders alles testen.

- **test: alleen cta verandert**: format=DAG_UIT_HET_LEVEN, hook_type=VRAAG, cta=volgen, pain=prijs, promo=0, music=mixkit-135-lofi, voice=elevenlabs-charlie-v3, lengte_bak=<30s
- **test: alleen promo verandert**: format=DAG_UIT_HET_LEVEN, hook_type=VRAAG, cta=delen, pain=prijs, promo=1, music=mixkit-135-lofi, voice=elevenlabs-charlie-v3, lengte_bak=<30s
- **test: alleen hook_type verandert**: format=DAG_UIT_HET_LEVEN, hook_type=PIJN, cta=delen, pain=prijs, promo=0, music=mixkit-135-lofi, voice=elevenlabs-charlie-v3, lengte_bak=<30s
- **test: alleen format verandert**: format=TIP, hook_type=VRAAG, cta=delen, pain=prijs, promo=0, music=mixkit-135-lofi, voice=elevenlabs-charlie-v3, lengte_bak=<30s
