"""Inhoud van de kanaalpagina's (/marketplaces/<kanaal>) en de lijst van de stemming op /marketplaces.

STEMLIJST: alleen sites die echt bestaan (nagelopen op 23-12-2026; Kapaza stuurt door naar 2dehands en
Vide Dressing is weg, die staan er dus niet meer in). Bol en Amazon staan er bewust niet in: tweedehands
kan daar niet of nauwelijks (docs/klantenservice-brein.md). `status` "gepland" = stond al als binnenkort
op de site. Een kanaal dat live gaat: hier weghalen en hierboven een kanaalpagina maken; de stemmen
blijven bewaard onder hun sleutel.
"""

from backend.functies_data import FUNCTIES, KANALEN, functie_pad

KANAALPAGINAS = {
    "marktplaats": {
        "en": {
            "titel": "Marktplaats Tool for Sellers: List and Relist",
            "meta": "List second-hand items on Marktplaats without retyping them. Import your adverts, relist before they expire and take them down when sold elsewhere.",
            "h1": "Sell on Marktplaats without doing every advert by hand",
            "lede": "Marktplaats is where the Netherlands looks for second-hand items. Omnivaleur fills in the form for you, keeps your adverts online and takes them down when they sell somewhere else.",
            "blokken": [("Placing through your own account", "Marktplaats has no open link for private sellers. That is why the Chrome extension works in your own browser, with your own login. Category, condition, price, delivery and photos are filled in, and you can follow it on screen."), ("Online for longer than 28 days", "A free advert expires after 28 days. If you switch on auto-relist, Omnivaleur puts it back after 27 days, in the same category and with your current price."), ("Delivery and offers the way you want them", "You set once whether you ship through Marktplaats or by yourself for a fixed amount, whether buyer protection is on, and from which amount buyers may bid.")],
            "nodig": ["A Marktplaats account that you are logged in to in Chrome", "The free Omnivaleur extension", "A computer that is on while adverts are placed"],
            "let_op": ["Some categories allow only one or two free adverts. After that Marktplaats asks for payment, and Omnivaleur stops.", "Adverts in a Pro campaign (Admarkt) can be imported, but not created or taken down by Omnivaleur.", "The category cannot be changed after placing. Check it beforehand."],
            "faq": [("Does this work with a business Marktplaats account?", "Yes, ordinary adverts work. For importing, switch on Business account (Admarkt) in the extension."), ("Is Omnivaleur part of Marktplaats?", "No. Omnivaleur is independent and works through your own account."), ("Can I also place in Belgium?", "Yes, on 2dehands. It uses the same category as your Marktplaats advert.")],
        },
        "nl": {
            "titel": "Marktplaats automatisch plaatsen en herplaatsen",
            "meta": "Zet tweedehands artikelen op Marktplaats zonder ze over te typen. Importeer je advertenties, herplaats ze op tijd en haal ze weg na een verkoop elders.",
            "h1": "Verkoop op Marktplaats zonder elke advertentie met de hand te doen",
            "lede": "Op Marktplaats zoekt heel Nederland tweedehands. Omnivaleur vult het formulier voor je in, houdt je advertenties online en haalt ze weg als ze ergens anders verkocht zijn.",
            "blokken": [("Plaatsen via je eigen account", "Marktplaats heeft geen open koppeling voor particuliere verkopers. Daarom werkt de Chrome-extensie in je eigen browser, met je eigen inlog. Rubriek, staat, prijs, levering en foto's worden ingevuld en je kunt meekijken op je scherm."), ("Langer online dan 28 dagen", "Een gratis advertentie verloopt na 28 dagen. Zet je automatisch herplaatsen aan, dan zet Omnivaleur hem na 27 dagen terug, in dezelfde rubriek en met je huidige prijs."), ("Levering en bieden zoals jij het wilt", "Je stelt één keer in of je via Marktplaats verzendt of zelf voor een vast bedrag, of kopersbescherming aanstaat, en vanaf welk bedrag kopers mogen bieden.")],
            "nodig": ["Een Marktplaats-account waarop je in Chrome bent ingelogd", "De gratis Omnivaleur-extensie", "Een computer die aanstaat terwijl er geplaatst wordt"],
            "let_op": ["Sommige rubrieken laten maar één of twee gratis advertenties toe. Daarna vraagt Marktplaats geld en stopt Omnivaleur.", "Advertenties in een Pro-campagne (Admarkt) kun je importeren, maar Omnivaleur kan ze niet maken of weghalen.", "De rubriek kun je na het plaatsen niet meer wijzigen. Bekijk hem dus vooraf."],
            "faq": [("Werkt dit met een zakelijk Marktplaats-account?", "Ja, met gewone advertenties. Zet voor het importeren Business account (Admarkt) aan in de extensie."), ("Hoort Omnivaleur bij Marktplaats?", "Nee. Omnivaleur is onafhankelijk en werkt via je eigen account."), ("Kan ik ook in België plaatsen?", "Ja, op 2dehands. Dat gebruikt dezelfde rubriek als je advertentie op Marktplaats.")],
        },
        "lees": [("/guides/marktplaats-alternatives", "Alternatives to Marktplaats"), ("/reseller-tools/marktplaats-fees-explained", "Marktplaats fees explained"), ("/crosslisting/marktplaats-to-2dehands-crosslisting", "From Marktplaats to 2dehands"), ("/crosslisting/marktplaats-to-vinted", "From Marktplaats to Vinted")],
        "lees_nl": [("/nl/gidsen/marktplaats-alternatieven", "Alternatieven voor Marktplaats"), ("/nl/reseller-tools/marktplaats-kosten-overzicht", "Overzicht van de kosten op Marktplaats"), ("/nl/crosslisten/marktplaats-naar-2dehands-crosslisting", "Van Marktplaats naar 2dehands"), ("/nl/crosslisten/marktplaats-naar-vinted", "Van Marktplaats naar Vinted")],
        "functies": ["herplaatsen", "rubrieken", "importeren", "berichten"],
    },
    "2dehands": {
        "en": {
            "titel": "2dehands Tool: List and Extend Adverts for Free",
            "meta": "Put your items on 2dehands and reach buyers in Belgium. Copy your Marktplaats adverts, set your shipping cost and have them extended for free.",
            "h1": "Reach Belgium: your items on 2dehands without retyping them",
            "lede": "2dehands is Belgium's counterpart to Marktplaats. If you already sell in the Netherlands, you can offer the same items there in the same afternoon.",
            "blokken": [("Same item, same category", "Is the item already on Marktplaats? Then it goes into the same category on 2dehands. You do not have to look it up again."), ("Extended for free, every time", "2dehands lets you extend an advert free of charge. Omnivaleur presses that button in time, up to 200 a day for a large stock. The link and the views of your advert are kept."), ("Shipping cost that suits Belgium", "Sending a parcel from the Netherlands to Belgium costs more than within the Netherlands. You choose: a Bpost rate for everything, your own amount for letters, or your own amount for everything.")],
            "nodig": ["A 2dehands account of your own, separate from Marktplaats", "Being logged in to 2dehands in the same Chrome", "The free Omnivaleur extension"],
            "let_op": ["2dehands is a separate site with its own login. If you never visit it yourself, that login expires and the queue waits until you log in again.", "Just like on Marktplaats, some categories cost money after the first few adverts.", "Adverts are placed in Dutch, not in French."],
            "faq": [("Can I sell on 2dehands from the Netherlands?", "Yes, you can make an account and offer to ship. Think about your shipping cost to Belgium."), ("Is 2dehands the same as 2ememain?", "It is the same marketplace, with a Dutch and a French site."), ("Are my photos refreshed when an advert is extended?", "No. Extending keeps the advert as it is. New photos go along when you place it again.")],
        },
        "nl": {
            "titel": "2dehands automatisch plaatsen en gratis verlengen",
            "meta": "Zet je artikelen op 2dehands en bereik kopers in België. Neem je Marktplaats-advertenties over, stel je verzendkosten in en laat ze gratis verlengen.",
            "h1": "Bereik België: je artikelen op 2dehands zonder overtypen",
            "lede": "2dehands is de Belgische tegenhanger van Marktplaats. Verkoop je al in Nederland, dan bied je dezelfde artikelen daar nog dezelfde middag aan.",
            "blokken": [("Zelfde artikel, zelfde rubriek", "Staat het artikel al op Marktplaats? Dan komt het op 2dehands in dezelfde rubriek. Je hoeft hem niet opnieuw op te zoeken."), ("Elke keer gratis verlengd", "Op 2dehands kun je een zoekertje gratis verlengen. Omnivaleur drukt op tijd op die knop, tot 200 per dag bij een grote voorraad. De link en de weergaven van je zoekertje blijven behouden."), ("Verzendkosten die bij België passen", "Een pakket van Nederland naar België kost meer dan binnen Nederland. Jij kiest: het tarief van Bpost voor alles, een eigen bedrag voor brieven, of een eigen bedrag voor alles.")],
            "nodig": ["Een eigen account op 2dehands, los van Marktplaats", "Ingelogd zijn op 2dehands in dezelfde Chrome", "De gratis Omnivaleur-extensie"],
            "let_op": ["2dehands is een aparte site met een eigen inlog. Kom je er zelf nooit, dan verloopt die inlog en wacht de wachtrij tot je weer inlogt.", "Net als op Marktplaats kosten sommige rubrieken geld na de eerste paar advertenties.", "Zoekertjes worden in het Nederlands geplaatst, niet in het Frans."],
            "faq": [("Kan ik vanuit Nederland op 2dehands verkopen?", "Ja, je kunt een account maken en verzenden aanbieden. Denk wel aan je verzendkosten naar België."), ("Is 2dehands hetzelfde als 2ememain?", "Het is dezelfde marktplaats, met een Nederlandstalige en een Franstalige site."), ("Worden mijn foto's vernieuwd bij verlengen?", "Nee. Verlengen houdt het zoekertje zoals het is. Nieuwe foto's gaan mee als je het opnieuw plaatst.")],
        },
        "lees": [("/reseller-tools/how-to-sell-on-2dehands-for-beginners", "Selling on 2dehands for beginners"), ("/reseller-tools/how-to-ship-a-parcel-via-2dehands", "Shipping a parcel through 2dehands"), ("/crosslisting/2dehands-to-vinted", "From 2dehands to Vinted")],
        "lees_nl": [("/nl/reseller-tools/hoe-verkopen-op-2dehands-voor-beginners", "Verkopen op 2dehands voor beginners"), ("/nl/reseller-tools/hoe-verstuur-je-een-pakket-via-2dehands", "Een pakket versturen via 2dehands"), ("/nl/crosslisten/2dehands-naar-vinted", "Van 2dehands naar Vinted")],
        "functies": ["herplaatsen", "crosslisten", "vertalen", "bulk"],
    },
    "vinted": {
        "en": {
            "titel": "Vinted Cross-Listing: Two Ways, and the Rules",
            "meta": "Offer your Vinted items on Marktplaats, 2dehands and eBay too. Choose ready to post or automatic, import your wardrobe, and know what Vinted allows.",
            "h1": "Cross-list with Vinted, and choose how far you want to go",
            "lede": "Your Vinted wardrobe can sell on other sites as well. For Vinted itself you choose: we prepare everything and you post it, or the extension does it in your own Chrome.",
            "blokken": [("Start with what you already have", "Import your Vinted wardrobe with photos, text, price, brand and size. After that you put the same items on Marktplaats, 2dehands or eBay. Your listings on Vinted stay as they are."), ("Ready to post: the way closest to the rules", "Vinted's terms do not allow external tools. With ready to post Omnivaleur stays off Vinted. You get the title, text, price and photos with copy buttons, and a list of what has to come down after a sale elsewhere."), ("Automatic: in your own browser", "If you prefer, the extension places your items through your own logged-in Chrome. You choose that yourself, at your own risk. Refreshing old listings is off by default.")],
            "nodig": ["A Vinted account of your own", "For automatic placing and importing: Chrome with the free Omnivaleur extension", "Your own photos for every item"],
            "let_op": ["Vinted can limit or block an account, and decides that by itself. No tool can rule that out.", "A standard Vinted account is for private sales. If you sell as a business, look at Vinted Pro.", "Vinted accepts up to 2,000 characters of description. A longer text is shortened after a whole sentence."],
            "faq": [("Can I be banned for cross-listing on Vinted?", "Offering an item elsewhere is not the problem. An external tool that works on Vinted is not allowed under its terms. With ready to post, Omnivaleur does not touch Vinted."), ("In which language do my Vinted listings appear?", "In your own words. You can switch on English in the settings."), ("What happens when an item sells on Vinted?", "The extension sees that in your wardrobe and takes the item off your other channels. If it is not clear, you are asked first.")],
        },
        "nl": {
            "titel": "Crosslisten met Vinted: twee manieren en de regels",
            "meta": "Bied je Vinted-artikelen ook aan op Marktplaats, 2dehands en eBay. Kies plaatsklaar of automatisch, importeer je kast en lees wat Vinted toestaat.",
            "h1": "Crosslisten met Vinted, en jij kiest hoe ver je gaat",
            "lede": "Je Vinted-kast kan ook op andere sites verkopen. Voor Vinted zelf kies je: wij zetten alles klaar en jij plaatst, of de extensie doet het in je eigen Chrome.",
            "blokken": [("Begin met wat je al hebt", "Importeer je Vinted-kast met foto's, tekst, prijs, merk en maat. Daarna zet je dezelfde artikelen op Marktplaats, 2dehands of eBay. Je advertenties op Vinted blijven zoals ze zijn."), ("Plaatsklaar: het dichtst bij de regels", "Vinted staat externe tools niet toe in zijn voorwaarden. Met plaatsklaar blijft Omnivaleur van Vinted af. Je krijgt titel, tekst, prijs en foto's met kopieerknoppen, en een lijst van wat eraf moet na een verkoop ergens anders."), ("Automatisch: in je eigen browser", "Heb je dat liever, dan plaatst de extensie je artikelen via je eigen ingelogde Chrome. Dat kies je zelf, op eigen risico. Oude advertenties verversen staat standaard uit.")],
            "nodig": ["Een eigen Vinted-account", "Voor automatisch plaatsen en importeren: Chrome met de gratis Omnivaleur-extensie", "Eigen foto's bij elk artikel"],
            "let_op": ["Vinted kan een account beperken of blokkeren en beslist dat zelf. Geen enkele tool kan dat uitsluiten.", "Een gewoon Vinted-account is voor particuliere verkoop. Verkoop je zakelijk, kijk dan naar Vinted Pro.", "Vinted neemt hoogstens 2.000 tekens omschrijving. Een langere tekst wordt ingekort na een hele zin."],
            "faq": [("Kan ik geblokkeerd worden door te crosslisten met Vinted?", "Een artikel ook ergens anders aanbieden is het probleem niet. Een externe tool die op Vinted werkt mag niet volgens de voorwaarden. Met plaatsklaar raakt Omnivaleur Vinted niet aan."), ("In welke taal staan mijn advertenties op Vinted?", "In je eigen woorden. Engels kun je aanzetten bij de instellingen."), ("Wat gebeurt er als ik iets op Vinted verkoop?", "De extensie ziet dat in je kast en haalt het artikel van je andere kanalen. Is het niet duidelijk, dan krijg je eerst een vraag.")],
        },
        "lees": [("/guides/vinted-pro", "Vinted Pro explained"), ("/guides/vinted-alternatives", "Alternatives to Vinted"), ("/crosslisting/vinted-to-marktplaats-crosslisting", "From Vinted to Marktplaats"), ("/crosslisting/vinted-to-ebay", "From Vinted to eBay"), ("/reseller-tools/how-to-photograph-clothes-for-vinted", "Photographing clothes for Vinted")],
        "lees_nl": [("/nl/gidsen/vinted-pro-zakelijk-verkopen", "Vinted Pro uitgelegd"), ("/nl/gidsen/vinted-alternatieven", "Alternatieven voor Vinted"), ("/nl/crosslisten/vinted-naar-marktplaats-crosslisting", "Van Vinted naar Marktplaats"), ("/nl/crosslisten/vinted-naar-2dehands", "Van Vinted naar 2dehands"), ("/nl/reseller-tools/kleding-fotograferen-voor-vinted", "Kleding fotograferen voor Vinted")],
        "functies": ["plaatsklaar", "importeren", "verkocht", "prijzen"],
    },
    "ebay": {
        "en": {
            "titel": "eBay.nl Listing Tool for Second-Hand Sellers",
            "meta": "List second-hand items on ebay.nl from the same inventory as Marktplaats and Vinted, through eBay's official link. With shipping, limits and what to arrange.",
            "h1": "Put your items on eBay from the inventory you already have",
            "lede": "On eBay you find collectors and buyers who search for one exact item. Omnivaleur places on ebay.nl through eBay's official link, so your browser does not have to be open.",
            "blokken": [("An official connection", "You connect your eBay account once and give permission at eBay itself. After that, listings, price changes and sales run through that link."), ("Know whether your account is ready", "eBay checks your identity and bank account before you can sell. After connecting, Omnivaleur asks eBay directly whether you are ready, and shows what is still missing and what your selling limit is."), ("Shipping set once", "You enter your shipping cost, handling time and return period one time. They apply to all your eBay listings. Without shipping cost we do not place anything, because buyers could then only collect.")],
            "nodig": ["An eBay account that is fully registered as a seller", "Your shipping cost, handling time and return period", "Your postcode"],
            "let_op": ["Listings are placed on ebay.nl, in Dutch.", "New eBay accounts can offer only a limited number of items at first. eBay raises that when you sell.", "Existing eBay listings cannot be imported."],
            "faq": [("Does my computer have to stay on for eBay?", "No. eBay runs through the official link. Only Marktplaats, 2dehands, Vinted and Facebook need Chrome."), ("Is my fixed closing text added on eBay?", "No. eBay does not allow phone numbers or links to your own shop, so that text stays out."), ("What if eBay needs a category I do not have?", "You see that on screen and choose the eBay category with the item.")],
        },
        "nl": {
            "titel": "Verkopen op eBay.nl vanuit één voorraad",
            "meta": "Zet tweedehands artikelen op ebay.nl vanuit dezelfde voorraad als Marktplaats en Vinted, via de officiële koppeling. Met verzending en verkooplimiet.",
            "h1": "Zet je artikelen op eBay vanuit de voorraad die je al hebt",
            "lede": "Op eBay vind je verzamelaars en kopers die precies dat ene artikel zoeken. Omnivaleur plaatst op ebay.nl via de officiële koppeling, dus je browser hoeft niet open te staan.",
            "blokken": [("Een officiële koppeling", "Je koppelt je eBay-account één keer en geeft toestemming bij eBay zelf. Daarna lopen advertenties, prijswijzigingen en verkopen via die koppeling."), ("Weet of je account klaar is", "eBay controleert je identiteit en bankrekening voordat je mag verkopen. Na het koppelen vraagt Omnivaleur rechtstreeks aan eBay of je klaar bent, en laat zien wat er nog mist en wat je verkooplimiet is."), ("Verzending één keer instellen", "Je vult je verzendkosten, verwerkingstijd en retourtermijn één keer in. Ze gelden voor al je eBay-advertenties. Zonder verzendkosten plaatsen we niets, want dan kunnen kopers alleen ophalen.")],
            "nodig": ["Een eBay-account dat helemaal als verkoper is aangemeld", "Je verzendkosten, verwerkingstijd en retourtermijn", "Je postcode"],
            "let_op": ["Advertenties komen op ebay.nl, in het Nederlands.", "Nieuwe eBay-accounts mogen eerst maar een beperkt aantal artikelen aanbieden. eBay verhoogt dat als je verkoopt.", "Bestaande eBay-advertenties kun je niet importeren."],
            "faq": [("Moet mijn computer aanstaan voor eBay?", "Nee. eBay loopt via de officiële koppeling. Alleen Marktplaats, 2dehands, Vinted en Facebook hebben Chrome nodig."), ("Komt mijn vaste slottekst ook op eBay?", "Nee. eBay staat geen telefoonnummers of links naar je eigen winkel toe, dus die tekst gaat niet mee."), ("Wat als eBay een categorie vraagt die ik niet heb?", "Dan zie je dat op het scherm en kies je de eBay-categorie bij het artikel.")],
        },
        "lees": [("/crosslisting/marktplaats-to-ebay-crosslisting-2026", "From Marktplaats to eBay"), ("/reseller-tools/ebay-shipping-settings-for-resellers-in-europe", "eBay shipping settings"), ("/reseller-tools/how-to-sell-faster-on-ebay", "Selling faster on eBay")],
        "lees_nl": [("/nl/crosslisten/marktplaats-naar-ebay-crosslisting-2026", "Van Marktplaats naar eBay"), ("/nl/reseller-tools/ebay-verzendopties-instellen-voor-verkopers", "Verzendopties op eBay instellen"), ("/nl/reseller-tools/sneller-verkopen-op-ebay-tips", "Sneller verkopen op eBay")],
        "functies": ["crosslisten", "prijzen", "verkocht", "vertalen"],
    },
    "shopify": {
        "en": {
            "titel": "Connect Shopify to Marktplaats, Vinted and eBay",
            "meta": "Offer your Shopify products on Marktplaats, 2dehands, Vinted and eBay. New products come in every hour and your Shopify stock stays in charge.",
            "h1": "Your Shopify products on the marketplaces, with one stock",
            "lede": "You already have the photos, the texts and the prices. Omnivaleur brings them in from Shopify and offers them where buyers are already looking.",
            "blokken": [("Every hour the new products", "Omnivaleur looks in your store every hour and adds products that are active and in stock. If something looks like an item you already have, it waits until you decide."), ("Shopify stock is in charge", "Do you have several of the same product? Then the adverts stay up as long as there is stock. A sale on Marktplaats takes one off in Shopify. At zero the item comes off the other channels."), ("It works the other way around too", "Items you add in Omnivaleur can be placed in your Shopify store as a product, with an English title and description.")],
            "nodig": ["Your store address that ends in .myshopify.com", "Access to the settings of your own Shopify admin", "A few minutes: the screen guides you through three steps"],
            "let_op": ["A product with several sizes or colours comes in as one item with the price of the first variant.", "If a variant sells elsewhere, you adjust the stock of that variant yourself.", "Drafts and sold-out products are skipped."],
            "faq": [("Does Omnivaleur change my product texts?", "No. The texts of products that come from your store stay as they are."), ("Can I keep track of my store's stock myself?", "Yes. There is a switch in Preferences, and then we leave your store alone."), ("Is there an app in the Shopify App Store?", "You connect through a small app that you create in your own Shopify admin. The screen shows you exactly what to do.")],
        },
        "nl": {
            "titel": "Shopify koppelen aan Marktplaats, Vinted en eBay",
            "meta": "Bied je Shopify-producten aan op Marktplaats, 2dehands, Vinted en eBay. Nieuwe producten komen elk uur binnen en je Shopify-voorraad blijft de baas.",
            "h1": "Je Shopify-producten op de marktplaatsen, met één voorraad",
            "lede": "De foto's, teksten en prijzen heb je al. Omnivaleur haalt ze uit Shopify en biedt ze aan waar kopers al aan het zoeken zijn.",
            "blokken": [("Elk uur de nieuwe producten", "Omnivaleur kijkt elk uur in je winkel en voegt producten toe die actief en op voorraad zijn. Lijkt iets op een artikel dat je al hebt, dan wacht het tot jij kiest."), ("De voorraad in Shopify is de baas", "Heb je er meerdere van? Dan blijven de advertenties staan zolang er voorraad is. Een verkoop op Marktplaats haalt er één af in Shopify. Bij nul gaat het artikel van de andere kanalen."), ("Andersom werkt het ook", "Artikelen die je in Omnivaleur toevoegt, kun je als product in je Shopify-winkel zetten, met een Engelse titel en omschrijving.")],
            "nodig": ["Je winkeladres dat eindigt op .myshopify.com", "Toegang tot de instellingen van je eigen Shopify-beheer", "Een paar minuten: het scherm loodst je door drie stappen"],
            "let_op": ["Een product met meerdere maten of kleuren komt binnen als één artikel, met de prijs van de eerste variant.", "Verkoop je een variant ergens anders, dan pas je de voorraad van die variant zelf aan.", "Concepten en uitverkochte producten worden overgeslagen."],
            "faq": [("Verandert Omnivaleur mijn productteksten?", "Nee. De teksten van producten die uit je winkel komen blijven zoals ze zijn."), ("Kan ik de voorraad van mijn winkel zelf bijhouden?", "Ja. Daar is een schakelaar voor bij Voorkeuren, en dan laten we je winkel met rust."), ("Staat er een app in de Shopify App Store?", "Je koppelt via een kleine app die je in je eigen Shopify-beheer aanmaakt. Het scherm laat precies zien wat je doet.")],
        },
        "lees": [("/crosslisting/shopify-to-vinted-crosslisting", "From Shopify to Vinted"), ("/crosslisting/cross-list-from-shopify-to-2dehands", "From Shopify to 2dehands"), ("/crosslisting/marktplaats-to-shopify-crosslisting", "From Marktplaats to Shopify")],
        "lees_nl": [("/nl/crosslisten/shopify-naar-marktplaats", "Van Shopify naar Marktplaats"), ("/nl/crosslisten/shopify-naar-2dehands-crosslisten", "Van Shopify naar 2dehands"), ("/nl/crosslisten/shopify-to-vinted-crosslisting", "Van Shopify naar Vinted")],
        "functies": ["webshop", "verkocht", "importeren", "bulk"],
    },
    "woocommerce": {
        "en": {
            "titel": "Connect WooCommerce to Marktplaats and Vinted",
            "meta": "Link your WooCommerce shop to Marktplaats, 2dehands, Vinted and eBay with one click. A sale updates the stock on both sides, and products are never deleted.",
            "h1": "Your WooCommerce shop linked to Marktplaats, Vinted and eBay",
            "lede": "Do you sell from your own WordPress shop? Then your products can be on the marketplaces today, and your stock stays right on both sides.",
            "blokken": [("Connected with one click", "Enter the address of your shop and press Approve in your own WooCommerce. If a security plugin gets in the way, you paste a key instead."), ("A sale in the shop comes through quickly", "Within about five minutes the item comes off your other channels. If it sells on a marketplace, the product in your shop is set to sold out. The page and the photos stay where they are."), ("Details come along", "Brand, size, condition and gender are taken over if they are attributes in WooCommerce. If the sizes are in the short description, that comes along too.")],
            "nodig": ["A WooCommerce shop with https", "Permission to approve a link in WordPress", "Products that are published and in stock"],
            "let_op": ["Products with variants: stock per size and price per variant you adjust in WooCommerce.", "At some hosts, such as SiteGround, the link runs through your browser. Leave Omnivaleur open in a tab now and then.", "If you change a price in Omnivaleur, a sale price in WooCommerce is dropped."],
            "faq": [("Is a product ever deleted from my shop?", "No. After a sale elsewhere it is set to sold out."), ("Do I need a plugin?", "No. The link uses what WooCommerce already has."), ("Is the text translated?", "Your shop keeps your own text. On Marktplaats, 2dehands and eBay the advert is in Dutch.")],
        },
        "nl": {
            "titel": "WooCommerce koppelen aan Marktplaats en Vinted",
            "meta": "Koppel je WooCommerce-winkel met één klik aan Marktplaats, 2dehands, Vinted en eBay. Een verkoop werkt de voorraad aan beide kanten bij.",
            "h1": "Je WooCommerce-winkel gekoppeld aan Marktplaats, Vinted en eBay",
            "lede": "Verkoop je vanuit je eigen WordPress-winkel? Dan kunnen je producten vandaag nog op de marktplaatsen staan, en klopt je voorraad aan beide kanten.",
            "blokken": [("Gekoppeld met één klik", "Vul het adres van je winkel in en klik op Approve in je eigen WooCommerce. Zit een beveiligingsplugin in de weg, dan plak je een sleutel."), ("Een verkoop in de winkel komt snel door", "Binnen ongeveer vijf minuten gaat het artikel van je andere kanalen af. Verkoop je het op een marktplaats, dan gaat het product in je winkel op uitverkocht. De pagina en de foto's blijven staan."), ("Kenmerken komen mee", "Merk, maat, staat en geslacht worden overgenomen als ze in WooCommerce als eigenschap staan. Staan de maten in de korte beschrijving, dan komt die ook mee.")],
            "nodig": ["Een WooCommerce-winkel met https", "Rechten om in WordPress een koppeling goed te keuren", "Producten die gepubliceerd en op voorraad zijn"],
            "let_op": ["Producten met varianten: de voorraad per maat en de prijs per variant wijzig je in WooCommerce.", "Bij sommige hosts, zoals SiteGround, loopt de koppeling via je browser. Laat Omnivaleur af en toe openstaan in een tabblad.", "Wijzig je een prijs in Omnivaleur, dan vervalt een actieprijs in WooCommerce."],
            "faq": [("Wordt er ooit een product uit mijn winkel verwijderd?", "Nee. Na een verkoop ergens anders gaat het op uitverkocht."), ("Heb ik een plugin nodig?", "Nee. De koppeling gebruikt wat WooCommerce al heeft."), ("Wordt de tekst vertaald?", "Je winkel houdt je eigen tekst. Op Marktplaats, 2dehands en eBay staat de advertentie in het Nederlands.")],
        },
        "lees": [("/crosslisting/woocommerce-to-marktplaats-crosslisting", "From WooCommerce to Marktplaats"), ("/reseller-tools/how-to-crosslist-from-woocommerce-to-vinted-and-2dehands-automatically", "From WooCommerce to Vinted and 2dehands")],
        "lees_nl": [("/nl/crosslisten/woocommerce-naar-marktplaats-koppelen", "WooCommerce koppelen aan Marktplaats"), ("/nl/crosslisten/woocommerce-naar-vinted", "Van WooCommerce naar Vinted"), ("/nl/crosslisten/woocommerce-naar-2dehands", "Van WooCommerce naar 2dehands")],
        "functies": ["webshop", "verkocht", "importeren", "prijzen"],
    },
    "facebook": {
        "en": {
            "titel": "Facebook Marketplace Cross-Listing (Beta)",
            "meta": "Place items on Facebook Marketplace from your Omnivaleur inventory. It is a beta: what works, what you still do yourself and which risk to weigh up first.",
            "h1": "Facebook Marketplace from your own inventory, as a beta",
            "lede": "Facebook Marketplace is strong for local collection: furniture, appliances and anything heavy. You can place there with Omnivaleur, but read first what a beta means here.",
            "blokken": [("What it does", "The extension opens the Facebook form in your own Chrome and fills in the title, price, text and photos. If Facebook asks for something extra, you finish it yourself."), ("What we do not promise", "Facebook changes its form often and decides for itself what it accepts. It may not work the first time, and removing an advert after a sale does not always succeed. Check your own advert list after placing."), ("Weigh up the risk", "Facebook does not officially allow automated placing and can restrict an account. Use it deliberately. You also see this in the app before you switch it on.")],
            "nodig": ["A Facebook account with access to Marketplace", "Chrome with the free Omnivaleur extension", "A few minutes to check the result yourself"],
            "let_op": ["Facebook adverts cannot be imported.", "There is no separate price for Facebook. It uses your base price, and you change it there by hand.", "A new advert is often under review first and is not visible straight away."],
            "faq": [("Why is it still a beta?", "Because we cannot guarantee that it works every time. We only call something finished when it is."), ("Does it cost extra?", "No, it is included in every plan."), ("Does it also post in Facebook groups?", "No, only on Marketplace.")],
        },
        "nl": {
            "titel": "Facebook Marketplace crosslisten (bèta)",
            "meta": "Zet artikelen op Facebook Marketplace vanuit je voorraad in Omnivaleur. Het is een bèta: wat werkt, wat je zelf nog doet en welk risico je afweegt.",
            "h1": "Facebook Marketplace vanuit je eigen voorraad, als bèta",
            "lede": "Facebook Marketplace is sterk voor ophalen in de buurt: meubels, witgoed en alles wat zwaar is. Je kunt er plaatsen met Omnivaleur, maar lees eerst wat bèta hier betekent.",
            "blokken": [("Wat het doet", "De extensie opent het formulier van Facebook in je eigen Chrome en vult titel, prijs, tekst en foto's in. Vraagt Facebook iets extra's, dan maak je het zelf af."), ("Wat we niet beloven", "Facebook wijzigt zijn formulier vaak en bepaalt zelf wat het accepteert. Het kan zijn dat het niet in één keer lukt, en weghalen na een verkoop gaat niet altijd goed. Kijk na het plaatsen in je eigen lijst met advertenties."), ("Weeg het risico af", "Facebook staat automatisch plaatsen officieel niet toe en kan een account beperken. Gebruik het bewust. In de app lees je dit ook voordat je het aanzet.")],
            "nodig": ["Een Facebook-account met toegang tot Marketplace", "Chrome met de gratis Omnivaleur-extensie", "Een paar minuten om het resultaat zelf te bekijken"],
            "let_op": ["Advertenties van Facebook kun je niet importeren.", "Er is geen aparte prijs voor Facebook. Het gebruikt je basisprijs en wijzigen doe je daar met de hand.", "Een nieuwe advertentie staat vaak eerst in beoordeling en is niet meteen zichtbaar."],
            "faq": [("Waarom is het nog een bèta?", "Omdat we niet kunnen garanderen dat het elke keer lukt. We noemen iets pas af als het dat is."), ("Kost het extra?", "Nee, het zit in elk abonnement."), ("Plaatst het ook in Facebook-groepen?", "Nee, alleen op Marketplace.")],
        },
        "lees": [("/reseller-tools/vintage-furniture-reselling-automation", "Selling vintage furniture"), ("/reseller-tools/how-to-price-second-hand-items", "How to price second-hand items")],
        "lees_nl": [("/nl/reseller-tools/vintage-furniture-reselling-automation", "Vintage meubels verkopen"), ("/nl/reseller-tools/tweedehands-artikelen-prijzen-strategie", "Tweedehands artikelen prijzen")],
        "functies": ["crosslisten", "voorraad", "bulk", "rubrieken"],
    },
}
KANAAL_SLUG = {k: ("facebook-marketplace" if k == "facebook" else k) for k in KANAALPAGINAS}

# De live kanalen in het overzicht: korte tekst en waar ze actief zijn (en, nl).
KANAAL_KORT = {
    "marktplaats": (("The largest second-hand marketplace in the Netherlands, for almost everything.", "De grootste tweedehands marktplaats van Nederland, voor bijna alles."), ("Netherlands", "Nederland")),
    "2dehands": (("The Belgian counterpart of Marktplaats, in Dutch and French.", "De Belgische tegenhanger van Marktplaats, in het Nederlands en Frans."), ("Belgium", "België")),
    "vinted": (("Clothing, shoes, bags and home items, sold between buyers all over Europe.", "Kleding, schoenen, tassen en wonen, met kopers uit heel Europa."), ("Most EU countries", "De meeste EU-landen")),
    "ebay": (("Collectors, electronics and one-off items. We place on ebay.nl.", "Verzamelaars, elektronica en unieke stukken. Wij plaatsen op ebay.nl."), ("ebay.nl", "ebay.nl")),
    "shopify": (("Your own Shopify store, linked to your marketplaces.", "Je eigen Shopify-winkel, gekoppeld aan je marktplaatsen."), ("Any country", "Elk land")),
    "woocommerce": (("Your own WordPress shop, linked with one click.", "Je eigen WordPress-winkel, gekoppeld met één klik."), ("Any country", "Elk land")),
    "facebook": (("Local collection of furniture and anything heavy. In beta.", "Ophalen in de buurt: meubels en alles wat zwaar is. In bèta."), ("Netherlands, Belgium and beyond", "Nederland, België en daarbuiten")),
}

LANDEN = {"AT": ("Austria", "Oostenrijk"), "BG": ("Bulgaria", "Bulgarije"), "CH": ("Switzerland", "Zwitserland"), "CZ": ("Czechia", "Tsjechië"),
          "DE": ("Germany", "Duitsland"), "DK": ("Denmark", "Denemarken"), "EE": ("Estonia", "Estland"), "ES": ("Spain", "Spanje"), "FI": ("Finland", "Finland"),
          "FR": ("France", "Frankrijk"), "GR": ("Greece", "Griekenland"), "HR": ("Croatia", "Kroatië"), "HU": ("Hungary", "Hongarije"),
          "IE": ("Ireland", "Ierland"), "IT": ("Italy", "Italië"), "LT": ("Lithuania", "Litouwen"), "LV": ("Latvia", "Letland"),
          "NL": ("Netherlands", "Nederland"), "NO": ("Norway", "Noorwegen"), "PL": ("Poland", "Polen"), "PT": ("Portugal", "Portugal"),
          "RO": ("Romania", "Roemenië"), "SE": ("Sweden", "Zweden"), "SI": ("Slovenia", "Slovenië"), "SK": ("Slovakia", "Slowakije"),
          "UK": ("United Kingdom", "Verenigd Koninkrijk"), "INT": ("International", "Internationaal")}
SOORTEN = {"algemeen": ("Everything", "Van alles"), "mode": ("Fashion", "Mode"), "wonen": ("Design and home", "Design en wonen"),
           "verzamelen": ("Collectibles", "Verzamelen"), "media": ("Books and music", "Boeken en muziek"), "webshop": ("Webshop system", "Webshopsysteem")}

# (sleutel, naam, landen, soort, status)
STEMLIJST = [
    ("etsy", "Etsy", ["INT"], "wonen", "gepland"), ("kleinanzeigen", "Kleinanzeigen", ["DE"], "algemeen", "gepland"),
    ("wallapop", "Wallapop", ["ES", "IT", "PT"], "algemeen", "gepland"),
    ("leboncoin", "Leboncoin", ["FR"], "algemeen", ""), ("depop", "Depop", ["INT"], "mode", ""),
    ("vestiaire", "Vestiaire Collective", ["INT"], "mode", ""), ("grailed", "Grailed", ["INT"], "mode", ""),
    ("whoppah", "Whoppah", ["NL", "DE", "FR"], "wonen", ""), ("selency", "Selency", ["FR"], "wonen", ""),
    ("pamono", "Pamono", ["INT"], "wonen", ""), ("1stdibs", "1stDibs", ["INT"], "wonen", ""), ("vinterior", "Vinterior", ["UK"], "wonen", ""),
    ("catawiki", "Catawiki", ["INT"], "verzamelen", ""), ("todocoleccion", "Todocolección", ["ES"], "verzamelen", ""),
    ("cardmarket", "Cardmarket", ["INT"], "verzamelen", ""), ("bricklink", "BrickLink", ["INT"], "verzamelen", ""),
    ("chrono24", "Chrono24", ["INT"], "verzamelen", ""), ("discogs", "Discogs", ["INT"], "media", ""), ("reverb", "Reverb", ["INT"], "media", ""),
    ("boekwinkeltjes", "Boekwinkeltjes", ["NL"], "media", ""), ("booklooker", "Booklooker", ["DE"], "media", ""), ("zvab", "ZVAB", ["DE"], "media", ""),
    ("subito", "Subito", ["IT"], "algemeen", ""), ("milanuncios", "Milanuncios", ["ES"], "algemeen", ""),
    ("willhaben", "willhaben", ["AT"], "algemeen", ""), ("ricardo", "Ricardo", ["CH"], "algemeen", ""), ("tutti", "tutti.ch", ["CH"], "algemeen", ""),
    ("markt-de", "markt.de", ["DE"], "algemeen", ""), ("hood", "Hood.de", ["DE"], "algemeen", ""),
    ("olx-pl", "OLX Poland", ["PL"], "algemeen", ""), ("allegro-lokalnie", "Allegro Lokalnie", ["PL"], "algemeen", ""),
    ("olx-pt", "OLX Portugal", ["PT"], "algemeen", ""), ("olx-ro", "OLX Romania", ["RO"], "algemeen", ""), ("olx-bg", "OLX Bulgaria", ["BG"], "algemeen", ""),
    ("blocket", "Blocket", ["SE"], "algemeen", ""), ("tradera", "Tradera", ["SE"], "algemeen", ""), ("dba", "DBA", ["DK"], "algemeen", ""),
    ("finn", "FINN", ["NO"], "algemeen", ""), ("tori", "Tori", ["FI"], "algemeen", ""), ("tise", "Tise", ["NO"], "mode", ""),
    ("gumtree", "Gumtree", ["UK"], "algemeen", ""), ("adverts-ie", "Adverts.ie", ["IE"], "algemeen", ""),
    ("bazos-cz", "Bazoš Czechia", ["CZ"], "algemeen", ""), ("bazos-sk", "Bazoš Slovakia", ["SK"], "algemeen", ""),
    ("jofogas", "Jófogás", ["HU"], "algemeen", ""), ("njuskalo", "Njuškalo", ["HR"], "algemeen", ""), ("bolha", "Bolha", ["SI"], "algemeen", ""),
    ("skelbiu", "Skelbiu", ["LT"], "algemeen", ""), ("ss-lv", "SS.lv", ["LV"], "algemeen", ""), ("osta", "Osta.ee", ["EE"], "algemeen", ""),
    ("vendora", "Vendora", ["GR"], "algemeen", ""), ("shpock", "Shpock", ["UK", "DE", "AT"], "algemeen", ""),
    ("jouwweb", "JouwWeb", ["NL"], "webshop", ""), ("wix", "Wix", ["INT"], "webshop", ""), ("magento", "Magento", ["INT"], "webshop", ""),
    ("prestashop", "PrestaShop", ["INT"], "webshop", ""), ("lightspeed", "Lightspeed", ["INT"], "webshop", ""), ("squarespace", "Squarespace", ["INT"], "webshop", ""),
]
STEM_NAAM = {s[0]: s[1] for s in STEMLIJST}


def kanaal_pad(kanaal: str, taal: str) -> str:
    return f"{'/nl' if taal == 'nl' else ''}/marketplaces/{KANAAL_SLUG[kanaal]}"


def sitemap_paden() -> list[tuple[str, str, str]]:
    uit = [("/features", "monthly", "0.9"), ("/nl/functies", "monthly", "0.9")]
    for taal in ("en", "nl"):
        uit += [(functie_pad(f, taal), "monthly", "0.8") for f in FUNCTIES]
        uit += [(kanaal_pad(k, taal), "monthly", "0.8") for k in KANALEN]
    return uit
