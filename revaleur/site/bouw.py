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


def tekst_naar_html(t):
    uit, lijst = [], []
    for r in [x.strip() for x in t.splitlines() if x.strip()]:
        uit.append(f"<p>{esc(r)}</p>")
    return "\n".join(uit + lijst)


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

CSS = """
@font-face{font-family:Montserrat;font-weight:500;src:url(/assets/m500.woff2) format('woff2');font-display:swap}
@font-face{font-family:Montserrat;font-weight:700;src:url(/assets/m700.woff2) format('woff2');font-display:swap}
:root{--goud:#B89A50;--rood:#E02229;--inkt:#121212;--grijs:#f3f3f3;--lijn:#e5e5e5}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;font:500 15px/1.6 Montserrat,system-ui,sans-serif;color:var(--inkt);background:#fff}
a{color:inherit}img{max-width:100%;height:auto;display:block}
.wrap{max-width:1600px;margin:0 auto;padding:0 20px}
.bar1{background:var(--rood);color:#fff;text-align:center;font-weight:700;font-size:13px;letter-spacing:.04em;text-transform:uppercase;padding:10px 12px}
.bar2{background:var(--goud);color:var(--inkt);font-weight:700;font-size:13px;letter-spacing:.04em;text-transform:uppercase;padding:8px 20px;display:flex;align-items:center;justify-content:center;gap:16px;position:relative}
.bar2 .soc{position:absolute;left:20px;display:flex;gap:14px}.bar2 .soc a{text-decoration:none;font-size:12px}
header.top{border-bottom:1px solid var(--lijn);background:#fff;position:sticky;top:0;z-index:20}
header.top .wrap{display:flex;align-items:center;gap:28px;height:78px}
header.top .logo img{height:62px;width:auto}
nav.main{display:flex;gap:22px;flex:1;align-items:center}
nav.main a,nav.main summary{text-transform:uppercase;font-size:13px;letter-spacing:.08em;text-decoration:none;cursor:pointer;list-style:none;opacity:.82}
nav.main a:hover,nav.main summary:hover{opacity:1}
nav.main details{position:relative}nav.main details>div{position:absolute;top:100%;left:0;background:#fff;border:1px solid var(--lijn);padding:10px 0;min-width:220px;box-shadow:0 8px 24px #0001}
nav.main details>div a{display:block;padding:7px 18px;text-transform:none;letter-spacing:0;font-size:14px;opacity:1}
.tools{display:flex;gap:18px;align-items:center;font-size:13px}.tools a{text-decoration:none}
.cartlink{position:relative;font-size:20px}.cartlink b{position:absolute;top:-8px;right:-12px;background:var(--inkt);color:#fff;border-radius:99px;font-size:11px;min-width:18px;height:18px;line-height:18px;text-align:center}
#menuknop{display:none;background:none;border:0;font-size:24px;cursor:pointer}
h1,h2{text-transform:uppercase;letter-spacing:.02em;line-height:1.2}h1{font-size:30px;margin:28px 0 12px}h2{font-size:22px}
.hero{position:relative;min-height:560px;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;background:#0b1220;overflow:hidden}
.hero img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.55}.hero>div{position:relative;padding:20px}
.hero h1{font-size:44px;margin:0 0 10px}.hero p{font-weight:700;text-transform:uppercase;opacity:.85;margin:0 0 24px}
.knop{display:inline-block;background:var(--inkt);color:#fff;border:0;border-radius:8px;padding:15px 30px;font:700 14px Montserrat,sans-serif;letter-spacing:.08em;text-transform:uppercase;text-decoration:none;cursor:pointer;text-align:center}
.knop.wit{background:#fff;color:var(--inkt)}.knop.rand{background:#fff;color:var(--inkt);border:1px solid var(--inkt)}.knop:disabled{background:#bbb;cursor:not-allowed}
.raster{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:22px 0 40px}
.kaart{text-decoration:none;position:relative;display:block}.kaart .foto{aspect-ratio:3/4;background:var(--grijs);overflow:hidden}.kaart .foto img{width:100%;height:100%;object-fit:cover}
.kaart .merk{font-size:12px;opacity:.6;text-transform:uppercase;letter-spacing:.06em;margin-top:8px}.kaart .tit{font-size:14px;margin:2px 0}
.prijs{font-weight:700}.prijs s{opacity:.55;font-weight:500;margin-right:6px}.prijs .nu{color:var(--inkt)}
.badge{position:absolute;top:8px;left:8px;background:var(--rood);color:#fff;font-size:11px;font-weight:700;padding:3px 8px;border-radius:99px}.badge.uit{background:var(--inkt)}
.filters{display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin:8px 0 8px}.filters select,.filters input,input.veld,select.veld,textarea.veld{font:500 14px Montserrat,sans-serif;padding:10px 12px;border:1px solid #bbb;border-radius:8px;background:#fff}
.pp{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:48px;margin:36px 0}
.galerij .groot{background:var(--grijs)}.galerij .groot img{width:100%}.galerij .thumbs{display:grid;grid-template-columns:repeat(6,1fr);gap:8px;margin-top:8px}.galerij .thumbs img{cursor:pointer;aspect-ratio:1;object-fit:cover;border:2px solid transparent}.galerij .thumbs img.aan{border-color:var(--inkt)}
.info{text-align:center}.info h1{font-size:25px}.info .prijsregel{font-size:20px;font-weight:700;margin:8px 0}.info .prijsregel s{color:var(--rood);margin-right:8px}
.info .groen{color:#1a7a1a;font-size:13px;font-weight:700}.punten{list-style:none;padding:0;margin:20px 0;text-align:left;display:grid;gap:10px;font-weight:700;text-transform:uppercase;font-size:14px}.punten li:before{content:"✓ ";}
.unik{color:#c0392b;font-weight:700;font-size:14px;margin:16px 0}.info .knop{width:100%;margin:6px 0}
.beschr{text-align:left;margin-top:24px;font-weight:500}.beschr details{border-top:1px solid var(--lijn);padding:12px 0}.beschr summary{font-weight:700;text-transform:uppercase;font-size:13px;letter-spacing:.06em;cursor:pointer}
.inhoud{max-width:860px;margin:0 auto;padding:12px 20px 60px}.inhoud h2,.inhoud h3{margin-top:30px}
footer{background:var(--grijs);margin-top:60px;padding:40px 0;font-size:14px}footer .wrap{display:grid;grid-template-columns:2fr 1fr 1fr 1fr;gap:30px}footer a{display:block;text-decoration:none;margin:4px 0}footer .klein{grid-column:1/-1;opacity:.7;font-size:12px}
.winkelmand table{width:100%;border-collapse:collapse}.winkelmand td{padding:14px 8px;border-bottom:1px solid var(--lijn);vertical-align:middle}.winkelmand td:first-child{width:96px}.winkelmand td img{width:80px;min-width:80px;aspect-ratio:1;object-fit:cover}
#toestemming{position:fixed;left:12px;right:12px;bottom:12px;z-index:50;background:#fff;border:1px solid var(--lijn);border-radius:12px;padding:16px 18px;box-shadow:0 6px 30px rgba(0,0,0,.15);max-width:560px;margin:0 auto;font-size:14px}#toestemming .knoppen{display:flex;gap:10px;margin-top:12px;flex-wrap:wrap}
.reviews{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:16px;margin:20px 0}.review{background:var(--grijs);border-radius:10px;padding:16px}.review p{margin:6px 0}.sterren{color:var(--goud);letter-spacing:2px}
.kaartje{background:var(--grijs);border-radius:8px;padding:14px 18px;margin:14px 0}.melding{background:#fdecea;color:#7a1b13;border-radius:8px;padding:12px 16px;margin:14px 0}
.zoek{display:none;background:#fff;border-bottom:1px solid var(--lijn);padding:12px 0}.zoek.aan{display:block}
.pillen{display:flex;gap:10px;flex-wrap:wrap;margin:14px 0}.pillen a{border:1px solid var(--lijn);padding:7px 14px;border-radius:99px;text-decoration:none;font-size:13px}
.taal a{font-weight:700;text-decoration:none}.taal a.huidig{text-decoration:underline}
@media(max-width:900px){.raster{grid-template-columns:repeat(2,1fr);gap:10px}.pp{grid-template-columns:1fr;gap:20px}footer .wrap{grid-template-columns:1fr 1fr}
 .hero h1{font-size:28px}.hero{min-height:420px}nav.main{display:none;position:absolute;top:78px;left:0;right:0;background:#fff;flex-direction:column;align-items:flex-start;padding:14px 20px;border-bottom:1px solid var(--lijn)}nav.main.open{display:flex}
 #menuknop{display:block}header.top .wrap{gap:12px;height:64px}header.top .logo img{height:46px;width:46px}header.top .tools{margin-left:auto}.tools .land{display:none}.bar2 .soc{display:none}nav.main details>div{position:static;box-shadow:none;border:0}}
"""

JS = r"""
(function(){
var L=document.documentElement.lang,NL=L==='nl',P=NL?'/nl':'';
var API=window.REVALEUR_API,KEY='revaleur_cart_v1';
function get(){try{return JSON.parse(localStorage.getItem(KEY)||'[]')}catch(e){return[]}}
function set(c){try{localStorage.setItem(KEY,JSON.stringify(c))}catch(e){}badge()}
function badge(){var n=get().length,b=document.querySelector('.cartlink b');if(b){b.textContent=n;b.style.display=n?'block':'none'}}
window.rvCart={get:get,set:set,add:function(p){var c=get();if(!c.some(function(x){return x.id===p.id}))c.push(p);set(c)},rm:function(id){set(get().filter(function(x){return x.id!==id}))}};
badge();
document.querySelectorAll('[data-add]').forEach(function(b){
 var p=JSON.parse(b.getAttribute('data-add'));
 function sync(){if(get().some(function(x){return x.id===p.id})){b.textContent=b.dataset.in;b.onclick=function(){location.href=P+'/cart'}}else{b.textContent=b.dataset.add_t}}
 b.dataset.add_t=b.textContent;sync();
 b.addEventListener('click',function(){if(!get().some(function(x){return x.id===p.id})){rvCart.add(p);sync();location.href=P+'/cart'}});
});
var m=document.getElementById('menuknop');if(m)m.onclick=function(){document.querySelector('nav.main').classList.toggle('open')};
var zk=document.getElementById('zoekknop');if(zk)zk.onclick=function(e){e.preventDefault();var z=document.getElementById('zoek');z.classList.toggle('aan');var i=z.querySelector('input');i.focus()};
document.querySelectorAll('.thumbs img').forEach(function(t){t.onclick=function(){document.querySelector('.groot img').src=t.dataset.groot;document.querySelectorAll('.thumbs img').forEach(function(x){x.classList.remove('aan')});t.classList.add('aan')}});
// collectie: sorteren en filteren op merk
var raster=document.getElementById('raster');
if(raster&&document.getElementById('sorteer')){
 var kaarten=[].slice.call(raster.children);
 function toepas(){var s=document.getElementById('sorteer').value,m=document.getElementById('merkfilter').value;
  var z=kaarten.filter(function(k){return !m||k.dataset.merk===m});
  z.sort(function(a,b){return s==='laag'?a.dataset.prijs-b.dataset.prijs:s==='hoog'?b.dataset.prijs-a.dataset.prijs:b.dataset.nr-a.dataset.nr});
  kaarten.forEach(function(k){k.style.display='none'});z.forEach(function(k){k.style.display='';raster.appendChild(k)});
  var t=document.getElementById('telling');if(t)t.textContent=z.length}
 document.getElementById('sorteer').onchange=toepas;document.getElementById('merkfilter').onchange=toepas;toepas();
}
// zoeken
var zi=document.getElementById('zoekveld');
if(zi){var idx=null;zi.addEventListener('focus',function(){if(!idx)fetch('/search-index.json').then(function(r){return r.json()}).then(function(d){idx=d})});
 zi.closest('form').addEventListener('submit',function(e){e.preventDefault();location.href=P+'/search?q='+encodeURIComponent(zi.value)});}
var sr=document.getElementById('zoekresultaat');
if(sr){var q=(new URLSearchParams(location.search).get('q')||'').toLowerCase().trim();document.getElementById('zoekterm').textContent=q;
 fetch('/search-index.json').then(function(r){return r.json()}).then(function(d){var w=q.split(/\s+/).filter(Boolean);
  var hit=d.filter(function(p){var s=(p.t+' '+p.m+' '+p.y).toLowerCase();return w.every(function(x){return s.indexOf(x)>-1})});
  sr.innerHTML=hit.length?hit.map(function(p){return '<a class="kaart" href="'+P+'/products/'+p.h+'"><div class="foto"><img loading="lazy" src="'+p.i+'" alt=""></div><div class="merk">'+p.m+'</div><div class="tit">'+p.t+'</div><div class="prijs">'+p.p+'</div></a>'}).join(''):'<p>'+sr.dataset.leeg+'</p>'});}
// winkelmand
var wm=document.getElementById('winkelmand');
if(wm){
 var fmt=function(x){var s=x.toFixed(2);return '€'+(NL?s.replace('.',','):s)};
 var land=document.getElementById('land');
 function ship(sub){var z=land.value;if(z==='NL'||z==='BE')return 0;if(sub>=100)return 0;return z==='EU'?3.95:4.95}
 function teken(){var c=get(),b=document.getElementById('mandbody');
  if(!c.length){wm.querySelector('.vol').style.display='none';wm.querySelector('.leeg').style.display='block';return}
  wm.querySelector('.vol').style.display='';wm.querySelector('.leeg').style.display='none';
  b.innerHTML=c.map(function(x){return '<tr><td><img src="'+x.img+'" alt=""></td><td><a href="'+P+'/products/'+x.h+'">'+x.t+'</a></td><td>'+fmt(x.p)+'</td><td><button class="knop rand" data-rm="'+x.id+'">'+wm.dataset.rm+'</button></td></tr>'}).join('');
  var sub=c.reduce(function(a,x){return a+x.p},0),sh=ship(sub);
  document.getElementById('sub').textContent=fmt(sub);document.getElementById('sh').textContent=sh?fmt(sh):wm.dataset.gratis;document.getElementById('tot').textContent=fmt(sub+sh);
  b.querySelectorAll('[data-rm]').forEach(function(k){k.onclick=function(){rvCart.rm(k.dataset.rm);teken()}})}
 land.onchange=teken;teken();
 document.getElementById('afrekenen').onclick=function(){var k=this,m=document.getElementById('fout');m.style.display='none';
  k.disabled=true;var o=k.textContent;k.textContent=wm.dataset.bezig;
  fetch(API+'/checkout',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({ids:get().map(function(x){return x.id}),prijzen:get().reduce(function(a,x){a[x.id]=x.p;return a},{}),land:land.value,taal:NL?'nl':'en'})})
  .then(function(r){return r.json().then(function(j){return{ok:r.ok,j:j}})})
  .then(function(r){if(r.ok&&r.j.url){location.href=r.j.url;return}
    var d=(r.j&&r.j.detail&&typeof r.j.detail==='object')?r.j.detail:(r.j||{});
    if(d.verkocht&&d.verkocht.length){set(get().filter(function(x){return d.verkocht.indexOf(x.id)<0}));teken();m.textContent=wm.dataset.verkocht}
    else if(d.prijs_gewijzigd){m.textContent=wm.dataset.prijs}else{m.textContent=wm.dataset.storing}
    m.style.display='block';k.disabled=false;k.textContent=o})
  .catch(function(){m.textContent=wm.dataset.storing;m.style.display='block';k.disabled=false;k.textContent=o})};
}
// toestemming (zoals Shopify: Google Consent Mode, Klaviyo en Metricool pas na "Accepteren")
var TK='revaleur_toestemming';
function laadExtra(){var c=window.REVALEUR_CFG||{};
 if(c.klaviyo&&!window._rvKl){window._rvKl=1;var k=document.createElement('script');k.async=1;k.src='https://static.klaviyo.com/onsite/js/'+c.klaviyo+'/klaviyo.js?company_id='+c.klaviyo;document.head.appendChild(k)}
 if(c.metricool&&!window._rvMc){window._rvMc=1;new Image().src='https://tracker.metricool.com/c3po.jpg?hash='+c.metricool+'&url='+encodeURIComponent(location.href)+'&ref='+encodeURIComponent(document.referrer)}}
function toestaan(ja){try{localStorage.setItem(TK,ja?'ja':'nee')}catch(e){}
 var v=ja?'granted':'denied';gtag('consent','update',{ad_storage:v,ad_user_data:v,ad_personalization:v,analytics_storage:v});if(ja)laadExtra();
 var b=document.getElementById('toestemming');if(b)b.remove()}
var keuze=null;try{keuze=localStorage.getItem(TK)}catch(e){}
if(keuze==='ja')toestaan(true);else if(keuze!=='nee'){var tb=document.getElementById('toestemming-sjabloon');if(tb){document.body.insertAdjacentHTML('beforeend',tb.innerHTML);
 document.getElementById('tk-ja').onclick=function(){toestaan(true)};document.getElementById('tk-nee').onclick=function(){toestaan(false)}}}
var bt=document.getElementById('bedankt');
if(bt){var mand=get();if(mand.length&&window.gtag){var w=mand.reduce(function(a,x){return a+x.p},0);
  gtag('event','purchase',{transaction_id:new URLSearchParams(location.search).get('sessie')||String(Date.now()),value:w,currency:'EUR',
   items:mand.map(function(x){return{item_id:x.id,item_name:x.t,price:x.p,quantity:1}})});
  gtag('event','conversion',{send_to:(window.REVALEUR_CFG||{}).ads,value:w,currency:'EUR'})}
 try{localStorage.removeItem(KEY)}catch(e){}}
// formulieren: contact, bestelstatus, retour (API op Railway)
function post(pad,body){return fetch(API+pad,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}).then(function(r){return r.json().catch(function(){return{}}).then(function(j){return{ok:r.ok,s:r.status,j:j}})})}
function veld(f,n){var e=f.querySelector('[name='+n+']');return e?e.value.trim():''}
var cf=document.getElementById('contactform');
if(cf)cf.onsubmit=function(e){e.preventDefault();var m=document.getElementById('contactmelding'),k=cf.querySelector('button');k.disabled=true;
 post('/contact',{naam:veld(cf,'naam'),email:veld(cf,'email'),bericht:veld(cf,'bericht'),website:veld(cf,'website'),taal:NL?'nl':'en'})
 .then(function(r){m.textContent=r.ok?cf.dataset.ok:cf.dataset.fout;m.style.display='block';if(r.ok)cf.reset();k.disabled=false})
 .catch(function(){m.textContent=cf.dataset.fout;m.style.display='block';k.disabled=false})};
var sf=document.getElementById('statusform');
if(sf){var uit=document.getElementById('statusuit'),T=JSON.parse(sf.dataset.t);
 var eur=function(x){var s=Number(x).toFixed(2);return '€'+(NL?s.replace('.',','):s)};
 var dag=function(s){return s?new Date(s).toLocaleDateString(NL?'nl-NL':'en-GB'):''};
 var esc=function(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})};
 sf.onsubmit=function(e){e.preventDefault();var nr=veld(sf,'nummer'),em=veld(sf,'email');uit.innerHTML=T.bezig;
  post('/bestelling-status',{nummer:nr,email:em}).then(function(r){if(!r.ok){uit.innerHTML='<p class="melding">'+T.nietgevonden+'</p>';return}
   var b=r.j,st={betaald:T.betaald,verzonden:T.verzonden,afgeleverd:T.bezorgd,terugbetaald:T.terug,deels_terugbetaald:T.deels}[b.status]||b.status;
   var h='<div class="kaartje"><p><b>#'+b.nummer+'</b> · '+esc(st)+'</p><p>'+T.betaald+': '+dag(b.betaald_op)+(b.verzonden_op?'<br>'+T.verzonden+': '+dag(b.verzonden_op):'')+(b.afgeleverd_op?'<br>'+T.bezorgd+': '+dag(b.afgeleverd_op):'')+'</p>'
    +(b.tracking_url?'<p><a class="knop" href="'+esc(b.tracking_url)+'" target="_blank" rel="noopener">'+T.volg+'</a></p>':'')
    +(b.terugbetaald>0?'<p>'+T.terug+': '+eur(b.terugbetaald)+'</p>':'')+'<ul>'+b.artikelen.map(function(a){return '<li>'+esc(a.titel)+' ('+eur(a.prijs)+')</li>'}).join('')+'</ul></div>';
   if(sf.dataset.retour){if(!b.retour_open){h+='<p class="melding">'+T.termijn+'</p>'}else{
    var kan=b.artikelen.filter(function(a){return a.retour_mogelijk});
    h+='<form id="retourform"><p><b>'+T.welke+'</b></p>'+kan.map(function(a){return '<label style="display:block;margin:6px 0"><input type="checkbox" value="'+esc(a.product_id)+'"> '+esc(a.titel)+'</label>'}).join('')
     +'<textarea class="veld" name="reden" rows="3" placeholder="'+T.reden+'" style="width:100%;margin:10px 0"></textarea><button class="knop">'+T.aanmelden+'</button><p class="melding" id="retourmelding" style="display:none"></p><p><small>'+T.tot+' '+dag(b.retour_tot)+'</small></p></form>'}}
   uit.innerHTML=h;var rf=document.getElementById('retourform');
   if(rf)rf.onsubmit=function(e){e.preventDefault();var ids=[].slice.call(rf.querySelectorAll('input:checked')).map(function(x){return x.value}),rm=document.getElementById('retourmelding');
    if(!ids.length){rm.textContent=T.kies;rm.style.display='block';return}
    post('/retour',{nummer:nr,email:em,product_ids:ids,reden:veld(rf,'reden')}).then(function(r){
     if(r.ok){rf.innerHTML='<p class="kaartje">'+T.gelukt+'</p>'}else{rm.textContent=r.s===409?T.termijn:T.fout;rm.style.display='block'}})}
  }).catch(function(){uit.innerHTML='<p class="melding">'+T.fout+'</p>'})}}
})();
"""


def head(titel, omschr, pad, taal, kanon_en=None, kanon_nl=None, og=None, extra="", og_type="website"):
    nl = DOMEIN + "/nl" + (pad if pad != "/" else "")
    en = DOMEIN + (pad if pad != "/" else "/")
    t = Tx(taal)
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
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{esc(titel)}</title><meta name="description" content="{esc(omschr)}">'
            f'<link rel="canonical" href="{kanon}">{hreflang}'
            f'<meta property="og:title" content="{esc(titel)}"><meta property="og:description" content="{esc(omschr)}">{ogimg}'
            f'<link rel="icon" href="/assets/logo.jpg"><link rel="preload" href="/assets/m500.woff2" as="font" type="font/woff2" crossorigin>'
            + "".join(f'<meta name="{k}" content="{v}">' for k, v in VERIFICATIE.items())
            + f'<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}'
              f'gtag("consent","default",{{ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied",analytics_storage:"denied",wait_for_update:500}});'
              f'gtag("js",new Date());gtag("config","{GA4}");gtag("config","{GOOGLE_ADS}");</script>'
              f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4}"></script>'
            f'<style>{CSS}</style>{extra}</head>')


def kop(taal, pad, cat):
    t = Tx(taal)
    p = pre(taal)
    merken = [c for c in cat["collecties"] if c["handle"] in ("ralph-lauren", "suitsupply", "profuomo", "massimo-dutti", "stone-island")]
    cats = [c for c in cat["collecties"] if c["handle"] in ("hoodies", "outerwear", "shoes", "chinos", "suits-blazers", "tops-shirts",
                                                             "trousers", "shorts", "activewear", "jumpers-sweaters-1")]
    nm = {"nl": {"hoodies": "Hoodies", "outerwear": "Jassen", "shoes": "Schoenen", "chinos": "Chino's", "suits-blazers": "Pakken & blazers",
                 "tops-shirts": "Tops & overhemden", "trousers": "Broeken", "shorts": "Shorts", "activewear": "Sportkleding",
                 "jumpers-sweaters-1": "Truien"}}
    def naam(c):
        return nm["nl"].get(c["handle"], c["titel"]) if taal == "nl" else c["titel"]
    cm = "".join(f'<a href="{p}/collections/{c["handle"]}">{esc(naam(c))}</a>' for c in cats)
    mm = "".join(f'<a href="{p}/collections/{c["handle"]}">{esc(c["titel"])}</a>' for c in merken)
    anders = ("/" + pad.lstrip("/")) if pad != "/" else "/"
    en_href, nl_href = anders, "/nl" + (anders if anders != "/" else "")
    return (f'<div class="bar1">{esc(t("€100 bonus mystery 3-for-1 flash deal — ends Sunday")) if taal=="nl" else "€100 BONUS MYSTERY 3-FOR-1 FLASH DEAL — ENDS SUNDAY"}</div>'
            f'<div class="bar2"><span class="soc"><a href="https://www.instagram.com/revaleur_official/">IG</a><a href="https://www.youtube.com/@revaleur">YT</a><a href="https://www.tiktok.com/@revaleur">TT</a><a href="https://nl.pinterest.com/revaleur/">PI</a></span>'
            f'<span>{esc(t("715+ happy customers"))}</span></div>'
            f'<div class="zoek" id="zoek"><div class="wrap"><form action="{p}/search" role="search"><input class="veld" id="zoekveld" name="q" placeholder="{esc(t("Search"))}" style="width:100%" autocomplete="off"></form></div></div>'
            f'<header class="top"><div class="wrap"><button id="menuknop" aria-label="Menu">☰</button>'
            f'<a class="logo" href="{p or "/"}"><img src="/assets/logo.jpg" alt="Revaleur" width="62" height="62"></a>'
            f'<nav class="main"><details><summary>{esc(t("Categories"))} ▾</summary><div><a href="{p}/collections/all">{esc(t("All"))}</a>{cm}</div></details>'
            f'<details><summary>{esc(t("Brands"))} ▾</summary><div>{mm}</div></details>'
            f'<a href="{p}/blogs/news">{esc(t("Blog"))}</a><a href="{p}/pages/our-mission">{esc(t("Our mission"))}</a></nav>'
            f'<div class="tools"><span class="taal"><a href="{en_href}" class="{"huidig" if taal=="en" else ""}">EN</a> · <a href="{nl_href}" class="{"huidig" if taal=="nl" else ""}">NL</a></span>'
            f'<a href="#" id="zoekknop" aria-label="{esc(t("Search"))}">⌕</a>'
            f'<a class="cartlink" href="{p}/cart" aria-label="{esc(t("Cart"))}">🛍<b style="display:none">0</b></a></div></div></header>')


def voet(taal):
    t = Tx(taal)
    p = pre(taal)
    return (f'<footer><div class="wrap"><div><strong>REVALEUR</strong><p>{esc(t("Quick delivery worldwide"))} · {esc(t("14 days return policy"))} · {esc(t("Professionally reviewed"))}</p>'
            f'<p>{esc(t("Secure checkout via Stripe: iDEAL and cards"))}</p></div>'
            f'<div><strong>{esc(t("Policies"))}</strong><a href="{p}/policies/shipping-policy">{esc(t("Shipping policy"))}</a><a href="{p}/policies/refund-policy">{esc(t("Refund policy"))}</a>'
            f'<a href="{p}/policies/terms-of-service">{esc(t("Terms of service"))}</a><a href="{p}/policies/privacy-policy">{esc(t("Privacy policy"))}</a></div>'
            f'<div><strong>Revaleur</strong><a href="{p}/pages/our-mission">{esc(t("Our mission"))}</a><a href="{p}/blogs/news">{esc(t("Blog"))}</a><a href="{p}/pages/size-chart-men">{esc(t("See size chart & measurements"))}</a></div>'
            f'<div><strong>{esc(t("Contact us"))}</strong><a href="{p}/pages/contact-us">{esc(t("Contact us"))}</a><a href="{p}/pages/order-status">{esc(t("Order status"))}</a><a href="{p}/pages/returns">{esc(t("Return an item"))}</a><a href="mailto:{MAIL}">{MAIL}</a></div>'
            f'<div class="klein">© {date.today().year} Revaleur · Kleine Melanen 5, 4614 RG Bergen op Zoom · KvK 86792423 · {"Btw-nr" if taal == "nl" else "VAT"} NL004117227B97 · +31 6 3745 5991</div></div></footer>'
            + toestemming_sjabloon(taal)
            + f'<script>window.REVALEUR_API="{API}";window.REVALEUR_CFG={{klaviyo:"{KLAVIYO}",metricool:"{METRICOOL}",ads:"{GOOGLE_ADS}"}};</script><script>{JS}</script></body></html>')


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


ORGANISATIE = {"@context": "https://schema.org", "@type": "Organization", "name": "Revaleur", "url": DOMEIN + "/",
               "logo": LOGO_OG, "email": MAIL, "sameAs": ["https://www.instagram.com/revaleur_official/", "https://www.youtube.com/@revaleur",
                                                         "https://www.tiktok.com/@revaleur", "https://nl.pinterest.com/Revaleur/"]}


def _ld(obj):
    return f'<script type="application/ld+json">{json.dumps(obj, ensure_ascii=False)}</script>'


def kruimels(taal, pad, titel):
    pr = pre(taal)
    items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": DOMEIN + (pr or "/")}]
    if pad != "/":
        items.append({"@type": "ListItem", "position": 2, "name": titel.split(" – ")[0].split(" | ")[0], "item": DOMEIN + pr + pad})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}


def pagina(taal, pad, cat, titel, omschr, body, og=None, extra="", hreflang=True, og_type="website"):
    vol = (pre(taal) + (pad if pad != "/" else "")) or "/"
    vol = vol if vol in SEO else SEO_VIA_OMLEIDING.get(vol, vol)
    if SEO.get(vol, {}).get("title"):          # exact wat Shopify toonde
        titel = SEO[vol]["title"]
        omschr = SEO[vol].get("description") or omschr
    extra = _ld(ORGANISATIE) + _ld(kruimels(taal, pad, titel)) + extra
    return (head(titel, omschr, pad, taal, None if hreflang else False, og=og, extra=extra, og_type=og_type)
            + "<body>" + kop(taal, pad, cat) + body + voet(taal) + "")


# ---------------------------------------------------------------- onderdelen
def kaart(p, taal, nr):
    t = Tx(taal)
    pr = pre(taal)
    if taal == "nl":
        p = {**p, "titel": SEO.get(f'/nl/products/{p["handle"]}', {}).get("h1") or nl_titel(p["titel"])}
    foto = p["fotos"][0]["src"] if p["fotos"] else ""
    koop = f'<span class="nu">{euro(p["prijs"], taal)}</span>'
    if p["retail"] and p["retail"] > p["prijs"]:
        koop = f'<s>{euro(p["retail"], taal)}</s>' + koop
    badge = "" if p["beschikbaar"] else f'<span class="badge uit">{esc(t("Sold"))}</span>'
    return (f'<a class="kaart" href="{pr}/products/{p["handle"]}" data-merk="{esc(p["merk"])}" data-prijs="{p["prijs"]}" data-nr="{nr}">'
            f'<div class="foto"><img loading="lazy" src="{esc(_foto(foto, 600)) if foto else ""}" alt="{esc(p["titel"])}" width="600" height="800">{badge}</div>'
            f'<div class="merk">{esc(p["merk"])}</div><div class="tit">{esc(p["titel"])}</div><div class="prijs">{koop}</div></a>')


def _foto(src, b):
    return src + ("&" if "?" in src else "?") + f"width={b}"


def productpagina(p, taal, cat):
    t = Tx(taal)
    pr = pre(taal)
    if taal == "nl":
        s = SEO.get(f'/nl/products/{p["handle"]}') or SEO.get(SEO_VIA_OMLEIDING.get(f'/nl/products/{p["handle"]}', ""), {})
        p = {**p, "titel": s.get("h1") or nl_titel(p["titel"]), "beschrijving": s.get("body") or p["beschrijving"]}
    f = p["fotos"]
    thumbs = "".join(f'<img class="{"aan" if i == 0 else ""}" src="{esc(_foto(x["src"], 160))}" data-groot="{esc(_foto(x["src"], 1200))}" alt="" loading="lazy" width="160" height="160">'
                     for i, x in enumerate(f))
    groot = f'<img src="{esc(_foto(f[0]["src"], 1200))}" alt="{esc(p["titel"])}" width="1200" height="1200">' if f else ""
    retail = f'<s>{esc(t("Retail"))}: {euro(p["retail"], taal)}</s>' if p["retail"] and p["retail"] > p["prijs"] else ""
    data = json.dumps({"id": p["id"], "h": p["handle"], "t": p["titel"], "p": p["prijs"], "img": _foto(f[0]["src"], 160) if f else ""})
    if p["beschikbaar"]:
        knop = f'<button class="knop" data-in="{esc(t("In your cart"))}" data-add=\'{esc(data)}\'>{esc(t("Add to cart"))}</button>'
        voorraad = (f'<div class="punten"><li style="text-transform:uppercase">{esc(t("Hurry up: only 1 available"))}</li></div>')
        unik = f'<div class="unik">● {esc(t("Unique item — only 1 available. Once it\'s gone, it\'s gone forever."))}</div>'
    else:
        knop = f'<button class="knop" disabled>{esc(t("Sold"))}</button>'
        voorraad = unik = ""
    ld = {"@context": "https://schema.org", "@type": "Product", "name": p["titel"], "sku": p["sku"],
          "image": [x["src"] for x in f[:6]], "description": p["tekst"][:500], "brand": {"@type": "Brand", "name": p["merk"]},
          "offers": {"@type": "Offer", "url": f'{DOMEIN}{pr}/products/{p["handle"]}', "priceCurrency": "EUR", "price": f'{p["prijs"]:.2f}',
                     "itemCondition": "https://schema.org/UsedCondition",
                     "availability": "https://schema.org/InStock" if p["beschikbaar"] else "https://schema.org/SoldOut"}}
    body = (f'<div class="wrap"><div class="pp"><div class="galerij"><div class="groot">{groot}</div><div class="thumbs">{thumbs}</div></div>'
            f'<div class="info"><div style="font-size:12px;font-weight:700;letter-spacing:.08em">715+ ★★★★★ REVIEWS</div>'
            f'<h1>{esc(p["titel"])}</h1><div class="prijsregel">{retail} {euro(p["prijs"], taal)}</div>'
            f'<div class="groen">✓ {esc(t("Free shipping to NL & BE"))}</div>{voorraad}'
            f'<ul class="punten"><li>{esc(t("100% authentic or 200% money-back"))}</li><li>{esc(t("Not satisfied? Easy returns"))}</li></ul>{unik}'
            f'{knop}<div style="font-size:12px;margin:8px 0">✓ {esc(t("Verified Authentic & Cleaned"))}</div>'
            f'<p><a href="{pr}/pages/size-chart-men">📏 {esc(t("See size chart & measurements"))}</a></p>'
            f'<div class="beschr"><details open><summary>{esc(t("Description"))}</summary><div>{p["beschrijving"]}</div></details>'
            f'<details><summary>{esc(t("Shipping"))}</summary><p>{esc(t("Free shipping to NL & BE"))} · EU €3,95 · International €4,95 · {esc(t("Free from €100"))}</p></details>'
            f'<details><summary>{esc(t("Returns"))}</summary><p>{esc(t("14 days return policy"))}. <a href="{pr}/policies/refund-policy">{esc(t("Refund policy"))}</a></p></details></div>'
            f'</div></div></div>')
    omschr = (f'Ontdek {p["titel"]} bij Revaleur: authentiek vintage designer, duurzaam geproduceerd, slechts {euro(p["prijs"], taal)}!'
              if taal == "nl" else
              f'Discover {p["titel"]} at Revaleur: authentic vintage designer, sustainably sourced, only {euro(p["prijs"], taal)}!')
    return pagina(taal, f'/products/{p["handle"]}', cat, f'{p["titel"]} - Revaleur', omschr, body,
                  og=f[0]["src"] if f else None, extra=_ld(ld), og_type="product")


def collectiepagina(c, prods, taal, cat):
    t = Tx(taal)
    pr = pre(taal)
    merken = sorted({p["merk"] for p in prods})
    opties = f'<option value="">{esc(t("Brand"))}: {esc(t("All"))}</option>' + "".join(f'<option>{esc(m)}</option>' for m in merken)
    kaarten = "".join(kaart(p, taal, i) for i, p in enumerate(reversed(prods)))
    body = (f'<div class="wrap"><h1>{esc(c["titel"])}</h1><div class="filters"><select id="merkfilter" class="veld">{opties}</select>'
            f'<select id="sorteer" class="veld"><option value="nieuw">{esc(t("Newest"))}</option><option value="laag">{esc(t("Price: low to high"))}</option><option value="hoog">{esc(t("Price: high to low"))}</option></select>'
            f'<span><b id="telling">{len(prods)}</b> {esc(t("products"))}</span></div><div class="raster" id="raster">{kaarten}</div></div>')
    og = prods[-1]["fotos"][0]["src"] if prods and prods[-1]["fotos"] else None
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": c["titel"], "url": f'{DOMEIN}{pr}/collections/{c["handle"]}'}
    return pagina(taal, f'/collections/{c["handle"]}', cat, f'{c["titel"]} | Revaleur', f'{c["titel"]} – authentic vintage designer clothing', body,
                  og=og, extra=_ld(ld))


_rv = SITE / "reviews.json"
REVIEWS = json.loads(_rv.read_text()) if _rv.exists() else []   # Judge.me-export (alleen naam, tekst, sterren, datum)


def reviewblok(taal):
    if not REVIEWS:
        return ""
    kop = "Wat klanten zeggen" if taal == "nl" else "What customers say"
    items = "".join(f'<div class="review"><div class="sterren">{"★" * r["sterren"]}</div>'
                    + (f'<b>{esc(r["titel"])}</b><br>' if r["titel"] else "")
                    + f'<p>{esc(r["tekst"])}</p><small>{esc(r["naam"])} · {r["datum"]}</small></div>' for r in REVIEWS[:12])
    return f'<div class="wrap"><h2 style="text-align:center;margin-top:48px">{kop}</h2><div class="reviews">{items}</div></div>'


def home(cat, taal):
    t = Tx(taal)
    pr = pre(taal)
    nieuw = sorted([p for p in cat["producten"] if p["beschikbaar"]], key=lambda p: p["gemaakt"], reverse=True)[:8]
    hero = nieuw[0]["fotos"][0]["src"] if nieuw else ""
    body = (f'<section class="hero"><img src="{esc(_foto(hero, 1600))}" alt=""><div><h1>{esc(t("Vintage designer fashion for a timeless wardrobe"))}</h1>'
            f'<p>{esc(t("Your #1 in vintage designer fashion"))}</p><a class="knop wit" href="{pr}/collections/latest-products-1">{esc(t("Shop the latest products"))}</a></div></section>'
            f'<div class="wrap"><h2 style="text-align:center;margin-top:36px">{esc(t("Our latest products, live now"))}</h2>'
            f'<div class="raster">{"".join(kaart(p, taal, i) for i, p in enumerate(nieuw))}</div></div>' + reviewblok(taal))
    titel = "Revaleur | Authentieke Vintage Designer Kleding" if taal == "nl" else "Revaleur | Authentic Vintage Designer Clothing"
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": "Revaleur", "url": DOMEIN + (pr or "/"),
           "potentialAction": {"@type": "SearchAction", "target": f"{DOMEIN}{pr}/search?q={{search_term_string}}",
                               "query-input": "required name=search_term_string"}},
          {"@context": "https://schema.org", "@type": "MensClothingStore", "name": "Revaleur", "url": DOMEIN + "/", "image": LOGO_OG,
           "email": MAIL, "telephone": "+31637455991", "priceRange": "€€",
           "address": {"@type": "PostalAddress", "streetAddress": "Kleine Melanen 5", "postalCode": "4614 RG",
                       "addressLocality": "Bergen op Zoom", "addressCountry": "NL"}}]
    return pagina(taal, "/", cat, titel, t("Vintage designer fashion for a timeless wardrobe"), body, extra="".join(_ld(x) for x in ld))


def tekstpagina(titel, tekst, taal, cat, pad, omschr=""):
    regels = [r for r in tekst.splitlines() if r.strip()]
    if regels and len(regels[0].strip()) < 70 and not regels[0].strip().endswith((".", ":")):
        titel = regels[0].strip().title() if regels[0].strip().isupper() else regels[0].strip()
        tekst = "\n".join(regels[1:])
    body = f'<div class="inhoud"><h1>{esc(titel)}</h1>{tekst_naar_html(tekst)}</div>'
    return pagina(taal, pad, cat, f"{titel} – Revaleur", omschr or tekst[:150], body)


def winkelmand(taal, cat):
    t = Tx(taal)
    pr = pre(taal)
    attrs = (f'data-rm="{esc(t("Remove"))}" data-gratis="{esc(t("Free"))}" data-bezig="{esc(t("Checking…"))}" '
             f'data-verkocht="{esc(t("This item was just sold."))}" data-prijs="{esc(t("The price of an item changed. Please refresh the page."))}" '
             f'data-storing="{esc(t("Checkout is temporarily unavailable. Your cart is saved, please try again in a few minutes."))}"')
    body = (f'<div class="wrap winkelmand" id="winkelmand" {attrs}><h1>{esc(t("Your cart"))}</h1>'
            f'<div class="leeg" style="display:none"><p>{esc(t("Your cart is empty"))}</p><a class="knop" href="{pr}/collections/all">{esc(t("Continue shopping"))}</a></div>'
            f'<div class="vol"><table><tbody id="mandbody"></tbody></table>'
            f'<p><label>{esc(t("Country"))} <select id="land" class="veld"><option value="NL">{esc(t("Netherlands"))}</option><option value="BE">{esc(t("Belgium"))}</option>'
            f'<option value="EU">{esc(t("Rest of Europe"))}</option><option value="INT">{esc(t("Outside Europe"))}</option></select></label></p>'
            f'<p>{esc(t("Subtotal"))}: <b id="sub"></b><br>{esc(t("Shipping costs"))}: <b id="sh"></b><br>{esc(t("Total"))}: <b id="tot"></b></p>'
            f'<div class="melding" id="fout" style="display:none"></div>'
            f'<button class="knop" id="afrekenen">{esc(t("Checkout"))}</button><p style="font-size:12px">{esc(t("Secure checkout via Stripe: iDEAL and cards"))}</p></div></div>')
    return pagina(taal, "/cart", cat, f'{t("Your cart")} – Revaleur', "", body, hreflang=False)


def zoekpagina(taal, cat):
    t = Tx(taal)
    body = (f'<div class="wrap"><h1>{esc(t("Search results"))}: <span id="zoekterm"></span></h1>'
            f'<div class="raster" id="zoekresultaat" data-leeg="{esc(t("Nothing found"))}"></div></div>')
    return pagina(taal, "/search", cat, f'{t("Search results")} – Revaleur', "", body, hreflang=False)


def bedankt(taal, cat):
    t = Tx(taal)
    body = (f'<div class="inhoud" id="bedankt"><h1>{esc(t("Thank you for your order"))}</h1>'
            f'<p>{esc(t("We have sent a confirmation to your email. You will get a tracking link when your order ships."))}</p>'
            f'<a class="knop" href="{pre(taal) or "/"}">{esc(t("Back to the shop"))}</a></div>')
    return pagina(taal, "/bedankt", cat, f'{t("Thank you for your order")} – Revaleur', "", body, hreflang=False)


def blogindex(taal, cat):
    t = Tx(taal)
    pr = pre(taal)
    li = "".join(f'<li style="margin:14px 0"><a href="{pr}/blogs/news/{a["handle"]}"><b>{esc(_blog(a, taal)[0])}</b></a><br><small>{a["datum"]}</small></li>'
                 for a in sorted(cat["artikelen"], key=lambda a: a["datum"], reverse=True))
    return pagina(taal, "/blogs/news", cat, "News – Revaleur", "Revaleur news", f'<div class="inhoud"><h1>{esc(t("News"))}</h1><ul style="list-style:none;padding:0">{li}</ul></div>')


def _blog(a, taal):
    """(titel, html, omschrijving) in de taal van de pagina; zonder NL-vertaling de Engelse tekst (zoals Shopify)."""
    if taal == "nl" and a.get("html_nl"):
        return a.get("titel_nl") or a["titel"], a["html_nl"], a.get("beschrijving_nl") or _kort(a["html_nl"])
    return a["titel"], a.get("html") or "", a.get("beschrijving") or _kort(a.get("html") or "")


def artikel(a, taal, cat):
    titel, inhoud, omschr = _blog(a, taal)
    return pagina(taal, f'/blogs/news/{a["handle"]}', cat, f'{titel} – Revaleur', omschr,
                  f'<div class="inhoud"><h1>{esc(titel)}</h1><small>{a["datum"]}</small>{inhoud}</div>', og=a.get("beeld") or None, og_type="article")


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
    body = (f'<div class="inhoud"><h1>{esc(titel)}</h1><p>{esc(uitleg)}</p>'
            f'<form id="statusform" data-t="{esc(json.dumps(teksten, ensure_ascii=False))}"{" data-retour=1" if retour else ""} style="display:grid;gap:10px;max-width:520px">'
            f'<input class="veld" name="nummer" placeholder="{esc(t("Order number"))}" required inputmode="numeric">'
            f'<input class="veld" type="email" name="email" placeholder="{esc(t("Email used for the order"))}" required>'
            f'<button class="knop">{esc(t("Look up order"))}</button></form><div id="statusuit"></div>'
            + (f'<p style="margin-top:30px"><a href="{pre(taal)}/policies/refund-policy">{esc(t("Refund policy"))}</a></p>' if retour else "") + '</div>')
    pad = "/pages/returns" if retour else "/pages/order-status"
    return pagina(taal, pad, cat, f'{titel} – Revaleur', uitleg[:155], body)


def niet_gevonden(taal, cat):
    t = Tx(taal)
    body = (f'<div class="inhoud" style="text-align:center"><h1>{esc(t("Page not found"))}</h1>'
            f'<p>{esc(t("This page doesn\'t exist (anymore). Perhaps the item has been sold: every piece is unique."))}</p>'
            f'<p><a class="knop" href="{pre(taal)}/collections/all">{esc(t("See all products"))}</a></p></div>')
    return pagina(taal, "/404", cat, f'{t("Page not found")} – Revaleur', "", body, hreflang=False)


def faq_pagina(taal, cat):
    t = Tx(taal)
    tekst = PAGINA_NL.get("contact-us", "") if taal == "nl" else lees_beleid("pages_contact-us")
    vorm = (f'<form id="contactform" data-ok="{esc(t("Thanks! Your message has been sent. I\'ll get back to you soon."))}" data-fout="{esc(t("Sending failed. Please email info@revaleur.com."))}" style="display:grid;gap:10px;max-width:520px">'
            f'<input class="veld" name="naam" placeholder="{esc(t("Name"))}"><input class="veld" type="email" name="email" placeholder="{esc(t("Email"))}" required>'
            f'<input name="website" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true">'
            f'<textarea class="veld" name="bericht" rows="5" placeholder="{esc(t("Comment"))}" required></textarea><button class="knop">{esc(t("Send"))}</button>'
            f'<p class="melding" id="contactmelding" style="display:none"></p></form>')
    body = f'<div class="inhoud"><h1>{esc(t("Contact us"))}</h1><p>{MAIL}</p>{vorm}<hr style="margin:30px 0">{tekst_naar_html(tekst.split("Frequently Asked Questions",1)[-1] if taal == "en" else tekst)}</div>'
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
    if dist.exists():
        shutil.rmtree(dist)
    dist.mkdir(parents=True)
    shutil.copytree(SITE / "assets", dist / "assets")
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
        schrijf(dist, f"{pr}/pages/our-mission/", tekstpagina(T_("Our mission"), mis or lees_beleid("pages_our-mission"), taal, cat, "/pages/our-mission"))
        schrijf(dist, f"{pr}/pages/contact-us/", faq_pagina(taal, cat))
        maat = lees_beleid("pages_size-chart-men")
        schrijf(dist, f"{pr}/pages/size-chart-men/", tekstpagina(T_("See size chart & measurements"), PAGINA_NL.get("size-chart-men", "") if taal == "nl" and PAGINA_NL.get("size-chart-men") else (maat or MAATTABEL_EN), taal, cat, "/pages/size-chart-men"))
        urls += [f"{pr}/pages/our-mission", f"{pr}/pages/contact-us", f"{pr}/pages/size-chart-men"]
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
    # zoekindex, sitemap, robots, headers
    idx = [{"h": p["handle"], "t": p["titel"], "m": p["merk"], "y": p["type"], "i": _foto(p["fotos"][0]["src"], 600) if p["fotos"] else "",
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
             "/blogs/news.atom /blogs/news 301\n/blogs /blogs/news 301\n/nl/blogs /nl/blogs/news 301\n")
    (dist / "_redirects").write_text(oud + vast + "/collections/*/products/* /products/:splat 301\n/nl/collections/*/products/* /nl/products/:splat 301\n")
    return len(urls)


if __name__ == "__main__":
    n = bouw(Path(sys.argv[1]) if len(sys.argv) > 1 else SITE / "dist")
    print(n, "pagina's gebouwd")
