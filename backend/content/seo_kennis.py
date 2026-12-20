"""
Het zelflerende deel van de SEO (Daniel, 19-12-2026). Alles staat in
seo_logboek.json: elke wijziging met reden en bewijs, en wat er daarna gemeten
is. Daaruit volgt per soort wijziging wat we weten en wat we ermee doen.
"""
import json
import math
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from backend.content import seo_test as st

LOG = Path(__file__).with_name("seo_logboek.json")
KANSEN = Path(__file__).with_name("seo_kansen.json")
HISTORIE = Path(__file__).with_name("seo_historie.json")


def lees() -> list[dict]:
    return json.loads(LOG.read_text())


def schrijf(wijzigingen: list[dict]) -> None:
    LOG.write_text(json.dumps(wijzigingen, ensure_ascii=False, indent=1) + "\n")


def kansen() -> dict:
    """Pagina's die aantoonbaar achterblijven, bijgewerkt door `seo_test.py bewijs`."""
    return json.loads(KANSEN.read_text()) if KANSEN.exists() else {"gemeten_op": None, "paginas": []}


def historie() -> dict:
    """Weektotalen en dalers, bijgewerkt door `seo_test.py bewaak`."""
    return json.loads(HISTORIE.read_text()) if HISTORIE.exists() else {"gemeten_op": None, "weken": [], "dalers": []}


def vrij_vanaf(slug: str, alle: list[dict]) -> str | None:
    """Tot wanneer een pagina met rust gelaten wordt: 8 weken na de laatste wijziging."""
    data = [date.fromisoformat(w["datum"]) for w in alle
            if w.get("datum") and slug in w["slugs"] + w.get("controle", [])]
    eind = max(data) + timedelta(days=56) if data else None
    return eind.isoformat() if eind and eind > date.today() else None


def controlegroep(w: dict, alle: list[dict], voor: dict, na: dict, tot: date | None = None) -> list[str]:
    """Voor een wijziging zonder loting: per gewijzigde pagina tot vijf even drukke
    pagina's in dezelfde taal die niet zijn aangeraakt, van 8 weken ervoor tot het einde van de meting."""
    datum = date.fromisoformat(w["datum"])
    tot = max(tot or datum, datum + timedelta(days=56))
    geraakt = {s for x in alle
               if x.get("datum") and datum - timedelta(days=56) <= date.fromisoformat(x["datum"]) <= tot
               for s in x["slugs"] + x.get("controle", [])}
    vrij = [s for s in voor if s not in geraakt and s not in ("", "nl", "omnivaleur.com") and s in na]
    gekozen: list[str] = []
    for slug in w["slugs"]:
        if slug not in voor:
            continue
        maat = math.log(voor[slug]["impressions"] + 1)
        kandidaten = [s for s in vrij if voor[s]["nl"] == voor[slug]["nl"] and s not in gekozen]
        gekozen += sorted(kandidaten, key=lambda s: abs(math.log(voor[s]["impressions"] + 1) - maat))[:5]
    return gekozen


def meet_wijziging(w: dict, alle: list[dict], venster, vandaag: date) -> dict:
    """{dag: uitslag} voor de meetmomenten waarvan de cijfers binnen zijn."""
    if not w.get("datum"):
        return {}
    uit = {}
    for dag, (v, n) in st.vensters(date.fromisoformat(w["datum"]), vandaag).items():
        # Is dezelfde pagina daarna opnieuw gewijzigd, dan meet je die andere wijziging mee.
        if any(x.get("datum") and w["datum"] < x["datum"] <= n[1].isoformat()
               and set(x["slugs"]) & set(w["slugs"]) for x in alle):
            continue
        voor, na = venster(*v), venster(*n)
        controle = w.get("controle") or controlegroep(w, alle, voor, na, n[1])
        slugs = [s for s in w["slugs"] if s in voor]
        if not slugs or not controle:
            continue
        uit[str(dag)] = st.meet(voor, na, slugs, controle)
    return uit


def bewijskracht(w: dict) -> str:
    return "A: loting met controlegroep" if w["opzet"] == "test" else "B: achteraf, vergeleken met even drukke pagina's"


def lessen(alle: list[dict]) -> list[dict]:
    """Per soort wijziging: wat de metingen samen zeggen en wat we ermee doen."""
    uit = []
    gedaan = [w for w in alle if w.get("datum")]
    for soort in sorted({w["soort"] for w in gedaan}):
        groep = [w for w in gedaan if w["soort"] == soort]
        # Het laatste meetmoment van elke wijziging telt, gewogen naar vertoningen.
        metingen = [(w, w["metingen"][max(w["metingen"], key=int)]) for w in groep if w.get("metingen")]
        metingen = [(w, m) for w, m in metingen if "kans" in m]
        les = {"soort": soort, "wijzigingen": len(groep), "gemeten": len(metingen),
               "loting": sum(w["opzet"] == "test" for w, _ in metingen)}
        if not metingen:
            les.update(stand="nog niet gemeten", effect=None, kans=None,
                       doen="Wachten op de eerste meting.")
            uit.append(les)
            continue
        gewicht = sum(m["vertoningen"] for _, m in metingen) or 1
        les["effect"] = round(sum(m["ctr_effect"] * m["vertoningen"] for _, m in metingen) / gewicht, 2)
        les["positie"] = round(sum(m["positie_effect"] * m["vertoningen"] for _, m in metingen) / gewicht, 2)
        les["kans"] = round(sum(m["kans"] * m["vertoningen"] for _, m in metingen) / gewicht)
        # "Bewezen" kan alleen met een loting: achteraf gekozen pagina's herstellen
        # vaak vanzelf, dat lijkt dan op effect.
        if les["loting"] and les["kans"] >= 95:
            les.update(stand="bewezen: helpt", doen="Toepassen op alle pagina's met bewezen achterstand.")
        elif les["loting"] and les["kans"] <= 5:
            les.update(stand="bewezen: schaadt", doen="Niet meer doen, oude versies terugzetten.")
        elif les["kans"] >= 80:
            les.update(stand="aanwijzing: lijkt te helpen", doen="Bevestigen met een test met loting.")
        elif les["kans"] <= 20:
            les.update(stand="aanwijzing: lijkt te schaden", doen="Niet uitbreiden; alleen nog testen.")
        else:
            les.update(stand="onbekend: geen verschil te zien", doen="Meer pagina's of langer meten.")
        uit.append(les)
    return uit


def bewezen_lessen() -> str:
    """Voor de blogmachine: alleen wat met een loting bewezen is."""
    return "\n".join(f"- {x['soort']}: {x['stand']}" for x in lessen(lees()) if x["stand"].startswith("bewezen"))


def overzicht(venster, vandaag: date | None = None) -> dict:
    vandaag = vandaag or date.today()
    alle = lees()
    for w in alle:
        nieuw = meet_wijziging(w, alle, venster, vandaag)
        w["metingen"] = {**w.get("metingen", {}), **nieuw}
        w["bewijskracht"] = bewijskracht(w)
        w["volgende_meting"] = next(
            ((date.fromisoformat(w["datum"]) + timedelta(days=b + 3)).isoformat()
             for dag, (a, b) in st.VENSTERS.items() if str(dag) not in w["metingen"]), None) if w.get("datum") else None
    return {"gemeten_op": datetime.now(timezone.utc).isoformat(), "lessen": lessen(alle),
            "wijzigingen": alle, "kansen": kansen(), "historie": historie()}


def live_venster():
    """Search Console per pagina, per venster één keer opgehaald."""
    from backend.services import search_console as gsc
    cache: dict = {}

    def venster(begin: date, eind: date) -> dict:
        if (begin, eind) not in cache:
            rijen = gsc.query_window(["page"], begin.isoformat(), eind.isoformat(), row_limit=2000)
            if not rijen:
                raise RuntimeError("Search Console gaf geen cijfers")
            cache[(begin, eind)] = st.per_slug(rijen)
        return cache[(begin, eind)]

    return venster
