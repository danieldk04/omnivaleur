"""De vragen op de persoonlijke pagina, gekozen en beantwoord op wat we van deze verkoper weten.

De onderwerpen komen uit echte vragen in leadreacties (23-12-2026): kosten, eBay-kosten, Vinted en programma's,
betaling en retour, webshop, dubbel verkopen. Antwoorden volgen docs/klantenservice-brein.md: verandert daar
een feit, pas het hier ook aan. Geeft kale tekst terug; ontsnappen gebeurt in voorraadpagina.vul.
"""
from __future__ import annotations

# Hoofdrubrieken van Marktplaats waarvan vaststaat dat Omnivaleur ze kan plaatsen, of juist nog niet.
KAN = ("muziek en instrumenten", "spelcomputers", "audio, tv", "kleding", "sieraden", "antiek", "huis en inrichting", "boeken",
       "telecommunicatie", "witgoed", "sport en fitness", "tuin en terras")
KAN_NIET = ("auto", "motoren", "dieren", "cd's en dvd's", "kinderen en baby")


def _getal(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def vragen(p: dict, bron: str, plan: str, prijs: str, per_stuk: str) -> list[tuple[str, str]]:
    n, items = _getal(int(p["aantal"])), p.get("voorbeelden") or []
    vb = items[0] if items else {"titel": "artikel", "cent": None}
    hoofd, laag = p.get("hoofdrubriek") or "", (p.get("hoofdrubriek") or "").lower()
    andere = "Marktplaats" if bron == "2dehands" else "2dehands"
    uit: list[tuple[str, str]] = [(v, a) for v, a in p.get("eigen_vragen") or []]

    if hoofd:
        spul = laag.replace(" | ", ", ")
        if any(laag.startswith(x) for x in KAN_NIET):
            uit.append((f"Ik verkoop vooral {spul}. Kan dat ook?", "Nog niet alles uit die rubriek. Mail me een paar voorbeelden, dan zeg ik "
                        "precies wat nu al op je andere kanalen kan."))
        elif any(laag.startswith(x) for x in KAN):
            uit.append((f"Kan ik mijn {spul} ook echt op Vinted en eBay kwijt?", f"Ja. Omnivaleur kan jouw soort artikelen plaatsen op {andere}, Vinted en "
                        f"eBay. Past een los artikel ergens niet, dan zie je dat vooraf en blijft het gewoon op je andere kanalen staan."))
        else:
            uit.append((f"Kan ik mijn {spul} overal kwijt?", "Dat verschilt per artikel en per kanaal. Omnivaleur zegt het vooraf als iets ergens niet "
                        "past. Twijfel je, mail me een paar titels, dan kijk ik het voor je na."))
    if p.get("bieden"):
        uit.append(("Ik werk met Bieden. Hoe gaat dat op de andere kanalen?", f"Op {andere} gaat Bieden gewoon mee. Vinted en eBay hebben een bedrag nodig. "
                    f"Dat vul je bij \"{vb['titel']}\" één keer in en daarna geldt het voor allebei."))
    elif vb.get("cent"):
        bedrag = f"€ {_getal(vb['cent'] // 100)}" + (f",{vb['cent'] % 100:02d}" if vb["cent"] % 100 else "")
        uit.append((f"Moet \"{vb['titel']}\" overal {bedrag} kosten?", "Nee. Je kunt per kanaal een andere prijs zetten, bijvoorbeeld iets hoger waar je "
                    "zelf kosten betaalt. Vul je niets in, dan is het overal hetzelfde."))
    uit.append((f"Moet ik mijn {n} advertenties opnieuw maken?", f"Nee. Je leest ze in vanaf {('2dehands' if bron == '2dehands' else 'Marktplaats')}, met foto's, "
                "tekst en prijs. Wat daar al online staat blijft gewoon staan."))
    uit.append((f"Wat als \"{vb['titel']}\" op Vinted verkoopt?", "Dan haalt Omnivaleur het van je andere kanalen, zodat je het niet dubbel verkoopt. Laat "
                "daarvoor Chrome openstaan: zo ziet de extensie de verkoop."))
    lever = p.get("levering") or ""
    zin = f"Je biedt nu \"{lever.lower()}\" aan. " if lever else ""
    uit.append(("Hoe gaat het met betaling, verzending en retour?", f"{zin}Dat regel je straks per kanaal, zoals dat platform het doet. Op Vinted lopen betaling, "
                "verzendlabel en retour via Vinted zelf. Omnivaleur zit niet tussen jou en je koper."))
    uit.append(("Wat kost eBay mij daar nog bij?", "eBay rekent zijn eigen verkoopkosten rechtstreeks met jou af. Bij Omnivaleur betaal je een vast bedrag per "
                "maand. Nieuw op eBay? Dan vraagt eBay eerst je gegevens en mag je in het begin een beperkt aantal artikelen plaatsen."))
    uit.append(("Mag dit wel van Vinted?", "Vinted heeft geen officiële koppeling voor programma's. Omnivaleur plaatst daarom via je eigen Chrome, in je eigen "
                "account. Begin rustig met een paar artikelen per dag. Een gewoon Vinted-account is bedoeld voor privéverkoop, dus verkoop je als bedrijf, "
                "kijk dan naar Vinted Pro."))
    if p.get("website"):
        systeem = p.get("shopsysteem") or ""
        if systeem in ("Shopify", "WooCommerce"):
            a = f"Ja. Je koppelt je {systeem}-winkel één keer in je dashboard."
        else:
            a = "Ja. Je webshop lees ik tijdens je proefweek gratis voor je in, dan hoef je niets over te typen."
        uit.append((f"Kan {p['website']} ook mee?", a))
    uit.append((f"Hoe lang ben ik bezig met {n} artikelen?", "Het inlezen en aanvinken doe je in één keer voor een hele selectie. Het plaatsen gebeurt daarna rustig "
                "achter elkaar. Je computer moet dan aanstaan met Chrome open, maar jij hoeft er niet bij te zitten."))
    uit.append((f"Wat betaal ik straks voor {n} artikelen?", f"{prijs} per maand exclusief btw, dat is {plan}. {per_stuk} per artikel dus. De eerste 7 dagen zijn gratis, "
                "zonder creditcard."))
    uit.append(("En als het niets voor me is?", "Dan stop je. Dat kan elke maand, gewoon in je dashboard. Je advertenties staan in je eigen accounts en blijven van jou."))
    return uit
