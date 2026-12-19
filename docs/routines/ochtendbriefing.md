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
Gewone tekst (Telegram), Nederlands, hoogstens 1800 tekens, geen jargon, geen opmaaktekens.

    Goedemorgen. <dag en datum>
    EERST DOEN: <een ding, met waarom en hoeveel tijd>
    VANDAAG: <taken van vandaag en agenda, hoogstens 6 regels>
    BLIJFT LIGGEN: <te laat of al dagen open, hoogstens 4, met sinds wanneer>
    GISTEREN: <wat Daniel afvinkte, wat er gebouwd is, routines: x gelukt, welke niet>
    OORDEEL: <2 tot 4 zinnen>
    <eventueel een vraag>

## Het oordeel
- Meet tegen de focus van het kwartaal en de mijlpaal in het strategiedocument. Zeg per saldo of
  vandaag daaraan bijdraagt.
- Wees direct. Veel zijwerk (andere projecten, verbouwen aan eigen gereedschap, video's en routines
  terwijl klanten of verkoop liggen) benoem je, met het voorbeeld erbij.
- Weinig of niets op de lijst: stel zelf een concrete volgende stap voor die bij de focus past.
- Ook zeggen wat goed ging, alleen als het waar is.
- Niet verzinnen: hoelang ergens aan gewerkt is noem je alleen als schatting uit sessie- en
  committijden, en alleen als het iets toevoegt. Taken zonder datum zijn niet "te laat".
- Privétaken (gezondheid, gezin, persoonlijk) noem je, maar beoordeel je niet.
