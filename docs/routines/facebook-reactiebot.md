# Facebook-reactiebot: wekelijks verversen (maandag 09:30, sinds 21-12-2026; was om de dag)

Daniel, 07-11-2026. Doel: het Claude Project "Facebook-reactiebot" antwoordt op actuele informatie en leert van
Daniels echte reacties. Het Project "Facebook-reactiebot v2" (claude.ai/code/project/chan_01RSDHcESSnzUiKX9YCrKkDg) heeft de repo danieldk04/omnivaleur als context en leest `docs/facebook-actueel.md` zelf bij elk gesprek. De opdracht zelf staat in `docs/facebook-reactiebot.md`.

Harde afspraak (14-09 en 08-10): DEZE routine plaatst of reageert niet namens Daniel. Alleen LEZEN, één keer per dag, in
Daniels eigen Chrome. Sinds 08-11-2026 reageert een aparte routine wel zelf in groepen (`docs/routines/facebook-reageren.md`);
sla bij het leren de reacties over die in `data/social/gedaan.jsonl` (platform facebook) staan.

Stappen:
1. Open in Claude in Chrome (nieuw tabblad) https://www.facebook.com/me/allactivity?category_key=COMMENTSCLUSTER
   en lees met get_page_text. Alleen regels "Daniel Koning heeft een opmerking geplaatst" of "heeft geantwoord".
   Niet scrollen, niet klikken, geen berichten openen. Sluit het tabblad.
2. Voeg nieuwe reacties (op datum+tijd) toe aan `data/facebook-leren/reacties.jsonl`. Dit bestand blijft buiten git.
   Sla over: berichten van hemzelf als bericht (promotie), en niets van anderen opslaan behalve de tekst van Daniel.
3. Zoek per platform (Vinted, Marktplaats/2dehands, eBay Europa) op nieuws van de laatste 30 dagen. Standaardzoekopdracht.
   Alleen wat een bron zelf zegt; twijfel = markeren als onbevestigd.
4. Herschrijf `docs/facebook-actueel.md` in dezelfde opbouw: platformnieuws, wat er bij Omnivaleur veranderde
   (uit `git log --since="21 days ago"`, alleen wat verkopers merken), laatste vijf tot tien echte reacties.
5. Commit en push `docs/facebook-actueel.md`: de repo is de bron, het Project leest hem daar. (Het oude Drive-bestand mag je laten liggen.)
6. Melden alleen als iets niet lukte (niet ingelogd, Facebook toont een controle of checkpoint: dan stoppen en niets herhalen).
7. Prijsbewaking concurrenten (sinds 22-12-2026, playbook 4): draai `python3 scripts/concurrent_monitor.py` (zet de stand in
   `data/concurrenten/`, buiten git). Meldt hij "PRIJZEN VERANDERD" of "NIET GELEZEN" bij dezelfde concurrent twee weken achter
   elkaar, zet het dan in je rapport aan Daniel met oud en nieuw, en schrijf een kort, feitelijk concept ("Dit is hoe je
   overstapt, dit kost het bij ons"), zonder de concurrent af te kraken. Bij een gewijzigde prijs ook `backend/content/concurrent_feiten.py` en de vs-pagina bijwerken.
   Een nieuwe tool die in zoekresultaten of Facebookgroepen opduikt: voeg hem toe aan `CONCURRENTEN` in het script.

7b. Marktradar voor het groeischerm (sinds 22-12-2026): volg de skill `.claude/skills/marktradar/SKILL.md`.

8. Google Alerts: de treffers zelf werkt de sociale ronde dagelijks af (`docs/routines/gesprekken.md`, sinds 22-12-2026). Hier
   alleen de week: draai `python3 scripts/lead_signalen.py stand --dagen 7`, zet de week in hooguit 5 regels bovenaan
   `docs/concurrent-inzichten.md` (aantallen, terugkerende klachten, wat naar de Te-bouwen-lijst ging) en push. Staan er punten
   langer dan 3 dagen open, dan draait de sociale ronde niet goed: zoek de oorzaak. Geen melding aan Daniel over leads.
   Nieuwe concurrent gevonden: in `scripts/lead_concurrenten.json` (eu of us), met een alert als hij actief is.
