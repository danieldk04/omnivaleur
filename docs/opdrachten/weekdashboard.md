# Opdracht: weekdashboard (Daniel, 15-12-2026)

Status: GEBOUWD op 15-12-2026 (Claude, cloudsessie), tab "Week" in `frontend/beheer.html`, `GET /api/beheer/week` en `/api/beheer/week/nu` in `backend/api/beheer.py`, berekening in `backend/services/week_dashboard.py`, tests in `tests/test_week_dashboard.py`.

OPEN (niet opgelost of niet kunnen controleren):
- Stripe-delen (nieuwe betalers, MRR per week, churn, opzegredenen, betalend per kanaal, land uit Stripe-adres) zijn alleen getest met nagemaakte data; de cloudsessie had geen Stripe-sleutel. Eerste controle op de server: MRR van de laatste week naast `_geld()["mrr"]`, en het Land-veld in de klantlijst.
- GA4-deel (verkeer per kanaal, beste instappagina's) is niet getest: ga4_property_id ontbrak in de cloud.
- Leads: de vraag "heeft een lead een datum" is beantwoord: ja. `mail_state` heeft per adres de verzenddata (eerste mail = lead benaderd) en `extra_leads` heeft `toegevoegd`. Beide staan per week op het scherm, met terugwerkende kracht. De Google Sheet is niet gebruikt.
- Supportmeldingen: bron is `leadgen_opslag/klantfouten_oordelen` (datum per oordeel, sinds 15-11). Weken daarvoor zijn "onbekend". Sinds 7-12 legt de routine veel meer vast, dus een stijging is niet per se meer problemen. De oude mailanalyse (tot 06-09) is niet meegeteld.
- Proef-naar-betaald conversie is NIET gebouwd zoals bedoeld (nieuwe betalers / proefstarts drie weken eerder, Stripe heeft de proefstarts niet allemaal). In plaats daarvan: conversie per kanaal = aanmeldingen met die herkomst die nu betalen. Cohortconversie per aanmeldweek ontbreekt nog.
- Herkomst: 77% van de aanmeldingen heeft geen opgave (signup_bron is optioneel). Er wordt niets geraden. Echte herkomst (eerste bezoek/UTM bij aanmelden bewaren) bestaat niet en is een aparte bouwklus.
- Automatisch delisten: vanaf deze deploy krijgt de delete-job `payload.reden = "elders_verkocht"` (crosslist._enqueue_extension_delete). Daarvoor is het geschat; het scherm zegt vanaf welke datum het gemeten is.
- "Waarom betaalt hij" staat nergens in de data. De kolom is afgeleid uit gebruik en zo gelabeld. Alleen vragen aan klanten geeft het echte antwoord.
- Vragen aan Daniel beantwoord: klant in proef telt als aanmelding, apart getoond als betalend (gedaan).

Oorspronkelijke status: NIET gebouwd. Uitgezocht door Claude op 15-12-2026, daarna overgedragen omdat de sessielimiet bijna op was.
Wie dit oppakt: lees dit bestand, bouw, test tegen echte data, merge naar main (zie CLAUDE.md "Wijzigingen gaan altijd live").

## Wat Daniel wil
Een "next level" dashboard met **less is more**: per week, ook met terugwerkende kracht, alle data die we hebben (Stripe, Supabase, GA4, Search Console, koude mail). Het zondagrapport (`analytics_report.send_weekly_report`) blijft bestaan; dit is het scherm dat je zelf opent. Eén scherm, weken als kolommen, afgelopen week bovenaan met verschil t.o.v. de week ervoor.

De KPI-lijst (afkomstig van een adviesgesprek):

| KPI | Waarom |
|---|---|
| Nieuwe sign-ups | bereik en interesse |
| Nieuwe betalende klanten | conversie |
| MRR | financiële groei |
| Churn | klantbehoud |
| Actieve klanten | productgebruik |
| Nieuwe leads | acquisitie |
| Conversie per acquisitiekanaal | effectiviteit |
| Supportproblemen | productkwaliteit |
| Opzegredenen | verbeterpunten |
| **Functiegebruik**: hoeveel klanten crosslisten, delisten automatisch, refreshen advertenties | Daniel vindt dit het interessantst |

## Waar het in moet
Het beheerscherm bestaat al: `frontend/beheer.html` (zes tabs: Overzicht, Klanten, Website, Marketing, Creators, Werkplaats) met `backend/api/beheer.py` (`/api/beheer/*`, alleen eigenaar via `_eigenaar`). Voeg een nieuw eerste tabblad **Week** toe en één endpoint `GET /api/beheer/week?weken=12`. Maak GEEN nieuwe pagina. Hergebruik de stijl (`.kaart`, `.raster`, tabel) en de helpers `_uit_cache`/`_in_cache`, `_telling`, `_stripe_get`, `_adressen`, `_omzet_per_maand`, `_per_week`.
Het scherm is Nederlands en alleen voor de eigenaar: geen i18n-werk nodig (de i18n-regel geldt voor klanttekst).

## Per KPI: bron en of het met terugwerkende kracht kan
Reken per week (ma t/m zo) rechtstreeks uit de ruwe bronnen. Gebruik `week_metingen` NIET als enige bron: die tabel heeft alleen aanmeldingen en mailcijfers (zie `backend/services/week_meting.py`, 27 rijen live) en kan achterlopen.

1. **Sign-ups**: `get_admin_db().auth.admin.list_users` (`created_at`, `email_confirmed_at`). Voorbeeld in `week_meting._signups` (let op: per_page=1000, pagineer als het er meer worden). Retroactief: ja.
2. **Nieuwe betalende klanten**: Stripe, niet de eigen `subscriptions`-tabel (`created_at` daar is het aanmaakmoment van de proef, niet de eerste betaling). Pak per klant de eerste betaalde factuur met bedrag > 0 (`invoices?status=paid`), week van `status_transitions.paid_at`. Daarnaast: proef-naar-betaald conversie = nieuwe betalers / proefstarts van drie weken eerder. Retroactief: ja.
3. **MRR per week**: reconstrueer uit Stripe-abonnementen: een abonnement telt mee op weekeinde X als de eerste betaling <= X en `ended_at` leeg of > X. Maandbedrag zoals `_geld()` (jaar / 12, x quantity). Beperking om te vermelden op het scherm: gebruikt de huidige prijs en negeert kortingen en prijswijzigingen, dus het is een schatting voor oude weken. De actuele MRR komt exact uit `_geld()["mrr"]`.
4. **Churn**: abonnementen met `ended_at` in de week / betalende abonnementen aan het begin van de week. Toon ook "opzeggingen aangevraagd" (`canceled_at`): opzeggen gaat in aan het eind van de betaalperiode (`cancel_at_period_end`), dus aangevraagd en daadwerkelijk weg liggen weken uit elkaar. Retroactief: ja.
5. **Actieve klanten**: aantal unieke `jobs.user_id` met `status='done'` en `done_at` in de week (zo doet `_klanten()` het al voor 7 dagen: een afgeronde baan zegt meer dan een login). Retroactief: ja (189.770 jobs, filter op `done_at` en selecteer alleen `user_id, action, done_at`; pagineer, de PostgREST-limiet is 1000 rijen).
6. **Nieuwe leads**: `leadgen_opslag` (tabel, 29 rijen, sleutel `naam`/`inhoud`) en de Google Sheet "Omnivaleur E-mail outreach" (zie skill `leadgen`, `scripts/leadgen_sheets.py`). NOG UIT TE ZOEKEN: bevat een lead een toevoegdatum? Zo niet, dan alleen vanaf nu bijhouden (voeg een weekmeting toe) en dat eerlijk zo op het scherm zeggen. Verstuurde koude mails per week komen al uit `week_meting._koude_mail`.
7. **Conversie per acquisitiekanaal**: twee kanten.
   - Verkeer per kanaal per week: `ga4.channels(start, end)` en `ga4.traffic_sources` (`backend/services/ga4.py`, ook `platform_of` voor social). GA4 houdt historie, dus retroactief ja.
   - Aanmeldingen per kanaal: `signup_bron` in de user-metadata ("Waar hoorde je van ons?", waarden in `auth.BRON_ANTWOORDEN`, optioneel dus incompleet) en creatorcode (`registreer_verwijzing`, tabel `referrals`, zie `backend/api/referrals.py`). Conversie = aanmeldingen met die bron / sessies van dat kanaal, en later betalend / aanmeldingen. Zeg op het scherm hoeveel aanmeldingen geen bron hebben; verzin geen verdeling.
8. **Supportproblemen**: bron nog niet vastgesteld. Kandidaten: `docs/escalatie-log.md` en `scripts/escaleren.py`, `scripts/klantfouten.py`, `leadgen_opslag` sleutel `mail_analyse` (endpoint `/api/beheer/klantenservice` leest die, maar sinds 06-09-2026 vult niets die automatisch). Daniel brengt klantmails nu zelf. Kies de bron die een datum per melding heeft; heeft niets die, begin dan met een telling vanaf nu.
9. **Opzegredenen**: sinds 14-12-2026 bewaart `backend/services/opzeggen.py` de reden in Stripe `subscription.cancellation_details.feedback` (waarden: too_expensive, low_quality, missing_features, unused, switched_service, other) en per mail aan Daniel. Dus: historie bestaat pas vanaf die dag; oudere opzeggingen hebben `feedback` leeg. Toon "reden onbekend" voor die, niet weglaten. Lees ze per week uit Stripe.
10. **Functiegebruik (per week: aantal klanten dat de functie gebruikte, en als % van actieve klanten)**. Alles uit `jobs` (kolommen `user_id, item_id, platform, action, status, done_at`):
    - *Crosslisten*: `action='create'`, `status='done'`, en de klant heeft in die week voor hetzelfde item op 2 of meer platforms geplaatst (of: heeft een item met actieve listings op 2 of meer platforms; `listings` heeft geen `user_id`, de brug loopt via `items.user_id`, de val waar eerdere overzichten in trapten). Kies een definitie, schrijf hem op het scherm.
    - *Refreshen/advertenties verversen*: `action` in (`extend`, `content_refresh`) en relist (zie `crosslist.py` rond regels 3797, 4253; `listings.last_refreshed_at`, `refresh_count`, `last_refresh_strategy`). Controleer welke actienamen een relist (delete + create) gebruikt en tel die apart of niet mee.
    - *Automatisch delisten*: een `delete`-job die ontstaat omdat het item elders verkocht is (`crosslist.py` rond regel 3188, logregel "sold elsewhere"). Die job heeft GEEN markering in de payload, dus achteraf is hij niet te onderscheiden van een handmatige delete. Twee opties: (a) infereren: `delete`-job op platform B waarvan een andere listing van hetzelfde item `sold_at` heeft vlak ervoor; (b) een veld `reden: "elders_verkocht"` aan die payload toevoegen en vanaf nu tellen. Doe (b) altijd, gebruik (a) alleen voor de historie en zeg dat het een schatting is.
    - Toon ook: klanten die geen van de drie gebruiken (die lopen risico).

## Wat ik zelf al heb vastgesteld (15-12-2026)
- Lokaal werkt de service-sleutel: `get_admin_db()` leest jobs (189.770 rijen), listings (60.813), items (30.152), subscriptions (113), leadgen_opslag, week_metingen, sync_events (6.767). `settings.stripe_secret_key` staat lokaal ook gezet.
- GA4 (`ga4_property_id`, `ga4_refresh_token`) is lokaal LEEG, op Railway wel gezet. Test het GA4-deel dus op de server of zet de waarden tijdelijk lokaal; de `probe()` in `ga4.py` en het zacht-falen in `/website` is het voorbeeld.
- Er is niets gebouwd of gewijzigd in code; alleen dit bestand is toegevoegd.

## Ontwerpregels (Daniel en dit project)
- Less is more: bovenaan 6 tot 8 kaarten (sign-ups, nieuwe betalers, MRR, churn, actieve klanten, nieuwe leads, supportmeldingen) met verschil t.o.v. vorige week; daaronder één tabel met 12 weken; daaronder het blok "Functiegebruik" en het blok "Per kanaal". Geen vijftien grafieken. Eén duidelijke zin boven aan met wat deze week opviel.
- Een bron die eruit ligt toont "onbekend" met reden, nooit een 0 (zie de docstring bij `_telling` en `beheer.py` regel 1 tot 20: elke bron faalt zacht en apart).
- Trage of betaalde bronnen (GA4, Stripe-paginering over alle facturen) achter een cache van 5 tot 10 minuten; het scherm ververst elke minuut.
- Schat je een oude week (MRR, auto-delisten), zeg dat op het scherm.
- Kleur sparingly: groen/rood alleen bij verschil dat ertoe doet. Gebruik de skill `dataviz` voor grafieken.
- Nooit `git commit -a` (checkout bevat werk van andere sessies). Postgrest-pin: geen `head=True` (zie `docs/kennisbank.md`, "SDK-pin valstrik").

## Klaar als
1. Tab **Week** toont de KPI's hierboven voor de laatste 12 weken, met verschil t.o.v. de week ervoor.
2. Een test in `tests/` (naar voorbeeld van `tests/test_week_meting.py`) voor de weekgrenzen, MRR-reconstructie en churn-formule met nagemaakte Stripe-data.
3. Gecontroleerd tegen echte data: MRR van de laatste week komt overeen met `_geld()["mrr"]`; sign-ups van een week komen overeen met `week_metingen.signups_nieuw`.
4. Gemerged naar main, `https://omnivaleur.com/health` toont jouw commit.
5. `docs/overdracht.md` en `docs/team-notes.md` bijgewerkt; het zondagrapport kan later een link naar deze tab krijgen (niet nodig voor "klaar").
6. Open punten die je niet kon oplossen (leads-datum, supportbron) staan bovenaan dit bestand als "OPEN", niet stil weggelaten.

## Open vragen voor Daniel (alleen als je er niet uitkomt, skill `interview-daniel`)
- Telt een klant in proef als "actieve klant"? Voorstel: ja, apart getoond als betalend en proef.
- Welke definitie van "crosslisten" (zie hierboven)?
