"""Merk, maat, geslacht en kleur van een trouwjurk uit titel en omschrijving.

Een JouwWeb-product heeft die velden niet, maar Marktplaats en 2dehands weigeren
een artikel zonder (publish_to_platforms: "missing required fields"). Alleen voor
de trouwrubriek: de merkenlijst hieronder is van bruidsmode. Wat niet te vinden is
blijft leeg (maat) of valt terug op "Overige merken" / wit.
"""
import re

MERKEN = ["Milla Nova", "Jesus Peiro", "Jesús Peiró", "Alma Novia", "Sincerity", "Alberto Palatchi", "Viva",
          "Pronovias", "Enzoani", "Essense of Australia", "Essence of Australia", "Miss Emily",
          "House of Mooshki", "Rolins Couture", "Ladybird", "Marylise", "Victoria Soprano", "Stella York",
          "Amelie", "Made With Love", "Casablanca Bridal", "Modeca", "Adriana Atelier", "Justin Alexander",
          "Rebecca Ingram", "Linea Raffaeli", "Linea Raffealli", "Farah Love", "Bridal Star", "Bridalstar",
          "Lilian West", "Lillian West", "Rosa Clará", "Rosa Clara", "Anna Kara", "Eva Lendel", "Luna Novias",
          "Nikita Special", "White One", "All Who Wander", "Wona Concept", "Adore", "Rembo Styling", "Lilly",
          "Luce Sposa", "Ramona Koonings", "Demetrios", "Morilee", "Mori Lee", "Maggie Sottero",
          "Stephanie Allin", "C’est Moi", "Air Barcelona", "Tres Chic", "Très Chic", "St. Patrick",
          "Biedermeiertje", "Bianco Evento", "Blue by Enzoani", "Amol"]
_NAAM = {"jesús peiró": "Jesus Peiro", "essense of australia": "Essence of Australia",
         "linea raffealli": "Linea Raffaeli", "bridalstar": "Bridal Star", "lillian west": "Lilian West",
         "rosa clara": "Rosa Clará", "très chic": "Tres Chic", "mori lee": "Morilee",
         "blue by enzoani": "Enzoani", "amol": "White One"}
OVERIG = "Overige merken"


def _merk_in(tekst: str) -> str | None:
    tl = (tekst or "").lower()
    best = None
    for m in MERKEN:
        if re.search(r"(?<![\w])" + re.escape(m.lower()) + r"(?![\w])", tl) and (not best or len(m) > len(best)):
            best = m
    return _NAAM.get(best.lower(), best) if best else None


def merk(titel: str, omschrijving: str = "") -> str:
    return _merk_in(titel) or _merk_in((omschrijving or "")[:300]) or OVERIG


def _maat_in(tekst: str) -> str | None:
    m = re.search(r"\b(?:maat|size)[:\s]*([0-9][0-9\s/\-–]{0,12})", tekst or "", re.I)
    if not m:
        return None
    for n in (int(x) for x in re.findall(r"\d+", m.group(1))):
        if 32 <= n <= 60:
            return str(n)
    return None


def maat(titel: str, omschrijving: str = "") -> str | None:
    return _maat_in(titel) or _maat_in(omschrijving or "")


def kleur(titel: str) -> str:
    tl = (titel or "").lower()
    if "zwart" in tl and "wit" not in tl:
        return "Black"
    if re.search(r"blush|nude|champagne|zalm|ivory|ivoor|beige", tl):
        return "Beige"
    return "White"


def velden(titel: str, omschrijving: str = "") -> dict:
    uit = {"gender": "dames", "brand": merk(titel, omschrijving), "color": kleur(titel)}
    m = maat(titel, omschrijving)
    if m:
        uit["size"] = m
    return uit
