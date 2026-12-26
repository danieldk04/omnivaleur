#!/usr/bin/env python3
"""
Koude mail versturen naar de leads uit de trechter, met opvolging.

WAAROM DIT IN HET SCRIPT ZIT EN NIET IN EEN TOOL
Alles wat een mailtool bijhoudt — wie is gemaild, wie heeft geantwoord, wie krijgt
de volgende opvolger — hangt aan de lead, en die staat hier al. In Make of Instantly
moet je dat allemaal naast je leadbestand nabouwen en synchroon houden. Dit kost
niets extra's en kan niet uit de pas lopen.

NOOIT VANAF HET PRODUCTDOMEIN
Verstuur dit niet vanaf omnivaleur.com. Daar draait de app op, daar komen de
eBay-webhooks binnen en daarvandaan gaan de wachtwoord- en factuurmails via Resend.
Resend verbiedt koude acquisitie bovendien met zoveel woorden en sluit accounts
zonder waarschuwing — dan ligt het product plat. Gebruik een apart domein met een
eigen postbus (Zoho Mail Lite, ~€11 per jaar).

WAT DIT WEL EN NIET DOET
  wel   opbouwen in tempo, per lead personaliseren, twee opvolgmails, stoppen zodra
        iemand antwoordt of zich afmeldt, bounces herkennen, alles bijhouden
  niet  opwarmen met kunstmatig verkeer. Dat doen die netwerken onderling en het
        voorspelt niets over hoe Gmail jouw mail aan een vreemde behandelt. Het
        tempo hieronder ís de opwarming.

Gebruik:
    export MAIL_HOST=smtp.zoho.eu MAIL_USER=daniel@... MAIL_PASS=...
    export IMAP_HOST=imap.zoho.eu

    python3 scripts/leadgen_mail.py plan                  # wie is vandaag aan de beurt
    python3 scripts/leadgen_mail.py send --dry-run        # tonen, niet versturen
    python3 scripts/leadgen_mail.py send                  # echt versturen
    python3 scripts/leadgen_mail.py check                 # antwoorden en bounces ophalen
    python3 scripts/leadgen_mail.py status                # hoe staat het ervoor
"""
from __future__ import annotations

import argparse
import base64
import email
import hashlib
import imaplib
import collections
import difflib
import json
import os
import random
import re
from html import unescape
import smtplib
import ssl
import sys
import contextlib
import textwrap
import time
from datetime import date, datetime, timedelta
from email.header import decode_header, make_header
from email.message import EmailMessage
from email.utils import formatdate, make_msgid, parseaddr, parsedate_to_datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

REPO = Path(__file__).resolve().parent.parent   # de broncode zelf, als bewijsmateriaal
from scripts.leads_pad import leads_map  # noqa: E402

OUT = leads_map(Path(__file__).parent)
MP_LEADS = OUT / "mp_leads.json"
TWEEDEHANDS_LEADS = OUT / "2dh_leads.json"   # 2dehands.be, zelfde trechter, BE-markt
# Winkels en webshops uit Google, OpenStreetMap en winkelgidsen (27-09-2026). Een
# eigen lijst, zodat `overzetten` (die mp_leads en 2dh_leads overschrijft) ze nooit
# kan wissen. platform is "webshop" of "winkel"; zie _platformnaam en _haakje.
EXTRA_LEADS = OUT / "extra_leads.json"
WINKEL_PLATFORMS = {"webshop", "winkel"}
IG_LEADS = OUT / "leads.json"
STATE = OUT / "mail_state.json"
PLAN = OUT / "mail_plan.json"

# ---------------------------------------------------------------------------
# VUL DIT IN VOORDAT JE VERSTUURT.
# Zakelijke mail zonder herleidbare afzender en zonder afmeldmogelijkheid mag niet,
# en filters straffen het bovendien af. Het script weigert te versturen zolang hier
# nog een placeholder staat.
AFZENDER_NAAM = "Daniel de Koning"
BEDRIJF = "Omnivaleur"
BEDRIJF_ADRES = "Kleine Melanen 5, 4614RG, Bergen op Zoom"
BEDRIJF_KVK = "86792423"
SITE = "https://omnivaleur.com"
# Waar Daniel een seintje krijgt zodra iemand écht antwoordt. Automatische
# ontvangstbevestigingen tellen niet mee, anders is het geen seintje meer maar ruis.
# ÉÉN ADRES, EN DAT IS EEN BESLUIT (31-08-2026). Daniel: "dat er bij mij dan één
# mail binnenkomt, want ik krijg nu een mail op twee e-mailadressen." Hier stond
# ["danieldekoning66@gmail.com", "info@revaleur.com"]. Dat was één mail aan twee
# ontvangers, maar in zijn postbus zijn dat gewoon twee berichten om te lezen en
# twee om weg te gooien. Wie hetzelfde bericht twee keer krijgt, gaat het minder
# goed lezen — en juist deze mail moet hij lezen, want er hangt een concept aan.
ALARM_NAAR = ["danieldekoning66@gmail.com"]
# De demo van één minuut. Staat hier één keer, zodat er nooit een oude link in
# een concept belandt. Wijst naar de leadpagina (met founder-story), niet meer
# naar de kale YouTube-link.
#
# Bewust de KORTE vorm: /mp stuurt door naar /mp-video mét de UTM-tags
# (bron=koude-mail, medium=email, campagne=marktplaats-nl), zodat Google
# Analytics ziet welk bezoek uit deze mailronde komt. Zie KORTE_LINKS in
# backend/main.py. De lange versie met "?utm_source=..." erin zou hier twee
# problemen geven: het model dat deze mails schrijft kan zo'n URL verhaspelen,
# en een parameterslinger in een persoonlijke eerste mail leest als massapost.
VIDEO = "https://omnivaleur.com/mp"
PRIJS = "€19,99 per maand"
PLATFORMS = "Marktplaats, 2dehands, Vinted, eBay en Shopify. Etsy komt eraan"
# Waar een klaargezet antwoord terechtkomt. Zoho noemt zijn conceptenmap zo.
CONCEPTMAP = "Concept"
# Van elk seintje komt ook een kopie in deze Zoho-map. Daniels postvak IN moet
# alleen échte reacties van handelaren bevatten; berichten van de machine zelf
# horen daar niet tussen te staan.
ALARM_MAP = "Reactie-Notificaties"
# Indeling van het postvak. Bewust maar drie mappen: alles wat in POSTVAK IN
# blijft staan is een echte reactie waar Daniel nog iets mee moet. Meer mappen
# betekent meer plekken om iets over het hoofd te zien.
MAP_AUTOMATISCH = "Automatisch"   # ontvangstbevestigingen, bounces, systeemmail
MAP_BEANTWOORD = "Beantwoord"     # reacties waar Daniel al op heeft geantwoord
SYSTEEM_AFZENDER = re.compile(
    r"@(zoho\.(eu|com)|google\.com)$|dmarc|mailer-daemon|postmaster|no-?reply", re.I)
# ---------------------------------------------------------------------------

# Opbouwschema: het aantal mails per dag, geteld vanaf je eerste verzenddag. Een
# nieuw domein dat op dag één honderd mails uitstuurt is een nieuw domein dat op
# dag twee op een zwarte lijst staat. Daniel wil vanaf dag twee 15 per dag en
# daarna verder opbouwen: 25 vanaf dag 6, 40 vanaf dag 11. Hoger heeft geen zin
# zolang de lijst ~320 adressen telt; die is dan in twee weken op.
#
# VENSTER en SPREIDING horen bij de autonome stand (`tick`): de mails van een dag
# krijgen willekeurige tijdstippen binnen kantoortijd, in plaats van vijftien
# stuks achter elkaar om negen uur 's ochtends.
RAMP = [(1, 5), (2, 15), (6, 25), (11, 30), (14, 40), (18, 50)]
# Hoeveel er per dag bíj mag komen ten opzichte van de drukste van de afgelopen
# drie dagen. Zonder deze rem springt het budget bij elke verhoging van RAMP
# meteen naar het nieuwe maximum — en een domein dat gisteren 30 mails stuurde en
# vandaag 50, ziet er voor een spamfilter uit als een gekaapt account. Met deze
# stap groeit het in een paar dagen naar de nieuwe stand. Drie dagen kijken en
# niet één, zodat een dag storing het tempo niet terugzet naar bijna niets.
OPBOUW_STAP = 10
# Hoeveel van het dagbudget gereserveerd blijft voor NIEUWE eerste mails.
# Opvolgmails gaan voor, en met het ritme van 2 en 4 dagen komen die in golven —
# op 15-08 waren 12 van de 15 mails opvolging en werd er die dag vrijwel niemand
# nieuw aangeschreven. Zonder deze reservering staat het aanboren van nieuwe
# leads stil zodra er een golf loopt.
NIEUW_AANDEEL = 0.6
# Mail 2 zegt "mijn mailtje van vorige week", maar ging na twee dagen de deur
# uit. Dat leest als opdringerig, en Yeti Acoustics blokkeerde ons erom.
FOLLOWUP_DAGEN = (7, 4)       # opvolgmail 1 en 2, in dagen na de vorige mail
# Hoeveel dagen na de laatste opvolgmail een lead als doodgelopen geldt. Daarna
# schuift hij in Notion naar de eindfase, zodat de lijst laat zien wie er nog
# leeft in plaats van alleen wie ooit gemaild is.
STIL_NA_DAGEN = 10
# De fase voor "crosslist al, maar met een concurrent". Moet exact zo in de
# Leadlist bestaan, anders wordt de kolom stil overgeslagen.
FASE_CONCURRENT = "Gebruikt concurrent"
# De twee fases die samen Daniels werkvoorraad vormen. Alles wat hierbuiten
# valt is administratie; deze twee zijn de enige lijsten die hij hoeft te openen.
FASE_AAN_ZET = "⚡ Jij bent aan zet"
FASE_BAL_BIJ_HEN = "⏳ Bal bij hen"
PAUZE = (40, 110)             # seconden tussen twee mails, willekeurig
# Ruimer venster dan kantoortijd: dit zijn verkopers, geen kantoren. Die lezen
# hun mail 's ochtends vroeg en 's avonds. Een breder venster is bovendien de
# enige manier om meer mails per dag te versturen zónder dat ze dichter op
# elkaar komen te staan — en het ritme verraadt een machine, niet het aantal.
VENSTER = (7, 45), (21, 30)   # vroegste en laatste verzendtijd op een dag
MIN_GAT = 6                   # minuten die minimaal tussen twee tijdstippen zitten
# Lessen uit het inzichtenlog (17-12-2026): een eerste mail tussen 10:00 en 13:00
# kreeg 13,2% antwoord tegen 5,2% vóór 10:00, en zondag deed het het slechtst.
NIEUW_VENSTER = ("10:00", "13:00")
ZONDAG = 6                    # date.weekday(); dan gaat er niets uit de reeks

# Alleen een écht verzoek om van de lijst af te gaan. "Geen interesse" stond hier
# ook in, en dat brak de indeling: iemand die schreef "wij gebruiken al Channable,
# dus geen interesse" werd geboekt als afmelding, waardoor het belangrijkste deel
# van dat antwoord — dát ze al crosslisten — verloren ging. Een nee is nu een nee
# (zie AFWIJZING) en een afmelding is een afmelding. Beide stoppen het mailen,
# dus dit kan niemand extra post opleveren.
# ── Afsluitmailtjes ────────────────────────────────────────────────────────
# Iemand die de moeite neemt om te antwoorden verdient een antwoord terug, ook —
# júist — als het een nee is. Twee zinnen, geen verkooppoging, deur open laten.
# Dat is gewoon fatsoen, en het is bovendien het enige moment waarop je iemand
# een goed gevoel kunt geven over een mail die hij niet gevraagd had.
#
# VIER REGELS, en alle vier hebben een reden:
#  1. NOOIT naar iemand die zich afmeldt. Die vroeg om stilte; nog een mailtje is
#     precies wat hij níét wilde, en wettelijk het enige dat echt niet mag.
#  2. NOOIT naar een automatisch antwoord. Dan mail je met een robot.
#  3. Hooguit één keer per bedrijf, ooit.
#  4. NIET meteen. Binnen tien seconden terugschrijven is het duidelijkste teken
#     dat er geen mens meezit. Twintig tot negentig minuten leest als "ik zag je
#     mailtje en heb er even op gereageerd".
#
# Meerdere varianten, willekeurig gekozen: twee handelaren die elkaar spreken
# horen niet exact dezelfde zin te hebben gekregen.
# UIT op Daniels verzoek (17-08-2026): hij ziet elke reactie zelf al op zijn
# telefoon en wil niet dat er per ongeluk twee bedankjes uitgaan — het zijne en
# dat van de machine. De teksten blijven staan; op False gaat het weer aan.
AFSLUIT_UIT = True

# ── DE MAILFLOW STAAT STIL ───────────────────────────────────────────────────
# UIT GEZET DOOR DANIEL, 31-08-2026: "pauzeer de mailflow. dit werkt niet."
#
# Wat er misging, en het is alle drie mijn schuld:
#   * Er gingen mails uit naar mensen die Daniel zelf al had beantwoord. De
#     concepten die ik met de hand verstuurde waren dagen oud, en door ze
#     rechtstreeks via SMTP de deur uit te doen sloeg ik precies de controle
#     over die daarvoor bestaat (`_waarom_geen_concept`). Patricia van Boutique
#     MoDo kreeg zo op 31-08 nog een keer wat ze op 27-08 al had gehad.
#   * In de mail aan Zilverwebsite stond "Hi Ronald". Die naam bestaat daar
#     niet — het model heeft hem verzonnen. Er is een vastgelegde regel dat een
#     aanhef nooit een geraden naam mag bevatten, en die is hier overtreden.
#   * Frank de Veer kreeg een derde bericht terwijl hij al met vakantie was en
#     al twee keer eerder was aangeschreven.
#
# Zolang dit True is doet `tick` helemaal niets: geen koude mail, geen
# opvolging, geen concepten, geen afsluitmails. Bewust een schakelaar in de
# code en niet een instelling op de server, zodat hij meereist met elke kopie
# en niet per ongeluk aan kan staan waar niemand kijkt.
#
# Weer aanzetten is een besluit van Daniel, niet van de developer.
MAILFLOW_GEPAUZEERD = False

AFSLUIT_VERTRAGING = (20, 90)          # minuten

AFSLUIT_CONCURRENT = [
    """Bedankt voor de snelle reactie! Helder dat het doorzetten naar Marktplaats
al goed geregeld is.

Mocht {je} in de toekomst willen uitbreiden naar Vinted of eBay, dan weet {je} me
te vinden. Succes met de verkoop!""",
    """Dank voor het laten weten, en fijn dat het al draait.

Als er ooit een platform bijkomt waar {je} nog niet op zit, hoor ik het graag.
Verder veel succes met de winkel!""",
    """Helder, dank {je} wel. Dan laat ik {je} met rust.

Loopt {je} ooit tegen een platform aan waar het overzetten wél handwerk is, stuur
dan gerust een berichtje. Succes!""",
]

AFSLUIT_AFWIJZING = [
    """Bedankt voor het eerlijke antwoord, daar heb ik meer aan dan aan stilte.

Ik laat {je} verder met rust. Mocht het ooit veranderen, dan weet {je} me te
vinden. Succes met de verkoop!""",
    """Duidelijk, dank {je} wel voor de moeite van het reageren.

Dan haal ik {je} van mijn lijstje. Veel succes met de winkel!""",
    """Helder, en bedankt voor je reactie.

Ik val {je} niet verder lastig. Verandert het ooit, dan hoor ik het graag —
succes ondertussen!""",
]


AFMELD_WOORDEN = re.compile(
    r"\b(stop(pen|t)?|afmelden|uitschrijven|unsubscribe|opt.?out"
    # "Zou je kunnen stoppen met mailtjes sturen" (Allesvrij, 23-09-2026) viel
    # erdoor omdat alleen het kale "stop" telde, en werd als warm ingedeeld.
    r"|geen (mails?|mailtjes|berichten) meer"
    # Boosheid is ook een afmelding: "Nu ga je de spamlijst in en blokkeer ik je
    # mail" (Yeti Acoustics, 23-09-2026) werd als warm ingedeeld. Kaal "spam"
    # telt bewust niet, want "je mail zat in mijn spam" is juist geen nee.
    r"|spamlijst|blokkeer\w*|irritant\w*"
    # "niet meer mailen" ving "niet meer TE mailen" niet, en zo schreef iemand het
    # nu juist. Een gemiste afmelding is de duurste fout die hier bestaat.
    r"|niet meer (te )?(mail|benader|schrijf|contacteer|lastigval)\w*"
    r"|verwijder(en)? (mij|me|ons)|haal (mij|me|ons) van)\b", re.I)
# Een nette afwijzing is geen afmelding. "Wij gebruiken al iets" of "hier doen we
# niets mee" is een antwoord, en zonder dit onderscheid landde zo iemand in Notion
# op Interesse — precies naast de mensen die wél wilden. Alleen op de eerste
# regels toegepast, want verderop in een citaat staat onze eigen mail.
AFWIJZING = re.compile(
    r"(geen (interesse|behoefte|belangstelling)"
    r"|niet ge(i|ï)nteresseerd"
    r"|(hier|daar) doen we (niets|niks) mee"
    r"|(is|lijkt) (het |ons )?niet(s)? (voor ons|wat wij zoeken|interessant)"
    r"|no,? thank(s| you)|not interested|we're all set)", re.I)

# "We gebruiken al Channable" is géén nee. Het is de beste soort nee die er is:
# deze handelaar crosslist al, ziet er de waarde van in en betaalt er al voor.
# Hij zit alleen vast aan iemand anders. Zet je hem bij "geen interesse", dan
# verdwijnt precies de groep die het makkelijkst klant wordt zodra die tool te
# duur of te omslachtig wordt. Daarom een eigen fase, apart te filteren.
#
# De namen hieronder zijn de tools die deze doelgroep echt gebruikt; de losse
# zinnen vangen de rest. Blijft het bij een vage "we hebben al iets", dan telt
# dat ook hier — dat is nog steeds "bezet", niet "niet geïnteresseerd".
CONCURRENT = re.compile(
    # Namen van de tools die deze doelgroep echt gebruikt.
    r"\b(channable|channabel|lengow|channelengine|effectconnect|productflow"
    r"|shoppingfeed|shopping ?feed|goedgepickt|itsperfect|picqer|storekeeper"
    r"|admarkt|mijnwebwinkel|lightspeed|ccvshop)\b"
    r"|we (gebruiken|hebben|werken met) al (een|iets|zo'?n|de|het)"
    r"|(gebruiken|hebben) hier al een (tool|systeem|programma|koppeling)"
    r"|(zit|zitten) al bij (een|een andere)"
    r"|we (already )?(use|have) (a|another)|already using"
    # ── En dit is hoe verkopers het in de praktijk opschrijven ──────────────
    # Vrijwel niemand noemt zijn tool bij naam; ze zeggen "het gaat al vanzelf".
    # Deze drie echte antwoorden werden gemist en belandden als "warm" in de
    # lijst: "Alles wordt al automatisch op marktplaats geplaats" (let op de
    # typefout), "heb een programma dat al mijn advertenties automatisch
    # doorplaatst" en "al onze artikelen gaan al automatisch naar mp toe".
    r"|\bautomatisch\b.{0,60}\b(geplaats|doorplaats|doorgeplaats|gezet|verstuur|naar)"
    r"|\b(gaat|gaan|wordt|worden|loopt|lopen)\b.{0,30}\bal (automatisch|vanzelf)"
    r"|\bal (automatisch|vanzelf|geautomatiseerd)\b"
    r"|\b(heb|hebben|via|met) (een|mijn|onze|ons) (eigen )?(programma|feed|koppeling|script|systeem)"
    r"|\beigen (feed|koppeling|systeem|programma)\b"
    r"|\bfeed\b.{0,30}\b(naar|richting)\b", re.I)
# "Gebruikt al iets" plus een duidelijk ja-signaal is geen bezet, maar warm.
# Gemeten op 23-09-2026: van de tien reacties die als concurrent in de lijst
# stonden vroegen er vier gewoon om het filmpje of noemden een kanaal dat ze
# wél willen ("Vinted zou interessant zijn", "mijn voorkeur zou Etsy en evt
# 2dehands zijn"). Door CONCURRENT verdwenen ze uit "jij bent aan zet" en zag
# Daniel ze nooit terug. Een onterecht warme reactie kost hem één blik; een
# onterecht bezette kost een lead. Bewust geen kaal "interesse": dan telt
# "geen interesse" als ja.
INTERESSE = re.compile(
    r"\bkan (geen|nooit) kwaad\b"
    r"|\binteressant\b"
    r"|\bhoor ik (dat |het )?graag\b"
    r"|\b(mijn|onze) voorkeur\b"
    r"|\bstuur (maar|gerust)\b", re.I)
BOUNCE_AFZENDERS = re.compile(r"mailer-daemon|postmaster|no-?reply", re.I)
# Een automatisch antwoord is geen antwoord. Zou je het wel zo tellen, dan valt
# iemand die "ik ben op vakantie" terugstuurt uit de opvolging en hoor je nooit
# meer iets van hem.
AUTO_ONDERWERP = re.compile(
    r"^(automatisch antwoord|auto(matic)? reply|out of office|afwezig"
    r"|ontvangstbevestiging|bedankt voor je (bericht|mail))", re.I)
# Niet elke ontvangstbevestiging verraadt zich in de onderwerpregel: BoekenBalie
# stuurde er een terug onder ons eigen onderwerp. Deze zinnen in de aanhef zijn
# het tweede vangnet.
# Let op: "bedankt voor je e-mail" staat hier BEWUST NIET in. Alfons van CD Dealer
# begon zijn echte antwoord met "Bedankt voor je berichtje" en vroeg vervolgens om
# de video en de prijzen — die werd zo als automaat weggezet en is een dag blijven
# liggen. Een automaat verraadt zich aan wat hij bélooft (een termijn, "in goede
# orde ontvangen"), niet aan een bedankje. Liever een automaat te veel doorlaten
# dan één warme reactie missen.
AUTO_TEKST = re.compile(
    r"(in goede orde ontvangen"
    r"|we (hebben|nemen) .{0,40}(ontvangen|contact met je op) binnen"
    r"|reageren wij op dit moment"
    r"|binnen \d+ (werk)?dagen (beantwoord|contact|reactie)"
    r"|dit is een automatisch"
    r"|\bout of office\b|\bafwezigheidsmelding\b)", re.I)


def _need(var: str) -> str:
    val = os.environ.get(var, "")
    if not val:
        sys.exit(f"Zet {var} in je omgeving (export {var}=...)")
    return val


# ---------------------------------------------------------------- opslag
# De machine moet ook draaien als Daniels Mac uit staat. Dan draait hij in de
# cloud (GitHub Actions) en is er geen schijf die iets onthoudt tussen twee
# beurten. Staan SUPABASE_URL en SUPABASE_KEY in de omgeving, dan gaan de
# leadlijst, de administratie en het dagrooster naar Supabase in plaats van naar
# bestanden. Zonder die twee blijft alles precies werken zoals het lokaal deed.
#
# De leadlijst hoort NIET in de git-repo: die is publiek, en het zijn de
# e-mailadressen van 300 bedrijven.
TABEL = "leadgen_opslag"


def _supabase() -> tuple[str, str] | None:
    url, sleutel = os.environ.get("SUPABASE_URL"), os.environ.get("SUPABASE_KEY")
    return (url.rstrip("/"), sleutel) if url and sleutel else None


class OpslagOnbereikbaar(RuntimeError):
    """De administratie kon niet gelezen of geschreven worden.

    WAAROM DIT EEN EIGEN FOUT IS (31-08-2026)
    Op 31-08-2026 zette Supabase het hele project op slot (402, verkeer boven
    het gratis plan). Twee dingen gingen toen mis, en allebei stil:

      * `_state()` liet de fout gewoon doorschieten, dus de hele beurt klapte
        er meteen op. Vier klanten die zondagnacht en maandagochtend schreven
        kregen daardoor geen enkel concept, en niemand kreeg daar bericht van.
      * `_save_state` had een vangnet dat nooit aanging: het schreef alleen
        naar schijf als `_db_schrijf` FALSE teruggaf, en dat gebeurt alleen als
        er helemaal geen database is ingesteld. Bij een echte storing gooide
        die functie een fout, en dan werd er dus níets bewaard.

    Dat tweede is het gevaarlijke geval. Wordt er verstuurd terwijl de
    administratie niet bijgewerkt kan worden, dan begint de volgende beurt met
    het oude beeld en gaat dezelfde mail nog een keer de deur uit. Daarom:
    lezen mislukt of schrijven mislukt = er wordt niets verstuurd, en Daniel
    krijgt bericht. Liever een uur stil dan een dubbele mail aan een klant.
    """


# Wat er deze beurt al opgehaald is. Eén beurt is één proces van hooguit een
# paar minuten; binnen die tijd verandert de leadlijst niet en de administratie
# alleen door onszelf. Zonder dit haalde één beurt dezelfde lijsten vijf tot
# tien keer opnieuw op — bij 144 beurten per dag is dat het verschil tussen
# honderden megabytes en een paar. Zie ook OpslagOnbereikbaar hierboven: dit is
# de tweede helft van dezelfde 402-storing.
_GELEZEN: dict[str, object] = {}


def vergeet_gelezen() -> None:
    """Voor een proces dat andere scripts laat draaien (leadgen_aanvullen): wat die
    in Supabase zetten staat niet in onze kopie, dus daarna opnieuw lezen."""
    _GELEZEN.clear()


def _db_lees(naam: str, standaard):
    verbinding = _supabase()
    if not verbinding:
        return None
    if naam in _GELEZEN:
        return _GELEZEN[naam]
    import httpx
    url, sleutel = verbinding
    try:
        r = httpx.get(f"{url}/rest/v1/{TABEL}", params={"naam": f"eq.{naam}",
                                                        "select": "inhoud"},
                      headers={"apikey": sleutel, "Authorization": f"Bearer {sleutel}"},
                      timeout=30.0)
        r.raise_for_status()
        rijen = r.json()
    except Exception as e:  # noqa: BLE001 — vertaald naar één herkenbare fout
        raise OpslagOnbereikbaar(f"{naam} niet gelezen: {e}") from e
    uit = rijen[0]["inhoud"] if rijen else standaard
    _GELEZEN[naam] = uit
    return uit


def _db_schrijf(naam: str, inhoud) -> bool:
    verbinding = _supabase()
    if not verbinding:
        return False
    import httpx
    url, sleutel = verbinding
    try:
        r = httpx.post(f"{url}/rest/v1/{TABEL}",
                       params={"on_conflict": "naam"},
                       headers={"apikey": sleutel, "Authorization": f"Bearer {sleutel}",
                                "Content-Type": "application/json",
                                "Prefer": "resolution=merge-duplicates"},
                       json={"naam": naam, "inhoud": inhoud}, timeout=30.0)
        r.raise_for_status()
    except Exception as e:  # noqa: BLE001
        raise OpslagOnbereikbaar(f"{naam} niet opgeslagen: {e}") from e
    # Wat we net wegschreven is voortaan wat we zelf teruglezen; anders zou een
    # tweede lezing in dezelfde beurt de oude versie uit de cache pakken.
    _GELEZEN[naam] = inhoud
    return True


def _db_vervang_als(naam: str, verwacht: dict, inhoud) -> bool:
    """Alleen schrijven als de rij nog is wat we lazen; True als het gelukt is.

    WAAROM (30-09-2026). Lezen en dan schrijven laat een gat: om 06:47 UTC lazen
    twee rondes tegelijk "klaar" en schreven allebei "bezig"; de laatste won en
    beide gingen aan de slag. Hier doet de database de vergelijking zelf in één
    UPDATE met de verwachte velden in de WHERE. Wie als tweede komt, vindt de rij
    al veranderd en raakt niets. Geen `verwacht` betekent: alleen als de rij nog
    niet bestaat (gewone insert, een tweede geeft 409).
    """
    verbinding = _supabase()
    if not verbinding:
        return False
    import httpx
    url, sleutel = verbinding
    kop = {"apikey": sleutel, "Authorization": f"Bearer {sleutel}",
           "Content-Type": "application/json", "Prefer": "return=representation"}
    try:
        if not verwacht:
            r = httpx.post(f"{url}/rest/v1/{TABEL}", headers=kop,
                           json={"naam": naam, "inhoud": inhoud}, timeout=30.0)
        else:
            params = {"naam": f"eq.{naam}"}
            for k, v in verwacht.items():
                params[f"inhoud->>{k}"] = "is.null" if v is None else f"eq.{v}"
            r = httpx.patch(f"{url}/rest/v1/{TABEL}", params=params, headers=kop,
                            json={"inhoud": inhoud}, timeout=30.0)
        if r.status_code == 409:   # een ander maakte de rij net aan
            gelukt = False
        else:
            r.raise_for_status()
            gelukt = len(r.json()) == 1
    except Exception as e:  # noqa: BLE001
        raise OpslagOnbereikbaar(f"{naam} niet voorwaardelijk opgeslagen: {e}") from e
    if gelukt:
        _GELEZEN[naam] = inhoud
    else:
        _GELEZEN.pop(naam, None)   # een ander schreef; onze kopie is oud
    return gelukt


def _load(path: Path) -> list[dict]:
    if _supabase():
        return _db_lees(path.stem, []) or []
    return json.loads(path.read_text()) if path.exists() else []


def _state() -> dict:
    if _supabase():
        return _db_lees("mail_state", {}) or {}
    return json.loads(STATE.read_text()) if STATE.exists() else {}


def _save_state(state: dict) -> None:
    """De administratie wegschrijven, of hard klagen.

    Er is bewust GEEN stille terugval meer op het lokale bestand als de
    database wél is ingesteld maar niet bereikbaar is. Dat bestand loopt binnen
    een dag achter (het draait op de server, die zijn schijf niet bewaart), en
    doorwerken op een achterlopende administratie is precies hoe iemand twee
    keer dezelfde mail krijgt.
    """
    if _db_schrijf("mail_state", state):
        return
    OUT.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=2, ensure_ascii=False))


ONZIN_ADRES = re.compile(r"^[^@]{0,1}@|^[-._+]+@")


def _bruikbaar(adres: str) -> bool:
    """Uit een webshop komt af en toe een adres als "-@mail.nl" mee. Dat is geen
    ontvanger maar een bounce, en bounces zijn precies wat een jong domein de das
    omdoet. Eén tekentje voor de apenstaart is nooit een echt adres."""
    return bool(adres) and "@" in adres and not ONZIN_ADRES.match(adres)


def _leads() -> list[dict]:
    """Alleen Marktplaats-leads. Instagram en Facebook zijn 06-09-2026 uit de
    leadgen gehaald: 171 IG/FB-leads gaven 0 aanmeldingen en 0 betalende klanten,
    en het IG-account is sinds ~09-08 geblokkeerd. IG_LEADS (leads.json) wordt
    daarom niet meer meegenomen. Zie docs/team-notes.md 06-09-2026."""
    alles = [l for l in (_load(MP_LEADS) + _load(TWEEDEHANDS_LEADS) + _load(EXTRA_LEADS))
             if _bruikbaar(l.get("email") or "")]
    uniek: dict[str, dict] = {}
    for lead in alles:
        uniek.setdefault(lead["email"].lower(), lead)
    return sorted(uniek.values(), key=lambda l: -(l.get("ads") or 0))


# ------------------------------------------------------------------ teksten


def _schoon(tekst: str) -> str:
    """Marktplaats levert namen terug zoals ze in de HTML staan: "kok modelauto&#x27;s".
    Onvertaald belandde dat letterlijk in de aanhef. Twee keer ontsleutelen, want
    dubbel gecodeerd (&amp;#x27;) komt ook voor; daarna eventuele tags eruit."""
    for _ in range(2):
        nieuw = unescape(tekst)
        if nieuw == tekst:
            break
        tekst = nieuw
    tekst = re.sub(r"<[^>]+>", " ", tekst)
    return re.sub(r"\s+", " ", tekst).strip()


def _bedrijfsnaam(lead: dict) -> str:
    """De handelsnaam uit het KvK-veld is het netst, maar niet iedereen vult die in;
    de verkopersnaam op Marktplaats is dan het volgende beste. Nooit het e-mailadres
    in een aanhef gebruiken — "Hoi info@" leest als een rondzendbrief.

    Dit is de naam van het BEDRIJF, voor intern gebruik (meldingen, context voor
    het taalmodel). Voor de aanhef geldt `_persoonsnaam`; zie daar waarom."""
    for sleutel in ("handelsnaam", "full_name", "name"):
        if lead.get(sleutel):
            schoon = _schoon(str(lead[sleutel]))
            if schoon:
                return schoon
    return lead["email"].split("@")[-1].split(".")[0].title()


def _persoonsnaam(lead: dict) -> str:
    """De voornaam voor in de aanhef, of "" als we die niet hebben.

    Van een Marktplaats-lead kennen we alleen de verkopersnaam, en dat is de
    naam van de winkel. Die achter "Hi" zetten leest als software: Albert Kok
    kreeg "Hi kok modelauto&#x27;s,". Er is geprobeerd om er met een regel een
    voornaam uit te halen (twee woorden, hoofdletters, geen handelswoord), maar
    tegen de echte lijst gehouden leverde dat "Hi Boutique," , "Hi Trimsalon,"
    en "Hi Partytenten," op: van de 1.123 verkopers was er geen enkele bij wie
    het klopte. Vandaar de harde regel: een naam in de aanhef alleen als iemand
    zijn voornaam expliciet in het veld staat. In alle andere gevallen "Hi,".
    """
    for sleutel in ("voornaam", "contactpersoon"):
        if lead.get(sleutel):
            deel = _schoon(str(lead[sleutel])).split()
            if deel and re.fullmatch(r"[A-Za-zÀ-ÿ]{2,}(?:-[A-Za-zÀ-ÿ]{2,})?", deel[0]):
                return deel[0]
    return ""


def _aanhef(lead: dict) -> str:
    """De hele aanhefregel zonder komma: "Hi Albert" of gewoon "Hi"."""
    naam = _persoonsnaam(lead)
    return f"Hi {naam}" if naam else "Hi"


def _jij(lead: dict) -> dict[str, str]:
    """Eenmansbedrijf tutoyeren, een team met meer mensen niet. De classificatie
    zet dat in `je_jullie`; alle voornaamwoorden en werkwoordsvormen in de mail
    komen hiervandaan, zodat er nooit "jullie ziet" of "je kunnen" uit rolt."""
    if (lead.get("je_jullie") or "Je") == "Je":
        return dict(jij="je", jij_nadruk="jij", jou="je", jouw="je",
                    ziet_jij="je ziet", zie_jij="zie je", ben_je="ben je",
                    zet_werkwoord="zet", jij_stopt="stop je", jij_wil="je wil",
                    werk_jij="werk je", wil_jij="wil je",
                    weet_jij="weet je", mocht_jij="Mocht je", zou_jij="zou je")
    return dict(jij="jullie", jij_nadruk="jullie", jou="jullie", jouw="jullie",
                ziet_jij="jullie zien", zie_jij="zien jullie", ben_je="zijn jullie",
                zet_werkwoord="zetten", jij_stopt="stoppen jullie",
                jij_wil="jullie willen", werk_jij="werken jullie",
                wil_jij="willen jullie", weet_jij="weten jullie",
                mocht_jij="Mochten jullie", zou_jij="zouden jullie")


def _rond(n: int) -> str:
    """"14.431 advertenties" leest als een uitdraai uit een database, en dat is het
    ook. Afronden leest als iemand die even gekeken heeft."""
    if n >= 10000:
        return f"ruim {n // 1000}.000"
    if n >= 1000:
        return f"ruim {n // 100 * 100:,}".replace(",", ".")
    return f"zo'n {n // 10 * 10}"


RUBRIEKEN = {
    "kleding", "sieraden", "elektronica", "games", "boeken", "speelgoed",
    "muziekinstrumenten", "schoenen", "tassen", "meubels", "gereedschap",
    "vintage kleding", "kinderkleding", "sportartikelen", "knutselmaterialen",
}


def _haakje(lead: dict) -> str:
    """De openingszin die deze mail over deze handelaar laat gaan. Zonder zoiets
    is het een rondzendbrief en dat ziet iedereen. We gebruiken wat we van hem
    weten: rubriek, aantal advertenties, eigen webshop en webshopsysteem.

    De toon is met opzet terloops. "Zag je advertenties voorbijkomen" leest als
    iemand die toevallig keek; "Ik constateerde dat u 5.005 advertenties heeft"
    leest als software, en dat is precies wat het is."""
    v = _jij(lead)
    ads = lead.get("ads") or 0
    rubriek = (lead.get("verkoopt_vooral") or "").strip().lower()
    site = (lead.get("site") or "").replace("https://", "").replace(
        "http://", "").replace("www.", "").rstrip("/")
    # Het webshopsysteem noemen we alleen als we het zeker weten en er een
    # koppeling voor hebben (19-11-2026: "op Magento" bij een JouwWeb-winkel; de
    # ontvanger wist meteen dat het een rondzendbrief was). Anders weglaten.
    shop = lead.get("shopsysteem")
    if shop not in ("Shopify", "WooCommerce"):
        shop = ""

    # Winkels en webshops (27-09-2026) staan niet op Marktplaats; "zag je
    # advertenties op Marktplaats" klopt daar niet. Hun eigen shop is het haakje.
    if lead.get("platform") in WINKEL_PLATFORMS:
        soort = "webshop" if lead["platform"] == "webshop" else "winkel"
        zin = f"Kwam {v['jouw']} {soort}{' ' + site if site else ''} tegen"
        zin += f", op {shop}. Mooie collectie." if shop else ". Mooie collectie."
        return zin

    # De classificatie zet hier soms "Alles" of "Antieke vintage" neer. Alleen een
    # rubriek die als los zelfstandig naamwoord in een zin past mag erin; de rest
    # wordt weggelaten, want een rare zin valt meer op dan een vage zin.
    # Het platform waar de lead echt zit. Tot 14-09-2026 stond hier vast
    # "Marktplaats", en kregen Belgische 2dehands-verkopers dus te lezen dat we hun
    # advertenties op Marktplaats hadden zien staan.
    zin = f"Zag {v['jouw']} advertenties op {_platformnaam(lead)} voorbijkomen"
    if ads >= 100 and rubriek in RUBRIEKEN:
        zin += f", {_rond(ads)} stuks in {rubriek}."
    elif ads >= 100:
        zin += f", {_rond(ads)} stuks inmiddels."
    else:
        zin += "."

    if site and shop:
        zin += f" En dan ook nog een eigen shop op {site}, op {shop}. Netjes."
    elif site:
        zin += f" En dan ook nog een eigen shop op {site}. Netjes."
    else:
        zin += " Netjes."
    return zin


# Geen adresblok en geen afmeldregel onder de mails: Daniel wil dat ze lezen als
# een berichtje van een mens, niet als een mailing. Zijn beslissing, en hij weet
# dat het wettelijk anders hoort. De afmeldweg zit nu alleen nog in de
# List-Unsubscribe-header van elke mail — onzichtbaar voor de ontvanger, maar
# mailprogramma's tonen er hun eigen "afmelden"-knop mee.
MAIL1 = """{aanhef},

{haakje}

Even kort: ik heb {bedrijf} gebouwd, waarmee {jij} alles in een keer op
alle marketplaces {zet_werkwoord} in plaats van het handmatig over te tikken.
Zelf verkoop ik ook tweedehands, 700+ reviews met Revaleur, dus ik weet precies
hoeveel tijd dat kost. Inmiddels gebruiken 64 andere resellers het.

De eerste 7 dagen zijn gratis, en als het {jou} geen tijd bespaart {jij_stopt}
gewoon weer.

Zal ik {jou} een filmpje van een minuutje sturen? Dan {zie_jij} zo of het wat
voor {jou} is.

{ondertekening}"""

MAIL2 = """{aanhef},

Nog even over mijn mailtje van vorige week, geen idee of het bij {jou} langs is
gekomen.

Waar ik eigenlijk benieuwd naar ben: hoeveel tijd {ben_je} per week kwijt aan het
overzetten van {jouw} spullen naar andere platforms? Bij de meeste verkopers die
ik spreek is dat een avond of twee.

Als {jij_wil} stuur ik dat filmpje van een minuut, dan {zie_jij} zelf of het wat
scheelt. Geen verplichtingen, gewoon even kijken.

{ondertekening}"""

# Herschreven 17-12-2026: de oude afscheidsmail kreeg 1,6% antwoord (mail 1: 10,7%).
# De tekst die echt verstuurd wordt staat in de tab Mailteksten (rij A3 en B3).
MAIL3 = """{aanhef},

Dit is mijn laatste mailtje, met een vraag: wat houdt het tegen?

Komt het nu niet uit, {werk_jij} al met iets anders, of {zie_jij} het nut niet
voor {jouw} handel? Een zin terug is genoeg, daar leer ik van.

En {wil_jij} het toch eerst even zien, dan stuur ik graag dat korte filmpje.

Succes met de zaak, en veel verkoop!

{ondertekening}"""

ONDERTEKENING = """Groetjes,
Daniel"""



BEURTEN = [
    ("mail1", "Vraagje over {jouw} Marktplaats-aanbod", MAIL1),
    ("mail2", "Re: vraagje over {jouw} Marktplaats-aanbod", MAIL2),
    ("mail3", "Een vraag voor ik stop", MAIL3),
]

# ── A/B-test op de koude mailcopy ────────────────────────────────────────────
# Versie A (BEURTEN hierboven) opent met "handmatig overtikken kost tijd".
# Versie B opent met "je bereikt alleen Marktplaats-kopers" en heeft een
# onderwerpregel die de winst noemt. Zelfde lengte, toon en bewijs.
#
# Elke lead krijgt vast één versie op basis van een hash van het e-mailadres:
# de hele reeks (mail 1, 2, 3) blijft consistent en een tweede run kiest
# hetzelfde. 50/50. `leadgen_mail.py abtest` toont per versie geopend,
# beantwoord, aangemeld en betaald. Zet AB_ACTIEF op False om alles terug naar
# versie A te zetten zonder de teksten te verwijderen.
AB_ACTIEF = True

MAIL1_B = """{aanhef},

{haakje}

Alles staat nu alleen op Marktplaats. Diezelfde advertenties ook op Vinted, eBay
en 2dehands zetten betekent een veel grotere groep kopers, en spullen die er
sneller weg zijn. Daar heb ik {bedrijf} voor gebouwd: {jij} {zet_werkwoord} een
artikel klaar en het staat in een keer overal, in plaats van het overal apart
over te tikken.
Zelf verkoop ik ook tweedehands, 700+ reviews met Revaleur. Inmiddels gebruiken
64 andere resellers het.

De eerste 7 dagen zijn gratis, en als het {jou} niks oplevert {jij_stopt} gewoon
weer.

Zal ik {jou} een filmpje van een minuutje sturen? Dan {zie_jij} zo of het wat
voor {jou} is.

{ondertekening}"""

MAIL2_B = """{aanhef},

Nog even over mijn mailtje van vorige week, geen idee of het is aangekomen.

Waar ik benieuwd naar ben: staat {jouw} aanbod al ergens anders dan op
Marktplaats? De meeste verkopers die ik spreek zitten op een platform terwijl
hun spullen op Vinted of eBay net zo goed weg zouden gaan, vaak sneller.

Als {jij_wil} stuur ik dat filmpje van een minuut, dan {zie_jij} zelf of het wat
oplevert. Geen verplichtingen, gewoon even kijken.

{ondertekening}"""

MAIL3_B = MAIL3

BEURTEN_B = [
    ("mail1", "{jouw} advertenties ook op Vinted en eBay?", MAIL1_B),
    ("mail2", "Re: {jouw} advertenties ook op Vinted en eBay?", MAIL2_B),
    ("mail3", "Een vraag voor ik stop", MAIL3_B),
]


def _variant(email: str, st: dict | None = None, lead: dict | None = None) -> str:
    """Vaste A/B-keuze per lead. Eenmaal genoteerd verandert hij nooit meer, zodat
    de hele reeks één versie is en de meting zuiver blijft.

      * winkel of webshop (27-09-2026)          -> altijd A: B zegt letterlijk
                                                  "Alles staat nu alleen op Marktplaats"
      * al genoteerd (`st["variant"]`)         -> die
      * al eens gemaild vóór de A/B-test bestond -> A (B bestond toen nog niet)
      * anders                                  -> hash van het adres, 50/50
    """
    if not AB_ACTIEF or (lead and lead.get("platform") in WINKEL_PLATFORMS):
        return "A"
    if st:
        if st.get("variant"):
            return st["variant"]
        if st.get("verstuurd"):
            return "A"
    h = hashlib.sha1(("koudemail-ab:" + (email or "").strip().lower()).encode()).hexdigest()
    return "B" if int(h[:8], 16) % 2 else "A"


def _beurten(lead: dict, st: dict | None = None) -> list:
    return BEURTEN_B if _variant(lead.get("email", ""), st, lead) == "B" else BEURTEN


def _tekst(lead: dict, sjabloon: str) -> str:
    return sjabloon.format(
        aanhef=_aanhef(lead),
        haakje=_haakje(lead),
        bedrijf=BEDRIJF,
        site=SITE.replace("https://", ""),
        **_jij(lead),
        ondertekening="\x00" + ONDERTEKENING,
    )


def _onderwerp(lead: dict, n: int, st: dict | None = None) -> str:
    """Ook de onderwerpregel volgt je/jullie en de A/B-versie van dit adres. Sinds
    14-09-2026 uit de tab Mailteksten, zie _mailtekst."""
    return _mailtekst(lead, n, st)[0]


def _netjes(tekst: str) -> str:
    """Alinea's als ÉÉN regel, en het mailprogramma breekt zelf af.

    Eerder braken we hier zelf af op 78 tekens. In een schrijfmachinevenster ziet
    dat er netjes uit; in Gmail op een breed scherm krijg je een kolom van een
    centimeter of acht met dubbel zoveel regels als nodig, en dat leest als een
    telegram. Wie het bericht op zijn telefoon opent zag de afbrekingen zelfs
    midden in een zin terug. Een mailprogramma weet zelf hoe breed het scherm is;
    wij niet.

    De ondertekening (na \x00) blijft zoals hij is: daar zijn de regelafbrekingen
    wél betekenisvol."""
    body, _, staart = tekst.partition("\x00")
    alineas = [" ".join(a.split()) for a in body.split("\n\n") if a.strip()]
    return "\n\n".join(alineas) + "\n\n" + staart


# --------------------------------------------------------------------- plan


def _dagnummer(state: dict) -> int:
    """De hoeveelste verzenddag dit is. Bepaalt hoeveel mails eruit mogen.

    Is er vandaag al gemaild, dan is vandaag die dag zelf en niet de volgende —
    anders klimt het budget binnen één dag mee met het opbouwschema en gaan er
    meer mails uit dan de bedoeling was."""
    dagen = {v["op"][:10] for st in state.values()
             for v in st.get("verstuurd", [])}
    vandaag = date.today().isoformat()
    return len(dagen) if vandaag in dagen else len(dagen) + 1


def _verstuurd_op(state: dict, dag: date) -> int:
    """Hoeveel mails er die dag echt de deur uit zijn gegaan."""
    stempel = dag.isoformat()
    return sum(1 for st in state.values()
               for v in st.get("verstuurd", []) if str(v.get("op", ""))[:10] == stempel)


def _dagbudget(state: dict, override: int) -> int:
    if override:
        return override
    dag = _dagnummer(state)
    doel = max(n for vanaf, n in RAMP if dag >= vanaf)
    # Nooit in één klap omhoog: hooguit OPBOUW_STAP meer dan de drukste van de
    # afgelopen drie dagen. Zie de toelichting bij OPBOUW_STAP.
    recent = max((_verstuurd_op(state, date.today() - timedelta(days=n))
                  for n in (1, 2, 3)), default=0)
    return doel if not recent else min(doel, recent + OPBOUW_STAP)


def _beurt(lead: dict, st: dict | None) -> tuple[int, str] | None:
    """Welke mail is deze lead toe? None = niets doen."""
    # Een klant krijgt NOOIT koude mail of een opvolger. Hij heeft al een account;
    # "zal ik je een filmpje sturen" is dan gênant, en een afscheidsmail ronduit
    # schadelijk. Zie is_klant.
    if is_klant(lead.get("email", "")):
        return None
    if not st:
        return 0, "eerste mail"
    # Wie zelf met de hand is gemaild krijgt nooit een sjabloonmail erachteraan:
    # dat gesprek is van Daniel, niet van de machine.
    if (st.get("beantwoord") or st.get("afgemeld") or st.get("bounce")
            or st.get("afgewezen") or st.get("met_de_hand")):
        return None
    verstuurd = len(st.get("verstuurd", []))
    if verstuurd >= len(BEURTEN):
        return None
    laatste = datetime.fromisoformat(st["laatste"])
    wacht = FOLLOWUP_DAGEN[verstuurd - 1]
    if datetime.now() - laatste < timedelta(days=wacht):
        return None
    return verstuurd, f"opvolgmail {verstuurd} (na {wacht} dagen)"


def _nieuw_mag(state: dict, nu: datetime) -> bool:
    """Mag er op dit moment een EERSTE mail uit? Vóór 10:00 niet, tussen 10:00 en
    13:00 wel. Daarna alleen als dat venster vandaag helemaal gemist is (Mac uit,
    GitHub sloeg de ronde over): liever 's middags mailen dan een dag niets."""
    van, tot = NIEUW_VENSTER
    klok = nu.strftime("%H:%M")
    if klok < van:
        return False
    if klok < tot:
        return True
    vandaag = nu.date().isoformat()
    return not any(v.get("beurt") == BEURTEN[0][0]
                   and str(v.get("op", ""))[:10] == vandaag
                   and van <= str(v.get("op", ""))[11:16] < tot
                   for st in state.values() for v in st.get("verstuurd", []))


def _wachtrij(state: dict, budget: int,
              gestopt: set[str] | frozenset = frozenset(),
              nieuw_mag: bool = True) -> list[tuple[dict, int, str]]:
    # Opvolgmails gaan vóór nieuwe eerste mails: een gesprek dat loopt is meer
    # waard dan een gesprek dat nog moet beginnen. Maar niet ten koste van álles
    # — zie NIEUW_AANDEEL: er blijft altijd ruimte voor nieuwe leads, anders
    # droogt de bovenkant van de trechter op zodra er een opvolggolf loopt.
    opvolg, nieuw = [], []
    for lead in _leads():
        if lead["email"].lower() in gestopt:     # Daniel vinkte "Niet meer mailen" aan
            continue
        beurt = _beurt(lead, state.get(lead["email"].lower()))
        if not beurt:
            continue
        (nieuw if beurt[0] == 0 else opvolg).append((lead, beurt[0], beurt[1]))

    # Grootste handelaren eerst: die hebben het meeste aan crosslisten. Daarbinnen
    # (Daniel, 17-12-2026) eerst wie een eigen website heeft naast de marketplace.
    for lijst in (opvolg, nieuw):
        lijst.sort(key=lambda r: ((r[0].get("ads") or 0) < 500,
                                  not (r[0].get("site") or r[0].get("website")),
                                  -(r[0].get("ads") or 0)))

    if not nieuw_mag:
        nieuw = []

    gereserveerd = min(len(nieuw), int(budget * NIEUW_AANDEEL + 0.5))
    rij = opvolg[:budget - gereserveerd] + nieuw[:budget - len(opvolg[:budget - gereserveerd])]
    return rij[:budget]


def plan(args) -> None:
    state = _state()
    budget = _dagbudget(state, args.per_dag)
    rij = _wachtrij(state, budget)
    print(f"Verzenddag {_dagnummer(state)}, budget {budget} mails vandaag.\n")
    for lead, n, waarom in rij:
        print(f"  {BEURTEN[n][0]}  {_bedrijfsnaam(lead)[:32]:34s} "
              f"{lead.get('ads') or 0:>7} adv  {waarom}")
    print(f"\n{len(rij)} mails klaar om te versturen.")


# --------------------------------------------------------------------- send


def _controleer_afzender(met_verbinding: bool = True) -> str:
    if "VUL IN" in BEDRIJF_ADRES or "VUL IN" in BEDRIJF_KVK:
        sys.exit("Vul eerst BEDRIJF_ADRES en BEDRIJF_KVK in bovenaan dit bestand.\n"
                 "Zakelijke mail moet herleidbaar zijn naar een echt bedrijf; zonder\n"
                 "die gegevens mag het niet en gaat het bovendien de spam in.")
    if "omnivaleur.com" in os.environ.get("MAIL_USER", ""):
        sys.exit("MAIL_USER staat op omnivaleur.com. Dat is je productdomein — daar\n"
                 "gaan je klant- en factuurmails vandaan. Gebruik het aparte domein.")
    return _need("MAIL_HOST") if met_verbinding else ""


# ------------------------------------------------------------ werkoverzicht


def _sheets_module():
    """leadgen_sheets, of het script nu los draait of als scripts.leadgen_mail."""
    try:
        import leadgen_sheets as module
    except ImportError:
        from scripts import leadgen_sheets as module
    return module


class Leadboek:
    """Houdt in de spreadsheet "Omnivaleur E-mail outreach" bij wat er is
    verstuurd en wat er terugkwam.

    Tot 14-09-2026 deed de klasse Notion dit in de Notion-Leadlist. De methodes en
    de fases zijn bewust hetzelfde gebleven, zodat de rest van de machine niets
    merkt van de verhuizing.

    Is de spreadsheet niet bereikbaar, dan gaat het verzenden gewoon door: de echte
    administratie staat in Supabase, dit is het overzicht. Wat niet weggeschreven
    kon worden komt in `fouten` en daarmee in het avondbericht. De twee dingen die
    Daniel hier zelf bedient, de mailteksten en het stopvinkje, lezen we wel streng:
    zie tick().
    """

    # per beurt: (fase, status)
    NA_MAIL = {
        0: ("2. Benaderd", "Reached Out"),
        1: ("T2. Tekst follow-up 1", "Reached Out"),
        2: ("T3. Tekst follow-up 2 (laatste)", "Reached Out"),
    }

    def __init__(self) -> None:
        self.blad = None
        self.fouten: list[str] = []
        self.klaar = False

    def _start(self) -> bool:
        if self.klaar:
            return self.blad is not None
        self.klaar = True
        m = _sheets_module()
        try:
            self.blad = m.Leadblad(m.Sheets(), naam=_bedrijfsnaam)
        except m.SheetsFout as e:
            self._fout(f"niet bereikbaar: {e}")
        return self.blad is not None

    def _fout(self, tekst: str) -> None:
        print(f"  (spreadsheet: {tekst})")
        self.fouten.append(tekst)

    def gestopt(self) -> set[str]:
        """Wie Daniel met "Niet meer mailen" uit de reeks heeft gehaald. Streng:
        gooit SheetsFout als dat niet te lezen is."""
        m = _sheets_module()
        if not self._start():
            raise m.SheetsFout(self.fouten[-1] if self.fouten else "spreadsheet niet bereikbaar")
        return self.blad.gestopt()

    def _schrijf(self, lead: dict, regel: str, wensen: dict) -> None:
        if not self._start():
            return
        try:
            self.blad.noteer(lead, regel, wensen)
        except _sheets_module().SheetsFout as e:
            self._fout(f"{lead.get('email')} niet bijgewerkt: {e}")

    def wegschrijven(self) -> None:
        if self.blad is None:
            return
        try:
            self.blad.wegschrijven()
        except _sheets_module().SheetsFout as e:
            self._fout(f"niet weggeschreven, volgende poging neemt het mee: {e}")

    def verstuurd(self, lead: dict, n: int, onderwerp: str, reeks: str = "") -> None:
        fase, status = self.NA_MAIL[n]
        wensen = {"Fase": fase, "Status": status, "Mails verstuurd": n + 1}
        if reeks:
            wensen["Reeks"] = reeks
        if n == 0:
            wensen["Eerste contact"] = date.today().isoformat()
        if n < len(FOLLOWUP_DAGEN):
            wensen["Volgende actie op"] = (date.today() + timedelta(days=FOLLOWUP_DAGEN[n])).isoformat()
        self._schrijf(lead, f"mail {n + 1} verstuurd, onderwerp: {onderwerp}", wensen)
        self.wegschrijven()     # meteen zichtbaar in de lijst, niet pas aan het eind van de beurt

    def geantwoord(self, lead: dict, soort: str = "onbekend") -> None:
        """Iemand heeft geantwoord. Dat is een FEIT en gaat altijd naar Fase
        '4. Gereageerd'. Of het ook interesse is, is een OORDEEL, en dat mag je
        niet automatisch aannemen: "we gebruiken al Channable" is een antwoord
        maar geen interesse. Status Interesse alleen bij een warm antwoord."""
        wensen = {"Fase": "4. Gereageerd", "Volgende actie op": date.today().isoformat()}
        if soort == "warm":
            wensen["Status"] = "Interesse"
        self._schrijf(lead, "heeft geantwoord op de mail", wensen)

    def wacht_op_daniel(self, lead: dict) -> None:
        """Warme reactie: de bal ligt bij Daniel."""
        self._schrijf(lead, "warme reactie: jij bent aan zet",
                      {"Fase": FASE_AAN_ZET, "Status": "Interesse",
                       "Volgende actie op": date.today().isoformat()})

    def bal_bij_hen(self, lead: dict, dagen: int = 4) -> None:
        """Daniel heeft geantwoord; nu is het aan hen."""
        self._schrijf(lead, "jij hebt geantwoord, de bal ligt bij hen",
                      {"Fase": FASE_BAL_BIJ_HEN,
                       "Volgende actie op": (date.today() + timedelta(days=dagen)).isoformat()})

    def afgesloten_bericht(self, lead: dict, soort: str) -> None:
        wat = "gebruikt al iets" if soort == "concurrent" else "geen interesse"
        self._schrijf(lead, f"afsluitend bedankje gestuurd ({wat}), niets meer te doen", {})

    def gebruikt_concurrent(self, lead: dict) -> None:
        """Crosslist al, maar met iemand anders: geen nee maar een bezet ja."""
        self._schrijf(lead, "gebruikt al een andere tool: bezet, geen nee",
                      {"Fase": FASE_CONCURRENT, "Afgesloten reden": "Gebruikt al een tool",
                       "Volgende actie op": None})

    def afgewezen(self, lead: dict) -> None:
        """Een nee. Status blijft met opzet ongemoeid: er is geen nee-status."""
        self._schrijf(lead, "heeft geantwoord: geen interesse",
                      {"Fase": "Geen interesse", "Afgesloten reden": "Niet geinteresseerd",
                       "Volgende actie op": None})

    def doodgelopen(self, lead: dict) -> None:
        self._schrijf(lead, f"geen reactie na alle opvolgmails ({STIL_NA_DAGEN} dagen stil), "
                            f"afgesloten",
                      {"Fase": "Doodgelopen", "Afgesloten reden": "Geen reactie na follow-ups",
                       "Volgende actie op": None})

    def met_de_hand(self, lead: dict, datum: str) -> None:
        """Al gemaild vanaf dit adres, maar niet door de machine."""
        self._schrijf(lead, f"al benaderd op {datum} buiten de machine om, "
                            f"geen automatische mail meer",
                      {"Fase": "2. Benaderd", "Status": "Reached Out", "Eerste contact": datum})

    def afgemeld(self, lead: dict) -> None:
        self._schrijf(lead, "heeft zich afgemeld, niet meer mailen",
                      {"Fase": "Geen interesse", "Afgesloten reden": "Niet geinteresseerd"})

    def gebounced(self, lead: dict) -> None:
        self._schrijf(lead, "mail kwam niet aan (bounce), adres klopt niet",
                      {"Fase": "Doodgelopen"})

    def video_gestart(self, lead: dict, video_op: float) -> None:
        """Daniel heeft de video net verstuurd: dat staat nu meteen in de sheet,
        niet pas als opvolging 1 drie dagen later de deur uitgaat (Daniel,
        15-09-2026: wil in één oogopslag zien wie op de video wacht)."""
        datum = datetime.fromtimestamp(video_op).strftime("%d-%m-%Y")
        self._schrijf(lead, f"video verstuurd op {datum}", {"Video verstuurd op": datum})

    def video_opvolging(self, lead: dict, beurt: int, video_op: float) -> None:
        """Een opvolging na Daniels video is de deur uit."""
        wensen = {"Fase": "5. Video verstuurd"}
        if beurt + 1 < len(VIDEO_OPVOLG_DAGEN):
            volgende = datetime.fromtimestamp(video_op).date() + \
                timedelta(days=VIDEO_OPVOLG_DAGEN[beurt + 1])
            wensen["Volgende actie op"] = volgende.isoformat()
        else:
            wensen["Volgende actie op"] = None
        laatste = ", de laatste" if beurt + 1 == len(VIDEO_OPVOLG_DAGEN) else ""
        self._schrijf(lead, f"video-opvolging {beurt + 1} verstuurd "
                            f"({VIDEO_OPVOLG_DAGEN[beurt]} dagen na je video{laatste})", wensen)
        self.wegschrijven()

    def afsluiten(self) -> None:
        self.wegschrijven()
        if self.blad is not None and self.blad.nieuw:
            print(f"  ({self.blad.nieuw} nieuwe lead(s) onderaan de spreadsheet gezet)")
        if self.blad is not None and self.blad.gemist:
            print("\nSpreadsheet: deze kolommen bestaan niet (meer) in de tab Leads en zijn "
                  "overgeslagen: " + ", ".join(sorted(self.blad.gemist)) + ".\n"
                  "Het Logboek is wel gewoon bijgewerkt.")


# ── De mailteksten komen uit de spreadsheet ───────────────────────────────
# Daniel, 14-09-2026: hij wil de teksten zelf kunnen aanpassen, op een plek die hij
# begrijpt. De tab Mailteksten in de spreadsheet is daarom de bron. MAIL1 t/m
# MAIL3_B en WARM_OPVOLG hierboven zijn alleen nog de begintekst waarmee die tab
# gevuld is; ze worden NIET meer verstuurd.
_TEKSTEN: dict | None = None


def _teksten() -> dict:
    """De mailteksten, één keer per beurt gelezen en gecontroleerd. Gooit
    TekstenFout; dan hoort er niets verstuurd te worden."""
    global _TEKSTEN
    if _TEKSTEN is None:
        m = _sheets_module()
        try:
            _TEKSTEN = m.lees_teksten(m.Sheets())
        except m.SheetsFout as e:
            raise m.TekstenFout(str(e)) from e
    return _TEKSTEN


def _platformnaam(lead: dict) -> str:
    if lead.get("platform") in WINKEL_PLATFORMS:
        return lead["platform"]            # "webshop" of "winkel"
    return "2dehands" if lead.get("platform") == "2dehands" else "Marktplaats"


def _vorm(lead: dict) -> str:
    return "jullie" if (lead.get("je_jullie") or "Je") == "Jullie" else "je"


def _vormkeuze(lead: dict, st: dict | None = None) -> str:
    """"je" of "jullie" voor de koude reeks, als A/B-test (17-12-2026).

    'Je' kreeg 22,6% antwoord tegen 12,3% bij 'Jullie', maar dat hangt samen met
    het type lead. Daarom krijgt de helft van de Jullie-leads, op een vaste hash,
    'je'. Wie al gemaild is houdt zijn vorm; 'Je'-leads veranderen niet."""
    if st:
        if st.get("vorm"):
            return st["vorm"]
        if st.get("verstuurd"):
            return _vorm(lead)
    if _vorm(lead) == "je":
        return "je"
    adres = (lead.get("email") or "").strip().lower()
    h = hashlib.sha1(("koudemail-vorm:" + adres).encode()).hexdigest()
    return "je" if int(h[:8], 16) % 2 else "jullie"


def _invulling(lead: dict) -> dict[str, str]:
    return {"[aanhef]": _aanhef(lead), "[openingszin]": _haakje(lead),
            "[platform]": _platformnaam(lead)}


def _mailtekst(lead: dict, n: int, st: dict | None = None) -> tuple[str, str]:
    """Onderwerp en tekst van mail n+1 voor deze lead, uit de tab Mailteksten.
    De tekst is al door _netjes gehaald en klaar om te versturen."""
    m, t = _sheets_module(), _teksten()
    lead = {**lead, "je_jullie": _vormkeuze(lead, st).title()}   # ook de openingszin
    rij = t[f"{_variant(lead.get('email', ''), st, lead)}{n + 1}"]
    vorm, waarden = _vorm(lead), _invulling(lead)
    onderwerp = m.vul_in(rij[f"onderwerp_{vorm}"], waarden)
    kern = m.vul_in(rij[f"tekst_{vorm}"], waarden)
    return onderwerp, _netjes(kern + "\n\n\x00" + t["HANDTEKENING"]["tekst_je"])


def _imap_datum(d) -> str:
    """IMAP wil "21-Dec-2026", altijd Engelse maandnamen (strftime volgt de taal van de Mac)."""
    maanden = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    return f"{d.day:02d}-{maanden[d.month - 1]}-{d.year}"


def _zonder_re(onderwerp: str) -> str:
    schoon = re.sub(r"\s+", " ", onderwerp or "").strip()
    return re.sub(r"^(re:\s*)+", "", schoon, flags=re.I).strip().casefold()


def _kop_tijd(kop) -> float:
    """Verzendmoment uit de Date-kop als tijdstempel; 0 als die ontbreekt of onleesbaar is."""
    try:
        return parsedate_to_datetime(kop.get("Date")).timestamp()
    except (TypeError, ValueError):
        return 0.0


def _draad_van(adres: str, st: dict | None) -> tuple[list[str], str]:
    """De echte draad van DEZE reeks: alleen mails met het onderwerp van mail 1 en
    vanaf de dag dat die ging."""
    eerste = ((st or {}).get("verstuurd") or [{}])[0]
    sinds = vanaf = None
    try:
        if eerste.get("op"):
            moment = datetime.fromisoformat(eerste["op"])
            sinds = moment.date()
            vanaf = moment.timestamp() - 120     # "op" wordt iets na het verzenden gezet
    except ValueError:
        pass
    return _echte_draad(adres, eerste.get("onderwerp") or "", sinds, vanaf)


def _echte_draad(adres: str, onderwerp1: str = "", sinds=None, vanaf=None) -> tuple[list[str], str]:
    """De Message-ID's die Zoho ECHT aan onze eerdere mails gaf (oud naar nieuw), en
    het echte onderwerp van de eerste. Zoho mag een eigen Message-ID zetten (zie de
    koppen van een verzonden mail: "@zoho.eu"); verwijzen we naar een zelf verzonnen
    id dat nooit bestond, dan hangt mail 3 nog steeds los. Daarom lezen we ze terug
    uit Verzonden. Geen verbinding of niets gevonden: lege lijst, en _bericht valt
    terug op wat we zelf bewaarden.

    Alleen mails uit DE LOPENDE reeks tellen (Daniel, 21-12-2026, draadtest): met
    `onderwerp1` (onderwerp van mail 1) alleen mails met dat onderwerp, met `sinds`
    (datum van mail 1) alleen vanaf die dag. Anders hangt mail 2 aan een oude mail van
    een eerdere ronde aan hetzelfde adres, met het onderwerp van die oude mail."""
    host, gebruiker = os.environ.get("IMAP_HOST"), os.environ.get("MAIL_USER")
    wachtwoord = os.environ.get("MAIL_PASS")
    if not (host and gebruiker and wachtwoord and adres):
        return [], ""
    try:
        with imaplib.IMAP4_SSL(host, 993) as imap:
            imap.login(gebruiker, wachtwoord)
            imap.select('"Verzonden"', readonly=True)
            zoek = f'(TO "{adres}")' if not sinds else f'(TO "{adres}" SINCE {_imap_datum(sinds)})'
            _, d = imap.search(None, zoek)
            mids, eerste = [], ""
            for nr in (d[0] or b"").split():
                _, ruw = imap.fetch(nr, "(BODY.PEEK[HEADER.FIELDS (MESSAGE-ID SUBJECT DATE)])")
                if not ruw or not ruw[0] or not isinstance(ruw[0], tuple):
                    continue
                kop = email.message_from_bytes(ruw[0][1])
                if onderwerp1 and _zonder_re(_leesbaar(kop.get("Subject"))) != _zonder_re(onderwerp1):
                    continue
                if vanaf and _kop_tijd(kop) < vanaf:
                    continue         # eerdere mail met hetzelfde onderwerp, andere reeks
                mid =re.sub(r"\s+", "", _leesbaar(kop.get("Message-ID")))
                if mid.startswith("<"):
                    mids.append(mid)
                    eerste = eerste or re.sub(r"\s+", " ", _leesbaar(kop.get("Subject"))).strip()
            return mids, eerste
    except Exception as e:  # noqa: BLE001 — nooit de verzending breken
        print(f"  (draad niet uit Verzonden gelezen: {e})")
        return [], ""


MAIL1_MET_AFMELDKOP = False


def _bericht(lead: dict, n: int, van: str, st: dict | None = None,
             echt: tuple[list[str], str] | None = None) -> EmailMessage:
    onderwerp, tekst = _mailtekst(lead, n, st)
    msg = EmailMessage()
    msg["From"] = f"{AFZENDER_NAAM} <{van}>"
    msg["To"] = lead["email"]
    # Eén draad (Daniel, 21-12-2026): mail 2 en 3 reageren op de mails ervoor, met
    # "Re:" + het onderwerp van mail 1, zodat ze onder mail 1 staan en mail 3 niet
    # uit het niks komt. Elke mail krijgt een eigen Message-ID die we bewaren.
    if n >= 1:
        eerste = ((st or {}).get("verstuurd") or [{}])[0]
        basis = eerste.get("onderwerp") or _onderwerp(lead, 0, st)
        basis = re.sub(r"^(re:\s*)+", "", basis, flags=re.I)
        onderwerp = "Re: " + basis
        echte_mids, echt_onderwerp = echt or ([], "")
        if echt_onderwerp:
            onderwerp = "Re: " + re.sub(r"^(re:\s*)+", "", echt_onderwerp, flags=re.I)
        mids = echte_mids or [v["mid"] for v in (st or {}).get("verstuurd", []) if v.get("mid")]
        if mids:
            msg["In-Reply-To"] = mids[-1]
            msg["References"] = " ".join(mids)
    msg["Subject"] = onderwerp
    msg["Message-ID"] = make_msgid(domain=van.split("@")[-1] or "omnivaleur.nl")
    # Zonder deze kop ziet een mailprogramma geen nette afmeldweg en telt het
    # eerder als spam. Met een mailto hoef je er geen webpagina voor te bouwen.
    # Uitzondering mail 1 (Daniel, 21-12-2026): met de kop landde mail 1 in Gmail onder
    # Promoties, zonder in Primair (promotest ronde 2, team-notes). Mail 2 en 3 houden
    # hem. Zet MAIL1_MET_AFMELDKOP op True om terug te draaien.
    if n >= 1 or MAIL1_MET_AFMELDKOP:
        msg["List-Unsubscribe"] = f"<mailto:{van}?subject=stop>"
    msg.set_content(tekst)
    # Vanaf mail 2 meten we of er geopend wordt; mail 1 blijft schone tekst.
    # Zie _open_pixel_html voor het waarom van die grens.
    if n >= 1:
        msg.add_alternative(_open_pixel_html(lead["email"], tekst, BEURTEN[n][0]),
                            subtype="html")
    return msg


def draadtest(args) -> None:
    """Bewijs dat mail 1, 2 en 3 echt in één draad komen (Daniel, 21-12-2026).

    Stuurt de drie echte sjabloonmails, via dezelfde weg als de gewone verzending, aan
    JE EIGEN adres (niet aan een lead), zonder iets in de leadstatus te schrijven. Leest
    daarna uit Verzonden terug wat Zoho er echt van maakte en toont per mail Subject,
    In-Reply-To en References. Open daarna je eigen inbox: het moet één gesprek van
    drie mails zijn.
    Gebruik: leadgen_mail.py draadtest jouw@adres.nl"""
    adres = args.adres.strip().lower()
    host = _controleer_afzender()
    gebruiker = _need("MAIL_USER")
    lead = {"email": adres, "naam": "Test", "bedrijf": "Testbedrijf"}
    st: dict = {"verstuurd": []}
    start = datetime.now()          # alleen mails vanaf nu horen bij deze test
    def reeks() -> dict:
        return {"verstuurd": [{**st["verstuurd"][0], "op": start.isoformat(timespec="seconds")}]}
    with _postbode(gebruiker, host) as stuur:
        for n in range(len(BEURTEN)):
            echt = (_draad_van(adres, reeks()) if n >= 1 and not _resend_actief() else None)
            b = _bericht(lead, n, gebruiker, st, echt)
            stuur(b)
            st["verstuurd"].append({"beurt": BEURTEN[n][0], "onderwerp": b["Subject"],
                                    "mid": b["Message-ID"],
                                    "op": datetime.now().isoformat(timespec="seconds")})
            print(f"  → mail {n + 1} verstuurd: {b['Subject']}", flush=True)
            # Zoho moet hem eerst in Verzonden zetten: wacht tot hij er staat (max 90 s).
            for _ in range(18):
                time.sleep(5)
                if len(_draad_van(adres, reeks())[0]) >= n + 1:
                    break
    mids, eerste = _draad_van(adres, reeks())
    print(f"\nVerzonden (deze test) bevat {len(mids)} mail(s) aan {adres}; eerste onderwerp: {eerste!r}")
    host_i = os.environ.get("IMAP_HOST")
    with imaplib.IMAP4_SSL(host_i, 993) as imap:
        imap.login(gebruiker, _need("MAIL_PASS"))
        imap.select('"Verzonden"', readonly=True)
        _, d = imap.search(None, f'(TO "{adres}" SINCE {_imap_datum(start.date())})')
        ok = True
        # Alleen de mails van DEZE test (onderwerp van mail 1), op verzenddatum gesorteerd,
        # niet "de laatste drie in de map": die kunnen van een eerdere test of ronde zijn.
        onderwerp1 = st["verstuurd"][0]["onderwerp"]
        gevonden = []
        for nr in (d[0] or b"").split():
            _, ruw = imap.fetch(nr, "(BODY.PEEK[HEADER.FIELDS (SUBJECT MESSAGE-ID IN-REPLY-TO REFERENCES DATE)])")
            if not ruw or not ruw[0] or not isinstance(ruw[0], tuple):
                continue
            kop = email.message_from_bytes(ruw[0][1])
            if _zonder_re(_leesbaar(kop.get("Subject"))) != _zonder_re(onderwerp1):
                continue
            if _kop_tijd(kop) < start.timestamp() - 120:
                continue             # van een eerdere test met hetzelfde onderwerp
            gevonden.append((_kop_tijd(kop), kop))
        gevonden.sort(key=lambda x: x[0])
        vorige_mid = ""
        for i, (_, kop) in enumerate(gevonden[-len(BEURTEN):]):
            irt, ref = (_leesbaar(kop.get("In-Reply-To")).strip(), _leesbaar(kop.get("References")).strip())
            mid = re.sub(r"\s+", "", _leesbaar(kop.get("Message-ID")))
            n_ref = len(ref.split())
            print(f"\n  mail {i + 1}: {_leesbaar(kop.get('Subject'))}\n    Message-ID : {mid}"
                  f"\n    In-Reply-To: {irt or '-'}\n    References : {n_ref} verwijzing(en)")
            if i >= 1 and (not irt or not ref):
                ok = False
            if n_ref > i:            # mail 2 hoort naar 1 te verwijzen, mail 3 naar 2
                print("    ! verwijst naar meer mails dan deze reeks")
                ok = False
            if i >= 1 and re.sub(r"\s+", "", irt) != vorige_mid:
                print("    ! reageert niet op de mail ervoor")
                ok = False
            vorige_mid = mid
        if len(gevonden) < len(BEURTEN):
            print(f"\n  ! maar {len(gevonden)} van {len(BEURTEN)} mails teruggevonden in Verzonden")
            ok = False
    print("\nUITKOMST:", "koppen aanwezig, controleer nu in je inbox dat het één gesprek is."
          if ok else "FOUT: de draad klopt niet, zie hierboven.")


PROMOTEST_VARIANTEN = [
    # (label, onderwerp-wijziging, List-Unsubscribe aan, pixel aan)
    ("A", lambda o: o, True, False),                                   # zoals mail 1 nu is
    ("B", lambda o: (re.sub(r"\bje\b", "jouw", o, count=1) if re.search(r"\bje\b", o)
                     else o + "?"), False, False),                      # zonder List-Unsubscribe
    ("C", lambda o: "Een " + o[:1].lower() + o[1:], True, True),        # met pixel (html)
    ("D", lambda o: "Even een " + o[:1].lower() + o[1:], True, False),  # herhaling van A: meet de ruis
]


def _alias(adres: str, label: str, reeks: str = "") -> str:
    """jij@gmail.com -> jij+promotestxa@gmail.com: komt in dezelfde inbox, maar Gmail kan er
    met `deliveredto:` per variant op zoeken, ook als de onderwerpen op elkaar lijken.
    `reeks` maakt verse adressen voor een tweede ronde."""
    lokaal, _, domein = adres.partition("@")
    return f"{lokaal.split('+')[0]}+promotest{reeks}{label.lower()}@{domein}"


def promotest(args) -> None:
    """Welk verschil brengt mail 1 in Promoties? (Daniel, 21-12-2026)

    Stuurt de ECHTE mail 1 in vier varianten aan plusadressen van JE EIGEN Gmail, met per
    variant maar één ding anders:
      A  precies zoals mail 1 nu uitgaat (platte tekst, List-Unsubscribe, geen pixel)
      B  als A, maar zonder List-Unsubscribe
      C  als A, maar met de HTML-versie met onzichtbare pixel
      D  herhaling van A: als A en D verschillen, is de meting zelf te onrustig
    DEZELFDE tekst voor alle varianten: de sjabloonkeuze hangt aan het adres, dus de tekst
    wordt gekozen voor het hoofdadres en alleen de ontvanger wordt het plusadres (de eerste
    ronde deed dat per plusadres en vergeleek zo verschillende teksten). De onderwerpen
    verschillen een paar woorden, zodat Gmail ze niet in één gesprek stopt. Schrijft niets
    in de leadstatus. Daarna kijk je in Gmail, of laat je Claude kijken, waar elke variant landt.
    Gebruik: leadgen_mail.py promotest jouw@gmail.com [--reeks 2]"""
    adres = args.adres.strip().lower()
    if "@" not in adres:
        sys.exit("Geef je eigen e-mailadres op.")
    reeks = getattr(args, "reeks", "") or ""
    host = _controleer_afzender()
    gebruiker = _need("MAIL_USER")
    with _postbode(gebruiker, host) as stuur:
        for label, onderwerp_fn, met_lu, met_pixel in PROMOTEST_VARIANTEN:
            alias = _alias(adres, label, reeks)
            # tekst en sjabloon voor het HOOFDadres, zodat elke variant dezelfde tekst heeft
            b = _bericht({"email": adres, "naam": "Test", "bedrijf": "Testbedrijf"}, 0, gebruiker, None)
            del b["To"]
            b["To"] = alias
            onderwerp = onderwerp_fn(b["Subject"])
            del b["Subject"]
            b["Subject"] = onderwerp
            del b["List-Unsubscribe"]
            if met_lu:
                b["List-Unsubscribe"] = f"<mailto:{gebruiker}?subject=stop>"
            if met_pixel:
                b.add_alternative(_open_pixel_html(alias, b.get_content(), "promotest"),
                                  subtype="html")
            stuur(b)
            print(f"  → variant {label} verstuurd aan {alias}: {onderwerp}"
                  f"  [List-Unsubscribe: {'ja' if met_lu else 'nee'}, pixel: {'ja' if met_pixel else 'nee'}]",
                  flush=True)
            time.sleep(20)          # niet vier mails in één seconde van dezelfde afzender
    print("\nKlaar. Kijk over een paar minuten in Gmail per variant, bijvoorbeeld met de zoekopdracht")
    print("  category:promotions deliveredto:" + _alias(adres, "a", reeks))
    print("  category:primary deliveredto:" + _alias(adres, "a", reeks))
    print("en dan hetzelfde voor b, c en d. Promoties of Primair is het antwoord.")


def send(args) -> None:
    host = _controleer_afzender(met_verbinding=not args.dry_run)
    gebruiker = (os.environ.get("MAIL_USER") or "jij@omnivaleur.nl") if args.dry_run \
        else _need("MAIL_USER")
    state = _state()
    budget = _dagbudget(state, args.per_dag)
    rij = _wachtrij(state, budget)
    if not rij:
        print("Niemand is vandaag aan de beurt.")
        return

    print(f"Verzenddag {_dagnummer(state)}, {len(rij)} mails"
          f"{' (dry-run)' if args.dry_run else ''}.\n")
    if args.dry_run:
        lead, n, _ = rij[0]
        stt = state.get(lead["email"].lower())
        print(f"Voorbeeld — [{_variant(lead['email'], stt, lead)}] {_onderwerp(lead, n, stt)}\n"
              f"aan: {lead['email']}\n")
        print(_mailtekst(lead, n, stt)[1])
        print("\n" + "-" * 60)
        for lead, n, waarom in rij:
            stt = state.get(lead["email"].lower())
            print(f"  [{_variant(lead['email'], stt, lead)}] {BEURTEN[n][0]}  "
                  f"{lead['email']:38s} {waarom}")
        return

    boek = Leadboek()
    verstuurd = _verstuur(rij, gebruiker, host, state, boek)
    boek.afsluiten()
    if klantenlijst_kapot:
        # Niet als voetnoot maar als kop: nul mails ziet er precies zo uit als een
        # rustige dag, en dat is nu juist het verschil dat je moet zien.
        print(f"\n  !! ER IS NIETS VERSTUURD OMDAT DE KLANTENLIJST ONBEKEND IS:")
        print(f"     {klantenlijst_kapot}")
        print("     Herstel dat eerst; daarna loopt de volgende ronde vanzelf weer.")
    print(f"\n{verstuurd} mails verstuurd. Morgen weer — draai 'check' voor antwoorden.")


# ── Versturen zonder SMTP ─────────────────────────────────────────────────
#
# Op Daniels Mac gaat mail gewoon over SMTP naar Zoho. Op de server (Railway)
# kan dat niet: die blokkeert de mailpoorten, dus daar gaat alles over https via
# Resend. Zelfde bericht, andere weg naar buiten. Staat er een RESEND_API_KEY in
# de omgeving, dan is dat het teken dat we op de server draaien.
def _resend_actief() -> bool:
    return bool(os.environ.get("RESEND_API_KEY", "").strip())


_resend_domein_ok: bool | None = None


def resend_mag_versturen() -> bool:
    """Accepteert Resend ons afzenderdomein?

    Zo niet, dan weigert hij ELKE mail. Zonder deze controle probeert de machine
    elke tien minuten opnieuw te versturen, mislukt alles, en is van buitenaf niet
    te zien waarom er niets gebeurt. Gemeten 20-08-2026: in Resend stond alleen
    omnivaleur.com geverifieerd, terwijl de koude mail van omnivaleur.nl komt —
    bewust een ander domein, zodat koude mail nooit de reputatie van het
    productdomein kan beschadigen.
    """
    global _resend_domein_ok
    if _resend_domein_ok is not None:
        return _resend_domein_ok
    if not _resend_actief():
        _resend_domein_ok = True          # SMTP: niets te controleren
        return True
    domein = (os.environ.get("MAIL_USER", "").split("@")[-1] or "").lower()
    try:
        import httpx
        r = httpx.get("https://api.resend.com/domains",
                      headers={"Authorization": f"Bearer {os.environ['RESEND_API_KEY'].strip()}"},
                      timeout=15.0)
        r.raise_for_status()
        goed = {d.get("name", "").lower() for d in (r.json().get("data") or [])
                if d.get("status") == "verified"}
    except Exception as e:  # noqa: BLE001 — bij twijfel niet mailen
        print(f"  (Resend-domeinen niet gelezen: {e})")
        _resend_domein_ok = False
        return False
    _resend_domein_ok = domein in goed
    if not _resend_domein_ok:
        print(f"  ⚠ Resend kent {domein} niet als geverifieerd domein "
              f"(wel: {', '.join(sorted(goed)) or 'geen'}). Er wordt niets verstuurd "
              f"tot dat domein is toegevoegd; antwoorden lezen en concepten "
              f"klaarzetten gaat gewoon door.")
    return _resend_domein_ok


def _resend_stuur(msg: EmailMessage) -> None:
    import httpx
    # ELKE ONTVANGER APART. Resend wil een lijst met losse adressen; "a@x, b@y"
    # als één tekst weigert hij met een 422. Alle berichten aan Daniel zelf gaan
    # naar twee adressen (ALARM_NAAR), dus precies de seintjes over wat er
    # klaarligt kwamen zo nooit aan — en de fout stond alleen in het serverlog.
    ontvangers = [a.strip() for a in str(msg["To"] or "").split(",") if a.strip()]
    # Vanaf opvolgmail 2 is msg multipart/alternative (zie _bericht: add_alternative
    # voor de open-pixel), en msg.get_content() op zo'n bericht gooit altijd
    # KeyError('multipart/alternative') — get_content() kent geen multipart-type.
    # get_body() werkt op beide vormen: het pakt het tekstdeel uit een multipart-
    # bericht en geeft zichzelf terug als het al gewoon tekst is (mail 1).
    plat = msg.get_body(preferencelist=("plain",))
    lading = {
        "from": msg["From"],
        "to": ontvangers,
        "subject": msg["Subject"],
        "text": (plat if plat is not None else msg).get_content(),
    }
    koppen = {k: msg[k] for k in ("List-Unsubscribe", "In-Reply-To", "References", "Message-ID")
              if msg[k]}
    if koppen:
        lading["headers"] = koppen
    r = httpx.post("https://api.resend.com/emails",
                   headers={"Authorization": f"Bearer {os.environ['RESEND_API_KEY'].strip()}"},
                   json=lading, timeout=25.0)
    if r.status_code >= 300:
        raise RuntimeError(f"Resend weigerde de mail ({r.status_code}): {r.text[:200]}")


# ── Alarm als de machine zelf stukligt ───────────────────────────────────────
# WAAROM DIT ER IS (31-08-2026)
# Supabase zette het project op slot wegens overschreden verkeer. De mailagent
# klapte daarop meteen om bij de eerste regel, en dat was het. Geen concepten,
# geen opvolging, geen bericht — een etmaal lang, terwijl er vier klanten op een
# antwoord wachtten. Een machine die onbewaakt draait moet zélf kunnen roepen
# dat hij stukligt, en wel langs een weg die niets nodig heeft van het onderdeel
# dat kapot is (dus geen database).
#
# Hooguit één keer per ALARM_STILTE uur, anders staat er elke tien minuten een
# nieuwe mail in de bus en kijkt niemand er meer naar.
ALARM_STILTE_UREN = 6
_ALARMKLOK = Path.home() / ".omnivaleur-storingsalarm"


def _storingsalarm(reden: str, onderwerp: str = "De klantenservice ligt stil",
                   uitleg: str = "") -> None:
    """Meld dat de machine zelf niet kan draaien. Faalt dit ook, dan zwijgt het."""
    try:
        vorige = float(_ALARMKLOK.read_text().strip()) if _ALARMKLOK.exists() else 0.0
    except Exception:  # noqa: BLE001
        vorige = 0.0
    nu = time.time()
    if nu - vorige < ALARM_STILTE_UREN * 3600:
        return
    host, van = os.environ.get("MAIL_HOST"), os.environ.get("MAIL_USER")
    if not (host and van and ALARM_NAAR):
        return
    msg = EmailMessage()
    msg["From"] = f"Klantenservice <{van}>"
    msg["To"] = ", ".join(ALARM_NAAR)
    msg["Subject"] = onderwerp
    if uitleg:
        msg.set_content(f"{uitleg}\n\nWat er misgaat:\n{reden}\n\nZolang dit duurt komt er "
                        f"hooguit elke {ALARM_STILTE_UREN} uur een herinnering.\n")
    else:
        msg.set_content(
            "De mailagent kan zijn eigen administratie niet lezen of schrijven en "
            "heeft daarom NIETS gedaan deze beurt: geen concepten, geen opvolging, "
            "geen antwoorden.\n\n"
            f"Wat er misgaat:\n  {reden}\n\n"
            "Er wordt bewust niets verstuurd zolang dit speelt. Doorwerken zonder "
            "administratie betekent dat mensen dezelfde mail twee keer krijgen, en "
            "dat is niet terug te halen.\n\n"
            f"Zolang dit duurt komt er hooguit elke {ALARM_STILTE_UREN} uur een "
            "herinnering.\n")
    try:
        with _postbode(van, host) as stuur:
            stuur(msg)
        _ALARMKLOK.write_text(str(nu))
        print(f"  ↳ storingsalarm gestuurd naar {', '.join(ALARM_NAAR)}")
    except Exception as e:  # noqa: BLE001 — als dít ook stuk is, rest alleen het logboek
        print(f"  (storingsalarm niet verstuurd: {e})")


@contextlib.contextmanager
def _postbode(gebruiker: str, host: str):
    """Levert één functie op die een bericht de deur uit doet, langs welke weg dan
    ook. Zo hoeft de verzendlus niets te weten van SMTP of Resend."""
    if _resend_actief():
        yield _resend_stuur
        return
    with smtplib.SMTP_SSL(host, 465, context=ssl.create_default_context()) as smtp:
        smtp.login(gebruiker, _need("MAIL_PASS"))
        yield smtp.send_message


def _verstuur(rij: list, gebruiker: str, host: str, state: dict,
              boek: "Leadboek") -> int:
    """Het eigenlijke verzenden. Zowel `send` als de autonome `tick` lopen hier
    doorheen, zodat er maar één plek is waar de administratie wordt bijgewerkt."""
    verstuurd = 0
    with _postbode(gebruiker, host) as stuur:
        for i, (lead, n, _) in enumerate(rij):
            sleutel = lead["email"].lower()
            vooraf = state.get(sleutel)            # None bij een nieuwe lead
            try:
                bericht = _bericht(lead, n, gebruiker, vooraf,
                                   _draad_van(lead["email"], vooraf) if n >= 1 and not _resend_actief()
                                   else None)
                stuur(bericht)
            except Exception as e:  # noqa: BLE001 — één weigering stopt de rest niet
                print(f"  ! {lead['email']}: {e}")
                continue
            st = state.setdefault(sleutel, {"verstuurd": [],
                                            "bedrijf": _bedrijfsnaam(lead)})
            st.setdefault("variant", _variant(sleutel, st, lead))   # bevriest op mail 1
            st.setdefault("vorm", _vormkeuze(lead, st))
            if _vorm(lead) == "jullie":
                st.setdefault("vorm_test", not st["verstuurd"])      # telt mee in abtest
            st["verstuurd"].append({"beurt": BEURTEN[n][0],
                                    "op": datetime.now().isoformat(timespec="seconds"),
                                    "onderwerp": bericht["Subject"],
                                    "mid": bericht["Message-ID"]})
            st["laatste"] = datetime.now().isoformat(timespec="seconds")
            try:
                _save_state(state)      # na elke mail, zodat een crash niets dubbel doet
            except OpslagOnbereikbaar as e:
                # STOPPEN, NIET DOORGAAN. Deze mail is de deur uit maar staat
                # nergens genoteerd. Elke volgende mail vergroot alleen de groep
                # die hem straks nog een keer krijgt.
                print(f"!! administratie niet bijgewerkt na {lead['email']} — "
                      f"de rest van de ronde gaat NIET door: {e}")
                _storingsalarm(f"{e}\n\nDe mail aan {lead['email']} is wél verstuurd "
                               f"maar niet genoteerd; controleer die ene met de hand.")
                return verstuurd + 1
            verstuurd += 1
            boek.verstuurd(lead, n, bericht["Subject"], reeks=st["variant"])
            print(f"  → [{st['variant']}] {BEURTEN[n][0]} {lead['email']}", flush=True)
            if i < len(rij) - 1:
                time.sleep(random.uniform(*PAUZE))
    return verstuurd


# -------------------------------------------------------------------- check


def check(args) -> None:
    state = _state()
    if not state:
        sys.exit("Nog niets verstuurd.")
    boek = Leadboek()
    nieuw, afgemeld, bounces = _check_inbox(state, boek, args.dagen)
    boek.afsluiten()
    print(f"{nieuw} nieuwe antwoorden, {afgemeld} afmeldingen, {bounces} bounces.")
    if nieuw:
        print("\nWie heeft geantwoord:")
        for adres, st in state.items():
            if st.get("beantwoord", "").startswith(date.today().isoformat()):
                print(f"  {st.get('bedrijf') or adres} — {adres}")


def _domeinstam(domein: str) -> str:
    # Alleen de naam zelf: geen subdomein, geen extensie, geen streepjes.
    # "info@mail.afstandsbediening-online.nl" → "afstandsbedieningonline".
    kern = ".".join(domein.split(".")[-2:]).rsplit(".", 1)[0]
    return re.sub(r"[^a-z0-9]", "", kern)


def _zelfde_bedrijf_uit(afzender: str, kandidaten) -> str | None:
    """Het adres uit `kandidaten` dat bij deze afzender hoort, op domein.

    Alleen bij precies één treffer. Twee mensen bij hetzelfde bedrijf die allebei
    zijn aangeschreven mag je niet op de gok aan elkaar knopen: dan zou het
    antwoord van de een de opvolging van de ander stilzetten."""
    domein = afzender.split("@")[-1].lower()
    if not domein or "." not in domein:
        return None
    mij = _domeinstam(domein)
    if len(mij) < 8:                 # "shop", "abc" — te kort om iets te bewijzen
        return None

    gevonden = []
    for adres in kandidaten:
        ander = _domeinstam(adres.split("@")[-1].lower())
        if len(ander) < 8:
            continue
        # Gelijk, of de een is het begin van de ander: afstandsbediening ↔
        # afstandsbedieningonline. Verderop in de naam laten we los, want dan
        # gaat het al snel over toevallige woorddelen.
        if mij == ander or mij.startswith(ander) or ander.startswith(mij):
            gevonden.append(adres)
    return gevonden[0] if len(gevonden) == 1 else None


def _zelfde_bedrijf(afzender: str, state: dict) -> str | None:
    """Het adres uit de administratie dat bij deze afzender hoort, op domein.
    Zie _zelfde_bedrijf_uit voor de regel zelf."""
    return _zelfde_bedrijf_uit(afzender, state.keys())


def _adres_uit_citaat(body: str, state: dict) -> str | None:
    """Vangnet voor als het antwoord van een heel ander adres komt dan waar wij
    naartoe schreven — niet een variant van hetzelfde domein (dat vangt
    _zelfde_bedrijf al af), maar een persoonlijk adres. Tino Smits van Neopta
    antwoordde bijvoorbeeld vanaf neopta@outlook.com op mail die naar
    info@neopta.nl was gestuurd; "neopta" vs "outlook" heeft geen overlappende
    domeinnaam, dus _zelfde_bedrijf mist dit.

    Het geciteerde bericht eronder ("Aan: info@neopta.nl") bevat het adres dat
    wij wél kennen. Alleen een adres dat al in de administratie staat telt mee —
    zo kan dit nooit een lead aan de verkeerde lead knopen."""
    for adres in re.findall(r"[\w.+-]+@[\w.-]+\.\w{2,}", body):
        adres = adres.lower()
        if adres in state:
            return adres
    return None


def _adres_uit_draad(msg, state: dict, verzonden: list[dict]) -> str | None:
    """Het adres waar wij naartoe schreven, via de draad van dit antwoord.

    Gemeten geval Antiek de Evenaar (06-10-2026): mail 1 ging naar
    info@antiekdeevenaar.nl, de eigenaar antwoordde "geen interesse" vanaf zijn
    privéadres ed.adema@planet.nl, en zijn iPhone citeert alleen "Daniel de Koning
    schreef", zonder ontvanger. Domein en citaat vonden dus niets, het antwoord
    werd niet gezien en een week later kreeg hij mail 2 toch. Elk antwoord draagt
    wél In-Reply-To en References van onze mail, ongeacht van welk adres het komt:
    dat is de enige sleutel die altijd klopt. Alleen een adres dat al in de
    administratie staat telt mee."""
    verwezen = set()
    for veld in ("In-Reply-To", "References"):
        for mid in _leesbaar(msg.get(veld)).split():
            if mid.startswith("<"):
                verwezen.add(mid)
    if not verwezen:
        return None
    for mail in verzonden:
        if mail.get("mid") in verwezen and mail.get("adres") in state:
            return mail["adres"]
    return None


def _laatst_verstuurd_per_adres() -> dict[str, float]:
    """Per ontvanger het tijdstip van onze laatste mail, in seconden sinds 1970."""
    uit: dict[str, float] = {}
    for mail in _verzonden_lezen():
        adres, ts = mail["adres"], mail["op"]
        if adres and (adres not in uit or ts > uit[adres]):
            uit[adres] = ts
    return uit


def _leesbaar(waarde) -> str:
    """Een mailkop terugbrengen tot gewone tekst, ook als hij gecodeerd is."""
    if not waarde:
        return ""
    try:
        return str(make_header(decode_header(str(waarde))))
    except Exception:  # noqa: BLE001
        return str(waarde)


# ─────────────────────────────────────────────────────────────────────────────
# BERICHTEN IN BULK OPHALEN
#
# WAAROM (29-08-2026). Elke ronde vroeg de postbus bericht voor bericht op: één
# IMAP-aanroep per mail, honderden per beurt, en voor de map Verzonden zelfs de
# volledige mail inclusief bijlagen. Heen en weer naar Zoho kost telkens een
# tiende seconde; bij 381 verzonden mails, 123 binnengekomen mails en drie
# stappen die dezelfde mappen nóg eens doorlopen liep één beurt op tot ongeveer
# twintig minuten. De server kapt een beurt af na vijfentwintig, en dan is het
# werk dat al gedaan was niet meer weggeschreven — dat is precies hoe er drie
# concepten voor dezelfde persoon konden ontstaan.
#
# IMAP kan een reeks berichten in ÉÉN aanroep leveren. Dat is dezelfde vraag, met
# honderden keren minder wachten. Alleen de kopteksten waar dat kan, en de
# volledige mail in kleine groepjes waar het moet — een hele map in één keer
# ophalen zou het geheugen van de server opeten.
KOPPEN_PER_KEER = 200        # kopteksten zijn klein
BERICHTEN_PER_KEER = 20      # volledige mails dragen bijlagen mee


def _in_groepjes(nummers: list, per: int):
    for i in range(0, len(nummers), per):
        yield nummers[i:i + per]


def _fetch_in_bulk(imap, nummers, wat: str, per: int) -> dict:
    """{volgnummer: ruwe bytes} voor alle gevraagde berichten."""
    uit: dict[bytes, bytes] = {}
    nummers = [n for n in (nummers or []) if n]
    if not nummers:
        return uit
    for groep in _in_groepjes(nummers, per):
        try:
            _, data = imap.fetch(b",".join(groep).decode(), wat)
        except Exception:  # noqa: BLE001 — één mislukte groep mag de rest niet slopen
            continue
        for stuk in data or []:
            if not isinstance(stuk, tuple) or len(stuk) < 2:
                continue
            m = re.match(rb"^\s*(\d+)", stuk[0] or b"")
            if m and stuk[1]:
                uit[m.group(1)] = stuk[1]
    return uit


def _koppen_in_bulk(imap, nummers) -> dict:
    """{volgnummer: bericht met alleen de kopteksten}."""
    uit = {}
    for num, ruw in _fetch_in_bulk(imap, nummers, "(BODY.PEEK[HEADER])",
                                    KOPPEN_PER_KEER).items():
        try:
            uit[num] = email.message_from_bytes(ruw)
        except Exception:  # noqa: BLE001
            continue
    return uit


def _berichten_in_bulk(imap, nummers) -> dict:
    """{volgnummer: ruwe, volledige mail}. Markeert als gelezen, net als eerst."""
    return _fetch_in_bulk(imap, nummers, "(RFC822)", BERICHTEN_PER_KEER)


def _uid_berichten_in_bulk(imap, uids) -> dict:
    """{uid: ruwe, volledige mail}. Op UID werken is nodig zodra er iets
    verplaatst of verwijderd wordt: volgnummers schuiven dan op."""
    uit: dict[bytes, bytes] = {}
    uids = [u for u in (uids or []) if u]
    for groep in _in_groepjes(uids, BERICHTEN_PER_KEER):
        try:
            _, data = imap.uid("fetch", b",".join(groep).decode(), "(UID RFC822)")
        except Exception:  # noqa: BLE001
            continue
        for stuk in data or []:
            if not isinstance(stuk, tuple) or len(stuk) < 2:
                continue
            m = re.search(rb"UID\s+(\d+)", stuk[0] or b"")
            if m and stuk[1]:
                uit[m.group(1)] = stuk[1]
    return uit


# Hoe ver terug de "wie sprak het laatst"-vragen kijken. Verder dan dit is een
# gesprek zo oud dat er geen opvolging meer op volgt, en elke extra maand kost
# alleen maar tijd.
LAATST_DAGEN = 60

# Hoe ver terug de "is hier al ÓÓIT contact geweest"-controles kijken
# (_eigen_mail_meenemen, _al_gemaild_voor_het_lead_werd). Dit is geen vraag
# over een lopend gesprek maar over wie nooit koud gemaild mag worden, dus
# hier telt oud contact nog gewoon mee: LAATST_DAGEN is daarvoor te kort.
# 400 dekt ruim de hele levensduur van het bedrijf tot nu toe (19-09-2026).
EERDER_CONTACT_DAGEN = 400


def _sinds(dagen: int) -> str:
    return (datetime.now() - timedelta(days=dagen)).strftime("%d-%b-%Y")


def _beantwoorde_berichten() -> set[str]:
    """Message-ID's van binnengekomen mails waar al een antwoord op is gegaan.

    Waarom niet op e-mailadres: gemeten geval afstandsbediening (18-08-2026).
    De koude mail ging naar info@afstandsbediening-online.nl, hun antwoord kwam
    van info@afstandsbediening.nl, en Daniel antwoordde op dát adres. Op adres
    vergeleken leek het bericht dus onbeantwoord en werd er een tweede keer een
    concept voor opgesteld. Het gesprek is de enige betrouwbare sleutel: elk
    antwoord draagt In-Reply-To en References van het bericht waarop het slaat,
    ongeacht welk adres iemand gebruikt.

    Concepten tellen mee. Een concept dat al klaarligt is een antwoord dat nog
    verstuurd moet worden, geen reden om er nog een naast te leggen.
    """
    uit: set[str] = set()
    for mail in _verzonden_lezen():
        uit |= mail["verwijst"]
    host, gebruiker = os.environ.get("IMAP_HOST"), os.environ.get("MAIL_USER")
    wachtwoord = os.environ.get("MAIL_PASS")
    if not (host and gebruiker and wachtwoord):
        return uit
    try:
        with imaplib.IMAP4_SSL(host, 993) as imap:
            imap.login(gebruiker, wachtwoord)
            bestaand = {r.decode().split(' "/" ')[-1].strip('"')
                        for r in (imap.list()[1] or [])}
            for map_ in (CONCEPTMAP, "Drafts"):
                if map_ not in bestaand:
                    continue
                imap.select(f'"{map_}"', readonly=True)
                _, d = imap.search(None, "ALL")
                for kop in _koppen_in_bulk(imap, (d[0] or b"").split()).values():
                    for veld in ("In-Reply-To", "References"):
                        # Zoho verstuurt deze koppen gecodeerd terug
                        # ("=?utf-8?q?=3CAM9PR03...=3E?="). Ongedecodeerd
                        # vergelijken vindt nooit iets.
                        for mid in _leesbaar(kop.get(veld)).split():
                            if mid.startswith("<"):
                                uit.add(mid)
    except Exception as e:  # noqa: BLE001
        print(f"  (concepten niet gelezen: {e})")
    return uit


def _wij_spraken_het_laatst(afzender: str, binnen_op: float | None,
                            laatst_verstuurd: dict[str, float]) -> bool:
    """Hebben wij ná dit bericht al iets naar deze persoon gestuurd?

    Kijkt niet alleen naar het exacte adres maar ook naar de bedrijfsnaam in het
    domein: iemand mailt vanaf info@bedrijf.nl terwijl wij naar
    info@bedrijf-online.nl schreven, en op adres alleen zie je dat niet.
    """
    if not afzender or not binnen_op:
        return False
    stam = afzender.split("@")[-1].split(".")[0].lower().replace("-online", "")
    for adres, wanneer in laatst_verstuurd.items():
        if wanneer <= binnen_op:
            continue
        if adres == afzender:
            return True
        if stam and len(stam) >= 5 and stam in adres.split("@")[-1]:
            return True
    return False


def _check_inbox(state: dict, boek: "Leadboek", dagen: int) -> tuple[int, int, int]:
    """Antwoorden, afmeldingen en bounces ophalen. Wie antwoordt krijgt geen
    opvolgmail meer; dat is het verschil tussen opvolgen en zeuren."""
    host, gebruiker = _need("IMAP_HOST"), _need("MAIL_USER")
    sinds = (date.today() - timedelta(days=dagen)).strftime("%d-%b-%Y")
    nieuw = afgemeld = bounces = 0
    per_adres = {l["email"].lower(): l for l in _leads()}
    # Wanneer schreven wij voor het laatst naar elk adres? Nodig om te zien of een
    # binnengekomen bericht nog een antwoord verdient of allang is afgehandeld.
    laatst_verstuurd = _laatst_verstuurd_per_adres()
    al_beantwoord = _beantwoorde_berichten()
    with imaplib.IMAP4_SSL(host, 993) as imap:
        imap.login(gebruiker, _need("MAIL_PASS"))
        # Ook in Beantwoord kijken. Daar is in het verleden mail beland die nooit
        # beantwoord was (zie _waar_hoort_dit); zonder deze map zou die voorgoed
        # onzichtbaar blijven voor de machine.
        berichten = []
        for map_ in ("INBOX", MAP_BEANTWOORD):
            try:
                if imap.select(f'"{map_}"')[0] != "OK":
                    continue
                _, data = imap.search(None, f'(SINCE {sinds})')
            except Exception:  # noqa: BLE001
                continue
            berichten.extend(_berichten_in_bulk(imap, (data[0] or b"").split()).values())

        # ÉÉN CONCEPT PER PERSOON, EN ALLEEN OP HET LAATSTE BERICHT.
        #
        # Deze lus liep over élk bericht van de afgelopen twee weken en legde er
        # een concept bij als het nog niet was afgedekt. Bij iemand die drie keer
        # had geschreven kwamen er dus drie concepten. Gemeten op 18-08-2026:
        # drie voor lamargames, drie voor usedcdnl, twee voor Otte, in één beurt.
        # Een gesprek beantwoord je op het laatste bericht, niet op alle drie.
        ontleed = []
        for _ruw in berichten:
            m = email.message_from_bytes(_ruw)
            try:
                _ts = parsedate_to_datetime(m.get("Date", "")).timestamp()
            except Exception:  # noqa: BLE001
                _ts = 0.0
            ontleed.append((_ts, m))
        ontleed.sort(key=lambda x: x[0])
        nieuwste: dict[str, float] = {}
        for _ts, m in ontleed:
            _van = parseaddr(m.get("From", ""))[1].lower()
            if _van:
                nieuwste[_van] = max(nieuwste.get(_van, 0.0), _ts)

        for _ts, msg in ontleed:
            afzender = parseaddr(msg.get("From", ""))[1].lower()
            body = _platte_tekst(msg)
            is_laatste = _ts >= nieuwste.get(afzender, 0.0)

            if BOUNCE_AFZENDERS.search(afzender):
                for adres in re.findall(r"[\w.+-]+@[\w.-]+\.\w{2,}", body):
                    st = state.get(adres.lower())
                    if st and not st.get("bounce"):
                        st["bounce"] = True
                        bounces += 1
                        if per_adres.get(adres.lower()):
                            boek.gebounced(per_adres[adres.lower()])
                continue

            st = state.get(afzender)
            if not st:
                # De draad gaat vóór elke gok op domein of citaat: In-Reply-To
                # wijst naar onze eigen mail en dus naar het adres dat we kennen.
                afzender = _adres_uit_draad(msg, state, _verzonden_lezen()) or afzender
                st = state.get(afzender)
            if not st:
                # Antwoorden komen lang niet altijd terug van het adres waar wij
                # naartoe schreven. A. Dinkelaar kreeg mail op
                # info@afstandsbediening-online.nl en antwoordde vanaf
                # info@afstandsbediening.nl — voor de machine een wildvreemde, dus
                # zijn "nee dank je, het is al geautomatiseerd" werd niet gezien
                # én de opvolgmails liepen gewoon door. Zelfde huis, ander adres:
                # koppel op domein zodra dat maar één kandidaat oplevert.
                afzender = _zelfde_bedrijf(afzender, state) or afzender
                st = state.get(afzender)
            if not st:
                afzender = _adres_uit_citaat(body, state) or afzender
                st = state.get(afzender)
            if not st:
                continue
            kop = str(msg.get("Subject", ""))
            automatisch = (AUTO_ONDERWERP.match(kop.replace("Re:", "").strip())
                           or msg.get("Auto-Submitted", "").lower().startswith("auto")
                           or msg.get("X-Autoreply") or msg.get("X-Autorespond")
                           or AUTO_TEKST.search(body[:400]))
            if automatisch:
                st["auto_antwoord"] = True
                continue

            lead = per_adres.get(afzender)
            # Wat voor antwoord is dit? De vololgorde is niet willekeurig: een
            # afmelding is het zwaarst, daarna "we gebruiken al iets" (dat vaak
            # óók een afwijzende zin bevat, en dan is de tool het echte nieuws),
            # dan een gewone nee. Blijft er niets over, dan is het warm.
            # Indelen op wat ZIJ schreef, niet op het citaat van onze eigen mail
            # eronder — zie _eigen_tekst.
            kort = _eigen_tekst(body)[:600] or body[:400]
            if AFMELD_WOORDEN.search(kort):
                soort = "afmelding"
            elif CONCURRENT.search(kort):
                soort = "warm" if INTERESSE.search(kort) else "concurrent"
            elif AFWIJZING.search(kort):
                soort = "afwijzing"
            else:
                soort = "warm"

            if not st.get("beantwoord"):
                st["beantwoord"] = datetime.now().isoformat(timespec="seconds")
                st["soort"] = soort
                nieuw += 1
                if lead:
                    boek.geantwoord(lead, soort)
                # De reactie zelf bewaren, met de mail die hem uitlokte erbij.
                # Zonder de tekst valt er niets over patronen te zeggen ("waarom
                # zegt men nee?"), en zonder de laag valt niet te vergelijken
                # welke van de drie mails het gesprek opent. Alleen de EERSTE
                # reactie: dat is de reactie op de koude tekst, daarna gaat het
                # over het gesprek en niet meer over de mail.
                #
                # Dit mag de ronde nooit stilleggen. Tot en met 13-09-2026 deed
                # een mislukte schrijfactie hier precies dat: de state-save staat
                # pas na deze hele lus, dus een fout die hier omhoog kwam gooide
                # ook st["beantwoord"] en de Sheets-update van deze en van alle
                # latere berichten in die beurt weg, zonder dat het ooit in het
                # dagoverzicht verscheen. Gemeten: het reactielogboek stond sinds
                # die dag stil terwijl er gewoon volop werd geantwoord.
                try:
                    _onthoud_reactie(afzender, soort, _welke_beurt(st, _kop_tijd(msg)), body)
                except Exception as e:  # noqa: BLE001
                    boek._fout(f"reactielog {afzender} niet bijgewerkt: {e}")

            # ── Een concept voor ELK nieuw bericht, niet alleen het eerste ──
            #
            # Dit blok zat eerst binnen "if not beantwoord", en daarmee kreeg
            # alleen de allereerste reactie een concept. Precies de gesprekken die
            # ertoe doen — iemand die doorvraagt, twijfelt, een probleem meldt —
            # kregen dus niets, terwijl een eenmalige "geen interesse" wel netjes
            # werd voorbereid. Gemeten op 18-08-2026: zes onbeantwoorde berichten
            # in de postbus, nul concepten.
            #
            # Twee grenzen. Nooit iets voor wie zich afmeldde. En niets als Daniel
            # ná dit bericht al heeft geantwoord: dan is het gesprek verder en zou
            # een concept een gepasseerd station zijn.
            try:
                binnen_op = parsedate_to_datetime(msg.get("Date", "")).timestamp()
            except Exception:  # noqa: BLE001
                binnen_op = None

            al_gedaan = float(st.get("laatste_inkomend") or 0)
            beantwoord_door_daniel = laatst_verstuurd.get(afzender)
            # Is het concept dat we hiervoor maakten weggegooid? Dan één nieuwe
            # kans. Zie `_concept_verdwenen` voor waarom, en waarom precies één.
            opnieuw = bool(
                binnen_op and st.get("concept_klaar")
                and 0 < al_gedaan and binnen_op <= al_gedaan
                and float(st.get("concept_opnieuw") or 0) < binnen_op
                and _concept_verdwenen(afzender))
            # Ligt er al een antwoord of een concept voor precies dit bericht,
            # dan zijn we klaar. Dit is de enige controle die ook standhoudt als
            # iemand vanaf een ander adres schrijft dan waar wij naartoe mailden.
            # Alleen het CONCEPT overslaan, niet de rest: de status in Notion en
            # het opbergen van het bericht horen ook dan gewoon door te gaan.
            eigen_id = re.sub(r"\s+", " ", str(msg.get("Message-ID") or "")).strip()
            al_gedekt = bool(eigen_id and eigen_id in al_beantwoord)

            # WIE SPRAK HET LAATST. Dit is de regel die er echt toe doet.
            #
            # De draadcontrole hierboven kijkt naar In-Reply-To en References, en
            # die zijn niet te vertrouwen: van Daniels 217 verstuurde mails dragen
            # er 174 helemaal geen draadkoppen, omdat hij vanuit de webmail
            # antwoordt. Op 18-08-2026 leverde dat negen concepten op voor mensen
            # die hij de dag ervoor al had beantwoord.
            #
            # Wat wél altijd klopt: heeft hij ná hun laatste bericht iets naar hen
            # gestuurd, dan ligt de bal bij hen en hoeft er niets klaar te liggen.
            # Vergelijken gebeurt op adres én op bedrijfsnaam, want mensen
            # antwoorden vanaf een ander adres dan waar wij naartoe schreven.
            wij_aan_zet = _wij_spraken_het_laatst(afzender, binnen_op, laatst_verstuurd)

            if (lead and binnen_op and soort != "afmelding" and not al_gedekt
                    and is_laatste and not wij_aan_zet
                    and (binnen_op > al_gedaan or opnieuw)
                    and not (beantwoord_door_daniel and beantwoord_door_daniel > binnen_op)):
                # De machine schrijft geen concepten of antwoorden meer
                # (Daniel, 06-09-2026). Alleen vastleggen dát er een reactie
                # ligt, zodat we hem niet nog eens verwerken, en in Notion de
                # bal bij Daniel leggen. Hij beantwoordt zelf.
                st["laatste_inkomend"] = binnen_op
                if opnieuw:
                    # Die ene extra kans is nu gebruikt. Dit vastleggen verdween op
                    # 06-09 met de concepten, en toen kwam spaansesloffen-winkel.nl
                    # elke tien minuten opnieuw als warme reactie in het logboek.
                    st["concept_opnieuw"] = binnen_op
                _save_state(state)
                if soort in ("warm", "onbekend"):
                    boek.wacht_op_daniel(lead)

            # Een afsluitmailtje inplannen — niet nu versturen. Zie
            # AFSLUIT_* hierboven voor waarom er tijd tussen moet zitten.
            if (soort in ("concurrent", "afwijzing") and not AFSLUIT_UIT
                    and not st.get("afsluit_gepland") and not st.get("afgemeld")
                    and not st.get("auto_antwoord")):
                wacht = random.randint(*AFSLUIT_VERTRAGING)
                st["afsluit_gepland"] = soort
                st["afsluit_na"] = (datetime.now()
                                    + timedelta(minutes=wacht)).isoformat(timespec="seconds")

            if soort == "afmelding" and not st.get("afgemeld"):
                st["afgemeld"] = True
                afgemeld += 1
                if lead:
                    boek.afgemeld(lead)
            elif soort == "concurrent" and not st.get("concurrent"):
                st["concurrent"] = True
                if lead:
                    boek.gebruikt_concurrent(lead)
            elif soort == "afwijzing" and not st.get("afgewezen"):
                # Wel netjes geantwoord, maar het is nee. Geen afmelding — hij mag
                # over een half jaar best weer benaderd worden — maar in de lijst
                # hoort dit niet naast de warme reacties te staan.
                st["afgewezen"] = True
                if lead:
                    boek.afgewezen(lead)

    _save_state(state)
    return nieuw, afgemeld, bounces


def _jouw_antwoorden_verwerken(state: dict, boek: "Leadboek") -> int:
    """Leest wat Daniel zélf heeft teruggeschreven en zet die leads op 'bal bij hen'.

    Zonder dit blijft een lead op "jij bent aan zet" staan nadat hij allang
    geantwoord heeft, en dan klopt precies de lijst niet die hij elke dag opent —
    waarmee de hele indeling waardeloos wordt. Hij antwoordt vaak vanaf zijn
    telefoon, buiten de machine om, dus de postbus is hier de enige waarheid."""
    host, gebruiker = os.environ.get("IMAP_HOST"), os.environ.get("MAIL_USER")
    wachtwoord = os.environ.get("MAIL_PASS")
    if not (host and gebruiker and wachtwoord):
        return 0
    per_adres = {l["email"].lower(): l for l in _leads()}
    bijgewerkt = 0
    with imaplib.IMAP4_SSL(host, 993) as imap:
        imap.login(gebruiker, wachtwoord)
        beantwoord_na = _antwoorden_van_daniel(imap, gebruiker)
    for adres, datum in beantwoord_na.items():
        st = state.get(adres)
        if not st:
            # Ook hier: hij kan vanaf een ander adres geantwoord hebben.
            adres2 = _zelfde_bedrijf(adres, state)
            if not adres2:
                continue
            adres, st = adres2, state[adres2]
        if not st.get("beantwoord"):
            continue                       # geen gesprek, dus niets om bij te werken
        # Een beleefd bedankje aan iemand die net "wij gebruiken al Channable"
        # schreef, betekent niet dat we op hem wachten. Zonder deze regel zette
        # deze stap vijf afgesloten leads terug op "bal bij hen" en was de lijst
        # meteen weer onbetrouwbaar — precies wat hij moest oplossen.
        if st.get("concurrent") or st.get("afgewezen") or st.get("afgemeld"):
            st["daniel_antwoordde"] = datum      # wel vastleggen, niets omzetten
            continue
        # Alleen een NIEUWER antwoord telt. Borstelbeer (14-09-2026) kreeg antwoord
        # op twee adressen die bij dezelfde lead horen; met "is het anders" sprong
        # dit tijdstip elke ronde van het ene naar het andere en terug, en kwam er
        # elke tien minuten twee keer "bal ligt bij hen" in het logboek.
        if float(st.get("daniel_antwoordde") or 0) >= datum:
            continue                       # al verwerkt, of een ouder antwoord
        st["daniel_antwoordde"] = datum
        bijgewerkt += 1
        # Wat stuurde hij écht? Naast mijn voorstel leggen, zodat het verschil
        # zichtbaar wordt in plaats van te verdampen.
        try:
            with imaplib.IMAP4_SSL(host, 993) as im2:
                im2.login(gebruiker, wachtwoord)
                echt = _verzonden_tekst(im2, adres)
            if echt and _leer_van_verzonden(adres, echt):
                print(f"  ✎ je hebt mijn concept voor {adres} aangepast — vastgelegd")
        except Exception as e:  # noqa: BLE001
            print(f"  (leren mislukt voor {adres}: {e})")
        if per_adres.get(adres):
            boek.bal_bij_hen(per_adres[adres])
    if bijgewerkt:
        _save_state(state)
    return bijgewerkt


def _afsluiten_stille_leads(state: dict, boek: "Leadboek") -> int:
    """Wie alle mails heeft gehad en daarna STIL_NA_DAGEN niets liet horen, gaat
    naar de eindfase. Zonder dit blijft iedereen eeuwig op 'Benaderd' staan en
    zegt de lijst niets meer over wie er nog leeft."""
    per_adres = {l["email"].lower(): l for l in _leads()}
    gesloten = 0
    for adres, st in state.items():
        if st.get("afgesloten") or st.get("beantwoord") or st.get("afgemeld") \
                or st.get("bounce") or st.get("afgewezen"):
            continue
        if len(st.get("verstuurd", [])) < len(BEURTEN):
            continue
        stil = datetime.now() - datetime.fromisoformat(st["laatste"])
        if stil < timedelta(days=STIL_NA_DAGEN):
            continue
        st["afgesloten"] = datetime.now().isoformat(timespec="seconds")
        gesloten += 1
        if per_adres.get(adres):
            boek.doodgelopen(per_adres[adres])
    if gesloten:
        _save_state(state)
    return gesloten


def _eigen_mail_meenemen(state: dict, boek: "Leadboek") -> int:
    """Wat Daniel zelf verstuurt telt mee.

    Hij mailt leads ook buiten de machine om. Wist de machine dat niet, dan kon
    diezelfde persoon er later alsnog een koude mail achteraan krijgen — met een
    aanhef alsof ze elkaar nog nooit gesproken hadden. Daarom leest deze de map
    Verzonden en zet elk adres uit de leadlijst dat hij zelf heeft aangeschreven
    in de administratie, als 'met de hand'.

    Ook een 'Re:' telt mee, en dat is bewust. Dit stond er eerst niet in: de
    gedachte was dat een antwoord op een lopend gesprek al in de administratie
    stond. Klopt niet voor iemand die Daniel mailde VOORDAT de scraper hem als
    lead binnenhaalde — dan bestaat er nog geen state-regel om aan te herkennen,
    dus "in state" hieronder beschermt hem niet. Gemeten 19-09-2026: Daniel
    beantwoordde op 09-09 een binnengekomen mail van klantenservice@second-buy.nl
    over de demo ("Re: ..."), die uitwisseling stond nergens vastgelegd omdat het
    adres toen nog geen lead was, en op 18-09 pikte de 2dehands-scraper hetzelfde
    adres alsnog op als koude lead. Mail 1 ging gewoon de deur uit; Second-Buy
    kreeg zo een overbodige koude mail op een gesprek dat al liep. Voor een adres
    dat al WEL in de administratie staat verandert dit niets: dat wordt hieronder
    nog steeds overgeslagen via `ontvanger in state`."""
    host, gebruiker = os.environ.get("IMAP_HOST"), os.environ.get("MAIL_USER")
    wachtwoord = os.environ.get("MAIL_PASS")
    if not (host and gebruiker and wachtwoord):
        return 0
    per_adres = {l["email"].lower(): l for l in _leads()}
    nieuw = 0
    with imaplib.IMAP4_SSL(host, 993) as imap:
        imap.login(gebruiker, wachtwoord)
        imap.select('"Verzonden"')
        _, data = imap.search(None, f"(SINCE {_sinds(EERDER_CONTACT_DAGEN)})")
        for msg in _koppen_in_bulk(imap, (data[0] or b"").split()).values():
            ruw = parseaddr(msg.get("To", ""))[1].lower()
            if not ruw:
                continue
            # Niet alleen het exacte adres: Tino Smits van Neopta mailde ooit
            # vanaf een ander adres dan waar de lead op geregistreerd stond.
            # Dezelfde domeinfamilie is dan ook bewijs van eerder contact.
            ontvanger = ruw if ruw in per_adres else (_zelfde_bedrijf_uit(ruw, per_adres) or ruw)
            if ontvanger in state or ontvanger not in per_adres:
                continue
            # Een van onze eigen sjabloononderwerpen betekent dat de machine dit
            # verstuurde en de administratie kwijt is, niet dat Daniel het typte.
            # Ook dan geldt: niet nog eens mailen.
            try:
                wanneer = parsedate_to_datetime(msg.get("Date", ""))
                op = wanneer.replace(tzinfo=None).isoformat(timespec="seconds")
            except Exception:  # noqa: BLE001 — een rare datum mag dit niet stoppen
                op = datetime.now().isoformat(timespec="seconds")
            state[ontvanger] = {
                "verstuurd": [{"beurt": "met de hand", "op": op}],
                "bedrijf": per_adres[ontvanger].get("bedrijf"),
                "laatste": op,
                "met_de_hand": True,
            }
            nieuw += 1
            boek.met_de_hand(per_adres[ontvanger], op[:10])
    if nieuw:
        _save_state(state)
    return nieuw


def _al_gemaild_voor_het_lead_werd(state: dict, boek: "Leadboek") -> int:
    """De andere kant van _eigen_mail_meenemen: iemand die DANIEL het eerst
    mailde, nog voordat de scraper hem als lead binnenhaalde en nog voordat
    Daniel zelf had teruggeschreven.

    Second-Buy BV (19-09-2026) mailde Daniel op 09-09 over de demo. Hij
    antwoordde diezelfde dag, en dat ving _eigen_mail_meenemen inmiddels op.
    Maar had hij toevallig nog niet geantwoord op het moment dat de scraper het
    adres op 18-09 alsnog als lead binnenhaalde, dan was er nog steeds niets
    dat de koude mail1 had tegengehouden: _eigen_mail_meenemen kijkt alleen naar
    wat Daniel zelf verstuurde. Daarom hier ook de Postvak IN en Beantwoord
    doorzoeken op afzenders die al in de leadlijst staan maar nog geen regel in
    de administratie hebben. Elk zo'n adres is bewijs van eerder contact, punt,
    ongeacht of Daniel er al op reageerde."""
    host, gebruiker = os.environ.get("IMAP_HOST"), os.environ.get("MAIL_USER")
    wachtwoord = os.environ.get("MAIL_PASS")
    if not (host and gebruiker and wachtwoord):
        return 0
    per_adres = {l["email"].lower(): l for l in _leads()}
    nieuw = 0
    with imaplib.IMAP4_SSL(host, 993) as imap:
        imap.login(gebruiker, wachtwoord)
        for map_ in ("INBOX", MAP_BEANTWOORD):
            try:
                if imap.select(f'"{map_}"')[0] != "OK":
                    continue
                _, data = imap.search(None, f"(SINCE {_sinds(EERDER_CONTACT_DAGEN)})")
            except Exception:  # noqa: BLE001 — één onbereikbare map stopt de rest niet
                continue
            for msg in _koppen_in_bulk(imap, (data[0] or b"").split()).values():
                ruw = parseaddr(msg.get("From", ""))[1].lower()
                if not ruw or SYSTEEM_AFZENDER.search(ruw) or BOUNCE_AFZENDERS.search(ruw):
                    continue
                # Zelfde bedrijf, ander adres mag ook: zie _eigen_mail_meenemen.
                afzender = ruw if ruw in per_adres else (_zelfde_bedrijf_uit(ruw, per_adres) or ruw)
                if afzender in state or afzender not in per_adres:
                    continue
                try:
                    wanneer = parsedate_to_datetime(msg.get("Date", ""))
                    op = wanneer.replace(tzinfo=None).isoformat(timespec="seconds")
                except Exception:  # noqa: BLE001 — een rare datum mag dit niet stoppen
                    op = datetime.now().isoformat(timespec="seconds")
                state[afzender] = {
                    "verstuurd": [{"beurt": "met de hand (zij mailden eerst)", "op": op}],
                    "bedrijf": per_adres[afzender].get("bedrijf"),
                    "laatste": op,
                    "met_de_hand": True,
                }
                nieuw += 1
                boek.met_de_hand(per_adres[afzender], op[:10])
    if nieuw:
        _save_state(state)
    return nieuw


def _afsluitmails(state: dict, boek: "Leadboek") -> int:
    """Verstuurt de ingeplande afsluitmailtjes waarvan de tijd om is.

    Aparte stap, en niet direct bij het lezen van de inbox: dan zou het antwoord
    binnen seconden terugkomen en dat leest als een automaat. Hier gaat het langs
    zodra de wachttijd voorbij is — meestal een uurtje later."""
    if AFSLUIT_UIT:
        return 0
    nu = datetime.now()
    klaar = [(a, st) for a, st in state.items()
             if st.get("afsluit_na") and not st.get("afsluit_verstuurd")
             and not st.get("afgemeld")
             and datetime.fromisoformat(st["afsluit_na"]) <= nu]
    if not klaar:
        return 0

    host, gebruiker = os.environ.get("MAIL_HOST"), os.environ.get("MAIL_USER")
    wachtwoord = os.environ.get("MAIL_PASS")
    if not (host and gebruiker and wachtwoord):
        return 0

    per_adres = {l["email"].lower(): l for l in _leads()}
    verstuurd = 0
    with _postbode(gebruiker, host) as stuur:
        for adres, st in klaar:
            if is_klant(adres):
                st.pop("afsluit_gepland", None)
                continue
            lead = per_adres.get(adres) or {"email": adres, "je_jullie": "Je"}
            soort = st.get("afsluit_gepland")
            teksten = AFSLUIT_CONCURRENT if soort == "concurrent" else AFSLUIT_AFWIJZING
            je = "jullie" if str(lead.get("je_jullie", "")).lower().startswith("jul") else "je"
            body = random.choice(teksten).format(je=je)

            msg = EmailMessage()
            msg["From"] = f"{AFZENDER_NAAM} <{gebruiker}>"
            msg["To"] = adres
            # In dezelfde draad blijven: een los onderwerp zou een nieuw gesprek
            # beginnen terwijl dit juist een afsluiting is.
            msg["Subject"] = "Re: " + _onderwerp(lead, 0)
            msg.set_content(f"{body}\n\n{ONDERTEKENING}\n")
            try:
                stuur(msg)
            except Exception as e:  # noqa: BLE001 — één weigering stopt de rest niet
                print(f"  ! afsluitmail {adres}: {e}")
                continue
            st["afsluit_verstuurd"] = nu.isoformat(timespec="seconds")
            verstuurd += 1
            print(f"  ↩ afsluitmail ({soort}) naar {adres}", flush=True)
            if per_adres.get(adres):
                boek.afgesloten_bericht(per_adres[adres], soort)
            _save_state(state)
            time.sleep(random.uniform(*PAUZE))
    return verstuurd


# ── Warme leads die stil vallen ───────────────────────────────────────────
# Het duurste gat dat er was. Zodra iemand antwoordt stopt de opvolging — dat is
# juist, want je wilt niet dat een sjabloon door een lopend gesprek heen fietst.
# Maar daarmee viel ook de groep stil die het meest waard is: wie om de video
# vroeg, hem kreeg, en daarna niets meer liet horen. Die kreeg NIETS. Terwijl een
# koude lead er drie mails achteraan krijgt.
#
# Dus: is er na jouw antwoord een aantal dagen niets teruggekomen, dan staat er
# een opvolging klaar. Niet versturen — dat blijft jouw beslissing — maar wel
# geschreven, zodat het een tik is in plaats van een schrijfklus.
#
# Twee beurten en dan stoppen. Wie na twee zetjes niets zegt, zegt daarmee genoeg.
WARM_OPVOLG_DAGEN = (3, 7)
REGISTREREN = "https://omnivaleur.com/register"

# Zinnen waarmee wij een gesprek dichtdoen.
#
# WAAROM DIT ER IS (31-08-2026, Frank de Veer). Zijn laatste bericht van ons
# eindigde met "Mocht dat op enig moment anders liggen, dan hoor ik het wel".
# Negen dagen later legde de opvolging er een derde bericht bovenop, dat begon
# met "Ik laat het hierbij, ik ga je er niet langer mee lastigvallen". Twee keer
# afscheid nemen van dezelfde persoon is erger dan één keer te weinig.
#
# Bewust ONZE eigen zinnen en niet die van de klant: dit gaat over de vraag of
# wij de bal nog bij hem hebben liggen. Hebben we zelf gezegd dat hij zich niet
# hoeft te melden, dan is stilte geen uitblijvend antwoord maar het antwoord.
_AFSLUITZINNEN = re.compile(
    r"(laat ik het hierbij|ik laat het hierbij|niet langer mee lastigvallen|"
    r"val je verder niet lastig|laatste (bericht|mailtje|berichtje) van mij|"
    r"hoor ik het wel|dan hoor ik het vanzelf|weten (jullie|je) me te vinden|"
    r"succes met de (shop|verkoop|winkel)|ik wens (jullie|je) veel succes|"
    r"dan spreken we elkaar later|dan pak ik het (gewoon )?dan weer op)", re.I)


def _is_afsluiting(tekst: str) -> bool:
    """Hebben wij dit gesprek zelf al dichtgedaan?"""
    return bool(_AFSLUITZINNEN.search(_kern_tekst(tekst or "")))


# De pixel laadt van het VERZENDdomein, niet van het productdomein.
#
# Hij stond op omnivaleur.com. Dat is het domein waarmee Resend de wachtwoord- en
# factuurmails van de app verstuurt, en juist daarom mag koude mail daar niet aan
# vastzitten: een spamfilter dat 467 koude mails ziet die allemaal een plaatje van
# omnivaleur.com ophalen, koppelt dat domein aan die mails. Een lek in de scheiding
# die er expres is. Een LINK naar de site is iets anders: die wordt alleen geladen
# als iemand klikt, de pixel laadt bij elke opening vanzelf.
#
# omnivaleur.nl draait dezelfde route (gemeten: HTTP 200, image/gif), dus dit kost
# geen enkele voorziening en het meten blijft gewoon werken.
PIXEL_HOST = "https://omnivaleur.nl"


def _open_pixel_html(adres: str, kern: str, laag: str = "opvolg") -> str:
    """HTML-versie van de tekst met een onzichtbare pixel erin. Regeleindes
    worden letterlijk overgenomen zodat het er in een mailprogramma hetzelfde
    uitziet als de platte versie ernaast.

    De LAAG gaat mee in de link (mail2, mail3 of opvolg), want de vraag is niet
    "wordt er geopend" maar "welke tekst wordt geopend" — zonder dat onderscheid
    is er niets te vergelijken en valt er dus ook niets te verbeteren.

    Mail1 draagt bewust GEEN pixel: dat eerste bericht moet als gewone
    persoonlijke tekst binnenkomen, en HTML-met-pixel is precies wat een
    spamfilter als massamail herkent. Bij mail 2 en 3 is er al een bericht
    aangekomen en weegt meten zwaarder dan dat risico."""
    code = base64.urlsafe_b64encode(f"{adres.lower()}|{laag}".encode()).rstrip(b"=").decode()
    veilig = (kern.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                  .replace("\n", "<br>"))
    return (f'<html><body style="font-family:sans-serif;white-space:pre-wrap">{veilig}'
            f'<img src="{PIXEL_HOST}/t/o/{code}" width="1" height="1" '
            f'style="display:none" alt=""></body></html>')

WARM_OPVOLG = [
    """Hi,

Even een kort berichtje: heb je nog naar de video kunnen kijken?

Ik ben vooral benieuwd of het aansluit bij hoe jij het nu doet, en of er iets is
wat je mist. Vragen mag ook gewoon, daar word ik alleen maar beter van.

{ondertekening}""",
    """Hi,

Laatste berichtje van mij hierover, ik val je verder niet lastig.

Mocht je het gewoon willen proberen: je kunt zelf een account aanmaken op
{link} en de eerste 7 dagen zijn gratis. Geen opzegtermijn, dus als het je niets
oplevert stop je weer.

En loop je ergens tegenaan, stuur me dan een berichtje. Ik help je er persoonlijk
doorheen.

{ondertekening}""",
]


# ── Opvolging na de video ─────────────────────────────────────────────────
# Daniel stuurt zelf de video naar wie erom vraagt. Wie daarna stil bleef kreeg tot
# 06-09-2026 een klaargezet concept; sinds de AI eruit is gebeurde er niets meer,
# terwijl dat de warmste groep is die er is.
#
# Daniel, 14-09-2026: de machine verstuurt ze voortaan zelf, na 3 en na 7 dagen,
# met de teksten V1 en V2 uit de spreadsheet. Omdat dit in een gesprek gaat dat hij
# zelf voert, is de poort bewust smal:
#   * alleen leads uit de e-maillijst: partners en groothandels vallen erbuiten;
#   * alleen als JOUW laatste mail aan dit adres de videolink bevat;
#   * niets van hen of hun bedrijf erna, geen concept aan hen klaar, en jij stuurde
#     zelf niets nieuws (_waarom_geen_concept, dezelfde vier vragen als altijd);
#   * nooit naar een klant, een afmelding, een nee, een concurrent of een bounce,
#     en nooit als jij "Niet meer mailen" hebt aangevinkt;
#   * geen eerste opvolging op een video van meer dan tien dagen oud: "heb je nog
#     gekeken?" na drie weken is geen opvolging meer maar ruis;
#   * alleen overdag, en hooguit VIDEO_PER_BEURT per beurt.
VIDEO_LINK = re.compile(r"omnivaleur\.(?:com|nl)/mp(?:-video)?\b|youtube\.com/shorts/|youtu\.be/",
                        re.I)
VIDEO_OPVOLG_DAGEN = (3, 7)       # na de video, niet na elkaar
VIDEO_HOOGUIT_DAGEN = 10
VIDEO_PER_BEURT = 5
VIDEO_VENSTER = ("08:30", "20:30")


def _laatste_per_adres(imap, mappen: list[str], veld: str) -> dict[str, float]:
    """Per adres het tijdstip van het laatste bericht in deze mappen, uit de koppen."""
    uit: dict[str, float] = {}
    for map_ in mappen:
        if imap.select(f'"{map_}"', readonly=True)[0] != "OK":
            continue
        _, d = imap.search(None, f"(SINCE {_sinds(LAATST_DAGEN)})")
        for msg in _koppen_in_bulk(imap, (d[0] or b"").split()).values():
            adres = parseaddr(msg.get(veld, ""))[1].lower()
            try:
                ts = parsedate_to_datetime(msg.get("Date", "")).timestamp()
            except Exception:  # noqa: BLE001
                continue
            if adres and (adres not in uit or ts > uit[adres]):
                uit[adres] = ts
    return uit


def _video_opvolging(state: dict, boek: "Leadboek", gebruiker: str, host: str,
                     droog: bool = False) -> int:
    """Verstuurt de opvolgingen na Daniels video. Met droog=True wordt alleen
    getoond wie wat zou krijgen. Geeft het aantal (zou-)verstuurde terug."""
    nu = datetime.now()
    if not droog and not (VIDEO_VENSTER[0] <= nu.strftime("%H:%M") <= VIDEO_VENSTER[1]):
        return 0
    imap_host, wachtwoord = os.environ.get("IMAP_HOST"), os.environ.get("MAIL_PASS")
    if not (imap_host and gebruiker and wachtwoord):
        return 0
    m = _sheets_module()
    try:
        teksten = _teksten()
        gestopt = boek.gestopt()
    except (m.TekstenFout, m.SheetsFout) as e:
        print(f"  (video-opvolging overgeslagen, spreadsheet niet bruikbaar: {e})")
        return 0

    per_adres = {l["email"].lower(): l for l in _leads()}
    gedaan = 0
    bijgewerkt = False
    with imaplib.IMAP4_SSL(imap_host, 993) as imap:
        imap.login(gebruiker, wachtwoord)
        verstuurd = _laatste_per_adres(imap, ["Verzonden"], "To")
        ontvangen = _laatste_per_adres(imap, ["INBOX", MAP_BEANTWOORD, "Afval"], "From")

        for adres, st in list(state.items()):
            if gedaan >= VIDEO_PER_BEURT:
                break
            if adres not in per_adres or adres in gestopt:
                continue
            if st.get("afgemeld") or st.get("afgewezen") or st.get("concurrent") or st.get("bounce"):
                continue
            # Een vakantiemelding is geen gesprek (31-08-2026, Frank de Veer): wie
            # alleen een afwezigheidsassistent terugstuurde, heeft nooit meegelezen.
            if st.get("auto_antwoord") and not st.get("beantwoord"):
                continue
            beurt = int(st.get("video_opvolg", 0))
            if beurt >= len(VIDEO_OPVOLG_DAGEN):
                continue
            ons, hun = verstuurd.get(adres), ontvangen.get(adres)
            if ons is None or (hun is not None and hun > ons):
                continue

            # Meteen melden dat de video de deur uit is, niet pas bij opvolging 1.
            if beurt == 0 and st.get("video_gemeld") != ons and st.get("video_geen_link") != ons:
                draad_nu = _laatste_verzonden_bericht(imap, adres)
                if draad_nu and VIDEO_LINK.search(draad_nu.get("tekst") or ""):
                    boek.video_gestart(per_adres[adres], ons)
                    st["video_gemeld"] = ons
                    bijgewerkt = True
                elif draad_nu:
                    st["video_geen_link"] = ons
                    bijgewerkt = True

            dagen = (nu.timestamp() - ons) / 86400
            if dagen < VIDEO_OPVOLG_DAGEN[beurt]:
                continue
            if beurt == 0:
                if dagen > VIDEO_HOOGUIT_DAGEN or st.get("video_geen_link") == ons:
                    continue
            elif st.get("video_op") != ons:
                continue                    # jij schreef na de video zelf nog iets
            else:
                # Nooit twee opvolgingen vlak na elkaar. SDB (14-09-2026): na een
                # stille periode was de video al 9,6 dagen oud, dus stonden dag 3
                # en dag 7 allebei open en volgde opvolging 2 tien minuten na
                # opvolging 1. Tussen de twee horen dezelfde dagen als in het
                # rooster. Onbekend wanneer de vorige ging: dan niet blind sturen.
                try:
                    sinds = (nu - datetime.fromisoformat(st["video_opvolg_op"])).total_seconds() / 86400
                except (KeyError, TypeError, ValueError):
                    continue
                if sinds < VIDEO_OPVOLG_DAGEN[beurt] - VIDEO_OPVOLG_DAGEN[beurt - 1]:
                    continue
            if is_klant(adres):
                continue

            draad = _laatste_verzonden_bericht(imap, adres)
            if not draad:
                continue
            if not VIDEO_LINK.search(draad.get("tekst") or ""):
                st["video_geen_link"] = ons       # deze mail niet elke beurt opnieuw openen
                bijgewerkt = True
                continue
            if _is_afsluiting(draad["tekst"]):
                st["video_opvolg"] = len(VIDEO_OPVOLG_DAGEN)
                bijgewerkt = True
                continue
            waarom_niet = _waarom_geen_concept(adres, draad)
            if waarom_niet:
                print(f"  video-opvolging {beurt + 1} niet naar {adres}: {waarom_niet}")
                continue

            lead = per_adres[adres]
            rij = teksten[f"V{beurt + 1}"]
            kern = m.vul_in(rij[f"tekst_{_vorm(lead)}"] or rij["tekst_je"], _invulling(lead))
            tekst = _netjes(kern + "\n\n\x00" + teksten["HANDTEKENING"]["tekst_je"])
            plat = lambda v: re.sub(r"\s+", " ", str(v or "")).strip()
            onderwerp = plat(draad.get("Subject"))
            if not onderwerp.lower().startswith("re:"):
                onderwerp = "Re: " + onderwerp
            msg = EmailMessage()
            msg["From"] = f"{AFZENDER_NAAM} <{gebruiker}>"
            msg["To"] = adres
            msg["Subject"] = onderwerp
            msg["List-Unsubscribe"] = f"<mailto:{gebruiker}?subject=stop>"
            mid = plat(draad.get("Message-ID"))
            if mid:
                msg["In-Reply-To"] = mid
                msg["References"] = (plat(draad.get("References")) + " " + mid).strip()
            msg.set_content(tekst)
            msg.add_alternative(_open_pixel_html(adres, tekst, "opvolg"), subtype="html")

            if droog:
                print(f"\n  ZOU VERSTUREN: video-opvolging {beurt + 1} aan {adres} "
                      f"({dagen:.1f} dagen na je video)\n  Onderwerp: {onderwerp}\n\n{tekst}")
                gedaan += 1
                continue

            with _postbode(gebruiker, host) as stuur:
                stuur(msg)
            st["video_opvolg"] = beurt + 1
            st["video_opvolg_op"] = nu.isoformat(timespec="seconds")
            st["video_op"] = ons
            try:
                _save_state(state)        # meteen, zodat een afgebroken beurt niets dubbel doet
            except OpslagOnbereikbaar as e:
                _storingsalarm(f"{e}\n\nDe video-opvolging aan {adres} is wel verstuurd maar "
                               f"niet genoteerd; controleer die ene met de hand.")
                return gedaan + 1
            gedaan += 1
            bijgewerkt = False
            boek.video_opvolging(lead, beurt, ons)
            print(f"  → video-opvolging {beurt + 1} aan {adres}", flush=True)

    if bijgewerkt and not droog:
        _save_state(state)
    return gedaan


def video_opvolging_opdracht(args) -> None:
    """`leadgen_mail.py video-opvolging [--echt]`: zonder --echt alleen kijken."""
    global VIDEO_HOOGUIT_DAGEN
    if args.tot_dagen:      # eenmalig: ook oudere video's inhalen (Daniel, 05-10-2026)
        VIDEO_HOOGUIT_DAGEN = args.tot_dagen
    boek = Leadboek()
    n = _video_opvolging(_state(), boek, _need("MAIL_USER"), os.environ.get("MAIL_HOST", ""),
                         droog=not args.echt)
    boek.afsluiten()
    print(f"\n{n} video-opvolging(en) {'verstuurd' if args.echt else 'zouden nu uitgaan'}.")


def toon_teksten(args) -> None:
    """`leadgen_mail.py teksten [adres]`: controleert de tab Mailteksten en laat
    zien wat een lead precies zou krijgen."""
    m = _sheets_module()
    try:
        _teksten()
    except m.TekstenFout as e:
        sys.exit(f"De mailteksten zijn NIET bruikbaar, er gaat niets uit tot dit klopt:\n{e}")
    state, leads = _state(), _leads()
    if args.adres:
        leads = [l for l in leads if l["email"].lower() == args.adres.lower()]
        if not leads:
            sys.exit(f"{args.adres} staat niet in de leadlijst")
    else:
        leads = [next(l for l in leads if l.get("platform") != "2dehands"),
                 next(l for l in leads if l.get("platform") == "2dehands")]
    print("De mailteksten zijn in orde.\n")
    for lead in leads:
        st = state.get(lead["email"].lower())
        for n in range(3):
            onderwerp, tekst = _mailtekst(lead, n, st)
            print(f"{'=' * 70}\n[{_variant(lead['email'], st, lead)}] mail {n + 1} aan {lead['email']}\n"
                  f"Onderwerp: {onderwerp}\n\n{tekst}")


# ── Klaargezet antwoord op een warme reactie ──────────────────────────────
# Daniel schiet in de startblokken zodra er "interesse" binnenkomt en wordt daar
# onrustig van: hij denkt dat hij nú moet reageren. Dat hoeft niet — bij koude
# mail wint niemand een klant met vijf minuten sneller zijn. Wat wél helpt is dat
# het antwoord al klaarstaat, zodat reageren dertig seconden kost in plaats van
# een half uur nadenken. Daarom zet de machine een CONCEPT klaar in zijn eigen
# postbus, in zijn eigen toon, met de video erin. Hij leest het, past aan wat hij
# wil, en drukt op verzenden.
#
# Bewust een concept en geen verzonden mail: dit is zijn gesprek, niet dat van de
# machine. Een verkeerd geraden antwoord dat al de deur uit is, kun je niet meer
# terughalen.

def _eigen_tekst(body: str) -> str:
    """Alleen wat DEZE persoon zelf schreef, zonder het citaat eronder.

    Dit is geen nettigheid maar een noodzaak. BoekenSchaap antwoordde onder het
    citaat: "geen interesse, je denkt toch niet dat ik dagelijks 1400 boeken
    handmatig op MP zet?" — maar de eerste 400 tekens van haar mail waren ONZE
    eigen verkooptekst, netjes ingesprongen met ">". Daarop indelen leverde
    "warm" op en er ging een concept met de video naar iemand die net nee had
    gezegd. Wat er in een citaat staat is per definitie niet wat zij vindt.

    Ook bottom-posting moet werken: haar zin stond ONDER het citaat, dus je kunt
    niet simpelweg alles na de scheidingsregel weggooien."""
    regels = []
    for r in (body or "").splitlines():
        kaal = r.strip()
        # Outlook citeert niet met ">" maar zet een streep van lage streepjes
        # boven onze mail, en antwoordt altijd erboven. Budgetheld schreef "Dit
        # mag zeker!", maar ons eigen "stoppen jullie gewoon weer" eronder las
        # als afmelding.
        if re.match(r"^_{10,}$", kaal):
            break
        if kaal.startswith(">"):
            continue
        # De inleidende regel van een citaat ("X schreef op ...:", "Van: ...").
        if re.match(r"^\s*(Van|From|Verzonden|Sent|Aan|To|Onderwerp|Subject|Datum|Date)\s*:", r):
            continue
        if re.match(r"^\s*-{2,}\s*(Oorspronkelijk|Original)", r, re.I):
            continue
        if re.search(r"schreef (op .{0,30})?:$|wrote:$", kaal, re.I):
            continue
        regels.append(r)
    return "\n".join(regels).strip()


# Hier stond _wat_vraagt_hij(): dat zocht drie standaardvragen (video, prijs,
# platforms) op om er een sjabloonmail mee samen te stellen. Dat sjabloon is op
# 27-08-2026 verwijderd (zie _concept_tekst), en daarmee had deze functie geen
# gebruiker meer. Voor de volledigheid van het verhaal: hij las de hele mail
# inclusief het citaat van onze eigen koude mail eronder, en die noemt zélf de
# platformen en de prijs — dus "vroeg" iedereen die antwoordde automatisch naar
# allebei. Dat is precies hoe Rob van Borstelbeer een platformlijst en een
# maandbedrag kreeg op een vraag over productvarianten.


# ── Klant of lead? ────────────────────────────────────────────────────────
#
# Dit onderscheid ontbrak volledig, en dat liep helemaal fout af. Jaap van
# Zilverwebsite is al dagen KLANT. Hij vroeg op 20-08-2026 of het herplaatsen
# meteen kon beginnen bij zijn oudste advertenties, omdat er honderd op het punt
# staan te verdwijnen. De machine zag alleen een adres uit haar leadlijst, en
# stuurde "veel succes met de winkel" — een afscheidsmail aan een betalende
# klant met een dringende vraag.
#
# Wie een account heeft is geen prospect. Voor hem gaat het nooit meer over
# verkopen: hij krijgt hulp, of hij krijgt niets tot Daniel er zelf naar kijkt.
_klanten_kas: set | None = None
klantenlijst_kapot: str = ""      # gevulde tekst = de lijst kon niet gelezen worden


class KlantenlijstOnbekend(RuntimeError):
    """De klantenlijst kon niet worden opgehaald."""


def _klanten() -> set:
    """Alle e-mailadressen met een Omnivaleur-account.

    Gooit KlantenlijstOnbekend als de lijst niet te lezen is, en onthoudt in dat
    geval NIETS. Dat is het hele punt: hiervoor ving deze functie de fout op en
    gaf een lege verzameling terug, die ook nog eens werd onthouden. Gevolg:
    is_klant() zei dan voor iedereen "nee", élke betalende klant gold weer als
    prospect, en één hapering was genoeg om de hele run te vergiftigen. Dat is
    exact het pad waarlangs Jaap zijn afscheidsmail kreeg — en het gebeurde
    juist toen de server nog op de anon-sleutel draaide, waarmee auth/admin
    altijd faalt.
    """
    global _klanten_kas
    if _klanten_kas is not None:
        return _klanten_kas

    verbinding = _supabase()
    if not verbinding:
        raise KlantenlijstOnbekend("geen Supabase-verbinding geconfigureerd")

    url, sleutel = verbinding
    gevonden: set = set()
    try:
        import httpx
        for bladzijde in range(1, 12):
            r = httpx.get(f"{url}/auth/v1/admin/users",
                          params={"page": bladzijde, "per_page": 200},
                          headers={"apikey": sleutel, "Authorization": f"Bearer {sleutel}"},
                          timeout=25.0)
            r.raise_for_status()
            rij = r.json().get("users", [])
            for u in rij:
                if u.get("email"):
                    gevonden.add(u["email"].strip().lower())
            if len(rij) < 200:
                break
    except Exception as e:  # noqa: BLE001
        raise KlantenlijstOnbekend(str(e)) from e

    # Een lijst zonder één enkel adres is geen antwoord maar een symptoom: er is
    # altijd minstens één account. Dit vangt de anon-sleutel af, die netjes
    # HTTP 200 met een lege lijst teruggeeft in plaats van een foutmelding.
    if not gevonden:
        raise KlantenlijstOnbekend("de lijst kwam leeg terug — bijna zeker de "
                                   "verkeerde Supabase-sleutel (auth/admin vereist "
                                   "de service_role-sleutel)")

    _klanten_kas = gevonden
    return _klanten_kas


def is_klant(adres: str) -> bool:
    """Heeft dit adres een account? Bij twijfel: JA.

    Ja-bij-twijfel is hier de veilige kant op. Deze functie is een rem: wie klant
    is krijgt geen koude mail en geen afscheidsmail. Weten we het niet, dan is
    niemand mailen ongemakkelijk, maar een betalende klant "veel succes met de
    winkel" sturen is schade die je niet terugdraait.
    """
    global klantenlijst_kapot
    try:
        return (adres or "").strip().lower() in _klanten()
    except KlantenlijstOnbekend as e:
        if not klantenlijst_kapot:
            klantenlijst_kapot = str(e)
            print(f"\n  !! KLANTENLIJST NIET GELEZEN: {e}")
            print("     Zolang dit zo is gaat er GEEN koude mail uit — iedereen "
                  "wordt als klant behandeld.\n")
        return True


# ── Het slimme antwoord ───────────────────────────────────────────────────
#
# De sjablonen hieronder waren een keurige eerste stap en een structurele
# teleurstelling. Ze kunnen precies drie vragen herkennen (video, prijs,
# platforms) en beantwoorden alles wat daarbuiten valt met "Dank voor je
# reactie!" plus de video. Gemeten geval 19-08-2026: Egbert schreef een
# technische mail over een knop die hij niet kon vinden, over filteren met 5.000
# artikelen en over een afspraak zonder abonnementskosten — en kreeg als concept
# de standaard prijsmail. Dat concept was onbruikbaar, dus schreef Daniel hem
# alsnog zelf. Precies het werk dat deze machine hoorde over te nemen.
#
# Daarom schrijft een taalmodel het voorstel, met de hele draad erbij. Lukt dat
# niet (geen sleutel, geen krediet, storing), dan valt hij terug op de sjablonen:
# een middelmatig concept is nog altijd beter dan geen concept.
_SCHRIJF_REGELS = """Je schrijft een conceptantwoord dat Daniel de Koning zelf
verstuurt vanuit zijn eigen postbus. Het is een concept: hij leest het na.

Wie hij is: Daniel verkoopt zelf tweedehands (Revaleur, 700+ reviews) en bouwde
Omnivaleur, waarmee verkopers hun items in een keer op meerdere marktplaatsen
zetten in plaats van alles over te tikken.

Harde regels:
- Nederlands, gewone spreektaal, kort. Geen verkooppraat, geen superlatieven.
- Geen opmaak: geen sterretjes, geen kopjes, geen opsommingstekens.
- Schrijf elke alinea als EEN doorlopende regel. Breek zelf niets af halverwege
  een zin; het mailprogramma van de ontvanger doet dat. Hooguit vier alinea's, en
  precies een lege regel ertussen. Geen alinea's van een enkele zin achter elkaar.
- Beantwoord ELKE vraag die hij stelt, in zijn eigen volgorde. Sla er geen over.
- Verzin nooit een functie, prijs, datum of toezegging. Krijg je broncode mee als
  bewijsmateriaal, dan is dat je bron: staat het antwoord daarin, geef het dan
  ook echt. Staat het er niet in en is het een feitelijke vraag, gebruik dan de
  ene regel die daarvoor is afgesproken in plaats van "Daniel kijkt het na".
- Beloof geen kortingen, gratis maanden of afspraken over geld. Gaat het daarover,
  schrijf dan dat Daniel daar zelf op terugkomt.
- Begin niet met "Dank voor je reactie" als hij een concrete vraag stelt: begin bij
  zijn vraag.
- Zegt hij dat het voor hem niet nodig is, of dat hij het al anders doet: dring dan
  niet aan. Erken zijn punt in zijn eigen woorden, laat de deur open en houd het
  kort. Geen video, geen prijs en geen importverhaal als hij daar niet om vroeg.
- Eindig met exact het afsluitblok dat je meekrijgt, letterlijk overgenomen.
- Begin ALTIJD met een aanhefregel, gevolgd door een lege regel. Weet je zijn
  voornaam uit zijn ondertekening, gebruik die ("Hi Jaap,"); anders "Hi,".
  Geen onderwerpregel.
- Alleen de brieftekst teruggeven, niets eromheen.

Feiten die kloppen:
- Prijs: {prijs}. Eerste 7 dagen gratis, geen opzegtermijn.
- Kanalen: {platforms}. bol.com hoort daar NIET bij en staat ook niet gepland.
- Demovideo van een minuut: {video}
- Publiceren gaat via een Chrome-extensie in de eigen browser van de verkoper, in
  zijn eigen ingelogde account. Het zijn gewone, gratis Marktplaats-advertenties;
  Marktplaats Pro of Admarkt is niet nodig.
- Bestaand aanbod op Marktplaats kan geimporteerd worden, dus niets overtikken.
- Advertenties worden automatisch opnieuw geplaatst voordat ze verlopen, en wat
  ergens verkocht is wordt op de andere kanalen automatisch weggehaald.
- Etsy is nog niet klaar. Facebook Marketplace is beta en op eigen risico.
"""


# ── HOE EEN KLANTMAIL KLINKT ────────────────────────────────────────────────
#
# Daniel, 03-09-2026, met twee van zijn eigen verstuurde mails als voorbeeld:
# "zo kort en compact mogelijk, trek niet teveel het boetekleed aan, werk vanuit
#  het perspectief van de klant: zo compact en duidelijk mogelijk wat er gebeurd
#  is en hoe dit zijn probleem oplost. Dat is het belangrijkste. Niet teveel BS,
#  niet teveel slijmen, hou het menselijk vriendelijk en duidelijk."
#
# Het concept dat hij hiermee afkeurde was 250 woorden, opende met een compliment
# over hoe goed de klant het had opgeschreven, en legde per punt eerst uit wat er
# fout was gegaan voordat het zei wat de klant er nu aan heeft. Precies andersom
# dus. Deze regels staan apart zodat ze op elke klantmail gelden, of het nu een
# antwoord is of een bericht over een reparatie.
TOON_KORT_EN_MENSELIJK = """

TOON: KORT, MENSELIJK, VANUIT ZIJN KANT.
- Hooguit 120 woorden. Korter mag altijd. Elke zin die niets voor hem verandert,
  gaat eruit.
- Schrijf zoals je praat. Korte zinnen, gewone woorden, spreek hem aan met je.
  Lees het hardop terug: klinkt het als een collega die even iets uitlegt, dan is
  het goed. Klinkt het als een bedrijf dat een klant informeert, dan is het te
  lang en te stijf. Geen "wij hebben geconstateerd", geen "hierbij bevestig ik",
  geen "excuses voor het ongemak".
- Open met EEN menselijke zin: erken kort wat hij merkte, in zijn eigen woorden,
  en dat je hebt gekeken. Geen excuusalinea, geen complimenten over hoe goed hij
  het opschreef. Een keer erkennen is genoeg.
- Is er goed nieuws, zeg dat als eerste. Niemand hoeft door drie zinnen uitleg
  heen te lezen om te horen dat zijn probleem al weg is.
- Per punt: noem het onderwerp, dubbele punt, en dan in een of twee zinnen wat er
  NU anders is. Het gevolg dat hij merkt gaat voor, niet de oorzaak. Waar de
  oorzaak helpt om het te snappen, mag hij in een halve zin mee.
- Zeg concreet wat hij kan doen: waar hij klikt, wat hij intypt, wat hij ziet.
- Geen techniek, geen bestandsnamen, geen versienummers tenzij hij er zelf iets
  mee moet.
- Sluit af met een korte vraag of vervolgstap, niet met een samenvatting.
"""


_KLANT_REGELS = """

LET OP: DIT IS EEN BESTAANDE KLANT, GEEN PROSPECT.
- Hij betaalt al. Verkoop hem niets, stuur geen video, noem geen prijs en geen
  proefperiode, en wens hem geen succes met zijn winkel alsof het gesprek klaar is.
- Hij kent Omnivaleur beter dan een nieuwe gebruiker. Leg geen basisdingen uit.
- Behandel zijn bericht als een vraag van een klant aan zijn leverancier: neem hem
  serieus, geef per vraag antwoord, en zeg eerlijk wat je niet weet.
- JIJ BENT DANIEL. Schrijf in de ik-vorm en praat nooit over "Daniel" alsof dat
  iemand anders is; je ondertekent zelf met zijn naam.
- Vraagt hij HOE iets werkt, dan zoek je dat op in het bewijsmateriaal uit de code
  dat je meekrijgt, en geef je het concrete antwoord. "Ik kijk het na" is geen
  antwoord op een vraag waarvan het antwoord in de code staat; dat kostte hem op
  29-08-2026 een mail die niets oploste. Kun je het daar niet uit halen, geef dan
  de afgesproken ene regel terug in plaats van een mail.
- Gaat het over geld (een afschrijving, een factuur, een terugbetaling) of over
  wat er gebouwd gaat worden, dan beslist Daniel dat zelf. Zeg dan wél kort dat
  je er persoonlijk naar kijkt en erop terugkomt, en verzin geen toezegging.
- Nooit afsluiten alsof het contact eindigt. Het contact loopt door.
""" + TOON_KORT_EN_MENSELIJK


# Hoe vaak de slimme tekst vandaag is teruggevallen op het vaste sjabloon.
# Dat gebeurde eerder wekenlang onopgemerkt (ontbrekend anthropic-pakket,
# 26-08-2026) omdat het alleen in de Actions-log stond, die niemand leest.
# Deze teller komt in het avondbericht terecht, zodat het niet meer stil kan
# blijven liggen.
_LLM_TERUGVAL = {"aantal": 0}
# De laatste storingsreden, zodat het avondbericht kan zeggen WAAROM het misging
# in plaats van alleen dát het misging.
_LLM_REDEN: list[str] = []

# Alle mailteksten worden hiermee geschreven. Opus is duurder per woord dan
# Sonnet, maar het gaat om een handvol mails per dag en het verschil zit precies
# waar het hier op aankomt: exact antwoorden op wat er gevraagd is en niets
# verzinnen.
MODEL = "claude-opus-5"


def _claude(client, **kw):
    """AI STAAT UIT. Daniel, 06-09-2026.

    De mailmachine schrijft geen antwoorden of concepten meer, alleen de koude
    reeks mail 1/2/3 uit vaste sjablonen. Elke aanroep hierheen zou tokens kosten
    zonder dat er iets mee gebeurt — precies wat het API-tegoed leeg liet lopen.
    Daarom faalt hij hier bewust. Elke aanroeper vangt dit al op als "geen tekst"
    en valt terug op het sjabloon of doet niets.

    De oude doorgeef-logica staat in de git-historie; wil je AI terug, zet die
    hier terug én zet de aanroepen in tick() terug. Doe dat niet zonder Daniel.
    """
    raise RuntimeError(
        "AI-tekst staat uit — de mailmachine draait alleen nog de koude "
        "sjabloonreeks (mail 1/2/3)")


# ─────────────────────────────────────────────────────────────────────────────
# ANTWOORDEN OP DE CODE, NIET OP GEVOEL
#
# WAAROM (29-08-2026). Het model kreeg alleen de mail te lezen en schreef daarop
# een antwoord. Bij een verkooppraatje kan dat; bij een klant met een technische
# vraag levert het een zelfverzekerde bewering op die nergens op steunt. Dat is
# geen theorie: in de mail aan Jaap van 28-08 stond dat zijn advertentietekst
# "platgeslagen vanuit Shopify" was, terwijl hij helemaal geen Shopify-koppeling
# heeft en nooit heeft gehad.
#
# Deze aanpak komt van de losse support-mailagent, die verder is opgeheven: zoek
# op trefwoorden uit het bericht de bijbehorende broncode op, geef die mee als
# bewijsmateriaal, en verbied elke technische bewering die daar niet in staat.
#
# Nieuwe onderwerpen vragen om een regel hierbij, niet om het model zelf te laten
# raden waar het moet kijken.
# Wat klanten schrijven en wat hierboven staat, is niet dezelfde taal. Amanda
# schreef op 31-08-2026 "hij pakt de refresh button niet"; de lijst kent alleen
# "ververs". Nul trefwoorden, dus nul regels code, dus een concept dat zei "dat
# zoek ik uit" terwijl het over de knop ging waar de helft van deze lijst over
# gaat. Engelse en spreektaalwoorden worden daarom eerst vertaald naar het woord
# dat de lijst wél kent. Dit is geen luxe: één gemist woord is het verschil
# tussen een antwoord en drie dagen stilte.
GRONDSLAG_SYNONIEMEN: dict[str, str] = {
    "refresh": "verversen",
    "refreshen": "verversen",
    "renew": "vernieuw",
    "relist": "herplaats",
    "publish": "publiceer",
    "posten": "publiceer",
    "sold": "verkocht",
    "price": "prijs",
    "photo": "foto",
    "picture": "foto",
    "image": "foto",
    "login": "inloggen",
    "log in": "inloggen",
    "inlog": "inloggen",
    "password": "wachtwoord",
    "subscription": "abonnement",
    "invoice": "factuur",
    "billing": "factuur",
    "payment": "betaal",
    "cancel": "opzegg",
    "category": "categorie",
    "size": "maat",
    "queue": "wachtrij",
    "job": "opdracht",
    "tab": "tabblad",
    "delete": "verwijder",
    "remove": "verwijder",
    "slow": "traag",
    "extension": "extensie",
    "plugin": "extensie",
    "add-on": "extensie",
    "listing": "advertentie",
    "sync": "verversen",
    "update": "verversen",
}


def verrijk(tekst: str) -> str:
    """De mail plus de Nederlandse woorden voor wat hij in het Engels schreef.

    Alleen aanvullen, nooit vervangen: de oorspronkelijke tekst blijft heel, er
    komt hooguit een regel extra woorden onder. Zo kan een vertaling nooit iets
    wegpoetsen wat er wel stond.
    """
    laag = (tekst or "").lower()
    extra = sorted({nl for en, nl in GRONDSLAG_SYNONIEMEN.items() if en in laag})
    return f"{laag}\n{' '.join(extra)}" if extra else laag


GRONDSLAG_BESTANDEN: dict[str, list[str]] = {
    "kenmerk": ["extension/content/marktplaats.js"],
    "attribut": ["extension/content/marktplaats.js"],
    "herplaats": ["backend/services/relist.py"],
    "relist": ["backend/services/relist.py"],
    "verlopen": ["backend/services/relist.py"],
    "crosslist": ["backend/services/crosslist.py"],
    "publiceer": ["backend/services/crosslist.py"],
    "plaatsen": ["backend/services/crosslist.py"],
    "admarkt": ["backend/api/imports.py"],
    "scan": ["backend/api/imports.py"],
    "import": ["backend/api/imports.py"],
    "prijs": ["backend/services/billing.py"],
    "proef": ["backend/services/billing.py"],
    "trial": ["backend/services/billing.py"],
    "factuur": ["backend/api/billing.py"],
    "betaal": ["backend/api/billing.py"],
    "inloggen": ["backend/api/auth.py"],
    "wachtwoord": ["backend/api/auth.py"],
    "vinted": ["extension/content/vinted.js"],
    "ebay": ["backend/platforms/ebay.py"],
    "shopify": ["backend/platforms/shopify.py"],
    "verkocht": ["backend/services/crosslist.py"],
    "foto": ["backend/services/crosslist.py"],
    "extensie": ["extension/background.js"],
    # Toegevoegd 29-08-2026 naar aanleiding van de mail van Jaap
    # (info@zilverwebsite.nl): "moet de computer aan blijven staan bij het
    # verversen?" Dat is gewoon na te zoeken — publiceren, verversen en scannen
    # lopen allemaal via de wachtrij die de extensie in Chrome leegpoetst — maar
    # geen van deze woorden stond in deze lijst. Er ging dus geen enkele regel
    # code mee, en het concept zei "ik kijk het na". Precies wat niet meer mag.
    "verversen": ["backend/services/relist.py", "backend/api/jobs.py"],
    "ververs": ["backend/services/relist.py", "backend/api/jobs.py"],
    "vernieuw": ["backend/services/relist.py"],
    "opnieuw plaatsen": ["backend/services/relist.py"],
    "computer": ["backend/api/jobs.py", "extension/background.js"],
    "aan blijven": ["backend/api/jobs.py", "extension/background.js"],
    "aan laten staan": ["backend/api/jobs.py", "extension/background.js"],
    "aanstaan": ["backend/api/jobs.py", "extension/background.js"],
    "laptop": ["backend/api/jobs.py", "extension/background.js"],
    "browser": ["extension/background.js", "backend/api/jobs.py"],
    "chrome": ["extension/background.js", "backend/api/jobs.py"],
    "wachtrij": ["backend/api/jobs.py"],
    "opdracht": ["backend/api/jobs.py"],
    "tabblad": ["extension/background.js"],
    "verwijder": ["extension/content/marktplaats.js", "backend/services/relist.py"],
    "weghalen": ["extension/content/marktplaats.js", "backend/services/relist.py"],
    "traag": ["backend/api/imports.py"],
    "langzaam": ["backend/api/imports.py"],
    "duurt": ["backend/api/imports.py"],
    "afgeschreven": ["backend/api/billing.py"],
    "incasso": ["backend/api/billing.py"],
    "abonnement": ["backend/api/billing.py"],
    "opzegg": ["backend/api/billing.py"],
    "categorie": ["extension/background.js"],
    "maat": ["extension/content/marktplaats.js"],
    "materiaal": ["extension/content/marktplaats.js"],
    # Toegevoegd 31-08-2026 na de vraag van vintagegamestore@hotmail.com: "zit
    # de chatfunctie erbij?". Nul trefwoorden, dus het concept schreef dat het
    # dat ging uitzoeken — terwijl het antwoord er gewoon staat, tot en met een
    # scherm "Messages & offers" in de app. Chatten doe je op het kanaal zelf,
    # maar er IS één overzicht van waar iets op je wacht.
    "chat": ["backend/api/notifications.py"],
    "berichten": ["backend/api/notifications.py"],
    "message": ["backend/api/notifications.py"],
    "inbox": ["backend/api/notifications.py"],
    "kopers": ["backend/api/notifications.py"],
    "bieding": ["backend/api/notifications.py"],
    "bod op": ["backend/api/notifications.py"],
}
GRONDSLAG_BESTANDEN_MAX = 3
GRONDSLAG_REGELS_MAX = 90
# Hoeveel regels er rond een treffer meegaan, en hoeveel treffers per bestand.
GRONDSLAG_VENSTER = 12
GRONDSLAG_TREFFERS_MAX = 3


def _grondslag(body: str) -> str:
    """De broncode bij dit onderwerp, als bewijsmateriaal voor het model.

    HIER STOND EERST ALLEEN "de eerste 60 regels van het bestand", en dat is
    bijna nooit het antwoord: de eerste zestig regels van een bestand zijn de
    invoerregels en de inleiding. Op de vraag van Jaap of zijn computer aan moet
    blijven staan leverde dat nul bruikbare regels op, ook al staat het antwoord
    er letterlijk in (de extensie haalt elke vijftien seconden werk op, dus zonder
    draaiende Chrome gebeurt er niets).

    Nu gaat de kop van het bestand mee — daar staat waaróm het bestaat — plus de
    stukken rond de woorden waar hij zelf over schrijft. Dat is het verschil
    tussen "ik kijk het na" en een antwoord.
    """
    laag = verrijk(body)
    treffers = [w for w in GRONDSLAG_BESTANDEN if w in laag]
    if not treffers:
        return ""
    # Het bestand dat door de meeste van zijn woorden wordt aangewezen, gaat voor.
    telling: dict[str, int] = {}
    for woord in treffers:
        for rel in GRONDSLAG_BESTANDEN[woord]:
            telling[rel] = telling.get(rel, 0) + 1
    paden = sorted(telling, key=lambda r: -telling[r])[:GRONDSLAG_BESTANDEN_MAX]

    stukken = []
    for rel in paden:
        pad = REPO / rel
        if not pad.is_file():
            continue
        try:
            regels = pad.read_text(errors="replace").splitlines()
        except Exception:  # noqa: BLE001
            continue
        kop = min(25, len(regels))
        houden: set[int] = set(range(kop))                   # de kop van het bestand
        gevonden = 0
        for i in range(kop, len(regels)):
            if gevonden >= GRONDSLAG_TREFFERS_MAX:
                break
            regel = regels[i]
            klein = regel.lower()
            # Een invoerregel is nooit het antwoord op de vraag van een klant, en
            # bij een mail over "import" zou de halve bovenkant van elk
            # Python-bestand als bewijsmateriaal meegaan.
            if klein.lstrip().startswith(("import ", "from ")):
                continue
            if any(w in klein for w in treffers):
                houden.update(range(max(0, i - GRONDSLAG_VENSTER),
                                    min(len(regels), i + GRONDSLAG_VENSTER + 1)))
                gevonden += 1
        gekozen = sorted(houden)[:GRONDSLAG_REGELS_MAX]
        if not gekozen:
            continue
        # Weggelaten stukken markeren, anders lijken twee losse fragmenten één
        # doorlopend stuk code en kan het model er iets uit afleiden wat er niet staat.
        tekst, vorige = [], None
        for i in gekozen:
            if vorige is not None and i != vorige + 1:
                tekst.append("        ...")
            tekst.append(regels[i])
            vorige = i
        stukken.append(f"=== {rel} ===\n" + "\n".join(tekst))
    return "\n\n".join(stukken)


GEEN_ANTWOORD = "GEEN ANTWOORD:"

GRONDSLAG_REGEL = """

BEWIJSMATERIAAL UIT DE CODE. Hieronder staat de echte broncode bij dit
onderwerp. Doe GEEN technische bewering (dit werkt wel/niet, dit komt door X,
dit ondersteunen we wel/niet) die daar niet in terug te vinden is.

Staat het antwoord er WEL in, geef het dan ook concreet: zeg wat er gebeurt en
wanneer, niet dat je het gaat nakijken. Hij heeft een feitelijke vraag gesteld
en het antwoord ligt hier voor je.

Staat het antwoord er NIET in, schrijf dan GEEN mail. Geef in plaats daarvan
precies één regel terug, en verder niets:

    {marker} <de vraag die Daniel moet beantwoorden, in één zin>

Dus niet "ik kijk het even na en kom erop terug". Dat is drie dagen stilte voor
de klant en drie dagen niks voor Daniel. Deze ene regel legt de vraag bij hem
neer op het moment dat hij ontstaat.

""".format(marker=GEEN_ANTWOORD)


# HET VANGNET MAG NIET AFHANGEN VAN DE VANGST (31-08-2026).
#
# De regel hierboven — kun je het niet uit de code halen, geef dan de vraag door
# aan Daniel — ging alleen mee als er broncode gevonden wás. Precies andersom
# dus: juist bij een onderwerp waar niets over te vinden is, verdween ook de
# opdracht om te escaleren, en schreef het model vrijuit wat het dacht.
#
# Twee keer gemeten op 31-08-2026. Een klant vroeg of er een chatfunctie in zit:
# nul trefwoorden, dus het concept zei "daar heb ik nu geen goed antwoord op, dat
# zoek ik uit" — en er kwam geen vraag bij Daniel en geen melding bij de
# developer terecht. Amanda meldde dat de refreshknop niets doet: idem.
#
# Zonder code is er dus GEEN vrijbrief maar juist een verbod, plus dezelfde
# uitweg. Wel met een grens: dit gaat over feitelijke vragen en storingen. Een
# koude lead die schrijft "ik heb al een API, bedankt" stelt geen technische
# vraag en moet gewoon een normaal antwoord krijgen.
GEEN_GRONDSLAG_REGEL = """

ER IS GEEN BRONCODE BIJ DIT ONDERWERP GEVONDEN.

Dat betekent niet dat je vrij bent — het betekent dat je nergens op kunt
steunen. Doe dus GEEN enkele technische bewering: niet dat iets wel of niet
kan, niet waardoor het komt, niet dat het opgelost is of eraan komt.

Stelt hij een feitelijke vraag over hoe het product werkt, of meldt hij dat iets
niet werkt? Schrijf dan GEEN mail. Geef precies één regel terug, en verder
niets:

    {marker} <de vraag die Daniel moet beantwoorden, in één zin>

Schrijf vooral niet "ik zoek het uit en kom erop terug". Dat is stilte voor de
klant en niets voor Daniel; deze ene regel legt de vraag bij hem neer.

Gaat zijn bericht niet over techniek — een reactie op het aanbod, een bedankje,
een afspraak, een afmelding — schrijf dan gewoon je antwoord.

""".format(marker=GEEN_ANTWOORD)


_ZONDER_BEWERING_REGELS = """

TWEEDE RONDE — SCHRIJF NU WÉL, MAAR ZONDER ÉÉN TECHNISCHE BEWERING.

Je hebt zojuist vastgesteld dat het antwoord op deze vraag niet in de code
staat. Die vraag ligt inmiddels bij Daniel:

    {vraag}

Dit is een BETALENDE KLANT. Hem twee dagen niets sturen is erger dan een kort,
eerlijk bericht. Schrijf dus wel een mail, met deze harde grenzen:

1. GEEN enkele uitspraak over wat werkt, niet werkt, opgelost is, komt, of
   waardoor iets gebeurde. Geen oorzaak, geen oplossing, geen belofte over een
   datum. Ook niet voorzichtig geformuleerd.
2. Erken concreet wat hij schreef — in zijn eigen woorden, niet in algemene
   ("vervelend dat het niet lekker loopt").
3. Zeg in één zin wat er openstaat en dat Daniel daar zelf op terugkomt.
4. Vroeg hij om bellen of een afspraak? Ga daar dan op in en stel voor dat
   Daniel een moment voorstelt. Vroeg hij daar niet om, bied het dan niet aan.
5. Kort. Vijf tot acht zinnen, inclusief aanhef en afsluiting.

"""


def _geen_antwoord(tekst: str) -> str | None:
    """De vraag die het model niet kon beantwoorden, of None."""
    for regel in (tekst or "").splitlines():
        schoon = regel.strip().lstrip("*# ").strip()
        if schoon.upper().startswith(GEEN_ANTWOORD):
            return schoon[len(GEEN_ANTWOORD):].strip() or "(geen vraag meegegeven)"
    return None


def _slim_concept(lead: dict, body: str, draad: str, afsluiting: str,
                  klant: bool = False) -> str | None:
    """Laat een taalmodel het antwoord schrijven. None = niet gelukt."""
    sleutel = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not sleutel:
        return None
    try:
        import anthropic
    except ImportError:
        return None
    eigen = _eigen_tekst(body).strip()
    if not eigen:
        return None
    # De broncode bij dit onderwerp erbij, zodat het model niets kan beweren wat
    # er niet staat. Zie GRONDSLAG_BESTANDEN hierboven.
    bewijs = _grondslag(eigen)
    # En wat de developer over precies deze storing heeft vastgelegd: bekend,
    # met voorrang, of gerepareerd met de uitleg erbij. Dat stuurt het concept —
    # anders schrijft de klantenservice "ik kijk ernaar" terwijl het gisteren is
    # opgelost, of belooft hij iets wat niemand aan het bouwen is.
    try:
        import mail_analyse
        stand = mail_analyse.stand_van_de_storingen(eigen)
    except Exception:  # noqa: BLE001 — zonder deze kennis nog steeds een antwoord
        stand = ""
    ads = lead.get("ads")
    over_hem = "\n".join(filter(None, [
        f"Bedrijf: {_bedrijfsnaam(lead)}" if _bedrijfsnaam(lead) else "",
        f"Aantal advertenties op Marktplaats: {ads}" if isinstance(ads, int) else "",
        f"Aanspreekvorm: {'jullie' if str(lead.get('je_jullie','')).lower().startswith('jul') else 'je'}",
    ]))
    prompt = (
        f"Dit schreef hij zojuist:\n\n{eigen[:4000]}\n\n"
        + (f"Eerder in deze draad, van Daniel:\n\n{draad[:4000]}\n\n" if draad else "")
        + (f"Wat we van hem weten:\n{over_hem}\n\n" if over_hem else "")
        + (GRONDSLAG_REGEL + bewijs + "\n\n" if bewijs
           else GEEN_GRONDSLAG_REGEL + "\n\n")
        + (stand + "\n\n" if stand else "")
        + f"Sluit af met exact dit blok:\n{afsluiting}\n\nSchrijf het antwoord."
    )
    try:
        client = anthropic.Anthropic(api_key=sleutel)
        antwoord = _claude(
            client,
            model=MODEL,
            # Ruim genoeg. Op 900 raakte het budget bij een langere mail op vóór er
            # ook maar één zin antwoord stond, en viel hij terug op het sjabloon —
            # precies de standaardmail die Frank de Veer als antwoord kreeg op een
            # bericht waarin hij zei het niet nodig te hebben.
            #
            # 2000 was om dezelfde reden nog te krap: dit model denkt eerst na, en
            # dat nadenken telt mee in max_tokens. Op 27-08-2026 kwam de analyse
            # terug met stop=max_tokens en alleen een denk-blok — nul woorden
            # tekst. De grens moet ruimte laten voor denken én schrijven.
            max_tokens=16000,
            # Een kort mailtje schrijven vraagt geen diepe analyse; lage inspanning
            # scheelt kosten en houdt het denken kort.
            output_config={"effort": "low"},
            system=(_SCHRIJF_REGELS.format(prijs=PRIJS, platforms=PLATFORMS, video=VIDEO)
                + (_KLANT_REGELS if klant else "")),
            messages=[{"role": "user", "content": prompt}],
        )
        tekst = "".join(b.text for b in antwoord.content if getattr(b, "type", "") == "text").strip()
    except Exception as e:  # noqa: BLE001 — geen concept is vervelend, geen ramp
        print(f"  !! slim concept MISLUKT ({type(e).__name__}: {e}) — "
              f"er komt geen concept voor {lead.get('email', '?')}")
        _LLM_TERUGVAL["aantal"] += 1
        _LLM_REDEN.append(f"{type(e).__name__}: {str(e)[:120]}")
        return None
    # Kon hij het niet uit de code halen, dan gaat de vraag naar Daniel in plaats
    # van een mail met "ik kijk het na" naar de klant. Zie GRONDSLAG_REGEL.
    vraag = _geen_antwoord(tekst)
    if vraag:
        print(f"  ↳ geen concept voor {lead.get('email','?')}: vraag naar Daniel — {vraag}")
        try:
            import mail_analyse
            mail_analyse.vraag_voor_daniel(lead.get("email", ""), vraag, eigen[:200])
        except Exception as e:  # noqa: BLE001 — de vraag mag niet zoekraken in stilte
            print(f"  !! vraag voor Daniel NIET vastgelegd ({type(e).__name__}: {e})")
        # EEN KLANT KRIJGT ALTIJD EEN CONCEPT (30-08-2026, Egbert Brouwer).
        #
        # Tot hier ging de vraag naar Daniel en bleef het postvak leeg. Voor een
        # koude lead is dat de goede keuze: liever niets dan een verkeerd
        # antwoord. Voor een BETALENDE klant is het de verkeerde. Egbert schreef
        # op 28-08 dat hij er niet uitkwam en of we konden bellen; die vraag is
        # nergens in de code te vinden, dus schreef de klantenservice niets — en
        # twee dagen later stond er nog steeds geen letter klaar terwijl hij als
        # vertrekrisico op de lijst stond.
        #
        # Wat hier nu gebeurt is niet "toch maar iets verzinnen": het is een
        # tweede ronde met één harde regel erbij — geen enkele technische
        # bewering. Erkennen, zeggen wat er openstaat, en de vraag bij Daniel
        # leggen. Dat kan niet fout zijn zoals een gegokt antwoord fout kan zijn,
        # en het is oneindig veel beter dan stilte.
        if not klant:
            return None
        try:
            menselijk = _claude(
                client, model=MODEL, max_tokens=16000,
                output_config={"effort": "low"},
                system=(_SCHRIJF_REGELS.format(prijs=PRIJS, platforms=PLATFORMS, video=VIDEO)
                        + _KLANT_REGELS + _ZONDER_BEWERING_REGELS.format(vraag=vraag)),
                messages=[{"role": "user", "content": prompt}],
            )
            tekst = "".join(b.text for b in menselijk.content
                            if getattr(b, "type", "") == "text").strip()
        except Exception as e:  # noqa: BLE001
            print(f"  !! menselijk concept MISLUKT ({type(e).__name__}: {e})")
            return None
        if _geen_antwoord(tekst) or len(tekst.split()) < 15:
            print(f"  !! menselijk concept onbruikbaar voor {lead.get('email','?')}")
            return None
        print(f"  ↳ concept zonder technische bewering voor {lead.get('email','?')}")
        tekst = re.sub(r"\*\*(.+?)\*\*", r"\1", tekst)
        return re.sub(r"^\s*[-•]\s+", "", tekst, flags=re.M).strip()
    # Een leeg of belachelijk kort antwoord is geen antwoord.
    if len(tekst.split()) < 15:
        print(f"  !! slim concept te kort: {len(tekst.split())} woorden, "
              f"stop={getattr(antwoord, 'stop_reason', '?')}")
        _LLM_TERUGVAL["aantal"] += 1
        _LLM_REDEN.append(f"te kort ({len(tekst.split())} woorden)")
        return None
    # Opmaak die er niet hoort te staan alsnog weghalen: het model houdt zich
    # meestal aan de regel, en "meestal" is hier niet genoeg.
    tekst = re.sub(r"\*\*(.+?)\*\*", r"\1", tekst)
    tekst = re.sub(r"^\s*[-•]\s+", "", tekst, flags=re.M)
    return tekst.strip()


# ── Opvolging op Daniels eigen, stilgevallen bericht ──────────────────────
# WARM_OPVOLG hierboven is een vast sjabloon en verwijst nergens naar wat er
# al gezegd is — precies wat niet de bedoeling is bij iemand die Daniel zelf
# al gemaild heeft. Dit schrijft in plaats daarvan een opvolging die aansluit
# op Daniels eigen laatste bericht (zie _laatste_verzonden_bericht), en dat
# bericht wordt bovendien in dezelfde draad gezet (zie _warme_opvolging) zodat
# het ook voor de ontvanger een vervolg is, geen nieuwe mail uit het niets.
_SCHRIJF_REGELS_STIL = """Je schrijft een KORTE opvolgmail namens Daniel de Koning, oprichter
van Omnivaleur, aan iemand die hij al eerder zelf heeft gemaild (geen sjabloonmail
maar een persoonlijk bericht) en die daar niets meer op heeft laten horen.

STIJL: informeel, persoonlijk Nederlands. "Hi," / "Groetjes, Daniel". Kort — een
paar zinnen, geen nieuwe intro en geen herhaling van wat er al is uitgelegd.

HARDE REGELS:
1. Hieronder staat Daniels EIGEN laatste bericht aan deze persoon. Sluit daar
   inhoudelijk op aan — refereer aan wat hij toen aanbood, vroeg of beloofde
   (bijvoorbeeld het filmpje, of een vraag die hij beantwoordde), in plaats van
   een nieuw gesprek te beginnen.
2. Vraag luchtig of het is aangekomen of er nog vragen zijn. Geen druk, geen
   "laatste kans"-toon, geen overdreven excuus voor het opnieuw schrijven.
3. Noem de prijs of de proefperiode alleen als die in het eerdere bericht ook
   al genoemd werden.
4. Nooit "Omnivaleur" als werkwoord; het werkwoord is "crosslisten".
5. Schrijf ALLEEN de e-mailtekst, geen uitleg eromheen, geen onderwerpregel.
"""


def _stilte_concept(draad: str, laatste_zet: bool) -> str | None:
    """LLM-opvolging op Daniels eigen stilgevallen bericht. None = niet gelukt
    (geen sleutel, geen draadtekst, of een te kort antwoord) — dan valt de
    aanroeper terug op het vaste WARM_OPVOLG-sjabloon."""
    sleutel = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not (sleutel and draad.strip()):
        return None
    try:
        import anthropic
    except ImportError:
        return None
    prompt = (
        f"Daniels eigen laatste bericht aan deze persoon, dat onbeantwoord bleef:\n\n"
        f"{draad[:4000]}\n\n"
        + ("Dit is de LAATSTE opvolging — zeg dat je hem niet langer lastigvalt "
           f"en dat hij zelf een account kan aanmaken op {REGISTREREN} als hij "
           "het wil proberen (eerste 7 dagen gratis).\n\n" if laatste_zet else "")
        + f"Sluit af met exact dit blok:\n{_ondertekening()}\n\nSchrijf de opvolgmail."
    )
    try:
        client = anthropic.Anthropic(api_key=sleutel)
        antwoord = _claude(
            client,
            model=MODEL,
            # Zie _slim_concept: het nadenken van het model telt mee in
            # max_tokens, dus 800 kon opraken vóór er tekst stond.
            max_tokens=16000,
            output_config={"effort": "low"},
            system=_SCHRIJF_REGELS_STIL,
            messages=[{"role": "user", "content": prompt}],
        )
        tekst = "".join(b.text for b in antwoord.content
                        if getattr(b, "type", "") == "text").strip()
    except Exception as e:  # noqa: BLE001 — geen concept is vervelend, geen ramp
        print(f"  !! stilte-opvolging MISLUKT ({type(e).__name__}: {e})")
        _LLM_TERUGVAL["aantal"] += 1
        _LLM_REDEN.append(f"{type(e).__name__}: {str(e)[:120]}")
        return None
    if len(tekst.split()) < 10:
        _LLM_TERUGVAL["aantal"] += 1
        return None
    tekst = re.sub(r"\*\*(.+?)\*\*", r"\1", tekst)
    tekst = re.sub(r"^\s*[-•]\s+", "", tekst, flags=re.M)
    return tekst.strip()


# ── Wekelijkse analyse: wat werkt er, en wat moet er anders ───────────────
# Cijfers vertellen wélke mail slecht loopt, niet waaróm. De reacties vertellen
# het waarom, maar niemand leest er tweehonderd. Dit zet die twee naast elkaar
# en laat er één keer per week iets bruikbaars uit komen.
#
# Draait NIET bij elke beurt: dat zou 25 keer per dag hetzelfde advies
# herschrijven op nauwelijks veranderde cijfers. Wel eerder dan de week om is
# als er een duidelijk patroon ontstaat — zie _advies_nodig.
_ADVIES_REGELS = """Je analyseert de koude-mailcampagne van Omnivaleur, een
crosslist-tool voor tweedehandsverkopers. Je schrijft voor Daniel: geen
programmeur, geen marketeer. Hij wil weten wat hij moet veranderen, niet hoe
het werkt.

REGELS
- Nederlands, gewone taal, geen marketingjargon, geen Engelse termen.
- Wees concreet: "mail 2 wordt wel geopend maar niemand reageert — de vraag
  onderaan is te vrijblijvend" is bruikbaar, "optimaliseer je call-to-action"
  niet.
- Baseer ALLES op de cijfers en citaten die je krijgt. Verzin nooit een cijfer.
- Zeg het eerlijk als er te weinig gegevens zijn voor een conclusie. Bij minder
  dan 10 reacties op een laag is elk patroon toeval; benoem dat dan zo.
- Noem bij een patroon hoe vaak je het zag.

GEEF TERUG (exact deze drie kopjes, geen opsomtekens met sterretjes):

PATRONEN
Alleen regels in de vorm:  aantal | korte naam | uitleg in één zin
De korte naam is maximaal 4 woorden. Het aantal is een getal, geen tekst. Geen
inleiding, geen slotzin, niets anders onder dit kopje — deze regels worden als
grafiek getekend, dus elke afwijkende regel valt eruit. Meest voorkomend eerst,
maximaal zes regels.
Voorbeeld:
10 | Gebruikt al een tool | Noemt Channable of een eigen script om te crosslisten.

WAT WERKT
Twee tot vier zinnen. Welke van de drie mails doet het goed en waaraan zie je dat.

AANBEVELINGEN
Maximaal drie genummerde regels, belangrijkste eerst. Elk één zin met de reden
erbij. Kort houden — dit moet in één blik te lezen zijn."""


def _mail_cijfers(state: dict) -> dict:
    """Per laag: verstuurd, reacties en hoe die reacties uitvielen.

    Dit is de kern van "welke tekst werkt": een reactie hoort bij de mail die er
    als laatste tegenover stond, niet bij de campagne als geheel."""
    lagen = {b[0]: {"verstuurd": 0, "reacties": 0, "warm": 0,
                    "afwijzing": 0, "concurrent": 0, "afmelding": 0}
             for b in BEURTEN}
    for st in state.values():
        for m in (st.get("verstuurd") or []):
            laag = lagen.get(str(m.get("beurt") or ""))
            if laag:
                laag["verstuurd"] += 1
        if st.get("beantwoord"):
            try:
                binnen = datetime.fromisoformat(st["beantwoord"]).timestamp()
            except Exception:  # noqa: BLE001
                binnen = None
            laag = lagen.get(_welke_beurt(st, binnen))
            if laag:
                laag["reacties"] += 1
                soort = st.get("soort")
                if soort in laag:
                    laag[soort] += 1
    for naam, laag in lagen.items():
        laag["reactie_pct"] = (round(100 * laag["reacties"] / laag["verstuurd"], 1)
                               if laag["verstuurd"] else 0)
    return lagen


def _advies_nodig(vorig: dict, reacties: list) -> bool:
    """Een week om, of tien nieuwe reacties erbij — dat laatste is het "heel
    duidelijk patroon"-geval: als er in korte tijd veel binnenkomt, is wachten
    tot zondag precies het moment missen waarop je nog kunt bijsturen."""
    if not vorig:
        return True
    try:
        dagen = (datetime.now() - datetime.fromisoformat(vorig["op"])).days
    except Exception:  # noqa: BLE001
        return True
    return dagen >= 7 or (len(reacties) - int(vorig.get("op_reacties", 0))) >= 10


def _advies_bijwerken(state: dict, forceer: bool = False) -> bool:
    reacties = _db_lees("mail_reacties", None) or []
    vorig = _db_lees("mail_advies", None) or {}
    if not forceer and not _advies_nodig(vorig, reacties):
        return False
    sleutel = os.environ.get("ANTHROPIC_API_KEY")
    if not sleutel:
        print("  (advies overgeslagen: geen ANTHROPIC_API_KEY)")
        return False
    try:
        import anthropic
    except ImportError:
        print("  (advies overgeslagen: anthropic-pakket ontbreekt)")
        return False

    lagen = _mail_cijfers(state)
    cijfers = "\n".join(
        f"{naam}: {l['verstuurd']} verstuurd, {l['reacties']} reacties "
        f"({l['reactie_pct']}%) — {l['warm']} warm, {l['afwijzing']} nee, "
        f"{l['concurrent']} gebruikt al iets, {l['afmelding']} afgemeld"
        for naam, l in lagen.items())
    citaten = "\n\n".join(
        f"[{r.get('beurt', '?')} / {r.get('soort', '?')}] {(r.get('tekst') or '')[:400]}"
        for r in reacties[-80:])
    prompt = (f"CIJFERS PER MAIL\n{cijfers}\n\n"
              f"DE MAILS ZELF\n"
              f"mail1: {_netjes(BEURTEN[0][2])[:700]}\n\n"
              f"mail2: {_netjes(BEURTEN[1][2])[:700]}\n\n"
              f"mail3: {_netjes(BEURTEN[2][2])[:700]}\n\n"
              f"DE LAATSTE REACTIES ({len(reacties[-80:])} stuks)\n{citaten}\n\n"
              f"Analyseer.")
    try:
        client = anthropic.Anthropic(api_key=sleutel)
        antwoord = _claude(
            client,
            # 1600 was te krap: het model denkt binnen max_tokens, en kwam op
            # 27-08-2026 met stop=max_tokens terug zonder één woord tekst.
            # Dit is de enige plek waar diep nadenken de moeite waard is —
            # hier komt het advies uit dat de teksten stuurt.
            model=MODEL, max_tokens=16000,
            output_config={"effort": "high"},
            system=_ADVIES_REGELS,
            messages=[{"role": "user", "content": prompt}])
        tekst = "".join(b.text for b in antwoord.content
                        if getattr(b, "type", "") == "text").strip()
    except Exception as e:  # noqa: BLE001 — advies is nooit belangrijker dan mailen
        print(f"  (advies mislukt: {e})")
        return False
    if len(tekst.split()) < 20:
        print(f"  (advies te kort: {len(tekst.split())} woorden, "
              f"stop={getattr(antwoord, 'stop_reason', '?')}, "
              f"blokken={[getattr(b, 'type', '?') for b in antwoord.content]} — niet opgeslagen)")
        return False
    _db_schrijf("mail_advies", {"op": datetime.now().isoformat(timespec="seconds"),
                                "op_reacties": len(reacties),
                                "tekst": re.sub(r"\*\*(.+?)\*\*", r"\1", tekst),
                                "lagen": lagen})
    print(f"{datetime.now():%d-%m %H:%M} — mailanalyse bijgewerkt")
    return True


def _concept_tekst(lead: dict, body: str, soort: str = "warm") -> str:
    """Het voorstel-antwoord. Kort, in Daniels toon: geen verkooppraat, concreet,
    en altijd eindigen met een lage drempel.

    Ook bij een NEE staat er een concept klaar. Niets gaat vanzelf de deur uit —
    dat was juist de wens — maar als Daniel iemand netjes wil afsluiten, moet dat
    één tik zijn en geen schrijfklus. Hij beslist zelf of hij hem verstuurt."""
    klant = is_klant(lead.get("email", ""))
    if soort in ("concurrent", "afwijzing") and not klant:
        jij = "jullie" if str(lead.get("je_jullie", "")).lower().startswith("jul") else "je"
        teksten = AFSLUIT_CONCURRENT if soort == "concurrent" else AFSLUIT_AFWIJZING
        return "\n".join(["Hi,", "",
                          random.choice(teksten).format(je=jij), "", _ondertekening()])

    # Eerst het echte antwoord proberen. De sjablonen hieronder zijn het vangnet.
    draad = ""
    try:
        draad = _verzonden_tekst_uit_kas(lead.get("email", "")) or ""
    except Exception:  # noqa: BLE001
        draad = ""
    slim = _slim_concept(lead, body, draad, _ondertekening(), klant=klant)
    if slim:
        return slim

    # GEEN VANGNET MEER — bewuste keuze van Daniel, 27-08-2026.
    #
    # Hier stond een sjabloon dat op drie herkende woorden (video, prijs,
    # platforms) een standaard verkoopmail in elkaar zette. Dat was jarenlang
    # bedoeld als "een middelmatig concept is beter dan geen concept", en het
    # bleek het tegenovergestelde: omdat het stil intrad zodra het echte
    # antwoord niet lukte, kreeg iemand met een inhoudelijke vraag een
    # productpraatje terug dat nergens op sloeg. Rob van Borstelbeer vroeg naar
    # productvarianten en kreeg video, platformlijst en maandbedrag.
    #
    # Een verkeerd antwoord kost een lead. Geen antwoord kost hooguit een paar
    # minuten van Daniel, want het bericht blijft gewoon in het postvak staan en
    # de storing wordt geteld en gemeld (zie _LLM_TERUGVAL en het avondbericht).
    print(f"  ⊘ geen concept voor {lead.get('email', '?')}: het echte antwoord "
          f"lukte niet, en een standaardmail is hier erger dan niets")
    return ""


# ── De verzonden map: één keer lezen, drie keer gebruiken ─────────────────
#
# Het toonprofiel, de dubbelcontrole en de vraag "is dit al beantwoord" keken
# alle drie zelf in Verzonden, elk met een eigen verbinding en eigen fetches. Bij
# 190 mails duurde één beurt daardoor elf minuten, tegen een limiet van dertig.
# Eén lezing per beurt is genoeg: binnen die paar minuten verandert er niets.
VERZONDEN_DAGEN = 21          # verder terug hoeft geen van de drie te kijken
_verzonden_kas: list | None = None


def _verzonden_lezen() -> list[dict]:
    """Alle recente verzonden mail, één keer opgehaald per beurt."""
    global _verzonden_kas
    if _verzonden_kas is not None:
        return _verzonden_kas
    host, gebruiker = os.environ.get("IMAP_HOST"), os.environ.get("MAIL_USER")
    wachtwoord = os.environ.get("MAIL_PASS")
    if not (host and gebruiker and wachtwoord):
        return []
    uit: list[dict] = []
    sinds = (datetime.now() - timedelta(days=VERZONDEN_DAGEN)).strftime("%d-%b-%Y")
    try:
        with imaplib.IMAP4_SSL(host, 993) as imap:
            imap.login(gebruiker, wachtwoord)
            imap.select('"Verzonden"', readonly=True)
            _, d = imap.search(None, f'(SINCE {sinds})')
            for ruw in _berichten_in_bulk(imap, (d[0] or b"").split()).values():
                msg = email.message_from_bytes(ruw)
                tekst = ""
                for deel in msg.walk():
                    if deel.get_content_type() == "text/plain":
                        try:
                            tekst = deel.get_payload(decode=True).decode(
                                deel.get_content_charset() or "utf-8", "replace")
                        except Exception:  # noqa: BLE001
                            tekst = ""
                        break
                try:
                    ts = parsedate_to_datetime(msg.get("Date", "")).timestamp()
                except Exception:  # noqa: BLE001
                    ts = 0.0
                verwijzingen = set()
                for veld in ("In-Reply-To", "References"):
                    for mid in _leesbaar(msg.get(veld)).split():
                        if mid.startswith("<"):
                            verwijzingen.add(mid)
                uit.append({
                    "naar": _leesbaar(msg.get("To", "")).lower(),
                    "adres": parseaddr(msg.get("To", ""))[1].lower(),
                    "op": ts,
                    "eigen": _kern_tekst(tekst),
                    "verwijst": verwijzingen,
                    "mid": _leesbaar(msg.get("Message-ID", "")).strip(),
                })
    except Exception as e:  # noqa: BLE001
        print(f"  (verzonden map niet gelezen: {e})")
        return []
    _verzonden_kas = uit
    return uit


def _verzonden_tekst_uit_kas(adres: str, hoeveel: int = 3) -> str:
    """Wat Daniel eerder in deze draad schreef, uit de kas die er toch al is.

    Zonder deze draad schrijft het model een antwoord alsof het gesprek vandaag
    begint — en herhaalt het wat er twee mails geleden al is uitgelegd."""
    adres = (adres or "").lower().strip()
    if not adres:
        return ""
    eerder = sorted((m for m in _verzonden_lezen()
                     if m.get("adres") == adres and m.get("eigen")),
                    key=lambda m: m.get("op", 0))[-hoeveel:]
    return "\n\n---\n\n".join(m["eigen"] for m in eerder)


# ── Toonprofiel: leren van ALLES wat Daniel zelf verstuurt ────────────────
#
# Niet met een taalmodel maar met tellen. Een model dat "de toon nabootst" is niet
# na te rekenen en verandert stilletjes van mening; tellen is hard. We meten aan
# zijn eigen verstuurde mails hoe hij daadwerkelijk schrijft, en dat sturen we
# terug in de concepten. Meet je niets, dan blijven de sjablonen zoals ze zijn —
# een leeg profiel mag nooit tot een raar concept leiden.
TOONPROFIEL_MAX = 400        # hoeveel verstuurde mails we hoogstens doorlezen
_toon_kas: dict | None = None


def _toonprofiel(ververs: bool = False) -> dict:
    """Hoe schrijft Daniel zelf? Gemeten aan zijn verzonden map.

    Levert alleen dingen op die je kunt natellen: welke afsluiting hij het meest
    gebruikt, hoe lang zijn mails zijn, en of hij je of jullie zegt. Precies die
    drie waren de terugkerende correcties op mijn concepten.
    """
    global _toon_kas
    if _toon_kas is not None and not ververs:
        return _toon_kas
    profiel = {"afsluiting": None, "woorden_p50": None, "gelezen": 0,
               "jullie_aandeel": 0.0}
    afsluitingen: collections.Counter = collections.Counter()
    lengtes: list[int] = []
    jullie = 0
    for mail in _verzonden_lezen():
        eigen = mail.get("eigen") or ""
        if not eigen:
            continue
        profiel["gelezen"] += 1
        lengtes.append(len(eigen.split()))
        if "jullie" in eigen.lower():
            jullie += 1
        # De afsluiting is de laatste niet-lege regel vóór zijn naam.
        regels = [r.strip() for r in eigen.splitlines() if r.strip()]
        for i, r in enumerate(regels):
            if r.lower().rstrip(",.") in ("daniel", "daniel de koning") and i:
                groet = regels[i - 1].strip().rstrip(",")
                if 0 < len(groet) <= 30:
                    afsluitingen[groet] += 1
                break
    if afsluitingen:
        profiel["afsluiting"] = afsluitingen.most_common(1)[0][0]
    if lengtes:
        lengtes.sort()
        profiel["woorden_p50"] = lengtes[len(lengtes) // 2]
    if profiel["gelezen"]:
        profiel["jullie_aandeel"] = round(jullie / profiel["gelezen"], 2)
    _toon_kas = profiel
    return profiel


def _kern_tekst(t: str) -> str:
    """De eigen tekst van een mail: zonder citaat en zonder handtekeningblok."""
    if not t:
        return ""
    t = re.split(r"\n\s*(?:Op .{0,80}schreef|Van:\s|-----Oorspronkelijk|________)", t)[0]
    regels = [r for r in t.splitlines() if not r.lstrip().startswith(">")]
    return "\n".join(regels).strip()


def _ondertekening() -> str:
    """Zijn eigen afsluiting, als die te meten valt. Anders de standaard."""
    groet = (_toonprofiel() or {}).get("afsluiting")
    return f"{groet},\nDaniel" if groet else ONDERTEKENING


# ── Leren van wat Daniel er zelf van maakt ────────────────────────────────
# De sjablonen hierboven zijn mijn beste gok. Wat er écht de deur uit gaat is wat
# Daniel ervan maakt, en dáár zit de kennis. Deze twee functies leggen het
# verschil vast: het voorstel, en wat hij uiteindelijk verstuurde. Niemand
# verandert daar automatisch een sjabloon op — dat zou stilletjes de verkeerde
# les kunnen leren — maar het staat klaar om na te lezen en bewust te verwerken.
_LEERLOG_MAX = 30

# ── De reacties zelf bewaren ──────────────────────────────────────────────
# Tot 27-08-2026 werd alleen de UITKOMST van een reactie bewaard (warm, nee,
# concurrent) en de tekst weggegooid. Daarmee was wel te zien hóéveel mensen
# nee zeggen, maar nooit waaróm — en dat laatste is het enige waar je de tekst
# op kunt bijstellen. Nu gaat de reactie mee, met de mail die hem uitlokte.
_REACTIES_MAX = 300


def inhalen(args) -> None:
    """`python3 leadgen_mail.py inhalen` — de reacties die al binnen zijn
    alsnog vastleggen.

    Het bewaren van reactieteksten begon pas op 27-08-2026. De reacties van
    daarvóór staan alleen nog in de postbus, en zonder die 45 heeft de analyse
    niets om patronen in te zien. Dit leest ze eenmalig alsnog in. Veilig te
    herhalen: per adres blijft er één reactie staan."""
    host, gebruiker = os.environ.get("IMAP_HOST"), os.environ.get("MAIL_USER")
    wachtwoord = os.environ.get("MAIL_PASS")
    if not (host and gebruiker and wachtwoord):
        print("Geen mailtoegang.")
        return
    state = _state()
    # Alleen wie volgens de administratie ooit reageerde: dat filtert nieuwsbrieven,
    # bounces en al het andere in de postbus er meteen uit.
    gereageerd = {a: st for a, st in state.items() if st.get("beantwoord")}
    bestaand = {x.get("adres") for x in (_db_lees("mail_reacties", None) or [])}
    todo = {a: st for a, st in gereageerd.items() if a not in bestaand}
    print(f"{len(gereageerd)} leads reageerden ooit, {len(todo)} daarvan nog zonder tekst.")
    if not todo:
        return
    gevonden = 0
    with imaplib.IMAP4_SSL(host, 993) as imap:
        imap.login(gebruiker, wachtwoord)
        for map_ in ("INBOX", "Beantwoord", "Afval", "Archiveren"):
            if not todo or imap.select(f'"{map_}"', readonly=True)[0] != "OK":
                continue
            _, d = imap.search(None, "ALL")
            for num in (d[0] or b"").split():
                _, ruw = imap.fetch(num, "(RFC822)")
                if not ruw or not ruw[0]:
                    continue
                msg = email.message_from_bytes(ruw[0][1])
                afzender = parseaddr(msg.get("From", ""))[1].lower()
                st = todo.get(afzender)
                if not st:
                    continue
                tekst = _platte_tekst(msg)
                if not (tekst or "").strip():
                    continue
                _onthoud_reactie(afzender, st.get("soort") or "onbekend",
                                 _welke_beurt(st, _kop_tijd(msg)), tekst)
                todo.pop(afzender, None)
                gevonden += 1
    print(f"{gevonden} reactie(s) alsnog vastgelegd; {len(todo)} niet teruggevonden "
          f"in de postbus (opgeruimd of vanaf een ander adres binnengekomen).")


def _kop_tijd(msg) -> float | None:
    try:
        return parsedate_to_datetime(msg.get("Date", "")).timestamp()
    except Exception:  # noqa: BLE001
        return None


def _welke_beurt(st: dict, binnen: float | None) -> str:
    """Welke van de drie mails stond er als laatste tegenover deze reactie?

    De laatste mail die vóór het antwoord de deur uit ging. Zonder tijdstip
    valt er niets toe te wijzen; dan liever niets dan een gok."""
    verstuurd = st.get("verstuurd") or []
    if not verstuurd:
        return "?"
    if binnen is None:
        return str(verstuurd[-1].get("beurt") or "?")
    laatste = "?"
    for m in verstuurd:
        try:
            op = datetime.fromisoformat(m["op"]).timestamp()
        except Exception:  # noqa: BLE001
            continue
        if op <= binnen:
            laatste = str(m.get("beurt") or "?")
    return laatste


def _onthoud_reactie(adres: str, soort: str, beurt: str, tekst: str) -> None:
    log = _db_lees("mail_reacties", None)
    if log is None:
        log = []
    # Alleen het NIEUWE deel: onder elke reactie hangt onze eigen mail, en die
    # nog eens meetellen maakt elke analyse een echo van je eigen tekst.
    eigen = re.split(r"\n\s*(?:Op .{0,60}schreef|Van:|-----Oorspronkelijk)", tekst or "")[0]
    log = [x for x in log if x.get("adres") != adres][-_REACTIES_MAX:]
    log.append({"adres": adres, "op": datetime.now().isoformat(timespec="seconds"),
                "soort": soort, "beurt": beurt, "tekst": eigen.strip()[:4000]})
    _db_schrijf("mail_reacties", log)


def _onthoud_concept(adres: str, tekst: str) -> None:
    log = _db_lees("leerlog", None)
    if log is None:
        log = _lees_leerlog_lokaal()
    log = [x for x in log if x.get("adres") != adres][-_LEERLOG_MAX:]
    log.append({"adres": adres, "op": datetime.now().isoformat(timespec="seconds"),
                "voorstel": tekst[:4000], "verstuurd": None})
    _schrijf_leerlog(log)


def _leer_van_verzonden(adres: str, verstuurd: str) -> bool:
    """Legt naast het voorstel wat er werkelijk is verstuurd."""
    log = _db_lees("leerlog", None)
    if log is None:
        log = _lees_leerlog_lokaal()
    for x in log:
        if x.get("adres") == adres and not x.get("verstuurd"):
            x["verstuurd"] = verstuurd[:4000]
            x["aangepast"] = _kern(x.get("voorstel", "")) != _kern(verstuurd)
            _schrijf_leerlog(log)
            return bool(x["aangepast"])
    return False


def _kern(t: str) -> str:
    """Alleen de eigen tekst, zonder citaat en zonder witruimteverschillen —
    anders telt elke ingesprongen regel al als een aanpassing."""
    t = re.split(r"\n\s*(?:Op .{0,60}schreef|Van:|-----Oorspronkelijk)", t)[0]
    return re.sub(r"\s+", " ", t).strip().lower()


LEERLOG = OUT / "leerlog.json"


def _lees_leerlog_lokaal() -> list:
    try:
        return json.loads(LEERLOG.read_text()) if LEERLOG.exists() else []
    except Exception:  # noqa: BLE001
        return []


def _schrijf_leerlog(log: list) -> None:
    if _db_schrijf("leerlog", log):
        return
    try:
        LEERLOG.write_text(json.dumps(log, indent=2, ensure_ascii=False))
    except Exception as e:  # noqa: BLE001 — leren mag nooit het mailen stoppen
        print(f"  (leerlog niet bewaard: {e})")


def _citaat(inkomend, body: str) -> str:
    """Het bericht waarop geantwoord wordt, als citaat eronder."""
    if not body:
        return ""
    wie = ""
    datum = ""
    if inkomend is not None:
        wie = parseaddr(inkomend.get("From", ""))[1]
        try:
            datum = parsedate_to_datetime(inkomend.get("Date", "")).strftime("%d-%m-%Y om %H:%M")
        except Exception:  # noqa: BLE001 — een rare datum mag het citaat niet slopen
            datum = ""
    kop = f"Op {datum} schreef {wie}:" if datum and wie else f"{wie or 'Zij'} schreef:"
    # Alleen het nieuwe deel citeren; de rest is onze eigen mail die er al onder
    # hing en dat wordt anders een sneeuwbal van citaten in citaten.
    schoon = re.split(r"\n\s*(?:Van:|-----Oorspronkelijk|Op .{0,60}schreef)", body)[0]
    regels = [r for r in schoon.strip().splitlines()][:25]
    return "\n\n" + kop + "\n" + "\n".join("> " + r for r in regels) + "\n"


# Hoeveel dagen terug we kijken en vanaf welke gelijkenis we het dubbel noemen.
# 0.80 is streng genoeg om varianten van dezelfde standaardtekst te vangen, en
# ruim genoeg om een echt nieuw antwoord door te laten.
DUBBEL_DAGEN = 5
DUBBEL_GRENS = 0.80


def _overlap(a: str, b: str) -> float:
    """Hoeveel van de KORTSTE tekst komt letterlijk in de andere voor.

    Bewust geen gewone gelijkenis: die rekent lengteverschil mee, en dan scoort
    een kort standaardantwoord binnen een langere mail maar 25% terwijl het er
    woord voor woord in staat. Gemeten geval Cecile, 18-08-2026. Wat we willen
    weten is niet of twee mails even lang zijn, maar of we hetzelfde al eens
    hebben gezegd.
    """
    a, b = a[:2000], b[:2000]
    if not a or not b:
        return 0.0
    kort = min(len(a), len(b))
    if kort < 60:            # te weinig tekst om iets zinnigs over te zeggen
        return 0.0
    zelfde = sum(blok.size for blok in
                 difflib.SequenceMatcher(None, a, b).get_matching_blocks())
    return zelfde / kort


def _lijkt_op_recent_verstuurd(adres: str, kern: str) -> bool:
    """Is er de afgelopen dagen al iets bijna gelijks naar deze persoon gegaan?

    Vergelijkt alleen de eigen tekst, zonder citaat en zonder handtekening: twee
    verschillende antwoorden onder hetzelfde citaat lijken anders altijd op
    elkaar. Bij twijfel laten we het concept staan — een gemist concept ziet
    Daniel meteen, een dubbele mail ziet de klant.
    """
    if not adres or not kern:
        return False
    mijn = _kern(kern)
    if not mijn:
        return False
    adres = adres.lower()
    stam = adres.split("@")[-1].split(".")[0].replace("-online", "")
    grens = (datetime.now() - timedelta(days=DUBBEL_DAGEN)).timestamp()
    for mail in _verzonden_lezen():
        if mail["op"] < grens:
            continue
        naar = mail["naar"]
        # Ook een ander adres van hetzelfde bedrijf telt mee: mensen antwoorden
        # vanaf info@bedrijf.nl terwijl wij naar info@bedrijf-online.nl mailden.
        if adres not in naar and not (stam and stam in naar):
            continue
        eerder = _kern(mail.get("eigen") or "")
        if eerder and _overlap(mijn, eerder) >= DUBBEL_GRENS:
            return True
    return False


# ─────────────────────────────────────────────────────────────────────────────
# HET SLOT: de postbus beslist, niet het geheugen.
#
# WAAROM DIT ER IS (29-08-2026). Er lagen drie concepten naast elkaar voor
# dezelfde persoon (frenky@autodokumentatie.nl, 08:49 / 09:09 / 09:28), alle
# drie een antwoord op hetzelfde bericht, alle drie met een andere tekst. En er
# bleven concepten liggen voor mensen die Daniel allang zelf had beantwoord.
#
# Elke bestaande controle daartegen leunde op de administratie: "warm_opvolg
# staat op 1, dus dit is de laatste keer". Die administratie staat in Supabase en
# wordt pas aan het EIND van een stap weggeschreven. Wordt de beurt onderweg
# afgebroken — de server kapt hem af na 25 minuten, en deze ronde leest honderden
# berichten één voor één — dan is het concept al neergelegd en de administratie
# niet bijgewerkt. De volgende beurt begint met het oude beeld en doet het
# gewoon nog een keer. Opruimen achteraf (_ruim_concepten_op) haalt de dubbele
# er wel weer uit, maar pas een beurt later; in de tussentijd staan ze er, en
# dan is de kans groot dat Daniel juist de verkeerde opent.
#
# Daarom staat de vraag nu vlak vóór het neerleggen, en wordt hij gesteld aan de
# enige bron die niet kan kwijtraken wat er gebeurd is: de mailbox. Die is ook
# waar het misgaat zichtbaar wordt, hij overleeft een afgebroken beurt, en hij
# klopt ook als er per ongeluk twee kopieën van dit script tegelijk draaien.
CONCEPT_MARGE = 60          # seconden speling; koppen lopen nooit op de seconde gelijk


# Adressen waarvoor deze beurt een nieuw concept naast een ouder, achterhaald
# concept is gelegd. Alleen om het in het seintje te kunnen zeggen: er liggen er
# dan twee in de map, en Daniel moet de bovenste hebben.
_ACHTERHAALD_CONCEPT: set = set()


def _waarom_geen_concept(adres: str, inkomend) -> str | None:
    """Reden om dit concept NIET neer te leggen, of None als het mag.

    Vier vragen, alle vier aan de postbus:
      1. ligt er al een concept voor deze persoon?
      2. ligt er al een concept op precies dit bericht?
      3. hebben wij na dit bericht al iets naar deze persoon gestuurd?
      4. heeft deze persoon na dit bericht nog iets geschreven?

    Bij vraag 4 hoort het antwoord op het LAATSTE bericht te gaan, niet op het
    bericht dat deze ronde toevallig in handen had. Dat is precies de klacht
    "het concept reageert niet op wat er als laatste stond".

    Kan de postbus niet gelezen worden, dan weigeren we. Een gemist concept ziet
    Daniel meteen in zijn postvak staan; een dubbele of achterhaalde mail ziet de
    klant, en die is niet terug te halen.
    """
    host, gebruiker = os.environ.get("IMAP_HOST"), os.environ.get("MAIL_USER")
    wachtwoord = os.environ.get("MAIL_PASS")
    if not (host and gebruiker and wachtwoord):
        return "geen mailtoegang om te controleren of er al iets klaarligt"
    adres = (adres or "").lower()
    if not adres:
        return "geen ontvanger"
    stam = adres.split("@")[-1].split(".")[0].replace("-online", "")

    def hoort_bij(ander: str) -> bool:
        ander = (ander or "").lower()
        if not ander:
            return False
        if ander == adres:
            return True
        # Mensen antwoorden vanaf info@bedrijf.nl terwijl wij naar
        # info@bedrijf-online.nl schreven. Zelfde huis, ander adres.
        return bool(stam) and len(stam) >= 5 and stam in ander.split("@")[-1]

    # De mailserver kan zelf al filteren op wie erin voorkomt, en dat scheelt het
    # optillen van honderden kopteksten per concept. IMAP zoekt op een stukje
    # tekst in de kop, dus de bedrijfsnaam vangt meteen ook het andere adres van
    # hetzelfde huis. Alleen letters en cijfers, zodat er niets in de zoekopdracht
    # kan sluipen wat er niet hoort.
    zoekterm = stam if len(stam) >= 5 else adres
    zoekterm = re.sub(r"[^A-Za-z0-9@.\-]", "", zoekterm)[:64] or adres

    plat = lambda v: re.sub(r"\s+", " ", str(v or "")).strip()
    eigen_mid = plat(inkomend.get("Message-ID")) if inkomend is not None else ""
    try:
        waarop = parsedate_to_datetime(inkomend.get("Date", "")).timestamp() \
            if inkomend is not None else None
    except Exception:  # noqa: BLE001
        waarop = None

    try:
        with imaplib.IMAP4_SSL(host, 993) as imap:
            imap.login(gebruiker, wachtwoord)
            bestaand = {r.decode().split(' "/" ')[-1].strip('"')
                        for r in (imap.list()[1] or [])}
            conceptmap = CONCEPTMAP if CONCEPTMAP in bestaand else "Drafts"

            # 1 en 2 — wat ligt er al klaar?
            if imap.select(f'"{conceptmap}"', readonly=True)[0] == "OK":
                _, d = imap.search(None, "ALL")
                for kop in _koppen_in_bulk(imap, (d[0] or b"").split()).values():
                    if hoort_bij(parseaddr(_leesbaar(kop.get("To", "")))[1]):
                        # EEN OUDER CONCEPT MAG NIET EEUWIG BLOKKEREN
                        # (30-08-2026, Egbert Brouwer). Dit slot keek alleen of
                        # er iets lag, niet waar het over ging. Voor Egbert lag
                        # er een concept van vrijdag 10:52 over zijn inlogvraag;
                        # om 12:46 schreef hij dat hij er niet uitkwam en wilde
                        # bellen. Dat bericht kon nooit meer een concept krijgen,
                        # want er "lag al iets". Twee dagen later stond er nog
                        # steeds geen antwoord op zijn laatste bericht, terwijl
                        # hij als vertrekrisico op de lijst stond.
                        #
                        # Wat er lag was bovendien geen antwoord op hem, maar de
                        # losse reparatiemelding van de developer over de trage
                        # import — geschreven op 29-08, dus nieuwer dan zijn
                        # bericht, en tóch geen antwoord erop. Op de datum
                        # vergelijken helpt daar niets.
                        #
                        # De goede vraag is: IS DIT CONCEPT EEN ANTWOORD? Een
                        # concept met een In-Reply-To beantwoordt een bericht en
                        # blokkeert dus (op precies dit bericht vangt controle 2
                        # hem, op een nieuwer bericht deze). Een concept zónder
                        # In-Reply-To is een losse mail — een reparatiemelding,
                        # een opvolging — en die mag nooit in de weg staan van
                        # een antwoord op wat de klant écht schreef. Het oude
                        # blijft gewoon staan; niets van Daniel wordt weggegooid,
                        # en het seintje zegt erbij dat er twee liggen.
                        if plat(kop.get("In-Reply-To", "")):
                            return "er ligt al een concept voor deze persoon"
                        _ACHTERHAALD_CONCEPT.add(adres)
                        continue
                    if eigen_mid:
                        for veld in ("In-Reply-To", "References"):
                            if eigen_mid in _leesbaar(kop.get(veld, "")):
                                return "er ligt al een concept op precies dit bericht"

            # 3 — hebben wij na dit bericht al iets gestuurd?
            if waarop and imap.select('"Verzonden"', readonly=True)[0] == "OK":
                _, d = imap.search(None, f'(SINCE {_sinds(VERZONDEN_DAGEN)} TO "{zoekterm}")')
                for kop in _koppen_in_bulk(imap, (d[0] or b"").split()).values():
                    if not hoort_bij(parseaddr(_leesbaar(kop.get("To", "")))[1]):
                        continue
                    try:
                        ts = parsedate_to_datetime(kop.get("Date", "")).timestamp()
                    except Exception:  # noqa: BLE001
                        continue
                    if ts > waarop + CONCEPT_MARGE:
                        return "je hebt deze persoon hierna zelf al geantwoord"

            # 4 — heeft hij na dit bericht nog iets geschreven?
            if waarop:
                for map_ in ("INBOX", MAP_BEANTWOORD):
                    if imap.select(f'"{map_}"', readonly=True)[0] != "OK":
                        continue
                    _, d = imap.search(None, f'(SINCE {_sinds(VERZONDEN_DAGEN)} FROM "{zoekterm}")')
                    for kop in _koppen_in_bulk(imap, (d[0] or b"").split()).values():
                        if not hoort_bij(parseaddr(kop.get("From", ""))[1]):
                            continue
                        try:
                            ts = parsedate_to_datetime(kop.get("Date", "")).timestamp()
                        except Exception:  # noqa: BLE001
                            continue
                        if ts > waarop + CONCEPT_MARGE:
                            return "hij schreef hierna nog iets — dit antwoord gaat over een achterhaald bericht"
    except Exception as e:  # noqa: BLE001
        return f"postbus niet te controleren ({e})"
    return None


# ── ALLES WORDT EEN CONCEPT ──────────────────────────────────────────────────
# DANIEL, 31-08-2026: "nooit uit jezelf versturen."
#
# Er heeft hier een halve dag een uitzondering gestaan: berichten zonder
# toezegging mochten zichzelf versturen. Dat idee klopte niet en het is er weer
# helemaal uit gehaald — niet achter een schakelaar gezet, want een schakelaar
# is iets wat iemand later per ongeluk omzet.
#
# WAAROM HET NIET KLOPTE. Ik toetste of een mail iets BELOOFDE. Maar wat een
# mail schadelijk maakt is of hij nog KLOPT, en dat is iets heel anders:
#
#   * Zilverwebsite kreeg een mail die begon met "Hi Ronald". Die naam bestaat
#     daar niet; het model had hem verzonnen. Er staat al sinds 20-08 vast dat
#     een aanhef nooit een geraden naam mag bevatten, en geen enkele toets op
#     toezeggingen ziet zoiets.
#   * Patricia van Boutique MoDo kreeg op 31-08 een antwoord op een bericht dat
#     Daniel op 27-08 zelf al had beantwoord.
#   * Frank de Veer kreeg een derde bericht terwijl hij al met vakantie was.
#
# Alles gaat daarom weer als concept in Daniels map, zonder uitzondering — ook
# de terugkoppeling van de developer, ook een opvolging op stilte, ook een
# antwoord op een nee.
def _zet_concept_klaar(lead: dict, inkomend, body: str, soort: str = "warm",
                       eigen_tekst: str | None = None, met_pixel: bool = False,
                       bron: str = "klantenservice") -> bool:
    """Legt het voorstel als concept in Daniels postbus, in dezelfde draad.

    ALTIJD een concept. Er is bewust geen weg langs deze functie heen die iets
    verstuurt; zie de toelichting hierboven.
    """
    host, van = os.environ.get("IMAP_HOST"), os.environ.get("MAIL_USER")
    wachtwoord = os.environ.get("MAIL_PASS")
    if not (host and van and wachtwoord):
        return False
    msg = EmailMessage()
    msg["From"] = f"{AFZENDER_NAAM} <{van}>"
    msg["To"] = lead["email"]
    onderwerp = str(inkomend.get("Subject", "")) if inkomend is not None else ""
    if not onderwerp:
        onderwerp = _onderwerp(lead, 0)
    onderwerp = re.sub(r"\s+", " ", onderwerp).strip()
    if not onderwerp.lower().startswith("re:"):
        onderwerp = "Re: " + (onderwerp or _onderwerp(lead, 0))
    msg["Subject"] = onderwerp
    # In dezelfde draad blijven, zodat het antwoord in zijn mailprogramma onder
    # het bericht hangt waar het bij hoort.
    # Koppen mogen geen regeleindes bevatten. Een lange References-kop komt
    # gevouwen over meerdere regels binnen, en die er zo weer in zetten laat het
    # opstellen klappen — met als gevolg geen enkel concept.
    plat = lambda v: re.sub(r"\s+", " ", str(v or "")).strip()
    if inkomend is not None and plat(inkomend.get("Message-ID")):
        mid = plat(inkomend.get("Message-ID"))
        msg["In-Reply-To"] = mid
        msg["References"] = (plat(inkomend.get("References")) + " " + mid).strip()
    # Het oorspronkelijke bericht eronder citeren. Zonder dit ziet een concept
    # eruit als een losse nieuwe mail: je leest je eigen antwoord zonder te zien
    # waar het op slaat, en je moet de draad erbij zoeken om te kunnen beoordelen
    # of het klopt. Precies zoals elk mailprogramma het zelf doet.
    # Datum en eigen kenmerk horen erbij. Zonder Date-kop is het bericht formeel
    # onvolledig; Zoho weet dan niet goed raad met het concept en laat hem na het
    # verzenden gewoon staan. Zeven blijven hangen op 17-08-2026 waren hierdoor.
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid(domain=(os.environ.get("MAIL_USER", "@x").split("@")[-1]))

    # Het slot (hieronder toegelicht) staat bewust VÓÓR het opstellen van de
    # tekst. Stond het erna, dan schreef het model — een dure Opus-aanroep —
    # eerst een heel antwoord voor iemand die al een wachtend concept had, om
    # het daarna weg te gooien. De warme-opvolgronde deed dat elke tien minuten
    # voor tientallen leads tegelijk; dat liet het API-tegoed op één dag
    # leeglopen (06-09-2026). De controle zelf is ongewijzigd, alleen de plek.
    _vroege_weigering = _waarom_geen_concept(lead.get("email", ""), inkomend)
    if _vroege_weigering:
        print(f"  ⊘ geen concept voor {lead.get('email')}: {_vroege_weigering}")
        return False

    kern = eigen_tekst if eigen_tekst is not None else _concept_tekst(lead, body, soort)
    # Bewust leeg gelaten (zie _concept_tekst voor klanten): dan liever geen
    # concept dan een verkeerd concept.
    if not (kern or "").strip():
        print(f"  ⊘ geen concept voor {lead.get('email')}: "
              f"klant met een vraag die ik niet zelf mag beantwoorden")
        return False

    # HET SLOT (zie _waarom_geen_concept hierboven). Elke weg naar een concept
    # komt hier langs — de gewone ronde, de warme opvolging, de vangnetronde en
    # het herstelcommando — dus dit is de enige plek waar één controle álles
    # afdekt. Bewust hier en niet bij de aanroepers: daar is het vier keer
    # onthouden, en dat is precies hoe het mis kon gaan.
    weigering = _waarom_geen_concept(lead.get("email", ""), inkomend)
    if weigering:
        print(f"  \u2298 geen concept voor {lead.get('email')}: {weigering}")
        return False

    # LAATSTE SLOT TEGEN DUBBELE MAIL.
    # Alle concepten komen hier langs, dus dit is de enige plek waar één controle
    # alles afdekt. De draadcontrole eerder vangt "dit bericht is al beantwoord";
    # dit vangt het geval daarnaast: een ander bericht, maar een antwoord dat
    # vrijwel woordelijk gelijk is aan wat er net al uitging. Gemeten op
    # 18-08-2026: om 09:08 ging "Dank voor je reactie!" de deur uit en om 10:35
    # lag er een bijna identiek concept klaar voor dezelfde persoon.
    if _lijkt_op_recent_verstuurd(lead.get("email", ""), kern):
        print(f"  ⊘ concept overgeslagen voor {lead.get('email')}: "
              f"vrijwel gelijk aan wat er net al verstuurd is")
        return False

    volledig = kern + _citaat(inkomend, body)
    msg.set_content(volledig)
    if met_pixel:
        msg.add_alternative(_open_pixel_html(lead["email"], volledig), subtype="html")

    try:
        with imaplib.IMAP4_SSL(host, 993) as im:
            im.login(van, wachtwoord)
            bestaand = {r.decode().split(' "/" ')[-1].strip('"')
                        for r in (im.list()[1] or [])}
            map_ = CONCEPTMAP if CONCEPTMAP in bestaand else "Drafts"
            im.append(f'"{map_}"', "\\Draft", None, msg.as_bytes())
        print(f"  ✎ concept klaargezet voor {lead['email']}")
        _meld_concept_klaar(lead, msg["Subject"], kern, bron)
        # De voorgestelde tekst bewaren. Zonder dit valt later niet te zien wát
        # Daniel eraan veranderd heeft, en dan leert dit systeem nooit iets.
        _onthoud_concept(lead["email"].lower(), msg.get_content())
        return True
    except Exception as e:  # noqa: BLE001 — geen concept is vervelend, niet fataal
        print(f"  (concept niet klaargezet: {e})")
        return False


# ── Nooit twee keer hetzelfde seintje ────────────────────────────────────────
# WAAROM DIT ER IS (31-08-2026). Daniel: "nooit meer dubbele mails of dubbele
# meldingen dat een concept klaar staat". Elk seintje ging tot nu toe blind de
# deur uit. Werd dezelfde ronde twee keer gedraaid — een afgekapte beurt, een
# herstart van de server, een handmatig commando — dan lag hetzelfde seintje er
# twee keer, over hetzelfde concept.
#
# De administratie is hier de verkeerde plek voor: die lag op 31-08 juist plat.
# Het bewijs staat daarom waar het altijd staat in dit systeem — in de postbus
# zelf. Elk seintje krijgt een eigen kenmerk mee en een kopie in de meldingenmap;
# voordat er een nieuw seintje uitgaat, wordt op dat kenmerk gezocht.
MELDKOP = "X-Omnivaleur-Melding"
MELDING_DAGEN = 14


def _meldsleutel(*delen: str) -> str:
    ruw = "|".join((d or "").strip().lower() for d in delen)
    return hashlib.sha1(ruw.encode("utf-8", "replace")).hexdigest()[:16]


def _al_gemeld(sleutel: str) -> bool:
    """Is er over precies dit al een seintje geweest?"""
    host, van = os.environ.get("IMAP_HOST"), os.environ.get("MAIL_USER")
    wachtwoord = os.environ.get("MAIL_PASS")
    if not (host and van and wachtwoord and sleutel):
        return False
    try:
        with imaplib.IMAP4_SSL(host, 993) as im:
            im.login(van, wachtwoord)
            if im.select(f'"{ALARM_MAP}"', readonly=True)[0] != "OK":
                return False
            _, d = im.search(None, f'(SINCE {_sinds(MELDING_DAGEN)} '
                                   f'HEADER "{MELDKOP}" "{sleutel}")')
            return bool((d[0] or b"").split())
    except Exception as e:  # noqa: BLE001 — niet kunnen kijken is geen bewijs
        print(f"  (kon niet nakijken of dit al gemeld is: {e})")
        return False


def _seintje(msg: EmailMessage, sleutel: str, wat: str) -> None:
    """Eén seintje versturen én archiveren, hooguit één keer per kenmerk."""
    host, van = os.environ.get("MAIL_HOST"), os.environ.get("MAIL_USER")
    if not (host and van and ALARM_NAAR):
        return
    if _al_gemeld(sleutel):
        print(f"  ⊘ seintje '{wat}' overgeslagen: al eerder gemeld")
        return
    msg[MELDKOP] = sleutel
    try:
        with _postbode(van, host) as stuur:
            stuur(msg)
    except Exception as e:  # noqa: BLE001 — een mislukt seintje mag nooit iets blokkeren
        print(f"  (seintje '{wat}' niet verstuurd: {e})")
        return
    # De kopie is wat de volgende ronde terugvindt. Zonder deze regel werkt de
    # controle hierboven niet en zijn we terug bij dubbele meldingen.
    _archiveer(msg)


def _leg_mailboxstand_vast() -> None:
    """Schrijf op wat er in Concepten en in Verzonden staat.

    WAAROM DIT ER IS (31-08-2026). Daniel vroeg de developer te kijken wat er
    verzonden is en wat er in concept staat, en of dat nog klopt. Dat kon niet:
    de mailwachtwoorden staan alleen op Railway, dus vanaf een ontwikkelmachine
    is de postbus onzichtbaar. Het gevolg was erger dan lastig — de developer
    gaf een statusbeeld op basis van de storingenlijst alleen, en dat beeld was
    aantoonbaar fout (zeventien "openstaande" meldingen van Zilverwebsite die
    allang waren afgehandeld).

    De wachtwoorden hierheen kopiëren zou het oplossen en tegelijk een tweede
    plek maken waar ze kunnen weglekken. Dit doet het andersom: de agent draait
    tóch al elke tien minuten mét die toegang, en legt hier neer wát hij ziet.
    Iedereen die bij de administratie kan, kan daarna de postbus lezen zonder
    één wachtwoord te kennen.

    Bewust ZONDER berichtinhoud: alleen aan wie, waarover en wanneer. Genoeg om
    te weten of een antwoord al bestaat, te weinig om klantpost te lekken naar
    een plek die daar niet voor bedoeld is.
    """
    host, gebruiker = os.environ.get("IMAP_HOST"), os.environ.get("MAIL_USER")
    wachtwoord = os.environ.get("MAIL_PASS")
    if not (host and gebruiker and wachtwoord):
        return

    concepten: list[dict] = []
    with imaplib.IMAP4_SSL(host, 993) as imap:
        imap.login(gebruiker, wachtwoord)
        bestaand = {r.decode().split(' "/" ')[-1].strip('"')
                    for r in (imap.list()[1] or [])}
        for map_ in (CONCEPTMAP, "Drafts"):
            if map_ not in bestaand:
                continue
            imap.select(f'"{map_}"', readonly=True)
            _, d = imap.search(None, "ALL")
            for kop in _koppen_in_bulk(imap, (d[0] or b"").split()).values():
                concepten.append({
                    "map": map_,
                    "aan": _leesbaar(kop.get("To")),
                    "onderwerp": _leesbaar(kop.get("Subject")),
                    "datum": _leesbaar(kop.get("Date")),
                })

    # `op` is een tijdstempel in seconden; als tekst is het voor een mens (en
    # voor de developer die dit later leest) meteen te plaatsen.
    verzonden = [{"aan": m.get("adres") or m.get("naar"),
                  "op": datetime.fromtimestamp(m["op"]).isoformat(timespec="minutes")
                        if m.get("op") else None}
                 for m in _verzonden_lezen()[-120:]]

    import mail_analyse
    mail_analyse._schrijf("mailbox_stand", {
        "bijgewerkt": datetime.now().isoformat(timespec="seconds"),
        "concepten": concepten,
        "verzonden_recent": verzonden,
    })
    print(f"  mailboxstand vastgelegd: {len(concepten)} concept(en), "
          f"{len(verzonden)} verzonden")


def _samenwerking(adres: str, bron: str) -> tuple[str, str]:
    """Wie eraan gewerkt heeft, en WAT die twee samen hebben gedaan.

    WAAROM DIT ER IS (31-08-2026). Daniel: "het gaat mij echt om de samenwerking
    mail-agent - claude code, en dat er dan een mail naar mij gestuurd wordt met
    wat er dan gedaan is door deze 2 en dat ze samen een concept voor me hebben
    klaargezet."

    Er stonden drie losse seintjes: de klantenservice die de developer aan het
    werk zet, de developer die terugmeldt, en het concept dat klaarligt. Drie
    mails over één ding, en geen van drieën vertelde het verhaal. Dit levert de
    regels die in dat ene seintje het hele rondje laten zien: wat de klant
    meldde, wat de developer eraan deed, en dat het antwoord nu klaarligt.
    """
    try:
        import mail_analyse
        gedaan = [
            f"  {sleutel}\n"
            f"    de klant meldde:  {(s.get('omschrijving') or '').strip()[:200]}\n"
            f"    de developer fixte: {(s.get('uitleg') or '').strip()[:200]}"
            for sleutel, s in (mail_analyse.bugs() or {}).items()
            if adres in (s.get("melders") or []) and s.get("status") == "opgelost"
            and s.get("uitleg")
        ]
    except Exception:  # noqa: BLE001 — zonder dit verhaal nog steeds een seintje
        return bron, ""
    if not gedaan:
        return bron, ""
    return "klantenservice + developer", (
        "Wat de klantenservice en de developer hier samen aan gedaan hebben:\n\n"
        + "\n\n".join(gedaan[:4])
        + "\n\nDe developer heeft dat gerepareerd en teruggemeld; de "
          "klantenservice heeft daar het antwoord hieronder van gemaakt.\n\n")


def _meld_concept_klaar(lead: dict, onderwerp: str, tekst: str,
                        bron: str = "klantenservice") -> None:
    adres = (lead.get("email") or "").lower()
    if not adres:
        return
    van = os.environ.get("MAIL_USER")
    if not van:
        return
    bron, samenwerking = _samenwerking(adres, bron)
    msg = EmailMessage()
    msg["From"] = f"Klantenservice <{van}>"
    msg["To"] = ", ".join(ALARM_NAAR)
    msg["Subject"] = f"Klaar om te versturen: {_bedrijfsnaam(lead) or adres}"
    # Ligt er nog een ouder concept voor dezelfde persoon, dan moet dat erbij:
    # het gaat over een bericht dat inmiddels is ingehaald, en het staat eronder
    # in de map. Zonder deze regel is de kans groot dat het verkeerde de deur
    # uit gaat.
    dubbel = ("\nLET OP: er ligt ook nog een OUDER concept voor deze persoon, over "
              "een bericht dat hij daarna heeft ingehaald. Dit hier is de nieuwe; "
              "de oude kun je weggooien.\n"
              if adres in _ACHTERHAALD_CONCEPT else "")
    msg.set_content(
        f"Er ligt een concept klaar in je conceptenmap.\n{dubbel}\n"
        f"Aan:        {adres}\n"
        f"Onderwerp:  {onderwerp}\n"
        f"Geschreven: {bron}\n\n"
        f"{samenwerking}"
        f"--- het concept ---\n{(tekst or '').strip()[:1500]}\n--- einde ---\n\n"
        f"Nalezen en versturen; aanpassen mag, dan leer ik daarvan.\n")
    _seintje(msg, _meldsleutel("concept", adres, _kern_tekst(tekst)), "concept klaar")


def _alarm(lead: dict, onderwerp: str, body: str) -> None:
    """Een seintje naar Daniel zelf. De machine draait onbewaakt; zonder dit zou
    hij elke dag in de postbus moeten kijken of er toevallig iemand geantwoord
    heeft, en dat is precies wat hij niet wil."""
    host, van = os.environ.get("MAIL_HOST"), os.environ.get("MAIL_USER")
    wachtwoord = os.environ.get("MAIL_PASS")
    if not (host and van and wachtwoord and ALARM_NAAR):
        return
    naam = _bedrijfsnaam(lead)
    msg = EmailMessage()
    msg["From"] = f"Leadmachine <{van}>"
    msg["To"] = ", ".join(ALARM_NAAR)
    msg["Subject"] = f"Reactie van {naam}"
    msg.set_content(
        f"{naam} heeft geantwoord op je koude mail.\n\n"
        f"Van:       {lead['email']}\n"
        f"Onderwerp: {onderwerp}\n"
        f"Bedrijf:   {lead.get('ads') or '?'} advertenties"
        f"{', webshop ' + lead['site'] if lead.get('site') else ''}\n"
        f"Notion:    {lead.get('ig_url')}\n\n"
        f"--- begin van het bericht ---\n{body[:1200].strip()}\n"
        f"--- einde ---\n\n"
        f"Antwoord vanuit {van}. Deze lead krijgt geen opvolgmails meer.\n")
    try:
        with _postbode(van, host) as stuur:
            stuur(msg)
        print(f"  ↳ seintje gestuurd naar {', '.join(ALARM_NAAR)}")
        _archiveer(msg)
    except Exception as e:  # noqa: BLE001 — een mislukt seintje mag niets blokkeren
        print(f"  (seintje niet verstuurd: {e})")


def _archiveer(msg: EmailMessage) -> None:
    """Kopie in de Zoho-map leggen, gelezen gemarkeerd. Dit gebeurt via IMAP en
    niet met een Zoho-filterregel, zodat het meeverhuist met het script en niet
    stilletjes kapot kan gaan als iemand in de instellingen iets omzet."""
    host, gebruiker = os.environ.get("IMAP_HOST"), os.environ.get("MAIL_USER")
    wachtwoord = os.environ.get("MAIL_PASS")
    if not (host and gebruiker and wachtwoord):
        return
    try:
        with imaplib.IMAP4_SSL(host, 993) as imap:
            imap.login(gebruiker, wachtwoord)
            imap.append(f'"{ALARM_MAP}"', "\\Seen", None, msg.as_bytes())
    except Exception as e:  # noqa: BLE001 — archiveren mag nooit iets blokkeren
        print(f"  (kopie niet in {ALARM_MAP} gezet: {e})")


# Wanneer Daniel gestoord mag worden. Onder deze grens is een wachtend concept
# gewoon werk dat er ligt; erboven wordt het een stapel die hij niet meer
# overziet, en dan is stilzwijgen erger dan een mailtje. Hooguit één keer per dag,
# anders wordt het signaal zelf de ruis.
STAPEL_GRENS = 5


def _stapel_melden(plan: dict) -> None:
    """Eén bericht als er te veel concepten liggen te wachten."""
    aantal, namen = _concepten_tellen()
    if aantal < STAPEL_GRENS:
        plan.pop("stapel_gemeld", None)
        return
    vandaag = datetime.now().strftime("%Y-%m-%d")
    if plan.get("stapel_gemeld") == vandaag:
        return
    host, van = os.environ.get("MAIL_HOST"), os.environ.get("MAIL_USER")
    wachtwoord = os.environ.get("MAIL_PASS")
    if not (host and van and wachtwoord):
        return
    bericht = EmailMessage()
    bericht["From"] = f"Leadmachine <{van}>"
    bericht["To"] = "danieldekoning66@gmail.com"
    bericht["Subject"] = f"{aantal} conceptmails wachten op je"
    bericht["Date"] = formatdate(localtime=True)
    bericht.set_content(
        f"Er liggen {aantal} concepten klaar in je postbus:\n\n"
        + "\n".join(f"  - {n}" for n in namen[:15])
        + "\n\nAllemaal antwoorden op mensen die iets van je willen. "
          "Lezen, aanpassen waar nodig, versturen.\n")
    try:
        with _postbode(van, host) as stuur:
            stuur(bericht)
        plan["stapel_gemeld"] = vandaag
        _save_plan(plan)
        print(f"{datetime.now():%d-%m %H:%M} — {aantal} wachtende concepten gemeld")
    except Exception as e:  # noqa: BLE001
        print(f"  (stapelmelding niet verstuurd: {e})")


# WAAROM EEN WEGGEGOOID CONCEPT EEN TWEEDE KANS KRIJGT (31-08-2026).
#
# Daniel gooide het concept voor vintagegamestore@hotmail.com weg omdat het niet
# deugde — het zei "dat zoek ik uit" over iets wat gewoon in de code staat — en
# verwachtte dat de volgende beurt een beter concept zou neerleggen. Dat gebeurde
# niet. In de administratie stond `laatste_inkomend` op de tijd van zijn bericht,
# en de regel daaronder is "dit bericht is al gedaan". Weggooien haalt dat niet
# weg. Voor die klant was het gesprek daarmee stil, voorgoed.
#
# Weggooien betekent niet "laat deze klant maar zitten", het betekent "dit
# antwoord niet". Daarom: is het concept uit de map verdwenen en heeft Daniel
# daarna zelf niets gestuurd, dan mag er nog één komen. Precies één — anders
# staat er elke tien minuten een nieuwe, en dan wordt weggooien dweilen.
_CONCEPT_ONTVANGERS: list | None = []


def _concept_verdwenen(adres: str) -> bool:
    """Ligt er voor deze persoon GEEN concept meer? Bij twijfel: False.

    De postbus wordt één keer per beurt bevraagd; binnen een beurt verandert er
    niets aan wat er ligt behalve door onszelf.
    """
    global _CONCEPT_ONTVANGERS
    if _CONCEPT_ONTVANGERS == []:
        _CONCEPT_ONTVANGERS = _concept_ontvangers()
    if _CONCEPT_ONTVANGERS is None:      # postbus zweeg — niets aannemen
        return False
    adres = (adres or "").lower()
    if not adres:
        return False
    stam = adres.split("@")[-1].split(".")[0].replace("-online", "")
    for naam in _CONCEPT_ONTVANGERS:
        ander = (parseaddr(_leesbaar(naam))[1] or "").lower()
        if not ander:
            continue
        # Zelfde huis, ander adres telt ook als "er ligt al iets".
        if ander == adres or (len(stam) >= 5 and stam in ander.split("@")[-1]):
            return False
    return True


def _concept_ontvangers() -> list[str] | None:
    """Voor wie er een concept klaarligt. None = de postbus zei het niet.

    Dat onderscheid is de hele reden dat deze functie bestaat naast
    `_concepten_tellen`. "Er ligt niets" en "ik kon niet kijken" zien er in een
    lege lijst hetzelfde uit, en op dat verschil hangt hieronder de vraag of we
    een concept opnieuw mogen maken. Bij twijfel doen we niets.
    """
    host, gebruiker = os.environ.get("IMAP_HOST"), os.environ.get("MAIL_USER")
    wachtwoord = os.environ.get("MAIL_PASS")
    if not (host and gebruiker and wachtwoord):
        return None
    namen: list[str] = []
    try:
        with imaplib.IMAP4_SSL(host, 993) as imap:
            imap.login(gebruiker, wachtwoord)
            bestaand = {r.decode().split(' "/" ')[-1].strip('"')
                        for r in (imap.list()[1] or [])}
            map_ = CONCEPTMAP if CONCEPTMAP in bestaand else "Drafts"
            imap.select(f'"{map_}"', readonly=True)
            _, d = imap.search(None, "ALL")
            # In één keer ophalen, net als het slot hierboven: bij dertig
            # wachtende concepten scheelt dat dertig heen-en-weertjes.
            for kop in _koppen_in_bulk(imap, (d[0] or b"").split()).values():
                namen.append(_leesbaar(kop.get("To", "")) or "?")
    except Exception as e:  # noqa: BLE001
        print(f"  (concepten niet geteld: {e})")
        return None
    return namen


def _concepten_tellen() -> tuple[int, list[str]]:
    """Hoeveel concepten liggen er, en voor wie."""
    namen = _concept_ontvangers()
    return (len(namen), namen) if namen is not None else (0, [])


CONCEPT_VERVAL_DAGEN = 21  # ruim voorbij de laatste opvolgtermijn (7 dagen)


def _ruim_concepten_op() -> int:
    """Weggooien wat niet meer nodig is.

    Twee dingen gingen hier mis, allebei zichtbaar op 17-08-2026:
      1. Een concept dat via IMAP is neergelegd hoort niet bij Zoho's eigen
         conceptenadministratie. Druk je op verzenden, dan gaat de mail wél weg
         maar blijft het concept staan.
      2. Erger: er werden concepten neergelegd voor gesprekken die allang
         beantwoord waren, waardoor het leek alsof er werk lag dat er niet was.

    De regel is daarom niet "is het concept ouder dan de laatste mail", maar het
    enige dat echt telt: is er NA het klaarzetten een mail naar dat adres gegaan?
    Zo ja, dan is dit voorstel verstuurd of ingehaald en mag het weg."""
    host, gebruiker = os.environ.get("IMAP_HOST"), os.environ.get("MAIL_USER")
    wachtwoord = os.environ.get("MAIL_PASS")
    if not (host and gebruiker and wachtwoord):
        return 0
    weg = 0
    try:
        with imaplib.IMAP4_SSL(host, 993) as imap:
            imap.login(gebruiker, wachtwoord)
            bestaand = {r.decode().split(' "/" ')[-1].strip('"')
                        for r in (imap.list()[1] or [])}
            map_ = CONCEPTMAP if CONCEPTMAP in bestaand else "Drafts"

            def _tijden(mappen, veld):
                """Laatste tijdstip per adres, in seconden sinds 1970 — koppen
                dragen een tijdzone, dus nooit naïef vergelijken."""
                uit: dict[str, float] = {}
                for m_ in mappen:
                    if imap.select(f'"{m_}"', readonly=True)[0] != "OK":
                        continue
                    _, d = imap.search(None, f"(SINCE {_sinds(CONCEPT_VERVAL_DAGEN + 7)})")
                    for msg in _koppen_in_bulk(imap, (d[0] or b"").split()).values():
                        adres = parseaddr(msg.get(veld, ""))[1].lower()
                        try:
                            ts = parsedate_to_datetime(msg.get("Date", "")).timestamp()
                        except Exception:  # noqa: BLE001
                            continue
                        if adres and (adres not in uit or ts > uit[adres]):
                            uit[adres] = ts
                return uit

            verstuurd = _tijden(["Verzonden"], "To")

            imap.select(f'"{map_}"')
            _, d = imap.uid("search", None, "ALL")
            uids = (d[0] or b"").split()
            # Per adres hoort er hooguit één concept te liggen. Bij het opnieuw
            # klaarzetten kon er een tweede bijkomen, en twee voorstellen voor
            # dezelfde persoon is geen keuze maar verwarring.
            gezien: dict[str, bytes] = {}
            dubbel: set[bytes] = set()
            for uid in uids:
                _, r = imap.uid("fetch", uid, "(BODY.PEEK[HEADER])")
                if not r or not r[0]:
                    continue
                a = parseaddr(email.message_from_bytes(r[0][1]).get("To", ""))[1].lower()
                if not a:
                    continue
                if a in gezien:
                    dubbel.add(gezien[a])       # de oudere gaat weg
                gezien[a] = uid

            for uid in uids:
                _, ruw = imap.uid("fetch", uid, "(BODY.PEEK[HEADER])")
                if not ruw or not ruw[0]:
                    continue
                msg = email.message_from_bytes(ruw[0][1])
                adres = parseaddr(msg.get("To", "")) [1].lower()
                if not adres:
                    continue
                # Wanneer is dit concept neergelegd? Eigen Date-kop als die er is,
                # anders wat de server noteerde. Alles in seconden sinds 1970:
                # koppen dragen een tijdzone, INTERNALDATE komt lokaal terug, en
                # die twee naïef vergelijken gaf eerder een verschil van twee uur.
                gemaakt = None
                try:
                    gemaakt = parsedate_to_datetime(msg.get("Date", "")).timestamp()
                except Exception:  # noqa: BLE001
                    pass
                if gemaakt is None:
                    _, meta = imap.uid("fetch", uid, "(INTERNALDATE)")
                    intern = imaplib.Internaldate2tuple(meta[0] if meta and meta[0] else b"")
                    gemaakt = time.mktime(intern) if intern else None
                if gemaakt is None:
                    continue
                if uid in dubbel:
                    imap.uid("store", uid, "+FLAGS", "(\\Deleted)")
                    weg += 1
                    continue
                # ALLEEN weggooien als er ná het concept een mail is uitgegaan.
                #
                # Eerst stond hier "hebben wij na hun laatste bericht geantwoord",
                # en dat was fout: een concept dat ik bewust later klaarzet als
                # vervolg op een gesprek dat allang beantwoord is, werd dan binnen
                # een half uur opgeruimd. Dat gebeurde ook — een vervolgmail
                # verdween terwijl Daniel hem zat te lezen.
                #
                # Wat telt is niet of het gesprek "open" staat, maar of dit
                # voorstel nog ergens toe dient. Is er na het klaarzetten iets
                # naar dat adres gegaan, dan is het verstuurd of ingehaald.
                ons = verstuurd.get(adres)
                if ons is not None and ons > gemaakt:
                    # Zoho wil de vlag tussen haakjes; zonder geeft hij BAD.
                    imap.uid("store", uid, "+FLAGS", "(\\Deleted)")
                    weg += 1
                    continue
                # Geen vervanging, geen verzonden mail erna — maar wel al
                # weken oud. Dat is voorbij elk opvolgmoment (3 en 7 dagen),
                # dus een voorstel dat zo lang blijft liggen wordt niet meer
                # opgepakt en is alleen nog ruis in de Concepten-map.
                if gemaakt < (time.time() - CONCEPT_VERVAL_DAGEN * 86400):
                    imap.uid("store", uid, "+FLAGS", "(\\Deleted)")
                    weg += 1
            if weg:
                imap.expunge()
    except Exception as e:  # noqa: BLE001 — opruimen mag nooit het mailen stoppen
        print(f"  (concepten niet opgeruimd: {e})")
    return weg


def _opruimen(state: dict) -> None:
    """Het postvak op orde houden, elke beurt opnieuw.

    De regel is simpel: in POSTVAK IN blijft alleen staan wat nog een antwoord van
    Daniel nodig heeft. Ontvangstbevestigingen, bounces en systeemmail gaan naar
    Automatisch; wie hij al beantwoord heeft gaat naar Beantwoord. Er wordt nooit
    iets weggegooid, alleen verplaatst."""
    host, gebruiker = os.environ.get("IMAP_HOST"), os.environ.get("MAIL_USER")
    wachtwoord = os.environ.get("MAIL_PASS")
    if not (host and gebruiker and wachtwoord):
        return
    verplaatst = {MAP_AUTOMATISCH: 0, MAP_BEANTWOORD: 0}
    try:
        with imaplib.IMAP4_SSL(host, 993) as imap:
            imap.login(gebruiker, wachtwoord)
            bestaand = {r.decode().split(' "/" ')[-1].strip('"')
                        for r in (imap.list()[1] or [])}
            for map_ in (MAP_AUTOMATISCH, MAP_BEANTWOORD, ALARM_MAP):
                if map_ not in bestaand:
                    try:
                        imap.create(f'"{map_}"')
                    except imaplib.IMAP4.error:
                        pass          # bestond toch al

            beantwoord_na = _antwoorden_van_daniel(imap, gebruiker)
            terug = 0

            # Op UID werken, niet op volgnummer: zodra je een bericht als
            # verwijderd markeert schuiven de volgnummers op en wijst het
            # volgende nummer naar niets meer.
            imap.select("INBOX")
            _, data = imap.uid("search", None, "ALL")
            for uid, ruw in _uid_berichten_in_bulk(imap, (data[0] or b"").split()).items():
                msg = email.message_from_bytes(ruw)
                afzender = parseaddr(msg.get("From", ""))[1].lower()
                doel = _waar_hoort_dit(msg, afzender, state, beantwoord_na)
                if not doel:
                    continue
                imap.uid("copy", uid, f'"{doel}"')
                imap.uid("store", uid, "+FLAGS", "(\\Deleted)")
                verplaatst[doel] += 1
            imap.expunge()

            # EN WEER TERUG. Het opbergen werkte maar één kant op: een bericht dat
            # ooit ten onrechte in Beantwoord belandde, bleef daar voorgoed staan
            # en was daarmee uit Daniels postvak IN verdwenen. Gemeten geval
            # 18-08-2026: Egberts vraag van 23:19 stond in Beantwoord terwijl er
            # nooit een antwoord op was gegaan.
            #
            # De regel is dezelfde als hierboven, alleen omgekeerd: schreven zij
            # het laatst, dan hoort het bericht in het postvak IN te staan, waar
            # Daniel het ziet.
            imap.select(f'"{MAP_BEANTWOORD}"')
            _, data = imap.uid("search", None, "ALL")
            for uid, ruw in _uid_berichten_in_bulk(imap, (data[0] or b"").split()).items():
                msg = email.message_from_bytes(ruw)
                afzender = parseaddr(msg.get("From", ""))[1].lower()
                if not afzender or SYSTEEM_AFZENDER.search(afzender):
                    continue
                try:
                    binnen = parsedate_to_datetime(msg.get("Date", "")).timestamp()
                except Exception:  # noqa: BLE001
                    continue
                beantwoord_op = beantwoord_na.get(afzender)
                if beantwoord_op and beantwoord_op > binnen:
                    continue                      # terecht beantwoord, laat staan
                if _wij_spraken_het_laatst(afzender, binnen, beantwoord_na):
                    continue                      # ander adres, zelfde bedrijf
                imap.uid("copy", uid, "INBOX")
                imap.uid("store", uid, "+FLAGS", "(\\Deleted)")
                terug += 1
            imap.expunge()
    except Exception as e:  # noqa: BLE001 — opruimen mag nooit het mailen stoppen
        print(f"  (postvak niet opgeruimd: {e})")
        return
    if any(verplaatst.values()) or terug:
        print(f"  postvak opgeruimd: {verplaatst[MAP_AUTOMATISCH]} naar "
              f"{MAP_AUTOMATISCH}, {verplaatst[MAP_BEANTWOORD]} naar "
              f"{MAP_BEANTWOORD}, {terug} terug naar postvak IN")


def _verzonden_tekst(imap, adres: str) -> str | None:
    """De laatste mail die Daniel zelf naar dit adres stuurde, als platte tekst."""
    try:
        imap.select('"Verzonden"', readonly=True)
        _, d = imap.search(None, f'(TO "{adres}")')
        nums = (d[0] or b"").split()
        if not nums:
            return None
        _, ruw = imap.fetch(nums[-1], "(RFC822)")
        if not ruw or not ruw[0]:
            return None
        msg = email.message_from_bytes(ruw[0][1])
        return _platte_tekst(msg)
    except Exception:  # noqa: BLE001 — leren mag nooit iets breken
        return None


def _laatste_verzonden_bericht(imap, adres: str) -> dict | None:
    """Zelfde bericht als _verzonden_tekst, maar dan met de koppen erbij: Subject,
    Message-ID en References. Nodig om een opvolging in DEZELFDE DRAAD te zetten
    (zie _warme_opvolging) — reageren op het laatste bericht is precies het punt,
    niet een losse nieuwe mail die toevallig hetzelfde onderwerp heeft."""
    try:
        imap.select('"Verzonden"', readonly=True)
        _, d = imap.search(None, f'(TO "{adres}")')
        nums = (d[0] or b"").split()
        if not nums:
            return None
        _, ruw = imap.fetch(nums[-1], "(RFC822)")
        if not ruw or not ruw[0]:
            return None
        msg = email.message_from_bytes(ruw[0][1])
        return {
            "Subject": str(msg.get("Subject", "")),
            "Message-ID": _leesbaar(msg.get("Message-ID")),
            "References": _leesbaar(msg.get("References")),
            "From": str(msg.get("From", "")),
            "Date": str(msg.get("Date", "")),
            "tekst": _platte_tekst(msg),
        }
    except Exception:  # noqa: BLE001 — leren mag nooit iets breken
        return None


def _antwoorden_van_daniel(imap, gebruiker: str) -> dict[str, float]:
    """Per adres het TIJDSTIP van Daniels laatste eigen antwoord, in seconden
    sinds 1970.

    Alleen berichten die hij zelf heeft getypt tellen: de koude mails komen uit
    dit script en die staan al in de administratie.

    Let op de vergelijking. Hier stonden eerst de ruwe datumkoppen, vergeleken
    met > op tekst — "Mon, 17 Aug" is alfabetisch groter dan "Tue, 18 Aug", dus
    dat gaf regelmatig de verkeerde als laatste."""
    laatste: dict[str, float] = {}
    imap.select('"Verzonden"')
    _, data = imap.search(None, f"(SINCE {_sinds(LAATST_DAGEN)})")
    for msg in _koppen_in_bulk(imap, (data[0] or b"").split()).values():
        ontvanger = parseaddr(msg.get("To", ""))[1].lower()
        onderwerp = str(msg.get("Subject", ""))
        # Alleen echte reacties: die beginnen met Re:. De koude mails niet.
        if ontvanger and onderwerp.lower().startswith("re:"):
            try:
                ts = parsedate_to_datetime(msg.get("Date", "")).timestamp()
            except Exception:  # noqa: BLE001
                continue
            if ts > laatste.get(ontvanger, 0):
                laatste[ontvanger] = ts
    return laatste


def _waar_hoort_dit(msg, afzender: str, state: dict,
                    beantwoord_na: dict[str, float]) -> str | None:
    onderwerp = str(msg.get("Subject", ""))
    if SYSTEEM_AFZENDER.search(afzender) or BOUNCE_AFZENDERS.search(afzender):
        return MAP_AUTOMATISCH
    st = state.get(afzender)
    if st and st.get("auto_antwoord") and not st.get("beantwoord"):
        return MAP_AUTOMATISCH
    if AUTO_ONDERWERP.match(onderwerp.replace("Re:", "").strip()):
        return MAP_AUTOMATISCH
    # Beantwoord = Daniel heeft ná DIT bericht geantwoord. Niet: hij heeft ooit
    # in deze draad geantwoord.
    #
    # Dat verschil kostte bijna een klant. Zilverwebsite stuurde 's ochtends twee
    # nieuwe vragen; omdat Daniel de dag ervoor in dezelfde draad had geantwoord,
    # werden ze binnen een half uur naar Beantwoord verplaatst. Ze verdwenen dus
    # uit zijn postvak IN én uit het zicht van deze machine, en er kwam geen
    # concept. Een bericht dat nieuwer is dan jouw laatste antwoord wacht per
    # definitie nog op je.
    try:
        binnen = parsedate_to_datetime(msg.get("Date", "")).timestamp()
    except Exception:  # noqa: BLE001 — geen leesbare datum: laat staan, veiliger
        return None
    beantwoord_op = beantwoord_na.get(afzender)
    if beantwoord_op and beantwoord_op > binnen:
        return MAP_BEANTWOORD
    return None            # nog onbeantwoord: laat staan waar Daniel het ziet


def _ontHtml(rauw: str) -> str:
    """HTML naar leesbare tekst. Nodig omdat lang niet elke mail een platte
    versie meestuurt: zonder dit belandde de kale opmaakcode ("<div dir=auto>")
    als citaat onder het concept, en dat leest als een kapotte mail."""
    t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", rauw)
    t = re.sub(r"(?i)<br\s*/?>", "\n", t)
    t = re.sub(r"(?i)</(p|div|tr|li|h[1-6]|blockquote)\s*>", "\n", t)
    t = re.sub(r"(?s)<[^>]+>", "", t)
    t = unescape(t)
    t = t.replace("\xa0", " ")
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n\s*\n\s*\n+", "\n\n", t)
    return "\n".join(r.rstrip() for r in t.splitlines()).strip()


def _deel_tekst(deel) -> str:
    try:
        return deel.get_payload(decode=True).decode(
            deel.get_content_charset() or "utf-8", "replace")
    except Exception:  # noqa: BLE001
        return ""


def _platte_tekst(msg) -> str:
    if not msg.is_multipart():
        rauw = _deel_tekst(msg)
        return _ontHtml(rauw) if msg.get_content_type() == "text/html" else rauw
    html = ""
    for deel in msg.walk():
        if deel.get_content_maintype() == "multipart":
            continue
        soort = deel.get_content_type()
        if soort == "text/plain":
            tekst = _deel_tekst(deel)
            if tekst.strip():
                return tekst
        elif soort == "text/html" and not html:
            html = _deel_tekst(deel)
    return _ontHtml(html) if html else ""


# --------------------------------------------------------------------- tick


def _tijdstippen(n: int) -> list[str]:
    """n willekeurige verzendmomenten binnen kantoortijd, met minstens MIN_GAT
    minuten ertussen. Vijftien mails achter elkaar om negen uur 's ochtends is
    het patroon van een mailing; verspreid over de dag is het patroon van iemand
    die tussen het werk door mailt."""
    (h1, m1), (h2, m2) = VENSTER
    vroeg, laat = h1 * 60 + m1, h2 * 60 + m2
    gekozen: list[int] = []
    for _ in range(4000):
        if len(gekozen) >= n:
            break
        kandidaat = random.randint(vroeg, laat)
        if all(abs(kandidaat - t) >= MIN_GAT for t in gekozen):
            gekozen.append(kandidaat)
    return [f"{t // 60:02d}:{t % 60:02d}" for t in sorted(gekozen)]


def _dagplan(state: dict, override: int) -> dict:
    """Het rooster van vandaag. Wordt één keer per dag gemaakt en daarna alleen
    nog afgevinkt, zodat een herstart niet ineens alles opnieuw inplant."""
    plan = (_db_lees("mail_plan", {}) if _supabase()
            else (json.loads(PLAN.read_text()) if PLAN.exists() else {})) or {}
    vandaag = date.today().isoformat()
    if plan.get("dag") != vandaag:
        # Wat er vandaag al met de hand is verstuurd telt mee voor het dagbudget.
        al_gedaan = sum(1 for st in state.values()
                        for v in st.get("verstuurd", []) if v["op"][:10] == vandaag)
        budget = max(0, _dagbudget(state, override) - al_gedaan)
        if date.today().weekday() == ZONDAG and not override:
            budget = 0
        # Stond de machine een hele dag stil, dan is dat hier te zien: het vorige
        # rooster is dan ouder dan gisteren. Dat gat gaat mee in het dagbericht,
        # want een stille storing merk je anders pas als je het je afvraagt.
        gemist = _gemiste_dagen(plan.get("dag"))
        plan = {"dag": vandaag, "tijden": _tijdstippen(budget), "gedaan": 0,
                "al_met_de_hand": al_gedaan, "gecheckt": False,
                "gerapporteerd": False, "wachtenden_gedaan": False,
                "gemist": gemist, "fouten": []}
        _save_plan(plan)
    return plan


def _gemiste_dagen(vorige: str | None) -> list[str]:
    if not vorige:
        return []
    dag = date.fromisoformat(vorige) + timedelta(days=1)
    gaten = []
    while dag < date.today():
        gaten.append(dag.isoformat())
        dag += timedelta(days=1)
    return gaten


def _save_plan(plan: dict) -> None:
    if _db_schrijf("mail_plan", plan):
        return
    OUT.mkdir(parents=True, exist_ok=True)
    PLAN.write_text(json.dumps(plan, indent=2, ensure_ascii=False))


def tick(args) -> None:
    """Eén beurt van de autonome stand. Bedoeld om elke tien minuten te draaien;
    hij bepaalt zelf of er nu iets moet en zwijgt als er niets te doen is.

    Alle beslissingen staan op schijf, niet in het geheugen: valt de Mac uit of
    slaapt hij een uur, dan pakt de volgende beurt het rooster gewoon weer op en
    gaat er niets dubbel de deur uit."""
    # EERSTE REGEL, VOOR ALLES. Zie MAILFLOW_GEPAUZEERD bovenaan dit bestand.
    # Bewust vóór het controleren van de afzender en vóór het lezen van de
    # administratie: een pauze die pas werkt als de rest het doet, is geen pauze.
    if MAILFLOW_GEPAUZEERD:
        print("De mailflow staat op pauze (MAILFLOW_GEPAUZEERD). Er gaat niets uit.")
        return
    # KOUDE MAIL NOOIT VIA RESEND (26-09-2026). Gemeten per lead: gmail antwoordde
    # via Zoho 14 van 38 keer, via Resend 1 van 29. Resend verbiedt koude mail en
    # hetzelfde account draagt de wachtwoord- en factuurmails van de app. De reeks
    # draait daarom bij GitHub Actions via Zoho. Staat RESEND_API_KEY in de
    # omgeving, dan zijn we op de server: dan helemaal niets doen, ook de
    # administratie niet aanraken, want twee plekken tegelijk mailen dubbel.
    if _resend_actief():
        print("Koude mail gaat nooit via Resend; de reeks draait bij GitHub Actions "
              "via Zoho. Deze beurt doet niets.")
        return

    host = _controleer_afzender()
    gebruiker = _need("MAIL_USER")
    try:
        state = _state()
    except OpslagOnbereikbaar as e:
        # DE BEURT GAAT NIET DOOR. Zonder administratie weten we niet wie er al
        # gemaild is, en dan is elke verstuurde mail een gok. Zie
        # OpslagOnbereikbaar. Wél luid melden: op 31-08-2026 lag dit een etmaal
        # stil zonder dat iemand het merkte, terwijl er vier klanten wachtten.
        print(f"!! de administratie is onbereikbaar — deze beurt gaat NIET door: {e}")
        _storingsalarm(str(e))
        return
    try:
        plan = _dagplan(state, args.per_dag)
    except OpslagOnbereikbaar as e:
        # ZELFDE SLOT ALS HIERBOVEN, MAAR DAN VOOR HET ROOSTER (18-09-2026).
        # _dagplan schrijft het nieuwe rooster meteen weg. Lukt dat schrijven niet
        # (bijvoorbeeld tijdens een Supabase-storing), dan crashte de hele beurt
        # hier ongezien — en omdat de oude "dag" in de administratie dan blijft
        # staan, denkt de VOLGENDE beurt ook weer dat het rooster ververst moet
        # worden, en loopt precies dezelfde crash zich elke tien minuten stil te
        # herhalen. Dat is hoe het rooster op 13-08-2026 is blijven hangen tot
        # 18-09-2026: geen enkele beurt kwam voorbij dit punt, en niemand kreeg
        # bericht. Nu gaat de beurt net zo min door, maar Daniel krijgt bericht.
        print(f"!! het dagrooster kon niet worden weggeschreven — deze beurt gaat NIET door: {e}")
        _storingsalarm(str(e))
        return
    nu = datetime.now().strftime("%H:%M")

    verlopen = sum(1 for t in plan["tijden"] if t <= nu)
    te_doen = min(verlopen - plan["gedaan"], args.max_per_beurt)
    boek = Leadboek()

    # Eerst kijken wat Daniel zelf heeft verstuurd, pas daarna mailen. Andersom
    # zou de machine iemand koud kunnen aanschrijven die hij een uur eerder al
    # persoonlijk had gemaild.
    if te_doen > 0:
        try:
            eigen = _eigen_mail_meenemen(state, boek)
            if eigen:
                print(f"{datetime.now():%d-%m %H:%M} — {eigen} lead(s) die je zelf "
                      f"al gemaild hebt overgenomen; die krijgen niets van de machine")
        except Exception as e:  # noqa: BLE001 — dichte inbox stopt het mailen niet
            print(f"  (verzonden map niet gelezen: {e})")
            plan.setdefault("fouten", []).append(f"verzonden map niet gelezen: {e}")
        # En de andere kant: iemand die Daniel zelf al mailde, nog vóór hij
        # terugschreef. Zie _al_gemaild_voor_het_lead_werd (Second-Buy BV,
        # 19-09-2026): zonder deze stap kon zo iemand alsnog als "koud" worden
        # gezien zodra hij pas ná het contact als lead werd binnengehaald.
        try:
            inkomend = _al_gemaild_voor_het_lead_werd(state, boek)
            if inkomend:
                print(f"{datetime.now():%d-%m %H:%M} — {inkomend} lead(s) die jou al "
                      f"hadden gemaild overgenomen; die krijgen niets van de machine")
        except Exception as e:  # noqa: BLE001 — dichte inbox stopt het mailen niet
            print(f"  (postvak in niet gelezen voor eerder contact: {e})")
            plan.setdefault("fouten", []).append(f"postvak in niet gelezen voor eerder contact: {e}")

    if te_doen > 0 and not resend_mag_versturen():
        te_doen = 0                       # lezen en concepten schrijven mag wel

    # DE TWEE DINGEN DIE DANIEL ZELF BEDIENT, STRENG GELEZEN (14-09-2026).
    # De mailteksten en het vinkje "Niet meer mailen" staan in de spreadsheet. Is
    # een van beide niet te lezen, of klopt een tekst niet, dan gaat er deze beurt
    # niets uit. Mailen met een halve tekst of zonder stoplijst is precies de fout
    # die niet terug te draaien is; de gemiste tijdstippen haalt een volgende beurt
    # vanzelf in zodra het weer klopt.
    gestopt: set[str] = set()
    if te_doen > 0:
        m = _sheets_module()
        try:
            _teksten()
            gestopt = boek.gestopt()
        except (m.TekstenFout, m.SheetsFout) as e:
            print(f"!! de spreadsheet is niet bruikbaar, er gaat deze beurt niets uit:\n{e}")
            plan.setdefault("fouten", []).append(f"niets verstuurd, spreadsheet niet bruikbaar: {e}")
            _storingsalarm(str(e), onderwerp="De mailmachine verstuurt niets",
                           uitleg="De mailmachine kan de mailteksten of de vinkjes 'Niet meer "
                                  "mailen' in de spreadsheet Omnivaleur E-mail outreach niet "
                                  "gebruiken. Daarom is er niets verstuurd. Zodra het klopt, "
                                  "haalt de machine de gemiste mails vanzelf in.")
            te_doen = 0

    if te_doen > 0:
        nieuw_mag = _nieuw_mag(state, datetime.now())
        rij = _wachtrij(state, te_doen, gestopt, nieuw_mag)
        if rij:
            print(f"{datetime.now():%d-%m %H:%M} — {len(rij)} mail(s) aan de beurt "
                  f"(rooster vandaag: {len(plan['tijden'])} stuks)")
            gedaan = _verstuur(rij, gebruiker, host, state, boek)
            plan["gedaan"] += gedaan
            _save_plan(plan)
        elif nieuw_mag:      # anders blijven de tijdstippen staan tot 10:00
            if klantenlijst_kapot:
                # Dit is precies het lek dat op 9 en 10 september twee dagen op rij
                # nul mails opleverde zonder dat het avondbericht ooit zei waarom:
                # is_klant() blokkeert dan IEDEREEN (terecht, zie is_klant), maar
                # _wachtrij() komt dan gewoon leeg terug en dat ziet er identiek uit
                # als "niemand was aan de beurt". Voortaan staat de echte reden erbij.
                plan.setdefault("fouten", []).append(
                    "klantenlijst niet te lezen, dus is_klant() behandelt iedereen "
                    f"als klant en ging er expres niets uit: {klantenlijst_kapot}")
            plan["gedaan"] = verlopen      # niemand beschikbaar: slot laten vervallen
            _save_plan(plan)

    # ALLEEN NOG DE KOUDE REEKS. Daniel, 06-09-2026: de machine schrijft geen
    # antwoorden en geen concepten meer, en er is geen klantenservicelaag meer.
    # Wat overblijft is mail 1, mail 2 en opvolgmail 3 uit vaste sjablonen, met
    # Notion-logboek. Alle AI is eruit — dat kostte tokens en dat was de reden
    # dat het API-tegoed leegliep. Wat hier nog draait is puur meelezen (geen
    # kosten): wie antwoordt of zich afmeldt valt uit de reeks, bounces stoppen.

    # Elke beurt de inbox nakijken. Zo valt iemand die antwoordt meteen uit de
    # reeks in plaats van pas de volgende dag.
    if state:
        try:
            # Veertien dagen terugkijken: elk antwoord wordt maar één keer
            # verwerkt (de administratie onthoudt dat), dus verder terugkijken
            # kost niets en vangt wél antwoorden op die binnenkwamen terwijl de
            # machine stilstond.
            nieuw, afgemeld, bounces = _check_inbox(state, boek, dagen=14)
            print(f"{datetime.now():%d-%m %H:%M} — inbox: {nieuw} antwoorden, "
                  f"{afgemeld} afmeldingen, {bounces} bounces")
        except Exception as e:  # noqa: BLE001 — een dichte inbox stopt het mailen niet
            print(f"  (inbox niet gelezen: {e})")
            plan.setdefault("fouten", []).append(f"inbox niet gelezen: {e}")
        if not plan.get("gecheckt"):
            plan["gecheckt"] = True
            _save_plan(plan)

        try:
            eigen = _jouw_antwoorden_verwerken(state, boek)
            if eigen:
                print(f"{datetime.now():%d-%m %H:%M} — {eigen} lead(s) waar jij op "
                      f"hebt geantwoord → bal bij hen")
        except Exception as e:  # noqa: BLE001 — mag de ronde niet stoppen
            print(f"  (jouw antwoorden niet gelezen: {e})")

        if resend_mag_versturen():
            try:
                video = _video_opvolging(state, boek, gebruiker, host)
                if video:
                    print(f"{datetime.now():%d-%m %H:%M} — {video} opvolging(en) na je video verstuurd")
            except Exception as e:  # noqa: BLE001 — mag de ronde niet stoppen
                print(f"  (video-opvolging niet gelukt: {e})")
                plan.setdefault("fouten", []).append(f"video-opvolging niet gelukt: {e}")

        try:
            _stapel_melden(plan)
        except Exception as e:  # noqa: BLE001
            print(f"  (stapelmelding mislukt: {e})")

        gesloten = _afsluiten_stille_leads(state, boek)
        if gesloten:
            print(f"{datetime.now():%d-%m %H:%M} — {gesloten} lead(s) afgesloten: "
                  f"geen reactie na alle opvolgmails")
        _opruimen(state)

    # Aan het eind van de dag één berichtje: wat er is gebeurd en of er iets mis
    # ging. Zolang dit elke avond binnenkomt weet Daniel dat de machine leeft.

    boek.wegschrijven()
    for fout in boek.fouten:
        regel = f"spreadsheet: {fout}"
        if regel not in plan.setdefault("fouten", []):
            plan["fouten"].append(regel)
    if boek.fouten:
        _save_plan(plan)

    if not plan.get("gerapporteerd") and nu >= "20:45":
        _dagbericht(state, plan)
        plan["gerapporteerd"] = True
        _save_plan(plan)

    boek.afsluiten()


def toon_leerlog() -> None:
    """`python3 leadgen_mail.py leren` — wat heeft Daniel aan mijn voorstellen
    veranderd? Dit is het materiaal om de sjablonen bewust bij te stellen."""
    log = _db_lees("leerlog", None)
    if log is None:
        log = _lees_leerlog_lokaal()
    aangepast = [x for x in log if x.get("aangepast")]
    print(f"{len(log)} voorstellen bewaard, {len(aangepast)} daarvan aangepast\n")
    for x in aangepast[-10:]:
        print("═" * 72)
        print(f"{x['adres']}   {x['op'][:16]}")
        print("--- mijn voorstel " + "-" * 54)
        print(_kern(x.get("voorstel", ""))[:900])
        print("--- wat jij stuurde " + "-" * 52)
        print(_kern(x.get("verstuurd", ""))[:900])
    if not aangepast:
        print("Nog niets aangepast — of er is nog geen concept verstuurd.")


def _dagbericht(state: dict, plan: dict) -> None:
    """Het avondbericht aan Daniel."""
    vandaag = date.today().isoformat()
    vandaag_uit = sum(1 for st in state.values()
                      for v in st.get("verstuurd", []) if v["op"][:10] == vandaag)
    gepland = len(plan.get("tijden", [])) + plan.get("al_met_de_hand", 0)
    totaal = sum(len(st.get("verstuurd", [])) for st in state.values())
    benaderd = len(state)
    antwoorden = sum(1 for st in state.values() if st.get("beantwoord"))
    auto = sum(1 for st in state.values() if st.get("auto_antwoord"))
    afgemeld = sum(1 for st in state.values() if st.get("afgemeld"))
    bounces = sum(1 for st in state.values() if st.get("bounce"))
    afgewezen = sum(1 for st in state.values() if st.get("afgewezen"))
    afgesloten = sum(1 for st in state.values() if st.get("afgesloten"))
    handmatig = sum(1 for st in state.values() if st.get("met_de_hand"))
    resterend = len([l for l in _leads() if l["email"].lower() not in state])

    goed = vandaag_uit >= gepland and not plan.get("gemist") and not plan.get("fouten")
    kop = "Leadmachine: alles goed" if goed else "Leadmachine: LET OP"

    regels = [
        f"Vandaag verstuurd:   {vandaag_uit} van {gepland} gepland",
        f"Totaal verstuurd:    {totaal} mails naar {benaderd} bedrijven",
        f"Echte reacties:      {antwoorden}",
        f"Automatische reacties: {auto}",
        f"Warme reacties:      {sum(1 for st in state.values() if st.get('soort') == 'warm')}",
        f"Gebruikt concurrent: {sum(1 for st in state.values() if st.get('concurrent'))}",
        f"Geen interesse:      {afgewezen}",
        f"Afmeldingen:         {afgemeld}",
        f"Bounces:             {bounces}",
        f"Doodgelopen:         {afgesloten} (alles verstuurd, nooit iets gehoord)",
        f"Zelf gemaild:        {handmatig} (door jou, buiten de machine om)",
        f"Nog in de wachtrij:  {resterend} leads",
    ]
    if plan.get("gemist"):
        regels += ["", "LET OP — de machine heeft stilgestaan op: "
                       + ", ".join(plan["gemist"])]
    if plan.get("fouten"):
        regels += ["", "Fouten vandaag:"] + [f"  {f}" for f in plan["fouten"][:10]]
    if vandaag_uit < gepland:
        regels += ["", f"Er zijn {gepland - vandaag_uit} mails niet verstuurd."]
        if not plan.get("fouten"):
            # De machine draait sinds 20-08-2026 op Railway, niet meer op de Mac —
            # dit gaf tot 11-09-2026 nog het oude, inmiddels foute vermoeden ("Mac
            # stond uit") terwijl de echte oorzaak (klantenlijst niet te lezen)
            # alleen op stdout stond, dat Daniel nooit ziet. Zonder een fout in
            # "Fouten vandaag" hierboven is de oorzaak nu echt onbekend, dus zeg dat.
            regels[-1] += (" Geen bekende oorzaak hierboven — check de Railway-logs "
                            "van vandaag voor wat er precies misging.")
    if bounces > max(3, totaal // 10):
        regels += ["", "Veel bounces. Dat is slecht voor je domein — laat de lijst "
                       "nakijken voordat je verder mailt."]

    host, van = os.environ.get("MAIL_HOST"), os.environ.get("MAIL_USER")
    wachtwoord = os.environ.get("MAIL_PASS")
    if not (host and van and wachtwoord and ALARM_NAAR):
        return
    msg = EmailMessage()
    msg["From"] = f"Leadmachine <{van}>"
    msg["To"] = ", ".join(ALARM_NAAR)
    msg["Subject"] = f"{kop} — {date.today().strftime('%d-%m-%Y')}"
    msg.set_content("\n".join(regels) + "\n")
    try:
        with _postbode(van, host) as stuur:
            stuur(msg)
        print(f"{datetime.now():%d-%m %H:%M} — dagbericht verstuurd")
        _archiveer(msg)
    except Exception as e:  # noqa: BLE001
        print(f"  (dagbericht niet verstuurd: {e})")


def overzetten(args) -> None:
    """Alles wat nu op de Mac staat naar Supabase tillen, zodat de machine ook
    zonder die Mac verder kan. Draai dit één keer bij de overstap, en opnieuw
    zodra er nieuwe leads bij komen."""
    if not _supabase():
        sys.exit("Zet SUPABASE_URL en SUPABASE_KEY in je omgeving.")
    alleen = set(getattr(args, "alleen", None) or [])
    for pad, naam in ((MP_LEADS, "mp_leads"), (TWEEDEHANDS_LEADS, "2dh_leads"),
                      (IG_LEADS, "leads"),
                      (STATE, "mail_state"), (PLAN, "mail_plan")):
        if alleen and naam not in alleen:
            continue
        if not pad.exists():
            print(f"  {naam}: niets te doen")
            continue
        inhoud = json.loads(pad.read_text())
        _db_schrijf(naam, inhoud)
        aantal = len(inhoud) if isinstance(inhoud, (list, dict)) else 1
        print(f"  {naam}: {aantal} regels overgezet")
    print("Klaar. De machine kan nu ook zonder je Mac draaien.")


# ------------------------------------------------------------------- status


def status(args) -> None:
    state, leads = _state(), _leads()
    verstuurd = sum(len(v.get("verstuurd", [])) for v in state.values())
    benaderd = len(state)
    antwoord = sum(1 for v in state.values() if v.get("beantwoord"))
    print(f"{len(leads)} leads met e-mailadres in de lijst")
    print(f"{benaderd} benaderd, {verstuurd} mails verstuurd")
    print(f"{antwoord} antwoorden "
          f"({100 * antwoord / benaderd:.0f}%)" if benaderd else "")
    print(f"{sum(1 for v in state.values() if v.get('afgemeld'))} afgemeld, "
          f"{sum(1 for v in state.values() if v.get('bounce'))} bounces")
    wacht = len(_wachtrij(state, 10 ** 6))
    print(f"{wacht} staan er nog in de wachtrij")


def abtest(args) -> None:
    """`python3 leadgen_mail.py abtest` — hoe doen versie A en B het.

    A = "handmatig overtikken kost tijd", B = "je bereikt alleen
    Marktplaats-kopers". Per versie: benaderd, geopend, beantwoord, aangemeld,
    betaald. Een adres zonder genoteerde versie kreeg versie A (B bestond nog
    niet). Aanmelden en betalen komen uit Supabase, op e-mailadres gematcht.
    """
    state = _state()
    opens = _db_lees("mail_opens", {}) or {}
    geopend = {a.lower() for a, v in opens.items() if v}

    aangemeld: set = set()
    betaald: set = set()
    verbinding = _supabase()
    if verbinding:
        import httpx
        url, sleutel = verbinding
        h = {"apikey": sleutel, "Authorization": f"Bearer {sleutel}"}
        try:
            id_van_mail = {}
            for bl in range(1, 12):
                r = httpx.get(f"{url}/auth/v1/admin/users",
                              params={"page": bl, "per_page": 200}, headers=h, timeout=25)
                r.raise_for_status()
                rij = r.json().get("users", [])
                for u in rij:
                    if u.get("email"):
                        m = u["email"].strip().lower()
                        aangemeld.add(m)
                        id_van_mail[u["id"]] = m
                if len(rij) < 200:
                    break
            r = httpx.get(f"{url}/rest/v1/subscriptions",
                          params={"select": "user_id,stripe_subscription_id"},
                          headers=h, timeout=25)
            r.raise_for_status()
            for s in r.json():
                if s.get("stripe_subscription_id") and s["user_id"] in id_van_mail:
                    betaald.add(id_van_mail[s["user_id"]])
        except Exception as e:  # noqa: BLE001
            print(f"  (Supabase niet gelezen, aanmeld/betaald blijft leeg: {e})\n")
    else:
        print("  (geen Supabase-verbinding: aanmeld/betaald blijft leeg)\n")

    groepen: dict[str, dict] = {"A": collections.Counter(), "B": collections.Counter()}
    for adres, st in state.items():
        if not st.get("verstuurd") or st.get("met_de_hand"):
            continue
        v = st.get("variant") or "A"
        if v not in groepen:
            continue
        g = groepen[v]
        g["benaderd"] += 1
        g["mails"] += len(st.get("verstuurd", []))
        if adres.lower() in geopend:
            g["geopend"] += 1
        if st.get("beantwoord"):
            g["beantwoord"] += 1
        if adres.lower() in aangemeld:
            g["aangemeld"] += 1
        if adres.lower() in betaald:
            g["betaald"] += 1

    def pct(a, b):
        return f"{100 * a / b:.0f}%" if b else "n.v.t."

    print(f"\n{'':12}{'benaderd':>10}{'mails':>8}{'geopend':>10}{'beantw.':>10}"
          f"{'aangem.':>10}{'betaald':>9}")
    for naam in ("A", "B"):
        g = groepen[naam]
        b = g["benaderd"]
        print(f"  versie {naam:<4}{b:>10}{g['mails']:>8}"
              f"{g['geopend']:>7} {pct(g['geopend'], b):>4}"
              f"{g['beantwoord']:>6} {pct(g['beantwoord'], b):>4}"
              f"{g['aangemeld']:>6} {pct(g['aangemeld'], b):>4}"
              f"{g['betaald']:>5} {pct(g['betaald'], b):>4}")
    print("\nAanhef-test (alleen leads die als 'jullie' zijn ingedeeld, sinds 17-12):")
    for vorm in ("je", "jullie"):
        rij = [s for s in state.values() if s.get("vorm_test") and s.get("vorm") == vorm]
        antw = sum(1 for s in rij if s.get("beantwoord"))
        print(f"  {vorm:<8}{len(rij):>6} benaderd{antw:>5} antwoord {pct(antw, len(rij)):>5}")

    tot = groepen["A"]["benaderd"] + groepen["B"]["benaderd"]
    print(f"\n{tot} benaderd in totaal. Geopend telt alleen mail 2 en 3 (mail 1 "
          f"draagt geen meetpixel). Antwoordpercentage is de snelste maat; "
          f"aanmelden en betalen duren weken tot maanden.")


def reacties(args) -> None:
    """`python3 leadgen_mail.py reacties` — één regel per lead die ooit
    reageerde: waar staat het gesprek, en bij wie ligt de bal nu."""
    state = _state()
    gereageerd = {a: st for a, st in state.items() if st.get("beantwoord")}
    print(f"{len(gereageerd)} leads die ooit reageerden\n")
    for adres, st in sorted(gereageerd.items(), key=lambda kv: kv[1].get("laatste", "")):
        soort = st.get("soort", "?")
        vlaggen = ", ".join(v for v in (
            "afgemeld" if st.get("afgemeld") else "",
            "afgewezen" if st.get("afgewezen") else "",
            "concurrent" if st.get("concurrent") else "",
            "bounce" if st.get("bounce") else "",
            "afgesloten" if st.get("afgesloten") else "",
            "auto-antwoord" if st.get("auto_antwoord") else "",
            f"opvolging {st.get('warm_opvolg')}x" if st.get("warm_opvolg") else "",
        ) if v)
        # Ligt de bal bij ons of bij hen? Zelfde logica als _warme_opvolging:
        # als er nooit iets teruggemaild is ná hun laatste bericht, wachten zij
        # op Daniel — anders heeft Daniel (of de machine) al gereageerd.
        bal = "bij ons" if not (st.get("afgemeld") or st.get("afgewezen")
                                or st.get("concurrent") or st.get("afgesloten")) else "afgerond"
        print(f"{adres:40} {soort:12} laatste: {st.get('laatste', '?')[:16]:16} "
              f"bal: {bal:9} {vlaggen}")


_TOEGESTANE_VLAGGEN = ("afgemeld", "afgewezen", "concurrent", "bounce", "afgesloten")


def corrigeer(args) -> None:
    """`python3 leadgen_mail.py corrigeer <adres> <vlag> <aan|uit>` — een
    verkeerd gezette vlag met de hand rechtzetten. Alleen de vlaggen die de
    machine zelf ook zet; niets anders is hiermee te wijzigen."""
    adres = args.adres.lower()
    if args.vlag not in _TOEGESTANE_VLAGGEN:
        print(f"Onbekende vlag '{args.vlag}'. Kies uit: {', '.join(_TOEGESTANE_VLAGGEN)}")
        return
    state = _state()
    if adres not in state:
        print(f"{adres} staat niet in de administratie.")
        return
    was = bool(state[adres].get(args.vlag))
    state[adres][args.vlag] = (args.waarde == "aan")
    _save_state(state)
    print(f"{adres}: {args.vlag} was {was}, is nu {state[adres][args.vlag]}")


# Herkenningspunten van de verwijderde sjabloonmail. Twee eisen tegelijk, want
# één zin alleen is te grof: Daniel schrijft zelf ook weleens "Dank voor je
# reactie". De combinatie met de vaste video-link of de vaste platformzin komt
# alleen uit het sjabloon.
_SJABLOON_OPENING = "Dank voor je reactie!"
_SJABLOON_KENMERKEN = (VIDEO, "Qua platformen:",
                       "Laat maar weten wat je ervan vindt, of als je ergens tegenaan loopt.")


def _is_sjabloonconcept(tekst: str) -> bool:
    return _SJABLOON_OPENING in tekst and any(k in tekst for k in _SJABLOON_KENMERKEN)


def sjablonen_weg(args) -> None:
    """`python3 leadgen_mail.py sjablonen-weg` — de oude standaard verkoopmails
    uit de conceptenmap halen.

    Waarom dit een apart commando is en geen automatische opruiming: het gaat om
    concepten die er al liggen en die Daniel zo zou kunnen versturen. Zolang ze
    er liggen, staan ze een goed antwoord in de weg — de machine ziet een
    bestaand concept namelijk als 'dit gesprek is al beantwoord' en schrijft er
    geen tweede naast. Weghalen is dus genoeg: de eerstvolgende ronde schrijft
    er vanzelf een echt antwoord voor.

    Al VERSTUURDE mail blijft ongemoeid en krijgt ook geen nieuw concept; wat de
    deur uit is, is uit."""
    host, gebruiker = os.environ.get("IMAP_HOST"), os.environ.get("MAIL_USER")
    wachtwoord = os.environ.get("MAIL_PASS")
    if not (host and gebruiker and wachtwoord):
        print("Geen mailtoegang (IMAP_HOST/MAIL_USER/MAIL_PASS ontbreken).")
        return
    droog = getattr(args, "dry_run", False)
    gevonden, weg = 0, 0
    try:
        with imaplib.IMAP4_SSL(host, 993) as imap:
            imap.login(gebruiker, wachtwoord)
            bestaand = {r.decode().split(' "/" ')[-1].strip('"')
                        for r in (imap.list()[1] or [])}
            map_ = CONCEPTMAP if CONCEPTMAP in bestaand else "Drafts"
            imap.select(f'"{map_}"', readonly=droog)
            _, d = imap.search(None, "ALL")
            for num in (d[0] or b"").split():
                _, ruw = imap.fetch(num, "(BODY.PEEK[])")
                if not ruw or not ruw[0]:
                    continue
                msg = email.message_from_bytes(ruw[0][1])
                tekst = _platte_tekst(msg)
                if not _is_sjabloonconcept(tekst):
                    continue
                gevonden += 1
                naar = _leesbaar(msg.get("To", "")) or "?"
                if droog:
                    print(f"  zou weghalen: concept voor {naar}")
                    continue
                imap.store(num, "+FLAGS", "\\Deleted")
                weg += 1
                print(f"  ✗ sjabloonconcept weggehaald voor {naar}")
            if weg:
                imap.expunge()
    except Exception as e:  # noqa: BLE001
        print(f"  (opruimen mislukt: {e})")
        return
    if not gevonden:
        print("Geen sjabloonconcepten gevonden — er ligt niets meer van het oude soort.")
    elif droog:
        print(f"{gevonden} sjabloonconcept(en) gevonden. Draai zonder --dry-run om ze weg te halen.")
    else:
        print(f"{weg} sjabloonconcept(en) weggehaald. De eerstvolgende ronde "
              f"schrijft er echte antwoorden voor.")


_HERSTEL_REGELS = """Je schrijft een KORT vervolgbericht namens Daniel de Koning, oprichter
van Omnivaleur, aan iemand die zojuist een nietszeggend standaardantwoord van hem
kreeg op een concrete vraag.

De situatie: hij stelde een vraag, en het antwoord dat terugkwam ging over de
demovideo, de prijs en de lijst met kanalen — niet over zijn vraag. Dit bericht
maakt dat goed.

Harde regels:
- Nederlands, gewone spreektaal, kort. Drie alinea's is al veel.
- Geen uitgebreide excuses en zeker geen bedrijfstaal. Eén korte zin dat het
  vorige antwoord langs zijn vraag heen ging is genoeg; daarna meteen de inhoud.
- Noem NOOIT dat er een systeem, een automatische mail of een taalmodel in het
  spel is. Dit is gewoon Daniel die zijn eigen mail overdoet.
- Ga in op wat hij ECHT vroeg, in zijn eigen woorden. Dat is het hele punt.
- Geen video, geen prijs en geen kanalenlijst tenzij hij daar zelf naar vroeg.
- Verzin niets. Weet je niet of iets kan, schrijf dan dat je het uitzoekt en
  erop terugkomt. Beloof geen korting en geen opleverdatum.
- Eindig met exact het afsluitblok dat je meekrijgt.
- Begin met een aanhefregel en een lege regel. Alleen de brieftekst teruggeven.

Feiten die kloppen:
- Prijs: {prijs}. Eerste 7 dagen gratis, geen opzegtermijn.
- Kanalen: {platforms}. bol.com hoort daar NIET bij.
- Publiceren gaat via een Chrome-extensie in de eigen browser van de verkoper.
- Bestaand Marktplaats-aanbod kan geimporteerd worden.
- Etsy is nog niet klaar. Facebook Marketplace is beta en op eigen risico.
"""


# Waar een binnengekomen bericht kan liggen. Alleen INBOX is niet genoeg: zodra
# er een antwoord op is gegaan verhuist het naar "Beantwoord", en juist die
# gevallen zoeken we hier op — het gaat immers om mensen die al een (verkeerd)
# antwoord kregen. Met alleen INBOX werd 5 van de 12 niet teruggevonden.
_ZOEKMAPPEN = ("INBOX", MAP_BEANTWOORD, "Archiveren", MAP_AUTOMATISCH)


def _inkomend_bericht(imap, message_id: str):
    """Het binnengekomen bericht met dit Message-ID opzoeken in alle mappen
    waar het terecht kan zijn gekomen."""
    for map_ in _ZOEKMAPPEN:
        try:
            if imap.select(f'"{map_}"', readonly=True)[0] != "OK":
                continue
            _, d = imap.search(None, f'(HEADER Message-ID "{message_id}")')
            nummers = (d[0] or b"").split()
            if not nummers:
                continue
            _, ruw = imap.fetch(nummers[-1], "(BODY.PEEK[])")
            if not ruw or not ruw[0]:
                continue
            return email.message_from_bytes(ruw[0][1])
        except Exception:  # noqa: BLE001
            continue
    return None


def herstel(args) -> None:
    """`python3 leadgen_mail.py herstel` — een vervolgconcept voor iedereen die
    de oude sjabloonmail al VERSTUURD heeft gekregen.

    Concepten weghalen helpt alleen zolang de mail nog niet weg is. Voor wie hem
    al in zijn postvak heeft liggen is het enige nette herstel een tweede bericht
    dat alsnog op zijn vraag ingaat. Dat schrijft dit commando — als concept, dus
    Daniel leest het na en beslist zelf of het weggaat.

    Er wordt hooguit één vervolg per adres gemaakt: is er na de sjabloonmail al
    iets anders naar dat adres gegaan, dan is het gesprek verder en bemoeit dit
    zich er niet mee."""
    host, gebruiker = os.environ.get("IMAP_HOST"), os.environ.get("MAIL_USER")
    wachtwoord = os.environ.get("MAIL_PASS")
    if not (host and gebruiker and wachtwoord):
        print("Geen mailtoegang (IMAP_HOST/MAIL_USER/MAIL_PASS ontbreken).")
        return
    sleutel = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not sleutel:
        print("Geen ANTHROPIC_API_KEY — zonder het echte antwoord heeft dit geen zin.")
        return
    import anthropic

    verzonden = _verzonden_lezen()
    laatste_per_adres: dict[str, float] = {}
    for m in verzonden:
        adres = m.get("adres") or ""
        laatste_per_adres[adres] = max(laatste_per_adres.get(adres, 0.0), m.get("op", 0.0))

    getroffen = [m for m in verzonden if _is_sjabloonconcept(m.get("eigen", ""))]
    if not getroffen:
        print("Geen verstuurde sjabloonmails gevonden in de laatste weken.")
        return
    print(f"{len(getroffen)} verstuurde sjabloonmail(s) gevonden.")

    # Voor wie al een concept heeft liggen doen we hier niets. Anders krijgt
    # dezelfde persoon twee voorstellen naast elkaar en moet Daniel gaan kiezen —
    # precies het werk dat dit hoort weg te nemen. Gemeten: klantenservice@
    # budgetheld.nl kreeg om 15:48 al een vers concept uit de normale ronde.
    _, wachtende_adressen = _concepten_tellen()
    al_concept = {parseaddr(a)[1].lower() for a in wachtende_adressen if a}

    client = anthropic.Anthropic(api_key=sleutel)
    gemaakt = 0
    with imaplib.IMAP4_SSL(host, 993) as imap:
        imap.login(gebruiker, wachtwoord)
        for m in getroffen:
            adres = m.get("adres") or ""
            if not adres:
                continue
            if adres in al_concept:
                print(f"  – {adres}: er ligt al een concept, overgeslagen")
                continue
            # Is het gesprek al verder? Dan hoort dit commando erbuiten te blijven.
            if laatste_per_adres.get(adres, 0.0) > m.get("op", 0.0) + 60:
                print(f"  – {adres}: er ging daarna al iets anders heen, overgeslagen")
                continue
            inkomend = None
            for mid in sorted(m.get("verwijst") or []):
                inkomend = _inkomend_bericht(imap, mid)
                if inkomend is not None:
                    break
            if inkomend is None:
                print(f"  – {adres}: oorspronkelijke vraag niet teruggevonden, overgeslagen")
                continue
            vraag = _eigen_tekst(_platte_tekst(inkomend)).strip()
            if not vraag:
                print(f"  – {adres}: geen eigen tekst in zijn bericht, overgeslagen")
                continue
            prompt = (
                f"Dit vroeg hij:\n\n{vraag[:4000]}\n\n"
                f"Dit kreeg hij als antwoord, en dat ging langs zijn vraag heen:\n\n"
                f"{m.get('eigen', '')[:1500]}\n\n"
                f"Sluit af met exact dit blok:\n{_ondertekening()}\n\n"
                f"Schrijf het vervolgbericht."
            )
            try:
                antwoord = _claude(
                    client, model=MODEL, max_tokens=16000,
                    output_config={"effort": "low"},
                    system=_HERSTEL_REGELS.format(prijs=PRIJS, platforms=PLATFORMS),
                    messages=[{"role": "user", "content": prompt}])
                tekst = "".join(b.text for b in antwoord.content
                                if getattr(b, "type", "") == "text").strip()
            except Exception as e:  # noqa: BLE001
                print(f"  !! {adres}: schrijven mislukt ({type(e).__name__}: {e})")
                continue
            if len(tekst.split()) < 15:
                print(f"  !! {adres}: te kort, geen concept")
                continue
            tekst = re.sub(r"\*\*(.+?)\*\*", r"\1", tekst)
            if args.dry_run:
                print(f"\n=== zou vervolgconcept maken voor {adres} ===\n{tekst}\n")
                gemaakt += 1
                continue
            if _zet_concept_klaar({"email": adres}, inkomend, _platte_tekst(inkomend),
                                   eigen_tekst=tekst):
                gemaakt += 1
    print(f"\n{gemaakt} vervolgconcept(en) "
          f"{'zouden klaargezet worden' if args.dry_run else 'klaargezet'}.")


def wachtenden(args) -> None:
    """`python3 leadgen_mail.py wachtenden` — iedereen die op een antwoord wacht
    en voor wie nog géén concept klaarligt.

    WAAROM DIT NAAST 'check' BESTAAT. `check` kijkt naar NIEUWE binnenkomende
    post en schrijft daar een concept voor. Wie daar één keer doorheen glipt,
    komt nooit meer aan de beurt: zijn bericht is dan al verwerkt en verhuisd
    naar Beantwoord, en `check` kijkt er niet meer naar om. Dat gebeurde bij
    Borstelbeer — zijn vraag stond als 'bal bij ons' in de administratie, er lag
    geen concept, en er ging ook nooit een antwoord uit.

    Dit commando vraagt niet "is er nieuwe post" maar de enige vraag die telt:
    heeft iemand het laatst geschreven, en ligt er niets klaar? Dan hoort daar
    een concept te komen, ongeacht hoe oud het bericht is."""
    host, gebruiker = os.environ.get("IMAP_HOST"), os.environ.get("MAIL_USER")
    wachtwoord = os.environ.get("MAIL_PASS")
    if not (host and gebruiker and wachtwoord):
        print("Geen mailtoegang (IMAP_HOST/MAIL_USER/MAIL_PASS ontbreken).")
        return

    state = _state()
    _, wachtende_adressen = _concepten_tellen()
    al_concept = {parseaddr(a)[1].lower() for a in wachtende_adressen if a}
    per_adres = {l["email"].lower(): l for l in _leads()}

    gevonden, gemaakt = 0, 0
    with imaplib.IMAP4_SSL(host, 993) as imap:
        imap.login(gebruiker, wachtwoord)

        def _laatst(mappen, veld):
            uit: dict[str, tuple[float, str]] = {}
            for m_ in mappen:
                if imap.select(f'"{m_}"', readonly=True)[0] != "OK":
                    continue
                _, d = imap.search(None, "ALL")
                for num in (d[0] or b"").split():
                    _, ruw = imap.fetch(num, "(BODY.PEEK[HEADER])")
                    if not ruw or not ruw[0]:
                        continue
                    kop = email.message_from_bytes(ruw[0][1])
                    a = parseaddr(kop.get(veld, ""))[1].lower()
                    try:
                        ts = parsedate_to_datetime(kop.get("Date", "")).timestamp()
                    except Exception:  # noqa: BLE001
                        continue
                    if a and (a not in uit or ts > uit[a][0]):
                        uit[a] = (ts, f'"{m_}"|{num.decode()}')
            return uit

        verstuurd = _laatst(["Verzonden"], "To")
        ontvangen = _laatst(["INBOX", MAP_BEANTWOORD], "From")

        for adres, (hun, plek) in sorted(ontvangen.items(), key=lambda kv: -kv[1][0]):
            st = state.get(adres, {})
            # Een nee, een concurrent of een afmelding laat je met rust.
            if st.get("afgemeld") or st.get("afgewezen") or st.get("concurrent") \
                    or st.get("afgesloten") or st.get("bounce") or st.get("auto_antwoord"):
                continue
            # Systeempost en bounces zijn geen mensen die op antwoord wachten.
            if SYSTEEM_AFZENDER.search(adres) or BOUNCE_AFZENDERS.search(adres):
                continue
            if adres == gebruiker.lower():
                continue
            ons = verstuurd.get(adres)
            if ons is not None and ons[0] > hun:
                continue                     # wij spraken het laatst
            if adres in al_concept:
                continue                     # er ligt al iets klaar
            gevonden += 1
            map_, num = plek.split("|", 1)
            try:
                imap.select(map_, readonly=True)
                _, ruw = imap.fetch(num, "(BODY.PEEK[])")
                inkomend = email.message_from_bytes(ruw[0][1])
            except Exception as e:  # noqa: BLE001
                print(f"  – {adres}: bericht niet op te halen ({e})")
                continue
            body = _platte_tekst(inkomend)
            if not _eigen_tekst(body).strip():
                print(f"  – {adres}: geen eigen tekst in zijn bericht, overgeslagen")
                continue
            if args.dry_run:
                onderwerp = _leesbaar(inkomend.get("Subject", ""))[:60]
                print(f"  wacht op antwoord: {adres:38} {onderwerp}")
                continue
            lead = per_adres.get(adres, {"email": adres})
            if _zet_concept_klaar(lead, inkomend, body, soort=st.get("soort", "warm")):
                gemaakt += 1

    if not gevonden:
        print("Niemand wacht op een antwoord zonder dat er een concept ligt.")
    elif args.dry_run:
        print(f"\n{gevonden} wachtende(n). Draai zonder --dry-run om er concepten voor te schrijven.")
    else:
        print(f"\n{gevonden} wachtende(n), {gemaakt} concept(en) klaargezet.")


def concepten(args) -> None:
    """`python3 leadgen_mail.py concepten` — alles wat er nu in Concepten
    ligt, mét een controle op dubbele of verouderde voorstellen (dezelfde
    regels als _ruim_concepten_op, maar eerst LATEN ZIEN voor het opruimt)."""
    host, gebruiker = os.environ.get("IMAP_HOST"), os.environ.get("MAIL_USER")
    wachtwoord = os.environ.get("MAIL_PASS")
    if not (host and gebruiker and wachtwoord):
        print("Geen mailtoegang (IMAP_HOST/MAIL_USER/MAIL_PASS ontbreken).")
        return
    try:
        with imaplib.IMAP4_SSL(host, 993) as imap:
            imap.login(gebruiker, wachtwoord)
            bestaand = {r.decode().split(' "/" ')[-1].strip('"')
                        for r in (imap.list()[1] or [])}
            map_ = CONCEPTMAP if CONCEPTMAP in bestaand else "Drafts"
            imap.select(f'"{map_}"', readonly=True)
            _, d = imap.search(None, "ALL")
            regels = []
            per_adres: dict[str, int] = {}
            for num in (d[0] or b"").split():
                _, ruw = imap.fetch(num, "(BODY.PEEK[HEADER])")
                if not ruw or not ruw[0]:
                    continue
                kop = email.message_from_bytes(ruw[0][1])
                adres = parseaddr(kop.get("To", ""))[1].lower()
                per_adres[adres] = per_adres.get(adres, 0) + 1
                regels.append((adres, str(kop.get("Subject", ""))[:60], str(kop.get("Date", ""))[:25]))
    except Exception as e:  # noqa: BLE001
        print(f"Concepten niet te lezen: {e}")
        return
    print(f"{len(regels)} concepten in de map\n")
    for adres, onderwerp, datum in sorted(regels, key=lambda r: r[2]):
        dubbel = " ← DUBBEL VOOR DIT ADRES" if per_adres.get(adres, 0) > 1 else ""
        print(f"{adres:40} {datum:25} {onderwerp}{dubbel}")
    print(f"\nOpruimen (dubbele en >{CONCEPT_VERVAL_DAGEN} dagen oude)...")
    weg = _ruim_concepten_op()
    print(f"{weg} concept(en) opgeruimd.")


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    for naam, functie, hulp in (
            ("plan", plan, "wie is vandaag aan de beurt"),
            ("send", send, "de mails van vandaag versturen"),
            ("status", status, "hoe staat het ervoor"),
            ("abtest", abtest, "hoe doen mailversie A en B het"),
            ("reacties", reacties, "elke lead die ooit reageerde, één regel per lead"),
            ("concepten", concepten, "wat er in Concepten ligt, dubbelen/verouderde ruimt hij meteen op")):
        p = sub.add_parser(naam, help=hulp)
        if naam in ("plan", "send"):
            p.add_argument("--per-dag", type=int, default=0,
                           help="afwijken van het opbouwschema")
        if naam == "send":
            p.add_argument("--dry-run", action="store_true")
        p.set_defaults(func=functie)

    wt = sub.add_parser("wachtenden",
                        help="wie wacht op antwoord zonder dat er een concept ligt")
    wt.add_argument("--dry-run", action="store_true", help="alleen tonen, niets klaarzetten")
    wt.set_defaults(func=wachtenden)

    hs = sub.add_parser("herstel",
                        help="vervolgconcept voor wie de sjabloonmail al verstuurd kreeg")
    hs.add_argument("--dry-run", action="store_true", help="alleen tonen, niets klaarzetten")
    hs.set_defaults(func=herstel)

    sw = sub.add_parser("sjablonen-weg",
                        help="oude standaard verkoopmails uit Concepten halen")
    sw.add_argument("--dry-run", action="store_true", help="alleen tonen, niets weggooien")
    sw.set_defaults(func=sjablonen_weg)

    dt = sub.add_parser("draadtest", help="stuur mail 1-3 aan jezelf en toon of ze één draad zijn")
    dt.add_argument("adres", help="je EIGEN adres, nooit een lead")
    dt.set_defaults(func=draadtest)

    pt = sub.add_parser("promotest", help="stuur mail 1 in drie varianten aan jezelf: wat brengt hem in Promoties?")
    pt.add_argument("adres", help="je EIGEN Gmail-adres, nooit een lead")
    pt.add_argument("--reeks", default="", help="tekst in de plusadressen, voor een nieuwe ronde (bijv. 2)")
    pt.set_defaults(func=promotest)

    c = sub.add_parser("check", help="antwoorden, afmeldingen en bounces ophalen")
    c.add_argument("--dagen", type=int, default=30)
    c.set_defaults(func=check)

    ih = sub.add_parser("inhalen", help="reacties van vóór 27-08-2026 alsnog vastleggen")
    ih.set_defaults(func=inhalen)

    a = sub.add_parser("analyse", help="de mailanalyse nu opnieuw laten schrijven")
    a.set_defaults(func=lambda _: _advies_bijwerken(_state(), forceer=True))

    g = sub.add_parser("corrigeer", help="een verkeerd gezette vlag rechtzetten")
    g.add_argument("adres")
    g.add_argument("vlag", choices=_TOEGESTANE_VLAGGEN)
    g.add_argument("waarde", choices=("aan", "uit"))
    g.set_defaults(func=corrigeer)

    vo = sub.add_parser("video-opvolging",
                        help="wie krijgt nu een opvolging na de video (zonder --echt: alleen kijken)")
    vo.add_argument("--echt", action="store_true", help="ook echt versturen")
    vo.add_argument("--tot-dagen", type=int, default=0,
                    help="eenmalig: ook video's tot zoveel dagen oud opvolgen (standaard 10)")
    vo.set_defaults(func=video_opvolging_opdracht)

    tk = sub.add_parser("teksten", help="mailteksten uit de spreadsheet controleren en tonen")
    tk.add_argument("adres", nargs="?", help="laat de mails aan dit adres zien")
    tk.set_defaults(func=toon_teksten)

    t = sub.add_parser("tick", help="autonome beurt; elke tien minuten draaien")
    t.add_argument("--per-dag", type=int, default=0,
                   help="afwijken van het opbouwschema")
    t.add_argument("--max-per-beurt", type=int, default=4,
                   help="hoeveel mails er in één beurt maximaal uit mogen")
    t.set_defaults(func=tick)

    u = sub.add_parser("overzetten",
                       help="leadlijst en administratie naar Supabase zetten")
    u.add_argument("--alleen", nargs="+", metavar="NAAM",
                   help="alleen deze rijen wegschrijven (bv. 2dh_leads); de rest "
                        "wordt niet aangeraakt. Zonder dit gaan alle rijen mee, "
                        "inclusief mail_state — dat overschrijft de "
                        "verzendadministratie van de server.")
    u.set_defaults(func=overzetten)

    r = sub.add_parser("dagbericht", help="het avondbericht nu versturen (test)")
    r.set_defaults(func=lambda a: _dagbericht(_state(), _dagplan(_state(), 0)))

    ll = sub.add_parser("leren",
                        help="wat heb jij aan mijn conceptantwoorden veranderd?")
    ll.set_defaults(func=lambda a: toon_leerlog())

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
