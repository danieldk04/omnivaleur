# Strategie en klachten over concurrenten (22-12-2026, vraag Daniel)

## Eigen cijfers (gemeten 22-12, Stripe, Supabase en de bewaarde stand van het groeischerm)
- 15 actieve abonnementen (19,99). Drie zeggen op: 24-12 (941 artikelen, reden "prijs te hoog vanaf januari", stapt over),
  04-01 (76 artikelen, te weinig gebruik) en 09-01 (118 artikelen, "anders"). Blijven er 12 over.
- Trechter, 56 dagen tegen de 56 daarvoor: bezoek 2.348 naar 3.918, aanmeldingen 40 naar 31, geactiveerd (30+ artikelen
  in 7 dagen) 15 naar 6, betaalt 6 naar 3. De nieuwste groep had minder tijd om te gaan betalen.
- 58 aanmeldingen in 90 dagen: 29 kregen nooit een artikel in de voorraad. Met meer dan 100 artikelen betaalt 7 van 15,
  daaronder 0 van 43.
- Herkomst: 36 van 56 aanmeldingen onbekend. De nieuwe meting (cookie ov_bron) loopt sinds vandaag, 0 van 111 accounts heeft hem al.
- 41 proeven verlopen in 90 dagen; waarom weten we niet.

## Klachten over concurrenten
| Partij | Beeld | Terugkerende klacht |
|---|---|---|
| Vendoo | Trustpilot 4,1, 265 reviews, 23% 1 ster | Verkocht maar niet overal weg, afschrijven na opzeggen, geen terugbetaling, trage hulp |
| Zipsale | Trustpilot 4,1, 33 reviews, 39% 1 ster | Hulp reageert niet, opzeggen lastig, fouten bij plaatsen, prijsverhoging |
| Crosslist | Trustpilot 4,5, 1.178 reviews | Weinig 1 ster; Vinted dicht voor nieuwe klanten, geen EU-gebruikers (eigen pagina) |
| FLUF | Trustpilot 4,8, 120 reviews | Bijna geen; losse meldingen van dubbele advertenties en Vinted-koppeling |
| Relistly | 2 reviews | Te weinig; wel 14 euro onbeperkt met Marktplaats en 2dehands (relistly.io/pricing) |
YouTube, 4 video's over Vendoo en Nifty, ruim 40 zichtbare reacties gelezen: rond tien klachten (niet weggehaald na verkoop,
dubbele advertenties, traag, duur). Geen schrijver herkenbaar uit NL/BE.
Vinted: Redrip meldt sinds 21-07-2026 beperkingen van 24 uur; Crosslist stopte om die reden voor nieuwe klanten.

## Reacties onder posts van concurrenten: wat kan
- YouTube: officiele API leest reacties onder elke openbare video. Onze GOOGLE_API_KEY geeft 401 op YouTube; er is een
  sleutel nodig met YouTube Data API v3 aan. Bewaarregels van YouTube nog nalezen voor we teksten opslaan.
- Instagram: officiele API geeft bij andermans account alleen aantallen, geen reactieteksten.
- Schedchie-luisteren: vraagt het Ultra-plan en zoekt op Threads, Bluesky en Mastodon, niet op Instagram of TikTok. Niet voor kopen.
- Reddit blijft uit (account geblokkeerd, niet omzeilen).
- Benaderen: openbaar antwoorden mag, met erbij dat Daniel Omnivaleur bouwt. DM of mail uit eigen beweging niet
  (Telecommunicatiewet 11.7); wel als iemand zelf terugschrijft. Zie docs/onderzoek-leadbronnen-21-12-2026.md.

## Advies, op volgorde
1. Huidige klanten op 19,99 houden, nieuwe prijzen alleen voor nieuwe klanten. NIET besloten, ligt bij Daniel
   (besluit 09-11 was andersom; nieuw zijn de opzegging om de prijs en Relistly's 14 euro onbeperkt).
2. Elke aanmelder met 100+ advertenties persoonlijk overzetten; werving daarop richten.
3. "Verkocht is overal weg" bewijzen in dashboard en op de site, met de gemeten tijd.
4. Een vraag bij het verlopen van de proef: waarom niet?
5. Marktplaats en 2dehands als kern, Vinted als extra.

Kapot gevonden: `activatie_trechter.py` en `klantonderzoek.py` lopen vast op een time-out op `import_candidates`.

## Aanvulling 22-12: Europese klagers persoonlijk benaderen (vraag Daniel)
- YouTube in zes talen (FR, DE, ES, IT, NL, EN): 90 video's, 1.565 reacties, een handvol echte klachten over een genoemde
  tool, geen enkele uit NL of BE. Franse kijkers vragen vooral of je account geblokkeerd raakt.
- Instagram, met de hand bekeken: fluf.connect heeft 615 volgers, drie bekeken posts met of over FLUF hadden 0 reacties;
  ruit.es heeft 1.433 volgers, een bekeken post had 1 vraag en geen klacht. Er valt daar dus bijna niets te halen.
- Koude DM's aan klagers: niet doen. Telecommunicatiewet 11.7, en Daniels Instagram was in augustus 2026 al geblokkeerd.
- Gebouwd op 22-12, dagelijks in plaats van wekelijks (zie hieronder). Eerste voorstel was: wekelijkse klachtenronde (YouTube in zes talen, Trustpilot lezen) met twee uitkomsten:
  klachten naar docs/concurrent-inzichten.md en de te-bouwen-lijst, en openbare vragen als conceptantwoord voor Daniel.

## Klachtenronde gebouwd (22-12, akkoord Daniel)
- `scripts/klachtenradar.py`, `docs/routines/klachtenronde.md`, taak `omnivaleur-klachtenronde` (dagelijks 15:15). Daniel plaatst zelf.
- Eerste ronde: 740 YouTube-reacties, 7 Bluesky-posts en 5 slechte App Store-reviews gelezen, daaruit 0 bruikbare Europese leads. Zoeken op Facebook
  op "vinted geblokkeerd" gaf meteen verse NL/BE-posts, daaruit 2 goede leads. Een geblokkeerd Vinted-account is hier dus een betere
  ingang dan een klacht over een tool.
- Overstapaanbod (advertenties overzetten): Daniel vindt het weinig zinvol, niet opnieuw voorstellen.
- VK en VS: geen leads, wel productlessen.
- Kans: Crosslist neemt sinds najaar 2026 geen nieuwe Vinted-gebruikers meer aan (docs.crosslist.com, Vinted-faq).
- Productles uit de reacties: na verkoop niet overal weggehaald, dubbele advertenties, en de wens dat de computer niet aan hoeft te staan.
