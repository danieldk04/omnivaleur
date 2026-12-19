"""Landingsblok bovenaan de overstappagina's (proef met drie routes, 19-12-2026).

Titel, H1, omschrijving en adres van de pagina blijven wat ze waren; alleen de
kop krijgt uitleg, prijs, knop en een schermafbeelding, met het artikel eronder.
Meting: cta_click met cta_location landing_boven; vergelijken na 13-02-2027.
"""

_PRIJS = {
    "nl": "7 dagen gratis, geen creditcard. Daarna vanaf €9,99 per maand incl. btw (tot 20 actieve artikelen), zakelijk €19,99 excl. btw. Maandelijks opzegbaar.",
    "en": "7 days free, no credit card. Then from €9.99 a month incl. VAT (up to 20 active items), €19.99 excl. VAT for businesses. Cancel monthly.",
}
_KNOP = {"nl": "Start 7 dagen gratis", "en": "Start 7 days free"}
_UITLEG = {"nl": "Zo werkt het, en waar je op let", "en": "How it works, and what to watch for"}
_CHROME = {
    "nl": "Plaatsen op Vinted, Marktplaats en 2dehands loopt via de gratis Chrome-extensie, met je computer aan en Chrome open.",
    "en": "Listing on Vinted, Marktplaats and 2dehands runs through the free Chrome extension, with your computer on and Chrome open.",
}

_ROUTES = {
    "vinted-marktplaats": {
        "beeld": "items",
        "nl": {
            "lede": "Haal je Vinted-kast binnen en zet dezelfde artikelen op Marktplaats, zonder alles over te typen.",
            "stappen": [
                "Importeer je Vinted-advertenties, met foto's, titel en prijs.",
                "Kies wat naar Marktplaats gaat en pas per kanaal de prijs aan.",
                "Verkocht? Omnivaleur haalt het artikel van je andere kanalen.",
            ],
        },
        "en": {
            "lede": "Bring in your Vinted wardrobe and put the same items on Marktplaats, without retyping them.",
            "stappen": [
                "Import your Vinted listings, with photos, title and price.",
                "Pick what goes to Marktplaats and set a price per channel.",
                "Sold? Omnivaleur takes the item off your other channels.",
            ],
        },
    },
    "shopify-vinted": {
        "beeld": "import",
        "nl": {
            "lede": "Zet de producten uit je Shopify-winkel op Vinted en houd je voorraad op één plek bij.",
            "stappen": [
                "Koppel je winkel en importeer je producten, met foto's en prijs.",
                "Kies wat naar Vinted gaat en pas daar je prijs aan.",
                "Nieuwe Shopify-producten kun je elk uur vanzelf laten binnenkomen.",
            ],
        },
        "en": {
            "lede": "Put the products from your Shopify store on Vinted and keep your stock in one place.",
            "stappen": [
                "Connect your store and import your products, with photos and price.",
                "Pick what goes to Vinted and set your price there.",
                "New Shopify products can come in automatically every hour.",
            ],
        },
    },
    "marktplaats-2dehands": {
        "beeld": "items",
        "nl": {
            "lede": "Verkoop ook in België: zet je Marktplaats-advertenties op 2dehands zonder ze opnieuw te maken.",
            "stappen": [
                "Importeer je Marktplaats-advertenties, met foto's, titel en prijs.",
                "Kies wat naar 2dehands gaat, ook in grote aantallen tegelijk.",
                "Verkocht? Omnivaleur haalt het artikel van je andere kanalen.",
            ],
        },
        "en": {
            "lede": "Sell in Belgium too: put your Marktplaats listings on 2dehands without creating them again.",
            "stappen": [
                "Import your Marktplaats listings, with photos, title and price.",
                "Pick what goes to 2dehands, in bulk if you like.",
                "Sold? Omnivaleur takes the item off your other channels.",
            ],
        },
    },
}

# (taal, slug zoals in het adres) -> route
PAGINAS = {
    ("nl", "vinted-naar-marktplaats-crosslisting"): "vinted-marktplaats",
    ("en", "vinted-to-marktplaats-crosslisting"): "vinted-marktplaats",
    ("nl", "shopify-to-vinted-crosslisting"): "shopify-vinted",
    ("en", "shopify-to-vinted-crosslisting"): "shopify-vinted",
    ("nl", "marktplaats-naar-2dehands-crosslisting"): "marktplaats-2dehands",
    ("en", "marktplaats-to-2dehands-crosslisting"): "marktplaats-2dehands",
}


def landingsblok(language: str, slug: str) -> dict | None:
    sleutel = PAGINAS.get((language, slug))
    if not sleutel:
        return None
    route = _ROUTES[sleutel]
    return {
        **route[language],
        "beeld": f"/assets/site/app/{language}/{route['beeld']}.webp",
        "prijs": _PRIJS[language],
        "knop": _KNOP[language],
        "uitleg": _UITLEG[language],
        "chrome": _CHROME[language],
        "register": "/register?taal=nl" if language == "nl" else "/register",
    }
