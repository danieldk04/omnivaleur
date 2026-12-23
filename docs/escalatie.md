# Escaleren naar Daniel: één belletje voor alles

Gebouwd 01-12-2026 (opdracht Daniel). Script: `scripts/escaleren.py`, waakhond via LaunchAgent
`com.omnivaleur.escaleren` (elke 10 minuten, plist in `scripts/`, log in `~/Library/Application Support/omnivaleur/escaleren.log`).

## Regels voor elke sessie en routine
- Begin van een geplande routine: `python3.13 scripts/escaleren.py routine begin <taakid>`; einde: `routine klaar <taakid> "samenvatting"`, bij falen `routine mislukt <taakid> "reden"`. Zonder hartslag ziet de waakhond een vastloper niet.
- Lees bij het begin `escaleren.py antwoorden`: dat is wat Daniel aan de telefoon zei. Voer het uit en sluit het punt met `escaleren.py afhandelen <sleutel> "wat je deed"`.
- Bellen is alleen voor: geld of klanten die nu schade hebben, een routine die niet verder kan zonder Daniel, een besluit dat alleen hij kan nemen. Al het andere hoort in `docs/overdracht.md`.
- Melden: `escaleren.py melden --bron <taak> --sleutel <vaste-sleutel> --urgentie nu|vandaag --tekst "..." --vraag "..."`. Gebruik een vaste sleutel per probleem, dan telt een herhaling op in plaats van een tweede punt. `nu` = vandaag gaat iets mis; `vandaag` = mag tot een uur of zes wachten.

## Hoe het bundelt
Een `nu`-punt wacht 10 minuten, zodat de rest meekomt. Daarna gaan alle open punten in één gesprek (hooguit 6 gesproken, de rest staat in `status`). Minimaal 2 uur tussen gesprekken, maximaal 3 per dag, niet tussen 22:00 en 07:30, 30 minuten wachten na een niet-opgenomen gesprek. Punten voor `vandaag` bellen pas als ze 6 uur liggen, en gaan dan met het volgende gesprek mee.

## Instellen (eenmalig, nodig voor echt bellen)
`~/.omnivaleur/escalatie.json`: `{"agent_id": "...", "phone_number_id": "...", "to_number": "+316...", "sleutelbestand": "~/.omnivaleur/elevenlabs-convai-sleutel.txt"}`.
De bestaande ElevenLabs-sleutel heeft alleen tekst-naar-spraak; er is een sleutel met recht op Agents (convai) nodig, plus een Twilio-nummer gekoppeld in ElevenLabs. De agent moet in zijn prompt `{{punten}}` en `{{aantal}}` gebruiken en Daniel bij elk punt om een besluit vragen. Zonder config doet `tik` alles behalve bellen.

## Dichtgeklapte Mac
Routines draaien in de Claude-app op de Mac, en de LaunchAgent ook. Dichtgeklapt slaapt de Mac, tenzij `sudo pmset -a disablesleep 1` aanstaat (terug: `... 0`). Routines met Chrome (Vinted, Marktplaats, Instagram, Ahrefs) kunnen niet naar de cloud.

## Telegram (gratis, tweerichting; sinds 01-12-2026)
Zelfde wachtrij, ander kanaal. Eenmalig: maak in Telegram een bot via @BotFather, zet het token in `~/.omnivaleur/telegram-token.txt` (chmod 600), draai `python3.13 scripts/escaleren.py koppel` en stuur je bot een bericht (dat bewaart je chat-id in `escalatie.json`). Daarna `cp scripts/com.omnivaleur.telegram-luisteren.plist ~/Library/LaunchAgents/ && launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.omnivaleur.telegram-luisteren.plist`.
- Punten komen gebundeld in één bericht (zelfde regels als bellen, maar tot 8 per dag en 1 uur tussen berichten). Een reply op dat bericht, of losse tekst, is je antwoord: de punten worden `beantwoord` en er start een Claude-sessie die het uitvoert, de punten afhandelt en je één bericht stuurt. Onbeantwoord na 4 uur: een keer opnieuw.
- `!opdracht` stuurt een losse opdracht (start een sessie zonder punt). `/status` toont de wachtrij. `/beheer` geeft de link naar het groeischerm. Een los `/woord` telt nooit als antwoord op een punt (sinds 23-12-2026).
- Veiligheid: alleen de chat die met `koppel` is vastgelegd telt; berichten van anderen worden genegeerd. Het token staat buiten git. Wie jouw Telegram-account heeft, kan sessies starten (hooguit 10 per dag): zet Telegram op een toegangscode.

## Wat er na jouw antwoord gebeurt (transparant, sinds 01-12-2026)
Een antwoord of `!opdracht` start via `escaleren.py draai` een losse sessie op de Mac (zonder venster in de app). Je ziet alles in Telegram:
1. `▶ Gestart`: welke routine of welk punt, en jouw woorden.
2. Korte voortgang, gebundeld per 30 seconden (`• uitgevoerd: ...`, `• aangepast: bestand`). Lezen en zoeken tellen niet mee; sleutelachtige reeksen worden weggelaten.
3. `✔ Klaar` of `✖ Niet gelukt` met de uitkomst in hooguit 600 tekens.
4. Het hele incident komt als blok in [docs/escalatie-log.md](escalatie-log.md) (aanleiding, jouw antwoord, wat de sessie deed, uitkomst) en wordt gepusht. Dat is wat de andere ontwikkelaar en elke sessie lezen. `/log` in Telegram toont de laatste blokken. Het volledige sessielogboek staat lokaal in `data/escalaties/sessies/`.
Een sessie wordt na 45 minuten afgebroken en dat wordt gemeld. De sessie is niet de routine die vastliep: een vastgelopen routine kan van buiten niet worden ontgrendeld. De nieuwe sessie repareert of herstart hem en meldt dat.

## Op de accu (sinds 01-12-2026)
Met `disablesleep` blijft de Mac ook op de accu draaien tot hij leeg is. `tik` meldt daarom via Telegram: "Mac draait nu op de accu", bij 30% en bij 15% (elk één keer), en "stroom is terug". Staat de Mac uit, dan kan hij zelf niets meer melden: daarvoor is de optionele dode-mansknop (`hartslag_url` in `escalatie.json`, bv. healthchecks.io).

## Verlopen logins tellen als blokkade (01-12-2026)
De affiliate-ronde van 16:30 vond Instagram uitgelogd, schreef het alleen in het leerlog en meldde niets. Voortaan: verlopen login of ontbrekende toegang = `melden --urgentie vandaag` met vaste sleutel (bv. `login-instagram`), ook als de rest van de ronde klaar is. Staat in de opdracht van alle geplande taken.

## Dagverslag (01-12-2026)
Om 19:00 (instelbaar met `dagrapport_tijd` in `escalatie.json`, nooit na 22:00) stuurt `tik` één kort bericht: hoeveel routines vandaag gelukt of mislukt zijn, hoeveel er zonder hartslag bleven, of er iets voor Daniel open staat, en de accustand als de Mac op de accu draait. Zo betekent stilte overdag echt 'alles goed'. Eén keer per dag, bijgehouden in `data/escalaties/dagrapport.json`.
