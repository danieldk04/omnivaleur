"""Onderwerpkeuze en terugverwijzing van de dagelijkse blog (25-09-2026)."""
from unittest.mock import patch

from backend.content import keyword_planner as kp
from backend.content import research


def test_synoniemen_zijn_hetzelfde_onderwerp():
    # Deze drie gingen in augustus/september 2026 alle drie live.
    assert kp._is_duplicate_intent("second-hand-book-reselling-automation", ["used-book-reselling-automation"])
    assert kp._is_duplicate_intent("vintage-books-reselling-automation", ["used-book-reselling-automation"])
    assert kp._is_duplicate_intent("antique-furniture-reselling-automation", ["used-furniture-reselling-automation"])
    assert kp._is_duplicate_intent("omnivaleur-vs-vendoo-which-crosslisting-tool-is-better", ["omnivaleur-vs-vendoo"])
    assert not kp._is_duplicate_intent("how-to-sell-faster-on-vinted", ["vinted-to-ebay-crosslisting-2026"])


def test_mix_is_gevarieerd_en_hooguit_een_niche():
    alleen_niches = [{"pillar": "B"}] * 12
    mix = kp.plan_mix(alleen_niches)
    assert mix.count("niche") == 0
    assert {"howto", "money_rules", "strategy", "competitor"} <= set(mix)
    assert kp.plan_mix([{"pillar": "A"}] * 12).count("niche") == 1


def test_model_mag_de_mix_niet_oprekken():
    antwoord = '[' + ','.join(
        f'{{"format": "niche", "keyword": "niche nummer {i}", "nl_keyword": "niche {i}"}}' for i in range(5)
    ) + ',{"format": "howto", "keyword": "how to sell faster on vinted", "nl_keyword": "sneller verkopen op vinted"}]'
    with patch("backend.services.taalmodel.vraag", return_value=antwoord), \
         patch.object(kp, "meets_volume_threshold", return_value=True), \
         patch.object(research, "competitor_blog_topics", return_value=[]), \
         patch.object(kp, "_zoekdata", return_value={"pages": [], "queries": []}):
        items = kp.suggest_keywords([], [], [{"pillar": "A"}] * 12)
    soorten = [i["format"] for i in items]
    assert soorten.count("niche") == 1
    assert "howto" in soorten
    assert all(i["pillar"] == "B" for i in items)
    assert any(i.get("nl_slug") == "sneller-verkopen-op-vinted" for i in items)


def test_nooit_twee_dezelfde_soorten_na_elkaar():
    items = [{"format": f} for f in ["howto", "howto", "strategy", "competitor"]]
    uit = [i["format"] for i in kp._afwisselen(items)]
    assert all(a != b for a, b in zip(uit, uit[1:]))


def test_eigen_site_en_winkels_tellen_niet_als_concurrent():
    html = "".join(
        f'<a class="result__a" href="{u}">x</a>' for u in [
            "https://omnivaleur.com/reseller-tools/x", "https://www.amazon.com/boek",
            "https://crosslist.com/blog/a", "https://vendoo.co/b", "https://nifty.ai/c", "https://d.nl/d"])

    class Antwoord:
        def __init__(self, text):
            self.text = text
        def raise_for_status(self):
            pass

    with patch.object(research.httpx, "get", return_value=Antwoord(html)):
        urls = research._ddg_search("x", "nl", max_results=3)
    assert urls == ["https://crosslist.com/blog/a", "https://vendoo.co/b", "https://nifty.ai/c"]

    # HTML-versie leeg (zoals vanaf GitHub op 25-09-2026): dan de lite-versie.
    lite = '<a class="result-link" href="https://crosslist.com/blog/a">x</a>'
    with patch.object(research.httpx, "get", return_value=Antwoord("<html></html>")), \
         patch.object(research.httpx, "post", return_value=Antwoord(lite)):
        assert research._ddg_search("x", "nl") == ["https://crosslist.com/blog/a"]


def test_terugverwijzing_kiest_verwante_pagina_en_is_herhaalbaar():
    from backend.content.pipeline import link_back
    rijen = [
        {"id": 1, "slug": "used-furniture-reselling-automation", "pillar": "B", "language": "en",
         "primary_keyword": "used furniture reselling automation", "title": "Used furniture", "body_html": "<p>a</p>"},
        {"id": 2, "slug": "sneaker-reselling-automation", "pillar": "B", "language": "en",
         "primary_keyword": "sneaker reselling automation", "title": "Sneakers", "body_html": "<p>b</p>"},
    ]
    doel = "/reseller-tools/office-furniture-reselling-automation"
    eerste = link_back(None, language="en", url_path=doel, title="Office furniture",
                       keyword="office furniture reselling", dry_run=True, rijen=rijen)
    assert eerste == ["used-furniture-reselling-automation"]
    assert rijen[0]["body_html"].endswith(f'<a href="{doel}">Office furniture</a></p>')
    assert link_back(None, language="en", url_path=doel, title="Office furniture",
                     keyword="office furniture reselling", dry_run=True, rijen=rijen) == []


def test_samengevoegde_blog_verwijst_permanent_door():
    from fastapi.testclient import TestClient
    from backend.main import app
    klant = TestClient(app)
    for pad, doel in [("/reseller-tools/used-book-reselling-automation", "/reseller-tools/book-reselling-automation"),
                      ("/nl/reseller-tools/used-book-reselling-automation", "/nl/reseller-tools/book-reselling-automation")]:
        r = klant.get(pad, follow_redirects=False)
        assert r.status_code == 301 and r.headers["location"] == doel


def test_links_wijzen_naar_de_taal_van_de_pagina():
    from backend.content.linking import herschrijf_taallinks
    index = {
        "/vs/omnivaleur-vs-oneshop": {"lang": "en", "tegenhanger": "/nl/vergelijking/omnivaleur-vs-oneshop"},
        "/nl/vergelijking/omnivaleur-vs-oneshop": {"lang": "nl", "tegenhanger": "/vs/omnivaleur-vs-oneshop"},
        "/nl/crosslisten/marktplaats-naar-vinted": {"lang": "nl", "tegenhanger": "/crosslisting/marktplaats-to-vinted"},
        "/crosslisting/marktplaats-to-vinted": {"lang": "en", "tegenhanger": "/nl/crosslisten/marktplaats-naar-vinted"},
        "/reseller-tools/alleen-engels": {"lang": "en", "tegenhanger": None},
    }
    # Het geval uit de schermafbeelding van 25-09-2026: Engelse tekst, Nederlandse link.
    en = '<p>review the <a href="/nl/vergelijking/omnivaleur-vs-oneshop">Omnivaleur vs OneShop</a> analysis <img src="x.webp"></p>'
    uit, omgezet, weg = herschrijf_taallinks(en, "en", index)
    assert 'href="/vs/omnivaleur-vs-oneshop"' in uit and (omgezet, weg) == (1, 0) and '<img src="x.webp">' in uit
    # Nederlandse tekst met een verzonnen Engels pad en een link zonder NL-versie.
    nl = ('<p><a href="/crosslisting/marktplaats-naar-vinted">hier</a> en '
          '<a href="https://omnivaleur.com/reseller-tools/alleen-engels">daar</a></p>')
    uit, omgezet, weg = herschrijf_taallinks(nl, "nl", index)
    assert uit == '<p><a href="/nl/crosslisten/marktplaats-naar-vinted">hier</a> en daar</p>'
    # Goede links blijven byte voor byte gelijk.
    goed = '<a class="x" href="/vs/omnivaleur-vs-oneshop">ok</a>'
    assert herschrijf_taallinks(goed, "en", index)[0] == goed
    # Linktekst die de titel van de andere taal is, wordt de titel van het doel.
    index["/vs/omnivaleur-vs-oneshop"]["titel"] = "Omnivaleur vs OneShop: Honest Comparison"
    index["/nl/vergelijking/omnivaleur-vs-oneshop"]["titel"] = "Omnivaleur vs OneShop: Eerlijke vergelijking 2026"
    fout = '<a href="/vs/omnivaleur-vs-oneshop">Omnivaleur vs OneShop: Eerlijke vergelijking 2026</a>'
    assert herschrijf_taallinks(fout, "en", index)[0] == '<a href="/vs/omnivaleur-vs-oneshop">Omnivaleur vs OneShop: Honest Comparison</a>'


def test_minst_gebruikte_screenshot_gaat_voor():
    from backend.content import dashboard_images as di
    gebruik = {s["src"]: 50 for s in di.SHOTS}
    gebruik["/assets/dashboard/bulk-import.webp"] = 1
    gekozen = di.relevant_shots("bulk import inventory listing", "Bulk listing guide", "x", "", gebruik)
    assert gekozen[0]["src"] == "/assets/dashboard/bulk-import.webp"
    assert "/assets/dashboard/dashboard-overview.webp" not in [s["src"] for s in gekozen]


def test_infokaarten_verzinnen_geen_cijfers_en_passen_taal_aan():
    from backend.content import visuals
    body = "<p>Label kost €6,95 en je hebt 14 dagen. DAC7 geldt vanaf €2.000 omzet.</p>"
    data = {
        "cijfers": [{"waarde": "€6,95", "label": "bpost-label"}, {"waarde": "14 dagen", "label": "om te versturen"},
                    {"waarde": "€9,99", "label": "verzonnen"}, {"waarde": "€2.000", "label": "DAC7-grens"}],
        "checklist": {"titel": "Voor je verstuurt:", "punten": ["Weeg de doos voor je het label koopt"] * 4},
        "voorbeeld": {"artikel": "Omega Seamaster", "categorie": "watch", "prijs": 1250,
                      "kanalen": {"Vinted": "live", "eBay": "sold", "Wallapop": "live"}},
    }
    kaarten = visuals.build_cards("Pakket versturen via 2dehands", body, "nl", data)
    alles = "".join(kaarten)
    assert "€9,99" not in alles and "€2.000" not in alles and "€6,95" in alles
    assert "€1.250" in alles and "Wallapop" not in alles and "Verkocht" in alles
    assert "Voor je verstuurt</div>" in alles
    en = "".join(visuals.build_cards("Ship a parcel", body, "en", data))
    assert "€1,250" in en
    assert not visuals._staat_in_tekst("0", "we have 0 templates")
    assert not visuals._staat_in_tekst("14 dag", "je hebt 14 dagen")


def test_dubbelen_van_december_2026_worden_herkend():
    # Beide paren gingen live (Flyp 13-11 en 03-12, eBay-bundels 19-11 en 02-12).
    assert kp._is_duplicate_intent("omnivaleur-vs-flyp-which-crosslisting-tool-is-better-for-resellers",
                                   ["omnivaleur-vs-flyp-crosslisting"])
    assert kp._is_duplicate_intent("how-to-bundle-items-on-ebay-for-resellers",
                                   ["how-to-create-a-bundle-on-ebay-for-resellers"])
    assert not kp._is_duplicate_intent("how-to-create-bundles-on-vinted",
                                       ["how-to-create-a-bundle-on-ebay-for-resellers"])


def test_een_vergelijking_per_concurrent():
    assert kp._concurrent_al_behandeld("best-flyp-alternative", ["omnivaleur-vs-flyp-crosslisting"])
    assert not kp._concurrent_al_behandeld("omnivaleur-vs-vendoo", ["omnivaleur-vs-flyp-crosslisting"])


def test_planner_krijgt_analytics_en_tools():
    data = {"pages": [], "queries": [],
            "ga4_pages": [{"page": "/tools/fee-calculator", "sessions": 40, "engagement": 0.6, "signups": 2}]}
    prompt = kp._build_prompt([], ["howto"], [], data)
    assert "/tools/fee-calculator: 40 sessions, 2 sign-ups" in prompt
    assert "OUR FREE TOOLS" in prompt and "/tools/dac7-checker" in prompt


def test_toollinks_in_de_taal_van_het_artikel():
    from backend.content.linking import herschrijf_toollinks, link_een_tool
    en = '<p>Use the <a href="https://omnivaleur.com/tools/fee-calculator">fee calculator</a>.</p>'
    assert 'href="/nl/tools/kostenrekenaar"' in herschrijf_toollinks(en, "nl")
    assert 'href="/tools/fee-calculator"' in herschrijf_toollinks(en, "en")
    assert 'href="/nl/tools"' in herschrijf_toollinks('<a href="/tools/bestaat-niet">x</a>', "nl")
    # Zonder toollink krijgt de eerste passende term er één, en maar één.
    uit = link_een_tool("<p>Over DAC7 en de margeregeling.</p>", "nl")
    assert uit.count("/nl/tools/") == 1 and 'href="/nl/tools/dac7-check"' in uit
    assert link_een_tool(uit, "nl") == uit


def test_dubbele_blogs_sturen_door():
    from backend.api.content import SAMENGEVOEGD
    assert SAMENGEVOEGD["C"]["omnivaleur-vs-flyp-which-crosslisting-tool-is-better-for-resellers"] == "omnivaleur-vs-flyp-crosslisting"
    assert SAMENGEVOEGD["B"]["how-to-bundle-items-on-ebay-for-resellers"] == "how-to-create-a-bundle-on-ebay-for-resellers"


def test_concurrentieonderzoek_via_google_eerst():
    class Antwoord:
        def raise_for_status(self):
            pass
        def json(self):
            return {"organic": [{"link": "https://omnivaleur.com/x"}, {"link": "https://www.amazon.nl/y"},
                                {"link": "https://a.nl/1"}, {"link": "https://b.nl/2"}]}

    with patch.object(research, "_serper_sleutel", return_value="k"), \
         patch.object(research.httpx, "post", return_value=Antwoord()) as post, \
         patch.object(research, "_ddg_search") as ddg:
        urls, bron = research._zoek_top("x", "nl", 3)
    assert (urls, bron) == (["https://a.nl/1", "https://b.nl/2"], "google")
    assert post.call_args.kwargs["json"]["gl"] == "nl"
    ddg.assert_not_called()


def test_zonder_serper_sleutel_duckduckgo():
    with patch.object(research, "_serper_sleutel", return_value=""), \
         patch.object(research, "_ddg_search", return_value=["https://c.nl"]):
        assert research._zoek_top("x", "nl", 3) == (["https://c.nl"], "duckduckgo")
