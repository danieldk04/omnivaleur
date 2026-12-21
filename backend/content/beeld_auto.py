"""
Onderwerpbeeld kiezen voor artikelen die niet met de hand in beeld_plan.PLAN staan (15-12-2026).

De ruim 200 andere artikelen krijgen hun beeld uit hun EIGEN gegevens: de platformen in de
slug (crosslisting van X naar Y), de concurrent in de slug (vergelijking), of het onderwerp
(een pictogram per trefwoord) met de eerste zin van de korte samenvatting. Er staat dus nooit
een getal of bewering in een beeld die niet letterlijk uit het artikel komt.

Geeft (scene, params, alt) terug. `alt` is de beschrijving voor zoekmachines en screenreaders,
in de taal van de pagina, en wordt naast het beeld bewaard (scene_hero.schrijf_alt).
"""
from __future__ import annotations

import hashlib
import re

from backend.content.scene_hero import BLUE, INK, MINT, WHITE, _e, _lijnen, _rect, _t, _kop, W, H

PLATFORMEN = {"ebay": "eBay", "shopify": "Shopify", "marktplaats": "Marktplaats", "2dehands": "2dehands",
              "etsy": "Etsy", "vinted": "Vinted", "woocommerce": "WooCommerce"}

CONCURRENTEN = {
    "omnivaleur-vs-oneshop": "OneShop", "best-flyp-alternative-for-crosslisting": "Flyp", "omnivaleur-vs-crosslee": "Crosslee", "omnivaleur-vs-redrip": "Redrip",
    "omnivaleur-vs-crosslist": "Crosslist", "omnivaleur-vs-zenlister": "Zenlister", "best-resylr-alternative": "Resylr",
    "omnivaleur-vs-nifty": "Nifty", "omnivaleur-vs-zipsale": "Zipsale", "omnivaleur-vs-resylr-which-crosslisting-tool-is-better": "Resylr",
    "omnivaleur-vs-flyp-crosslisting": "Flyp", "omnivaleur-vs-vendoo": "Vendoo", "omnivaleur-vs-foxtail": "Foxtail",
    "omnivaleur-vs-export-your-store": "ExportYourStore", "omnivaleur-vs-list-perfectly": "List Perfectly",
    "omnivaleur-vs-fluf-connect": "FLUF Connect", "omnivaleur-vs-relistly": "Relistly", "omnivaleur-vs-sellraze": "SellRaze",
}

# Trefwoord in de slug (of titel) naar pictogram. Volgorde = voorrang.
ICOON_REGELS = [
    ("camera", "camera"), ("furniture", "meubel"), ("jewel", "ring"), ("tool", "gereedschap"), ("gaming", "gamepad"),
    ("toy", "knuffel"), ("action-figure", "knuffel"), ("vinyl", "plaat"), ("board-game", "dobbelsteen"), ("footwear", "schoen"),
    ("shoe", "schoen"), ("boots", "schoen"), ("handbag", "tas"), ("cosmetic", "lippenstift"), ("poster", "lijst"), ("art-and", "lijst"),
    ("decor", "lamp"), ("watch", "horloge"), ("phone", "telefoon"), ("sports", "bal"), ("postcard", "envelop"), ("book", "boek"),
    ("lego", "blokjes"), ("trading-card", "kaarten"), ("thrift", "kleding"), ("streetwear", "kleding"), ("fashion", "kleding"),
    ("clothing", "kleding"), ("designer", "kleding"), ("electronics", "telefoon"), ("collectibles", "kaarten"),
    ("shipping-label", "label"), ("ship-a-parcel", "pakket"), ("shipping-settings", "pakket"), ("delete", "prullenbak"),
    ("clear-drafts", "prullenbak"), ("language", "wereldbol"), ("holiday", "maan"), ("kvk", "badge"), ("tax", "procent"),
    ("vat", "procent"), ("warranty", "weegschaal"), ("return-rights", "weegschaal"), ("business", "badge"), ("register", "badge"),
    ("margin", "grafiek"), ("sell-through", "grafiek"), ("how-many", "grafiek"), ("sell-faster", "grafiek"),
    ("relist", "vernieuwen"), ("source", "vergrootglas"), ("sourcing", "vergrootglas"), ("inventory", "kast"),
    ("same-item-twice", "dubbel"), ("block-a-buyer", "blokkeer"), ("automatic", "vernieuwen"),
]


def _icoon_naam(slug: str) -> str:
    s = slug.lower()
    for sleutel, icoon in ICOON_REGELS:
        if sleutel in s:
            return icoon
    return "pakket"


def _icoon(naam: str, cx: float, cy: float, k1: str, k2: str, k3: str) -> str:
    """Pictogram in een vak van 220 x 220 rond (cx, cy). k1 = hoofdkleur, k2 = accent, k3 = achtergrondkleur."""
    x, y = cx - 110, cy - 110
    R = lambda a, b, w, h, f, r=10: f'<rect x="{x + a}" y="{y + b}" width="{w}" height="{h}" rx="{r}" fill="{f}"/>'
    C = lambda a, b, r, f: f'<circle cx="{x + a}" cy="{y + b}" r="{r}" fill="{f}"/>'
    P = lambda d, f="none", s=None, sw=0: (f'<path d="{d}" transform="translate({x} {y})" fill="{f}"'
                                          + (f' stroke="{s}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"' if s else "") + "/>")
    if naam == "camera":
        return R(10, 60, 200, 130, k1, 22) + R(70, 36, 80, 40, k1, 10) + C(110, 125, 52, k3) + C(110, 125, 34, k2) + C(110, 125, 14, k1)
    if naam == "meubel":
        return R(20, 80, 180, 80, k1, 28) + R(40, 50, 140, 60, k2, 24) + R(30, 150, 16, 36, k1, 5) + R(174, 150, 16, 36, k1, 5)
    if naam == "ring":
        return (C(110, 140, 62, "none") + f'<circle cx="{x + 110}" cy="{y + 140}" r="52" fill="none" stroke="{k1}" stroke-width="20"/>'
                + P("M80 60 L110 20 L140 60 L110 92 Z", k2))
    if naam == "gereedschap":
        return P("M30 190 L120 100", "none", k1, 26) + R(100, 30, 100, 56, k2, 14) + P("M60 160 L90 130", "none", k3, 8)
    if naam == "gamepad":
        return R(10, 70, 200, 100, k1, 50) + R(52, 104, 52, 14, k3, 6) + R(71, 85, 14, 52, k3, 6) + C(150, 104, 11, k2) + C(176, 126, 11, k2)
    if naam == "knuffel":
        return C(50, 50, 28, k1) + C(170, 50, 28, k1) + C(110, 120, 78, k1) + C(86, 108, 9, k3) + C(134, 108, 9, k3) + C(110, 138, 20, k2)
    if naam == "plaat":
        return C(110, 110, 100, k1) + C(110, 110, 62, "none") + f'<circle cx="{x + 110}" cy="{y + 110}" r="62" fill="none" stroke="{k3}" stroke-width="3"/>' + C(110, 110, 34, k2) + C(110, 110, 7, k3)
    if naam == "dobbelsteen":
        return R(30, 30, 160, 160, k1, 30) + "".join(C(a, b, 12, k3) for a, b in ((70, 70), (150, 70), (110, 110), (70, 150), (150, 150)))
    if naam == "schoen":
        return P("M20 150 L20 60 Q70 60 90 100 L190 120 Q210 126 210 150 Z", k1) + R(10, 150, 210, 26, k2, 13) + P("M95 88 L110 70 M115 98 L130 80", "none", k3, 7)
    if naam == "tas":
        return R(30, 80, 160, 110, k1, 20) + P("M75 80 Q75 24 110 24 Q145 24 145 80", "none", k1, 14) + R(90, 112, 40, 28, k2, 8)
    if naam == "lippenstift":
        return R(70, 110, 80, 90, k1, 12) + R(78, 60, 64, 56, k2, 8) + P("M78 66 L142 46 L142 66 Z", k2)
    if naam == "lijst":
        return R(20, 30, 180, 160, k1, 12) + R(42, 52, 136, 116, k3, 4) + P("M52 150 L92 100 L120 130 L142 108 L170 150 Z", k2) + C(150, 84, 10, k2)
    if naam == "lamp":
        return P("M60 30 H160 L190 120 H30 Z", k1) + R(104, 120, 12, 60, k2, 4) + R(70, 178, 80, 14, k2, 7)
    if naam == "horloge":
        return R(70, 6, 80, 50, k2, 10) + R(70, 164, 80, 50, k2, 10) + C(110, 110, 70, k1) + C(110, 110, 54, k3) + P("M110 110 V70 M110 110 L138 124", "none", k1, 9)
    if naam == "telefoon":
        return R(50, 10, 120, 200, k1, 26) + R(62, 34, 96, 140, k3, 8) + C(110, 192, 9, k2)
    if naam == "bal":
        return C(110, 110, 96, k1) + P("M38 36 Q96 110 38 184 M182 36 Q124 110 182 184", "none", k3, 9)
    if naam == "envelop":
        return R(14, 50, 192, 130, k1, 14) + P("M14 60 L110 128 L206 60", "none", k3, 8) + R(150, 66, 40, 30, k2, 5)
    if naam == "boek":
        return R(30, 30, 160, 160, k1, 12) + R(46, 30, 12, 160, k2, 0) + R(76, 70, 90, 10, k3, 4) + R(76, 98, 70, 10, k3, 4)
    if naam == "blokjes":
        return R(20, 100, 90, 90, k1, 8) + R(110, 100, 90, 90, k2, 8) + R(60, 30, 90, 80, k1, 8) + "".join(C(a, b, 11, k3) for a, b in ((90, 28), (120, 28), (42, 98), (68, 98)))
    if naam == "kaarten":
        return f'<g transform="rotate(-12 {x + 80} {y + 120})">' + R(30, 40, 110, 150, k2, 12) + "</g>" + f'<g transform="rotate(10 {x + 140} {y + 120})">' + R(80, 30, 110, 150, k1, 12) + R(100, 50, 70, 10, k3, 4) + "</g>"
    if naam == "kleding":
        return P("M70 20 L20 60 L48 100 L68 88 L68 190 H152 L152 88 L172 100 L200 60 L150 20 Q110 56 70 20 Z", k1)
    if naam == "label":
        return R(20, 40, 180, 140, k3, 12) + R(36, 58, 70, 10, k1, 4) + R(36, 80, 110, 10, k1, 4) + "".join(R(36 + i * 14, 124, 7 + (i % 3) * 3, 40, k1, 1) for i in range(11))
    if naam == "pakket":
        return R(20, 60, 180, 130, k1, 12) + R(90, 60, 40, 130, k2, 0) + P("M20 60 L60 24 H160 L200 60", k3, k1, 6)
    if naam == "prullenbak":
        return R(40, 70, 140, 130, k1, 16) + R(25, 44, 170, 20, k1, 8) + R(86, 22, 48, 26, k1, 8) + R(76, 94, 10, 82, k3, 5) + R(105, 94, 10, 82, k3, 5) + R(134, 94, 10, 82, k3, 5)
    if naam == "wereldbol":
        return C(110, 110, 96, k1) + P("M14 110 H206 M110 14 Q55 110 110 206 M110 14 Q165 110 110 206 M30 60 H190 M30 160 H190", "none", k3, 5)
    if naam == "maan":
        return P("M150 20 A96 96 0 1 0 200 150 A76 76 0 0 1 150 20 Z", k1) + C(165, 66, 8, k2) + C(190, 100, 5, k2)
    if naam == "badge":
        return R(30, 40, 160, 140, k1, 18) + C(76, 100, 26, k2) + R(116, 80, 56, 10, k3, 4) + R(116, 106, 40, 10, k3, 4)
    if naam == "procent":
        return C(110, 110, 100, k1) + P("M70 150 L150 70", "none", k3, 12) + C(78, 78, 18, k2) + C(142, 142, 18, k2)
    if naam == "weegschaal":
        return R(100, 30, 20, 150, k1, 6) + R(50, 176, 120, 20, k1, 8) + P("M30 70 H190", "none", k1, 10) + P("M30 70 L10 130 H50 Z M190 70 L170 130 H210 Z", k2)
    if naam == "grafiek":
        return R(20, 20, 180, 180, k3, 14) + R(42, 120, 28, 60, k1, 6) + R(84, 86, 28, 94, k1, 6) + R(126, 54, 28, 126, k2, 6) + P("M40 110 L100 72 L150 36", "none", k2, 5)
    if naam == "vernieuwen":
        return P("M180 100 A70 70 0 1 0 150 160", "none", k1, 22) + P("M150 50 L190 106 L128 110 Z", k2)
    if naam == "vergrootglas":
        return C(92, 92, 66, "none") + f'<circle cx="{x + 92}" cy="{y + 92}" r="58" fill="{k3}" stroke="{k1}" stroke-width="20"/>' + P("M140 140 L200 200", "none", k2, 26)
    if naam == "kast":
        return R(20, 20, 180, 180, k1, 12) + "".join(R(34, 34 + i * 56, 152, 44, k3, 6) + R(86, 48 + i * 56, 48, 8, k2, 3) for i in range(3))
    if naam == "dubbel":
        return R(20, 40, 120, 150, k2, 14) + R(80, 30, 120, 150, k1, 14) + P("M110 100 L140 130 L180 70", "none", k3, 12)
    if naam == "blokkeer":
        return C(110, 110, 96, k1) + P("M50 50 L170 170", "none", k3, 22) + f'<circle cx="{x + 110}" cy="{y + 110}" r="72" fill="none" stroke="{k3}" stroke-width="18"/>'
    return _icoon("pakket", cx, cy, k1, k2, k3)


# ---------------------------------------------------------------- tekstjes

def _eerste_zin(tekst: str, maximaal: int = 165) -> str:
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", tekst or "")).strip()
    if not t:
        return ""
    m = re.match(r"(.+?[.!?])(\s|$)", t)
    zin = m.group(1) if m else t
    if len(zin) <= maximaal:
        return zin
    knip = max(zin.rfind(", ", 0, maximaal), zin.rfind(" and ", 0, maximaal), zin.rfind(" en ", 0, maximaal))
    return (zin[:knip].rstrip(",") + ".") if knip > 60 else ""


def _kop_uit_titel(titel: str, taal: str) -> str:
    t = re.split(r"\s[:|–—]\s|:\s|\s\|\s", titel)[0]
    t = re.sub(r"\s*\(?(?:in )?20\d\d\)?", "", t).strip(" -–")
    t = re.sub(r"^(How to|Hoe |Guide to)\s+", "", t, flags=re.I) if len(t) > 34 else t
    return t[:56].rsplit(" ", 1)[0] if len(t) > 56 else t


def _platforms_in(tekst: str) -> list[str]:
    laag = tekst.lower()
    return [n for k, n in PLATFORMEN.items() if k in laag][:3]


# ---------------------------------------------------------------- scenes (aanvulling op scene_hero)

def scene_artikel(p: dict) -> str:
    achter = {"blauw": (BLUE, WHITE, MINT, "#0B3A9C"), "inkt": (INK, WHITE, MINT, "#16305F"), "mint": (MINT, INK, BLUE, "#6FD9A4")}[p["kleur"]]
    bg, tekst, accent, kaart = achter
    uit = _rect(0, 0, W, H, bg, 0) + _kop({"kicker": p["kicker"], "kop": p["kop"]}, tekst)
    uit += f'<circle cx="880" cy="230" r="160" fill="{kaart}"/>'
    k1, k2, k3 = (WHITE, accent, kaart) if bg != MINT else (INK, BLUE, "#6FD9A4")
    uit += _icoon(p["icoon"], 880, 230, k1, k2, k3)
    for i, n in enumerate(p.get("platforms", [])):
        uit += _rect(64 + i * 150, 380, 136, 46, WHITE if bg != MINT else INK, 23) + _t(132 + i * 150, 411, n, 20, INK if bg != MINT else WHITE, 700, "middle")
    if p.get("zin"):
        uit += _rect(64, 450, 1072, 130, kaart, 22) + _lijnen(96, 497, p["zin"], 24, tekst, 600, breed=78, hoogte=32)
    return uit


def scene_vs(p: dict) -> str:
    uit = _rect(0, 0, W, H, MINT, 0) + _kop(p, INK)
    uit += _rect(520, 120, 270, 120, INK, 60) + _t(655, 192, "Omnivaleur", 30, WHITE, 700, "middle", "clash")
    uit += _rect(870, 120, 270, 120, WHITE, 60) + _lijnen(1005, 188 if len(p["tegen"]) < 14 else 178, p["tegen"], 30, INK, 700, breed=14, hoogte=34, anchor="middle", family="clash")
    uit += f'<circle cx="830" cy="180" r="34" fill="{BLUE}"/>' + _t(830, 190, "VS", 24, WHITE, 700, "middle")
    if p.get("zin"):
        uit += _rect(520, 300, 620, 250, INK, 26) + _lijnen(552, 358, p["zin"], 25, WHITE, 600, breed=44, hoogte=34)
    return uit


def registreer() -> None:
    from backend.content import scene_hero
    scene_hero.SCENES["artikel"] = scene_artikel
    scene_hero.SCENES["vs"] = scene_vs


# ---------------------------------------------------------------- keuze per artikel

TAAL = {
    "nl": dict(gids="Gids", crosslist="Crosslisten", vergelijk="Vergelijking", naar="naar", pillar={"A": "Crosslisten", "B": "Verkopersgids", "C": "Vergelijking"},
               alt_koppel="Schema van crosslisten van {a} naar {b} met Omnivaleur", alt_vs="Vergelijking van Omnivaleur en {x}",
               alt_art="Illustratie bij de gids"),
    "en": dict(gids="Guide", crosslist="Crosslisting", vergelijk="Comparison", naar="to", pillar={"A": "Crosslisting", "B": "Reseller guide", "C": "Comparison"},
               alt_koppel="Diagram of cross-listing from {a} to {b} with Omnivaleur", alt_vs="Comparison of Omnivaleur and {x}",
               alt_art="Illustration for the guide"),
}


def _alt(basis: str, titel: str, zin: str) -> str:
    uit = f"{basis}: {titel}" if titel else basis
    if zin:
        uit += f". {zin}"
    return re.sub(r"\s+", " ", uit)[:240]


def kies(rij: dict, en_slug: str) -> tuple[str, dict, str]:
    """rij: content_pages-rij; en_slug: slug van het Engelse artikel (bij een NL-tweeling de bron)."""
    taal = rij.get("language") or "en"
    T = TAAL[taal]
    titel = rij.get("h1") or rij.get("title") or ""
    kort = _kop_uit_titel(rij.get("title") or titel, taal)
    zin = _eerste_zin(rij.get("quick_answer") or "")
    pillar = rij.get("pillar") or "B"

    if en_slug in CONCURRENTEN:
        x = CONCURRENTEN[en_slug]
        p = dict(kicker=T["vergelijk"], kop="Omnivaleur vs " + x if taal == "en" else "Omnivaleur of " + x, tegen=x, zin=zin)
        p["kop"] = "Which fits you?" if taal == "en" else "Welke past bij jou?"
        return "vs", p, _alt(T["alt_vs"].format(x=x), "", zin)

    m = re.findall(r"(ebay|shopify|marktplaats|2dehands|etsy|vinted|woocommerce)", en_slug)
    paar = []
    for t in m:
        if t not in paar:
            paar.append(t)
    if re.search(r"(ebay|shopify|marktplaats|2dehands|etsy|vinted|woocommerce)-(?:to|naar)-(ebay|shopify|marktplaats|2dehands|etsy|vinted|woocommerce)", en_slug) and len(paar) >= 2:
        a, b = PLATFORMEN[paar[0]], PLATFORMEN[paar[1]]
        p = dict(kicker=T["crosslist"], kop=f"{a} {T['naar']} {b}", van=[a], naar=[b], zin=zin)
        return "koppeling", p, _alt(T["alt_koppel"].format(a=a, b=b), "", zin)

    icoon = _icoon_naam(en_slug)
    kleur = ["blauw", "inkt", "mint"][int(hashlib.sha256(en_slug.encode()).hexdigest()[:4], 16) % 3]
    p = dict(kicker=T["pillar"].get(pillar, T["gids"]), kop=kort, icoon=icoon, kleur=kleur, zin=zin,
             platforms=_platforms_in(f"{en_slug} {titel}"))
    return "artikel", p, _alt(T["alt_art"], titel, zin)


def alt_uit_params(scene: str, p: dict, taal: str, titel: str) -> str:
    """Alt-tekst voor de met de hand gekozen beelden in beeld_plan.PLAN."""
    extra = p.get("label") or p.get("uitkomst") or p.get("onder") or p.get("zin") or p.get("balk") or p.get("klein") or p.get("licht") or ""
    if scene == "telefoon":
        extra = ", ".join(p["stappen"]) + (f". {p['uitkomst']}" if p.get("uitkomst") else "")
    elif scene == "kosten":
        extra = "; ".join(f"{n}: {p['gratis'] if g else p['betaald']}" for n, g, _ in p["rijen"])
    elif scene == "vergelijk":
        extra = f"{p['links']['naam']}: {', '.join(p['links']['punten'])}; {p['rechts']['naam']}: {', '.join(p['rechts']['punten'])}"
    elif scene == "prijs":
        extra = f"{p['groot']} {p['klein']}: " + ", ".join(p["stappen"])
    elif scene == "bereik":
        extra = p["label"] + ": " + ", ".join(p["factoren"])
    elif scene == "vertaling":
        extra = p["balk"] + ": " + ", ".join(f"{a} = {b}" for a, b in p["paren"])
    elif scene == "bewaarrekening":
        extra = ", ".join(p["stappen"])
    elif scene == "koppeling":
        extra = f"{', '.join(p['van'])} - {', '.join(p['naar'])}: {p['zin']}"
    elif scene == "drempel":
        extra = f"{p['a'][0]} {p['a'][1]} {p.get('of', 'OR').lower()} {p['b'][0]} {p['b'][1]}: {p['onder']}"
    elif scene == "heatmap":
        extra = p["label"]
    basis = "Illustratie" if taal == "nl" else "Illustration"
    return _alt(f"{basis} {p.get('kop', '')}".strip(), "", extra)


registreer()
