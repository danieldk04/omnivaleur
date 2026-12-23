# Mailsjablonen voor Daniel (kopieer, vul in, pas aan)

Aangelegd 28-11-2026 op verzoek van Daniel, zodat hij simpele reacties zelf kan sturen zonder Claude te vragen.
Bron: de vormregels en sjablonen die al in [schrijfstijl-daniel.md](schrijfstijl-daniel.md) staan (daar blijft de
leerlog; hier staan alleen kant-en-klare teksten).

**Waar staat dit:** dit bestand in de repo (bron, reist mee naar de tweede ontwikkelaar en naar elke Claude-sessie),
een kopie als Google Doc "Mailsjablonen" in de Drive-map Omnivaleur (om snel uit te kopiëren), en dezelfde teksten als
sjablonen in Zoho Mail (kiezen in het mailvenster). Verandert een tekst, pas dan de repo aan; Claude werkt de kopie in
Drive bij.

**Regels voor Claude:** schrijf een conceptmail aan een klant eerst vanuit het sjabloon dat past en wijk er alleen af
als de situatie dat vraagt. Pas dit bestand aan als Daniel een sjabloon structureel verandert of als de leerroutine
een tekst meerdere keren op dezelfde manier ziet aanpassen. Prijzen en kanalen: controleer ze tegen
`klantenservice-brein.md` voor je ze invult.

**Invulplekken** staan tussen `<haken>`. Vaste vorm (uit de stijlregels): platte tekst, "je" en nooit "u", niet vaker
dan één ":)" per mail, geen ":)" bij een fout van ons, nooit "sorry" of "ligt aan ons". De link staat los met een
spatie voor de punt. Lege regel tussen "Groetjes," en "Daniel".

---

## 1. Videomail (na een reactie op de koude mail)

Onderwerp: Re: <onderwerp van de koude mail>

```
Hi <Voornaam>,

Dank voor je reactie! Via deze link kan je de video bekijken: https://omnivaleur.com/mp .

Het duurt 2 minuutjes. Ik ben benieuwd wat je ervan vindt! Laat gerust weten als je naar aanleiding van de video nog vragen hebt.

Groetjes,

Daniel
```

Gebruik altijd de korte link `/mp`, niet `/mp-video` (de lange telt in Analytics als "direct"). Begin nooit direct met de
link. Is de klant een bedrijf, schrijf dan "jullie". Heeft de klant een bezwaar genoemd, begin dan met een zin die dat
erkent ("Dat snap ik helemaal :)") in plaats van "Dank voor je reactie!". Zin erbij als je wilt: "Volledig vrijblijvend natuurlijk."

## 1b. Persoonlijke pagina (standaard sinds 23-12-2026)

Vraagt iemand om de video of meer uitleg, stuur dan altijd zijn persoonlijke pagina; de video staat daar ook op (Daniel,
23-12-2026). Maak hem met `python3.13 scripts/voorraadpagina.py maak <adres> --voornaam <Voornaam> --naam "<Winkelnaam>"`.
Lees eerst de mailwisseling en controleer de winkelnaam. Stelde de lead zelf een vraag, zet die dan bovenaan de
pagina met `--vraag "vraag => antwoord"` (mag vaker); antwoord volgens `docs/klantenservice-brein.md`, nooit gokken. Geeft het script geen link, dan pas sjabloon 1.

```
Hi <Voornaam>,

Dank voor je reactie! Ik heb een pagina voor je gemaakt met een paar van je eigen advertenties. Daar zie je hoe Omnivaleur voor jouw aanbod werkt, en de video staat er ook op: <link> .

De eerste 7 dagen zijn gratis. Ik ben benieuwd wat je ervan vindt!

Groetjes,

Daniel
```

Dit sjabloon staat bewust niet in Zoho of de Google Doc: de link is per persoon anders.

## 2. Vraag om meer uitleg (geen video nodig)

```
Hi <Voornaam>,

Dank voor je bericht. <Antwoord in één of twee zinnen.>

Omnivaleur werkt met Marktplaats, 2dehands, Vinted, eBay, FB Marketplace, Shopify en WooCommerce. De eerste 7 dagen zijn gratis, je kunt direct een account maken: https://omnivaleur.com .

Laat gerust weten als je vragen hebt, dan kijk ik met je mee!

Groetjes,

Daniel
```

Noem de volledige kanalenlijst alleen als de klant ernaar vraagt of het ter zake is. Bij een klant die al meedenkt
schrap je de gratis-proefzin en de link.

## 3. Het kan nog niet (kanaal of functie die we niet hebben)

```
Hi <Voornaam>,

Dank voor je bericht. <Kanaal of functie> kan op dit moment (nog) niet in Omnivaleur. Ik heb het als wens genoteerd, meerdere klanten vroegen er al om, maar een datum kan ik er nog niet bij geven.

Wel kan je nu al <wat wel kan, met de kanalen waar het op werkt>.

Laat gerust weten als je daar hulp bij wilt, dan kijk ik met je mee.

Groetjes,

Daniel
```

Altijd zacht formuleren met "nog" en "(nog) niet", en eerst zeggen wat wel kan. Niet afraden en geen datum beloven.
Zet de wens ook in de te-bouwen-lijst.

## 4. De klant zegt nee (particulier)

```
Hi <Voornaam>,

Dank voor je reactie. Ik haal je uit de lijst en mail je hier niet meer over. Mag ik nog één vraag stellen? Puur uit interesse en ter verbetering van het platform: wat zorgde ervoor dat het niets voor je was?

Veel succes met de verkoop!

Groetjes,

Daniel
```

## 5. De klant zegt nee (bedrijf, "jullie")

```
Hi,

Dank voor jullie reactie. Ik zal jullie hier niet meer over mailen. Veel succes met de verkoop!

Groetjes,

Daniel
```

Bij een bedrijf geen waarom-vraag.

## 6. Prijs (alleen als erom gevraagd wordt)

```
Hi <Voornaam>,

Dank voor je bericht. <Plan> kost <prijs> per maand en je kunt het eerste 7 dagen gratis proberen: https://omnivaleur.com . Je kunt maandelijks opzeggen.

Laat gerust weten als je vragen hebt :)

Groetjes,

Daniel
```

Controleer prijs en plannen eerst in `klantenservice-brein.md` (de plannen veranderen, zie
`aankondiging-nieuwe-plannen.md`). Geen "excl. btw".

## 7. Afspraak of meetlink (kort)

```
Hi <Voornaam>,

Prima! Je kunt hier een moment kiezen dat jou uitkomt: <afsprakenlink> .

Groetjes,

Daniel
```

Korte planningsmails schrijf je in 2 tot 3 regels. Aanhef mag ook weg als het gesprek al loopt.

## 8. Opvolging na een reparatie (fout van ons)

```
Hi <Voornaam>,

<Wat nu anders is, in gewone taal, met aantal of versienummer.> Je hoeft er zelf niets voor te doen, ververs alleen de pagina met Command Shift R.

Laat me weten als je wilt dat ik verder nog ergens meekijk!

Groetjes,

Daniel
```

Bij een fout of storing van ons: kort, geen ":)" in het slot, geen "Goed nieuws:" en geen bedankzin vooraan. Het gaat direct
over wat er nu werkt. Zonder schuldwoorden (zie CLAUDE.md, "Geen schuld aantrekken").

## 9. Review vragen aan een vaste gebruiker

```
Hi <Voornaam>,

Ik kwam net je account tegen: je bent al <ruim een maand / aantal artikelen> bij ons. Zou je een korte review willen achterlaten? Dat helpt ons enorm: <Trustpilot-link> .

Geen verplichting natuurlijk. Alvast super bedankt! :)

Groetjes,

Daniel
```

---

## Wat je altijd nog even langsloopt voor je verstuurt

- Staat de voornaam goed, en is de klant een particulier of een bedrijf (je of jullie)?
- Klopt de link (`/mp`) en staat er een spatie tussen de link en de punt?
- Engelstalige klant: antwoord in het Engels, kort, met "Hi <Name>," en "Best," (zie schrijfstijl-daniel.md).
- Maximaal één ":)", en geen bij een fout van ons.
