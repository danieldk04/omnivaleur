// Content script for vinted.com/items/new — uses the shared CL engine.
(async () => {
  const PLATFORM = "vinted";

  // 18-11-2026 (platformcontrole): Vinted toont de keuzevelden (rubriek, staat, merk, maat,
  // kleur, materiaal) bij een deel van de accounts niet meer als <input> maar als <button>
  // met de gekozen tekst in een span. De hele stroom leest `.value` van die velden om te
  // weten of ze gevuld zijn. Een knop geeft daar altijd "", dus geef hem de getoonde tekst
  // (leeg zolang het plaatsvervangertje staat). Alleen voor de keuzeknoppen, niets anders.
  try {
    const nat = Object.getOwnPropertyDescriptor(HTMLButtonElement.prototype, "value");
    if (nat && !HTMLButtonElement.prototype.__ovKeuzeWaarde) {
      Object.defineProperty(HTMLButtonElement.prototype, "__ovKeuzeWaarde", { value: true });
      Object.defineProperty(HTMLButtonElement.prototype, "value", {
        configurable: true,
        get() {
          const tid = this.getAttribute && this.getAttribute("data-testid");
          if (tid && /-input$/.test(tid) && /^(category-|catalog-|brand-|color-)/.test(tid)) {
            if (this.hasAttribute("data-placeholder")) return "";
            const sp = this.querySelector('[data-testid$="--value"]');
            return sp ? (sp.textContent || "").trim() : "";
          }
          return nat.get.call(this);
        },
        set(v) { nat.set.call(this, v); },
      });
    }
  } catch (e) { /* zonder shim blijft het oude gedrag */ }

  // Maps source-platform condition values (English keys, Dutch values) → Vinted English labels.
  // Marktplaats scale: zo goed als nieuw > goed > redelijk > beschadigd
  // Vinted scale: New with tags > New without tags > Very good > Good > Satisfactory
  const CONDITION_MAP = {
    // Dashboard condition keys (see app.html #f-condition)
    "new_with_tags": "New with tags",
    "new": "New without tags",   // dashboard "New (without tags)" — NOT new-with-tags
    "good": "Very good",
    "fair": "Good",
    "poor": "Satisfactory",
    // Dutch Marktplaats condition labels
    "nieuw met label":   "New with tags",
    "nieuw met labels":  "New with tags",
    "nieuw zonder label":"New without tags",
    "nieuw zonder labels":"New without tags",
    "zo goed als nieuw": "Very good",
    "zeer goed":         "Very good",
    "goed":              "Good",
    "lichte gebruikssporen": "Good",
    "gedragen":          "Good",
    "redelijk":          "Satisfactory",
    "gebruikt":          "Satisfactory",
    "matig":             "Satisfactory",
    "beschadigd":        "Satisfactory",
    // Vinted English pass-through
    "new with tags":    "New with tags",
    "new without tags": "New without tags",
    "very good":        "Very good",
    "satisfactory":     "Satisfactory",
  };

  // Dutch → Vinted English colour names.
  //
  // DE DOELWAARDEN ZIJN VINTEDS EIGEN CODES, NIET ONZE WOORDEN (21-09-2026).
  // Op vinted.nl staan de tegels in het Nederlands ("Zwart", "Meerkleurig");
  // wat wij herkennen is de code uit data-testid="color_code_…". Opgehaald bij
  // Vinted zelf (/api/v2/item_upload/colors, 29 kleuren, 21-09-2026) en toen
  // bleek: "Multi" bestaat daar niet, die tegel heet VARIOUS. Alles wat wij
  // naar "Multi" vertaalden — multicolour, veelkleurig, divers — raakte dus
  // nooit een tegel en liet het verplichte veld leeg. Zelfde verhaal voor
  // "Bronze", dat bestaat niet. Zie tests/vinted-kleur-afwerking-test.js: die
  // toetst elke doelwaarde hieronder tegen Vinteds echte lijst.
  const COLOUR_MAP = {
    "zwart":        "Black",
    "grijs":        "Grey",
    "gray":         "Grey",   // US spelling — Vinted's own option is "Grey"
    "lichtgrijs":   "Light grey",
    "light grey":   "Light grey",
    "light gray":   "Light grey",
    "donkergrijs":  "Dark grey",
    "dark grey":    "Dark grey",
    "dark gray":    "Dark grey",
    "wit":          "White",
    "crème":        "Cream",
    "creme":        "Cream",
    "beige":        "Beige",
    "abrikoos":     "Apricot",
    "oranje":       "Orange",
    "koraal":       "Coral",
    "koraalrood":   "Coral",
    "rood":         "Red",
    // Een robijn is per definitie rood; shared.js en kleur.py wisten dat al,
    // deze lijst niet. "New Ruby Necklace" ging 25-09-2026 drie keer terug met
    // een lege kleur. Alleen de steen, niet "natural": die zegt niets.
    "robijn":       "Red",
    "robijnrood":   "Red",
    "ruby":         "Red",
    "bordeaux":     "Burgundy",
    "wijnrood":     "Burgundy",
    "roze":         "Pink",
    "rose":         "Rose",
    "paars":        "Purple",
    "lila":         "Lilac",
    "lichtblauw":   "Light blue",
    "blauw":        "Blue",
    "marine":       "Navy",
    "marineblauw":  "Navy",
    "donkerblauw":  "Navy",
    "turkoois":     "Turquoise",
    "turquoise":    "Turquoise",
    "mintgroen":    "Mint",
    "mint":         "Mint",
    "groen":        "Green",
    "donkergroen":  "Dark green",
    "khaki":        "Khaki",
    "bruin":        "Brown",
    "mosterd":      "Mustard",
    "geel":         "Yellow",
    "zilver":       "Silver",
    "goud":         "Gold",
    "multi":        "Various",
    "veelkleurig":  "Various",
    // Ontbrak tot 28-10-2026: op een Engelse Vinted-pagina zocht hij dan het
    // Nederlandse woord tussen Engelse tegels (45f9caba, kerstbeeld).
    "meerkleurig":  "Various",
    "transparant":  "Clear",
    // English passthrough (dashboard sends English for many items) → canonical
    // Vinted label, so casing/normalisation is deterministic.
    "black":        "Black",
    "grey":         "Grey",
    "white":        "White",
    "cream":        "Cream",
    "apricot":      "Apricot",
    "orange":       "Orange",
    "coral":        "Coral",
    "red":          "Red",
    "burgundy":     "Burgundy",
    "pink":         "Pink",
    "rose":         "Rose",
    "purple":       "Purple",
    "lilac":        "Lilac",
    "blue":         "Blue",
    "navy":         "Navy",
    "turquoise":    "Turquoise",
    "mint":         "Mint",
    "green":        "Green",
    "yellow":       "Yellow",
    "mustard":      "Mustard",
    "brown":        "Brown",
    "silver":       "Silver",
    "gold":         "Gold",
    "multicolour":  "Various",
    "multicolor":   "Various",
    "divers":       "Various",
    "diverse":      "Various",
    "various":      "Various",
    "clear":        "Clear",
  };

  // AFWERKINGEN DIE GEEN KLEUR HETEN (21-09-2026, Blackbird Guitars). Een
  // gitaarverkoper zet "Sunburst", "Ambertone" of "Natural Sitka-spruce" in het
  // kleurveld. Vinted heeft daar geen tegel voor, de kleurstap kwam niet rond en
  // de hele advertentie werd geweigerd met "colour (Sunburst — none of the
  // colour tiles responded to a click)" — terwijl alles verder klaarstond.
  // Hetzelfde geldt voor meubels, sieraden en tassen. Dit is geen verzonnen
  // standaard: elk woord hieronder is de kleur die de afwerking daadwerkelijk
  // heeft, niet een gok om maar iets in te vullen.
  const AFWERKING_MAP = {
    "sunburst": "Brown", "tobacco": "Brown", "walnut": "Brown", "mahogany": "Brown",
    "mahagony": "Brown", "amber": "Brown", "ambertone": "Brown", "honey": "Brown",
    "chocolate": "Brown", "cognac": "Brown", "hazel": "Brown", "bruin": "Brown",
    "natural": "Beige", "natureal": "Beige", "natueral": "Beige", "sitka": "Beige",
    "spruce": "Beige", "maple": "Beige", "sand": "Beige", "taupe": "Beige",
    "ebony": "Black", "onyx": "Black", "charcoal": "Dark grey", "graphite": "Dark grey",
    "ivory": "White", "olympic": "White", "pearl": "White", "snow": "White",
    "burgundy": "Red", "wine": "Red", "cherry": "Red", "crimson": "Red",
    "sapphire": "Blue", "navy": "Navy", "cobalt": "Blue", "denim": "Blue",
    "teal": "Turquoise", "emerald": "Green", "olive": "Khaki", "moss": "Green",
    "copper": "Brown", "brass": "Gold", "champagne": "Gold",
  };

  // Dutch → Vinted English material names.
  const MATERIAL_MAP = {
    "wol":           "Wool",
    "katoen":        "Cotton",
    "zijde":         "Silk",
    "linnen":        "Linen",
    "polyester":     "Polyester",
    "nylon":         "Nylon",
    "acryl":         "Acrylic",
    "viscose":       "Viscose",
    "elastaan":      "Elastane",
    "spandex":       "Spandex",
    "leer":          "Leather",
    "leder":         "Leather",
    "kunstleer":     "Faux leather",
    "suède":         "Suede",
    "suede":         "Suede",
    "velvet":        "Velvet",
    "fluweel":       "Velvet",
    "satijn":        "Satin",
    "denim":         "Denim",
    "spijkerstof":   "Denim",
    "canvas":        "Canvas",
    "ribfluweel":    "Corduroy",
    "corduroy":      "Corduroy",
    "jersey":        "Jersey",
    "fleece":        "Fleece",
    "kasjmier":      "Cashmere",
    "mohair":        "Mohair",
    "angora":        "Angora",
    "bamboe":        "Bamboo",
    "modal":         "Modal",
    "lyocell":       "Lyocell",
    "tencel":        "Tencel",
    "ramee":         "Ramie",
    "hennep":        "Hemp",
    "jute":          "Jute",
    "rubber":        "Rubber",
    "latex":         "Latex",
    "pvc":           "PVC",
    // English pass-through (Vinted labels)
    "wool":          "Wool",
    "cotton":        "Cotton",
    "silk":          "Silk",
    "linen":         "Linen",
    "leather":       "Leather",
    "suede":         "Suede",
    "cashmere":      "Cashmere",
    "denim":         "Denim",
    "polyester":     "Polyester",
    "nylon":         "Nylon",
    "acrylic":       "Acrylic",
    "viscose":       "Viscose",
    "elastane":      "Elastane",
    "fleece":        "Fleece",
    "velvet":        "Velvet",
    "satin":         "Satin",
    "canvas":        "Canvas",
    "corduroy":      "Corduroy",
    "jersey":        "Jersey",
    "mohair":        "Mohair",
    "angora":        "Angora",
    "bamboo":        "Bamboo",
    "modal":         "Modal",
    "lyocell":       "Lyocell",
    "tencel":        "Tencel",
    "hemp":          "Hemp",
  };

  // Dutch → English category hints. Vinted's UI is English; we use these terms to
  // match against the "Suggested" options Vinted generates from the title/description.
  const CAT_HINTS = {
    // Deze termen zijn de ECHTE bladnamen uit Vinted's eigen categoriekiezer
    // (live nagelopen op vinted.nl, augustus 2026), niet zelfbedachte woorden.
    // Dat is het verschil tussen een wielrenshirt bij "Activewear > Team shirts
    // & jerseys" en bij "Sports > Cycling" — dat laatste is fietsMATERIAAL.
    // Sportkleding zit bij Vinted ALTIJD onder "Activewear"; daarom staat die
    // term overal voorop: elke passende hint telt apart mee in de score, dus
    // "activewear" + "shorts" wint van een gewone broek-categorie.
    //
    // Heren > Clothing:  Jeans · Outerwear · Tops & t-shirts · Suits & blazers ·
    //   Jumpers & sweaters · Trousers · Shorts · Socks & underwear · Sleepwear ·
    //   Swimwear · Activewear · Other clothing
    // Activewear (heren): Outerwear · Tracksuits · Trousers · Shorts ·
    //   Tops & t-shirts · Team shirts & jerseys · Pullovers & sweaters ·
    //   Sports accessories · Other activewear
    // Activewear (dames): idem + Dresses · Skirts · Hoodies & sweatshirts · Sports bras
    // ── Dames ──────────────────────────────────────────────────────
    "jeans":              ["jeans"],
    "broeken":            ["trousers & leggings", "trousers"],
    "shorts":             ["shorts & cropped trousers", "shorts"],
    "rokken":             ["skirts"],
    "jurken casual":      ["dresses"],
    "jurken feest":       ["dresses"],
    "blouses":            ["tops & t-shirts", "blouses", "shirts"],
    "tops":               ["tops & t-shirts"],
    "truien":             ["jumpers & sweaters", "cardigans"],
    "hoodies":            ["hoodies & sweatshirts", "jumpers & sweaters"],
    "jassen":             ["outerwear", "coats", "jackets"],
    "sport bh":           ["activewear", "sports bras"],
    "sportleggings":      ["activewear", "trousers"],
    "sportbroeken":       ["activewear", "shorts"],
    "sport tops":         ["activewear", "tops & t-shirts"],
    "sportjassen":        ["activewear", "outerwear"],
    "trainingspakken":    ["activewear", "tracksuits"],
    "hardloopkleding":    ["activewear", "tops & t-shirts", "shorts"],
    "wielrenkleding":     ["activewear", "team shirts & jerseys", "other activewear"],
    "voetbalkleding":     ["activewear", "team shirts & jerseys"],
    "yogakleding":        ["activewear", "trousers", "other activewear"],
    "yoga kleding":       ["activewear", "trousers", "other activewear"],
    "gymkleding":         ["activewear", "tops & t-shirts", "other activewear"],
    "skikleding":         ["activewear", "outerwear", "other activewear"],
    "sportkleding":       ["activewear", "other activewear"],
    "zwemkleding":        ["swimwear"],
    "ondergoed":          ["lingerie & nightwear", "socks & underwear"],
    "sneakers dames":     ["sneakers", "trainers", "sports shoes"],
    "schoenen dames":     ["shoes", "loafers", "flats", "boat shoes"],
    "hakken":             ["heels", "pumps", "high heels"],
    "laarzen dames":      ["boots", "ankle boots", "knee-high boots"],
    "sandalen":           ["sandals", "flip flops", "slippers"],
    "accessoires dames":  ["accessories", "bags", "scarves", "jewellery"],
    // ── Heren ──────────────────────────────────────────────────────
    "heren jeans":            ["jeans"],
    "heren chinos":           ["trousers", "chinos"],
    "heren shorts":           ["shorts"],
    "heren t-shirts":         ["tops & t-shirts", "t-shirts"],
    "heren polo's":           ["tops & t-shirts", "polo shirts"],
    "heren overhemden":       ["tops & t-shirts", "shirts"],
    "heren truien":           ["jumpers & sweaters"],
    "heren hoodies":          ["jumpers & sweaters", "hoodies & sweatshirts"],
    "heren jassen":           ["outerwear", "coats", "jackets"],
    "heren pakken":           ["suits & blazers"],
    "heren sport tops":       ["activewear", "tops & t-shirts"],
    "heren sportbroeken":     ["activewear", "shorts", "trousers"],
    "heren sportjassen":      ["activewear", "outerwear"],
    "heren trainingspakken":  ["activewear", "tracksuits"],
    "heren hardloopkleding":  ["activewear", "tops & t-shirts", "shorts"],
    "heren wielrenkleding":   ["activewear", "team shirts & jerseys", "other activewear"],
    "heren voetbalkleding":   ["activewear", "team shirts & jerseys"],
    "heren gymkleding":       ["activewear", "tops & t-shirts", "other activewear"],
    "heren skikleding":       ["activewear", "outerwear", "other activewear"],
    "heren sportkleding":     ["activewear", "other activewear"],
    "heren zwembroeken":      ["swimwear"],
    "heren ondergoed":        ["socks & underwear"],
    "heren sneakers":         ["sneakers", "trainers", "sports shoes"],
    "heren schoenen":         ["shoes", "loafers", "boat shoes"],
    "heren formele schoenen": ["formal shoes", "dress shoes", "oxford shoes"],
    "heren laarzen":          ["boots", "ankle boots"],
    "heren accessoires":      ["accessories", "belts", "scarves", "hats"],
    // ── Kinderen ───────────────────────────────────────────────────
    "babykleding":            ["baby", "baby clothing", "newborn"],
    "peuterkleding":          ["toddler", "kids clothing"],
    "babykleding jongens":    ["boys clothing", "baby"],
    "babykleding meisjes":    ["girls clothing", "baby"],
    "peuterkleding jongens":  ["boys clothing"],
    "peuterkleding meisjes":  ["girls clothing"],
    "jongens kleding":        ["boys clothing"],
    "meisjes kleding":        ["girls clothing"],
    "tieners jongens":        ["boys clothing"],
    "tieners meisjes":        ["girls clothing"],
    "kinderen sportkleding":  ["activewear", "other activewear"],
    "kinderen wielrenkleding":["activewear", "team shirts & jerseys", "other activewear"],
    "kinderen voetbalkleding":["activewear", "team shirts & jerseys"],
    "kinderen zwemkleding":   ["swimwear"],
    "kinderen schoenen":      ["shoes", "kids shoes"],
    "kinderen accessoires":   ["accessories"],
    "kinderen tassen":        ["bags & backpacks", "backpacks", "bags"],
    "kinderen luiertassen":   ["baby changing bags", "changing bags"],
    // ── Unisex ─────────────────────────────────────────────────────
    // Vinted heeft geen eigen carnavalstak; "Other clothing" is de bladnaam waar
    // verkleedkleding en klederdracht daar terechtkomen.
    "verkleedkleding":     ["other clothing"],
    "heren verkleedkleding": ["other clothing"],
    "unisex verkleedkleding": ["other clothing"],
    "unisex truien":       ["jumpers & sweaters", "hoodies & sweatshirts"],
    "unisex jassen":       ["outerwear", "jackets", "coats"],
    "unisex sportkleding": ["activewear", "other activewear"],
    "unisex wielrenkleding": ["activewear", "team shirts & jerseys", "other activewear"],
    "unisex trainingspakken": ["activewear", "tracksuits"],
    "unisex hardloopkleding": ["activewear", "tops & t-shirts", "shorts"],
    "unisex schoenen":     ["shoes", "sneakers", "trainers"],
    "unisex accessoires":  ["accessories", "scarves", "hats"],
    // ── English dashboard category keys (the dashboard UI is English, so item.category
    //    arrives as e.g. "shoes"/"trainers", not the Dutch keys above). Sneakers/
    //    trainers lead the generic "shoes" list so a plain shoe lands there rather
    //    than in a niche sport category. The score() niche-penalty backs this up.
    "shoes":               ["sneakers", "trainers", "shoes", "loafers", "boat shoes"],
    "sneakers":            ["sneakers", "trainers", "sports shoes"],
    "trainers":            ["trainers", "sneakers", "sports shoes"],
    "boots":               ["boots", "ankle boots", "chelsea boots"],
    "heels":               ["heels", "pumps", "high heels"],
    "sandals":             ["sandals", "flip flops", "slippers"],
    "loafers":             ["loafers", "boat shoes", "moccasins"],
    // ── Legacy keys (backwards compat for existing saved items) ────
    // LET OP: hier mag alleen een sleutel staan die NIET meer in de
    // dashboard-keuzelijst voorkomt. JavaScript laat bij een dubbele sleutel
    // stilzwijgend de laatste winnen, en dit blok staat onderaan — dus een
    // sleutel die hierboven al bestaat wordt hier overschreven door de oude,
    // grovere hint. Dat was tot 27-08-2026 het geval voor sportkleding,
    // ondergoed en pakken (dames en heren): "ondergoed" kreeg ["underwear"]
    // in plaats van ["lingerie & nightwear", "socks & underwear"]. Die vijf
    // regels zijn weggehaald; test_vinted_categories bewaakt het nu.
    "schoenen":            ["sneakers", "trainers", "shoes", "loafers", "boots"],
    "truien / vesten":     ["jumpers", "cardigans", "knitwear"],
    "heren truien / vesten": ["jumpers", "sweaters", "cardigans", "knitwear"],
    "heren t-shirts / polo": ["t-shirts", "polo shirts"],
    "jassen | winter":     ["coats", "winter coats", "jackets"],
    "blouses en tunieken": ["blouses", "tunics", "shirts"],
    "polo's":              ["polo shirts", "polos"],
    "overhemden":          ["shirts"],
    "leggings":            ["leggings"],
    "badkleding":          ["swimwear", "swimsuits"],
    "heren broeken":       ["trousers", "pants", "chinos"],
    // ── Non-clothing (games, consoles, electronics) ───────────────
    // Vinted has "Video games & consoles" and (in some markets) "Electronics".
    // If a market lacks these leaves no row matches and fillCategoryVinted
    // returns false — safe (the user picks manually), never miscategorised.
    // ── Games (software) ──
    "games playstation 5":                ["playstation 5 games", "playstation 5", "video games", "games"],
    "games playstation 4":                ["playstation 4 games", "playstation 4", "video games", "games"],
    "games playstation 3":                ["playstation 3 games", "playstation 3", "video games", "games"],
    "games playstation 2":                ["playstation 2 games", "playstation 2", "video games", "games"],
    "games playstation 1":                ["playstation 1 games", "playstation 1", "video games", "games"],
    "games psp":                          ["psp games", "psp", "video games", "games"],
    "games ps vita":                      ["ps vita games", "ps vita", "video games", "games"],
    "games nintendo switch":              ["nintendo switch games", "nintendo switch", "video games", "games"],
    "games nintendo wii u":               ["wii u games", "wii u", "video games", "games"],
    "games nintendo wii":                 ["wii games", "wii", "video games", "games"],
    "games nintendo 3ds":                 ["3ds games", "3ds", "video games", "games"],
    "games nintendo ds":                  ["nintendo ds games", "nintendo ds", "video games", "games"],
    "games gamecube":                     ["gamecube games", "gamecube", "video games", "games"],
    "games nintendo 64":                  ["nintendo 64 games", "nintendo 64", "video games", "games"],
    "games snes":                         ["snes games", "snes", "video games", "games"],
    "games nes":                          ["nes games", "nes", "video games", "games"],
    "games gameboy":                      ["game boy games", "game boy", "video games", "games"],
    "games xbox series":                  ["xbox series games", "xbox series", "video games", "games"],
    "games xbox one":                     ["xbox one games", "xbox one", "video games", "games"],
    "games xbox 360":                     ["xbox 360 games", "xbox 360", "video games", "games"],
    "games xbox original":                ["xbox games", "xbox", "video games", "games"],
    "games pc":                           ["pc games", "pc", "video games", "games"],
    "games sega":                         ["sega games", "sega", "video games", "games"],
    "games atari":                        ["atari games", "atari", "video games", "games"],
    "games overige":                      ["video games", "games"],
    // ── Game consoles (hardware) ──
    "games console playstation 5":               ["playstation 5", "consoles", "game consoles"],
    "games console playstation 4":               ["playstation 4", "consoles", "game consoles"],
    "games console playstation 3":               ["playstation 3", "consoles", "game consoles"],
    "games console playstation 2":               ["playstation 2", "consoles", "game consoles"],
    "games console playstation 1":               ["playstation 1", "consoles", "game consoles"],
    "games console ps vita":                     ["ps vita", "consoles", "game consoles"],
    "games console psp":                         ["psp", "consoles", "game consoles"],
    "games console nintendo switch":             ["nintendo switch", "consoles", "game consoles"],
    "games console nintendo switch lite":        ["switch lite", "consoles", "game consoles"],
    "games console nintendo wii u":              ["wii u", "consoles", "game consoles"],
    "games console nintendo wii":                ["wii", "consoles", "game consoles"],
    "games console nintendo 3ds":                ["3ds", "consoles", "game consoles"],
    "games console nintendo ds":                 ["nintendo ds", "consoles", "game consoles"],
    "games console gamecube":                    ["gamecube", "consoles", "game consoles"],
    "games console nintendo 64":                 ["nintendo 64", "consoles", "game consoles"],
    "games console snes":                        ["snes", "consoles", "game consoles"],
    "games console nes":                         ["nes", "consoles", "game consoles"],
    "games console gameboy":                     ["game boy", "consoles", "game consoles"],
    "games console xbox series":                 ["xbox series", "consoles", "game consoles"],
    "games console xbox one":                    ["xbox one", "consoles", "game consoles"],
    "games console xbox 360":                    ["xbox 360", "consoles", "game consoles"],
    "games console xbox original":               ["xbox", "consoles", "game consoles"],
    "games console sega":                        ["sega", "consoles", "game consoles"],
    "games console atari":                       ["atari", "consoles", "game consoles"],
    "games console overige":                     ["consoles", "game consoles"],
    // ── Electronics ─ phones ──
    "electronics telefoon apple iphone":         ["iphone", "apple", "smartphones", "phones", "mobile phones"],
    "electronics telefoon samsung":              ["samsung", "smartphones", "phones", "mobile phones"],
    "electronics telefoon huawei":               ["huawei", "smartphones", "phones", "mobile phones"],
    "electronics telefoon sony":                 ["sony", "smartphones", "phones", "mobile phones"],
    "electronics telefoon nokia":                ["nokia", "smartphones", "phones", "mobile phones"],
    "electronics telefoon lg":                   ["lg", "smartphones", "phones", "mobile phones"],
    "electronics telefoon motorola":             ["motorola", "smartphones", "phones", "mobile phones"],
    "electronics telefoon htc":                  ["htc", "smartphones", "phones", "mobile phones"],
    "electronics telefoon blackberry":           ["blackberry", "smartphones", "phones", "mobile phones"],
    "electronics telefoon overige":              ["smartphones", "phones", "mobile phones"],
    // ── Audio, tv en foto ──
    "audio luidsprekers":                  ["speakers", "hi-fi", "audio"],
    "audio soundbars":                     ["soundbar", "speakers", "audio"],
    "audio koptelefoons":                  ["headphones", "audio"],
    "audio versterkers en receivers":      ["amplifier", "hi-fi", "audio"],
    "audio buizenversterkers":             ["amplifier", "hi-fi", "audio"],
    "audio tuners":                        ["tuner", "hi-fi", "audio"],
    "audio stereo sets":                   ["stereo", "hi-fi", "audio"],
    "audio home cinema sets":              ["home cinema", "speakers", "audio"],
    "audio platenspelers":                 ["turntable", "record player", "audio"],
    "audio cd spelers":                    ["cd player", "hi-fi", "audio"],
    "audio blu ray spelers":               ["blu-ray player", "dvd player"],
    "audio dvd spelers":                   ["dvd player"],
    "audio videospelers":                  ["vcr", "video player"],
    "audio cassettedecks":                 ["cassette deck", "tape deck", "audio"],
    "audio bandrecorders":                 ["reel to reel", "tape recorder", "audio"],
    "audio radio s":                       ["radio", "audio"],
    "audio walkmans en discmans":          ["walkman", "discman", "portable audio"],
    "audio mp3 spelers ipod":              ["ipod", "mp3 player"],
    "audio mp3 spelers overige":           ["mp3 player"],
    "audio mp4 spelers":                   ["mp4 player", "mp3 player"],
    "audio mp3 accessoires ipod":          ["ipod", "accessories"],
    "audio mp3 accessoires overige":       ["mp3 player", "accessories"],
    "audio mediaspelers":                  ["media player", "streaming"],
    "audio karaoke apparatuur":            ["karaoke", "audio"],
    "audio professionele audio en video":  ["pro audio", "audio"],
    "audio televisies":                    ["tv", "television"],
    "audio vintage televisies":            ["vintage tv", "television"],
    "audio televisiebeugels":              ["tv mount", "tv bracket"],
    "audio televisie accessoires":         ["tv accessories"],
    "audio afstandsbedieningen":           ["remote control"],
    "audio decoders en harddiskrecorders": ["decoder", "recorder"],
    "audio schotelantennes":               ["satellite dish", "antenna"],
    "audio audio en tv kabels":            ["cables", "audio"],
    "audio converters":                    ["converter", "adapter"],
    "audio opladers":                      ["charger"],
    "audio accu s en batterijen":          ["battery", "batteries"],
    "audio beamers":                       ["projector", "beamer"],
    "audio beamer accessoires":            ["projector", "accessories"],
    "audio projectieschermen":             ["projector screen"],
    "audio diaprojectors":                 ["slide projector", "projector"],
    "audio videobewaking":                 ["security camera", "camera"],
    "audio drones":                        ["drone", "camera"],
    "audio actiecamera s":                 ["action camera", "gopro", "camera"],
    "audio fotocamera s digitaal":         ["digital camera", "camera"],
    "audio fotocamera s analoog":          ["film camera", "analog camera", "camera"],
    "audio onderwatercamera s":            ["underwater camera", "camera"],
    "audio videocamera s digitaal":        ["camcorder", "video camera"],
    "audio videocamera s analoog":         ["camcorder", "video camera"],
    "audio lenzen en objectieven":         ["camera lens", "camera"],
    "audio filters":                       ["lens filter", "camera"],
    "audio flitsers":                      ["camera flash", "camera"],
    "audio statieven en balhoofden":       ["tripod", "camera"],
    "audio fototassen":                    ["camera bag", "bags"],
    "audio geheugenkaarten":               ["memory card", "sd card"],
    "audio fotografie accu s":             ["camera battery", "battery"],
    "audio fotostudio en toebehoren":      ["studio light", "photography"],
    "audio professionele fotoapparatuur":  ["photography", "camera"],
    "audio doka toebehoren":               ["darkroom", "photography"],
    "audio filmrollen":                    ["film roll", "35mm film"],
    "audio fotopapier":                    ["photo paper"],
    "audio fotolijsten":                   ["photo frame", "frames"],
    "audio digitale fotolijsten":          ["digital photo frame"],
    "audio fotoalbums en accessoires":     ["photo album"],
    "audio verrekijkers":                  ["binoculars"],
    "audio telescopen":                    ["telescope"],
    "audio microscopen":                   ["microscope"],
    "audio weerstations en barometers":    ["weather station", "barometer"],
    "audio overige audio tv en foto":      ["audio", "electronics"],
    // ── Sieraden, horloges en tassen ──────────────────────────────
    // These arrive from the dedicated "Jewellery, Watches & Bags" item type, so
    // the leaf is known exactly — no guessing from the title needed (that's what
    // ACCESSORY_TERMS below is for, and only for the coarse clothing "accessoires"
    // buckets). Vinted files these under Accessories per gender; the generic
    // fallbacks at the end of each list let score() land on whichever the market has.
    "sieraden horloges dames":    ["watches", "watch", "accessories"],
    "sieraden horloges heren":    ["watches", "watch", "accessories"],
    "sieraden horloges kinderen": ["watches", "watch", "accessories"],
    "sieraden horloges antiek":   ["watches", "watch", "accessories"],
    "sieraden smartwatch":        ["smartwatches", "watches", "watch"],
    "sieraden sporthorloge":      ["watches", "watch", "accessories"],
    "sieraden activity tracker":  ["smartwatches", "watches", "accessories"],
    "sieraden kettingen":         ["necklaces", "jewellery", "jewelry"],
    "sieraden kettinghangers":    ["necklaces", "pendants", "jewellery", "jewelry"],
    "sieraden armbanden":         ["bracelets", "jewellery", "jewelry"],
    "sieraden ringen":            ["rings", "jewellery", "jewelry"],
    "sieraden oorbellen":         ["earrings", "jewellery", "jewelry"],
    "sieraden bedels":            ["charms", "jewellery", "jewelry"],
    "sieraden broches":           ["brooches", "jewellery", "jewelry"],
    "sieraden enkelbandjes":      ["anklets", "bracelets", "jewellery", "jewelry"],
    "sieraden kindersieraden":    ["jewellery", "jewelry", "accessories"],
    "sieraden antiek":            ["jewellery", "jewelry", "accessories"],
    "sieraden damestassen":       ["handbags", "bags", "shoulder bags"],
    "sieraden schoudertassen":    ["shoulder bags", "handbags", "bags"],
    "sieraden rugtassen":         ["backpacks", "bags"],
    "sieraden reistassen":        ["travel bags", "weekend bags", "bags"],
    "sieraden sporttassen":       ["sports bags", "gym bags", "bags"],
    "sieraden koffers":           ["suitcases", "luggage", "travel bags", "bags"],
    "sieraden portemonnees":      ["wallets", "purses", "accessories"],
    "sieraden paraplus":          ["umbrellas", "accessories"],
    "sieraden zonnebril dames":   ["sunglasses", "glasses", "accessories"],
    "sieraden zonnebril heren":   ["sunglasses", "glasses", "accessories"],

    // Wonen, antiek/kunst en muziek. Deze groepen kwamen in augustus 2026 in het
    // dashboard erbij, maar kregen hier nooit een bestemming — 137 categorieen
    // lang. Gevolg: de categoriestap vond niets, mislukte stil (step() logt en
    // gaat door) en de advertentie ging zonder categorie naar Vinted.
    //
    // Vinted is bewust GEEN kleding-only platform in dit project — zie
    // backend/services/platformregels.py: Home, Elektronica, Boeken & multimedia,
    // Hobby's & verzamelen en Sport horen er gewoon bij. Deze artikelen zijn dus
    // echt te plaatsen en horen een hint te hebben.
    //
    // Let op wat deze waarden ZIJN: zoekwoorden die in Vinted's eigen
    // categoriezoekvak worden getypt (zie typeSearch), geen vaste categorie-ID's.
    // Een gewoon Engels zelfstandig naamwoord is daarom de juiste waarde, en een
    // hint die niets vindt is niet erger dan de lege lijst van hiervoor.
    "wonen tuinmeubel accessoires":                        ["garden furniture accessories", "garden"],
    "wonen parasols":                                      ["parasol", "garden"],
    "wonen tuinstoelen":                                   ["garden chair", "garden furniture"],
    "wonen tuintafels":                                    ["garden table", "garden furniture"],
    "wonen tuinsets en loungesets":                        ["garden furniture set", "garden furniture"],
    "wonen tuinbanken":                                    ["garden bench", "garden furniture"],
    "wonen ligbedden":                                     ["sun lounger", "garden furniture"],
    "wonen bloembakken en plantenbakken":                  ["planter", "garden"],
    "wonen bloempotten":                                   ["flower pot", "garden"],
    "wonen buitenverlichting":                             ["outdoor lighting", "lighting"],
    "wonen vuurkorven":                                    ["fire pit", "garden"],
    "wonen terrasverwarmers":                              ["patio heater", "garden"],
    "wonen partytenten":                                   ["party tent", "garden"],
    "wonen overkappingen":                                 ["gazebo", "garden"],
    "wonen schaduwdoeken":                                 ["shade sail", "garden"],
    "wonen zonneschermen":                                 ["awning", "garden"],
    "wonen hangmatten":                                    ["hammock", "garden"],
    "wonen picknicktafels":                                ["picnic table", "garden furniture"],
    "wonen gordijnen en lamellen":                         ["curtains", "home textiles"],
    "wonen barkrukken":                                    ["bar stool", "furniture"],
    "wonen stoelen":                                       ["chair", "furniture"],
    "wonen krukjes":                                       ["stool", "furniture"],
    "wonen fauteuils":                                     ["armchair", "furniture"],
    "wonen eettafels":                                     ["dining table", "furniture"],
    "wonen salontafels":                                   ["coffee table", "furniture"],
    "wonen bijzettafels":                                  ["side table", "furniture"],
    "wonen tapijten en kleden":                            ["rug", "home textiles"],
    "wonen kussens":                                       ["cushion", "home textiles"],
    "wonen plaids en woondekens":                          ["blanket", "home textiles"],
    "wonen vachten":                                       ["sheepskin", "home textiles"],
    "wonen beddengoed":                                    ["bedspread", "home textiles"],
    "wonen vazen":                                         ["vase", "home decor"],
    "wonen spiegels":                                      ["mirror", "home decor"],
    "wonen wanddecoraties":                                ["wall decor", "home decor"],
    "wonen kunstplanten":                                  ["artificial plant", "home decor"],
    "wonen tafellampen":                                   ["table lamp", "lighting"],
    "wonen vloerlampen":                                   ["floor lamp", "lighting"],
    "wonen hanglampen":                                    ["pendant light", "lighting"],
    "wonen wandlampen":                                    ["wall light", "lighting"],
    "wonen kandelaars en kaarsen":                         ["candle holder", "home decor"],
    "wonen tafelkleden":                                   ["tablecloth", "home textiles"],
    "wonen servies":                                       ["tableware", "dinnerware"],
    "wonen bestek":                                        ["cutlery", "flatware"],
    "wonen keukenbenodigdheden":                           ["kitchen utensil", "kitchenware"],
    "wonen potten en pannen":                              ["cookware", "pan"],
    "wonen tupperware":                                    ["food storage", "tupperware"],
    "wonen blikken":                                       ["tin", "storage box"],
    "wonen spaarpotten":                                   ["money box", "ornament"],
    "wonen retro":                                         ["retro", "home decor"],
    "wonen kinderkamer decoratie":                         ["nursery decor", "kids room"],
    "wonen overige huis en inrichting":                    ["home decor", "home"],
    "wonen kerst":                                         ["christmas decoration", "home decor"],
    "antiek curiosa en brocante":                          ["collectables", "antiques"],
    "antiek glas en kristal":                              ["crystal glassware", "antiques"],
    "kunst schilderijen klassiek":                         ["classical painting", "art"],
    "antiek vazen":                                        ["antique vase", "antiques"],
    "antiek keramiek en aardewerk":                        ["ceramics pottery", "antiques"],
    "antiek overige antiek":                               ["antiques", "collectables"],
    "antiek woonaccessoires":                              ["home accessories", "antiques"],
    "antiek porselein":                                    ["porcelain", "antiques"],
    "antiek servies los":                                  ["tableware", "antiques"],
    "kunst beelden en houtsnijwerken":                     ["sculpture", "art"],
    "antiek meubels stoelen en banken":                    ["antique chair", "furniture"],
    "antiek lampen":                                       ["antique lamp", "lighting"],
    "kunst schilderijen modern":                           ["modern painting", "art"],
    "antiek wandborden en tegels":                         ["decorative tile", "antiques"],
    "kunst etsen en gravures":                             ["etching", "art"],
    "antiek koper en brons":                               ["brass bronze", "antiques"],
    "antiek bestek":                                       ["cutlery", "tableware"],
    "antiek boeken en bijbels":                            ["antique book", "books"],
    "antiek klokken":                                      ["antique clock", "antiques"],
    "antiek meubels kasten":                               ["antique cabinet", "furniture"],
    "antiek speelgoed":                                    ["antique toy", "toys"],
    "kunst niet westerse kunst":                           ["tribal art", "art"],
    "antiek schalen":                                      ["bowl", "tableware"],
    "antiek meubels tafels":                               ["antique table", "furniture"],
    "antiek gereedschap en instrumenten":                  ["antique tools", "antiques"],
    "kunst schilderijen abstract":                         ["abstract painting", "art"],
    "antiek religie":                                      ["religious antique", "antiques"],
    "kunst designobjecten":                                ["design object", "art"],
    "antiek emaille":                                      ["enamelware", "antiques"],
    "antiek goud en zilver":                               ["silverware", "antiques"],
    "kunst litho s en zeefdrukken":                        ["lithograph", "art"],
    "kunst tekeningen en foto s":                          ["drawing", "art"],
    "antiek keukenbenodigdheden":                          ["kitchenware", "antiques"],
    "antiek servies compleet":                             ["dinner service", "tableware"],
    "antiek kandelaars":                                   ["candlestick", "home decor"],
    "antiek spiegels":                                     ["antique mirror", "home decor"],
    "antiek tin":                                          ["pewter", "antiques"],
    "antiek kleden en textiel":                            ["antique textile", "home textiles"],
    "kunst overige kunst":                                 ["art"],
    "antiek kantoor en zakelijk":                          ["vintage office", "antiques"],
    "antiek schoolplaten":                                 ["school poster", "antiques"],
    "antiek kleding en accessoires":                       ["vintage clothing", "clothing"],
    "antiek naaimachines":                                 ["sewing machine", "antiques"],
    "antiek tv s en audio":                                ["vintage audio", "electronics"],
    "antiek meubels bedden":                               ["antique bed", "furniture"],
    "muziek accordeons":                                   ["accordion", "musical instrument"],
    "muziek behuizingen en koffers":                       ["instrument case", "music accessories"],
    "muziek blaasinstrumenten blokfluiten":                ["recorder flute", "wind instrument"],
    "muziek blaasinstrumenten didgeridoos":                ["didgeridoo", "wind instrument"],
    "muziek blaasinstrumenten dwarsfluiten en piccolo's":  ["flute", "wind instrument"],
    "muziek blaasinstrumenten hobo's":                     ["oboe", "wind instrument"],
    "muziek blaasinstrumenten hoorns":                     ["french horn", "brass instrument"],
    "muziek blaasinstrumenten klarinetten":                ["clarinet", "wind instrument"],
    "muziek blaasinstrumenten mondharmonica's":            ["harmonica", "wind instrument"],
    "muziek blaasinstrumenten overige":                    ["wind instrument", "musical instrument"],
    "muziek blaasinstrumenten saxofoons":                  ["saxophone", "wind instrument"],
    "muziek blaasinstrumenten trombones":                  ["trombone", "brass instrument"],
    "muziek blaasinstrumenten trompetten":                 ["trumpet", "brass instrument"],
    "muziek blaasinstrumenten tuba's":                     ["tuba", "brass instrument"],
    "muziek bladmuziek":                                   ["sheet music", "music"],
    "muziek dj-sets en draaitafels":                       ["turntable", "dj equipment"],
    "muziek draaiorgels":                                  ["barrel organ", "musical instrument"],
    "muziek drumcomputers":                                ["drum machine", "music equipment"],
    "muziek drumstellen en slagwerk":                      ["drum kit", "musical instrument"],
    "muziek effecten":                                     ["effects pedal", "music equipment"],
    "muziek instrumenten onderdelen":                      ["instrument parts", "music accessories"],
    "muziek instrumenten toebehoren":                      ["instrument accessories", "music accessories"],
    "muziek kabels en stekkers":                           ["audio cable", "music accessories"],
    "muziek keyboards":                                    ["keyboard", "musical instrument"],
    "muziek licht en laser":                               ["stage light", "music equipment"],
    "muziek mengpanelen":                                  ["mixer", "music equipment"],
    "muziek microfoons":                                   ["microphone", "music equipment"],
    "muziek midi-apparatuur":                              ["midi controller", "music equipment"],
    "muziek orgels":                                       ["organ", "keyboard instrument"],
    "muziek orkestbanden":                                 ["backing track", "music"],
    "muziek overige muziek en instrumenten":               ["musical instrument", "music"],
    "muziek artiesten en merchandise":                     ["music", "poster"],
    "hobby kledingapplicaties en strijkemblemen":          ["patches", "sewing"],
    "hobby borduren":                                      ["embroidery kit", "needlecraft"],
    "hobby breien en haken":                               ["wool & yarn", "knitting"],
    "muziek percussie":                                    ["percussion", "musical instrument"],
    "muziek piano's":                                      ["piano", "keyboard instrument"],
    "muziek samplers":                                     ["sampler", "music equipment"],
    "muziek snaarinstrumenten banjo's":                    ["banjo", "string instrument"],
    "muziek snaarinstrumenten gitaren akoestisch":         ["acoustic guitar", "guitar"],
    "muziek snaarinstrumenten gitaren bas":                ["bass guitar", "guitar"],
    "muziek snaarinstrumenten gitaren elektrisch":         ["electric guitar", "guitar"],
    "muziek snaarinstrumenten harpen":                     ["harp", "string instrument"],
    "muziek snaarinstrumenten klavecimbels":               ["harpsichord", "keyboard instrument"],
    "muziek snaarinstrumenten mandolines":                 ["mandolin", "string instrument"],
    "muziek snaarinstrumenten overige":                    ["string instrument", "musical instrument"],
    "muziek soundmodules":                                 ["sound module", "music equipment"],
    "muziek standaards":                                   ["instrument stand", "music accessories"],
    "muziek strijkinstrumenten cello's":                   ["cello", "string instrument"],
    "muziek strijkinstrumenten contrabassen":              ["double bass", "string instrument"],
    "muziek strijkinstrumenten overige":                   ["string instrument", "musical instrument"],
    "muziek strijkinstrumenten violen en altviolen":       ["violin", "string instrument"],
    "muziek synthesizers":                                 ["synthesizer", "music equipment"],
    "muziek theaterbelichting":                            ["stage lighting", "music equipment"],
    "muziek versterkers bas en gitaar":                    ["guitar amplifier", "music equipment"],
    "muziek versterkers keyboard, monitor en pa":          ["pa amplifier", "music equipment"],
    // ── Boeken, speelgoed, fietsen, witgoed, klussen, computers, sport (24-09-2026) ──
    // Alleen de terugval: deze sleutels lopen eerst de boom af via V_PAD hieronder.
    "boeken gezondheid en voeding": ["non-fiction", "books"],
    "boeken kookboeken": ["non-fiction", "books"],
    "boeken geschiedenis regio": ["non-fiction", "books"],
    "boeken geschiedenis vaderland": ["non-fiction", "books"],
    "boeken geschiedenis wereld": ["non-fiction", "books"],
    "boeken historische romans": ["fiction", "books"],
    "boeken oorlog en militair": ["non-fiction", "books"],
    "boeken politiek en maatschappij": ["non-fiction", "books"],
    "boeken baby s en peuters": ["babies & toddlers", "kids & young adults"],
    "boeken kleuters": ["kids", "kids & young adults"],
    "boeken jeugd onder 10 jaar": ["kids", "kids & young adults"],
    "boeken jeugd 10 tot 12 jaar": ["kids", "kids & young adults"],
    "boeken jeugd 13 jaar en ouder": ["young adults", "kids & young adults"],
    "boeken film tv en media": ["non-fiction", "books"],
    "boeken architectuur": ["non-fiction", "books"],
    "boeken beeldend": ["non-fiction", "books"],
    "boeken dans en theater": ["non-fiction", "books"],
    "boeken fotografie en design": ["non-fiction", "books"],
    "boeken muziek": ["non-fiction", "books"],
    "boeken avontuur en actie": ["fiction", "books"],
    "boeken chicklit": ["fiction", "books"],
    "boeken detectives": ["fiction", "books"],
    "boeken literatuur": ["fiction", "books"],
    "boeken romans": ["fiction", "books"],
    "boeken fantasy": ["fiction", "books"],
    "boeken science fiction": ["fiction", "books"],
    "boeken sprookjes en fabels": ["fiction", "books"],
    "boeken thrillers": ["fiction", "books"],
    "boeken advies hulp en training": ["non-fiction", "books"],
    "boeken economie en marketing": ["non-fiction", "books"],
    "boeken encyclopedieen": ["non-fiction", "books"],
    "boeken esoterie en spiritualiteit": ["non-fiction", "books"],
    "boeken filosofie": ["non-fiction", "books"],
    "boeken godsdienst en theologie": ["non-fiction", "books"],
    "boeken informatica en computer": ["non-fiction", "books"],
    "boeken psychologie": ["non-fiction", "books"],
    "boeken schoolboeken": ["textbooks & study materials", "books"],
    "boeken studie en cursus": ["textbooks & study materials", "books"],
    "boeken techniek": ["non-fiction", "books"],
    "boeken wetenschap": ["non-fiction", "books"],
    "boeken zwangerschap en opvoeding": ["non-fiction", "books"],
    "boeken auto s boeken": ["non-fiction", "books"],
    "boeken auto s folders": ["non-fiction", "books"],
    "boeken auto s handleidingen": ["non-fiction", "books"],
    "boeken dieren en huisdieren": ["non-fiction", "books"],
    "boeken hobby en vrije tijd": ["non-fiction", "books"],
    "boeken mode": ["non-fiction", "books"],
    "boeken motoren": ["non-fiction", "books"],
    "boeken motoren handleidingen": ["non-fiction", "books"],
    "boeken natuur": ["non-fiction", "books"],
    "boeken sportboeken": ["non-fiction", "books"],
    "boeken vervoer en transport": ["non-fiction", "books"],
    "boeken wonen en tuinieren": ["non-fiction", "books"],
    "boeken stripboeken": ["comics, manga & graphic novels", "books"],
    "boeken comics": ["comics, manga & graphic novels", "books"],
    "boeken reisgidsen": ["non-fiction", "books"],
    "boeken reisverhalen": ["non-fiction", "books"],
    "boeken streekboeken en streekromans": ["fiction", "books"],
    "boeken taal duits": ["textbooks & study materials", "books"],
    "boeken taal engels": ["textbooks & study materials", "books"],
    "boeken taal frans": ["textbooks & study materials", "books"],
    "boeken taal spaans": ["textbooks & study materials", "books"],
    "boeken taal overige talen": ["textbooks & study materials", "books"],
    "boeken woordenboeken": ["non-fiction", "books"],
    "boeken antieke boeken en bijbels": ["non-fiction", "books"],
    "boeken atlassen en landkaarten": ["non-fiction", "books"],
    "boeken biografieen": ["non-fiction", "books"],
    "boeken boekenweekgeschenken": ["fiction", "books"],
    "boeken catalogussen en folders": ["non-fiction", "books"],
    "boeken essays en columns": ["non-fiction", "books"],
    "boeken gedichten en poezie": ["fiction", "books"],
    "boeken humor": ["non-fiction", "books"],
    "boeken partijen": ["books", "books & media"],
    "boeken prentenboeken en plaatjesalbums": ["kids", "kids & young adults"],
    "boeken tijdschriften en kranten": ["magazines", "books & media"],
    "boeken overige boeken": ["books", "books & media"],
    "speelgoed actiefiguren": ["figures", "toy figures & accessories"],
    "speelgoed babyspeelgoed": ["baby activities & toys", "toys"],
    "speelgoed badspeelgoed": ["bath toys", "baby activities & toys"],
    "speelgoed bouwstenen": ["blocks & building toys", "toys"],
    "speelgoed duplo en lego": ["blocks & building toys", "toys"],
    "speelgoed educatief en creatief": ["educational toys", "toys"],
    "speelgoed fisher-price": ["baby activities & toys", "toys"],
    "speelgoed houten speelgoed": ["toys", "kids"],
    "speelgoed kinderpuzzels": ["puzzles", "hobbies & collectables"],
    "speelgoed knuffels en pluche": ["soft toys & stuffed animals", "toys"],
    "speelgoed my little pony": ["figures", "toy figures & accessories"],
    "speelgoed playmobil": ["playsets", "toy figures & accessories"],
    "speelgoed poppen": ["dolls", "dolls & accessories"],
    "speelgoed poppenhuizen": ["dollhouses", "dolls & accessories"],
    "speelgoed racebanen": ["tracks & garages", "toy cars, trains & other vehicles"],
    "speelgoed speelgoedvoertuigen": ["toy cars, trains & other vehicles", "toys"],
    "speelgoed speelkeukens": ["toy kitchens", "dress up & pretend play"],
    "speelgoed speelkleden": ["baby gyms & activity mats", "baby activities & toys"],
    "speelgoed speeltafels": ["activity centres & baby walkers", "baby activities & toys"],
    "speelgoed speeltenten": ["play tents & tunnels", "dress up & pretend play"],
    "speelgoed thomas de trein": ["trains", "toy cars, trains & other vehicles"],
    "speelgoed voetbaltafels": ["table football tables", "table football"],
    "speelgoed vtech": ["electronic toys", "toys"],
    "speelgoed overig binnenspeelgoed": ["toys", "kids"],
    "speelgoed actiespeelgoed": ["outdoor & sports toys", "toys"],
    "speelgoed los buitenspeelgoed": ["outdoor & sports toys", "toys"],
    "speelgoed opblaasfiguren": ["beach & water toys", "outdoor & sports toys"],
    "speelgoed sleeen": ["sledging", "winter sports"],
    "speelgoed steps": ["scooters", "skateboards & scooters"],
    "speelgoed trampolines": ["outdoor trampolines", "casual sports & games"],
    "speelgoed voertuigen en loopfietsen": ["kids' bikes", "cycling"],
    "speelgoed zandbakken": ["sandpits & water tables", "outdoor & sports toys"],
    "speelgoed zwembaden": ["swimming pools", "spas, pools & equipment"],
    "speelgoed denksport en puzzels": ["puzzles", "hobbies & collectables"],
    "speelgoed bordspellen": ["board games", "hobbies & collectables"],
    "speelgoed kaartspellen": ["board games", "hobbies & collectables"],
    "speelgoed overige gezelschapsspellen": ["board games", "hobbies & collectables"],
    "speelgoed wargaming": ["tabletop & miniature gaming", "hobbies & collectables"],
    "speelgoed magic the gathering": ["trading cards", "hobbies & collectables"],
    "speelgoed pokemon": ["trading cards", "hobbies & collectables"],
    "speelgoed yu-gi-oh": ["trading cards", "hobbies & collectables"],
    "speelgoed overige verzamelkaartspellen": ["trading cards", "hobbies & collectables"],
    "speelgoed radiografisch auto s": ["remote control toys", "electronic toys"],
    "speelgoed radiografisch helikopters en quadcopters": ["remote control toys", "electronic toys"],
    "speelgoed radiografisch vliegtuigen": ["remote control toys", "electronic toys"],
    "speelgoed radiografisch overige": ["remote control toys", "electronic toys"],
    "speelgoed modelauto s schaal 1 5 tot 1 12": ["cars", "toy cars, trains & other vehicles"],
    "speelgoed modelauto s schaal 1 18": ["cars", "toy cars, trains & other vehicles"],
    "speelgoed modelauto s schaal 1 24": ["cars", "toy cars, trains & other vehicles"],
    "speelgoed modelauto s schaal 1 32": ["cars", "toy cars, trains & other vehicles"],
    "speelgoed modelauto s schaal 1 43": ["cars", "toy cars, trains & other vehicles"],
    "speelgoed modelauto s schaal 1 50": ["cars", "toy cars, trains & other vehicles"],
    "speelgoed modelauto s schaal 1 87": ["cars", "toy cars, trains & other vehicles"],
    "speelgoed modelauto s overige schalen": ["cars", "toy cars, trains & other vehicles"],
    "speelgoed modeltreinen h0": ["trains", "toy cars, trains & other vehicles"],
    "speelgoed modeltreinen n-spoor": ["trains", "toy cars, trains & other vehicles"],
    "speelgoed modeltreinen overige schalen": ["trains", "toy cars, trains & other vehicles"],
    "fietsen bakfietsen": ["cargo bikes", "bikes"],
    "fietsen crossfietsen en bmx": ["bmx bikes", "bikes"],
    "fietsen cruisers en lowriders": ["other bikes", "bikes"],
    "fietsen driewielfietsen": ["other bikes", "bikes"],
    "fietsen eenwielers": ["other bikes", "bikes"],
    "fietsen elektrische fietsen": ["electric bikes", "cycling"],
    "fietsen ligfietsen": ["other bikes", "bikes"],
    "fietsen mountainbikes en atb": ["mountain bikes", "bikes"],
    "fietsen oldtimers": ["other bikes", "bikes"],
    "fietsen racefietsen": ["road bikes", "bikes"],
    "fietsen tandems": ["other bikes", "bikes"],
    "fietsen vouwfietsen": ["folding bikes", "bikes"],
    "fietsen damesfietsen": ["city bikes", "bikes"],
    "fietsen moederfietsen": ["city bikes", "bikes"],
    "fietsen omafietsen": ["city bikes", "bikes"],
    "fietsen sportfietsen dames": ["hybrid bikes", "bikes"],
    "fietsen herenfietsen": ["city bikes", "bikes"],
    "fietsen sportfietsen heren": ["hybrid bikes", "bikes"],
    "fietsen driewielers": ["tricycles", "kids' bikes"],
    "fietsen jongensfietsen": ["kids' bikes"],
    "fietsen kinderfietsjes": ["kids' bikes"],
    "fietsen meisjesfietsen": ["kids' bikes"],
    "fietsen aanhangers en karren": ["bike trailers", "cycling"],
    "fietsen bagagedragers": ["bike pannier racks", "cycling accessories & tools"],
    "fietsen buggydragers": ["other bike accessories", "cycling accessories & tools"],
    "fietsen fietsaccu s": ["other bike parts", "bike parts"],
    "fietsen fietsbellen": ["bike bells & horns", "cycling accessories & tools"],
    "fietsen fietscomputers": ["other bike accessories", "cycling accessories & tools"],
    "fietsen fietsendragers": ["car bike racks", "cycling accessories & tools"],
    "fietsen fietsenrekken": ["bike stands & wall-mounts", "cycling accessories & tools"],
    "fietsen fietsgereedschap": ["bike tools", "cycling accessories & tools"],
    "fietsen fietshelmen": ["bike helmets", "cycling"],
    "fietsen fietsmanden": ["bike baskets", "cycling accessories & tools"],
    "fietsen fietsonderdelen": ["bike parts", "cycling"],
    "fietsen fietspompen": ["bike pumps", "cycling accessories & tools"],
    "fietsen fietssloten": ["bike locks", "cycling accessories & tools"],
    "fietsen fietsstoeltjes": ["kids' bike seats", "cycling"],
    "fietsen fietstassen": ["panniers & bike bags", "cycling accessories & tools"],
    "fietsen fietsverlichting": ["bike lights", "cycling accessories & tools"],
    "fietsen overige fietsaccessoires": ["other bike accessories", "cycling accessories & tools"],
    "fietsen overige fietsen": ["other bikes", "bikes"],
    "witgoed airco s": ["air conditioners", "heating, cooling & air"],
    "witgoed luchtbehandelingsapparatuur": ["heating, cooling & air", "household care"],
    "witgoed stofzuigers": ["vacuum cleaners", "vacuums & cleaning"],
    "witgoed stoomapparaten": ["steam cleaners", "vacuums & cleaning"],
    "witgoed strijkijzers en strijkplanken": ["irons & garment care", "household care"],
    "witgoed ventilatoren": ["fans", "heating, cooling & air"],
    "witgoed was-droogcombinaties": ["washing machines", "large appliances"],
    "witgoed wasdrogers": ["tumble dryers", "large appliances"],
    "witgoed wasmachines": ["washing machines", "large appliances"],
    "witgoed waterontharders": ["speciality large appliances", "large appliances"],
    "witgoed afzuigkappen": ["cooker hoods", "large appliances"],
    "witgoed airfryers": ["fryers", "small kitchen appliances"],
    "witgoed blenders": ["blenders", "blenders, mixers & food processors"],
    "witgoed broodbakmachines": ["speciality appliances", "small kitchen appliances"],
    "witgoed broodroosters": ["toasters", "small kitchen appliances"],
    "witgoed bruiswatermachines": ["soda makers", "water & drink dispensers"],
    "witgoed contactgrills": ["electric grills & griddles", "small kitchen appliances"],
    "witgoed eierkokers": ["speciality appliances", "small kitchen appliances"],
    "witgoed fonduesets": ["speciality appliances", "small kitchen appliances"],
    "witgoed fornuizen": ["ovens & cookers", "large appliances"],
    "witgoed frituurpannen": ["fryers", "small kitchen appliances"],
    "witgoed gourmetstellen": ["electric grills & griddles", "small kitchen appliances"],
    "witgoed grillplaten": ["electric grills & griddles", "small kitchen appliances"],
    "witgoed ijsmachines": ["speciality appliances", "small kitchen appliances"],
    "witgoed juicers": ["juicers", "small kitchen appliances"],
    "witgoed keukenmixers": ["blenders, mixers & food processors", "small kitchen appliances"],
    "witgoed koelkasten en ijskasten": ["fridges", "large appliances"],
    "witgoed koffiezetapparaten": ["coffee, tea & espresso making", "small kitchen appliances"],
    "witgoed koffiemachine-accessoires": ["coffee, tea & espresso tools", "coffee, tea & espresso making"],
    "witgoed kookplaten": ["ovens & cookers", "large appliances"],
    "witgoed magnetrons": ["microwaves", "small kitchen appliances"],
    "witgoed melkopschuimers": ["milk frothers", "coffee, tea & espresso making"],
    "witgoed ovens": ["ovens & cookers", "large appliances"],
    "witgoed rijstkokers": ["speciality appliances", "small kitchen appliances"],
    "witgoed slowcookers": ["speciality appliances", "small kitchen appliances"],
    "witgoed thuistaps": ["drink dispensers", "water & drink dispensers"],
    "witgoed vaatwasmachines": ["dishwashers", "large appliances"],
    "witgoed vriezers en diepvrieskisten": ["freezers", "large appliances"],
    "witgoed wafelijzers": ["speciality appliances", "small kitchen appliances"],
    "witgoed waterkoelers": ["drink dispensers", "water & drink dispensers"],
    "witgoed waterkokers": ["kettles", "small kitchen appliances"],
    "witgoed onderdelen en toebehoren": ["large appliance parts & accessories", "large appliances"],
    "witgoed persoonlijke verzorgingsapparatuur": ["beauty & personal care electronics", "electronics"],
    "witgoed weegschalen": ["personal scales", "beauty & personal care electronics"],
    "witgoed wekkers": ["clocks", "home accessories"],
    "klussen gereedschapskisten": ["tool boxes", "tool carrying & storage"],
    "klussen handgereedschap": ["hand tools", "tools & diy"],
    "klussen ladders en trappen": ["ladders", "workshop & worksite equipment"],
    "klussen meetapparatuur": ["measuring tools", "tools & diy"],
    "klussen werkbanken": ["workbenches", "workshop & worksite equipment"],
    "klussen boormachines": ["drills", "power tools"],
    "klussen compressors": ["air compressors", "power tools"],
    "klussen draaibanken": ["lathes", "power tools"],
    "klussen freesmachines": ["routers", "power tools"],
    "klussen hogedrukreinigers": ["pressure washers", "outdoor power tools"],
    "klussen lieren en takels": ["winches", "power tools"],
    "klussen onderdelen machines": ["tool accessories", "tools & diy"],
    "klussen schaafmachines": ["planers", "power tools"],
    "klussen schuurmachines": ["sanders", "power tools"],
    "klussen slijpmachines": ["grinders", "power tools"],
    "klussen zaagmachines": ["power saws", "power tools"],
    "klussen hang- en sluitwerk": ["hardware", "tools & diy"],
    "klussen zeil en folie": ["tarpaulins", "painting tools & accessories"],
    "klussen alarmsystemen": ["smart home & security", "tools & diy"],
    "klussen sanitair": ["bathroom fixtures", "hardware"],
    "klussen schildersmaterialen": ["painting tools & accessories", "tools & diy"],
    "klussen bouwverlichting": ["work lights", "workshop & worksite equipment"],
    "klussen verwarming en radiatoren": ["heaters & radiators", "heating, cooling & air"],
    "klussen gehoorbeschermers": ["hearing protection", "protective gear"],
    "klussen laskappen": ["face shields", "protective gear"],
    "klussen veiligheidsbrillen": ["safety glasses", "protective gear"],
    "klussen veiligheidshelmen": ["hard hats", "protective gear"],
    "computers barebones": ["desktop computers", "computers & accessories"],
    "computers computerbehuizingen": ["computer cases", "computer parts & components"],
    "computers computerkoelers": ["computer cooling & fans", "computer parts & components"],
    "computers geheugenkaartlezers": ["memory card readers", "computer accessories"],
    "computers geluidskaarten": ["internal sound cards", "computer parts & components"],
    "computers harde schijven": ["internal storage devices", "computer parts & components"],
    "computers interne voedingen": ["computer power supplies", "computer parts & components"],
    "computers moederborden": ["motherboards", "computer parts & components"],
    "computers nas": ["other computer accessories", "computer accessories"],
    "computers netwerkkaarten": ["network adaptors", "networking devices"],
    "computers processors": ["cpus & processors", "computer parts & components"],
    "computers ram geheugen": ["ram units", "computer parts & components"],
    "computers serverkasten": ["computer cases", "computer parts & components"],
    "computers videokaarten": ["graphics cards", "computer parts & components"],
    "computers apple desktops": ["desktop computers", "computers & accessories"],
    "computers desktop pc s": ["desktop computers", "computers & accessories"],
    "computers servers": ["desktop computers", "computers & accessories"],
    "computers vintage computers": ["desktop computers", "computers & accessories"],
    "computers laptop accu s": ["laptop replacement parts", "computer parts & components"],
    "computers apple macbooks": ["laptops", "computers & accessories"],
    "computers chromebooks": ["laptops", "computers & accessories"],
    "computers laptophoezen": ["laptop bags & cases", "laptop accessories"],
    "computers laptop-opladers": ["laptop chargers", "laptop accessories"],
    "computers laptopstandaarden": ["laptop stands", "laptop accessories"],
    "computers laptoptafels": ["laptop stands", "laptop accessories"],
    "computers laptoptassen": ["laptop bags & cases", "laptop accessories"],
    "computers windows laptops": ["laptops", "computers & accessories"],
    "computers accesspoints": ["networking devices", "computers & accessories"],
    "computers isdn en adsl": ["modems", "networking devices"],
    "computers netwerk switches": ["networking devices", "computers & accessories"],
    "computers pc- en netwerkkabels": ["cables", "other devices & accessories"],
    "computers powerlines": ["network adaptors", "networking devices"],
    "computers wifi-versterkers": ["network repeaters", "networking devices"],
    "computers beschrijfbare discs": ["cd, dvd & blu-ray discs", "blank media"],
    "computers usb sticks": ["usb flash drives", "blank media"],
    "computers labelprinters": ["label printers", "printers & accessories"],
    "computers pocketprinters": ["photo printers", "printers & accessories"],
    "computers printers": ["printers & accessories", "computers & accessories"],
    "computers printerbenodigdheden": ["printers & accessories", "computers & accessories"],
    "computers 3d printers": ["3d printers", "3d printing & scanning"],
    "computers 3d-printerbenodigheden": ["3d printing & scanning", "other devices & accessories"],
    "computers scanners": ["scanners", "scanners & accessories"],
    "computers capture cards": ["video capture & tv tuner cards", "computer parts & components"],
    "computers dockingstations": ["docking stations & usb hubs", "computers & accessories"],
    "computers headsets": ["headphones & earbuds", "audio, headphones & hi-fi"],
    "computers joysticks": ["controllers", "video games & consoles"],
    "computers monitoren": ["monitors", "monitors & accessories"],
    "computers muismatten": ["mouse pads", "computers & accessories"],
    "computers muizen": ["mice", "computers & accessories"],
    "computers noodvoedingen ups": ["batteries & power supplies", "other devices & accessories"],
    "computers optische drives": ["internal storage devices", "computer parts & components"],
    "computers pc speakers": ["computer speakers", "computers & accessories"],
    "computers presenters": ["other computer accessories", "computer accessories"],
    "computers routers en modems": ["networking devices", "computers & accessories"],
    "computers toetsenborden": ["keyboards", "keyboards & accessories"],
    "computers webcams": ["webcams", "computers & accessories"],
    "computers android tablets": ["tablets", "tablets, e-readers & accessories"],
    "computers apple ipads": ["tablets", "tablets, e-readers & accessories"],
    "computers e-readers": ["e-readers", "tablets, e-readers & accessories"],
    "computers tablet-hoezen": ["tablet cases & folios", "accessories"],
    "computers tekentablets": ["touch & stylus pads", "computers & accessories"],
    "computers windows tablets": ["tablets", "tablets, e-readers & accessories"],
    "sportartikelen badminton": ["badminton", "racket sports"],
    "sportartikelen basketbal": ["basketball", "team sports"],
    "sportartikelen bowlen": ["tenpin bowling", "casual sports & games"],
    "sportartikelen golf": ["golf", "sports"],
    "sportartikelen handbal": ["handball", "team sports"],
    "sportartikelen hockey": ["field hockey", "team sports"],
    "sportartikelen honkbal en softbal": ["baseball & softball", "team sports"],
    "sportartikelen korfbal": ["other team sports equipment", "team sports"],
    "sportartikelen padel": ["padel", "racket sports"],
    "sportartikelen rugby": ["rugby", "team sports"],
    "sportartikelen squash": ["squash", "racket sports"],
    "sportartikelen tafeltennis": ["table tennis", "racket sports"],
    "sportartikelen tennis": ["tennis", "racket sports"],
    "sportartikelen voetbal": ["football", "team sports"],
    "sportartikelen volleybal": ["volleyball", "team sports"],
    "sportartikelen fitnessapparatuur": ["exercise machines", "fitness, running & yoga"],
    "sportartikelen fitnessmaterialen": ["strength training", "fitness, running & yoga"],
    "sportartikelen turnen": ["home fitness accessories", "fitness, running & yoga"],
    "sportartikelen yoga en pilates": ["yoga & pilates equipment", "fitness, running & yoga"],
    "sportartikelen bergsport en wandelen": ["outdoor sports", "sports"],
    "sportartikelen klimsport": ["climbing & bouldering", "outdoor sports"],
    "sportartikelen loopsport en atletiek": ["running", "fitness, running & yoga"],
    "sportartikelen skateboarden": ["skateboards & scooters", "sports"],
    "sportartikelen wielrennen": ["cycling accessories & tools", "cycling"],
    "sportartikelen biljarten en poolen": ["pool & snooker", "casual sports & games"],
    "sportartikelen darts": ["darts equipment", "casual sports & games"],
    "sportartikelen handboogschieten": ["other outdoor sports accessories", "outdoor sports"],
    "sportartikelen paardrijkleding": ["equestrian", "sports"],
    "sportartikelen vliegeren": ["kites & rockets", "outdoor & sports toys"],
    "sportartikelen bidons": ["water bottles", "fitness, running & yoga"],
    "sportartikelen hartslagmeters": ["fitness trackers", "wearables"],
    "sportartikelen hoelahoeps": ["weighted hoops", "home fitness accessories"],
    "sportartikelen springtouwen": ["skipping ropes", "home fitness accessories"],
    "sportartikelen boksen": ["boxing & martial arts", "sports"],
    "sportartikelen vechtsporten en zelfverdediging": ["boxing & martial arts", "sports"],
    "sportartikelen duiken": ["swimming", "water sports"],
    "sportartikelen golfsurfen": ["surfboards", "water sports"],
    "sportartikelen kitesurfen": ["kitesurf boards", "water sports"],
    "sportartikelen snorkelen": ["swimming", "water sports"],
    "sportartikelen suppen": ["stand-up paddle boards", "water sports"],
    "sportartikelen wakeboarden": ["wakeboards", "water sports"],
    "sportartikelen waterpolo": ["water sports accessories", "water sports"],
    "sportartikelen waterski s": ["water skis", "water sports"],
    "sportartikelen windsurfen": ["water sports accessories", "water sports"],
    "sportartikelen wingsurfen": ["water sports accessories", "water sports"],
    "sportartikelen massageproducten": ["massage tools", "beauty & personal care electronics"],
    "sportartikelen sauna": ["saunas", "spas, pools & equipment"],
    "sportartikelen ijshockey": ["ice hockey", "winter sports"],
    "sportartikelen skien en langlaufen": ["ski equipment", "winter sports"],
    "sportartikelen snowboarden": ["snowboard equipment", "winter sports"],
    "games accessoires nintendo console": ["accessories", "video games & consoles"],
    "games accessoires nintendo portable": ["accessories", "video games & consoles"],
    "games accessoires playstation console": ["accessories", "video games & consoles"],
    "games accessoires playstation portable": ["accessories", "video games & consoles"],
    "games accessoires xbox": ["accessories", "video games & consoles"],
    "games accessoires overige": ["accessories", "video games & consoles"],
    "games controllers nintendo": ["controllers", "video games & consoles"],
    "games controllers playstation": ["controllers", "video games & consoles"],
    "games controllers xbox": ["controllers", "video games & consoles"],
    "games virtual reality": ["virtual reality", "video games & consoles"],
    "electronics telefoon sagem": ["mobile phones", "mobile phones & communication"],
    "electronics telefoon siemens": ["mobile phones", "mobile phones & communication"],
    "electronics telefoon pda s": ["pdas", "tablets, e-readers & accessories"],
    "electronics hoesjes apple iphone": ["mobile phone cases", "mobile phone parts & accessories"],
    "electronics hoesjes blackberry": ["mobile phone cases", "mobile phone parts & accessories"],
    "electronics hoesjes htc": ["mobile phone cases", "mobile phone parts & accessories"],
    "electronics hoesjes nokia": ["mobile phone cases", "mobile phone parts & accessories"],
    "electronics hoesjes samsung": ["mobile phone cases", "mobile phone parts & accessories"],
    "electronics hoesjes overige merken": ["mobile phone cases", "mobile phone parts & accessories"],
    "electronics powerbanks": ["power banks", "other devices & accessories"],
    "electronics autoladers": ["chargers", "other devices & accessories"],
    "electronics batterijen en accu s": ["mobile phone parts", "mobile phone parts & accessories"],
    "electronics oordopjes": ["headphones & earbuds", "audio, headphones & hi-fi"],
    "electronics pda-toebehoren": ["other mobile phone accessories", "mobile phone parts & accessories"],
    "electronics telefoon-opladers": ["chargers", "other devices & accessories"],
    "electronics telefoonhouders": ["mobile phone mounts & stands", "mobile phone parts & accessories"],
    "electronics toebehoren en onderdelen": ["mobile phone parts", "mobile phone parts & accessories"],
    "electronics antwoordapparaten": ["landline phones", "mobile phones & communication"],
    "electronics draadloze handsets": ["landline phones", "mobile phones & communication"],
    "electronics niet-draadloze handsets": ["landline phones", "mobile phones & communication"],
    "electronics wearable-accessoires": ["wearables", "electronics"],
    "electronics faxen": ["fax machines", "mobile phones & communication"],
    "electronics portofoons en walkie-talkies": ["walkie-talkies", "radio communication"],
  };

  // EXACTE VINTED-PADEN VOOR DE TAKKEN BUITEN KLEDING (24-09-2026).
  //
  // Boeken, speelgoed, fietsen, witgoed, klussen, computers, sport, plus de
  // accessoires bij games en telefoons. Elk pad is letterlijk nagelopen in
  // Vinteds eigen categorieboom (/api/v2/item_upload/catalogs op vinted.nl): elke
  // stap bestaat zo. Stopt een pad bij een tussenlaag, dan kiest de boomwandeling
  // het blad daaronder zoals bij kleding: woorden uit de titel, Vinteds eigen
  // voorstel uit de foto's, en anders het neutrale "Other …".
  //
  // null betekent: Vinted heeft hier geen rubriek voor (bouwmaterialen, software,
  // zonnebanken, simkaarten). Dan gokt de extensie niets bij elkaar maar stopt ze
  // met een duidelijke melding; de server houdt zulke artikelen ook al tegen
  // (NIET_OP_VINTED in backend/services/platformregels.py).
  const V_PAD = {
    // Kinderrugzakjes en -tassen (17-10-2026, Janneke). Meisjes is de standaard;
    // jongens alleen als de tekst dat zegt (zie kinderPad).
    "kinderen tassen": ["Kids", "Girls clothing", "Bags & backpacks"],
    // Luiertassen en mombags (19-10-2026, Janneke): Kids > Bathing & changing >
    // Baby changing bags (3394), nagelopen in Vinteds boom op vinted.nl en .co.uk.
    "kinderen luiertassen": ["Kids", "Bathing & changing", "Baby changing bags"],
    "boeken gezondheid en voeding": ["Books & Media", "Books", "Non-fiction"],
    "boeken kookboeken": ["Books & Media", "Books", "Non-fiction"],
    "boeken geschiedenis regio": ["Books & Media", "Books", "Non-fiction"],
    "boeken geschiedenis vaderland": ["Books & Media", "Books", "Non-fiction"],
    "boeken geschiedenis wereld": ["Books & Media", "Books", "Non-fiction"],
    "boeken historische romans": ["Books & Media", "Books", "Fiction"],
    "boeken oorlog en militair": ["Books & Media", "Books", "Non-fiction"],
    "boeken politiek en maatschappij": ["Books & Media", "Books", "Non-fiction"],
    "boeken baby s en peuters": ["Books & Media", "Books", "Kids & young adults", "Babies & toddlers"],
    "boeken kleuters": ["Books & Media", "Books", "Kids & young adults", "Kids"],
    "boeken jeugd onder 10 jaar": ["Books & Media", "Books", "Kids & young adults", "Kids"],
    "boeken jeugd 10 tot 12 jaar": ["Books & Media", "Books", "Kids & young adults", "Kids"],
    "boeken jeugd 13 jaar en ouder": ["Books & Media", "Books", "Kids & young adults", "Young adults"],
    "boeken film tv en media": ["Books & Media", "Books", "Non-fiction"],
    "boeken architectuur": ["Books & Media", "Books", "Non-fiction"],
    "boeken beeldend": ["Books & Media", "Books", "Non-fiction"],
    "boeken dans en theater": ["Books & Media", "Books", "Non-fiction"],
    "boeken fotografie en design": ["Books & Media", "Books", "Non-fiction"],
    "boeken muziek": ["Books & Media", "Books", "Non-fiction"],
    "boeken avontuur en actie": ["Books & Media", "Books", "Fiction"],
    "boeken chicklit": ["Books & Media", "Books", "Fiction"],
    "boeken detectives": ["Books & Media", "Books", "Fiction"],
    "boeken literatuur": ["Books & Media", "Books", "Fiction"],
    "boeken romans": ["Books & Media", "Books", "Fiction"],
    "boeken fantasy": ["Books & Media", "Books", "Fiction"],
    "boeken science fiction": ["Books & Media", "Books", "Fiction"],
    "boeken sprookjes en fabels": ["Books & Media", "Books", "Fiction"],
    "boeken thrillers": ["Books & Media", "Books", "Fiction"],
    "boeken advies hulp en training": ["Books & Media", "Books", "Non-fiction"],
    "boeken economie en marketing": ["Books & Media", "Books", "Non-fiction"],
    "boeken encyclopedieen": ["Books & Media", "Books", "Non-fiction"],
    "boeken esoterie en spiritualiteit": ["Books & Media", "Books", "Non-fiction"],
    "boeken filosofie": ["Books & Media", "Books", "Non-fiction"],
    "boeken godsdienst en theologie": ["Books & Media", "Books", "Non-fiction"],
    "boeken informatica en computer": ["Books & Media", "Books", "Non-fiction"],
    "boeken psychologie": ["Books & Media", "Books", "Non-fiction"],
    "boeken schoolboeken": ["Books & Media", "Books", "Textbooks & study materials"],
    "boeken studie en cursus": ["Books & Media", "Books", "Textbooks & study materials"],
    "boeken techniek": ["Books & Media", "Books", "Non-fiction"],
    "boeken wetenschap": ["Books & Media", "Books", "Non-fiction"],
    "boeken zwangerschap en opvoeding": ["Books & Media", "Books", "Non-fiction"],
    "boeken auto s boeken": ["Books & Media", "Books", "Non-fiction"],
    "boeken auto s folders": ["Books & Media", "Books", "Non-fiction"],
    "boeken auto s handleidingen": ["Books & Media", "Books", "Non-fiction"],
    "boeken dieren en huisdieren": ["Books & Media", "Books", "Non-fiction"],
    "boeken hobby en vrije tijd": ["Books & Media", "Books", "Non-fiction"],
    "boeken mode": ["Books & Media", "Books", "Non-fiction"],
    "boeken motoren": ["Books & Media", "Books", "Non-fiction"],
    "boeken motoren handleidingen": ["Books & Media", "Books", "Non-fiction"],
    "boeken natuur": ["Books & Media", "Books", "Non-fiction"],
    "boeken sportboeken": ["Books & Media", "Books", "Non-fiction"],
    "boeken vervoer en transport": ["Books & Media", "Books", "Non-fiction"],
    "boeken wonen en tuinieren": ["Books & Media", "Books", "Non-fiction"],
    "boeken stripboeken": ["Books & Media", "Books", "Comics, manga & graphic novels"],
    "boeken comics": ["Books & Media", "Books", "Comics, manga & graphic novels"],
    "boeken reisgidsen": ["Books & Media", "Books", "Non-fiction"],
    "boeken reisverhalen": ["Books & Media", "Books", "Non-fiction"],
    "boeken streekboeken en streekromans": ["Books & Media", "Books", "Fiction"],
    "boeken taal duits": ["Books & Media", "Books", "Textbooks & study materials"],
    "boeken taal engels": ["Books & Media", "Books", "Textbooks & study materials"],
    "boeken taal frans": ["Books & Media", "Books", "Textbooks & study materials"],
    "boeken taal spaans": ["Books & Media", "Books", "Textbooks & study materials"],
    "boeken taal overige talen": ["Books & Media", "Books", "Textbooks & study materials"],
    "boeken woordenboeken": ["Books & Media", "Books", "Non-fiction"],
    "boeken antieke boeken en bijbels": ["Books & Media", "Books", "Non-fiction"],
    "boeken atlassen en landkaarten": ["Books & Media", "Books", "Non-fiction"],
    "boeken biografieen": ["Books & Media", "Books", "Non-fiction"],
    "boeken boekenweekgeschenken": ["Books & Media", "Books", "Fiction"],
    "boeken catalogussen en folders": ["Books & Media", "Books", "Non-fiction"],
    "boeken e-books": null,
    "boeken essays en columns": ["Books & Media", "Books", "Non-fiction"],
    "boeken gedichten en poezie": ["Books & Media", "Books", "Fiction"],
    "boeken humor": ["Books & Media", "Books", "Non-fiction"],
    "boeken luisterboeken": null,
    "boeken partijen": ["Books & Media", "Books"],
    "boeken prentenboeken en plaatjesalbums": ["Books & Media", "Books", "Kids & young adults", "Kids"],
    "boeken tijdschriften en kranten": ["Books & Media", "Magazines"],
    "boeken overige boeken": ["Books & Media", "Books"],
    "speelgoed actiefiguren": ["Kids", "Toys", "Toy figures & accessories", "Figures"],
    "speelgoed babyspeelgoed": ["Kids", "Toys", "Baby activities & toys"],
    "speelgoed badspeelgoed": ["Kids", "Toys", "Baby activities & toys", "Bath toys"],
    "speelgoed bouwstenen": ["Kids", "Toys", "Blocks & building toys"],
    "speelgoed duplo en lego": ["Kids", "Toys", "Blocks & building toys"],
    "speelgoed educatief en creatief": ["Kids", "Toys", "Educational toys"],
    "speelgoed fisher-price": ["Kids", "Toys", "Baby activities & toys"],
    "speelgoed hobbelfiguren": null,
    "speelgoed houten speelgoed": ["Kids", "Toys"],
    "speelgoed kinderpuzzels": ["Hobbies & collectables", "Puzzles"],
    "speelgoed knuffels en pluche": ["Kids", "Toys", "Soft toys & stuffed animals"],
    "speelgoed my little pony": ["Kids", "Toys", "Toy figures & accessories", "Figures"],
    "speelgoed playmobil": ["Kids", "Toys", "Toy figures & accessories", "Playsets"],
    "speelgoed poppen": ["Kids", "Toys", "Dolls & accessories", "Dolls"],
    "speelgoed poppenhuizen": ["Kids", "Toys", "Dolls & accessories", "Dollhouses"],
    "speelgoed racebanen": ["Kids", "Toys", "Toy cars, trains & other vehicles", "Tracks & garages"],
    "speelgoed speelgoedvoertuigen": ["Kids", "Toys", "Toy cars, trains & other vehicles"],
    "speelgoed speelhuisjes": null,
    "speelgoed speelkeukens": ["Kids", "Toys", "Dress up & pretend play", "Toy kitchens"],
    "speelgoed speelkleden": ["Kids", "Toys", "Baby activities & toys", "Baby gyms & activity mats"],
    "speelgoed speeltafels": ["Kids", "Toys", "Baby activities & toys", "Activity centres & baby walkers"],
    "speelgoed speeltenten": ["Kids", "Toys", "Dress up & pretend play", "Play tents & tunnels"],
    "speelgoed thomas de trein": ["Kids", "Toys", "Toy cars, trains & other vehicles", "Trains"],
    "speelgoed voetbaltafels": ["Sports", "Casual sports & games", "Table football", "Table football tables"],
    "speelgoed vtech": ["Kids", "Toys", "Electronic toys"],
    "speelgoed overig binnenspeelgoed": ["Kids", "Toys"],
    "speelgoed accuvoertuigen": null,
    "speelgoed actiespeelgoed": ["Kids", "Toys", "Outdoor & sports toys"],
    "speelgoed los buitenspeelgoed": ["Kids", "Toys", "Outdoor & sports toys"],
    "speelgoed opblaasfiguren": ["Kids", "Toys", "Outdoor & sports toys", "Beach & water toys"],
    "speelgoed rolschaatsen": null,
    "speelgoed skelters": null,
    "speelgoed sleeen": ["Sports", "Winter sports", "Sledging"],
    "speelgoed speeltoestellen": null,
    "speelgoed springkussens": null,
    "speelgoed steps": ["Sports", "Skateboards & scooters", "Scooters"],
    "speelgoed trampolines": ["Sports", "Casual sports & games", "Outdoor trampolines"],
    "speelgoed voertuigen en loopfietsen": ["Sports", "Cycling", "Kids' bikes"],
    "speelgoed zandbakken": ["Kids", "Toys", "Outdoor & sports toys", "Sandpits & water tables"],
    "speelgoed zwembaden": ["Home", "Outdoor & garden", "Spas, pools & equipment", "Swimming pools"],
    "speelgoed denksport en puzzels": ["Hobbies & collectables", "Puzzles"],
    "speelgoed bordspellen": ["Hobbies & collectables", "Board games"],
    "speelgoed kaartspellen": ["Hobbies & collectables", "Board games"],
    "speelgoed overige gezelschapsspellen": ["Hobbies & collectables", "Board games"],
    "speelgoed wargaming": ["Hobbies & collectables", "Tabletop & miniature gaming"],
    "speelgoed magic the gathering": ["Hobbies & collectables", "Trading cards"],
    "speelgoed pokemon": ["Hobbies & collectables", "Trading cards"],
    "speelgoed yu-gi-oh": ["Hobbies & collectables", "Trading cards"],
    "speelgoed overige verzamelkaartspellen": ["Hobbies & collectables", "Trading cards"],
    "speelgoed modelbouw auto s en voertuigen": null,
    "speelgoed modelbouw boten en schepen": null,
    "speelgoed modelbouw figuren en diorama s": null,
    "speelgoed modelbouw vliegtuigen en helikopters": null,
    "speelgoed modelbouw overige": null,
    "speelgoed radiografisch auto s": ["Kids", "Toys", "Electronic toys", "Remote control toys"],
    "speelgoed radiografisch helikopters en quadcopters": ["Kids", "Toys", "Electronic toys", "Remote control toys"],
    "speelgoed radiografisch vliegtuigen": ["Kids", "Toys", "Electronic toys", "Remote control toys"],
    "speelgoed radiografisch overige": ["Kids", "Toys", "Electronic toys", "Remote control toys"],
    "speelgoed modelauto s schaal 1 5 tot 1 12": ["Kids", "Toys", "Toy cars, trains & other vehicles", "Cars"],
    "speelgoed modelauto s schaal 1 18": ["Kids", "Toys", "Toy cars, trains & other vehicles", "Cars"],
    "speelgoed modelauto s schaal 1 24": ["Kids", "Toys", "Toy cars, trains & other vehicles", "Cars"],
    "speelgoed modelauto s schaal 1 32": ["Kids", "Toys", "Toy cars, trains & other vehicles", "Cars"],
    "speelgoed modelauto s schaal 1 43": ["Kids", "Toys", "Toy cars, trains & other vehicles", "Cars"],
    "speelgoed modelauto s schaal 1 50": ["Kids", "Toys", "Toy cars, trains & other vehicles", "Cars"],
    "speelgoed modelauto s schaal 1 87": ["Kids", "Toys", "Toy cars, trains & other vehicles", "Cars"],
    "speelgoed modelauto s overige schalen": ["Kids", "Toys", "Toy cars, trains & other vehicles", "Cars"],
    "speelgoed modeltreinen h0": ["Kids", "Toys", "Toy cars, trains & other vehicles", "Trains"],
    "speelgoed modeltreinen n-spoor": ["Kids", "Toys", "Toy cars, trains & other vehicles", "Trains"],
    "speelgoed modeltreinen overige schalen": ["Kids", "Toys", "Toy cars, trains & other vehicles", "Trains"],
    "fietsen bakfietsen": ["Sports", "Cycling", "Bikes", "Cargo bikes"],
    "fietsen crossfietsen en bmx": ["Sports", "Cycling", "Bikes", "BMX bikes"],
    "fietsen cruisers en lowriders": ["Sports", "Cycling", "Bikes", "Other bikes"],
    "fietsen driewielfietsen": ["Sports", "Cycling", "Bikes", "Other bikes"],
    "fietsen eenwielers": ["Sports", "Cycling", "Bikes", "Other bikes"],
    "fietsen elektrische fietsen": ["Sports", "Cycling", "Electric bikes"],
    "fietsen ligfietsen": ["Sports", "Cycling", "Bikes", "Other bikes"],
    "fietsen mountainbikes en atb": ["Sports", "Cycling", "Bikes", "Mountain bikes"],
    "fietsen oldtimers": ["Sports", "Cycling", "Bikes", "Other bikes"],
    "fietsen racefietsen": ["Sports", "Cycling", "Bikes", "Road bikes"],
    "fietsen tandems": ["Sports", "Cycling", "Bikes", "Other bikes"],
    "fietsen vouwfietsen": ["Sports", "Cycling", "Bikes", "Folding bikes"],
    "fietsen damesfietsen": ["Sports", "Cycling", "Bikes", "City bikes"],
    "fietsen moederfietsen": ["Sports", "Cycling", "Bikes", "City bikes"],
    "fietsen omafietsen": ["Sports", "Cycling", "Bikes", "City bikes"],
    "fietsen sportfietsen dames": ["Sports", "Cycling", "Bikes", "Hybrid bikes"],
    "fietsen herenfietsen": ["Sports", "Cycling", "Bikes", "City bikes"],
    "fietsen sportfietsen heren": ["Sports", "Cycling", "Bikes", "Hybrid bikes"],
    "fietsen driewielers": ["Sports", "Cycling", "Kids' bikes", "Tricycles"],
    "fietsen jongensfietsen": ["Sports", "Cycling", "Kids' bikes", "Kids' bikes"],
    "fietsen kinderfietsjes": ["Sports", "Cycling", "Kids' bikes", "Kids' bikes"],
    "fietsen meisjesfietsen": ["Sports", "Cycling", "Kids' bikes", "Kids' bikes"],
    "fietsen aanhangers en karren": ["Sports", "Cycling", "Bike trailers"],
    "fietsen bagagedragers": ["Sports", "Cycling", "Cycling accessories & tools", "Bike pannier racks"],
    "fietsen buggydragers": ["Sports", "Cycling", "Cycling accessories & tools", "Other bike accessories"],
    "fietsen fietsaccu s": ["Sports", "Cycling", "Bike parts", "Other bike parts"],
    "fietsen fietsbellen": ["Sports", "Cycling", "Cycling accessories & tools", "Bike bells & horns"],
    "fietsen fietscomputers": ["Sports", "Cycling", "Cycling accessories & tools", "Other bike accessories"],
    "fietsen fietsendragers": ["Sports", "Cycling", "Cycling accessories & tools", "Car bike racks"],
    "fietsen fietsenrekken": ["Sports", "Cycling", "Cycling accessories & tools", "Bike stands & wall-mounts"],
    "fietsen fietsgereedschap": ["Sports", "Cycling", "Cycling accessories & tools", "Bike tools"],
    "fietsen fietshelmen": ["Sports", "Cycling", "Bike helmets"],
    "fietsen fietsmanden": ["Sports", "Cycling", "Cycling accessories & tools", "Bike baskets"],
    "fietsen fietsonderdelen": ["Sports", "Cycling", "Bike parts"],
    "fietsen fietspompen": ["Sports", "Cycling", "Cycling accessories & tools", "Bike pumps"],
    "fietsen fietssloten": ["Sports", "Cycling", "Cycling accessories & tools", "Bike locks"],
    "fietsen fietsstoeltjes": ["Sports", "Cycling", "Kids' bike seats"],
    "fietsen fietstassen": ["Sports", "Cycling", "Cycling accessories & tools", "Panniers & bike bags"],
    "fietsen fietsverlichting": ["Sports", "Cycling", "Cycling accessories & tools", "Bike lights"],
    "fietsen overige fietsaccessoires": ["Sports", "Cycling", "Cycling accessories & tools", "Other bike accessories"],
    "fietsen overige fietsen": ["Sports", "Cycling", "Bikes", "Other bikes"],
    "witgoed airco s": ["Home", "Household care", "Heating, cooling & air", "Air conditioners"],
    "witgoed luchtbehandelingsapparatuur": ["Home", "Household care", "Heating, cooling & air"],
    "witgoed stofzuigers": ["Home", "Household care", "Vacuums & cleaning", "Vacuum cleaners"],
    "witgoed stoomapparaten": ["Home", "Household care", "Vacuums & cleaning", "Steam cleaners"],
    "witgoed strijkijzers en strijkplanken": ["Home", "Household care", "Irons & garment care"],
    "witgoed ventilatoren": ["Home", "Household care", "Heating, cooling & air", "Fans"],
    "witgoed was-droogcombinaties": ["Home", "Large appliances", "Washing machines"],
    "witgoed wasdrogers": ["Home", "Large appliances", "Tumble dryers"],
    "witgoed wasmachines": ["Home", "Large appliances", "Washing machines"],
    "witgoed waterontharders": ["Home", "Large appliances", "Speciality large appliances"],
    "witgoed afzuigkappen": ["Home", "Large appliances", "Cooker hoods"],
    "witgoed airfryers": ["Home", "Small kitchen appliances", "Fryers"],
    "witgoed blenders": ["Home", "Small kitchen appliances", "Blenders, mixers & food processors", "Blenders"],
    "witgoed broodbakmachines": ["Home", "Small kitchen appliances", "Speciality appliances"],
    "witgoed broodroosters": ["Home", "Small kitchen appliances", "Toasters"],
    "witgoed bruiswatermachines": ["Home", "Small kitchen appliances", "Water & drink dispensers", "Soda makers"],
    "witgoed contactgrills": ["Home", "Small kitchen appliances", "Electric grills & griddles"],
    "witgoed eierkokers": ["Home", "Small kitchen appliances", "Speciality appliances"],
    "witgoed fonduesets": ["Home", "Small kitchen appliances", "Speciality appliances"],
    "witgoed fornuizen": ["Home", "Large appliances", "Ovens & cookers"],
    "witgoed frituurpannen": ["Home", "Small kitchen appliances", "Fryers"],
    "witgoed gourmetstellen": ["Home", "Small kitchen appliances", "Electric grills & griddles"],
    "witgoed grillplaten": ["Home", "Small kitchen appliances", "Electric grills & griddles"],
    "witgoed ijsmachines": ["Home", "Small kitchen appliances", "Speciality appliances"],
    "witgoed juicers": ["Home", "Small kitchen appliances", "Juicers"],
    "witgoed keukenmixers": ["Home", "Small kitchen appliances", "Blenders, mixers & food processors"],
    "witgoed koelkasten en ijskasten": ["Home", "Large appliances", "Fridges"],
    "witgoed koffiezetapparaten": ["Home", "Small kitchen appliances", "Coffee, tea & espresso making"],
    "witgoed koffiemachine-accessoires": ["Home", "Small kitchen appliances", "Coffee, tea & espresso making", "Coffee, tea & espresso tools"],
    "witgoed kookplaten": ["Home", "Large appliances", "Ovens & cookers"],
    "witgoed magnetrons": ["Home", "Small kitchen appliances", "Microwaves"],
    "witgoed melkopschuimers": ["Home", "Small kitchen appliances", "Coffee, tea & espresso making", "Milk frothers"],
    "witgoed ovens": ["Home", "Large appliances", "Ovens & cookers"],
    "witgoed rijstkokers": ["Home", "Small kitchen appliances", "Speciality appliances"],
    "witgoed slowcookers": ["Home", "Small kitchen appliances", "Speciality appliances"],
    "witgoed thuistaps": ["Home", "Small kitchen appliances", "Water & drink dispensers", "Drink dispensers"],
    "witgoed vaatwasmachines": ["Home", "Large appliances", "Dishwashers"],
    "witgoed vriezers en diepvrieskisten": ["Home", "Large appliances", "Freezers"],
    "witgoed wafelijzers": ["Home", "Small kitchen appliances", "Speciality appliances"],
    "witgoed waterkoelers": ["Home", "Small kitchen appliances", "Water & drink dispensers", "Drink dispensers"],
    "witgoed waterkokers": ["Home", "Small kitchen appliances", "Kettles"],
    "witgoed onderdelen en toebehoren": ["Home", "Large appliances", "Large appliance parts & accessories"],
    "witgoed persoonlijke verzorgingsapparatuur": ["Electronics", "Beauty & personal care electronics"],
    "witgoed weegschalen": ["Electronics", "Beauty & personal care electronics", "Personal scales"],
    "witgoed wekkers": ["Home", "Home accessories", "Clocks"],
    "witgoed zonnebanken en gezichtsbruiners": null,
    "witgoed overige witgoed en apparatuur": null,
    "klussen steigers": null,
    "klussen dakbedekking": null,
    "klussen gereedschapskisten": ["Home", "Tools & DIY", "Tool carrying & storage", "Tool boxes"],
    "klussen handgereedschap": ["Home", "Tools & DIY", "Hand tools"],
    "klussen kruiwagens": null,
    "klussen ladders en trappen": ["Home", "Tools & DIY", "Workshop & worksite equipment", "Ladders"],
    "klussen meetapparatuur": ["Home", "Tools & DIY", "Measuring tools"],
    "klussen tekentafels": null,
    "klussen transportwagens": null,
    "klussen werkbanken": ["Home", "Tools & DIY", "Workshop & worksite equipment", "Workbenches"],
    "klussen betonmolens": null,
    "klussen boormachines": ["Home", "Tools & DIY", "Power tools", "Drills"],
    "klussen compressors": ["Home", "Tools & DIY", "Power tools", "Air compressors"],
    "klussen draaibanken": ["Home", "Tools & DIY", "Power tools", "Lathes"],
    "klussen freesmachines": ["Home", "Tools & DIY", "Power tools", "Routers"],
    "klussen hogedrukreinigers": ["Home", "Outdoor & garden", "Outdoor power tools", "Pressure washers"],
    "klussen lasapparaten": null,
    "klussen lieren en takels": ["Home", "Tools & DIY", "Power tools", "Winches"],
    "klussen motoren": null,
    "klussen onderdelen machines": ["Home", "Tools & DIY", "Tool accessories"],
    "klussen reinigingsmachines": null,
    "klussen schaafmachines": ["Home", "Tools & DIY", "Power tools", "Planers"],
    "klussen schuurmachines": ["Home", "Tools & DIY", "Power tools", "Sanders"],
    "klussen slijpmachines": ["Home", "Tools & DIY", "Power tools", "Grinders"],
    "klussen weegschalen": null,
    "klussen zaagmachines": ["Home", "Tools & DIY", "Power tools", "Power saws"],
    "klussen overige machines": null,
    "klussen buizen en afvoer": null,
    "klussen hang- en sluitwerk": ["Home", "Tools & DIY", "Hardware"],
    "klussen hout en planken": null,
    "klussen ijzerwaren en bevestigingsmiddelen": null,
    "klussen isolatie en afdichting": null,
    "klussen kratten en dozen": null,
    "klussen metalen": null,
    "klussen metselstenen": null,
    "klussen platen en panelen": null,
    "klussen plinten en afwerking": null,
    "klussen vloerdelen en plavuizen": null,
    "klussen zeil en folie": ["Home", "Tools & DIY", "Painting tools & accessories", "Tarpaulins"],
    "klussen zwenkwielen": null,
    "klussen alarmsystemen": ["Home", "Tools & DIY", "Smart home & security"],
    "klussen deuren en horren": null,
    "klussen glas en ramen": null,
    "klussen kozijnen en schuifpuien": null,
    "klussen rolluiken": null,
    "klussen sanitair": ["Home", "Tools & DIY", "Hardware", "Bathroom fixtures"],
    "klussen tegels": null,
    "klussen schildersmaterialen": ["Home", "Tools & DIY", "Painting tools & accessories"],
    "klussen verf beits en lak": null,
    "klussen bouwverlichting": ["Home", "Tools & DIY", "Workshop & worksite equipment", "Work lights"],
    "klussen elektra en kabels": null,
    "klussen geisers en boilers": null,
    "klussen thermostaten": null,
    "klussen ventilatie en afzuiging": null,
    "klussen verwarming en radiatoren": ["Home", "Household care", "Heating, cooling & air", "Heaters & radiators"],
    "klussen adembescherming": null,
    "klussen gehoorbeschermers": ["Home", "Tools & DIY", "Protective gear", "Hearing protection"],
    "klussen laskappen": ["Home", "Tools & DIY", "Protective gear", "Face shields"],
    "klussen veiligheidsbrillen": ["Home", "Tools & DIY", "Protective gear", "Safety glasses"],
    "klussen veiligheidshelmen": ["Home", "Tools & DIY", "Protective gear", "Hard hats"],
    "klussen veiligheidskleding": null,
    "klussen werkkleding": null,
    "klussen overige doe-het-zelf en verbouw": null,
    "computers barebones": ["Electronics", "Computers & accessories", "Desktop computers"],
    "computers computerbehuizingen": ["Electronics", "Computers & accessories", "Computer parts & components", "Computer cases"],
    "computers computerkoelers": ["Electronics", "Computers & accessories", "Computer parts & components", "Computer cooling & fans"],
    "computers geheugenkaartlezers": ["Electronics", "Computers & accessories", "Computer accessories", "Memory card readers"],
    "computers geluidskaarten": ["Electronics", "Computers & accessories", "Computer parts & components", "Internal sound cards"],
    "computers harde schijven": ["Electronics", "Computers & accessories", "Computer parts & components", "Internal storage devices"],
    "computers interne voedingen": ["Electronics", "Computers & accessories", "Computer parts & components", "Computer power supplies"],
    "computers moederborden": ["Electronics", "Computers & accessories", "Computer parts & components", "Motherboards"],
    "computers nas": ["Electronics", "Computers & accessories", "Computer accessories", "Other computer accessories"],
    "computers netwerkkaarten": ["Electronics", "Computers & accessories", "Networking devices", "Network adaptors"],
    "computers processors": ["Electronics", "Computers & accessories", "Computer parts & components", "CPUs & processors"],
    "computers ram geheugen": ["Electronics", "Computers & accessories", "Computer parts & components", "RAM units"],
    "computers serverkasten": ["Electronics", "Computers & accessories", "Computer parts & components", "Computer cases"],
    "computers videokaarten": ["Electronics", "Computers & accessories", "Computer parts & components", "Graphics cards"],
    "computers apple desktops": ["Electronics", "Computers & accessories", "Desktop computers"],
    "computers desktop pc s": ["Electronics", "Computers & accessories", "Desktop computers"],
    "computers servers": ["Electronics", "Computers & accessories", "Desktop computers"],
    "computers vintage computers": ["Electronics", "Computers & accessories", "Desktop computers"],
    "computers laptop accu s": ["Electronics", "Computers & accessories", "Computer parts & components", "Laptop replacement parts"],
    "computers apple macbooks": ["Electronics", "Computers & accessories", "Laptops"],
    "computers chromebooks": ["Electronics", "Computers & accessories", "Laptops"],
    "computers laptophoezen": ["Electronics", "Computers & accessories", "Laptop accessories", "Laptop bags & cases"],
    "computers laptop-opladers": ["Electronics", "Computers & accessories", "Laptop accessories", "Laptop chargers"],
    "computers laptopstandaarden": ["Electronics", "Computers & accessories", "Laptop accessories", "Laptop stands"],
    "computers laptoptafels": ["Electronics", "Computers & accessories", "Laptop accessories", "Laptop stands"],
    "computers laptoptassen": ["Electronics", "Computers & accessories", "Laptop accessories", "Laptop bags & cases"],
    "computers windows laptops": ["Electronics", "Computers & accessories", "Laptops"],
    "computers accesspoints": ["Electronics", "Computers & accessories", "Networking devices"],
    "computers isdn en adsl": ["Electronics", "Computers & accessories", "Networking devices", "Modems"],
    "computers netwerk switches": ["Electronics", "Computers & accessories", "Networking devices"],
    "computers pc- en netwerkkabels": ["Electronics", "Other devices & accessories", "Cables"],
    "computers powerlines": ["Electronics", "Computers & accessories", "Networking devices", "Network adaptors"],
    "computers wifi-versterkers": ["Electronics", "Computers & accessories", "Networking devices", "Network repeaters"],
    "computers beschrijfbare discs": ["Electronics", "Computers & accessories", "Blank media", "CD, DVD & Blu-ray discs"],
    "computers usb sticks": ["Electronics", "Computers & accessories", "Blank media", "USB flash drives"],
    "computers labelprinters": ["Electronics", "Computers & accessories", "Printers & accessories", "Label printers"],
    "computers pocketprinters": ["Electronics", "Computers & accessories", "Printers & accessories", "Photo printers"],
    "computers printers": ["Electronics", "Computers & accessories", "Printers & accessories"],
    "computers printerbenodigdheden": ["Electronics", "Computers & accessories", "Printers & accessories"],
    "computers 3d printers": ["Electronics", "Other devices & accessories", "3D printing & scanning", "3D printers"],
    "computers 3d-printerbenodigheden": ["Electronics", "Other devices & accessories", "3D printing & scanning"],
    "computers scanners": ["Electronics", "Computers & accessories", "Scanners & accessories", "Scanners"],
    "computers capture cards": ["Electronics", "Computers & accessories", "Computer parts & components", "Video capture & TV tuner cards"],
    "computers dockingstations": ["Electronics", "Computers & accessories", "Docking stations & USB hubs"],
    "computers headsets": ["Electronics", "Audio, headphones & hi-fi", "Headphones & earbuds"],
    "computers joysticks": ["Electronics", "Video games & consoles", "Controllers"],
    "computers monitoren": ["Electronics", "Computers & accessories", "Monitors & accessories", "Monitors"],
    "computers muismatten": ["Electronics", "Computers & accessories", "Mouse pads"],
    "computers muizen": ["Electronics", "Computers & accessories", "Mice"],
    "computers noodvoedingen ups": ["Electronics", "Other devices & accessories", "Batteries & power supplies"],
    "computers optische drives": ["Electronics", "Computers & accessories", "Computer parts & components", "Internal storage devices"],
    "computers pc speakers": ["Electronics", "Computers & accessories", "Computer speakers"],
    "computers presenters": ["Electronics", "Computers & accessories", "Computer accessories", "Other computer accessories"],
    "computers routers en modems": ["Electronics", "Computers & accessories", "Networking devices"],
    "computers toetsenborden": ["Electronics", "Computers & accessories", "Keyboards & accessories", "Keyboards"],
    "computers webcams": ["Electronics", "Computers & accessories", "Webcams"],
    "computers antivirus- en beveiligingssoftware": null,
    "computers audio software": null,
    "computers besturingssoftware": null,
    "computers educatie- en cursussoftware": null,
    "computers navigatiesoftware": null,
    "computers office-software": null,
    "computers ontwerp- en bewerkingssoftware": null,
    "computers android tablets": ["Electronics", "Tablets, e-readers & accessories", "Tablets"],
    "computers apple ipads": ["Electronics", "Tablets, e-readers & accessories", "Tablets"],
    "computers e-readers": ["Electronics", "Tablets, e-readers & accessories", "e-Readers"],
    "computers tablet-hoezen": ["Electronics", "Tablets, e-readers & accessories", "Accessories", "Tablet cases & folios"],
    "computers tekentablets": ["Electronics", "Computers & accessories", "Touch & stylus pads"],
    "computers windows tablets": ["Electronics", "Tablets, e-readers & accessories", "Tablets"],
    "computers overige computers en software": null,
    "sportartikelen badminton": ["Sports", "Racket sports", "Badminton"],
    "sportartikelen basketbal": ["Sports", "Team sports", "Basketball"],
    "sportartikelen bowlen": ["Sports", "Casual sports & games", "Tenpin bowling"],
    "sportartikelen golf": ["Sports", "Golf"],
    "sportartikelen handbal": ["Sports", "Team sports", "Handball"],
    "sportartikelen hockey": ["Sports", "Team sports", "Field hockey"],
    "sportartikelen honkbal en softbal": ["Sports", "Team sports", "Baseball & softball"],
    "sportartikelen korfbal": ["Sports", "Team sports", "Other team sports equipment"],
    "sportartikelen padel": ["Sports", "Racket sports", "Padel"],
    "sportartikelen rugby": ["Sports", "Team sports", "Rugby"],
    "sportartikelen squash": ["Sports", "Racket sports", "Squash"],
    "sportartikelen tafeltennis": ["Sports", "Racket sports", "Table tennis"],
    "sportartikelen tennis": ["Sports", "Racket sports", "Tennis"],
    "sportartikelen voetbal": ["Sports", "Team sports", "Football"],
    "sportartikelen volleybal": ["Sports", "Team sports", "Volleyball"],
    "sportartikelen ballet": null,
    "sportartikelen dansen": null,
    "sportartikelen fitnessapparatuur": ["Sports", "Fitness, running & yoga", "Exercise machines"],
    "sportartikelen fitnessmaterialen": ["Sports", "Fitness, running & yoga", "Strength training"],
    "sportartikelen turnen": ["Sports", "Fitness, running & yoga", "Home fitness accessories"],
    "sportartikelen yoga en pilates": ["Sports", "Fitness, running & yoga", "Yoga & pilates equipment"],
    "sportartikelen bergsport en wandelen": ["Sports", "Outdoor sports"],
    "sportartikelen klimsport": ["Sports", "Outdoor sports", "Climbing & bouldering"],
    "sportartikelen loopsport en atletiek": ["Sports", "Fitness, running & yoga", "Running"],
    "sportartikelen skateboarden": ["Sports", "Skateboards & scooters"],
    "sportartikelen skeelers": null,
    "sportartikelen wielrennen": ["Sports", "Cycling", "Cycling accessories & tools"],
    "sportartikelen biljarten en poolen": ["Sports", "Casual sports & games", "Pool & snooker"],
    "sportartikelen darts": ["Sports", "Casual sports & games", "Darts equipment"],
    "sportartikelen handboogschieten": ["Sports", "Outdoor sports", "Other outdoor sports accessories"],
    "sportartikelen schietsport-accessoires": null,
    "sportartikelen karting": null,
    "sportartikelen paardrijkleding": ["Sports", "Equestrian"],
    "sportartikelen vliegeren": ["Kids", "Toys", "Outdoor & sports toys", "Kites & rockets"],
    "sportartikelen zweefvliegen en paragliding": null,
    "sportartikelen bidons": ["Sports", "Fitness, running & yoga", "Water bottles"],
    "sportartikelen hartslagmeters": ["Electronics", "Wearables", "Fitness trackers"],
    "sportartikelen hoelahoeps": ["Sports", "Fitness, running & yoga", "Home fitness accessories", "Weighted hoops"],
    "sportartikelen springtouwen": ["Sports", "Fitness, running & yoga", "Home fitness accessories", "Skipping ropes"],
    "sportartikelen boksen": ["Sports", "Boxing & martial arts"],
    "sportartikelen vechtsporten en zelfverdediging": ["Sports", "Boxing & martial arts"],
    "sportartikelen duiken": ["Sports", "Water sports", "Swimming"],
    "sportartikelen golfsurfen": ["Sports", "Water sports", "Surfboards"],
    "sportartikelen kitesurfen": ["Sports", "Water sports", "Kitesurf boards"],
    "sportartikelen snorkelen": ["Sports", "Water sports", "Swimming"],
    "sportartikelen suppen": ["Sports", "Water sports", "Stand-up paddle boards"],
    "sportartikelen wakeboarden": ["Sports", "Water sports", "Wakeboards"],
    "sportartikelen waterpolo": ["Sports", "Water sports", "Water sports accessories"],
    "sportartikelen waterski s": ["Sports", "Water sports", "Water skis"],
    "sportartikelen windsurfen": ["Sports", "Water sports", "Water sports accessories"],
    "sportartikelen wingsurfen": ["Sports", "Water sports", "Water sports accessories"],
    "sportartikelen gezondheidsproducten en wellness": null,
    "sportartikelen massageproducten": ["Electronics", "Beauty & personal care electronics", "Massage tools"],
    "sportartikelen sauna": ["Home", "Outdoor & garden", "Spas, pools & equipment", "Saunas"],
    "sportartikelen ijshockey": ["Sports", "Winter sports", "Ice hockey"],
    "sportartikelen schaatsen": null,
    "sportartikelen skien en langlaufen": ["Sports", "Winter sports", "Ski equipment"],
    "sportartikelen snowboarden": ["Sports", "Winter sports", "Snowboard equipment"],
    "sportartikelen overige sport en fitness": null,
    "games accessoires nintendo console": ["Electronics", "Video games & consoles", "Accessories"],
    "games accessoires nintendo portable": ["Electronics", "Video games & consoles", "Accessories"],
    "games accessoires playstation console": ["Electronics", "Video games & consoles", "Accessories"],
    "games accessoires playstation portable": ["Electronics", "Video games & consoles", "Accessories"],
    "games accessoires xbox": ["Electronics", "Video games & consoles", "Accessories"],
    "games accessoires overige": ["Electronics", "Video games & consoles", "Accessories"],
    "games controllers nintendo": ["Electronics", "Video games & consoles", "Controllers"],
    "games controllers playstation": ["Electronics", "Video games & consoles", "Controllers"],
    "games controllers xbox": ["Electronics", "Video games & consoles", "Controllers"],
    "games virtual reality": ["Electronics", "Video games & consoles", "Virtual reality"],
    "electronics telefoon sagem": ["Electronics", "Mobile phones & communication", "Mobile phones"],
    "electronics telefoon siemens": ["Electronics", "Mobile phones & communication", "Mobile phones"],
    "electronics telefoon pda s": ["Electronics", "Tablets, e-readers & accessories", "PDAs"],
    "electronics hoesjes apple iphone": ["Electronics", "Mobile phones & communication", "Mobile phone parts & accessories", "Mobile phone cases"],
    "electronics hoesjes blackberry": ["Electronics", "Mobile phones & communication", "Mobile phone parts & accessories", "Mobile phone cases"],
    "electronics hoesjes htc": ["Electronics", "Mobile phones & communication", "Mobile phone parts & accessories", "Mobile phone cases"],
    "electronics hoesjes nokia": ["Electronics", "Mobile phones & communication", "Mobile phone parts & accessories", "Mobile phone cases"],
    "electronics hoesjes samsung": ["Electronics", "Mobile phones & communication", "Mobile phone parts & accessories", "Mobile phone cases"],
    "electronics hoesjes overige merken": ["Electronics", "Mobile phones & communication", "Mobile phone parts & accessories", "Mobile phone cases"],
    "electronics powerbanks": ["Electronics", "Other devices & accessories", "Power banks"],
    "electronics autoladers": ["Electronics", "Other devices & accessories", "Chargers"],
    "electronics batterijen en accu s": ["Electronics", "Mobile phones & communication", "Mobile phone parts & accessories", "Mobile phone parts"],
    "electronics oordopjes": ["Electronics", "Audio, headphones & hi-fi", "Headphones & earbuds"],
    "electronics pda-toebehoren": ["Electronics", "Mobile phones & communication", "Mobile phone parts & accessories", "Other mobile phone accessories"],
    "electronics prepaidkaarten en simkaarten": null,
    "electronics telefoonsoftware": null,
    "electronics telefoon-opladers": ["Electronics", "Other devices & accessories", "Chargers"],
    "electronics telefoonhouders": ["Electronics", "Mobile phones & communication", "Mobile phone parts & accessories", "Mobile phone mounts & stands"],
    "electronics toebehoren en onderdelen": ["Electronics", "Mobile phones & communication", "Mobile phone parts & accessories", "Mobile phone parts"],
    "electronics antwoordapparaten": ["Electronics", "Mobile phones & communication", "Landline phones"],
    "electronics draadloze handsets": ["Electronics", "Mobile phones & communication", "Landline phones"],
    "electronics niet-draadloze handsets": ["Electronics", "Mobile phones & communication", "Landline phones"],
    "electronics telefooncentrales": null,
    "electronics wearable-accessoires": ["Electronics", "Wearables"],
    "electronics datacommunicatie": null,
    "electronics faxen": ["Electronics", "Mobile phones & communication", "Fax machines"],
    "electronics antennes en masten": null,
    "electronics portofoons en walkie-talkies": ["Electronics", "Mobile phones & communication", "Radio communication", "Walkie-talkies"],
    "electronics radioscanners": null,
    "electronics zenders en ontvangers": null,
    "electronics carkits": null,
    "electronics overige telecommunicatie": null,

    // WOONTEXTIEL (16-10-2026, De Juiste Toon). Ruim 900 van zijn artikelen zijn
    // kleden, dekens en tafelkleden, en die liepen via het zoekvak met Engelse
    // trefwoorden ("blanket") op een Vinted in het Nederlands. Dan koos Vinted
    // zelf uit de foto's: "Kies een subcategorie", of een rubriek met een
    // maatveld. Geen enkele Vinted-plaatsing van hem lukte. Elk pad hieronder is
    // op 16-10 met de hand afgeklikt op vinted.nl (regelnummers 1918 > 1919 > …).
    "wonen plaids en woondekens": ["Home", "Textiles", "Blankets"],
    "wonen tapijten en kleden": ["Home", "Textiles", "Rugs & mats", "Rugs"],
    "wonen vachten": ["Home", "Textiles", "Rugs & mats", "Rugs"],
    "wonen tafelkleden": ["Home", "Textiles", "Table linen", "Tablecloths"],
    "wonen kussens": ["Home", "Textiles", "Cushions"],
  };

  // Accessory nouns → the Vinted leaves they belong to. Used only when the
  // dashboard category is an "accessories" bucket (see fillCategoryVinted), where
  // the category itself is too coarse to pick a leaf. Ordered most-specific first;
  // the first regex that matches the title/description wins.
  const ACCESSORY_TERMS = [
    [/\b(horloge|horloges|watch|watches|smartwatch)\b/,            ["watches", "watch"]],
    [/\b(zonnebril|zonnebrillen|sunglasses)\b/,                    ["sunglasses", "glasses"]],
    [/\b(ketting|kettingen|armband|armbanden|ring|ringen|oorbel|oorbellen|sieraad|sieraden|jewellery|jewelry|necklace|bracelet|earrings)\b/,
                                                                   ["jewellery", "jewelry"]],
    [/\b(riem|riemen|belt|belts)\b/,                               ["belts", "belt"]],
    [/\b(sjaal|sjaals|shawl|scarf|scarves)\b/,                     ["scarves", "scarf"]],
    [/\b(muts|mutsen|pet|petten|cap|caps|hat|hats|beanie)\b/,      ["hats", "caps", "hats & caps"]],
    [/\b(handschoen|handschoenen|gloves)\b/,                       ["gloves"]],
    [/\b(portemonnee|portemonnees|wallet|wallets|purse)\b/,        ["wallets", "purses"]],
    [/\b(tas|tassen|handtas|schoudertas|rugzak|bag|bags|backpack)\b/, ["bags", "handbags", "backpacks"]],
  ];

  const { step, qs, sleep, waitUntil, waitForEl, fillInput, fillDescription, uploadPhotos, submitListing, clog }
    = window.CL;

  // ⚠ ALLE const/let van dit bestand horen hierboven de `await` hieronder te
  // staan. Dit bestand is één grote async functie: zodra hij bij `await getJob()`
  // wacht, is de rest van de regels nog niet uitgevoerd. Een const die verderop
  // staat bestaat op dat moment dus nog NIET, en elke functie die hem gebruikt
  // stopt met een harde fout op het moment dat hij aangeroepen wordt.
  //
  // Precies dat gebeurde bij de kleur: de kleurstap viel meteen om op zijn eigen
  // veldnaam en heeft nooit ook maar één klik gedaan — vandaar dat geen enkele
  // verbetering aan het aanklikken verschil maakte. Zet nieuwe waarden hier.
  const COLOUR_TRIGGER_SEL = ':is(input,button)[data-testid="color-select-dropdown-input"]';
  const OTHER_TRIGGER_SEL = ':is(input,button)[data-testid="category-material-multi-list-input"],'
    + ':is(input,button)[data-testid="category-condition-single-list-input"],'
    + ':is(input,button)[data-testid="brand-select-dropdown-input"],'
    + ':is(input,button)[data-testid^="category-size"]';
  // Matching these by a loose "delete" substring would delete a photo instead of
  // the listing — verified live 2026-07. Always exclude them.
  const isPhotoDeleteTestid = (tid) => /media-select|grid-delete-button|image-wrapper/i.test(tid || "");
  const WARDROBE_PER_PAGE = 96;   // ask big; Vinted may return fewer per page
  const WARDROBE_MAX_PAGES = 60;  // ~5.7k listings — far beyond any real wardrobe
  // Wat er bij de kleurstap gebeurde, in gewone taal — belandt in het logboek én
  // in de foutmelding op het dashboard.
  let kleurDiagnose = "the colour step never ran";
  // Wat stond er onder het prijsveld op het moment van plaatsen? We stoppen daar
  // niet meer voor (zie de eindcontrole), maar als het plaatsen daarna alsnog
  // misgaat, hoort die melding in de foutmelding te staan.
  let prijsKlachtBijPlaatsen = null;
  let prijsTwijfel = null;

  // LET OP — deze twee blokken staan hier bewust, vóór `await getJob()`.
  // Een const wordt pas aangemaakt op het moment dat de uitvoering die regel
  // bereikt. Alles hieronder wordt pas ná de hele publicatie uitgevoerd, dus een
  // hulpwaarde die daar staat bestaat tijdens het invullen nog niet — en dan valt
  // de stap die hem gebruikt om met een harde fout. Zo koos Vinted geen enkele
  // categorie meer (de tabel bestond nog niet) en eindigde de opdracht met
  // "Cannot access 'PRICE_ERR_RE' before initialization".
  // ---- Vinted's eigen categorieboom, letterlijk ----------------------------
  // Deze paden zijn afgelopen in de echte kiezer op vinted.nl (augustus 2026).
  // Het laatste stukje van het pad hoeft geen eindpunt te zijn: staan er nog
  // subcategorieën onder (Jeans → Ripped/Skinny/Slim fit/Straight fit), dan
  // kiest de wandelaar hieronder er zelf een op basis van de artikeltekst.
  const V_KLEDING = {
    // sleutel zonder gender → pad ONDER "<Gender> > Clothing"
    heren: {
      "jeans": ["Jeans"],
      "chinos": ["Trousers"], "broeken": ["Trousers"],
      "shorts": ["Shorts"],
      "t-shirts": ["Tops & t-shirts", "T-shirts"],
      "polo's": ["Tops & t-shirts", "Polo shirts"],
      "overhemden": ["Tops & t-shirts", "Shirts"],
      "truien": ["Jumpers & sweaters"],
      "hoodies": ["Jumpers & sweaters"],
      "jassen": ["Outerwear"],
      "pakken": ["Suits & blazers"],
      "zwembroeken": ["Swimwear"],
      "ondergoed": ["Socks & underwear"],
      "sport tops": ["Activewear", "Tops & t-shirts"],
      "sportbroeken": ["Activewear", "Shorts"],
      "sportjassen": ["Activewear", "Outerwear"],
      "trainingspakken": ["Activewear", "Tracksuits"],
      "hardloopkleding": ["Activewear", "Tops & t-shirts"],
      "wielrenkleding": ["Activewear", "Team shirts & jerseys"],
      "voetbalkleding": ["Activewear", "Team shirts & jerseys"],
      "gymkleding": ["Activewear", "Tops & t-shirts"],
      "skikleding": ["Activewear", "Outerwear"],
      "sportkleding": ["Activewear", "Other activewear"],
    },
    dames: {
      "jeans": ["Jeans"],
      "broeken": ["Trousers & leggings"],
      "shorts": ["Shorts & cropped trousers"],
      "rokken": ["Skirts"],
      "jurken casual": ["Dresses"], "jurken feest": ["Dresses"],
      "blouses": ["Tops & t-shirts"], "tops": ["Tops & t-shirts"],
      "truien": ["Jumpers & sweaters"], "hoodies": ["Jumpers & sweaters"],
      "jassen": ["Outerwear"],
      "zwemkleding": ["Swimwear"],
      "ondergoed": ["Lingerie & nightwear"],
      "sport bh": ["Activewear", "Sports bras"],
      "sportleggings": ["Activewear", "Trousers"],
      "sportbroeken": ["Activewear", "Shorts"],
      "sport tops": ["Activewear", "Tops & t-shirts"],
      "sportjassen": ["Activewear", "Outerwear"],
      "trainingspakken": ["Activewear", "Tracksuits"],
      "hardloopkleding": ["Activewear", "Tops & t-shirts"],
      "wielrenkleding": ["Activewear", "Team shirts & jerseys"],
      "voetbalkleding": ["Activewear", "Team shirts & jerseys"],
      "yogakleding": ["Activewear", "Trousers"],
      "gymkleding": ["Activewear", "Tops & t-shirts"],
      "skikleding": ["Activewear", "Outerwear"],
      "sportkleding": ["Activewear", "Other activewear"],
    },
  };

  // De rode melding onder het prijsveld ("Price must be greater than or equal to
  // 1.0"). Vinted zet die NIET altijd meteen neer: hij kan een halve seconde na
  // het verlaten van het veld verschijnen, en soms pas als het formulier het veld
  // als "aangeraakt" beschouwt. Daarom kijken we ook echt rond het prijsveld zelf
  // (via aria-describedby en de omliggende blokjes) en niet alleen ergens op de
  // pagina — anders werd de melding gemist en dacht de extensie dat de prijs
  // netjes stond, terwijl Vinted hem weigerde.
  const PRICE_ERR_RE = /price must|must be greater|greater than or equal|at least|minimaal|moet (groter|ten minste)|ongeldig|invalid/i;

  // Elke rode regel die het formulier zelf toont ("Fill in size to continue").
  // Bewust smal gehouden: het moet echt LEZEN als een klacht, anders zou een
  // willekeurig element met "error" in de klassenaam een geslaagde opslag
  // alsnog als mislukt laten eindigen.
  const FORM_ERR_RE = /fill in|vul .+ in|is required|required|verplicht|must be|moet |at least|greater than|invalid|ongeldig|select a|kies /i;

  // Welk blad hoort bij dit artikel?
  //
  // WAAROM DIT ZO MOET. De vorige versie keek of een woord uit de optienaam
  // letterlijk in de titel stond. Vinted spelt zijn bladen in het MEERVOUD
  // ("Cardigans", "Checked shirts"), en een titel zegt "Cardigan" — dus die
  // vergelijking mislukte altijd en er werd steevast "Other …" gekozen. Gemeten
  // op drie echte advertenties: een cardigan, een zip-vest en een geruit
  // overhemd belandden alle drie bij "Other". Dat kost vindbaarheid: kopers
  // filteren op deze bladen.
  //
  // Nu: enkelvoud tegen enkelvoud, plus een handjevol woorden die zo
  // vanzelfsprekend zijn dat ze voorrang krijgen.
  //
  // WAAROM HIER EN NIET BIJ kiesBlad. Deze twee stonden vlak boven kiesBlad,
  // ruim duizend regels verderop — en dus ná het punt waar het formulier al
  // wordt ingevuld. Een `const` bestaat pas zodra zijn eigen regel gedraaid is;
  // tot dat moment is hij niet te gebruiken. Het invullen begint bij
  // `await fillForm(item)`, dat is de categoriestap, dat is kiesBlad, en dat is
  // BLAD_VOORKEUR — die dan nog niet bestond. Elke Vinted-advertentie waarbij de
  // categorieboom nog een niveau dieper ging, klapte daarop stuk. Precies de
  // items waar deze lijst voor bedoeld is: cardigans, zip-vesten, geruite
  // overhemden. Alles wat de invulstappen gebruiken hoort dus bóven
  // `const job = await getJob()` te staan; tests/test_vinted_categories.py
  // bewaakt dat.
  const BLAD_VOORKEUR = [
    [/\bcardigan/i,                         /cardigan/i],
    [/\bzip[- ]?(through|up|vest|hoodie)/i, /zip[- ]?through/i],
    // Een half-zip hoort volgens Daniel bij Zip-throughs (31-08-2026). Dat is
    // een verkopersoordeel, geen taalkunde: het staat hier omdat hij het zo
    // verkoopt. Zonder deze regel valt elke half-zip in de restcategorie, want
    // de titel zegt "half zip" en geen enkel blad heet zo.
    [/\b(half|quarter|kwart|halve)[- ]?zip\b|\b1\/[24][- ]?zip\b/i, /zip[- ]?through/i],
    [/\bhoodie/i,                           /^hoodies/i],
    [/\bsweatshirt/i,                       /sweatshirt/i],
    [/\bgeruit|\bchecked|\bplaid|\btartan/i, /check/i],
    [/\bgestreept|\bstriped/i,              /stripe/i],
    [/\bdenim(?!\s*jeans)/i,                /denim/i],
    [/\bflanel|\bflannel/i,                 /flannel/i],
    [/\blinnen|\blinen/i,                   /linen/i],
    [/\boxford/i,                           /oxford/i],
    [/\bpolo\b/i,                           /polo/i],
    [/\bv[- ]?hals|\bv[- ]?neck/i,          /v[- ]?neck/i],
    [/\bronde hals|\bcrew ?neck/i,          /crew ?neck/i],
    [/\bcoltrui|\bturtleneck|\brollkragen/i, /turtleneck|roll ?neck/i],
    [/\bgilet|\bbodywarmer|\bvest\b/i,      /gilet|waistcoat|body ?warmer/i],
    [/\btrenchcoat/i,                       /trench/i],
    [/\bparka/i,                            /parka/i],
    [/\bbomber/i,                           /bomber/i],
    [/\bblazer|\bcolbert/i,                 /blazer/i],
  ];

  // "cardigans" → "cardigan", "shirts" → "shirt". Alleen de kale meervouds-s:
  // slimmer worden helpt hier niet en levert alleen misverstanden op.
  const enkelvoud = (w) => (w.length > 4 && /s$/.test(w) && !/ss$/.test(w) ? w.slice(0, -1) : w);

  // WAAROM KOOS kiesBlad DIT BLAD? "voorkeur" of "woorden" betekent dat de tekst
  // van het artikel het zelf zei. "neutraal" betekent dat er niets in stond en we
  // het vangblad ("Other ...") pakken omdat er gekozen moet worden. Dat verschil
  // is het enige moment waarop Vinted's eigen voorstel meer weet dan wij: hij
  // heeft de foto's gezien. Zie walkVintedCategoryPath.
  let bladReden = null;

  // Herkent Vinted's klacht "te veel hoofdletters" in de titel (zie
  // hoofdletterKlachtVinted). Stond tot 12-10-2026 onder de hoofdstroom en
  // bestond daardoor nog niet: elke geweigerde titel gaf een ReferenceError.
  const HOOFDLETTER_KLACHT_RE =
    /too many capital|hoofdletter|majuscule|gro(ß|ss)buchstabe|may[uú]scula|maiuscol|wielkich liter/i;

  // VERPLAATST NAAR HIER (16-10-2026, De Juiste Toon). Deze vier stonden ruim
  // vijftienhonderd regels lager en bestonden daardoor nog niet toen het
  // formulier werd ingevuld: sinds 1.0.390 stopte de categoriestap bij élke
  // Vinted-plaatsing met "Cannot access '_catEn' before initialization", en dan
  // koos Vinted zelf een rubriek uit de foto (een deken werd een kinderslaapzak).
  // tests/test_vinted_categories.py::test_geen_hulpwaarden_na_de_hoofdstroom
  // stond daarom rood. Nieuwe const/let horen hier, niet verderop.
  let _catEn = null, _catLok = null, _catLokPad = null;
  // Heeft de extensie de rubriek zelf vastgelegd, langs welke weg, en wat gebeurde
  // er onderweg (gaat mee in het resultaat en in de foutmelding).
  let rubriekVanOns = false, rubriekRoute = "geen";
  const rubriekSpoor = [];
  const _kaalCat = (s) => String(s || "").toLowerCase().replace(/\s+/g, " ").trim();
  const KIND_KLEDING = /^((baby|peuter)kleding( jongens| meisjes)?|jongens kleding|meisjes kleding|tieners jongens|tieners meisjes)$/;
  const KIND_VOORKEUR = [
    [/\b(meisjes?|girls?|dochter)\b/i, /^girls clothing$/i],
    [/\b(jongens?|boys?|zoon)\b/i, /^boys clothing$/i],
    [/jas\b|jasje|jassen|[a-z]jack\b|\bjackets?\b|\bcoats?\b|\bparka|\bmantel\b|duffel|trenchcoat|peacoat|bodywarmer|\bgilet/i, /^outerwear$/i],
    [/bodywarmer|\bgilet/i, /^gilets/i],
    [/regenjas|regenpak|\brain/i, /^rain/i],
    [/skijas|skibroek|skipak|sneeuwpak|\bsnow/i, /^snow/i],
    [/\bparka|\bmantel\b|duffel|trenchcoat|peacoat|\bcoats?\b/i, /^coats$/i],
    [/duffel|duffle/i, /^duffle/i],
    [/\bparka/i, /^parkas/i],
    [/trenchcoat|\btrench\b/i, /^trench/i],
    [/peacoat|\bmantel\b/i, /^peacoats/i],
    [/jas\b|jasje|jassen|[a-z]jack\b|\bjackets?\b/i, /^jackets$/i],
    [/gewatteerd|puffer|donsjas/i, /^puffer/i],
    [/fleece/i, /^fleece/i],
    [/spijkerjas|spijkerjack|jeansjas|\bdenim/i, /^denim/i],
    [/bomber/i, /^bomber/i],
    [/blazer|colbert/i, /^blazers/i],
    [/\btrui|sweater|jumper|pullover|hoodie|sweatshirt|\bvest\b|vestje|cardigan/i, /^jumpers/i],
    [/\bvest\b|vestje|cardigan/i, /^cardigans/i],
    [/\bjurk|\bdress/i, /^dresses/i],
    [/\brok\b|rokje|skirt/i, /^skirts/i],
    [/broek|jeans|legging|\bshorts?\b|trousers/i, /^trousers/i],
    [/shirt|blouse|\btop\b|topje|\bpolo/i, /^tops/i],
  ];

  // KINDERSCHOENEN: WELK BLAD (25-12-2026, platformcontrole).
  // Links een woord uit het artikel, rechts een regel onder Girls/Boys clothing >
  // Shoes. Bij elke laag wint de eerste rij waarvan de regel er staat, dus een
  // laars heeft twee rijen nodig: eerst "Snow boots", dan "Boots". De takken
  // verschillen: Clogs en Espadrilles staan bij meisjes ergens anders dan bij jongens.
  const KIND_SCHOEN = [
    [/snow ?boot|sneeuwlaars|sneeuwlaarz|moon ?boot/i, /^snow boots/i],
    [/regenlaars|regenlaarz|rubberlaars|rubberlaarz|rubber boot|rain ?boot|kaplaars|kaplaarz|wellies|wellington/i, /^wellington/i],
    [/enkellaars|enkellaarz|chelsea|ankle ?boot|bottine|veterboot|veterlaars|veterlaarz/i, /^ankle boots/i],
    [/voetbalschoen|football boot/i, /^football boots/i],
    [/wandelschoen|bergschoen|hiking/i, /^hiking/i],
    [/hardloopschoen|running/i, /^running/i],
    [/balletschoen|dansschoen|dance shoe/i, /^dance/i],
    [/basketbalschoen|basketball/i, /^basketball/i],
    [/rolschoen|rolschaats|skeeler|heelys|roller ?skate|inline ?skate/i, /^roller/i],
    [/\bschaats|ice ?skate/i, /^ice skates/i],
    [/skischoen|ski ?boot/i, /^ski boots/i],
    [/snowboardschoen|snowboard ?boot/i, /^snowboard/i],
    [/waterschoen|zwemschoen|surfschoen|aqua ?shoe|water shoe/i, /^swimming/i],
    [/voetbalschoen|football boot|wandelschoen|bergschoen|hiking|hardloopschoen|running|balletschoen|dansschoen|dance shoe|basketbalschoen|basketball|rolschoen|rolschaats|skeeler|heelys|roller ?skate|inline ?skate|\bschaats|ice ?skate|skischoen|ski ?boot|snowboardschoen|snowboard ?boot|waterschoen|zwemschoen|surfschoen|aqua ?shoe|water shoe/i, /^sports shoes/i],
    [/snow ?boot|moon ?boot|laars|laarz|wellies|wellington|chelsea|bottine|veterboot|\bboot(s|je|jes|ies?)?\b/i, /^boots$/i],
    [/babyschoen|babyslof|baby shoe|newborn|krabbelschoen/i, /^baby shoes/i],
    [/teenslipper|flip-? ?flop/i, /^flip-flops$/i],
    [/badslipper|\bslides?\b/i, /^slides$/i],
    [/sandaal|sandal/i, /^sandals$/i],
    [/teenslipper|flip-? ?flop|badslipper|\bslides?\b|sandaal|sandal/i, /^flip-flops, sandals/i],
    [/pantoffel|\bslof|huisschoen/i, /^slippers$/i],
    [/\bklomp|\bclogs?\b|\bcrocs?\b/i, /^clogs/i],
    [/\bklomp|\bclogs?\b|\bcrocs?\b/i, /^flip-flops, sandals/i],
    [/\bslippers?\b/i, /^slides$/i],
    [/\bslippers?\b/i, /^flip-flops, sandals/i],
    [/espadrille/i, /^espadrilles$/i],
    [/ballerina|mary ?jane|bandschoen/i, /^ballerinas/i],
    [/loafer|moccasin|mocassin|bootschoen|boat shoe/i, /^boat shoes/i],
    [/espadrille|ballerina|mary ?jane|bandschoen|loafer|moccasin|mocassin/i, /^flat shoes/i],
    // Geen "nette schoen": dat zegt meestal iets over de staat ("nette schoentjes, weinig gedragen").
    [/lakschoen|communie|bruids|formal/i, /^formal/i],
    [/\bhakken\b|\bhakjes|\bheels\b/i, /^heels$/i],
    [/klittenband|velcro/i, /^hook-and-loop/i],
    [/instapper|slip-? ?on/i, /^slip-on/i],
    [/sneaker|\bgymp|gymschoen|sportschoen|trainers|klittenband|velcro|instapper|slip-? ?on/i, /^trainers$/i],
  ];

  // FLEECEJACK = EIGEN BLAD (27-11-2026, Daniel, artikel 721 Ralph Lauren).
  // Een fleecejack stond in het dashboard onder "heren truien" en kwam daardoor
  // bij "Other jumpers & sweaters" uit, terwijl Vinted er een eigen blad voor
  // heeft: Clothing > Outerwear > Jackets > Fleece jackets (nagemeten in de
  // catalogus, Men 1858 en Women 1086). Alleen een duidelijke jack-uitspraak
  // telt: "fleece" direct naast jack/jas/vest, of "fleece" in de titel samen
  // met een jackwoord. Geen fleece-voering, geen gilet/bodywarmer, geen trui.
  function fleecejackPad(cat, item) {
    const c = String(cat || "").toLowerCase().trim();
    const g = String(item.gender || "").toLowerCase().trim();
    const tak = /^heren\b/.test(c) || (!/^dames\b/.test(c) && /^(heren|men)$/.test(g)) ? "Men"
      : /^dames\b/.test(c) || /^(dames|women)$/.test(g) ? "Women" : null;
    if (!tak) return null;
    const kaal = c.replace(/^(heren|dames)\s+/, "");
    if (!/^(truien|hoodies|jassen|sportjassen|vesten|truien \/ vesten)$/.test(kaal)) return null;
    const titel = `${item.title || ""} ${item.title_en || ""}`.toLowerCase();
    const alles = `${titel} ${item.description || ""}`.toLowerCase();
    const JACK = "jack(?:s|et|ets)?|jas|jasje|vest|vestje|cardigan|full[- ]?zip|zip[- ]?(?:through|up)";
    if (/\b(?:trui|sweater|jumper|pullover|hoodie|sweatshirt)\b/.test(titel) && !/fleece/.test(titel)) return null;
    if (/gilet|bodywarmer|body warmer|mouwloos|sleeveless|waistcoat/.test(titel)) return null;
    if (/fleece[- ]?(?:lined|gevoerd|voering)|(?:lined|gevoerd) (?:with|met) fleece/.test(titel)) return null;
    const naast = new RegExp(`fleece[- ]?(?:${JACK})\\b`);
    const inTitel = /fleece/.test(titel) && new RegExp(`\\b(?:${JACK})\\b`).test(titel);
    if (!naast.test(alles) && !inTitel) return null;
    return [tak, "Clothing", "Outerwear", "Jackets", "Fleece jackets"];
  }

  const job = await getJob();
  if (!job) return;
  const { id: jobId, serverUrl, payload: item } = job;

  // Inputs we must NEVER clobber when filling dynamic attribute fields.
  const PROTECTED = [
    'input[data-testid="title--input"]',
    'textarea[data-testid="description--input"]',
    'input[data-testid="price-input--input"]',
    ':is(input,button)[data-testid="catalog-select-dropdown-input"]',
  ];
  const isProtected = (el) => !!el && PROTECTED.some((s) => el.matches?.(s));

  try {
    if (job.action === "delete") {
      await deleteListingVinted(item.platform_listing_id);
      send("JOB_DONE", {});
    } else if (job.action === "content_refresh") {
      await refreshListingVinted(item);
      send("JOB_DONE", {});
    } else {
      // Staat dit item al online? Dat gebeurt als de verkoper hem zelf heeft
      // geplaatst nadat de automatische poging bleef hangen. Dan niet nóg een
      // keer plaatsen (dubbele advertentie), maar de bestaande koppelen en de
      // opdracht netjes afsluiten — daarmee verdwijnt ook het "Publishing now…"
      // kaartje dat anders eeuwig bleef staan.
      const already = await resolveCreatedVintedItem(item, item.platform_listing_id, 2500, { exact: true, vooraf: true })
        .catch(() => null);
      if (already) {
        console.log(`[Omnivaleur] Vinted create: "${item.title}" staat al online (${already.id}) — koppelen in plaats van opnieuw plaatsen`);
        send("JOB_DONE", {
          platform_listing_id: already.id,
          platform_listing_url: `${location.origin}/items/${already.id}`,
          note: "already_published_manually",
        });
        return;
      }
      // STAAT HET FORMULIER ER EIGENLIJK WEL? (Budgetheld, 01-09-2026)
      //
      // Uitgelogd — of op een onderhouds-/tussenpagina — geeft Vinted op
      // /items/new gewoon een pagina terug, alleen zonder plaatsformulier. Alle
      // invulstappen mislukken dan stil (step() logt en gaat door), en de
      // controle hieronder klaagt óók niet: die kijkt of een veld leeg is, en
      // een veld dat er niet ís, is niet leeg. Zo kon een advertentie als
      // geplaatst worden afgemeld terwijl er nooit een formulier was. De titel
      // is het veld dat op elk Vinted-formulier staat; ontbreekt die, dan is dit
      // geen plaatsformulier en stoppen we vóórdat er iets afgemeld kan worden.
      await waitForEl('input[data-testid="title--input"]', 20000).catch(() => null);
      if (!qs('input[data-testid="title--input"]')) {
        const ingelogd = document.querySelector('a[href*="/member/"], #user-menu-button, [data-testid="user-menu-button"]');
        throw new Error(ingelogd
          ? `The Vinted listing form did not load on ${location.href} — nothing was published. Open Vinted yourself and try again.`
          : `You are not signed in to Vinted on ${location.origin} — nothing was published. Log in to Vinted in this browser and publish again.`);
      }
      await fillForm(item);
      // Controleer de velden waar Vinted op blokkeert vóór we opsturen. Bleef er
      // iets leeg, dan stoppen we met een melding die zegt wát er ontbrak en met
      // welke waarde het niet lukte — een stille mislukking kostte alleen maar
      // tijd, want het formulier ging tóch niet door de validatie.
      const gaps = [];
      const sizeEl = qs(':is(input,button)[data-testid="category-size-single-grid-input"]');
      const colEl = qs(':is(input,button)[data-testid="color-select-dropdown-input"]');
      const descEl = qs('textarea[data-testid="description--input"]');
      const prijsFout = priceErrorVinted();
      // DE RODE REGEL ALLEEN HOUDT HET PLAATSEN NIET MEER TEGEN (04-09-2026).
      //
      // Hier stond: staat er een prijsmelding, dan stoppen. Dat kostte Daniel
      // het plaatsen van artikelen waarvan de prijs er gewoon in stond: hij
      // typte zelf één teken, de melding verdween, en Plaatsen werkte meteen.
      // Een melding die weggaat van een teken dat de prijs niet verandert, zegt
      // niets over de prijs. Wat wél telt is wat het formulier zelf vasthoudt.
      // De melding gaat één op één naar het dashboard, en dat is Engels. Half
      // Nederlands, half Engels leest als een storing in plaats van als uitleg.
      if (!(await prijsIsGeaccepteerd())) {
        // HET VELD TOONT DE GOEDE PRIJS EN VINTED KLAAGT NIET (Janneke, 10-10-2026).
        //
        // Zes van haar Vinted-plaatsingen stopten hier met "price (50)", zonder
        // dat Vinted iets onder het prijsveld zei. Wat het formulier op dat
        // moment vasthield werd nergens bewaard, dus niemand kon zien of de
        // prijs er echt niet in stond. Toont het veld precies de prijs en klaagt
        // Vinted niet, dan laten we Vinted bij het plaatsen zelf beslissen: een
        // prijs onder 1 neemt Vinted daar niet aan, dus er kan niets met een
        // verkeerde prijs online komen. In alle andere gevallen stoppen we zoals
        // voorheen, nu met wat er te zien was.
        const meting = await prijsVolgensFormulier();
        const veld = qs('input[data-testid="price-input--input"]');
        const besluit = prijsBesluit(item.price, veld ? veld.value : null,
                                     meting && meting.form != null ? meting.form : null, prijsFout);
        if (besluit.door) {
          prijsTwijfel = besluit.twijfel;
          clog(`prijs: ${prijsTwijfel} — Vinted beslist bij het plaatsen`);
        } else {
          gaps.push(besluit.gat);
        }
      } else if (prijsFout) {
        prijsKlachtBijPlaatsen = prijsFout;
        clog(`Vinted toont nog "${prijsFout}", maar het formulier houdt de prijs vast — toch plaatsen`);
      }
      if (descEl && !(descEl.value || "").trim()) gaps.push("description");
      if (sizeEl && !(sizeEl.value || "").trim()) gaps.push(`size (${item.size || "empty"})`);
      if (colEl && !(colEl.value || "").trim()) {
        // Neem meteen mee wat we op dat moment ZAGEN, anders is de melding niet
        // te herleiden zonder de gebruiker om een schermafbeelding te vragen.
        gaps.push(`colour (${item.color || "empty"} — ${kleurDiagnose})`);
      }
      if (gaps.length) {
        throw new Error("Vinted wouldn't accept these fields: " + gaps.join(", ") +
                        ". The tab is left open — fill them in yourself and click Upload, " +
                        "and this listing is marked as published automatically.");
      }
      // Het hoogste advertentienummer in de kast vlak vóór onze klik. Vinted-
      // nummers lopen op, dus alleen een advertentie daarboven kan de onze zijn.
      // Zonder dit pakte het zoeken na een trage plaatsing de advertentie van
      // een gelijknamig ander stuk (Janneke, 15-10-2026).
      const hoogwater = await vintedHoogwater().catch(() => null);
      // Ook de bewaker in de achtergrond moet dit getal kennen. Na de plaatsklik
      // sterft dit script vaak (Vinted gooit de pagina om), en dan vindt alleen de
      // bewaker de advertentie nog terug. Zonder het hoogwater koppelt hij bij
      // titelgenoten niets, en kreeg Janneke (17-10-2026) bij 17 jassen die gewoon
      // online stonden "Vinted mislukt".
      try { chrome.runtime.sendMessage({ type: "VINTED_HOOGWATER", naId: hoogwater }, () => chrome.runtime.lastError); } catch (_) {}
      let id;
      try {
        id = await submitListing(/\/items\/(\d+)/);
      } catch (submitErr) {
        // Een blokkade (adres / telefoon) betekent dat er niets geplaatst IS.
        // De garderobe afzoeken kost dan anderhalve minuut om te bevestigen wat
        // we al weten, en houdt ondertussen de hele wachtrij bezet.
        if (submitErr && submitErr.blokkade) throw submitErr;
        // Weigerde Vinted de titel om de hoofdletters, dan staat er zeker niets
        // online: rustiger schrijven en één keer opnieuw plaatsen.
        if (hoofdletterKlachtVinted()) {
          id = await plaatsMetRustigeTitelVinted(item);
        } else {
          // Vinted's post-upload "check in progress" review can delay the
          // /items/{id} redirect past submitListing's wait, so a timeout here does
          // NOT mean the listing failed. Confirm via the wardrobe before giving up:
          // the item appears there (as is_processing) within a minute or two, and
          // we recover its real id. Only if it never shows up is it a real failure.
          const recovered = await resolveCreatedVintedItem(item, item.platform_listing_id, 90000, { naId: hoogwater }).catch(() => null);
          if (!recovered) throw submitErr;
          id = recovered.id;
          console.log(`[Omnivaleur] Vinted create: recovered id ${id} via wardrobe after delayed redirect${recovered.processing ? " (still in Vinted review)" : ""}`);
        }
      }
      // Use the origin we actually ended up on (Vinted redirects to the
      // account's country domain), so the stored URL is the real one this
      // item lives on — critical for a later delete to hit the right domain.
      send("JOB_DONE", { platform_listing_id: id, platform_listing_url: `${location.origin}/items/${id}`,
        vinted_rubriek: { route: rubriekRoute, spoor: rubriekSpoor.slice(-6) } });
    }
  } catch (e) {
    // Ging het plaatsen mis terwijl Vinted onder het prijsveld nog klaagde? Dan
    // hoort dat in de melding, anders is niet te zien of de prijs er iets mee te
    // maken had.
    const extra = prijsKlachtBijPlaatsen && !/price/i.test(String(e))
      ? ` (Vinted also showed under the price: ${prijsKlachtBijPlaatsen})`
      : prijsTwijfel ? ` (before publishing, ${prijsTwijfel})` : "";
    const rubriek = /categor/i.test(String(e)) && rubriekSpoor.length
      ? ` | Category route: ${rubriekRoute}; ${rubriekSpoor.slice(-6).join("; ")}` : "";
    send("JOB_ERROR", null, String(e) + extra + rubriek);
  }

  // Light in-place edit: re-order the photos (a real change Vinted re-indexes on)
  // WITHOUT touching the seller's price, title, description or category — so it
  // can't misrepresent the item, change what it's listed for, or look like a
  // duplicate listing. Price is only filled if the page shows €0 (imports).
  async function refreshListingVinted(item) {
    await waitForEl('input[data-testid="price-input--input"], input[data-testid="title--input"]', 20000);
    await sleep(800);
    const priceEl = qs('input[data-testid="price-input--input"]');
    if (!priceEl) throw new Error("Vinted edit: price field not found on the edit page");

    // A price-sync job is the one case where changing the price IS the point:
    // the dashboard just repriced this item and the whole job exists to carry
    // that to Vinted. Every other refresh keeps the seller's price untouched.
    const pageNow = _num(priceEl.value);
    if (item._price_update) {
      const target = Number(item.price);
      if (!(isFinite(target) && target >= 1)) {
        throw new Error("Vinted price update: the new price must be €1.00 or more.");
      }
      if (Math.abs(pageNow - target) >= 0.01) {
        const ok = await fillPriceVinted(target);
        if (!ok) throw new Error("Vinted price update: the price field wouldn't accept the new price.");
      }
    } else if (!(isFinite(pageNow) && pageNow >= 1)) {
      // Only fill the price when the page shows €0/blank (typical for imported
      // items), using the dashboard price, so the save isn't blocked by
      // Vinted's ">= 1.0" rule.
      const target = Number(item.price);
      if (!(isFinite(target) && target >= 1)) {
        throw new Error("Vinted refresh aborted: the listing shows €0 and there's no dashboard price to fall back on. Set a price on the item first.");
      }
      const ok = await fillPriceVinted(target);
      if (!ok) throw new Error("Vinted refresh aborted: the listing had no price and it couldn't be filled from the dashboard.");
    }

    // The actual, price-safe refresh: re-order the uploaded photos. This is the
    // only edit we make, and we verify it truly changed the on-page order — if
    // it didn't, we throw rather than save-and-report-success on a no-op.
    // A price update is exempt: the price IS the change, so demanding a photo
    // shuffle on top would fail every item with fewer than three photos.
    const reordered = item._price_update ? true : await reorderPhotosVinted();
    if (!reordered) {
      throw new Error("Vinted refresh: couldn't re-order the photos while keeping the first one fixed. This needs at least 3 photos, and Vinted must accept the drag. Nothing was changed — use refresh 2 (relist) instead.");
    }

    // Vinted keurt bij het opslaan de HELE advertentie, niet alleen het veld dat
    // wij veranderden. Een oudere of geïmporteerde advertentie die een inmiddels
    // verplicht veld mist — meestal de maat — wordt daarom geweigerd: het
    // formulier blijft gewoon staan met "Fill in size to continue" eronder. Van
    // buitenaf is dat niet te onderscheiden van "hij drukt niet op opslaan", en
    // precies zo werd het gemeld. Dus eerst aanvullen wat we uit het dashboard
    // kunnen halen; wat dan nog ontbreekt, staat straks met naam in de fout.
    await topUpRequiredFieldsVinted(item);

    // Save/update button — Vinted's edit page uses the same testid as create ("Save"/"Update").
    const saveBtn = [...document.querySelectorAll('button[data-testid], button')]
      .find(b => b.offsetParent !== null && /^(save|update|opslaan|bijwerken)$/i.test(b.textContent.trim()));
    if (!saveBtn) throw new Error("Vinted edit: save/update button not found");
    await sleep(300);
    // De opslagklik stuurt het tabblad weg en dan sterft dit script vaak voor
    // het JOB_DONE kan sturen. Met deze vlag herkent de achtergrond de landing
    // op de advertentie zelf als geslaagd opslaan (zie background.js).
    try { chrome.runtime.sendMessage({ type: "SUBMIT_CLICKED" }, () => chrome.runtime.lastError); } catch (_) {}
    await sleep(150);
    saveBtn.click();

    // Verify the save actually went through instead of blindly reporting success.
    // Failure signals we watch for: the price field flips aria-invalid, a visible
    // validation/error message appears, or we simply stay on the edit form. A real
    // save either navigates away from the edit page or closes the price field.
    for (let i = 0; i < 12; i++) {
      await sleep(600);
      const stillEditing = qs('input[data-testid="price-input--input"]');
      if (!stillEditing) return; // navigated away → saved
      if (stillEditing.getAttribute("aria-invalid") === "true" || _num(stillEditing.value) < 1) {
        throw new Error("Vinted refresh: save was rejected — the price is invalid (Vinted requires €1.00 or more).");
      }
      // Elke klacht van het formulier telt, niet alleen die over de prijs. Een
      // geweigerde opslag om een leeg maatveld gaf hiervoor de nietszeggende
      // "could not be verified" terug, terwijl Vinted er letterlijk bij zette
      // wat er miste.
      const klachten = formErrorsVinted();
      if (klachten.length) {
        throw new Error("Vinted refresh: save was rejected — " + klachten.join(" · ") + saveHintVinted(item, klachten));
      }
    }
    // Still on the edit form after ~7s with no visible error — treat as failure
    // rather than falsely reporting success (nothing verified as saved).
    // Zonder zichtbare melding kunnen we nog steeds zeggen wélk verplicht veld
    // leeg staat; dat is negen van de tien keer waar Vinted op blokkeert.
    const nogLeeg = emptyRequiredFieldsVinted();
    throw new Error("Vinted refresh: clicked Save but the edit form never closed — the update could not be verified." +
      (nogLeeg.length ? " Still empty on the Vinted form: " + nogLeeg.join(", ") + "." : "") +
      saveHintVinted(item, nogLeeg));
  }

  // Vult velden aan die op de Vinted-pagina leeg staan, met wat het dashboard
  // van dit item weet. Raakt uitsluitend LEGE velden aan — wat de verkoper daar
  // zelf heeft staan blijft onaangeroerd, ook bij een prijswijziging.
  async function topUpRequiredFieldsVinted(item) {
    const gevuld = [];
    const maatVeld = () => qs(':is(input,button)[data-testid="category-size-single-grid-input"]')
      || [...document.querySelectorAll(':is(input,button)[data-testid^="category-size"][data-testid$="-input"]')]
        .find(e => e.offsetParent) || null;

    if (maatVeld() && !sizeIsFilledVinted() && String(item.size || "").trim()) {
      // Dezelfde herhaling als bij het plaatsen: welke vorm het maatveld
      // aanneemt hangt van de categorie af, en één poging is geregeld te vroeg.
      for (let poging = 0; poging < 3 && !sizeIsFilledVinted(); poging++) {
        await fillAttributeVinted(["size"], String(item.size));
        await sleep(500);
      }
      if (sizeIsFilledVinted()) gevuld.push("size");
      else console.warn("[Omnivaleur] Vinted edit: maat bleef leeg na herhalen:", item.size);
    }

    if (gevuld.length) {
      clog("edit: leeg veld aangevuld vóór opslaan — " + gevuld.join(", "));
      // Laat geen open paneel over de opslaanknop heen staan.
      const buiten = qs('input[data-testid="title--input"]');
      if (buiten) { realClickEl(buiten); await sleep(400); }
    }
    return gevuld;
  }

  // TE VEEL HOOFDLETTERS IN DE TITEL (10-10-2026, Daniel).
  //
  // "Vermarc Cycling Kit Men XL - Shanks Group ATM REYM Jersey" kwam terug met
  // "Title contains too many capital letters, try using lowercase letters" en
  // het formulier bleef open staan. Vinted controleert dat pas op de server,
  // bij het plaatsen, en de grens is geen vast percentage: een live titel met
  // 44% hoofdletters stond er gewoon. Raden vooraf kan dus niet; we lezen de
  // klacht na het plaatsen en schrijven de titel dan rustig: kleine letters,
  // alleen het eerste woord en de woorden van het merk met een hoofdletter.
  // HOOFDLETTER_KLACHT_RE staat boven `await getJob()`, zie daar.

  // Alleen rond het titelvak kijken: de melding staat er direct onder, en zo
  // telt een woord als "hoofdletter" in de omschrijving nooit mee.
  function hoofdletterKlachtVinted() {
    let n = qs('input[data-testid="title--input"]');
    for (let i = 0; i < 5 && n; i++, n = n.parentElement) {
      if (HOOFDLETTER_KLACHT_RE.test(n.innerText || "")) return true;
    }
    return false;
  }

  function rustigeTitelVinted(titel, merk) {
    const merkWoorden = new Set(String(merk || "").toLocaleLowerCase().split(/\s+/).filter((w) => w.length > 1));
    let eerste = true;
    return String(titel || "").replace(/\p{L}[\p{L}\p{M}'’]*/gu, (woord) => {
      const laag = woord.toLocaleLowerCase();
      const hoofd = eerste || merkWoorden.has(laag);
      eerste = false;
      return hoofd ? laag.charAt(0).toLocaleUpperCase() + laag.slice(1) : laag;
    });
  }

  async function plaatsMetRustigeTitelVinted(item) {
    const titleEl = qs('input[data-testid="title--input"]');
    const oud = titleEl ? titleEl.value : (item.title || "");
    const rustig = rustigeTitelVinted(oud, item.brand).slice(0, 100);
    if (!titleEl || rustig === oud) {
      throw new Error(`Vinted rejected the title for too many capital letters: "${oud}". ` +
        "Nothing was published. Change the title in the dashboard and publish again.");
    }
    clog(`plaatsen: Vinted vond de titel te schreeuwerig, opnieuw met "${rustig}"`);
    fillInput(titleEl, rustig);
    await sleep(600);
    try {
      return await submitListing(/\/items\/(\d+)/);
    } catch (e) {
      if (hoofdletterKlachtVinted()) {
        throw new Error(`Vinted still found too many capital letters, even in "${rustig}". ` +
          "Nothing was published. Change the title in the dashboard and publish again.");
      }
      throw e;
    }
  }

  // Waar klaagt het formulier over, in Vinted's eigen woorden?
  function formErrorsVinted() {
    const gezien = new Set();
    const regels = [];
    for (const e of document.querySelectorAll('[class*="validation" i], [role="alert"], [class*="error" i]')) {
      if (e.offsetParent === null) continue;
      const t = (e.textContent || "").replace(/\s+/g, " ").trim();
      if (!t || t.length > 160 || gezien.has(t) || !FORM_ERR_RE.test(t)) continue;
      gezien.add(t);
      regels.push(t);
    }
    // Alleen de meest specifieke regels: een omhullend blok herhaalt de tekst
    // van zijn kind, en dan zou dezelfde klacht er twee keer in staan.
    return regels.filter(t => !regels.some(o => o !== t && t.includes(o)));
  }

  // Welke velden waar Vinted op blokkeert staan op dit moment zichtbaar leeg.
  function emptyRequiredFieldsVinted() {
    const leeg = [];
    const maat = qs(':is(input,button)[data-testid="category-size-single-grid-input"]')
      || [...document.querySelectorAll(':is(input,button)[data-testid^="category-size"][data-testid$="-input"]')]
        .find(e => e.offsetParent);
    if (maat && !(maat.value || "").trim()) leeg.push("size");
    for (const [naam, sel] of [
      ["colour",    ':is(input,button)[data-testid="color-select-dropdown-input"]'],
      ["condition", ':is(input,button)[data-testid="category-condition-single-list-input"]'],
      ["category",  ':is(input,button)[data-testid="catalog-select-dropdown-input"]'],
    ]) {
      const el = qs(sel);
      if (el && el.offsetParent !== null && !(el.value || "").trim()) leeg.push(naam);
    }
    return leeg;
  }

  // Eén regel die de gebruiker écht verder helpt. Verreweg het vaakst: Vinted
  // wil een maat op een advertentie die er nooit een had, en het item in
  // Omnivaleur heeft er ook geen — dan lost opnieuw proberen niets op.
  function saveHintVinted(item, klachten) {
    const tekst = (klachten || []).join(" ").toLowerCase();
    if (!/size|maat/.test(tekst)) return "";
    return String(item.size || "").trim()
      ? ` Omnivaleur has size "${item.size}" for this item but Vinted wouldn't accept it — set the size on the Vinted page yourself and click Save.`
      : " This item has no size in Omnivaleur, so it can't be filled in for you — add the size to the item and try again.";
  }

  // Locate the uploaded-photo tiles on the edit page. Verified live against
  // Vinted's edit DOM (2026-07): the photos live in [data-testid="media-upload-grid"]
  // and each draggable tile is a ".u-cursor-grab" wrapping [data-testid="image-wrapper-N"].
  // Scoping to that grid is essential — a broad img search also matches the site
  // logo and the account avatar, which must never be treated as photo tiles.
  function findPhotoTiles() {
    const grid = document.querySelector('[data-testid="media-upload-grid"], .media-select__grid');
    if (grid) {
      const grabs = [...grid.querySelectorAll('.u-cursor-grab')]
        .filter((t) => t.offsetParent !== null && t.querySelector("img"));
      if (grabs.length >= 2) return grabs;
      // Same grid, but pin to the numbered image wrappers if the grab class drifts.
      const wraps = [...grid.querySelectorAll('[data-testid^="image-wrapper-"]')]
        .filter((t) => t.offsetParent !== null && t.querySelector("img"));
      if (wraps.length >= 2) return wraps;
    }
    // Last-resort fallback if the grid testid changes: any draggable tile with an
    // <img>, but NOT scoped to a header/nav so we skip the logo/avatar.
    const loose = [...document.querySelectorAll('.u-cursor-grab, [draggable="true"]')]
      .filter((t) => t.offsetParent !== null && t.querySelector?.("img") &&
                     !t.closest("header, nav, [class*='header' i], [class*='Header' i]"));
    return loose.length >= 2 ? loose : [];
  }

  // Signature of the current photo order (last chars of each src) so we can prove
  // a re-order actually happened rather than trusting the drag blindly.
  function photoOrderSig() {
    return findPhotoTiles().map((t) => {
      const im = t.querySelector("img");
      return (im?.currentSrc || im?.src || "").slice(-48);
    }).join("|");
  }

  // Pointer-based drag (dnd-kit / most modern React sortables listen to pointer
  // events, NOT native HTML5 drag). Moves src onto dst in several small steps.
  async function pointerDragTile(src, dst) {
    const r1 = src.getBoundingClientRect(), r2 = dst.getBoundingClientRect();
    const from = { x: r1.left + r1.width / 2, y: r1.top + r1.height / 2 };
    const to = { x: r2.left + r2.width / 2, y: r2.top + r2.height / 2 };
    const ev = (x, y, extra = {}) => ({ bubbles: true, cancelable: true, composed: true,
      clientX: x, clientY: y, pointerId: 1, pointerType: "mouse", isPrimary: true,
      button: 0, buttons: 1, ...extra });
    src.dispatchEvent(new PointerEvent("pointerdown", ev(from.x, from.y)));
    src.dispatchEvent(new MouseEvent("mousedown", ev(from.x, from.y)));
    await sleep(150);
    const steps = 10;
    for (let i = 1; i <= steps; i++) {
      const x = from.x + (to.x - from.x) * (i / steps);
      const y = from.y + (to.y - from.y) * (i / steps);
      const over = document.elementFromPoint(x, y) || dst;
      over.dispatchEvent(new PointerEvent("pointermove", ev(x, y)));
      over.dispatchEvent(new MouseEvent("mousemove", ev(x, y)));
      await sleep(55);
    }
    dst.dispatchEvent(new PointerEvent("pointerup", ev(to.x, to.y, { buttons: 0 })));
    dst.dispatchEvent(new MouseEvent("mouseup", ev(to.x, to.y, { buttons: 0 })));
  }

  // Native HTML5 drag-and-drop fallback (for sortables that use the DnD API).
  async function html5DragTile(src, dst) {
    const dt = new DataTransfer();
    const r1 = src.getBoundingClientRect(), r2 = dst.getBoundingClientRect();
    const fire = (type, el, r) => el.dispatchEvent(new DragEvent(type, {
      bubbles: true, cancelable: true, composed: true, dataTransfer: dt,
      clientX: r.left + r.width / 2, clientY: r.top + r.height / 2 }));
    fire("dragstart", src, r1); await sleep(100);
    fire("dragenter", dst, r2); await sleep(100);
    fire("dragover", dst, r2); await sleep(100);
    fire("drop", dst, r2); await sleep(100);
    fire("dragend", src, r1);
  }

  // Re-order the listing's photos WITHOUT ever moving the first (main) photo —
  // that's usually the most important one, so we leave it pinned in place and
  // only shuffle the rest. We move the SECOND photo to the end. This needs at
  // least 3 photos (with 2, any change would touch the first). Verifies the
  // order actually changed AND that photo #1 is unchanged; returns false if it
  // couldn't, so the caller fails honestly instead of saving a no-op.
  async function reorderPhotosVinted() {
    let tiles = findPhotoTiles();
    if (tiles.length < 3) return false; // can't reorder photos 2..N and keep #1 fixed
    const before = photoOrderSig();
    const firstBefore = before.split("|")[0];

    const changedAndFirstIntact = () => {
      const sig = photoOrderSig();
      return sig !== before && sig.split("|")[0] === firstBefore;
    };

    // Move the second photo to the end (pointer drag first, HTML5 as fallback).
    await pointerDragTile(tiles[1], tiles[tiles.length - 1]);
    await sleep(700);
    if (changedAndFirstIntact()) return true;

    tiles = findPhotoTiles();
    if (tiles.length < 3) return false;
    await html5DragTile(tiles[1], tiles[tiles.length - 1]);
    await sleep(700);
    return changedAndFirstIntact();
  }

  // A testid that belongs to a PHOTO remove button ("×" on each thumbnail on the
  // edit page: media-select-grid-delete-button-N), NOT the delete-listing button.
  // Matching these by a loose "delete" substring would delete a photo instead of
  // the listing — verified live 2026-07. Always exclude them.

  // Find the seller's "Delete listing" control on the current item page. The real
  // control has the exact testid "item-delete-button" (verified live 2026-07) and
  // opens a confirm dialog with item-delete-confirmation-button / -cancelation-button.
  // Returns the clickable element (or a {__needsOpen} wrapper), or null.
  function findDeleteEntryPoint() {
    // Layer 1: the exact delete-listing button, matched by its precise testid.
    // It can render briefly hidden (0x0) before the item-details panel lays out,
    // so we accept it regardless of current visibility and scroll it into view
    // before clicking (see deleteListingVinted). NEVER a loose "delete" match —
    // that hits the per-photo remove buttons on the edit page.
    const exact = document.querySelector('[data-testid="item-delete-button"]');
    if (exact) return exact;

    // Layer 2: open a kebab/"..."/actions dropdown, then look inside it (older layouts).
    const actionsBtn = document.querySelector(
      '[data-testid="item-actions-button"], [data-testid="item-menu-button"], ' +
      '[data-testid="item-page-actions-dropdown-button"], [data-testid*="kebab"], ' +
      'button[aria-label*="more" i], button[aria-label*="actions" i], button[aria-label*="options" i]'
    ) || [...document.querySelectorAll('button')].find(b =>
      b.offsetParent !== null && b.querySelector('svg') && !b.textContent.trim() &&
      /kebab|dots|more|menu/i.test(b.className + " " + (b.getAttribute("aria-label") || ""))
    );
    if (actionsBtn) return { __needsOpen: actionsBtn };

    // Layer 3: a visible button/link literally labelled "Delete" (whole word) —
    // but never a per-photo remove button (those carry no text but we guard anyway).
    const el = [...document.querySelectorAll('button, a, [role="menuitem"], [role="button"]')]
      .find(e => e.offsetParent !== null && !isPhotoDeleteTestid(e.dataset.testid) &&
                 /^\s*delete\s*$/i.test(e.textContent));
    if (el) return el;

    return null;
  }

  // Discover the logged-in member id from the item page (you are the seller of
  // your own item). Needed for the wardrobe endpoint, which is the ONLY item
  // API we've confirmed works reliably on the country domain (the single-item
  // /api/v2/items/{id} endpoint 404s even for a live own-item, so we can't
  // trust it for verification).
  async function getVintedUserId() {
    let id = null;
    for (const a of document.querySelectorAll('a[href*="/member/"]')) {
      const m = (a.getAttribute("href") || "").match(/\/member\/(\d+)/);
      if (m) { id = m[1]; break; }
    }
    if (id) return id;
    // Fall back to opening the account menu, which exposes /member/{id}.
    document.querySelector('#user-menu-button, [data-testid="user-menu-button"]')?.click();
    await sleep(600);
    for (const a of document.querySelectorAll('a[href*="/member/"]')) {
      const m = (a.getAttribute("href") || "").match(/\/member\/(\d+)/);
      if (m) { id = m[1]; break; }
    }
    return id;
  }

  // Is this listing id currently present in the user's own wardrobe (i.e. still
  // live)? Returns true/false, or null if we couldn't read the wardrobe at all.
  //
  // MUST page through the whole wardrobe: Vinted caps per_page server-side and
  // silently returns fewer items than asked, so a single "page=1&per_page=200"
  // call only ever proves the NEWEST slice. Older listings fell outside it and
  // were reported absent, which aborted their delete ("not in your wardrobe")
  // even though they were live — verified live 2026-07 on item 8557510561.
  // Only "walked every page without a hit" may return false; any page that
  // fails to load returns null (unknown), never false.

  async function isInWardrobe(userId, listingId) {
    const want = String(listingId);
    try {
      for (let page = 1; page <= WARDROBE_MAX_PAGES; page++) {
        const res = await fetch(
          `/api/v2/wardrobe/${userId}/items?order=newest_first&page=${page}&per_page=${WARDROBE_PER_PAGE}`,
          { headers: { Accept: "application/json" } }
        );
        if (!res.ok) return null;
        const data = await res.json();
        if (data.code && data.code !== 0) return null;
        const items = data.items || [];
        if (items.some(it => String(it.id) === want)) return true;

        // Stop when the wardrobe is exhausted. Prefer Vinted's own pagination
        // metadata; fall back to "short/empty page means last page".
        const pg = data.pagination || {};
        if (items.length === 0) return false;
        if (pg.total_pages && page >= pg.total_pages) return false;
        if (!pg.total_pages && items.length < WARDROBE_PER_PAGE) return false;
      }
      // Ran out of pages without ever seeing the end — we cannot honestly claim
      // the item is absent, so report "unknown" rather than a false negative.
      return null;
    } catch (e) {
      return null;
    }
  }

  // After clicking Upload, Vinted often runs a "check in progress" review before
  // it redirects to /items/{id} — so submitListing's URL-wait can time out even
  // though the item WAS created (it goes live minutes later). Rather than falsely
  // reporting "Relist failed", we confirm the item exists by finding it in the
  // wardrobe (it shows up there as is_processing within a minute or two) and
  // recover its real id. Returns {id} or null if it truly never appeared.
  // `excludeId` is the old (deleted) listing id on a relist, so we never mistake
  // it for the new one.
  async function resolveCreatedVintedItem(item, excludeId, timeoutMs, opts = {}) {
    const norm = (s) => String(s || "").toLowerCase().replace(/[^a-z0-9]/g, "");
    const target = norm(item.title);
    if (!target) return null;

    const bezet = new Set((item._vinted_bezet || []).map(String));
    // TITELGENOTEN: andere artikelen van deze verkoper met dezelfde titel (de
    // server telt ze, zie _vinted_titelgenoten_meegeven in jobs.py). Dan zegt
    // een gelijke titel niet meer wiens advertentie het is. Janneke, 15-10-2026:
    // de groene jas kreeg zo de advertentie van een andere jas, en bij de
    // verkoop ging de verkeerde van Marktplaats af. Een dubbele advertentie is
    // minder erg dan een verkeerde koppeling.
    const serverGenoten = Number(item._vinted_titelgenoten || 0) > 0 || bezet.size > 0;
    const naId = opts.naId != null && Number.isFinite(Number(opts.naId)) ? Number(opts.naId) : null;
    // De prijs van een kastadvertentie tegen die van het artikel. Onbekend aan
    // een van beide kanten telt niet als tegenspraak; een cent verschil wel.
    const prijsKlopt = (it) => {
      const ruw = it && (it.price && typeof it.price === "object" ? it.price.amount : it.price);
      const hun = Number(String(ruw ?? "").replace(",", "."));
      const onze = Number(String(item.price != null ? item.price : "").replace(",", "."));
      if (ruw == null || ruw === "" || !Number.isFinite(hun) || hun <= 0) return true;
      if (!Number.isFinite(onze) || onze <= 0) return true;
      return Math.abs(hun - onze) < 0.01;
    };
    const userId = await getVintedUserId();
    if (!userId) return null;

    const deadline = Date.now() + timeoutMs;
    // First pass immediately, then poll — the item can take a moment to register.
    while (Date.now() < deadline) {
      try {
        const res = await fetch(
          `/api/v2/wardrobe/${userId}/items?order=newest_first&page=1&per_page=50`,
          { headers: { Accept: "application/json" } }
        );
        if (res.ok) {
          const data = await res.json();
          const items = (data && data.items) || [];
          const titelPast = (it) => {
            const t = norm(it.title);
            if (!t) return false;
            // exact: alleen een volledig gelijke titel telt. Gebruikt door de
            // controle vooraf, waar een losse gelijkenis het verkeerde item aan
            // de advertentie zou kunnen koppelen.
            // Anders: gelijk, of de onze ingekort (we typen hooguit 100 tekens).
            // Nooit een LANGERE titel: die is van een ander stuk. Janneke
            // (14-10-2026): "Trui Lyle & Scott maat 110-116" pakte zo de net
            // geplaatste "... (donkerblauw)", en Delist op de groene trui haalde
            // daarna de donkerblauwe van Vinted.
            return opts.exact ? t === target : target.includes(t);
          };
          // Staan er in de kast zelf al twee met deze titel (ook verkochte of
          // die van een ander artikel), dan zijn het titelgenoten, ook als de
          // server dat niet wist.
          const genoten = serverGenoten || items.filter(titelPast).length > 1;
          // Vooraf ("staat hij al online?") is er geen bewijs dat een advertentie
          // van DIT stuk is: bij titelgenoten nooit koppelen, gewoon plaatsen.
          if (opts.vooraf && genoten) return null;
          // Na de klik: zonder het hoogwater van vlak ervoor is er bij
          // titelgenoten geen bewijs dat de advertentie van ons komt.
          if (genoten && naId == null) return null;
          const kandidaten = items.filter((it) => {
            if (String(it.id) === String(excludeId)) return false;
            // Advertenties van een ánder artikel met dezelfde titel (de server
            // geeft ze mee, zie _vinted_titelgenoten_meegeven in jobs.py). Twee
            // stukken met één titel zijn anders niet uit elkaar te houden: de
            // tweede jas kreeg de advertentie van de eerste (Janneke, 09-10-2026).
            if (bezet.has(String(it.id))) return false;
            // Verkochte, beëindigde en concept-advertenties tellen niet mee: die
            // staan wel in de garderobe maar zijn niet "het item staat online".
            if (it.is_closed || it.is_draft) return false;
            // Pas na onze klik verschenen: Vinted-nummers lopen op.
            if (naId != null && !(Number(it.id) > naId)) return false;
            // Een andere prijs is een ander stuk.
            if (!prijsKlopt(it)) return false;
            return titelPast(it);
          });
          // newest_first: zonder titelgenoten is de eerste de onze (een
          // herplaatsing zet er precies één nieuwe bij). Met titelgenoten moet
          // het er precies één zijn, anders weten we niet welke.
          const hit = genoten ? (kandidaten.length === 1 ? kandidaten[0] : null) : kandidaten[0];
          if (hit) return { id: String(hit.id), processing: !!hit.is_processing };
          if (genoten && kandidaten.length > 1) return null;
        }
      } catch (_) { /* transient — keep polling */ }
      await sleep(3000);
    }
    return null;
  }

  // Hoogste advertentienummer in de eigen kast (alle soorten), of null.
  async function vintedHoogwater() {
    const userId = await getVintedUserId();
    if (!userId) return null;
    const res = await fetch(`/api/v2/wardrobe/${userId}/items?order=newest_first&page=1&per_page=50`,
                            { headers: { Accept: "application/json" } });
    if (!res.ok) return null;
    const items = ((await res.json()) || {}).items || [];
    const nrs = items.map((it) => Number(it.id)).filter(Number.isFinite);
    return nrs.length ? Math.max(...nrs) : 0;
  }


  async function deleteListingVinted(listingId) {
    // We're on the item page on its real country origin (e.g. vinted.nl) —
    // getDeleteUrl now navigates to the stored listing URL, so location.origin
    // is the domain where this item AND the wardrobe API actually live.
    await waitForEl('[data-testid="item-details"], .item-details, main', 15000);
    await sleep(1000);

    // Establish ground truth BEFORE deleting: the item must be present in the
    // user's own wardrobe on this origin. If we can't confirm that, we refuse
    // to proceed rather than click blindly and risk a false success.
    const userId = await getVintedUserId();
    if (!userId) throw new Error("Could not determine your Vinted member id on " + location.origin + " — make sure you're logged into this Vinted account.");

    const presentBefore = await isInWardrobe(userId, listingId);
    if (presentBefore === null) throw new Error(`Could not read your Vinted wardrobe on ${location.origin} to verify item ${listingId} — aborting to avoid an unverified delete.`);
    if (presentBefore === false) throw new Error(`Vinted item ${listingId} is not in your wardrobe on ${location.origin} — it may already be gone or belong to a different account; nothing to delete.`);

    // The click → confirm → verify sequence is retried a few times: the most
    // common relist-delete failures are transient (the actions menu didn't open,
    // the confirm modal rendered a beat late, or the wardrobe API lagged behind
    // the delete). Each attempt re-locates the control from scratch on the SAME
    // page load — Vinted's own confirm dialog is idempotent, and every attempt
    // re-verifies against the wardrobe, so a retry can never double-delete or
    // report a false success. Only after all attempts fail do we surface an error.
    const MAX_DELETE_ATTEMPTS = 3;
    let lastErr = null;
    for (let attempt = 1; attempt <= MAX_DELETE_ATTEMPTS; attempt++) {
      try {
        // If a previous attempt's click already removed it, we're done — verify
        // and stop before clicking anything again.
        if (attempt > 1 && (await isInWardrobe(userId, listingId)) === false) return;

        await _attemptDeleteClickAndConfirm(listingId);

        // Verify the item is actually gone from the wardrobe before reporting
        // success — the same reliable endpoint we used for the pre-check.
        // Wardrobe can lag a moment after delete, so poll a few times.
        let goneAfter = false;
        for (let i = 0; i < 4; i++) {
          const present = await isInWardrobe(userId, listingId);
          if (present === false) { goneAfter = true; break; }
          if (present === null) throw new Error(`Could not re-read your Vinted wardrobe on ${location.origin} to confirm deletion of ${listingId}.`);
          await sleep(1500);
        }
        if (goneAfter) return;  // confirmed removed — success
        throw new Error(`Vinted listing ${listingId} is still in your wardrobe after confirming delete — removal was not verified`);
      } catch (e) {
        lastErr = e;
        if (attempt < MAX_DELETE_ATTEMPTS) {
          // Close any half-open menu/modal so the next attempt starts clean, then
          // give the page a moment to settle before re-locating the control.
          document.querySelector('[data-testid="item-delete-cancelation-button"]')?.click();
          document.body?.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true }));
          await sleep(1500);
        }
      }
    }
    throw lastErr || new Error(`Could not delete Vinted listing ${listingId} after ${MAX_DELETE_ATTEMPTS} attempts`);
  }

  // One delete attempt: (re)locate the delete control, click it, and confirm in
  // the modal. Split out of deleteListingVinted so the whole click→confirm
  // sequence can be retried cleanly on a transient failure. Throws on any missing
  // control; never verifies success itself (the caller polls the wardrobe).
  async function _attemptDeleteClickAndConfirm(listingId) {
    // Wait specifically for the delete-listing button to exist (it renders a beat
    // after the item-details panel), then locate the entry point.
    await waitForEl('[data-testid="item-delete-button"], [data-testid="item-actions-button"], [data-testid="item-menu-button"]', 8000).catch(() => {});
    let entry = findDeleteEntryPoint();

    if (!entry) throw new Error("Delete control not found on Vinted item page for ID " + listingId + " — Vinted may have changed its page layout");

    let deleteEl;
    if (entry.__needsOpen) {
      entry.__needsOpen.click();
      await sleep(600);
      const menu = document.querySelector('[role="menu"], [role="listbox"], [data-testid*="dropdown"], [data-testid*="modal"]') || document;
      deleteEl = menu.querySelector('[data-testid="item-delete-button"]')
        || [...menu.querySelectorAll('button, a, [role="menuitem"]')]
          .find(el => !isPhotoDeleteTestid(el.dataset.testid) && /^\s*delete\s*$/i.test(el.textContent));
      if (!deleteEl) throw new Error("Delete option not found in Vinted actions menu for ID " + listingId);
    } else {
      deleteEl = entry;
    }
    // The button can be laid out at 0x0 until scrolled into view; force layout so
    // the click reliably opens the confirm dialog.
    deleteEl.scrollIntoView({ block: "center" });
    await sleep(300);
    deleteEl.click();
    await sleep(1000);

    // Confirm in the modal — required, not optional. The real dialog exposes the
    // exact testid item-delete-confirmation-button (button reads "Confirm and
    // delete") alongside item-delete-cancelation-button ("Cancel"). Prefer the
    // exact confirm testid; only fall back to text matching, and NEVER match the
    // cancel button or a per-photo remove button. Wait briefly for it to render.
    //
    // Zoek NOOIT in "het eerste venster op de pagina". Het cookiescherm van
    // OneTrust draagt op vinted.nl exact dezelfde kenmerken (role="dialog",
    // aria-modal="true"), hangt als 179e blok in de body en blijft er na
    // wegklikken onzichtbaar in staan — dus vóór het verwijdervenster, dat
    // React er pas daarna onderaan bij hangt. Op 10-09-2026 strandde daardoor
    // elke Vinted-herplaatsing terwijl "Confirm and delete" gewoon op het
    // scherm stond. Vandaar: eerst het exacte kenmerk in de hele pagina, dan
    // pas per venster van achteren naar voren, en toestemmingsschermen eruit.
    const TOESTEMMING = '#onetrust-consent-sdk, #onetrust-banner-sdk, #onetrust-pc-sdk, '
                      + '#didomi-host, #usercentrics-root, [id*="cookie" i], [class*="cookie" i], '
                      + '[id*="consent" i], [class*="consent" i], [id*="didomi" i]';
    const bruikbaar = el => {
      if (!el || el.disabled || el.closest(TOESTEMMING)) return false;
      const t = el.textContent.trim();
      const tid = el.dataset.testid || "";
      if (/annuleer|cancel|terug|back/i.test(t) || /cancel/i.test(tid) || isPhotoDeleteTestid(tid)) return false;
      return true;
    };
    const zichtbaarEl = el => el.offsetParent !== null || el.getClientRects().length > 0;
    const zoekConfirm = () => {
      const exact = [...document.querySelectorAll('[data-testid="item-delete-confirmation-button"]')]
        .find(el => bruikbaar(el) && zichtbaarEl(el));
      if (exact) return exact;
      const vensters = [...document.querySelectorAll('[role="dialog"], [role="alertdialog"], [aria-modal="true"], [data-testid*="modal"], .ReactModal__Content')]
        .filter(v => !v.closest(TOESTEMMING)).reverse();
      const past = el => bruikbaar(el) && zichtbaarEl(el)
        && /confirm|delete|verwijder|remove|\byes\b|\bja\b/i.test(el.textContent.trim());
      for (const v of vensters) {
        const k = [...v.querySelectorAll('button, a[role="button"]')].reverse().find(past);
        if (k) return k;
      }
      return [...document.querySelectorAll('button, a[role="button"]')].reverse().find(past) || null;
    };
    let confirmBtn = null;
    for (let i = 0; i < 6 && !confirmBtn; i++) {
      confirmBtn = zoekConfirm();
      if (!confirmBtn) await sleep(500);
    }
    if (!confirmBtn) throw new Error("Confirm-delete button not found on Vinted for ID " + listingId + " — deletion was not confirmed");
    confirmBtn.click();
    await sleep(1500);
  }

  // Sommige tegels (kleur) reageren pas nadat de muis er echt overheen is
  // bewogen: React zet zijn klik-handler pas bij hover. Een kale click-reeks
  // wordt dan genegeerd — precies het gedrag waarbij de kleur leeg bleef.
  function humanClickEl(el) {
    if (!el) return;
    const r = el.getBoundingClientRect();
    const o = { bubbles: true, cancelable: true, view: window,
      clientX: r.left + r.width / 2, clientY: r.top + r.height / 2 };
    el.dispatchEvent(new PointerEvent("pointerover", o));
    el.dispatchEvent(new MouseEvent("mouseover", o));
    el.dispatchEvent(new PointerEvent("pointermove", o));
    el.dispatchEvent(new MouseEvent("mousemove", o));
    realClickEl(el);
  }

  function realClickEl(el) {
    if (!el) return;
    const r = el.getBoundingClientRect();
    const o = { bubbles: true, cancelable: true, view: window,
      clientX: r.left + r.width / 2, clientY: r.top + r.height / 2 };
    for (const t of ["pointerdown", "mousedown", "pointerup", "mouseup", "click"]) {
      el.dispatchEvent(new (t.startsWith("pointer") ? PointerEvent : MouseEvent)(t, o));
    }
  }

  // Has Vinted accepted a size? Its size trigger is a readonly input whose value
  // holds the chosen size ("M"), empty as long as the field is untouched.
  function sizeIsFilledVinted() {
    const el = document.querySelector(':is(input,button)[data-testid="category-size-single-grid-input"]')
      || [...document.querySelectorAll(':is(input,button)[data-testid^="category-size"][data-testid$="-input"]')]
        .find(e => e.offsetParent);
    return !!(el && (el.value || "").trim());
  }

  // MAAT UIT DE AFMETING (16-10-2026, De Juiste Toon).
  //
  // Dekens en kussens hebben op Vinted een verplichte maat, en die maat is een
  // afmeting: "70 x 90 cm" … "150 x 200 cm" en "Overige" (gemeten op vinted.nl,
  // Dekens en Decoratieve kussens). Bij ons heeft een deken geen maat, wel een
  // afmeting in de titel ("Zigzag Granny Deken 180/125"), en dus weigerde
  // Vinted met "size (empty)". Biedt Vinted precies die afmeting aan, in welke
  // volgorde ook, dan die; anders de keuze zonder getal, Overige. Nooit de
  // dichtstbijzijnde: dan staat er een maat in de advertentie die niet klopt.
  function afmetingUitTekst(item) {
    const re = /(\d{2,3})\s*(?:x|×|\*|\/|bij)\s*(\d{2,3})(?!\d)/i;
    const m = String(item.title || "").match(re) || String(item.description || "").match(re);
    return m ? [parseInt(m[1], 10), parseInt(m[2], 10)] : null;
  }
  function kiesAfmetingOptie(labels, afm) {
    const maten = labels.map((l) => {
      const m = String(l).match(/(\d{2,3})\s*[x×]\s*(\d{2,3})\s*cm/i);
      return m ? [parseInt(m[1], 10), parseInt(m[2], 10)] : null;
    });
    if (maten.filter(Boolean).length < 2) return -1;   // geen afmetingsraster (kleding)
    if (afm) {
      const i = maten.findIndex((m) => m && ((m[0] === afm[0] && m[1] === afm[1]) || (m[0] === afm[1] && m[1] === afm[0])));
      if (i >= 0) return i;
    }
    const zonderGetal = labels.map((l, i) => [String(l), i]).filter(([l]) => l.trim() && !/\d/.test(l));
    return zonderGetal.length === 1 ? zonderGetal[0][1] : -1;
  }
  async function fillAfmetingMaatVinted(item) {
    const trigger = qs(':is(input,button)[data-testid="category-size-single-grid-input"]');
    if (!trigger) return false;
    const opties = () => {
      const scope = (document.querySelector('[data-testid="category-size-single-grid-content"]')
        || document.querySelector('[data-testid="category-size-single-grid_chips-content"]'));
      return scope ? [...scope.querySelectorAll('[data-testid*="-grid-option-"]')] : [];
    };
    if (!(await openDropdownVinted(trigger, () => opties().length > 0))) return false;
    const els = opties();
    const i = kiesAfmetingOptie(els.map((e) => (e.textContent || "").trim()), afmetingUitTekst(item));
    if (i < 0) {
      const buiten = qs('input[data-testid="title--input"]');
      if (buiten) { realClickEl(buiten); await sleep(400); }
      return false;
    }
    clog(`maat uit de afmeting: "${(els[i].textContent || "").trim()}"`);
    els[i].scrollIntoView({ block: "center" });
    await sleep(150);
    realClickEl(els[i]);
    await sleep(600);
    return sizeIsFilledVinted();
  }

  // GEEN MERK BIJ HET ARTIKEL, DAN "GEEN MERK" OP VINTED (16-10-2026, Toon).
  //
  // "word als merk IKEA ingevuld terwijl dat niet in de advertentie staat". Gemeten
  // op vinted.nl met de echte 1.0.391 en zijn wandkleed: Vinted vult na het
  // uploaden van de foto's zelf een merk in (IKEA, binnen een seconde, zonder één
  // klik van ons), en de merkstap deed niets omdat het artikel geen merk heeft.
  // Zijn advertentie 10397089556 staat zo live met merk IKEA. Vinted biedt zelf
  // "Geen merk" aan zodra een zoekterm geen merk vindt; dat kiezen we. Een gok die
  // letterlijk in de titel of tekst staat ("IKEA kussen") laten we staan.
  // Een functie en geen const: fillForm draait vóór de regels onder
  // `await getJob()` bestaan (zie extensie-const-na-await-valstrik).
  function isGeenMerk(t) {
    return /^(geen merk|no brand|ohne marke|sans marque|sin marca|senza marca|bez marki)$/i.test(String(t || "").trim());
  }
  function merkStaatInTekst(merk, item) {
    const m = String(merk || "").trim().toLowerCase();
    if (m.length < 2) return false;
    const tekst = `${item.title || ""} ${item.description || ""}`.toLowerCase();
    const esc = m.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    return new RegExp(`(^|[^\\p{L}\\p{N}])${esc}($|[^\\p{L}\\p{N}])`, "u").test(tekst);
  }
  async function geenMerkVinted(item) {
    const veld = () => qs(':is(input,button)[data-testid="brand-select-dropdown-input"]');
    await waitUntil(() => !!veld(), 3000);
    const el = veld();
    if (!el) return true; // deze rubriek heeft geen merkveld
    const gok = (el.value || "").trim();
    if (isGeenMerk(gok)) return true;
    if (gok && merkStaatInTekst(gok, item)) {
      clog(`Vinted merk: "${gok}" staat in de titel of tekst, blijft staan`);
      return true;
    }
    const zoekveld = () => {
      const z = document.querySelector('input[data-testid="brand-search--input"]');
      return z && z.offsetParent ? z : null;
    };
    if (!zoekveld()) {
      el.scrollIntoView({ block: "center" });
      realClickEl(el);
      await waitUntil(() => !!zoekveld(), 2500);
    }
    const z = zoekveld();
    if (!z) { clog("Vinted merk: merkpaneel ging niet open"); return false; }
    // Een zoekterm die geen merk is: dan toont Vinted "Geen merk" als keuze.
    fillInput(z, "qqzzx");
    const cel = () => {
      const t = [...document.querySelectorAll('[class*="web_ui__Cell__title"]')]
        .find((e) => e.offsetParent && isGeenMerk(e.textContent.trim()));
      return t ? (t.closest('[class*="web_ui__Cell__cell"]') || t) : null;
    };
    await waitUntil(() => !!cel(), 3000);
    const c = cel();
    if (!c) {
      clog("Vinted merk: geen keuze 'Geen merk' gevonden" + (gok ? `, Vinteds gok "${gok}" blijft` : ""));
      document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true }));
      return false;
    }
    realClickEl(c);
    await waitUntil(() => isGeenMerk((veld()?.value || "").trim()), 2000);
    const nu = (veld()?.value || "").trim();
    clog(`Vinted merk: ${gok ? `Vinteds gok "${gok}" vervangen door` : "gezet op"} "${nu}"`);
    return isGeenMerk(nu);
  }

  // Het pakketformaat verschijnt pas na de categorie, en Vinted zet zijn eigen
  // aanbeveling er een paar seconden later bij (een POST naar shipping-estimation).
  // Eerst die aanbeveling afwachten, anders zet Vinted Middel daarna weer terug.
  // Gemeten op vinted.nl/items/new (24-10-2026): radio package_type_selector_N--input,
  // 1 = Klein, 2 = Middel (schoenendoos), 3 = Groot.
  async function kiesPakketMiddelVinted() {
    const radio = () => document.querySelector('input[data-testid="package_type_selector_2--input"]');
    const gekozen = () => !!(radio() && radio().checked);
    await waitUntil(() => !!radio(), 6000);
    if (!radio()) { console.warn("[Omnivaleur] Vinted pakketformaat niet gevonden"); return false; }
    // Vinted zijn eigen keuze eerst laten landen (hoogstens 6 s).
    await waitUntil(() => [...document.querySelectorAll('input[data-testid^="package_type_selector_"]')].some((r) => r.checked), 6000);
    for (let poging = 0; poging < 4; poging++) {
      if (gekozen()) { await sleep(1500); if (gekozen()) return true; }
      const cel = document.querySelector('[data-testid="2-package-size--cell"]') || radio();
      cel.scrollIntoView({ block: "center" });
      await sleep(250);
      realClickEl(cel);
      await sleep(900);
    }
    return gekozen();
  }

  async function fillForm(item) {
    await waitForEl('input[data-testid="title--input"]', 20000);
    // Vanaf hier pas tellen: de tijd dáárvoor is het laden van Vinted zelf, en
    // dat zou de eerste klokmeting onterecht laten lijken op een afgeknepen
    // tabblad.
    window.CL.klokOpnieuw();
    await step("title",       () => fillInput(qs('input[data-testid="title--input"]'), (item.title || "").slice(0, 100)));
    await step("description", () => fillDescription(['textarea[data-testid="description--input"]'], item.description));
    // Photos FIRST: Vinted generates the "Suggested" categories from the uploaded
    // images, so the suggestions don't exist until the photos finish loading.
    // eersteApart: zie uploadPhotos — in een achtergrondtabblad raakte Vinted
    // precies het eerste bestand van de stapel kwijt, en dat is de omslagfoto.
    //
    // ZONDER FOTO'S NIET DOORGAAN. step() vangt elke fout op en gaat verder, en
    // daardoor werd er op 15-09-2026 een advertentie zonder één foto ingediend:
    // Vinted weigerde met "Please upload at least 1 photo" en de verkoper kreeg
    // een melding over het formulier terwijl het probleem het ophalen van de
    // foto was. Mislukken ze allemaal, dan stopt de opdracht hier met een
    // melding die zegt wat er werkelijk aan de hand is.
    let fotosMislukt = null;
    await step("photos", async () => {
      if (!item.photo_urls?.length) return;
      try {
        return await uploadPhotos(item.photo_urls.slice(0, 20), { jitter: true, eersteApart: true });
      } catch (e) {
        fotosMislukt = e && e.message ? e.message : String(e);
        throw e;
      }
    });
    if (fotosMislukt) {
      throw new Error(`Nothing was published: the photos could not be loaded. ${fotosMislukt}`);
    }
    await sleep(1500); // let Vinted run image recognition and render the suggestions
    await step("category",    () => fillCategoryVinted(item));
    await herkansRubriekVinted(item);
    if (!rubriekVanOns && rubriekGekozenVinted() && moetZelfKiezenVinted(item)) {
      throw new Error("Nothing was published: Vinted filled in its own category from the photos and it could not be changed to yours. "
        + "Select a subcategory yourself or publish again.");
    }
    await sleep(500); // category drives which attribute fields (size/brand/condition) render
    await step("price",       () => fillPriceVinted(item.price));
    await step("condition",   () => fillAttributeVinted(["condition", "status"], CONDITION_MAP[(item.condition || "").toLowerCase()] || CONDITION_MAP["good"]));
    // Size: the field only renders once the category is settled, and which shape
    // it takes (grid or dropdown) depends on that category — so one attempt was
    // regularly too early and the listing came out with "Fill in size to continue".
    await step("size", async () => {
      if (!item.size) {
        // Geen maat, maar wel een maatveld: woontextiel vraagt een afmeting.
        for (let attempt = 0; attempt < 3 && !sizeIsFilledVinted(); attempt++) {
          if (!qs(':is(input,button)[data-testid="category-size-single-grid-input"]')) { await sleep(800); continue; }
          if (await fillAfmetingMaatVinted(item)) return true;
          await sleep(800);
        }
        return sizeIsFilledVinted();
      }
      for (let attempt = 0; attempt < 3; attempt++) {
        if (sizeIsFilledVinted()) return true;
        await fillAttributeVinted(["size"], String(item.size));
        await sleep(500);
        if (sizeIsFilledVinted()) return true;
        await sleep(800); // give the category-driven field time to (re)render
      }
      console.warn("[Omnivaleur] Vinted size still empty after retries:", item.size);
      return false;
    });
    await step("brand",       () => item.brand ? fillAttributeVinted(["brand"], item.brand) : geenMerkVinted(item));
    await step("colour",      () => fillColourVinted(item));
    // Colour accordion only commits when another attribute trigger is realClicked.
    // Always open the material trigger to commit the colour selection.
    await sleep(200);
    const matTriggerEl = qs(':is(input,button)[data-testid="category-material-multi-list-input"]');
    // Scroll first: a click on an off-screen trigger is ignored by Vinted.
    if (matTriggerEl) { matTriggerEl.scrollIntoView({ block: "center" }); await sleep(250); realClickEl(matTriggerEl); await sleep(700); }
    if (item.material) {
      await step("material", () => fillMaterialFromOpenPanel(item.material));
    }
    // Close material panel.
    // Strategy: realClick the title input (outside the dropdown) to trigger click-outside dismissal.
    // This is unconditional — even if no material was set, the panel was opened to commit colour.
    await sleep(200);
    const titleInputEl = qs('input[data-testid="title--input"]');
    if (titleInputEl) {
      realClickEl(titleInputEl);
      await sleep(500);
    }
    // If panel still shows Cell__title items, try Escape.
    if (document.querySelector('[class*="web_ui__Cell__title"]')) {
      document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true, cancelable: true }));
      await sleep(400);
    }
    // Final fallback: toggle-click the trigger.
    if (document.querySelector('[class*="web_ui__Cell__title"]') && matTriggerEl) {
      realClickEl(matTriggerEl);
      await sleep(500);
    }

    // VAST PAKKETFORMAAT (24-10-2026, Janneke): Vinted beveelt zelf een formaat aan
    // (bij kinderschoenen steeds Groot, terwijl een schoenendoos Middel is). Staat
    // er `package_size: "middel"` in de opdracht (instelling van de verkoper, de
    // server laat bundels weg), dan kiezen we Middel. Zonder die sleutel verandert er niets.
    if (item.package_size === "middel") await step("package", () => kiesPakketMiddelVinted());

    // Final guard: re-assert title in case any attribute step touched it.
    const titleEl = qs('input[data-testid="title--input"]');
    const wantTitle = (item.title || "").slice(0, 100);
    if (titleEl && titleEl.value !== wantTitle) {
      fillInput(titleEl, wantTitle);
    }

    // Nog een keer na het merk: Vinted kan bij een latere wijziging opnieuw gokken.
    if (!item.brand) await geenMerkVinted(item);
    await repairEmptyFieldsVinted(item, wantTitle);
  }

  // Eindcontrole met herstel.
  //
  // Vinted tekent het formulier opnieuw zodra de categorie of een kenmerk
  // verandert, en gooit daarbij velden leeg die we al hadden gevuld — daardoor
  // kwamen beschrijving en kleur soms leeg door terwijl de stap zelf "ok"
  // meldde. In plaats van te raden wélke stap dat was, meten we aan het einde
  // gewoon na wat er écht in het formulier staat en vullen we opnieuw aan.
  //
  // Deze ronde heeft een tijdslot. Elk herstel is zelf al een reeks pogingen, en
  // drie rondes van alles konden samen de hele beschikbare tijd opsouperen —
  // dan stond het formulier keurig gevuld op het scherm maar werd er nooit meer
  // geplaatst. Vullen wat kan, en op tijd doorgaan naar Plaatsen.
  async function repairEmptyFieldsVinted(item, wantTitle) {
    const deadline = Date.now() + 45000;
    let kleurHersteld = 0;
    for (let round = 0; round < 3; round++) {
      if (Date.now() > deadline) {
        clog("eindcontrole: tijd op, door naar plaatsen");
        return false;
      }
      const titleEl = qs('input[data-testid="title--input"]');
      const descEl  = qs('textarea[data-testid="description--input"]');
      const priceEl = qs('input[data-testid="price-input--input"]');
      const sizeEl  = qs(':is(input,button)[data-testid="category-size-single-grid-input"]');
      const colEl   = qs(':is(input,button)[data-testid="color-select-dropdown-input"]');
      // DE STAAT HOORT HIER OOK BIJ (17-09-2026, Johan Kist). De staat werd maar
      // één keer geprobeerd, meteen na de prijs. Tekent Vinted het veld pas later
      // (het hangt aan de categorie), dan vond die ene poging niets en stond het
      // veld bij het plaatsen leeg: "Vul je staat in om verder te gaan". Bij Johan
      // zes gitaren op één middag, bij twee andere verkopers vier keer. Maat en
      // kleur werden hier al opnieuw geprobeerd; de staat nooit.
      const condEl  = qs(':is(input,button)[data-testid="category-condition-single-list-input"]');

      const missing = [];
      if (titleEl && titleEl.value !== wantTitle) missing.push("title");
      if (descEl && !(descEl.value || "").trim() && item.description) missing.push("description");
      // Alleen een prijs die het FORMULIER niet vasthoudt telt als leeg. Op de
      // rode regel afgaan liet deze ronde drie keer een prijs "herstellen" die
      // er allang goed in stond, en dat kostte de tijd die nodig was om te
      // plaatsen (deze ronde heeft een tijdslot van 45 seconden).
      if (priceEl && !(await prijsIsGeaccepteerd())) missing.push("price");
      if (sizeEl && !(sizeEl.value || "").trim() && item.size) missing.push("size");
      if (colEl && !(colEl.value || "").trim()) missing.push("colour");
      if (condEl && condEl.offsetParent !== null && !(condEl.value || "").trim()) missing.push("condition");
      if (!missing.length) return true;

      console.warn("[Omnivaleur] Vinted eindcontrole ronde " + (round + 1) + ", nog leeg:", missing.join(", "));
      for (const field of missing) {
        if (field === "title") fillInput(titleEl, wantTitle);
        if (field === "description") {
          await step("description (herstel)", () =>
            fillDescription(['textarea[data-testid="description--input"]'], item.description));
        }
        if (field === "price") await step("price (herstel)", () => fillPriceVinted(item.price));
        if (field === "size") await step("size (herstel)", () => fillAttributeVinted(["size"], String(item.size)));
        if (field === "condition") {
          await step("condition (herstel)", () => fillAttributeVinted(["condition", "status"],
            CONDITION_MAP[(item.condition || "").toLowerCase()] || CONDITION_MAP["good"]));
        }
        // Kleur maar één keer opnieuw proberen. Lukt het dan niet, dan lukt het
        // in ronde drie ook niet en kost het alleen de tijd die we nodig hebben
        // om te plaatsen.
        if (field === "colour" && kleurHersteld++ === 0) {
          await step("colour (herstel)", () => fillColourVinted(item));
        }
        await sleep(400);
      }
    }
    return false;
  }

  // Het formulier zegt dat er geen prijs in staat. Mag Vinted toch zelf beslissen?
  // Alleen als het veld precies de gewenste prijs toont en Vinted er niet over
  // klaagt; zie de eindcontrole bij het plaatsen (Janneke, 10-10-2026).
  function prijsBesluit(gewenst, veldWaarde, vastgehouden, klacht) {
    const toont = veldWaarde == null ? NaN : _num(veldWaarde);
    const form = vastgehouden == null ? "?" : vastgehouden;
    if (!klacht && isFinite(toont) && Math.abs(toont - _num(gewenst)) < 0.01) {
      return { door: true, twijfel: `the price field showed ${veldWaarde}, Vinted's form held ${form}` };
    }
    return {
      door: false,
      gat: `price (${gewenst}; the field showed "${veldWaarde == null ? "no field" : veldWaarde}", Vinted's form held ${form}`
        + `${klacht ? " — Vinted says: " + klacht : ""})`,
    };
  }

  // Parse a displayed price ("€12,50", "12.50", "") to a Number (NaN if none).
  function _num(v) {
    const s = String(v ?? "").replace(/[^\d.,]/g, "").replace(",", ".");
    const n = parseFloat(s);
    return isFinite(n) ? n : NaN;
  }

  function priceErrorVinted() {
    const el = qs('input[data-testid="price-input--input"]');
    const zichtbaar = (e) => e && e.offsetParent !== null && (e.textContent || "").trim();
    const kandidaten = [];
    if (el) {
      for (const id of (el.getAttribute("aria-describedby") || "").split(/\s+/).filter(Boolean)) {
        const e = document.getElementById(id);
        if (e) kandidaten.push(e);
      }
      let n = el.parentElement;
      for (let i = 0; i < 4 && n; i++, n = n.parentElement) kandidaten.push(...n.querySelectorAll("*"));
    }
    kandidaten.push(...document.querySelectorAll('[class*="validation"], [class*="Validation"], [role="alert"], [class*="error" i]'));
    const hit = kandidaten.find(e => zichtbaar(e) && PRICE_ERR_RE.test(e.textContent));
    return hit ? hit.textContent.trim().slice(0, 140) : null;
  }

  // Wacht kort af of die melding alsnog opduikt. Zonder deze pauze keurde de
  // extensie een prijs goed die Vinted een tel later afwees.
  async function priceErrorAfterSettle(ms = 1200) {
    const tot = Date.now() + ms;
    do {
      const err = priceErrorVinted();
      if (err) return err;
      await sleep(200);
    } while (Date.now() < tot);
    return null;
  }

  // WELKE PRIJS HOUDT HET FORMULIER ZELF VAST? (04-09-2026)
  //
  // De rode regel onder het veld is geen betrouwbaar antwoord op de vraag of de
  // prijs erin staat. Daniel zag hem staan bij een keurige 14,99, en hij ging
  // weg zodra hij zelf een teken typte, zonder de prijs te veranderen. Het is
  // dus een blijven hangende melding, geen oordeel over de waarde. Toch stopte
  // die melding het plaatsen volledig.
  //
  // Vinted's formulier is een React-formulier en houdt zijn eigen waarde bij.
  // Die lezen we hier op, in de wereld van de pagina zelf. Lukt dat niet, dan
  // telt wat er zichtbaar in het veld staat.
  async function prijsVolgensFormulier() {
    try {
      return await new Promise((resolve) => {
        chrome.runtime.sendMessage(
          { type: "READ_PRICE_MAIN", selector: 'input[data-testid="price-input--input"]' },
          (r) => resolve(r || null),
        );
      });
    } catch (e) {
      return null;
    }
  }

  // true = er staat een bruikbare prijs in het formulier, dus plaatsen mag door.
  async function prijsIsGeaccepteerd() {
    const uit = await prijsVolgensFormulier();
    if (uit && uit.gevonden && uit.form != null && isFinite(Number(uit.form))) {
      return Number(uit.form) >= 1;
    }
    const el = qs('input[data-testid="price-input--input"]');
    return !!(el && _num(el.value) >= 1);
  }

  // ---- PRICE: Vinted expects a plain number with a DOT (or no decimals). ----
  // Vinted's price field is a masked/React-controlled input, so a bare
  // native-setter + "input" event often gets discarded and the field stays €0.
  // We type it properly: focus → select-all → clear → set → and if that didn't
  // stick, fall back to execCommand("insertText") (the same pipeline real typing
  // uses, which masked inputs honour). Returns true only if the field ends up
  // holding a valid (>= 1) price. Async so callers can await the verification.
  // De prijs laten zetten door vinted_prijs_main.js, dat vanaf het laden in de
  // pagina zelf staat, zonder executeScript. Geeft het antwoord terug, of null
  // als het script er niet is of na 45 s niets zei. Waarom 45: gemeten op
  // Chrome 128 (Janneke, 14-10-2026) duurt de EERSTE prijsvraag na het laden
  // van de pagina 12 tot 20 s (daarna 1 tot 3 s), en haar Mac is trager dan de
  // proefmachine. De bewaker van 3 minuten verlengt zolang er vooruitgang is.
  async function _prijsViaPaginaScript(values) {
    if (document.documentElement.getAttribute("data-ov-prijs-main") !== "1") {
      clog("prijs: paginascript niet aanwezig, via de achtergrond");
      return null;
    }
    const id = `p${Date.now()}${Math.random().toString(36).slice(2, 6)}`;
    let antwoord = null;
    const luister = (e) => {
      try {
        const d = JSON.parse(e.detail);
        if (d && d.id === id) antwoord = d.r || { ok: false, reason: "leeg antwoord" };
      } catch (_) {}
    };
    document.addEventListener("ov-prijs-antwoord", luister);
    try {
      document.dispatchEvent(new CustomEvent("ov-prijs-vraag", { detail: JSON.stringify(
        { id, selector: 'input[data-testid="price-input--input"]', values }) }));
      for (let i = 0; i < 225 && !antwoord; i++) await sleep(200);
    } finally {
      document.removeEventListener("ov-prijs-antwoord", luister);
    }
    if (!antwoord) clog("prijs: paginascript gaf binnen 45 s geen antwoord, via de achtergrond");
    return antwoord;
  }

  async function fillPriceVinted(price) {
    const el = qs('input[data-testid="price-input--input"]');
    if (!el) return false;
    const num = _num(price);
    if (!isFinite(num) || num < 1) return false;

    const fixed = num.toFixed(2);
    const comma = fixed.replace(".", ",");
    // Beide schrijfwijzen meesturen; de volgorde is nog steeds een gok op basis
    // van de taal, maar welke Vinted écht accepteert wordt nu bepaald door of
    // hij erover klaagt — niet door onze gok.
    const nlFirst = _vintedLocaleIsComma(el);
    const variants = Number.isInteger(num)
      ? [String(num), num.toFixed(2).replace(".", ","), num.toFixed(2)]
      : (nlFirst ? [comma, fixed] : [fixed, comma]);

    // Eerst de enige route die het formulier écht binnenkomt: zetten vanuit de
    // pagina zelf, met React's waarde-tracker gereset. Vanuit dit script (een
    // aparte wereld) is die tracker onzichtbaar, en dan toont het veld wel de
    // prijs maar houdt Vinted vast aan zijn lege interne waarde — de melding
    // "Price must be greater than or equal to 1.0" bij een ingevulde €14,99.
    // Eerst melden dat we de pagina om de prijs vragen: blijft het daarna stil,
    // dan staat in de voortgang precies waar.
    clog(`prijs: de pagina zelf vragen (${variants.join(" / ")})`);
    try {
      // Eerst via het stuk dat al in de pagina klaarstaat (vinted_prijs_main.js);
      // alleen als dat er niet is of niet antwoordt nog via de achtergrond.
      const res = (await _prijsViaPaginaScript(variants)) || await new Promise((resolve) => {
        chrome.runtime.sendMessage(
          { type: "SET_PRICE_MAIN", selector: 'input[data-testid="price-input--input"]', values: variants },
          (r) => resolve(r || null),
        );
      });
      // HIER STOND een tweede controle op de rode regel, en die maakte alles
      // stuk (Daniel, 04-09-2026: "vinted geeft nu regelmatig deze melding; als
      // ik zelf een 9 typ verdwijnt hij"). De hoofdwereld heeft op dat moment al
      // vastgesteld dat het formulier zelf de juiste prijs vasthoudt. Bleef de
      // melding daarna toch staan, dan gooiden we die goede prijs alsnog weg en
      // begon de hele reeks pogingen opnieuw, die stuk voor stuk op dezelfde
      // blijven hangende melding stuklopen. Uitkomst: het veld toonde de prijs,
      // en er werd niets geplaatst.
      if (res && res.ok) {
        clog(`prijs gezet via de pagina zelf: ${res.used}` +
             (res.klacht ? " (Vinted's melding bleef staan terwijl het formulier de prijs vasthoudt)" : ""));
        return true;
      }
      if (res && !res.ok) clog(`prijs via de pagina zelf lukte niet (${res.reason || "?"}) — nu de gewone route`);
    } catch (e) {
      clog(`prijs via de pagina zelf niet beschikbaar: ${e?.message || e}`);
    }

    // Integers need no separator; only the fractional variants differ by locale.
    if (Number.isInteger(num)) return await _typePriceVariant(el, String(num), num);

    // Locale-aware separator: Vinted's NL mask wants a COMMA ("34,99"); a DOT
    // makes the mask drop the fraction → the field reads as invalid ("≥ 1.0").
    // Prefer the variant matching the detected locale, then try the other. We
    // VERIFY each attempt sticks (value + no validation error) before accepting.
    for (const out of variants) {
      if (await _typePriceVariant(el, out, num)) return true;
    }
    // Derde poging: teken voor teken typen, met echte toetsaanslagen. Een
    // gemaskeerd invoerveld negeert soms een waarde die er in één keer in wordt
    // gezet (het veld toont dan €39.99 terwijl het formulier "moet ≥ 1,0" blijft
    // roepen), maar volgt losse aanslagen wél.
    for (const out of variants) {
      if (await _typePriceVariant(el, out, num, { perChar: true })) return true;
    }

    // VIERDE EN BESLISSENDE POGING (31-08-2026).
    //
    // Alle routes hierboven zetten de prijs opnieuw. Als het veld de prijs al
    // TOONT en Vinted tóch klaagt, is dat niet het probleem: het formulier houdt
    // dan een eigen, lege waarde vast naast wat er op het scherm staat. Daniel
    // vond de handeling die dat wél oplost, en die is verrassend klein: hij
    // vervangt met de hand één teken door hetzelfde teken ("een 9 door mijn
    // eigen 9"), en daarna gaat publiceren gewoon door.
    //
    // Dat doen we hier na, met de bewerkroute van de browser zelf in plaats van
    // met verzonnen gebeurtenissen — dus dezelfde weg als een toetsaanslag.
    if (Math.abs((_num(el.value) || -1) - num) < 0.01) {
      for (let poging = 0; poging < 2; poging++) {
        if (await _hertypLaatsteTeken(el, num)) return true;
      }
    }
    return false;
  }

  // Eén teken weghalen en meteen opnieuw typen, zonder de prijs te veranderen.
  // Zie de vierde poging in fillPriceVinted: dit is de handeling waarvan op het
  // echte formulier is vastgesteld dat hij de klacht wegneemt. Goedkeuren doen
  // we alleen als de prijs daarna nog steeds klopt én de rode regel weg is.
  async function _hertypLaatsteTeken(el, num) {
    const huidig = String(el.value || "");
    if (!huidig) return false;
    const laatste = huidig.slice(-1);
    el.focus();
    el.dispatchEvent(new Event("focus", { bubbles: true }));

    // Eerst het laatste teken selecteren en over zichzelf heen typen. Lukt die
    // selectie niet (een gemaskeerd veld staat dat niet altijd toe), dan wissen
    // we het teken en typen het opnieuw — hetzelfde eindresultaat.
    let gelukt = false;
    try { el.setSelectionRange(huidig.length - 1, huidig.length); } catch (e) {}
    try { gelukt = document.execCommand("insertText", false, laatste); } catch (e) { gelukt = false; }
    if (!gelukt || String(el.value || "") !== huidig) {
      try { el.setSelectionRange(huidig.length, huidig.length); } catch (e) {}
      try { document.execCommand("delete", false, null); } catch (e) {}
      await sleep(80);
      try { document.execCommand("insertText", false, laatste); } catch (e) {}
    }
    await sleep(150);
    el.dispatchEvent(new Event("change", { bubbles: true }));
    try { el.blur(); } catch (e) {}
    el.dispatchEvent(new FocusEvent("focusout", { bubbles: true }));

    const got = _num(el.value);
    if (!isFinite(got) || Math.abs(got - num) >= 0.01) {
      clog(`hertypen veranderde de prijs (${el.value}) — niet geaccepteerd`);
      return false;
    }
    const err = await priceErrorAfterSettle(900);
    if (err) {
      clog(`hertypen hielp niet, Vinted klaagt nog steeds: ${err}`);
      return false;
    }
    clog("prijs geaccepteerd na het opnieuw typen van het laatste teken");
    return true;
  }

  // True if the page/input locale uses a comma decimal separator (NL etc.).
  function _vintedLocaleIsComma(el) {
    // HET VELD ZELF GAAT VOOR. Vinted zet de verwachte schrijfwijze letterlijk in
    // de placeholder ("€0.00" of "€0,00"); dat is geen gok maar het antwoord.
    //
    // Live gemeten op 26-08-2026 op vinted.nl: lang="en-NL" (Engels ingesteld op
    // de Nederlandse markt) en placeholder "€0.00" — het veld wil dus een PUNT.
    // De taal zei iets anders: navigator.language is daar "nl-NL", en op die
    // terugval koos de oude volgorde de komma. Wat dat oplevert is niet "iets
    // minder mooi" maar kapot: "4,99" maakt er "€NaN" van.
    const hint = (el.getAttribute("placeholder") || el.value || "").trim();
    if (hint.includes(",")) return true;
    if (hint.includes(".")) return false;
    // Geen aanwijzing in het veld? Dan pas de taal, en dan liefst die van de
    // pagina zelf — navigator.language is de instelling van de bróswer, niet van
    // het formulier, en juist die twee liepen hier uiteen.
    const lang = (document.documentElement.getAttribute("lang") || navigator.language || "").toLowerCase();
    return /^(nl|de|fr|es|it|pt|pl)/.test(lang);
  }

  // Type one formatted value into the masked price input and verify it holds the
  // intended number with no visible "must be ≥" / invalid error. Returns true only
  // then — leaving whichever separator worked in the field.
  async function _typePriceVariant(el, out, num, opts = {}) {
    const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set;
    // LEEGMAKEN MET EEN INPUT-GEBEURTENIS DEDEN WE ZELF DE DAS OM.
    // Dat gaf het formulier een LEGE prijs te zien, en dat is precies de invoer
    // waar "Price must be greater than or equal to 1.0" op slaat. De melding die
    // we daarna niet meer weg kregen, zetten we hier dus zelf neer. Selecteren
    // en overschrijven doet hetzelfde werk zonder die tussenstap.
    const clear = () => {
      el.focus();
      try { el.select(); } catch (e) {}
      try { el.setSelectionRange(0, String(el.value || "").length); } catch (e) {}
    };

    el.dispatchEvent(new FocusEvent("focusin", { bubbles: true }));
    clear();

    if (opts.perChar) {
      // Zo dicht mogelijk bij echt typen: per teken keydown → invoer → keyup.
      let eerste = true;
      for (const ch of out) {
        el.dispatchEvent(new KeyboardEvent("keydown", { key: ch, bubbles: true }));
        let typed = false;
        try { typed = document.execCommand("insertText", false, ch); } catch (e) { typed = false; }
        if (!typed) {
          // Het eerste teken vervangt wat er stond (de selectie van clear()),
          // de rest komt erachteraan. Altijd aanvullen zou "14.9914.99" maken.
          const basis = eerste ? "" : (el.value || "");
          try { setter.call(el, basis + ch); } catch (e) { el.value = basis + ch; }
          el.dispatchEvent(new InputEvent("input", { bubbles: true, inputType: "insertText", data: ch }));
        }
        el.dispatchEvent(new KeyboardEvent("keyup", { key: ch, bubbles: true }));
        eerste = false;
        await sleep(60);
      }
      el.dispatchEvent(new Event("change", { bubbles: true }));
      await sleep(120);
    } else {
      // Programmatic set + input/change.
      try { setter.call(el, out); } catch (e) { el.value = out; }
      el.dispatchEvent(new InputEvent("input", { bubbles: true, inputType: "insertText", data: out }));
      el.dispatchEvent(new Event("change", { bubbles: true }));
      await sleep(120);

      // If the masked input rejected the programmatic value, retry via real typing.
      if (Math.abs((_num(el.value) || -1) - num) >= 0.01) {
        el.focus();
        try { el.select(); } catch (e) {}
        try { document.execCommand("selectAll", false, null); } catch (e) {}
        try { document.execCommand("insertText", false, out); } catch (e) {}
        el.dispatchEvent(new Event("change", { bubbles: true }));
        await sleep(120);
      }
    }
    // Het veld ECHT verlaten. Een verzonnen blur-gebeurtenis levert geen
    // focusout op (gemeten in Chrome, 04-09-2026) en React luistert nu juist
    // daarop, dus het formulier draaide zijn controle nooit opnieuw.
    try { el.blur(); } catch (e) {}
    el.dispatchEvent(new FocusEvent("focusout", { bubbles: true }));
    await sleep(150);

    // Verify: field parses to the intended number AND isn't flagged invalid.
    const got = _num(el.value);
    if (!isFinite(got) || Math.abs(got - num) >= 0.01) return false;
    if (el.getAttribute("aria-invalid") === "true") return false;
    // En pas goedkeuren als de rode melding ook na een korte pauze wegblijft:
    // Vinted zet hem soms een halve seconde later neer, en dan stond hij er nog
    // gewoon op het moment van plaatsen.
    const err = await priceErrorAfterSettle(900);
    if (err) {
      clog(`prijs "${out}" werd geweigerd door Vinted: ${err}`);
      return false;
    }
    return true;
  }

  // ---- CATEGORY: prefer Vinted's own "Suggested" options, then verify the match. ----

  function vintedPathFor(cat, gender) {
    // Takken buiten kleding met een vast pad (zie V_PAD): dat pad, los van
    // doelgroep. null (geen rubriek op Vinted) wordt in fillCategoryVinted al
    // eerder afgevangen.
    if (Object.prototype.hasOwnProperty.call(V_PAD, cat)) return V_PAD[cat] || null;
    const isHeren = gender === "heren" || gender === "men";
    const isDames = gender === "dames" || gender === "women";
    if (!isHeren && !isDames) return null;   // kinderen/unisex: via zoeken
    const tak = isHeren ? "heren" : "dames";
    // "heren wielrenkleding" → "wielrenkleding"
    const kaal = cat.replace(/^(heren|dames|unisex)\s+/, "");
    const rest = V_KLEDING[tak][kaal];
    if (!rest) return null;
    return [isHeren ? "Men" : "Women", "Clothing", ...rest];
  }

  // BLAD_VOORKEUR en enkelvoud stonden hier, en dat brak het publiceren.
  // Ze staan nu bovenaan, bij de andere hulpwaarden — zie de toelichting daar.

  function kiesBlad(namen, tekst) {
    // 1. Een voorkeurswoord in de tekst dat één op één bij een blad hoort.
    for (const [inTekst, inNaam] of BLAD_VOORKEUR) {
      if (!inTekst.test(tekst)) continue;
      const i = namen.findIndex((n) => inNaam.test(n));
      if (i >= 0) { bladReden = "voorkeur"; return i; }
    }
    // 2. Anders: het blad waarvan de meeste eigen woorden in de tekst staan.
    //    Woorden die in élk blad terugkomen ("shirts" onder Shirts) zeggen
    //    niets en tellen daarom niet mee.
    const alleWoorden = namen.map((n) =>
      n.toLowerCase().replace(/&/g, " ").split(/[^a-z0-9-]+/).filter((w) => w.length > 3).map(enkelvoud));
    // HET VANGBLAD MAG NIET MEETELLEN BIJ HET TELLEN (31-08-2026).
    //
    // "Other jumpers & sweaters" herhaalt per definitie de woorden van zijn
    // buren. Telde dat blad mee, dan was "jumper" ineens géén eigen woord meer
    // van "Jumpers" — het kwam immers twee keer voor — en scoorde geen enkel
    // blad iets. Daarna viel de keuze op stap 3, en dat is nu juist datzelfde
    // "Other …". Gevolg: (1356) Beige Suitsupply Jumper belandde onder "Other
    // jumpers & sweaters" terwijl "Jumpers" er letterlijk in de titel stond.
    //
    // Dit blad wordt hieronder toch al overgeslagen bij het scoren; het hoort
    // dus ook niet mee te tellen bij het bepalen wat een eigen woord is.
    const telling = {};
    for (let i = 0; i < alleWoorden.length; i++) {
      if (/^other\b/i.test(namen[i])) continue;
      for (const w of new Set(alleWoorden[i])) telling[w] = (telling[w] || 0) + 1;
    }
    const woordenTekst = new Set(tekst.replace(/&/g, " ").split(/[^a-z0-9-]+/).map(enkelvoud));
    let beste = -1, besteScore = 0;
    alleWoorden.forEach((ws, i) => {
      if (/^other\b/i.test(namen[i])) return;
      const score = ws.filter((w) => telling[w] === 1 && woordenTekst.has(w)).length;
      if (score > besteScore) { besteScore = score; beste = i; }
    });
    if (beste >= 0) { bladReden = "woorden"; return beste; }
    // 3. Zegt het artikel niets over model of pasvorm, kies dan het meest
    //    neutrale blad. Zonder deze regel viel de keuze op de éérste optie, en
    //    dat is bij spijkerbroeken "Ripped jeans" — dan staat een gave broek te
    //    koop als kapotte broek. Live nagelopen op vinted.nl.
    const n = namen.findIndex((t) => /^(other|straight|regular|classic|basic)\b/i.test(t));
    bladReden = "neutraal";
    return n >= 0 ? n : (namen.length ? 0 : null);
  }

  // Loopt het pad af in Vinted's kiezer. Stopt zodra de lijst dichtklapt en het
  // veld een waarde heeft — dat is Vinted's eigen signaal dat de categorie
  // gekozen is. Zijn er onderweg nog subcategorieën, dan kiest hij het blad dat
  // in de titel/beschrijving voorkomt, anders het neutrale "Other …", anders de
  // eerste. Zo wordt er nooit een eigenschap verzonnen die er niet is.
  // De zichtbare regels in Vinted's categoriekiezer, en hun opschrift.
  // Stonden als kopie binnen walkVintedCategoryPath; de zoek-terugval had ze
  // niet en kon daardoor niet dieper klikken (zie kiesRestSubcategorie).
  function catCellen() {
    return [...document.querySelectorAll('[class*="Cell__clickable"]')]
      .filter((e) => e.offsetParent !== null);
  }
  function catTitel(e) {
    const en = typeof catEngels === "function" ? catEngels(e) : null;
    if (en) return en.titel;
    return (e.querySelector('[class*="Cell__title"]')?.textContent || e.textContent || "").trim();
  }

  // VINTED IN ELKE TAAL (15-10-2026, Janneke).
  //
  // Alles hieronder en hierboven kiest op ENGELSE namen: "Kids", "Girls
  // clothing", hints als "girls clothing", bladen als "Jackets". Daniels Vinted
  // staat in het Engels (html lang="en-NL"), dus daar klopte het. Janneke's
  // Vinted staat in het Nederlands: "Kinderen", "Meisjeskleding", "Jacks". Dan
  // raakte geen enkele regel een hint, meldde de stap "category: NIET gelukt",
  // en koos Vinted zelf uit de foto. Gemeten op haar 29 geplaatste jassen en
  // truien: meisjesjassen bij Jongenskleding, en bij tienermaten (152) gokte
  // Vinted een damescategorie, waarna het formulier weigerde met "Kies een
  // subcategorie" of "Vul je maat in".
  //
  // Elke regel in de kiezer draagt een vast nummer: id="catalog-1195" in de
  // boom, "catalog-search-2548-result" in de zoekresultaten. Dat nummer is in
  // elke taal hetzelfde (nagemeten: 2905 van 2905 nummers gelijk tussen
  // vinted.nl en vinted.de). De achtergrond haalt de boom op in het Engels en in
  // de taal van de pagina (VINTED_CATALOGUS); daarmee lezen we elke regel als
  // Engelse regel, en zoeken we in de taal van de pagina.
  // (_catEn/_kaalCat staat boven `await getJob()`, zie daar.)
  function _catPad(boom, id) {
    const delen = [];
    let n = boom && boom[id];
    for (let i = 0; n && i < 10; i++) { delen.unshift(n[0]); n = boom[n[1]]; }
    return delen;
  }
  function _vraagCatalogus(taal) {
    return new Promise((klaar) => {
      try {
        chrome.runtime.sendMessage({ type: "VINTED_CATALOGUS", origin: location.origin, taal }, (a) => {
          void chrome.runtime.lastError;
          klaar(a && typeof a === "object" ? a : null);
        });
      } catch (_) { klaar(null); }
    });
  }
  // Terugval als de achtergrond de boom niet krijgt: vanaf de pagina zelf, met de
  // koekjes van de ingelogde gebruiker.
  async function _vraagCatalogusVanPagina(taal) {
    try {
      const r = await fetch(`${location.origin}/api/v2/item_upload/catalogs?locale=${taal}`,
        { credentials: "include", headers: { Accept: "application/json" } });
      if (!r.ok) return null;
      const d = await r.json();
      const boom = {};
      const loop = (lijst, ouder) => {
        for (const c of lijst || []) {
          if (c && c.id != null) { boom[c.id] = [String(c.title || ""), ouder]; loop(c.catalogs, c.id); }
        }
      };
      loop(d && d.catalogs, 0);
      return Object.keys(boom).length >= 100 ? boom : null;
    } catch (_) { return null; }
  }
  async function laadCatalogus() {
    if (_catEn) return true;
    const taal = (String(document.documentElement.lang || "en").split("-")[0] || "en").toLowerCase();
    let [en, lok] = await Promise.race([
      Promise.all([_vraagCatalogus("en"), taal === "en" ? null : _vraagCatalogus(taal)]),
      sleep(15000).then(() => [null, null]),
    ]);
    if (!en || (taal !== "en" && !lok)) {
      // Ontbreekt er een van de twee, dan klopt de vertaling niet: opnieuw, nu vanaf de pagina.
      const en2 = en || await _vraagCatalogusVanPagina("en");
      const lok2 = taal === "en" ? null : (lok || await _vraagCatalogusVanPagina(taal));
      if (en2 && (taal === "en" || lok2)) { en = en2; lok = lok2; }
    }
    if (!en) {
      clog("Vinted-categorie: categorieboom niet op te halen, alleen de zichtbare tekst");
      return false;
    }
    _catEn = en;
    _catLok = lok || en;
    _catLokPad = new Map();
    for (const id of Object.keys(_catLok)) _catLokPad.set(_catPad(_catLok, id).map(_kaalCat).join(">"), id);
    return true;
  }
  // Het nummer van een regel: op de regel zelf of een paar lagen erboven (een
  // label of radio binnen de regel), of op de enige regel erbinnen.
  function catIdVan(el) {
    const NR = /catalog-(?:[a-z]+-)*(\d+)/;
    let e = el;
    for (let i = 0; e && i < 4; e = e.parentElement, i++) {
      const m = NR.exec(typeof e.id === "string" ? e.id : "");
      if (m) return m[1];
    }
    const binnen = el && el.querySelectorAll ? el.querySelectorAll('[id*="catalog-"]') : [];
    if (binnen.length === 1) {
      const m = NR.exec(binnen[0].id || "");
      if (m) return m[1];
    }
    return null;
  }
  // Een regel in het Engels: { id, titel, pad }. Zonder nummer lukt het ook op
  // naam plus kruimelpad in de taal van de pagina. null als het niet kan.
  function catEngels(el, naam, kruimel) {
    if (!_catEn) return null;
    let id = el ? catIdVan(el) : null;
    if ((!id || !_catEn[id]) && naam && kruimel && _catLokPad) {
      const delen = String(kruimel).split(/[>›]/).map(_kaalCat).filter(Boolean);
      id = _catLokPad.get([...delen, _kaalCat(naam)].join(">")) || null;
    }
    if (!id || !_catEn[id]) return null;
    const pad = _catPad(_catEn, id);
    return { id, titel: pad[pad.length - 1], pad: pad.slice(0, -1) };
  }
  // Engelse naam ("girls clothing") → de naam in de taal van de pagina, om in
  // Vinted's zoekvak te typen. null als die naam niet in de boom staat.
  function catLokaalVoor(enNaam) {
    if (!_catEn || !_catLok) return null;
    const doel = _kaalCat(enNaam);
    for (const id of Object.keys(_catEn)) {
      if (_kaalCat(_catEn[id][0]) === doel && _catLok[id]) return _catLok[id][0];
    }
    return null;
  }

  // KINDERKLEDING LOOPT VIA DE BOOM, OP JONGEN OF MEISJE.
  //
  // Voor kinderen bestond geen vast pad, alles ging via zoeken op "girls
  // clothing" en Vinted's fotovoorstellen. Nu: Kids, dan Girls clothing of Boys
  // clothing (uit de rubriek, anders uit de tekst), en daaronder Vinted's eigen
  // voorstel of de soort kledingstuk uit de titel. Zegt niets of het een jongen
  // of meisje is, dan alleen Kids, en dan beslist Vinted's voorstel over de tak.
  // (KIND_KLEDING staat boven `await getJob()`, zie daar.)
  // TEXTIEL DAT PAS AAN DE TITEL TE HERKENNEN IS (16-10-2026, De Juiste Toon).
  //
  // "antiek kleden en textiel" is bij hem een mengsel (48 keer tapijt, 14
  // wandkleed, 11 tafelkleed, 7 foulard) en "wonen wanddecoraties" zijn bijna
  // allemaal wandkleden (44 van 52). Eén vast pad zou de helft verkeerd zetten;
  // het zoekvak met een Engels woord op een Nederlandse Vinted liet Vinted kiezen.
  // Hier op het soort woord in de titel, nagelopen op vinted.nl (geen van deze
  // bladen vraagt een maat). Herkennen we niets, dan gewoon de oude weg.
  // De lijst staat IN de functie: een const op dit niveau bestaat tijdens het
  // invullen nog niet (zie "VERPLAATST NAAR HIER").
  function textielPad(cat, item) {
    if (!/^(antiek kleden en textiel|wonen wanddecoraties)$/.test(cat || "")) return null;
    const t = `${item?.title || ""}`.toLowerCase();
    const SOORTEN = [
      [/wandkleed|wandtapijt|gobelin/, ["Home", "Textiles", "Tapestries"]],
      [/tafelloper/, ["Home", "Textiles", "Table linen", "Table runners"]],
      [/tafelkleed|tafellaken|kleedje|dekje|doily/, ["Home", "Textiles", "Table linen", "Tablecloths"]],
      [/tapijt|vloerkleed|kelim|karpet|\bloper\b/, ["Home", "Textiles", "Rugs & mats", "Rugs"]],
      [/plaid|deken|foulard|sprei/, ["Home", "Textiles", "Blankets"]],
      [/kussen/, ["Home", "Textiles", "Cushions"]],
    ];
    const hit = SOORTEN.find(([re]) => re.test(t));
    // Antiek textiel zonder herkend soort (een zadeltas) had geen pad en het zoekwoord
    // "antique textile" bestaat niet op Vinted: altijd "Kies een subcategorie" (Toon).
    if (!hit && cat === "antiek kleden en textiel") return ["Home", "Textiles", "Tapestries"];
    // Een blad dat "Wall decor" heet bestaat op Vinted alleen onder Kids, dus het
    // zoekvak zette elke gewone wanddecoratie bij kinderspullen (platformcontrole 23-12-2026).
    if (!hit && cat === "wonen wanddecoraties") {
      return ["Home", "Home accessories", "Wall decor", /sticker|decal/.test(t) ? "Wall stickers & decals" : "Wall hangings"];
    }
    return hit ? hit[1] : null;
  }

  // KEUKENRUBRIEKEN HEBBEN EEN VAST VINTED-PAD (17-11-2026, Esther, hetisvintastisch).
  //
  // Servies, bestek, keukenbenodigdheden en potten en pannen liepen alleen via het
  // zoekvak met "tableware" op een Nederlandse Vinted, waar Vinted zelf uit de foto
  // koos (zelfde fout als bij woontextiel op 16-10). Paden uit Vinteds eigen boom
  // (tests/fixtures/vinted_catalogus_en_15-10-2026.json); elk pad eindigt op een blad.
  // Het soort stuk komt uit de titel; herkennen we niets, dan het meest algemene blad.
  // De lijsten staan IN de functie: een const op dit niveau bestaat tijdens het
  // invullen nog niet (zie "VERPLAATST NAAR HIER").
  function keukenPad(cat, item) {
    const t = `${item?.title || ""} ${item?.title_en || ""}`.toLowerCase();
    if (cat === "wonen servies") {
      const SOORTEN = [
        [/theepot|koffiepot|teapot|coffee ?pot/, ["Home", "Tableware", "Serveware", "Coffee pots & teapots"]],
        [/suikerpot|suikerkom|melkkan|melkkannetje|sugar bowl|milk jug|creamer/, ["Home", "Tableware", "Serveware", "Sugar bowls & milk jugs"]],
        [/zout.{0,12}peper|peper.{0,12}zout|salt.{0,8}pepper/, ["Home", "Tableware", "Serveware", "Salt & pepper sets"]],
        [/dienblad|\btray\b/, ["Home", "Tableware", "Serveware", "Trays"]],
        [/onderzetter|coaster/, ["Home", "Tableware", "Serveware", "Coasters"]],
        [/schenkkan|\bkan\b|karaf|\bjug\b|pitcher/, ["Home", "Tableware", "Serveware", "Jugs"]],
        [/wijnglas|champagne|stemmed|coupe\b/, ["Home", "Tableware", "Drinkware", "Stemmed glasses"]],
        [/\bkop\b|\bkopje|\bkoffiekop|\bmok\b|\bbeker\b|\bmug\b|\bcup\b|kop en schotel|kop & schotel|tasse/, ["Home", "Tableware", "Drinkware", "Cups & mugs"]],
        [/\bglas\b|\bglazen\b|tumbler|waterglas|borrelglas/, ["Home", "Tableware", "Drinkware", "Tumblers"]],
        [/dinerservies|serviesset|servies set|koffieservies|theeservies|dinner set|tea set|coffee set|\bservies\b.*\b(delig|pers)/, ["Home", "Tableware", "Dinnerware", "Dinner sets"]],
        [/\bbord\b|\bborden\b|ontbijtbord|dinerbord|\bplate\b|\bplates\b/, ["Home", "Tableware", "Dinnerware", "Plates"]],
        [/\bkom\b|\bkommen\b|\bschaaltje|\bbowl\b/, ["Home", "Tableware", "Dinnerware", "Bowls"]],
        [/schaal|serveer|schotel|\bdish\b|serving/, ["Home", "Tableware", "Serveware", "Serving dishes"]],
      ];
      const hit = SOORTEN.find(([re]) => re.test(t));
      return hit ? hit[1] : ["Home", "Tableware", "Serveware", "Speciality serveware"];
    }
    if (cat === "wonen bestek") {
      if (/\bvork|\bvorken|\bfork/.test(t)) return ["Home", "Tableware", "Cutlery", "Forks"];
      if (/lepel|lepels|\bspoon/.test(t)) return ["Home", "Tableware", "Cutlery", "Spoons"];
      if (/\bmes\b|\bmessen\b|tafelmes|\bknife|\bknives/.test(t)) return ["Home", "Tableware", "Cutlery", "Table knives"];
      return ["Home", "Tableware", "Cutlery", "Cutlery sets"];
    }
    if (cat === "wonen potten en pannen") {
      if (/bakplaat|bakblik|cakevorm|bakvorm|springvorm|\bmould|baking/.test(t)) return ["Home", "Cookware & bakeware", "Baking moulds"];
      if (/ovenschaal|braadslede|braadpan|roasting|oven dish/.test(t)) return ["Home", "Cookware & bakeware", "Oven & roasting dishes"];
      if (/\bpannen\b|\bpan\b|koekenpan|braadpan|wok|frying/.test(t)) return ["Home", "Cookware & bakeware", "Pans"];
      if (/\bpot\b|\bpotten\b|kookpot|soeppan|steelpan|\bpot\b|\bpots\b/.test(t)) return ["Home", "Cookware & bakeware", "Pots"];
      return ["Home", "Cookware & bakeware", "Speciality cookware & bakeware"];
    }
    if (cat === "wonen keukenbenodigdheden") {
      if (/snijplank|chopping|cutting board/.test(t)) return ["Home", "Kitchen tools", "Chopping boards"];
      if (/weegschaal|keukenweegschaal|scale/.test(t)) return ["Home", "Kitchen tools", "Kitchen scales"];
      if (/zeef|vergiet|colander|strainer|\bsieve/.test(t)) return ["Home", "Kitchen tools", "Colanders, sieves & strainers"];
      if (/mengkom|mixing bowl/.test(t)) return ["Home", "Kitchen tools", "Mixing bowls"];
      if (/maatbeker|maatlepel|measuring/.test(t)) return ["Home", "Kitchen tools", "Measuring cups & spoons"];
      if (/voorraadpot|bewaarbak|bewaardoos|storage|trommel|\bblik\b/.test(t)) return ["Home", "Kitchen tools", "Food storage"];
      if (/spatel|garde|schep|tang|pollepel|houten lepel|keukengerei|utensil|ladle|whisk|spatula/.test(t)) return ["Home", "Kitchen tools", "Cooking utensils"];
      return ["Home", "Kitchen tools", "Speciality kitchen tools"];
    }
    // Tupperware en blikken (19-11-2026, Esther). Paden uit dezelfde catalogus:
    // Tupperware is altijd voedselopslag; een blik is voedselopslag als het een
    // voorraad-, koek- of trommelblik is, anders een sier- of opbergblik (Boxes).
    if (cat === "wonen tupperware") return ["Home", "Kitchen tools", "Food storage"];
    if (cat === "wonen blikken") {
      if (/voorraad|koek|beschuit|trommel|bus\b|thee|koffie|cacao|suiker|meel|brood|snoep|storage|biscuit|cookie|canister/.test(t)) {
        return ["Home", "Kitchen tools", "Food storage"];
      }
      return ["Home", "Home accessories", "Storage & organisation", "Boxes"];
    }
    // Spaarpotten, borduren en breien/haken (20-11-2026, Esther). Paden uit dezelfde
    // catalogus: Vinted kent alleen "Money boxes" onder Kids > Furniture & decor, en
    // borduurpakketten en garen onder Arts & crafts. "Retro" bestaat op Vinted niet:
    // die rubriek zoekt op de hints en Vinted kiest zelf.
    if (cat === "wonen spaarpotten") return ["Kids", "Furniture & decor", "Decor & keepsakes", "Money boxes"];
    if (cat === "hobby borduren") {
      if (/borduurring|borduurraam|embroidery hoop|spanraam/.test(t)) return ["Hobbies & collectables", "Arts & crafts", "Sewing, knitting & needlecraft", "Embroidery hoops"];
      if (/patroon|pattern/.test(t) && !/pakket|kit/.test(t)) return ["Hobbies & collectables", "Arts & crafts", "Sewing, knitting & needlecraft", "Needlecraft patterns"];
      return ["Hobbies & collectables", "Arts & crafts", "Sewing, knitting & needlecraft", "Embroidery kits"];
    }
    if (cat === "hobby breien en haken") return ["Hobbies & collectables", "Arts & crafts", "Sewing, knitting & needlecraft", "Wool & yarn"];
    return null;
  }

  // Jongen of meisje? Het dashboard kent als doelgroep alleen "kinderen", dus het
  // komt uit de rubriek, dan de titel, dan de omschrijving. null = niet te zeggen:
  // bij kinderschoenen noemde 881 van de 883 titels het niet (25-12-2026).
  function kindTak(cat, item) {
    const bronnen = [cat, item?.gender, `${item?.title || ""} ${item?.title_en || ""}`, item?.description];
    for (const b of bronnen) {
      const t = String(b || "").toLowerCase();
      const meisje = /\bmeisjes?|\bmeiden|\bgirls?\b|\bdochter/.test(t);
      const jongen = /\bjongens?|\bboys?\b|\bzoon(tje)?\b/.test(t);
      if (meisje && !jongen) return "Girls clothing";
      if (jongen && !meisje) return "Boys clothing";
      if (meisje && jongen) return null;   // "voor jongens en meisjes"
    }
    return null;
  }
  // Niets bekend en ook geen voorstel van Vinted, maar Vinted eist een tak: roze
  // naar Girls, de rest naar Boys (zoals sinds 15-10-2026).
  function kindTakGok(item) {
    return /\broze\b|\bpink\b|fuchsia/i.test(`${item?.title || ""} ${item?.color || ""}`)
      ? "Girls clothing" : "Boys clothing";
  }
  // Kinderschoenen: de laag onder de tak. Sokken staan in het dashboard vaak ook
  // onder "kinderen schoenen" (74 van de 883), die horen bij het ondergoed.
  function kindSchoenLaag(cat, item) {
    if (cat !== "kinderen schoenen") return null;
    return /sokken|\bsocks?\b/i.test(item?.title || "") ? ["Underwear & socks", "Socks"] : ["Shoes"];
  }
  function kindSchoenMaat(item) {
    const m = /^\s*(?:eu\s*)?(\d{2})(?!\d)/i.exec(String(item?.size || ""));
    return m ? parseInt(m[1], 10) : null;
  }

  function kinderPad(cat, item) {
    if (kindSchoenLaag(cat, item)) {
      const tak = kindTak(cat, item);
      return tak ? ["Kids", tak, ...kindSchoenLaag(cat, item)] : ["Kids"];
    }
    if (cat === "kinderen tassen") {
      return kindTak(cat, item) === "Boys clothing" ? ["Kids", "Boys clothing", "Bags & backpacks"] : null;   // anders V_PAD
    }
    if (!KIND_KLEDING.test(cat)) return null;
    const tak = kindTak(cat, item);
    return tak ? ["Kids", tak] : ["Kids"];
  }
  // Welk kledingstuk is het? Alleen voor kinderkleding, op Vinted's Engelse
  // namen van de lagen onder Girls/Boys clothing.
  // Een winterjas is een zwakke aanwijzing: Vinteds eigen voorstel uit de foto gaat
  // voor (Coats, Snow gear). Stelt Vinted niets voor, dan Puffer jackets; tot
  // 25-12-2026 werd dat Windbreakers, een dunne windjas. Een duidelijk woord in de
  // titel (parka, fleece, bomber) gaat altijd voor.
  // (KIND_VOORKEUR staat boven `await getJob()`, zie daar.)
  function kiesBladKind(namen, tekst, item) {
    const vind = (re) => namen.findIndex((n) => re.test(n));
    if (typeof kindSchoenLaag === "function" && kindSchoenLaag(String(item?.category || "").toLowerCase().trim(), item)) {
      return kiesBladSchoen(namen, item);
    }
    const WINTER = /winter[- ]?(jas(je|sen)?|jack(et)?s?|coats?)\b/gi;
    if (tekst.search(WINTER) >= 0) {
      const o = vind(/^outerwear$/i);
      if (o >= 0) { bladReden = "voorkeur"; return o; }
      if (vind(/^(jackets|puffer jackets|parkas)$/i) >= 0) {
        const titel = `${item?.title || ""} ${item?.title_en || ""}`.replace(WINTER, " ");
        for (const [inTekst, inNaam] of KIND_VOORKEUR) {
          const i = inTekst.test(titel) ? vind(inNaam) : -1;
          if (i >= 0) { bladReden = "voorkeur"; return i; }
        }
        bladReden = "neutraal";
        return vind(/^(jackets|puffer jackets|parkas)$/i);
      }
    }
    for (const [inTekst, inNaam] of KIND_VOORKEUR) {
      if (!inTekst.test(tekst)) continue;
      const i = namen.findIndex((n) => inNaam.test(n));
      if (i >= 0) { bladReden = "voorkeur"; return i; }
    }
    const i = kiesBlad(namen, tekst);
    // Onder Jackets staat geen "Other …"; zonder enig houvast is een lichte jas
    // (Windbreakers) de keuze zonder aanname, niet de eerste regel (Blazers).
    if (bladReden === "neutraal" && !/^other\b/i.test(namen[i] || "")) {
      const w = namen.findIndex((n) => /^(windbreakers?|parkas)$/i.test(n));
      if (w >= 0) return w;
    }
    return i;
  }
  // Schoenen: eerst de titel, dan de rest. Staat de soort er niet bij ("Schoenen
  // Jopper maat 31", de meeste), dan Vinteds voorstel uit de foto, en anders een
  // gewone sneaker; alleen tot en met maat 19 een babyschoen. Vinted biedt onder elk
  // schoenblad dezelfde maten aan (EU 15 t/m 40, nagemeten), dus de maat past altijd.
  function kiesBladSchoen(namen, item) {
    for (const tekst of [item.title, item.title_en, item.description]) {
      for (const [inTekst, inNaam] of KIND_SCHOEN) {
        if (!inTekst.test(tekst || "")) continue;
        const i = namen.findIndex((n) => inNaam.test(n));
        if (i >= 0) { bladReden = "voorkeur"; return i; }
      }
    }
    bladReden = "neutraal";
    const maat = kindSchoenMaat(item);
    const terugval = [
      ...(maat && maat <= 19 ? [/^baby shoes/i] : []),
      /^trainers$/i, /^lace-up trainers/i,
      ...(/laarzen|\blaars\b/i.test(item.title || "") ? [/^mid-calf/i] : []),
      /^ankle boots/i, /^sandals$/i, /^running/i, /^ballerinas/i,
    ];
    for (const re of terugval) {
      const i = namen.findIndex((n) => re.test(n));
      if (i >= 0) return i;
    }
    return namen.length ? 0 : null;
  }

  // WACHT TOT VINTED KLAAR IS MET DE VOLGENDE LAAG (29-11-2026, 96e30080).
  //
  // Na elke klik in de categoriekiezer wachtten we een vaste 1,1 seconde. Op een
  // drukke Chrome (drie kanalen tegelijk) is Vinted trager, en dan stond er op
  // dat moment nog niets: geen nieuwe laag en nog geen vastgelegde rubriek. De
  // afdaling hield op ("boom afgelopen maar niets vastgelegd"), het formulier
  // bleef zonder rubriek en dus zonder prijs, foto's en omschrijving, en Vinted
  // weigerde met "Kies een subcategorie". Dezelfde rubriek (plaids en woondekens)
  // lukte 14 keer en faalde 8 keer, dus geen vast pad maar een tijdskwestie.
  // Nu: wacht tot er een rubriek staat of de lijst met opties verandert, tot 7 s.
  async function wachtOpKiezer(inp, voor, maxMs = 7000) {
    const sleutel = () => catCellen().map((e) => (e.textContent || "").trim()).join("|");
    const start = Date.now();
    await sleep(500);
    while (Date.now() - start < maxMs) {
      const nu = sleutel();
      if (nu !== voor) {
        // Een lege lijst kan ook het moment tussen twee lagen zijn: nog even kijken.
        await sleep(nu ? 250 : 600);
        return true;
      }
      await sleep(250);
    }
    return false;
  }

  // "ER STAAT IETS IN HET VELD" IS NIET "ONZE KEUZE LIGT VAST" (07-12-2026).
  // Vinted vult het rubriekveld soms zelf al uit de foto's. De afdaling zag die
  // tekst, klikte niet verder en meldde "gelukt": een herenhoodie bij Kids, een
  // herenblazer bij dames (0b28c1ce, 19deaa3a). Vast ligt het pas als de kiezer
  // na onze klik ook dichtgeklapt is.
  function rubriekVast(inp) {
    return !!(inp.value || "").trim() && !catCellen().length;
  }

  function spoor(regel) {
    clog(regel);
    rubriekSpoor.push(String(regel).replace(/^Vinted-categorie:? ?/, "").slice(0, 160));
    if (rubriekSpoor.length > 12) rubriekSpoor.shift();
  }

  // KLIK DOOR TOT ER ECHT EEN CATEGORIE STAAT (05-09-2026, Amanda Haas).
  //
  // De zoek-terugval hieronder koos één regel uit de zoekresultaten en was dan
  // klaar. Maar zo'n regel is lang niet altijd een eindpunt: bij wonen, antiek
  // en kunst gaat Vinted's boom er nog een of twee niveaus onder door. De kiezer
  // bleef dan openstaan met de volgende laag, het veld bleef leeg, en het
  // formulier weigerde met "Kies een subcategorie". Amanda moest dat elke keer
  // met de hand doen — precies waarom ze achter de computer moest blijven zitten.
  //
  // De categorieboom (walkVintedCategoryPath) deed dit allang goed, maar die
  // kent alleen kledingpaden. Dit is dezelfde afdaling, nu ook voor alles wat
  // via zoeken wordt gekozen.
  async function kiesRestSubcategorie(item, maxNiveaus = 3) {
    const inp = qs(':is(input,button)[data-testid="catalog-select-dropdown-input"]');
    if (!inp) return false;
    const tekst = `${item.title || ""} ${item.description || ""} ${item.title_en || ""}`.toLowerCase();
    const kind = typeof KIND_KLEDING !== "undefined"
      && (KIND_KLEDING.test(String(item.category || "").toLowerCase().trim())
        || (typeof kindSchoenLaag === "function" && !!kindSchoenLaag(String(item.category || "").toLowerCase().trim(), item)));
    for (let i = 0; i < maxNiveaus; i++) {
      const opties = catCellen();
      if (!opties.length) break;
      const namen = opties.map(catTitel);
      const idx = kind ? kiesBladKind(namen, tekst, item) : kiesBlad(namen, tekst);
      const keuze = idx != null ? opties[idx] : opties[0];
      spoor(`Vinted-categorie: subcategorie nodig → "${catTitel(keuze)}" (${idx != null ? bladReden : "eerste"})`);
      const voor = opties.map((e) => (e.textContent || "").trim()).join("|");
      realClickEl(keuze);
      await wachtOpKiezer(inp, voor);
    }
    return rubriekVast(inp);
  }

  // ANTIEK HEEFT OOK EEN VAST PAD NODIG (13-12-2026, ecbceba1, brocantedepot).
  //
  // Gemeten op vinted.com: de zoekwoorden "antiques" en "crystal glassware" geven
  // "No items found", "silverware" alleen kinderbestek. Zulke plaatsingen lukten
  // dus alleen als Vinted uit de foto toevallig iets passends voorstelde. Het soort
  // stuk komt uit de titel; herkennen we niets, dan het algemene blad Ornaments.
  // Sieraden, boeken, munten en dergelijke laten we over aan de oude weg.
  function antiekPad(cat, item) {
    if (!/^antiek (curiosa en brocante|overige antiek|woonaccessoires|glas en kristal|goud en zilver|porselein|keramiek en aardewerk|vazen|kandelaars|spiegels|klokken|schalen|tin|koper en brons|emaille|servies los|servies compleet)$/.test(cat || "")) return null;
    const t = `${item?.title || ""} ${item?.title_en || ""}`.toLowerCase();
    if (/\bboek|\bbook|bijbel|munt|\bcoin|postzegel|\bring\b|armband|ketting\b|oorbel|broche|hanger|puzzel|\bpop\b|poppen|jurk|jas\b|\btas\b/.test(t)) return null;
    const home = (...rest) => ["Home", "Home accessories", ...rest];
    if (/kandelaar|kandelaber|candle ?holder|candlestick|waxinelicht|theelicht/.test(t)) return home("Candles & home fragrance", "Candle holders");
    if (/\bvaas\b|\bvazen\b|\bvaasje|\bvase/.test(t) || cat === "antiek vazen") return home("Vases");
    if (/spiegel|mirror/.test(t)) return home("Mirrors", "Wall mirrors");
    if (/wandklok|wall clock/.test(t)) return home("Clocks", "Wall clocks");
    if (/\bklok\b|\bklokje|pendule|\bclock/.test(t)) return home("Clocks", "Table clocks");
    if (/asbak|ashtray/.test(t)) return home("Decorative accessories", "Ashtrays");
    if (/boekensteun|bookend/.test(t)) return home("Decorative accessories", "Bookends");
    if (/fotolijst|\blijstje|photo frame/.test(t)) return home("Picture & photo frames");
    if (/beeldje|\bbeeld\b|figuur|figurine|sculpt|hertje|statue/.test(t)) return home("Sculptures & figurines");
    if (/bestek|\bvork|lepel|\bmes\b|\bmessen\b|cutlery|\bspoon|\bfork/.test(t)) return keukenPad("wonen bestek", item);
    if (/bord\b|borden|\bkom\b|kommen|schaal|schaaltje|schotel|\bkop\b|kopje|\bmok\b|beker|\bglas\b|glazen|karaf|\bkan\b|theepot|koffiepot|suikerpot|melkkan|servies|dienblad|plate|bowl|\bcup\b|glass/.test(t)
        || /^antiek (servies|schalen)/.test(cat)) return keukenPad("wonen servies", item);
    return home("Decorative accessories", "Ornaments");
  }

  // Het vaste Vinted-pad voor dit artikel, of null als alleen zoeken kan.
  function vintedPadVoorItem(item, cat, gender) {
    return (typeof fleecejackPad === "function" && fleecejackPad(cat, item))
      || (typeof kinderPad === "function" && kinderPad(cat, item))
      || (typeof textielPad === "function" && textielPad(cat, item))
      || (typeof keukenPad === "function" && keukenPad(cat, item))
      || (typeof antiekPad === "function" && antiekPad(cat, item))
      || (typeof accessoirePad === "function" && accessoirePad(cat, item))
      || vintedPathFor(cat, unisexTak(cat, gender, item));
  }

  // Vinted kent geen unisex: kleding daarvoor gaat naar Men, tenzij de titel dames
  // zegt. Zonder pad liep "unisex jassen" via zoeken en won de gok uit de foto
  // (8f91a370: een bodywarmer bij Trench coats).
  function unisexTak(cat, gender, item) {
    if (!/^unisex\b/.test(cat || "")) return gender;
    return /\b(dames|women|womens|vrouwen)\b/i.test(item?.title || "") ? "dames" : "heren";
  }

  // ACCESSOIRES HEBBEN OOK EEN VAST PAD (07-12-2026). Via zoeken won "Riding hats"
  // onder Sports van een gewone muts (0b28c1ce). Alleen op de titel; herkennen we
  // het stuk niet, dan blijft het zoeken (met de takgrens in score).
  function accessoirePad(cat, item) {
    if (!/accessoires$/.test(cat || "") || /^(kinderen|jongens|meisjes|baby|peuter)/.test(cat)) return null;
    let g = (item?.gender || "").toLowerCase().trim();
    if (/^heren\b/.test(cat)) g = "heren";
    if (/^dames\b/.test(cat)) g = "dames";
    if (/^unisex\b/.test(cat) || g === "unisex") g = unisexTak("unisex", g, item);
    const tak = /^(heren|men)$/.test(g) ? "Men" : /^(dames|women)$/.test(g) ? "Women" : null;
    if (!tak) return null;
    const t = (item?.title || "").toLowerCase();
    const SOORTEN = [
      [/\b(muts|mutsen|beanie)\b/, ["Hats & caps", "Beanies"]],
      [/\b(pet|petje|petten|cap|caps)\b/, ["Hats & caps", "Caps"]],
      [/\b(hoed|hoedje|hat)\b/, ["Hats & caps", "Hats"]],
      [/\b(sjaal|shawl|scarf)\b/, ["Scarves & shawls"]],
      [/\b(riem|belt)\b/, ["Belts"]],
      [/\b(handschoenen|gloves)\b/, ["Gloves"]],
      [/\b(zonnebril|sunglasses)\b/, ["Sunglasses"]],
      [/\b(horloge|watch)\b/, ["Watches"]],
    ];
    if (tak === "Men") SOORTEN.push([/\b(stropdas|vlinderstrik|tie)\b/, ["Ties & bow ties"]]);
    const hit = SOORTEN.find(([re]) => re.test(t));
    return hit ? [tak, "Accessories", ...hit[1]] : null;
  }

  // Moet de extensie hier zelf kiezen? Bij een vast pad en bij kleding wel: dan mag
  // Vinteds eigen gok uit de foto nooit ongemerkt meegeplaatst worden.
  function moetZelfKiezenVinted(item) {
    const cat = (item.category || "").toLowerCase().trim();
    const gender = (item.gender || "").toLowerCase().trim();
    return !!vintedPadVoorItem(item, cat, gender)
      || /^(heren|dames|unisex|kinderen|jongens|meisjes|tieners|baby|peuter)/.test(cat);
  }

  async function walkVintedCategoryPath(item, cat, gender) {
    let pad = vintedPadVoorItem(item, cat, gender);
    if (!pad) return false;
    const kind = pad[0] === "Kids";
    const inp = qs(':is(input,button)[data-testid="catalog-select-dropdown-input"]');
    if (!inp) return false;
    const cellen = () => [...document.querySelectorAll('[class*="Cell__clickable"]')]
      .filter((e) => e.offsetParent !== null);
    // Engels via het regelnummer (zie "VINTED IN ELKE TAAL"), anders de tekst.
    const titel = (e) => (typeof catEngels === "function" ? catEngels(e) : null)?.titel
      || (e.querySelector('[class*="Cell__title"]')?.textContent || e.textContent || "").trim();
    const klik = async (label) => {
      const zoek = () => cellen().find((e) => titel(e).toLowerCase() === label.toLowerCase());
      let c = zoek();
      for (const t0 = Date.now(); !c && Date.now() - t0 < 4000;) { await sleep(250); c = zoek(); }
      if (!c) return false;
      const voor = cellen().map((e) => (e.textContent || "").trim()).join("|");
      realClickEl(c);
      await wachtOpKiezer(inp, voor);
      return true;
    };

    if (!cellen().length) {
      inp.scrollIntoView({ block: "center" });
      await sleep(200);
      realClickEl(inp);
      await sleep(1200);
    }
    if (!cellen().length) return false;

    // WAT STELT VINTED ZELF VOOR?
    //
    // Zodra de kiezer opengaat staan er bovenaan een paar voorstellen die uit de
    // FOTO'S komen: een bladnaam met daaronder het kruimelpad ernaartoe
    // ("Chinos", met eronder "Men > Clothing > Trousers"). Wij kennen de tak, die
    // staat in het dashboard, maar over het blad DAARBINNEN zegt de titel meestal
    // niets. Dan viel de keuze hieronder altijd op het vangblad, en zo belandde
    // een doodgewone Uniqlo-broek onder "Other trousers" terwijl Vinted zelf
    // "Chinos" voorstelde. Op dat moment heeft Vinted de foto's gezien en wij niet.
    //
    // De voorstellen verdwijnen zodra je de boom in klikt, dus we lezen ze nu.
    // Alleen voorstellen die ONDER ons eigen pad liggen tellen mee: Vinted mag het
    // blad kiezen, nooit de tak. Anders belandt een herenbroek in de damesafdeling
    // omdat de foto daarop leek.
    const voorstelPaden = [];
    const gezienVoorstel = new Set();
    for (const cel of document.querySelectorAll('[class*="Cell"]')) {
      if (cel.offsetParent === null) continue;
      // Een omhulsel met meerdere voorstellen erin zou naam en kruimelpad van
      // twee verschillende regels aan elkaar knopen. Alleen de regel zelf telt.
      if (cel.querySelectorAll('[class*="Cell__title"]').length !== 1) continue;
      let naam = (cel.querySelector('[class*="Cell__title"]')?.textContent || "").trim();
      const kruimel = (cel.querySelector('[class*="Cell__body"]')?.textContent || "").trim();
      if (!naam || !/[>›]/.test(kruimel)) continue;
      let delen = kruimel.split(/[>›]/).map((s) => s.trim()).filter(Boolean);
      // In het Engels, net als ons pad (zie "VINTED IN ELKE TAAL").
      const en = typeof catEngels === "function" ? catEngels(cel, naam, kruimel) : null;
      if (en && en.pad.length) { naam = en.titel; delen = en.pad; }
      const sleutel = `${delen.join(">")}>${naam}`;
      if (gezienVoorstel.has(sleutel)) continue;
      gezienVoorstel.add(sleutel);
      if (delen.length < pad.length) continue;
      if (pad.some((stap, i) => delen[i].toLowerCase() !== stap.toLowerCase())) continue;
      voorstelPaden.push([...delen.slice(pad.length), naam]);
    }
    if (voorstelPaden.length) {
      clog(`Vinted stelt zelf voor: ${voorstelPaden.map((p) => p.join(" > ")).join(", ")}`);
    }
    // Alleen "Kids" (jongen of meisje onbekend): Vinteds voorstel uit de foto beslist
    // over de tak, liefst een voorstel van dezelfde soort (schoenen). Geen voorstel onder
    // Girls/Boys clothing: roze naar Girls, anders Boys. Eerst stond hier "liever zoeken
    // dan gokken", maar zoeken gokte erger: "baby" gaf babyfoons, babyschoenen en
    // badspeelgoed (15-10-2026). Vinted eist hoe dan ook jongen of meisje.
    const schoenLaag = typeof kindSchoenLaag === "function" ? kindSchoenLaag(cat, item) : null;
    if (kind && pad.length === 1) {
      const onderTak = voorstelPaden.filter((v) => /^(girls|boys) clothing$/i.test(v[0] || ""));
      const v = (schoenLaag && onderTak.find((x) => x[1] === schoenLaag[0])) || onderTak[0];
      const tak = v ? (/^girls/i.test(v[0]) ? "Girls clothing" : "Boys clothing") : kindTakGok(item);
      spoor(`Vinted-categorie: jongen of meisje onbekend, ${v ? "voorstel van Vinted" : "geen voorstel"} — ${tak}`);
      pad = [...pad, tak, ...(schoenLaag || [])];
      // Alleen wat onder dit pad ligt telt hieronder nog mee.
      const over = voorstelPaden.filter((x) => pad.slice(1).every((stap, i) => (x[i] || "").toLowerCase() === stap.toLowerCase()))
        .map((x) => x.slice(pad.length - 1)).filter((x) => x.length);
      voorstelPaden.splice(0, voorstelPaden.length, ...over);
    }
    // Een schoen boven maat 24 is geen babyschoen, ook niet als Vinted dat voorstelt.
    if (schoenLaag && kindSchoenMaat(item) > 24) {
      voorstelPaden.splice(0, voorstelPaden.length, ...voorstelPaden.filter((x) => !/^baby shoes/i.test(x[0] || "")));
    }

    for (const stap of pad) {
      if (!(await klik(stap))) {
        spoor(`Vinted-categorie: stap "${stap}" niet gevonden (zichtbaar: ${cellen().slice(0, 6).map(titel).join(", ") || "niets"}) — terug naar zoeken`);
        return false;
      }
    }

    // Nog dieper? Dan zelf een verstandig blad kiezen (max 3 niveaus, bij
    // kinderkleding 4: Kids > Boys clothing > Outerwear > Jackets > blad).
    const tekst = `${item.title || ""} ${item.description || ""} ${item.title_en || ""}`.toLowerCase();
    // "Chinos" en "Chino" zijn hetzelfde blad. Vinted spelt zijn voorstellen niet
    // altijd letterlijk zoals de regels in de boom, dus vergelijken we op de kale
    // woorden in enkelvoud in plaats van teken voor teken.
    const kaal = (s) => s.toLowerCase().replace(/&/g, " ").split(/[^a-z0-9-]+/)
      .filter(Boolean).map(enkelvoud).join(" ");
    for (let i = 0; i < (kind ? 4 : 3) && cellen().length; i++) {
      const opties = cellen();
      const namen = opties.map(titel);
      const idx = kind ? kiesBladKind(namen, tekst, item) : kiesBlad(namen, tekst);
      let keuze = idx != null ? opties[idx] : opties[0];
      let waarom = idx != null ? bladReden : "eerste";
      // VINTED'S EIGEN VOORSTEL GAAT VOOR, MAAR NIET BLIND (05-09-2026).
      //
      // Vinted heeft de foto's gezien en wij niet, dus zijn voorstel is bijna
      // altijd raker dan onze gok uit de titel. Daarom kiest hij dat voorstel
      // nu standaard, in plaats van alleen als wij niets weten.
      //
      // De feitencontrole: zegt de tekst van het artikel zélf iets anders, dan
      // wint de tekst. "Anders" betekent hier: ons blad is uit de tekst
      // gekozen (een voorkeurswoord of een eigen woord dat er letterlijk in
      // staat) én geen enkel woord van Vinted's voorstel komt in die tekst
      // voor. Een verkoper die "ripped jeans" schrijft krijgt dus geen gewone
      // spijkerbroek omdat de foto er heel uitzag.
      const uitDeTekst = waarom === "voorkeur" || waarom === "woorden";
      for (const vp of voorstelPaden) {
        if (!vp[i]) continue;   // dit voorstel gaat niet zo diep
        const j = namen.findIndex((n) => n && kaal(n) === kaal(vp[i]));
        if (j < 0) continue;
        if (j === idx) break;   // Vinted en wij zitten al op hetzelfde blad
        const woordenTekst = new Set(tekst.replace(/&/g, " ").split(/[^a-z0-9-]+/)
          .filter(Boolean).map(enkelvoud));
        const bevestigd = kaal(namen[j]).split(" ")
          .some((w) => w.length > 3 && !(schoenLaag && w === "shoe") && woordenTekst.has(w));
        if (uitDeTekst && !bevestigd) {
          clog(`Vinted stelt "${namen[j]}" voor, maar de tekst zegt "${namen[idx]}" — de tekst wint`);
          break;
        }
        keuze = opties[j];
        waarom = bevestigd ? "voorstel van Vinted, bevestigd door de tekst" : "voorstel van Vinted";
        break;
      }
      clog(`Vinted-categorie: extra niveau → "${titel(keuze)}" (${waarom})`);
      const voor = opties.map((e) => (e.textContent || "").trim()).join("|");
      realClickEl(keuze);
      await wachtOpKiezer(inp, voor);
    }

    if (rubriekVast(inp)) {
      rubriekVanOns = true;
      rubriekRoute = "boom";
      spoor(`Vinted-categorie via de boom: ${pad.join(" > ")} → "${(inp.value || "").trim()}"`);
      return true;
    }
    spoor("Vinted-categorie: boom afgelopen maar niets vastgelegd — terug naar zoeken");
    return false;
  }

  async function fillCategoryVinted(item) {
    const cat = (item.category || "").toLowerCase().trim();
    const gender = (item.gender || "").toLowerCase().trim(); // "heren"/"dames" if present
    const inp = qs(':is(input,button)[data-testid="catalog-select-dropdown-input"]');
    if (!inp) return false;
    rubriekVanOns = false;
    rubriekRoute = "geen";
    // De boom met regelnummers, zodat een Vinted in elke taal werkt (zie
    // "VINTED IN ELKE TAAL"). Lukt dat niet, dan gaat alles zoals vroeger.
    if (typeof laadCatalogus === "function") await laadCatalogus();

    // Vinted heeft voor deze rubriek geen plek (V_PAD null). Niet zoeken en een
    // naastgelegen blad pakken, maar stoppen met een reden die de verkoper snapt.
    if (Object.prototype.hasOwnProperty.call(V_PAD, cat) && V_PAD[cat] === null) {
      throw new Error(`Vinted has no category for "${cat}" — this item can't be listed on Vinted. It was not published there.`);
    }

    // Eerst het zekere pad: klik Vinted's eigen categorieboom af. Zoeken +
    // punten toekennen blijft daarna als terugval bestaan, maar is een loterij —
    // op de zoekresultaten voor "jeans" bestaat namelijk geen gewone "Jeans",
    // alleen "Ripped/Skinny/Slim fit/Straight fit", en dan won de kortste naam.
    // Zo stond een doodgewone spijkerbroek te koop als kapotte spijkerbroek.
    if (await walkVintedCategoryPath(item, cat, gender)) return true;

    let hints = (CAT_HINTS[gender ? `${gender} ${cat}` : cat] || CAT_HINTS[cat] || [])
      .map((h) => h.toLowerCase());

    // The dashboard offers ONE flat "Accessories" option per gender, but Vinted
    // splits accessories into separate leaves (Watches, Belts, Scarves, Hats,
    // Jewellery, Bags, Wallets…). So the category alone can't say which one — the
    // stock hints for "accessoires" are just ["bags","scarves","jewellery",
    // "accessories"], which is why a watch landed in the wrong leaf or nowhere at
    // all. Read the noun out of the item's own title and lead with that.
    if (/accessoire|accessor/.test(cat)) {
      const text = `${item.title || ""} ${item.description || ""}`.toLowerCase();
      const specific = ACCESSORY_TERMS.find(([re]) => re.test(text));
      if (specific) hints = [...specific[1], ...hints];
    }
    // For relisted imports the category is captured straight from Vinted's own
    // breadcrumb (e.g. "Jumpers & sweaters"), which won't be in CAT_HINTS — use
    // that raw text as a hint so we can still filter the catalogue to it.
    if (!hints.length && cat) hints.push(cat);
    const wantMen = gender === "heren" || gender === "men";
    const wantWomen = gender === "dames" || gender === "women";
    // KINDERSPULLEN HOREN ONDER KIDS (08-10-2026, Janneke 31d28378).
    // Voor kinderen bestaat geen vast pad, dus dit liep altijd via zoeken. Daar
    // kreeg een rij onder Kids geen voorkeur en een rij onder Women of Men geen
    // straf: regenlaarsjes maat 27 konden zo bij de damesschoenen belanden, of bij
    // een gelijke stand dames tegen heren helemaal niets krijgen.
    const wantKids = /^(kinderen|kids|jongens|meisjes|baby|peuter)/.test(gender)
      || /^(kinderen|jongens|meisjes|tieners|baby|peuter)/.test(cat);
    if (wantKids && /schoen/.test(cat)) {
      const t = `${item.title || ""} ${item.description || ""}`.toLowerCase();
      if (/laars|laarzen|laarsjes|boots|snowboot/.test(t)) hints = ["boots", "wellies", ...hints];
      if (/sandaal|sandalen|sandals/.test(t)) hints = ["sandals", ...hints];
      if (/sneaker|gympen|trainers/.test(t)) hints = ["trainers", "sneakers", ...hints];
      if (/slof|sloffen|pantoffel|slippers/.test(t)) hints = ["slippers", ...hints];
    }

    // Sinds 19-11-2026 is de rubriekkiezer een knop die alleen opengaat op een
    // echte pointerdown-reeks; een kale .click() opent niets, en dan typte de
    // zoekterugval in het zoekvak bovenaan de site ("kids shoes") in plaats van in
    // "Find a category". Dus openklikken zoals de boomwandeling, maar alleen als
    // de lijst nog niet openstaat (anders klapt hij dicht).
    inp.focus();
    if (![...document.querySelectorAll('[class*="Cell__clickable"]')].some((e) => e.offsetParent !== null)) {
      realClickEl(inp);
    }
    await sleep(700);

    const visible = (el) => !!el && (el.offsetParent !== null || el.getClientRects().length > 0);

    // Type into the catalogue SEARCH without blurring. fillInput() dispatches a
    // "blur" that closes Vinted's dropdown, wiping the typed results before we
    // can read them — fatal for every non-suggested category (games, electronics,
    // any leaf that needs searching). Here we set the value + fire input/keyup and
    // KEEP focus so the result list stays open.
    //
    // LET OP: het veld dat je ziet staan ("Select a category") is NIET het
    // zoekveld. Zodra de lijst opengaat verschijnt daarbinnen een eigen zoekvak
    // ("Find a category"), en alleen dáármee filtert Vinted zijn categorieboom.
    // Al het getypte in het bovenste veld werd domweg genegeerd: de lijst bleef
    // op "Women / Men / Kids / …" staan. Daardoor kon de extensie in de praktijk
    // alleen kiezen uit wat Vinted zelf toevallig voorstelde, en viel elke
    // categorie die je moet zóéken buiten de boot. Live nagelopen op vinted.nl.
    const searchBox = () => {
      const inputs = [...document.querySelectorAll('input[type="text"], input:not([type])')]
        .filter((e) => e.offsetParent !== null && e !== inp);
      return inputs.find((e) => e.id === "catalog-search-input" || e.name === "catalog-search-input")
        || inputs.find((e) => /find a category|zoek een categorie|categorie/i.test(e.placeholder || ""))
        || inputs.find((e) => /InputBar/.test(e.className || ""))
        || inp;  // terugval: beter iets typen dan niets
    };
    const typeSearch = (value) => {
      const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set;
      const box = searchBox();
      box.focus();
      try { setter.call(box, ""); } catch (_) { box.value = ""; }
      box.dispatchEvent(new Event("input", { bubbles: true }));
      try { setter.call(box, value); } catch (_) { box.value = value; }
      box.dispatchEvent(new Event("input", { bubbles: true }));
      box.dispatchEvent(new KeyboardEvent("keyup", { bubbles: true, key: value.slice(-1) }));
    };

    // Collect the suggested option rows. Vinted hides the native radio (custom-styled),
    // so we must NOT filter on radio visibility — we filter on the visible ROW instead.
    // Strategy A: every radio/role=radio → its clickable row. Strategy B (fallback):
    // find rows by their breadcrumb text ("Men > Shoes") when no radios are exposed.
    const rowSel = 'label, li, [role="option"], [role="radio"], [class*="Cell"], [class*="option"], [class*="Suggestion"]';
    const collectChoices = () => {
      const out = [];
      const seen = new Set();
      // De naam van de categorie en het kruimelpad zitten in twee losse blokjes
      // die in de platte tekst aan elkaar plakken: "Team shirts & jerseysWomen >
      // Clothing > Activewear". Daardoor herkende \bwomen\b het woord "Women"
      // niet (het zit vast aan "jerseys"), viel de hele man/vrouw-weging weg en
      // kon een herenartikel zomaar in de damescategorie belanden. We zetten er
      // dus een scheiding tussen. Live vastgesteld op vinted.nl.
      const rowText = (row) => {
        const titel = row.querySelector?.('[class*="Cell__title"]')?.textContent || "";
        const pad = row.querySelector?.('[class*="Cell__body"]')?.textContent || "";
        // Een regel in een andere taal lezen we in het Engels, via zijn nummer.
        const en = typeof catEngels === "function" ? catEngels(row, titel.trim(), pad.trim()) : null;
        if (en) return (en.pad.length ? `${en.titel} | ${en.pad.join(" > ")}` : en.titel).toLowerCase();
        const ruw = (titel && pad) ? `${titel} | ${pad}` : (row.textContent || "");
        return ruw
          .replace(/([a-z0-9&\]])([A-Z])/g, "$1 $2")  // "jerseysWomen" → "jerseys Women"
          .replace(/\s+/g, " ")
          .trim()
          .toLowerCase();
      };
      const push = (radio, row) => {
        if (!row || seen.has(row) || !visible(row)) return;
        const text = rowText(row);
        if (text.length <= 2 || text.length > 200) return;
        seen.add(row);
        out.push({ radio, row, text });
      };
      // A: anchored on radios (even if the input itself is visually hidden).
      for (const r of document.querySelectorAll('input[type="radio"], [role="radio"]')) {
        push(r.matches('input[type="radio"]') ? r : null, r.closest(rowSel) || r.parentElement);
      }
      // B: anchored on the breadcrumb subtitle inside Vinted's web_ui Cell component.
      // The breadcrumb lives in `.web_ui__Cell__body`; the clickable row is the
      // enclosing `.web_ui__Cell` and the (hidden) radio sits in its suffix.
      if (!out.length) {
        const bc = /\b(men|women|kids|unisex)\b\s*[>›\/]/i;
        const bodies = document.querySelectorAll(
          '[class*="Cell__body"], [class*="Cell__title"], [class*="Cell__heading"]');
        const pool = bodies.length ? bodies : document.querySelectorAll("div, li, label, span, button, a");
        for (const e of pool) {
          if (!bc.test(e.textContent || "")) continue;
          if ([...e.children].some((ch) => bc.test(ch.textContent || ""))) continue; // smallest match
          const row = e.closest('[class*="Cell__cell"], [class*="web_ui__Cell"]')
            || e.closest('label, li, [role="option"], [role="radio"]') || e;
          push(row.querySelector?.('input[type="radio"]') || null, row);
        }
      }
      // C: generic fallback for ANY category (games, electronics, etc.). When we
      // type into the search, Vinted renders leaf results as plain rows inside a
      // dropdown/listbox with NO gender breadcrumb — Strategy B skips those. Here
      // we harvest every visible option row from the open menu regardless of its
      // breadcrumb, so non-clothing categories get real candidates to score.
      // Gated on an active search term: without it the initial click shows the
      // top-level category TREE ("Women", "Men", …) and harvesting those could
      // commit a bare parent category — we only trust C once we've searched.
      if (!out.length && inp.value.trim().length > 0) {
        const menus = document.querySelectorAll(
          '[role="listbox"], [class*="dropdown"], [class*="Dropdown"], [class*="Menu"], [class*="menu"], [data-testid*="dropdown"]');
        const rows = [];
        (menus.length ? menus : [document]).forEach((m) =>
          rows.push(...m.querySelectorAll('[role="option"], li, label, [class*="Cell"], [class*="option"], [class*="Suggestion"]')));
        for (const row of rows) {
          push(row.querySelector?.('input[type="radio"]') || null, row);
        }
      }
      return out;
    };

    // Niche sport-shoe categories Vinted often suggests for a plain sneaker. We only
    // want these when the listing itself names that sport — otherwise a normal shoe
    // gets buried in e.g. "Tennis shoes" just because it tied on the generic "shoes".
    const NICHE_SHOE = ["tennis", "football", "running", "basketball", "hiking",
      "golf", "cycling", "skate", "boxing", "wrestling", "climbing"];
    const itemText = `${item.title || ""} ${item.description || ""}`.toLowerCase();

    // WELKE TAK IS DIT ARTIKEL SOWIESO NIET?
    //
    // Het dashboard groepeert zijn categorieën per tak, en die tak staat vooraan
    // in de sleutel: "antiek lampen", "wonen tafellampen", "kunst beelden en
    // houtsnijwerken", "muziek gitaren", "sieraden ringen", "games …",
    // "electronics …", "audio …". Niets daarvan is kleding, en dus mag zo'n
    // artikel NOOIT in een kledingblad van Vinted belanden.
    //
    // Amanda, 30-08-2026: "Bij het plaatsen op Vinted, wil hij alles in de
    // categorie kinderkleding gooien". Haar voorraad is brocante: lampen,
    // beeldjes, servies, rozenkransen. Bij zo'n artikel raakt geen enkele hint
    // een kledingblad — maar een blad dat "Other …" heet kreeg hieronder tóch
    // een bonuspunt, en één punt is genoeg om gekozen te worden. Zo won
    // "Other children's clothing" van niets.
    const NIET_KLEDING_TAK = /^(wonen|antiek|kunst|muziek|sieraden|games|electronics|audio|boeken|speelgoed|hobby|fietsen|witgoed|klussen|computers|sportartikelen)\b/;
    const isNietKleding = NIET_KLEDING_TAK.test(cat);

    // Gaat het om een kledingstuk? Alleen dan gelden de uitsluitingen hieronder.
    // Schoen-, sieraden-, games- en elektronicacategorieën moeten juist wél in
    // hun eigen tak terechtkomen.
    const isClothingCat = !!cat
      && !isNietKleding
      && !/schoen|sneaker|laarzen|hakken|sandalen|boots|shoes|trainers/.test(cat)
      && !/accessoire|accessor/.test(cat);

    // Does the listing (title/description) OR the dashboard category actually name
    // this sport? Only then is a niche sport-shoe category the right pick.
    const hintText = hints.join(" ");
    const sportNamed = (n) => itemText.includes(n) || hintText.includes(n);

    // Score a choice on category hints (+3 each) and gender breadcrumb (+/-).
    // Returns -Infinity to HARD-exclude a row (niche sport shoe on a plain sneaker).
    const score = (c) => {
      const t = c.text;
      if (typeof buitenDeTakVinted === "function" && buitenDeTakVinted(t, cat, gender)) return -Infinity;
      // Kleding hoort nooit bij schoenen of bij sportMATERIAAL. Vinted zet onder
      // "Sports" de spullen (fietsen, ski's, ballen) en heeft daarnaast losse
      // schoenbladen als "Cycling shoes". Een wielrenshirt scoorde daar juist
      // hoog op, omdat het woord "cycling" klopte — en belandde dus bij de
      // fietsonderdelen in plaats van bij de kleding. Live gezien op vinted.nl.
      if (isClothingCat) {
        if (/\bshoes?\b|\bboots\b|\btrainers\b|\bsneakers\b/.test(t)) return -Infinity;
        if (/(^|[\s>›])sports\s*[>›]/.test(t)) return -Infinity;
        if (/\bequipment\b|\bhelmets?\b|\bbikes?\b|\bballs?\b|\baccessories\b.*\bsports\b/.test(t)) return -Infinity;
      }
      // Hard exclude a niche sport-shoe suggestion unless the sport is actually named.
      // A -4 penalty wasn't enough: on ties or weak hints "Tennis shoes" could still
      // surface. A normal sneaker must NEVER land in Tennis/Football/Running shoes.
      for (const n of NICHE_SHOE) if (t.includes(n) && !sportNamed(n)) return -Infinity;
      // Een lamp, een beeldje of een rozenkrans hoort nergens onder "Kleding".
      // Vinted noemt die tak in het Engels "Clothing" en in het Nederlands
      // "Kleding"; beide vormen komen in het kruimelpad voor.
      if (isNietKleding && /\bclothing\b|\bkleding\b/.test(t)) return -Infinity;
      let s = 0;
      // Raakt dit blad überhaupt iets van wat we zoeken?
      let geraakt = false;
      // De naam van de categorie zelf weegt zwaarder dan het pad ernaartoe.
      // Anders telde een woord dubbel — één keer als bladnaam en één keer in het
      // kruimelpad — en won "Activewear > Tops & t-shirts" van het gewone
      // "Tops & t-shirts > T-shirts" voor een doodgewoon T-shirt.
      const [blad, pad] = t.includes(" | ") ? t.split(" | ") : [t, ""];
      for (const h of hints) {
        if (blad.includes(h)) { s += 3; geraakt = true; }
        else if (pad.includes(h)) { s += 2; geraakt = true; }
      }
      // Sportkleding zit bij Vinted in een eigen tak ("Activewear"). Hoort het
      // artikel daar niet, dan mag het daar ook niet belanden — en andersom.
      const sportTak = /\bactivewear\b/.test(t);
      const wilSport = hints.includes("activewear");
      if (wilSport && !sportTak) s -= 3;
      if (!wilSport && sportTak) s -= 6;
      // Vinted splitst veel categorieën verder uit naar een eigenschap:
      // "Ripped jeans", "Puffer jackets", "Checked shirts". Bij gelijke score won
      // zo'n blad het van de gewone categorie (kortste tekst), en dan stond een
      // doodgewone spijkerbroek te koop als kapotte spijkerbroek. Zo'n bijvoeglijk
      // blad mag alleen winnen als het artikel dat woord zélf noemt.
      const KWALIFICATIES = /\b(ripped|skinny|bootcut|flared|straight|mom|dad|boyfriend|cargo|puffer|parka|trench|bomber|windbreaker|raincoat|down|fur|faux|leather|denim|checked|striped|print|plain|graphic|floral|sleeveless|cropped|oversized|knitted|quilted|hooded)\b/g;
      for (const woord of (blad.match(KWALIFICATIES) || [])) {
        if (!itemText.includes(woord) && !hints.some((h) => h.includes(woord))) s -= 4;
      }
      // Het neutrale verzamelblad ("Other jeans") is bij twijfel juist goed:
      // het is de categorie zonder aanname over model of stof.
      if (/^other\b/.test(blad)) s += 1;
      // Explicitly favour the plain footwear buckets for ordinary shoes.
      if (/\b(sneakers|trainers)\b/.test(t)) s += 2;
      const isMenRow = /\bmen\b/.test(t) && !/women/.test(t);
      const isWomenRow = /\bwomen\b/.test(t);
      if (wantMen) { if (isMenRow) s += 3; if (isWomenRow) s -= 5; }
      if (wantWomen) { if (isWomenRow) s += 3; if (isMenRow) s -= 5; }
      if (wantKids) {
        // Vinted in het Nederlands zegt Kinderen/Meisjes/Jongens en Heren/Dames.
        const isKidsRow = /\b(kids|girls|boys|baby|babies|kinderen|meisjes|jongens)\b/.test(t);
        const isVolwassen = isMenRow || isWomenRow || /\b(heren|dames)\b/.test(t);
        if (isVolwassen && !isKidsRow) return -Infinity;
        if (isKidsRow) s += 3;
        // Jongen of meisje hoort te kloppen, ook hier. Zonder deze regel won bij een
        // gelijke stand de kortste tekst: Boys van Girls, en "Baby shoes" van alles.
        const rijTak = /\b(girls|meisjes)\b/.test(t) ? "Girls clothing" : /\b(boys|jongens)\b/.test(t) ? "Boys clothing" : null;
        if (rijTak && typeof kindTak === "function") {
          const tak = kindTak(cat, item);
          if (tak && tak !== rijTak) return -Infinity;
          if (rijTak === (tak || kindTakGok(item))) s += 2;
        }
        if (cat === "kinderen schoenen" && /^baby shoes/.test(blad)
            && !/\bbaby/.test(itemText) && !(parseInt(String(item.size || "").replace(/^\s*eu\s*/i, ""), 10) <= 19)) s -= 6;
      }
      if (hints.length === 0 && /shoe|clothing|jacket|dress|jeans/.test(t)) { s += 1; geraakt = true; }
      // EEN BONUSPUNT MAG NOOIT DE KEUZE MAKEN.
      //
      // Alles hierboven ("Other …" is +1, sneakers is +2, de juiste sekse is +3)
      // is bedoeld om te kiezen TUSSEN bladen die al ergens op sloegen. Maar
      // `best()` neemt elk blad met een score boven nul, dus zo'n bonuspunt was
      // in zijn eentje genoeg. Bij een artikel waar geen enkele hint op past —
      // een vintage lamp, een beeldje, een rozenkrans — won daardoor het eerste
      // blad dat toevallig "Other …" heette of het woord "sneakers" droeg. Dat
      // is precies hoe brocante bij de kinderkleding belandde.
      //
      // Raakt een blad geen enkele hint, dan is het geen kandidaat. Liever geen
      // categorie (de verkoper kiest zelf) dan de verkeerde.
      if (!geraakt) return 0;
      return s;
    };

    const realClick = realClickEl;

    const commit = async (c) => {
      // Vinted's custom radio reacts to a full pointer sequence on the row/label,
      // not to a bare .click() of the hidden input. Try row, label, then radio.
      const label = c.radio?.id ? document.querySelector(`label[for="${c.radio.id}"]`) : null;
      realClick(c.row);
      await sleep(150);
      if (c.radio && !c.radio.checked && label) { realClick(label); await sleep(150); }
      if (c.radio && !c.radio.checked) { c.radio.click(); await sleep(150); }
      await sleep(400);
      // Some flows need a leaf "Select"/confirm step.
      // ALLEEN BINNEN DE KIEZER (15-10-2026, live op een Nederlandse Vinted).
      // Dit zocht over de hele pagina, ook naar "opslaan|save". Op een Nederlandse
      // Vinted heet de conceptknop onderaan het formulier precies "Opslaan": elke
      // gezochte categorie bewaarde het artikel als concept en Vinted sprong naar
      // het profiel, midden in het plaatsen. De kiezer zelf heeft geen bevestigknop.
      const kiezer = c.row?.closest?.('[data-testid="catalog-select-dropdown-content"]');
      const confirm = kiezer && [...kiezer.querySelectorAll('button, [role="option"]')]
        .find((b) => b.offsetParent !== null && /^(select|kies|done|klaar)$/i.test(b.textContent.trim()));
      if (confirm) { confirm.click(); await sleep(300); }
    };

    const best = (choices) => {
      const scored = choices.map((c) => ({ c, s: score(c) })).filter((x) => x.s > 0)
        // Tiebreak on the SHORTER row text: the leaf ("Men › Jeans") beats a broad
        // parent, and avoids picking an over-long noisy row on an equal score.
        .sort((a, b) => (b.s - a.s) || (a.c.text.length - b.c.text.length));
      if (!scored.length) return null;
      // Ambiguity guard: only bail when the tie is a GENUINE gender clash — a
      // men-row tied with a women-row while the item has no gender. For everything
      // else (games, electronics, unisex, or a tie between same-gender leaves) the
      // tiebreak above is trustworthy, so we commit rather than skip the category.
      if (scored.length > 1 && scored[0].s === scored[1].s && !wantMen && !wantWomen && !wantKids) {
        const a = scored[0].c.text, b = scored[1].c.text;
        const genderClash =
          (/\bmen\b/.test(a) && !/women/.test(a) && /\bwomen\b/.test(b)) ||
          (/\bwomen\b/.test(a) && /\bmen\b/.test(b) && !/women/.test(b));
        if (genderClash) {
          console.warn("[Omnivaleur] Vinted category ambiguous (men vs women, no gender on item):",
            a, "vs", b, "— set item.gender to disambiguate.");
          return null;
        }
      }
      return scored[0].c;
    };

    // 1) Try the suggestions Vinted already shows — poll, they render async.
    let initial = [];
    const t1 = Date.now() + 8000; // image-recognition suggestions can take several seconds
    while (Date.now() < t1) {
      initial = collectChoices();
      if (initial.length) break;
      await sleep(250);
    }
    console.log("[Omnivaleur] Vinted category — gender:", gender || "(none)", "hints:", hints,
      "| found", initial.length, "options:", initial.map((c) => c.text.slice(0, 50)));
    let choice = best(initial);

    // 2) Otherwise type each hint in turn to filter the catalogue until one
    //    surfaces a usable option (the captured-category hint is tried too).
    if (!choice && hints.length) {
      for (const h of hints) {
        // In Vinted's zoekvak in de taal van de pagina ("Meisjeskleding").
        typeSearch((typeof catLokaalVoor === "function" && catLokaalVoor(h)) || h);
        const deadline = Date.now() + 3500;
        while (Date.now() < deadline && !choice) {
          await sleep(250);
          choice = best(collectChoices());
        }
        if (choice) break;
      }
    }

    if (choice) {
      await commit(choice);
      // De gekozen regel hoeft geen eindpunt te zijn. Staat de kiezer nog open
      // met een volgende laag, dan klikken we door tot Vinted de categorie echt
      // vastlegt — anders weigert het formulier met "Kies een subcategorie".
      await kiesRestSubcategorie(item);
      const gelukt = verifyCategory(hints, wantWomen);
      rubriekVanOns = rubriekVast(inp);
      if (rubriekVanOns) rubriekRoute = "zoeken";
      spoor(`Vinted-categorie via zoeken: "${choice.text.slice(0, 80)}" → ${rubriekVanOns ? `"${(inp.value || "").trim()}"` : "niet vastgelegd"}`);
      return gelukt;
    }
    spoor("Vinted-categorie: zoeken vond geen passende regel");
    return false;
  }

  // Een zoekresultaat of voorstel in de verkeerde afdeling is nooit goed.
  // `tekst` is "blad | Hoofdtak > ... " in het Engels, of de losse regel.
  function buitenDeTakVinted(tekst, cat, gender) {
    const pad = tekst.includes(" | ") ? tekst.split(" | ")[1] : "";
    const tak = (pad.split(/[>›]/)[0] || "").trim();
    if (!tak) return false;
    const kind = /^(kinderen|jongens|meisjes|tieners|baby|peuter)/.test(cat);
    if (tak === "sports" && !/sport|fiets|ski|voetbal|wielren|hardloop|yoga|gym|training/.test(cat)) return true;
    if (!kind && /^(heren|dames|unisex)\b/.test(cat)) {
      if (tak === "kids") return true;
      if (/^heren\b/.test(cat) && tak === "women") return true;
      if (/^dames\b/.test(cat) && tak === "men") return true;
    }
    return false;
  }

  // RUBRIEK NOG LEEG? DAN OPNIEUW, MET EEN DICHTE KIEZER (30-11-2026, 96e30080).
  //
  // Een categoriepoging die niets vastlegt (categorieboom te laat binnen, Vinted
  // te traag, kiezer halverwege blijven hangen) liet het formulier zonder rubriek,
  // dus zonder prijs en kenmerken, en Vinted weigerde met "Kies een subcategorie".
  // Bij Toon (dejuistetoon) gebeurde dat 29-11 bij 5 van 6 plaatsingen in drie
  // minuten (plaids, tapijten, kussens), terwijl dezelfde rubriek eerder wel lukte:
  // een tijdskwestie, geen vast pad. Eén poging was dus de zwakke plek. Nu: staat
  // er na de eerste poging nog niets, sluit dan de kiezer, wacht even en probeer het
  // hele pad nog twee keer (laadCatalogus haalt de boom dan opnieuw op als die
  // ontbrak). Is de rubriek er al, dan gebeurt er niets.
  function rubriekGekozenVinted() {
    return !!(qs(':is(input,button)[data-testid="catalog-select-dropdown-input"]')?.value || "").trim();
  }
  async function sluitKiezerVinted() {
    if (!catCellen().length) return;
    document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true, cancelable: true }));
    await sleep(400);
    if (!catCellen().length) return;
    const titel = qs('input[data-testid="title--input"]');
    if (titel) { realClickEl(titel); await sleep(500); }
  }
  async function herkansRubriekVinted(item) {
    const cat = (item.category || "").toLowerCase().trim();
    if (Object.prototype.hasOwnProperty.call(V_PAD, cat) && V_PAD[cat] === null) return false;
    const klaar = () => rubriekVanOns || (rubriekGekozenVinted() && !moetZelfKiezenVinted(item));
    for (let poging = 1; poging <= 2 && !klaar(); poging++) {
      spoor(`Vinted-categorie: nog niets gekozen, herkansing ${poging} van 2`);
      await sluitKiezerVinted();
      await sleep(2000);
      await step(`category (herkansing ${poging})`, () => fillCategoryVinted(item));
    }
    return rubriekGekozenVinted();
  }

  // Confirm the committed category text actually reflects our item; warn if not.
  function verifyCategory(hints, wantWomen) {
    const display = (qs(':is(input,button)[data-testid="catalog-select-dropdown-input"]')?.value
      || document.querySelector('[data-testid="catalog-select-dropdown"]')?.textContent
      || "").toLowerCase();
    if (!display) return false;
    // In een andere taal toont het veld "Jacks": ook de Engelse paden van
    // regels met die naam meewegen (zie "VINTED IN ELKE TAAL").
    let tekst = display;
    if (typeof _catLok !== "undefined" && _catLok && _catEn) {
      for (const id of Object.keys(_catLok)) {
        if (_kaalCat(_catLok[id][0]) === _kaalCat(display)) tekst += " " + _catPad(_catEn, id).join(" > ").toLowerCase();
      }
    }
    const hintOk = hints.length === 0 || hints.some((h) => tekst.includes(h));
    if (!hintOk) console.warn("[Omnivaleur] Vinted category may not match item:", display, "expected one of", hints);
    return hintOk;
  }

  // Like fillAttributeVinted but skips opening the trigger (panel already open).
  // ---- COLOUR: robust, verified multi-select (Vinted allows up to 2). ----
  // The old path silently failed when the colour didn't commit, leaving "Fill in
  // colour to continue". This version: normalises the value (string/array,
  // comma/slash/&/"en"-separated, Dutch→English), opens the panel, ticks each
  // colour's checkbox with fallbacks (input → label → row), scrolls options into
  // view like the material picker, and VERIFIES at least one colour is checked —
  // retrying the whole open+pick cycle before giving up.
  // EEN VERBOGEN KLEURNAAM STAAT NIET IN DE KAART (29-09-2026, Vagif).
  // "zilveren", "gele", "gouden": 51 van zijn 86 sieraden dragen "zilveren", en
  // geen Vinted-tegel heet zo, dus het verplichte kleurveld bleef leeg.
  // shared.js (CL.dutchColor) kent die vormen al voor Marktplaats en 2dehands en
  // wordt vóór dit script in de pagina geladen; hier werd hij niet gebruikt.
  // Onbekend blijft onbekend: dan geeft dit niets terug en nooit een gok.
  function kaartKleur(w) {
    const laag = String(w || "").trim().toLowerCase();
    if (!laag) return "";
    if (COLOUR_MAP[laag]) return COLOUR_MAP[laag];
    const nl = typeof CL !== "undefined" && CL && CL.dutchColor
      ? String(CL.dutchColor(laag) || "").toLowerCase() : "";
    return (nl && COLOUR_MAP[nl]) || "";
  }

  function parseColours(item) {
    let raw = item.color ?? item.colour ?? item.colours ?? item.colors ?? "";
    // Vangnet: staat er geen kleur bij het item, haal hem dan uit de titel
    // ("Black MyProtein Shorts"). Zonder dit sloeg de kleurstap meteen over en
    // bleef "Fill in colour to continue" staan.
    if (!String(raw).trim()) {
      const words = String(item.title || "").toLowerCase().split(/[^a-z]+/).filter(Boolean);
      const hit = words.map(kaartKleur).find(Boolean);
      if (hit) raw = hit;
    }
    const list = Array.isArray(raw) ? raw : String(raw).split(/[,/;&]|\s+en\s+|\s+and\s+/i);
    const out = [];
    for (const s of list) {
      const v = String(s).trim();
      if (!v) continue;
      const mapped = kaartKleur(v) || v;
      if (!out.some((o) => o.toLowerCase() === mapped.toLowerCase())) out.push(mapped);
      if (out.length === 2) break; // Vinted caps at 2 colours
    }
    return out;
  }

  // ---- Dropdown opener, verified against the live Vinted form ----
  // Two things were breaking every size/colour attempt:
  //  1. clicking a trigger that is scrolled out of view does nothing at all, and
  //  2. the panels no longer render `web_ui__Cell` rows with checkboxes.
  // So: always scroll the trigger into view first, then poll until the panel's
  // own options actually exist, retrying the click a few times.
  //
  // Let op de tijd: de hele opdracht heeft een paar minuten, en dit is een lus
  // in een lus. Te ruim wachten hier betekende dat het formulier wel netjes
  // gevuld werd maar de tijd op was vóór het plaatsen — het zoekertje bleef dan
  // ingevuld en ongeplaatst staan. Vandaar korte, harde grenzen.
  async function openDropdownVinted(trigger, isOpen, tries = 2) {
    if (!trigger) return false;
    for (let attempt = 0; attempt < tries; attempt++) {
      if (isOpen()) return true;
      trigger.scrollIntoView({ block: "center" });
      humanClickEl(trigger);
      if (await waitUntil(isOpen, 2500)) return true;
      // Het veld zelf reageert niet altijd: bij sommige velden zit de
      // klikafhandeling op de rij eromheen of op het pijltje ernaast. Pas
      // proberen als de directe klik niets deed, zodat we niets kapotmaken bij
      // velden waar hij wél werkt.
      for (const alt of [
        trigger.parentElement,
        trigger.closest('[class*="web_ui__Cell__cell"]'),
        trigger.parentElement?.querySelector('svg, [class*="chevron"], [class*="Chevron"], button'),
      ]) {
        if (!alt || alt === trigger) continue;
        humanClickEl(alt);
        if (await waitUntil(isOpen, 1200)) return true;
      }
    }
    return isOpen();
  }

  // ---- COLOUR ----
  // The colour picker is a grid of swatches: every option is a
  // [data-testid^="filter-grid-option-"] wrapper holding a [data-testid^="color_code_"]
  // bubble plus the colour's name as text. The chosen colour(s) land in the
  // trigger input's value ("Black"), which is what we verify against.
  // (COLOUR_TRIGGER_SEL en OTHER_TRIGGER_SEL staan bovenaan dit bestand — zie de
  // toelichting daar over declaraties die te laat bestaan.)

  // Waar de kleuropties kunnen staan: eerst de eigen paneelcontainer, anders de
  // dichtstbijzijnde voorouders van het kleurveld zelf (Vinted klapt het paneel
  // soms als accordeon ín het veld open, buiten die container om).
  function colourScopes() {
    const out = [];
    const content = document.querySelector('[data-testid="color-select-dropdown-content"]');
    if (content) out.push(content);
    const trigger = document.querySelector(COLOUR_TRIGGER_SEL);
    let n = trigger ? trigger.parentElement : null;
    for (let i = 0; n && i < 6; i++, n = n.parentElement) {
      if (n.querySelector(OTHER_TRIGGER_SEL)) break; // vanaf hier te ruim
      out.push(n);
    }
    return out;
  }

  // Vinted tekent de kleurkiezer in twee vormen: een raster met kleurbolletjes
  // ([data-testid^="filter-grid-option-"]) én — sinds kort, per categorie — een
  // lijst met web_ui__Cell-rijen en aanvinkvakjes. De oude code kende alleen het
  // raster, zag dus nul opties, concludeerde "paneel ging niet open" en liet de
  // kleur elke keer leeg. Nu herkennen we beide vormen.
  function colourOptionEls() {
    for (const scope of colourScopes()) {
      const grid = [...scope.querySelectorAll('[data-testid^="filter-grid-option-"]')]
        .filter((el) => el.querySelector('[data-testid^="color_code_"]'));
      if (grid.length) return grid;
      const cells = [...scope.querySelectorAll('[class*="web_ui__Cell__cell"]')]
        .filter((el) => el.querySelector('[class*="web_ui__Cell__title"]'));
      if (cells.length) return cells;
    }
    // Laatste vangnet: kleurbolletjes waar dan ook — die horen altijd bij kleur.
    return [...document.querySelectorAll('[data-testid^="filter-grid-option-"]')]
      .filter((el) => el.querySelector('[data-testid^="color_code_"]'));
  }

  // DE LIJSTVORM HEEFT GEEN KLEURCODE, ALLEEN DE NEDERLANDSE NAAM (08-10-2026).
  // Wij zoeken op Vinteds code ("Silver"), de tegel heet op vinted.nl "Zilver".
  // In de rastervorm draagt elke tegel zijn code (color_code_SILVER); in de
  // lijstvorm met aanvinkvakjes ontbreekt die, en dan vond de zoeker geen enkele
  // kleur: Zilver, Zwart, Grijs, allemaal "(niets)". Janneke, kinderlaarzen in
  // Zilver: "colour (Silver — none of the colour tiles responded to a click)".
  // Zonder code leiden we hem daarom af uit de Nederlandse naam (Vinteds eigen
  // 29 tegels, zie backend/services/kleur.py KLEUREN).
  function colourOptionLabel(el) {
    const NL_CODE = {
      "zwart": "black", "grijs": "grey", "wit": "white", "crème": "cream", "creme": "cream",
      "beige": "body", "pasteloranje": "apricot", "oranje": "orange", "koraal": "coral",
      "rood": "red", "wijnrood": "burgundy", "roze": "pink", "lichtroze": "rose",
      "paars": "purple", "lila": "lilac", "lichtblauw": "light blue", "blauw": "blue",
      "marineblauw": "navy", "turquoise": "turquoise", "mintgroen": "mint", "groen": "green",
      "donkergroen": "dark green", "khaki": "khaki", "bruin": "brown", "mosterdgeel": "mustard",
      "geel": "yellow", "zilver": "silver", "goud": "gold", "meerkleurig": "various",
      "transparant": "clear",
      // Engelse lijstvorm: de tegel VARIOUS heet daar "Multi" (gemeten 27-10-2026).
      "multi": "various",
    };
    const code = el.querySelector('[data-testid^="color_code_"]')?.dataset.testid || "";
    const title = el.querySelector('[class*="web_ui__Cell__title"]');
    const text = ((title ? title.textContent : el.textContent) || "").trim().toLowerCase();
    return {
      text,
      code: code.replace("color_code_", "").replace(/-/g, " ").toLowerCase() || NL_CODE[text] || "",
    };
  }

  // Heeft een optie zijn eigen vinkje aangezet? Bij de lijstvorm blijft de
  // trigger-waarde soms leeg tot het paneel dichtgaat; het vinkje is dan het
  // enige bewijs dat de klik is aangekomen.
  function colourOptionChecked(el) {
    if (!el) return false;
    const box = el.querySelector('input[type="checkbox"], input[type="radio"]');
    if (box && box.checked) return true;
    if (el.getAttribute?.("aria-checked") === "true") return true;
    if (el.getAttribute?.("aria-selected") === "true") return true;
    return !!el.querySelector('[aria-checked="true"], [aria-selected="true"]');
  }

  // Eén klik, en dan STOPPEN zodra er iets gebeurt.
  //
  // Dit was de eigenlijke oorzaak dat de kleur leeg bleef. De oude versie klikte
  // net zo lang door tot het kleurveld een waarde toonde — maar bij een
  // kleurtegel vult Vinted dat veld pas als het paneel dichtgaat. De eerste klik
  // vinkte de kleur dus gewoon aan, wij zagen "nog leeg", klikten nóg een keer,
  // en zetten hem daarmee weer uít. Even vaak aan als uit = leeg.
  //
  // Daarom kijken we nu of de tegel zélf reageert: verandert er iets in die tegel
  // (vinkje, aria-status, een klasse, een vinkicoon), dan is de klik aangekomen
  // en houden we onmiddellijk op met klikken.
  async function clickColourOption(opt, isSet) {
    const targets = [
      opt.querySelector('input[type="checkbox"], input[type="radio"]'),
      opt,
      opt.querySelector('[data-testid^="color_code_"]'),
      opt.querySelector('[class*="color-select-item"]')
        || opt.querySelector('[class*="web_ui__Cell__title"]')
        || opt.firstElementChild,
    ].filter((el, i, arr) => el && arr.indexOf(el) === i);

    for (const t of targets) {
      const voor = opt.outerHTML;
      const gereageerd = () =>
        !opt.isConnected || opt.outerHTML !== voor || colourOptionChecked(opt) || isSet();
      if (t.tagName === "INPUT") t.click(); else humanClickEl(t);
      // De tegel is van uiterlijk of status veranderd → de klik is aangekomen.
      if (await waitUntil(gereageerd, 1500)) return true;
    }
    return isSet();
  }

  // Elk element dat op DIT moment een aanklikbare keuze-optie is, ongeacht welk
  // paneel erbij hoort. Alleen bruikbaar in combinatie met een momentopname van
  // vóór het openklikken — zie fillColourVinted.
  function anyOptionEls() {
    return [
      ...document.querySelectorAll('[data-testid^="filter-grid-option-"]'),
      ...document.querySelectorAll('[class*="web_ui__Cell__cell"]'),
    ];
  }

  function findColourOption(want, optionEls) {
    const w = want.toLowerCase().trim();
    const opts = (optionEls || colourOptionEls()).map((el) => ({ el, ...colourOptionLabel(el) }));
    if (!opts.length) return null;
    const base = w.replace(/^(licht|donker|light|dark)\s*/i, "").trim();
    return (
      opts.find((o) => o.text === w || o.code === w) ||
      opts.find((o) => o.text.startsWith(w) || o.code.startsWith(w)) ||
      opts.find((o) => o.text.includes(w) || o.code.includes(w)) ||
      (base && base !== w
        ? opts.find((o) => o.text === base || o.code === base) ||
          opts.find((o) => o.text.includes(base) || o.code.includes(base))
        : null) ||
      // WOORD VOOR WOORD (21-09-2026). "Olympic White", "Dark Blue" en "Satin
      // Outfield Blue" hebben geen tegel die zo heet, maar bevatten er wel
      // eentje. De oude versie zocht alleen op de hele tekst en gaf op.
      woordTreffer(w, opts) ||
      null
    )?.el || null;
  }

  // Eerst een echte kleurnaam in de tekst, dan pas een afwerking die een
  // bekende kleur heeft (sunburst, ambertone). Losse woorden korter dan drie
  // letters slaan we over: die raken te veel tegels tegelijk.
  function woordTreffer(want, opts) {
    const woorden = want.split(/[^a-z]+/i).filter((x) => x.length >= 3);
    for (const woord of woorden) {
      const hit = opts.find((o) => o.text === woord || o.code === woord);
      if (hit) return hit;
    }
    for (const woord of woorden) {
      const vertaald = (AFWERKING_MAP[woord] || "").toLowerCase();
      if (!vertaald) continue;
      const hit = opts.find((o) => o.text === vertaald || o.code === vertaald)
        || opts.find((o) => o.text.includes(vertaald) || o.code.includes(vertaald));
      if (hit) return hit;
    }
    return null;
  }

  async function fillColourVinted(item) {
    const colours = parseColours(item);
    if (!colours.length) {
      kleurDiagnose = "no colour on this item and nothing usable in the title";
      clog("Vinted kleur: " + kleurDiagnose);
      return false;
    }
    clog("Vinted kleur: gezocht wordt " + colours.join(" + "));

    await waitUntil(() => {
      const el = qs(COLOUR_TRIGGER_SEL);
      return el && el.offsetParent;
    }, 3000);
    const trigger = (() => {
      const el = qs(COLOUR_TRIGGER_SEL);
      return el && el.offsetParent ? el : null;
    })();
    if (!trigger) {
      kleurDiagnose = "the colour field was not on the page";
      clog("Vinted kleur: " + kleurDiagnose);
      return false;
    }

    // Waar Vinted de kleurlijst neerzet verschilt per categorie én per versie:
    // soms in een eigen container, soms als accordeon in het veld, soms — zoals
    // bij materiaal — in een zwevend paneel dat helemaal onderaan de pagina
    // hangt. Elke selector die we vooraf verzinnen is dus een gok, en juist die
    // gok liet de kleur telkens leeg.
    //
    // Daarom kijken we niet meer WAAR de opties staan, maar WELKE erbij komen:
    // we leggen vast wat er vóór de klik al aan keuzerijen op de pagina staat en
    // beschouwen alles wat daarna verschijnt als het kleurpaneel. Dat werkt bij
    // elke vorm en kan nooit een rij uit een ander (al open) paneel raken.
    let voorafBekend = null; // null = er is nog geen momentopname gemaakt
    const nieuweOpties = () =>
      voorafBekend ? anyOptionEls().filter((el) => !voorafBekend.has(el)) : [];
    const kleurOpties = () => {
      const nieuw = nieuweOpties();
      // Staan er kleurbolletjes tussen, dan zijn díé het kleurpaneel — de rest is
      // een ander paneel dat toevallig opnieuw getekend werd.
      const metBolletje = nieuw.filter((el) => el.querySelector('[data-testid^="color_code_"]'));
      if (metBolletje.length) return metBolletje;
      if (nieuw.length) return nieuw;
      // Vangnet alleen binnen de eigen container van het kleurveld. Ruimer zoeken
      // mag hier niet: dan tellen rijen van andere kenmerken mee.
      const eigen = document.querySelector('[data-testid="color-select-dropdown-content"]');
      return eigen ? colourOptionEls() : [];
    };
    const isOpen = () => kleurOpties().length > 0;

    // Het kleurVELD toont de gekozen kleur — dit is het enige oordeel dat telt
    // zolang er geen kleurpaneel open staat.
    const alGezet = () => !!(trigger.value || "").trim();
    // Tijdens het kiezen telt daarnaast een vinkje in een net verschenen
    // kleurrij. Let op: alléén in rijen die ná onze momentopname verschenen —
    // anders zag hij het al aangevinkte rondje van "Staat" (Very good) aan voor
    // een gekozen kleur en meldde de stap "gelukt" zonder ook maar iets te doen.
    const isSet = () => alGezet() || kleurOpties().some(colourOptionChecked);

    // VINTED VULT DE KLEUR ZELF IN (platformcontrole 23-12-2026). Direct na de
    // rubriek zet Vinted een kleur die het uit de foto raadt. Hier stond "veld
    // niet leeg = al goed", dus een roze jas ging als Blauw online en de stap
    // meldde ok. Een gevuld veld telt daarom niet meer als bewijs: we openen de
    // lijst, halen Vinteds gok weg en zetten de kleur van de verkoper.
    const sleutel = (el) => { const l = colourOptionLabel(el); return l.code || l.text; };
    const isGekozen = (colour) => {
      const el = findColourOption(colour, kleurOpties());
      return !!el && colourOptionChecked(el);
    };

    for (let attempt = 0; attempt < 2; attempt++) {
      // The brand/size panel that ran just before us can still be open. While it
      // is, our first click merely dismisses it and never reaches the colour
      // trigger — which is exactly how colour kept ending up empty while every
      // other field was filled. Dismiss it ourselves first, every attempt.
      const outside = qs('input[data-testid="title--input"]');
      if (outside) { realClickEl(outside); await sleep(400); }
      // Momentopname NA het sluiten van andere panelen: alles wat hierna
      // verschijnt hoort bij de kleur.
      voorafBekend = new Set(anyOptionEls());
      if (!(await openDropdownVinted(trigger, isOpen))) {
        kleurDiagnose = "the colour field would not open (attempt " + (attempt + 1) + ")";
        clog("Vinted kleur: " + kleurDiagnose);
        continue;
      }
      const zichtbaar = kleurOpties().map((e) => colourOptionLabel(e).text).filter(Boolean);
      clog(`Vinted kleur: paneel open, ${zichtbaar.length} opties, bv. ${zichtbaar.slice(0, 8).join(" / ")}`);

      const gewenst = new Set(colours.map((c) => findColourOption(c, kleurOpties()))
        .filter(Boolean).map(sleutel));
      const vreemd = () => kleurOpties().filter((el) => colourOptionChecked(el) && !gewenst.has(sleutel(el)));
      const vooraf = alGezet() || vreemd().length > 0;
      if (vooraf && !gewenst.size) {
        // Onze kleur bestaat hier niet: Vinteds gok is dan beter dan een leeg veld.
        clog("Vinted kleur: eigen kleur staat niet in de lijst, Vinted hield " + trigger.value);
        if (outside) { realClickEl(outside); await sleep(400); }
        return alGezet();
      }
      // Elke kleur telt mee voor het maximum van twee, dus eerst weghalen.
      for (let n = 0; n < 4 && vreemd().length; n++) {
        const el = vreemd()[0];
        const welke = sleutel(el);
        clog("Vinted kleur: door Vinted zelf ingevuld en weggehaald: " + welke);
        el.scrollIntoView({ block: "center" });
        await sleep(250);
        const vak = el.querySelector('input[type="checkbox"], input[type="radio"]');
        if (vak) vak.click(); else humanClickEl(el);
        await waitUntil(() => !vreemd().some((e) => sleutel(e) === welke), 1500);
      }

      let geklikt = false;
      let nietInLijst = "";
      for (const colour of colours) {
        // Staat hij al aan, dan zou een klik hem juist weer uitzetten.
        if (isGekozen(colour)) { geklikt = true; continue; }
        const opts = kleurOpties();
        const opt = findColourOption(colour, opts);
        if (!opt) {
          nietInLijst = kleurDiagnose = `"${colour}" was not in Vinted's list of ${opts.length} colours `
            + `(${opts.map((e) => colourOptionLabel(e).text).filter(Boolean).slice(0, 15).join(", ")})`;
          clog("Vinted kleur: " + kleurDiagnose);
          continue;
        }
        opt.scrollIntoView({ block: "center" });
        await sleep(250);
        // Was het veld al gevuld, dan zegt "niet leeg" niets over onze klik.
        if (await clickColourOption(opt, vooraf ? () => isGekozen(colour) : isSet)) geklikt = true;
      }
      if (vooraf && (vreemd().length || !colours.some(isGekozen))) {
        kleurDiagnose = "Vinted kept its own colour (" + trigger.value + ")";
        clog("Vinted kleur: " + kleurDiagnose);
        if (outside) { realClickEl(outside); await sleep(400); }
        continue;
      }

      // Het kleurveld toont zijn waarde bij sommige vormen pas als het paneel
      // dicht is. Sluiten en dán pas oordelen — anders concluderen we onterecht
      // dat het misging en gaan we opnieuw klikken (wat de kleur weer uitzet).
      if (outside) {
        realClickEl(outside);
        await waitUntil(() => alGezet() || !isOpen(), 2000);
      }
      if ((trigger.value || "").trim()) {
        clog("Vinted kleur: gezet op " + trigger.value);
        return true;
      }
      if (geklikt && isSet()) {
        clog("Vinted kleur: aangevinkt (veld toont de waarde nog niet)");
        return true;
      }
      // Een kleur die niet in de lijst stond is een ándere fout dan een tegel die
      // niet reageert; die preciezere melding overschreven we hier vroeger, dus
      // was uit de fouttekst niet af te lezen welke van de twee het was.
      kleurDiagnose = geklikt
        ? "the colour was clicked but Vinted did not take it"
        : nietInLijst || "none of the colour tiles responded to a click";
      clog("Vinted kleur: " + kleurDiagnose + " — nog een poging");
      await sleep(400);
    }

    // Alles op deze route mislukt: probeer nog de generieke kenmerk-invuller,
    // die de lijstvorm langs een andere weg aanklikt. Beter één extra poging dan
    // een zoekertje dat blijft hangen op "Fill in colour to continue".
    if (alGezet()) {
      clog("Vinted kleur: niet gelukt, het veld houdt " + trigger.value);
      return false;
    }
    clog("Vinted kleur: laatste poging via de generieke invuller");
    await fillAttributeVinted(["colour"], colours[0]);
    await sleep(500);
    const outsideEl = qs('input[data-testid="title--input"]');
    if (outsideEl) { realClickEl(outsideEl); await sleep(700); }
    if ((trigger.value || "").trim()) {
      clog("Vinted kleur: alsnog gezet op " + trigger.value);
      return true;
    }
    return false;
  }

  async function fillMaterialFromOpenPanel(value) {
    if (!value) return false;
    const translated = MATERIAL_MAP[value.toLowerCase().trim()] || value;
    const w = translated.toLowerCase().trim();

    // Poll up to 2s for the panel list items to appear.
    let titleEls = [];
    for (let i = 0; i < 20; i++) {
      // Query ALL title elements — no offsetParent filter (items may be scrolled out of view).
      titleEls = [...document.querySelectorAll('[class*="web_ui__Cell__title"]')];
      if (titleEls.length > 0) break;
      await sleep(100);
    }
    if (!titleEls.length) { console.warn("[Omnivaleur] material panel: no items found"); return false; }

    // Exact match first, then partial.
    let best = titleEls.find(e => e.textContent.trim().toLowerCase() === w);
    if (!best) best = titleEls.find(e => e.textContent.trim().toLowerCase().includes(w));
    if (!best) best = titleEls.find(e => w.includes(e.textContent.trim().toLowerCase()) && e.textContent.trim().length > 2);
    if (!best) { console.warn("[Omnivaleur] Vinted material not found:", value, "→", translated); return false; }

    // Scroll the item into view within the dropdown container, then realClick it.
    best.scrollIntoView({ block: "nearest" });
    await sleep(200);
    const cell = best.closest('[class*="web_ui__Cell__cell"]') || best.parentElement || best;
    realClickEl(cell);
    await sleep(500);
    console.log("[Omnivaleur] material selected:", translated);
    return true;
  }

  // ---- Generic attribute filler (condition/size/brand/colour/material).
  // Trigger inputs (readonly c-input__value) open panels when clicked.
  // - Condition/colour/material: options in web_ui__Cell__title elements.
  // - Size: options in filter-grid__option elements (grid layout).
  // - Brand: trigger is a TOGGLE — only click if search panel is currently closed.
  //   Brand search input is always inside the same container; type to filter, then pick. ----
  async function fillAttributeVinted(fieldKeys, value) {
    if (!value) return false;

    const ATTR_FIELD_MAP = {
      condition: "category-condition-single-list-input",
      status:    "category-condition-single-list-input",
      size:      "category-size-single-grid-input",
      brand:     "brand-select-dropdown-input",
      colour:    "color-select-dropdown-input",
      color:     "color-select-dropdown-input",
      colours:   "color-select-dropdown-input",
      colors:    "color-select-dropdown-input",
      material:  "category-material-multi-list-input",
    };

    const keys = fieldKeys.map(k => k.toLowerCase());
    const isBrand = keys.includes("brand");
    const isSize  = keys.includes("size");

    // Wacht tot het veld getekend is — op de verandering, niet op de klok.
    const zoekTrigger = () => {
      for (const key of keys) {
        const testId = ATTR_FIELD_MAP[key];
        if (!testId) continue;
        const el = document.querySelector(`:is(input,button)[data-testid="${testId}"]`);
        if (el && el.offsetParent) return el;
      }
      // Size renders as a grid for some categories and as a plain dropdown/list
      // for others ("Select a size" with a chevron). Hard-coding the grid testid
      // meant the whole size step silently gave up on those categories — and a
      // failed size step used to leave a panel open that then broke colour too.
      if (isSize) {
        return [...document.querySelectorAll(':is(input,button)[data-testid^="category-size"][data-testid$="-input"]')]
          .find(el => el.offsetParent) || null;
      }
      return null;
    };
    await waitUntil(() => !!zoekTrigger(), 3000);
    const triggerEl = zoekTrigger();
    if (!triggerEl) {
      console.warn("[Omnivaleur] Vinted attr not found:", fieldKeys);
      return false;
    }

    if (isBrand) {
      // Brand panel is a toggle: only click trigger if search input is NOT visible.
      const zoekveld = () => {
        const el = document.querySelector('input[data-testid="brand-search--input"]');
        return el && el.offsetParent ? el : null;
      };
      if (!zoekveld()) {
        realClickEl(triggerEl);
        await waitUntil(() => !!zoekveld(), 2500);
      }
      const brandSearch = zoekveld();
      if (brandSearch) {
        // Alleen een input-gebeurtenis (11-11-2026): fillInput stuurt ook change en
        // blur mee, en sinds Vinted de merklijst bij blur sluit (terug naar de
        // pakketgrootte) vond de stap bij meisjeskleding geen enkele merkoptie.
        const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value").set;
        brandSearch.dispatchEvent(new Event("focus", { bubbles: true }));
        setter.call(brandSearch, value);
        brandSearch.dispatchEvent(new Event("input", { bubbles: true }));
        await waitUntil(
          () => [...document.querySelectorAll('[class*="web_ui__Cell__title"]')]
            .some((e) => e.textContent.toLowerCase().includes(value.toLowerCase())),
          9000); // 11-11-2026: de merklijst komt bij meisjeskleding pas na ~3,5 s; 2,5 s gaf "option not found"
      }
    } else if (!isSize) {
      // All other fields: click trigger to open panel. Scroll it into view
      // first — a click on an off-screen trigger does nothing on Vinted.
      triggerEl.scrollIntoView({ block: "center" });
      realClickEl(triggerEl);
      await waitUntil(
        () => [...document.querySelectorAll('[class*="web_ui__Cell__title"]')].some((e) => e.offsetParent),
        2500);
    }

    const lv = value.toLowerCase();

    if (isSize) {
      // Verified against the live form: size options are
      // [data-testid="size-group-<n>-grid-option-<id>"] inside
      // [data-testid="category-size-single-grid-content"]. The old
      // `filter-grid__option` class no longer exists, which is why every size
      // attempt silently failed. Scope to the size panel so we can never click
      // a package-size or colour tile by accident.
      const sizeOptEls = () => {
        const scope = (document.querySelector('[data-testid="category-size-single-grid-content"]')
        || document.querySelector('[data-testid="category-size-single-grid_chips-content"]'));
        return scope
          ? [...scope.querySelectorAll('[data-testid*="-grid-option-"]')]
          : [...document.querySelectorAll('[data-testid^="size-group-"][data-testid*="-grid-option-"]')];
      };
      if (!(await openDropdownVinted(triggerEl, () => sizeOptEls().length > 0))) {
        console.warn("[Omnivaleur] Vinted size panel didn't open");
        return false;
      }
      const opts = sizeOptEls();
      // Everything this size could reasonably be called on Vinted: as given,
      // without an "EU " prefix, the word form ("large" → "L"), and the waist
      // form ("44" → "W44") that trousers/shorts use.
      const SIZE_WORDS = {
        "extra small": "xs", "x-small": "xs", "xsmall": "xs",
        "small": "s", "medium": "m", "large": "l",
        "extra large": "xl", "x-large": "xl", "xlarge": "xl",
        "extra extra large": "xxl", "one size": "one size", "onesize": "one size",
      };
      const norm = lv.replace(/^eu\s*/i, "").replace(/\s+/g, " ").trim();
      const wants = new Set([lv, norm]);
      // Onze eigen maat kan zelf al samengesteld zijn ("s / 36 / 8", uit een
      // combi-maat bij import). Zonder dit uit elkaar te trekken bleef alleen
      // de hele string in `wants` staan, die nooit gelijk is aan een los
      // Vinted-label als "s" of "36" — elke combi-maat faalde daardoor altijd.
      if (norm.includes("/")) {
        for (const deel of norm.split("/").map(d => d.trim()).filter(Boolean)) {
          wants.add(deel);
          if (SIZE_WORDS[deel]) wants.add(SIZE_WORDS[deel]);
          if (/^\d+$/.test(deel)) wants.add("w" + deel);
        }
      }
      if (SIZE_WORDS[norm]) wants.add(SIZE_WORDS[norm]);
      for (const [word, abbr] of Object.entries(SIZE_WORDS)) if (abbr === norm) wants.add(word);
      if (/^\d+$/.test(norm)) { wants.add("w" + norm); wants.add(norm + " "); }
      if (/^w\d+$/.test(norm)) wants.add(norm.slice(1));

      const label = (e) => (e.textContent || "").trim().toLowerCase();
      let match = opts.find(e => wants.has(label(e)));
      if (!match) {
        // Combined labels ("M / 38 / 10") — compare each part.
        match = opts.find(e => label(e).split("/").map(x => x.trim()).some(x => wants.has(x)));
      }
      if (!match) {
        // Kinderschoenen (23-10-2026, 31d28378 en 45f9caba): Vinted toont de
        // maat sinds die avond als "EU 25" en "EU 25,5" (veld grid_chips) in
        // plaats van "25". Onze "25" vond daardoor geen enkele tegel, 14 keer
        // "Vul je maat in". Vergelijk dus ook zonder "EU" en met punt of komma.
        const kaal = (e) => label(e).replace(/^eu\s*/, "");
        match = opts.find(e => wants.has(kaal(e)) || wants.has(kaal(e).replace(",", ".")));
      }
      if (!match && /^\d{2}$/.test(norm)) {
        // Kindersokken: Vinted biedt daar alleen bereiken aan ("EU 34 - 36").
        match = opts.find(e => {
          const m = /^(?:eu\s*)?(\d{2})\s*[-–]\s*(\d{2})$/.exec(label(e));
          return m && +m[1] <= +norm && +norm <= +m[2];
        });
      }
      if (!match && /^\d+$/.test(norm)) {
        // Shirt collar sizes read "18 in | 44 cm" — the number IS our size, just
        // dressed up. Prefer this over the letter fallback below: it is the exact
        // size, not an approximation.
        const cm = new RegExp("(^|[^\\d])" + norm + "\\s*cm\\b");
        match = opts.find(e => cm.test(label(e)));
        if (match) console.log("[Omnivaleur] Vinted size", value, "→", label(match));
      }
      if (!match && /^\d+$/.test(norm)) {
        // Numbered sizes that this category simply doesn't offer. Men's tops on
        // Vinted only list letters (XS…8XL), so a shirt labelled 44 had no
        // option to click at all. Translate collar/suit sizes to their letter
        // equivalent — but only as a last resort, after every literal match
        // failed, so a category that DOES have numbers keeps using them.
        const NUM_TO_LETTER = {
          36: "xs", 37: "s", 38: "s", 39: "m", 40: "m", 41: "l", 42: "l",
          43: "xl", 44: "xl", 45: "xxl", 46: "xxl",
          48: "s", 50: "m", 52: "l", 54: "xl", 56: "xxl", 58: "xxxl",
        };
        const letter = NUM_TO_LETTER[parseInt(norm, 10)];
        if (letter) {
          match = opts.find(e => label(e) === letter);
          if (match) console.log("[Omnivaleur] Vinted size", value, "→", letter, "(category has letter sizes only)");
        }
      }
      if (!match) {
        console.warn("[Omnivaleur] Vinted size option not found:", value,
                     "| wanted:", [...wants], "| available:", opts.map(label).slice(0, 25));
        // Leave nothing open behind us: a size panel that stays up covers the
        // colour field, and then the colour click lands on the panel instead.
        const outside = qs('input[data-testid="title--input"]');
        if (outside) { realClickEl(outside); await sleep(400); }
        return false;
      }
      match.scrollIntoView({ block: "center" });
      await sleep(150);
      realClickEl(match);
      await sleep(600);
      const ok = !!(triggerEl.value || "").trim();
      if (!ok) console.warn("[Omnivaleur] Vinted size click didn't stick:", value);
      return ok;
    }

    // Condition / colour / material / brand: options in web_ui__Cell__title.
    // Scope to the currently-open panel via closest ancestor with a "content" or "overlay" class,
    // or fall back to all visible titles.
    const allTitles = [...document.querySelectorAll('[class*="web_ui__Cell__title"]')]
      .filter(e => e.offsetParent);

    // Fuzzy scorer: exact → startsWith → includes → word-overlap
    const fuzzyScore = (text, want) => {
      const t = text.toLowerCase().trim();
      const w = want.toLowerCase().trim();
      if (t === w) return 4;
      if (t.startsWith(w) || w.startsWith(t)) return 3;
      if (t.includes(w) || w.includes(t)) return 2;
      // Word-overlap score
      const tw = new Set(t.split(/\s+/));
      const ww = w.split(/\s+/);
      const hits = ww.filter(word => tw.has(word) || [...tw].some(tt => tt.includes(word))).length;
      return hits > 0 ? hits / ww.length : 0;
    };

    let best = null, bestScore = 0;

    // DE STAAT IN ELKE TAAL (15-10-2026, Janneke).
    //
    // CONDITION_MAP levert de ENGELSE naam ("New without tags"). Op een Vinted
    // in het Nederlands heten de opties "Nieuw zonder prijskaartje", "Heel goed",
    // "Goed"; in het Duits "Neu, mit Etikett", "Sehr gut", "Gut". De woord-
    // vergelijking hieronder vond dan niets, de stap meldde toch "ok", en Vinted
    // weigerde het plaatsen met "Vul je staat in om verder te gaan". Hier eerst
    // precies op naam in vijf talen; staat er geen bekende naam, dan op plaats:
    // Vinted toont de vijf staten altijd in dezelfde volgorde.
    const isStaat = keys.includes("condition") || keys.includes("status");
    if (isStaat) {
      const STATEN = [
        ["new with tags", "nieuw met prijskaartje", "nieuw met label", "neu mit etikett", "neu, mit etikett",
         "neuf avec etiquette", "nuevo con etiquetas"],
        ["new without tags", "nieuw zonder prijskaartje", "nieuw zonder label", "neu ohne etikett",
         "neu, ohne etikett", "neuf sans etiquette", "nuevo sin etiquetas"],
        ["very good", "heel goed", "zeer goed", "sehr gut", "tres bon etat", "muy bueno"],
        ["good", "goed", "gut", "bon etat", "bueno"],
        ["satisfactory", "redelijk", "zufriedenstellend", "satisfaisant", "satisfactorio"],
      ];
      const kaal = (t) => String(t || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "")
        .replace(/\s+/g, " ").trim();
      const plek = STATEN.findIndex((namen) => namen.includes(kaal(value)));
      if (plek >= 0) {
        best = allTitles.find((e) => STATEN[plek].includes(kaal(e.textContent))) || null;
        if (!best) {
          const opStaat = allTitles.filter((e) => STATEN.some((n) => n.includes(kaal(e.textContent))));
          const rij = opStaat.length === 5 ? opStaat : (allTitles.length === 5 ? allTitles : null);
          if (rij) best = rij[plek];
        }
        if (best) bestScore = 4;
      }
    }

    if (!best) for (const el of allTitles) {
      const s = fuzzyScore(el.textContent, value);
      if (s > bestScore) { best = el; bestScore = s; }
    }

    if (!best || bestScore === 0) {
      console.warn("[Omnivaleur] Vinted attr option not found:", fieldKeys, value);
      document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true }));
      return false;
    }

    console.log(`[Omnivaleur] Vinted attr "${fieldKeys}" matched "${best.textContent.trim()}" (score ${bestScore}) for value "${value}"`);
    const cell = best.closest('[class*="web_ui__Cell__cell"]') || best;

    // Colour uses checkboxes (multi-select), condition/material use radios (single-select).
    // Clicking the outer div does NOT trigger React's checkbox/radio handler — click the input directly.
    const inputInCell = cell.querySelector('input[type="checkbox"], input[type="radio"]');
    if (inputInCell) {
      inputInCell.click();
    } else {
      realClickEl(cell);
    }
    await sleep(400);
    // Bij de staat nagaan of hij er echt in staat: het veld toont na de keuze de
    // naam. Een "ok" zonder ingevulde staat liet Vinted pas bij het plaatsen
    // weigeren, en dan was de herstelronde de enige kans.
    if (isStaat) {
      await waitUntil(() => !!(triggerEl.value || "").trim(), 1500);
      if (!(triggerEl.value || "").trim()) {
        console.warn("[Omnivaleur] Vinted staat niet blijven staan:", value, "| gekozen:", best.textContent.trim());
        return false;
      }
    }
    // Do NOT send Escape here — Escape reverts colour checkboxes. The value is already
    // committed to React state the moment the checkbox/radio is clicked. Inline accordion
    // panels can stay open; the next step opening its own panel causes no interference
    // because each field's fuzzy search is value-specific enough to avoid cross-panel hits.
    return true;
  }

  // Ask the background for THIS tab's own job (keyed by tab id), so two tabs can
  // never read each other's data. Retry briefly: the tab can finish loading
  // before the background has stored the job.
  function getJob() {
    return new Promise((resolve) => {
      let tries = 0;
      const ask = () => {
        chrome.runtime.sendMessage({ type: "GET_JOB" }, (resp) => {
          if (chrome.runtime.lastError) { /* background not ready yet */ }
          if (resp && resp.job) return resolve(resp.job);
          if (++tries < 20) return setTimeout(ask, 150);
          resolve(null);
        });
      };
      ask();
    });
  }
  function send(type, result, errorMsg) {
    chrome.runtime.sendMessage({ type, platform: PLATFORM, jobId, serverUrl, result, error: errorMsg });
  }
})();
