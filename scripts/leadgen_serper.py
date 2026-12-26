"""Serper-ronde als script (29-11-2026): webshops met tweedehands/vintage-aanbod erbij.

Rondes 2 en 3 (20-10 en 19-11) waren handwerk. Dit is hetzelfde, vastgelegd:
zoektermen -> domeinen -> site lezen -> e-mail op het eigen domein -> filter op
shopsysteem en tweedehands-signaal -> schrappen van meubels, camera's, fietsen,
kringloop, goededoelen -> bij `extra_leads` in Supabase (met reservekopie).

    python3 scripts/leadgen_serper.py --ronde 4 --max 60          # droog: toont alleen
    python3 scripts/leadgen_serper.py --ronde 4 --max 60 --schrijf

Gebruikt NOOIT `leadgen_mail.py overzetten`. Schrijft alleen `extra_leads`.
Kost 1 Serper-zoekopdracht per term (saldo ~1.700 na ronde 2).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO))

import httpx  # noqa: E402

TERMEN = [
    "vintage sieraden webshop kopen", "tweedehands sieraden online winkel",
    "retro kleding webshop vintage", "vintage kleding online shop nederland",
    "tweedehands designer tassen webshop", "vintage horloges webshop",
    "antiek en brocante webshop", "brocante woonaccessoires webshop",
    "vintage speelgoed webshop", "retro vinyl en verzamelobjecten webshop",
    "second hand fashion webshop belgie", "vintage kleding online winkel belgie",
    "tweedehands boeken webshop", "vintage porselein servies webshop",
    "tweedehands kinderkleding webshop", "pre-loved fashion webshop nederland",
    "vintage schoenen tweedehands webshop", "retro gamekonsoles tweedehands webshop",
    "antieke sieraden webshop", "vintage lampen en decoratie webshop",
    "tweedehands luxe tassen online", "vintage sportkleding webshop",
    "verzamelkaarten en retro games webshop", "vintage munten en postzegels webshop",
    "tweedehands modelauto's webshop", "vintage jurken webshop",
    "vintage meubels webshop", "tweedehands fietsen onderdelen webshop",
    "vintage camera's analoog webshop", "tweedehands muziekinstrumenten webshop",
    "vintage posters en prenten webshop", "retro keukenspullen webshop",
    "tweedehands dameskleding webshop", "tweedehands herenkleding webshop",
    "vintage militaria en workwear webshop", "tweedehands lego en speelgoed webshop",
    "vintage tassen en accessoires webshop", "tweedehands elektronica refurbished webshop",
    "antieke klokken en horloges webshop", "vintage glaswerk en kristal webshop",
    # 03-12-2026: nieuwe niches, de vorige termen leverden alleen al afgewezen domeinen op
    "tweedehands vinyl platen webshop", "vintage strips en stripboeken tweedehands webshop",
    "tweedehands antiquariaat boeken online", "vintage textiel en quilts webshop",
    "tweedehands babyspullen webshop", "vintage brillen en zonnebrillen webshop",
    "tweedehands paardensport artikelen webshop", "tweedehands outdoor kleding webshop",
    "vintage designklassiekers webshop", "tweedehands skikleding webshop",
    "vintage hoeden en petten webshop", "retro tuinmeubels en tuinspullen webshop",
    "tweedehands bruidsjurken webshop", "vintage handtassen belgie webshop",
    "tweedehands merkkleding kinderen online", "vintage keramiek west germany webshop",
    "tweedehands hifi audio webshop", "vintage boeken en tijdschriften webshop",
    "pre-loved sneakers webshop", "tweedehands gereedschap vintage webshop",
    # 04-12-2026: nieuwe niches, de termen van 03-12 waren uitgeput (0 nieuwe geschikt)
    "tweedehands bordspellen en puzzels webshop", "vintage zilver en zilverwerk webshop",
    "tweedehands tuinbeelden en ornamenten webshop", "retro radio's en televisies webshop",
    "tweedehands fotolijsten en schilderijen webshop", "vintage kerstdecoratie webshop",
    "tweedehands dansschoenen en balletkleding online", "vintage typemachines webshop",
    "tweedehands hengelsport artikelen webshop", "vintage blikken en reclameborden webshop",
    "tweedehands modeltreinen webshop", "vintage poppen en knuffels webshop",
    "tweedehands golfspullen webshop", "vintage koperwerk en tin webshop",
    "tweedehands motorkleding webshop", "pre-loved kinderkleding belgie webshop",
    "tweedehands lederwaren en riemen webshop", "vintage stoffen en fournituren webshop",
    "tweedehands kringloop webshop online", "curiosa en rariteiten webshop",
    # 05-12-2026: nieuwe niches, de termen van 04-12 leverden 0 nieuwe geschikt
    "vintage voetbalshirts webshop", "tweedehands pokemon kaarten webshop",
    "vintage jeans en denim webshop", "vintage leren jassen webshop",
    "vintage sjaals en foulards webshop", "vintage bijouterie en kostuumsieraden webshop",
    "vintage parfumflesjes en miniaturen webshop", "vintage emaille webshop",
    "tweedehands verkleedkleding en kostuums webshop", "vintage kinderboeken webshop",
    "vintage pins en buttons webshop", "retro tafellinnen en servetten webshop",
    "tweedehands schaatsen en wintersport webshop", "vintage designverlichting webshop",
    "tweedehands cd's en lp's belgie webshop", "vintage hippie en festivalkleding webshop",
    "tweedehands handwerk en borduurwerk webshop", "vintage religieuze objecten webshop",
    "pre-loved designer kleding belgie webshop", "vintage sporttassen en rugzakken webshop",
    # 10-12-2026: nieuwe niches, de termen van 05-12 leverden 0 nieuwe geschikt
    "vintage band shirts webshop", "tweedehands dirndl en lederhosen webshop",
    "vintage zijden blouses webshop", "tweedehands wielerkleding webshop",
    "vintage Levi's jeans webshop", "tweedehands zwangerschapskleding webshop",
    "vintage bontjassen en wollen mantels webshop", "tweedehands tennis en hockey spullen webshop",
    "vintage fournituren knopen en kant webshop", "retro lunchtrommels en blikjes webshop",
    "tweedehands playmobil webshop", "vintage Barbie en poppenkleertjes webshop",
    "tweedehands vulpennen en schrijfwaren webshop", "vintage aanstekers en rookaccessoires webshop",
    "tweedehands naaimachines webshop", "vintage landkaarten en atlassen webshop",
    "tweedehands manga en anime verzamelfiguren webshop", "vintage scheepslampen en nautische decoratie webshop",
    "tweedehands zakmessen en kampeerspullen verzamelen webshop", "vintage Delfts blauw en aardewerk webshop",
    # 11-12-2026: nieuwe niches, de termen van 10-12 leverden 0 nieuwe geschikt
    "vintage trainingsjacks webshop",
    "tweedehands cowboylaarzen webshop",
    "vintage kimono webshop",
    "tweedehands ski jassen en snowboard webshop",
    "vintage corduroy en flanellen overhemden webshop",
    "vintage outlet merkkleding tweedehands online shop",
    "tweedehands vintage zonnebrillen en monturen online",
    "vintage broches en manchetknopen webshop",
    "tweedehands festival en y2k kleding webshop",
    "vintage riemen en gespen webshop",
    "tweedehands duiksport en watersport spullen webshop",
    "vintage wandkleden en perzische tapijten webshop",
    "tweedehands bierglazen en brouwerij verzamelobjecten webshop",
    "vintage jaren 70 wooninrichting webshop",
    "tweedehands warhammer en miniaturen webshop",
    "tweedehands gothic en alternatieve kleding webshop",
    "vintage ansichtkaarten en prentbriefkaarten webshop",
    "tweedehands draaiorgel en jukebox onderdelen retro webshop",
    "pre-loved vintage fashion boutique online verzending",
    "tweedehands positiekleding en draagzakken webshop",
    "vintage speldjes medailles en insignes webshop",
    "tweedehands ruitersportkleding en zadels webshop",
    "vintage gietijzer en pannen webshop",
    "tweedehands film en dvd verzamelaars webshop",
    "vintage kroonluchters en kandelaars webshop",
    # 12-12-2026: nieuwe niches, de termen van 11-12 leverden 0 nieuwe geschikt
    "tweedehands Gucci en Louis Vuitton accessoires webshop",
    "vintage Burberry trenchcoat webshop",
    "tweedehands Scandinavisch design vazen webshop",
    "vintage Carhartt en Dickies webshop",
    "tweedehands Ralph Lauren kleding webshop",
    "pre-owned horloges particuliere handelaar webshop",
    "tweedehands Oilily en kinderkleding webshop",
    "vintage trouwringen en zegelringen webshop",
    "tweedehands houten speelgoed en retro spellen webshop",
    "vintage cassettebandjes en walkman webshop",
    "tweedehands studieboeken en romans kleine webwinkel",
    "vintage wollen truien en noorse vesten webshop",
    "tweedehands avondjurken en galajurken webshop",
    "vintage cowboy en western kleding webshop",
    "tweedehands Dr. Martens en laarzen webshop",
    "vintage serviesgoed Boch en Petrus Regout webshop",
    "tweedehands voetbalschoenen en sportartikelen webshop",
    "vintage lederen schooltassen en aktetassen webshop",
    "tweedehands plus size kleding webshop",
    "vintage lingerie en nachtkleding webshop",
    "tweedehands Funko Pop en filmfiguren webshop",
    "vintage gezelschapsspellen en blikken speelgoed webshop",
    "pre-loved dameskleding boetiek online tweedehands merken",
    "tweedehands yoga en hardloopkleding webshop",
    "vintage windbreakers en sportswear webshop",
    "tweedehands Vans Nike Adidas vintage kleding webshop",
    "vintage teakhout accessoires en woondecoratie webshop",
    "tweedehands boekwinkel online bestellen eigen webshop",
    "vintage western laarzen en hoeden webshop",
    "tweedehands kleding webwinkel per stuk uniek dames",
    "vintage heren overhemden en colberts webshop",
    "tweedehands babykleding merkkleding pakketten webshop",
    "vintage kralen en oude sieraden onderdelen webshop",
    "retro speelgoed jaren 80 en 90 webshop",
    "tweedehands LP winkel online bestellen",
    "vintage truien en sweaters uniek webshop",
    "tweedehands tassen merken geauthenticeerd webshop",
    "vintage keuken emaille en blik webwinkel",
    "tweedehands Zweeds en Deens design woonaccessoires webshop",
    "tweedehands kinderschoenen en winterkleding webwinkel",
]
STEDEN = ["Amsterdam", "Rotterdam", "Den Haag", "Utrecht", "Eindhoven", "Groningen", "Tilburg",
          "Almere", "Breda", "Nijmegen", "Arnhem", "Haarlem", "Enschede", "Apeldoorn",
          "Amersfoort", "Zwolle", "Leiden", "Maastricht", "Dordrecht", "Zoetermeer",
          "Deventer", "Delft", "Alkmaar", "Leeuwarden", "Den Bosch", "Venlo", "Roermond",
          "Haarlemmermeer", "Gouda", "Hilversum", "Antwerpen", "Gent", "Brussel", "Brugge",
          "Leuven", "Mechelen", "Hasselt", "Kortrijk", "Oostende", "Aalst", "Sint-Niklaas",
          "Genk", "Turnhout", "Luik", "Namen",
          "Heerlen", "Sittard", "Helmond", "Oss", "Bergen op Zoom", "Middelburg", "Vlissingen",
          "Assen", "Emmen", "Harlingen", "Kampen", "Zutphen", "Ede", "Wageningen", "Veenendaal",
          "Amstelveen", "Purmerend", "Hoorn", "Zaandam", "Schiedam", "Vlaardingen", "Gorinchem",
          "Tiel", "Woerden", "Bussum", "Naarden", "Waregem", "Roeselare", "Ieper", "Lier",
          "Dendermonde", "Tongeren", "Sint-Truiden", "Verviers", "Charleroi", "Bergen Mons"]
STAD_TERMEN = ["vintage winkel {s}", "tweedehands kledingwinkel {s}", "antiekwinkel {s}",
               "tweedehands sieraden winkel {s}", "brocante winkel {s}",
               "vintage kleding {s}", "tweedehands designer {s}", "kringloop vintage boutique {s}"]
BLOK_DOMEINEN = re.compile(
    r"marktplaats|2dehands|vinted|ebay|bol\.com|amazon|etsy|facebook|instagram|"
    r"pinterest|youtube|wikipedia|tiktok|linkedin|reddit|catawiki|vindz|kringloop|"
    r"leger|goededoel|werkspot|funda|google|apple\.com|zalando|wehkamp|otto\.|"
    r"hm\.com|zara|blog|nieuws|krant|\.gov|\.edu|trustpilot|kieskeurig|tweakers|"
    r"speurders|c-and-a|deslegte|museum|giftshop|ikea|gamma|praxis|coolblue|mediamarkt|beslist|marktplaats",
    re.I)
SCHRAP_WOORDEN = re.compile(
    r"meubel|bank\b|banken|fiets|camera|goudkop|goud verkopen|kringloop|goededoel|"
    r"leger des heils|auto's|occasion|tweedehands auto|brommer|motor\b|vacature|"
    r"veiling|woningontruiming|ontruiming|sloop|bouwmateriaal", re.I)
RUIS = re.compile(
    r"juwelier|juwelery|joaillerie|goud|gold|edelmetaal|oxfam|vzw|stichting|toerism|visit|"
    r"uitjes|citymarketing|discover|explore|vvv|ontdek|kunstroute|gids|route|hotel|reis|"
    r"wandel|vogue|elle\.com|marieclaire|linktr|mapquest|polomaps|gemeente|city|"
    r"restaur|cafe|horeca|museum|kringloop|atelier|restauratie|stoffen|fabrics|"
    r"labels4all|goodlife|zorg|sellgold|handelsgids|\.info$|iamsterdam|thisis|jongin|"
    r"in[a-z]+\.(nl|com)$|weare|welkom|verkoopzaal|hobby|voc-|vivre|giftcard|cava-", re.I)
WINKELWOORD = re.compile(r"winkel|shop|store|webshop|boutique|kopen|collectie|assortiment", re.I)
SIGNAAL = re.compile(r"tweedehands|second.?hand|vintage|pre.?loved|brocante|retro|antiek|"
                     r"antique|refurbished|gebruikt", re.I)
SHOPSYSTEMEN = [("Shopify", r"cdn\.shopify|myshopify|Shopify\.theme"),
                ("WooCommerce", r"woocommerce|wp-content/plugins/woocommerce"),
                ("Lightspeed", r"lightspeed|webshopapp\.com|seoshop"),
                ("Magento", r"Magento_|mage/cookies|Mage\.Cookies"),
                ("JouwWeb", r"jouwweb"), ("Wix", r"wixstatic|wix\.com"),
                ("CCVshop", r"ccvshop"), ("Mijnwebwinkel", r"mijnwebwinkel")]
JUNK_MAIL = re.compile(r"\.(png|jpe?g|webp|gif|svg|css|js)$|^[a-f0-9]{16,}@|sentry|example\.|"
                       r"wixpress|sentry\.io|domain\.com|jouwdomein|uwnaam|naam@|name@", re.I)
PADEN = ("", "/contact", "/pages/contact", "/contact-us", "/over-ons", "/pages/over-ons",
         "/algemene-voorwaarden", "/pages/contact-us", "/klantenservice")
KOP = {"User-Agent": "Mozilla/5.0 (compatible; omnivaleur-leadgen/1.0)"}


def _env():
    import leadgen_aanvullen as a
    a._env()
    import leadgen_mail as lm
    return lm


CACHE = Path.home() / ".omnivaleur" / "serper-cache.json"


def serper(term: str, sleutel: str) -> list[dict]:
    """Met cache op schijf: een herstart kost geen zoekopdrachten opnieuw."""
    try:
        cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    except Exception:  # noqa: BLE001
        cache = {}
    if term in cache:
        return cache[term]
    uit = _serper(term, sleutel)
    cache[term] = uit
    CACHE.write_text(json.dumps(cache, ensure_ascii=False))
    return uit


def _serper(term: str, sleutel: str) -> list[dict]:
    r = httpx.post("https://google.serper.dev/search",
                   json={"q": term, "gl": "nl", "hl": "nl", "num": 20},
                   headers={"X-API-KEY": sleutel}, timeout=30.0)
    r.raise_for_status()
    return r.json().get("organic", [])


def lees_site(domein: str) -> dict | None:
    basis = f"https://{domein}"
    try:
        with httpx.Client(follow_redirects=True, headers=KOP, timeout=12.0) as c:
            r = c.get(basis)
            if r.status_code != 200:
                return None
            home = r.text
            host = urlparse(str(r.url)).netloc.replace("www.", "")
            systeem = next((n for n, p in SHOPSYSTEMEN if re.search(p, home, re.I)), "")
            titel = re.search(r"<title[^>]*>(.*?)</title>", home, re.I | re.S)
            tekst = (titel.group(1) if titel else "") + " " + re.sub(r"<[^>]+>", " ", home)[:6000]
            zichtbaar = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", home)
            zichtbaar = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", zichtbaar))[:8000]
            mail = ""
            for pad in PADEN:
                try:
                    p = r if pad == "" else c.get(basis + pad)
                    if p.status_code != 200:
                        continue
                except Exception:  # noqa: BLE001
                    continue
                gevonden = [e.lower() for e in re.findall(r"[\w.+-]+@[\w.-]+\.\w{2,}", p.text)
                            if not JUNK_MAIL.search(e)]
                eigen = [e for e in gevonden if host in e.split("@")[-1]]
                if eigen:
                    mail = eigen[0]
                    break
            return {"orig": domein, "domein": host, "systeem": systeem, "tekst": tekst, "email": mail,
                    "zichtbaar": zichtbaar,
                    "titel": (titel.group(1).strip()[:80] if titel else host)}
    except Exception:  # noqa: BLE001
        return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ronde", default="4")
    ap.add_argument("--max", type=int, default=60)
    ap.add_argument("--schrijf", action="store_true")
    ap.add_argument("--steden", action="store_true",
                    help="winkels per stad (fysiek, met eigen website en e-mail); geen shopsysteem nodig")
    a = ap.parse_args()

    lm = _env()
    from creator_zoek import sleutel
    sl = sleutel()

    mp = lm._db_lees("mp_leads", []) or []
    dh = lm._db_lees("2dh_leads", []) or []
    ex = lm._db_lees("extra_leads", []) or []
    st = lm._db_lees("mail_state", {}) or {}
    bekend_mail = {(l.get("email") or "").lower() for l in mp + dh + ex} | {k.lower() for k in st}
    bekend_dom = set()
    for l in mp + dh + ex:
        for v in (l.get("website"), l.get("site")):
            if v:
                bekend_dom.add(urlparse(v if "//" in v else "//" + v).netloc.replace("www.", ""))
        e = (l.get("email") or "")
        if "@" in e:
            bekend_dom.add(e.split("@")[-1])

    termen = ([t.format(s=st_) for st_ in STEDEN for t in STAD_TERMEN] if a.steden else TERMEN)
    dom: dict[str, str] = {}
    for t in termen:
        try:
            for o in serper(t, sl):
                h = urlparse(o.get("link", "")).netloc.replace("www.", "")
                if h and not BLOK_DOMEINEN.search(h) and h not in bekend_dom:
                    dom.setdefault(h, (o.get("title") or "") + " " + (o.get("snippet") or ""))
        except Exception as e:  # noqa: BLE001
            print("serper fout:", t, e)
    print(f"{len(termen)} zoekopdrachten, {len(dom)} nieuwe domeinen")

    with ThreadPoolExecutor(8) as pool:
        sites = [s for s in pool.map(lees_site, list(dom)) if s]
    print(f"{len(sites)} sites gelezen, {sum(1 for s in sites if s['email'])} met e-mail op eigen domein")

    keuze = []
    for s in sites:
        if not s["email"] or s["email"] in bekend_mail or (not s["systeem"] and not a.steden):
            continue
        ctx = dom[s["orig"]] + " " + s["tekst"]
        kop = dom[s["orig"]] + " " + s["titel"]
        if a.steden and (RUIS.search(s["domein"]) or not WINKELWOORD.search(kop)):
            continue
        # zonder shopsysteem is de winkel alleen betrouwbaar als de eigen paginatitel
        # of de domeinnaam het zelf zegt (geen stadsgids, geen toeristensite)
        if not s["systeem"] and not SIGNAAL.search(s["titel"] + " " + s["domein"]):
            continue
        if SCHRAP_WOORDEN.search(ctx[:1500]) or not SIGNAAL.search(kop):
            continue
        bekend_mail.add(s["email"])
        keuze.append(s)
    keuze = keuze[:a.max]
    print(f"{len(keuze)} geschikt:", dict(Counter(s['systeem'] or 'site' for s in keuze)))
    for s in keuze:
        print(" ", s["domein"], s["systeem"] or "site")

    if not (a.schrijf and keuze):
        return
    nieuw = [{"ads": 0, "bron": f"Google (Serper) ronde {a.ronde}", "name": s["domein"],
              "site": f"https://{s['domein']}", "email": s["email"],
              "ig_url": f"https://{s['domein']}", "plaats": "",
              "website": f"https://{s['domein']}", "platform": "webshop" if s["systeem"] else "winkel",
              "je_jullie": "Jullie", "toegevoegd": date.today().isoformat(),
              "handelsnaam": s["domein"], "shopsysteem": s["systeem"] or "eigen site"} for s in keuze]
    kopie = Path.home() / ".omnivaleur" / "backups" / f"extra_leads-voor-ronde-{a.ronde.replace(' ', '-')}.json"
    kopie.write_text(json.dumps(ex, ensure_ascii=False))
    lm._db_schrijf("extra_leads", ex + nieuw)
    wacht = len(lm._wachtrij(lm._db_lees("mail_state", {}) or {}, 10 ** 6))
    print(f"geschreven: {len(nieuw)} erbij (extra_leads {len(ex)} -> {len(ex) + len(nieuw)}), wachtrij nu {wacht}. Kopie: {kopie}")


if __name__ == "__main__":
    main()
