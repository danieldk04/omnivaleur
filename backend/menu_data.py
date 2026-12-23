"""De uitklapmenu's in de kopregel (frontend/templates/_nav.html): Functies, Marktplaatsen, Gratis tools en Blog.

Functies, marktplaatsen en tools komen uit dezelfde lijsten als de pagina's zelf, dus een nieuwe functie of
tool staat vanzelf in het menu (wel een icoon toevoegen bij ICONEN, tests/test_menu.py bewaakt dat).
"""
from functools import lru_cache

from backend.functies_data import FUNCTIES, GROEPEN, KANAAL_LOGO, KANAAL_NAAM, KANALEN, functie_pad
from backend.gidsen_data import GIDSEN, gids_pad
from backend.kanalen_data import KANAAL_KORT, kanaal_pad
from backend.tools_data import GROEP_NAAM, TOOLS, tool_pad
from backend.tools_data import GROEPEN as TOOLGROEPEN

# Lijnicoontjes op een vlak van 24 bij 24, per functie.
ICONEN = {
    "crosslisten": '<circle cx="5" cy="12" r="2.5"/><circle cx="19" cy="5" r="2.5"/><circle cx="19" cy="19" r="2.5"/><path d="M7.3 10.9 16.7 6M7.3 13.1 16.7 18"/>',
    "importeren": '<path d="M12 3v12m-5-5 5 5 5-5M4 17v3h16v-3"/>',
    "vertalen": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 2.6 4 5.6 4 9s-1 6.400-4 9c-3-2.600-4-5.600-4-9s1-6.400 4-9"/>',
    "rubrieken": '<path d="M4 4h7v7H4zM13 13h7v7h-7zM13 4h7v7h-7zM4 13h7v7H4z"/>',
    "plaatsklaar": '<path d="M9 4h6v3H9zM15 5.500h4V21H5V5.500h4M8.500 14l2.500 2.500 4.500-5"/>',
    "verkocht": '<circle cx="12" cy="12" r="9"/><path d="m8 12.500 2.800 2.800L16.500 9.500"/>',
    "herplaatsen": '<path d="M20 11a8 8 0 0 0-14.500-3.500L4 9m0-5v5h5M4 13a8 8 0 0 0 14.500 3.500L20 15m0 5v-5h-5"/>',
    "voorraad": '<path d="M12 3 4 7v10l8 4 8-4V7zM4 7l8 4 8-4M12 11v10"/>',
    "webshop": '<path d="M4 9.500 5.500 4h13L20 9.500M5 11v9h14v-9M4 9.500a2.700 2.700 0 0 0 5.300 0 2.700 2.700 0 0 0 5.400 0 2.700 2.700 0 0 0 5.300 0M10 20v-5h4v5"/>',
    "bulk": '<path d="M12 3 3 8l9 5 9-5zM3 12.500l9 5 9-5M3 17l9 5 9-5"/>',
    "berichten": '<path d="M4 5h16v11H11l-5 4v-4H4zM8 9h8M8 12h5"/>',
    "prijzen": '<path d="M4 4h8l8 8-8 8-8-8z"/><circle cx="8.500" cy="8.500" r="1.300"/>',
    "winst": '<path d="M4 20V4M4 20h16M8 16v-4M12.500 16V8M17 16v-6"/>',
    "afprijzen": '<path d="m4 6 6 6 3.500-3.500L20 16m0-5v5h-5"/>',
}

BLOG = {
    "en": [("/reseller-tools/marktplaats-fees-explained", "What selling on Marktplaats costs", "marktplaats-fees-explained"),
           ("/reseller-tools/how-to-photograph-clothes-for-vinted", "Photographing clothes for Vinted", "how-to-photograph-clothes-for-vinted"),
           ("/reseller-tools/how-to-price-second-hand-items", "Pricing second-hand items", "how-to-price-second-hand-items"),
           ("/crosslisting/vinted-to-marktplaats-crosslisting", "From Vinted to Marktplaats", "vinted-to-marktplaats-crosslisting")],
    "nl": [("/nl/reseller-tools/marktplaats-kosten-overzicht", "Wat verkopen op Marktplaats kost", "marktplaats-kosten-overzicht-nl"),
           ("/nl/reseller-tools/kleding-fotograferen-voor-vinted", "Kleding fotograferen voor Vinted", "kleding-fotograferen-voor-vinted-nl"),
           ("/nl/reseller-tools/tweedehands-artikelen-prijzen-strategie", "Je artikelen goed prijzen", "tweedehands-artikelen-prijzen-strategie-nl"),
           ("/nl/crosslisten/vinted-naar-marktplaats-crosslisting", "Van Vinted naar Marktplaats", "vinted-naar-marktplaats-crosslisting-nl")],
}


@lru_cache(maxsize=2)
def menu(nl: bool) -> list[dict]:
    taal, i, voor = ("nl", 1, "/nl") if nl else ("en", 0, "")
    k = lambda en, nlt: nlt if nl else en  # noqa: E731
    return [
        {"id": "functies", "pad": "/nl/functies" if nl else "/features", "label": k("Features", "Functies"), "alles": k("All features", "Alle functies"),
         "groepen": [{"naam": g[i + 1], "items": [{"pad": functie_pad(f, taal), "naam": f[taal]["naam"], "icoon": ICONEN[f["key"]]}
                                                  for f in FUNCTIES if f["groep"] == g[0]]} for g in GROEPEN],
         "kaart": {"kleur": "on-field", "kop": k("What works where?", "Wat werkt waar?"), "tekst": k("One table with every feature per marketplace, including what does not work.", "Eén tabel met elke functie per marktplaats, ook wat niet kan."),
                   "knop": k("See the table", "Bekijk de tabel"), "pad": ("/nl/functies" if nl else "/features") + "#mx-kop",
                   "logos": [KANAAL_LOGO[x] for x in KANALEN if x not in ("marktplaats", "2dehands")]}},
        {"id": "marktplaatsen", "pad": voor + "/marketplaces", "label": k("Marketplaces", "Marktplaatsen"), "alles": k("All marketplaces", "Alle marktplaatsen"),
         "logos": [{"pad": kanaal_pad(x, taal), "naam": KANAAL_NAAM[x], "logo": KANAAL_LOGO[x], "waar": KANAAL_KORT[x][1][i], "beta": x == "facebook"} for x in KANALEN],
         "kaart": {"kleur": "on-mint", "kop": k("Which one is next?", "Welke komt erbij?"), "tekst": k("Etsy, Kleinanzeigen, Depop? One click, no account needed.", "Etsy, Kleinanzeigen, Depop? Eén klik, zonder account."),
                   "knop": k("Cast your vote", "Breng je stem uit"), "pad": voor + "/marketplaces#vote",
                   "pillen": ["Etsy", "Kleinanzeigen", "Depop", "Vestiaire"]}},
        {"id": "tools", "pad": voor + "/tools", "label": k("Free tools", "Gratis tools"), "alles": k("All free tools", "Alle gratis tools"),
         "groepen": [{"naam": GROEP_NAAM[taal][g], "items": [{"pad": tool_pad(t, taal), "naam": t[taal]["naam"], "teken": t["icon"]} for t in TOOLS if t["groep"] == g]}
                     for g in TOOLGROEPEN],
         "kaart": {"kleur": "on-ink", "kop": k("What is left over?", "Wat houd je over?"), "tekst": k("Work out your price and profit before you list. Free, no login.", "Reken je prijs en winst uit voordat je plaatst. Gratis, zonder inlog."),
                   "knop": k("Open the calculator", "Open de rekenmachine"), "pad": tool_pad(next(t for t in TOOLS if t["key"] == "kostenrekenaar"), taal),
                   # Rekenvoorbeeld: 45 - 15 - 5 = 25.
                   "som": [(k("Sold for", "Verkocht voor"), "€ 45"), (k("Bought for", "Ingekocht voor"), "- € 15"), (k("Shipping", "Verzending"), "- € 5"), (k("Left over", "Over"), "€ 25")]}},
        {"id": "blog", "pad": voor + "/blog", "label": "Blog", "alles": k("All articles", "Alle artikelen"),
         "gidsen": [{"pad": gids_pad(g, taal), "naam": g[taal]["naam"]} for g in GIDSEN],
         "artikelen": [{"pad": p, "naam": n, "beeld": f"/assets/site/menu/{b}.webp"} for p, n, b in BLOG[taal]],
         "kaart": {"kleur": "on-field", "kop": k("Learn to sell more", "Leer meer verkopen"), "tekst": k("Guides on Vinted, Marktplaats, 2dehands and eBay, written for resellers.", "Gidsen over Vinted, Marktplaats, 2dehands en eBay, voor verkopers."),
                   "knop": k("Read all articles", "Lees alle artikelen"), "pad": voor + "/blog"}},
    ]
