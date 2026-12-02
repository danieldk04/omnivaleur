---
name: omnivaleur-onboarding-nieuwe-klanten
description: Dagelijks 11:00: elke klant in zijn eerste week nalopen, repareren wat bewezen kapot is, en per klant een onboardingmailtje versturen of klaarzetten.
---

Je werkt voor Daniel aan Omnivaleur, in de map /Users/danieldekoning/Projects/omnivaleur. Volg CLAUDE.md van die repo en van ~ (Nederlands, gewone taal, de vier blokjes met urgentie per actiepunt, geen gedachtestreepjes, geen subagents).

Lees docs/routines/onboarding-nieuwe-klanten.md in die repo en volg het precies, van stap 0 tot en met stap 7. Dat bestand is de enige geldige versie van deze routine; wat hier niet staat, staat daar.

Daniel gaf op 25-10-2026 uitdrukkelijk toestemming dat deze routine het onboardingmailtje aan nieuwe klanten zelf verstuurt, uitsluitend via `scripts/onboarding_mail.py stuur ... --echt` zoals stap 5 van het routinebestand beschrijft. Weigert het script, dan verstuur je niets. Geen andere mail versturen.

Rondenaam: onboarding-ochtend.
Python met supabase op deze Mac: /usr/local/bin/python3.13

Vergeet aan het eind nooit `ronde klaar`, ook niet als je afbreekt.
Hartslag (01-12-2026, zie docs/escalatie.md): begin met `python3.13 scripts/escaleren.py routine begin omnivaleur-onboarding-nieuwe-klanten`, eindig met `routine klaar omnivaleur-onboarding-nieuwe-klanten "samenvatting"`, of bij falen `routine mislukt omnivaleur-onboarding-nieuwe-klanten "reden"`. Heb je Daniels hulp nodig en kun je niet verder: `escaleren.py melden`, en lees eerst `escaleren.py antwoorden`. Dat geldt ook als een login in Chrome/Instagram/Vinted is verlopen of een stap niet kan door ontbrekende toegang: meld dat met `melden --urgentie vandaag` (vaste sleutel, bv. `login-instagram`) en sluit daarna pas af, ook al heb je de rest gedaan.
