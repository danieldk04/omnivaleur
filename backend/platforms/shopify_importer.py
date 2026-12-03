"""
Shopify Admin API — reads and writes products on a Shopify store.
Uses client credentials (Client ID + Secret) with 24h token caching.
"""
from __future__ import annotations
import logging
import re
import time
import httpx
from backend.config import settings

logger = logging.getLogger(__name__)

_token_cache: dict = {"token": None, "expires_at": 0}


async def _get_token() -> str:
    now = time.time()
    if _token_cache["token"] and now < _token_cache["expires_at"] - 300:
        return _token_cache["token"]

    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"https://{settings.shopify_store}/admin/oauth/access_token",
            json={
                "client_id": settings.shopify_client_id,
                "client_secret": settings.shopify_client_secret,
                "grant_type": "client_credentials",
            },
        )
        resp.raise_for_status()
        data = resp.json()

    token = data["access_token"]
    expires_in = data.get("expires_in", 86400)
    _token_cache["token"] = token
    _token_cache["expires_at"] = now + expires_in
    logger.info("Shopify token refreshed, expires in %ds", expires_in)
    return token


async def list_products(limit: int = 50, page_info: str | None = None) -> dict:
    token = await _get_token()
    params: dict = {"limit": limit, "status": "active"}
    if page_info:
        params["page_info"] = page_info

    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"https://{settings.shopify_store}/admin/api/2024-10/products.json",
            params=params,
            headers={"X-Shopify-Access-Token": token},
        )
        resp.raise_for_status()

    products = resp.json().get("products", [])
    next_page = None
    link_header = resp.headers.get("link", "")
    if 'rel="next"' in link_header:
        for part in link_header.split(","):
            if 'rel="next"' in part:
                url_part = part.split(";")[0].strip().strip("<>")
                for q in url_part.split("&"):
                    if q.startswith("page_info="):
                        next_page = q.split("=", 1)[1]

    return {"products": [_convert(p) for p in products], "next_page": next_page}


async def get_product(product_id: str) -> dict:
    token = await _get_token()
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"https://{settings.shopify_store}/admin/api/2024-10/products/{product_id}.json",
            headers={"X-Shopify-Access-Token": token},
        )
        resp.raise_for_status()
    return _convert(resp.json()["product"])


# Category words that describe a garment group ("jassen", "truien") rather than
# an audience segment — audience words would swamp the token-overlap match (every
# women's item would "match" every other women's collection) so they're excluded.
_STOPWORDS = {
    "heren", "dames", "kinderen", "unisex", "the", "a", "an", "for", "and", "of",
    "men", "mens", "women", "womens", "kids", "sport", "casual",
}


# Our category slugs are internal, Dutch and audience-prefixed ("heren truien").
# A Shopify storefront is a customer-facing English shop, so publishing "Truien"
# as the product_type leaks the internal taxonomy. Map the garment word of every
# slug in the app's category list to a normal English product type.
_NL_EN_TYPE = {
    "jeans": "Jeans", "broeken": "Trousers", "chinos": "Chinos", "shorts": "Shorts",
    "rokken": "Skirt", "jurken": "Dress", "blouses": "Blouse", "tops": "Top",
    "t-shirts": "T-shirt", "polo's": "Polo Shirt", "overhemden": "Shirt",
    "truien": "Sweater", "hoodies": "Hoodie", "jassen": "Jacket", "pakken": "Suit",
    "sportbroeken": "Sports Shorts", "sportleggings": "Leggings",
    "zwemkleding": "Swimwear", "ondergoed": "Underwear", "bh": "Sports Bra",
    "sneakers": "Sneakers", "schoenen": "Shoes", "hakken": "Heels",
    "laarzen": "Boots", "sandalen": "Sandals", "accessoires": "Accessories",
    "sportjassen": "Sports Jacket", "trainingspakken": "Tracksuit",
    "hardloopkleding": "Running Wear", "wielrenkleding": "Cycling Wear",
    "voetbalkleding": "Football Kit", "yogakleding": "Yoga Wear",
    "gymkleding": "Gym Wear", "skikleding": "Ski Wear",
    "zwembroeken": "Swim Shorts",
    "sportkleding": "Sportswear", "babykleding": "Baby Clothing",
    "peuterkleding": "Toddler Clothing", "kleding": "Clothing",
    "jongens": "Boys Clothing", "meisjes": "Girls Clothing",
}

# The "sieraden ..." leaves (jewellery, watches, bags — see the frontend
# CATEGORIES.sieraden group and the extension's MP_CATEGORIES). Keyed on the part
# after the "sieraden " prefix.
_SIERADEN_EN_TYPE = {
    "horloges dames": "Watch", "horloges heren": "Watch",
    "horloges kinderen": "Watch", "horloges antiek": "Watch",
    "smartwatch": "Smartwatch", "sporthorloge": "Sports Watch",
    "activity tracker": "Activity Tracker",
    "kettingen": "Necklace", "kettinghangers": "Pendant",
    "armbanden": "Bracelet", "ringen": "Ring", "oorbellen": "Earrings",
    "bedels": "Charm", "broches": "Brooch", "enkelbandjes": "Anklet",
    "kindersieraden": "Jewellery", "antiek": "Jewellery",
    "damestassen": "Handbag", "schoudertassen": "Shoulder Bag",
    "rugtassen": "Backpack", "reistassen": "Travel Bag",
    "sporttassen": "Sports Bag", "koffers": "Suitcase",
    "portemonnees": "Wallet",
    "zonnebril dames": "Sunglasses", "zonnebril heren": "Sunglasses",
}

# Words that appear in our English titles but are never the garment itself —
# every title ends in "- <size> - <condition>", and colours/conditions sit right
# next to the noun, so without these the "last meaningful word" of
# "Brown Profuomo Turtleneck - Men XL - Very Good" comes out as "Good".
_TITLE_NOISE = {
    "very", "good", "great", "excellent", "perfect", "fair", "poor", "new",
    "used", "vintage", "condition", "size", "black", "white", "brown", "blue",
    "green", "grey", "gray", "beige", "navy", "cream", "pink", "purple", "red",
    "yellow", "orange", "wool", "cotton", "leather", "denim", "silk", "linen",
}


_NIEUWE_TAK_EN_TYPE = {
    "wonen servies": "Tableware",
    "wonen bestek": "Cutlery",
    "wonen keukenbenodigdheden": "Kitchenware",
    "wonen potten en pannen": "Cookware",
    "wonen tupperware": "Food Storage",
    "wonen blikken": "Tin",
    "wonen spaarpotten": "Money Box",
    "wonen retro": "Retro",
    "wonen wandlampen": "Wall Light",
    "wonen kinderkamer decoratie": "Nursery Decor",
    "hobby borduren": "Embroidery Kit",
    "hobby breien en haken": "Knitting Kit",
    "boeken gezondheid en voeding": "Book",
    "boeken kookboeken": "Cookbook",
    "boeken geschiedenis regio": "Book",
    "boeken geschiedenis vaderland": "Book",
    "boeken geschiedenis wereld": "Book",
    "boeken historische romans": "Book",
    "boeken oorlog en militair": "Book",
    "boeken politiek en maatschappij": "Book",
    "boeken baby s en peuters": "Children's Book",
    "boeken kleuters": "Children's Book",
    "boeken jeugd onder 10 jaar": "Children's Book",
    "boeken jeugd 10 tot 12 jaar": "Children's Book",
    "boeken jeugd 13 jaar en ouder": "Young Adult Book",
    "boeken film tv en media": "Book",
    "boeken architectuur": "Book",
    "boeken beeldend": "Art Book",
    "boeken dans en theater": "Book",
    "boeken fotografie en design": "Book",
    "boeken muziek": "Book",
    "boeken avontuur en actie": "Book",
    "boeken chicklit": "Book",
    "boeken detectives": "Book",
    "boeken literatuur": "Book",
    "boeken romans": "Book",
    "boeken fantasy": "Book",
    "boeken science fiction": "Book",
    "boeken sprookjes en fabels": "Book",
    "boeken thrillers": "Book",
    "boeken advies hulp en training": "Book",
    "boeken economie en marketing": "Book",
    "boeken encyclopedieen": "Book",
    "boeken esoterie en spiritualiteit": "Book",
    "boeken filosofie": "Book",
    "boeken godsdienst en theologie": "Book",
    "boeken informatica en computer": "Book",
    "boeken psychologie": "Book",
    "boeken schoolboeken": "Textbook",
    "boeken studie en cursus": "Textbook",
    "boeken techniek": "Book",
    "boeken wetenschap": "Book",
    "boeken zwangerschap en opvoeding": "Book",
    "boeken auto s boeken": "Book",
    "boeken auto s folders": "Brochure",
    "boeken auto s handleidingen": "Manual",
    "boeken dieren en huisdieren": "Book",
    "boeken hobby en vrije tijd": "Book",
    "boeken mode": "Book",
    "boeken motoren": "Book",
    "boeken motoren handleidingen": "Manual",
    "boeken natuur": "Book",
    "boeken sportboeken": "Book",
    "boeken vervoer en transport": "Book",
    "boeken wonen en tuinieren": "Book",
    "boeken stripboeken": "Comic Book",
    "boeken comics": "Comic Book",
    "boeken reisgidsen": "Travel Guide",
    "boeken reisverhalen": "Book",
    "boeken streekboeken en streekromans": "Book",
    "boeken taal duits": "Book",
    "boeken taal engels": "Book",
    "boeken taal frans": "Book",
    "boeken taal spaans": "Book",
    "boeken taal overige talen": "Book",
    "boeken woordenboeken": "Dictionary",
    "boeken antieke boeken en bijbels": "Antique Book",
    "boeken atlassen en landkaarten": "Atlas",
    "boeken biografieen": "Book",
    "boeken boekenweekgeschenken": "Book",
    "boeken catalogussen en folders": "Catalogue",
    "boeken e-books": "E-book",
    "boeken essays en columns": "Book",
    "boeken gedichten en poezie": "Book",
    "boeken humor": "Book",
    "boeken luisterboeken": "Audiobook",
    "boeken partijen": "Book",
    "boeken prentenboeken en plaatjesalbums": "Children's Book",
    "boeken tijdschriften en kranten": "Magazine",
    "boeken overige boeken": "Book",
    "speelgoed actiefiguren": "Action Figure",
    "speelgoed babyspeelgoed": "Baby Toy",
    "speelgoed badspeelgoed": "Bath Toy",
    "speelgoed bouwstenen": "Building Toy",
    "speelgoed duplo en lego": "LEGO",
    "speelgoed educatief en creatief": "Educational Toy",
    "speelgoed fisher-price": "Baby Toy",
    "speelgoed hobbelfiguren": "Rocking Toy",
    "speelgoed houten speelgoed": "Wooden Toy",
    "speelgoed kinderpuzzels": "Puzzle",
    "speelgoed knuffels en pluche": "Soft Toy",
    "speelgoed my little pony": "Toy Figure",
    "speelgoed playmobil": "Playmobil",
    "speelgoed poppen": "Doll",
    "speelgoed poppenhuizen": "Dollhouse",
    "speelgoed racebanen": "Racing Track",
    "speelgoed speelgoedvoertuigen": "Toy Vehicle",
    "speelgoed speelhuisjes": "Playhouse",
    "speelgoed speelkeukens": "Play Kitchen",
    "speelgoed speelkleden": "Play Mat",
    "speelgoed speeltafels": "Activity Table",
    "speelgoed speeltenten": "Play Tent",
    "speelgoed thomas de trein": "Toy Train",
    "speelgoed voetbaltafels": "Table Football",
    "speelgoed vtech": "Electronic Toy",
    "speelgoed overig binnenspeelgoed": "Toy",
    "speelgoed accuvoertuigen": "Ride-on Toy",
    "speelgoed actiespeelgoed": "Outdoor Toy",
    "speelgoed los buitenspeelgoed": "Outdoor Toy",
    "speelgoed opblaasfiguren": "Inflatable",
    "speelgoed rolschaatsen": "Roller Skates",
    "speelgoed skelters": "Go-kart",
    "speelgoed sleeen": "Sledge",
    "speelgoed speeltoestellen": "Play Equipment",
    "speelgoed springkussens": "Bouncy Castle",
    "speelgoed steps": "Scooter",
    "speelgoed trampolines": "Trampoline",
    "speelgoed voertuigen en loopfietsen": "Balance Bike",
    "speelgoed zandbakken": "Sandpit",
    "speelgoed zwembaden": "Pool",
    "speelgoed denksport en puzzels": "Puzzle",
    "speelgoed bordspellen": "Board Game",
    "speelgoed kaartspellen": "Card Game",
    "speelgoed overige gezelschapsspellen": "Board Game",
    "speelgoed wargaming": "Tabletop Game",
    "speelgoed magic the gathering": "Trading Cards",
    "speelgoed pokemon": "Trading Cards",
    "speelgoed yu-gi-oh": "Trading Cards",
    "speelgoed overige verzamelkaartspellen": "Trading Cards",
    "speelgoed modelbouw auto s en voertuigen": "Model Kit",
    "speelgoed modelbouw boten en schepen": "Model Kit",
    "speelgoed modelbouw figuren en diorama s": "Model Kit",
    "speelgoed modelbouw vliegtuigen en helikopters": "Model Kit",
    "speelgoed modelbouw overige": "Model Kit",
    "speelgoed radiografisch auto s": "RC Car",
    "speelgoed radiografisch helikopters en quadcopters": "RC Helicopter",
    "speelgoed radiografisch vliegtuigen": "RC Plane",
    "speelgoed radiografisch overige": "RC Model",
    "speelgoed modelauto s schaal 1 5 tot 1 12": "Model Car",
    "speelgoed modelauto s schaal 1 18": "Model Car",
    "speelgoed modelauto s schaal 1 24": "Model Car",
    "speelgoed modelauto s schaal 1 32": "Model Car",
    "speelgoed modelauto s schaal 1 43": "Model Car",
    "speelgoed modelauto s schaal 1 50": "Model Car",
    "speelgoed modelauto s schaal 1 87": "Model Car",
    "speelgoed modelauto s overige schalen": "Model Car",
    "speelgoed modeltreinen h0": "Model Train",
    "speelgoed modeltreinen n-spoor": "Model Train",
    "speelgoed modeltreinen overige schalen": "Model Train",
    "fietsen bakfietsen": "Cargo Bike",
    "fietsen crossfietsen en bmx": "BMX Bike",
    "fietsen cruisers en lowriders": "Bicycle",
    "fietsen driewielfietsen": "Tricycle",
    "fietsen eenwielers": "Unicycle",
    "fietsen elektrische fietsen": "E-bike",
    "fietsen ligfietsen": "Bicycle",
    "fietsen mountainbikes en atb": "Mountain Bike",
    "fietsen oldtimers": "Bicycle",
    "fietsen racefietsen": "Road Bike",
    "fietsen tandems": "Tandem",
    "fietsen vouwfietsen": "Folding Bike",
    "fietsen damesfietsen": "Bicycle",
    "fietsen moederfietsen": "Bicycle",
    "fietsen omafietsen": "Bicycle",
    "fietsen sportfietsen dames": "Bicycle",
    "fietsen herenfietsen": "Bicycle",
    "fietsen sportfietsen heren": "Bicycle",
    "fietsen driewielers": "Tricycle",
    "fietsen jongensfietsen": "Kids' Bike",
    "fietsen kinderfietsjes": "Kids' Bike",
    "fietsen meisjesfietsen": "Kids' Bike",
    "fietsen aanhangers en karren": "Bike Trailer",
    "fietsen bagagedragers": "Bike Rack",
    "fietsen buggydragers": "Bike Accessory",
    "fietsen fietsaccu s": "E-bike Battery",
    "fietsen fietsbellen": "Bike Bell",
    "fietsen fietscomputers": "Bike Computer",
    "fietsen fietsendragers": "Bike Carrier",
    "fietsen fietsenrekken": "Bike Stand",
    "fietsen fietsgereedschap": "Bike Tool",
    "fietsen fietshelmen": "Bike Helmet",
    "fietsen fietsmanden": "Bike Basket",
    "fietsen fietsonderdelen": "Bike Part",
    "fietsen fietspompen": "Bike Pump",
    "fietsen fietssloten": "Bike Lock",
    "fietsen fietsstoeltjes": "Child Bike Seat",
    "fietsen fietstassen": "Bike Bag",
    "fietsen fietsverlichting": "Bike Light",
    "fietsen overige fietsaccessoires": "Bike Accessory",
    "fietsen overige fietsen": "Bicycle",
    "witgoed airco s": "Air Conditioner",
    "witgoed luchtbehandelingsapparatuur": "Air Purifier",
    "witgoed stofzuigers": "Vacuum Cleaner",
    "witgoed stoomapparaten": "Steam Cleaner",
    "witgoed strijkijzers en strijkplanken": "Iron",
    "witgoed ventilatoren": "Fan",
    "witgoed was-droogcombinaties": "Washer Dryer",
    "witgoed wasdrogers": "Tumble Dryer",
    "witgoed wasmachines": "Washing Machine",
    "witgoed waterontharders": "Water Softener",
    "witgoed afzuigkappen": "Cooker Hood",
    "witgoed airfryers": "Air Fryer",
    "witgoed blenders": "Blender",
    "witgoed broodbakmachines": "Bread Maker",
    "witgoed broodroosters": "Toaster",
    "witgoed bruiswatermachines": "Soda Maker",
    "witgoed contactgrills": "Grill",
    "witgoed eierkokers": "Egg Cooker",
    "witgoed fonduesets": "Fondue Set",
    "witgoed fornuizen": "Cooker",
    "witgoed frituurpannen": "Deep Fryer",
    "witgoed gourmetstellen": "Raclette Grill",
    "witgoed grillplaten": "Griddle",
    "witgoed ijsmachines": "Ice Cream Maker",
    "witgoed juicers": "Juicer",
    "witgoed keukenmixers": "Mixer",
    "witgoed koelkasten en ijskasten": "Fridge",
    "witgoed koffiezetapparaten": "Coffee Machine",
    "witgoed koffiemachine-accessoires": "Coffee Accessory",
    "witgoed kookplaten": "Hob",
    "witgoed magnetrons": "Microwave",
    "witgoed melkopschuimers": "Milk Frother",
    "witgoed ovens": "Oven",
    "witgoed rijstkokers": "Rice Cooker",
    "witgoed slowcookers": "Slow Cooker",
    "witgoed thuistaps": "Beer Tap",
    "witgoed vaatwasmachines": "Dishwasher",
    "witgoed vriezers en diepvrieskisten": "Freezer",
    "witgoed wafelijzers": "Waffle Maker",
    "witgoed waterkoelers": "Water Cooler",
    "witgoed waterkokers": "Kettle",
    "witgoed onderdelen en toebehoren": "Appliance Part",
    "witgoed persoonlijke verzorgingsapparatuur": "Personal Care Appliance",
    "witgoed weegschalen": "Scale",
    "witgoed wekkers": "Alarm Clock",
    "witgoed zonnebanken en gezichtsbruiners": "Sunbed",
    "witgoed overige witgoed en apparatuur": "Appliance",
    "klussen steigers": "Scaffolding",
    "klussen dakbedekking": "Roofing",
    "klussen gereedschapskisten": "Tool Box",
    "klussen handgereedschap": "Hand Tool",
    "klussen kruiwagens": "Wheelbarrow",
    "klussen ladders en trappen": "Ladder",
    "klussen meetapparatuur": "Measuring Tool",
    "klussen tekentafels": "Drawing Board",
    "klussen transportwagens": "Hand Truck",
    "klussen werkbanken": "Workbench",
    "klussen betonmolens": "Cement Mixer",
    "klussen boormachines": "Drill",
    "klussen compressors": "Compressor",
    "klussen draaibanken": "Lathe",
    "klussen freesmachines": "Router",
    "klussen hogedrukreinigers": "Pressure Washer",
    "klussen lasapparaten": "Welder",
    "klussen lieren en takels": "Winch",
    "klussen motoren": "Motor",
    "klussen onderdelen machines": "Tool Part",
    "klussen reinigingsmachines": "Cleaning Machine",
    "klussen schaafmachines": "Planer",
    "klussen schuurmachines": "Sander",
    "klussen slijpmachines": "Grinder",
    "klussen weegschalen": "Scale",
    "klussen zaagmachines": "Saw",
    "klussen overige machines": "Machine",
    "klussen buizen en afvoer": "Pipe",
    "klussen hang- en sluitwerk": "Hardware",
    "klussen hout en planken": "Timber",
    "klussen ijzerwaren en bevestigingsmiddelen": "Fasteners",
    "klussen isolatie en afdichting": "Insulation",
    "klussen kratten en dozen": "Crate",
    "klussen metalen": "Metal",
    "klussen metselstenen": "Bricks",
    "klussen platen en panelen": "Panel",
    "klussen plinten en afwerking": "Trim",
    "klussen vloerdelen en plavuizen": "Flooring",
    "klussen zeil en folie": "Tarpaulin",
    "klussen zwenkwielen": "Castor",
    "klussen alarmsystemen": "Security System",
    "klussen deuren en horren": "Door",
    "klussen glas en ramen": "Window",
    "klussen kozijnen en schuifpuien": "Window Frame",
    "klussen rolluiken": "Roller Shutter",
    "klussen sanitair": "Sanitary Ware",
    "klussen tegels": "Tiles",
    "klussen schildersmaterialen": "Painting Tool",
    "klussen verf beits en lak": "Paint",
    "klussen bouwverlichting": "Work Light",
    "klussen elektra en kabels": "Electrical Supplies",
    "klussen geisers en boilers": "Water Heater",
    "klussen thermostaten": "Thermostat",
    "klussen ventilatie en afzuiging": "Ventilation",
    "klussen verwarming en radiatoren": "Heater",
    "klussen adembescherming": "Respirator",
    "klussen gehoorbeschermers": "Hearing Protection",
    "klussen laskappen": "Welding Helmet",
    "klussen veiligheidsbrillen": "Safety Glasses",
    "klussen veiligheidshelmen": "Hard Hat",
    "klussen veiligheidskleding": "Safety Clothing",
    "klussen werkkleding": "Workwear",
    "klussen overige doe-het-zelf en verbouw": "DIY Supplies",
    "computers barebones": "Desktop Computer",
    "computers computerbehuizingen": "Computer Case",
    "computers computerkoelers": "Computer Cooler",
    "computers geheugenkaartlezers": "Card Reader",
    "computers geluidskaarten": "Sound Card",
    "computers harde schijven": "Hard Drive",
    "computers interne voedingen": "Power Supply",
    "computers moederborden": "Motherboard",
    "computers nas": "NAS",
    "computers netwerkkaarten": "Network Card",
    "computers processors": "Processor",
    "computers ram geheugen": "RAM",
    "computers serverkasten": "Server Rack",
    "computers videokaarten": "Graphics Card",
    "computers apple desktops": "Desktop Computer",
    "computers desktop pc s": "Desktop Computer",
    "computers servers": "Server",
    "computers vintage computers": "Vintage Computer",
    "computers laptop accu s": "Laptop Battery",
    "computers apple macbooks": "Laptop",
    "computers chromebooks": "Laptop",
    "computers laptophoezen": "Laptop Sleeve",
    "computers laptop-opladers": "Laptop Charger",
    "computers laptopstandaarden": "Laptop Stand",
    "computers laptoptafels": "Laptop Table",
    "computers laptoptassen": "Laptop Bag",
    "computers windows laptops": "Laptop",
    "computers accesspoints": "Access Point",
    "computers isdn en adsl": "Modem",
    "computers netwerk switches": "Network Switch",
    "computers pc- en netwerkkabels": "Cable",
    "computers powerlines": "Powerline Adapter",
    "computers wifi-versterkers": "WiFi Extender",
    "computers beschrijfbare discs": "Blank Disc",
    "computers usb sticks": "USB Stick",
    "computers labelprinters": "Label Printer",
    "computers pocketprinters": "Photo Printer",
    "computers printers": "Printer",
    "computers printerbenodigdheden": "Printer Supplies",
    "computers 3d printers": "3D Printer",
    "computers 3d-printerbenodigheden": "3D Printer Supplies",
    "computers scanners": "Scanner",
    "computers capture cards": "Capture Card",
    "computers dockingstations": "Docking Station",
    "computers headsets": "Headset",
    "computers joysticks": "Joystick",
    "computers monitoren": "Monitor",
    "computers muismatten": "Mouse Pad",
    "computers muizen": "Mouse",
    "computers noodvoedingen ups": "UPS",
    "computers optische drives": "Optical Drive",
    "computers pc speakers": "Speakers",
    "computers presenters": "Presenter",
    "computers routers en modems": "Router",
    "computers toetsenborden": "Keyboard",
    "computers webcams": "Webcam",
    "computers antivirus- en beveiligingssoftware": "Software",
    "computers audio software": "Software",
    "computers besturingssoftware": "Software",
    "computers educatie- en cursussoftware": "Software",
    "computers navigatiesoftware": "Software",
    "computers office-software": "Software",
    "computers ontwerp- en bewerkingssoftware": "Software",
    "computers android tablets": "Tablet",
    "computers apple ipads": "Tablet",
    "computers e-readers": "E-reader",
    "computers tablet-hoezen": "Tablet Case",
    "computers tekentablets": "Drawing Tablet",
    "computers windows tablets": "Tablet",
    "computers overige computers en software": "Computer",
    "sportartikelen badminton": "Badminton",
    "sportartikelen basketbal": "Basketball",
    "sportartikelen bowlen": "Bowling",
    "sportartikelen golf": "Golf",
    "sportartikelen handbal": "Handball",
    "sportartikelen hockey": "Hockey",
    "sportartikelen honkbal en softbal": "Baseball",
    "sportartikelen korfbal": "Korfball",
    "sportartikelen padel": "Padel",
    "sportartikelen rugby": "Rugby",
    "sportartikelen squash": "Squash",
    "sportartikelen tafeltennis": "Table Tennis",
    "sportartikelen tennis": "Tennis",
    "sportartikelen voetbal": "Football",
    "sportartikelen volleybal": "Volleyball",
    "sportartikelen ballet": "Ballet",
    "sportartikelen dansen": "Dance",
    "sportartikelen fitnessapparatuur": "Fitness Equipment",
    "sportartikelen fitnessmaterialen": "Fitness Accessory",
    "sportartikelen turnen": "Gymnastics",
    "sportartikelen yoga en pilates": "Yoga",
    "sportartikelen bergsport en wandelen": "Outdoor Gear",
    "sportartikelen klimsport": "Climbing",
    "sportartikelen loopsport en atletiek": "Running",
    "sportartikelen skateboarden": "Skateboard",
    "sportartikelen skeelers": "Inline Skates",
    "sportartikelen wielrennen": "Cycling",
    "sportartikelen biljarten en poolen": "Billiards",
    "sportartikelen darts": "Darts",
    "sportartikelen handboogschieten": "Archery",
    "sportartikelen schietsport-accessoires": "Shooting Accessory",
    "sportartikelen karting": "Karting",
    "sportartikelen paardrijkleding": "Equestrian",
    "sportartikelen vliegeren": "Kite",
    "sportartikelen zweefvliegen en paragliding": "Paragliding",
    "sportartikelen bidons": "Water Bottle",
    "sportartikelen hartslagmeters": "Heart Rate Monitor",
    "sportartikelen hoelahoeps": "Hula Hoop",
    "sportartikelen springtouwen": "Skipping Rope",
    "sportartikelen boksen": "Boxing",
    "sportartikelen vechtsporten en zelfverdediging": "Martial Arts",
    "sportartikelen duiken": "Diving",
    "sportartikelen golfsurfen": "Surfboard",
    "sportartikelen kitesurfen": "Kitesurf",
    "sportartikelen snorkelen": "Snorkelling",
    "sportartikelen suppen": "SUP Board",
    "sportartikelen wakeboarden": "Wakeboard",
    "sportartikelen waterpolo": "Water Sports",
    "sportartikelen waterski s": "Water Skis",
    "sportartikelen windsurfen": "Windsurf",
    "sportartikelen wingsurfen": "Wing Surf",
    "sportartikelen gezondheidsproducten en wellness": "Wellness",
    "sportartikelen massageproducten": "Massager",
    "sportartikelen sauna": "Sauna",
    "sportartikelen ijshockey": "Ice Hockey",
    "sportartikelen schaatsen": "Ice Skates",
    "sportartikelen skien en langlaufen": "Ski Equipment",
    "sportartikelen snowboarden": "Snowboard",
    "sportartikelen overige sport en fitness": "Sports Equipment",
    "games accessoires nintendo console": "Gaming Accessory",
    "games accessoires nintendo portable": "Gaming Accessory",
    "games accessoires playstation console": "Gaming Accessory",
    "games accessoires playstation portable": "Gaming Accessory",
    "games accessoires xbox": "Gaming Accessory",
    "games accessoires overige": "Gaming Accessory",
    "games controllers nintendo": "Controller",
    "games controllers playstation": "Controller",
    "games controllers xbox": "Controller",
    "games virtual reality": "VR Headset",
    "electronics telefoon sagem": "Phone",
    "electronics telefoon siemens": "Phone",
    "electronics telefoon pda s": "PDA",
    "electronics hoesjes apple iphone": "Phone Case",
    "electronics hoesjes blackberry": "Phone Case",
    "electronics hoesjes htc": "Phone Case",
    "electronics hoesjes nokia": "Phone Case",
    "electronics hoesjes samsung": "Phone Case",
    "electronics hoesjes overige merken": "Phone Case",
    "electronics powerbanks": "Power Bank",
    "electronics autoladers": "Charger",
    "electronics batterijen en accu s": "Phone Battery",
    "electronics oordopjes": "Earphones",
    "electronics pda-toebehoren": "Phone Accessory",
    "electronics prepaidkaarten en simkaarten": "SIM Card",
    "electronics telefoonsoftware": "Software",
    "electronics telefoon-opladers": "Charger",
    "electronics telefoonhouders": "Phone Holder",
    "electronics toebehoren en onderdelen": "Phone Part",
    "electronics antwoordapparaten": "Landline Phone",
    "electronics draadloze handsets": "Landline Phone",
    "electronics niet-draadloze handsets": "Landline Phone",
    "electronics telefooncentrales": "Telephone System",
    "electronics wearable-accessoires": "Wearable Accessory",
    "electronics datacommunicatie": "Networking",
    "electronics faxen": "Fax Machine",
    "electronics antennes en masten": "Antenna",
    "electronics portofoons en walkie-talkies": "Walkie-talkie",
    "electronics radioscanners": "Radio Scanner",
    "electronics zenders en ontvangers": "Radio",
    "electronics carkits": "Car Kit",
    "electronics overige telecommunicatie": "Telecom",
}


def _english_type_from_category(category: str) -> str:
    """English product type for one of our internal category slugs, or ""."""
    cat = (category or "").strip().lower()
    if not cat:
        return ""
    # Nieuwe takken en aanvullingen (24-09-2026) hebben een vast type. Vóór de
    # regels hieronder, want "games accessoires …" is geen Video Game.
    if cat in _NIEUWE_TAK_EN_TYPE:
        return _NIEUWE_TAK_EN_TYPE[cat]
    if cat.startswith("games console"):
        return "Console"
    if cat.startswith("games "):
        return "Video Game"
    if "telefoon" in cat:
        return "Phone"
    if cat.startswith("sieraden "):
        # Jewellery/watches/bags. Matched before the word loop below because the
        # generic loop would find nothing here and fall through to guessing the
        # type from the title, which is far less reliable than the exact leaf.
        leaf = cat[len("sieraden "):]
        return _SIERADEN_EN_TYPE.get(leaf) or (
            "Watch" if leaf.startswith("horloges") else "Jewellery"
        )
    for word in reversed(cat.split()):
        if word in _NL_EN_TYPE:
            return _NL_EN_TYPE[word]

    # Wonen, antiek/kunst en muziek: honderdzevenendertig categorieen die in
    # augustus 2026 aan het dashboard werden toegevoegd en hier geen producttype
    # kregen. Zonder type valt Shopify terug op raden uit de titel, en dan matcht
    # geen enkele slimme collectie ("product type is X") meer.
    #
    # Bewust GEEN vierde kopie van dezelfde vertaallijst. De eBay-hints zijn al
    # precies wat hier nodig is — onze categoriesleutel naar gewone Engelse
    # woorden — en één bron betekent dat de platforms niet uiteen kunnen lopen.
    # De import staat in de functie omdat ebay.py de instellingen laadt en dit
    # bestand ook bij een import zonder eBay-configuratie moet blijven werken.
    try:
        from backend.platforms.ebay import _EBAY_CATEGORY_HINTS
    except Exception:  # noqa: BLE001 — liever geen producttype dan een importfout
        return ""
    hint = _EBAY_CATEGORY_HINTS.get(cat, "")
    return hint.title() if hint else ""


def _english_type_from_title(title: str) -> str:
    """Garment noun out of an English listing title. Only the part BEFORE the
    first " - " is considered — everything after it is the size/condition suffix
    ("- Men XL - Very Good"), which is why a naive last-word scan returned
    "Good"."""
    head = (title or "").split(" - ")[0]
    words = [
        w for w in re.findall(r"[A-Za-z][A-Za-z'\-]*", head)
        if w.lower() not in _STOPWORDS and w.lower() not in _TITLE_NOISE and len(w) > 2
    ]
    return words[-1].capitalize() if words else ""


def _product_type_from_item(item: dict) -> str:
    """Best-effort Shopify `product_type` — the field Shopify's own smart
    collections match on via a "product type is X" rule.

    Order: known Dutch category slug → English type (deterministic, and the
    single most reliable signal), else the item's title, which on the Shopify
    path is always the English-translated title (crosslist puts shopify in
    _ENGLISH_PLATFORMS). `item_type` is only "clothing"/"games"/"electronics" —
    never a garment — so it's the very last resort rather than the first."""
    mapped = _english_type_from_category(item.get("category") or "")
    if mapped:
        return mapped
    from_title = _english_type_from_title(item.get("title") or "")
    if from_title:
        return from_title
    return (item.get("item_type") or "").strip().capitalize()


def _match_collection_ids_by_tokens(item: dict, collections: list[dict], limit: int) -> list[dict]:
    """Cheap fallback: custom collections whose title shares meaningful words with
    the item. Only works when item and store speak the same language, which is
    exactly why the LLM matcher below exists — but it costs nothing and keeps
    assignment working when the API key is missing or Anthropic is down."""
    tokens: set[str] = set()
    for field in (item.get("category"), item.get("title"), item.get("brand")):
        if field:
            tokens.update(
                w for w in re.findall(r"[a-zA-Z]+", str(field).lower())
                if w not in _STOPWORDS and len(w) > 2
            )
    if not tokens:
        return []
    scored = []
    for c in collections:
        title_tokens = {
            w for w in re.findall(r"[a-zA-Z]+", (c.get("title") or "").lower())
            if w not in _STOPWORDS
        }
        score = len(tokens & title_tokens)
        if score:
            scored.append((score, c))
    scored.sort(key=lambda s: -s[0])
    return [c for _, c in scored[:limit]]


async def _match_collection_ids_with_claude(item: dict, collections: list[dict], limit: int) -> list[dict]:
    """Semantic match: ask Haiku which of the store's own collection titles this
    item belongs in. Token overlap structurally can't do this — our category is
    Dutch ("heren truien") while a store's collections are in whatever language
    and wording the merchant chose ("SWEATERS", "KNITWEAR", "MENSWEAR") — and it
    can't map a synonym like "Turtleneck" onto "Sweaters" either.

    Returns [] on any failure (including no API key) so the caller falls back.
    Never invents a collection: only titles returned that EXACTLY match a fetched
    collection title (case-insensitively) are used.
    """
    try:
        titles = [str(c.get("title") or "").strip() for c in collections if c.get("title")]
        if not titles:
            return []

        facts = {
            "title": item.get("title"),
            "brand": item.get("brand"),
            "product_type": _product_type_from_item(item),
            "category": item.get("category"),
            "material": item.get("material"),
        }
        described = "\n".join(f"{k}: {v}" for k, v in facts.items() if v)
        listed = "\n".join(titles)
        prompt = (
            "You assign a second-hand fashion product to the collections of a Shopify store.\n\n"
            f"Product:\n{described}\n\n"
            f"The store's collections (exact titles):\n{listed}\n\n"
            "Return the collection titles this product genuinely belongs in, at most "
            f"{limit}, one per line, copied EXACTLY as written above (same spelling and casing). "
            "The product and the collections may be in different languages — match on meaning, "
            "not on words. Only include a collection if the product really fits it; a generic "
            "catch-all collection is not a fit. If none fit, return exactly NONE. "
            "Return only the titles or NONE, no commentary."
        )
        # Sinds 23-09-2026 eerst Gemini, dan Claude (backend/services/taalmodel.py).
        from backend.services import taalmodel
        raw = (await taalmodel.vraag_async(
            prompt, max_tokens=200, wat="Shopify-collecties")).strip()
        logger.info("Shopify: collection matcher returned: %r", raw[:300])
        if not raw or raw.strip().upper().startswith("NONE"):
            return []
        by_title = {str(c.get("title") or "").strip().lower(): c for c in collections}
        chosen: list[dict] = []
        for line in raw.splitlines():
            c = by_title.get(line.strip().strip("-•* ").lower())
            if c is not None and c not in chosen:
                chosen.append(c)
        return chosen[:limit]
    except Exception as e:
        logger.warning(f"Shopify: collection matching failed: {e}")
        return []


async def _get_custom_collections(base_url: str, headers: dict) -> list[dict]:
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.get(
                f"{base_url}/custom_collections.json", params={"limit": 250}, headers=headers
            )
            resp.raise_for_status()
            return resp.json().get("custom_collections", [])
    except Exception as e:
        logger.warning(f"Shopify: failed to fetch custom collections: {e}")
        return []


async def _assign_to_collection(base_url: str, headers: dict, product_id: str, collection_id) -> bool:
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.post(
                f"{base_url}/collects.json",
                json={"collect": {"product_id": int(product_id), "collection_id": collection_id}},
                headers=headers,
            )
            if resp.status_code >= 400:
                logger.warning(f"Shopify: collect assignment failed ({resp.status_code}): {resp.text}")
                return False
            return True
    except Exception as e:
        logger.warning(f"Shopify: collect assignment error: {e}")
        return False


# A product can genuinely belong in several collections ("SWEATERS" and
# "MENSWEAR"), but spraying it across everything is worse than picking nothing.
MAX_COLLECTIONS_PER_PRODUCT = 3


async def assign_best_collection(base_url: str, headers: dict, item: dict, product_id: str) -> None:
    """Auto-detect & assign the matching custom collections for a newly created
    product. Smart collections auto-populate from their own rules and can't be
    assigned to via collects.json, so only custom/manual collections are targeted
    here (a store's "ALL VINTAGE"-style collections filling themselves is Shopify
    doing that, not us). Best-effort — never raises, so a matching failure can
    never abort the product create."""
    collections = await _get_custom_collections(base_url, headers)
    logger.info(
        "Shopify: fetched %d custom collection(s) for product %s: %s",
        len(collections), product_id,
        [c.get("title") for c in collections][:20],
    )
    if not collections:
        logger.info(
            f"Shopify: store has 0 CUSTOM collections (smart collections can't be assigned to) — "
            f"skipping collection assignment for product {product_id}"
        )
        return

    chosen = await _match_collection_ids_with_claude(item, collections, MAX_COLLECTIONS_PER_PRODUCT)
    how = "claude"
    if not chosen:
        chosen = _match_collection_ids_by_tokens(item, collections, MAX_COLLECTIONS_PER_PRODUCT)
        how = "token-fallback"
    if not chosen:
        logger.info(
            f"Shopify: no collection matched among {len(collections)} custom collection(s) "
            f"for product {product_id} (claude found none and no keyword overlap) — skipping assignment"
        )
        return

    for c in chosen:
        ok = await _assign_to_collection(base_url, headers, product_id, c.get("id"))
        logger.info(
            "Shopify: assign product %s → collection %r (%s) via %s: %s",
            product_id, c.get("title"), c.get("id"), how, "OK" if ok else "FAILED",
        )


def _public_photo_urls(item: dict) -> list[str]:
    """Only http(s) URLs are usable — Shopify fetches every image server-side, so a
    blob:/data:/local path (e.g. a photo the frontend hasn't finished uploading yet)
    would silently fail to attach. Shopify's own product image limit is 250, far
    above what any listing here has, so nothing is truncated below that."""
    urls = item.get("photo_urls") or []
    return [u for u in urls if isinstance(u, str) and u.startswith(("http://", "https://"))][:250]


async def _ensure_stock_of_one(base_url: str, headers: dict, product: dict) -> None:
    """Shopify has been phasing out setting `inventory_quantity` straight from the
    product-create payload. When it's ignored the variant lands on 0, which shows the
    item as SOLD OUT the moment it goes live — worse than not tracking at all. Read
    back what actually stuck and correct it via the inventory-levels API.
    Best-effort: logs and returns, never raises."""
    variant = (product.get("variants") or [{}])[0]
    try:
        if int(variant.get("inventory_quantity") or 0) == 1:
            return
    except (TypeError, ValueError):
        pass
    inventory_item_id = variant.get("inventory_item_id")
    if not inventory_item_id:
        logger.warning("Shopify: variant has no inventory_item_id — cannot set stock to 1")
        return
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            loc = await client.get(f"{base_url}/locations.json", headers=headers)
            loc.raise_for_status()
            locations = loc.json().get("locations") or []
            if not locations:
                logger.warning("Shopify: no locations returned — cannot set stock to 1")
                return
            resp = await client.post(
                f"{base_url}/inventory_levels/set.json",
                json={"location_id": locations[0]["id"],
                      "inventory_item_id": inventory_item_id,
                      "available": 1},
                headers=headers,
            )
            if resp.status_code >= 400:
                logger.warning(
                    "Shopify: could not set stock to 1 (%s): %s — the product may show as sold out. "
                    "Usually means the token lacks write_inventory/read_locations.",
                    resp.status_code, resp.text[:200])
            else:
                logger.info("Shopify: stock set to 1 for inventory item %s", inventory_item_id)
    except Exception as e:
        logger.warning(f"Shopify: stock correction failed: {e}")


async def _attach_missing_images(base_url: str, headers: dict, product_id: str, urls: list[str], product: dict) -> None:
    """Robust image attachment fallback (ISSUE 3).

    Shopify normally fetches each `images[].src` URL server-side while creating the
    product. If its servers can't reach our Supabase public URL (bucket not public,
    egress blocked, ...) those images silently never attach — the product is created
    fine (price/collections work) but has zero photos. Here, for any photo Shopify
    didn't attach via `src`, we fetch the bytes OURSELVES (the backend CAN reach
    Supabase) and POST them as a base64 `attachment`, which can't silently fail the
    way a remote `src` fetch can.

    Best-effort: never raises, so a photo failure can never abort the product create.
    """
    if not urls:
        return
    attached = len(product.get("images") or [])
    if attached >= len(urls):
        return  # Shopify already fetched every image via src — nothing to do
    # src attaches in the order sent, so the tail is what failed to fetch.
    missing = urls[attached:]
    import base64
    for url in missing:
        try:
            # Reuse the same generous timeout as the create call — Supabase image
            # fetches plus the Shopify upload can take a while for several photos.
            async with httpx.AsyncClient(timeout=httpx.Timeout(60.0, connect=10.0)) as client:
                img = await client.get(url)
                if img.status_code != 200 or not img.content:
                    logger.warning(f"Shopify: base64 fallback couldn't fetch {url} (HTTP {img.status_code})")
                    continue
                b64 = base64.b64encode(img.content).decode()
                resp = await client.post(
                    f"{base_url}/products/{product_id}/images.json",
                    json={"image": {"attachment": b64}},
                    headers=headers,
                )
                if resp.status_code >= 400:
                    logger.warning(f"Shopify: base64 image attach failed ({resp.status_code}): {resp.text[:200]}")
                else:
                    logger.info(f"Shopify: attached image via base64 fallback for product {product_id} ({url})")
        except Exception as e:
            logger.warning(f"Shopify: base64 image fallback errored for {url}: {e}")


# The two features below (Standard Product Taxonomy category + publishing to
# every sales channel) can only be done through the GraphQL Admin API — REST
# 2024-10 can't set the taxonomy `category` field, and REST product-create only
# publishes to a default subset of channels. Both are best-effort, post-create,
# and can never abort or fail a publish.

# GraphQL requires a modern API version; the per-user ShopifyClient still targets
# REST 2024-01, so force 2024-10 for the GraphQL endpoint regardless of the REST
# version baked into base_url.
def _graphql_url(base_url: str) -> str:
    return re.sub(r"/api/[\d-]+", "/api/2024-10", base_url) + "/graphql.json"


def _shop_key(base_url: str) -> str:
    m = re.search(r"https?://([^/]+)", base_url or "")
    return m.group(1) if m else base_url


async def _graphql(base_url: str, headers: dict, query: str, variables: dict | None = None) -> dict | None:
    """POST a GraphQL query. Returns the parsed `data` dict, or None on any
    transport/HTTP error. Never raises."""
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.post(
                _graphql_url(base_url),
                json={"query": query, "variables": variables or {}},
                headers={**headers, "Content-Type": "application/json"},
            )
            if resp.status_code >= 400:
                logger.warning("Shopify GraphQL HTTP %s: %s", resp.status_code, resp.text[:300])
                return None
            body = resp.json()
            if body.get("errors"):
                logger.warning("Shopify GraphQL errors: %s", str(body["errors"])[:300])
            return body.get("data")
    except Exception as e:
        logger.warning(f"Shopify GraphQL request failed: {e}")
        return None


# Resolved taxonomy nodes keyed by the search term (English product type), mirroring
# ebay._required_aspects_cache. Value is a taxonomy category gid or None (a cached
# "no confident match" so we don't re-query for every publish of the same type).
_taxonomy_cache: dict = {}

_TAXONOMY_SEARCH_QUERY = (
    "query($q: String!) { taxonomy { categories(first: 5, search: $q) { "
    "nodes { id name fullName isLeaf } } } }"
)

_PRODUCT_SET_CATEGORY_MUTATION = (
    "mutation($id: ID!, $category: ID!) { productUpdate(input: { id: $id, category: $category }) "
    "{ product { id category { id fullName } } userErrors { field message } } }"
)


async def _resolve_taxonomy_category(base_url: str, headers: dict, search: str) -> str | None:
    """Find the best Standard Product Taxonomy leaf node id for a product-type
    search term (e.g. "Sweater"). Prefers a leaf whose name matches the term;
    else the first leaf; only returns a node on a confident match. Cached per
    term. Never raises."""
    key = search.strip().lower()
    if not key:
        return None
    if key in _taxonomy_cache:
        return _taxonomy_cache[key]
    data = await _graphql(base_url, headers, _TAXONOMY_SEARCH_QUERY, {"q": search})
    node_id = None
    if data:
        nodes = (((data.get("taxonomy") or {}).get("categories") or {}).get("nodes")) or []
        leaves = [n for n in nodes if n.get("isLeaf")]
        # Prefer a leaf whose own name equals the search term, then any leaf whose
        # name contains it, then the first leaf returned by Shopify's own ranking.
        exact = next((n for n in leaves if (n.get("name") or "").strip().lower() == key), None)
        contains = next((n for n in leaves if key in (n.get("name") or "").strip().lower()), None)
        chosen = exact or contains or (leaves[0] if leaves else None)
        if chosen:
            node_id = chosen.get("id")
            logger.info(
                "Shopify: taxonomy match for %r → %s (%s)",
                search, chosen.get("fullName"), node_id,
            )
        else:
            logger.info("Shopify: no taxonomy leaf matched %r among %d node(s)", search, len(nodes))
    _taxonomy_cache[key] = node_id
    return node_id


async def _set_taxonomy_category(base_url: str, headers: dict, product_id: str, item: dict) -> None:
    """Set the product's Standard Product Taxonomy category (the admin "Category"
    column). REST can't set this field, so it goes through GraphQL productUpdate.
    Best-effort — never raises, never aborts a publish."""
    search = _product_type_from_item(item)
    if not search:
        logger.info("Shopify: no product type to resolve a taxonomy category for product %s", product_id)
        return
    category_gid = await _resolve_taxonomy_category(base_url, headers, search)
    if not category_gid:
        logger.info("Shopify: no confident taxonomy category for product %s (%r) — leaving empty", product_id, search)
        return
    data = await _graphql(
        base_url, headers, _PRODUCT_SET_CATEGORY_MUTATION,
        {"id": f"gid://shopify/Product/{product_id}", "category": category_gid},
    )
    errors = (((data or {}).get("productUpdate") or {}).get("userErrors")) or []
    if errors:
        logger.warning("Shopify: set taxonomy category failed for product %s: %s", product_id, errors)
    else:
        cat = (((data or {}).get("productUpdate") or {}).get("product") or {}).get("category") or {}
        logger.info("Shopify: taxonomy category set for product %s → %s", product_id, cat.get("fullName") or category_gid)


# Publication (sales channel) ids keyed by shop domain — they rarely change, so
# cache per shop to avoid a query on every publish.
_publications_cache: dict = {}

_PUBLICATIONS_QUERY = "query { publications(first: 50) { nodes { id name } } }"

_PUBLISH_MUTATION = (
    "mutation($id: ID!, $input: [PublicationInput!]!) { publishablePublish(id: $id, input: $input) "
    "{ userErrors { field message } } }"
)


async def _get_publication_ids(base_url: str, headers: dict) -> list[str]:
    key = _shop_key(base_url)
    if key in _publications_cache:
        return _publications_cache[key]
    data = await _graphql(base_url, headers, _PUBLICATIONS_QUERY)
    ids: list[str] = []
    if data:
        nodes = ((data.get("publications") or {}).get("nodes")) or []
        ids = [n["id"] for n in nodes if n.get("id")]
        logger.info("Shopify: found %d sales channel(s)/publication(s): %s", len(ids), [n.get("name") for n in nodes])
        _publications_cache[key] = ids  # only cache a successful fetch
    return ids


async def _publish_to_all_channels(base_url: str, headers: dict, product_id: str) -> None:
    """Publish the product to every one of the store's sales channels. REST create
    only lands on a default subset. Best-effort — never raises, never aborts a
    publish."""
    ids = await _get_publication_ids(base_url, headers)
    if not ids:
        logger.info("Shopify: no publications resolved — skipping all-channel publish for product %s", product_id)
        return
    data = await _graphql(
        base_url, headers, _PUBLISH_MUTATION,
        {"id": f"gid://shopify/Product/{product_id}", "input": [{"publicationId": pid} for pid in ids]},
    )
    errors = (((data or {}).get("publishablePublish") or {}).get("userErrors")) or []
    if errors:
        logger.warning("Shopify: publish to channels for product %s had userErrors: %s", product_id, errors)
    else:
        logger.info("Shopify: published product %s to %d sales channel(s)", product_id, len(ids))


async def create_product(item: dict) -> dict:
    """Create a product on Shopify from a Omnivaleur item dict."""
    token = await _get_token()

    body_html = item.get("description", "")
    if not body_html:
        parts = []
        if item.get("material"):
            parts.append(f"Material: {item['material']}")
        if item.get("condition"):
            parts.append(f"Condition: {item['condition']}")
        body_html = "<br>".join(parts)
    elif "<" not in body_html:
        # De omschrijving is platte tekst (zo staat hij sinds de import in de
        # database). In HTML verdwijnt een regelovergang, dus zonder deze regel
        # werd de tekst in de webwinkel één lange lap.
        import html as _html
        body_html = _html.escape(body_html).replace("\n", "<br>")

    tags = []
    if item.get("brand"):
        tags.append(item["brand"])
    if item.get("material"):
        tags.append(item["material"])
    if item.get("size"):
        tags.append(item["size"])

    photo_urls = _public_photo_urls(item)
    # Diagnostic (ISSUE 3): make the true cause of "no photos" visible on the next
    # publish — how many usable public URLs we send vs how many raw photo_urls the
    # item carried (a big gap means they were blob:/local and got filtered out).
    logger.info(
        "Shopify create_product: sending %d public image URL(s) of %d raw photo_urls; first=%s",
        len(photo_urls), len(item.get("photo_urls") or []), photo_urls[:2],
    )

    payload = {
        "product": {
            "title": item.get("shopify_title") or item["title"],
            "body_html": body_html,
            # `.get("brand", "")` still yields None when the column exists but is
            # empty, and a null vendor makes Shopify substitute the shop name.
            "vendor": (item.get("brand") or "").strip(),
            "product_type": _product_type_from_item(item),
            "tags": ", ".join(tags),
            "status": "active",
            "variants": [{
                "price": str(item.get("price", "0")),
                "compare_at_price": str(item["compare_at_price"]) if item.get("compare_at_price") else None,
                "sku": item.get("sku", ""),
                # Track stock with a quantity of exactly 1: every item here is a
                # single second-hand piece, so Shopify marks it sold out by itself
                # once it sells instead of letting a second buyer order it.
                "inventory_management": "shopify",
                "inventory_policy": "deny",
                "inventory_quantity": 1,
            }],
            "images": [{"src": url} for url in photo_urls],
        }
    }

    # Shopify fetches every image URL server-side while creating the product, so
    # a listing with several photos regularly needs far more than httpx's default
    # 5s read timeout — that default is exactly what surfaced as
    # "Shopify: ReadTimeout: ReadTimeout('')" in the dashboard. Give it room.
    async with httpx.AsyncClient(timeout=httpx.Timeout(60.0, connect=10.0)) as client:
        resp = await client.post(
            f"https://{settings.shopify_store}/admin/api/2024-10/products.json",
            json=payload,
            headers={"X-Shopify-Access-Token": token, "Content-Type": "application/json"},
        )
        resp.raise_for_status()
        product = resp.json()["product"]

    product_id = str(product["id"])
    handle = product.get("handle", product_id)

    _returned = len(product.get("images") or [])
    logger.info(
        "Shopify create_product: product %s created with %d/%d image(s) attached via src",
        product_id, _returned, len(photo_urls),
    )

    base_url = f"https://{settings.shopify_store}/admin/api/2024-10"
    headers = {"X-Shopify-Access-Token": token, "Content-Type": "application/json"}

    # If Shopify couldn't fetch some/all of our src URLs, attach the bytes directly.
    await _attach_missing_images(base_url, headers, product_id, photo_urls, product)

    await _ensure_stock_of_one(base_url, headers, product)

    await assign_best_collection(base_url, headers, item, product_id)

    await _set_taxonomy_category(base_url, headers, product_id, item)

    await _publish_to_all_channels(base_url, headers, product_id)

    return {
        "platform_listing_id": product_id,
        "platform_listing_url": f"https://{settings.shopify_store}/products/{handle}",
    }


async def delete_product(product_id: str) -> bool:
    # Same reasoning as ShopifyClient.delete_product: a bare False upstream became
    # "delete_listing returned False", which hid every real cause. Say what broke.
    if not product_id:
        raise RuntimeError(
            "No Shopify product id on this listing, so there's nothing to delete. "
            "Re-link the listing (paste its Shopify URL) and try again."
        )
    token = await _get_token()
    async with httpx.AsyncClient() as client:
        resp = await client.delete(
            f"https://{settings.shopify_store}/admin/api/2024-10/products/{product_id}.json",
            headers={"X-Shopify-Access-Token": token},
        )
    if resp.status_code in (200, 204):
        return True
    if resp.status_code == 404:
        return True  # already gone — that's the outcome delist wants
    raise RuntimeError(
        f"Shopify refused to delete product {product_id} on {settings.shopify_store}: "
        f"HTTP {resp.status_code} {(resp.text or '')[:200]}"
    )


def _platte_tekst(ruwe_html: str) -> str:
    """Shopify bewaart de omschrijving als HTML (`body_html`).

    Marktplaats, 2dehands, Vinted en Facebook hebben alle vier een PLAT
    tekstveld. Sloegen we die HTML onbewerkt op als omschrijving van het item,
    dan stond er in de advertentie letterlijk "...voordat u koopt!<br/><br/>Dit
    item is..." — de tags werden geen witregel maar tekst. Hier gaan ze er bij
    het importeren al uit, met behoud van de regelovergangen die de verkoper
    zelf heeft gezet.
    """
    import html as _html

    tekst = str(ruwe_html or "")
    if not tekst.strip():
        return ""
    # Tekst die uit Google of een AI-chat is gekopieerd draagt HTML-commentaar en een
    # <br data-...> met attributen (Mieneke, 20-11-2026: antwoord plakte aan de FAQ-vraag).
    tekst = re.sub(r"<!--.*?-->", "", tekst, flags=re.S)
    # De broncode van Shopify heeft regelovergangen TUSSEN de tags (</h2>\n<p>, </li>\n<li>).
    # Die telden mee als extra witregel: lege ruimte onder elke kop en tussen elk
    # opsommingspunt (Mieneke, 18-11-2026, tweede keer). Rond blokken tellen ze niet.
    _blok = r"(?:p|div|h[1-6]|ul|ol|li|tr|dl|dt|dd|details|summary)"
    tekst = re.sub(r"\s*(<\s*/?\s*" + _blok + r"\b[^>]*>)\s*", r"\1", tekst, flags=re.I)
    # Een kop is één regel direct boven zijn tekst, zonder witregel eronder.
    tekst = re.sub(r"</\s*h[1-6]\s*>", "\x01", tekst, flags=re.I)
    # Een opsommingspunt is één regel: Shopify-editors zetten vaak <li><p>..</p></li>,
    # en dan werd het "-", regelovergang, tekst, witregel (Mieneke, 18-11-2026).
    def _opsomming(m):
        binnen = m.group(1)
        if re.search(r"<\s*li\b", binnen, flags=re.I):
            return "\n" + m.group(0)  # geneste lijst: oude route, elk punt op een nieuwe regel
        binnen = re.sub(r"<\s*br\b[^>]*>", " ", binnen, flags=re.I)
        binnen = re.sub(r"<[^>]+>", "", binnen)
        binnen = re.sub(r"\s+", " ", binnen).strip()
        return f"\n- {binnen}" if binnen else ""

    tekst = re.sub(r"<\s*li\b[^>]*>(.*?)</\s*li\s*>", _opsomming, tekst, flags=re.I | re.S)
    # Vraag in vet direct gevolgd door het antwoord ("...?Ja, dit...") krijgt een regelovergang.
    tekst = re.sub(r"\?\s*</\s*(?:strong|b)\s*>[ \t]*(?=[^\s<])", "?\n", tekst, flags=re.I)
    tekst = re.sub(r"<\s*br\b[^>]*>", "\n", tekst, flags=re.I)
    tekst = re.sub(r"</\s*(p|div|li|tr|dt|dd|summary|ul|ol|dl|details)\s*>", "\n", tekst, flags=re.I)
    tekst = re.sub(r"<\s*h[1-6]\b[^>]*>", "\n\n", tekst, flags=re.I)
    tekst = re.sub(r"<\s*(ul|ol|dl)\b[^>]*>", "\n", tekst, flags=re.I)
    tekst = re.sub(r"<\s*li[^>]*>", "- ", tekst, flags=re.I)
    tekst = re.sub(r"<\s*(p|div|h[1-6]|tr)\b[^>]*>", "\n", tekst, flags=re.I)
    tekst = re.sub(r"<[^>]+>", "", tekst)
    tekst = _html.unescape(tekst).replace("\xa0", " ")
    tekst = re.sub(r"[ \t]+\n", "\n", tekst)
    tekst = re.sub(r"\s*\x01\s*", "\n", tekst)
    tekst = re.sub(r"\n{3,}", "\n\n", tekst)
    return tekst.strip()


_DESC_FIELDS = {
    "material": re.compile(r"Material:\s*([^\n<]+)", re.IGNORECASE),
    "size": re.compile(r"\b(XS|S|M|L|XL|XXL|XXXL|XXS|\d{2,3})\b"),
    "color": re.compile(r"comes in ([a-z]+)!", re.IGNORECASE),
}

_MAAT_IN_TITEL = re.compile(
    r"^(?:(?:men|women|heren|dames|kids|boys|girls|unisex|maat|ringmaat|size|eu|uk|us)\.?\s+)*"
    r"(?:x{0,3}s|m|x{0,4}l|[2-6]xl|\d{1,3}(?:[.,]5)?(?:\s*[/-]\s*\d{1,3}(?:[.,]5)?)?"
    r"|w\s?\d{2}(?:\s*l\s?\d{2})?|one\s?size)$", re.IGNORECASE)

_MAAT_VOORVOEGSEL = re.compile(
    r"^(?:(?:men|women|heren|dames|kids|boys|girls|unisex|maat|ringmaat|size|eu|uk|us)\.?\s+)+",
    re.IGNORECASE)


def titelfeiten(title: str | None) -> dict:
    """Wat de titel zelf zegt over maat, staat en kleur (03-12-2026, Heidi).

    Het formaat "(1007) Black Ralph Lauren Zip Vest - Men L - Very Good" draagt
    de feiten van het artikel in de titel. Een koper op Vinted schreef "the
    hoodie it's L right? idk why the app put M": de Shopify-optie zei M, de titel
    zei L, en de optie won. De titel is wat de verkoper zelf typte en wat de
    koper ziet, dus bij een botsing wint de titel.

    Alleen wat ondubbelzinnig is: de maat moet een echte maat zijn (zelfde streng
    filter als bij het importeren), de staat een bekende trede, de kleur het eerste
    woord. Wat niet past ontbreekt in het antwoord; nooit een gok.
    Sleutels: size ("Men L", "42", "W32 L34"), condition (onze trede), color.
    """
    kop = re.sub(r"^\s*\(\s*[^)]{1,20}\)\s*", "", title or "")
    delen = [d.strip() for d in kop.split(" - ")]
    uit: dict = {}
    if len(delen) >= 2 and _MAAT_IN_TITEL.match(delen[1]):
        # Zoals de titel hem schrijft ("Men L"): zo bewaarde de import hem altijd al.
        uit["size"] = delen[1]
    if len(delen) >= 3:
        from backend.api.imports import _map_condition
        trede = _map_condition(delen[2])
        if trede:
            uit["condition"] = trede
    eerste = (delen[0].split() or [""])[0]
    if eerste:
        from backend.services.kleur import canonieke_kleur
        kleur = canonieke_kleur(eerste)
        if kleur:
            uit["color"] = kleur
    return uit


def titel_correcties(item: dict) -> dict:
    """De velden van `item` die de titel tegenspreken, met de waarde uit de titel.

    Leeg veld telt ook (dan vult de titel aan). Vergelijking zonder hoofdletters
    en zonder "Men"/"Maat"-voorvoegsel, zodat "Men L" en "l" geen botsing zijn."""
    feiten = titelfeiten(item.get("title"))

    def plat(v):
        return _MAAT_VOORVOEGSEL.sub("", str(v or "").strip()).lower()
    uit = {}
    for k, v in feiten.items():
        if k == "color":
            # Meerkleurig ("Blue/White") met de titelkleur erin is geen botsing.
            if v.lower() not in str(item.get("color") or "").lower():
                uit[k] = v
        elif plat(item.get(k)) != plat(v):
            uit[k] = v
    return uit


_BRAND_KEYWORDS = [
    "Ralph Lauren", "Massimo Dutti", "Suitsupply", "Profuomo",
    "Stone Island", "Zara", "Mango", "Gymshark", "North Face",
]


def _convert(p: dict) -> dict:
    variant = p.get("variants", [{}])[0]
    images = [img["src"] for img in p.get("images", [])]
    tags = [t.strip() for t in (p.get("tags") or "").split(",") if t.strip()]
    title = p.get("title") or ""
    # Shopify stuurt null (geen lege tekst) voor een product zonder omschrijving
    # (Esther 3eeceb51, 25-11-2026: hele scan faalde op één zo'n product).
    desc_raw = p.get("body_html") or ""
    import html
    desc_text = re.sub(r"<[^>]+>", " ", desc_raw)
    desc_text = html.unescape(desc_text)

    size = None
    color = None
    material = None
    brand = None

    for opt in p.get("options", []):
        name = opt.get("name", "").lower()
        values = [v for v in opt.get("values", []) if v and v != "Default Title"]
        # Ook de Nederlandse namen: een winkel in het Nederlands noemt de optie
        # "Maat" of "Kleur", en dan bleef het maatveld leeg (Janneke, 08-10-2026).
        if ("size" in name or "maat" in name) and values:
            size = values[0]
        elif ("color" in name or "colour" in name or "kleur" in name) and values:
            color = values[0]
        elif ("material" in name or "materiaal" in name) and values:
            material = values[0]

    if not material:
        m = _DESC_FIELDS["material"].search(desc_text)
        if m:
            material = m.group(1).strip().rstrip(".")

    if not color:
        m = _DESC_FIELDS["color"].search(desc_text)
        if m:
            color = m.group(1).strip()

    # Alleen een stuk dat echt een maat is. Het formaat "Trui - Men XL - Very
    # Good" kent alleen 3bfbed2c; bij Goudlief stond er "Haarklem rechthoek -
    # creme Plastic" en werd "creme Plastic" de maat, waarna 2dehands de
    # advertentie weigerde (29-10-2026: 191 artikelen met kleur, liters of mm
    # als maat, bij 31d28378 Instagramnamen als "152 reinowwestra").
    # De titel wint van de Shopify-optie (zie titelfeiten): bij 1007 stond in de
    # optie M en in de titel "Men L".
    titel_maat = titelfeiten(title).get("size")
    if titel_maat:
        size = titel_maat
    if not size:
        parts = title.split(" - ")
        if len(parts) >= 2 and _MAAT_IN_TITEL.match(parts[1].strip()):
            size = parts[1].strip()

    for b in _BRAND_KEYWORDS:
        if b.lower() in title.lower():
            brand = b
            break

    for tag in tags:
        tl = tag.lower()
        if tl.startswith("brand:"):
            brand = tag.split(":", 1)[1].strip()
        elif tl.startswith("material:"):
            material = tag.split(":", 1)[1].strip()

    price_raw = variant.get("price", "0")
    try:
        price = float(price_raw)
    except ValueError:
        price = 0.0

    return {
        "shopify_id": str(p["id"]),
        "title": p.get("title", ""),
        "description": _platte_tekst(desc_raw),
        "price": price,
        "photo_urls": images,
        "size": size,
        "color": color,
        "material": material,
        "brand": brand,
        "tags": tags,
        "sku": variant.get("sku") or str(p["id"]),
        "shopify_handle": p.get("handle", ""),
    }
