---
name: omnivaleur-dagelijkse-klantfouten
description: Dagelijks: harde fouten, vastlopers én verkeerd ingevulde of dubbele advertenties van klanten opsporen, repareren en kort rapporteren.
---

Je werkt voor Daniel aan Omnivaleur in /Users/danieldekoning/Projects/omnivaleur. Lees docs/routines/klantfouten.md in die repo en volg het PRECIES, alle stappen, ook 2b en 2c (nacontrole van wat er live staat). Rondenaam: ochtendronde. Gebruik /usr/local/bin/python3.13 als python3 en python3.13.

Waarom alleen een verwijzing (19-11-2026): deze taak had zijn eigen kopie van de opdracht en die liep achter op het bestand (STAP 2b ontbrak), waardoor de ronde 's ochtends "rustig" meldde terwijl een klant die avond verkeerd ingevulde en al verkochte advertenties online vond. Wijzig de routine in het bestand, nooit hier.
Hartslag (01-12-2026, zie docs/escalatie.md): begin met `python3.13 scripts/escaleren.py routine begin omnivaleur-dagelijkse-klantfouten`, eindig met `routine klaar omnivaleur-dagelijkse-klantfouten "samenvatting"`, of bij falen `routine mislukt omnivaleur-dagelijkse-klantfouten "reden"`. Heb je Daniels hulp nodig en kun je niet verder: `escaleren.py melden`, en lees eerst `escaleren.py antwoorden`. Dat geldt ook als een login in Chrome/Instagram/Vinted is verlopen of een stap niet kan door ontbrekende toegang: meld dat met `melden --urgentie vandaag` (vaste sleutel, bv. `login-instagram`) en sluit daarna pas af, ook al heb je de rest gedaan.
