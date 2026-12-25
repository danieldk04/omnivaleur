# Social: diagnose en 30-dagenplan (03-12-2026, opdracht Daniel)

Vraag van Daniel: waarom krijgen TikTok en YouTube 0 weergaven en Instagram weinig, is het een
shadowban, moet er een nieuw account komen, en hoe ziet een bewezen 30-dagenplan eruit.
Regel: alleen wat aantoonbaar werkte of gemeten is, geen eigen aannames. Waar het bewijs dun
is, staat dat erbij.

## 1. Wat onze eigen cijfers laten zien (Schedchie, gemeten 03-12)

| Kanaal | Periode | Weergaven per video | Hoe geplaatst |
|---|---|---|---|
| YouTube @Omnivaleur | 05-09 t/m 03-10 (21 Shorts) | 113 tot 1.357, meestal ~1.000 | niet via Schedchie |
| YouTube @Omnivaleur | 03-11 t/m 03-12 (8 Shorts) | 0 of 1 | via Schedchie (API) |
| TikTok @omnivaleur | 05-09 t/m 03-12 (23 video's) | 0 tot 3 | altijd via API (`tt4d_open_api`) |
| TikTok @danieldevs4 (NL) | 26-11 t/m 27-11 (3) | 0 | via Schedchie (API) |
| Instagram @omnivaleur | 28 reels | 0 tot 7 likes; bereik niet zichtbaar | via API |

- YouTube was dus niet altijd dood: in september haalde bijna elke Short rond de 1.000
  weergaven (13.114 uit de Shorts-feed, 3.340 uit zoeken). De val naar 0 valt samen met
  (a) een maand zonder posts (10-10 tot 03-11) en (b) de overstap naar plaatsen via Schedchie,
  (c) langere video's (nu 29 tot 43 s, toen 9 tot 26 s) en (d) de nieuwe 3D/AI-stijl.
  Welke van de vier het is, weten we niet: ze veranderden tegelijk.
- TikTok heeft op beide accounts nog nooit verspreiding gekregen, ook niet met de oude stijl.
  De enige gemeenschappelijke factor is plaatsen via de API. Er is nooit één video met de hand
  in de app geplaatst, dus de vergelijking ontbreekt.
- De video's staan echt openbaar (oEmbed van YouTube en TikTok geeft ze terug).
- Instellingen die meespelen (uit de Schedchie-posts):
  - YouTube-post van 03-12 ("Sam's Sunday") ging uit met **Made for kids = aan**. Dat zet
    reacties, meldingen en "opslaan" uit (YouTube-helppagina). Andere posts staan op uit.
  - Instagram-posts wisselen het AI-label (`is_ai_generated`) aan en uit; TikTok `is_aigc` staat
    altijd uit terwijl de stem en beelden AI zijn.
  - Instagram mist de rechten om bereik te meten (`instagram_business_manage_insights`):
    opnieuw koppelen in Schedchie.
  - Trial reels werken pas vanaf 1.000 volgers (Schedchie-melding 03-11).
  - Facebook staat stil op een identiteitscontrole sinds 03-11.

## 2. Wat de bronnen zeggen (en hoe sterk dat is)

Sterk (platform zelf of grote dataset):
- **Buffer, 11,4 mln TikTok-posts:** vaker posten verhoogt het gemiddelde per post (2-5 per
  week +17%, 11+ per week +34% t.o.v. 1 per week). De mediaan blijft rond 500; de winst zit
  in de uitschieters (90e percentiel 3.722 naar 14.401). Vaker posten = meer loten, niet een
  hogere basis. [Buffer](https://buffer.com/resources/how-often-should-you-post-on-tiktok/)
- **Instagram (Mosseri):** de drie sterkste signalen zijn kijktijd, likes per bereik en
  verzendingen per bereik; verzendingen wegen het zwaarst voor mensen die je niet volgen.
  [Social Media Today](https://www.socialmediatoday.com/news/instagram-chief-post-share-rates-key-driver-reach/716540/),
  [Buffer](https://buffer.com/resources//instagram-algorithms/)
- **Instagram originaliteit:** accounts die vooral andermans content plaatsen worden niet meer
  aanbevolen; bij (bijna) gelijke video's wordt alleen het origineel aanbevolen.
  [PetaPixel](https://petapixel.com/2026/04/30/new-instagram-policies-target-reposted-content/)
- **YouTube, juli 2026:** "inauthentic content" raakt massaal geproduceerde, sjabloonmatige
  video's zonder menselijke inbreng; AI op zich wordt volgens de berichtgeving niet bestraft.
  [TechCrunch](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/)
- **TikTok AI-label:** TikTok plakt zelf een AI-label op basis van C2PA-metadata; er is geen
  bron die zegt dat dat de For You-verspreiding verlaagt. Kijkers kunnen wel minder AI kiezen.
  [TikTok newsroom](https://newsroom.tiktok.com/more-ways-to-spot-shape-and-understand-ai-content?lang=en)

Zwak (blogs, verkopers, anekdotes):
- "0 weergaven" op TikTok heet officieel "ineligible for the For You feed" en is te zien in
  de app: Instellingen > Account > Accountstatus. Advies overal: eerst daar kijken, niet
  verwijderen en opnieuw plaatsen. [Shopify](https://www.shopify.com/blog/tiktok-shadow-ban),
  [Sotrender](https://www.sotrender.com/blog/2025/10/why-does-my-tiktok-have-0-views/)
- Dat API-posts minder bereik krijgen dan posts uit de app: **niet bewezen**. Alleen
  verkopersblogs (TokPortal) die native posten verkopen; zij raden zelf een A/B-test aan.
  [TokPortal](https://www.tokportal.com/vs/tiktok-scheduler-vs-native-posting-reach)
- Nieuw account of oude houden: geen vergelijkende data. Wel overal: alleen nieuw beginnen bij
  een zichtbare overtreding in Accountstatus; een nieuw account op dezelfde telefoon kan de
  beperking erven (forum, niet bewezen).
- Succesverhalen van SaaS-merken met geanimeerde video's: **niet gevonden met harde cijfers**.
  Wat er is, komt van verkopers (GenViral, Renderfire) zonder controleerbare data. Het enige
  open verslag (Vocal.email): 20k weergaven, ~50 aanmeldingen, niemand bleef.
  Duolingo is het bekendste mascotte-merk, maar dat duurde jaren en hing aan een viral moment.
- UGC/creators voor apps: TikToks eigen casestudy's (Bliq, OneState) tonen 13 tot 27% lagere
  kosten per installatie met creatorvideo's t.o.v. merkvideo's (betaald, niet organisch).
  [TikTok Bliq](https://ads.tiktok.com/business/en/inspiration/bliq-app-case-study)

**Eerlijke conclusie:** er bestaat geen bewezen 30-dagenrecept voor "geanimeerd merkaccount
naar tonnen views". Bewezen is alleen: (1) eerst technische blokkades wegnemen, (2) volume
verhoogt de kans op uitschieters, (3) kijktijd en doorsturen bepalen bereik, (4) originele
content, (5) creators converteren beter dan merkvideo's. Het plan hieronder is daarom een
reeks metingen, niet een belofte.

## 3. Het plan (4 december 2026 t/m 2 januari 2027)

Per week verandert er één ding. Elke ochtend 09:00 krijgt Daniel een Telegram-bericht
(routine `docs/routines/social-dagbericht.md`): cijfers van gisteren, de video van vandaag, zijn ene taak.

### Week 1 (4-10 dec): met de hand of via Schedchie?
- Gedaan 03-12: TikTok Accountstatus toont geen overtreding; Made for kids uit op kPePRgw0H6Q;
  Instagram opnieuw gekoppeld (bereik nu meetbaar).
- 04-12 16:00 "double" (hoodie): TikTok en YouTube MET DE HAND door Daniel; overige kanalen via Schedchie.
- 05-12 16:00 "price" (five euro): alles via Schedchie, ook TikTok en YouTube (post 6b112905).
- 06-12 en 07-12: geen video (de dinsdagroutine maakt pas op 08-12 nieuwe).
- **Uitslag 07-12** (dagbericht): weergaven na 48 uur op TikTok en YouTube, double tegenover price.
  Meer dan 50 met de hand en rond 0 via Schedchie: het plaatsen is de oorzaak.
- 09-15 dec (eerste reeks van 7): afwisselend met de hand en via Schedchie (4 tegen 3), twee
  video's van 15-20 s naast de rest van 25-40 s. Na deze week is de uitslag op meer dan één video gebaseerd.

- Les uit de NL-lijn (03-12): op het NL-YouTube-kanaal haalden drie Schedchie-posts 405 tot 1.439 weergaven. Plaatsen via
  Schedchie werkt op YouTube dus wel; bij de Engelse YouTube is het eerder het kanaal zelf (Made for kids stond aan). TikTok staat
  bij beide lijnen op 0 via Schedchie: daar blijft het plaatsen de hoofdverdachte.

### Beslisboom na week 2
- Met de hand werkt, Schedchie niet: TikTok en YouTube voortaan altijd met de hand (dagbericht levert video en tekst, ~2 min per dag).
- Beide rond 0: niet het plaatsen; volgende test is lengte en opening (kort tegenover lang, andere eerste 1,5 s).
  Blijft TikTok daarna nog op 0: nieuw TikTok-account, eerste week 1 post per dag met de hand.
- Kort wint duidelijk: alle video's 15-25 s.

### Week 3 (16-22 dec): opening en ritme
- 1 video per dag (Buffer: 11+ per week geeft de meeste uitschieters). Test de eerste 1,5 seconde:
  twee soorten opening, verder gelijk. Op Instagram is het knelpunt nu kijktijd (10-13 s op 30-34 s) en 0 keer gedeeld.

### Week 4 (23-29 dec): zonder reclame tegenover met reclame
- Helft promo 0 (tip of verhaal, geen Omnivaleur), helft promo 2. Meten: volgers erbij tegenover aanmeldingen via /tt, /yt, /ig.

### 30 dec - 2 jan: rapport en creators
- Rapport aan Daniel: weergaven, kijktijd, bezoekers en aanmeldingen per kanaal; welke twee platforms blijven.
- 3 tot 5 resellers benaderen via het partnerprogramma (/affiliate) om zelf te filmen (creatorvideo's zijn de enige
  route met casestudy's die conversie laten zien).

### Logboek (uitslagen, door de dagroutine bijgehouden)
| Datum | Test | Uitslag |
|---|---|---|
| 07-12 | Week 1: met de hand tegenover Schedchie (hoodie / vijf euro) | TikTok 0 / 0 weergaven: ook met de hand niets. YouTube 1.238 / 849: beide manieren werken. Instagram 293 / 147 (beide via Schedchie). Oordeel: plaatsen via Schedchie verklaart de 0 op TikTok niet; 1 video per kant, de reeks van 09-15 dec moet dit bevestigen. |

## 4. Wat Claude overneemt
Video's maken (dinsdagroutine), ondertitels, beschrijvingen en hashtags, inplannen of als
concept klaarzetten, dagelijks meten via Schedchie, wekelijkse analyse in
`docs/social-video-leerlog.md`. Wat alleen Daniel kan: Accountstatus bekijken, in de app op
plaatsen drukken (als de test uitwijst dat dat moet), YouTube Studio-instellingen, Facebook-
identiteit.


## 5. De Nederlandse lijn (Danieldevs, Instagram, TikTok, YouTube), sinds 03-12-2026
Zelfde plan, zelfde ritme: 7 video's per week (donderdagroutine `docs/routines/social-videos-nl.md`), Claude plant zelf in, Daniel krijgt
zijn NL-taak in hetzelfde dagbericht van 09:00. Plaatstijd 18:00. Begin: de reeks van donderdag 03-12 (vrijdag 4 t/m donderdag 10 dec; de geplande run van 03-12 stopte na 3 minuten, Daniel startte hem opnieuw).
- Week A (4-10 dec): TikTok afwisselend met de hand (4) en via Schedchie (3); Instagram en YouTube via Schedchie. Lengte 15-22 s.
  Uitslag 12-12: weergaven na 48 uur op TikTok, met de hand tegenover Schedchie. Meer dan 50 met de hand en 0 via Schedchie: TikTok NL
  voortaan met de hand.
- Week B (11-17 dec): de stem. Helft huidige stemmen, helft een echte Nederlandse stem (of Daniels eigen stem). Meten: kijktijd en weergaven op YouTube.
- Week C (18-24 dec): zonder reclame tegenover met reclame, zoals Engels week 4.
- 25 dec - 2 jan: de winnaar van A-C herhalen; 1-2 jan rapport samen met de Engelse lijn: welke lijn en welke platforms blijven.
Beginstand 03-12 (eerste ronde, via Schedchie): YouTube 1.439 / 734 / 405, Instagram 127 / 129 / 123, TikTok 0 / 0 / 0.

### Logboek NL
| Datum | Test | Uitslag |
|---|---|---|
| 12-12 | Week A: TikTok NL met de hand tegenover Schedchie | Met de hand (avond, prijs) 0 / 0 weergaven. Via Schedchie (vijf euro, hoodie, voorraadvraag) 0 / 0 / 159. Met de hand is niet beter, dus TikTok NL blijft via Schedchie. Weinig video's; foto (06-12) en uren (10-12) zijn met de hand niet gevonden. |
| 25-12 | Week C: zonder reclame tegenover met reclame (reclame = "7 dagen gratis" in het bijschrift) | Aanwijzing voor zonder reclame, geen bewijs: de twee uitschieters hadden geen reclame, de andere twee zonder reclame haalden evenveel als met. Instagram zonder: 134 / 5.465 / 195 / 1.423 (plakband, Gerrit, kringloop, kalkoen), met: 136 / 125 (oma, schoonouders). YouTube zonder: 1.067 / 1.621 / 160 / 1.152, met: 742 / 300. TikTok overal 0 of 1. Weinig video's: 4 tegen 2 video's, ander verhaal per video, en de schoonouders duurde 73 s. |
