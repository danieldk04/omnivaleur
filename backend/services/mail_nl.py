"""Nederlandse versies van de automatische klantmails (Daniel, 02-12-2026: alle mails
voor Nederlandse klanten moeten Nederlands zijn).

Waarom: een Nederlandse klant kreeg de Engelse "Is this sold?"-mail en haakte twintig
minuten later af. Taalkeuze: een .nl of .be adres krijgt Nederlands, de rest Engels.
Elke functie hier is het spiegelbeeld van een Engelse in billing, referral_mail,
verkoop_herinnering of extension_offline. Wijzig je de een, wijzig dan de ander.
"""
from __future__ import annotations


def is_nl(adres: str | None) -> bool:
    a = (adres or "").strip().lower()
    return a.endswith(".nl") or a.endswith(".be")


def _dag(days_left: int) -> str:
    if days_left <= 0:
        return "vandaag"
    if days_left == 1:
        return "morgen"
    return f"over {days_left} dagen"


def _slot(contact: str) -> str:
    return f"Groetjes,\n\nDaniel\nOprichter, Omnivaleur\n{contact}\n"


def _prijs(app_url: str) -> str:
    return f"{app_url} (Pro €19,99 per maand excl. btw, of Light €9,99 per maand incl. btw voor maximaal 20 artikelen, maandelijks opzegbaar)"


def trial_reminder_nl(days_left: int, grace_days: int, app_url: str, contact: str) -> tuple[str, str]:
    wanneer = _dag(days_left)
    dagwoord = "dag" if grace_days == 1 else "dagen"
    onderwerp = f"Even een seintje: je proef van Omnivaleur loopt {wanneer} af"
    body = f"""Hoi,

Ik ben Daniel, de oprichter van Omnivaleur.

Je gratis proef loopt {wanneer} af. Ik wil even persoonlijk checken of alles tot nu toe goed voor je loopt.

Zo gaat het verder:

  Tot dan: je proef blijft volledig actief.

  Daarna: je krijgt {grace_days} {dagwoord} bedenktijd om te kiezen.

  Zijn die {grace_days} {dagwoord} om: dan gaat je account op slot. Je advertenties op je kanalen blijven gewoon staan, alleen crosslisten en nieuwe advertenties plaatsen pauzeren tot je Pro neemt.

Pro nemen kost minder dan een minuut. Je artikelen, gekoppelde kanalen en geschiedenis blijven volledig bewaard, dus je gaat zo weer verder waar je was.

Pro activeren: {_prijs(app_url)}

Loop je ergens tegenaan, mis je iets in je werkwijze of heb je een vraag? Mail me gerust op {contact} of antwoord op dit bericht. Ik lees elke mail en help je graag om meer uit Omnivaleur te halen.

{_slot(contact)}"""
    return onderwerp, body


def final_warning_nl(days_left: int, app_url: str, contact: str) -> tuple[str, str]:
    wanneer = _dag(days_left)
    onderwerp = f"Laatste herinnering: je Omnivaleur-account gaat {wanneer} op slot"
    body = f"""Hoi,

Daniel weer, van Omnivaleur.

Je bedenktijd loopt {wanneer} af, en dit is de laatste mail die ik je daarover stuur. Daarna gaat je account op slot en stopt het automatisch crosslisten.

Dit gebeurt er:

  Geen nieuwe advertenties: de extensie pauzeert en er gaan geen nieuwe artikelen meer uit.

  Je advertenties blijven staan: alles op Vinted, Marktplaats, eBay en je andere kanalen blijft gepubliceerd. Er wordt niets verwijderd.

  Je instellingen zijn veilig: geschiedenis, artikelen en gekoppelde accounts blijven bewaard tot je terugkomt.

Bespaart Omnivaleur je tijd en houdt het je winkel overzichtelijk? Dan kun je alles zonder onderbreking laten doorlopen.

Pro actief houden: {_prijs(app_url)}

Heb je besloten om te stoppen, dan hoor ik graag waarom. Eén zin als antwoord op deze mail of naar {contact} helpt me het platform beter te maken.

{_slot(contact)}"""
    return onderwerp, body


def locked_nl(app_url: str, contact: str) -> tuple[str, str]:
    onderwerp = "Je Omnivaleur-account staat nu op pauze"
    body = f"""Hoi,

Daniel hier, van Omnivaleur.

Je proef en bedenktijd zijn allebei voorbij, dus je account staat sinds vandaag op pauze. Ik wil niet dat dat ongemerkt gebeurt, dus hier is precies waar je staat.

Wat dit nu betekent:

  Je advertenties staan er nog. Alles wat je op Vinted, Marktplaats, 2dehands, eBay en je andere kanalen hebt geplaatst staat nog online en blijft van jou. Er is niets verwijderd.

  Crosslisten staat op pauze. De extensie plaatst geen nieuwe advertenties totdat je account weer actief is.

  Er is niets kwijt. Je artikelen, foto's, gekoppelde accounts en geschiedenis staan er nog precies zoals je ze achterliet. Pro weer aanzetten pakt op waar je stopte.

Verder waar je was: {_prijs(app_url)}

En kom je niet terug, wil je me dan vertellen waarom? Eén zin is genoeg en is het nuttigste wat je me kunt sturen. Misschien werkte iets niet, ontbrak er een kanaal, of paste het gewoon niet. Ik weet het liever dan dat ik gok.

Antwoord op deze mail of schrijf naar {contact}. Het komt rechtstreeks bij mij.

{_slot(contact)}"""
    return onderwerp, body


def verkoop_nl(aantal: int, contact: str) -> tuple[str, str]:
    een = aantal == 1
    onderwerp = ("Misschien heb je een artikel verkocht, bevestig het in Omnivaleur" if een
                 else f"Misschien heb je {aantal} artikelen verkocht, bevestig ze in Omnivaleur")
    body = f"""Hoi,

Omnivaleur zag {'een artikel dat verkocht lijkt' if een else f'{aantal} artikelen die verkocht lijken'}, maar heeft {'het' if een else 'ze'} nog niet van je andere kanalen gehaald. We halen nooit een advertentie weg zonder dat jij de verkoop bevestigt, dus er is nergens iets veranderd.

Open je dashboard en beantwoord de vraag "Is dit verkocht?":
 - Ja, verkocht -> we halen het van alle andere kanalen en tellen het mee in je omzet.
 - Nee -> het gaat naar Gearchiveerd en blijft overal elders te koop.

Zolang je niet antwoordt blijft het artikel online op je andere kanalen en kan het twee keer verkocht worden. Het kost maar een momentje.

{_slot(contact)}"""
    return onderwerp, body


def offline_nl(aantal: int, stilte: str, contact: str) -> tuple[str, str]:
    een = aantal == 1
    onderwerp = (f"{aantal} advertentie wacht op je computer" if een
                 else f"{aantal} advertenties wachten op je computer")
    body = f"""Hoi,

Omnivaleur heeft {aantal} {'advertentie' if een else 'advertenties'} voor je klaarstaan, maar we hebben al {stilte} niets van je computer gehoord.

De Omnivaleur-extensie doet het plaatsen zelf, dus Chrome moet openstaan op de computer waar je hem hebt geïnstalleerd. Open Chrome weer en de wachtrij start vanzelf. Je hoeft niets aan te klikken en er gaat niets verloren: alles blijft in de wachtrij tot je computer terug is.

Gebeurt dit vaker, antwoord dan op deze mail, dan help ik je het zo in te stellen dat je er niet meer aan hoeft te denken.

{_slot(contact)}"""
    return onderwerp, body


def aanmelding_nl(vriend_masker: str, link: str, contact: str) -> tuple[str, str]:
    onderwerp = "Iemand heeft zich net aangemeld met jouw link"
    body = f"""Hoi,

Daniel hier, oprichter van Omnivaleur.

Iemand is net een gratis proef gestart via je uitnodigingslink ({vriend_masker}).

Je gratis maand is er nog niet. Die komt zodra diegene klant wordt die betaalt, en dan krijg je een mail van mij. Je hoeft in de tussentijd niets te doen.

Wil je meer mensen uitnodigen? Dit is je persoonlijke link:

    {link}

Elke vriend die een abonnement neemt geeft jou nog een maand gratis, en zij betalen de eerste maand de helft.

Bedankt voor het delen,
Daniel
Omnivaleur
{contact}
"""
    return onderwerp, body


def beloning_nl(wat: str, maanden: int, contact: str) -> tuple[str, str]:
    een = "een maand" if maanden == 1 else f"{maanden} maanden"
    onderwerp = "Je gratis maand staat erop"
    body = f"""Hoi,

Daniel hier.

Iemand die je uitnodigde is net betalend klant van Omnivaleur geworden. Daarmee heb je {een} gratis verdiend.

{wat}

Dankjewel. Mond-tot-mondreclame van mensen die dit echt gebruiken is mij meer waard dan welke advertentie ook, en ik betaal het liever aan jou terug dan aan Google.

Er is geen limiet: elke vriend die een abonnement neemt is weer een maand gratis.

Daniel
Omnivaleur
{contact}
"""
    return onderwerp, body
