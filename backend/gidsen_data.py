"""Inhoud van de vaste gidsen (/guides/<slug> en /nl/gidsen/<slug>) en de pagina Over ons.

Waarom deze pagina's bestaan (gemeten 23-12-2026, docs/seo-leerlog.md): op deze zoekwoorden stond Omnivaleur
nergens omdat de pagina ontbrak, terwijl sites met evenveel verwijzingen als wij er wel op pagina 1 staan.
Feiten: alleen wat op GELEZEN bij de bron zelf is gelezen; de bron staat onder aan elke gids. Verandert een prijs,
werk dan de tekst en GELEZEN bij. Geen lange streepjes, geen verzonnen cijfers, geen tekst van concurrenten.
Uitleg over de vorm: `delen` is een lijst (anker, kop, html), `lees` zijn links onder aan de gids.
"""

SITE = "https://omnivaleur.com"
GELEZEN = "2026-12-23"

# Van -> naar, met het artikel over die route. Vult de tabel op "Wat is crosslisten".
ROUTES = {
    "en": [
        ("Vinted", [("Marktplaats", "/crosslisting/vinted-to-marktplaats-crosslisting"), ("eBay", "/crosslisting/vinted-to-ebay"), ("Shopify", "/crosslisting/how-to-crosslist-from-vinted-to-shopify-automatically")]),
        ("Marktplaats", [("2dehands", "/crosslisting/marktplaats-to-2dehands-crosslisting"), ("Vinted", "/crosslisting/marktplaats-to-vinted"), ("eBay", "/crosslisting/marktplaats-to-ebay-crosslisting-2026"), ("Shopify", "/crosslisting/marktplaats-to-shopify-crosslisting")]),
        ("2dehands", [("Vinted", "/crosslisting/2dehands-to-vinted"), ("eBay", "/crosslisting/2dehands-to-ebay-crosslisting"), ("Shopify", "/crosslisting/2dehands-to-shopify-crosslisting-2026")]),
        ("Shopify", [("Vinted", "/crosslisting/shopify-to-vinted-crosslisting"), ("2dehands", "/crosslisting/cross-list-from-shopify-to-2dehands")]),
        ("WooCommerce", [("Marktplaats", "/crosslisting/woocommerce-to-marktplaats-crosslisting"), ("Vinted and 2dehands", "/reseller-tools/how-to-crosslist-from-woocommerce-to-vinted-and-2dehands-automatically")]),
    ],
    "nl": [
        ("Vinted", [("Marktplaats", "/nl/crosslisten/vinted-naar-marktplaats-crosslisting"), ("2dehands", "/nl/crosslisten/vinted-naar-2dehands"), ("eBay", "/nl/crosslisten/vinted-to-ebay"), ("Shopify", "/nl/crosslisten/hoe-crosslist-je-automatisch-van-vinted-naar-shopify")]),
        ("Marktplaats", [("2dehands", "/nl/crosslisten/marktplaats-naar-2dehands-crosslisting"), ("Vinted", "/nl/crosslisten/marktplaats-naar-vinted"), ("eBay", "/nl/crosslisten/marktplaats-naar-ebay-crosslisting-2026"), ("Shopify", "/nl/crosslisten/marktplaats-naar-shopify-crosslisting")]),
        ("2dehands", [("Marktplaats", "/nl/crosslisten/2dehands-naar-marktplaats"), ("Vinted", "/nl/crosslisten/2dehands-naar-vinted"), ("eBay", "/nl/crosslisten/2dehands-naar-ebay-crosslisting")]),
        ("Shopify", [("Marktplaats", "/nl/crosslisten/shopify-naar-marktplaats"), ("2dehands", "/nl/crosslisten/shopify-naar-2dehands-crosslisten"), ("Vinted", "/nl/crosslisten/shopify-to-vinted-crosslisting")]),
        ("WooCommerce", [("Marktplaats", "/nl/crosslisten/woocommerce-naar-marktplaats-koppelen"), ("2dehands", "/nl/crosslisten/woocommerce-naar-2dehands"), ("Vinted", "/nl/crosslisten/woocommerce-naar-vinted")]),
    ],
}


def _tabel(koppen: list[str], rijen: list[list[str]]) -> str:
    kop = "".join(f'<th scope="col">{k}</th>' for k in koppen)
    rij = "".join(f'<tr><th scope="row">{r[0]}</th>' + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>" for r in rijen)
    return f'<div class="table-wrap gtabel" tabindex="0" role="region" aria-label="{koppen[0]}"><table><thead><tr>{kop}</tr></thead><tbody>{rij}</tbody></table></div>'


def _routes(taal: str) -> str:
    rijen = [[van, ", ".join(f'<a href="{p}">{naar}</a>' for naar, p in doelen)] for van, doelen in ROUTES[taal]]
    return _tabel(["You sell on" if taal == "en" else "Je verkoopt op", "How to add" if taal == "en" else "Zo voeg je toe"], rijen)


GIDSEN = [
    {
        "key": "wat-is-crosslisten",
        "en": {
            "slug": "what-is-cross-listing", "naam": "What is cross-listing?", "kort": "How it works, what it costs you and where it goes wrong.",
            "titel": "What Is Cross-Listing? A Guide for Resellers in Europe",
            "meta": "Cross-listing means offering one item on several marketplaces at once. How it works on Vinted, Marktplaats, 2dehands and eBay, and how to avoid selling twice.",
            "h1": "What is cross-listing, and when is it worth it?",
            "antwoord": "Cross-listing (or crosslisting) means offering the same item on more than one marketplace at the same time, for example on Vinted, Marktplaats and eBay. You reach buyers who only look on one of them. The catch: once it sells in one place, you have to take it down everywhere else.",
            "delen": [
                ("why", "Why sellers cross-list", "<p>Most buyers have one favourite app. Somebody who searches for a jacket on Vinted will rarely check Marktplaats as well. If your item is in one place, you only meet the buyers of that one place.</p><p>With second-hand this matters more than with new goods. You usually have one of each item, so there is no point in advertising harder. What helps is that the one person who wants it actually comes across it. More places means more chances of that.</p>"),
                ("manual", "By hand or with software?", "<p>You can cross-list for free by copying your title, text, price and photos to the next site yourself. For ten items that is fine. It becomes work when your stock grows, because each site has its own categories, conditions, sizes and shipping rules, and free Marktplaats adverts expire after 28 days.</p>"
                 + _tabel(["Task", "By hand", "With a cross-listing tool"], [
                     ["Placing an item", "Fill in every form again", "Fill it in once and tick the marketplaces"],
                     ["Sold somewhere", "Log in everywhere and remove it", "Taken down for you on the other channels"],
                     ["Advert expires", "Place it again yourself", "Put back or extended in time"],
                     ["Different price per site", "Work it out per advert", "A price per channel"],
                     ["Cost", "Your time", "A monthly fee"]])
                 + "<p>A simple test: do you regularly skip a second marketplace because you cannot face the typing? Then a tool earns its money. If you sell a few things a month, keep doing it by hand.</p>"),
                ("steps", "How to start in five steps", "<ol><li><b>Pick two marketplaces, not five.</b> Take the one you already use and add the one that reaches different buyers.</li><li><b>Write a text that works everywhere.</b> Brand, size, measurements, condition and flaws. Do not mention another site in your text; several marketplaces do not allow that.</li><li><b>Work out your price per site.</b> Costs differ, so the same price does not leave the same profit. Our <a href=\"/tools\">free calculators</a> do the sum.</li><li><b>Agree with yourself how you handle a sale.</b> Remove the item elsewhere first, then pack it.</li><li><b>Look back after a month.</b> See which site sold what, and put more of that type there.</li></ol>"),
                ("where", "Which combination suits what you sell?", _tabel(["You sell", "Start with", "Add"], [
                    ["Clothing and shoes", "Vinted", "Marktplaats, 2dehands or eBay for the more expensive brands"],
                    ["Furniture and large items", "Marktplaats or 2dehands", "Facebook Marketplace, because buyers collect locally"],
                    ["Collectables and parts", "eBay", "Marktplaats, with exact names and numbers in the title"],
                    ["Your own webshop", "Shopify or WooCommerce", "Marktplaats and Vinted, where the visitors already are"]])
                 + "<p>Selling in the Netherlands already? Belgium is the easiest second market: 2dehands uses the same language and the same categories as Marktplaats.</p>"),
                ("mistakes", "Five mistakes that cost you money", "<ul><li><b>Selling the same item twice.</b> The most common one. You disappoint a buyer and risk a bad review. Read <a href=\"/features/auto-delist-when-sold\">how to have sold items taken down</a>.</li><li><b>One price for every site.</b> eBay.nl charges a private seller 11% plus a fixed amount per order, Vinted charges the seller nothing. That difference belongs in your price.</li><li><b>Wrong category.</b> Buyers filter. In the wrong category nobody sees your item.</li><li><b>Copying shipping costs.</b> A parcel to Belgium costs more than one within the Netherlands.</li><li><b>Ignoring the rules of the site.</b> Vinted does not allow external tools in its terms. Know that before you automate anything there.</li></ul>"),
                ("routes", "Step by step, per marketplace", "<p>These guides show what changes when you move an item from one site to another: category, size, photos, price and shipping.</p>" + _routes("en")),
            ],
            "faq": [
                ("Is cross-listing allowed?", "Offering your own item on several sites is normal and marketplaces do not forbid it. What you need to check is how you do it: Vinted, for example, does not allow external tools in its terms, while eBay, Shopify and WooCommerce have an official connection for them."),
                ("Is it cross-listing, crosslisting or cross posting?", "They mean the same thing. In Dutch people also say crosslisten or doorplaatsen."),
                ("What happens if an item sells on two sites at once?", "You can only ship it once, so you have to cancel the second order. That is why taking a sold item down quickly is the most important part of cross-listing."),
                ("How many marketplaces should I use?", "Start with two. Add a third when you notice that handling sales runs smoothly. More places only help if you keep all of them up to date."),
            ],
            "lees": [("/guides/best-cross-listing-apps", "The best cross-listing apps for Europe"), ("/features/cross-listing", "How cross-listing works in Omnivaleur"), ("/guides/marktplaats-alternatives", "Alternatives to Marktplaats")],
        },
        "nl": {
            "slug": "wat-is-crosslisten", "naam": "Wat is crosslisten?", "kort": "Zo werkt het, wat het je kost en waar het misgaat.",
            "titel": "Wat is crosslisting? Uitleg voor Vinted en Marktplaats",
            "meta": "Crosslisting is één artikel tegelijk op meerdere marktplaatsen aanbieden. Zo werkt het op Vinted, Marktplaats, 2dehands en eBay, en zo voorkom je dubbele verkoop.",
            "h1": "Wat is crosslisting, en wanneer loont het?",
            "antwoord": "Crosslisting, of crosslisten, is hetzelfde artikel tegelijk op meer dan één marktplaats aanbieden, bijvoorbeeld op Vinted, Marktplaats en eBay. Zo bereik je kopers die maar op één van die sites kijken. De keerzijde: is het ergens verkocht, dan moet het overal anders weg.",
            "delen": [
                ("waarom", "Waarom verkopers crosslisten", "<p>De meeste kopers hebben één favoriete app. Wie op Vinted een jas zoekt, kijkt zelden ook nog op Marktplaats. Staat je artikel op één plek, dan ontmoet je alleen de kopers van die ene plek.</p><p>Bij tweedehands telt dat zwaarder dan bij nieuwe spullen. Je hebt van elk artikel meestal één stuk, dus harder adverteren heeft weinig zin. Wat helpt is dat die ene persoon die het wil hebben, het ook echt tegenkomt. Meer plekken betekent meer kans daarop.</p>"),
                ("handmatig", "Met de hand of met een programma?", "<p>Crosslisten kan gratis: je kopieert zelf je titel, tekst, prijs en foto's naar de volgende site. Voor tien artikelen is dat prima. Het wordt pas werk als je voorraad groeit, want elke site heeft eigen rubrieken, staten, maten en verzendregels, en een gratis advertentie op Marktplaats verloopt na 28 dagen.</p>"
                 + _tabel(["Klus", "Met de hand", "Met een crosslisting-tool"], [
                     ["Artikel plaatsen", "Elk formulier opnieuw invullen", "Eén keer invullen en marktplaatsen aanvinken"],
                     ["Ergens verkocht", "Overal inloggen en weghalen", "Vanzelf weg op de andere kanalen"],
                     ["Advertentie verloopt", "Zelf opnieuw plaatsen", "Op tijd teruggezet of verlengd"],
                     ["Andere prijs per site", "Per advertentie uitrekenen", "Een prijs per kanaal"],
                     ["Kosten", "Je eigen tijd", "Een bedrag per maand"]])
                 + "<p>Een simpele test: sla je vaak een tweede marktplaats over omdat je geen zin hebt in het typen? Dan verdient een tool zich terug. Verkoop je een paar dingen per maand, blijf het dan gewoon met de hand doen.</p>"),
                ("stappen", "Zo begin je in vijf stappen", "<ol><li><b>Kies twee marktplaatsen, geen vijf.</b> Neem de site die je al gebruikt en voeg er één toe waar andere kopers zitten.</li><li><b>Schrijf een tekst die overal werkt.</b> Merk, maat, afmetingen, staat en gebreken. Noem geen andere site in je tekst, want meerdere marktplaatsen staan dat niet toe.</li><li><b>Reken je prijs per site uit.</b> De kosten verschillen, dus dezelfde prijs levert niet overal dezelfde winst op. Met onze <a href=\"/nl/tools\">gratis rekentools</a> zie je het meteen.</li><li><b>Spreek met jezelf af wat je doet bij een verkoop.</b> Eerst elders weghalen, dan pas inpakken.</li><li><b>Kijk na een maand terug.</b> Welke site verkocht wat? Zet daar meer van dat soort artikelen neer.</li></ol>"),
                ("combinatie", "Welke combinatie past bij wat je verkoopt?", _tabel(["Je verkoopt", "Begin met", "Voeg toe"], [
                    ["Kleding en schoenen", "Vinted", "Marktplaats, 2dehands, of eBay voor duurdere merken"],
                    ["Meubels en grote spullen", "Marktplaats of 2dehands", "Facebook Marketplace, omdat kopers in de buurt ophalen"],
                    ["Verzamelspullen en onderdelen", "eBay", "Marktplaats, met exacte namen en nummers in de titel"],
                    ["Uit je eigen webshop", "Shopify of WooCommerce", "Marktplaats en Vinted, waar de bezoekers al zijn"]])
                 + "<p>Verkoop je al in Nederland? Dan is België de makkelijkste tweede markt: 2dehands heeft dezelfde taal en dezelfde rubrieken als Marktplaats.</p>"),
                ("fouten", "Vijf fouten die je geld kosten", "<ul><li><b>Hetzelfde artikel twee keer verkopen.</b> De bekendste. Je stelt een koper teleur en riskeert een slechte review. Lees <a href=\"/nl/functies/automatisch-verwijderen-na-verkoop\">hoe verkochte artikelen vanzelf weggaan</a>.</li><li><b>Overal dezelfde prijs.</b> eBay.nl rekent een particuliere verkoper 11% plus een vast bedrag per bestelling, Vinted rekent de verkoper niets. Dat verschil hoort in je prijs.</li><li><b>De verkeerde rubriek.</b> Kopers filteren. In de verkeerde rubriek ziet niemand je artikel.</li><li><b>Verzendkosten overnemen.</b> Een pakket naar België kost meer dan een pakket binnen Nederland.</li><li><b>De regels van de site niet kennen.</b> Vinted staat externe tools niet toe in zijn voorwaarden. Weet dat voordat je daar iets automatiseert.</li></ul>"),
                ("routes", "Stap voor stap, per marktplaats", "<p>In deze gidsen lees je wat er verandert als je een artikel van de ene naar de andere site brengt: rubriek, maat, foto's, prijs en verzending.</p>" + _routes("nl")),
            ],
            "faq": [
                ("Mag crosslisten?", "Je eigen artikel op meerdere sites aanbieden is normaal en marktplaatsen verbieden dat niet. Waar je op moet letten is hoe je het doet: Vinted staat bijvoorbeeld externe tools niet toe in zijn voorwaarden, terwijl eBay, Shopify en WooCommerce er een officiële koppeling voor hebben."),
                ("Is het crosslisten, crosslisting of doorplaatsen?", "Het betekent allemaal hetzelfde. In het Engels zie je ook cross-listing en cross posting."),
                ("Wat als een artikel op twee sites tegelijk verkocht wordt?", "Je kunt het maar één keer versturen, dus de tweede bestelling moet je annuleren. Daarom is snel weghalen na een verkoop het belangrijkste onderdeel van crosslisten."),
                ("Op hoeveel marktplaatsen moet ik staan?", "Begin met twee. Voeg een derde toe als het afhandelen van verkopen soepel loopt. Meer plekken helpen alleen als je ze allemaal bijhoudt."),
            ],
            "lees": [("/nl/gidsen/beste-crosslisting-apps", "De beste crosslisting-apps voor Nederland en België"), ("/nl/functies/crosslisten", "Zo werkt crosslisten in Omnivaleur"), ("/nl/gidsen/marktplaats-alternatieven", "Alternatieven voor Marktplaats")],
        },
        "bronnen": [("eBay.nl", "https://www.ebay.nl/help/selling/fees-credits-invoices/selling-fees?id=4822")],
    },
    {
        "key": "beste-apps",
        "en": {
            "slug": "best-cross-listing-apps", "naam": "Best cross-listing apps for Europe", "kort": "Nine tools compared on Vinted, Marktplaats, 2dehands and price.",
            "titel": "Best Cross-Listing Apps for Vinted and Europe (2026)",
            "meta": "Nine cross-listing apps compared for sellers in Europe: which ones still support Vinted, which do Marktplaats and 2dehands, and what they cost.",
            "h1": "The best cross-listing apps for sellers in Europe",
            "antwoord": "Which app is best depends on where you live and where you sell. Several well-known American tools no longer take Vinted sellers or do not serve the EU at all. For Marktplaats and 2dehands, look at Omnivaleur, FLUF Connect, Relistly, Redrip or Crosslee. For the UK, look at Zipsale or Vendoo. For Spain, look at Ruit.",
            "delen": [
                ("honest", "First: we make one of these apps", "<p>Omnivaleur is ours, so read this with that in mind. That is why we did two things. Every fact about another tool comes from its own website, with the date we read it. And for each tool we say when it is the better choice than ours, because sometimes it is.</p>"),
                ("table", "All nine side by side", _tabel(["App", "Vinted", "Marktplaats and 2dehands", "Price per month", "Made for"], [
                    ['<a href="/">Omnivaleur</a>', "Yes, automatic or ready to post", "Yes, including relisting", "From €9.99 (20 items), €19.99 for Pro", "Netherlands and Belgium"],
                    ['<a href="/vs/omnivaleur-vs-fluf-connect">FLUF Connect</a>', "Yes", "Listed on its site", "Free, then from £9", "UK and Europe, many channels"],
                    ['<a href="/vs/omnivaleur-vs-relistly">Relistly</a>', "Yes", "Yes", "From €14", "Europe, many channels"],
                    ['<a href="/vs/omnivaleur-vs-redrip">Redrip</a>', "Yes", "Yes, according to its site", "Not shown on its public pages", "Vinted sellers"],
                    ['<a href="/vs/omnivaleur-vs-crosslee">Crosslee</a>', "Only as a source", "Yes, you press publish", "Free up to 3, then €9.99", "Belgium and the Netherlands"],
                    ["Ruit", "Yes", "No", "Free, then from €19", "Spain, also Wallapop"],
                    ['<a href="/vs/omnivaleur-vs-zipsale">Zipsale</a>', "Yes", "No", "From £15 plus VAT", "United Kingdom"],
                    ['<a href="/vs/omnivaleur-vs-vendoo">Vendoo</a>', "Not in its list of marketplaces", "No", "Free, then from £16.99 (UK)", "US and UK"],
                    ['<a href="/vs/omnivaleur-vs-crosslist">Crosslist</a>', "Not for new customers", "No", "From $29.99", "US, UK, Canada, Australia"]])
                 + "<p class=\"gnoot\">Checked on each company's own website between 3 and 23 December 2026. Temporary discounts are left out. Always check the price on the site before you sign up.</p>"),
                ("vinted", "Which apps still work with Vinted?", "<p>This changed in 2026, so be careful with older lists. <b>Crosslist</b> stopped offering Vinted to new customers; people who already used it keep it. On its price page the company also says it does not support users living in the European Union. <b>Vendoo</b> does not name Vinted in its list of marketplaces.</p><p>One thing goes for every tool, including ours: Vinted does not allow external tools in its terms and can limit an account. No app can promise that will not happen. That is why we also built <a href=\"/features/vinted-ready-to-post\">ready to post</a>: Omnivaleur prepares the advert and stays off Vinted, and you place it yourself.</p>"),
                ("which", "Which one should you choose?", "<ul><li><b>You sell on Marktplaats, 2dehands and Vinted from a computer:</b> Omnivaleur. Relisting before the 28 days are up, category matching and support in Dutch and English are what we work on every day.</li><li><b>You want to work from your phone, or need many more channels:</b> FLUF Connect has a mobile app and a longer list of marketplaces. We do not have an app.</li><li><b>You want AI to write the advert from a photo:</b> Relistly and FLUF offer that. We do not yet.</li><li><b>You copy one advert now and then and like to press publish yourself:</b> Crosslee is free for three a month.</li><li><b>You live in the UK and sell on eBay, Depop and Vinted:</b> Zipsale is made for you.</li><li><b>You live in Spain and use Wallapop:</b> Ruit.</li><li><b>You sell in the US on Poshmark or Mercari:</b> Vendoo or Crosslist.</li></ul>"),
                ("check", "Five questions to ask before you pay", "<ol><li>Does it list <b>my</b> marketplaces today, or are they on a wish list?</li><li>Does it remove a sold item by itself, and on which channels?</li><li>Is the limit on new adverts per month, on active items, or on connected accounts? That decides what you really pay.</li><li>Which language is the advert placed in?</li><li>Can I try it with my own stock, and stop every month?</li></ol><p>Our own answers are in the <a href=\"/features#mx-kop\">table with what works where</a>, including what does not work.</p>"),
            ],
            "faq": [
                ("What is the best cross-listing app for Vinted?", "In the Netherlands and Belgium: Omnivaleur, FLUF Connect and Relistly all combine Vinted with Marktplaats and 2dehands. In the UK, Zipsale supports Vinted together with eBay and Depop. Crosslist no longer offers Vinted to new customers."),
                ("Is there a free cross-listing app?", "FLUF Connect, Ruit, Vendoo and Crosslee have a free plan with limits. Omnivaleur has no free plan, but you can try everything for 7 days without a credit card."),
                ("Does Crosslist work in the Netherlands or Belgium?", "According to its own price page it does not support users living in the European Union. It names the United States, the United Kingdom, Canada and Australia."),
                ("Can an app get my Vinted account blocked?", "Vinted decides that itself and does not allow external tools in its terms. No app can rule it out. If you want to stay on the safe side, use a tool that only prepares the advert and place it yourself."),
            ],
            "lees": [("/guides/what-is-cross-listing", "What is cross-listing?"), ("/marketplaces", "Vote for the next marketplace"), ("/features", "All features of Omnivaleur")],
        },
        "nl": {
            "slug": "beste-crosslisting-apps", "naam": "Beste crosslisting-apps", "kort": "Negen tools vergeleken op Vinted, Marktplaats, 2dehands en prijs.",
            "titel": "Beste crosslisting-apps 2026: Vinted en Marktplaats",
            "meta": "Negen crosslisting-apps vergeleken voor verkopers in Nederland en België: welke werken nog met Vinted, welke met Marktplaats en 2dehands, en wat kosten ze?",
            "h1": "De beste crosslisting-apps voor Nederland en België",
            "antwoord": "Welke app het beste is, hangt af van waar je woont en waar je verkoopt. Een paar bekende Amerikaanse tools nemen geen nieuwe Vinted-verkopers meer aan of bedienen de EU helemaal niet. Voor Marktplaats en 2dehands kijk je naar Omnivaleur, FLUF Connect, Relistly, Redrip of Crosslee.",
            "delen": [
                ("eerlijk", "Vooraf: één van deze apps is van ons", "<p>Omnivaleur maken wij zelf, dus lees dit met dat in je achterhoofd. Daarom deden we twee dingen. Elk feit over een andere tool komt van hun eigen website, met de datum waarop we het lazen. En bij elke tool staat wanneer die een betere keuze is dan de onze, want soms is dat zo.</p>"),
                ("tabel", "Alle negen naast elkaar", _tabel(["App", "Vinted", "Marktplaats en 2dehands", "Prijs per maand", "Gemaakt voor"], [
                    ['<a href="/nl">Omnivaleur</a>', "Ja, automatisch of plaatsklaar", "Ja, met herplaatsen", "Vanaf €9,99 (20 artikelen), Pro €19,99", "Nederland en België"],
                    ['<a href="/nl/vergelijking/omnivaleur-vs-fluf-vergelijking">FLUF Connect</a>', "Ja", "Staat op hun site", "Gratis, daarna vanaf £9", "VK en Europa, veel kanalen"],
                    ['<a href="/nl/vergelijking/omnivaleur-vs-relistly-vergelijking">Relistly</a>', "Ja", "Ja", "Vanaf €14", "Europa, veel kanalen"],
                    ['<a href="/nl/vergelijking/omnivaleur-vs-redrip-vergelijking">Redrip</a>', "Ja", "Ja, volgens hun site", "Staat niet op de openbare pagina's", "Vinted-verkopers"],
                    ['<a href="/nl/vergelijking/omnivaleur-vs-crosslee-vergelijking">Crosslee</a>', "Alleen als bron", "Ja, je klikt zelf op publiceren", "Gratis tot 3, daarna €9,99", "België en Nederland"],
                    ["Ruit", "Ja", "Nee", "Gratis, daarna vanaf €19", "Spanje, ook Wallapop"],
                    ['<a href="/nl/vergelijking/omnivaleur-vs-zipsale-vergelijking">Zipsale</a>', "Ja", "Nee", "Vanaf £15 plus btw", "Verenigd Koninkrijk"],
                    ['<a href="/nl/vergelijking/omnivaleur-vs-vendoo">Vendoo</a>', "Niet in hun lijst met marktplaatsen", "Nee", "Gratis, daarna vanaf £16,99 (VK)", "VS en VK"],
                    ['<a href="/nl/vergelijking/omnivaleur-vs-crosslist-vergelijking">Crosslist</a>', "Niet voor nieuwe klanten", "Nee", "Vanaf $29,99", "VS, VK, Canada, Australië"]])
                 + "<p class=\"gnoot\">Nagelezen op de eigen website van elk bedrijf tussen 3 en 23 december 2026. Tijdelijke kortingen staan er niet bij. Kijk altijd zelf op de site voordat je je aanmeldt.</p>"),
                ("vinted", "Welke apps werken nog met Vinted?", "<p>Dat veranderde in 2026, dus let op bij oudere lijstjes. <b>Crosslist</b> biedt Vinted niet meer aan nieuwe klanten aan; wie het al gebruikte houdt het. Op de prijspagina schrijft het bedrijf ook dat het geen gebruikers in de Europese Unie ondersteunt. <b>Vendoo</b> noemt Vinted niet in zijn lijst met marktplaatsen.</p><p>Eén ding geldt voor elke tool, ook die van ons: Vinted staat externe tools niet toe in zijn voorwaarden en kan een account beperken. Geen enkele app kan beloven dat dat niet gebeurt. Daarom maakten we ook <a href=\"/nl/functies/vinted-plaatsklaar\">plaatsklaar</a>: Omnivaleur zet de advertentie klaar en blijft van Vinted af, en jij plaatst hem zelf.</p>"),
                ("kiezen", "Welke past bij jou?", "<ul><li><b>Je verkoopt op Marktplaats, 2dehands en Vinted vanaf een computer:</b> Omnivaleur. Herplaatsen voordat de 28 dagen om zijn, de juiste rubriek en hulp in het Nederlands zijn waar wij elke dag aan werken.</li><li><b>Je wilt vanaf je telefoon werken of hebt veel meer kanalen nodig:</b> FLUF Connect heeft een app en een langere lijst marktplaatsen. Wij hebben geen app.</li><li><b>Je wilt dat AI de advertentie maakt uit een foto:</b> dat kan bij Relistly en FLUF. Bij ons nog niet.</li><li><b>Je neemt af en toe één zoekertje over en klikt graag zelf op publiceren:</b> Crosslee is gratis tot drie per maand.</li><li><b>Je woont in Spanje en gebruikt Wallapop:</b> Ruit.</li><li><b>Je verkoopt in het Verenigd Koninkrijk op eBay en Depop:</b> Zipsale.</li><li><b>Je verkoopt in de VS op Poshmark of Mercari:</b> Vendoo of Crosslist.</li></ul>"),
                ("vragen", "Vijf vragen voordat je betaalt", "<ol><li>Staan <b>mijn</b> marktplaatsen er vandaag op, of zijn ze een plan voor later?</li><li>Haalt de tool een verkocht artikel zelf weg, en op welke kanalen?</li><li>Geldt de limiet voor nieuwe advertenties per maand, voor actieve artikelen of voor gekoppelde accounts? Dat bepaalt wat je echt betaalt.</li><li>In welke taal wordt de advertentie geplaatst?</li><li>Kan ik het met mijn eigen voorraad proberen en elke maand stoppen?</li></ol><p>Onze eigen antwoorden staan in de <a href=\"/nl/functies#mx-kop\">tabel met wat waar werkt</a>, ook wat niet kan.</p>"),
            ],
            "faq": [
                ("Wat is de beste crosslisting-app voor Vinted en Marktplaats?", "Omnivaleur, FLUF Connect en Relistly combineren Vinted met Marktplaats en 2dehands. Omnivaleur is gemaakt voor Nederland en België, met herplaatsen op Marktplaats en hulp in het Nederlands. FLUF en Relistly hebben meer kanalen."),
                ("Is er een gratis crosslisting-app?", "FLUF Connect, Ruit, Vendoo en Crosslee hebben een gratis plan met een limiet. Omnivaleur heeft geen gratis plan, maar je kunt alles 7 dagen proberen zonder creditcard."),
                ("Werkt Crosslist in Nederland of België?", "Volgens de eigen prijspagina ondersteunt Crosslist geen gebruikers in de Europese Unie. Het noemt de Verenigde Staten, het Verenigd Koninkrijk, Canada en Australië."),
                ("Kan mijn Vinted-account geblokkeerd worden door een app?", "Vinted beslist dat zelf en staat externe tools niet toe in zijn voorwaarden. Geen enkele app kan het uitsluiten. Wil je het zekere voor het onzekere nemen, gebruik dan een tool die de advertentie alleen klaarzet en plaats hem zelf."),
            ],
            "lees": [("/nl/gidsen/wat-is-crosslisten", "Wat is crosslisting?"), ("/nl/marketplaces", "Stem op de volgende marktplaats"), ("/nl/functies", "Alle functies van Omnivaleur")],
        },
        "bronnen": [("Crosslist", "https://crosslist.com/pricing"), ("Crosslist over Vinted", "https://crosslist.com/blog/vinted-cross-listing"), ("Vendoo", "https://www.vendoo.co/marketplaces"),
                    ("Zipsale", "https://www.zipsale.co.uk/pricing"), ("Ruit", "https://ruit.es/pricing/"), ("FLUF Connect", "https://fluf.io"), ("Relistly", "https://relistly.io/pricing"),
                    ("Redrip", "https://redrip.app"), ("Crosslee", "https://crosslee.app")],
    },
    {
        "key": "marktplaats-alternatieven",
        "en": {
            "slug": "marktplaats-alternatives", "naam": "Alternatives to Marktplaats", "kort": "Where else to sell in the Netherlands, with the costs.",
            "titel": "Marktplaats Alternatives: 9 Places to Sell in 2026",
            "meta": "Nine alternatives to Marktplaats for selling second-hand in the Netherlands and Belgium, with what each one costs and which items sell there. Checked December 2026.",
            "h1": "Marktplaats alternatives: where else can you sell?",
            "antwoord": "For clothing, Vinted is the strongest alternative to Marktplaats and it is free for sellers. For Belgium that is 2dehands, for local pick-up Facebook Marketplace, for collectables eBay or Catawiki, for design furniture Whoppah and for designer fashion Vestiaire Collective. You do not have to leave Marktplaats: most sellers do best with two or three places next to each other.",
            "delen": [
                ("table", "What each alternative costs", _tabel(["Site", "Good for", "What a private seller pays"], [
                    ["Vinted", "Clothing, shoes, children's items", "Nothing. The buyer pays a protection fee"],
                    ["2dehands", "Everything, buyers in Belgium", "Free in most categories, some charge after the first adverts"],
                    ["Facebook Marketplace", "Furniture and large items nearby", "Nothing for local pick-up"],
                    ["eBay.nl", "Collectables, parts, rare items", "150 free adverts a month, then 11% of the sale plus €0.35 per order and 0.42% processing"],
                    ["Catawiki", "Collectables, art, watches", "Commission on a sale. The buyer pays 9% plus €3"],
                    ["Whoppah", "Design furniture and lighting", "Placing is free, commission on a sale"],
                    ["Vestiaire Collective", "Designer fashion", "12% on most sales plus 3% payment fee, a fixed amount for low prices"],
                    ["Etsy", "Vintage and handmade", "$0.20 per advert per four months and 6.5% of the sale, plus payment costs"],
                    ["MarktPlaza", "A bit of everything", "Placing is free"]])
                 + "<p class=\"gnoot\">Read on the sites themselves on 23 December 2026. The Vestiaire percentages come from its UK help page. Rates change, so check them before you list.</p>"),
                ("outdated", "Alternatives you can skip", "<p>Older lists still name sites that have changed. <b>Koopplein</b> now presents itself as an online shopping centre for local businesses, and <b>tweedehands.nl</b> simply shows 2dehands. Fine to know, but not where you will sell your sofa this weekend.</p>"),
                ("choose", "Which one fits what you sell?", "<ul><li><b>Wardrobe clear-out:</b> Vinted. Parcels are easy and it costs you nothing as a seller.</li><li><b>A sofa or washing machine:</b> stay on Marktplaats and add Facebook Marketplace. Buyers collect, so distance is what counts.</li><li><b>A stamp collection or old watch:</b> eBay or Catawiki. That is where people search for exactly that one item.</li><li><b>A designer lamp:</b> Whoppah next to Marktplaats.</li><li><b>You trade in second-hand goods:</b> Marktplaats, 2dehands and Vinted together, with your own webshop next to it.</li></ul>"),
                ("leave", "Do you have to leave Marktplaats?", "<p>Usually not. If your adverts get no response, first look at the category, the first photo and the price. Many adverts also just drop down the list, because new ones appear above them and a free advert stops after 28 days. Our guide on <a href=\"/features/auto-relist\">relisting</a> explains how to prevent that.</p><p>What does help is adding a second place. The item is ready anyway: the photos, the text and the price are done. The only thing you have to arrange is that it disappears everywhere once it is sold.</p>"),
                ("omnivaleur", "Marktplaats and the alternatives from one screen", "<p>Omnivaleur places your item on Marktplaats, 2dehands, Vinted, eBay.nl, Shopify and WooCommerce, and on Facebook Marketplace as a beta. If it sells in one place, it goes offline in the others. Catawiki, Whoppah, Vestiaire and Etsy are not included. You can <a href=\"/marketplaces#vote\">vote for the one you miss most</a>.</p>"),
            ],
            "faq": [
                ("What is the best alternative to Marktplaats?", "For clothing it is Vinted, for Belgium 2dehands and for large items nearby Facebook Marketplace. For collectables, eBay and Catawiki reach the buyers who search for exactly that."),
                ("Which alternative to Marktplaats is free?", "Vinted charges private sellers nothing. Placing is also free on 2dehands in most categories, on Facebook Marketplace for local pick-up and on MarktPlaza."),
                ("Is there a Marktplaats alternative in English?", "Vinted, eBay, Etsy and Facebook Marketplace can be used in English. Marktplaats itself is in Dutch."),
                ("Can I put the same item on several sites?", "Yes. Just remove it everywhere as soon as it is sold, otherwise you may sell it twice."),
            ],
            "lees": [("/guides/what-is-cross-listing", "What is cross-listing?"), ("/reseller-tools/marktplaats-fees-explained", "Marktplaats fees explained"), ("/guides/vinted-alternatives", "Alternatives to Vinted")],
        },
        "nl": {
            "slug": "marktplaats-alternatieven", "naam": "Alternatieven voor Marktplaats", "kort": "Waar verkoop je nog meer, en wat kost het?",
            "titel": "Marktplaats alternatief: 9 sites om te verkopen (2026)",
            "meta": "Negen alternatieven voor Marktplaats om tweedehands spullen te verkopen, met wat elke site kost en welke spullen er lopen. Nagelezen in december 2026.",
            "h1": "Alternatief voor Marktplaats: waar kun je nog meer verkopen?",
            "antwoord": "Voor kleding is Vinted het sterkste alternatief voor Marktplaats, en het is gratis voor verkopers. Voor België is dat 2dehands, voor ophalen in de buurt Facebook Marketplace, voor verzamelspullen eBay of Catawiki, voor designmeubels Whoppah en voor merkkleding Vestiaire Collective. Weggaan bij Marktplaats hoeft niet: twee of drie plekken naast elkaar werkt voor de meeste verkopers het best.",
            "delen": [
                ("tabel", "Wat kost elk alternatief?", _tabel(["Site", "Goed voor", "Wat betaal je als particulier?"], [
                    ["Vinted", "Kleding, schoenen, kinderspullen", "Niets. De koper betaalt kopersbescherming"],
                    ["2dehands", "Alles, kopers in België", "Gratis in de meeste rubrieken, sommige kosten geld na de eerste zoekertjes"],
                    ["Facebook Marketplace", "Meubels en grote spullen in de buurt", "Niets bij ophalen"],
                    ["eBay.nl", "Verzamelspullen, onderdelen, zeldzaam", "150 gratis advertenties per maand, daarna 11% van de verkoop plus €0,35 per bestelling en 0,42% verwerking"],
                    ["Catawiki", "Verzamelspullen, kunst, horloges", "Commissie bij verkoop. De koper betaalt 9% plus €3"],
                    ["Whoppah", "Designmeubels en verlichting", "Plaatsen is gratis, commissie bij verkoop"],
                    ["Vestiaire Collective", "Merkkleding en tassen", "12% bij de meeste verkopen plus 3% betaalkosten, een vast bedrag bij lage prijzen"],
                    ["Etsy", "Vintage en handgemaakt", "$0,20 per advertentie per vier maanden en 6,5% van de verkoop, plus betaalkosten"],
                    ["MarktPlaza", "Van alles wat", "Plaatsen is gratis"]])
                 + "<p class=\"gnoot\">Op 23 december 2026 nagelezen bij de sites zelf. De percentages van Vestiaire komen van de Britse hulppagina. Tarieven veranderen, dus kijk ze na voordat je plaatst.</p>"),
                ("verouderd", "Alternatieven die je kunt overslaan", "<p>Oudere lijstjes noemen nog sites die intussen veranderd zijn. <b>Koopplein</b> noemt zich nu een online winkelcentrum voor winkels uit de buurt, en <b>tweedehands.nl</b> toont gewoon 2dehands. Goed om te weten, maar daar verkoop je dit weekend je bank niet.</p>"),
                ("kiezen", "Welke site past bij wat je verkoopt?", "<ul><li><b>Je kledingkast opruimen:</b> Vinted. Verzenden is makkelijk en het kost je als verkoper niets.</li><li><b>Een bank of wasmachine:</b> blijf op Marktplaats en zet hem ook op Facebook Marketplace. Kopers halen op, dus afstand telt.</li><li><b>Een postzegelverzameling of oud horloge:</b> eBay of Catawiki. Daar zoeken mensen precies dat ene stuk.</li><li><b>Een designlamp:</b> Whoppah, naast Marktplaats.</li><li><b>Je handelt in tweedehands spullen:</b> Marktplaats, 2dehands en Vinted samen, met je eigen webshop ernaast.</li></ul>"),
                ("weggaan", "Moet je weg bij Marktplaats?", "<p>Meestal niet. Krijg je geen reacties, kijk dan eerst naar de rubriek, de eerste foto en de prijs. Veel advertenties zakken ook gewoon weg, omdat er steeds nieuwe boven komen en een gratis advertentie na 28 dagen stopt. Hoe je dat voorkomt lees je bij <a href=\"/nl/functies/automatisch-herplaatsen\">automatisch herplaatsen</a>.</p><p>Wat wel helpt is een tweede plek erbij. Je artikel is toch al klaar: de foto's, de tekst en de prijs heb je. Het enige wat je moet regelen is dat het overal verdwijnt zodra het verkocht is.</p>"),
                ("omnivaleur", "Marktplaats en de alternatieven vanaf één scherm", "<p>Omnivaleur zet je artikel op Marktplaats, 2dehands, Vinted, eBay.nl, Shopify en WooCommerce, en op Facebook Marketplace als bèta. Verkoop je het op de ene plek, dan gaat het op de andere offline. Catawiki, Whoppah, Vestiaire en Etsy zitten er niet in. Je kunt wel <a href=\"/nl/marketplaces#vote\">stemmen op de site die jij het meest mist</a>.</p>"),
            ],
            "faq": [
                ("Wat is het beste alternatief voor Marktplaats?", "Voor kleding is dat Vinted, voor België 2dehands en voor grote spullen in de buurt Facebook Marketplace. Voor verzamelspullen bereik je op eBay en Catawiki de kopers die precies dat zoeken."),
                ("Welk alternatief voor Marktplaats is gratis?", "Vinted rekent particuliere verkopers niets. Plaatsen is ook gratis op 2dehands in de meeste rubrieken, op Facebook Marketplace bij ophalen en op MarktPlaza."),
                ("Welke sites lijken op Marktplaats?", "2dehands lijkt er het meest op: dezelfde rubrieken en dezelfde manier van werken, maar dan voor België. MarktPlaza en Facebook Marketplace hebben ook advertenties voor van alles."),
                ("Mag ik hetzelfde artikel op meerdere sites zetten?", "Ja. Haal het wel overal weg zodra het verkocht is, anders verkoop je het misschien twee keer."),
            ],
            "lees": [("/nl/gidsen/wat-is-crosslisten", "Wat is crosslisting?"), ("/nl/reseller-tools/marktplaats-kosten-overzicht", "Wat kost Marktplaats?"), ("/nl/gidsen/vinted-alternatieven", "Alternatieven voor Vinted")],
        },
        "bronnen": [("eBay.nl", "https://www.ebay.nl/help/selling/fees-credits-invoices/selling-fees?id=4822"), ("Etsy", "https://www.etsy.com/legal/fees/"), ("Whoppah", "https://www.whoppah.com/help"),
                    ("Vestiaire Collective", "https://faq.vestiairecollective.com/hc/en-gb/articles/24659638721425-Seller-Selling-Fees"), ("Catawiki", "https://www.catawiki.com/en/help/fees/how-does-the-buyer-protection-fee-work"),
                    ("MarktPlaza", "https://www.marktplaza.nl/"), ("Koopplein", "https://www.koopplein.nl/")],
    },
    {
        "key": "vinted-alternatieven",
        "en": {
            "slug": "vinted-alternatives", "naam": "Alternatives to Vinted", "kort": "Sites like Vinted, compared on what the seller pays.",
            "titel": "Vinted Alternatives for Sellers: 8 Sites and Their Fees",
            "meta": "Eight sites like Vinted for selling clothes and other second-hand items, compared on seller fees in the UK and the EU. Checked at the source in December 2026.",
            "h1": "Vinted alternatives: sites like Vinted, and what sellers pay",
            "antwoord": "In the UK, eBay is the closest alternative to Vinted: private sellers based there pay no selling fee. Depop suits streetwear and vintage, Vestiaire Collective suits designer pieces. In the Netherlands and Belgium, Marktplaats and 2dehands are the places where buyers already look. You can use them next to Vinted instead of leaving.",
            "delen": [
                ("table", "Sites like Vinted, compared", _tabel(["Site", "Best for", "Seller fees"], [
                    ["Vinted", "Everyday clothing", "None. The buyer pays a fee"],
                    ["eBay UK", "Brands, collectables, everything", "None for UK private sellers up to 300 adverts a month, except vehicles and deliveries abroad"],
                    ["eBay.nl", "The same, buyers in the Netherlands", "11% plus €0.35 per order and 0.42% processing"],
                    ["Depop", "Streetwear, Y2K, vintage", "UK: no selling fee, 2.9% plus £0.30 payment fee. EU: 10% plus payment costs"],
                    ["Vestiaire Collective", "Designer fashion and bags", "UK: 12% plus 3% from £83, below that £10 plus £3"],
                    ["Etsy", "Vintage and handmade", "$0.20 per advert and 6.5% of the sale, plus payment costs"],
                    ["Marktplaats", "Everything, the Netherlands", "Free for clothing"],
                    ["2dehands", "Everything, Belgium", "Free in most categories"],
                    ["Facebook Marketplace", "Bundles and children's clothes nearby", "None for local pick-up"]])
                 + "<p class=\"gnoot\">Read on the sites themselves on 23 December 2026, for private sellers. Business sellers usually pay a different rate.</p>"),
                ("example", "What is left of a £40 jacket?", "<p>The percentages say little until you work them out. A jacket for £40, UK private seller, before shipping:</p>" + _tabel(["Site", "Fees", "You keep"], [
                    ["Vinted", "£0", "£40.00"], ["eBay UK", "£0", "£40.00"], ["Depop", "£1.46 (2.9% + £0.30)", "£38.54"], ["Vestiaire Collective", "£13 (£10 + £3)", "£27.00"]])
                 + "<p>For a cheap item a fixed fee weighs heavily. For a £300 bag Vestiaire charges £45, and there the check and the audience may be worth it.</p>"),
                ("why", "Why sellers look beyond Vinted", "<ul><li><b>The item does not fit.</b> Vinted is strong in everyday clothing. A sofa, a rare record or a £500 coat has better places.</li><li><b>You sell as a business.</b> Then you need <a href=\"/guides/vinted-pro\">Vinted Pro</a>, with other obligations.</li><li><b>Sales have gone quiet.</b> Often a second site helps more than leaving, because you keep your reviews and followers.</li><li><b>Your account was limited.</b> Anyone with only one sales channel then sells nothing at all. That alone is a reason to have a second one.</li></ul>"),
                ("both", "Use both: Vinted plus one other", "<p>Your photos and text are ready. The second site costs you a few minutes per item, or a few clicks with a <a href=\"/guides/best-cross-listing-apps\">cross-listing app</a>. Just make sure the item goes offline on Vinted when it sells elsewhere.</p><p>Which app fits depends on your country. Omnivaleur is made for the Netherlands and Belgium: Vinted with Marktplaats, 2dehands, eBay.nl and your webshop. If you sell in the UK, our comparison also names the tools made for that market.</p>"),
            ],
            "faq": [
                ("What is the best alternative to Vinted in the UK?", "For most items eBay: UK private sellers pay no selling fee there and it covers far more than clothing. For streetwear and vintage, Depop also charges UK sellers no selling fee, only a payment fee of 2.9% plus £0.30."),
                ("Which sites are like Vinted but for furniture?", "Facebook Marketplace for local pick-up, and in the Netherlands and Belgium Marktplaats and 2dehands."),
                ("Which Vinted alternative has no seller fees?", "eBay for private sellers in the UK, Marktplaats for clothing in the Netherlands, and Facebook Marketplace when the buyer collects."),
                ("Can I sell on Vinted and another site at the same time?", "Yes. Take the item down on the other site as soon as it sells, so you never sell it twice."),
            ],
            "lees": [("/guides/what-is-cross-listing", "What is cross-listing?"), ("/marketplaces/vinted", "Cross-listing with Vinted"), ("/crosslisting/vinted-to-ebay", "From Vinted to eBay")],
        },
        "nl": {
            "slug": "vinted-alternatieven", "naam": "Alternatieven voor Vinted", "kort": "Sites als Vinted, vergeleken op wat de verkoper betaalt.",
            "titel": "Vinted alternatief: 8 sites om kleding te verkopen",
            "meta": "Acht alternatieven voor Vinted om tweedehands kleding te verkopen, vergeleken op wat je als verkoper betaalt. Nagelezen bij de sites zelf in december 2026.",
            "h1": "Alternatief voor Vinted: waar verkoop je tweedehands kleding?",
            "antwoord": "In Nederland is Marktplaats het beste alternatief voor Vinted: kleding plaats je er gratis en je bereikt andere kopers. In België is dat 2dehands. Voor dure merken is er Vestiaire Collective, voor streetwear Depop en voor vintage Etsy of eBay. Je kunt ze ook naast Vinted gebruiken in plaats van weg te gaan.",
            "delen": [
                ("tabel", "Sites als Vinted vergeleken", _tabel(["Site", "Goed voor", "Wat betaal je als verkoper?"], [
                    ["Vinted", "Gewone kleding", "Niets. De koper betaalt een toeslag"],
                    ["Marktplaats", "Alles, kopers in Nederland", "Gratis voor kleding"],
                    ["2dehands", "Alles, kopers in België", "Gratis in de meeste rubrieken"],
                    ["Facebook Marketplace", "Kinderkleding en pakketten in de buurt", "Niets bij ophalen"],
                    ["eBay.nl", "Merken en verzamelspullen", "11% plus €0,35 per bestelling en 0,42% verwerking"],
                    ["Vestiaire Collective", "Dure merken en tassen", "12% bij de meeste verkopen plus 3% betaalkosten, een vast bedrag bij lage prijzen"],
                    ["Depop", "Streetwear, Y2K, vintage", "10% van de verkoop plus betaalkosten"],
                    ["Etsy", "Vintage en handgemaakt", "$0,20 per advertentie en 6,5% van de verkoop, plus betaalkosten"]])
                 + "<p class=\"gnoot\">Op 23 december 2026 nagelezen bij de sites zelf, voor particuliere verkopers in Nederland. De percentages van Vestiaire komen van de Britse hulppagina.</p>"),
                ("voorbeeld", "Wat hou je over van een jas van €40?", "<p>Percentages zeggen weinig tot je ze uitrekent. Een jas voor €40, verkocht door een particulier, zonder verzending:</p>" + _tabel(["Site", "Kosten", "Je houdt over"], [
                    ["Vinted", "€0", "€40,00"], ["Marktplaats", "€0", "€40,00"], ["eBay.nl", "€4,92 (11% + €0,35 + 0,42%)", "€35,08"], ["Depop", "€4,00 plus betaalkosten", "Hoogstens €36,00"]])
                 + "<p>Reken je eigen artikel na met de <a href=\"/nl/tools\">gratis kostenrekenaar</a>.</p>"),
                ("waarom", "Waarom verkopers verder kijken dan Vinted", "<ul><li><b>Het artikel past er niet.</b> Vinted is sterk in gewone kleding. Een bank, een zeldzame plaat of een jas van €500 verkoopt elders beter.</li><li><b>Je verkoopt zakelijk.</b> Dan heb je <a href=\"/nl/gidsen/vinted-pro-zakelijk-verkopen\">Vinted Pro</a> nodig, met andere verplichtingen.</li><li><b>De verkoop valt stil.</b> Een tweede site helpt dan vaak meer dan weggaan, want je houdt je reviews en volgers.</li><li><b>Je account is beperkt.</b> Wie maar één verkoopkanaal heeft, verkoopt dan niets meer. Dat is op zich al een reden om er een tweede bij te nemen.</li></ul>"),
                ("allebei", "Allebei: Vinted plus één andere site", "<p>Je foto's en tekst zijn al klaar. De tweede site kost je een paar minuten per artikel, of een paar klikken met een <a href=\"/nl/gidsen/beste-crosslisting-apps\">crosslisting-app</a>. Zorg wel dat het artikel van Vinted af gaat als het ergens anders verkocht is.</p><p>Omnivaleur is gemaakt voor deze combinatie: Vinted met Marktplaats, 2dehands, eBay.nl en je eigen webshop. Depop, Vestiaire en Etsy zitten er nog niet in, maar je kunt er wel <a href=\"/nl/marketplaces#vote\">op stemmen</a>.</p>"),
            ],
            "faq": [
                ("Wat is het beste alternatief voor Vinted in Nederland?", "Marktplaats. Kleding plaatsen is er gratis voor particulieren en je bereikt mensen die niet op Vinted zitten. Voor dure merken kun je ook naar Vestiaire Collective kijken."),
                ("Wat is het beste alternatief voor Vinted in België?", "2dehands. Plaatsen is er in de meeste rubrieken gratis en je bereikt Nederlandstalige kopers, met 2ememain als Franstalige kant."),
                ("Waar kan ik tweedehands merkkleding verkopen?", "Vestiaire Collective richt zich op dure merken en rekent 12% bij de meeste verkopen plus 3% betaalkosten. eBay en Vinted werken goed voor bekende merken in het middensegment."),
                ("Kan ik tegelijk op Vinted en Marktplaats verkopen?", "Ja. Haal het artikel wel meteen weg op de andere site als het verkocht is, dan verkoop je nooit iets twee keer."),
            ],
            "lees": [("/nl/gidsen/marktplaats-alternatieven", "Alternatieven voor Marktplaats"), ("/nl/marketplaces/vinted", "Crosslisten met Vinted"), ("/nl/crosslisten/vinted-naar-marktplaats-crosslisting", "Van Vinted naar Marktplaats")],
        },
        "bronnen": [("eBay UK", "https://www.ebay.co.uk/help/selling/fees-credits-invoices/selling-fees?id=4822"), ("eBay.nl", "https://www.ebay.nl/help/selling/fees-credits-invoices/selling-fees?id=4822"),
                    ("Depop", "https://depophelp.zendesk.com/hc/en-gb/articles/360001791127-Seller-fees-and-charges"), ("Vestiaire Collective", "https://faq.vestiairecollective.com/hc/en-gb/articles/24659638721425-Seller-Selling-Fees"),
                    ("Etsy", "https://www.etsy.com/legal/fees/")],
    },
    {
        "key": "vinted-pro",
        "en": {
            "slug": "vinted-pro", "naam": "Vinted Pro explained", "kort": "Who needs it, what changes and how to register.",
            "titel": "Vinted Pro Explained: Who Needs It and What Changes",
            "meta": "Vinted Pro is the business account on Vinted. Who has to register, which countries, what you need, and what changes with returns, warranty and VAT.",
            "h1": "Vinted Pro: when do you need a business account?",
            "antwoord": "Vinted Pro is Vinted's account for people who sell as a business. Do you buy items to resell them, and are you registered as a sole trader or company? Then Vinted says you must use Pro. You get a Pro badge, and your buyers get the consumer rights they have with any online shop, such as 14 days to return an item.",
            "delen": [
                ("difference", "Standard account or Pro?", _tabel(["", "Standard account", "Vinted Pro"], [
                    ["Meant for", "Selling your own things", "Selling as a business"],
                    ["Placing items", "Free", "Free"],
                    ["Right to return", "Only if something is wrong with the item", "14 days, without a reason"],
                    ["Legal warranty", "Not as with a shop", "Yes, you are responsible"],
                    ["Your business details visible", "No", "Yes, in your profile and policies"],
                    ["VAT", "Does not apply to your own used things", "Depends on your turnover and country"]])
                 + "<p>Vinted writes that it can ask you to open a Pro account when it sees that you meet the criteria, and that it can block access if you do not.</p>"),
                ("countries", "In which countries does Vinted Pro exist?", "<p>According to Vinted's help page, Pro is open to sellers registered in France, Italy, the Netherlands, Luxembourg, Belgium, Portugal, Spain, the United Kingdom, Germany and Austria. The separate Pro guide still names only seven of those. If in doubt, follow the registration page in your own country.</p>"),
                ("register", "How to register", "<ol><li><b>Choose: convert or start fresh.</b> You can turn your existing account into Pro. You may also keep your standard account and open one Pro account next to it, with a different email address and phone number.</li><li><b>Finish your orders first.</b> Converting is not possible while orders are running. Your balance is paid out to your bank account.</li><li><b>Have your details ready.</b> Business name and address, registration number, tax number and, if you have one, your VAT number. In the UK, sole traders are asked for their National Insurance number.</li><li><b>Complete the identity check.</b> Vinted asks for documents about you and your business.</li><li><b>Fill in your policies.</b> Your name, address, contact details, how returns work and how you handle complaints.</li></ol>"),
                ("obligations", "What you have to arrange yourself", "<p>Four things to know before you switch:</p><ul><li><b>Refund including shipping.</b> If a buyer withdraws, they get the full amount back, including the delivery costs they paid. The buyer pays for the return parcel, unless you offer that yourself.</li><li><b>Two years of legal warranty.</b> Vinted's guide says this also applies to second-hand goods, and that some countries allow you to agree on a shorter period of at least one year. So describe flaws and photograph them.</li><li><b>The price includes VAT.</b> Are you registered for VAT? Then it has to be in your price. If you trade in used goods bought from private people, look into the <a href=\"/tools/vat-margin-scheme-calculator\">margin scheme</a>.</li><li><b>Costs from Vinted.</b> If you buy services such as extra visibility, Vinted sends an invoice for which you may have to report the VAT yourself.</li></ul><p>This is an explanation, not tax advice. Check your own situation with the tax authorities or your accountant.</p>"),
                ("tips", "What we would do before switching", "<ul><li><b>Work out your returns.</b> Add a small percentage for returned items to your price, or offers will eat your margin.</li><li><b>Measure everything.</b> Returns in clothing are often about size. So give chest, length and sleeve in centimetres. That is how we work at <a href=\"/about\">our own shop, Revaleur</a>.</li><li><b>Do not depend on one channel.</b> As a business you want to be able to keep selling if one site is quiet or limits your account. Marktplaats, 2dehands, eBay and your own webshop are logical additions.</li></ul>"),
            ],
            "faq": [
                ("Is Vinted Pro free?", "Placing items is free, also with Pro. You do pay for services you choose yourself, such as extra visibility. The buyer pays a fee when buying from a Pro seller."),
                ("Do I have to use Vinted Pro if I resell?", "If you sell as a professional, yes. Vinted says professionals must declare themselves as Pro and that it can block access if you do not. When you count as a business depends on the rules in your country."),
                ("Can I have a standard and a Pro account?", "Yes. Vinted allows one standard account and one Pro account, with a different email address and phone number for each."),
                ("Can I convert my existing account to Pro?", "Yes, once all your orders are completed. You have to withdraw your balance to your bank account first."),
                ("Do buyers have 14 days to return with Vinted Pro?", "Yes. A consumer may withdraw within 14 days of delivery without giving a reason. The buyer pays for the return parcel, unless you offer to."),
            ],
            "lees": [("/reseller-tools/when-does-reselling-become-a-business-kvk", "When does reselling become a business?"), ("/marketplaces/vinted", "Cross-listing with Vinted"), ("/guides/vinted-alternatives", "Alternatives to Vinted")],
        },
        "nl": {
            "slug": "vinted-pro-zakelijk-verkopen", "naam": "Vinted Pro: zakelijk verkopen", "kort": "Wie heeft het nodig, wat verandert er en hoe meld je je aan?",
            "titel": "Vinted Pro: zakelijk verkopen op Vinted uitgelegd",
            "meta": "Vinted Pro is het zakelijke account van Vinted. Wanneer moet het, wat heb je nodig, en wat verandert er met retouren, garantie, KvK en btw?",
            "h1": "Vinted Pro: wanneer moet je zakelijk verkopen op Vinted?",
            "antwoord": "Vinted Pro is het account voor wie zakelijk verkoopt op Vinted. Koop je spullen in om ze door te verkopen en sta je ingeschreven als eenmanszaak of bedrijf? Dan moet je volgens Vinted Pro gebruiken. Je krijgt een Pro-label, en je kopers krijgen dezelfde rechten als bij een webshop, zoals 14 dagen om iets terug te sturen.",
            "delen": [
                ("verschil", "Gewoon account of Pro?", _tabel(["", "Gewoon account", "Vinted Pro"], [
                    ["Bedoeld voor", "Je eigen spullen verkopen", "Zakelijk verkopen"],
                    ["Artikelen plaatsen", "Gratis", "Gratis"],
                    ["Retourrecht", "Alleen als er iets mis is met het artikel", "14 dagen, zonder reden"],
                    ["Wettelijke garantie", "Niet zoals bij een winkel", "Ja, jij bent verantwoordelijk"],
                    ["Je bedrijfsgegevens zichtbaar", "Nee", "Ja, in je profiel en je voorwaarden"],
                    ["Btw", "Geldt niet voor je eigen gebruikte spullen", "Hangt af van je omzet en je regeling"]])
                 + "<p>Vinted schrijft dat het je kan vragen om een Pro-account te openen als het ziet dat je aan de voorwaarden voldoet, en dat het je toegang kan blokkeren als je dat niet doet.</p>"),
                ("wanneer", "Wanneer ben je zakelijk?", "<p>Je eigen kast leegverkopen is niet zakelijk, ook niet als je er veel van hebt. Het wordt anders als je inkoopt om door te verkopen, dat regelmatig doet en er winst mee wilt maken. Dan kijk je naar een inschrijving bij de KvK. In onze gids over <a href=\"/nl/reseller-tools/wanneer-kvk-nodig-voor-verkopen-op-marktplaats\">wanneer je een KvK-nummer nodig hebt</a> lees je waar de grens ligt.</p><p>Los daarvan geven platforms je verkopen door aan de Belastingdienst vanaf 30 verkopen of meer dan €2.000 in een jaar. Dat is een meldgrens en zegt niet dat je dan een bedrijf bent. Met de <a href=\"/nl/tools/dac7-check\">DAC7-check</a> zie je of het voor jou geldt.</p>"),
                ("aanmelden", "Zo meld je je aan", "<ol><li><b>Kies: omzetten of apart beginnen.</b> Je kunt je bestaande account omzetten naar Pro. Je mag ook je gewone account houden en er één Pro-account naast openen, met een ander e-mailadres en telefoonnummer.</li><li><b>Rond eerst je bestellingen af.</b> Omzetten kan niet zolang er bestellingen lopen. Je saldo wordt uitbetaald op je rekening.</li><li><b>Leg je gegevens klaar.</b> Bedrijfsnaam en adres, inschrijfnummer, belastingnummer en, als je dat hebt, je btw-nummer.</li><li><b>Doorloop de controle.</b> Vinted vraagt documenten over jou en je bedrijf.</li><li><b>Vul je eigen voorwaarden in.</b> Je naam, adres, contactgegevens, hoe retourneren werkt en wat je met klachten doet.</li></ol><p>Volgens de hulppagina van Vinted kan dit voor bedrijven in Nederland, België, Luxemburg, Frankrijk, Italië, Spanje, Portugal, het Verenigd Koninkrijk, Duitsland en Oostenrijk.</p>"),
                ("plichten", "Wat je zelf moet regelen", "<p>Vier dingen om te weten voor je overstapt:</p><ul><li><b>Terugbetalen inclusief verzending.</b> Ziet een koper ervan af, dan krijgt die het hele bedrag terug, ook de bezorgkosten. Het retourpakket betaalt de koper, tenzij jij dat aanbiedt.</li><li><b>Twee jaar wettelijke garantie.</b> Volgens de gids van Vinted geldt die ook voor tweedehands. In sommige landen mag je een kortere termijn afspreken, van minstens een jaar. Beschrijf gebreken dus en maak er foto's van.</li><li><b>Je prijs is inclusief btw.</b> Koop je in bij particulieren, kijk dan naar de margeregeling: je betaalt dan alleen btw over je winst. Reken het uit met de <a href=\"/nl/tools/btw-margeregeling-rekenhulp\">rekenhulp margeregeling</a>.</li><li><b>Facturen van Vinted.</b> Koop je diensten zoals extra zichtbaarheid, dan krijg je een factuur waarvan je de btw misschien zelf moet aangeven.</li></ul><p>Dit is uitleg en geen belastingadvies. Leg je eigen situatie voor aan de Belastingdienst of je boekhouder.</p>"),
                ("tips", "Wat wij zouden doen voor je overstapt", "<ul><li><b>Reken met retouren.</b> Neem een klein percentage voor teruggestuurde artikelen op in je prijs, anders gaan biedingen ten koste van je marge.</li><li><b>Meet alles op.</b> Retouren bij kleding gaan vaak over de maat. Zet borst, lengte en mouw er dus in centimeters bij. Zo werken we ook bij <a href=\"/nl/over-ons\">onze eigen winkel Revaleur</a>.</li><li><b>Hang niet aan één kanaal.</b> Als bedrijf wil je kunnen doorverkopen als één site stil is of je account beperkt. Marktplaats, 2dehands, eBay en je eigen webshop liggen dan voor de hand.</li></ul>"),
            ],
            "faq": [
                ("Is Vinted Pro gratis?", "Artikelen plaatsen is gratis, ook met Pro. Je betaalt wel voor diensten die je zelf kiest, zoals extra zichtbaarheid. De koper betaalt een toeslag bij een aankoop van een Pro-verkoper."),
                ("Heb ik een KvK-nummer nodig voor Vinted Pro?", "Vinted vraagt dat je geregistreerd bent als ondernemer, bijvoorbeeld als eenmanszaak, en vraagt om je bedrijfsgegevens. In Nederland is dat een inschrijving bij de KvK, in België bij de KBO."),
                ("Kan ik een gewoon account en een Pro-account hebben?", "Ja. Vinted staat één gewoon account en één Pro-account toe, elk met een eigen e-mailadres en telefoonnummer."),
                ("Kan ik mijn bestaande account omzetten naar Pro?", "Ja, zodra al je bestellingen zijn afgerond. Je saldo laat je eerst uitbetalen op je bankrekening."),
                ("Hebben kopers bij Vinted Pro 14 dagen bedenktijd?", "Ja. Een consument mag binnen 14 dagen na ontvangst zonder reden van de koop afzien. Het retourpakket betaalt de koper, tenzij jij dat aanbiedt."),
            ],
            "lees": [("/nl/reseller-tools/wanneer-kvk-nodig-voor-verkopen-op-marktplaats", "Wanneer heb je een KvK-nummer nodig?"), ("/nl/marketplaces/vinted", "Crosslisten met Vinted"), ("/nl/gidsen/vinted-alternatieven", "Alternatieven voor Vinted")],
        },
        "bronnen": [("Vinted, Pro guide", "https://www.vinted.nl/pro-guide"), ("Vinted, Vinted Pro service", "https://www.vinted.com/help/918"), ("Vinted, Registering as a Pro seller", "https://www.vinted.co.uk/help/906")],
    },
]

# Over ons. Feiten: revaleur.com/pages/our-mission (790 reviews, 4,9 op Vinted, sinds augustus 2024) en docs/team-notes.md
# (Omnivaleur is ooit gebouwd om de eigen voorraad van Revaleur te crosslisten).
OVER = {'en': {'pad': '/about',
        'naam': 'About us',
        'titel': 'About Omnivaleur: Built by a Second-Hand Seller',
        'meta': 'Omnivaleur was built by Daniel, founder of the vintage shop Revaleur, to put his own stock on several marketplaces. Who we are and how we work.',
        'h1': 'Built by someone who sells second-hand himself',
        'lede': "I'm Daniel. I run Revaleur, a shop for vintage designer clothing in Bergen op Zoom. I built Omnivaleur because I was placing the same items by hand on one site "
                'after another.',
        'cijfers': [('2024', 'start of Revaleur, in August'), ('4.9', 'average on Vinted, from 790 reviews of Revaleur'), ('7', 'marketplaces and shop systems connected')],
        'cijfernoot': 'Vinted reviews of Revaleur, read in December 2026.',
        'bedrijf': 'Omnivaleur is part of Revaleur',
        'begin': ('How it started',
                  '<p>I started <a href="https://revaleur.com/pages/our-mission">Revaleur</a> in August 2024. I measure, check and photograph every piece myself. I sell on '
                  'Vinted, Marktplaats, 2dehands and in my own webshop.</p><p>One piece in four places means the same title, the same measurements and the same price four times '
                  'over. And when it sells, it has to go offline in the other three. The well-known American tools do not support Marktplaats and 2dehands. So I built a tool for '
                  'my own stock first. That became Omnivaleur.</p>'),
        'jij': ('Why that matters to you',
                'Because I sell on the same sites, I run into the same things you do: a category that costs money, an advert that expires after 28 days, a parcel to Belgium that '
                'costs more.',
                "New parts of Omnivaleur are tried out on Revaleur's own stock and accounts."),
        'werk': ('How we work',
                 [('We say what does not work', 'Our <a href="/features#mx-kop">feature table</a> also shows a No.'),
                  ('We check facts at the source', 'Fees and rules in our guides come from the marketplace itself, with the date we read them.'),
                  ('You help decide what comes next', 'Anyone can <a href="/marketplaces#vote">vote for the next marketplace</a>, without an account.'),
                  ('You talk to the people who build it', 'Email us in Dutch or English.')]),
        'stuk': {'alt': 'Light grey Profuomo half-zip from the Revaleur shop',
                 'verkocht': 'Sold',
                 'weg': 'Taken offline',
                 'bijschrift': 'Example with a Revaleur piece: sold in one place, gone from the other three.',
                 'plekken': [('vinted.png', 'Vinted', True), ('marktplaats.png', 'Marktplaats', False), ('2dehands.png', '2dehands', False), ('', 'Own webshop', False)]}},
 'nl': {'pad': '/nl/over-ons',
        'naam': 'Over ons',
        'titel': 'Over Omnivaleur: gemaakt door een verkoper',
        'meta': 'Omnivaleur is gemaakt door Daniel, oprichter van de vintagewinkel Revaleur, om zijn eigen voorraad op meerdere marktplaatsen te zetten. Wie we zijn en hoe we '
                'werken.',
        'h1': 'Gemaakt door iemand die zelf tweedehands verkoopt',
        'lede': 'Ik ben Daniel. Ik heb Revaleur, een winkel in vintage merkkleding in Bergen op Zoom. Omnivaleur bouwde ik omdat ik dezelfde artikelen met de hand op de ene na de '
                'andere site zette.',
        'cijfers': [('2024', 'begin van Revaleur, in augustus'), ('4,9', 'gemiddeld op Vinted, uit 790 reviews van Revaleur'), ('7', 'marktplaatsen en webshops gekoppeld')],
        'cijfernoot': 'Vinted-reviews van Revaleur, gelezen in december 2026.',
        'bedrijf': 'Omnivaleur is onderdeel van Revaleur',
        'begin': ('Hoe het begon',
                  '<p>In augustus 2024 begon ik met <a href="https://revaleur.com/nl/pages/our-mission">Revaleur</a>. Elk stuk meet, controleer en fotografeer ik zelf. Ik verkoop '
                  'op Vinted, Marktplaats, 2dehands en in mijn eigen webshop.</p><p>Eén stuk op vier plekken betekent vier keer dezelfde titel, dezelfde maten en dezelfde prijs. '
                  'En is het verkocht, dan moet het op de andere drie weg. De bekende Amerikaanse tools ondersteunen Marktplaats en 2dehands niet. Daarom bouwde ik een tool voor '
                  'mijn eigen voorraad. Dat werd Omnivaleur.</p>'),
        'jij': ('Wat jij daaraan hebt',
                'Ik verkoop op dezelfde sites en loop dus tegen dezelfde dingen aan als jij: een rubriek die geld kost, een advertentie die na 28 dagen verloopt, een pakket naar '
                'België dat duurder is.',
                'Nieuwe onderdelen van Omnivaleur proberen we uit op de eigen voorraad en accounts van Revaleur.'),
        'werk': ('Zo werken we',
                 [('We zeggen ook wat niet kan', 'In onze <a href="/nl/functies#mx-kop">functietabel</a> staat ook weleens Nee.'),
                  ('We controleren feiten bij de bron', 'Kosten en regels in onze gidsen komen van de marktplaats zelf, met de datum waarop we het lazen.'),
                  ('Jij beslist mee over wat er komt', 'Iedereen kan <a href="/nl/marketplaces#vote">stemmen op de volgende marktplaats</a>, zonder account.'),
                  ('Je praat met de mensen die het bouwen', 'Mail ons in het Nederlands of Engels.')]),
        'stuk': {'alt': 'Lichtgrijze halfzip van Profuomo uit de winkel van Revaleur',
                 'verkocht': 'Verkocht',
                 'weg': 'Offline gehaald',
                 'bijschrift': 'Voorbeeld met een stuk van Revaleur: verkocht op één plek, weg op de andere drie.',
                 'plekken': [('vinted.png', 'Vinted', True), ('marktplaats.png', 'Marktplaats', False), ('2dehands.png', '2dehands', False), ('', 'Eigen webshop', False)]}}}


def gids_pad(g: dict, taal: str) -> str:
    return ("/nl/gidsen/" if taal == "nl" else "/guides/") + g[taal]["slug"]


def vind_gids(taal: str, slug: str) -> dict | None:
    return next((g for g in GIDSEN if g[taal]["slug"] == slug), None)


def sitemap_paden() -> list[tuple[str, str, str]]:
    return [(OVER[t]["pad"], "monthly", "0.6") for t in ("en", "nl")] + [(gids_pad(g, t), "monthly", "0.9") for t in ("en", "nl") for g in GIDSEN]
