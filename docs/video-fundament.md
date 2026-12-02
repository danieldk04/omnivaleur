# Video-fundament: hoe we echt bewegende animatie maken (02-12-2026)

Opdracht van Daniel: een fundament voor de komende weken en maanden dat werkt, gratis, bewegend, met variatie in animatiestijl. Bronnen zijn blogs en repo-pagina's, geen onafhankelijke metingen; cijfers zijn richtwaarden. Alles wat hieronder "bewezen" heet, hebben we zelf getest.

## Wat bewezen werkt
- **Google Flow, Veo 3.1 Lite** (flow.google.com, Google-account in Chrome Browser 1). Prompt in het agent-vak, Return, "Goedkeuren". 8 s verticale clip met beweging, gezichten, lipsync en geluid, ca. 90 s, 10 van 50 gratis dagcredits (Google-help: 50 per dag, geen overdracht). Proef 02-12: Ghibli-oma en kleinzoon, mond en camera bewegen. Nog niet bewezen: stemconsistentie en personageconsistentie over meerdere clips, en of de stem goed klinkt.
- **Lokale beelden** (mflux Z-Image-Turbo, ca. 75 s per beeld): bruikbaar voor sleutelbeelden en personagebladen, niet voor beweging.
- **Montage lokaal** (ffmpeg, PIL): bijschriften, dashboardkaarten, eindkaart, muziek, loudnorm. Het poppenspel (`puppet.py`) blijft alleen als noodoplossing voor inserts.

## Onderzocht en verworpen of nog niet gekozen
| Route | Oordeel |
|---|---|
| Lokaal Wan 2.2 14B op M1 Max | 82 min per 2 s (bron: lilting.ch). Onbruikbaar. |
| Lokaal LTX-2 GGUF op M1 Max | ca. 7 min per 2 s (zelfde bron); LTX-2.5 MLX 4 s in ca. 10 min op M3 Max 128 GB. Te traag voor een weekvolume; HF-download was bij ons 1 MB/s. |
| Gratis Colab/Kaggle T4 met WanGP | Past alleen Wan 2.2 5B (FastWan) op 480p; sessies verlopen. Mogelijk als vangnet, niet als fundament. |
| Open-source lipsync (InfiniteTalk, MuseTalk, LatentSync) | Alleen met GPU (cloud); gedrag op cartoon-gezichten onbekend. Pas testen als Flow-lipsync tegenvalt. |
| Kling, Hailuo, Dreamina/Seedance, Hedra | Dagcredits of freemium, bedragen verschillen per bron; account aanmaken mag van Daniel (02-12) als Flow tegenvalt. Niet getest. |

## Voorgesteld fundament
1. **Motor: Flow (Veo 3.1 Lite).** Een video van ca. 20 s is 2 tot 3 clips = 20 tot 30 credits. Eén dag credits is dus 1 tot 2 video's. Per week 3 tot 5 video's lukt alleen door over meerdere dagen te genereren (kleine dagelijkse taak) of door een betaald abonnement (kosten, beslissing Daniel).
2. **Stijlbijbel:** vijf vaste stijlen als promptblok (Ghibli-anime, klei, Pixar-3D, vlakke vector, stripboek), per video een ander personagepaar en decor. Personage vastleggen via een sleutelbeeld (mflux) als "ingrediënt" in Flow (de sectie Personages bestaat) zodat het gezicht over clips gelijk blijft; testen.
3. **Montage:** clips downloaden, aan elkaar knippen, bijschriften, dashboardkaart op het productmoment, eindkaart, muziek en loudnorm lokaal. Dialoog en verhaal volgen `docs/routines/social-videos.md` (Engels) of `social-videos-nl.md` (Nederlands); één idee, haak in 2 s, 15 tot 25 s.
4. **Vangnet:** Kling/Hailuo/Dreamina (daniel gaf toestemming voor accounts), anders Colab met WanGP.
5. **Besluitregel:** na de eerste twee volledige video's telt Daniels oordeel over beweging, stem en consistentie. Daarna pas het weekritme vastleggen.

## Valkuilen (Flow)
- Welkom-, privacy- en wat-is-nieuw-vensters moeten bij de eerste keer worden doorgeklikt; privacy-tekst eerst naar beneden scrollen. Marketingmails en gebruikersonderzoek uit laten.
- Het venster van Chrome verandert van grootte; gebruik `find` voor refs in plaats van vaste coördinaten.
- Genereren vraagt een bevestiging per clip ("Goedkeuren"); kost vooraf zichtbaar.

## Resultaat eerste volledige Flow-video (02-12-2026)
Engelse oma-zolder, 3 clips van 8 s in één agent-sessie ("zelfde personages, zelfde stijl, zelfde stemmen"): personages en stem bleven herkenbaar gelijk, lipsync en beweging goed; Flow schreef zelfs "Omnivaleur 7 days free" leesbaar op de telefoon. Totaal 30 credits (ca. 2 min per clip). Download: menu naast de deelknop, 720p (1080p en 4K vragen een abonnement); na openen van het menu 2 s wachten voor de klik, anders mislukt de download. Montage: `scripts/video/assemble_flow.py` (clips aan elkaar, whisper-woordtijden via faster-whisper in `~/cut-venv` met numpy-invoer, bijschriften, dashboardkaart bij het woord Omnivaleur, eindkaart, loudnorm; -14,6 LUFS). Geleverd: `~/Downloads/omnivaleur-en-week49/`.
Daniels extra bron (02-12): YouTube "I Made VIRAL Animation Videos Using Claude Code (FREE Plugin)" (Grow With Kaz) is een 3D Three.js-aanpak via Claude Code, dezelfde familie als onze afgekeurde blokkerige 3D; de plugin zit achter een shorturl en een Skool-betaalmuur en is niet geïnstalleerd (onbekende bron). Zijn PDF "2D Niche Prompt for Claude" is een scriptprompt (ScriptForge) voor 3-4 minuten lange feitelijke YouTube-video's, geen animatietool.
