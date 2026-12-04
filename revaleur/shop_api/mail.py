"""Mails van de Revaleur-webshop via het eigen Resend-account, in Daniels stijl (docs/schrijfstijl-daniel.md in de hoofdrepo).

Nooit "sorry", "ligt aan ons" of "onze fout": begin met het goede nieuws, zeg neutraal wat er speelde en wat de klant nu kan.
Alles wat Shopify mailde staat hier: bevestiging, verzonden (met track & trace), bezorgd, retour aangevraagd, terugbetaald,
plus een melding aan Daniel bij een nieuwe bestelling, een retouraanvraag en een bericht via het contactformulier.
"""
import httpx

from .config import settings

RETOURADRES = "Revaleur, Kleine Melanen 5, 4614RG Bergen op Zoom, Nederland"
GROET = {"nl": "\n\nGroet,\nDaniel\nRevaleur", "en": "\n\nBest,\nDaniel\nRevaleur"}

_TEKST = {
    "nl": {
        "onderwerp": "Je Revaleur-bestelling is binnen (#{nr})",
        "tekst": ("Hoi{naam},\n\nTop, je bestelling is binnen en betaald. Ik ga er direct mee aan de slag.\n\n"
                  "{regels}\n\nTotaal: {totaal} (verzending {verzend})\n\n"
                  "Je pakket gaat maandag t/m zaterdag meestal binnen 1 werkdag de deur uit. Zodra het onderweg is, "
                  "krijg je een mail met een trackinglink.\n{factuur}Je bestelling volgen kan altijd via {status}\n\n"
                  "Vragen? Mail gerust naar info@revaleur.com.\n\nGroet,\nDaniel\nRevaleur"),
    },
    "en": {
        "onderwerp": "Your Revaleur order is in (#{nr})",
        "tekst": ("Hi{naam},\n\nGreat news, your order is in and paid. I'm getting it ready right away.\n\n"
                  "{regels}\n\nTotal: {totaal} (shipping {verzend})\n\n"
                  "Orders ship Monday to Saturday, usually within 1 business day. As soon as your parcel is on its way, "
                  "you'll get an email with a tracking link.\n{factuur}You can follow your order any time at {status}\n\n"
                  "Questions? Just email info@revaleur.com.\n\nBest,\nDaniel\nRevaleur"),
    },
}


def _taal(b: dict) -> str:
    return "nl" if b.get("taal") == "nl" else "en"


def _euro(x: float, taal: str) -> str:
    s = f"{float(x or 0):.2f}"
    return "€" + (s.replace(".", ",") if taal == "nl" else s)


def _voornaam(b: dict) -> str:
    v = (b.get("naam") or "").split(" ")[0]
    return f" {v}" if v else ""


def _site(taal: str) -> str:
    return settings.site_url.rstrip("/") + ("/nl" if taal == "nl" else "")


def status_link(b: dict) -> str:
    return f"{_site(_taal(b))}/pages/order-status"


def retour_link(b: dict) -> str:
    return f"{_site(_taal(b))}/pages/returns"


def _regels(artikelen: list, taal: str) -> str:
    return "\n".join(f"- {a.get('titel')} ({_euro(a.get('prijs') or 0, taal)})" for a in artikelen or [])


def bericht(bestelling: dict) -> tuple[str, str]:
    taal = _taal(bestelling)
    t = _TEKST[taal]
    kosten = float(bestelling.get("verzendkosten") or 0)
    verzend = _euro(kosten, taal) if kosten else ("gratis" if taal == "nl" else "free")
    url = bestelling.get("factuur_url")
    factuur = ((f"\nJe factuur (pdf): {url}\n\n" if taal == "nl" else f"\nYour invoice (pdf): {url}\n\n") if url else "\n")
    return (t["onderwerp"].format(nr=bestelling.get("nummer", "")),
            t["tekst"].format(naam=_voornaam(bestelling), regels=_regels(bestelling.get("artikelen"), taal), factuur=factuur,
                              totaal=_euro(bestelling.get("totaal"), taal), verzend=verzend, status=status_link(bestelling)))


TRACKING = {
    "postnl": "https://jouw.postnl.nl/track-and-trace/{code}-{land}-{postcode}",
    "dhl": "https://www.dhl.com/nl-nl/home/tracking/tracking-parcel.html?tracking-id={code}",
    "dpd": "https://tracking.dpd.de/status/nl_NL/parcel/{code}",
    "ups": "https://www.ups.com/track?tracknum={code}",
}


def tracking_url(b: dict) -> str | None:
    code = (b.get("track_trace") or "").strip()
    if not code:
        return None
    if code.startswith("http"):
        return code
    adres = b.get("adres") or {}
    sjabloon = TRACKING.get((b.get("vervoerder") or "postnl").lower(), TRACKING["postnl"])
    return sjabloon.format(code=code, land=(adres.get("country") or b.get("land") or "NL").upper(),
                           postcode=(adres.get("postal_code") or "").replace(" ", "").upper())


def bericht_verzonden(b: dict) -> tuple[str, str]:
    taal, nr = _taal(b), b.get("nummer", "")
    url = tracking_url(b)
    if taal == "nl":
        volg = f"Volg je pakket hier: {url}" if url else "Je krijgt het pakket binnen een paar werkdagen."
        return (f"Je Revaleur-bestelling is onderweg (#{nr})",
                f"Hoi{_voornaam(b)},\n\nGoed nieuws: je bestelling is verzonden.\n\n{_regels(b.get('artikelen'), taal)}\n\n{volg}\n\n"
                f"Binnen Nederland en België is het meestal binnen 1 tot 2 werkdagen bij je, in de rest van Europa 3 tot 7."
                f"{GROET['nl']}")
    volg = f"Track your parcel here: {url}" if url else "Your parcel will arrive within a few business days."
    return (f"Your Revaleur order is on its way (#{nr})",
            f"Hi{_voornaam(b)},\n\nGood news: your order has shipped.\n\n{_regels(b.get('artikelen'), taal)}\n\n{volg}\n\n"
            f"Within the Netherlands and Belgium it usually arrives in 1 to 2 business days, elsewhere in Europe in 3 to 7."
            f"{GROET['en']}")


def bericht_afgeleverd(b: dict) -> tuple[str, str]:
    taal, nr = _taal(b), b.get("nummer", "")
    if taal == "nl":
        return (f"Je Revaleur-bestelling is bezorgd (#{nr})",
                f"Hoi{_voornaam(b)},\n\nJe pakket is bezorgd. Veel plezier ermee!\n\n"
                f"Past iets toch niet? Je kunt binnen 14 dagen retourneren via {retour_link(b)}"
                f"{GROET['nl']}")
    return (f"Your Revaleur order has been delivered (#{nr})",
            f"Hi{_voornaam(b)},\n\nYour parcel has been delivered. Enjoy it!\n\n"
            f"Not the right fit after all? You can return it within 14 days at {retour_link(b)}"
            f"{GROET['en']}")


def bericht_retour(b: dict, retour: dict, titels: list[str]) -> tuple[str, str]:
    taal, nr = _taal(b), retour.get("nummer", "")
    lijst = "\n".join(f"- {t}" for t in titels)
    if taal == "nl":
        return (f"Je retour is aangemeld (R{nr}, bestelling #{b.get('nummer', '')})",
                f"Hoi{_voornaam(b)},\n\nJe retour is aangemeld voor:\n{lijst}\n\n"
                f"Stuur het artikel binnen 14 dagen naar:\n{RETOURADRES}\n\n"
                f"Zet het retournummer R{nr} op een briefje in het pakket. De verzendkosten van de retour zijn voor jou; "
                f"bewaar je verzendbewijs. Zodra het pakket binnen en gecontroleerd is, betaal ik je terug, meestal binnen 5 werkdagen "
                f"(inclusief de standaardverzending als de hele bestelling terugkomt).{GROET['nl']}")
    return (f"Your return is registered (R{nr}, order #{b.get('nummer', '')})",
            f"Hi{_voornaam(b)},\n\nYour return is registered for:\n{lijst}\n\n"
            f"Please send the item within 14 days to:\n{RETOURADRES}\n\n"
            f"Put a note with return number R{nr} in the parcel. Return shipping is at your own cost; keep your proof of postage. "
            f"As soon as the parcel has arrived and been checked, I'll refund you, usually within 5 business days "
            f"(including standard shipping if the whole order comes back).{GROET['en']}")


def bericht_terugbetaald(b: dict, bedrag: float) -> tuple[str, str]:
    taal, nr = _taal(b), b.get("nummer", "")
    if taal == "nl":
        return (f"Je terugbetaling is verwerkt (#{nr})",
                f"Hoi{_voornaam(b)},\n\nIk heb {_euro(bedrag, taal)} terugbetaald voor bestelling #{nr}. Het bedrag staat binnen "
                f"5 tot 10 werkdagen op dezelfde rekening of kaart waarmee je betaalde.{GROET['nl']}")
    return (f"Your refund has been processed (#{nr})",
            f"Hi{_voornaam(b)},\n\nI've refunded {_euro(bedrag, taal)} for order #{nr}. It will be back on the account or card "
            f"you paid with within 5 to 10 business days.{GROET['en']}")


def bericht_daniel_bestelling(b: dict, beheer_url: str) -> tuple[str, str]:
    a = b.get("adres") or {}
    adres = "\n".join(x for x in [b.get("naam"), a.get("line1"), a.get("line2"),
                                  f"{a.get('postal_code') or ''} {a.get('city') or ''}".strip(), a.get("country")] if x)
    return (f"Nieuwe Revaleur-bestelling #{b.get('nummer', '')} ({_euro(b.get('totaal'), 'nl')})",
            f"Nieuwe bestelling #{b.get('nummer', '')}, betaald.\n\n{_regels(b.get('artikelen'), 'nl')}\n\n"
            f"Verzenden naar:\n{adres}\n{b.get('email') or ''} {b.get('telefoon') or ''}\n\n"
            f"Verzonden? Vul de track & trace in op {beheer_url} en de klant krijgt automatisch de verzendmail.")


def stuur(aan: str | list[str], onderwerp: str, tekst: str, antwoord_naar: str | None = None) -> None:
    if not aan:
        raise RuntimeError("geen ontvanger")
    if not settings.resend_api_key:
        raise RuntimeError("REVALEUR_RESEND_API_KEY ontbreekt")
    r = httpx.post("https://api.resend.com/emails", timeout=20,
                   headers={"Authorization": f"Bearer {settings.resend_api_key}"},
                   json={"from": settings.mail_van, "to": aan if isinstance(aan, list) else [aan], "subject": onderwerp,
                         "text": tekst, "reply_to": antwoord_naar or settings.mail_antwoord})
    if r.status_code >= 300:
        raise RuntimeError(f"Resend weigerde de mail ({r.status_code}): {r.text[:200]}")


def stuur_bevestiging(bestelling: dict) -> None:
    if not bestelling.get("email"):
        raise RuntimeError("bestelling zonder e-mailadres")
    onderwerp, tekst = bericht(bestelling)
    stuur(bestelling["email"], onderwerp, tekst)


def aan_daniel(onderwerp: str, tekst: str, antwoord_naar: str | None = None) -> None:
    stuur(settings.mail_antwoord, onderwerp, tekst, antwoord_naar)
