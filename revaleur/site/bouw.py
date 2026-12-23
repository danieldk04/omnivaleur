"""Revaleur-herbouw: bouwt de statische winkel (EN op /, NL op /nl/) uit catalogus.json.

Gebruik:
    python3 -m revaleur.site.import_shopify          # catalogus ophalen (later: uit de Revaleur-database)
    python3 -m revaleur.site.bouw                    # site bouwen in revaleur/site/dist

Alle URL's blijven gelijk aan Shopify (/products/x, /collections/x, /pages/x, /policies/x,
/blogs/news/x, /nl/...), zodat zoekverkeer en advertenties niets merken. Zie revaleur/docs/revaleur-ontwerp.md.
"""
import html
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path
from urllib.parse import quote_plus

SITE = Path(__file__).resolve().parent
ROOT = SITE.parent
DOMEIN = "https://revaleur.com"
API = "https://api-production-a52c044e.up.railway.app/api/revaleur"
MAIL = "info@revaleur.com"
# Wat Shopify in de <head> had (04-12-2026): verificaties, Google (Analytics + Ads), Klaviyo en Metricool.
VERIFICATIE = {"google-site-verification": "OaBrz7NoJxEbFUlrEAdR6IiCqDc2_I4w2uJiJE9Mx_g",
               "facebook-domain-verification": "r5u7jk9vyc2z41b3qzgm9bu1a5p6t6"}
GA4, GOOGLE_ADS, KLAVIYO, METRICOOL = "G-66RFBFFDJ7", "AW-17809211600", "TxjW8B", "fd6a215bd33a3bb2d0a04ed3126ae9cb"
INDEXNOW_SLEUTEL = "5a1a9832dc116285d385ab69ab0190cb"
GOUD, ROOD, INKT = "#B89A50", "#E02229", "#121212"

# ---------------------------------------------------------------- vertalingen
T = {
    "nl": {
        "Categories": "Categorieën", "Brands": "Merken", "Blog": "Blog", "Our mission": "Onze missie",
        "Search": "Zoeken", "Cart": "Winkelmand", "Add to cart": "In winkelmand", "In your cart": "In je winkelmand",
        "Sold": "Verkocht", "Retail": "Nieuwprijs", "Free shipping to NL & BE": "Gratis verzending naar NL & BE",
        "Hurry up: only 1 available": "Snel zijn: nog maar 1 beschikbaar",
        "100% authentic or 200% money-back": "100% authentiek of 200% geld terug",
        "Not satisfied? Easy returns": "Niet tevreden? Eenvoudig retourneren",
        "Unique item — only 1 available. Once it's gone, it's gone forever.":
            "Uniek item, maar 1 beschikbaar. Weg is weg.",
        "Verified Authentic & Cleaned": "Geverifieerd authentiek en gereinigd",
        "See size chart & measurements": "Bekijk maattabel en afmetingen",
        "Description": "Omschrijving", "Shipping": "Verzending", "Returns": "Retourneren",
        "Our latest products, live now": "Onze nieuwste producten, nu live",
        "Shop the latest products": "Shop de nieuwste producten",
        "Vintage designer fashion for a timeless wardrobe": "Vintage designermode voor een tijdloze garderobe",
        "Your #1 in vintage designer fashion": "Jouw nr. 1 in vintage designermode",
        "715+ happy customers": "715+ tevreden klanten",
        "Sort by": "Sorteren", "Newest": "Nieuwste", "Price: low to high": "Prijs: laag naar hoog",
        "Price: high to low": "Prijs: hoog naar laag", "Brand": "Merk", "All": "Alle", "products": "producten",
        "Your cart": "Je winkelmand", "Your cart is empty": "Je winkelmand is leeg", "Continue shopping": "Verder winkelen",
        "Remove": "Verwijderen", "Subtotal": "Subtotaal", "Shipping costs": "Verzendkosten", "Total": "Totaal",
        "Free": "Gratis", "Checkout": "Afrekenen", "Country": "Land", "Netherlands": "Nederland", "Belgium": "België",
        "Rest of Europe": "Rest van Europa", "Outside Europe": "Buiten Europa",
        "Checkout is temporarily unavailable. Your cart is saved, please try again in a few minutes.":
            "Afrekenen is even niet beschikbaar. Je winkelmand blijft bewaard, probeer het over een paar minuten opnieuw.",
        "This item was just sold.": "Dit artikel is zojuist verkocht.",
        "The price of an item changed. Please refresh the page.": "De prijs van een artikel is gewijzigd. Ververs de pagina.",
        "Checking…": "Controleren…", "Contact us": "Contact", "Policies": "Voorwaarden",
        "Shipping policy": "Verzendbeleid", "Refund policy": "Retourbeleid", "Terms of service": "Algemene voorwaarden",
        "Privacy policy": "Privacybeleid", "News": "Nieuws", "Read more": "Lees verder",
        "Thank you for your order": "Bedankt voor je bestelling",
        "We have sent a confirmation to your email. You will get a tracking link when your order ships.":
            "We hebben een bevestiging naar je e-mail gestuurd. Zodra je bestelling verzonden is, krijg je een trackinglink.",
        "Nothing found": "Niets gevonden", "Search results": "Zoekresultaten", "Page not found": "Pagina niet gevonden",
        "Back to the shop": "Terug naar de winkel", "Size": "Maat", "Condition": "Staat",
        "Secure checkout via Stripe: iDEAL and cards": "Veilig afrekenen via Stripe: iDEAL en kaart",
        "Free from €100": "Gratis vanaf €100", "Free shipping from €100": "Gratis verzending vanaf €100",
        "Quick delivery worldwide": "Snelle levering wereldwijd", "14 days return policy": "14 dagen retour",
        "Professionally reviewed": "Professioneel gecontroleerd", "Saving 2,700 liters of water": "Bespaart 2.700 liter water",
        "Name": "Naam", "Email": "E-mail", "Phone number": "Telefoonnummer", "Comment": "Opmerking", "Send": "Verstuur",
        "Message sent": "Bericht verzonden",
        "Thanks! Your message has been sent. I'll get back to you soon.": "Dank je! Je bericht is verstuurd. Je hoort snel van me.",
        "Sending failed. Please email info@revaleur.com.": "Versturen lukte niet. Mail gerust naar info@revaleur.com.",
        "Order status": "Bestelstatus", "Returns": "Retourneren", "Return an item": "Artikel retourneren",
        "Order number": "Bestelnummer", "Email used for the order": "E-mailadres van de bestelling",
        "Look up order": "Bestelling opzoeken", "Order not found. Check the number and email address.":
            "Bestelling niet gevonden. Controleer het nummer en e-mailadres.",
        "Paid": "Betaald", "Shipped": "Verzonden", "Delivered": "Bezorgd", "Refunded": "Terugbetaald",
        "Partly refunded": "Deels terugbetaald", "Track your parcel": "Volg je pakket",
        "Which items do you want to return?": "Welke artikelen wil je retourneren?", "Reason (optional)": "Reden (optioneel)",
        "Register return": "Retour aanmelden",
        "Your return is registered. You will get an email with the return address and return number.":
            "Je retour is aangemeld. Je krijgt een mail met het retouradres en retournummer.",
        "The 14-day return period for this order has ended.": "De retourtermijn van 14 dagen voor deze bestelling is voorbij.",
        "Select at least one item.": "Kies minstens één artikel.",
        "Something went wrong. Please email info@revaleur.com.": "Er ging iets mis. Mail gerust naar info@revaleur.com.",
        "Fill in your order number (from your confirmation email) and email address to see the status of your order.":
            "Vul je bestelnummer (uit je bevestigingsmail) en e-mailadres in om de status van je bestelling te zien.",
        "You can return items within 14 days after delivery. Fill in your order number and email address, choose the items and you will get the return address by email. Return shipping is at your own cost; the refund follows within 5 business days after we receive the parcel.":
            "Je kunt artikelen binnen 14 dagen na bezorging retourneren. Vul je bestelnummer en e-mailadres in, kies de artikelen en je krijgt het retouradres per mail. De retourzending is voor eigen rekening; de terugbetaling volgt binnen 5 werkdagen nadat het pakket binnen is.",
        "This page doesn't exist (anymore). Perhaps the item has been sold: every piece is unique.":
            "Deze pagina bestaat niet (meer). Misschien is het artikel verkocht: elk stuk is uniek.",
        "See all products": "Bekijk alle producten", "Return possible until": "Retourneren kan tot",
    }
}


class Tx:
    def __init__(self, taal):
        self.taal = taal

    def __call__(self, s):
        return T["nl"].get(s, s) if self.taal == "nl" else s


def esc(s):
    return html.escape(str(s), quote=True)


def euro(x, taal):
    s = f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") if taal == "nl" else f"{x:,.2f}"
    return "€" + s


def pre(taal):
    return "/nl" if taal == "nl" else ""


# ---------------------------------------------------------------- statische pagina's
def lees_beleid(naam):
    p = ROOT / "docs" / "beleid" / f"{naam}.txt"
    return p.read_text() if p.exists() else ""


def _linkjes(h):
    h = re.sub(r"(info@revaleur\.com)", r'<a href="mailto:\1">\1</a>', h)
    return re.sub(r"\brevaleur\.com(/[\w/-]+)", r'<a href="\1">revaleur.com\1</a>', h)


def tekst_naar_html(t):
    """Korte regels zonder punt aan het eind zijn tussenkopjes; e-mail en paden van de site worden links."""
    uit = []
    for r in [x.strip() for x in t.splitlines() if x.strip()]:
        if len(r) < 70 and not r.endswith((".", ":", "!", "?", ",")) and not r.startswith(("–", "-", "—", "\u201c", '"')):
            uit.append(f"<h2>{esc(r)}</h2>")
        else:
            uit.append(f"<p>{_linkjes(esc(r))}</p>")
    return "\n".join(uit)


MAATTABEL_EN = ("Size chart and measurements\n Every item at Revaleur is measured by hand. The measurements are in the pictures of each product: usually chest width (armpit to armpit), length and sleeve length, in centimetres.\n"
                " Vintage fits differently from modern clothing and the size on the label says little. Lay a garment that fits you well next to the photo and compare the measurements before you buy.\n"
                " Not sure? Email info@revaleur.com with the item name and we will gladly help.")
# Zoekmachinegegevens van de Shopify-winkel per pad (seo_uit_shopify.py): zelfde titel en omschrijving = ranking blijft.
_seo = SITE / "seo_shopify.json"
SEO = json.loads(_seo.read_text()) if _seo.exists() else {}
LOGO_OG = DOMEIN + "/assets/logo.jpg"
NL_COLLECTIES = {"jassen-vesten": "outerwear", "broeken": "trousers", "polos-shirts": "tops-shirts",
                 "truien-sweaters": "jumpers-sweaters-1", "schoenen": "shoes"}   # Shopify-NL-naam -> onze naam
_oml = SITE / "omleidingen.json"
# Doelpagina van een Shopify-doorverwijzing krijgt de zoekgegevens van het oude adres als die er zelf geen heeft.
SEO_VIA_OMLEIDING = {**{f"{pr}/products/{naar}": f"{pr}/products/{van}"
                        for van, naar in (json.loads(_oml.read_text()) if _oml.exists() else {}).items() for pr in ("", "/nl")},
                     **{f"/nl/collections/{naar}": f"/nl/collections/{van}" for van, naar in NL_COLLECTIES.items()}}
NL_WOORDEN = {"Grey": "Grijze", "Blue": "Blauwe", "Navy": "Marineblauwe", "Black": "Zwarte", "White": "Witte", "Red": "Rode",
              "Green": "Groene", "Dark Green": "Donkergroene", "Light Blue": "Lichtblauwe", "Brown": "Bruine", "Beige": "Beige",
              "Pink": "Roze", "Purple": "Paarse", "Yellow": "Gele", "Orange": "Oranje", "Burgundy": "Bordeauxrode",
              "Men": "Heren", "Women": "Dames", "Boys": "Jongens", "Girls": "Meisjes", "Very Good": "Zeer Goede staat",
              "Good": "Goede staat", "New with tags": "Nieuw met labels", "New With Tags": "Nieuw met labels", "New": "Nieuw"}


def nl_titel(titel):
    """Producttitel in het NL zoals Shopify die vertaalde ("Grey ... - Men XL - Very Good" -> "Grijze ... - Heren XL - Zeer Goede staat")."""
    delen = [d.strip() for d in titel.split(" - ")]
    if delen:
        for en, nl in sorted(NL_WOORDEN.items(), key=lambda x: -len(x[0])):
            if delen[0].startswith(en + " "):
                delen[0] = nl + delen[0][len(en):]
                break
    for i, d in enumerate(delen[1:], 1):
        w = d.split(" ", 1)
        if w[0] in NL_WOORDEN:
            delen[i] = NL_WOORDEN[w[0]] + (" " + w[1] if len(w) > 1 else "")
        elif d in NL_WOORDEN:
            delen[i] = NL_WOORDEN[d]
    return " - ".join(delen)


PAGINA_NL = {}
_pn = SITE / "pagina_nl.json"
if _pn.exists():
    PAGINA_NL = json.loads(_pn.read_text())

ONTWERP = SITE / "ontwerp"
# Verkleinde foto's via Cloudflare Image Transformations op revaleur.com (uit: originelen). Lukt een verkleining niet, dan laadt de
# browser het origineel (site.js), dus een storing daar kost alleen snelheid.
VERKLEIN = True    # Cloudflare Transformations staat aan voor revaleur.com (04-12-2026), bron R2-bucket toegestaan
_ASSET = {}   # naam -> /assets/naam.<hash>.ext, gezet in bouw()

T["nl"].update({
    "Shop new arrivals": "Shop nieuw binnen", "Shop all": "Alles bekijken", "Shop by category": "Shop per categorie",
    "Shop by brand": "Shop per merk", "View all": "Bekijk alles", "items": "artikelen", "New arrivals": "Nieuw binnen",
    "Checked by hand, cleaned and one of a kind": "Met de hand gecontroleerd, gereinigd en uniek",
    "Authentic designer pieces from Ralph Lauren, Suitsupply, Massimo Dutti and more, for a fraction of the retail price.":
        "Authentieke designerstukken van Ralph Lauren, Suitsupply, Massimo Dutti en meer, voor een fractie van de nieuwprijs.",
    "happy customers": "tevreden klanten", "pieces in stock": "stukken op voorraad", "average review": "gemiddelde review",
    "Free shipping": "Gratis verzending", "NL & BE, EU from €100": "NL & BE, EU vanaf €100",
    "100% authentic": "100% authentiek", "or 200% of your money back": "of 200% van je geld terug",
    "14-day returns": "14 dagen retour", "Easy, via your order page": "Eenvoudig, via je bestelpagina",
    "Secure payment": "Veilig betalen", "iDEAL, cards, via Stripe": "iDEAL en kaart, via Stripe",
    "Why Revaleur": "Waarom Revaleur", "Read our mission": "Lees onze missie",
    "Every piece is inspected, cleaned and measured before it goes online. You buy a garment with a story, at a fair price, and it saves new production.":
        "Elk stuk wordt gecontroleerd, gereinigd en opgemeten voordat het online gaat. Je koopt een kledingstuk met een verhaal, voor een eerlijke prijs, en het bespaart nieuwe productie.",
    "liters of water saved per piece": "liter water bespaard per stuk", "below the retail price on average": "onder de nieuwprijs, gemiddeld",
    "pieces sold": "stukken verkocht", "every piece is unique": "elk stuk is uniek",
    "Reviews": "Reviews", "Verified buyer": "Geverifieerde koper", "From the blog": "Van de blog",
    "Previous": "Vorige", "Next": "Volgende", "Close": "Sluiten", "Menu": "Menu", "Language": "Taal",
    "Added to your cart": "Toegevoegd aan je winkelmand", "View cart & checkout": "Bekijk winkelmand en afrekenen",
    "You may also like": "Misschien ook iets voor jou", "Recently viewed": "Onlangs bekeken",
    "Save": "Bespaar", "Size": "Maat", "Condition": "Staat", "Brand": "Merk", "Type": "Soort",
    "Only 1 available. Once it's gone, it's gone.": "Maar 1 beschikbaar. Weg is weg.",
    "Shipped within 1 business day": "Binnen 1 werkdag verzonden", "Shipped within 1 business day.": "Binnen 1 werkdag verzonden.", "Free returns within 14 days": "14 dagen bedenktijd",
    "Size: all": "Maat: alle", "Search for brand, item or size": "Zoek op merk, artikel of maat",
    "Popular": "Populair", "results": "resultaten", "Order summary": "Overzicht", "Home": "Home",
    "Free shipping to NL & BE · EU: {x} to go for free shipping": "Gratis verzending naar NL & BE · EU: nog {x} tot gratis verzending",
    "Free shipping in the EU unlocked": "Gratis verzending in de EU", "View": "Bekijk", "See all {n} results": "Alle {n} resultaten",
    "All products": "Alle producten", "Sold items": "Verkochte stukken",
    "Customer service": "Klantenservice", "Shop": "Winkel",
    "Vintage designer menswear from Bergen op Zoom. Every piece checked by hand, cleaned and sent within one business day.":
        "Vintage designermode voor heren uit Bergen op Zoom. Elk stuk met de hand gecontroleerd, gereinigd en binnen een werkdag verzonden.",
    "Read article": "Lees artikel",
    "Filters": "Filters", "Clear all": "Wis alles", "Show {n} products": "Toon {n} producten", "Price": "Prijs",
    "Category": "Soort", "Only available": "Alleen beschikbaar", "Under €25": "Onder €25", "Over €100": "Boven €100",
    "New with tags": "Nieuw met labels", "Very good": "Zeer goed", "Good": "Goed", "Checked by Daniel": "Gecontroleerd door Daniel",
    "Pay with": "Betaal met", "Checkout now": "Nu afrekenen", "Shipping to": "Verzenden naar",
    "Gender": "Gender", "Shop for": "Shop voor", "Show all {n} photos": "Toon alle {n} foto's", "New price": "Nieuwprijs", "Fit": "Pasvorm", "Buy now": "Direct afrekenen",
    "One of a kind: there is only 1. Once it is gone, it is gone.": "Uniek stuk: er is er maar 1. Weg is weg.",
    "This piece has been sold.": "Dit stuk is verkocht.", "See everything in size {m}": "Bekijk alles in maat {m}",
    "Netherlands": "Nederland", "Belgium": "België", "Rest of Europe": "Rest van Europa", "Outside Europe": "Buiten Europa",
    "Category": "Soort", "Material": "Materiaal", "Colour": "Kleur", "Item number": "Artikelnummer", "Details": "Details",
    "Like new": "Als nieuw", "New": "Nieuw", "Question about": "Vraag over",
    "10 new · 9 like new, never worn · 7–8 very good, light signs of wear marked with arrows in the photos · 5–6 good, visible wear":
        "10 nieuw · 9 als nieuw, niet gedragen · 7–8 zeer goed, lichte draagsporen met pijlen op de foto's · 5–6 goed, zichtbare slijtage",
    "I checked, cleaned, measured and photographed this piece myself. Flaws are marked with arrows in the photos.":
        "Ik heb dit stuk zelf gecontroleerd, gereinigd, opgemeten en gefotografeerd. Gebreken staan met pijlen op de foto's.",
    "Question about fit or measurements? Email me": "Vraag over pasvorm of maten? Mail me",
    "Everything in size {m}": "Alles in maat {m}", "More {b}": "Meer {b}", "All {c}": "Alle {c}", "Shop more": "Meer bekijken",
    "Also in size {m}": "Ook in maat {m}", "Just in": "Net binnen", "Measurements are in the photos.": "De afmetingen staan op de foto's.",
    "How to compare them": "Zo vergelijk je ze", "Expected delivery {d}": "Verwacht in huis {d}",
    "Each piece checked, cleaned and measured by hand": "Elk stuk met de hand gecontroleerd, gereinigd en opgemeten",
})

ICONEN = {
    "zoek": '<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/>',
    "tas": '<path d="M5 8h14l-1 12H6L5 8z"/><path d="M9 8V6a3 3 0 016 0v2"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h10"/>',
    "x": '<path d="M6 6l12 12M18 6L6 18"/>',
    "pijl": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "pijl-l": '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    "neer": '<path d="M6 9l6 6 6-6"/>',
    "vink": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "schild": '<path d="M12 3l7 3v6c0 4.5-3 7.6-7 9-4-1.4-7-4.5-7-9V6l7-3z"/><path d="M8.8 12l2.3 2.3 4.2-4.3"/>',
    "truck": '<path d="M3 6h11v10H3zM14 9h4l3 3v4h-7"/><circle cx="7" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/>',
    "retour": '<path d="M4 9h11a5 5 0 010 10H9"/><path d="M8 5L4 9l4 4"/>',
    "slot": '<rect x="5" y="10" width="14" height="10" rx="2"/><path d="M8 10V7a4 4 0 018 0v3"/>',
    "druppel": '<path d="M12 3s6 6.7 6 11a6 6 0 01-12 0c0-4.3 6-11 6-11z"/>',
    "maat": '<path d="M3 8h18v8H3z"/><path d="M7 8v3M11 8v4M15 8v3M19 8v4"/>',
    "ster": '<path d="M12 3.5l2.6 5.4 5.9.8-4.3 4.1 1 5.8L12 16.9 6.8 19.6l1-5.8-4.3-4.1 5.9-.8z"/>',
    "ig": '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r=".6"/>',
    "yt": '<rect x="2.5" y="5.5" width="19" height="13" rx="4"/><path d="M10 9.3v5.4l4.6-2.7z"/>',
    "tt": '<path d="M14 3v11.5a3.5 3.5 0 11-3.5-3.5"/><path d="M14 3c.5 2.6 2.3 4.3 5 4.5"/>',
    "pi": '<circle cx="12" cy="12" r="9"/><path d="M11 8.5c3-.7 5 1 4.4 3.4-.5 2.1-2.5 2.6-3.6 1.6M11.2 9.8L9 20"/>',
}


def ic(naam, cls="ic"):
    return f'<svg class="{cls}" aria-hidden="true"><use href="#i-{naam}"/></svg>'


def iconen_sprite():
    return ('<svg width="0" height="0" style="position:absolute" aria-hidden="true">'
            + "".join(f'<symbol id="i-{k}" viewBox="0 0 24 24">{v}</symbol>' for k, v in ICONEN.items()) + '</svg>')


LOGO_SVG = ('<svg viewBox="0 0 64 50" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M32 14v-3.5a5 5 0 10-5-5"/><path d="M24 20L6 38h17M40 20l18 18H41"/></g>'
            '<text x="32" y="44" text-anchor="middle" font-family="Georgia,Times New Roman,serif" font-size="30" fill="currentColor">R</text></svg>')


def beeld(src, b):
    """Verkleinde foto (Cloudflare) of het origineel."""
    if not src:
        return ""
    if VERKLEIN and src.startswith(("https://pub-62b872fcfc544e398968b5274d2ee45a.r2.dev/", "https://img.omnivaleur.com/")) and not src.lower().endswith(".avif"):   # beide toegestaan in Cloudflare; AVIF kan Cloudflare niet als bron
        return f"{DOMEIN}/cdn-cgi/image/width={b},quality=80,format=auto/{src}"
    return src


def img(src, b, alt="", cls="", lazy=True, sizes=None, extra=""):
    """Eén vaste breedte per soort foto (geen srcset): zo blijft het bij ca. 3.000 unieke verkleiningen, binnen Cloudflares
    gratis 5.000 per maand. Grote productfoto's (b >= 1000) blijven het origineel."""
    if not src:
        return ""
    bron = beeld(src, b) if b < 1000 else src
    return (f'<img src="{esc(bron)}" data-orig="{esc(src)}" alt="{esc(alt)}"'
            + (f' class="{cls}"' if cls else "") + (' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"') + f'{extra}>')


def _foto(src, b):   # oud gedrag (zoekindex, winkelmand): kleine foto
    return beeld(src, b)


MATEN = ["XXS", "XS", "S", "M", "L", "XL", "XXL", "XXXL"]


SCHOENSOORTEN = ("Shoes", "Loafers", "Sneakers", "Boots")


def maat_van(p):
    """Maat uit de Shopify-titel ("... - Men XL - Very Good" -> XL; broeken W32; schoenen 43; colbert 48)."""
    delen = [d.strip() for d in p["titel"].split(" - ")]
    m = ""
    if len(delen) >= 2:
        w = delen[1].split()
        if w and w[0] in ("Men", "Women", "Boys", "Girls", "Unisex") and len(w) > 1:
            m = " ".join(w[1:])
    if not m:
        r = re.search(r"\b(XXXL|XXL|XL|XS|XXS|S|M|L)\b", p["titel"])
        m = r.group(1) if r else ""
    m = m.strip(" -")
    m = {"3XL": "XXXL", "2XL": "XXL"}.get(m, m)
    if p.get("type") in SCHOENSOORTEN or re.fullmatch(r"S\d{2}", m):
        m = m.lstrip("S")
    m = re.sub(r"^Blazer\s+", "", m)
    return m


def maatgroep(p, m):
    """Kopje in het maatfilter: lettermaat, boordmaat (overhemd), taille, colbert/pak, schoen."""
    if not m:
        return ""
    if p.get("type") in SCHOENSOORTEN:
        return "schoen"
    if m.startswith("W"):
        return "taille"
    if re.fullmatch(r"\d{2}[SL]?", m):
        return "pak" if p.get("type") in ("Suits & Blazers", "Suit", "Blazer") else "boord"
    return "letter"


MAATGROEPEN = {"letter": ("Size", "Maat"), "boord": ("Shirt collar", "Boordmaat (overhemd)"), "taille": ("Waist", "Taille (broek)"),
               "pak": ("Suit / blazer (EU)", "Pak / colbert (EU)"), "schoen": ("Shoes (EU)", "Schoenen (EU)")}


def staat_van(p, taal):
    delen = [d.strip() for d in p["titel"].split(" - ")]
    s = delen[2] if len(delen) >= 3 and len(delen[2]) < 25 else ""
    return NL_WOORDEN.get(s, s) if taal == "nl" else s


SOORT_NL = {"Sweater": "Trui", "Zip Vest": "Bodywarmer", "Shirt": "Overhemd", "Polo Shirt": "Polo", "Turtleneck": "Coltrui",
            "Half Zip": "Half zip", "Hoodie": "Hoodie", "Jumper": "Pullover", "Shorts": "Short", "Trousers": "Broek", "T-shirt": "T-shirt",
            "Cardigan": "Vest", "Suits & Blazers": "Pak & colbert", "Shoes": "Schoenen", "Cycling Wear": "Fietskleding", "Jacket": "Jas",
            "Fleece Jacket": "Fleecejas", "Chinos": "Chino", "Longsleeve": "Longsleeve"}


GENDER_LABEL = {"heren": ("Men", "Heren"), "dames": ("Women", "Dames"), "kinderen": ("Kids", "Kinderen")}


def gender(p):
    """Uit de titel (Men/Women/Boys/Girls), anders uit de tags; met heren- en damestags telt een stuk voor allebei.
    Zonder aanwijzing: heren (Revaleur is een herenwinkel)."""
    vast = [t_[7:] for t_ in (p.get("tags") or []) if str(t_).startswith("gender:")]
    if vast:   # handmatig gekozen in de beheerpagina (tag gender:heren|dames|kinderen|unisex)
        return ["heren", "dames"] if vast[0] == "unisex" else [vast[0]] if vast[0] in GENDER_LABEL else ["heren"]
    m = re.search(r"\b(Men|Mens|Women|Womens|Boys|Girls|Kids)\b", p["titel"], re.I)
    if m:
        w = m.group(1).lower()
        return ["dames"] if w.startswith("women") else ["kinderen"] if w in ("boys", "girls", "kids") else ["heren"]
    tags = " ".join(p.get("tags") or []).lower()
    uit = (["heren"] if re.search(r"\bmen'?s?\b", tags) else []) + (["dames"] if re.search(r"\bwomen'?s?\b", tags) else [])
    return uit or ["heren"]


def soort(p, taal):
    s_ = p.get("type") or ""
    return SOORT_NL.get(s_, s_) if taal == "nl" else s_


def staat_sleutel(p):
    s_ = staat_van(p, "en").lower()
    if "new" in s_:
        return "nieuw"
    if "very" in s_:
        return "zeer-goed"
    if "good" in s_:
        return "goed"
    return ""


STAAT_LABEL = {"nieuw": "New with tags", "zeer-goed": "Very good", "goed": "Good"}


def prijsband(x):
    return "0-25" if x < 25 else "25-50" if x < 50 else "50-100" if x < 100 else "100+"


def korting(p):
    return round(100 - p["prijs"] / p["retail"] * 100) if p.get("retail") and p["retail"] > p["prijs"] else 0


def _titel(p, taal):
    return (SEO.get(f'/nl/products/{p["handle"]}', {}).get("h1") or nl_titel(p["titel"])) if taal == "nl" else p["titel"]


def js_teksten(taal):
    t = Tx(taal)
    return {"leeg": t("Your cart is empty"), "verder": t("Continue shopping"), "weg": t("Remove"), "gratis": t("Free"),
            "bezig": t("Checking…"), "verkocht": t("This item was just sold."),
            "prijs": t("The price of an item changed. Please refresh the page."),
            "storing": t("Checkout is temporarily unavailable. Your cart is saved, please try again in a few minutes."),
            "toegevoegd": t("Added to your cart"), "niets": t("Nothing found"), "alle": t("See all {n} results"),
            "lev": t("Expected delivery {d}"), "nog": t("Free shipping to NL & BE · EU: {x} to go for free shipping"), "gratisEU": t("Free shipping in the EU unlocked"), "wis": t("Clear all")}


def head(titel, omschr, pad, taal, kanon_en=None, kanon_nl=None, og=None, extra="", og_type="website"):
    nl = DOMEIN + "/nl" + (pad if pad != "/" else "")
    en = DOMEIN + (pad if pad != "/" else "/")
    kanon = nl if taal == "nl" else en
    hreflang = ""
    if kanon_en is not False:
        hreflang = (f'<link rel="alternate" hreflang="en" href="{en}">'
                    f'<link rel="alternate" hreflang="nl" href="{nl}">'
                    f'<link rel="alternate" hreflang="x-default" href="{en}">')
    ogimg = (f'<meta property="og:image" content="{esc(og or LOGO_OG)}"><meta property="og:type" content="{og_type}">'
             f'<meta property="og:url" content="{kanon}"><meta property="og:site_name" content="Revaleur">'
             f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(titel)}">'
             f'<meta name="twitter:description" content="{esc(omschr)}">')
    return (f'<!doctype html><html lang="{taal}"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            f'<title>{esc(titel)}</title><meta name="description" content="{esc(omschr)}">'
            f'<link rel="canonical" href="{kanon}">{hreflang}'
            f'<meta property="og:title" content="{esc(titel)}"><meta property="og:description" content="{esc(omschr)}">{ogimg}'
            f'<meta name="theme-color" content="#0b1220"><link rel="icon" href="/assets/logo.jpg"><link rel="apple-touch-icon" href="/assets/logo.jpg">'
            f'<link rel="preload" href="/assets/m500.woff2" as="font" type="font/woff2" crossorigin>'
            f'<link rel="preload" href="/assets/m700.woff2" as="font" type="font/woff2" crossorigin>'
            f'<link rel="preconnect" href="https://pub-62b872fcfc544e398968b5274d2ee45a.r2.dev">'
            + "".join(f'<meta name="{k}" content="{v}">' for k, v in VERIFICATIE.items())
            + '<script>document.documentElement.className+=" js"</script>'
            + f'<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}'
              f'gtag("consent","default",{{ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied",analytics_storage:"denied",wait_for_update:500}});'
              f'gtag("js",new Date());gtag("config","{GA4}");gtag("config","{GOOGLE_ADS}");</script>'
              f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4}"></script>'
            f'<link rel="stylesheet" href="{_ASSET.get("site.css", "/assets/site.css")}">{extra}</head>')


NM_NL = {"hoodies": "Hoodies", "outerwear": "Jassen", "shoes": "Schoenen", "chinos": "Chino's", "suits-blazers": "Pakken & blazers",
         "tops-shirts": "Tops & overhemden", "trousers": "Broeken", "shorts": "Shorts", "activewear": "Sportkleding",
         "jumpers-sweaters-1": "Truien", "latest-products-1": "Nieuw binnen", "all": "Alle producten"}
CAT_HANDLES = ("jumpers-sweaters-1", "hoodies", "tops-shirts", "outerwear", "suits-blazers", "trousers", "chinos", "shorts", "shoes", "activewear")
MERK_HANDLES = ("ralph-lauren", "suitsupply", "massimo-dutti", "profuomo", "stone-island")


def col_naam(c, taal):
    if taal == "nl" and c["handle"] in NM_NL:
        return NM_NL[c["handle"]]
    return c["titel"].title() if c["titel"].isupper() else c["titel"]


_BY = {}


def _leden(c, cat):
    if _BY.get("cat") is not cat:
        _BY.update(cat=cat, by={p["id"]: p for p in cat["producten"]})
    by = _BY["by"]
    return cat["producten"] if c["handle"] == "all" else [by[i] for i in c["producten"] if i in by]


def kop(taal, pad, cat):
    t = Tx(taal)
    p = pre(taal)
    cols = {c["handle"]: c for c in cat["collecties"]}
    def telt(h):
        return sum(1 for x in _leden(cols[h], cat) if x["beschikbaar"]) if h in cols else 0
    cats = [h for h in CAT_HANDLES if h in cols and telt(h)]
    merken = [h for h in MERK_HANDLES if h in cols and telt(h)]
    cm = (f'<a href="{p}/collections/all">{esc(t("All"))}<small>{telt("all")}</small></a>'
          + "".join(f'<a href="{p}/collections/{h}">{esc(col_naam(cols[h], taal))}<small>{telt(h)}</small></a>' for h in cats))
    mm = "".join(f'<a href="{p}/collections/{h}">{esc(col_naam(cols[h], taal))}<small>{telt(h)}</small></a>' for h in merken)
    gtel = {g: sum(1 for x in cat["producten"] if x["beschikbaar"] and g in gender(x)) for g in GENDER_LABEL}
    gm = "".join(f'<a href="{p}/collections/all?gender={g}">{esc(GENDER_LABEL[g][1 if taal == "nl" else 0])}<small>{gtel[g]}</small></a>'
                 for g in GENDER_LABEL if gtel[g])
    anders = ("/" + pad.lstrip("/")) if pad != "/" else "/"
    en_href, nl_href = anders, "/nl" + (anders if anders != "/" else "")
    regels = [t("Free shipping to NL & BE"), t("100% authentic or 200% money-back"), "★ " + score_tekst(taal)]
    loop = "".join(f"<span>{esc(r)}</span>" for r in regels) * 2
    band = f'<div class="band"><a href="{p}/collections/all"><div class="loop" aria-hidden="true">{loop}</div><span class="sr">{esc(regels[0])}</span></a></div>'
    taal_links = (f'<span class="taal" aria-label="{esc(t("Language"))}"><a href="{en_href}" hreflang="en" class="{"huidig" if taal=="en" else ""}">EN</a>'
                  f'<a href="{nl_href}" hreflang="nl" class="{"huidig" if taal=="nl" else ""}">NL</a></span>')
    zoek = (f'<div class="zoek" id="zoek" role="dialog" aria-label="{esc(t("Search"))}"><div class="paneel"><div class="wrap">'
            f'<form action="{p}/search" role="search">{ic("zoek")}<input id="zoekveld" name="q" placeholder="{esc(t("Search for brand, item or size"))}" autocomplete="off" aria-label="{esc(t("Search"))}">'
            f'<button type="button" class="sluit" aria-label="{esc(t("Close"))}">{ic("x")}</button></form>'
            f'<div class="tips"><span class="veldlabel" style="align-self:center;margin-right:6px">{esc(t("Popular"))}</span>'
            + "".join(f'<a class="chip" href="{p}/search?q={q}">{lbl}</a>' for q, lbl in (("ralph+lauren", "Ralph Lauren"), ("suitsupply", "Suitsupply"), ("half+zip", "Half zip"), ("polo", "Polo"), ("hoodie", "Hoodie"), ("XL", "XL")))
            + '</div><div id="zoeksnel" class="raster"></div></div></div></div>')
    menulade = (f'<aside class="lade links" id="menulade" aria-label="{esc(t("Menu"))}"><div class="lade-kop"><a class="logo" href="{p or "/"}"><img src="/assets/logo-rond.png" alt="" width="40" height="40"><b>REVALEUR</b></a>'
                f'<button data-dicht aria-label="{esc(t("Close"))}">{ic("x")}</button></div><div class="lade-inhoud"><nav>'
                f'<a href="{p}/collections/latest-products-1">{esc(t("New arrivals"))}</a>'
                f'<details open><summary>{esc(t("Shop for"))}<span class="pijl">{ic("neer")}</span></summary>{gm}</details>'
                f'<details><summary>{esc(t("Categories"))}<span class="pijl">{ic("neer")}</span></summary>{cm}</details>'
                f'<details><summary>{esc(t("Brands"))}<span class="pijl">{ic("neer")}</span></summary>{mm}</details>'
                f'<a href="{p}/blogs/news">{esc(t("Blog"))}</a><a href="{p}/pages/our-mission">{esc(t("Our mission"))}</a>'
                f'<a href="{p}/pages/order-status">{esc(t("Order status"))}</a><a href="{p}/pages/contact-us">{esc(t("Contact us"))}</a></nav>'
                f'<p style="margin-top:20px">{taal_links.replace("class=\"taal\"", "class=\"taal\" style=\"display:flex\"")}</p></div></aside>')
    mandlade = (f'<aside class="lade rechts" id="mandlade" aria-label="{esc(t("Your cart"))}"><div class="lade-kop"><h2>{esc(t("Your cart"))}</h2>'
                f'<button data-dicht aria-label="{esc(t("Close"))}">{ic("x")}</button></div><div class="lade-inhoud"></div>'
                f'<div class="lade-voet"><div class="som"><span>{esc(t("Subtotal"))}</span><b></b></div>'
                f'<label class="landrij"><span>{esc(t("Shipping to"))}</span><select class="veld" data-land><option value="NL">{esc(t("Netherlands"))}</option><option value="BE">{esc(t("Belgium"))}</option>'
                f'<option value="EU">{esc(t("Rest of Europe"))}</option><option value="INT">{esc(t("Outside Europe"))}</option></select></label>'
                f'<div class="som klein"><span>{esc(t("Shipping costs"))}</span><span data-verzend></span></div>'
                f'<div class="melding" data-fout style="display:none" role="alert"></div>'
                f'<button class="knop vol" data-afrekenen><span class="lbl">{esc(t("Checkout now"))}</span></button>'
                f'<a class="tekstlink" style="text-align:center" href="{p}/cart">{esc(t("Your cart"))}</a>'
                f'<div class="betaal"><span>iDEAL</span><span>Visa</span><span>Mastercard</span></div></div></aside><div class="lade-achter"></div>')
    return (iconen_sprite() + band + zoek
            + f'<header class="top"><div class="wrap">'
            f'<div style="display:flex;align-items:center;gap:8px"><button id="menuknop" class="ikoon" aria-label="{esc(t("Menu"))}" style="width:42px;height:42px;align-items:center;justify-content:center;background:none;border:0;cursor:pointer">{ic("menu")}</button>'
            f'<nav class="main" aria-label="{esc(t("Menu"))}"><div class="menu-item"><button class="open-menu" aria-haspopup="true">{esc(t("Shop for"))}{ic("neer", "ic klein")}</button><div class="mega" style="grid-template-columns:1fr">{gm}</div></div><div class="menu-item"><button class="open-menu" aria-haspopup="true">{esc(t("Categories"))}{ic("neer", "ic klein")}</button><div class="mega">{cm}</div></div>'
            f'<div class="menu-item"><button class="open-menu" aria-haspopup="true">{esc(t("Brands"))}{ic("neer", "ic klein")}</button><div class="mega" style="grid-template-columns:1fr">{mm}</div></div>'
            f'<a href="{p}/collections/latest-products-1">{esc(t("New arrivals"))}</a></nav></div>'
            f'<a class="logo" href="{p or "/"}" aria-label="Revaleur"><img src="/assets/logo-rond.png" alt="" width="40" height="40"><b>REVALEUR</b></a>'
            f'<div class="tools">{taal_links}'
            f'<a href="{p}/search" class="ikoon" data-zoek aria-label="{esc(t("Search"))}">{ic("zoek")}</a>'
            f'<a class="ikoon cartlink" href="{p}/cart" aria-label="{esc(t("Cart"))}">{ic("tas")}<b style="display:none">0</b></a></div></div></header>'
            + menulade + mandlade + '<main id="inhoud">')


def voet(taal):
    t = Tx(taal)
    p = pre(taal)
    soc = (("ig", "https://www.instagram.com/revaleurshop/", "Instagram"), ("tt", "https://www.tiktok.com/@revaleurvestige", "TikTok"),
           ("yt", "https://www.youtube.com/@revaleur", "YouTube"), ("pi", "https://nl.pinterest.com/revaleur/", "Pinterest"))
    return ('</main>'
            f'<footer><div class="wrap"><div class="boven"><div><a class="logo" href="{p or "/"}"><img src="/assets/logo-goud.png" alt="Revaleur" width="118" height="81" loading="lazy"></a>'
            f'<p>{esc(t("Vintage designer menswear from Bergen op Zoom. Every piece checked by hand, cleaned and sent within one business day."))}</p>'
            f'<div class="sociaal">' + "".join(f'<a href="{u}" aria-label="{n}" rel="noopener" target="_blank">{ic(k)}</a>' for k, u, n in soc) + '</div></div>'
            f'<div><h3>{esc(t("Shop"))}</h3><a href="{p}/collections/latest-products-1">{esc(t("New arrivals"))}</a><a href="{p}/collections/all">{esc(t("All products"))}</a>'
            f'<a href="{p}/collections/ralph-lauren">Ralph Lauren</a><a href="{p}/collections/suitsupply">Suitsupply</a><a href="{p}/blogs/news">{esc(t("Blog"))}</a><a href="{p}/pages/our-mission">{esc(t("Our mission"))}</a></div>'
            f'<div><h3>{esc(t("Customer service"))}</h3><a href="{p}/pages/contact-us">{esc(t("Contact us"))}</a><a href="{p}/pages/order-status">{esc(t("Order status"))}</a>'
            f'<a href="{p}/pages/returns">{esc(t("Return an item"))}</a><a href="{p}/pages/size-chart-men">{esc(t("See size chart & measurements"))}</a><a href="{p}/pages/reviews">Reviews</a><a href="mailto:{MAIL}">{MAIL}</a></div>'
            f'<div><h3>{esc(t("Policies"))}</h3><a href="{p}/policies/shipping-policy">{esc(t("Shipping policy"))}</a><a href="{p}/policies/refund-policy">{esc(t("Refund policy"))}</a>'
            f'<a href="{p}/policies/terms-of-service">{esc(t("Terms of service"))}</a><a href="{p}/policies/privacy-policy">{esc(t("Privacy policy"))}</a></div></div>'
            f'<div class="onder"><span>© {date.today().year} Revaleur · Kleine Melanen 5, 4614 RG Bergen op Zoom · KvK 86792423 · {"Btw-nr" if taal == "nl" else "VAT"} NL004117227B97 · +31 6 3745 5991</span>'
            f'<div class="betaal"><span>iDEAL</span><span>Visa</span><span>Mastercard</span></div></div></div></footer>'
            f'<div class="lichtbak" role="dialog" aria-label="Foto"><img alt=""><button class="x" aria-label="{esc(t("Close"))}">{ic("x")}</button>'
            f'<button class="l" aria-label="{esc(t("Previous"))}">{ic("pijl-l")}</button><button class="r" aria-label="{esc(t("Next"))}">{ic("pijl")}</button><span class="n"></span></div>'
            + toestemming_sjabloon(taal)
            + f'<script>window.REVALEUR_API="{API}";window.REVALEUR_CFG={{klaviyo:"{KLAVIYO}",metricool:"{METRICOOL}",ads:"{GOOGLE_ADS}"}};'
              f'window.RV_T={json.dumps(js_teksten(taal), ensure_ascii=False)};</script>'
              f'<script src="{_ASSET.get("site.js", "/assets/site.js")}" defer></script></body></html>')


def toestemming_sjabloon(taal):
    p = pre(taal)
    if taal == "nl":
        tekst, ja, nee, beleid = ("We gebruiken cookies voor statistieken, advertenties en de nieuwsbrief. Kies je weigeren, dan werkt de winkel gewoon.",
                                  "Accepteren", "Weigeren", "Privacybeleid")
    else:
        tekst, ja, nee, beleid = ("We use cookies for statistics, ads and our newsletter. If you decline, the shop works just the same.",
                                  "Accept", "Decline", "Privacy policy")
    return (f'<template id="toestemming-sjabloon"><div id="toestemming" role="dialog" aria-live="polite"><div>{esc(tekst)} '
            f'<a href="{p}/policies/privacy-policy">{esc(beleid)}</a></div><div class="knoppen">'
            f'<button class="knop" id="tk-ja">{esc(ja)}</button><button class="knop rand" id="tk-nee">{esc(nee)}</button></div></div></template>')


ORGANISATIE = {"@context": "https://schema.org", "@type": "Organization", "@id": "https://revaleur.com/#organization", "name": "Revaleur", "url": DOMEIN + "/",
               "brand": {"@type": "Brand", "name": "Omnivaleur", "url": "https://omnivaleur.com/"},
               "logo": LOGO_OG, "email": MAIL, "sameAs": ["https://www.instagram.com/revaleurshop/", "https://www.youtube.com/@revaleur",
                                                         "https://www.tiktok.com/@revaleurvestige", "https://nl.pinterest.com/Revaleur/"]}


def _ld(obj):
    return f'<script type="application/ld+json">{json.dumps(obj, ensure_ascii=False)}</script>'


def kruimels(taal, pad, titel):
    pr = pre(taal)
    items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": DOMEIN + (pr or "/")}]
    if pad != "/":
        items.append({"@type": "ListItem", "position": 2, "name": titel.split(" – ")[0].split(" | ")[0], "item": DOMEIN + pr + pad})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}


def kruimelpad(taal, stappen):
    t = Tx(taal)
    delen = [f'<a href="{pre(taal) or "/"}">{esc(t("Home"))}</a>'] + [f'<a href="{u}">{esc(n)}</a>' if u else f'<span aria-current="page">{esc(n)}</span>' for n, u in stappen]
    return '<nav class="kruimel" aria-label="Breadcrumb">' + '<span aria-hidden="true">/</span>'.join(delen) + '</nav>'


def pagina(taal, pad, cat, titel, omschr, body, og=None, extra="", hreflang=True, og_type="website"):
    vol = (pre(taal) + (pad if pad != "/" else "")) or "/"
    vol = vol if vol in SEO else SEO_VIA_OMLEIDING.get(vol, vol)
    if SEO.get(vol, {}).get("title"):          # exact wat Shopify toonde
        titel = SEO[vol]["title"]
        omschr = SEO[vol].get("description") or omschr
    extra = _ld(ORGANISATIE) + _ld(kruimels(taal, pad, titel)) + extra
    return (head(titel, omschr, pad, taal, None if hreflang else False, og=og, extra=extra, og_type=og_type)
            + "<body>" + kop(taal, pad, cat) + body + voet(taal))


# ---------------------------------------------------------------- onderdelen
def kaart(p, taal, nr, rv=False):
    t = Tx(taal)
    pr = pre(taal)
    titel = _titel(p, taal)
    f = p["fotos"]
    koop = f'<span>{euro(p["prijs"], taal)}</span>'
    if p["retail"] and p["retail"] > p["prijs"]:
        koop = f'<s>{euro(p["retail"], taal)}</s>' + koop
    maat = maat_van(p)
    links = (f'<span class="label uit">{esc(t("Sold"))}</span>' if not p["beschikbaar"]
             else (f'<span class="label korting">-{korting(p)}%</span>' if korting(p) >= 10 else "<span></span>"))
    rechts = f'<span class="label">{esc(maat)}</span>' if maat else ""
    twee = img(f[1]["src"], 600, "", "twee", sizes="(max-width:900px) 50vw, 25vw") if len(f) > 1 else ""
    return (f'<a class="kaart{"" if p["beschikbaar"] else " verkocht"}{" rv" if rv else ""}" href="{pr}/products/{p["handle"]}" data-merk="{esc(p["merk"])}" data-prijs="{p["prijs"]}" '
            f'data-nr="{nr}" data-maat="{esc(maat)}" data-gender="{"|".join(gender(p))}" data-op="{1 if p["beschikbaar"] else 0}" data-soort="{esc(soort(p, taal))}" data-staat="{staat_sleutel(p)}" data-band="{prijsband(p["prijs"])}">'
            f'<div class="foto">{img(f[0]["src"], 600, titel, "een", sizes="(max-width:900px) 50vw, 25vw") if f else ""}{twee}'
            f'<div class="labels">{links}{rechts}</div></div>'
            f'<div class="tekst"><div class="merk">{esc(p["merk"])}</div><div class="tit">{esc(titel)}</div><div class="prijs">{koop}</div></div></a>')


def verwant(p, cat, n=4):
    kand = [x for x in cat["producten"] if x["beschikbaar"] and x["id"] != p["id"]]
    kand.sort(key=lambda x: str(x.get("gemaakt") or ""), reverse=True)
    kand.sort(key=lambda x: -(2 * (x["type"] == p["type"]) + (x["merk"] == p["merk"]) + (maat_van(x) == maat_van(p))))
    return kand[:n]


MATERIAAL_NL = {"cotton": "katoen", "wool": "wol", "merino wool": "merinowol", "polyester": "polyester", "cashmere": "kasjmier",
                "silk": "zijde", "linen": "linnen", "leather": "leer", "viscose": "viscose", "nylon": "nylon", "elastane": "elastaan",
                "acrylic": "acryl", "velvet": "fluweel", "tencel": "tencel", "100% merino wool": "100% merinowol"}
KLEUR_NL = {"grey": "grijs", "gray": "grijs", "blue": "blauw", "black": "zwart", "navy": "marineblauw", "beige": "beige",
            "light blue": "lichtblauw", "white": "wit", "brown": "bruin", "red": "rood", "dark green": "donkergroen", "mint": "mint",
            "purple": "paars", "green": "groen", "multi": "meerkleurig", "burgundy": "bordeaux", "yellow": "geel", "khaki": "kaki",
            "pink": "roze", "lilac": "lila", "orange": "oranje", "coral": "koraal", "turquoise": "turquoise", "dark blue": "donkerblauw",
            "cream": "crème", "olive": "olijfgroen", "dark grey": "donkergrijs", "light grey": "lichtgrijs"}
# Vaste zinnen uit de omschrijvingen: die staan nu in de Details of zijn verkooppraat, dus weg uit de lopende tekst.
_WEG = re.compile(r"^\s*(material|fit|grading|grade|original retailprice|materiaal|pasvorm|beoordeling|oorspronkelijke verkoopprijs)\s*:"
                  r"|questions welcome|vragen zijn welkom|heeft u vragen|5% off|5% korting|feel free to ask|stel ze gerust", re.I)
_SLIJT_NL = {"Any signs of wear that are subtle or hard to notice will be clearly highlighted with arrows in the photos":
             "Kleine gebruikssporen staan met pijlen op de foto's, zodat je precies weet wat je koopt.",
             "Some minor signs of wear that are visible in the pictures": "Lichte gebruikssporen, zichtbaar op de foto's.",
             "This item is new, and comes with the original tags": "Nieuw, met de originele labels.",
             "The item is brand new, and never worn": "Gloednieuw en nooit gedragen, zonder gebruikssporen."}
_STANDAARD_ZIN = re.compile(r"^(Authentic( designer)? .+ (from|by) .+ in size|This item in .+ condition is|Sourced from trusted|We are recognised"
                            r"|Shipping costs are optimized|🏷)", re.I)


def _veld(k, tekst):
    m = re.search(rf"^\s*{k}\s*:\s*(.+?)\s*$", tekst, re.M | re.I)
    return m.group(1) if m else ""


def kenmerken(p):
    """Materiaal, pasvorm, kleur, staatcijfer en nieuwprijs uit de vaste opbouw van de omschrijving."""
    tx = p.get("tekst") or ""
    kl = re.search(r"comes in ([\w /-]+?)\s*!", tx)
    gr = _veld("Grading", tx) or _veld("Grade", tx)
    m = re.match(r"(\d+)(?:\s*-\s*(\d))?\s*/?\s*10", gr)
    lo, hi = (int(m.group(1)), int(m.group(2) or m.group(1))) if m else (None, None)
    if lo is not None and lo > 10:
        lo = hi = None
    if lo is None:
        lo, hi = {"nieuw": (10, 10), "zeer-goed": (7, 8), "goed": (6, 6)}.get(staat_sleutel(p), (None, None))
    rp = re.search(r"Original Retail\s*price:\s*±?\s*€\s*(\d+)", tx, re.I)
    return {"materiaal": _veld("Material", tx), "pasvorm": _veld("Fit", tx), "kleur": kl.group(1).strip().lower() if kl else _veld("Colou?r", tx)[:40],
            "lo": lo, "hi": hi, "labels": bool(re.search(r"with tags|original tags", tx + gr, re.I)),
            "nieuwprijs": int(rp.group(1)) if rp else None}


def _vertaal_lijst(s, tabel):
    return re.sub(r"[A-Za-z][A-Za-z ]*[A-Za-z]|\b\w\b", lambda m: tabel.get(m.group(0).lower(), m.group(0)), s)


def staat_tekst(k, taal):
    t = Tx(taal)
    if k["hi"] is None:
        return ""
    if k["hi"] == 10:
        return t("New with tags") if k["labels"] else t("New")
    if k["hi"] == 9:
        return t("Like new")
    if k["hi"] >= 7:
        return t("Very good")
    return t("Good")


def schone_omschrijving(h):
    """Laat de lopende tekst staan, zonder regels die nu in de Details staan en zonder verkooppraat."""
    delen = re.split(r"(<br\s*/?>|</?p>)", h or "")
    uit = []
    for d in delen:
        if re.fullmatch(r"<br\s*/?>|</?p>", d or ""):
            uit.append(d)
        elif not _WEG.search(re.sub(r"<[^>]+>", "", d)):
            uit.append(d)
    s = "".join(uit)
    s = re.sub(r"(<br\s*/?>\s*){2,}", "<br>", s)
    s = re.sub(r"<p>\s*(<br\s*/?>\s*)*", "<p>", s)
    s = re.sub(r"(\s*<br\s*/?>)*\s*</p>", "</p>", s)
    s = re.sub(r"<p>\s*</p>", "", s)
    s = re.sub(r"^(\s*<br\s*/?>)+|(<br\s*/?>\s*)+$", "", s.strip())
    return s.strip()


def nl_omschrijving(p, k):
    """Nieuwe stukken hebben (nog) geen Nederlandse tekst uit Shopify: maak er een uit de vaste opbouw, eigen opmerkingen blijven staan."""
    sn = SOORT_NL.get(p.get("type") or "", p.get("type") or "stuk").lower()
    zinnen = [f"Authentiek designerstuk: een {sn} van {p['merk']}" + (f" in maat {maat_van(p)}" if maat_van(p) else "") + "."
              " De afmetingen staan op de foto's; leg ze naast een stuk dat je goed past."]
    for regel in (p.get("tekst") or "").split("\n"):
        r = regel.strip().rstrip(".!").strip()
        if not r or _WEG.search(r) or _STANDAARD_ZIN.search(r):
            continue
        vast = next((v for k_, v in _SLIJT_NL.items() if r.startswith(k_)), None)
        zinnen.append(vast or esc(regel.strip()))
    return "<p>" + "<br>".join(zinnen) + "</p>"


def staatmeter(k, taal):
    if k["hi"] is None:
        return ""
    t = Tx(taal)
    blokjes = "".join(f'<i class="{"aan" if i <= k["hi"] else ""}"></i>' for i in range(1, 11))
    cijfer = f'{k["lo"]}–{k["hi"]}' if k["lo"] != k["hi"] else str(k["hi"])
    return (f'<div class="staatmeter"><div class="kop"><b>{esc(staat_tekst(k, taal))}</b><span>{cijfer}/10</span></div>'
            f'<div class="blokjes" aria-hidden="true">{blokjes}</div>'
            f'<p>{esc(t("10 new · 9 like new, never worn · 7–8 very good, light signs of wear marked with arrows in the photos · 5–6 good, visible wear"))}</p></div>')


MEERVOUD_NL = {"Trui": "Truien", "Bodywarmer": "Bodywarmers", "Overhemd": "Overhemden", "Polo": "Polo's", "Coltrui": "Coltruien",
               "Half zip": "Half zips", "Hoodie": "Hoodies", "Pullover": "Pullovers", "Short": "Shorts", "Broek": "Broeken", "T-shirt": "T-shirts",
               "Vest": "Vesten", "Pak & colbert": "Pakken & colberts", "Jas": "Jassen", "Fleecejas": "Fleecejassen", "Chino": "Chino's",
               "Longsleeve": "Longsleeves"}
_DF = {}


def _daniel_cache(cat):
    if "f" not in _DF:
        _DF["f"] = daniel_foto(cat)
    return _DF["f"]


def _filterlink(pr, sleutel, waarde):
    from urllib.parse import quote
    return f'{pr}/collections/all?{sleutel}={quote(waarde)}'


def productpagina(p, taal, cat):
    t = Tx(taal)
    pr = pre(taal)
    origineel = p
    k = kenmerken(origineel)
    s = {}
    if taal == "nl":
        s = SEO.get(f'/nl/products/{p["handle"]}') or SEO.get(SEO_VIA_OMLEIDING.get(f'/nl/products/{p["handle"]}', ""), {})
        p = {**p, "titel": s.get("h1") or nl_titel(p["titel"]), "beschrijving": s.get("body") or nl_omschrijving(origineel, k)}
    f = p["fotos"]
    ZICHTBAAR = 7
    figs = "".join(f'<figure{" class=\"meer\"" if i >= ZICHTBAAR else ""}>{img(x["src"], 1200, p["titel"] if i == 0 else f"{p["titel"]} – foto {i + 1}", lazy=i > 0, sizes="(max-width:900px) 100vw, " + ("58vw" if i == 0 else "29vw"), extra=f" data-groot=\"{esc(x["src"])}\"")}</figure>'
                   for i, x in enumerate(f))
    meer_fotos = (f'<button type="button" class="knop rand allefotos" data-allefotos>{esc(t("Show all {n} photos").replace("{n}", str(len(f))))}</button>'
                  if len(f) > ZICHTBAAR else "")
    thumbs = "".join(f'<button class="{"aan" if i == 0 else ""}" aria-label="Foto {i + 1}">{img(x["src"], 200, "")}</button>' for i, x in enumerate(f))
    nav = (f'<button class="rond pijl-l" aria-label="{esc(t("Previous"))}">{ic("pijl-l")}</button><button class="rond pijl-r" aria-label="{esc(t("Next"))}">{ic("pijl")}</button>'
           f'<span class="teller">1 / {len(f)}</span>') if len(f) > 1 else ""
    # prijs: echte adviesprijs, anders de nieuwprijs die in de omschrijving staat
    if korting(p) > 0:
        retail = f'<s>{euro(p["retail"], taal)}</s><span class="bespaar">{esc(t("Save"))} {korting(p)}%</span>'
    elif k["nieuwprijs"] and k["nieuwprijs"] > p["prijs"] * 1.2:
        retail = (f'<span class="nieuwprijs">{esc(t("New price"))} ± {euro(k["nieuwprijs"], taal).replace(",00", "").replace(".00", "")}</span>'
                  f'<span class="bespaar">{esc(t("Save"))} {round(100 - 100 * p["prijs"] / k["nieuwprijs"])}%</span>')
    else:
        retail = ""
    klein = beeld(f[0]["src"], 200) if f else ""
    data = json.dumps({"id": p["id"], "h": p["handle"], "t": p["titel"], "p": p["prijs"], "img": klein})
    maat = maat_van(origineel)
    pasvorm = k["pasvorm"].replace(" Fit", "").replace(" fit", "") if k["pasvorm"] else ""
    st_kort = (f'{k["lo"]}–{k["hi"]}/10' if k["lo"] != k["hi"] else f'{k["hi"]}/10') if k["hi"] else staat_van(origineel, taal)
    tegels = "".join(f'<div><small>{esc(t(a))}</small><b>{esc(b)}</b></div>' for a, b in (("Size", maat), ("Fit", pasvorm), ("Condition", st_kort)) if b)
    vers = False
    try:
        vers = (date.today() - date.fromisoformat(str(origineel.get("gemaakt") or "")[:10])).days <= 14
    except ValueError:
        pass
    vers_html = f'<span class="vers">{esc(t("Just in"))}</span>' if vers and p["beschikbaar"] else ""
    if p["beschikbaar"]:
        knoppen = (f'<div class="koopknoppen"><button class="knop vol" data-in="{esc(t("In your cart"))}" data-add=\'{esc(data)}\'><span class="lbl">{esc(t("Add to cart"))}</span></button>'
                   f'<button type="button" class="knop rand" data-direct=\'{esc(data)}\'><span class="lbl">{esc(t("Buy now"))}</span></button></div>'
                   f'<div class="melding" data-ppfout style="display:none" role="alert"></div>')
        uniek = f'<p class="uniek">{esc(t("One of a kind: there is only 1. Once it is gone, it is gone."))}</p>'
        plak = (f'<div class="plakbalk" aria-hidden="true">{f"<img src=\"{esc(klein)}\" data-orig=\"{esc(f[0]["src"])}\" alt=\"\">" if f else ""}<div class="t"><b>{esc(p["titel"])}</b>{euro(p["prijs"], taal)}</div>'
                f'<button class="knop" tabindex="-1" data-in="{esc(t("In your cart"))}" data-add=\'{esc(data)}\'><span class="lbl">{esc(t("Add to cart"))}</span></button></div>')
        levering = (f'<div class="levering" data-levering data-prijs="{p["prijs"]}">{ic("truck")}<div><b data-levdatum>{esc(t("Shipped within 1 business day"))}</b>'
                    f'<label>{esc(t("Shipping to"))} <select data-ppland aria-label="{esc(t("Shipping to"))}"><option value="NL">{esc(t("Netherlands"))}</option><option value="BE">{esc(t("Belgium"))}</option>'
                    f'<option value="EU">{esc(t("Rest of Europe"))}</option><option value="INT">{esc(t("Outside Europe"))}</option></select>'
                    f' · <span data-levkost>{esc(t("Free"))}</span></label></div></div>')
    else:
        alt = _filterlink(pr, "maat", maat) if maat else f"{pr}/collections/all"
        knoppen = (f'<div class="verkochtblok"><b>{esc(t("This piece has been sold."))}</b>'
                   f'<a class="knop vol" href="{alt}">{esc(t("See everything in size {m}").replace("{m}", maat) if maat else t("View all"))}</a></div>')
        uniek = plak = levering = ""
    zeker = "".join(f'<li>{ic(i)}<span>{esc(t(s_))}</span></li>' for i, s_ in (
        ("schild", "100% authentic or 200% money-back"), ("truck", "Free shipping to NL & BE"),
        ("retour", "14 days return policy"), ("vink", "Verified Authentic & Cleaned")))
    merkcol = next((c["handle"] for c in cat["collecties"] if c["handle"] in MERK_HANDLES and col_naam(c, "en").lower() == p["merk"].lower()), None)
    merklink = f'<a class="merknaam" href="{pr}/collections/{merkcol}">{esc(p["merk"])}</a>' if merkcol else f'<span class="merknaam">{esc(p["merk"])}</span>'
    # details: alles wat een koper wil weten, als lijst (ook voor zoekmachines leesbaar)
    mat = _vertaal_lijst(k["materiaal"], MATERIAAL_NL).capitalize() if taal == "nl" and k["materiaal"] else k["materiaal"]
    kleur = (_vertaal_lijst(k["kleur"], KLEUR_NL) if taal == "nl" else k["kleur"]).capitalize() if k["kleur"] else ""
    rijen = [("Brand", p["merk"]), ("Category", soort(origineel, taal)), ("Size", maat), ("Fit", k["pasvorm"]), ("Material", mat),
             ("Colour", kleur), ("Condition", staat_tekst(k, taal) or staat_van(origineel, taal)), ("Item number", p["sku"])]
    details = '<dl class="detaillijst">' + "".join(f'<div><dt>{esc(t(a))}</dt><dd>{esc(b)}</dd></div>' for a, b in rijen if b) + "</dl>" + staatmeter(k, taal)
    foto_d = _daniel_cache(cat)
    vraag = f'mailto:{MAIL}?subject={quote_plus((t("Question about") + " " + p["titel"]))}'.replace("+", "%20")
    daniel = (f'<div class="daniel-check">{f"<img src=\"{esc(foto_d)}\" alt=\"Daniel\" width=\"56\" height=\"56\" loading=\"lazy\">" if foto_d else ""}<div>'
              f'<b>{esc(t("Checked by Daniel"))}</b><p>{esc(t("I checked, cleaned, measured and photographed this piece myself. Flaws are marked with arrows in the photos."))}</p>'
              f'<a class="tekstlink" href="{vraag}">{esc(t("Question about fit or measurements? Email me"))}</a></div></div>')
    ld = {"@context": "https://schema.org", "@type": "Product", "name": p["titel"], "sku": p["sku"],
          "image": [x["src"] for x in f[:6]], "description": origineel["tekst"][:500], "brand": {"@type": "Brand", "name": p["merk"]},
          **({"size": maat} if maat else {}), "category": p.get("type") or "",
          **({"material": k["materiaal"]} if k["materiaal"] else {}), **({"color": k["kleur"]} if k["kleur"] else {}),
          "offers": {"@type": "Offer", "url": f'{DOMEIN}{pr}/products/{p["handle"]}', "priceCurrency": "EUR", "price": f'{p["prijs"]:.2f}',
                     "seller": {"@type": "Organization", "name": "Revaleur"},
                     "itemCondition": "https://schema.org/NewCondition" if k["hi"] == 10 else "https://schema.org/UsedCondition",
                     "availability": "https://schema.org/InStock" if p["beschikbaar"] else "https://schema.org/SoldOut",
                     "shippingDetails": {"@type": "OfferShippingDetails", "shippingRate": {"@type": "MonetaryAmount", "value": "0", "currency": "EUR"},
                                         "shippingDestination": {"@type": "DefinedRegion", "addressCountry": ["NL", "BE"]},
                                         "deliveryTime": {"@type": "ShippingDeliveryTime",
                                                          "handlingTime": {"@type": "QuantitativeValue", "minValue": 0, "maxValue": 1, "unitCode": "DAY"},
                                                          "transitTime": {"@type": "QuantitativeValue", "minValue": 1, "maxValue": 2, "unitCode": "DAY"}}},
                     "hasMerchantReturnPolicy": {"@type": "MerchantReturnPolicy", "applicableCountry": "NL",
                                                 "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow",
                                                 "merchantReturnDays": 14, "returnMethod": "https://schema.org/ReturnByMail",
                                                 "returnFees": "https://schema.org/ReturnFeesCustomerResponsibility"}}}
    gerel = verwant(origineel, cat)
    rel = "".join(kaart(x, taal, i) for i, x in enumerate(gerel))
    al = {x["id"] for x in gerel} | {origineel["id"]}
    zelfde_maat = [x for x in _nieuwste(cat) if maat and maat_van(x) == maat and x["id"] not in al][:4] if maat else []
    maatrij = "".join(kaart(x, taal, i) for i, x in enumerate(zelfde_maat))
    op = [x for x in cat["producten"] if x["beschikbaar"]]
    ontdek = []
    if maat:
        n = sum(1 for x in op if maat_van(x) == maat)
        if n > 1:
            ontdek.append((_filterlink(pr, "maat", maat), t("Everything in size {m}").replace("{m}", maat), n))
    if merkcol:
        n = sum(1 for x in op if x["merk"].lower() == p["merk"].lower())
        if n > 1:
            ontdek.append((f"{pr}/collections/{merkcol}", t("More {b}").replace("{b}", p["merk"]), n))
    so = soort(origineel, taal)
    if so:
        n = sum(1 for x in op if soort(x, taal) == so)
        if n > 1:
            mv = (MEERVOUD_NL.get(so, so).lower() if taal == "nl" else (so if so.endswith(("s", "Wear")) else so + "s"))
            ontdek.append((_filterlink(pr, "soort", so), t("All {c}").replace("{c}", mv), n))
    ontdek_html = ('<nav class="ontdek" aria-label="' + esc(t("Shop more")) + '">' + "".join(
        f'<a href="{u}">{esc(l)} <small>{n}</small></a>' for u, l, n in ontdek) + "</nav>") if ontdek else ""
    bekeken = json.dumps({"h": p["handle"], "t": origineel["titel"], "n": p["titel"] if taal == "nl" else "", "m": p["merk"], "y": p["type"],
                          "i": beeld(f[0]["src"], 600) if f else "", "o": f[0]["src"] if f else "", "s": maat, "p": euro(p["prijs"], "en")}, ensure_ascii=False)
    body = (f'<div class="wrap"><div style="padding-top:18px">{kruimelpad(taal, [(p["merk"], f"{pr}/collections/{merkcol}" if merkcol else None), (p["titel"], None)])}</div>'
            f'<div class="pp" data-bekeken="{esc(bekeken)}"><div class="galerij"><div class="spoor{" ingeklapt" if meer_fotos else ""}">{figs}</div>{nav}{meer_fotos}<div class="thumbs">{thumbs if len(f) > 1 else ""}</div></div>'
            f'<div class="info"><div class="bovenregel">{merklink}{vers_html}</div><h1>{esc(p["titel"])}</h1>'
            f'<div class="prijsregel"><span class="nu">{euro(p["prijs"], taal)}</span>{retail}</div>'
            f'<div class="kerntegels">{tegels}</div>'
            f'<p class="maathulp">{ic("maat")}<span>{esc(t("Measurements are in the photos."))} <a href="{pr}/pages/size-chart-men">{esc(t("How to compare them"))}</a></span></p>'
            f'{uniek}{knoppen}{levering}'
            f'<div class="koopzeker"><a href="{pr}/pages/reviews"><span class="sterren">★★★★★</span> {esc(score_tekst(taal))}</a>'
            f'<span>{esc(t("Pay with"))} iDEAL, Visa, Mastercard</span></div>'
            f'<ul class="zekerheden">{zeker}</ul>{daniel}'
            f'<div class="acc"><details open><summary>{esc(t("Details"))}</summary><div>{details}</div></details>'
            f'<details><summary>{esc(t("Description"))}</summary><div class="rte">{schone_omschrijving(p["beschrijving"])}</div></details>'
            f'<details><summary>{esc(t("Shipping"))}</summary><div><p>{esc(t("Free shipping to NL & BE"))} · EU €3,95 · International €4,95 · {esc(t("Free from €100"))}. {esc(t("Shipped within 1 business day"))}.</p><a href="{pr}/policies/shipping-policy">{esc(t("Shipping policy"))}</a></div></details>'
            f'<details><summary>{esc(t("Returns"))}</summary><div><p>{esc(t("14 days return policy"))}.</p><a href="{pr}/pages/returns">{esc(t("Return an item"))}</a> · <a href="{pr}/policies/refund-policy">{esc(t("Refund policy"))}</a></div></details></div>'
            f'</div></div>{ontdek_html}</div>'
            + (f'<section class="sectie"><div class="wrap"><div class="sectie-kop"><h2>{esc(t("You may also like"))}</h2>'
               f'<a class="pijllink" href="{pr}/collections/all">{esc(t("View all"))}{ic("pijl")}</a></div><div class="raster">{rel}</div></div></section>' if rel else "")
            + (f'<section class="sectie" style="padding-top:0"><div class="wrap"><div class="sectie-kop"><h2>{esc(t("Also in size {m}").replace("{m}", maat))}</h2>'
               f'<a class="pijllink" href="{_filterlink(pr, "maat", maat)}">{esc(t("View all"))}{ic("pijl")}</a></div><div class="raster">{maatrij}</div></div></section>' if len(zelfde_maat) >= 4 else "")
            + f'<section class="sectie" id="onlangs" hidden style="padding-top:0"><div class="wrap"><div class="sectie-kop"><h2>{esc(t("Recently viewed"))}</h2></div><div class="raster"></div></div></section>'
            + plak)
    omschr = (f'Ontdek {p["titel"]} bij Revaleur: authentiek vintage designer, duurzaam geproduceerd, slechts {euro(p["prijs"], taal)}!'
              if taal == "nl" else
              f'Discover {p["titel"]} at Revaleur: authentic vintage designer, sustainably sourced, only {euro(p["prijs"], taal)}!')
    return pagina(taal, f'/products/{p["handle"]}', cat, f'{p["titel"]} - Revaleur', omschr, body,
                  og=f[0]["src"] if f else None, extra=_ld(ld), og_type="product")


def _volgorde(prods):
    """Nieuwste eerst; verkochte achteraan (dat doet site.js ook)."""
    return sorted(sorted(prods, key=lambda x: str(x.get("gemaakt") or ""), reverse=True), key=lambda x: not x["beschikbaar"])


def _filtergroep(naam, sleutel, opties, open_=False, chips=False):
    """opties: [(waarde, label)]; aantallen vult site.js in."""
    if len(opties) < 2:
        return ""
    if chips:
        inhoud = '<div class="maatchips">' + "".join(f'<label class="chip"><input type="checkbox" name="{sleutel}" value="{esc(w)}"><span>{esc(l)}</span></label>' for w, l in opties) + '</div>'
    else:
        inhoud = "".join(f'<label class="optie"><input type="checkbox" name="{sleutel}" value="{esc(w)}"><span>{esc(l)}</span><small data-tel-voor="{sleutel}|{esc(w)}"></small></label>' for w, l in opties)
    return f'<details class="groep"{" open" if open_ else ""}><summary>{esc(naam)}</summary><div>{inhoud}</div></details>'


def collectiepagina(c, prods, taal, cat):
    t = Tx(taal)
    pr = pre(taal)
    naam = col_naam(c, taal) if c["handle"] != "all" else ("All products" if taal == "en" else "Alle producten")
    op = [p for p in prods if p["beschikbaar"]]
    maten = sorted({maat_van(p) for p in op if maat_van(p)}, key=lambda m: (MATEN.index(m) if m in MATEN else (50 if m[:1].isdigit() else 60 if m[:1] == "W" else 99), m))
    soorten = sorted({soort(p, taal) for p in op if soort(p, taal)})
    merken = sorted({p["merk"] for p in op if p["merk"]})
    banden = [b for b in ("0-25", "25-50", "50-100", "100+") if any(prijsband(p["prijs"]) == b for p in op)]
    band_lbl = {"0-25": t("Under €25"), "25-50": "€25 – €50", "50-100": "€50 – €100", "100+": t("Over €100")}
    staten = [k for k in ("nieuw", "zeer-goed", "goed") if any(staat_sleutel(p) == k for p in op)]
    maatdelen = ""
    for g in MAATGROEPEN:
        lijst = sorted({maat_van(p) for p in op if maatgroep(p, maat_van(p)) == g}, key=lambda m: (MATEN.index(m) if m in MATEN else 99, m))
        if lijst:
            maatdelen += (f'<p class="maatkop">{esc(MAATGROEPEN[g][1 if taal == "nl" else 0])}</p>' if g != "letter" else "") + '<div class="maatchips">' + "".join(
                f'<label class="chip"><input type="checkbox" name="maat" value="{esc(m)}"><span>{esc(m)}</span></label>' for m in lijst) + '</div>'
    maatgroep_html = f'<details class="groep" open><summary>{esc(t("Size"))}</summary><div>{maatdelen}</div></details>' if len(maten) > 1 else ""
    genders = [g for g in GENDER_LABEL if any(g in gender(p) for p in op)]
    groepen = (_filtergroep(t("Gender"), "gender", [(g, GENDER_LABEL[g][1 if taal == "nl" else 0]) for g in genders], True)
               + maatgroep_html
               + _filtergroep(t("Category"), "soort", [(x, x) for x in soorten], len(soorten) <= 8)
               + _filtergroep(t("Brand"), "merk", [(x, x) for x in merken], len(merken) <= 8)
               + _filtergroep(t("Price"), "band", [(b, band_lbl[b]) for b in banden], True)
               + _filtergroep(t("Condition"), "staat", [(k, t(STAAT_LABEL[k])) for k in staten], True))
    heeft_verkocht = len(op) < len(prods)
    zijbalk = (f'<aside class="filters" id="filters" aria-label="{esc(t("Filters"))}"><div class="filters-kop"><h2>{esc(t("Filters"))}</h2>'
               f'<button type="button" data-filters-dicht aria-label="{esc(t("Close"))}">{ic("x")}</button></div><div class="filters-inhoud">'
               + (f'<label class="optie schakel"><input type="checkbox" name="beschikbaar" value="1" checked><span>{esc(t("Only available"))}</span></label>' if heeft_verkocht else "")
               + groepen + f'</div><div class="filters-voet"><button type="button" class="knop rand" data-wis>{esc(t("Clear all"))}</button>'
               f'<button type="button" class="knop" data-filters-dicht data-toon="{esc(t("Show {n} products"))}">{esc(t("Show {n} products").replace("{n}", str(len(op))))}</button></div></aside>')
    volg = _volgorde(prods)
    kaarten = "".join(kaart(p, taal, i, rv=False) for i, p in enumerate(volg))
    omschr_html = f'<p>{esc(c["omschrijving"])}</p>' if c.get("omschrijving") and len(c["omschrijving"]) < 400 else ""
    body = (f'<div class="wrap colkop">{kruimelpad(taal, [(naam, None)])}<h1>{esc(naam)}</h1>{omschr_html}</div>'
            f'<div class="wrap colgrid">{zijbalk}<div><div class="lijstbalk">'
            f'<button type="button" class="knop rand filterknop" data-filters-open>{esc(t("Filters"))} <b id="filteraantal"></b></button>'
            f'<span class="telling"><b id="telling">{len(op)}</b> {esc(t("products"))}</span><div id="actief" class="actief"></div>'
            f'<select id="sorteer" class="veld" aria-label="{esc(t("Sort by"))}"><option value="nieuw">{esc(t("Newest"))}</option><option value="laag">{esc(t("Price: low to high"))}</option><option value="hoog">{esc(t("Price: high to low"))}</option></select></div>'
            f'<div class="raster drie" id="raster">{kaarten}</div><p class="geen" style="display:none">{esc(t("Nothing found"))} <button type="button" class="tekstlink" data-wis style="background:none;border:0;cursor:pointer">{esc(t("Clear all"))}</button></p></div></div>'
            f'<div class="lade-achter filters-achter"></div>')
    og = volg[0]["fotos"][0]["src"] if volg and volg[0]["fotos"] else None
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": c["titel"], "url": f'{DOMEIN}{pr}/collections/{c["handle"]}',
          "mainEntity": {"@type": "ItemList", "numberOfItems": len(op),
                         "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f'{DOMEIN}{pr}/products/{p["handle"]}'} for i, p in enumerate([x for x in volg if x["beschikbaar"]][:40])]}}
    return pagina(taal, f'/collections/{c["handle"]}', cat, f'{c["titel"]} | Revaleur', f'{c["titel"]} – authentic vintage designer clothing', body,
                  og=og, extra=_ld(ld))


# Reviews komen van Daniels Vinted-profiel (@revaleurnl). Score en aantal met de hand bijwerken (stand 04-12-2026).
VINTED_PROFIEL = "https://www.vinted.nl/member/35817973?tab=feedback"
VINTED_SCORE, VINTED_AANTAL = 4.9, 790


def score_tekst(taal):
    s = f"{VINTED_SCORE:.1f}".replace(".", "," if taal == "nl" else ".")
    return f"{s} · {VINTED_AANTAL} reviews" + (" op Vinted" if taal == "nl" else " on Vinted")


_rv = SITE / "reviews.json"
REVIEWS = json.loads(_rv.read_text()) if _rv.exists() else []   # export van de Vinted-reviews (naam = Vinted-gebruiker, tekst, sterren, datum)


def reviewblok(taal):
    if not REVIEWS:
        return ""
    kop_ = "Wat klanten zeggen" if taal == "nl" else "What customers say"
    goed = sorted(REVIEWS, key=lambda r: -len(r["tekst"]))[:16]
    items = "".join(f'<div class="review"><span class="sterren" aria-label="{r["sterren"]}/5">{"★" * r["sterren"]}</span>'
                    + (f' <b>{esc(r["titel"])}</b>' if r["titel"] else "")
                    + f'<p>{esc(r["tekst"])}</p><small>{esc(r["naam"])}, {esc(datum_tekst(r["datum"], taal))}</small></div>' for r in goed)
    alle = "Alle reviews" if taal == "nl" else "All reviews"
    return (f'<section class="sectie zacht" id="reviews"><div class="wrap"><div class="sectie-kop"><h2>{kop_}</h2>'
            f'<a class="pijllink" href="{pre(taal)}/pages/reviews">{alle} · {esc(score_tekst(taal))}{ic("pijl")}</a></div>'
            f'<div class="slider">{items}</div></div></section>')


def reviewpagina(taal, cat):
    nl = taal == "nl"
    titel = "Reviews van klanten" if nl else "Customer reviews"
    rijen = sorted(REVIEWS, key=lambda r: r["datum"], reverse=True)
    items = "".join(f'<div class="review"><span class="sterren" aria-label="{r["sterren"]}/5">{"★" * r["sterren"]}</span>'
                    + (f' <b>{esc(r["titel"])}</b>' if r["titel"] else "")
                    + f'<p>{esc(r["tekst"])}</p><small>{esc(r["naam"])} · {esc(datum_tekst(r["datum"], taal))} · Vinted</small></div>' for r in rijen)
    uitleg = ("Revaleur verkoopt ook op Vinted, als @revaleurnl. Daar laten kopers na elke bestelling een beoordeling achter, "
              "en die kan niemand aanpassen of weghalen. Hieronder staat een deel ervan; de volledige lijst, ook de minder goede, staat op het profiel."
              if nl else
              "Revaleur also sells on Vinted, as @revaleurnl. Buyers leave a rating after every order there, and nobody can edit or remove it. "
              "Below is a selection; the full list, including the less positive ones, is on the profile.")
    knop = "Bekijk alle reviews op Vinted" if nl else "See all reviews on Vinted"
    s = f"{VINTED_SCORE:.1f}".replace(".", "," if nl else ".")
    body = (f'<div class="wrap" style="padding-top:18px">{kruimelpad(taal, [(titel, None)])}</div>'
            f'<section class="sectie" style="padding-top:20px"><div class="wrap"><div class="reviewkop"><div class="getal"><b>{s}</b><span class="sterren">★★★★★</span>'
            f'<small>{VINTED_AANTAL} reviews {"op" if nl else "on"} Vinted</small></div><div><h1>{esc(titel)}</h1><p>{esc(uitleg)}</p>'
            f'<a class="knop" href="{VINTED_PROFIEL}" target="_blank" rel="noopener">{esc(knop)}{ic("pijl")}</a></div></div>'
            f'<div class="slider" style="margin-top:36px">{items}</div></div></section>')
    omschr = (f"{s} uit {VINTED_AANTAL} reviews op Vinted. Lees wat kopers van Revaleur zeggen, controleerbaar op ons Vinted-profiel."
              if nl else f"{s} from {VINTED_AANTAL} reviews on Vinted. Read what buyers say about Revaleur, verifiable on our Vinted profile.")
    return pagina(taal, "/pages/reviews", cat, f"{titel} | Revaleur", omschr, body)


def _blogkaart(a, taal, cls="blogkaart"):
    titel, inhoud, omschr = _blog(a, taal)
    t = Tx(taal)
    foto = f'<div class="foto">{img(eigen_beeld(a), 800, titel, sizes="(max-width:900px) 100vw, 33vw") if eigen_beeld(a) else omslag(titel)}</div>'
    return (f'<a class="{cls}" href="{pre(taal)}/blogs/news/{a["handle"]}">{foto}<small>{esc(datum_tekst(a["datum"], taal))}</small>'
            f'<h3>{esc(titel)}</h3><p>{esc(omschr)}</p></a>')


MAANDEN = {"nl": "januari februari maart april mei juni juli augustus september oktober november december",
           "en": "January February March April May June July August September October November December"}


def datum_tekst(d, taal):
    try:
        j, m, dag = str(d)[:10].split("-")
        return f"{int(dag)} {MAANDEN[taal].split()[int(m) - 1]} {j}"
    except Exception:  # noqa: BLE001
        return str(d or "")


def daniel_foto(cat):
    """Daniels foto staat (als data:-afbeelding) in het auteursblok van de artikelen; los bestand via _ontlast."""
    for a in cat["artikelen"]:
        m = re.search(r'data:image/(?:jpeg|jpg|png|webp);base64,[A-Za-z0-9+/=]+', a.get("html") or "")
        if m:
            return _ontlast(m.group(0)).split('"')[0]
    return ""


def _nieuwste(cat):
    return sorted([p for p in cat["producten"] if p["beschikbaar"]], key=lambda p: p["gemaakt"], reverse=True)


def home(cat, taal):
    t = Tx(taal)
    pr = pre(taal)
    nl = taal == "nl"
    nieuw = _nieuwste(cat)
    op = nieuw
    cols = {c["handle"]: c for c in cat["collecties"]}
    # hero: navy band met een "rek" van echte stukken dat langzaam loopt (Daniel koos ontwerp E, 04-12-2026).
    # Alleen foto's zonder nummers of verpakking: kop_stukken.json; aanvullen met de nieuwste die niet op de zwarte lijst staan.
    ks = json.loads((SITE / "kop_stukken.json").read_text()) if (SITE / "kop_stukken.json").exists() else {"stukken": [], "niet": []}
    per_handle = {p["handle"]: p for p in nieuw if p["fotos"]}
    rek = [per_handle[h] for h in ks["stukken"] if h in per_handle]
    rek += [p for p in nieuw if p["fotos"] and p["handle"] not in ks["niet"] and p not in rek][:max(0, 18 - len(rek))]
    rek = rek[:18]
    vier = []
    def rekkaart(p, i, kopie):
        verberg = ' aria-hidden="true" tabindex="-1"' if kopie else ""
        return (f'<a href="{pr}/products/{p["handle"]}" class="rk"{verberg}>{img(p["fotos"][0]["src"], 600, "" if kopie else _titel(p, taal), lazy=kopie or i > 2)}'
                f'<span class="rk-prijs">{esc(p["merk"])} <i>{esc(maat_van(p))}</i> {euro(p["prijs"], taal)}</span></a>')
    kolommen = ""
    for k, (richting, duur) in enumerate((("rek-op", 46), ("rek-neer", 54), ("rek-op", 40))):
        deel = rek[k::3]
        if deel:
            kolommen += (f'<div class="rkol"><div class="rloop {richting}" style="--duur:{duur}s">'
                         + "".join(rekkaart(p, i, False) for i, p in enumerate(deel)) + "".join(rekkaart(p, i, True) for i, p in enumerate(deel)) + "</div></div>")
    h1 = (("Designer herenkleding.", "Tweedehands.", "Met de hand gecontroleerd.") if nl else ("Designer menswear.", "Second-hand.", "Checked by hand."))
    lead = ("Ralph Lauren, Suitsupply, Massimo Dutti en meer, voor een deel van de nieuwprijs. Elk stuk is er maar één keer: verkocht is weg."
            if nl else "Ralph Lauren, Suitsupply, Massimo Dutti and more, for a fraction of the new price. Every piece is one of a kind: once it's sold, it's gone.")
    hero = (f'<section class="kopband rekkop"><div class="wrap"><div class="kb-tekst">'
            f'<h1>{esc(h1[0])}<br><em>{esc(h1[1])}</em><br>{esc(h1[2])}</h1><p>{esc(lead)}</p><div class="knoppen"><a class="knop goud" href="{pr}/collections/latest-products-1">{esc(t("Shop new arrivals"))}</a>'
            f'<a class="knop licht" href="{pr}/collections/all">{"Alle" if nl else "All"} {len(op)} {"stukken" if nl else "pieces"}</a></div>'
            f'<p class="kb-score"><span class="sterren">★★★★★</span> {esc(score_tekst(taal))}</p></div>'
            f'<div class="rek" aria-label="{"Uitgelichte stukken" if nl else "Featured pieces"}">{kolommen}</div></div></section>')
    feiten = "".join(f"<span>{esc(t(x))}</span>" for x in ("Free shipping to NL & BE", "14 days return policy", "100% authentic or 200% money-back",
                                                       "Shipped within 1 business day", "Secure checkout via Stripe: iDEAL and cards"))
    # winkelen op maat (snelste weg voor wie zijn maat weet)
    maten = [m for m in MATEN if sum(1 for p in op if maat_van(p) == m) >= 3]
    maatblok = "".join(f'<a class="maatknop" href="{pr}/collections/all?maat={m}"><b>{m}</b><small>{sum(1 for p in op if maat_van(p) == m)}</small></a>' for m in maten)
    tegels = []
    for h in CAT_HANDLES:
        if h not in cols:
            continue
        leden = [p for p in _leden(cols[h], cat) if p["beschikbaar"] and p["fotos"]]
        if len(leden) < 3:
            continue
        foto = sorted(leden, key=lambda p: p["gemaakt"], reverse=True)[0]["fotos"][0]["src"]
        tegels.append(f'<a class="cat" href="{pr}/collections/{h}"><div class="foto">{img(foto, 600, "", sizes="(max-width:900px) 42vw, 16vw")}</div>'
                      f'<div class="onder"><b>{esc(col_naam(cols[h], taal))}</b><small>{len(leden)}</small></div></a>')
    merken = "".join(f'<a class="merk-tegel" href="{pr}/collections/{h}"><b>{esc(col_naam(cols[h], taal))}</b><small>{sum(1 for p in _leden(cols[h], cat) if p["beschikbaar"])}</small></a>'
                     for h in MERK_HANDLES if h in cols and any(p["beschikbaar"] for p in _leden(cols[h], cat)))
    stappen = ([("Elk stuk gecontroleerd", "Ik controleer op vlekken, gaatjes en echtheid, maak het schoon en meet het op. De maten staan op de foto's."),
                ("Betalen en verzenden", "Betaal met iDEAL of kaart. Je pakket gaat binnen 1 werkdag de deur uit, gratis in Nederland en België."),
                ("Past het niet?", "Je hebt 14 dagen. Meld je retour aan via je bestelpagina en je krijgt je geld terug.")] if nl else
               [("Every piece checked", "I check for stains, holes and authenticity, clean it and measure it. The measurements are in the photos."),
                ("Pay and ship", "Pay with iDEAL or card. Your parcel ships within 1 business day, free to the Netherlands and Belgium."),
                ("Doesn't fit?", "You have 14 days. Register your return on your order page and you get your money back.")])
    stapblok = "".join(f'<div class="stap"><span class="nr">{i + 1}</span><h3>{esc(k)}</h3><p>{esc(v)}</p></div>' for i, (k, v) in enumerate(stappen))
    foto = daniel_foto(cat)
    citaat = ("Ik wilde me altijd goed kleden: tijdloos, zelfverzekerd, scherp. Maar de winkelprijzen voelden gestoord. Revaleur was mijn antwoord: echte designermode, zonder de opslag, zonder de verspilling."
              if nl else "I always wanted to dress well: timeless, confident, sharp. But retail prices felt insane. Revaleur was my answer: real designer fashion, without the markup, without the waste.")
    daniel = (f'<section class="sectie zacht"><div class="wrap"><div class="van-daniel">{f"<img src=\"{foto}\" alt=\"Daniel\" loading=\"lazy\">" if foto else "<span></span>"}'
              f'<div><h2>{"Hoi, ik ben Daniel" if nl else "Hi, I am Daniel"}</h2><blockquote>{esc(citaat)}</blockquote>'
              f'<p>{"Ik run Revaleur sinds augustus 2024 vanuit Bergen op Zoom. Een vraag over een stuk? Mail naar info@revaleur.com, ik antwoord zelf." if nl else "I have run Revaleur from Bergen op Zoom since August 2024. A question about a piece? Email info@revaleur.com, I answer myself."}</p>'
              f'<p class="naam">Daniel<small>{"Oprichter van Revaleur" if nl else "Founder of Revaleur"}</small></p>'
              f'<a class="tekstlink" href="{pr}/pages/our-mission">{esc(t("Read our mission"))}</a></div></div></div></section>')
    blogs = sorted(cat["artikelen"], key=lambda a: (bool(eigen_beeld(a)), a["datum"]), reverse=True)[:3]
    blogblok = (f'<section class="sectie"><div class="wrap"><div class="sectie-kop"><h2>{esc(t("From the blog"))}</h2>'
                f'<a class="pijllink" href="{pr}/blogs/news">{esc(t("View all"))}</a></div><div class="blogs">{"".join(_blogkaart(a, taal) for a in blogs)}</div></div></section>') if blogs else ""
    body = (hero + f'<div class="wrap"><div class="feiten">{feiten}</div></div>'
            + f'<section class="sectie"><div class="wrap"><div class="sectie-kop"><h2>{esc(t("Our latest products, live now"))}</h2>'
              f'<a class="pijllink" href="{pr}/collections/latest-products-1">{esc(t("View all"))}</a></div>'
              f'<div class="raster">{"".join(kaart(p, taal, i) for i, p in enumerate([x for x in nieuw if x not in vier][:8]))}</div>'
              f'<p style="text-align:center;margin-top:34px"><a class="knop rand" href="{pr}/collections/latest-products-1">{esc(t("Shop the latest products"))}</a></p></div></section>'
            + (f'<section class="sectie zacht"><div class="wrap"><div class="sectie-kop"><h2>{"Shop op jouw maat" if nl else "Shop your size"}</h2>'
               f'<span class="score">{"Alle maten zijn met de hand nagemeten" if nl else "Every size is measured by hand"}</span></div><div class="maatrij">{maatblok}</div></div></section>' if maatblok else "")
            + f'<section class="sectie"><div class="wrap"><div class="sectie-kop"><h2>{esc(t("Shop by category"))}</h2>'
              f'<a class="pijllink" href="{pr}/collections/all">{esc(t("View all"))}</a></div><div class="cats">{"".join(tegels[:6])}</div></div></section>'
            + f'<section class="sectie" style="padding-top:0"><div class="wrap"><div class="sectie-kop"><h2>{"Zo werkt het" if nl else "How it works"}</h2></div><div class="stappen">{stapblok}</div></div></section>'
            + daniel
            + f'<section class="sectie"><div class="wrap"><div class="sectie-kop"><h2>{esc(t("Shop by brand"))}</h2></div><div class="merken">{merken}</div></div></section>'
            + reviewblok(taal) + blogblok)
    titel = "Revaleur | Authentieke Vintage Designer Kleding" if nl else "Revaleur | Authentic Vintage Designer Clothing"
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": "Revaleur", "url": DOMEIN + (pr or "/"),
           "potentialAction": {"@type": "SearchAction", "target": f"{DOMEIN}{pr}/search?q={{search_term_string}}",
                               "query-input": "required name=search_term_string"}},
          {"@context": "https://schema.org", "@type": "MensClothingStore", "name": "Revaleur", "url": DOMEIN + "/", "image": LOGO_OG,
           "email": MAIL, "telephone": "+31637455991", "priceRange": "€€",
           "address": {"@type": "PostalAddress", "streetAddress": "Kleine Melanen 5", "postalCode": "4614 RG",
                       "addressLocality": "Bergen op Zoom", "addressCountry": "NL"}}]
    return pagina(taal, "/", cat, titel, t("Vintage designer fashion for a timeless wardrobe"), body, extra="".join(_ld(x) for x in ld))


def missiepagina(taal, cat):
    t = Tx(taal)
    pr = pre(taal)
    nl = taal == "nl"
    foto = daniel_foto(cat)
    if nl:
        kop_, intro = "Onze missie", "Vintage designerkleding betrouwbaar, transparant en duurzaam maken. Sinds augustus 2024."
        blokken = [("Waar we vandaan komen", ["We lanceerden Revaleur in augustus 2024 om op te lossen wat de meeste vintagewinkels over het hoofd zien: onduidelijke maten, verborgen gebreken en gebrek aan transparantie.",
                                             "Wat begon als een persoonlijke frustratie werd een missie: vintage kopen net zo betrouwbaar en gemakkelijk maken als nieuw kopen."]),
                   ("Waar we naartoe gaan", ["Revaleur groeit uit tot meer dan een webshop: misschien een showroom, een capsulelijn of een contentstudio. Altijd met duidelijkheid, vertrouwen en tijdloze stijl als basis.",
                                            "Want tweedehands hoeft niet tweederangs te zijn. Het betekent slimmere keuzes, echte impact en mode die blijft."])]
        zelf = ("Ook van ons: Omnivaleur", "Elk stuk van Revaleur staat op meer dan één plek. Om dat bij te houden bouwde ik mijn eigen programma. Dat heet nu ", "Omnivaleur", " en andere tweedehandsverkopers gebruiken het ook, voor Marktplaats, 2dehands, Vinted en eBay.", "https://omnivaleur.com/nl/over-ons")
        werk = [("Opgemeten", "Elk stuk meet ik met de hand op: borstbreedte, lengte en mouwlengte, in centimeters op de foto's."),
                ("Beoordeeld", "Elk stuk krijgt een eerlijke staat: nieuw met labels, zeer goed of goed. Gebreken staan op de foto's."),
                ("Gecontroleerd", "Ik controleer labels, stiksels en details op echtheid. 100% authentiek of 200% van je geld terug."),
                ("Verzonden", "Binnen 1 werkdag de deur uit, gratis in Nederland en België, en 14 dagen om te retourneren.")]
        citaat = "Ik wilde me altijd goed kleden: tijdloos, zelfverzekerd, scherp. Maar de winkelprijzen voelden gestoord. Honderden euro's voor een overhemd, duizenden voor een jas... het klopte gewoon niet. Revaleur was mijn antwoord: echte designermode, zonder de opslag, zonder de verspilling."
        cijfers = [("aug. 2024", "begonnen"), (f"{VINTED_AANTAL}", "reviews op Vinted, gemiddeld 4,9"), ("2.700 liter", "water bespaard per stuk ten opzichte van nieuw"), ("14 dagen", "om te retourneren")]
        hoe, rol = "Hoe ik werk", "Daniel, oprichter van Revaleur"
    else:
        kop_, intro = "Our mission", "Making designer vintage trustworthy, transparent and sustainable. Since August 2024."
        blokken = [("Where we come from", ["We launched Revaleur in August 2024 to fix what most vintage shops overlook: unclear sizing, hidden flaws and a lack of transparency.",
                                          "What started as a personal frustration became a mission: to make buying vintage feel as reliable and effortless as buying new."]),
                   ("Where we are going", ["Revaleur is growing into more than a webshop: perhaps a showroom, a capsule line or a content studio. Always rooted in clarity, trust and timeless style.",
                                          "Because secondhand shouldn't mean second-rate. It should mean smarter choices, real impact and fashion that lasts."])]
        zelf = ("Also ours: Omnivaleur", "Every Revaleur piece is for sale in more than one place. To keep track of that I built my own software. It is now called ", "Omnivaleur", " and other second-hand sellers use it too, for Marktplaats, 2dehands, Vinted and eBay.", "https://omnivaleur.com/about")
        werk = [("Measured", "I measure every piece by hand: chest width, length and sleeve length, in centimetres in the photos."),
                ("Graded", "Every piece gets an honest condition: new with tags, very good or good. Flaws are shown in the photos."),
                ("Checked", "I check labels, stitching and details for authenticity. 100% authentic or 200% of your money back."),
                ("Shipped", "Out the door within 1 business day, free to the Netherlands and Belgium, with 14 days to return.")]
        citaat = "I always wanted to dress well: timeless, confident, sharp. But retail prices felt insane. Hundreds for a shirt, thousands for a jacket... it just didn't make sense. Revaleur was my answer: real designer fashion, without the markup, without the waste."
        cijfers = [("Aug 2024", "founded"), (f"{VINTED_AANTAL}", "reviews on Vinted, 4.9 on average"), ("2,700 litres", "of water saved per piece compared to new"), ("14 days", "to return")]
        hoe, rol = "How I work", "Daniel, founder of Revaleur"
    nieuw = _nieuwste(cat)[:4]
    body = (f'<section class="kopband smal"><div class="wrap"><div class="kb-tekst">{kruimelpad(taal, [(kop_, None)])}<img class="kb-logo" src="/assets/logo-goud.png" alt="" width="118" height="81">'
            f'<h1>{esc(kop_)}</h1><p>{esc(intro)}</p></div></div></section>'
            f'<section class="sectie"><div class="wrap missie-grid"><div>'
            + "".join(f'<h2>{esc(k)}</h2>' + "".join(f'<p>{esc(x)}</p>' for x in ps) for k, ps in blokken)
            + f'<h2>{esc(zelf[0])}</h2><p>{esc(zelf[1])}<a href="{zelf[4]}">{esc(zelf[2])}</a>{esc(zelf[3])}</p>'
            + f'</div><figure class="citaat">{f"<img src=\"{foto}\" alt=\"Daniel\">" if foto else ""}<blockquote>{esc(citaat)}</blockquote><figcaption>{esc(rol)}</figcaption></figure></div></section>'
            f'<section class="sectie zacht"><div class="wrap"><div class="sectie-kop"><h2>{esc(hoe)}</h2></div><div class="stappen vier">'
            + "".join(f'<div class="stap"><span class="nr">{i + 1}</span><h3>{esc(k)}</h3><p>{esc(v)}</p></div>' for i, (k, v) in enumerate(werk))
            + f'</div></div></section><section class="sectie"><div class="wrap"><div class="cijferrij">'
            + "".join(f'<div><b>{esc(k)}</b><small>{esc(v)}</small></div>' for k, v in cijfers)
            + f'</div></div></section><section class="sectie" style="padding-top:0"><div class="wrap"><div class="sectie-kop"><h2>{esc(t("New arrivals"))}</h2>'
              f'<a class="pijllink" href="{pr}/collections/latest-products-1">{esc(t("View all"))}</a></div><div class="raster">{"".join(kaart(p, taal, i) for i, p in enumerate(nieuw))}</div></div></section>')
    return pagina(taal, "/pages/our-mission", cat, f'{kop_} – Revaleur', intro, body)


MEETSCHEMA = """<svg viewBox="0 0 640 300" role="img" aria-labelledby="ms-t" class="meetschema"><title id="ms-t">{titel}</title>
<defs><marker id="pk" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#8a7134"/></marker></defs>
<g fill="#fff" stroke="#0b1220" stroke-width="2.5" stroke-linejoin="round">
<path d="M120 40 L160 28 Q180 46 200 28 L240 40 L300 100 L272 124 L240 96 L240 250 L120 250 L120 96 L88 124 L60 100 Z"/>
<path d="M430 30 L540 30 L548 270 L500 270 L486 110 L472 270 L424 270 Z"/></g>
<g stroke="#8a7134" stroke-width="2" marker-start="url(#pk)" marker-end="url(#pk)" fill="none">
<line x1="124" y1="112" x2="236" y2="112"/><line x1="104" y1="40" x2="104" y2="246"/><line x1="246" y1="44" x2="290" y2="94"/>
<line x1="434" y1="20" x2="536" y2="20"/><line x1="490" y1="118" x2="498" y2="266"/></g>
<g font-family="Montserrat,sans-serif" font-size="14" font-weight="700" fill="#0b1220">
<text x="180" y="105" text-anchor="middle">A</text><text x="92" y="150" text-anchor="end">B</text><text x="282" y="64">C</text>
<text x="485" y="14" text-anchor="middle">D</text><text x="506" y="200">E</text></g></svg>"""


def maatpagina(taal, cat):
    t = Tx(taal)
    pr = pre(taal)
    nl = taal == "nl"
    titel = "Maattabel en afmetingen" if nl else "Size chart and measurements"
    uitleg = (["Elk stuk bij Revaleur meet ik met de hand op. De maten staan op de foto's van elk product, in centimeters.",
               "Vintage valt anders dan moderne kleding en het label zegt weinig. Leg een kledingstuk dat jou goed past plat neer, meet het op dezelfde manier en vergelijk het met de foto's."]
              if nl else ["Every piece at Revaleur is measured by hand. The measurements are in the photos of each product, in centimetres.",
                          "Vintage fits differently from modern clothing and the label says little. Lay a garment that fits you well flat, measure it the same way and compare it with the photos."])
    punten = ([("A", "Borstbreedte", "van oksel tot oksel, plat gemeten. Keer twee is je borstomtrek."),
               ("B", "Lengte", "vanaf het hoogste punt van de schouder tot de onderkant."),
               ("C", "Mouwlengte", "vanaf de schoudernaad tot het einde van de manchet."),
               ("D", "Taille", "plat over de bovenkant van de broek. Keer twee is je tailleomtrek."),
               ("E", "Binnenbeen", "vanaf het kruis tot de onderkant van de pijp.")] if nl else
              [("A", "Chest width", "armpit to armpit, measured flat. Double it for your chest circumference."),
               ("B", "Length", "from the highest point of the shoulder to the hem."),
               ("C", "Sleeve length", "from the shoulder seam to the end of the cuff."),
               ("D", "Waist", "flat across the top of the trousers. Double it for your waist circumference."),
               ("E", "Inseam", "from the crotch to the hem of the leg.")])
    tip = ("Twijfel je? Mail naar info@revaleur.com met de naam van het artikel en je eigen maten, dan help ik je graag." if nl
           else "Not sure? Email info@revaleur.com with the item name and your own measurements and I will gladly help.")
    body = (f'<div class="inhoud breed">{kruimelpad(taal, [(titel, None)])}<h1>{esc(titel)}</h1>'
            + "".join(f"<p>{esc(x)}</p>" for x in uitleg)
            + f'<div class="meetblok">{MEETSCHEMA.format(titel=esc(titel))}<dl class="meetlijst">'
            + "".join(f'<div><dt><span>{k}</span>{esc(n)}</dt><dd>{esc(v)}</dd></div>' for k, n, v in punten)
            + f'</dl></div><p>{_linkjes(esc(tip))}</p><p><a class="knop" href="{pr}/collections/all">{esc(t("See all products"))}</a></p></div>')
    return pagina(taal, "/pages/size-chart-men", cat, f"{titel} – Revaleur", uitleg[0], body)


def tekstpagina(titel, tekst, taal, cat, pad, omschr=""):
    regels = [r for r in tekst.splitlines() if r.strip()]
    if regels and len(regels[0].strip()) < 70 and not regels[0].strip().endswith((".", ":")):
        titel = regels[0].strip().title() if regels[0].strip().isupper() else regels[0].strip()
        tekst = "\n".join(regels[1:])
    body = f'<div class="inhoud">{kruimelpad(taal, [(titel, None)])}<h1>{esc(titel)}</h1>{tekst_naar_html(tekst)}</div>'
    return pagina(taal, pad, cat, f"{titel} – Revaleur", omschr or tekst[:150], body)


def winkelmand(taal, cat):
    t = Tx(taal)
    pr = pre(taal)
    body = (f'<div class="wrap" id="winkelmand"><div class="colkop">{kruimelpad(taal, [(t("Your cart"), None)])}<h1>{esc(t("Your cart"))}</h1></div>'
            f'<div class="leegmand" style="display:none">{ic("tas")}<p>{esc(t("Your cart is empty"))}</p><a class="knop" href="{pr}/collections/latest-products-1">{esc(t("Continue shopping"))}</a></div>'
            f'<div class="vol mand"><div><div id="mandbody"></div><p style="margin-top:18px"><a class="pijllink" href="{pr}/collections/all">{ic("pijl-l")}{esc(t("Continue shopping"))}</a></p></div>'
            f'<div class="overzicht"><h2 style="font-size:16px;letter-spacing:.1em">{esc(t("Order summary"))}</h2>'
            f'<label for="land" class="veldlabel">{esc(t("Country"))}</label><select id="land" class="veld"><option value="NL">{esc(t("Netherlands"))}</option><option value="BE">{esc(t("Belgium"))}</option>'
            f'<option value="EU">{esc(t("Rest of Europe"))}</option><option value="INT">{esc(t("Outside Europe"))}</option></select>'
            f'<div id="mandvoortgang"></div>'
            f'<div class="rij"><span>{esc(t("Subtotal"))}</span><b id="sub"></b></div><div class="rij"><span>{esc(t("Shipping costs"))}</span><b id="sh"></b></div>'
            f'<div class="rij totaal"><span>{esc(t("Total"))}</span><span id="tot"></span></div>'
            f'<div class="melding" id="fout" style="display:none" role="alert"></div>'
            f'<button class="knop vol" id="afrekenen"><span class="lbl">{esc(t("Checkout"))}</span></button>'
            f'<div class="betaal"><span>iDEAL</span><span>Visa</span><span>Mastercard</span></div>'
            f'<small style="text-align:center;color:var(--stil)">{esc(t("Secure checkout via Stripe: iDEAL and cards"))}</small></div></div></div>')
    return pagina(taal, "/cart", cat, f'{t("Your cart")} – Revaleur', "", body, hreflang=False)


def zoekpagina(taal, cat):
    t = Tx(taal)
    body = (f'<div class="wrap colkop"><h1>{esc(t("Search results"))}: <span id="zoekterm"></span></h1><p><b id="zoektelling">0</b> {esc(t("results"))}</p></div>'
            f'<div class="wrap" style="margin-top:20px"><div class="raster" id="zoekresultaat"></div></div>')
    return pagina(taal, "/search", cat, f'{t("Search results")} – Revaleur', "", body, hreflang=False)


def bedankt(taal, cat):
    t = Tx(taal)
    body = (f'<div class="inhoud" id="bedankt" style="text-align:center"><div><div style="width:72px;height:72px;border-radius:50%;background:var(--goud-l);color:var(--goud-d);display:flex;align-items:center;justify-content:center;margin:0 auto 18px">{ic("vink")}</div>'
            f'<h1>{esc(t("Thank you for your order"))}</h1>'
            f'<p>{esc(t("We have sent a confirmation to your email. You will get a tracking link when your order ships."))}</p>'
            f'<p style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:24px"><a class="knop" href="{pre(taal) or "/"}">{esc(t("Back to the shop"))}</a>'
            f'<a class="knop rand" href="{pre(taal)}/pages/order-status">{esc(t("Order status"))}</a></p></div></div>')
    return pagina(taal, "/bedankt", cat, f'{t("Thank you for your order")} – Revaleur', "", body, hreflang=False)


def blogindex(taal, cat):
    t = Tx(taal)
    arts = sorted(cat["artikelen"], key=lambda a: a["datum"], reverse=True)
    kaarten = "".join(_blogkaart(a, taal, "blogkaart") for a in arts)
    body = (f'<div class="wrap colkop">{kruimelpad(taal, [(t("Blog"), None)])}<h1>{esc(t("Blog"))}</h1></div>'
            f'<div class="wrap" style="margin-top:24px"><div class="blogs" style="row-gap:42px">{kaarten}</div></div>')
    return pagina(taal, "/blogs/news", cat, "News – Revaleur", "Revaleur news", body)


_BLOBS = {}   # in de tekst geplakte afbeeldingen (data:-URL) -> los bestand in /assets/, geschreven in bouw()


def _ontlast(h):
    """Een data:-afbeelding (de auteursfoto stond 215 keer als 23 KB tekst in de artikelen) wordt een gecachet bestand."""
    import base64
    import hashlib

    def vervang(m):
        soort, data = m.group(1), m.group(2)
        naam = f"blog-{hashlib.sha1(data.encode()).hexdigest()[:10]}.{'png' if 'png' in soort else 'jpg'}"
        if naam not in _BLOBS:
            try:
                _BLOBS[naam] = base64.b64decode(data)
            except Exception:  # noqa: BLE001
                return m.group(0)
        return f'/assets/{naam}" loading="lazy'
    return re.sub(r'data:image/(jpeg|jpg|png|webp);base64,([A-Za-z0-9+/=]+)', vervang, h or "")


def _blog(a, taal):
    """(titel, html, omschrijving) in de taal van de pagina; zonder NL-vertaling de Engelse tekst (zoals Shopify)."""
    if taal == "nl" and a.get("html_nl"):
        return a.get("titel_nl") or a["titel"], _ontlast(a["html_nl"]), a.get("beschrijving_nl") or _kort(a["html_nl"])
    return a["titel"], _ontlast(a.get("html") or ""), a.get("beschrijving") or _kort(a.get("html") or "")


_STANDAARD_BEELD = set()   # og-afbeelding die bij veel artikelen gelijk is (het logo): geen echte foto


def eigen_beeld(a):
    return a.get("beeld") if a.get("beeld") and a["beeld"] not in _STANDAARD_BEELD else None


def omslag(titel):
    return f'<div class="omslag">{LOGO_SVG}<span>Revaleur Blog</span></div>'


def artikel(a, taal, cat):
    t = Tx(taal)
    titel, inhoud, omschr = _blog(a, taal)
    meer = [x for x in sorted(cat["artikelen"], key=lambda x: x["datum"], reverse=True) if x["handle"] != a["handle"]][:3]
    beeld_ = f'<div class="artikel-beeld">{img(eigen_beeld(a), 1400, titel, lazy=False, sizes="(max-width:1100px) 100vw, 1100px")}</div>' if eigen_beeld(a) else ""
    body = (f'<article><div class="wrap"><div class="artikel-kop">{kruimelpad(taal, [(t("Blog"), pre(taal) + "/blogs/news"), (titel, None)])}'
            f'<h1>{esc(titel)}</h1><small style="color:var(--stil)">{esc(datum_tekst(a["datum"], taal))}</small></div>{beeld_}</div>'
            f'<div class="inhoud">{inhoud}</div></article>'
            + (f'<section class="sectie zacht"><div class="wrap"><div class="sectie-kop"><h2>{esc(t("From the blog"))}</h2><a class="pijllink" href="{pre(taal)}/blogs/news">{esc(t("View all"))}{ic("pijl")}</a></div>'
               f'<div class="blogs">{"".join(_blogkaart(x, taal) for x in meer)}</div></div></section>' if meer else ""))
    return pagina(taal, f'/blogs/news/{a["handle"]}', cat, f'{titel} – Revaleur', omschr, body, og=a.get("beeld") or None, og_type="article")


def _kort(h):
    h = re.sub(r"<(style|script)[^>]*>.*?</\1>", " ", h or "", flags=re.S | re.I)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()[:155]


def statuspagina(taal, cat, retour=False):
    t = Tx(taal)
    teksten = {"bezig": t("Checking…"), "nietgevonden": t("Order not found. Check the number and email address."),
               "betaald": t("Paid"), "verzonden": t("Shipped"), "bezorgd": t("Delivered"), "terug": t("Refunded"),
               "deels": t("Partly refunded"), "volg": t("Track your parcel"), "termijn": t("The 14-day return period for this order has ended."),
               "welke": t("Which items do you want to return?"), "reden": t("Reason (optional)"), "aanmelden": t("Register return"),
               "gelukt": t("Your return is registered. You will get an email with the return address and return number."),
               "kies": t("Select at least one item."), "fout": t("Something went wrong. Please email info@revaleur.com."),
               "tot": t("Return possible until")}
    titel = t("Return an item") if retour else t("Order status")
    uitleg = (t("You can return items within 14 days after delivery. Fill in your order number and email address, choose the items and you will get the return address by email. Return shipping is at your own cost; the refund follows within 5 business days after we receive the parcel.")
              if retour else t("Fill in your order number (from your confirmation email) and email address to see the status of your order."))
    body = (f'<div class="inhoud">{kruimelpad(taal, [(titel, None)])}<h1>{esc(titel)}</h1><p>{esc(uitleg)}</p>'
            f'<form id="statusform" class="formulier kaartje" data-t="{esc(json.dumps(teksten, ensure_ascii=False))}"{" data-retour=1" if retour else ""}>'
            f'<label for="s-nr" class="veldlabel">{esc(t("Order number"))}</label><input class="veld" id="s-nr" name="nummer" placeholder="1234" required inputmode="numeric">'
            f'<label for="s-em" class="veldlabel">{esc(t("Email used for the order"))}</label><input class="veld" id="s-em" type="email" name="email" required autocomplete="email">'
            f'<button class="knop">{esc(t("Look up order"))}</button></form><div id="statusuit" aria-live="polite"></div>'
            + (f'<p style="margin-top:30px"><a href="{pre(taal)}/policies/refund-policy">{esc(t("Refund policy"))}</a></p>' if retour else "") + '</div>')
    pad = "/pages/returns" if retour else "/pages/order-status"
    return pagina(taal, pad, cat, f'{titel} – Revaleur', uitleg[:155], body)


def niet_gevonden(taal, cat):
    t = Tx(taal)
    nieuw = sorted([p for p in cat["producten"] if p["beschikbaar"]], key=lambda p: p["gemaakt"], reverse=True)[:4]
    body = (f'<div class="inhoud" style="text-align:center"><h1>{esc(t("Page not found"))}</h1>'
            f'<p>{esc(t("This page doesn\'t exist (anymore). Perhaps the item has been sold: every piece is unique."))}</p>'
            f'<p style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:24px"><a class="knop" href="{pre(taal)}/collections/latest-products-1">{esc(t("Shop new arrivals"))}</a>'
            f'<a class="knop rand" href="{pre(taal)}/search" data-zoek>{esc(t("Search"))}</a></p></div>'
            f'<div class="wrap"><div class="raster">{"".join(kaart(p, taal, i) for i, p in enumerate(nieuw))}</div></div>')
    return pagina(taal, "/404", cat, f'{t("Page not found")} – Revaleur', "", body, hreflang=False)


def faq_pagina(taal, cat):
    t = Tx(taal)
    tekst = PAGINA_NL.get("contact-us", "") if taal == "nl" else lees_beleid("pages_contact-us")
    vorm = (f'<form id="contactform" class="formulier kaartje" data-ok="{esc(t("Thanks! Your message has been sent. I\'ll get back to you soon."))}" data-fout="{esc(t("Sending failed. Please email info@revaleur.com."))}">'
            f'<label for="c-naam" class="veldlabel">{esc(t("Name"))}</label><input class="veld" id="c-naam" name="naam" autocomplete="name">'
            f'<label for="c-em" class="veldlabel">{esc(t("Email"))}</label><input class="veld" id="c-em" type="email" name="email" required autocomplete="email">'
            f'<input name="website" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true">'
            f'<label for="c-ber" class="veldlabel">{esc(t("Comment"))}</label><textarea class="veld" id="c-ber" name="bericht" rows="5" required></textarea><button class="knop">{esc(t("Send"))}</button>'
            f'<p class="melding" id="contactmelding" style="display:none" role="status"></p></form>')
    body = (f'<div class="inhoud">{kruimelpad(taal, [(t("Contact us"), None)])}<h1>{esc(t("Contact us"))}</h1><p><a href="mailto:{MAIL}">{MAIL}</a> · +31 6 3745 5991</p>{vorm}'
            f'<div style="margin-top:40px">{tekst_naar_html(tekst.split("Frequently Asked Questions",1)[-1] if taal == "en" else tekst)}</div></div>')
    return pagina(taal, "/pages/contact-us", cat, f'{t("Contact us")} – Revaleur', "", body)


# ---------------------------------------------------------------- hoofd
def schrijf(dist, pad, inhoud):
    """/a/b/ wordt a/b.html: Cloudflare Pages serveert die als /a/b, zonder slash en zonder doorverwijzing (zoals Shopify)."""
    schoon = pad.strip("/")
    f = dist / (f"{schoon}.html" if schoon else "index.html")
    if Path(pad).suffix and not pad.endswith("/"):
        f = dist / pad.lstrip("/")
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(inhoud, encoding="utf-8")


def bouw(dist: Path = SITE / "dist"):
    cat = json.loads((SITE / "data" / "catalogus.json").read_text())
    # De 3-voor-1 deal bestaat niet bij het afrekenen (Daniel, 07-12-2026): geen pagina, wel doorverwijzen.
    cat["collecties"] = [c for c in cat["collecties"] if c["handle"] != "1-2-vintage-deal"]
    if dist.exists():
        shutil.rmtree(dist)
    dist.mkdir(parents=True)
    shutil.copytree(SITE / "assets", dist / "assets")
    import hashlib
    for naam in ("site.css", "site.js"):   # naam met inhoudshash: /assets/* staat een jaar in de cache
        inhoud = (ONTWERP / naam).read_bytes()
        stam, ext = naam.split(".")
        doel = f"{stam}.{hashlib.sha1(inhoud).hexdigest()[:10]}.{ext}"
        (dist / "assets" / doel).write_bytes(inhoud)
        _ASSET[naam] = f"/assets/{doel}"
    from collections import Counter
    _STANDAARD_BEELD.clear()
    _STANDAARD_BEELD.update(b for b, n in Counter(a.get("beeld") for a in cat["artikelen"]).items()
                            if b and (n >= 5 or "ae438542f50b5c62" in b))   # het logo blijft standaard, ook als er nog maar een paar over zijn
    by_id = {p["id"]: p for p in cat["producten"]}
    urls = []
    for taal in ("en", "nl"):
        pr = pre(taal)
        schrijf(dist, f"{pr}/", home(cat, taal))
        urls.append(f"{pr}/")
        alle = {"handle": "all", "titel": "All products" if taal == "en" else "Alle producten", "producten": [p["id"] for p in cat["producten"]]}
        for c in cat["collecties"] + ([] if any(c["handle"] == "all" for c in cat["collecties"]) else [alle]):
            leden = [by_id[i] for i in c["producten"] if i in by_id]
            if c["handle"] == "all":
                leden = cat["producten"]
            schrijf(dist, f"{pr}/collections/{c['handle']}/", collectiepagina(c, leden, taal, cat))
            urls.append(f"{pr}/collections/{c['handle']}")
        for p in cat["producten"]:
            schrijf(dist, f"{pr}/products/{p['handle']}/", productpagina(p, taal, cat))
            urls.append(f"{pr}/products/{p['handle']}")
        T_ = Tx(taal)
        for naam, titel in (("shipping-policy", "Shipping policy"), ("refund-policy", "Refund policy"),
                            ("terms-of-service", "Terms of service"), ("privacy-policy", "Privacy policy")):
            txt = PAGINA_NL.get(naam, "") if taal == "nl" else ""
            txt = txt or lees_beleid(f"policies_{naam}") or lees_beleid(f"pages_{naam}") or titel
            schrijf(dist, f"{pr}/policies/{naam}/", tekstpagina(T_(titel), txt, taal, cat, f"/policies/{naam}"))
            urls.append(f"{pr}/policies/{naam}")
        mis = PAGINA_NL.get("our-mission", "") if taal == "nl" else ""
        schrijf(dist, f"{pr}/pages/our-mission/", missiepagina(taal, cat))
        schrijf(dist, f"{pr}/pages/contact-us/", faq_pagina(taal, cat))
        schrijf(dist, f"{pr}/pages/size-chart-men/", maatpagina(taal, cat))
        schrijf(dist, f"{pr}/pages/reviews/", reviewpagina(taal, cat))
        urls += [f"{pr}/pages/our-mission", f"{pr}/pages/contact-us", f"{pr}/pages/size-chart-men", f"{pr}/pages/reviews"]
        schrijf(dist, f"{pr}/blogs/news/", blogindex(taal, cat))
        urls.append(f"{pr}/blogs/news")
        for a in cat["artikelen"]:
            schrijf(dist, f"{pr}/blogs/news/{a['handle']}/", artikel(a, taal, cat))
            urls.append(f"{pr}/blogs/news/{a['handle']}")
        schrijf(dist, f"{pr}/cart/", winkelmand(taal, cat))
        schrijf(dist, f"{pr}/search/", zoekpagina(taal, cat))
        schrijf(dist, f"{pr}/bedankt/", bedankt(taal, cat))
        schrijf(dist, f"{pr}/pages/order-status/", statuspagina(taal, cat))
        schrijf(dist, f"{pr}/pages/returns/", statuspagina(taal, cat, retour=True))
        urls.append(f"{pr}/pages/returns")
        # Cloudflare Pages toont de dichtstbijzijnde 404.html met status 404 (zonder dit bestand: de homepage met 200)
        (dist / pr.lstrip("/") / "404.html").write_text(niet_gevonden(taal, cat), encoding="utf-8")
    for naam, data in _BLOBS.items():
        (dist / "assets" / naam).write_bytes(data)
    # zoekindex, sitemap, robots, headers
    idx = [{"h": p["handle"], "t": p["titel"], "n": _titel(p, "nl"), "m": p["merk"], "y": p["type"], "s": maat_van(p),
            "i": beeld(p["fotos"][0]["src"], 600) if p["fotos"] else "", "o": p["fotos"][0]["src"] if p["fotos"] else "",
            "p": euro(p["prijs"], "en")} for p in cat["producten"] if p["beschikbaar"]]
    (dist / "search-index.json").write_text(json.dumps(idx, ensure_ascii=False))
    def x(v):
        return html.escape(str(v), quote=False)
    items = "".join(
        f"<item><g:id>{x(p['sku'])}-{x(p['id'])}</g:id><title>{x(p['titel'])}</title><description>{x(p['tekst'][:4900] or p['titel'])}</description>"
        f"<link>{DOMEIN}/products/{p['handle']}</link>"
        + (f"<g:image_link>{x(p['fotos'][0]['src'])}</g:image_link>" if p["fotos"] else "")
        + "".join(f"<g:additional_image_link>{x(f['src'])}</g:additional_image_link>" for f in p["fotos"][1:10])
        + f"<g:availability>{'in_stock' if p['beschikbaar'] else 'out_of_stock'}</g:availability><g:price>{p['prijs']:.2f} EUR</g:price>"
        f"<g:brand>{x(p['merk'] or 'Revaleur')}</g:brand><g:condition>used</g:condition><g:identifier_exists>no</g:identifier_exists>"
        f"<g:google_product_category>1604</g:google_product_category><g:product_type>{x(p['type'])}</g:product_type>"
        f"<g:shipping><g:country>NL</g:country><g:service>Standard</g:service><g:price>0.00 EUR</g:price></g:shipping></item>"
        for p in cat["producten"] if p["beschikbaar"])
    (dist / "feeds").mkdir(exist_ok=True)
    (dist / "feeds" / "google-merchant.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" xmlns:g="http://base.google.com/ns/1.0"><channel><title>Revaleur</title>'
        f"<link>{DOMEIN}</link><description>Vintage designer clothing</description>{items}</channel></rss>", encoding="utf-8")
    sm = "".join(f"<url><loc>{DOMEIN}{u if u != '/' else '/'}</loc></url>" for u in urls)
    (dist / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>')
    (dist / f"{INDEXNOW_SLEUTEL}.txt").write_text(INDEXNOW_SLEUTEL)   # IndexNow (Bing): de blogmachine meldt nieuwe artikelen aan
    (dist / "robots.txt").write_text(f"User-agent: *\nDisallow: /cart\nDisallow: /nl/cart\nDisallow: /search\nDisallow: /nl/search\nDisallow: /bedankt\nSitemap: {DOMEIN}/sitemap.xml\n")
    (dist / "_headers").write_text("/assets/*\n  Cache-Control: public, max-age=31536000, immutable\n/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n")
    oud = "".join(f"{pr}/products/{van} {pr}/products/{naar} 301\n" for van, naar in cat.get("omleidingen", {}).items() for pr in ("", "/nl"))
    # Shopify had vertaalde collectienamen in het NL en eigen pagina's; zelfde bestemming als de Engelse.
    nl_col = NL_COLLECTIES
    vast = "".join(f"/nl/collections/{van} /nl/collections/{naar} 301\n" for van, naar in nl_col.items())
    vast += ("/pages/data-sharing-opt-out /policies/privacy-policy 301\n/nl/pages/data-sharing-opt-out /nl/policies/privacy-policy 301\n"
             "/account /pages/order-status 302\n/account/* /pages/order-status 302\n/nl/account /nl/pages/order-status 302\n/nl/account/* /nl/pages/order-status 302\n"
             "/blogs/news.atom /blogs/news 301\n/blogs /blogs/news 301\n/nl/blogs /nl/blogs/news 301\n"
             "/collections/1-2-vintage-deal /collections/all 301\n/nl/collections/1-2-vintage-deal /nl/collections/all 301\n")
    (dist / "_redirects").write_text(oud + vast + "/collections/*/products/* /products/:splat 301\n/nl/collections/*/products/* /nl/products/:splat 301\n")
    return len(urls)


if __name__ == "__main__":
    n = bouw(Path(sys.argv[1]) if len(sys.argv) > 1 else SITE / "dist")
    print(n, "pagina's gebouwd")
