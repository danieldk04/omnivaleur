"""De vier voorbeeldadvertenties op de persoonlijke pagina, opgebouwd zoals het platform ze zelf toont.

Nagekeken op echte advertenties op 23-12-2026 (indeling, kleuren, knopteksten). eBay toonde die dag een
foutscherm; die opbouw komt van ons beeld van ebay.nl. We tonen alleen wat we van de verkoper weten:
geen verzonnen reviews, likes, bezorgprijzen of jaren lid. Knoppen zijn plaatjes, geen echte knoppen.
"""
from __future__ import annotations

from html import escape

NAMEN = {"marktplaats": "Marktplaats", "2dehands": "2dehands", "vinted": "Vinted", "ebay": "eBay"}
_LOGO = {"marktplaats": "marktplaats.png", "2dehands": "2dehands.png", "ebay": "ebay.webp"}


def prijs_op(kanaal: str, prijs: str) -> str:
    """Bieden gaat op 2dehands gewoon mee; Vinted en eBay hebben een bedrag nodig."""
    return "Jouw prijs" if prijs == "Bieden" and kanaal in ("vinted", "ebay") else prijs


def _e(t) -> str:
    return escape(str(t or ""), quote=True)


def _foto(url: str, klasse: str = "") -> str:
    return f'<img class="pp-foto {klasse}" src="{_e(url)}" alt="" referrerpolicy="no-referrer">'


def _marktplaats_achtig(k: str, v: dict, verkoper: str, rubriek: str) -> str:
    """Marktplaats en 2dehands zijn hetzelfde platform met een ander jasje."""
    f, bieden = v["fotos"], v["prijs"] == "Bieden"
    duim = "".join(_foto(u, "aan" if not i else "") for i, u in enumerate(f[:4]))
    kruim = f"Home › {_e(rubriek)} › " if rubriek else "Home › "
    knop = ('<span class="k vol">Bericht</span><span class="k-rij"><span class="veld">€</span><span class="k">Bieden</span></span>'
            if bieden else '<span class="k vol">Bericht</span><span class="k">Bieden</span>')
    return (f'<div class="kruim">{kruim}{"Zoekertje" if k == "2dehands" else "Advertentie"}</div><div class="lijf"><div class="links">'
            f'<div class="groot">{_foto(f[0])}<span class="telt">1/{len(f)}</span></div><div class="duim">{duim}</div></div>'
            f'<div class="rechts"><div class="acties">♡ Bewaar <span>⇪ Delen</span></div><h3>{_e(v["titel"])}</h3><p class="prijs">{_e(v["prijs"])}</p>'
            + (f'<span class="lbl">{_e(v["levering"])}</span>' if v.get("levering") else "")
            + f'<p class="wie"><i>{_e(verkoper[:1].upper())}</i><b>{_e(verkoper)}</b></p>{knop}</div></div>'
            f'<div class="onder"><h4>{"Beschrijving" if k == "2dehands" else "Kenmerken"}</h4>'
            + (f'<p>{_e(v["tekst"])}</p>' if k == "2dehands" else f'<p class="km"><small>Conditie</small><b>{_e(v["staat"] or "Zie beschrijving")}</b></p>')
            + "</div>")


def _vinted(v: dict, verkoper: str) -> str:
    f = v["fotos"]
    prijs = prijs_op("vinted", v["prijs"])
    rest = "".join(_foto(u) for u in f[1:4])
    return (f'<div class="lijf"><div class="mozaiek n{min(len(f), 4)}">{_foto(f[0])}{rest}</div><div class="rechts kader"><h3>{_e(v["titel"])}</h3>'
            f'<p class="grijs">{_e(v["staat"])}</p><p class="prijs">{_e(prijs)}</p><p class="teal">plus Kopersbescherming</p>'
            f'<dl><dt>Staat</dt><dd>{_e(v["staat"] or "Naar keuze")}</dd><dt>Geüpload</dt><dd>zojuist</dd></dl><p class="oms">{_e(v["tekst"])}</p>'
            f'<span class="k vol">Koop nu</span><span class="k">Doe een bod</span><p class="wie"><i>{_e(verkoper[:1].upper())}</i><b>{_e(verkoper)}</b></p></div></div>')


def _ebay(v: dict, verkoper: str) -> str:
    f = v["fotos"]
    duim = "".join(_foto(u, "aan" if not i else "") for i, u in enumerate(f[:4]))
    return (f'<div class="lijf"><div class="links ebay-links"><div class="duim">{duim}</div><div class="groot">{_foto(f[0])}</div></div>'
            f'<div class="rechts"><h3>{_e(v["titel"])}</h3><p class="wie"><i>{_e(verkoper[:1].upper())}</i><b>{_e(verkoper)}</b></p>'
            f'<p class="prijs">{_e(prijs_op("ebay", v["prijs"]))}</p><p class="staat">Staat: <b>{_e(v["staat"] or "Tweedehands")}</b></p>'
            f'<span class="k vol">Nu kopen</span><span class="k">In winkelwagen</span><span class="k">♡ Toevoegen aan volglijst</span></div></div>')


def advertentie(k: str, v: dict, verkoper: str, rubriek: str) -> str:
    logo = ('<b class="vinted-woord">Vinted</b>' if k == "vinted" else f'<img src="/assets/logos/{_LOGO[k]}" alt="{NAMEN[k]}">')
    zoek = {"marktplaats": "Plaats advertentie", "2dehands": "Plaats zoekertje", "vinted": "Verkoop nu", "ebay": "Zoeken"}[k]
    lijf = _vinted(v, verkoper) if k == "vinted" else _ebay(v, verkoper) if k == "ebay" else _marktplaats_achtig(k, v, verkoper, rubriek)
    return (f'<article class="pa pa-{"tweede" if k == "2dehands" else k}" data-kanaal="{NAMEN[k]}"><div class="pa-scherm" aria-label="Voorbeeld van je advertentie op {NAMEN[k]}">'
            f'<div class="pa-kop">{logo}<span class="zoek"></span><span class="plaats">{zoek}</span></div>{lijf}<span class="pp-stempel">Online</span></div>'
            f'<div class="pa-knop"><span>Voorbeeld op {NAMEN[k]}</span><button type="button" class="btn btn-outline">Hier verkocht</button></div></article>')
