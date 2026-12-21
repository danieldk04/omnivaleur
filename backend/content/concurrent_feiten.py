"""Geverifieerde feiten over één concurrent, voor de vergelijkingspagina's (pijler C).

Tot 03-12-2026 schreef het model een vergelijking alleen op de top 3 van Google en
zijn eigen kennis. Voor FLUF gaf dat niets: fluf.io rendert met JavaScript en de
zoekresultaten waren Reddit en forums. Daarom staat hier wat op de eigen pagina's
van de concurrent is gelezen, met datum, en een lijst van wat NIET vaststaat.
Het model mag alleen deze feiten als feit gebruiken, en moet bij "onbekend"
neutraal blijven.
"""

FLUF_GELEZEN = "03-12-2026"

ZOEK_FLUF = """SEARCH TARGETS for this page (people search "fluf alternatief", "fluf vs omnivaleur", "fluf connect ervaringen", "fluf connect prijs", "fluf marktplaats"):
- TITLE (max 60 characters) must contain "FLUF" and "Omnivaleur" and the word "alternative" or "vs"; META_DESCRIPTION (max 155 characters) must mention Marktplaats, 2dehands and euro pricing and say it is an honest comparison.
- The FAQ must answer, each in 2-4 sentences from the facts above only: "Is Omnivaleur a good FLUF Connect alternative for Marktplaats and 2dehands?", "How much does FLUF Connect cost (in pounds, and why a euro conversion shifts daily)?", "Does FLUF Connect work with Marktplaats and 2dehands?", "Is FLUF Connect available in Dutch?", "Does FLUF Connect have an app?", "What are FLUF Connect reviews like?".
- Do NOT explain WHY a 27-day relist interval was chosen, and do not claim what a free Marktplaats ad's visibility is; only state that Omnivaleur relists after 27 days. Do not invent numbers, customer counts or speed claims for Omnivaleur."""

FEITEN = {
    "fluf": {
        "naam": "FLUF Connect",
        "site": "fluf.io",
        "regel_valuta": "Prices are in GBP; never convert them to euros as if they were euro prices.",
        "bron": "fluf.io (pricing en homepage), wordpress.org/plugins/fluf-connect, nl-be.trustpilot.com/review/fluf.io",
        "gelezen": FLUF_GELEZEN,
        "zeker": [
            "Prijzen staan in Britse ponden: Free £0, Starter £9, Pro £29, Ultra £99 per maand, plus een Custom-plan op maat met WhatsApp-support.",
            "Free is handmatig crosslisten met een dagelijkse afkoelperiode (homepage: na 100 per dag), verkopen worden eens per dag gecontroleerd.",
            "Betaalde plannen hebben onbeperkt crosslisten, geen limiet op listings of marktplaatsen. Verkoopcontrole: Starter elke 90 minuten, Pro elke 60, Ultra elke 25.",
            "Op het kanalenoverzicht van fluf.io staan Marktplaats (Nederland), 2dehands (België) en Vinted (27 landen), naast onder meer eBay, Etsy, Depop, Facebook Marketplace, Shopify, WooCommerce, bol (alleen NL en BE), Amazon, Tradera, Kleinanzeigen, Wallapop en Whatnot. Vinted zit in elk plan; automatisch herplaatsen voor Vinted begint bij Pro. Sommige kanalen zijn alleen op uitnodiging of na aanvraag.",
            "FLUF werkt met een gratis browserextensie (Chrome, Edge, Firefox en Safari op Mac; abonnement nodig) en met een mobiele app voor iPhone, iPad en Android; Vinted en Facebook Marketplace draaien in de app via je eigen login. De app staat in 30 talen, waaronder Nederlands. Support loopt via WhatsApp, e-mail en chat in de app (de taal is niet vermeld).",
            "Functies volgens de site: een listing maken uit een foto met AI, bulkacties (prijs, tags of tekst voor duizenden listings), slim herplaatsen vanaf Pro, aanbiedingen accepteren, tegenbieden of weigeren, een verkocht artikel op de andere marktplaatsen weghalen, een mobiele app (App Store en Google Play).",
            "Teamleden kosten £20 per maand per lid, een extra winkel per marktplaats £10 per maand.",
            "Betaling met Visa, Mastercard of Amex via Stripe, opzeggen zonder contract of kosten.",
            "De WordPress-plugin (versie 1.1.1, 40+ actieve installaties) werkt alleen met WooCommerce.",
            "Trustpilot: 4,6 uit 72 reviews, 86% vijf sterren, 3% één ster (gelezen 03-12-2026). De website zelf is in het Engels; er is geen Nederlandse websiteversie gevonden.",
        ],
        "onbekend": [
            "Per marktplaats hoe de koppeling precies werkt: het kanalenoverzicht zegt alleen dat de meeste kanalen met een klik vanuit het dashboard koppelen en een paar via de eigen browser inloggen. Voor Marktplaats en 2dehands staat geen methode.",
            "Of FLUF Marktplaats en 2dehands even diep ondersteunt als wij (verlengen op vaste momenten, rubriekcontrole, bieden): dat staat nergens beschreven.",
            "Of de proefperiode bestaat: fluf.io noemt alleen 'Start free', de WordPress-pagina noemt 7 dagen voor £1 en tegelijk 'geen gratis plan'.",
            "Hoeveel marktplaatsen het precies zijn: fluf.io zegt 100+, de WordPress-pagina 50+.",
            "Jaarkorting: 40% (pricing-FAQ) tegenover 21% (homepage). Noem geen percentage.",
            "Of AI-listings onbeperkt zijn (homepage) of credits kosten (pricing). Noem het niet als onbeperkt.",
            "Of de support Nederlands spreekt, en of er in euro's gefactureerd wordt (de prijzen staan in ponden).",
            "Of Marktplaats-plaatsen in de praktijk goed werkt: er zijn geen onafhankelijke ervaringen gevonden.",
        ],
        "eigen_sterk": [
            "Marktplaats en 2dehands zijn bij Omnivaleur het hoofdwerk (FLUF noemt ze ook, maar zegt niet hoe diep): plaatsen, na 27 dagen verlengen, op vaste dagen en uren, en bij verkoop elders uit de rij halen.",
            "Dashboard, hulp, foutmeldingen en website zijn volledig Nederlands (en Engels) en de support is Nederlandstalig; bij FLUF is alleen de app Nederlands (website Engels).",
            "Prijs in euro's: Light €9,99 per maand tot 20 actieve artikelen, Pro €19,99; vanaf 1 januari 2027 komen daar Plus €29,99 (tot 1.500) en Ultra €49 (onbeperkt) bij. 7 dagen gratis proef, daarna maandelijks opzegbaar.",
            "Marge per kanaal, een overzicht van artikelen die blijven liggen met prijsadvies, rubriekcontrole op Marktplaats na het plaatsen, import van bestaande voorraad met rubriek, maat en merk.",
            "Negen gratis tools voor Nederlandse verkopers (kostenrekenaar, DAC7-check, btw-margeregeling, winstmarge, afprijsplanner).",
        ],
        "zoekdoelen": ZOEK_FLUF,
        "eigen_zwak": [
            "Geen mobiele app: plaatsen werkt alleen in Google Chrome op een computer met de Chrome-extensie (FLUF ook in Edge, Firefox en Safari, en vanaf een telefoon).",
            "AI-listing uit een foto is er nog niet.",
            "Geen teamaccounts, geen bulkbewerking van teksten naar alle kanalen (alleen prijs), geen automatisch biedingen versturen.",
            "Veel minder marktplaatsen: Marktplaats, 2dehands, Vinted, eBay, Shopify, WooCommerce, Facebook Marketplace (beta), Etsy volgt. FLUF dekt ook bol, Amazon, Tradera, Wallapop en Kleinanzeigen.",
            "Veel minder reviews en een kleiner merk dan FLUF.",
        ],
    },
    "crosslee": {
        "naam": "Crosslee",
        "site": "crosslee.app",
        "regel_valuta": "Prices are in euros.",
        "bron": "crosslee.app (EN en NL homepage met prijzen en FAQ), Chrome Web Store-vermelding van Crosslee",
        "gelezen": "03-12-2026",
        "zeker": [
            "Crosslee is een Chrome-extensie die een zoekertje dat je al online hebt uitleest en het formulier op de doelsite invult. Crosslee publiceert niet zelf: 'Crosslee vult het formulier in; jij kijkt het na en publiceert het zelf.' Op de vraag of Crosslee automatisch plaatst staat letterlijk: 'Nee'.",
            "Vijf sites: Vinted, 2dehands, 2ememain, Marktplaats en AutoScout24. Vinted is alleen bron: 'Door de beperkingen van Vinted kan je daar geen nieuwe zoekertjes plaatsen, maar je kan wel een Vinted-zoekertje overnemen.' Tussen 2dehands, 2ememain en Marktplaats werkt het in beide richtingen.",
            "Gratis: €0, 3 crossposts per maand, alle functies, geen creditcard nodig. Pro: €9,99 per maand (onbeperkt crossposten, voorrang bij support, altijd opzegbaar) of €79 per jaar (ongeveer €6,58 per maand).",
            "Werkt in Chrome via de Chrome Web Store; geen app en geen andere browsers genoemd. De website is in het Engels, Nederlands, Frans en Duits; de extensie zelf staat in de Web Store in het Engels, en verwerkt Nederlandse en Franse zoekertjes.",
            "Support via contact@crosslee.app. De Web Store noemt een ontwikkelaar in Brugge (België).",
            "De Chrome Web Store toonde op 03-12-2026: 30 gebruikers, geen beoordelingen, versie 1.5.4 van 4 november 2026.",
        ],
        "onbekend": [
            "Of Crosslee een verkocht artikel automatisch van andere sites haalt: niet vermeld op de gelezen pagina's. Zeg dat het niet beschreven staat, niet dat het niet kan.",
            "Of Crosslee bestaande voorraad in bulk kan importeren of meerdere zoekertjes tegelijk verwerkt: de beschrijving gaat uit van één zoekertje tegelijk; bulk wordt niet genoemd.",
            "Een proefperiode, betaalmethoden en sinds wanneer Crosslee bestaat: niet vermeld.",
            "Of de koppeling AutoScout24 naar Vinted kan: niet uitgesplitst.",
            "Wat het bedrijf verdient, hoeveel betalende klanten het heeft, en hoe goed het in de praktijk werkt: geen onafhankelijke bron gevonden. 30 gebruikers in de Web Store zegt niets over betalende klanten.",
        ],
        "eigen_sterk": [
            "Omnivaleur publiceert zelf op Marktplaats, 2dehands en Vinted (ook als bestemming) vanuit één overzicht; bij Crosslee kijkt en klikt de gebruiker bij elk zoekertje zelf.",
            "Een artikel wordt bij verkoop op één kanaal elders weggehaald, en Marktplaats en 2dehands worden na 27 dagen vanzelf verlengd op vaste dagen en uren.",
            "Bestaande voorraad inlezen (scan en import met rubriek, maat en merk), marge per kanaal en een overzicht van artikelen die blijven liggen.",
            "Ook eBay, Shopify, WooCommerce en Facebook Marketplace (beta), dus niet alleen vijf Benelux-sites.",
        ],
        "eigen_zwak": [
            "Crosslee heeft een echt gratis plan (3 crossposts per maand, geen creditcard). Omnivaleur heeft 7 dagen gratis en daarna betaald.",
            "Crosslee Pro kost €9,99 per maand voor onbeperkt crossposten; Omnivaleur Light is €9,99 maar beperkt tot 20 actieve artikelen.",
            "Crosslee ondersteunt ook AutoScout24 (auto's); Omnivaleur niet.",
            "Wie maar af en toe een zoekertje van Vinted of Marktplaats naar een ander kanaal wil kopiëren en zelf op publiceren wil klikken, heeft aan Crosslee genoeg.",
        ],
        "zoekdoelen": """SEARCH TARGETS for this page (people search "crosslee alternatief", "crosslee vs omnivaleur", "crosslee review", "crosslee prijs", "crosslee marktplaats vinted"):
- TITLE (max 60 characters) must contain "Crosslee" and "Omnivaleur" and the word "alternative" or "vs"; META_DESCRIPTION (max 155 characters) must say it is an honest comparison and name what differs (Crosslee fills in the form and you publish; Omnivaleur publishes for you).
- Build the comparison around these five checkable questions, each with a plain answer for both tools: (1) Can it place a NEW listing on Vinted? (2) Can it publish on Marktplaats and 2dehands? (3) Is a sold item removed everywhere automatically? (4) Does it depend on a Chrome extension and a logged-in computer? (5) What works today and what is roadmap? Make the difference between three things explicit: reads a listing, fills in a listing form, publishes automatically.
- Be fair on Vinted: Crosslee says Vinted's restrictions are why it does not post to Vinted. Say plainly that Vinted's terms ban external software tools without permission, that Omnivaleur places through the customer's own logged-in browser, that no tool can guarantee a marketplace will not act on an account, and point to Vinted's own rules. Do not claim Omnivaleur is approved by Vinted or Marktplaats.
- The FAQ must answer, each in 2-4 sentences from the facts above only: "Is Omnivaleur a good Crosslee alternative?", "Does Crosslee post to Vinted?", "Is Crosslee free?", "What does Crosslee cost per month?", "Does Crosslee publish automatically?", "Can I use Crosslee and Omnivaleur for Marktplaats and 2dehands?".
- Do not invent numbers, customer counts or speed claims for Omnivaleur.""",
    },
    "relistly": {
        "naam": "Relistly",
        "site": "relistly.io",
        "regel_valuta": "Prices are in euros; VAT may apply.",
        "bron": "relistly.io (homepage, /pricing, /integrations/marktplaats, /guides/vinted-account-banned, /download, /imprint, /terms)",
        "gelezen": "14-12-2026",
        "zeker": [
            "Maandprijzen: Starter €14, Growth €29, Pro €49; Business €89 staat als 'coming soon'. Bij jaarbetaling €11, €24 en €41 per maand. 'VAT may apply'.",
            "14 dagen gratis proef zonder betaalkaart, opzegbaar.",
            "Elk plan: onbeperkt listings, alle marktplaatsen, automatisch weghalen na verkoop, import en bulkbewerking. AI-credits: Starter 30 per maand, Growth 150, Pro onbeperkt.",
            "Automatisch herplaatsen, ingepland plaatsen en biedingen sturen zitten pas vanaf Growth (€29). Winst met inkoopprijs en marge ook vanaf Growth.",
            "Kanalen onder meer Vinted, Marktplaats, 2dehands, eBay, Etsy, Shopify, Facebook Marketplace, Depop, Vestiaire, Grailed, Poshmark, Whatnot, Mercari, StockX, Cardmarket. Leboncoin en Kleinanzeigen 'coming soon'.",
            "Werkt met een browserextensie in de eigen ingelogde browser. Op /download: als zip laden met ontwikkelaarsmodus; de Chrome Web Store-vermelding staat als 'coming soon'.",
            "Maakt titel en beschrijving uit foto's met AI en geeft prijssuggesties.",
            "Gevestigd in Amsterdam, KvK 42160705, eenmanszaak.",
            "Over Vinted-risico zegt Relistly zelf dat niets een account onblokkeerbaar kan maken en dat het niet met Vinted verbonden is.",
        ],
        "onbekend": [
            "De talen van het dashboard: niet vermeld ('19 talen' gaat over het vertalen van advertenties).",
            "Of er een inbox is, een mobiele app of een WooCommerce-koppeling: niet vermeld.",
            "Hoe het herplaatsen op Marktplaats en 2dehands werkt en hoe vaak: niet beschreven.",
            "Hoe snel verkocht wordt weggehaald: de site noemt zowel 'seconden' als 'ongeveer elke 15 minuten'. Noem geen snelheid.",
            "Onafhankelijke ervaringen en reviewcijfers: niet gelezen. Citeer geen testimonials van de site.",
            "De korting bij jaarbetaling: 'Save 20%' tegenover '~2 maanden'. Noem geen percentage.",
        ],
        "eigen_sterk": [
            "Automatisch verlengen van Marktplaats en 2dehands na 27 dagen zit bij Omnivaleur in Pro (€19,99); bij Relistly begint automatisch herplaatsen bij Growth (€29).",
            "Omnivaleur staat in de Chrome Web Store en installeert met een klik; Relistly is nu nog een zip met ontwikkelaarsmodus.",
            "Dashboard, hulp en support in het Nederlands (en Engels).",
            "Ook WooCommerce.",
        ],
        "eigen_zwak": [
            "Relistly Starter is goedkoper (€14 tegen €19,99) en heeft onbeperkt listings; Omnivaleur Light (€9,99) is beperkt tot 20 actieve artikelen.",
            "Langere proef: 14 dagen zonder kaart tegen 7 dagen bij Omnivaleur.",
            "Veel meer kanalen (onder meer Depop, Vestiaire, Grailed, Poshmark, Whatnot).",
            "AI-advertentie uit een foto en biedingen sturen heeft Omnivaleur niet.",
        ],
        "zoekdoelen": """SEARCH TARGETS for this page (people search "relistly alternatief", "relistly vs omnivaleur", "relistly prijs", "relistly review"):
- TITLE (max 60 characters) must contain "Relistly" and "Omnivaleur" and the word "alternative" or "vs"; META_DESCRIPTION (max 155 characters) must say it is an honest comparison for Marktplaats, 2dehands and Vinted sellers.
- The FAQ must answer, each in 2-4 sentences from the facts above only: "Is Omnivaleur a good Relistly alternative?", "What does Relistly cost?", "Does Relistly work with Marktplaats and 2dehands?", "Does Relistly relist automatically?", "Is Relistly in the Chrome Web Store?".
- Do not invent numbers, customer counts or speed claims for Omnivaleur.""",
    },
    "redrip": {
        "naam": "Redrip",
        "site": "redrip.app",
        "regel_valuta": "Redrip shows no prices on its public pages; do not state any price.",
        "bron": "redrip.app/nl/ en /en/ (homepage), redrip.app/en/comparisons/",
        "gelezen": "22-12-2026",
        "zeker": [
            "Chrome-extensie; de Nederlandse homepage noemt Vinted, Marktplaats, 2ememain (2dehands), Vestiaire Collective, eBay, Depop, Whatnot, Grailed en Facebook Marketplace; de Engelse pagina noemt ook Poshmark en Gumtree.",
            "Eigen omschrijving: 'free to start'; het herplaatst Vinted-artikelen gratis zodat je niet voor Bumps hoeft te betalen, verplaatst artikelen tussen platforms en draait meerdere accounts tegelijk.",
            "Vestigt zich op Vinted-gebruikers (pagina's 'Vinted bot', 'Vinted automation', gidsen over herplaatsen en het Vinted-algoritme); de vergelijkingspagina's zijn geschreven voor verkopers in het VK, de VS en Europa.",
            "De site is in minstens acht talen beschikbaar, waaronder Nederlands, Duits, Frans en Spaans.",
        ],
        "onbekend": [
            "Prijzen of plannen: staan niet op de openbare pagina's die we lazen. Noem geen prijs en geen 'gratis voor altijd'.",
            "Hoe diep Marktplaats en 2dehands worden ondersteund (verlengen, rubriekcontrole, weghalen na verkoop): niet beschreven.",
            "Het aantal gebruikers en de claim '4,7 op de Chrome Web Store': dat zegt de site zelf, niet onafhankelijk nagelezen. Citeer geen testimonials.",
            "Of Redrip automatisch weghaalt na verkoop op de andere kanalen: niet vastgesteld.",
        ],
        "eigen_sterk": [
            "Automatisch verlengen van Marktplaats en 2dehands na 27 dagen zit bij Omnivaleur in Pro (€19,99).",
            "Omnivaleur is gebouwd voor Marktplaats, 2dehands, Vinted, eBay en Shopify vanuit Europa; het dashboard en de support zijn Nederlands en Engels.",
        ],
        "eigen_zwak": [
            "Redrip noemt 'free to start' en meer kanalen (onder meer Depop, Vestiaire, Whatnot, Grailed).",
            "Redrip richt zich sterk op Vinted en op het gratis herplaatsen daar; Omnivaleur heeft een betaald plan nodig voor meer dan 20 actieve artikelen.",
        ],
        "zoekdoelen": """SEARCH TARGETS for this page (people search "redrip alternatief", "redrip vs omnivaleur", "redrip marktplaats", "redrip review"):
- TITLE (max 60 characters) must contain "Redrip" and "Omnivaleur" and the word "alternative" or "vs"; META_DESCRIPTION (max 155 characters) must say it is an honest comparison and mention Marktplaats and 2dehands.
- The FAQ must answer, each in 2-4 sentences from the facts above only: "Is Omnivaleur a good Redrip alternative?", "Does Redrip work with Marktplaats and 2dehands?", "What does Redrip cost?" (say it could not be confirmed).
- Do not invent numbers, customer counts or speed claims for Omnivaleur.""",
    },
}


def vind_concurrent(tekst: str) -> str | None:
    t = (tekst or "").lower()
    for sleutel in FEITEN:
        if sleutel in t:
            return sleutel
    return None


def feitenblok(tekst: str) -> str:
    """Tekstblok voor in de prompt, of leeg als er geen feiten voor deze concurrent zijn."""
    sleutel = vind_concurrent(tekst)
    if not sleutel:
        return ""
    f = FEITEN[sleutel]

    def lijst(items):
        return "\n".join(f"- {i}" for i in items)

    return f"""
VERIFIED FACTS ABOUT {f['naam'].upper()} (read on the competitor's own pages on {f['gelezen']}; sources: {f['bron']}).
Treat these as the ONLY facts you may state about {f['naam']}. {f.get('regel_valuta', '')}
Established:
{lijst(f['zeker'])}
NOT established. Say plainly in the article that this could not be confirmed (and that the reader should check {f['site']}), or leave it out. Never guess, never state it as fact:
{lijst(f['onbekend'])}
Where Omnivaleur is genuinely stronger (use only these, with a concrete reason each):
{lijst(f['eigen_sterk'])}
Where {f['naam']} is genuinely stronger or Omnivaleur has a real gap (state these honestly and early; they build trust and are what a searcher comparing both wants to know):
{lijst(f['eigen_zwak'])}
{f["zoekdoelen"]}
Write the verdict by reader type, for example: someone who sells mostly on Marktplaats and 2dehands from a computer, versus someone who lists from a phone, wants AI listings from a photo, or sells on many marketplaces beyond the Netherlands and Belgium.
"""
