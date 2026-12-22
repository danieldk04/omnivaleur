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

8. Leadsignalen (sinds 21-12-2026): draai `python3 scripts/lead_signalen.py`. Bronnen: Serper (± €0,02) en de Google Alerts-RSS
   in `~/.omnivaleur/google-alerts-feeds.txt` (regels `lead|URL` of `info|URL`; 7 alerts op het account Omnivaleur). Tools staan
   in `scripts/lead_concurrenten.json`: `eu` (Europees of met Vinted/Marktplaats/Kleinanzeigen/Wallapop) geeft LEADS, `us`
   (Amerikaans, geen directe concurrent) geeft alleen INFORMATIE. Het script meldt zelf één bericht aan Daniel (Telegram,
   urgentie `vandaag`, via `escaleren.py melden`) met de aantallen. Daarna jij:
   - **Leads** (`data/social/lead-signalen.md`, deel LEADS): per echte vraag of klacht van iemand uit NL/BE/Europa de lead-regel
     in `facebook-reageren.md` (log `soort: alternatief`, concept voor Daniel in `laatste-rapport.txt`). Melding aan Daniel:
     `escaleren.py melden --bron lead-signalen --sleutel lead-<url-hash> --urgentie vandaag --tekst "Lead: <vraag in een zin>, <url>" --vraag "Concept staat klaar, plaatsen?"`, hooguit 3 per week. Nooit DM of mail.
   - **Informatie** (deel INFORMATIE, ook `data/concurrenten/inzichten.md`): haal er concrete wensen en klachten uit ("tool X mist
     functie Y") en kijk of Omnivaleur dat al kan. Kan het: zet het als argument in de vs-pagina of social. Kan het niet: zoek in
     de Te-bouwen-lijst (`scripts/te_bouwen.py lijst`), teller omhoog of nieuwe regel met status Overwegen en de bron in de opmerking.
     Vat de week samen in `docs/concurrent-inzichten.md` (nieuwste bovenaan, 5 regels) en push.
   - Kom je op het web een concurrent tegen die niet in `scripts/lead_concurrenten.json` staat: voeg hem toe (eu of us) en een
     alert-feed als hij actief is. Meld in je rapport het aantal leads, het aantal NL/BE, en welke Te-bouwen-regels veranderden.
