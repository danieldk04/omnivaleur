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

## 3. Het plan

### Dag 1-7: oorzaak vinden (één ding tegelijk)
1. Daniel: TikTok-app > Accountstatus op beide accounts; screenshot naar Claude.
2. Daniel: Made for kids uitzetten op YouTube-video kPePRgw0H6Q (Studio > Details).
3. Daniel: Instagram opnieuw koppelen in Schedchie (rechten voor bereik).
4. **De beslissende test.** Dezelfde nieuwe video twee keer naar buiten, met 48 uur ertussen:
   - TikTok en YouTube: één keer met de hand vanuit de app (telefoon), één keer via Schedchie.
   - Alternatief voor TikTok: Schedchie met `upload_to_draft` aan, Daniel drukt in de app op
     plaatsen (30 s werk) en kiest daar een geluid uit de TikTok-bibliotheek.
   - Uitkomst na 48 uur: >50 weergaven met de hand en ~0 via API = het plaatsen is de oorzaak.
     Beide ~0 = account of content; dan Accountstatus volgen.
5. YouTube-lengtetest: één Short van 15-20 s in dezelfde stijl, naast de 40 s-versies
   (in september was 9-26 s de lengte die werkte).

### Beslisboom na dag 7
- Accountstatus toont overtreding en beroep lukt niet → nieuw account (op TikTok), met de
  hand plaatsen, eerste week alleen kijken/liken in de niche en 1 post per dag.
- Met de hand plaatsen werkt, API niet → voortaan Claude maakt en zet klaar als concept,
  Daniel drukt op plaatsen (dagelijks ~2 min).
- Beide werken niet en geen overtreding → oude accounts houden, content veranderen (stap 2).

### Dag 8-21: volume en meten
- 1 video per dag per platform (Buffer: 11+ per week geeft de meeste uitschieters).
  Claude maakt ze in de bestaande 3D-pijplijn; 15-25 s; minstens de helft zonder promo.
- Per video meten: 3-sec-behoud / "viewed vs swiped" (YouTube), gemiddelde kijktijd,
  verzendingen per bereik (Instagram). Wekelijks de beste 20% herhalen met één wijziging.
- Geen andermans clips, geen watermerken, AI-label eerlijk aan waar het AI is.

### Dag 22-30: verkeer naar de site
- Link in bio met UTM per platform, zodat aanmeldingen per kanaal te tellen zijn.
- Creators: het partnerprogramma (/affiliate) inzetten op 3-5 resellers die zelf filmen; dat is
  de enige route met casestudy's die conversie laten zien.
- Dag 30: rapport met weergaven, kijktijd, bezoekers en aanmeldingen per kanaal; besluit
  welke twee platforms blijven.

## 4. Wat Claude overneemt
Video's maken (dinsdagroutine), ondertitels, beschrijvingen en hashtags, inplannen of als
concept klaarzetten, dagelijks meten via Schedchie, wekelijkse analyse in
`docs/social-video-leerlog.md`. Wat alleen Daniel kan: Accountstatus bekijken, in de app op
plaatsen drukken (als de test uitwijst dat dat moet), YouTube Studio-instellingen, Facebook-
identiteit.
