# Platformcontrole (dagelijks 06:00)

**Slot (12-12-2026):** begin met `python3.13 scripts/klantfouten.py ronde begin platformcontrole` en eindig met
`ronde klaar platformcontrole "..."`. Exit 3 (klantronde of andere ronde bezig): wacht een half uur en probeer
opnieuw, zodat de controle niet vervalt. Nooit zonder slot code wijzigen.

Daniel, 24-10-2026. Doel: weten dat een platform zijn velden, knoppen of maten heeft veranderd VOORDAT een
klant het merkt. Aanleiding: 23-10 liet Vinted de maat bij kinderschoenen "EU 26" heten, 12 plaatsingen van
Janneke mislukten. Kanalen: Vinted, Marktplaats, 2dehands. (eBay, Facebook, Shopify, WooCommerce bewust niet; Daniel kan ze later toevoegen.)

Besluiten van Daniel: zelf repareren en live zetten; alleen melden bij een afwijking; geen bericht als alles klopt.

## Methode: echte code op de echte pagina, zonder te plaatsen

Niet de HTML vergelijken met een lijst, maar de echte extensiecode (main) op de levende pagina laten invullen en
kijken welke stap faalt. Dat vond op 24-10 de oorzaak in één run.

Vinted: `scripts/platformcontrole/vinted_loader.js`. Open in Daniels Chrome (Claude in Chrome, hij is ingelogd,
geen wachtwoorden invoeren) een NIEUW tabblad op https://www.vinted.nl/items/new, zet `window.__PROEF = {item, ref:"main"}`
en voer het bestand uit via javascript_tool. Na 60 s: `__LOG` filteren op "stap" en `__DONE`. Een stap size, category,
brand, colour, condition of price die "NIET gelukt" meldt is een afwijking. De eindfout over "description" is een
artefact van de proef, negeren. Sluit het tabblad daarna (er staat een half formulier open, nooit opslaan, nooit plaatsen).
Foto's: gebruik `https://img.omnivaleur.com/...` of een publieke afbeelding, bijvoorbeeld
https://raw.githubusercontent.com/danieldk04/omnivaleur/main/frontend/assets/blog/hero/2dehands-naar-ebay-crosslisting-nl.jpg (drie keer).

Proefartikelen (payload zoals de server uitdeelt: title, description, size, brand, color, price, condition, category,
gender, photo_urls). Elke ochtend deze set, één per rubriekgroep, categorie-sleutels uit CAT_HINTS/V_PAD:
1. kinderen schoenen, maat "EU 26" (zo geeft de server hem uit), gender "kinderen" (iets anders komt in het echt niet voor).
   Sinds 1.0.458 hoort daar nooit Baby shoes uit te komen, en met "meisje" in de titel altijd Girls clothing
2. meisjes kleding (jas), maat "116"
3. sneakers dames, maat "38"
4. heren (shirt), maat "M"
5. babykleding meisjes, maat "74"
6. een niet-kledingrubriek met V_PAD (bijvoorbeeld wonen wanddecoraties of een boek)
7. jongens kleding (trui), maat "116" (toegevoegd 29-10-2026 voor creator Amanda, mama van twee jongens; eerste run ok: Truien, 6 jaar / 116 cm, Zara, Blauw)
Wisselt Vinted de taal of een label, dan zie je dat in dezelfde run.

Marktplaats en 2dehands: dezelfde aanpak met marktplaats.js / tweedehands.js (zelfde berichten: GET_JOB, LOG, JOB_DONE,
JOB_ERROR). Bij de eerste run bouw je de loader zelf naar het model van vinted_loader.js, op https://www.marktplaats.nl/plaats
(en 2dehands.be/plaats), blokkeer elke plaats-POST, en bewaar hem als scripts/platformcontrole/marktplaats_loader.js.
Let op: Marktplaats noemt velden in data-testid en gaf op 21-10 de beschrijvingseditor een nieuw kenmerk
(DescriptionEditor); 14-10 en 23-10 ook vertaalde vensters. Lees bij elke run ook de rubriekboom-ids uit
`tests/fixtures/marktplaats_nieuwe_takken_24-09-2026.json` na op drie willekeurige rubrieken.

**"ok" is geen bewijs, lees de veldwaarde (23-12-2026).** Vinted vult kleur en rubriek zelf uit de foto's. De stap
meldde "ok" terwijl er Blauw stond bij een roze jas; dat ging minstens sinds 11-12 mis en zes controles zagen het niet.
Lees daarom na elke proef de echte waarden: `input[name=category|brand|size|condition|color|price]`, vergelijk ze met de
payload en zet de kleur als `colour_waarde` in de uitslag. Geef in elke proef een andere kleur dan de proeffoto (blauw/wit).

## Rustig draaien: één tabblad, één proef tegelijk (Daniel, 25-10-2026)

Nooit meerdere tabbladen tegelijk openen en nooit proeven parallel draaien. Het ziet er voor Vinted uit als
verdacht gedrag, en het geeft ook valse fouten (verborgen tabbladen hebben een stilstaande klok). Werk met
precies één tabblad: laad Vinted `/items/new` opnieuw (navigate op hetzelfde tabblad), draai één proefartikel,
wacht tot `__DONE`, laad opnieuw, volgende artikel. Daarna dezelfde tab naar Marktplaats en 2dehands. Aan het
eind sluit je dat ene tabblad. Houd tussen twee proeven een paar seconden pauze. Eén Vinted-proef duurt ~1 minuut,
de hele set dus ~6 minuten; dat is prima.

## Vergelijken met gisteren en extra rubrieken (Daniel, 25-10-2026)

Alleen kijken of een stap lukt is te zwak: de "bekende artefacten" (description, halswijdte, maat/kleur bij een
boek) kunnen een echte fout verbergen. Daarom:

1. Zet na elke proef ALLE stappen uit het log ("stap X: ok" of "NIET gelukt"), ook de artefacten, in één
   uitslag: `{"vinted kinderen schoenen": {"category":"ok","size":"ok",...}, "marktplaats boek": {...}, ...}`.
2. Bewaar die met `python3 scripts/platformcontrole/vergelijk.py bewaar` (JSON via stdin) en draai daarna
   `python3 scripts/platformcontrole/vergelijk.py vergelijk`. Een stap die anders uitvalt dan gisteren is een
   afwijking, ook als hij op een artefact lijkt (een artefact hoort elke dag hetzelfde uit te vallen). Bij de
   allereerste run is er niets om mee te vergelijken; dat is geen fout.
3. Draai elke dag drie extra rubrieken op Marktplaats (en dezelfde ids op 2dehands): `vergelijk.py rubrieken`
   geeft de paden. Ze roteren, dus in een paar maanden is elke rubriek geweest. Stappen: pagina laadt met de
   goede rubriek, titelveld en beschrijvingsveld aanwezig, en de proefloader slaagt op title/price/condition.
   Zet ze in dezelfde uitslag onder "marktplaats rubriek <naam>".
4. Een afwijking uit 2 of 3 behandel je als elke andere afwijking hieronder.

## Bij een afwijking

1. Zoek de oorzaak tot je het mechanisme kunt aanwijzen (welke testid of label, wat de code verwacht). Meet, geen gokwerk.
2. Kan de server het opvangen (zoals `_vinted_schoenmaat_als_eu` in backend/api/jobs.py)? Dan daar, werkt direct op elke kopie.
3. Anders de extensiecode repareren, test schrijven die op de oude code faalt (voor en na), manifest bumpen,
   `build-extension.sh`, Daniel vragen de zip op de Web Store te zetten.
4. Test draaien, committen, pushen, uitrol controleren via /health.
5. Raakt het klanttekst: i18n. Raakt het wat klanten merken: updatelog (zie CLAUDE.md).
6. Is er een lopende klant geraakt (mislukte plaatsingen)? Meet via jobs (per user_id), meld het Daniel met de naam. Nooit
   klantdata op eigen initiatief wijzigen.
7. Schrijf een regel in docs/team-notes.md. Meld in de chat de vier blokjes uit CLAUDE.md.

## Klopt alles

Geen bericht aan Daniel. Alleen één regel in docs/team-notes.md met datum, kanalen en "geen afwijking".
Verder niets: geen extra controleronde, geen documentatie. De uitslag bewaren met vergelijk.py hoort er wel bij.

## Randvoorwaarden

- Draait op Daniels Mac met Chrome open en Claude in Chrome verbonden. Is Chrome niet bereikbaar, schrijf dat in team-notes
  en meld het alleen als het twee dagen achter elkaar gebeurt.
- Eerst lezen wat veranderd is (git log, team-notes), zoals altijd. Raak de werkmap van andere sessies niet aan: commit
  alleen je eigen bestanden.
