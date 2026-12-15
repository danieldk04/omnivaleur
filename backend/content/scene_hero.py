"""
Onderwerpbeelden voor artikelen (Daniel, 15-12-2026).

Waarom dit bestaat: elk artikel had bovenaan een titelkaart (hero.py, alleen de kleur
verschilt) en in de tekst dezelfde acht dashboard-screenshots. Daniel: "echt hyper
relevante afbeeldingen", niet overal dezelfde twee.

Wat dit doet: per artikel een eigen illustratie van het ONDERWERP zelf (de stappen
op de telefoon, het weekrooster van de beste posttijden, de drempel van 30 verkopen,
de stroom koper naar bewaarrekening naar verkoper). Gratis, geen beeldmodel: de
gratis Gemini-sleutel heeft voor beeldmodellen quota 0, en Pollinations tekent
onleesbare tekst en een watermerk (beide op 15-12 uitgeprobeerd). Het is SVG in
huisstijl, getekend door Chrome, dus de tekst klopt altijd letter voor letter en
elk getal komt uit het artikel zelf.

Een beeld is een scene plus tekstjes per taal (`beeld_plan.py`). Renderen vraagt
Playwright met Chrome en gebeurt dus lokaal of in de GitHub-taak, niet op Railway.
De bestanden komen in frontend/assets/blog/scene/ (nieuw pad, dus geen oude cache).
"""
from __future__ import annotations

import html
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

FRONTEND_DIR = Path(__file__).resolve().parent.parent.parent / "frontend"
SCENE_DIR = FRONTEND_DIR / "assets" / "blog" / "scene"
SCENE_URL_PREFIX = "/assets/blog/scene"
FONT_DIR = FRONTEND_DIR / "assets" / "site" / "fonts"

W, H = 1200, 630
BLUE, INK, MINT, WHITE = "#064BC7", "#0A1B3A", "#86EFBA", "#FAFBFD"
SOFT = "#E8EEFB"


def scene_url(slug: str, versie: int = 1) -> str:
    return f"{SCENE_URL_PREFIX}/{slug}.jpg?v={versie}"


def scene_path(slug: str) -> Path:
    return SCENE_DIR / f"{slug}.jpg"


def _e(t) -> str:
    return html.escape(str(t), quote=True)


def _t(x, y, tekst, size=28, fill=WHITE, weight=600, anchor="start", family="hanken") -> str:
    fam = "Clash" if family == "clash" else "Hanken"
    return (f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}">{_e(tekst)}</text>')


def _lijnen(x, y, tekst, size=28, fill=WHITE, weight=600, breed=28, hoogte=None, anchor="start", family="hanken") -> str:
    """Breekt tekst op `breed` tekens per regel."""
    woorden, regels, huidig = str(tekst).split(), [], ""
    for w in woorden:
        if len(huidig) + len(w) + 1 > breed and huidig:
            regels.append(huidig)
            huidig = w
        else:
            huidig = f"{huidig} {w}".strip()
    if huidig:
        regels.append(huidig)
    hoogte = hoogte or round(size * 1.25)
    return "".join(_t(x, y + i * hoogte, r, size, fill, weight, anchor, family) for i, r in enumerate(regels))


def _rect(x, y, w, h, fill, r=16, stroke=None, sw=0, opacity=1) -> str:
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" fill-opacity="{opacity}"{s}/>'


def _merk(kleur=WHITE) -> str:
    return _t(64, 78, "Omnivaleur", 30, kleur, 600, family="clash")


def _kop(p: dict, kleur=WHITE) -> str:
    """Kicker en korte kop linksboven; geen artikeltitel (die staat al in de H1)."""
    uit = _merk(kleur)
    if p.get("kicker"):
        uit += _t(64, 150, p["kicker"].upper(), 20, MINT if kleur == WHITE else BLUE, 700)
    if p.get("kop"):
        uit += _lijnen(64, 205, p["kop"], 54, kleur, 600, breed=17, hoogte=62, family="clash")
    return uit


def _vink(cx, cy, r=22, fill=MINT, inkt=INK) -> str:
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>'
            f'<path d="M{cx - r * .42} {cy + r * .02} L{cx - r * .1} {cy + r * .34} L{cx + r * .46} {cy - r * .32}" '
            f'fill="none" stroke="{inkt}" stroke-width="{r * .2}" stroke-linecap="round" stroke-linejoin="round"/>')


# ---------------------------------------------------------------- scenes

def scene_heatmap(p: dict) -> str:
    """Weekrooster: welke dag en welk dagdeel. p: dagen[7], blokken[6], goed=[(dag,blok)], label."""
    dagen, blokken = p["dagen"], p["blokken"]
    goed = {tuple(x) for x in p["goed"]}
    x0, y0, cw, ch = 480, 130, 80, 62
    uit = _rect(0, 0, W, H, INK, 0) + _kop(p)
    for i, d in enumerate(dagen):
        uit += _t(x0 + 120 + i * cw + cw / 2 - 5, y0 - 18, d, 20, "#9FB2D9", 600, "middle")
    for j, b in enumerate(blokken):
        uit += _t(x0 + 100, y0 + j * ch + ch / 2 + 8, b, 19, "#9FB2D9", 600, "end")
        for i in range(len(dagen)):
            hit = (i, j) in goed
            uit += _rect(x0 + 120 + i * cw, y0 + j * ch, cw - 8, ch - 8, MINT if hit else "#16305F", 10)
            if hit:
                uit += _vink(x0 + 120 + i * cw + (cw - 8) / 2, y0 + j * ch + (ch - 8) / 2, 15, INK, MINT)
    uit += _rect(550, 530, 620, 56, "#16305F", 28)
    uit += _vink(586, 558, 14) + _t(614, 566, p["label"], 22, WHITE, 600)
    return uit


def scene_telefoon(p: dict) -> str:
    """Telefoon met de stappen. p: stappen[3-4] (de laatste is de actie), scherm, app."""
    uit = _rect(0, 0, W, H, BLUE, 0) + _kop(p)
    px, py, pw, ph = 760, 40, 330, 640
    uit += _rect(px, py, pw, ph, INK, 46) + _rect(px + 14, py + 14, pw - 28, ph - 28, WHITE, 34)
    uit += _rect(px + pw / 2 - 50, py + 26, 100, 8, INK, 4, opacity=.2)
    uit += _t(px + 36, py + 92, p["app"], 26, BLUE, 700, family="clash")
    uit += _t(px + 36, py + 128, p["scherm"], 17, "#5B6B8C", 600)
    n = len(p["stappen"])
    for i, s in enumerate(p["stappen"]):
        y = py + 160 + i * 96
        laatste = i == n - 1
        uit += _rect(px + 30, y, pw - 60, 78, MINT if laatste else SOFT, 18)
        uit += f'<circle cx="{px + 66}" cy="{y + 39}" r="19" fill="{INK if laatste else BLUE}"/>'
        uit += _t(px + 66, y + 46, str(i + 1), 20, WHITE, 700, "middle")
        uit += _lijnen(px + 98, y + 34 if len(s) > 17 else y + 45, s, 21, INK, 600, breed=16, hoogte=24)
    # pijl van de kop naar de telefoon: de uitkomst
    if p.get("uitkomst"):
        uit += _rect(64, 440, 560, 96, "#0B3A9C", 22)
        uit += _vink(116, 488, 24) + _lijnen(158, 482, p["uitkomst"], 24, WHITE, 600, breed=30, hoogte=30)
    return uit


def scene_drempel(p: dict) -> str:
    """DAC7-drempel: 30 verkopen OF 2.000 euro. p: a(getal, label), b(getal, label), onder."""
    uit = _rect(0, 0, W, H, INK, 0) + _kop(p)
    def meter(cx, getal, label, kleur):
        s = f'<circle cx="{cx}" cy="330" r="115" fill="none" stroke="#16305F" stroke-width="28"/>'
        s += (f'<circle cx="{cx}" cy="330" r="115" fill="none" stroke="{kleur}" stroke-width="28" '
              f'stroke-linecap="round" stroke-dasharray="{723 * .78} 723" transform="rotate(-90 {cx} 330)"/>')
        s += _t(cx, 342, getal, 46, WHITE, 600, "middle", "clash") + _t(cx, 380, label, 21, "#9FB2D9", 600, "middle")
        return s
    uit += meter(680, p["a"][0], p["a"][1], MINT) + meter(985, p["b"][0], p["b"][1], "#7FA8FF")
    uit += _rect(802, 300, 60, 60, "#16305F", 30) + _t(832, 338, p.get("of", "OR"), 21, WHITE, 700, "middle")
    uit += _rect(540, 520, 590, 64, MINT, 32) + _t(835, 560, p["onder"], 24, INK, 700, "middle")
    return uit


def scene_kosten(p: dict) -> str:
    """Gratis versus betaald, als rijen. p: rijen[(naam, gratis?, uitleg)]."""
    uit = _rect(0, 0, W, H, BLUE, 0) + _kop(p)
    for i, (naam, gratis, uitleg) in enumerate(p["rijen"]):
        y = 110 + i * 134
        uit += _rect(560, y, 580, 112, WHITE, 22)
        uit += _t(590, y + 48, naam, 27, INK, 700, family="clash")
        uit += _lijnen(590, y + 82, uitleg, 20, "#5B6B8C", 600, breed=36, hoogte=24)
        uit += _rect(1000, y + 30, 120, 52, MINT if gratis else "#FFD166", 26)
        uit += _t(1060, y + 64, p["gratis"] if gratis else p["betaald"], 22, INK, 700, "middle")
    return uit


def scene_bewaarrekening(p: dict) -> str:
    """Koper naar bewaarrekening naar verkoper. p: koper, midden, verkoper, stappen[3]."""
    uit = _rect(0, 0, W, H, INK, 0) + _kop(p)
    xs = [660, 860, 1060]
    namen = [p["koper"], p["midden"], p["verkoper"]]
    kleur = ["#7FA8FF", MINT, "#7FA8FF"]
    for x, n, k in zip(xs, namen, kleur):
        uit += f'<circle cx="{x}" cy="300" r="62" fill="{k}"/>'
        if x == xs[1]:
            uit += (_rect(x - 22, 298, 44, 34, INK, 8) + f'<path d="M{x - 13} 298 V286 a13 13 0 0 1 26 0 V298" fill="none" stroke="{INK}" stroke-width="7"/>')
        else:
            uit += _t(x, 322, "€", 64, INK, 700, "middle", "clash")
        uit += _lijnen(x, 400, n, 22, WHITE, 700, breed=11, hoogte=26, anchor="middle")
    for x in (760, 960):
        uit += f'<path d="M{x - 24} 300 H{x + 24} M{x + 8} 286 L{x + 26} 300 L{x + 8} 314" fill="none" stroke="{WHITE}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
    for i, s in enumerate(p["stappen"]):
        uit += _t(xs[i], 500, s, 19, "#9FB2D9", 600, "middle")
    uit += _vink(1060, 214, 20)
    return uit


def scene_koppeling(p: dict) -> str:
    """Bron naar Omnivaleur naar doel(en). p: van[], naar[], zin."""
    uit = _rect(0, 0, W, H, BLUE, 0) + _kop(p)
    def chips(x, namen, kleur, tekst):
        s = ""
        n = len(namen)
        top = 315 - n * 36
        for i, nm in enumerate(namen):
            s += _rect(x, top + i * 72, 190, 56, kleur, 28) + _t(x + 95, top + i * 72 + 37, nm, 22, tekst, 700, "middle")
        return s
    uit += chips(520, p["van"], WHITE, INK)
    uit += chips(990, p["naar"], MINT, INK)
    uit += _rect(790, 245, 140, 140, INK, 70)
    uit += _t(860, 332, "∞", 76, MINT, 700, "middle", "clash")
    for x1, x2 in ((712, 788), (932, 988)):
        uit += f'<path d="M{x1} 315 H{x2}" stroke="{WHITE}" stroke-width="5" stroke-linecap="round" stroke-dasharray="2 12"/>'
    if p.get("zin"):
        uit += _rect(520, 470, 660, 130, "#0B3A9C", 22) + _lijnen(552, 514, p["zin"], 22, WHITE, 600, breed=56, hoogte=31)
    return uit


def scene_vergelijk(p: dict) -> str:
    """Twee kolommen. p: links{naam, punten[]}, rechts{naam, punten[]}."""
    uit = _rect(0, 0, W, H, MINT, 0) + _kop(p, INK)
    for x, kol, kleur, tekst in ((540, p["links"], INK, WHITE), (850, p["rechts"], WHITE, INK)):
        uit += _rect(x, 90, 290, 400, kleur, 26)
        uit += _t(x + 28, 148, kol["naam"], 30, tekst, 700, family="clash")
        for i, pt in enumerate(kol["punten"]):
            uit += _vink(x + 44, 220 + i * 100, 16, MINT if kleur == INK else BLUE, INK if kleur == INK else WHITE)
            uit += _lijnen(x + 74, 220 + i * 100, pt, 21, tekst, 600, breed=17, hoogte=25)
    return uit


def scene_prijs(p: dict) -> str:
    """Prijskaartje met afslag. p: groot, klein, stappen[]."""
    uit = _rect(0, 0, W, H, INK, 0) + _kop(p)
    uit += f'<g transform="rotate(-8 800 300)">' + _rect(600, 150, 380, 230, MINT, 30)
    uit += f'<circle cx="650" cy="200" r="16" fill="{INK}"/>' + _t(790, 296, p["groot"], 74, INK, 700, "middle", "clash")
    uit += _t(790, 350, p["klein"], 24, INK, 700, "middle") + "</g>"
    for i, s in enumerate(p["stappen"]):
        uit += _rect(560, 430 + i * 62, 560, 50, "#16305F", 25) + _vink(592, 455 + i * 62, 14)
        uit += _t(622, 463 + i * 62, s, 21, WHITE, 600)
    return uit


def scene_foto(p: dict) -> str:
    """Kledingstuk op een vlak met licht van opzij. p: licht, vlak."""
    uit = _rect(0, 0, W, H, BLUE, 0) + _kop(p)
    uit += _rect(560, 90, 560, 450, "#EDEFF5", 26)
    uit += f'<path d="M740 170 L810 150 Q850 190 910 150 L980 170 L1050 240 L990 275 L965 250 L965 470 L765 470 L765 250 L740 275 L670 240 Z" fill="{INK}"/>'
    uit += f'<circle cx="610" cy="140" r="34" fill="#FFD166"/>'
    for i in range(4):
        uit += f'<path d="M{640 + i * 26} {178 + i * 24} L{690 + i * 26} {208 + i * 24}" stroke="#FFD166" stroke-width="5" stroke-linecap="round" opacity=".85"/>'
    uit += _rect(580, 480, 240, 44, MINT, 22) + _t(700, 510, p["licht"], 20, INK, 700, "middle")
    uit += _rect(840, 480, 260, 44, WHITE, 22) + _t(970, 510, p["vlak"], 20, INK, 700, "middle")
    return uit


def scene_bereik(p: dict) -> str:
    """Stijgende staven met factoren eronder. p: factoren[4], label."""
    uit = _rect(0, 0, W, H, MINT, 0) + _kop(p, INK)
    n = len(p["factoren"])
    for i, f in enumerate(p["factoren"]):
        h = 120 + i * 80
        x = 560 + i * 140
        uit += _rect(x, 470 - h, 110, h, INK if i < n - 1 else BLUE, 18)
        uit += _lijnen(x + 55, 505, f, 18, INK, 700, breed=11, hoogte=21, anchor="middle")
    uit += f'<path d="M560 130 L1010 90" stroke="{INK}" stroke-width="0"/>'
    uit += _t(560, 112, p["label"], 24, INK, 700)
    return uit


def scene_vertaling(p: dict) -> str:
    """Nederlands woord naar Engels woord. p: paren[(nl,en)], balk."""
    uit = _rect(0, 0, W, H, INK, 0) + _kop(p)
    uit += _rect(540, 70, 600, 60, "#16305F", 30) + _t(580, 109, p["balk"], 22, WHITE, 600)
    uit += _rect(1050, 84, 76, 32, MINT, 16) + _t(1088, 107, "NL→EN", 17, INK, 700, "middle")
    for i, (a, b) in enumerate(p["paren"]):
        y = 160 + i * 96
        uit += _rect(540, y, 270, 76, WHITE, 18) + _t(675, y + 49, a, 27, INK, 700, "middle", "clash")
        uit += f'<path d="M820 {y + 38} H866 M852 {y + 24} L868 {y + 38} L852 {y + 52}" fill="none" stroke="{MINT}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
        uit += _rect(880, y, 260, 76, MINT, 18) + _t(1010, y + 49, b, 27, INK, 700, "middle", "clash")
    return uit


SCENES = {
    "heatmap": scene_heatmap, "telefoon": scene_telefoon, "drempel": scene_drempel,
    "kosten": scene_kosten, "bewaarrekening": scene_bewaarrekening, "koppeling": scene_koppeling,
    "vergelijk": scene_vergelijk, "prijs": scene_prijs, "foto": scene_foto,
    "bereik": scene_bereik, "vertaling": scene_vertaling,
}


def schrijf_alt(naam: str, alt: str) -> None:
    import json
    (SCENE_DIR / f"{naam}.json").write_text(json.dumps({"alt": alt}, ensure_ascii=False), encoding="utf-8")


_ALT_CACHE: dict[str, str] = {}


def hero_alt(naam: str) -> str:
    """Beschrijvende alt-tekst bij het onderwerpbeeld, of "" als er geen is."""
    import json
    if naam not in _ALT_CACHE:
        try:
            _ALT_CACHE[naam] = json.loads((SCENE_DIR / f"{naam}.json").read_text(encoding="utf-8")).get("alt", "")
        except Exception:
            _ALT_CACHE[naam] = ""
    return _ALT_CACHE[naam]


def svg_voor(scene: str, params: dict) -> str:
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{SCENES[scene](params)}</svg>'


def _html(svg: str) -> str:
    return f"""<!doctype html><meta charset="utf-8"><style>
@font-face{{font-family:Clash;src:url('file://{FONT_DIR}/clash-grotesk-600.woff2');font-weight:100 900}}
@font-face{{font-family:Hanken;src:url('file://{FONT_DIR}/hanken-grotesk-var.woff2');font-weight:100 900}}
html,body{{margin:0;background:#0A1B3A}}svg{{display:block}}</style>{svg}"""


def render_batch(opdrachten: list[tuple[str, str, dict]]) -> list[str]:
    """opdrachten: (bestandsnaam zonder .jpg, scene, params). Geeft de gelukte namen terug."""
    from playwright.sync_api import sync_playwright
    import tempfile

    SCENE_DIR.mkdir(parents=True, exist_ok=True)
    gelukt = []
    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(channel="chrome")
        except Exception:
            browser = pw.chromium.launch()
        pagina = browser.new_page(viewport={"width": W, "height": H})
        for naam, scene, params in opdrachten:
            try:
                with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
                    f.write(_html(svg_voor(scene, params)))
                pagina.goto(f"file://{f.name}")
                pagina.evaluate("document.fonts.ready")
                pagina.wait_for_timeout(250)
                pagina.screenshot(path=str(SCENE_DIR / f"{naam}.jpg"), type="jpeg", quality=88)
                Path(f.name).unlink(missing_ok=True)
                gelukt.append(naam)
            except Exception as e:
                logger.error("Scene %s mislukt: %s", naam, e)
        browser.close()
    return gelukt
