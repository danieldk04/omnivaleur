"""Koude-mailantwoorden: een duidelijke afwijzing is geen warme lead (24-12-2026).

Het opgeslagen label 'warm' bleek bij 16 van de 140 antwoorden een nee ("niet nodig", "we
zullen er geen gebruik van maken"). Daardoor stonden de warme aantallen en de A/B-test te
gunstig. Dit corrigeert alleen bij het lezen; de opgeslagen antwoorden blijven zoals ze zijn.
Bij twijfel blijft een antwoord warm: wie naar de video vraagt, is geen nee.
"""
from __future__ import annotations

import re

_CITAAT = re.compile(
    r"(\n\s*>|(^|\n)\s*(Op|On)\b[^\n]{0,120}(geschreven|schreef|wrote|\d{4})|[^\n]{0,60}schreef op\b|"
    r"(^|\n)-{3,}\s*(Origin|Oorspronk)|(^|\n)\s*(Van|From):|Verstuurd vanaf)", re.I)
_NEE = re.compile(
    r"geen (interesse|belangstelling|behoefte)|niet (ge[iï]n?teres+eerd|geintereseerd|nodig|van toepassing)|"
    r"geen gebruik (van )?maken|er geen gebruik|(alles|reeds|volledig|al|helemaal)[^.\n]{0,40}(af )?geautomatiseerd|"
    r"is geautomatiseerd|(heb|hebben) al een (api|koppeling|systeem)|adverteer niet|"
    r"verkop?en? (ook |wij |ik )?(geen|niet)|heb geen (webshop|webwinkel)|"
    r"geen (mail|mails|mailtjes|berichten) meer|zojuist overgestapt|afmelden|nee,? (dank|bedankt)", re.I)
_JA = re.compile(
    r"film|video|demo|benieuwd|stuur maar|mag (je )?(altijd |gerust |zeker )?(\w+ )?(op|door)?sturen|"
    r"interessant|klinkt|graag|proefperiode|wat kost", re.I)


def eigen_tekst(tekst: str | None) -> str:
    """Wat de lead zelf schreef, zonder onze mail eronder."""
    t = tekst or ""
    m = _CITAAT.search(t)
    return t[:m.start()] if m else t


def is_nee(tekst: str | None) -> bool:
    t = eigen_tekst(tekst)
    return bool(_NEE.search(t) and not _JA.search(t))


def herzien(reacties: list | None) -> list:
    """Dezelfde lijst, met 'warm' veranderd in 'afwijzing' waar het antwoord duidelijk nee is."""
    return [{**r, "soort": "afwijzing"} if isinstance(r, dict) and r.get("soort") == "warm" and is_nee(r.get("tekst")) else r
            for r in reacties or []]
