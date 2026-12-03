"""Geverifieerde feiten over één concurrent, voor de vergelijkingspagina's (pijler C).

Tot 03-12-2026 schreef het model een vergelijking alleen op de top 3 van Google en
zijn eigen kennis. Voor FLUF gaf dat niets: fluf.io rendert met JavaScript en de
zoekresultaten waren Reddit en forums. Daarom staat hier wat op de eigen pagina's
van de concurrent is gelezen, met datum, en een lijst van wat NIET vaststaat.
Het model mag alleen deze feiten als feit gebruiken, en moet bij "onbekend"
neutraal blijven.
"""

FLUF_GELEZEN = "03-12-2026"

FEITEN = {
    "fluf": {
        "naam": "FLUF Connect",
        "bron": "fluf.io (pricing en homepage), wordpress.org/plugins/fluf-connect, nl-be.trustpilot.com/review/fluf.io",
        "gelezen": FLUF_GELEZEN,
        "zeker": [
            "Prijzen staan in Britse ponden: Free £0, Starter £9, Pro £29, Ultra £99 per maand, plus een Custom-plan op maat met WhatsApp-support.",
            "Free is handmatig crosslisten met een dagelijkse afkoelperiode (homepage: na 100 per dag), verkopen worden eens per dag gecontroleerd.",
            "Betaalde plannen hebben onbeperkt crosslisten, geen limiet op listings of marktplaatsen. Verkoopcontrole: Starter elke 90 minuten, Pro elke 60, Ultra elke 25.",
            "Marktplaats, Vinted, eBay, Etsy, Facebook Marketplace en Shopify staan als ondersteund op fluf.io. Vinted zit in elk plan; automatisch herplaatsen voor Vinted begint bij Pro.",
            "Functies volgens de site: een listing maken uit een foto met AI, bulkacties (prijs, tags of tekst voor duizenden listings), slim herplaatsen vanaf Pro, aanbiedingen accepteren, tegenbieden of weigeren, een verkocht artikel op de andere marktplaatsen weghalen, een mobiele app (App Store en Google Play).",
            "Teamleden kosten £20 per maand per lid, een extra winkel per marktplaats £10 per maand.",
            "Betaling met Visa, Mastercard of Amex via Stripe, opzeggen zonder contract of kosten.",
            "De WordPress-plugin (versie 1.1.1, 40+ actieve installaties) werkt alleen met WooCommerce.",
            "Trustpilot: 4,6 uit 72 reviews, 86% vijf sterren, 3% één ster (gelezen 03-12-2026). De site is in het Engels; de app heet in 36 talen beschikbaar te zijn en de listingvertaling in 40 talen.",
        ],
        "onbekend": [
            "Of 2dehands ondersteund wordt: het staat niet op de gelezen pagina's (het kanalenoverzicht is niet gelezen).",
            "Hoe Vinted en Marktplaats technisch gekoppeld worden (browserextensie, API of app): niet beschreven op de gelezen pagina's.",
            "Of de proefperiode bestaat: fluf.io noemt alleen 'Start free', de WordPress-pagina noemt 7 dagen voor £1 en tegelijk 'geen gratis plan'.",
            "Hoeveel marktplaatsen het precies zijn: fluf.io zegt 100+, de WordPress-pagina 50+.",
            "Jaarkorting: 40% (pricing-FAQ) tegenover 21% (homepage). Noem geen percentage.",
            "Of AI-listings onbeperkt zijn (homepage) of credits kosten (pricing). Noem het niet als onbeperkt.",
            "Of er Nederlandstalige support of een Nederlandstalige site is, en of er in euro's gefactureerd wordt.",
            "Of Marktplaats-plaatsen in de praktijk goed werkt: er zijn geen onafhankelijke ervaringen gevonden.",
        ],
        "eigen_sterk": [
            "Marktplaats en 2dehands zijn bij Omnivaleur het hoofdwerk: plaatsen, na 27 dagen verlengen, op vaste dagen en uren, en bij verkoop elders uit de rij halen.",
            "Het dashboard, de hulp en de foutmeldingen zijn volledig Nederlands (en Engels) en de support is Nederlandstalig.",
            "Prijs in euro's: Light €9,99 per maand tot 20 actieve artikelen, Pro €19,99; vanaf 1 januari 2027 komen daar Plus €29,99 (tot 1.500) en Ultra €49 (onbeperkt) bij. 7 dagen gratis proef, daarna maandelijks opzegbaar.",
            "Marge per kanaal, een overzicht van artikelen die blijven liggen met prijsadvies, rubriekcontrole op Marktplaats na het plaatsen, import van bestaande voorraad met rubriek, maat en merk.",
            "Negen gratis tools voor Nederlandse verkopers (kostenrekenaar, DAC7-check, btw-margeregeling, winstmarge, afprijsplanner).",
        ],
        "eigen_zwak": [
            "Geen mobiele app: plaatsen werkt alleen in Google Chrome op een computer met de Chrome-extensie.",
            "AI-listing uit een foto is er nog niet.",
            "Geen teamaccounts, geen bulkbewerking van teksten naar alle kanalen (alleen prijs), geen automatisch biedingen versturen.",
            "Veel minder marktplaatsen: Marktplaats, 2dehands, Vinted, eBay, Shopify, WooCommerce, Facebook Marketplace (beta), Etsy volgt.",
            "Veel minder reviews en een kleiner merk dan FLUF.",
        ],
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
Treat these as the ONLY facts you may state about {f['naam']}. Prices are in GBP; never convert them to euros as if they were euro prices.
Established:
{lijst(f['zeker'])}
NOT established. Say plainly in the article that this could not be confirmed (and that the reader should check fluf.io), or leave it out. Never guess, never state it as fact:
{lijst(f['onbekend'])}
Where Omnivaleur is genuinely stronger (use only these, with a concrete reason each):
{lijst(f['eigen_sterk'])}
Where {f['naam']} is genuinely stronger or Omnivaleur has a real gap (state these honestly and early; they build trust and are what a searcher comparing both wants to know):
{lijst(f['eigen_zwak'])}
Write the verdict by reader type, for example: someone who sells mostly on Marktplaats and 2dehands from a computer, versus someone who lists from a phone, wants AI listings from a photo, or sells on many marketplaces beyond the Netherlands and Belgium.
"""
