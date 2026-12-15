"""
Persoonlijke instellingen per verkoper.

WAAROM HIER EN NIET IN EEN EIGEN TABEL
Een nieuwe tabel betekent dat Daniel eerst met de hand SQL moet draaien in
Supabase, en tot dat moment werkt de functie voor niemand. Dat is hier al vaker
gebeurd en dan blijft een afgebouwde knop weken dood liggen. `platform_credentials`
bestaat al, staat per gebruiker en heeft een vrij JSON-veld. Er wordt daarom één
rij per verkoper gebruikt met platform `_settings`; geen enkele platformcode kijkt
naar die naam, dus hij komt nergens anders bovendrijven.

Alles wat hier binnenkomt wordt begrensd. Een instelling die de verkoper zelf zet
mag nooit tot een waarde leiden die zijn account in gevaar brengt.
"""
from __future__ import annotations

import logging
import re
from datetime import datetime, timezone

from backend.database import get_admin_db, get_db, fetch_all

logger = logging.getLogger(__name__)

RIJ = "_settings"

# Hoe vaak een advertentie opnieuw geplaatst mag worden.
#
# Ondergrens 7: vaker dan een keer per week is op Marktplaats geen onderhoud meer
# maar een patroon. Bovengrens 85: Marktplaats gooit een advertentie na 90 dagen
# zelf weg, dus daarboven zou de instelling stilzwijgend niets meer doen.
RELIST_DAGEN_STANDAARD = 27
RELIST_DAGEN_MIN = 7
RELIST_DAGEN_MAX = 85

# OP EEN VASTE DAG EN EEN VAST UUR HERPLAATSEN (19-10-2026, Voordeelsieraden).
#
# Mieneke vroeg in het gesprek met Daniel of ze kan kiezen op welke dag en welk
# uur haar advertenties opnieuw online komen: een advertentie die net geplaatst
# is staat bovenaan "Nieuwste", en dat wil je op het moment dat er gekeken
# wordt. Tot nu toe ging dat de hele dag door, wanneer de ronde van zes uur
# toevallig langskwam.
#
# None = zoals altijd: op elk moment, verspreid over de dag. Anders
# {"dagen": [0..6], "uur": 0..23}, maandag is 0, Nederlandse tijd. Een
# advertentie die aan de beurt is wacht dan tot de eerstvolgende gekozen dag en
# gaat vanaf dat uur weer online. Het aantal dagen hierboven blijft gewoon
# gelden: dit kiest alleen WANNEER, niet hoe vaak.
RELIST_MOMENT = "relist_moment"
RELIST_TIJDZONE = "Europe/Amsterdam"

# Welke categoriegroepen deze verkoper op Vinted wil hebben. Leeg = alles wat
# Vinted zelf toestaat. Dit is een VOORKEUR, geen platformregel: Jaap
# Zilverwebsite wil er alleen sieraden op, maar zijn buurman mag daar prima
# elektronica verkopen. Die twee dingen moeten uit elkaar blijven, anders staat
# de voorkeur van de een als verbod in de weg bij de ander.
# LET OP: deze lijst moet gelijk blijven aan GROEPEN in platformregels.py en aan
# VINTED_GROEPEN in frontend/app.html. Loopt hij achter, dan ontstaat het ergste
# soort fout: het dashboard zegt dat een artikel op Vinted mag en de server
# blokkeert het alsnog, met een reden die naar een instelling wijst die de
# verkoper nooit heeft kunnen aanvinken. Precies dat gebeurde met "wonen" (sinds
# augustus 2026) en zou met "audio" ook zijn gebeurd; beide op 27-08-2026
# toegevoegd. test_vinted_voorkeur bewaakt het nu.
VINTED_GROEPEN_GELDIG = ("dames", "heren", "kinderen", "unisex", "sieraden",
                         "antiek", "kunst", "muziek", "games", "electronics",
                         "wonen", "audio", "boeken", "speelgoed", "hobby", "fietsen",
                         "sportartikelen", "witgoed", "klussen", "computers")

# De EU verplicht sinds de GPSR bij vrijwel elke advertentie een
# "verantwoordelijke partij": naam, postadres en e-mailadres van de fabrikant of
# van de EU-gemachtigde. Marktplaats markeert die drie velden inmiddels als
# verplicht, en zonder ingevulde waarde weigert het formulier te plaatsen.
#
# Dit hoort NIET geraden te worden. Hier stond ooit Revaleur als vaste waarde,
# waardoor elke klant publiceerde met andermans bedrijfsnaam als aansprakelijke
# partij — juridisch onjuist en niet iets waar een verkoper om heeft gevraagd.
# De verkoper vult het één keer zelf in en het gaat daarna overal mee.
FABRIKANT_VELDEN = ("fabrikant_naam", "fabrikant_adres", "fabrikant_email")

# ... MAAR HET IS EEN KEUZE, GEEN VERPLICHTING (30-08-2026, Amanda).
#
# Zo stond het hier niet. Wie zijn drie velden niet invulde kón niet publiceren
# naar Marktplaats en 2dehands, dus vulde iedereen ze in — en daarna staan je
# bedrijfsnaam, postadres en e-mailadres onder ELKE advertentie, in het blok dat
# op Marktplaats "Fabrikant" heet. Amanda: "hij zet bij fabrikant, adres en
# mailadres de bedrijfsgegevens van mijn bedrijf neer… Dat is niet de bedoeling."
#
# Ze heeft gelijk dat dat een keuze hoort te zijn. Wie tweedehands en brocante
# verkoopt is niet de fabrikant van wat hij verkoopt, en Marktplaats vraagt dit
# blok lang niet in elke categorie. Daarom: aan blijft aan (er verandert niets
# voor wie het al ingevuld heeft), maar het kan uit — en dan wordt er niets meer
# ingevuld en niets meer geblokkeerd.
FABRIKANT_MEESTUREN = "fabrikant_meesturen"

# WAAR DE VERKOPER STAAT, ZOALS HET OP HET ZOEKERTJE KOMT (11-09-2026).
#
# Marktplaats en 2dehands vullen het contactblok uit het account van de
# verkoper, maar dat account kent maar één adresgegeven: een postcode in het
# formaat van dat land. Nagemeten op een ingelogd 2dehands-account (10-09-2026):
# Profiel > Contactgegevens heeft Naam, Postcode ("1234") en Telefoonnummer,
# verder niets. Wie in Nederland woont en op 2dehands.be plaatst kan daar dus
# niets invullen dat klopt.
#
# Op het zoekertje zelf zit die keuze wél: "Je locatie" met België (of, op
# Marktplaats, Nederland) tegenover Buitenland, en bij Buitenland een land uit
# een lijst plus een woonplaats. 2dehands onthoudt die keuze niet — De Juiste
# Toon heeft 402 zoekertjes op "Etten-Leur, Nederland" in acht verschillende
# spellingen, omdat hij het elke keer opnieuw intikt.
#
# Daarom staat het hier: de verkoper vult land en woonplaats één keer in, en de
# extensie zet ze op elk formulier. De postcode is voor het andere geval: woont
# hij in hetzelfde land als het kanaal, dan hoort er een postcode in plaats van
# een land en woonplaats, en die vult het formulier normaal zelf uit het
# account. Is dat veld leeg, dan gebruiken we deze.
#
# Leeg laten mag: dan verandert er niets en blijft het formulier doen wat het
# altijd deed.
LOCATIE_VELDEN = ("locatie_land", "locatie_plaats", "locatie_postcode")

# Hoe deze verkoper levert. Stond alleen in de extensie-instellingen, waar
# vrijwel niemand komt: Jaap verzendt uitsluitend, en kreeg bij elke advertentie
# "Ophalen of Verzenden" — een belofte die hij niet kan waarmaken. Hoort bij het
# account, dus hier, en gaat mee in elke opdracht.
LEVERING_GELDIG = ("beide", "verzenden", "ophalen")

# Pakketgrootte op prijs. Marktplaats kent XS (brievenbuspakje), S, M en L
# (groot pakket). Onder de grens het kleine, daarboven het grote; 0 = laat
# Marktplaats het zelf bepalen. Bewust een grens in euro's en geen slimmigheid
# met afmetingen: de verkoper weet zelf welke waarde hij niet in een
# brievenbuspakje wil hebben, wij kunnen dat niet zien aan een foto.
PAKKET_GRENS_MAX = 5000

# VASTE TEKST ONDER ELKE ADVERTENTIE.
#
# WAAROM (29-08-2026, Jaap van zilverwebsite.nl). Hij meldde dat er onderaan
# elke advertentie "een hele lap tekst" ontbrak: zijn artikelnummer, de uitleg
# over de winkel, de verzendkosten en zijn zoekwoorden. En hij zag scherp dat
# het altijd op DEZELFDE plek stopte — vlak onder gewicht en afmetingen,
# ongeacht hoeveel tekst eraan voorafging.
#
# Nagemeten: de omschrijving in onze database is teken voor teken gelijk aan de
# omschrijving van hetzelfde product in zijn eigen webshop, en die eindigt daar
# ook. Dat blok stond dus nooit in de producttekst; hij tikte het per advertentie
# op Marktplaats zelf erbij. Er viel hier niets af te knippen en niets terug te
# halen — het moest gemaakt worden.
#
# 4.000 tekens is ruim: het langste blok dat we bij hem zagen is er nog geen 800.
SLOTTEKST_MAX = 4000

# VRAGEN OF IETS VERKOCHT IS, OF NIET (19-09-2026, Egbert van papas-plectrums.nl).
#
# Verdwijnt een advertentie van een kanaal, dan vragen we de verkoper of het
# artikel verkocht is. Dat moet, want afmelden bij de andere kanalen is
# onherstelbaar. Maar het slaat nergens op bij wie NIEUWE voorraad verkoopt:
# daar staan tien dezelfde plectrums op de plank en haalt de verkoper zijn
# advertentie zelf weg zodra de voorraad op is. Egbert: "Voor mij is dit totaal
# niet van toepassing omdat ik altijd nieuwe voorraad koop, zodra dit niet meer
# het geval is verwijder ik het product van de platformen." Hij kreeg de vraag
# en daarna een herinneringsmail over een advertentie die hij zelf had
# weggehaald.
#
# Staat dit uit, dan gaat een verdwenen advertentie meteen naar het archief:
# precies wat er gebeurt als de verkoper zelf "nee" antwoordt. Er gaat niets van
# een ander kanaal af, er komt geen vraag op het dashboard en geen mail.
VERKOOPVRAAG = "verkoopvraag"

# DE EIGEN WEBSHOP MET RUST LATEN BIJ EEN VERKOOP ELDERS (15-10-2026, Janneke).
#
# Verkocht een artikel op Vinted, Marktplaats of 2dehands, dan haalde Omnivaleur
# een stuk van de Shopify-voorraad af, of wiste het product uit de webshop als het
# een uniek stuk was (gemeten in haar Shopify-logboek: 08-10 en 12-10 wiste
# "Omnivaleur" twee jassen die op Vinted verkocht waren). Janneke: "Ik denk dat
# ik sowieso liever zelf de aantallen terugzet in de webshop. Voelt wat veiliger."
# Staat dit aan, dan blijft de webshop (Shopify en WooCommerce) na een verkoop
# elders onaangeroerd: geen stuk eraf, niets gewist. De andere verkoopkanalen
# gaan wel gewoon offline. Een verkoop IN de webshop haalt nog steeds alles
# elders weg. Standaard uit: dan blijft alles zoals het was.
WEBSHOP_MET_RUST = "webshop_met_rust"

# WELKE ARTIKELEN OP 2DEHANDS ZIJN EIGEN MARKTPLAATS-VERZENDBEDRAG KRIJGEN
# (26-09-2026, Egbert van papas-plectrums.nl).
#
# Standaard krijgt een zoekertje op 2dehands Bpost 0-2 kg (EUR 7,10). Het bedrag
# dat de verkoper op Marktplaats bij "Zelf verzenden" zet is een NEDERLANDSE
# prijs, en een koper op 2dehands woont meestal in België. Voor een brief scheelt
# dat een euro; voor een pakje is het verschil groot. Egbert: "4,95 voor een
# pakket naar Belgie is te weinig, de daadwerkelijke kosten zijn €9.50. Met €7.10
# kom ik nog wel weg. Met patches is het verschil tussen NL en BE maar €1,00."
# Aan het bedrag zelf is dat niet te zien: bij hem kosten een rugpatch (brief) en
# een miniatuur (pakje) op Marktplaats allebei EUR 4,95.
#
# Daarom alleen voor artikelen waarvan de titel een van deze woorden bevat. Leeg
# (de standaard) = overal Bpost, zoals het altijd was.
VERZENDING_2DH_WOORDEN = "verzending_2dh_woorden"
VERZENDING_2DH_WOORDEN_MAX = 20
# En voor elk artikel waarvan het Marktplaats-bedrag ONDER dit bedrag (centen)
# ligt, welke titel het ook heeft. 0 (de standaard) = uit.
#
# WAAROM (27-09-2026, Egbert): hij zette magneten, plectrums en sleutelhangers op
# 2dehands; op Marktplaats verstuurt hij die zelf voor EUR 2,25 of 2,95, op
# 2dehands kregen ze Bpost EUR 7,10. "Ik ging er vanuit dat er vanaf nu gekeken
# zou worden naar de verzendkosten zoals ze staan op Marktplaats." Onder de 4,95
# is het bij hem altijd een brief (gemeten: magneet 2,25, plectrum en sleutelhanger
# 2,95, textielposter 3,95); vanaf 4,95 kan het een pakje zijn (miniatuur 4,95,
# slipmat 6,95, mok 6,95), en daar is zijn eigen bedrag te laag voor België.
VERZENDING_2DH_BRIEF_ONDER = "verzending_2dh_brief_onder"
VERZENDING_2DH_BRIEF_ONDER_MAX = 710   # nooit boven Bpost 0-2 kg zelf
# Welke van de drie keuzes de verkoper maakte (27-09-2026, Daniel: "zodat ik niet
# constant iedereen individueel zit te berichten"):
#   "standaard"  altijd Bpost EUR 7,10
#   "regel"      het Marktplaats-bedrag voor brieven: onder de briefgrens en/of
#                titels met een woord (de twee velden hierboven, Egbert: 495 en
#                "patch")
#   "alles"      het Marktplaats-bedrag voor elk artikel, ook boven EUR 7,10.
#                Voor wie vanuit België verstuurt of alleen brieven heeft; de
#                briefgrens kon dat niet, die stopt bij Bpost zelf.
# Ontbreekt de sleutel (iedereen van vóór 27-09), dan volgt hij uit de velden: wie
# een grens of woord had, had "regel". Zo verandert er voor Egbert niets.
#   "vast"       een vast bedrag voor elk artikel, wat Marktplaats ook toont
#                (30-10-2026, Mieneke van Voordeelsieraden: haar prijzen zijn
#                inclusief verzekerde verzending, dus overal zelf versturen voor
#                EUR 0,01, ook voor wat niet op Marktplaats staat). Het bedrag
#                staat in VERZENDING_2DH_VAST; zonder bedrag geldt "vast" niet.
VERZENDING_2DH_MODUS = "verzending_2dh_modus"
VERZENDING_2DH_MODI = ("standaard", "regel", "alles", "vast")
VERZENDING_2DH_VAST = "verzending_2dh_vast_cents"
VERZENDING_2DH_VAST_MIN = 1
VERZENDING_2DH_VAST_MAX = 9999

# NIEUWE SHOPIFY-PRODUCTEN VANZELF IMPORTEREN (08-10-2026, Janneke).
# None = niet zelf gekozen: dan aan zodra de verkoper ooit zelf uit Shopify
# importeerde (zie services/shopify_auto_import.py). De stand schrijft alleen de
# server; het scherm leest er wanneer er gekeken is en wat erbij kwam.
SHOPIFY_AUTO_IMPORT = "shopify_auto_import"
SHOPIFY_AUTO_IMPORT_STAND = "shopify_auto_import_stand"
# Hetzelfde voor WooCommerce (09-10-2026, services/woocommerce_auto_import.py).
WOO_AUTO_IMPORT = "woocommerce_auto_import"
WOO_AUTO_IMPORT_STAND = "woocommerce_auto_import_stand"
_STAND_VELDEN = ("gecontroleerd", "fout", "laatst_nieuw", "te_controleren",
                 "laatst_toegevoegd_om", "totaal_toegevoegd", "achterstand_om")

# De staat die een import geeft aan wat het kanaal zonder staat aanlevert
# (Shopify, WooCommerce, Admarkt). Ook voor de automatische import, die geen
# keuzelijst heeft: Janneke verkoopt alleen nieuw en moest 3.115 artikelen
# "Zo goed als nieuw" met de hand op Nieuw zetten (09-10-2026).
IMPORT_STAAT = "import_staat"

# Welk "Wat is er nieuw"-bericht in het dashboard deze verkoper al wegklikte
# (NIEUWS_ID in frontend/app.html). Op de server en niet alleen in de browser:
# anders krijgt hij hetzelfde bericht op elke computer opnieuw (09-10-2026).
NIEUWS_GEZIEN = "nieuws_gezien"
# De vraag om een Trustpilot-review (Daniel, 12-12-2026): wegklikken en "niet meer
# vragen" gelden op elk apparaat, dus de stand staat hier en niet in de browser.
TRUSTPILOT_VRAAG = "trustpilot_vraag"

# De naam waaronder deze verkoper op het maandelijkse klassement van de
# uitnodigactie staat (services/klassement.py). Leeg = doet niet mee, dan is hij
# nergens te zien. Alleen te zetten via /api/referrals/klassement/naam; een
# naam krijgt dezelfde regels als een verwijscode (geen merknamen, geen paden).
KLASSEMENT_NAAM = "klassement_naam"

# De staat die ELKE Vinted-advertentie van deze verkoper krijgt, wat er ook bij
# het artikel staat. Leeg = de staat van het artikel volgen. De Juiste Toon,
# 16-10-2026: "Ik wil graag automatisch alles bij status GOED". Zijn artikelen
# staan op "Zo goed als nieuw" (de importstand), en dat wordt op Vinted terecht
# "Heel goed"; voor zijn tweedehands kleden wil hij overal "Goed". Op het
# artikel zelf blijft alles staan, Marktplaats en 2dehands merken er niets van.
# De waarde is een artikelstaat (zelfde sleutels als STATEN): "fair" wordt op
# Vinted "Goed", zie CONDITION_MAP in extension/content/vinted.js.
VINTED_STAAT = "vinted_staat"

# EEN VAST PAKKETFORMAAT OP VINTED (24-10-2026, Janneke). Vinted kiest zelf een
# formaat ("Aanbevolen"), en dat was bij haar kinderschoenen steeds Groot terwijl
# een schoenendoos Middel is. None = Vinted beslist (zoals altijd); "middel" =
# op elke Vinted-plaatsing Middel, behalve bundels (zie vinted_pakket_voor).
VINTED_PAKKET = "vinted_pakket"
VINTED_PAKKET_KEUZES = ("middel",)
STATEN = ("new_with_tags", "new", "good", "fair", "poor")

# EEN EIGEN VASTE TEKST OP VINTED (18-10-2026, Lynn van De Juiste Toon). Hun vaste
# tekst onder elke advertentie verwijst naar de webshop en noemt een
# telefoonnummer; op Marktplaats en 2dehands willen ze hem houden, maar Vinted
# staat dat niet toe. "zelfde" = de gewone slottekst (zoals het altijd was),
# "geen" = op Vinted niets eronder, "eigen" = op Vinted slottekst_vinted.
VINTED_SLOT = "vinted_slot"
VINTED_SLOT_KEUZES = ("zelfde", "geen", "eigen")
SLOTTEKST_VINTED = "slottekst_vinted"

# MARKTPLAATS: ZELF VERZENDEN EN KOPERSBESCHERMING (29-10-2026, Mieneke van
# Voordeelsieraden). Haar prijzen zijn inclusief verzekerde verzending, dus ze
# kiest op Marktplaats altijd "Zelf verzenden" met EUR 0,01. Het formulier staat
# standaard op PostNL, DHL en Budbee met de verzendkosten van Marktplaats, en
# "Kopersbescherming toevoegen" staat standaard aan (live gemeten op het
# plaatsformulier, 29-10-2026). Beide zijn nu een keuze van de verkoper.
# None = zoals Marktplaats het klaarzet (zoals het altijd was); een bedrag in
# centen = zelf verzenden voor dat bedrag. "volg" = de schakelaar laten zoals
# Marktplaats hem zet, "uit" = hem uitzetten. Alleen Marktplaats: 2dehands heeft
# zijn eigen keuze (VERZENDING_2DH_MODUS).
MP_ZELF_VERZENDEN = "mp_zelf_verzenden_cents"
MP_ZELF_VERZENDEN_MIN = 1
MP_ZELF_VERZENDEN_MAX = 10000
MP_KOPERSBESCHERMING = "mp_kopersbescherming"
MP_KOPERSBESCHERMING_KEUZES = ("volg", "uit")

# BIEDEN TOESTAAN OP ELKE ADVERTENTIE (30-10-2026, Mieneke van Voordeelsieraden:
# "bij alle items standaard Bieden toestaan aan, met bieden vanaf 0"). "volg" =
# per artikel beslist het vinkje Allow bidding in het dashboard (zoals het altijd
# was: zonder vinkje gaat bieden UIT). "aan" = elk artikel zonder eigen
# minimumbod krijgt bieden toestaan aan, bieden vanaf 0. Een eigen percentage op
# het artikel gaat altijd voor.
BIEDEN_STANDAARD = "bieden_standaard"
BIEDEN_STANDAARD_KEUZES = ("volg", "aan")

# 2DEHANDS ZOEKERTJE OOK IN HET FRANS (15-12-2026, Mieneke van Voordeelsieraden:
# "standaard het vinkje Zoekertje ook in het Frans aan bij nieuwe advertenties").
# "uit" (standaard) laat het formulier zoals 2dehands het klaarzet; "aan" zet de
# schakelaar bij elke nieuwe 2dehands-plaatsing aan (2dehands vertaalt zelf).
TWEEDEHANDS_FRANS = "tweedehands_frans"
TWEEDEHANDS_FRANS_KEUZES = ("uit", "aan")

# KANALEN LOSKOPPELEN (20-11-2026, Esther van hetisvintastisch: "Kan ik mijn Vinted
# ook weer ontkoppelen? Ik ben bang voor een blokkade, ik heb dat account echt nodig";
# Daniel: "loskoppelen moet kunnen, voor alle marketplaces"). De vier kanalen die via
# de extensie in de eigen browser werken hebben geen koppeling om te verbreken, dus
# loskoppelen is hier een schakelaar op de server: een kanaal in deze lijst krijgt
# geen enkele opdracht meer uitgedeeld (plaatsen, bijwerken, verwijderen, lezen) en
# er wordt niet naartoe gepubliceerd. De uitgifte weigert het zelf, dus het geldt ook
# voor een oude extensiekopie. Wat al online staat blijft staan; wachtend werk blijft
# wachten en gaat verder zodra hij weer koppelt.
KANALEN_UIT = "kanalen_uit"

# VINTED PLAATSKLAAR (22-11-2026, Daniel): Vinted verbiedt externe tools op het account.
# "extensie" (standaard, zoals het altijd was) laat de extensie plaatsen, wijzigen,
# verwijderen en lezen. "plaatsklaar" raakt Vinted nooit meer aan: Omnivaleur maakt de
# advertentie klaar (tekst, foto's, kopieerknoppen) en de verkoper plakt zelf. Server-
# kant: in deze stand telt Vinted als losgekoppeld voor opdrachten en scans, zonder dat
# de verkoper het kanaal hoeft los te koppelen (kanalen_uit zelf blijft ongemoeid).
VINTED_MODUS = "vinted_modus"
VINTED_MODI = ("extensie", "plaatsklaar")
# VASTE FOTO'S (Mieneke van Voordeelsieraden, 02-12-2026): twee vaste afbeeldingen
# (poetsdoekje, merkafbeelding) achteraan elke advertentie, op alle kanalen behalve de
# eigen webshops (Shopify, Revaleur). Adressen van afbeeldingen in onze opslag, hooguit 3.
VASTE_FOTOS = "vaste_fotos"
VASTE_FOTOS_MAX = 3
KANALEN_UIT_GELDIG = ("marktplaats", "2dehands", "vinted", "facebook")

# AUTOMATISCH HERPLAATSEN IS BIJ NIEUWE ACCOUNTS EEN EIGEN KEUZE (07-12-2026, Daniel).
# Bij spieddy stond 12 uur na aanmelding een geïmporteerde advertentie van twee maanden
# oud klaar om weg te halen en opnieuw te plaatsen, zonder dat hij iets had gekozen.
# Accounts vanaf EIGEN_KEUZE_VANAF herplaatsen pas als ze de schakelaar zelf omzetten;
# oudere accounts houden het oude gedrag (aan). De opgeslagen waarde zegt niets over een
# keuze, want elke opslag schrijft alle standaardwaarden mee: daarom het aparte merkje.
# Gratis verlengen op 2dehands haalt niets weg en blijft aan (`verlengen_aan`).
AUTO_RELIST_GEKOZEN = "auto_relist_gekozen"
VERLENGEN_AAN = "verlengen_aan"
EIGEN_KEUZE_VANAF = datetime(2026, 12, 6, tzinfo=timezone.utc)
_AANGEMELD: dict[str, datetime] = {}

STANDAARD = {"relist_dagen": RELIST_DAGEN_STANDAARD, KANALEN_UIT: [], "vinted_groepen": [],
             "auto_relist": True, VASTE_FOTOS: [], RELIST_MOMENT: None, "vinted_herplaatsen": False, VINTED_MODUS: "extensie", VERKOOPVRAAG: True, WEBSHOP_MET_RUST: False, VERZENDING_2DH_WOORDEN: [],
             VERZENDING_2DH_BRIEF_ONDER: 0, VERZENDING_2DH_MODUS: "standaard",
             "fabrikant_naam": "", "fabrikant_adres": "", "fabrikant_email": "",
             FABRIKANT_MEESTUREN: True,
             "locatie_land": "", "locatie_plaats": "", "locatie_postcode": "",
             "levering": "beide", "pakket_grens": 0, "slottekst": "",
             SHOPIFY_AUTO_IMPORT: None, SHOPIFY_AUTO_IMPORT_STAND: {}, "vinted_taal": "zelf",
             WOO_AUTO_IMPORT: None, WOO_AUTO_IMPORT_STAND: {}, IMPORT_STAAT: None,
             NIEUWS_GEZIEN: None, TRUSTPILOT_VRAAG: None, KLASSEMENT_NAAM: None, VINTED_STAAT: None, VINTED_PAKKET: None,
             VINTED_SLOT: "zelfde", SLOTTEKST_VINTED: "",
             MP_ZELF_VERZENDEN: None, MP_KOPERSBESCHERMING: "volg",
             VERZENDING_2DH_VAST: None, BIEDEN_STANDAARD: "volg",
             TWEEDEHANDS_FRANS: "uit"}


def _schoon(rauw: dict | None) -> dict:
    uit = dict(STANDAARD)
    if not isinstance(rauw, dict):
        return uit
    try:
        dagen = int(rauw.get("relist_dagen", RELIST_DAGEN_STANDAARD))
    except (TypeError, ValueError):
        dagen = RELIST_DAGEN_STANDAARD
    uit["relist_dagen"] = max(RELIST_DAGEN_MIN, min(dagen, RELIST_DAGEN_MAX))
    # Alleen groepen die echt bestaan. Een typefout of een verzonnen naam zou
    # anders stilzwijgend álles blokkeren — de instelling zou dan precies het
    # tegenovergestelde doen van wat er staat.
    # Automatisch herplaatsen kan uit. Niet iedereen wil dat zijn advertenties
    # buiten hem om verdwijnen en terugkomen: "hij begint ineens random dingen te
    # listen op marktplaats" is een terechte klacht als je die knop niet hebt.
    if "auto_relist" in rauw:
        uit["auto_relist"] = bool(rauw.get("auto_relist"))
    if rauw.get(AUTO_RELIST_GEKOZEN) is True:
        uit[AUTO_RELIST_GEKOZEN] = True
    uit[RELIST_MOMENT] = schoon_moment(rauw.get(RELIST_MOMENT))
    # Vinted verbiedt sinds 05-10-2026 (voorwaarden par. 6) externe software en
    # het herhaaldelijk verwijderen en opnieuw plaatsen van hetzelfde artikel.
    # Daarom staat herplaatsen op Vinted standaard UIT en kost het een bewuste klik.
    if "vinted_herplaatsen" in rauw:
        uit["vinted_herplaatsen"] = bool(rauw.get("vinted_herplaatsen"))
    if rauw.get(VINTED_MODUS) in VINTED_MODI:
        uit[VINTED_MODUS] = rauw[VINTED_MODUS]
    if isinstance(rauw.get(KANALEN_UIT), list):
        uit[KANALEN_UIT] = [k for k in KANALEN_UIT_GELDIG if k in rauw[KANALEN_UIT]]
    gezien = rauw.get(NIEUWS_GEZIEN)
    if isinstance(gezien, str) and 0 < len(gezien.strip()) <= 60:
        uit[NIEUWS_GEZIEN] = gezien.strip()
    vraag = rauw.get(TRUSTPILOT_VRAAG)
    if isinstance(vraag, dict):
        try:
            keer = max(0, min(int(vraag.get("keer") or 0), 9))
        except (TypeError, ValueError):
            keer = 0
        tot = vraag.get("tot")
        uit[TRUSTPILOT_VRAAG] = {
            "keer": keer, "klaar": vraag.get("klaar") is True,
            "tot": tot[:10] if isinstance(tot, str) and re.match(r"\d{4}-\d{2}-\d{2}", tot) else None,
        }
    if rauw.get(KLASSEMENT_NAAM):
        from backend.services.referral_codes import schoon_code
        uit[KLASSEMENT_NAAM] = schoon_code(str(rauw[KLASSEMENT_NAAM]))
    if rauw.get(IMPORT_STAAT) in STATEN:
        uit[IMPORT_STAAT] = rauw[IMPORT_STAAT]
    if rauw.get(VINTED_STAAT) in STATEN:
        uit[VINTED_STAAT] = rauw[VINTED_STAAT]
    if rauw.get(VINTED_PAKKET) in VINTED_PAKKET_KEUZES:
        uit[VINTED_PAKKET] = rauw[VINTED_PAKKET]
    # Vinted: standaard exact de tekst van de verkoper ("zelf"). Alleen wie zelf
    # kiest voor "en" krijgt een vertaling naar het Engels (Daniel, 09-10-2026).
    if str(rauw.get("vinted_taal") or "").strip().lower() == "en":
        uit["vinted_taal"] = "en"
    if VERKOOPVRAAG in rauw:
        uit[VERKOOPVRAAG] = bool(rauw.get(VERKOOPVRAAG))
    if WEBSHOP_MET_RUST in rauw:
        uit[WEBSHOP_MET_RUST] = bool(rauw.get(WEBSHOP_MET_RUST))
    if SHOPIFY_AUTO_IMPORT in rauw:
        keuze = rauw.get(SHOPIFY_AUTO_IMPORT)
        uit[SHOPIFY_AUTO_IMPORT] = None if keuze is None else bool(keuze)
    stand = rauw.get(SHOPIFY_AUTO_IMPORT_STAND)
    if isinstance(stand, dict):
        uit[SHOPIFY_AUTO_IMPORT_STAND] = {k: stand[k] for k in _STAND_VELDEN if k in stand}
    if WOO_AUTO_IMPORT in rauw:
        keuze = rauw.get(WOO_AUTO_IMPORT)
        uit[WOO_AUTO_IMPORT] = None if keuze is None else bool(keuze)
    stand = rauw.get(WOO_AUTO_IMPORT_STAND)
    if isinstance(stand, dict):
        uit[WOO_AUTO_IMPORT_STAND] = {k: stand[k] for k in _STAND_VELDEN if k in stand}
    # Marktplaats kapt deze velden zelf af op 255 tekens; langer opslaan zou
    # betekenen dat het scherm iets anders toont dan wat er geplaatst wordt.
    for veld in FABRIKANT_VELDEN:
        if veld in rauw:
            uit[veld] = str(rauw.get(veld) or "").strip()[:255]
    if FABRIKANT_MEESTUREN in rauw:
        uit[FABRIKANT_MEESTUREN] = bool(rauw.get(FABRIKANT_MEESTUREN))
    # Land, woonplaats en postcode: korte velden, en wat erin staat moet één op
    # één op het formulier passen. Het land wordt op de site op naam gezocht
    # ("Nederland"), dus spaties eraf en verder niets veranderen — een
    # hoofdletterkuur zou "Verenigd Koninkrijk" onvindbaar maken.
    for veld in LOCATIE_VELDEN:
        if veld in rauw:
            uit[veld] = str(rauw.get(veld) or "").strip()[:100]
    if isinstance(rauw.get(VASTE_FOTOS), list):
        uit[VASTE_FOTOS] = [u.strip() for u in rauw[VASTE_FOTOS]
                            if isinstance(u, str) and u.strip().startswith("https://") and len(u) <= 500][:VASTE_FOTOS_MAX]
    if "slottekst" in rauw:
        uit["slottekst"] = str(rauw.get("slottekst") or "").strip()[:SLOTTEKST_MAX]
    if MP_ZELF_VERZENDEN in rauw:
        # Leeg of onleesbaar = uit. Een bedrag wordt bijgesteld naar het bereik,
        # want een leeg of nul-bedrag laat Marktplaats de verzendkosten gewoon
        # zelf zetten, en dat is precies wat de verkoper niet wilde.
        try:
            cents = int(rauw.get(MP_ZELF_VERZENDEN))
            uit[MP_ZELF_VERZENDEN] = max(MP_ZELF_VERZENDEN_MIN, min(cents, MP_ZELF_VERZENDEN_MAX))
        except (TypeError, ValueError):
            uit[MP_ZELF_VERZENDEN] = None
    if rauw.get(MP_KOPERSBESCHERMING) in MP_KOPERSBESCHERMING_KEUZES:
        uit[MP_KOPERSBESCHERMING] = rauw[MP_KOPERSBESCHERMING]
    if rauw.get(VINTED_SLOT) in VINTED_SLOT_KEUZES:
        uit[VINTED_SLOT] = rauw[VINTED_SLOT]
    if SLOTTEKST_VINTED in rauw:
        uit[SLOTTEKST_VINTED] = str(rauw.get(SLOTTEKST_VINTED) or "").strip()[:SLOTTEKST_MAX]
    lev = str(rauw.get("levering") or "").strip().lower()
    if lev in LEVERING_GELDIG:
        uit["levering"] = lev
    if "pakket_grens" in rauw:
        try:
            uit["pakket_grens"] = max(0, min(int(float(rauw.get("pakket_grens") or 0)),
                                             PAKKET_GRENS_MAX))
        except (TypeError, ValueError):
            uit["pakket_grens"] = 0
    woorden = rauw.get(VERZENDING_2DH_WOORDEN)
    if isinstance(woorden, list):
        # Kortere woorden dan drie letters zouden in bijna elke titel staan.
        uit[VERZENDING_2DH_WOORDEN] = [w for w in dict.fromkeys(
            str(x).strip().lower() for x in woorden) if 3 <= len(w) <= 40
        ][:VERZENDING_2DH_WOORDEN_MAX]
    if VERZENDING_2DH_BRIEF_ONDER in rauw:
        try:
            uit[VERZENDING_2DH_BRIEF_ONDER] = max(0, min(int(rauw.get(VERZENDING_2DH_BRIEF_ONDER) or 0),
                                                         VERZENDING_2DH_BRIEF_ONDER_MAX))
        except (TypeError, ValueError):
            uit[VERZENDING_2DH_BRIEF_ONDER] = 0
    if VERZENDING_2DH_VAST in rauw:
        # Zelfde bijstelling als bij Marktplaats: leeg of onleesbaar = geen bedrag,
        # een bedrag buiten bereik wordt bijgesteld (nul zou "zelf versturen" met
        # een leeg bedrag geven en dan betaalt de verkoper het porto zelf).
        try:
            cents = int(rauw.get(VERZENDING_2DH_VAST))
            uit[VERZENDING_2DH_VAST] = max(VERZENDING_2DH_VAST_MIN,
                                           min(cents, VERZENDING_2DH_VAST_MAX))
        except (TypeError, ValueError):
            uit[VERZENDING_2DH_VAST] = None
    modus = str(rauw.get(VERZENDING_2DH_MODUS) or "").strip().lower()
    uit[VERZENDING_2DH_MODUS] = (modus if modus in VERZENDING_2DH_MODI
                                 else afgeleide_modus(uit))
    # "vast" zonder bedrag bestaat niet: dan zou elke plaatsing stil Bpost worden
    # terwijl de verkoper dacht dat alles op een vast bedrag stond.
    if uit[VERZENDING_2DH_MODUS] == "vast" and not uit[VERZENDING_2DH_VAST]:
        uit[VERZENDING_2DH_MODUS] = afgeleide_modus(uit)
    if rauw.get(BIEDEN_STANDAARD) in BIEDEN_STANDAARD_KEUZES:
        uit[BIEDEN_STANDAARD] = rauw[BIEDEN_STANDAARD]
    if rauw.get(TWEEDEHANDS_FRANS) in TWEEDEHANDS_FRANS_KEUZES:
        uit[TWEEDEHANDS_FRANS] = rauw[TWEEDEHANDS_FRANS]
    # Verbruik en laatste ongedaan-maken van het AI-pakket. Alleen de server
    # schrijft dit (write_settings filtert het uit elk verzoek van de klant).
    if isinstance(rauw.get("ai_pakket"), dict):
        uit["ai_pakket"] = rauw["ai_pakket"]
    groepen = rauw.get("vinted_groepen")
    if isinstance(groepen, list):
        uit["vinted_groepen"] = [g for g in
                                 dict.fromkeys(str(x).strip().lower() for x in groepen)
                                 if g in VINTED_GROEPEN_GELDIG]
    return uit


def schoon_moment(rauw) -> dict | None:
    """Een geldig herplaatsmoment, of None (= op elk moment, zoals altijd).

    Alles wat niet klopt wordt None en niet een gok. Een lege dagenlijst zou
    anders betekenen dat er nooit meer iets herplaatst wordt, en dat is precies
    het stille stilvallen waar een verkoper niets van merkt tot zijn
    advertenties weg zijn."""
    if not isinstance(rauw, dict):
        return None
    try:
        dagen = sorted({int(d) for d in (rauw.get("dagen") or []) if 0 <= int(d) <= 6})
        uur = int(rauw.get("uur"))
    except (TypeError, ValueError):
        return None
    if not dagen or not 0 <= uur <= 23:
        return None
    return {"dagen": dagen, "uur": uur}


def moment_staat_open(moment: dict | None, nu_utc) -> bool:
    """Is het nu (Nederlandse tijd) een gekozen dag en het gekozen uur?"""
    if not moment:
        return False
    from zoneinfo import ZoneInfo
    lokaal = nu_utc.astimezone(ZoneInfo(RELIST_TIJDZONE))
    return lokaal.weekday() in moment["dagen"] and lokaal.hour == moment["uur"]


def dagen_per_moment(moment: dict, weekdag: int) -> int:
    """Hoeveel dagen herplaatswerk er op deze gekozen dag samenkomt.

    Wie alleen op zondag kiest, krijgt op zondag het werk van zeven dagen. De
    dagelijkse grens per verkoper is zo berekend dat de hele voorraad binnen
    twintig dagen rond is; zonder deze vermenigvuldiging zou een wekelijkse
    keuze maar een zevende daarvan halen en verlopen de advertenties alsnog."""
    dagen = moment["dagen"]
    volgende = [d for d in dagen if d > weekdag]
    tot = (volgende[0] if volgende else dagen[0] + 7) - weekdag
    return max(1, tot)


def alle_relist_momenten() -> dict[str, dict]:
    """Per verkoper die een vast moment koos: dat moment. Eén aanroep."""
    uit: dict[str, dict] = {}
    try:
        for rij in fetch_all(lambda: get_db().table("platform_credentials")
                             .select("user_id,extra_data").eq("platform", RIJ)):
            moment = schoon_moment((rij.get("extra_data") or {}).get(RELIST_MOMENT))
            if moment:
                uit[rij["user_id"]] = moment
    except Exception as e:  # noqa: BLE001
        logger.warning("herplaatsmomenten niet gelezen: %s", e)
    return uit


def vinted_slot_uit(inst: dict) -> str:
    """De vaste tekst die op Vinted onder de advertentie komt, zie VINTED_SLOT."""
    inst = inst or {}
    modus = inst.get(VINTED_SLOT)
    if modus == "geen":
        return ""
    if modus == "eigen":
        return inst.get(SLOTTEKST_VINTED) or ""
    return inst.get("slottekst") or ""


def _als_tijd(waarde) -> datetime:
    if isinstance(waarde, str):
        waarde = datetime.fromisoformat(waarde.replace("Z", "+00:00"))
    return waarde if waarde.tzinfo else waarde.replace(tzinfo=timezone.utc)


def _aangemeld_op(user_id: str) -> datetime | None:
    """Wanneer dit account is gemaakt; None als dat niet te lezen is.

    Twee bronnen, want faalt dit voor iedereen dan staat herplaatsen bij alle oude
    klanten stil zonder dat iemand het ziet. De abonnementsrij ontstaat bij het eerste
    bezoek aan het dashboard en is dus nooit ouder dan het account."""
    if user_id in _AANGEMELD:
        return _AANGEMELD[user_id]
    try:
        waarde = _als_tijd(get_admin_db().auth.admin.get_user_by_id(user_id).user.created_at)
    except Exception as e:  # noqa: BLE001
        logger.error("aanmelddatum niet uit Auth gelezen voor %s: %s", user_id, e)
        try:
            rij = (get_db().table("subscriptions").select("created_at")
                   .eq("user_id", user_id).limit(1).execute().data or [])
            waarde = _als_tijd(rij[0]["created_at"])
        except Exception as e2:  # noqa: BLE001
            logger.error("aanmelddatum ook niet uit subscriptions voor %s: %s", user_id, e2)
            return None
    _AANGEMELD[user_id] = waarde
    return waarde


def _met_herplaatskeuze(user_id: str, inst: dict) -> dict:
    """Wat herplaatsen voor deze verkoper werkelijk doet. Zie AUTO_RELIST_GEKOZEN.

    Is de aanmelddatum niet te lezen, dan wachten we: een ronde later herplaatsen kost
    niets, een advertentie weghalen waar niemand om vroeg is niet terug te draaien."""
    uit = dict(inst)
    uit[VERLENGEN_AAN] = bool(inst.get("auto_relist", True))
    if not inst.get(AUTO_RELIST_GEKOZEN):
        aangemeld = _aangemeld_op(user_id)
        if aangemeld is None or aangemeld >= EIGEN_KEUZE_VANAF:
            uit["auto_relist"] = False
    return uit


def _opgeslagen(user_id: str) -> dict | None:
    rij = (get_db().table("platform_credentials").select("extra_data")
           .eq("user_id", user_id).eq("platform", RIJ).limit(1).execute().data or [])
    return rij[0].get("extra_data") if rij else None


def lees(user_id: str) -> dict:
    """De instellingen van één verkoper, altijd compleet en altijd binnen bereik."""
    try:
        rauw = _opgeslagen(user_id)
    except Exception as e:  # noqa: BLE001 — een instelling mag nooit een pagina slopen
        logger.warning("instellingen niet gelezen voor %s: %s", user_id, e)
        return _met_herplaatskeuze(user_id, dict(STANDAARD))
    return _met_herplaatskeuze(user_id, _schoon(rauw))


def schrijf(user_id: str, wijziging: dict) -> dict:
    """Instellingen bijwerken. Geeft terug wat er daadwerkelijk is opgeslagen,
    zodat het scherm de begrensde waarde toont en niet wat er is ingetikt."""
    wijziging = dict(wijziging or {})
    wijziging.pop(AUTO_RELIST_GEKOZEN, None)
    if "auto_relist" in wijziging:
        wijziging[AUTO_RELIST_GEKOZEN] = True
    # Van wat er OPGESLAGEN staat uitgaan, niet van `lees`: anders zou een opslag
    # van iets anders de afgeleide "uit" als vaste waarde wegschrijven.
    nieuw = _schoon({**_schoon(_opgeslagen(user_id)), **wijziging})
    db = get_db()
    db.table("platform_credentials").upsert(
        {"user_id": user_id, "platform": RIJ, "extra_data": nieuw},
        on_conflict="user_id,platform",
    ).execute()
    return _met_herplaatskeuze(user_id, nieuw)


VINTED_HERPLAATSEN_UIT = (
    "Refreshing and relisting on Vinted is switched off. Vinted's terms (since "
    "5 October 2026) forbid external tools and deleting and re-adding the same "
    "item, and breaking them can get your account blocked. You can switch it on "
    "in Preferences, at your own risk.")


def vinted_herplaatsen_toegestaan(user_id: str) -> bool:
    """Heeft deze verkoper verversen en herplaatsen op Vinted bewust aangezet?

    Bij twijfel NEE: lukt het lezen van de instelling niet, dan blijft het uit.
    Dit is het enige antwoord waar elk herplaatspad op Vinted langs moet."""
    try:
        inst = lees(user_id)
        if inst.get(VINTED_MODUS) == "plaatsklaar":
            return False
        return inst.get("vinted_herplaatsen", False) is True
    except Exception as e:  # noqa: BLE001
        logger.warning("vinted_herplaatsen niet gelezen voor %s: %s", user_id, e)
        return False


def kanalen_uit(user_id: str) -> list[str]:
    """De kanalen die geen enkele opdracht of scan krijgen: losgekoppeld, of Vinted in
    de stand plaatsklaar. Bij twijfel (instelling onleesbaar) blijft alles zoals het was."""
    try:
        inst = lees(user_id)
        uit = list(inst.get(KANALEN_UIT) or [])
        if inst.get(VINTED_MODUS) == "plaatsklaar" and "vinted" not in uit:
            uit.append("vinted")
        return uit
    except Exception as e:  # noqa: BLE001
        logger.warning("kanalen_uit niet gelezen voor %s: %s", user_id, e)
        return []


def kanaal_uit(user_id: str, platform: str | None) -> bool:
    return bool(platform) and platform in kanalen_uit(user_id)


def vinted_plaatsklaar(user_id: str) -> bool:
    try:
        return lees(user_id).get(VINTED_MODUS) == "plaatsklaar"
    except Exception as e:  # noqa: BLE001
        logger.warning("vinted_modus niet gelezen voor %s: %s", user_id, e)
        return False


def kanaal_uit_melding(platform: str, user_id: str | None = None) -> str:
    if platform == "vinted" and user_id and vinted_plaatsklaar(user_id):
        return ("Vinted is in ready-to-post mode, so Omnivaleur does not touch Vinted. "
                "Go to Preferences, Vinted, search the item and press Prepare to copy everything, then post it yourself.")
    naam = {"marktplaats": "Marktplaats", "2dehands": "2dehands", "vinted": "Vinted",
            "facebook": "Facebook Marketplace"}.get(platform, platform)
    return (f"{naam} is disconnected, so nothing is placed or changed there. "
            f"You can reconnect it under Platforms.")


def verkoopvraag_aan(user_id: str) -> bool:
    """Wil deze verkoper de vraag "is dit verkocht?" krijgen?

    Bij twijfel ja. Een hik in de instellingen mag nooit stilzwijgend een
    verkoopsignaal weggooien: dan verdwijnt een echte verkoop uit de omzet en
    blijft het artikel op de andere kanalen staan. Zie VERKOOPVRAAG."""
    try:
        return bool(lees(user_id).get(VERKOOPVRAAG, True))
    except Exception as e:  # noqa: BLE001
        logger.warning("verkoopvraag-instelling niet gelezen voor %s: %s", user_id, e)
        return True

def webshop_met_rust(user_id: str, db=None) -> bool:
    """Wil deze verkoper zelf de voorraad in zijn webshop bijhouden? Zie
    WEBSHOP_MET_RUST. Bij een hik in de instellingen: nee, het oude gedrag."""
    try:
        rij = ((db or get_db()).table("platform_credentials").select("extra_data")
               .eq("user_id", user_id).eq("platform", RIJ).limit(1).execute().data or [])
        return bool(_schoon(rij[0].get("extra_data") if rij else None).get(WEBSHOP_MET_RUST, False))
    except Exception as e:  # noqa: BLE001
        logger.warning("webshop-instelling niet gelezen voor %s: %s", user_id, e)
        return False

def verzending_2dh_regel(user_id: str, db=None) -> dict | None:
    """Wanneer 2dehands het Marktplaats-bedrag van deze verkoper overneemt:
    {"woorden": [...], "brief_onder": centen}. Zie VERZENDING_2DH_WOORDEN en
    VERZENDING_2DH_BRIEF_ONDER. None = niet te lezen: een storing is geen
    antwoord, dus dan legt de aanroeper niets vast."""
    try:
        rij = ((db or get_db()).table("platform_credentials").select("extra_data")
               .eq("user_id", user_id).eq("platform", RIJ).limit(1).execute().data or [])
    except Exception as e:  # noqa: BLE001
        logger.warning("verzendregel niet gelezen voor %s: %s", user_id, e)
        return None
    schoon = _schoon(rij[0].get("extra_data") if rij else None)
    return {"modus": schoon[VERZENDING_2DH_MODUS],
            "woorden": schoon[VERZENDING_2DH_WOORDEN],
            "brief_onder": schoon[VERZENDING_2DH_BRIEF_ONDER],
            "vast_cents": schoon[VERZENDING_2DH_VAST]}


def afgeleide_modus(regel: dict) -> str:
    """De keuze bij wie er nog geen maakte: "regel" als er een grens of woord
    staat, anders "standaard". Werkt op de instellingen én op een regel."""
    woorden = regel.get(VERZENDING_2DH_WOORDEN, regel.get("woorden"))
    grens = regel.get(VERZENDING_2DH_BRIEF_ONDER, regel.get("brief_onder"))
    return "regel" if (woorden or grens) else "standaard"


def modus_van(regel: dict) -> str:
    modus = regel.get("modus")
    return modus if modus in VERZENDING_2DH_MODI else afgeleide_modus(regel)


def titel_neemt_over(regel: dict, titel: str) -> bool:
    """Staat er een woord uit de regel in de titel? Dan geldt het eigen bedrag,
    wat het ook is (bij Egbert: een rugpatch van EUR 4,95 is een brief)."""
    if modus_van(regel) != "regel":
        return False
    t = str(titel or "").lower()
    return any(w in t for w in regel.get("woorden") or [])


def vast_bedrag(regel: dict) -> int | None:
    """Het vaste bedrag (centen) voor elk 2dehands-artikel, of None als de
    verkoper die keuze niet maakte. Alleen bij modus "vast" met een geldig bedrag."""
    if regel.get("modus") != "vast":
        return None
    cents = regel.get("vast_cents")
    if isinstance(cents, int) and not isinstance(cents, bool) and cents >= VERZENDING_2DH_VAST_MIN:
        return cents
    return None


def heeft_marktplaats_nodig(regel: dict, titel: str) -> bool:
    """Doet het Marktplaats-bedrag voor dit artikel ertoe? Zo niet, dan hoeft
    Marktplaats niet eens gevraagd: het wordt Bpost (of het vaste bedrag)."""
    modus = modus_van(regel)
    if modus == "vast":
        return False
    if modus == "alles":
        return True
    return modus == "regel" and (bool(regel.get("brief_onder")) or titel_neemt_over(regel, titel))


def neemt_bedrag_over(regel: dict, titel: str, cents) -> bool:
    """Krijgt dit artikel op 2dehands het eigen Marktplaats-bedrag `cents`?"""
    modus = modus_van(regel)
    if modus == "alles":
        return isinstance(cents, int) and cents > 0
    if modus != "regel":
        return False
    if titel_neemt_over(regel, titel):
        return True
    return isinstance(cents, int) and 0 < cents < int(regel.get("brief_onder") or 0)

def alle_relist_dagen() -> dict[str, int]:
    """Per verkoper het ingestelde aantal dagen, voor de dagelijkse ronde.

    Eén aanroep in plaats van een aanroep per advertentie: die ronde loopt over
    duizenden regels en mag de database niet duizend keer bevragen.
    """
    uit: dict[str, int] = {}
    try:
        # fetch_all: een gewone select stopt stilzwijgend bij 1.000 rijen, en dan
        # draaien de verkopers daarboven op de standaardinstelling in plaats van
        # de hunne.
        for rij in fetch_all(lambda: get_db().table("platform_credentials")
                             .select("user_id,extra_data").eq("platform", RIJ)):
            uit[rij["user_id"]] = _schoon(rij.get("extra_data"))["relist_dagen"]
    except Exception as e:  # noqa: BLE001
        logger.warning("instellingen niet gelezen: %s", e)
    return uit


def fabrikant(user_id: str) -> dict:
    """De verantwoordelijke partij van deze verkoper, of een leeg blok.

    Apart van `lees` omdat de publicatiekant hier maar drie velden van nodig
    heeft en die één op één de namen van het Marktplaats-formulier volgen.

    Staat de schakelaar uit, dan geeft dit een LEEG blok terug — dan wordt er
    niets ingevuld op het formulier en wordt er ook niets geëist voor het
    publiceren. Zie FABRIKANT_MEESTUREN."""
    s = lees(user_id)
    if not s.get(FABRIKANT_MEESTUREN, True):
        return {"manufacturer_name": "", "manufacturer_address": "",
                "manufacturer_email": ""}
    return {
        "manufacturer_name": s.get("fabrikant_naam") or "",
        "manufacturer_address": s.get("fabrikant_adres") or "",
        "manufacturer_email": s.get("fabrikant_email") or "",
    }


def locatie(user_id: str) -> dict:
    """Waar deze verkoper staat, in de namen die de extensie op het formulier zet.

    Leeg blok = niets doen. Dat is bewust: wie hier niets invult houdt precies
    het gedrag dat hij altijd had, namelijk het contactblok zoals het uit zijn
    account komt. Zie LOCATIE_VELDEN."""
    s = lees(user_id)
    return {
        "location_country": s.get("locatie_land") or "",
        "location_city": s.get("locatie_plaats") or "",
        "location_postcode": s.get("locatie_postcode") or "",
    }


def fabrikant_compleet(user_id: str) -> bool:
    return all(fabrikant(user_id).values())


def fabrikant_verplicht(user_id: str) -> bool:
    """Moeten we het publiceren tegenhouden als het blok niet compleet is?

    Alleen als de verkoper het wíl meesturen. Staat de schakelaar uit, dan is
    een leeg blok zijn eigen keuze en geen ontbrekend gegeven."""
    return bool(lees(user_id).get(FABRIKANT_MEESTUREN, True))


# De radiowaarden zoals Marktplaats ze zelf op het formulier zet, live afgelezen
# op 21-08-2026: XS = Brievenbuspakje (0-2kg), S = Klein (0-3kg),
# M = Gemiddeld (0-10kg), L = Groot pakket (10-23kg).
PAKKET_KLEIN = "XS"
PAKKET_GROOT = "L"


def verzendkeuzes(user_id: str, prijs) -> dict:
    """Levering en pakketgrootte voor één advertentie.

    De pakketgrootte hangt van de prijs af: onder de door de verkoper ingestelde
    grens past het in een brievenbuspakje, daarboven wil hij het als groot pakket
    verzekerd versturen. Staat de grens op 0, dan bemoeien we ons er niet mee."""
    s = lees(user_id)
    uit = {"levering": s.get("levering") or "beide"}
    grens = int(s.get("pakket_grens") or 0)
    if grens:
        try:
            uit["pakket"] = PAKKET_KLEIN if float(prijs or 0) < grens else PAKKET_GROOT
        except (TypeError, ValueError):
            pass
    # Alleen meesturen als de verkoper het koos: zonder sleutel doet de extensie
    # niets en blijft het formulier zoals Marktplaats het klaarzet.
    cents = s.get(MP_ZELF_VERZENDEN)
    if isinstance(cents, int) and not isinstance(cents, bool) and cents >= MP_ZELF_VERZENDEN_MIN:
        uit[MP_ZELF_VERZENDEN] = cents
    if s.get(MP_KOPERSBESCHERMING) == "uit":
        uit[MP_KOPERSBESCHERMING] = "uit"
    # Bieden hoort bij dezelfde uitgifte (zelfde drie aanroepers). Alleen "aan"
    # gaat mee; zonder sleutel doet de extensie wat hij altijd deed.
    if s.get(BIEDEN_STANDAARD) == "aan":
        uit[BIEDEN_STANDAARD] = "aan"
    if s.get(TWEEDEHANDS_FRANS) == "aan":
        uit[TWEEDEHANDS_FRANS] = "aan"
    return uit
