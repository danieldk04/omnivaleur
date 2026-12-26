"""Winkels uit OpenStreetMap als leadbron (12-12-2026): gratis, geen Serper-tegoed.

NL en BE: tweedehands-, antiek- en verzamelwinkels plus winkels met het label
second_hand. E-mail uit de kaart zelf of van de eigen website. Voegt toe aan
`extra_leads`, met reservekopie. Nooit `leadgen_mail.py overzetten`.

    python3 scripts/leadgen_osm.py             # droog: telt alleen
    python3 scripts/leadgen_osm.py --schrijf
"""
from __future__ import annotations

import argparse
import json
import re
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

import httpx

import leadgen_serper as S

QUERY = """
[out:json][timeout:60];
area["ISO3166-1"="{land}"][admin_level=2]->.a;
(
  nwr["shop"="second_hand"](area.a);
  nwr["shop"="antiques"](area.a);
  nwr["shop"="vintage"](area.a);
  nwr["shop"="collector"](area.a);
  nwr["second_hand"="only"]["shop"](area.a);
);
out tags;
"""
SERVERS = ("https://overpass-api.de/api/interpreter",
           "https://overpass.private.coffee/api/interpreter",
           "https://overpass.kumi.systems/api/interpreter")
# Goede doelen, kringloop en wat niet in een doos past.
NIET = re.compile(
    r"kringloop|kringwinkel|leger des heils|rode kruis|oxfam|emmaus|terre des hommes|"
    r"stichting|vzw|meubel|fiets|auto|camper|dorcas|sam sam|kilo ?shop|2switch|"
    r"het ?goed|rataplan|de arm|diaconie|parochie|weggeef|ruilwinkel|speelgoedbank|kledingbank|"
    r"interkerk|woord en daad|woordendaad|kringloper|eco-?shop|revalo|opnieuwenco|opnieuw & co|les3r|"
    r"debiehal|yuman|\btroc|happy-troc|popmart|rezippons|"
    r"cars\b|garage|occasion|motors\b|motoren|caravan|bedrijfswagen|witgoed|"
    r"dress ?for ?success|\bgain\b|gainhelpt", re.I)
# `second_hand=only` staat op de kaart vooral bij autobedrijven (26-12-2026: 38 van
# de 57 nieuwe leads moesten weer weg). Daarom alleen winkelsoorten die in een
# pakket passen; een onbekende soort valt af.
SOORTEN = {"second_hand", "antiques", "vintage", "collector", "clothes", "shoes", "bag",
           "boutique", "fashion", "fashion_accessories", "leather", "jewelry", "watches",
           "books", "comics", "music", "musical_instrument", "video", "video_games",
           "games", "toys", "baby_goods", "model", "art", "gift", "houseware",
           "interior_decoration"}
# Tweede controle, voor een autobedrijf dat als gewone tweedehandswinkel op de kaart
# staat. Pas bij twee verschillende woorden: één ervan komt ook bij goede winkels voor
# (gemeten op 200 sites van eerdere OSM-leads: 9 keer één, nooit twee).
VOERTUIG = re.compile(
    r"\b(?:(occasions)|(autobedrij(?:f|ven))|(auto'?s)|(bedrijfswagens?)|(bestelwagens?)|"
    r"(voertuig(?:en)?)|(garage(?:bedrijf)?)|(apk)|(bouwjaar)|(kilometerstand)|"
    r"(caravans?)|(campers?)|(motorfiets(?:en)?|motoren)|(youngtimers?)|(oldtimers?)|"
    r"(cabrio'?s?)|(witgoed)|(was(?:machines?|drogers?))|(heftrucks?))\b", re.I)


def soort_past(tags: dict) -> bool:
    """Alle soorten van de winkel ("clothes;shoes") moeten in een pakket passen."""
    soorten = [s.strip() for s in (tags.get("shop") or "").lower().split(";") if s.strip()]
    return bool(soorten) and all(s in SOORTEN for s in soorten)


def verkoopt_voertuigen(tekst: str) -> bool:
    return len({m.lastindex for m in VOERTUIG.finditer(tekst)}) >= 2


def haal_winkels() -> list[dict]:
    uit = []
    for land in ("NL", "BE"):
        for poging in range(5):
            url = SERVERS[poging % len(SERVERS)]
            try:
                r = httpx.post(url, data={"data": QUERY.replace("{land}", land)}, timeout=120.0,
                               headers={"User-Agent": "leadgen-client/1.0"})
                r.raise_for_status()
                uit += [{**e.get("tags", {}), "_land": land} for e in r.json().get("elements", [])]
                break
            except Exception as e:  # noqa: BLE001
                print(f"overpass {land} poging {poging + 1}: {type(e).__name__}", flush=True)
                time.sleep(30 * 2 ** poging)
        else:
            print(f"overpass: {land} overgeslagen, later opnieuw draaien")
    if not uit:
        raise SystemExit("OpenStreetMap niet bereikbaar")
    return uit


def domein_van(url: str) -> str:
    return urlparse(url if "//" in url else "//" + url).netloc.lower().replace("www.", "")


def nederlands(tekst: str) -> bool:
    nl = len(re.findall(r"\b(het|een|voor|onze|zijn|niet|wij|ook)\b", tekst))
    fr = len(re.findall(r"\b(le|les|des|nous|pour|vous|est|une)\b", tekst))
    return nl >= 3 and nl > fr


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--schrijf", action="store_true")
    a = ap.parse_args()
    lm = S._env()

    mp = lm._db_lees("mp_leads", []) or []
    dh = lm._db_lees("2dh_leads", []) or []
    ex = lm._db_lees("extra_leads", []) or []
    st = lm._db_lees("mail_state", {}) or {}
    bekend_mail = {(l.get("email") or "").lower() for l in mp + dh + ex} | {k.lower() for k in st}
    bekend_dom = {domein_van(l[v]) for l in mp + dh + ex for v in ("website", "site") if l.get(v)}

    winkels = haal_winkels()
    print(f"{len(winkels)} winkels op de kaart")

    kandidaten = []
    for t in winkels:
        naam = t.get("name", "")
        site = t.get("website") or t.get("contact:website") or t.get("url") or ""
        mail = (t.get("email") or t.get("contact:email") or "").split(";")[0].strip().lower()
        if not naam or not (site or mail) or not soort_past(t) \
                or NIET.search(f"{naam} {site} {mail}"):
            continue
        dom = domein_van(site) if site else ""
        if (dom and (dom in bekend_dom or S.BLOK_DOMEINEN.search(dom))) or mail in bekend_mail:
            continue
        kandidaten.append({"naam": naam, "domein": dom, "mail": mail,
                           "plaats": t.get("addr:city", ""), "land": t["_land"]})
    print(f"{len(kandidaten)} nieuw met website of e-mail")

    def vul(k: dict) -> dict:
        s = S.lees_site(k["domein"]) if k["domein"] else None
        k["systeem"] = s["systeem"] if s else ""
        k["tekst"] = s["tekst"].lower() if s else ""
        k["zichtbaar"] = s["zichtbaar"] if s else ""
        k["mail"] = k["mail"] or (s["email"] if s else "")
        return k

    with ThreadPoolExecutor(8) as pool:
        uit = list(pool.map(vul, kandidaten))

    keuze = []
    for k in uit:
        m = k["mail"]
        if not re.fullmatch(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", m) or S.JUNK_MAIL.search(m):
            continue
        if m in bekend_mail or NIET.search(m) or verkoopt_voertuigen(k["zichtbaar"]):
            continue
        # De mail is Nederlands: een Belgische winkel telt alleen met een Nederlandstalige site.
        if k["land"] == "BE" and not nederlands(k["tekst"]):
            continue
        bekend_mail.add(m)
        keuze.append(k)
    print(f"{len(keuze)} geschikt:", dict(Counter(k["systeem"] or "winkel" for k in keuze)))
    for k in keuze:
        print(" ", k["naam"], "|", k["domein"] or "geen site", "|", k["plaats"])

    if not (a.schrijf and keuze):
        return
    nieuw = []
    for k in keuze:
        site = f"https://{k['domein']}" if k["domein"] else ""
        nieuw.append({"ads": 0, "bron": f"OpenStreetMap {date.today():%d-%m}", "name": k["naam"],
                      "site": site, "email": k["mail"], "ig_url": site, "plaats": k["plaats"],
                      "website": site, "platform": "webshop" if k["systeem"] else "winkel",
                      "je_jullie": "Jullie", "toegevoegd": date.today().isoformat(),
                      "handelsnaam": k["naam"], "shopsysteem": k["systeem"] or "eigen site"})
    kopie = Path.home() / ".omnivaleur" / "backups" / f"extra_leads-voor-osm-{date.today():%d-%m}.json"
    kopie.write_text(json.dumps(ex, ensure_ascii=False))
    lm._db_schrijf("extra_leads", ex + nieuw)
    wacht = len(lm._wachtrij(lm._db_lees("mail_state", {}) or {}, 10 ** 6))
    print(f"geschreven: {len(nieuw)} (extra_leads {len(ex)} -> {len(ex) + len(nieuw)}), wachtrij nu {wacht}")


if __name__ == "__main__":
    main()
