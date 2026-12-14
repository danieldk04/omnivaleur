"""
Prijs en omschrijving ophalen bij Marktplaats voor items die ze missen.

WAAROM DIT BESTAAT
Een zakelijke verkoper (Admarkt) krijgt van Marktplaats alleen titel, foto's en
categorie mee. Prijs en omschrijving zitten niet in de Admarkt-gegevens, want
Admarkt-advertenties wijzen naar de eigen webwinkel. Gemeten geval: een verkoper
met 5.534 advertenties zag na de import 240 items zonder prijs en zonder tekst,
en zou die met de hand moeten overtikken.

Maar die advertenties staan wél gewoon publiek op Marktplaats. De openbare
zoekfunctie geeft per advertentie de vraagprijs en het adres van de advertentie,
en op die advertentiepagina staat de volledige omschrijving in de HTML. Beide
zijn openbaar: er is geen inlog voor nodig en we lezen alleen wat de verkoper
zelf heeft gepubliceerd — zijn eigen teksten, terug in zijn eigen dashboard.

HOE HET KOPPELT
Het Admarkt-id en het Marktplaats-advertentienummer zijn niet hetzelfde nummer,
dus koppelen gaat op titel. Dat mag hier, omdat we uitsluitend binnen het aanbod
van één verkoper zoeken: twee verkopers kunnen dezelfde titel hebben, één
verkoper vrijwel nooit. Bij twijfel (meerdere advertenties met exact dezelfde
genormaliseerde titel) slaan we het item over in plaats van te gokken.
"""
from __future__ import annotations

import asyncio
import html
import json
import logging
import re
import time
import unicodedata
from itertools import zip_longest

import httpx
from backend.database import naast_de_lus, fetch_all, IN_BROK
# Rem op alle verzoeken naar Marktplaats/2dehands; installeert zich bij import.
from backend.services import marktplaats_rem  # noqa: F401

logger = logging.getLogger(__name__)

# Cloudflare geeft een 524 als één verzoek langer dan 100 seconden duurt — dat
# was precies wat hier gebeurde bij verkopers met honderden open items en veel
# 403's van Marktplaats (elke herkansing daarop kost tot 12 seconden). Deze
# functie stopt daarom ruim op tijd met nieuwe items beginnen en levert terug
# wat al klaar is; het scherm roept haar gewoon nog een keer aan voor de rest.
#
# 60 -> 75 (25-08-2026): sinds haal_advertenties zelf niet meer bijna het hele
# budget opsoupeert (zie die functie), is er ruimte om de resterende marge
# vóór Cloudflare's harde 100s-grens te benutten voor het echte verrijkwerk,
# in plaats van hem ongebruikt te laten liggen.
BUDGET_SECONDEN = 75

ZOEK = "https://www.marktplaats.nl/lrp/api/search"
BASIS = "https://www.marktplaats.nl"
# Dezelfde zoek-API draait op 2dehands, alleen op een ander adres (nagemeten
# 05-09-2026: 200, met categoryId, vipUrl en priceInfo in het antwoord).
ZOEK_PER_PLATFORM = {
    "marktplaats": (ZOEK, BASIS),
    "2dehands": ("https://www.2dehands.be/lrp/api/search", "https://www.2dehands.be"),
}
# Waar deze module vanouds vanuit ging. Alleen als er niets bekend is over het
# kanaal van een artikel wordt hierop teruggevallen, zodat een account zonder
# advertentierijen zich precies gedraagt zoals voorheen.
STANDAARD_KANAAL = "marktplaats"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")

# Marktplaats is niet van ons. Vier tegelijk en een korte pauze houdt het beleefd
# en blijft ver onder wat een gewone bezoeker met meerdere tabbladen doet.
#
# Gemeten 25-08-2026 tegen Egberts echte, openbare advertenties (150 stuks):
# TEGELIJK=3 -> 30/150 gevuld in 60s. TEGELIJK=5 -> 45/150, geen toename in
# mislukkingen. TEGELIJK=8 brak de boel merkbaar (gevonden viel van 150 naar
# 121, en er werd niets meer gevuld) — Marktplaats reageert dan zichtbaar op
# te veel gelijktijdige aanvragen. 5 is dus het hoogste dat nog veilig bleek.
TEGELIJK = 5
# De verkoperslijst zelf (haal_advertenties) is een generieke zoekvraag, geen
# individuele advertentiepagina — dat is niet dezelfde kwetsbare aanvraag waar
# de 403-bescherming in volledige_omschrijving op reageert. Iets ruimhartiger
# hier is wat het tijdsbudget nog kan redden bij een grote winkel als Egberts.
PAGINA_TEGELIJK = 6
# 30, niet 100 (03-12-2026, klantfoutenronde): Marktplaats en 2dehands geven per
# zoekvraag hooguit 30 advertenties terug, ook bij limit=100. Met stappen van 100
# misten we 70 van elke 100 (gemeten bij verkoper 7081476: 330 van 1072; met
# stappen van 30 alle 1072), en haal_advertenties stopte al na de eerste groep
# omdat 30 < 100 als "laatste pagina" gold. Wordt de grens ooit weer ruimer, dan
# kost 30 alleen wat meer aanvragen, nooit advertenties.
PAGINA = 30
# Marktplaats geeft per verkoper hooguit 5.000 advertenties terug, ook als er
# 5.534 staan. Gemeten: bij offset 5000 komt een lege lijst. Wie meer heeft, mist
# de rest in deze lijst; die halen we daarna per titel op.
MAX_RIJEN = 5000
MAX_PAGINAS = -(-MAX_RIJEN // PAGINA)
# Was 4000. Dat sneed de onderkant van elke uitgebreide advertentietekst eraf —
# artikelnummer, winkeluitleg, verzendkosten, tags — en daar kwam de klacht
# "een hele lap tekst ontbreekt" vandaan. Het is onze eigen grens, geen grens
# van Marktplaats: de tekst die we hier binnenhalen STOND daar zelf.
DESC_MAX = 20000


def _sleutel(titel: str) -> str:
    """Titels vergelijkbaar maken: zonder accenten, leestekens en dubbele spaties.
    Marktplaats en Admarkt schrijven dezelfde titel niet altijd identiek terug.

    Het unescapen is niet cosmetisch: Admarkt levert titels met HTML-codes erin
    ("50&#39;s Pin Up"), Marktplaats geeft ze als gewone tekst ("50's Pin Up").
    Zonder deze stap zag geen van beide kanten elkaar."""
    schoon = html.unescape(str(titel or ""))
    t = unicodedata.normalize("NFKD", schoon).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", t.lower())).strip()


async def _json(client: httpx.AsyncClient, url: str, params: dict | None = None):
    r = await client.get(url, params=params, headers={"Accept": "application/json"})
    r.raise_for_status()
    return r.json()


# Hoeveel titels we hooguit proberen om het verkopersnummer te vinden. We
# stoppen zodra twee titels hetzelfde nummer aanwijzen, dus in de praktijk zijn
# dit er twee of drie — dit is alleen het plafond voor het rare geval.
#
# WAAROM DIT OMHOOG MOEST (27-08-2026, Egbert Brouwer): dit stond op 8, en die
# 8 titels kwamen uit de items die nog leeg waren. Precies die items bleken
# advertenties waarvan de titel op Marktplaats nét anders staat ("Miniatuur
# Cloud gitaar met gratis standaard" is daar niet terug te vinden). Acht keer
# mis is dan genoeg om de hele ronde af te breken met "we kunnen je
# advertenties niet vinden", terwijl 2.000 andere advertenties van dezelfde
# verkoper wél gewoon vindbaar waren.
MAX_TITELPOGINGEN = 25


async def zoek_verkoper_id(client: httpx.AsyncClient, titels: list[str],
                           zoek_url: str = ZOEK) -> int | None:
    """Het verkopersnummer achterhalen door op de eigen titels te zoeken.

    De verkoper hoeft dat nummer dus niet te weten en wij hoeven er niet naar te
    vragen. We nemen pas een nummer aan als het bij meerdere verschillende titels
    hetzelfde is; één treffer kan toevallig een andere verkoper zijn die hetzelfde
    artikel aanbiedt.

    Eén titel die niet terug te vinden is, mag hier NOOIT de doorslag geven: dat
    zegt iets over die ene advertentie, niet over de verkoper.
    """
    stemmen: dict[int, int] = {}
    geprobeerd = 0
    for titel in titels:
        doel = _sleutel(titel)
        if not doel:
            continue
        if geprobeerd >= MAX_TITELPOGINGEN:
            break
        geprobeerd += 1
        try:
            data = await _json(client, zoek_url, {"query": titel[:80], "limit": 20, "offset": 0})
        except Exception as e:  # noqa: BLE001
            logger.warning("mp_enrich: zoeken op titel mislukt: %s", e)
            continue
        gezien_deze_ronde: set[int] = set()
        for l in (data.get("listings") or []):
            if _sleutel(l.get("title")) != doel:
                continue
            sid = ((l.get("sellerInformation") or {}).get("sellerId"))
            if sid and int(sid) not in gezien_deze_ronde:
                # Per titel hooguit één stem per verkoper: anders levert één
                # advertentie die twee keer online staat in zijn eentje al de
                # vereiste twee stemmen op.
                gezien_deze_ronde.add(int(sid))
                stemmen[int(sid)] = stemmen.get(int(sid), 0) + 1
        if stemmen and max(stemmen.values()) >= 2:
            break
        await asyncio.sleep(0.3)
    if not stemmen:
        logger.warning("mp_enrich: geen verkopersnummer na %d titels", geprobeerd)
        return None
    beste, aantal = max(stemmen.items(), key=lambda kv: kv[1])
    if aantal >= 2:
        return beste
    logger.warning("mp_enrich: verkopersnummer %s kreeg maar 1 stem na %d titels",
                   beste, geprobeerd)
    return None


async def haal_advertenties(client: httpx.AsyncClient, verkoper_id: int,
                            deadline: float | None = None,
                            zoek_url: str = ZOEK,
                            basis: str = BASIS,
                            per_id: dict | None = None) -> dict[str, dict]:
    """Alle advertenties van deze verkoper, op genormaliseerde titel.

    Komt een titel twee keer voor, dan houden we de eerste aan. Dat is bij één
    verkoper geen gok: dezelfde titel is bij hem hetzelfde artikel, vaak gewoon
    twee keer geplaatst. Alleen als de vraagprijzen verschillen laten we hem
    staan, want dan is niet te zeggen welke bij het item hoort.

    Egbert Brouwer (25-08-2026): met 5.534 advertenties duurde alleen al het
    NA ELKAAR ophalen van deze lijst gemeten 52,6 seconden — bijna het volledige
    tijdsbudget van deze functie (zie BUDGET_SECONDEN), voordat er ook maar één
    prijs was opgezocht. "Fill from Marktplaats" meldde daardoor "0 prijzen,
    0 omschrijvingen": de matches (`koppels`) werden wel gevonden, maar de tijd
    om ze daadwerkelijk op te zoeken was al op. Pagina's worden nu in kleine
    beleefde groepjes van TEGELIJK gelijktijdig opgehaald in plaats van één
    voor één met een pauze ertussen, zodat er tijd overblijft voor het echte werk.
    """
    per_titel: dict[str, dict] = {}
    botsing: set[str] = set()

    async def _pagina(pagina: int) -> list[dict]:
        try:
            data = await _json(client, zoek_url, {
                "sellerIds[]": verkoper_id, "limit": PAGINA, "offset": pagina * PAGINA})
        except Exception as e:  # noqa: BLE001
            logger.warning("mp_enrich: advertentielijst pagina %s mislukt: %s", pagina, e)
            return []
        return data.get("listings") or []

    pagina = 0
    door = True
    while door and pagina < MAX_PAGINAS:
        if deadline is not None and time.monotonic() > deadline:
            break
        groep = list(range(pagina, min(pagina + PAGINA_TEGELIJK, MAX_PAGINAS)))
        resultaten = await asyncio.gather(*(_pagina(p) for p in groep))
        for rijen in resultaten:
            if not rijen:
                door = False
            for l in rijen:
                s = _sleutel(l.get("title"))
                if not s:
                    continue
                nieuw = _naar_advertentie(l, basis)
                if per_id is not None and nieuw.get("item_id"):
                    per_id[str(nieuw["item_id"])] = nieuw
                if s in per_titel:
                    if per_titel[s]["price"] != nieuw["price"]:
                        botsing.add(s)
                    continue
                per_titel[s] = nieuw
            if len(rijen) < PAGINA:
                door = False
        pagina += len(groep)
        if door:
            await asyncio.sleep(0.2)
    return {k: v for k, v in per_titel.items() if k not in botsing}


def _kenmerk(l: dict, sleutel: str) -> str:
    """Eén kenmerk uit een zoekresultaat, bijvoorbeeld de staat van het artikel.

    De zoek-API geeft die kenmerken gratis mee in elk zoekresultaat — honderd
    advertenties per aanvraag, dus zonder één extra ophaalronde:
        "attributes":[{"key":"condition","value":"Nieuw","values":["Nieuw"]},
                      {"key":"delivery","value":"Ophalen of Verzenden", ...}]
    Nagemeten 10-09-2026 op de openbare advertenties van Papa's Plectrums, op
    marktplaats.nl en op 2dehands.be.
    """
    for a in (l.get("attributes") or []):
        if str(a.get("key") or "").lower() == sleutel:
            return str(a.get("value") or "").strip()
    return ""


def _naar_advertentie(l: dict, basis: str = BASIS) -> dict:
    cents = ((l.get("priceInfo") or {}).get("priceCents"))
    soort = ((l.get("priceInfo") or {}).get("priceType") or "")
    vip = l.get("vipUrl") or ""
    return {
        # Marktplaats levert "a1532806073", wij bewaren "1532806073". Zonder de
        # letter weg te halen vond de eigen-nummerroute nooit iets (21-10-2026,
        # Egbert: drie nieuwe advertenties bleven zonder prijs en tekst).
        "item_id": re.sub(r"\D", "", str(l.get("itemId") or "")) or None,
        # Alleen een echte vraagprijs overnemen. "Bieden", "Gereserveerd" en
        # "Op aanvraag" komen als 0 of 1 cent binnen en zijn geen prijs.
        #
        # MIN_BID HOORT ER WÉL BIJ (10-09-2026). Dat is geen bied-advertentie
        # maar een gewone vraagprijs met de schakelaar "Bieden toestaan" aan:
        # het bedrag in priceCents is de vraagprijs die op de advertentie staat.
        # Hier stond alleen FIXED, en daarmee gooiden we bij elke verkoper die
        # bieden toestaat de prijs weg. Bij Papa's Plectrums stonden op
        # 10-09-2026 elf van de elf 2dehands-zoekertjes op MIN_BID; een
        # verrijkronde zou daar dus elf keer "geen prijs" van hebben gemaakt.
        "price": (round(cents / 100, 2)
                  if soort in ("FIXED", "MIN_BID") and isinstance(cents, int) and cents > 1
                  else None),
        "url": (basis + vip) if vip.startswith("/") else vip,
        "kort": (l.get("categorySpecificDescription") or l.get("description") or "").strip(),
        # De staat zoals het platform hem zelf toont ("Nieuw", "Zo goed als
        # nieuw", "Gebruikt"). Zie _vul_conditie_aan.
        "conditie": _kenmerk(l, "condition"),
    }


async def zoek_een_titel(client: httpx.AsyncClient, verkoper_id: int,
                         titel: str, zoek_url: str = ZOEK,
                         basis: str = BASIS,
                         eigen_ids: set | None = None) -> dict | None:
    """Eén advertentie opzoeken op titel, binnen het aanbod van deze verkoper.

    Nodig omdat de verkoperslijst bij 5.000 advertenties ophoudt terwijl iemand
    er 5.534 kan hebben. Wat daar buiten valt is via de gewone zoekfunctie nog
    prima te vinden; het kost alleen een aanvraag per item, dus dit is de
    aanvulling en niet de hoofdweg.
    """
    schoon = html.unescape(str(titel or "")).strip()
    if not schoon:
        return None
    doel = _sleutel(schoon)
    try:
        # `sellerIds[]` MOET mee. Zonder deze scoping zoekt dit door heel
        # Marktplaats, en bij een verkoper met honderden bijna gelijk getitelde
        # advertenties ("Miniatuur <merk> gitaar met gratis standaard") staat zijn
        # eigen advertentie ver voorbij resultaat 30 — verdrongen door generieke
        # miniatuurgitaren van andere verkopers. Gemeten 06-09-2026 bij Papa's
        # Plectrums: 0 van 10 vastzittende items teruggevonden zonder scoping,
        # 9 van 10 mét (elk met de volledige advertentietekst).
        data = await _json(client, zoek_url, {
            "query": schoon[:80], "limit": 30, "offset": 0,
            "sellerIds[]": verkoper_id})
    except Exception as e:  # noqa: BLE001
        logger.warning("mp_enrich: zoeken op '%s' mislukt: %s", schoon[:40], e)
        return None
    # TITELGENOTEN (21-10-2026, Voordeelsieraden 09e089ec). Hier stond "de
    # eerste met dezelfde titel". Een sieradenverkoper heeft vier kettingen die
    # allemaal "Bloedkoraal antieke ketting fraai 14k slot goud dame vintage"
    # heten, van 295 tot 795 euro: elk van de vier kreeg zo de foto's en tekst
    # van dezelfde ene advertentie. Gemeten bij haar: 11 van 856 sieraden droegen
    # de foto's van een ander stuk. Nu: kennen we het eigen advertentienummer,
    # dan alleen die; anders alleen als er precies één advertentie zo heet.
    gelijk = []
    for l in (data.get("listings") or []):
        sid = ((l.get("sellerInformation") or {}).get("sellerId"))
        if sid and int(sid) == int(verkoper_id) and _sleutel(l.get("title")) == doel:
            gelijk.append(l)
    if eigen_ids:
        for l in gelijk:
            if re.sub(r"\D", "", str(l.get("itemId") or "")) in eigen_ids:
                return _naar_advertentie(l, basis)
    if len(gelijk) == 1:
        return _naar_advertentie(gelijk[0], basis)
    return None


_BLOK = re.compile(r'class="Description-module-description"[^>]*>(.*?)</div>', re.S)


def _tekst_uit_html(ruwe: str) -> str:
    """De omschrijving staat als HTML in de advertentiepagina. <br> en </p> zijn
    de regelovergangen die de verkoper zelf heeft getypt; die horen te blijven
    staan, anders wordt zijn opsomming één lange lap tekst."""
    m = _BLOK.search(ruwe)
    if not m:
        return ""
    stuk = m.group(1)
    stuk = re.sub(r"<\s*br\s*/?>", "\n", stuk, flags=re.I)
    stuk = re.sub(r"</\s*(p|div|li|h[1-6])\s*>", "\n", stuk, flags=re.I)
    stuk = re.sub(r"<\s*li[^>]*>", "- ", stuk, flags=re.I)
    stuk = re.sub(r"<[^>]+>", "", stuk)
    stuk = html.unescape(stuk).replace("\xa0", " ")
    stuk = re.sub(r"[ \t]+", " ", stuk)
    stuk = re.sub(r"\n\s*\n\s*\n+", "\n\n", stuk)
    return stuk.strip()[:DESC_MAX]


_KENMERK = re.compile(
    r'Attributes-module-label[^>]*>(.*?)</div>\s*<div[^>]*Attributes-module-value[^>]*>(.*?)</div>',
    re.S | re.I)
_FOTO = re.compile(
    r'(?:https?:)?//images\.(?:marktplaats|2dehands)\.com/api/v1/[a-z0-9\-]+/images/'
    r'([0-9a-f\-]{16,})', re.I)
# De grootste versie die Marktplaats van een foto teruggeeft. Live nagemeten:
# _82 = 6 kB, _83 = 33 kB, _85 = 148 kB, _86 = 288 kB.
FOTO_REGEL = "ecg_mp_eps$_86"


def _kenmerken_uit_html(ruwe: str) -> dict:
    """Het blok "Kenmerken" van een advertentiepagina: merk, maat, kleur, staat.

    Deze staan NIET in de zoeklijst waaruit geïmporteerd wordt — daar zit alleen
    titel, prijs en het omslagplaatje in. Gevolg: elke geïmporteerde advertentie
    kreeg in het dashboard "Vul merk en maat aan voor Marktplaats & 2dehands",
    terwijl de verkoper ze op Marktplaats gewoon had ingevuld. Ze staan hier, op
    de pagina die we tóch al ophalen voor de omschrijving.
    """
    uit = {}
    for label, waarde in _KENMERK.findall(ruwe or ""):
        l = html.unescape(re.sub(r"<[^>]+>", "", label)).strip().lower()
        w = html.unescape(re.sub(r"<[^>]+>", "", waarde)).strip()
        if l and w:
            uit[l] = w
    return uit


def _fotos_uit_html(ruwe: str) -> list[str]:
    """Alle foto's van de advertentie, op volgorde, in de grootste versie.

    Let op: de pagina levert bij het opvragen niet altijd de hele reeks mee (de
    laatste miniaturen worden pas in een echte browser bijgeladen). Wat we hier
    krijgen is dus "alles wat de pagina meestuurt" — bij een advertentie met één
    foto in ons systeem is dat vrijwel altijd een verbetering.

    2DEHANDS ZET ER EEN MAPJE TUSSEN (gemeten 16-09-2026, De Juiste Toon). Zijn
    "Originele Tiroler Lederhose" heeft op 2dehands zestien foto's, op adressen als
    .../images/ea/ea4d73d3-b995-...; de reeks staat in de pagina als JSON met
    \\u002F in plaats van een schuine streep. Deze functie verwachtte het getal
    direct na /images/ en las daarom nul foto's. Het mapje hoort bij het adres:
    zonder mapje geeft dezelfde foto HTTP 404. Gevolg was dat herplaatsen op
    2dehands van een artikel met één foto in ons systeem de andere vijftien
    definitief kon weggooien, want na het weghalen is de pagina 410.
    """
    basis = {"marktplaats": "https://images.marktplaats.com",
             "2dehands": "https://images.2dehands.com"}
    uit, gezien = [], set()
    ruwe = (ruwe or "").replace("\\u002F", "/").replace("\\u002f", "/")
    for m in re.finditer(
            r'(?:https?:)?//images\.(marktplaats|2dehands)\.com(/api/v1/[a-z0-9\-]+/images/'
            r'(?:[0-9a-f]{2}/)?[0-9a-f\-]{16,})', ruwe, re.I):
        sleutel = m.group(2).lower()
        if sleutel in gezien:
            continue
        gezien.add(sleutel)
        uit.append(f"{basis[m.group(1).lower()]}{m.group(2)}?rule={FOTO_REGEL}")
    return uit


def _onze_conditie(waarde: str) -> str:
    """Marktplaats' woord voor de staat, in het woord dat wij gebruiken."""
    t = (waarde or "").lower().replace("-", " ")
    if not t:
        return ""
    # Vóór "nieuw": anders valt niets hier ooit op, en "Niet werkend" stond
    # helemaal niet in de lijst (06-10-2026, kapotte printer werd geen "poor").
    if "niet werkend" in t or "werkt niet" in t:
        return "poor"
    if "nieuw met" in t:
        return "new_with_tags"
    if "zo goed als nieuw" in t:
        return "good"
    if "nieuw" in t:
        return "new"
    if "beschadigd" in t or "defect" in t:
        return "poor"
    if "gebruikt" in t or "gedragen" in t:
        return "fair"
    return ""


# Wat een import invult als het platform geen staat meegaf. Zie
# backend/api/imports.py (_map_condition geeft "good" terug bij een lege bron).
_CONDITIE_STANDAARD = "good"


def _conditie_correctie(item: dict, advertentie: dict) -> dict:
    """De staat rechtzetten als wij hem hebben geraden en het platform hem weet.

    WAAROM DIT ER IS (10-09-2026, Egbert Brouwer / Papa's Plectrums). Zijn
    woorden: "Alle listings die gelukt zijn staan nu te boek als bijna nieuw,
    dit klopt natuurlijk niet." Hij verkoopt nieuwe plectrums en miniatuur-
    gitaren.

    Waar dat vandaan kwam. Bij het importeren komt de staat van het platform;
    is die er niet, dan vulde de import "good" in, en "good" is bij ons "Zo goed
    als nieuw". Dat is geen leeg veld maar een verzonnen uitspraak over de
    goederen, en niemand zag het: vanaf dat moment is het veld GEVULD, dus sloeg
    elke verrijkronde het over ("alleen aanvullen wat leeg is"). Bij hem stonden
    er zo 1.284 artikelen op "Zo goed als nieuw" terwijl zijn eigen 3.000
    Marktplaats-advertenties allemaal "Nieuw" zeggen — nagemeten via de openbare
    zoek-API op 10-09-2026.

    De staat op zijn eigen advertentie is zijn eigen uitspraak; onze "good" was
    een gok van ons. Daarom wint het platform, maar alléén van die gok: staat er
    bij ons iets anders dan de standaardwaarde, dan heeft iemand hem bewust
    gezet en blijft hij staan.
    """
    van_platform = _onze_conditie(str(advertentie.get("conditie") or ""))
    if not van_platform:
        return {}
    nu = str(item.get("condition") or "").strip().lower()
    if nu and nu != _CONDITIE_STANDAARD:
        return {}
    if van_platform == nu:
        return {}
    return {"condition": van_platform}


def _onze_maat(waarde: str) -> str:
    """Alleen een maat die op élk platform een maat is.

    Marktplaats kent emmertjes als "Overige maten" en "Maat 46/48 (XL) of
    groter". Zoiets in het item zetten zou op Vinted en eBay onzin worden, dus
    daar halen we hooguit de echte maat uit.
    """
    t = (waarde or "").strip()
    if not t:
        return ""
    m = re.search(r"\b(XXXS|XXS|XS|S|M|L|XL|XXL|XXXL|XXXXL)\b", t, re.I)
    if m:
        return m.group(1).upper()
    n = re.fullmatch(r"\s*(\d{2,3})\s*", t)
    return n.group(1) if n else ""


def categorie_uit_html(ruwe: str) -> dict:
    """De categorie waar deze advertentie ECHT in staat, met de nummers erbij.

    WAAROM DIT BESTAAT (30-08-2026, Amanda). "Als je een advertentie van
    marktplaats laat refreshen: dan gaat dat goed, tot het punt dat de
    advertentie is geplaatst: hij zet deze dan in de verkeerde categorie. Dit
    kun je bij MP niet aanpassen, dus moet je de advertentie weer in zijn geheel
    handmatig plaatsen."

    Dat klopte, en de oorzaak was pijnlijk simpel: bij het importeren gooiden we
    de echte categorie weg en lieten we een taalmodel er een nieuwe bij raden uit
    onze eigen, veel kleinere lijst. Amanda verkoopt brocante, munten,
    bankbiljetten en boeken — takken die in onze lijst niet eens bestaan. Alles
    werd dus in de dichtstbijzijnde doos geduwd, en bij het herplaatsen kwam de
    advertentie daar ook echt terecht.

    Terwijl Marktplaats het gewoon zelf op de advertentiepagina zet:
    "l1CategoryId":1784,"l1CategoryName":"Postzegels en Munten",
    "l2CategoryId":1789,"l2CategoryName":"Bankbiljetten | Afrika".
    Nagelezen op 30-08-2026 op een echte, openbare advertentie.
    """
    if not ruwe:
        return {}
    # DE NIEUWE PAGINA (gemeten 19-11-2026, Esther, hetisvintastisch, m2457568776).
    # Marktplaats zet "l1CategoryId" en "l2CategoryId" niet meer op de
    # advertentiepagina. De rubriek staat nu in het dataLayer-blok:
    #   "c":{"l1":{"id":895,"n":"Verzamelen"},"l2":{"id":899,"n":"Blikken"},...}
    # Zonder deze regel gaf deze functie bij ELKE advertentie een leeg blok, en
    # kwam elke herplaatsing in onze eigen geraden rubriek terecht: haar blikken
    # uit Verzamelen > Blikken belandden in Antiek > Curiosa en Brocante.
    m = re.search(r'"c"\s*:\s*\{\s*"l1"\s*:\s*\{\s*"id"\s*:\s*(\d+)\s*,\s*"n"\s*:\s*"([^"]{1,120})"'
                  r'\s*\}\s*,\s*"l2"\s*:\s*\{\s*"id"\s*:\s*(\d+)\s*,\s*"n"\s*:\s*"([^"]{1,120})"', ruwe)
    if m:
        return {"l1": int(m.group(1)), "l1_naam": html.unescape(m.group(2)),
                "l2": int(m.group(3)), "l2_naam": html.unescape(m.group(4))}
    uit: dict = {}
    for nummer, naam, sleutel in (("l1CategoryId", "l1CategoryName", "l1"),
                                  ("l2CategoryId", "l2CategoryName", "l2")):
        m = re.search(rf'"{nummer}"\s*:\s*"?(\d+)"?', ruwe)
        if not m:
            continue
        uit[sleutel] = int(m.group(1))
        n = re.search(rf'"{naam}"\s*:\s*"([^"]{{1,120}})"', ruwe)
        if n:
            uit[f"{sleutel}_naam"] = html.unescape(n.group(1))
    # Alleen een compleet paar is bruikbaar: met alleen een hoofdcategorie kun je
    # geen plaatsformulier openen, en half raden is precies wat dit moet stoppen.
    return uit if uit.get("l1") and uit.get("l2") else {}


# DE VERZENDKOSTEN DIE DE VERKOPER ZELF OP MARKTPLAATS ZETTE.
#
# WAAROM DIT ER IS (26-09-2026, Egbert Brouwer / Papa's Plectrums). "Er wordt
# hier automatisch iets van €7.20 verzendkosten bij gezet (...) ik wil nu ook
# patches gaan uploaden, daar wil ik eigenlijk niet zulke dure verzendkosten bij
# hebben staan." Gemeten op zijn eigen advertenties: op Marktplaats kiest hij per
# advertentie "Zelf verzenden" met een eigen bedrag (patches EUR 2,25 tot 4,95,
# buttons 2,95, miniaturen meestal 4,95). Op 2dehands kozen wij altijd Bpost
# 0-2 kg, EUR 7,10, voor alles.
#
# Marktplaats zet het op de openbare advertentiepagina, in hetzelfde JSON-blok als
# de rest (nagemeten 26-09-2026 op a1475716652 en vier miniaturen):
#   "shippingInformation":{"mappedShippingOptions":{},"augmentedLabels":[{
#     "carrierId":null,"labels":[{"label":"Verzenden voor","price":"€ 4,95",
#     "deliveryMethod":"UNKNOWN_BECAUSE_DIY","carrierName":"Zelf Verzenden"}]}],...}
# Verzendt hij via Marktplaats zelf, dan staan daar PostNL en DHL met hún tarief;
# dat is geen bedrag van de verkoper en hoort dus niet mee naar 2dehands.
_VERZEND_BLOK = '"shippingInformation"'
_ZELF_VERZENDEN = "UNKNOWN_BECAUSE_DIY"


def _bedrag_in_centen(tekst) -> int | None:
    """"€ 4,95" -> 495. None als er geen bedrag in staat — nooit 0 verzinnen:
    een lege prijs als gratis verzenden lezen kost de verkoper het porto."""
    s = re.sub(r"[^\d,.]", "", str(tekst or ""))
    m = re.fullmatch(r"(\d{1,4})(?:[.,](\d{2}))?", s)
    if not m:
        return None
    return int(m.group(1)) * 100 + int(m.group(2) or 0)


def verzending_uit_html(ruwe: str) -> dict | None:
    """Hoe deze advertentie verzonden wordt, gelezen van de advertentiepagina.

    {"soort": "zelf", "cents": 495}  de verkoper verzendt zelf, voor dit bedrag
    {"soort": "platform"}            via Marktplaats (PostNL/DHL), hun tarief
    {"soort": "geen"}                niets te verzenden (alleen ophalen)
    None                             het blok staat er niet: we weten het niet
    """
    i = (ruwe or "").find(_VERZEND_BLOK)
    if i < 0:
        return None
    try:
        start = ruwe.index("{", i + len(_VERZEND_BLOK))
        blok, _ = json.JSONDecoder().raw_decode(ruwe, start)
    except (ValueError, json.JSONDecodeError):
        return None
    labels = [lab for groep in (blok.get("augmentedLabels") or []) if isinstance(groep, dict)
              for lab in (groep.get("labels") or []) if isinstance(lab, dict)]
    for lab in labels:
        if lab.get("deliveryMethod") == _ZELF_VERZENDEN:
            cents = _bedrag_in_centen(lab.get("price"))
            # Zelf verzenden zonder leesbaar bedrag: niet raden, dan blijft
            # alles zoals het was.
            return {"soort": "zelf", "cents": cents} if cents is not None else None
    return {"soort": "platform"} if labels else {"soort": "geen"}


# Welke letter bij de advertenties van een verkoper hoort. Een verkoper is óf
# zakelijk (Admarkt, /a) óf niet (/m), dus na één treffer weten we het voor al
# zijn advertenties en kost elke volgende opzoeking één verzoek in plaats van twee.
_LETTER_PER_VERKOPER: dict[str, str] = {}


async def verzending_van_advertentie(nummer, verkoper: str | None = None) -> dict | None:
    """`verzending_uit_html` voor Marktplaats-advertentie `nummer`.

    Het nummer staat bij ons zonder letter, maar de pagina heeft er een nodig:
    een gewone advertentie is /m123, een Admarkt-advertentie (zakelijk) /a123.
    De verkeerde letter geeft 404, dus we proberen allebei, de letter die bij
    deze `verkoper` al eens werkte eerst.

    Een leeg blok als beide 404 geven: de advertentie staat er niet meer, dat is
    een antwoord. None bij een storing (time-out, 5xx, blokkade): dat is er geen.

    Een 403 of 429 is Marktplaats die ons afremt (gemeten 26-09-2026: zestig
    pagina's in vijftien seconden gaf 403, en dat bleef minstens twintig
    seconden zo). Eén herkansing na een korte pauze, daarna is het een storing.
    """
    cijfers = re.sub(r"\D", "", str(nummer or ""))
    if not cijfers:
        return {}
    eerst = _LETTER_PER_VERKOPER.get(verkoper or "", "m")
    letters = (eerst, "a" if eerst == "m" else "m")
    try:
        async with httpx.AsyncClient(timeout=8, follow_redirects=True,
                                     headers={"User-Agent": UA}) as client:
            for letter in letters:
                url = f"https://www.marktplaats.nl/{letter}{cijfers}"
                r = await client.get(url, headers={"Accept": "text/html"})
                if r.status_code in (403, 429):
                    await asyncio.sleep(1.5)
                    r = await client.get(url, headers={"Accept": "text/html"})
                if r.status_code == 404:
                    continue
                if r.status_code != 200:
                    logger.warning("mp_enrich: verzending van %s%s gaf HTTP %s",
                                   letter, cijfers, r.status_code)
                    return None
                gevonden = verzending_uit_html(r.text)
                if gevonden is not None and verkoper:
                    _LETTER_PER_VERKOPER[verkoper] = letter
                # 200 zonder het blok is een andere pagina dan we verwachten
                # (toestemmingsscherm, onderhoud): geen antwoord.
                return gevonden
    except Exception as e:  # noqa: BLE001 — een gemist bedrag mag niets breken
        logger.warning("mp_enrich: verzending van advertentie %s niet opgehaald: %s", cijfers, e)
        return None
    return {}


# De PRIJSVORM van een advertentie: "Vraagprijs", "Bieden", "Gratis"…
#
# WAAROM DIT ER IS (03-09-2026, Amanda Haas). 161 van haar advertenties staan op
# Marktplaats als "Bieden": geen vraagprijs, alleen biedingen. Bij het importeren
# nemen we alleen een échte vraagprijs over (zie _naar_advertentie), dus staat er
# bij ons 0. Bij het herplaatsen ging het formulier vervolgens altijd uit van een
# vraagprijs, en een vraagprijs van 0 is een leeg prijsveld: Marktplaats weigert
# dat met "Geen prijs ingevuld". De advertentie was op dat moment al weg.
#
# Marktplaats zet de vorm zelf op de advertentiepagina, in hetzelfde blok als de
# prijs. Nagemeten 03-09-2026 op drie echte advertenties van haar:
#   "priceInfo":{"priceCents":0,"priceType":"FAST_BID"}      → Bieden
#   "priceInfo":{"priceCents":1500,"priceType":"MIN_BID"}    → vraagprijs + bieden
#   "priceInfo":{"priceCents":1000,"priceType":"FIXED"}      → vaste vraagprijs
# Op alle drie de pagina's stond het blok precies één keer, vlak achter het eigen
# advertentienummer. Staat het er twee keer met verschillende uitkomsten (een
# aanbevolen advertentie ernaast), dan geven we niets terug: liever de oude weg
# dan de verkeerde vorm.
_PRIJSINFO_RE = re.compile(r'"priceInfo"\s*:\s*\{([^{}]{0,300})\}')


def prijstype_uit_html(ruwe: str) -> dict:
    """{"soort": "FAST_BID", "cents": 0} — of een leeg blok als het niet zeker is."""
    if not ruwe:
        return {}
    blokken = _PRIJSINFO_RE.findall(ruwe)
    soorten, eerste = set(), None
    for blok in blokken:
        m = re.search(r'"priceType"\s*:\s*"([A-Z_]{2,30})"', blok)
        if not m:
            continue
        c = re.search(r'"priceCents"\s*:\s*(-?\d{1,9})', blok)
        gevonden = {"soort": m.group(1), "cents": int(c.group(1)) if c else None}
        soorten.add(gevonden["soort"])
        if eerste is None:
            eerste = gevonden
    if not eerste or len(soorten) != 1:
        return {}
    return eerste


async def advertentie_kenmerken(url: str) -> dict:
    """Categorie én prijsvorm van één advertentie, uit ÉÉN ophaalronde.

    Wordt aangeroepen vlak vóór een herplaatsing, als de oude advertentie nog
    online staat. Mislukt het (403, tijdslimiet, gewijzigde pagina), dan komt er
    een leeg blok terug en valt het herplaatsen terug op de oude weg — nooit een
    fout, want een gemist kenmerk mag geen advertentie kosten.
    """
    # VERLOPEN ADVERTENTIES (20-11-2026, klantfoutenronde). Een herplaatsing is
    # meestal een advertentie die na 28 dagen is verlopen. Van een advertentie die
    # wij plaatsten kennen we alleen /seller/view/{nummer} (alleen voor wie is
    # ingelogd), en de openbare zoek-API toont een verlopen advertentie niet meer.
    # Dus kreeg zo'n herplaatsing NOOIT zijn eigen rubriek: gemeten op 20-11 bij
    # 31d28378 22 van 23 wachtende herplaatsingen, en van de 544 wachtende op 19-11
    # 202 "niet te lezen". Terwijl het openbare kortadres /m{nummer} naar de
    # advertentiepagina doorstuurt, en die pagina ook als verlopen (HTTP 410) nog
    # precies één rubriekblok heeft: m2457113664 gaf "Kinderen en Baby's >
    # Schoenen en Sokken", gelijk aan de paginatitel. Nagemeten in de browser op
    # Marktplaats en 2dehands, live en verlopen.
    kort = re.match(r"^https://(?:www\.)?(marktplaats\.nl|2dehands\.be)/seller/view/([am]\d{6,})/?$",
                    url or "")
    if kort:
        url = f"https://www.{kort.group(1)}/{kort.group(2)}"
    if not url or not re.match(r"^https://(?:www\.)?(?:marktplaats\.nl|2dehands\.be)/(?:v/|[am]\d{6,}$)", url):
        return {}
    try:
        async with httpx.AsyncClient(timeout=20, follow_redirects=True,
                                     headers={"User-Agent": UA}) as client:
            ruwe = await _pagina(client, url, offline_ook=True)
    except Exception as e:  # noqa: BLE001
        logger.warning("mp_enrich: advertentiepagina niet gelezen (%s): %s", url, e)
        return {}
    return {"mp_category": categorie_uit_html(ruwe), "mp_prijstype": prijstype_uit_html(ruwe)}


# Het verkopersnummer per verkoper onthouden. Het opzoeken kost twee tot drie
# zoekopdrachten en het verandert nooit; bij een nachtelijke ronde van zestig
# advertenties zou dat anders honderd keer opnieuw gebeuren.
_VERKOPERNUMMERS: dict[tuple[str, str], tuple[int | None, float]] = {}
_NUMMER_GELDIG = 6 * 3600


async def _verkopersnummer(db, user_id: str, platform: str,
                           client: httpx.AsyncClient, zoek_url: str) -> int | None:
    sleutel = (user_id, platform)
    nu = time.monotonic()
    bewaard = _VERKOPERNUMMERS.get(sleutel)
    if bewaard and nu - bewaard[1] < _NUMMER_GELDIG:
        return bewaard[0]
    # Zoeken op de titels waaronder we ZELF hebben geplaatst. De titel in het
    # item kan vertaald of afgekapt zijn; wat er op Marktplaats staat is precies
    # wat er in de opdracht stond.
    try:
        rijen = (await naast_de_lus(lambda: db.table("jobs").select("payload")
                 .eq("user_id", user_id).eq("platform", platform)
                 .eq("action", "create").eq("status", "done")
                 .order("created_at", desc=True).limit(60).execute())).data or []
    except Exception as e:  # noqa: BLE001
        logger.warning("mp_enrich: geen titels om het verkopersnummer te zoeken: %s", e)
        return None
    titels: list[str] = []
    for r in rijen:
        t = (r.get("payload") or {}).get("title")
        if t and t not in titels:
            titels.append(t)
    # Wie nooit via ons op dit kanaal plaatste maar er wel advertenties heeft
    # staan (Egbert: 5.533 geïmporteerde Marktplaats-advertenties, nul eigen
    # plaatsingen), heeft hier geen opdrachten. Dan de titels van die
    # geïmporteerde advertenties: die zijn letterlijk van het kanaal overgenomen.
    #
    # OOK BIJ EEN HANDVOL EIGEN PLAATSINGEN (24-09-2026, f8c0cce9). Hier stond
    # `if not titels`. Hij had er twee via ons geplaatst en 54 geïmporteerd: één
    # van de twee titels vond hem, de ander niet, dus één stem en geen nummer.
    # Dat leest als een storing, en vijftien 2dehands-zoekertjes bleven staan
    # tot het geduld van zes uur op was.
    #
    # EN OOK BIJ HEEL VEEL (14-12-2026, Egbert). Daarna werd alleen aangevuld
    # onder de 25 titels. Hij had er 27 via ons geplaatst, geen daarvan was op
    # titel terug te vinden, en zijn duizenden geïmporteerde advertenties (die
    # wel vindbaar zijn) werden nooit geprobeerd. Gevolg: geen rubriek van
    # Marktplaats, plectrums met de geraden gitaarrubriek naar 2dehands, en die
    # kost geld. Daarom om en om, zodat geen van beide bronnen de andere verdringt.
    try:
        rijen = (await naast_de_lus(lambda: db.table("listings")
                 .select("items!inner(title,user_id)")
                 .eq("items.user_id", user_id).eq("platform", platform)
                 .eq("status", "active").not_.is_("platform_listing_id", "null")
                 .limit(60).execute())).data or []
    except Exception as e:  # noqa: BLE001
        logger.warning("mp_enrich: geen advertentietitels voor het verkopersnummer: %s", e)
        rijen = []
    bewaarde = [(r.get("items") or {}).get("title") for r in rijen]
    titels = list(dict.fromkeys(
        t for paar in zip_longest(titels, bewaarde) for t in paar if t))
    nummer = await zoek_verkoper_id(client, titels[:MAX_TITELPOGINGEN], zoek_url) if titels else None
    _VERKOPERNUMMERS[sleutel] = (nummer, nu)
    return nummer


async def kenmerken_via_zoeken(db, user_id: str, platform: str, titel: str) -> dict:
    """Categorie en prijsvorm van een advertentie waarvan we het adres niet kennen.

    WAAROM DIT ER IS (05-09-2026, Zilverwebsite). Van een advertentie die WIJ
    hebben geplaatst kennen we alleen /seller/view/{nummer}, en die pagina is
    alleen zichtbaar voor wie is ingelogd. `advertentie_kenmerken` hierboven
    weigert zo'n adres, gaf een leeg blok terug, en dan viel het herplaatsen
    terug op de categorie die ooit uit de titel is geráden.

    Gemeten in zijn eigen gegevens (05-09-2026): van zijn 968 lopende
    advertenties staan er 398 op zo'n adres. Van die 398 zouden er bij de
    volgende verversing 82 in een ándere categorie terechtkomen dan waar ze nu
    staan, en 3 zouden helemaal niet geplaatst kunnen worden. Dat is precies wat
    hij en Amanda meldden: "hij zet deze dan in de verkeerde categorie".

    De openbare zoek-API van Marktplaats kent die advertenties wél. Zoeken op de
    titel binnen het aanbod van deze verkoper levert het echte adres (vipUrl) op,
    en daarmee kunnen we alsnog gewoon de advertentiepagina lezen.

    Mislukt er iets, dan komt er een leeg blok terug en blijft alles bij het
    oude: een gemist kenmerk mag nooit een advertentie kosten.
    """
    adressen = ZOEK_PER_PLATFORM.get(platform)
    if not adressen or not (titel or "").strip():
        return {}
    zoek_url, basis = adressen
    try:
        async with httpx.AsyncClient(timeout=20, follow_redirects=True,
                                     headers={"User-Agent": UA}) as client:
            nummer = await _verkopersnummer(db, user_id, platform, client, zoek_url)
            if not nummer:
                return {}
            advertentie = await zoek_een_titel(client, nummer, titel, zoek_url, basis)
    except Exception as e:  # noqa: BLE001
        logger.warning("mp_enrich: advertentie niet opgezocht (%s): %s", titel[:40], e)
        return {}
    url = (advertentie or {}).get("url") or ""
    if not url:
        logger.info("mp_enrich: '%s' niet teruggevonden bij verkoper", titel[:40])
        return {}
    return await advertentie_kenmerken(url)


def _rubriek_uit_zoekantwoord(data: dict, doel: str) -> dict | None:
    """De rubriek van advertentie `doel` uit één zoekantwoord.

    None als deze advertentie niet in dit antwoord zit — dat is geen uitspraak
    over de advertentie, alleen over dit antwoord. Een leeg blok als ze er wél
    in zit maar het rubriekenblok haar categorie niet kent: dan is er niets te
    volgen en mag er niet half geraden worden.
    """
    for l in (data.get("listings") or []):
        if re.sub(r"\D", "", str(l.get("itemId") or "")) != doel:
            continue
        l2 = l.get("categoryId")
        rubrieken = next((f.get("categories") or [] for f in (data.get("facets") or [])
                          if f.get("key") == "RelevantCategories"), [])
        per_id = {c.get("id"): c for c in rubrieken}
        sub = per_id.get(l2) or {}
        l1 = sub.get("parentId")
        if not (isinstance(l2, int) and isinstance(l1, int)):
            return {}
        return {"l1": l1, "l1_naam": (per_id.get(l1) or {}).get("label") or "",
                "l2": l2, "l2_naam": sub.get("label") or ""}
    return None


async def rubriek_op_advertentienummer(client: httpx.AsyncClient, verkoper_id: int,
                                      titel, nummer, zoek_url: str = ZOEK,
                                      uitleg: dict | None = None) -> dict:
    """De rubriek waar deze verkoper deze advertentie ZELF in heeft gezet.

    WAAROM DIT ER IS (13-09-2026, Egbert Brouwer / Papa's Plectrums). Hij zette
    34 miniatuurgitaartjes klaar voor 2dehands en er ging er niet één online:
    2dehands vraagt geld in Gitaren | Elektrisch, Akoestisch en Bas. Op
    Marktplaats staan precies die artikelen in Verzamelen | Muziek, Artiesten en
    Beroemdheden, gekozen door hemzelf. Onze import had de rubriek uit de titel
    geraden. Gemeten over zijn hele voorraad: van 5.533 artikelen had er maar
    947 bij ons dezelfde rubriek als op Marktplaats; 2.377 buttons en patches
    zouden op 2dehands als damesblouse zijn geplaatst.

    Gezocht wordt binnen het aanbod van de verkoper, en er telt alleen de
    advertentie met precies ons advertentienummer. Een gelijkende titel is geen
    bewijs: bij hem staan honderden bijna gelijke titels naast elkaar. Marktplaats
    zet de hoofdrubriek niet in de advertentie zelf, wel in het rubriekenblok van
    hetzelfde antwoord (`RelevantCategories`, met `parentId`).

    Een leeg blok als er gezocht is en het niet zeker is; half raden is precies
    wat dit oplost. None als er niet gezocht kón worden (storing): dat is geen
    antwoord, en de aanroeper hoort het dan later opnieuw te proberen.

    "Gezocht" is meer dan "de vraag gaf HTTP 200" (14-09-2026). Marktplaats
    antwoordt onder druk met een keurige 200 en een LEGE lijst. Dat is geen
    "deze advertentie bestaat niet", en het als antwoord aannemen kostte Egbert
    vijftig zoekertjes: ze kregen het stempel "staat niet op Marktplaats" en
    gingen daarna met de geraden, betalende gitaarrubriek de deur uit. Er is dus
    pas gezocht als we werkelijk advertenties van deze verkoper terugkregen.
    """
    doel = re.sub(r"\D", "", str(nummer or ""))
    # Eén titel of meerdere: de advertentie draagt op Marktplaats de titel
    # waarmee ze daar geplaatst is, en dat hoeft niet de titel in de voorraad te
    # zijn. Zie de aanroeper in jobs.py.
    losse = [titel] if isinstance(titel, str) or titel is None else list(titel)
    schone = []
    for t in losse:
        s = " ".join(html.unescape(str(t or "")).split())
        if s and s not in schone:
            schone.append(s)
    if not doel or not schone:
        return {}
    iets_gezien = False
    # Tweede vraag met alleen de eerste woorden: Admarkt schrijft titels soms
    # net anders terug dan wij ze bewaren, en dan vindt de hele titel niets.
    vragen = []
    for schoon in schone:
        # Zonder leestekens (28-10-2026, Egbert): "The Stone Roses -Elephant Stone"
        # vond niets, "Stone Roses Elephant Stone" wel. Een gevonden-niet gold als
        # "staat niet op Marktplaats" en het zoekertje op 2dehands ging dan met de
        # geraden rubriek de deur uit.
        kaal = " ".join(re.sub(r"[^\w\s]", " ", schoon).split())
        for v in (schoon[:80], " ".join(schoon.split()[:4]),
                  kaal[:80], " ".join(kaal.split()[:4])):
            if v and v not in vragen:
                vragen.append(v)
    for vraag in vragen:
        try:
            data = await _json(client, zoek_url, {
                "query": vraag, "limit": 100, "offset": 0, "sellerIds[]": verkoper_id})
        except Exception as e:  # noqa: BLE001
            logger.warning("mp_enrich: rubriek niet opgezocht (%s): %s", vraag[:40], e)
            continue
        iets_gezien = iets_gezien or bool(data.get("listings"))
        uit = _rubriek_uit_zoekantwoord(data, doel)
        if uit is not None:
            return uit
    # DE TITEL IS NIET DE BRON — DE VERKOPER IS DAT (19-09-2026).
    #
    # Zoeken op titel binnen het eigen aanbod vindt niets zodra de advertentie
    # op Marktplaats ANDERS heet dan bij ons. Dat is geen randgeval maar de
    # regel: wij plaatsen met een vertaalde titel en bewaren de brontitel. Bij
    # Daniel stond "(1367) Witte Columbia fleecejas" op Marktplaats terwijl er
    # met "(1367) White Columbia Fleece Jacket" werd gezocht — nul resultaten,
    # dat leest als een storing, en het bijbehorende zoekertje op 2dehands bleef
    # daarom staan. Gemeten: vier van zulke opdrachten bij één klant wachtten
    # gemiddeld 381 minuten voordat het geduld op was.
    #
    # Deze ronde vraagt geen titel maar de eigen advertenties van de verkoper,
    # nieuwste eerst. Een advertentie die net geplaatst is staat daar bovenaan,
    # dus wat wij zojuist online zetten vinden we hier altijd terug, hoe het
    # ook heet. Alleen bevestigen: vinden we hem hier niet, dan zegt dat niets
    # (bij meer dan honderd advertenties kan een oudere buiten deze pagina
    # vallen) en blijft de uitkomst hieronder staan zoals ze was.
    try:
        data = await _json(client, zoek_url, {
            "limit": PAGINA, "offset": 0, "sellerIds[]": verkoper_id})
    except Exception as e:  # noqa: BLE001
        logger.warning("mp_enrich: eigen advertenties niet opgehaald voor %s: %s", doel, e)
    else:
        uit = _rubriek_uit_zoekantwoord(data, doel)
        if uit is not None:
            logger.info("mp_enrich: rubriek van %s gevonden in de eigen lijst, "
                        "niet op titel", doel)
            return uit
        # Zijn eigen advertenties kwamen gewoon terug, alleen deze zat er niet
        # bij. Dat is geen uitspraak over het artikel (dus nog steeds None), maar
        # wel over de zoekfunctie: die werkt. De aanroeper hoeft dan niet de hele
        # wachtrij van deze verkoper op storingsrust te zetten (jobs.py,
        # _NIET_GEVONDEN_RUST). Een lege lijst telt hier niet: zie 14-09 hierboven.
        if uitleg is not None and data.get("listings"):
            uitleg["zoekfunctie_werkt"] = True
    return {} if iets_gezien else None


async def rubriek_van_eigen_advertentie(db, user_id: str, titel, nummer,
                                        uitleg: dict | None = None) -> dict | None:
    """`rubriek_op_advertentienummer` voor een verkoper van wie we het
    verkopersnummer nog moeten achterhalen. None als er niet gezocht kon worden.

    `titel` mag één titel zijn of meerdere: de titel waarmee de advertentie op
    Marktplaats staat is niet altijd de titel die wij in de voorraad bewaren."""
    zoek_url, _ = ZOEK_PER_PLATFORM["marktplaats"]
    try:
        async with httpx.AsyncClient(timeout=20, follow_redirects=True,
                                     headers={"User-Agent": UA}) as client:
            verkoper = await _verkopersnummer(db, user_id, "marktplaats", client, zoek_url)
            if not verkoper:
                # None en geen leeg blok (14-09-2026). Een leeg blok betekent bij
                # de aanroeper "dit artikel staat niet op Marktplaats", en dat
                # weten we hier juist niet: we konden niet eens vaststellen wie de
                # verkoper is. Dat verschil kostte Egbert vijftig zoekertjes.
                # Over twee minuten opnieuw zoeken in plaats van na zes uur, want
                # een storing ziet er hier precies zo uit.
                _VERKOPERNUMMERS[(user_id, "marktplaats")] = (
                    None, time.monotonic() - _NUMMER_GELDIG + 120)
                return None
            return await rubriek_op_advertentienummer(client, verkoper, titel, nummer, zoek_url,
                                                      uitleg=uitleg)
    except Exception as e:  # noqa: BLE001 — een gemiste rubriek mag nooit iets breken
        logger.warning("mp_enrich: rubriek van advertentie %s niet opgehaald: %s", nummer, e)
        return None


async def volledige_advertentie(client: httpx.AsyncClient, url: str) -> dict:
    """Alles wat één advertentiepagina prijsgeeft, in één ophaalronde."""
    ruwe = await _pagina(client, url)
    if not ruwe:
        return {}
    k = _kenmerken_uit_html(ruwe)
    return {
        "description": _tekst_uit_html(ruwe),
        "photo_urls": _fotos_uit_html(ruwe),
        "brand": k.get("merk", ""),
        "size": _onze_maat(k.get("maat") or k.get("kledingmaat") or ""),
        "color": k.get("kleur", ""),
        "condition": _onze_conditie(k.get("conditie") or k.get("staat") or ""),
        "mp_category": categorie_uit_html(ruwe),
    }


async def categorie_van_advertentie(url: str) -> dict:
    """De echte Marktplaats-categorie van één advertentie, of een leeg blok."""
    return (await advertentie_kenmerken(url)).get("mp_category") or {}


def _is_afgekapt(kort: str, lang: str) -> bool:
    """Is `kort` het begin van `lang`, afgezien van witruimte?

    Alleen dan mogen we de opgeslagen omschrijving vervangen: het is dezelfde
    tekst, alleen korter. Wijkt hij inhoudelijk af, dan heeft de verkoper hem
    zelf aangepast en blijft hij staan.
    """
    def plat(t: str) -> str:
        return re.sub(r"\s+", " ", str(t or "")).strip().lower()

    k, l = plat(kort), plat(lang)
    if not k:
        return True
    # Marktplaats zet zelf soms een beletselteken achter een ingekorte tekst.
    k = k.rstrip(". \u2026")
    return bool(k) and l.startswith(k[: max(1, len(k) - 3)])


async def _eigen_kopie(fotos: list[str], user_id: str | None) -> list[str]:
    """De foto's van de advertentiepagina, gekopieerd naar onze eigen opslag.

    WAAROM (25-10-2026, 0b28c1ce). De import kopieert het omslagplaatje uit de
    zoeklijst; daarna zette deze aanvulstap de hele reeks eroverheen met de kale
    adressen van images.marktplaats.com. Gemeten: alle 74 artikelen van haar
    import van 24-10 die op Marktplaats-adressen stonden, kregen bij de import
    één eigen foto en hier de reeks. Zo'n adres gaat dood zodra de advertentie
    vervangen of weggehaald wordt, en dan is het artikel nergens meer te plaatsen.
    Wat niet te kopiëren is houdt zijn bronadres (mirror_photos laat niets
    vallen); de inhaalronde in services/mp_fotos_inhalen pakt dat later op.
    """
    if not fotos or not user_id:
        return fotos
    from backend.services.photo_mirror import mirror_photos
    return await mirror_photos(fotos, user_id)


async def vul_item_aan_uit_advertentie(db, item: dict, url: str) -> dict:
    """Eén item bijwerken met wat er op zijn eigen advertentiepagina staat.

    Bedoeld voor het moment vlak voor een herplaatsing: de advertentie staat dan
    nog online, dus alles wat het item mist (omschrijving, de rest van de foto's,
    merk, maat, kleur, staat) is daar gewoon te lezen. Zonder deze stap wordt een
    geïmporteerde advertentie — die uit de zoeklijst komt en dus alleen titel,
    prijs en het omslagplaatje meekreeg — verwijderd en daarna geweigerd door het
    plaatsformulier, dat een omschrijving eist.

    Vult NOOIT iets dat al gevuld is, en schrijft niets als de pagina niets
    prijsgeeft. Geeft het bijgewerkte item terug.
    """
    if not (url or "").strip():
        return item
    try:
        async with httpx.AsyncClient(timeout=30, headers={"User-Agent": UA},
                                     follow_redirects=True) as client:
            gevonden = await volledige_advertentie(client, url)
    except Exception as e:  # noqa: BLE001 — een mislukte aanvulling mag niets breken
        logger.warning("mp_enrich: aanvullen vanaf %s mislukt: %s", url, e)
        return item
    if not gevonden:
        return item

    patch: dict = {}
    tekst = (gevonden.get("description") or "").strip()
    huidig = str(item.get("description") or "").strip()
    if tekst and not huidig:
        patch["description"] = tekst
    elif tekst and len(tekst) > len(huidig) and _is_afgekapt(huidig, tekst):
        # DE TEKST DIE WE HEBBEN IS EEN AFGEKAPTE VERSIE VAN DEZELFDE TEKST.
        #
        # Dat gebeurde door onze eigen 4000-tekengrens en door de zoeklijst van
        # Marktplaats, die alleen het begin meegeeft. Gevolg: advertenties
        # zonder artikelnummer, zonder verzendkosten, zonder de winkeluitleg
        # onderaan (Jaap, Zilverwebsite, 28-08-2026). We vullen alleen aan als
        # wat wij hebben letterlijk het begin is van wat er op de pagina staat;
        # een tekst die de verkoper zelf heeft aangepast blijft dus staan.
        patch["description"] = tekst
    fotos = gevonden.get("photo_urls") or []
    # Meer foto's dan we hebben is altijd winst: de advertentiepagina toont de
    # hele reeks, de zoeklijst waar de import uit komt alleen het omslagplaatje.
    if len(fotos) > len(item.get("photo_urls") or []):
        fotos = await _eigen_kopie(fotos, item.get("user_id"))
        if len(fotos) > len(item.get("photo_urls") or []):
            patch["photo_urls"] = fotos
    for veld in ("brand", "size", "color", "condition"):
        waarde = str(gevonden.get(veld) or "").strip()
        if waarde and not str(item.get(veld) or "").strip():
            patch[veld] = waarde
    if not patch:
        return item
    try:
        await naast_de_lus(lambda: db.table("items").update(patch)
                           .eq("id", item["id"]).execute())
    except Exception as e:  # noqa: BLE001
        logger.warning("mp_enrich: item %s bijwerken mislukt: %s", item.get("id"), e)
        return item
    logger.info("mp_enrich: item %s aangevuld vanaf de advertentiepagina (%s)",
                item.get("id"), ", ".join(sorted(patch)))
    return {**item, **patch}


async def volledige_omschrijving(client: httpx.AsyncClient, url: str) -> str:
    """De volledige tekst van één advertentiepagina.

    Marktplaats gaat bij veel aanvragen achter elkaar over op 403. Dat is geen
    fout in de advertentie maar een verzoek om rustiger aan te doen, dus wachten
    en opnieuw proberen is het juiste antwoord. Gemeten: zonder deze herkansing
    kwamen 52 van 240 teksten niet binnen.
    """
    return _tekst_uit_html(await _pagina(client, url))


async def _pagina(client: httpx.AsyncClient, url: str, offline_ook: bool = False) -> str:
    """De ruwe HTML van één advertentiepagina, met dezelfde beleefde herkansing.

    `offline_ook`: ook de pagina van een verlopen of weggehaalde advertentie
    (HTTP 410) teruggeven. Die toont nog steeds haar eigen rubriek; zie
    advertentie_kenmerken.
    """
    for poging in range(4):
        try:
            r = await client.get(url, headers={"Accept": "text/html"})
            if r.status_code in (403, 429, 503):
                await asyncio.sleep(3 * (poging + 1))
                continue
            if r.status_code == 410 and offline_ook:
                return r.text
            if r.status_code != 200:
                return ""
            return r.text
        except Exception as e:  # noqa: BLE001
            logger.warning("mp_enrich: advertentiepagina mislukt (%s): %s", url, e)
            await asyncio.sleep(2)
    return ""


async def _in_batches(taken: list, worker, deadline: float):
    """`worker` op elk item toepassen, in hapjes van TEGELIJK tegelijk, en
    stoppen zodra de deadline verstreken is — met wat nog niet is gedaan als
    tweede resultaat, zodat de aanroeper dat gewoon laat liggen voor de
    volgende keer in plaats van de verbinding te laten timen."""
    resultaten = []
    i = 0
    while i < len(taken):
        if time.monotonic() > deadline:
            break
        stuk = taken[i:i + TEGELIJK]
        resultaten.extend(await asyncio.gather(*(worker(x) for x in stuk)))
        i += TEGELIJK
    return resultaten, taken[i:]


# Waar de vorige ronde voor deze verkoper ophield. Alleen in het geheugen: na
# een herstart begint iedereen weer vooraan, en dat is precies goed — vooraan
# staat het werk dat er het meest toe doet.
_beurt_per_verkoper: dict[str, int] = {}


def _mist_iets(r: dict) -> bool:
    """Valt er op dit item nog iets aan te vullen?

    Niet alleen prijs en tekst. Een geïmporteerde advertentie kwam ook binnen
    met één foto en zonder merk of maat, en juist dat blokkeert publiceren naar
    Marktplaats en 2dehands. Het staat allemaal op dezelfde advertentiepagina
    die we hier tóch al ophalen.

    Merk en maat tellen alleen mee waar Marktplaats er ook om vraagt. In de tak
    muziek, antiek, sieraden, games, wonen en electronics doet hij dat niet, en
    daar hebben de artikelen ze dus ook nooit. Zonder die uitzondering stond
    Egberts hele voorraad van 5.533 miniatuurgitaren eeuwig als "nog aan te
    vullen" te boek, terwijl er 11 iets misten (gemeten 03-09-2026) — en werd
    diezelfde voorraad elke ronde opnieuw langs de openbare zoekpagina van
    Marktplaats gehaald. Zie _is_non_clothing in backend/services/crosslist.py.
    """
    from backend.services.crosslist import _is_non_clothing
    kleding = not _is_non_clothing(r)
    return (not r.get("heeft_tekst")
            or not r.get("price")
            or len(r.get("photo_urls") or []) <= 1
            or (kleding and not str(r.get("brand") or "").strip())
            or (kleding and not str(r.get("size") or "").strip()))


def _urgentie(r: dict) -> tuple:
    """Wat blokkeert het meest? Dat gaat voor.

    Zonder omschrijving kán een advertentie helemaal niet geplaatst worden — het
    plaatsformulier van Marktplaats en 2dehands weigert hem. Zonder prijs
    evenmin. Een ontbrekend merk of een ontbrekende maat is vervelend, maar
    houdt niemand tegen. False sorteert vóór True, dus wat ontbreekt staat
    vooraan.
    """
    return (bool(r.get("heeft_tekst")),
            bool(r.get("price")),
            len(r.get("photo_urls") or []) > 1)


def _deze_ronde(open_: list, user_id: str, maximaal: int) -> list:
    """Welke van de openstaande items pakken we deze ronde?

    WAAROM DIT NIET GEWOON `open_[:maximaal]` IS (01-09-2026, Amanda Haas)
    Dat stond er, en daardoor deed deze ronde bij haar sinds 29-08 elk kwartier
    exact niets. Nagemeten aan haar echte voorraad: 459 van haar 479 items
    tellen als "mist iets", want ze verkoopt brocante — geen merk, geen maat, en
    die twee velden komen ook nooit meer. Van de eerste 150 uit die lijst had
    er niet één een lege omschrijving; het eerste item zónder tekst stond op
    plek 150, één plaats achter de afkapstreep. Elke ronde opnieuw. Haar 200
    teksten stonden dus achter een muur van 150 items die allang klaar waren,
    en dezelfde muur zat voor de knop "Fill from Marktplaats", die precies
    hetzelfde lijstje afkapt.

    Twee regels, en de tweede is de belangrijkste:

    1. Wat publiceren blokkeert gaat voor (`_urgentie`): eerst de items zonder
       tekst, dan zonder prijs, dan met één foto, dan de rest.
    2. En daarna schuift de startplek elke ronde op. Zonder dat kan een kop van
       items die om wat voor reden dan ook nooit te vullen is — advertenties die
       van Marktplaats verwijderd zijn, bijvoorbeeld — de rest van de lijst
       alsnog eeuwig vasthouden. Dat is dezelfde fout in een nieuw jasje. Nu
       krijgt iedereen gegarandeerd binnen een paar rondes een beurt.
    """
    op_volgorde = sorted(open_, key=_urgentie)
    if not maximaal or len(op_volgorde) <= maximaal:
        _beurt_per_verkoper.pop(user_id, None)
        return op_volgorde
    start = _beurt_per_verkoper.get(user_id, 0) % len(op_volgorde)
    _beurt_per_verkoper[user_id] = (start + maximaal) % len(op_volgorde)
    # Rondom doorlopen, zodat een lading die over het einde heen valt niet
    # halfleeg terugkomt.
    return (op_volgorde + op_volgorde)[start:start + maximaal]


async def _kanaal_per_item(db, ids: list[str]) -> dict[str, set[str]] | None:
    """Op welk kanaal staat elk van deze artikelen?

    WAAROM DIT ER IS (07-09-2026, De Juiste Toon): "waarom vult hij de
    omschrijving niet automatisch in?" Nagemeten op zijn echte voorraad: 197
    artikelen zonder tekst, waarvan er 194 een 2dehands-advertentie hebben en 8
    een Marktplaats-advertentie. Deze module zocht uitsluitend op
    marktplaats.nl. De aanvulronde vond dus 0 van de 20 dringendste artikelen
    terug ("0 van 20 items teruggevonden", gemeten in de echte ronde) en die
    stonden sinds de import van 05-09 onaangeroerd: aangemaakt en gewijzigd op
    dezelfde seconde.

    Erger nog: de ronde raakte er helemaal door verstopt. De artikelen zonder
    tekst staan vooraan (`_urgentie`), dus de hele beurt ging op aan zoeken naar
    2dehands-advertenties op Marktplaats, en zijn acht Marktplaats-artikelen
    kwamen daardoor óók nooit aan de beurt.

    Geeft None terug als het lezen mislukt. Dat is iets anders dan een lege
    uitkomst: bij een leesfout mag een ronde voor een ander kanaal dan het
    standaardkanaal niet doorgaan, want dan zou hij op goed geluk het verkeerde
    aanbod afzoeken.
    """
    if not ids:
        return {}
    uit: dict[str, set[str]] = {}
    for i in range(0, len(ids), IN_BROK):
        stuk = ids[i:i + IN_BROK]
        try:
            gehaald = await naast_de_lus(
                lambda s=stuk: db.table("listings").select("item_id,platform")
                .in_("item_id", s).execute())
            for r in (gehaald.data or []):
                if r.get("item_id") and r.get("platform"):
                    uit.setdefault(r["item_id"], set()).add(r["platform"])
        except Exception as e:  # noqa: BLE001
            logger.warning("mp_enrich: kon het kanaal van de artikelen niet lezen: %s", e)
            return None
    return uit


async def _eigen_advertenties(db, ids: list[str], platform: str) -> dict[str, set[str]]:
    """item_id -> de advertentienummers die dit artikel zelf op `platform` heeft.

    Daarmee vinden we bij titelgenoten (twee sieraden met dezelfde titel) de
    advertentie van het artikel zelf terug in plaats van die van zijn tweeling.
    Leesfout: leeg, dan valt de ronde terug op de strenge titelregel."""
    uit: dict[str, set[str]] = {}
    for i in range(0, len(ids), IN_BROK):
        stuk = ids[i:i + IN_BROK]
        try:
            gehaald = await naast_de_lus(
                lambda s=stuk: db.table("listings")
                .select("item_id,platform,platform_listing_id")
                .in_("item_id", s).execute())
        except Exception as e:  # noqa: BLE001
            logger.warning("mp_enrich: eigen advertentienummers niet gelezen: %s", e)
            continue
        for r in (gehaald.data or []):
            if r.get("platform") == platform and r.get("item_id") and r.get("platform_listing_id"):
                uit.setdefault(r["item_id"], set()).add(str(r["platform_listing_id"]))
    return uit


async def kanaal_met_meeste_gaten(db, user_id: str) -> str:
    """Welk kanaal moet deze beurt aan de beurt komen?

    Eén ronde doet één kanaal, want elk kanaal kost het volle tijdsbudget en
    twee achter elkaar loopt tegen de harde grens van Cloudflare aan. De keuze
    valt op het kanaal waar de meeste artikelen zónder omschrijving staan: dat
    is wat publiceren blokkeert. Zijn er nergens lege teksten, dan blijft het
    het standaardkanaal en verandert er niets aan hoe het altijd al ging.
    """
    try:
        leeg = await naast_de_lus(lambda: fetch_all(
            lambda: db.table("items").select("id").eq("user_id", user_id)
            .or_("description.is.null,description.eq.")))
    except Exception as e:  # noqa: BLE001
        logger.warning("mp_enrich: kon de lege teksten niet tellen: %s", e)
        return STANDAARD_KANAAL
    ids = [r["id"] for r in (leeg or []) if r.get("id")]
    if not ids:
        return STANDAARD_KANAAL
    kanalen = await _kanaal_per_item(db, ids)
    if not kanalen:
        return STANDAARD_KANAAL
    telling: dict[str, int] = {}
    for van_item in kanalen.values():
        for kanaal in van_item:
            if kanaal in ZOEK_PER_PLATFORM:
                telling[kanaal] = telling.get(kanaal, 0) + 1
    if not telling:
        return STANDAARD_KANAAL
    return max(telling.items(), key=lambda kv: kv[1])[0]


async def verrijk(db, user_id: str, schrijf: bool = True,
                 maximaal: int = 0, melden=None,
                 platform: str = STANDAARD_KANAAL,
                 budget_seconden: float = BUDGET_SECONDEN) -> dict:
    """Vul prijs en omschrijving aan voor items die ze missen.

    Overschrijft nooit: een prijs of tekst die de verkoper zelf heeft ingevuld
    blijft staan. Alleen lege velden worden gevuld.

    `platform` zegt waar gezocht wordt: marktplaats.nl of 2dehands.be. Dezelfde
    zoekfunctie, hetzelfde soort advertentiepagina, alleen een ander adres.
    Alleen artikelen die op dát kanaal een advertentie hebben doen mee; zie
    `_kanaal_per_item` voor waarom dat nodig is.

    Werkt binnen een tijdsbudget (BUDGET_SECONDEN): Cloudflare knipt een
    verzoek van meer dan ~100 seconden zelf af met een 524, en dat gaf de
    verkoper een kale foutpagina terwijl er niets mis was. Wat binnen het
    budget niet af komt, blijft gewoon openstaan — de knop op het scherm roept
    deze functie net zo vaak aan tot alles gedaan is.
    """
    start = time.monotonic()
    deadline = start + budget_seconden
    zoek_url, basis = ZOEK_PER_PLATFORM.get(platform, ZOEK_PER_PLATFORM[STANDAARD_KANAAL])
    # De startplek van de vorige ronde is per kanaal, anders schuift de ene
    # ronde de teller op voor de andere. Voor het standaardkanaal blijft de
    # sleutel de kale user_id, zodat er niets verandert aan wat er al draaide.
    beurt_sleutel = user_id if platform == STANDAARD_KANAAL else f"{user_id}@{platform}"

    def zeg(tekst):
        logger.info("mp_enrich: %s", tekst)
        if melden:
            try:
                melden(tekst)
            except Exception:  # noqa: BLE001
                pass

    # fetch_all, NIET .limit(10000). PostgREST geeft er stilzwijgend hooguit
    # 1.000 terug, hoe hoog je de limiet ook zet. Bij Egbert Brouwer (2.135
    # items, 557 zonder prijs of tekst) betekende dat: deze functie zag alleen
    # de eerste 1.000 items, vond daarin 5 openstaande, zocht op díe 5 titels
    # naar zijn verkopersnummer, vond niets, en meldde "could not find your
    # adverts on Marktplaats" — terwijl zijn advertenties er gewoon stonden.
    # `description` ZIT HIER BEWUST NIET BIJ (31-08-2026).
    # Dat is de dikste kolom die we hebben — een volledige advertentietekst,
    # vaak enkele kilobytes. Deze ronde draait elk kwartier, en van die hele
    # tekst werd hieronder maar één ding gevraagd: is hij leeg, ja of nee. Bij
    # Egbert (2.135 items) betekende dat elk kwartier megabytes ophalen om een
    # vinkje te zetten. Opgeteld over een maand is dat een flinke hap uit het
    # verkeer dat Supabase op 31-08-2026 deed besluiten het hele project op slot
    # te zetten — waarna de site voor iedereen plat lag.
    #
    # Dus: de lijst zonder tekst, en apart de vraag WELKE items er een hebben.
    # Dat tweede antwoord is een rij id's en kost vrijwel niets. De echte tekst
    # halen we verderop alleen op voor de handvol items die we deze ronde ook
    # daadwerkelijk aanpakken — daar is hij wél nodig (zie `_is_afgekapt`).
    rijen = await naast_de_lus(lambda: fetch_all(
        lambda: db.table("items")
        .select("id,title,price,photo_urls,brand,size,color,condition,category")
        .eq("user_id", user_id)))

    # Bewust dezelfde filter als `_verkopers_met_gaten` verderop in dit bestand,
    # die al maanden in productie draait: vraag wie er GEEN tekst heeft. Een
    # nieuwe, ongeteste negatie hier zou bij een verkeerde uitkomst stilzwijgend
    # de verkeerde advertenties aanpakken.
    try:
        zonder_tekst = {r["id"] for r in (await naast_de_lus(lambda: fetch_all(
            lambda: db.table("items").select("id")
            .eq("user_id", user_id)
            .or_("description.is.null,description.eq."))))}
    except Exception as e:  # noqa: BLE001
        # Bij twijfel doen alsof iedereen tekst heeft. Dan doet deze ronde niets
        # in plaats van 2.000 advertenties onnodig van Marktplaats te trekken.
        logger.warning("mp_enrich: kon niet zien wie tekst mist (%s) — ronde overgeslagen", e)
        zonder_tekst = set()
    for r in rijen:
        r["heeft_tekst"] = r["id"] not in zonder_tekst

    kandidaten = [r for r in rijen if _mist_iets(r)]
    kanalen = await _kanaal_per_item(db, [r["id"] for r in kandidaten])
    if kanalen is None:
        # Niet te achterhalen waar de advertenties staan. Op het standaardkanaal
        # doen we het dan zoals vroeger; voor een ander kanaal stoppen we, want
        # dat zou blind het verkeerde aanbod afzoeken.
        if platform != STANDAARD_KANAAL:
            uit_vroeg = {"items": len(rijen), "te_doen": 0, "gevonden": 0,
                         "prijs": 0, "omschrijving": 0, "geen_tekst": 0, "fotos": 0,
                         "kenmerken": 0, "verkoper_id": None, "platform": platform,
                         "reden": "could not tell which adverts live on this marketplace"}
            return uit_vroeg
    else:
        # Van een artikel zonder advertentierij weten we het kanaal niet. Dat
        # doet in élke ronde mee, niet alleen in de standaardronde: gemeten
        # 07-09-2026 stonden twee van zijn overgebleven artikelen zonder tekst
        # gewoon live op 2dehands terwijl er bij ons geen advertentierij bij
        # hoorde, en die zouden op Marktplaats eeuwig onvindbaar blijven. De
        # kosten zijn begrensd: de 2dehands-ronde start alleen bij een verkoper
        # die aantoonbaar 2dehands-advertenties heeft.
        kandidaten = [r for r in kandidaten
                      if platform in kanalen.get(r["id"], set())
                      or not kanalen.get(r["id"])]
    open_ = _deze_ronde(kandidaten, beurt_sleutel, maximaal)

    # Nu pas de echte teksten, en alleen van wat we aanpakken. `_is_afgekapt`
    # verderop vergelijkt de tekst die wij hebben met die op de advertentie, dus
    # voor déze rijen is de inhoud wél nodig.
    if open_:
        ids = [r["id"] for r in open_]
        teksten: dict = {}
        for i in range(0, len(ids), IN_BROK):
            stuk = ids[i:i + IN_BROK]
            try:
                gehaald = await naast_de_lus(
                    lambda s=stuk: db.table("items").select("id,description")
                    .in_("id", s).execute())
            except Exception as e:  # noqa: BLE001
                logger.warning("mp_enrich: teksten niet opgehaald: %s", e)
                continue
            for r in (gehaald.data or []):
                teksten[r["id"]] = r.get("description")
        for r in open_:
            r["description"] = teksten.get(r["id"])
    uit = {"items": len(rijen), "te_doen": len(open_), "gevonden": 0,
           "prijs": 0, "omschrijving": 0, "geen_tekst": 0, "fotos": 0, "kenmerken": 0,
           "verkoper_id": None, "platform": platform, "reden": ""}
    if not open_:
        uit["reden"] = "nothing to do"
        return uit

    # Voor het zóeken van het verkopersnummer gebruiken we titels uit het HELE
    # aanbod, niet alleen uit de items die nog leeg zijn. Die lege items zijn
    # namelijk precies de moeilijke gevallen — als ze makkelijk vindbaar waren,
    # waren ze een ronde eerder al gevuld. En ze staan ook nog eens bij elkaar
    # in de lijst, dus de eerste acht waren vaak acht varianten van hetzelfde
    # onvindbare artikel. Vandaar: eerst de items die al een prijs hebben (die
    # zijn aantoonbaar ooit gematcht), daarna de rest, en verspreid over de
    # hele lijst in plaats van allemaal uit hetzelfde hoekje.
    def _verspreid(rijtje):
        if len(rijtje) <= MAX_TITELPOGINGEN:
            return [r["title"] for r in rijtje if r.get("title")]
        stap = max(1, len(rijtje) // MAX_TITELPOGINGEN)
        return [rijtje[i]["title"] for i in range(0, len(rijtje), stap) if rijtje[i].get("title")]

    gevuld = [r for r in rijen if r.get("price") and r.get("heeft_tekst")]
    zoektitels = _verspreid(gevuld) + _verspreid(open_)

    limiet = httpx.Limits(max_connections=TEGELIJK, max_keepalive_connections=TEGELIJK)
    async with httpx.AsyncClient(timeout=30, headers={"User-Agent": UA},
                                 follow_redirects=True, limits=limiet) as client:
        vid = await zoek_verkoper_id(client, zoektitels, zoek_url=zoek_url)
        uit["verkoper_id"] = vid
        if not vid:
            naam = "2dehands" if platform == "2dehands" else "Marktplaats"
            uit["reden"] = (f"could not find your adverts on {naam} — "
                            "are they still online under the same titles?")
            return uit
        zeg(f"verkoper {vid} gevonden, advertenties ophalen")

        per_id: dict = {}
        adv = await haal_advertenties(client, vid, deadline=deadline,
                                      zoek_url=zoek_url, basis=basis, per_id=per_id)
        zeg(f"{len(adv)} advertenties met een unieke titel")

        # Eerst het eigen advertentienummer, dan pas de titel, en de titel alleen
        # als geen ander artikel van deze verkoper zo heet (zie zoek_een_titel:
        # titelgenoten kregen elkaars foto's en tekst).
        eigen = await _eigen_advertenties(db, [r["id"] for r in open_], platform)
        titels_bij_ons: dict[str, int] = {}
        for r in rijen:
            k = _sleutel(r.get("title"))
            titels_bij_ons[k] = titels_bij_ons.get(k, 0) + 1
        koppels, rest = [], []
        for r in open_:
            eigen_id = next((i for i in sorted(eigen.get(r["id"], ())) if i in per_id), None)
            k = _sleutel(r["title"])
            if eigen_id:
                koppels.append((r, per_id[eigen_id]))
            elif k in adv and titels_bij_ons.get(k, 0) <= 1:
                koppels.append((r, adv[k]))
            else:
                rest.append(r)
        zeg(f"{len(koppels)} van {len(open_)} direct teruggevonden, "
            f"{len(rest)} worden apart opgezocht")

        # De verkoperslijst houdt op bij 5.000. Alles wat daar niet in zat zoeken
        # we alsnog per titel op; dat is trager maar het scheelt de verkoper het
        # met de hand overtikken van honderden advertenties. Wat niet binnen het
        # tijdsbudget past, blijft gewoon "te_doen" en komt de volgende ronde aan
        # de beurt — beter dan de hele aanvraag laten timen.
        if rest:
            async def zoek(item):
                a = await zoek_een_titel(client, vid, item["title"],
                                         zoek_url=zoek_url, basis=basis,
                                         eigen_ids=eigen.get(item["id"]))
                if a and not (eigen.get(item["id"]) and str(a.get("item_id")) in eigen[item["id"]]) \
                        and titels_bij_ons.get(_sleutel(item["title"]), 0) > 1:
                    # Een titelgenoot bij ons en niet zijn eigen nummer: niet raden.
                    a = None
                await asyncio.sleep(0.25)
                return item, a

            # Het per-titel opzoeken mag hooguit de helft van het tijdsbudget
            # opeten. Bij een grote catalogus die elke ronde honderden items in
            # `rest` heeft (foto-aanvullingen die in `open_` blijven staan) at
            # deze stap anders het HELE budget op, waarna de echte verrijkstap
            # hieronder nul items haalde — drie weken lang bij Papa's Plectrums.
            # `rest` staat op dringendheid gesorteerd, dus de items zonder
            # omschrijving worden sowieso als eerste opgezocht.
            zoek_deadline = min(deadline, time.monotonic() + budget_seconden * 0.5)
            gevonden_rest, _ = await _in_batches(rest, zoek, zoek_deadline)
            for item, a in gevonden_rest:
                if a:
                    koppels.append((item, a))

        # Wat publiceren blokkeert eerst. De per-titel opgezochte items
        # (`rest`) zijn hierboven ACHTER de rest aangeplakt, dus zonder deze
        # sortering staat een item zonder omschrijving bij een grote catalogus
        # op plek 3500 en wordt het binnen het tijdsbudget nooit bereikt —
        # precies waarom Papa's Plectrums 11 onpubliceerbare items hield terwijl
        # elke ronde wél duizenden foto-aanvullingen deed (gemeten 06-09-2026).
        # `_urgentie` zet ontbrekende tekst vóór ontbrekende prijs vóór één foto.
        koppels.sort(key=lambda p: _urgentie(p[0]))

        uit["gevonden"] = len(koppels)
        zeg(f"{len(koppels)} van {len(open_)} items teruggevonden")

        gedaan = [0]

        async def een(paar):
            item, a = paar
            patch = {}
            if not item.get("price") and a["price"]:
                patch["price"] = a["price"]
            # Gratis meegekomen in ditzelfde zoekresultaat, dus geen extra
            # ophaalronde. Zie _conditie_correctie.
            patch.update(_conditie_correctie(item, a))
            # Eén ophaalronde per advertentie, en daar komt alles uit: de tekst,
            # de hele fotoreeks en de kenmerken.
            mist_tekst = not str(item.get("description") or "").strip()
            mist_rest = (len(item.get("photo_urls") or []) <= 1
                         or not str(item.get("brand") or "").strip()
                         or not str(item.get("size") or "").strip()
                         or not str(item.get("color") or "").strip()
                         or not str(item.get("condition") or "").strip())
            if (mist_tekst or mist_rest) and a["url"]:
                pagina = await volledige_advertentie(client, a["url"])
                # BEWUST geen terugval op de korte tekst uit de zoekresultaten:
                # die is door Marktplaats afgekapt en stopt middenin een zin.
                # Zo'n halve tekst zou daarna gewoon op Vinted of eBay
                # verschijnen. Liever leeg laten en het melden — leeg blokkeert
                # publiceren, een halve zin niet.
                if mist_tekst and pagina.get("description"):
                    patch["description"] = pagina["description"]
                fotos = pagina.get("photo_urls") or []
                if len(fotos) > len(item.get("photo_urls") or []):
                    # Een proefronde (schrijf=False) zet niets in de opslag.
                    fotos = await _eigen_kopie(fotos, user_id) if schrijf else fotos
                    if len(fotos) > len(item.get("photo_urls") or []):
                        patch["photo_urls"] = fotos
                for veld in ("brand", "size", "color", "condition"):
                    if pagina.get(veld) and not str(item.get(veld) or "").strip():
                        patch[veld] = pagina[veld]
                await asyncio.sleep(0.25)
            gedaan[0] += 1
            if gedaan[0] % 25 == 0:
                zeg(f"{gedaan[0]}/{len(koppels)} verwerkt")
            return item, patch

        verwerkt, _ = await _in_batches(koppels, een, deadline)
        for item, patch in verwerkt:
            if not str(item.get("description") or "").strip() and "description" not in patch:
                uit["geen_tekst"] += 1
            if not patch:
                continue
            if "price" in patch:
                uit["prijs"] += 1
            if "description" in patch:
                uit["omschrijving"] += 1
            if "photo_urls" in patch:
                uit["fotos"] = uit.get("fotos", 0) + 1
            if any(v in patch for v in ("brand", "size", "color", "condition")):
                uit["kenmerken"] = uit.get("kenmerken", 0) + 1
            if schrijf:
                try:
                    (await naast_de_lus(lambda: db.table("items").update(patch).eq("id", item["id"]).execute()))
                except Exception as e:  # noqa: BLE001
                    logger.warning("mp_enrich: opslaan mislukt voor %s: %s", item["id"], e)

    # Heeft deze ronde iets opgeleverd, dan begint de volgende weer vooraan: de
    # kop van de lijst is dan echt het volgende dringende werk. Leverde hij
    # niets op, dan blijft de startplek staan waar `_deze_ronde` hem zette en
    # schuift de volgende ronde door — zo kan een kop die niet te vullen is de
    # rest nooit blijvend tegenhouden.
    if uit["prijs"] or uit["omschrijving"] or uit["fotos"] or uit["kenmerken"]:
        _beurt_per_verkoper.pop(beurt_sleutel, None)
    return uit


# ── Vanzelf aanvullen, zonder dat er iemand op een knop drukt ─────────────
#
# WAAROM DIT ER IS (29-08-2026)
# Bij het importeren haalt de extensie de volledige tekst per advertentie op,
# maar daar zit een harde tijdgrens van vier minuten op (zie VERRIJK_BUDGET_MS in
# extension/background.js — zonder die grens raakte een grote import onderweg
# álles kwijt). Alles wat na die vier minuten komt, komt binnen met alleen titel,
# prijs en foto. Amanda Haas meldde precies dat: "de advertenties zijn wel
# geïmporteerd, maar de teksten niet."
#
# De reparatie bestond al — de knop "Fill from Marktplaats" — maar die moet je
# kennen én zelf indrukken. Een import die half werk aflevert en dan wacht tot de
# verkoper doorheeft dat er nog een knop is, is geen afgeronde import. Deze ronde
# doet hetzelfde werk vanzelf, op de server, zonder browser.
#
# Beleefd blijven bij Marktplaats: één verkoper per ronde, hooguit 150 items, en
# hetzelfde tijdsbudget als de knop. De volgende ronde is de volgende verkoper.
AANVUL_PER_VERKOPER = 150
# Maar NIET hetzelfde tijdsbudget meer (14-10-2026). Op de achtergrond krijgt elk
# verzoek naar Marktplaats een vaste beurt (marktplaats_rem), en in 75 seconden
# passen er dan zo'n achttien: bij een winkel als Egberts niet eens zijn eigen
# advertentielijst. De Cloudflare-grens waar BUDGET_SECONDEN voor is geldt hier
# niet, want er wacht geen browser. De planner draait deze ronde elk kwartier en
# start geen tweede zolang de eerste loopt.
AANVUL_BUDGET_SECONDEN = 600

# Het demo-account staat vol nepadvertenties die niet op Marktplaats bestaan.
# Daarvoor zoeken is puur belasting bij Marktplaats zonder dat er iets te vinden
# valt.
DEMO_ACCOUNT = "00000000-0000-0000-0000-000000000001"

# Waar we gebleven waren. Blijft niet bewaard over een herstart heen, en dat mag:
# de ronde draait elk kwartier, dus na een herstart begint hij gewoon weer
# vooraan en komt iedereen alsnog aan de beurt.
_volgende_verkoper = 0


async def _verkopers_met_gaten(db) -> list[str]:
    """De verkopers die nog items zonder omschrijving OF zonder prijs hebben.

    Alleen verkopers die ooit vanaf Marktplaats of 2dehands hebben geïmporteerd:
    bij de rest staan de advertenties daar niet en zouden we Marktplaats voor
    niets belasten.

    NIET op `platform_credentials` filteren, hoe logisch dat ook klinkt. Gemeten
    29-08-2026: van de acht verkopers met ontbrekende teksten had er precies één
    zo'n rij, en dat was het demo-account. Marktplaats loopt via de extensie in
    de browser van de verkoper, dus er is voor gewone verkopers helemaal geen
    inlogrij op de server. Die filter liet deze ronde dus alleen op het
    demo-account draaien — het tegenovergestelde van de bedoeling. Wat er wél
    staat bij iedereen die geïmporteerd heeft, is zijn importlijst.
    """
    # De prijs hoort hier net zo goed bij als de tekst.
    #
    # WAAROM (01-09-2026, Egbert): dit keek alleen naar een lege omschrijving.
    # Een verkoper bij wie de tekst wél binnenkwam maar de prijs niet, kwam dus
    # nooit aan de beurt — hoeveel items het ook betrof. Nagemeten op de echte
    # database: één account had 185 artikelen zonder prijs die om die reden nooit
    # zijn aangeraakt. Zonder prijs weigert het plaatsformulier de advertentie
    # net zo hard als zonder tekst, dus dat is precies even blokkerend.
    rijen = await naast_de_lus(lambda: fetch_all(
        lambda: db.table("items")
        .select("user_id")
        .or_("description.is.null,description.eq.,price.is.null,price.eq.0")))
    aantal: dict[str, int] = {}
    for r in (rijen or []):
        if r.get("user_id"):
            aantal[r["user_id"]] = aantal.get(r["user_id"], 0) + 1
    if not aantal:
        return []
    # Per verkoper één vraag met count: de importlijst telt tienduizenden rijen,
    # en die allemaal ophalen om er acht namen uit te halen is verspilling.
    def _heeft_geimporteerd(uid: str) -> bool:
        try:
            return bool(db.table("import_candidates").select("id", count="exact")
                        .eq("user_id", uid).in_("platform", ["marktplaats", "2dehands"])
                        .limit(1).execute().count)
        except Exception as e:  # noqa: BLE001 — bij twijfel overslaan
            logger.warning("mp_enrich: kon importlijst van %s niet lezen: %s", uid, e)
            return False

    met_gaten = [u for u in aantal
                 if u != DEMO_ACCOUNT and await naast_de_lus(
                     lambda u=u: _heeft_geimporteerd(u))]
    return sorted(met_gaten, key=lambda u: -aantal[u])


async def vul_ontbrekende_teksten_aan() -> dict:
    """Eén verkoper per ronde bijwerken. Aangeroepen door de planner."""
    global _volgende_verkoper
    from backend.database import get_db

    db = get_db()
    verkopers = await _verkopers_met_gaten(db)
    if not verkopers:
        return {"verkopers": 0, "reden": "niets te doen"}

    # Beurtelings, zodat één verkoper met duizenden items de rest niet blokkeert.
    _volgende_verkoper %= len(verkopers)
    user_id = verkopers[_volgende_verkoper]
    _volgende_verkoper += 1

    kanaal = await kanaal_met_meeste_gaten(db, user_id)
    uit = await verrijk(db, user_id, schrijf=True, maximaal=AANVUL_PER_VERKOPER,
                        platform=kanaal, budget_seconden=AANVUL_BUDGET_SECONDEN)
    logger.info("mp_enrich automatisch: %s op %s -> %s teksten, %s prijzen (van %s open)",
                user_id, kanaal, uit.get("omschrijving"), uit.get("prijs"),
                uit.get("te_doen"))
    return {"verkopers": len(verkopers), "verkoper": user_id, **uit}
