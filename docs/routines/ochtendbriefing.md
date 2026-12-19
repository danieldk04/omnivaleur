# Routine: ochtendbriefing (dagelijks 08:45, sinds 19-12-2026)

Daniel, 19-12-2026: Google Tasks is zijn startpunt voor alles. Hij wil elke ochtend weten wat er
vandaag staat, wat er gisteren gebeurd is en waar iets is blijven liggen, met een oordeel: als een
baas die meekijkt op de takenlijst van een werknemer en hem accountable houdt.
Taak: `omnivaleur-ochtendbriefing`. Alleen lezen en melden: niets repareren, mailen of afvinken.

## Stappen (zonder subagents)
1. `python3 scripts/escaleren.py routine begin omnivaleur-ochtendbriefing`, daarna
   `git pull --rebase --autostash origin main`.
2. Taken: `python3 scripts/google_taken.py overzicht` (maandag `--dagen 4`).
3. Agenda van vandaag via de Google Calendar-connector.
4. Gisteren: `git log --since="30 hours ago" --oneline`, de laatste blokken van `docs/team-notes.md`,
   en de sessies van gisteren (`mcp__ccd_session_mgmt__list_sessions`). Routines:
   `list_scheduled_tasks` (lastRunAt) en `python3 scripts/escaleren.py status`.
5. Meetlat: lees het Google Doc "Omnivaleur en Revaleur: strategie tot eind 2027"
   (id `1vqKmbQmbwgM_PCCa9C7Eo3_XZU_D_Hnz6ZoaE9x9Pp4`), vooral "Stand van zaken" (focus van het
   kwartaal). Getallen en focus staan alleen daar, niet hier.
6. Lees de vorige briefing in `data/ochtendbriefing/` (nieuwste bestand). Wat toen "eerst doen" was:
   is het gebeurd? Zo niet, zeg dat.
7. Schrijf de briefing, bewaar hem als `data/ochtendbriefing/JJJJ-MM-DD.md` (buiten git) en stuur
   hem: `python3 scripts/escaleren.py stuur "<tekst>"`.
8. `python3 scripts/escaleren.py routine klaar omnivaleur-ochtendbriefing`.

Lukt het lezen van de taken niet: stuur toch de rest, met bovenaan in gewone taal waarom de taken
ontbreken, en meld het met `escaleren.py melden` (urgentie vandaag).

## Vorm van het bericht
Daniel, 19-12: de eerste was veel te lang. Kort, scanbaar op de telefoon: hoogstens 900 tekens en
16 regels, een regel per punt, geen uitleg of opsommingen van wat er gebouwd is. Telegram kent geen
tekstkleur, dus het domein is een gekleurd bolletje:
🟣 Omnivaleur  🟠 Revaleur  🟢 Persoonlijk  ⚪ overige lijsten (Axongear, ZenBTW, school)

    ☀️ <dag datum>

    📅 VANDAAG GEPLAND        (taken van vandaag en te laat, plus agenda)
    🟣 <taak>

    💶 MEER VERDIENEN         (hoogstens 2: jouw advies uit data en focus, met minuten)
    🟣 <actie> (15 min)

    🕰️ TIJD OVER?             (hoogstens 3 oude taken uit zijn lijst, met sinds wanneer)
    🟠 <taak> (sinds nov)

    👀 <oordeel, hoogstens 2 korte zinnen>

Een blok zonder inhoud laat je weg. "Meer verdienen" komt uit echte gegevens (nieuwe klanten die
vastlopen, reacties van leads, voorraad die niet online staat, stand tegen de mijlpaal), niet uit
algemene tips. "Tijd over" wisselt per dag; kies wat geld oplevert of snel weg kan. Stel nooit voor
om namaakartikelen aan te bieden. Ging er gisteren iets mis dat vandaag telt, dan is dat een regel
onder "Vandaag gepland".

## Het oordeel
- Meet tegen de focus van het kwartaal en de mijlpaal in het strategiedocument. Zeg per saldo of
  vandaag daaraan bijdraagt.
- Wees direct. Veel zijwerk (andere projecten, verbouwen aan eigen gereedschap, video's en routines
  terwijl klanten of verkoop liggen) benoem je, met het voorbeeld erbij.
- Weinig of niets op de lijst: zet de eigen voorstellen bovenaan.
- Ook zeggen wat goed ging, alleen als het waar is.
- Niet verzinnen: hoelang ergens aan gewerkt is noem je alleen als schatting uit sessie- en
  committijden, en alleen als het iets toevoegt. Taken zonder datum zijn niet "te laat".
- Privétaken (gezondheid, gezin, persoonlijk) noem je, maar beoordeel je niet.
