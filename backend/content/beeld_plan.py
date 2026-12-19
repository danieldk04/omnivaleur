"""
Welk onderwerpbeeld bij welk artikel hoort (zie scene_hero.py).

Alle tekst in een beeld komt uit het artikel zelf (de korte samenvatting bovenaan),
nooit uit eigen verzinsels: staat een getal of stap niet in het artikel, dan staat hij
hier ook niet. Per artikel een Engelse en Nederlandse variant; de Nederlandse tweeling
van een artikel krijgt zijn eigen beeld met Nederlandse tekst.

Sleutel = Engelse slug. Waarde = (scene, en-params, nl-params).
"""
from __future__ import annotations

DAGEN_EN = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
DAGEN_NL = ["Ma", "Di", "Wo", "Do", "Vr", "Za", "Zo"]
GOED_TIJD = [(i, 3) for i in range(5)] + [(5, 1), (6, 1)]
# Engels sinds 19-12: zondagavond en zaterdagochtend, vrijdagmiddag (gelijk aan het artikel).
GOED_TIJD_EN = [(0, 3), (1, 3), (2, 3), (3, 3), (4, 2), (5, 1), (6, 1), (6, 3)]
BLOKKEN = ["06–09", "09–11", "11–18", "18–21", "21–24"]

PLAN: dict[str, tuple[str, dict, dict]] = {
    "best-time-to-post-on-vinted": ("heatmap",
        dict(kicker="Posting times", kop="When buyers are online", dagen=DAGEN_EN, blokken=BLOKKEN, goed=GOED_TIJD_EN,
             label="Sunday 19:00–21:30 · Mon–Thu 19:00–21:00"),
        dict(kicker="Plaatstijden", kop="Wanneer kopers online zijn", dagen=DAGEN_NL, blokken=BLOKKEN, goed=GOED_TIJD,
             label="Doordeweeks 18:00–21:00 · weekend 09:00–11:00")),
    "how-to-cancel-an-order-on-vinted": ("telefoon",
        dict(kicker="Vinted seller guide", kop="Cancel an order", app="Vinted", scherm="Conversation",
             stappen=["Open the conversation", "Tap the details icon", "Cancel the order"],
             uitkomst="Cancel without automatic negative feedback"),
        dict(kicker="Vinted verkopersgids", kop="Een bestelling annuleren", app="Vinted", scherm="Gesprek",
             stappen=["Open het gesprek", "Tik op het detailicoon", "Annuleer de bestelling"],
             uitkomst="Annuleren zonder automatische negatieve beoordeling")),
    "belgian-tax-rules-for-selling-on-vinted": ("drempel",
        dict(kicker="Belgium · DAC7", kop="When Vinted reports you", a=("30", "sales"), b=("€2,000", "per year"), of="OR",
             onder="Reported to the Belgian tax authorities"),
        dict(kicker="België · DAC7", kop="Wanneer Vinted je meldt", a=("30", "verkopen"), b=("€2.000", "per jaar"), of="OF",
             onder="Gemeld aan de Belgische belastingdienst")),
    "dac7-vinted-reporting-rules-netherlands": ("drempel",
        dict(kicker="Netherlands · DAC7", kop="When Vinted reports you", a=("30", "sales"), b=("€2,000", "per year"), of="OR",
             onder="Reported to the Belastingdienst"),
        dict(kicker="Nederland · DAC7", kop="Wanneer Vinted je meldt", a=("30", "verkopen"), b=("€2.000", "per jaar"), of="OF",
             onder="Gemeld aan de Belastingdienst")),
    "how-to-create-bundles-on-vinted": ("telefoon",
        dict(kicker="Vinted guide", kop="Make a bundle", app="Vinted", scherm="Seller profile",
             stappen=["Open the seller's profile", "Press Create bundle", "Add the items", "Review and buy"]),
        dict(kicker="Vinted gids", kop="Een bundel maken", app="Vinted", scherm="Verkopersprofiel",
             stappen=["Open het profiel", "Tik op Shop", "Kies Bundel maken", "Vraag de bundel aan"])),
    "marktplaats-fees-explained": ("kosten",
        dict(kicker="Marktplaats 2026", kop="What is free, what costs", gratis="Free", betaald="Paid",
             rijen=[("Clothing and books", True, "Free to list"),
                    ("Phones and laptops", False, "Free for the first one or two ads"),
                    ("Promotion", False, "Optional: Omhoogplaatsen, Dagtopper")]),
        dict(kicker="Marktplaats 2026", kop="Wat gratis is, wat kost", gratis="Gratis", betaald="Betaald",
             rijen=[("Gewone advertentie", True, "Geen plaatsingskosten in de meeste rubrieken"),
                    ("Meer zichtbaarheid", False, "Top-adverteerders en Omhoogplaatsen"),
                    ("Admarkt-bieden", False, "Zakelijke verkopers betalen per klik")])),
    "shopify-to-vinted-crosslisting": ("koppeling",
        dict(kicker="Crosslisting", kop="Shopify to Vinted", van=["Shopify"], naar=["Vinted"],
             zin="Your catalogue arrives as Vinted drafts, with stock and price kept roughly aligned"),
        dict(kicker="Crosslisten", kop="Shopify naar Vinted", van=["Shopify"], naar=["Vinted"],
             zin="Je catalogus komt als Vinted-concepten binnen, voorraad en prijs lopen ongeveer gelijk")),
    "marktplaats-to-vinted": ("koppeling",
        dict(kicker="Crosslisting", kop="Marktplaats to Vinted", van=["Marktplaats"], naar=["Vinted"],
             zin="Connect both accounts, then remap categories and shipping"),
        dict(kicker="Crosslisten", kop="Marktplaats naar Vinted", van=["Marktplaats"], naar=["Vinted"],
             zin="Koppel beide accounts en zet rubrieken en verzending om")),
    "vinted-to-ebay": ("koppeling",
        dict(kicker="Crosslisting", kop="Vinted to eBay", van=["Vinted"], naar=["eBay"],
             zin="Export your item data, adapt titles and shipping policies, then publish"),
        dict(kicker="Crosslisten", kop="Vinted naar eBay", van=["Vinted"], naar=["eBay"],
             zin="Exporteer je artikelen, pas titels en verzendbeleid aan en publiceer")),
    "second-hand-sales-tax-belgium": ("vergelijk",
        dict(kicker="Belgium", kop="Do you owe tax?",
             links=dict(naam="Occasional", punten=["Private sales", "No tax to pay"]),
             rechts=dict(naam="Regular", punten=["Register as self-employed", "VAT above €25,000"])),
        dict(kicker="België", kop="Betaal je belasting?",
             links=dict(naam="Af en toe", punten=["Privéverkoop", "Geen belasting"]),
             rechts=dict(naam="Regelmatig", punten=["Zelfstandige worden", "BTW boven €25.000"]))),
    "omnivaleur-vs-sellraze": ("vergelijk",
        dict(kicker="Comparison", kop="Two crosslisters, two markets",
             links=dict(naam="Omnivaleur", punten=["Vinted, Marktplaats, 2dehands", "eBay, Etsy, Shopify"]),
             rechts=dict(naam="SellRaze", punten=["US marketplaces", "Built for the US market"])),
        dict(kicker="Vergelijking", kop="Twee crosslisters, twee markten",
             links=dict(naam="Omnivaleur", punten=["Vinted, Marktplaats, 2dehands", "eBay, Etsy, Shopify"]),
             rechts=dict(naam="SellRaze", punten=["Amerikaanse marktplaatsen", "Gebouwd voor de VS"]))),
    "how-to-change-shipping-options-on-vinted": ("telefoon",
        dict(kicker="Vinted guide", kop="Change shipping options", app="Vinted", scherm="Your listing",
             stappen=["Open your item page", "Tap the three dots", "Select edit", "Toggle your parcel size"]),
        dict(kicker="Vinted gids", kop="Verzendopties wijzigen", app="Vinted", scherm="Je advertentie",
             stappen=["Open je artikel", "Tik op de drie puntjes", "Kies bewerken", "Wijzig het pakketformaat"])),
    "how-to-price-second-hand-items": ("prijs",
        dict(kicker="Pricing", kop="Price it right", groot="−30–50%", klein="off the original retail price",
             stappen=["Check real sold listings", "Count fees and shipping", "Leave a 10% buffer"]),
        dict(kicker="Prijzen", kop="Prijs het goed", groot="−30–50%", klein="van de nieuwprijs",
             stappen=["Kijk naar echt verkochte items", "Reken fees en verzending mee", "Laat 10% marge voor afdingen"])),
    "how-to-use-marktplaats-in-english": ("vertaling",
        dict(kicker="Marktplaats", kop="No English setting?", balk="Auto-translate in Chrome or Safari",
             paren=[("Bieden", "Bid"), ("Verzenden", "Shipping"), ("Kopersbescherming", "Buyer Protection")]),
        dict(kicker="Marktplaats", kop="Geen Engelse taal?", balk="Automatisch vertalen in Chrome of Safari",
             paren=[("Bieden", "Bid"), ("Verzenden", "Shipping"), ("Kopersbescherming", "Buyer Protection")])),
    "how-does-marktplaats-buyer-protection-work": ("bewaarrekening",
        dict(kicker="Marktplaats", kop="Where your money waits", koper="Buyer", midden="Secure escrow", verkoper="Seller",
             stappen=["Buyer pays", "Held securely", "Released after receipt"]),
        dict(kicker="Marktplaats", kop="Waar het geld wacht", koper="Koper", midden="Veilige bewaarrekening", verkoper="Verkoper",
             stappen=["Koper betaalt", "Veilig bewaard", "Vrij na ontvangst"])),
    "how-to-photograph-clothes-for-vinted": ("foto",
        dict(kicker="Vinted photos", kop="Light and angles", licht="Natural daylight", vlak="Neutral wall"),
        dict(kicker="Vinted foto's", kop="Licht en hoeken", licht="Daglicht", vlak="Neutrale muur")),
    "how-to-get-more-views-on-vinted": ("bereik",
        dict(kicker="Vinted views", kop="Get seen", label="What lifts your views",
             factoren=["Exact brand titles", "Bright daylight photos", "Post 18:00–21:00", "Multi-platform"]),
        dict(kicker="Vinted weergaven", kop="Word gezien", label="Wat je weergaven verhoogt",
             factoren=["Exacte merktitels", "Foto's in daglicht", "Plaats 18:00–21:00", "Meerdere platforms"])),
    "how-to-create-a-bundle-on-ebay-for-resellers": ("vergelijk",
        dict(kicker="eBay", kop="No bundle button",
             links=dict(naam="Multi-quantity lot", punten=["Identical items", "One listing"]),
             rechts=dict(naam="Manual listing", punten=["Mixed items", "One combined listing"])),
        dict(kicker="eBay", kop="Geen bundelknop",
             links=dict(naam="Partij met aantal", punten=["Identieke artikelen", "Eén advertentie"]),
             rechts=dict(naam="Handmatige advertentie", punten=["Verschillende artikelen", "Eén gecombineerde advertentie"]))),
    "sneaker-reselling-automation-platforms": ("koppeling",
        dict(kicker="Sneakers", kop="Sell everywhere at once", van=["Vinted", "Marktplaats"], naar=["eBay", "Shopify"],
             zin="Listings, prices and inventory synced across marketplaces"),
        dict(kicker="Sneakers", kop="Overal tegelijk verkopen", van=["Vinted", "Marktplaats"], naar=["eBay", "Shopify"],
             zin="Advertenties, prijzen en voorraad gelijk over alle marktplaatsen")),
    "clothing-reselling-automation-tools": ("koppeling",
        dict(kicker="Clothing", kop="One catalogue, every channel", van=["Vinted", "Marktplaats"], naar=["eBay", "Etsy", "Shopify"],
             zin="Cross-list items and sync size and colour variants"),
        dict(kicker="Kleding", kop="Eén catalogus, elk kanaal", van=["Vinted", "Marktplaats"], naar=["eBay", "Etsy", "Shopify"],
             zin="Crosslist artikelen en houd maat- en kleurvarianten gelijk")),
}

# Welke app-screenshot (frontend/assets/dashboard/) echt past bij een verkopersgids.
# Alles wat hier niet staat, haalt scripts/beeld_toepassen.py uit pillar-B-artikelen weg:
# de oude zoeklogica matchte losse woorden ("list" in "listing") en zette bij een
# artikel over annuleren een scherm over het herlanceren van advertenties.
APP_SCREENSHOTS: dict[str, list[str]] = {
    "how-to-price-second-hand-items": ["/assets/dashboard/margin-calculator.webp"],
    "marktplaats-fees-explained": ["/assets/dashboard/margin-calculator.webp"],
    "belgian-tax-rules-for-selling-on-vinted": ["/assets/dashboard/analytics-revenue.webp"],
    "dac7-vinted-reporting-rules-netherlands": ["/assets/dashboard/analytics-revenue.webp"],
    "second-hand-sales-tax-belgium": ["/assets/dashboard/analytics-revenue.webp"],
}

# Echte schermafbeeldingen van openbare hulppagina's van een platform, als bewijs bij de uitleg
# (15-12-2026, Daniel: "foto's van daadwerkelijk formulieren van Vinted of Marktplaats, indien gepast").
# Alleen openbare pagina's zonder inlog of persoonsgegevens, bijgesneden tot het stuk dat het
# artikel uitlegt, altijd met bronvermelding en link. Per sleutel (Engelse slug) een of meer.
BRON_SCREENSHOTS: dict[str, dict] = {
    "how-to-cancel-an-order-on-vinted": dict(
        naam="vinted-help-annuleren", url="https://www.vinted.com/help/58-canceling-an-order",
        clip=(420, 270, 840, 262), bron="Vinted Help Center, “Cancelling an order”",
        alt_en="Vinted Help Center page “Cancelling an order” with the three steps: open the conversation, press the info symbol, choose Cancel order",
        alt_nl="Hulppagina van Vinted “Cancelling an order” met de drie stappen: open het gesprek, tik op het infosymbool, kies Cancel order",
        cap_en="The steps as Vinted itself shows them (screenshot of the Vinted Help Center, 15 December 2026).",
        cap_nl="De stappen zoals Vinted ze zelf toont (schermafbeelding van het Vinted Help Center, 15 december 2026)."),
    "how-to-set-holiday-mode-on-vinted": dict(
        naam="vinted-help-vakantiemodus", url="https://www.vinted.co.uk/help/33-using-holiday-mode",
        clip=(420, 270, 840, 410), bron="Vinted Help Centre, “Using holiday mode”",
        alt_en="Vinted Help Centre page “Using holiday mode”: go to Account settings, toggle Holiday mode, press Save",
        alt_nl="Hulppagina van Vinted “Using holiday mode”: ga naar Account settings, zet Holiday mode aan en druk op Save",
        cap_en="Holiday mode as described by Vinted (screenshot of the Vinted Help Centre, 15 December 2026).",
        cap_nl="Vakantiemodus zoals Vinted hem beschrijft (schermafbeelding van het Vinted Help Centre, 15 december 2026)."),
    "how-does-marktplaats-buyer-protection-work": dict(
        naam="marktplaats-kopersbescherming", url="https://www.marktplaats.nl/m/kopersbescherming",
        clip=(100, 370, 1080, 210), bron="Marktplaats, “Kopersbescherming”",
        alt_en="Marktplaats page “Kopersbescherming van Marktplaats” explaining buyer protection for buying and selling",
        alt_nl="Pagina “Kopersbescherming van Marktplaats” waarop Marktplaats uitlegt hoe de bescherming bij kopen en verkopen werkt",
        cap_en="How Marktplaats presents Buyer Protection (screenshot of marktplaats.nl, 15 December 2026).",
        cap_nl="Zo presenteert Marktplaats de Kopersbescherming (schermafbeelding van marktplaats.nl, 15 december 2026)."),
}
