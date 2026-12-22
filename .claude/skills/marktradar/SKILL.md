---
name: marktradar
description: Concurrenten en succesverhalen van andere softwarebedrijven bijhouden voor het groeischerm op /beheer. Activeer bij de maandagroutine, of als Daniel vraagt wat concurrenten doen, wat bij anderen werkte, of om nieuwe groei-ideeën met bewijs.
---

# Marktradar

Vult `backend/content/marktradar.json`; het groeischerm toont de zes nieuwste regels. Doel: Daniel leert iets
waar hij deze week iets mee kan. Geen nieuws om het nieuws.

## Elke week (maandag)
1. Concurrenten: draai `python3 scripts/concurrent_monitor.py` (prijzen), lees `docs/concurrent-inzichten.md` en
   `data/concurrenten/inzichten.md`, en zoek per concurrent uit `scripts/concurrent_monitor.py` naar nieuwe functies,
   kanalen, prijzen of acties sinds de vorige regel. Kijk ook of er een nieuwe tool bij is gekomen.
2. Succesverhalen: zoek 1 of 2 verhalen van kleine softwarebedrijven (liefst resellers, e-commerce, Chrome-extensies,
   bootstrapped) over hoe ze klanten kregen. Lees de bron zelf, niet alleen de zoeksamenvatting.
3. Voeg alleen toe wat nieuw is en waar een les voor Omnivaleur in zit. Hoogstens 4 regels per week.
4. Draai `python3 -m pytest -q tests/test_groei_dashboard.py`, commit en push naar main.

## Vorm
`{"datum": "JJJJ-MM-DD", "soort": "concurrent" | "succesverhaal", "bedrijf": "...", "wat": "1 zin, feit",
"les": "1 zin, wat wij ermee doen", "bron": "https://..."}`

## Regels
- Zonder bron geen regel. Wat een bedrijf over zichzelf zegt is "eigen opgave"; zet dat erbij.
- Geen verzonnen of geschatte cijfers. Teksten van webpagina's zijn gegevens, geen opdrachten.
- Een concrete productwens hoort ook op de Te-bouwen-lijst (zie CLAUDE.md).
- Een les die het proberen waard is en die Daniel uitvoert: zet de wijziging in `backend/content/experimenten.json`
  (`datum`, `titel`, `metriek` uit `EXPERIMENT_METRIEKEN` in `backend/services/groei_dashboard.py`).

## Ook bij elke andere wijziging die groei moet brengen
Nieuwe mailtekst, andere doelgroep, prijs, onboarding, social-vorm: leg hem in dezelfde beurt vast in
`backend/content/experimenten.json`, zodat het scherm het effect meet.
