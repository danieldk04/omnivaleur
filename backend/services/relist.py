"""
Listing refresh ("bump old listings back up").

Every strategy here operates only within each platform's own rules — nothing
fakes engagement, spoofs bot traffic, or evades a platform's abuse detection.
Nothing is "guaranteed" to change ranking; it's rate-limited on purpose so it
can't look like scripted spam.

Per-platform, what's actually available differs a lot:

- "content" (Vinted only): light edit of an existing listing — shuffles the
  photos EXCEPT the first/main one (needs 3+ photos), price/title/description
  left untouched. Lowest impact, zero account risk. Not offered for
  Marktplaats/2dehands because there's no verified edit-page automation for
  them yet (see extension/content/marktplaats.js — it only implements the
  create/delete flow) and shipping an unverified DOM script here would be a
  reliability risk, not a safety one — it would just silently fail.

- "relist" (Vinted, Marktplaats, 2dehands): legitimate delete + re-create,
  the only way to get a new listing timestamp on platforms that sort
  "Newest" by creation date. Reuses the extension's existing, already-proven
  create/delete job flow — no new browser automation. Rate-limited per
  listing and per user/day, re-create step delayed with jitter.

- "renew" (Etsy only): Etsy's own official renewal mechanism — PATCH the
  listing's state to 'active', which Etsy's API documents as re-charging the
  listing fee and refreshing the listing. This is an intended platform
  feature, not a workaround, and is the only strategy here that's an actual
  first-party "refresh" action rather than an inferred side-effect of
  delete+recreate.

- "relist_ended" (eBay only): republish an offer that has ALREADY ended,
  via eBay's own offer/publish endpoint (their "relist" flow). This never
  touches a live listing — eBay's duplicate-listing policy prohibits two
  active listings for the same item, so bumping an active eBay listing is
  explicitly NOT implemented here.
"""
from __future__ import annotations
import logging
import random
import uuid
from datetime import datetime, timezone, timedelta
from backend.database import get_db, fetch_all, naast_de_lus, eerste_rij, IN_BROK
from backend.platforms import get_platform
from backend.services.crosslist import _exec

logger = logging.getLogger(__name__)


def _met_slottekst(gelokaliseerd: dict, platform: str, user_id: str) -> dict:
    """De omschrijving met de vaste slottekst van de verkoper, zoals bij publiceren.

    WAAROM DIT ER IS (29-09-2026, Henriette van Zilverwebsite). Van de eerste 26
    herplaatsingen op Marktplaats stonden er 26 zonder de vaste tekst onder de
    advertentie (en zonder het artikelnummer dat daarvoor hoort). refresh_listing
    zette het resultaat van de vertaling rechtstreeks in de plaatsopdracht; alleen
    publish_to_platforms (_pick) en de reddingsronde voegden de slottekst toe. Het
    ging alleen goed als de tekst in het dashboard hem al bevatte, en dat is bij
    ingelezen advertenties met een aangevulde tekst niet zo.

    Zelfde regels als _pick in publish_to_platforms: eBay zonder slottekst en
    zonder webadressen, Marktplaats en 2dehands met slottekst maar zonder
    webadressen (dat kost EUR 9,00), de rest met slottekst.
    """
    from backend.services.crosslist import (slotteksten_van, omschrijving_met_slot,
                                            _zonder_slot, _zonder_links, _zonder_hekjes)
    slot, slot_vinted = slotteksten_van(user_id)
    beschrijving = str(gelokaliseerd.get("description") or "")
    titel = str(gelokaliseerd.get("title") or "")
    if platform == "ebay":
        beschrijving = _zonder_links(_zonder_slot(_zonder_slot(beschrijving, slot), slot_vinted))
        titel = _zonder_links(titel)
    else:
        beschrijving = omschrijving_met_slot(beschrijving, platform, slot, slot_vinted)
        if platform in ("marktplaats", "2dehands"):
            beschrijving = _zonder_hekjes(_zonder_links(beschrijving))
            titel = _zonder_hekjes(_zonder_links(titel))
    return {**gelokaliseerd, "title": titel, "description": beschrijving}


def _met_fabrikant(payload: dict, platform: str, user_id: str) -> dict:
    """Marktplaats en 2dehands eisen de EU-verantwoordelijke partij. Die hoort bij
    de verkoper, niet bij het artikel, dus hij wordt er hier bij gezet."""
    if platform not in ("marktplaats", "2dehands"):
        return payload
    try:
        from backend.services.instellingen import fabrikant, verzendkeuzes, locatie
        return {**payload, **fabrikant(user_id), **locatie(user_id),
                **verzendkeuzes(user_id, payload.get("price"))}
    except Exception:  # noqa: BLE001 — liever plaatsen zonder dan niet plaatsen
        return payload


# Extension-driven platforms: relist reuses their existing, already-working
# create/delete job flow. No new browser automation is introduced here.
EXTENSION_RELIST_PLATFORMS = {"vinted", "marktplaats", "2dehands"}

# Per-platform: which refresh strategies are actually offered.
PLATFORM_STRATEGIES = {
    "vinted": {"content", "relist"},
    "marktplaats": {"relist"},
    "2dehands": {"relist"},
}

REFRESH_CAPABLE_PLATFORMS = set(PLATFORM_STRATEGIES.keys())

# Safety limits — deliberately conservative. These exist to keep the
# behavior indistinguishable from a normal seller tidying up their shop.
MIN_COOLDOWN_DAYS = 14          # can't refresh the same listing more than 1x/14d
MAX_REFRESHES_PER_USER_PER_DAY = 8

# Marktplaats is strenger dan Vinted, en het verschil is principieel: op Vinted
# is "bump" een functie van het platform zelf, op Marktplaats kost bovenaan komen
# geld. Weghalen en opnieuw plaatsen is daar dus niet gewoon opruimen maar het
# omzeilen van een betaalde dienst — precies waar Marktplaats op let. Daarom een
# eigen, ruimere afkoeltijd per kanaal in plaats van één getal voor alles.
#
# Bijkomend: Marktplaats-advertenties worden na 27 dagen sowieso al automatisch
# opnieuw geplaatst (relist_expiring_marktplaats). Een handmatige verversing komt
# daar bovenop, dus 21 dagen zorgt dat die twee elkaar niet opstapelen.
COOLDOWN_DAYS_PER_PLATFORM = {
    "marktplaats": 21,
    "2dehands": 21,
    "vinted": 28,
}
MAX_MP_REFRESHES_PER_USER_PER_DAY = 3


def _cooldown_days(platform: str) -> int:
    return COOLDOWN_DAYS_PER_PLATFORM.get(platform, MIN_COOLDOWN_DAYS)
RELIST_DELAY_MIN_MINUTES = 45   # recreate happens 45min-4h after delete
RELIST_DELAY_MAX_MINUTES = 240
# Vinted (05-10-2026): wie het toch aanzet, laat het artikel eerst 6 tot 24 uur
# weg zijn in plaats van 45 minuten tot 4 uur. Weghalen en direct terugzetten is
# het patroon waar de nieuwe voorwaarden (par. 6) tegen zijn.
VINTED_DELAY_MIN_MINUTES = 360
VINTED_DELAY_MAX_MINUTES = 1440
CONTENT_PRICE_JITTER_PCT = 0.02  # +/-2% nudge, rounded to a sane price


# Hoe lang werk mag blijven hangen voordat we ingrijpen. Een baan wacht normaal
# hooguit uren: hij loopt zodra de computer met de extensie aan staat. Drie dagen
# is dus geen drukte meer maar een storing.
VASTGELOPEN_NA_DAGEN = 3
# Zo lang blijft de afmelding van een verkocht artikel op de computer wachten.
VERKOCHT_AFMELDEN_DAGEN = 30

# EEN GROTE REEKS DIE GEWOON LOOPT IS GEEN STORING (05-11-2026, Goudlief). Zij zette
# op 31-10 duizenden plaatsingen klaar; de wachtrij deed er 50 tot 320 per kanaal per
# dag, en de veger blies na drie dagen 500 per ronde af terwijl haar extensie gewoon
# werkte. Plaatsen en verlengen wachten daarom zolang er op dat kanaal de afgelopen
# drie dagen nog iets lukte, met dit als bovengrens.
LOPENDE_REEKS_MAX_DAGEN = 14

# HOE LANG "DE EXTENSIE DRAAIT" NOG WAAR IS.
#
# Elke ronde langs de wachtrij stempelt extension_heartbeat.last_seen. Is die
# stempel van de afgelopen dag, dan stond de computer aan en draaide de
# extensie; dan is "zet je computer aan" aantoonbaar onzin.
KORTGELEDEN_GEZIEN = timedelta(hours=24)


def _waarom_bleef_het_staan(db, user_id: str, nu: datetime) -> str:
    """De uitleg bij een opdracht die drie dagen bleef staan, uit de feiten.

    WAAROM DIT ER IS (19-09-2026). Hier stond één vaste zin: "Zet je computer met
    de Omnivaleur-extensie aan en probeer het opnieuw." Bij een klant op proef
    was die zin aantoonbaar onwaar. Zijn extensie was op 18-09 om 19:04 nog
    gezien en had diezelfde dag 55 advertenties geplaatst; zijn computer stond
    dus gewoon aan. Hij had er 232 in één keer klaargezet, de wachtrij doet er
    ongeveer één per minuut en loopt alleen door zolang zijn browser openstaat,
    en na drie dagen kregen twaalf ervan de schuld in de schoenen geschoven.

    Bij twee andere klanten klopte de zin net zo min: hun abonnement liep niet
    meer, dus de server wéigerde werk uit te geven. Hun computer aanzetten had
    niets veranderd.

    Drie oorzaken, drie teksten, en alle drie afgeleid uit iets wat we echt
    hebben gemeten. Weten we het niet zeker, dan blijft de oude tekst staan: die
    is dan de meest waarschijnlijke en hij vraagt niets onmogelijks.
    """
    return ("Deze opdracht stond meer dan "
            f"{VASTGELOPEN_NA_DAGEN} dagen te wachten en is niet uitgevoerd. "
            + _oorzaak_zin(db, user_id, nu))


def _verlopen_herplaatsing(db, user_id: str, nu: datetime) -> str:
    """Zelfde uitleg, maar dan bij een herplaatsing die halverwege bleef staan."""
    return ("Deze herplaatsing stond meer dan "
            f"{VASTGELOPEN_NA_DAGEN} dagen te wachten en is niet uitgevoerd: de "
            "oude advertentie is nooit weggehaald en staat dus nog gewoon online. "
            "Er is niets opnieuw geplaatst. "
            + _oorzaak_zin(db, user_id, nu))


def _oorzaak_zin(db, user_id: str, nu: datetime) -> str:
    """Alleen de oorzaak, uit wat we van deze klant gemeten hebben."""
    try:
        from backend.services.billing import evaluate_access
        sub = eerste_rij(db.table("subscriptions").select("*")
                         .eq("user_id", user_id).limit(1).execute())
        oordeel = evaluate_access(sub)
        if not oordeel.get("allowed"):
            return ("Je abonnement liep in die dagen niet meer, en zonder lopend "
                    "abonnement geeft de server geen werk uit. Zet Pro weer aan en "
                    "plaats hem opnieuw.")
    except Exception as e:  # noqa: BLE001 — een uitleg mag de opruimronde nooit breken
        logger.warning("uitleg: abonnement niet na te gaan voor %s: %s", user_id, e)

    try:
        hb = eerste_rij(db.table("extension_heartbeat").select("last_seen")
                        .eq("user_id", user_id).limit(1).execute())
        gezien = _tijd(hb.get("last_seen")) if hb else None
    except Exception as e:  # noqa: BLE001
        logger.warning("uitleg: hartslag niet na te gaan voor %s: %s", user_id, e)
        gezien = None

    if gezien and nu - gezien < KORTGELEDEN_GEZIEN:
        return ("Aan jou lag het niet: je computer stond aan en de extensie draaide "
                "nog "
                f"{gezien.strftime('%d-%m-%Y om %H:%M')} (UTC). De wachtrij was "
                "alleen te lang om er binnen drie dagen aan toe te komen; er gaat "
                "ongeveer één advertentie per minuut doorheen, en alleen zolang je "
                "browser openstaat. Plaats hem opnieuw, dan gaat hij weer mee.")
    if gezien:
        return ("De extensie is voor het laatst gezien op "
                f"{gezien.strftime('%d-%m-%Y om %H:%M')} (UTC). Zet je computer met "
                "de Omnivaleur-extensie aan en probeer het opnieuw.")
    return "Zet je computer met de Omnivaleur-extensie aan en probeer het opnieuw."


def _tijd(waarde) -> datetime | None:
    """Een tijdstempel uit de database, of None als hij er niet is of niet klopt."""
    if not waarde:
        return None
    try:
        t = datetime.fromisoformat(str(waarde).replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def _reeks_loopt_nog(db, user_id: str, platform: str, sinds: str) -> bool:
    return bool(db.table("jobs").select("id").eq("user_id", user_id).eq("platform", platform)
                .eq("status", "done").gte("done_at", sinds).limit(1).execute().data)


def _oude_banen(db, grens: str, nu: datetime, limiet: int = 500) -> list:
    """Wat de veger deze ronde mag oppakken, zonder banen van een lopende reeks.

    Eerst alleen de lichte kolommen, op volgorde: anders vullen 1.000 wachtende
    plaatsingen van een klant de hele ronde en komt niemand anders meer aan de beurt.
    """
    hard = (nu - timedelta(days=LOPENDE_REEKS_MAX_DAGEN)).isoformat()
    loopt: dict = {}
    ids: list = []
    vanaf = None
    for _ in range(10):
        vraag = (db.table("jobs").select("id,user_id,platform,action,created_at")
                 .in_("status", ["pending", "claimed"]).lt("created_at", grens)
                 .order("created_at").limit(1000))
        if vanaf:
            vraag = vraag.gt("created_at", vanaf)
        rijen = vraag.execute().data or []
        for r in rijen:
            if r.get("action") in ("create", "extend") and (r.get("created_at") or "") > hard:
                k = (r.get("user_id"), r.get("platform"))
                if k not in loopt:
                    loopt[k] = _reeks_loopt_nog(db, k[0], k[1], grens)
                if loopt[k]:
                    continue
            ids.append(r["id"])
        if len(ids) >= limiet or len(rijen) < 1000:
            break
        vanaf = rijen[-1]["created_at"]
    ids = ids[:limiet]
    banen: list = []
    for i in range(0, len(ids), 100):
        banen += (db.table("jobs").select("id,user_id,item_id,platform,action,created_at,payload")
                  .in_("id", ids[i:i + 100]).execute().data or [])
    return banen


async def herstel_vastgelopen_werk() -> dict:
    """Advertenties die halverwege een herplaatsing bleven steken weer vlot trekken.

    Waarom dit nodig is. Een herplaatsing bestaat uit twee stappen: eerst weg bij
    het platform, daarna opnieuw plaatsen. Tussen die twee stappen staat de
    advertentie op 'relisting'. Blijft de tweede stap liggen — de computer stond
    uit, de baan liep vast, de verkoper sloot de browser — dan blijft hij daar
    staan. Voor de verkoper betekent dat: zijn advertentie is weg bij Marktplaats
    en komt niet terug, en niets in het scherm vertelt hem dat.

    Gemeten op 18-08-2026: 53 advertenties stonden op 'relisting', waarvan 17
    zonder enige openstaande opdracht om ze terug te zetten. Die waren dus
    definitief verdwenen zonder dat iemand het wist.

    Deze opruimer doet twee dingen, en geen van beide raadt iets:
      1. Staat een advertentie op 'relisting' zonder openstaande plaatsingsbaan,
         dan zetten we die baan alsnog klaar.
      2. Staat een baan langer dan drie dagen te wachten, dan zetten we hem op
         fout met een leesbare uitleg, zodat hij in het dashboard zichtbaar wordt
         in plaats van eeuwig stil te blijven staan.
    """
    db = get_db()
    grens = (datetime.now(timezone.utc) - timedelta(days=VASTGELOPEN_NA_DAGEN)).isoformat()
    hersteld, gemeld, teruggenomen, afgesloten = 0, 0, 0, 0

    try:
        vast = ((await naast_de_lus(lambda: db.table("listings")
                .select("id,item_id,platform,platform_listing_id,last_refreshed_at")
                .eq("status", "relisting").limit(1000).execute())).data or [])
    except Exception as e:  # noqa: BLE001
        logger.warning("herstel: kon vastgelopen advertenties niet lezen: %s", e)
        return {"hersteld": 0, "gemeld": 0}

    for rij in vast:
        try:
            lopend = ((await naast_de_lus(lambda: db.table("jobs").select("id,scheduled_for,created_at")
                      .eq("item_id", rij["item_id"]).eq("platform", rij["platform"])
                      .eq("action", "create").in_("status", ["pending", "claimed", "running"])
                      .limit(5).execute())).data or [])
            # IS DE OUDE ADVERTENTIE WEL ECHT WEG? (03-09-2026, Toon)
            #
            # Een kale plaatsing hoort alleen bij een verwijdering die is
            # afgerond. Is die verlopen, afgebroken of door de verkoper zelf
            # geannuleerd, dan staat de oude advertentie gewoon nog online en
            # zet een nieuwe plaatsing er een tweede naast. Toon annuleerde om
            # 02:34 drie herplaatsingen; om 17:44 stonden hier drie kale
            # plaatsingen voor klaar. Bij twee andere verkopers gebeurde
            # hetzelfde via de driedagenveger, met de oude advertentie nog
            # aantoonbaar live (HTTP 200).
            laatste = ((await naast_de_lus(lambda: db.table("jobs")
                        .select("id,user_id,item_id,platform,status,created_at,payload")
                        .eq("item_id", rij["item_id"]).eq("platform", rij["platform"])
                        .eq("action", "delete").order("created_at", desc=True)
                        .limit(1).execute())).data or [None])[0]
            if laatste and laatste.get("status") in ("pending", "claimed", "running"):
                continue          # het weghalen komt nog; de plaatsing volgt daarna
            if not laatste or laatste.get("status") != "done":
                teruggenomen += await _herplaatsing_terugnemen(db, rij, laatste, lopend)
                continue
            if lopend:
                continue          # er komt nog werk aan, afblijven

            # IS DE HERPLAATSING STIEKEM AL GELUKT? (05-09-2026, Amanda Haas)
            #
            # Deze ronde ging er vanuit dat een rij op 'relisting' betekent dat de
            # nieuwe advertentie er nog niet is. Dat klopte niet: de afronding zette
            # de nieuwe advertentie in een NIEUWE rij en liet deze op 'relisting'
            # staan. Dus zag deze ronde elke zes uur een "vastgelopen" herplaatsing
            # die allang gelukt was, en zette er nog een advertentie voor klaar.
            # Gemeten bij Amanda: drie artikelen met drie tot vier identieke
            # Marktplaats-advertenties naast elkaar, en elke dag kwam er eentje bij.
            #
            # Staat er een andere, levende advertentie voor hetzelfde artikel op
            # hetzelfde kanaal? Dan is dat de vervanger. Deze rij is dan geschiedenis
            # en gaat op 'delisted' — niet op een nieuwe plaatsing.
            levend = ((await naast_de_lus(lambda: db.table("listings")
                      .select("id,platform_listing_id,listed_at")
                      .eq("item_id", rij["item_id"]).eq("platform", rij["platform"])
                      .eq("status", "active").limit(5).execute())).data or [])
            vervanger = next((l for l in levend
                              if str(l.get("platform_listing_id") or "")
                              != str(rij.get("platform_listing_id") or "")), None)
            if vervanger:
                await naast_de_lus(lambda: db.table("listings").update({
                    "status": "delisted",
                    "error_message": None,
                }).eq("id", rij["id"]).eq("status", "relisting").execute())
                logger.info("herstel: herplaatsing van item %s op %s was al gelukt "
                            "(advertentie %s staat live) — oude rij afgesloten",
                            rij["item_id"], rij["platform"],
                            vervanger.get("platform_listing_id"))
                afgesloten += 1
                continue

            item = eerste_rij(await naast_de_lus(lambda: db.table("items").select("*").eq("id", rij["item_id"])
                    .limit(1).execute()))
            if not item:
                continue
            # DEZELFDE ADVERTENTIE ALS DE OORSPRONKELIJKE, DUS OOK IN DEZELFDE
            # TAAL EN MET DEZELFDE SLOTTEKST (04-09-2026, Daniel).
            #
            # Hier stond de kale databaserij. Op Marktplaats en 2dehands is dat de
            # Engelse tekst die de verkoper in het dashboard intikt — de vertaling
            # naar het Nederlands gebeurt pas in de publicatiestroom. Een
            # advertentie die door deze ronde werd teruggezet kwam dus in het
            # Engels online, met de titel en de omschrijving van het dashboard, en
            # zonder de vaste slottekst van de verkoper. Aangetroffen: "(1357)
            # Lilac Profuomo Shirt - Men 45 - New With Tags" op marktplaats.nl.
            #
            # publish_to_platforms en refresh_listing deden dit allang goed; dit
            # was het enige pad dat een 'create' klaarzette zonder erlangs te
            # gaan. Zie ook _zet_taal_goed in backend/api/jobs.py: dat is het
            # vangnet voor het geval er ooit nog zo'n pad bijkomt.
            from backend.services.crosslist import (localize_item_for_platform,
                                                    slotteksten_van, omschrijving_met_slot,
                                                    _zonder_links)
            gelokaliseerd = await localize_item_for_platform(item, rij["platform"])
            beschrijving = omschrijving_met_slot(gelokaliseerd.get("description") or "",
                                                 rij["platform"], *slotteksten_van(item["user_id"]))
            titel = gelokaliseerd.get("title") or ""
            # Ook hier geen webadres in de tekst: op Marktplaats en 2dehands is
            # dat EUR 9,00 per plaatsing in plaats van een advertentie. Zie
            # _zonder_links, en _haal_links_eruit in backend/api/jobs.py voor de
            # laatste zeef die dit hoe dan ook opvangt.
            if rij["platform"] in ("marktplaats", "2dehands"):
                beschrijving = _zonder_links(beschrijving)
                titel = _zonder_links(titel)
            gelokaliseerd = {**gelokaliseerd, "title": titel, "description": beschrijving}
            (await naast_de_lus(lambda: db.table("jobs").insert({
                "user_id": item["user_id"],
                "item_id": rij["item_id"],
                "platform": rij["platform"],
                "action": "create",
                "status": "pending",
                # Deze plaatsing VERVANGT de rij die op 'relisting' staat; hij komt
                # er niet naast. Zie _rond_publicatie_af in backend/api/jobs.py.
                "payload": {**_met_fabrikant(gelokaliseerd, rij["platform"], item["user_id"]),
                            "_vervangt_listing_id": rij["id"]},
            }).execute()))
            hersteld += 1
        except Exception as e:  # noqa: BLE001
            logger.warning("herstel: kon %s niet vlot trekken: %s", rij["id"], e)

    # Werk dat al dagen stilstaat hoort zichtbaar te worden.
    try:
        oud = await naast_de_lus(lambda: _oude_banen(db, grens, datetime.now(timezone.utc)))
        # De banen die we hierboven zojuist zelf hebben ingepland zijn van
        # vandaag en vallen dus per definitie buiten deze grens.
        #
        # Een verlopen VERWIJDERING van een herplaatsing is meer dan een baan
        # die stilstond: de oude advertentie is nooit weggehaald en staat dus
        # nog online. Die herplaatsing nemen we in zijn geheel terug (advertentie
        # terug op 'active', gepaarde plaatsing mee geannuleerd, verversbeurt
        # teruggegeven), anders bleef de rij op 'relisting' hangen en zette de
        # reddingsronde hierboven er later een kale plaatsing naast.
        oud.sort(key=lambda b: 0 if b.get("action") == "delete" else 1)
        teruggenomen_paren: set = set()
        # Eén keer per klant uitzoeken waarom het bleef staan, niet één keer per
        # opdracht: bij 232 opdrachten van dezelfde verkoper zou dat 232 keer
        # dezelfde twee vragen aan de database zijn.
        uitleg_per_klant: dict = {}
        verlopen_per_klant: dict = {}
        for baan in oud:
            sleutel = (baan.get("item_id"), baan.get("platform"))
            if (baan.get("action") == "delete"
                    and (baan.get("payload") or {}).get("_refresh_rollback")):
                from backend.api.jobs import _neem_herplaatsing_terug
                nu_tn = datetime.now(timezone.utc)
                wie_tn = baan.get("user_id")
                if wie_tn not in verlopen_per_klant:
                    verlopen_per_klant[wie_tn] = await naast_de_lus(
                        lambda w=wie_tn: _verlopen_herplaatsing(db, w, nu_tn))
                await naast_de_lus(lambda b=baan: _neem_herplaatsing_terug(
                    db, b, nu_tn.isoformat(), verlopen_per_klant[wie_tn]))
                teruggenomen_paren.add(sleutel)
                gemeld += 1
                continue
            if baan.get("action") == "create" and sleutel in teruggenomen_paren:
                continue          # al meegenomen met zijn verwijdering
            # VERZENDKOSTEN BIJWERKEN OP 2DEHANDS WACHT MET OPZET (26-09-2026).
            # Die opdracht gaat alleen naar extensie 1.0.354 of nieuwer (zie
            # MINIMALE_2DH_BIJWERK_VERSIE in jobs.py), en een versie in de Chrome
            # Web Store kan dagen op goedkeuring wachten. Het zoekertje staat
            # ondertussen gewoon online, dus er gaat niets verloren. Na drie dagen
            # "mislukt" zou Egbert 96 rode meldingen krijgen, en de noodrem in
            # _bijwerken_2dh_staat_stil zou daarna alles vasthouden. Dus: drie
            # weken laten wachten, en daarna stil intrekken in plaats van als fout.
            pl_baan = baan.get("payload") or {}
            if baan.get("action") == "content_refresh" and pl_baan.get("_verzending_bijwerken"):
                gemaakt = baan.get("created_at") or ""
                if gemaakt > (datetime.now(timezone.utc) - timedelta(days=21)).isoformat():
                    continue
                (await naast_de_lus(lambda: db.table("jobs").update({
                    "status": "cancelled",
                    "done_at": datetime.now(timezone.utc).isoformat(),
                    "result": {"note": "De extensie werd in drie weken niet bijgewerkt; "
                                       "verzendkosten op 2dehands niet omgezet."},
                }).eq("id", baan["id"]).execute()))
                continue
            # Een prijswijziging wacht op dezelfde manier op een extensie-update
            # (MINIMALE_2DH_PRIJS_VERSIE); de advertentie staat gewoon online.
            if (baan.get("action") == "content_refresh" and pl_baan.get("_prijs_bijwerken")
                    and (baan.get("created_at") or "") > (datetime.now(timezone.utc) - timedelta(days=21)).isoformat()):
                continue
            # De reden hoort in 'result'. De tabel heeft geen 'error'-kolom, en
            # daarop schrijven laat deze hele opruimronde stilletjes mislukken.
            nu = datetime.now(timezone.utc)
            # VERKOCHT BLIJFT VERKOCHT (07-12-2026). Een afmelding van iets dat al
            # verkocht is verliep na drie dagen met de computer uit, en daarna
            # probeerde niemand het meer: bij Goudlief stonden stukken die op
            # 27 en 28-11 in de webshop waren verkocht nog op Marktplaats.
            if (baan.get("action") == "delete" and baan.get("item_id")
                    and (baan.get("created_at") or "") > (nu - timedelta(days=VERKOCHT_AFMELDEN_DAGEN)).isoformat()
                    and (await naast_de_lus(lambda b=baan: db.table("listings").select("id")
                         .eq("item_id", b["item_id"]).eq("status", "sold")
                         .limit(1).execute())).data):
                continue
            wie = baan.get("user_id")
            if wie not in uitleg_per_klant:
                uitleg_per_klant[wie] = await naast_de_lus(
                    lambda w=wie: _waarom_bleef_het_staan(db, w, nu))
            (await naast_de_lus(lambda: db.table("jobs").update({
                "status": "error",
                "done_at": nu.isoformat(),
                "result": {"error": uitleg_per_klant[wie]},
            }).eq("id", baan["id"]).execute()))
            gemeld += 1
    except Exception as e:  # noqa: BLE001
        logger.warning("herstel: kon oude banen niet melden: %s", e)

    if hersteld or gemeld or teruggenomen or afgesloten:
        logger.info("herstel: %d advertentie(s) opnieuw ingepland, %d vastgelopen baan/banen gemeld, "
                    "%d herplaatsing(en) teruggenomen, %d al geslaagde herplaatsing(en) afgesloten",
                    hersteld, gemeld, teruggenomen, afgesloten)
    return {"hersteld": hersteld, "gemeld": gemeld, "teruggenomen": teruggenomen,
            "afgesloten": afgesloten}


HERPLAATSING_TERUGGENOMEN = (
    "Relist taken back: the old listing was never removed, so it is still live here. "
    "Nothing was reposted, so there is no duplicate. It will be picked up again in a "
    "later relist round."
)



async def _herplaatsing_terugnemen(db, rij: dict, verwijderopdracht: dict | None,
                                   lopend: list[dict]) -> int:
    """Een herplaatsing waarvan het weghalen nooit is afgerond ongedaan maken.

    De advertentie staat nog online, dus 'active' is de waarheid. Elke
    klaarstaande plaatsing wordt ingetrokken: die zou er een tweede naast zetten.
    """
    now = datetime.now(timezone.utc).isoformat()
    for baan in lopend:
        await naast_de_lus(lambda b=baan: db.table("jobs").update({
            "status": "cancelled", "result": {"cancelled": HERPLAATSING_TERUGGENOMEN},
            "done_at": now,
        }).eq("id", b["id"]).execute())
    if verwijderopdracht:
        from backend.api.jobs import _neem_herplaatsing_terug
        await naast_de_lus(lambda: _neem_herplaatsing_terug(
            db, verwijderopdracht, now, HERPLAATSING_TERUGGENOMEN))
    # De rij zelf, mocht de verwijderopdracht een andere rij hebben aangewezen.
    await naast_de_lus(lambda: db.table("listings").update({
        "status": "active", "error_message": HERPLAATSING_TERUGGENOMEN,
    }).eq("id", rij["id"]).eq("status", "relisting").execute())
    logger.info("herstel: herplaatsing van item %s op %s teruggenomen (%d plaatsing(en) ingetrokken)",
                rij.get("item_id"), rij.get("platform"), len(lopend))
    return 1


class RefreshError(Exception):
    pass


async def zakelijk_account(db, user_id: str, platform: str) -> bool:
    """Is dit een zakelijk account op Marktplaats of 2dehands? Alleen "ja" als we
    het op zijn eigen advertentiepagina zagen staan; "weet niet" telt als nee, dan
    blijft alles werken zoals het deed. Zie _verkoper_soort in backend/api/jobs.py."""
    if platform not in ("marktplaats", "2dehands"):
        return False
    try:
        from backend.api.jobs import _verkoper_soort
        return (await naast_de_lus(lambda: _verkoper_soort(db, user_id, platform))) == "TRADER"
    except Exception as e:  # noqa: BLE001 — twijfel mag nooit iets blokkeren
        logger.warning("kon accountsoort niet nakijken voor %s/%s: %s", user_id, platform, e)
        return False


# Vanaf deze extensie kan vervangen ook bij een zakelijk account (28-09-2026).
#
# Het weghalen liep daar altijd vast op het lege persoonlijke overzicht: de
# extensie stopte zodra dat overzicht niets toonde, en kwam nooit toe aan de
# route via de eigen advertentiepagina. Die route werkt bij zakelijke accounts
# wel; gemeten 28-09-2026 bij zes zakelijke verkopers, allemaal met geslaagde
# "deleted_via_ad_page"-verwijderingen. 1.0.356 gaat bij een leeg overzicht
# rechtstreeks naar die route. Oudere extensies houden de weigering van
# 17-09-2026 (Johan Kist klikte drie keer "vervangen" voor niets).
ZAKELIJK_VERVANGEN_VANAF = (1, 0, 356)


# Per (verkoper, kanaal): lukte verwijderen daar al eens via de advertentiepagina?
# Een ja blijft ja; een nee wordt na een uur opnieuw nagekeken.
_VERWIJDEREN_BEWEZEN: dict[tuple[str, str], tuple[bool, float]] = {}
_NEE_OPNIEUW_NA_SEC = 3600


def _verwijderen_lukte_al(db, user_id: str, platform: str) -> bool:
    """Heeft de extensie op dit account al eens echt iets weggehaald via de
    advertentiepagina? Dat is de route die bij zakelijke accounts werkt."""
    import time
    sleutel = (user_id, platform)
    bewaard = _VERWIJDEREN_BEWEZEN.get(sleutel)
    if bewaard and (bewaard[0] or time.monotonic() - bewaard[1] < _NEE_OPNIEUW_NA_SEC):
        return bewaard[0]
    try:
        rij = (db.table("jobs").select("id").eq("user_id", user_id)
               .eq("platform", platform).eq("action", "delete").eq("status", "done")
               .eq("result->>note", "deleted_via_ad_page").limit(1).execute().data or [])
    except Exception as e:  # noqa: BLE001 — weet niet is geen bewijs
        logger.warning("kon eerdere verwijderingen niet nakijken voor %s/%s: %s",
                       user_id, platform, e)
        return False
    _VERWIJDEREN_BEWEZEN[sleutel] = (bool(rij), time.monotonic())
    return bool(rij)


async def zakelijk_vervangen_kan_niet(db, user_id: str, platform: str) -> bool:
    """Alleen waar bij een zakelijk account met een extensie die het nog niet kan.
    Onbekende versie telt als te oud: dan blijft het zoals het was.

    BEWEZEN IS BEWEZEN (28-09-2026, Zilverwebsite). De weigering is er voor een
    zakelijk account waar de oude extensie NIET kan verwijderen, omdat het
    persoonlijke overzicht leeg is (Johan Kist). Zilverwebsite is zakelijk en
    draait 1.0.355, maar hun overzicht is niet leeg: op 20-09 lukten 60 van de
    60 verwijderingen via de advertentiepagina. De weigering hield hen tegen op
    iets wat bij hen aantoonbaar werkt, ook de verversknop. Is er op dit account
    al eens echt verwijderd via de advertentiepagina, dan weigeren we niet.
    """
    if not await zakelijk_account(db, user_id, platform):
        return False
    from backend.api.jobs import _draaiende_extensieversie
    versie = await naast_de_lus(lambda: _draaiende_extensieversie(db, user_id))
    if versie is not None and versie >= ZAKELIJK_VERVANGEN_VANAF:
        return False
    return not await naast_de_lus(lambda: _verwijderen_lukte_al(db, user_id, platform))


def melding_zakelijk_vervangen(platform: str) -> str:
    site = {"marktplaats": "Marktplaats", "2dehands": "2dehands"}.get(platform, platform)
    return (f"Your {site} account is a business account. Replacing an advert there needs the "
            f"newest Omnivaleur extension, and this computer still runs an older one. Nothing "
            f"was changed: the advert stays live as it is. Chrome updates the extension by "
            f"itself within a few hours; try again after that.")


# Wat een advertentie MOET hebben voordat we hem durven weg te halen.
#
# WAAROM DIT ER IS (28-08-2026, Jaap). Herplaatsen is twee stappen: eerst weg
# bij Marktplaats, daarna opnieuw plaatsen. Die tweede stap struikelde op items
# zonder omschrijving — het plaatsformulier van Marktplaats eist een tekst, dus
# de extensie brak af nog voor de foto's. Gevolg op één dag: 60 advertenties
# verwijderd, 0 teruggeplaatst, en omdat Marktplaats een verwijderde advertentie
# meteen op 410 zet was ook de tekst zelf onherstelbaar weg.
#
# Deze controle staat vóór het verwijderen. Ontbreekt er iets, dan gebeurt er
# niets: de advertentie blijft gewoon online staan. Een gemiste verversing kost
# een plek in de zoekresultaten; een mislukte herplaatsing kost de advertentie.
def ontbreekt_voor_herplaatsen(item: dict) -> str | None:
    """Geeft terug wat er mist, of None als deze advertentie veilig terug kan."""
    if not str(item.get("description") or "").strip():
        return ("this item has no description — Marktplaats refuses a listing "
                "without one, so removing the current listing would lose it. "
                "Fill the description (or use 'Fill from Marktplaats') first.")
    if not (item.get("photo_urls") or []):
        return ("this item has no photos — Marktplaats refuses a listing "
                "without one, so removing the current listing would lose it.")
    return None


# Fotoservers van het kanaal zelf. Een foto die daar staat verdwijnt zodra de
# advertentie verdwijnt (gemeten 29-09-2026: 404 op alle vijf, minuten na het
# weghalen). Zie _fotos_veiligstellen.
_KANAAL_FOTOSERVERS = {"marktplaats": ("marktplaats.com", "marktplaats.nl"),
                       "2dehands": ("2dehands.com", "2dehands.be", "2ememain.be")}

FOTOS_NIET_VEILIG = ("Relist skipped: this listing's photos are only stored on the "
                     "marketplace itself and would disappear together with the old "
                     "listing. Copying them to Omnivaleur didn't work, so nothing was "
                     "removed. Try again later.")


def _sterft_met_advertentie(url, platform: str) -> bool:
    if not isinstance(url, str):
        return False
    from urllib.parse import urlparse
    host = urlparse(("https:" + url) if url.startswith("//") else url).netloc.lower()
    return any(host == d or host.endswith("." + d)
               for d in _KANAAL_FOTOSERVERS.get(platform, ()))


# Marktplaats telt verzoeken per adres: na een veertigtal advertentiepagina's in
# een paar minuten gaf het 403 op alles, ongeacht de browseraanduiding, en elke
# nieuwe poging hield de blokkade in stand (gemeten 29-09-2026 vanaf Daniels
# Mac). Dus: minstens _LIVE_PAUZE_SEC tussen twee pagina's, en na de eerste 403
# of 429 een uur niets. Dezelfde server leest ook de verkoperslijst en
# advertentiepagina's voor andere dingen; die mogen hier niet onder lijden.
_LIVE_PAUZE_SEC = 8
_LIVE_STIL_NA_BLOKKADE_SEC = 3600
_live_klok = {"laatste": 0.0, "stil_tot": 0.0}


async def _live_fotos(platform: str, listing: dict | None) -> list[str]:
    """De foto's zoals ze NU op de advertentie staan.

    Marktplaats geeft elke nieuwe advertentie nieuwe foto-adressen, en de oude
    gaan dood met de oude advertentie. Na een eerdere herplaatsing wijzen onze
    opgeslagen adressen dus naar een advertentie die al weg is: gemeten
    29-09-2026 bij Zilverwebsite 451 van de 451 advertenties met Marktplaats-
    foto's, terwijl de live advertentie alle foto's gewoon toont. Het opgeslagen
    adres (/seller/view/...) geeft de server 401; marktplaats.nl/{nummer} stuurt
    door naar de advertentiepagina (200). Alleen Marktplaats: dat is gemeten.
    """
    nummer = str((listing or {}).get("platform_listing_id") or "").strip()
    if platform != "marktplaats" or not nummer:
        return []
    import httpx
    from backend.services.mp_enrich import UA, _fotos_uit_html
    # De volledige browseraanduiding, zoals de rest van mp_enrich. Met een kale
    # "Mozilla/5.0" gaf Marktplaats na een veertigtal pagina's 403 op alles;
    # met deze op hetzelfde moment gewoon 200 (gemeten 29-09-2026).
    import asyncio
    import time
    if time.monotonic() < _live_klok["stil_tot"]:
        return []
    wacht = _live_klok["laatste"] + _LIVE_PAUZE_SEC - time.monotonic()
    if wacht > 0:
        await asyncio.sleep(wacht)
    _live_klok["laatste"] = time.monotonic()
    kop = {"User-Agent": UA, "Accept": "text/html,application/xhtml+xml",
           "Accept-Language": "nl-NL,nl;q=0.9"}
    try:
        async with httpx.AsyncClient(timeout=20, follow_redirects=True, headers=kop) as client:
            r = await client.get(f"https://www.marktplaats.nl/{nummer}")
        if r.status_code in (403, 429):
            # Niet opnieuw proberen: elke poging houdt de blokkade in stand.
            _live_klok["stil_tot"] = time.monotonic() + _LIVE_STIL_NA_BLOKKADE_SEC
            logger.warning("herplaatsen: Marktplaats gaf %s op de advertentiepagina; "
                           "een uur geen live foto's", r.status_code)
            return []
        if r.status_code != 200 or nummer not in str(r.url):
            return []
        return _fotos_uit_html(r.text)
    except Exception as e:  # noqa: BLE001 — dan valt hij terug op wat we hebben
        logger.warning("herplaatsen: live foto's van %s niet gelezen: %s", nummer, e)
        return []


async def _fotos_veiligstellen(db, item: dict, platform: str,
                               listing: dict | None = None) -> dict:
    """Kopieer foto's die op de fotoserver van het kanaal staan naar onze eigen
    opslag, VOORDAT de oude advertentie wordt weggehaald.

    WAAROM (29-09-2026, Zilverwebsite). Herplaatsen is eerst weghalen, dan
    opnieuw plaatsen. Een foto op images.marktplaats.com verdwijnt samen met de
    advertentie, dus de plaatsing erna vond niets meer ("None of the 5 photo(s)
    could be downloaded") en de advertentie was definitief weg. Drie van de
    eerste 29 herplaatsingen na de reparatie van 28-09 gingen zo verloren, alle
    drie met alleen Marktplaats-foto's; er stonden er nog 48 klaar bij twee
    klanten. Die foto's komen onder meer uit de oogst in refresh_listing,
    die de adressen van de advertentie zelf overneemt.

    Lukt het kopiëren niet voor elke foto, dan weigeren we: liever een
    advertentie die blijft staan dan een die verdwijnt.
    """
    fotos = [u for u in (item.get("photo_urls") or []) if u]
    if not any(_sterft_met_advertentie(u, platform) for u in fotos):
        return item
    from backend.services.photo_mirror import mirror_photos
    veilig = lambda lijst: bool(lijst) and not any(_sterft_met_advertentie(u, platform) for u in lijst)
    gekopieerd: list[str] = []
    # Eerst de foto's van de advertentie zoals hij nu online staat: die zijn
    # actueel. Alleen als het er niet minder zijn dan wij hebben; een pagina die
    # er minder toont zou stil foto's laten wegvallen.
    live = await _live_fotos(platform, listing)
    if len(live) >= len(fotos):
        gekopieerd = await mirror_photos(live, item["user_id"])
    if not veilig(gekopieerd):
        gekopieerd = await mirror_photos(
            [("https:" + u) if isinstance(u, str) and u.startswith("//") else u for u in fotos],
            item["user_id"])
    if not veilig(gekopieerd):
        logger.warning("herplaatsen %s: foto's niet veilig te stellen (%d van %d nog op het kanaal)",
                       item.get("id"), sum(_sterft_met_advertentie(u, platform) for u in gekopieerd),
                       len(fotos))
        raise RefreshError(FOTOS_NIET_VEILIG)
    await naast_de_lus(lambda: db.table("items").update({"photo_urls": gekopieerd})
                       .eq("id", item["id"]).execute(), herkans=True)
    return {**item, "photo_urls": gekopieerd}


WEBSHOPFOTOS_NIET_BINNEN = ("Relist skipped: some photos of this item are still only in your "
                            "webshop and couldn't be copied to Omnivaleur yet, so nothing was "
                            "removed. Your listing stays online. Try again later.")


async def _webshopfotos_binnenhalen(db, item: dict, item_id: str, user_id: str) -> dict:
    """Haal niets weg zolang de nieuwe plaatsing haar foto's niet kan ophalen.

    WAAROM (17-12-2026, De Juiste Toon, SV1). Het artikel had 14 foto-adressen op
    zijn eigen webshop. De extensie kan daar niet bij (geen CORS-kop), maar de
    herplaatsing haalde de advertentie van Marktplaats en 2dehands wel eerst weg:
    "None of the 14 photo(s) could be downloaded", en zijn belangrijkste
    advertentie stond uren offline. _fotos_wachten_stempel hield alleen de
    plaatsing tegen, niet het weghalen."""
    from backend.services.crosslist import _kopieer_bronfotos, _fotos_wachten_stempel
    item = await _kopieer_bronfotos(db, item, item_id, user_id)
    if await _fotos_wachten_stempel(db, item, user_id):
        raise RefreshError(WEBSHOPFOTOS_NIET_BINNEN)
    return item


def _check_and_increment_quota(db, user_id: str, platform: str | None = None) -> None:
    today = datetime.now(timezone.utc).date().isoformat()
    row = db.table("refresh_quota").select("count").eq("user_id", user_id).eq("day", today).execute()
    count = row.data[0]["count"] if row.data else 0
    if count >= MAX_REFRESHES_PER_USER_PER_DAY:
        raise RefreshError(
            f"Daily refresh limit reached ({MAX_REFRESHES_PER_USER_PER_DAY}/day). "
            "This cap is intentional — it keeps refresh activity looking like normal "
            "shop upkeep instead of a bulk/bot pattern."
        )

    # Bovenop de dagteller een strengere sublimiet voor Marktplaats/2dehands.
    # Acht keer opnieuw plaatsen op één dag is op Vinted onopvallend en op
    # Marktplaats een patroon. Geteld uit de banen zelf, zodat hier geen tweede
    # teller bijgehouden hoeft te worden die uit de pas kan gaan lopen.
    if platform in COOLDOWN_DAYS_PER_PLATFORM:
        vandaag = datetime.now(timezone.utc).date().isoformat()
        # ALLEEN DE HANDMATIGE KNOP TELT HIER MEE, EN ALLEEN ALS HIJ LUKTE.
        #
        # Hier werd elke verwijderopdracht van vandaag geteld. Dat zijn er bij
        # een grote verkoper tientallen die niets met deze knop te maken hebben:
        # het nachtelijke automatisch herplaatsen (dat zijn eigen, veel ruimere
        # grens heeft), een advertentie die elders verkocht was, en een
        # verwijdering die zelf mislukte. Gemeten bij Jaap op 28-08-2026: 61
        # verwijderopdrachten uit de nachtronde, dus de verversknop meldde de
        # hele dag "3 per dag bereikt" terwijl hij hem nog geen enkele keer had
        # gebruikt. Een mislukte poging hoort al helemaal niet mee te tellen —
        # er is dan niets verwijderd en niets herplaatst.
        mp_vandaag = (
            db.table("jobs")
            .select("id", count="exact")
            .eq("user_id", user_id)
            .eq("platform", platform)
            .eq("action", "delete")
            .eq("payload->>_handmatige_verversing", "true")
            .neq("status", "error")
            .gte("created_at", vandaag)
            .execute()
        )
        if (mp_vandaag.count or 0) >= MAX_MP_REFRESHES_PER_USER_PER_DAY:
            raise RefreshError(
                f"Daily {platform} refresh limit reached "
                f"({MAX_MP_REFRESHES_PER_USER_PER_DAY}/day). Marktplaats charges for "
                "bumping a listing, so removing and reposting is exactly the pattern "
                "it watches for. Keeping this low is what keeps your account safe."
            )
    if row.data:
        db.table("refresh_quota").update({"count": count + 1}).eq("user_id", user_id).eq("day", today).execute()
    else:
        db.table("refresh_quota").insert({"user_id": user_id, "day": today, "count": 1}).execute()


# Per advertentie onthouden dat de rubriek geld kost, zodat de ronde elke zes uur
# niet voor honderden advertenties opnieuw de pagina ophaalt om hetzelfde te zien.
# Bewust in het geheugen: na een herstart kijkt hij één keer opnieuw, en de
# vraag zelf (_betaalde_rubriek_bekend) heeft zijn eigen geheugen van 28 dagen.
_BETAALD_GEWEIGERD: dict[tuple, float] = {}
_BETAALD_GEWEIGERD_UREN = 24


def _onthoud_betaalde_rubriek(user_id: str, platform: str, item_id: str) -> None:
    import time
    _BETAALD_GEWEIGERD[(user_id, platform, item_id)] = time.monotonic()


def _betaalde_rubriek_recent_geweigerd(user_id: str, platform: str, item_id: str) -> bool:
    import time
    toen = _BETAALD_GEWEIGERD.get((user_id, platform, item_id))
    return bool(toen and time.monotonic() - toen < _BETAALD_GEWEIGERD_UREN * 3600)


def rollback_refresh(rollback: dict, user_id: str) -> None:
    """
    Undo the optimistic bookkeeping a refresh does at enqueue time when the
    extension job later fails. Without this, a failed content-refresh or a
    failed relist-delete leaves the listing on its 14-day cooldown and a quota
    slot spent — punishing the user for a refresh that never actually ran.
    """
    if not rollback:
        return
    db = get_db()
    listing_id = rollback.get("listing_id")
    if listing_id:
        db.table("listings").update({
            "last_refreshed_at": rollback.get("prior_last_refreshed_at"),
            "refresh_count": rollback.get("prior_refresh_count") or 0,
        }).eq("id", listing_id).execute()
    day = rollback.get("day")
    if day:
        row = db.table("refresh_quota").select("count").eq("user_id", user_id).eq("day", day).execute()
        if row.data:
            new_count = max(0, (row.data[0].get("count") or 0) - 1)
            db.table("refresh_quota").update({"count": new_count}).eq("user_id", user_id).eq("day", day).execute()


def _check_cooldown(listing: dict, platform: str | None = None) -> None:
    last = listing.get("last_refreshed_at")
    if not last:
        return
    dagen = _cooldown_days(platform or listing.get("platform") or "")
    last_dt = datetime.fromisoformat(last.replace("Z", "+00:00"))
    elapsed = datetime.now(timezone.utc) - last_dt
    if elapsed < timedelta(days=dagen):
        remaining = timedelta(days=dagen) - elapsed
        raise RefreshError(
            f"This listing was refreshed {elapsed.days}d ago. "
            f"Wait {remaining.days}d more — refreshing too often is what gets accounts flagged."
        )


def _jittered_price(price: float) -> float:
    """Small, realistic-looking price nudge (a seller tweaking price is normal)."""
    delta = price * random.uniform(-CONTENT_PRICE_JITTER_PCT, CONTENT_PRICE_JITTER_PCT)
    new_price = max(1.0, round(price + delta, 2))
    # Avoid landing on the exact same price by chance.
    if new_price == price:
        new_price = round(price + 0.5, 2)
    return new_price


def _update_listing_refresh_state(db, listing_id: str, fields: dict) -> None:
    """
    Update cooldown/quota bookkeeping on the listing. If `last_refresh_strategy`
    hasn't been migrated onto the listings table yet (schema.sql ADD COLUMN not
    run), PostgREST fails the WHOLE update — silently breaking the cooldown/count
    fields too, not just the mode badge. Retry without it so the core refresh
    flow never depends on that optional column existing.
    """
    try:
        db.table("listings").update(fields).eq("id", listing_id).execute()
    except Exception as e:
        if "last_refresh_strategy" in fields and "last_refresh_strategy" in str(e):
            fallback = {k: v for k, v in fields.items() if k != "last_refresh_strategy"}
            db.table("listings").update(fallback).eq("id", listing_id).execute()
        else:
            raise


def _bekende_rubriek(db, item_id: str, platform: str, categorie) -> tuple[dict, bool]:
    """De rubriek van de laatste geslaagde plaatsing die er een meekreeg, plus of
    de allerlaatste herplaatsing zonder uitging (dus met onze geraden rubriek).

    WAAROM (07-12-2026): weigert Marktplaats onze server (403, dan 15 minuten
    stil), dan kreeg elke herplaatsing in dat venster geen rubriek mee. Van 108
    nagekeken stonden er 16 daarna ergens anders (vogelboek van Natuur naar
    Boeken en Bijbels). Wat we de vorige keer meestuurden weten we zelf al.
    Alleen als onze eigen categorie sindsdien niet veranderd is.
    """
    try:
        rijen = (db.table("jobs")
                 .select("created_at,payload->mp_category,payload->category,"
                         "payload->_vervangt_listing_id")
                 .eq("item_id", item_id).eq("platform", platform)
                 .eq("action", "create").eq("status", "done")
                 .order("created_at", desc=True).limit(10).execute().data or [])
    except Exception as e:  # noqa: BLE001 -- een herplaatsing mag hier nooit op stuklopen
        logger.warning("[relist] eerdere rubriek niet gelezen voor %s: %s", item_id, e)
        return {}, False
    if not rijen:
        return {}, False
    geraden = bool(rijen[0].get("_vervangt_listing_id")) and not rijen[0].get("mp_category")
    nu = str(categorie or "").strip().lower()
    from backend.api.jobs import _rubriek_past_niet_bij_accessoire
    for r in rijen:
        mc = r.get("mp_category") or {}
        if not (mc.get("l1") and mc.get("l2")):
            continue
        if str(r.get("category") or "").strip().lower() != nu:
            break
        if _rubriek_past_niet_bij_accessoire(categorie, mc):
            break
        return dict(mc), geraden
    return {}, geraden


async def refresh_listing(item_id: str, platform: str, user_id: str, strategy: str,
                          new_price: float | None = None,
                          eigen_quotum: bool = False,
                          negeer_afkoeling: bool = False) -> dict:
    """
    Queue a refresh for one listing.
    strategy: "content" (safe edit-in-place, Vinted only) or
              "relist" (delete + scheduled recreate, Vinted/Marktplaats/2dehands).
    new_price: optional explicit price for a "relist" — e.g. the user accepting the
               10-15% price-drop suggestion. Ignored for "content" (that strategy is
               documented as never touching price). When given, it also becomes the
               item's new base price, so it sticks instead of reverting on the next refresh.
    negeer_afkoeling: alleen voor een REPARATIE, niet voor gewoon verversen.

        De afkoeling van 21 dagen beschermt tegen te vaak verversen van een
        advertentie die het gewoon doet — dat is wat opvalt bij Marktplaats.
        Een advertentie die zonder foto online staat doet het niet: die wordt
        niet aangeklikt en verkoopt niets. Gemeten 13-09-2026 bij De Juiste
        Toon: zijn "Konijnenvacht Setje bruin" was twee dagen eerder herplaatst,
        dus de afkoeling zou hem nog achttien dagen kaal laten staan.

        Alleen backend/services/foto_controle.py zet dit aan, en die heeft er
        eigen remmen omheen (hoogstens twee reparaties per advertentienummer,
        plus een lusrem op drie plaatsingen in veertien dagen). Zet dit nooit
        aan op het gewone verversen.
    """
    allowed = PLATFORM_STRATEGIES.get(platform, set())
    if strategy not in allowed:
        raise RefreshError(
            f"'{strategy}' isn't available for {platform}. "
            f"Available here: {', '.join(sorted(allowed)) or 'none'}."
        )

    if platform == "vinted":
        from backend.services import instellingen as _inst
        if not _inst.vinted_herplaatsen_toegestaan(user_id):
            raise RefreshError(_inst.VINTED_HERPLAATSEN_UIT)

    db = get_db()

    item_resp = (await naast_de_lus(lambda: db.table("items").select("*").eq("id", item_id).eq("user_id", user_id).execute(), herkans=True))
    if not item_resp.data:
        raise RefreshError("Item not found")
    item = item_resp.data[0]

    listing_resp = (
        (await naast_de_lus(lambda: db.table("listings")
        .select("*")
        .eq("item_id", item_id)
        .eq("platform", platform)
        .eq("status", "active")
        # 02-11-2026: zonder volgorde koos dit een willekeurige rij. Bij twee
        # actieve rijen (een oude die al weg is plus de echte) werd zo de dode
        # "verwijderd" en kwam er een tweede advertentie naast de levende.
        .order("listed_at", desc=True, nullsfirst=False)
        .execute(), herkans=True))
    )
    if not listing_resp.data:
        raise RefreshError("No active listing on this platform")
    listing = listing_resp.data[0]

    # GEEN TWEEDE HERPLAATSING NAAST EEN LOPENDE (02-11-2026). Gemeten: 10 artikelen
    # stonden twee keer live op Marktplaats. Twee herplaatsingen van één rij liepen
    # tegelijk (77539a54: beide verwijderden m2440809548, de tweede telde "al weg"
    # als gelukt), en elke plaatsing zette er een advertentie bij.
    if strategy == "relist":
        lopend = (await naast_de_lus(lambda: db.table("jobs").select("id")
                  .eq("user_id", user_id).eq("item_id", item_id).eq("platform", platform)
                  .in_("action", ["delete", "create"]).in_("status", ["pending", "claimed"])
                  .limit(1).execute(), herkans=True)).data
        if lopend:
            raise RefreshError("A relist for this listing is already in progress")

    if platform not in REFRESH_CAPABLE_PLATFORMS:
        raise RefreshError(f"Refresh isn't available for {platform} yet")

    # ZAKELIJK ACCOUNT: VERVANGEN KAN DAAR NIET (17-09-2026, Johan Kist).
    # Herplaatsen begint met weghalen, en dat gaat via het persoonlijke overzicht
    # "Mijn advertenties". Bij een zakelijk account (Admarkt/Pro) is dat overzicht
    # leeg, dus die verwijdering mislukt altijd. De bijbehorende plaatsing wordt
    # dan terecht overgeslagen (anders stond hij er twee keer), maar de verkoper
    # kreeg wel "vervangen" aangeboden, rode meldingen en een advertentie die
    # niets veranderde. Johan klikte het die middag drie keer aan.
    # Hier en niet in het scherm: dit dekt ook het automatisch herplaatsen en
    # een dashboard dat nog een oude versie open heeft.
    # Sinds 28-09-2026 alleen nog met een extensie van vóór 1.0.356, zie
    # ZAKELIJK_VERVANGEN_VANAF.
    if strategy == "relist" and platform in ("marktplaats", "2dehands"):
        if await zakelijk_vervangen_kan_niet(db, user_id, platform):
            raise RefreshError(melding_zakelijk_vervangen(platform))
        # Eerder vandaag al gebleken dat deze advertentie in een betalende rubriek
        # staat: niet opnieuw de pagina ophalen om hetzelfde te vinden.
        if _betaalde_rubriek_recent_geweigerd(user_id, platform, item_id):
            from backend.api.jobs import HERPLAATSING_BETAALDE_RUBRIEK
            raise RefreshError(HERPLAATSING_BETAALDE_RUBRIEK)

    # Eerst: kunnen we deze advertentie straks überhaupt terugzetten? Zo niet,
    # dan halen we hem ook niet weg. Zie ontbreekt_voor_herplaatsen.
    # NU OOGSTEN, WANT STRAKS IS DE PAGINA WEG.
    #
    # Herplaatsen is: eerst weghalen, dan opnieuw plaatsen. Zodra dat weghalen
    # gebeurd is, geeft Marktplaats op de advertentiepagina HTTP 410 en is alles
    # wat daar stond onherroepelijk weg — de foto's voorop.
    #
    # Deze stap stond er al, maar alleen als het item helemaal LEEG was (geen
    # tekst of geen enkele foto). Een geïmporteerde advertentie heeft precies
    # één foto en een ingekorte tekst, en kwam daar dus zonder aanvulling
    # doorheen. Gemeten bij Jaap (Zilverwebsite, 28-08-2026): 14 advertenties
    # halverwege een herplaatsing, alle 14 met één foto, alle 14 pagina's
    # inmiddels 410 — die foto's zijn niet meer terug te halen. Nog eens 51
    # stonden op het punt hetzelfde te overkomen.
    #
    # Daarom oogsten we nu ALTIJD als er iets te winnen valt, en niet pas als
    # er niets meer over is.
    if (strategy == "relist" and platform in ("marktplaats", "2dehands")
            and listing.get("platform_listing_url")
            and (ontbreekt_voor_herplaatsen(item) or len(item.get("photo_urls") or []) <= 1)):
        from backend.services.mp_enrich import vul_item_aan_uit_advertentie
        item = await vul_item_aan_uit_advertentie(
            db, item, listing["platform_listing_url"])
    if strategy == "relist":
        mist = ontbreekt_voor_herplaatsen(item)
        if mist:
            raise RefreshError(f"Relist skipped — {mist}")

    if not negeer_afkoeling:
        _check_cooldown(listing, platform)
    # NIET TERUGZETTEN WAT UIT DE WEBWINKEL IS (08-12-2026, De Juiste Toon).
    # Na de gratis weigeringen, want dit leest de winkel.
    if strategy == "relist":
        from backend.services.woocommerce_weg import reden_om_niet_te_herplaatsen
        from backend.services import shopify_weg
        reden = (await reden_om_niet_te_herplaatsen(db, item_id, user_id)
                 or await shopify_weg.reden_om_niet_te_herplaatsen(db, item_id, user_id))
        if reden:
            raise RefreshError(reden)
    # Foto's eerst naar ons, want straks zijn ze weg. Zie _fotos_veiligstellen.
    if strategy == "relist" and platform in _KANAAL_FOTOSERVERS:
        item = await _fotos_veiligstellen(db, item, platform, listing)
    # En foto's die nog op de webshop staan moeten eerst binnen zijn. Zie
    # _webshopfotos_binnenhalen.
    if strategy == "relist":
        item = await _webshopfotos_binnenhalen(db, item, item_id, user_id)
    # `eigen_quotum` betekent: de aanroeper bewaakt zelf hoeveel er per dag mag.
    # Dat is het automatisch herplaatsen, dat zijn eigen, veel ruimere grens per
    # verkoper hanteert (~voorraad gedeeld door de cyclus). Het dagquotum
    # hieronder is de rem op de HANDMATIGE verversknop en staat op 3 per dag voor
    # Marktplaats; zou het automatische pad daar ook doorheen moeten, dan zou dat
    # stilzwijgend terugvallen van tientallen naar drie advertenties per dag.
    if not eigen_quotum:
        _check_and_increment_quota(db, user_id, platform)

    now = datetime.now(timezone.utc)
    # Captured before we mutate the listing, so a failed job can be rolled back
    # to exactly the prior cooldown/quota state (see rollback_refresh).
    rollback = {
        "listing_id": listing["id"],
        "day": now.date().isoformat(),
        "prior_last_refreshed_at": listing.get("last_refreshed_at"),
        "prior_refresh_count": listing.get("refresh_count") or 0,
    }

    if strategy == "content":
        # Content refresh keeps the seller's OWN price — no jitter. It re-saves
        # the listing (with a photo re-order) so Vinted registers a fresh edit
        # without silently changing what the item is listed for.
        # Re-saving the listing rewrites its title/description, so they must be
        # localized here too — otherwise a content refresh quietly turns a Dutch
        # marktplaats listing back into English.
        from backend.services.crosslist import localize_item_for_platform
        localized = _met_slottekst(await localize_item_for_platform(item, platform),
                                   platform, user_id)
        payload = {
            **localized,
            "platform_listing_id": listing["platform_listing_id"],
            "platform_listing_url": listing["platform_listing_url"],
            "price": float(item["price"]) if item.get("price") not in (None, "") else None,
            "photo_urls": _shuffled_photos(item.get("photo_urls") or []),
            "_refresh_rollback": rollback,
        }
        job = (await naast_de_lus(lambda: db.table("jobs").insert({
            "user_id": user_id,
            "item_id": item_id,
            "platform": platform,
            "action": "content_refresh",
            "status": "pending",
            "payload": payload,
        }).execute())).data[0]

        _update_listing_refresh_state(db, listing["id"], {
            "last_refreshed_at": now.isoformat(),
            "refresh_count": (listing.get("refresh_count") or 0) + 1,
            "last_refresh_strategy": "content",
        })

        return {"strategy": "content", "job_id": job["id"], "status": "queued"}

    # strategy == "relist": delete now, recreate after a randomized delay.
    #
    # DE VOLGORDE HIERONDER IS DE HELE VEILIGHEID — niet zomaar herschikken.
    #
    # Wat hier misging (Jaap Kroon, 28-08-2026): de verwijderopdracht werd als
    # eerste weggeschreven en pas dáárna werd de nieuwe advertentie opgebouwd —
    # met een vertaling, een prijsberekening en een paar databaseaanroepen
    # ertussen. Viel de verbinding op één van die stappen weg, dan stond de
    # verwijderopdracht er al en de herplaatsing niet. De extensie haalde de
    # advertentie dus netjes weg en er kwam nooit iets voor terug. Erger nog:
    # de status ging pas onderaan op "relisting", dus de reddingsronde
    # (herstel_vastgelopen_werk) zag hem niet eens staan. De advertentie was
    # stil en definitief weg.
    #
    # Daarom: ALLES wat kan mislukken gebeurt nu vóór de eerste opdracht wordt
    # weggeschreven. Daarna staan de twee inserts direct achter elkaar, en lukt
    # de tweede alsnog niet, dan halen we de eerste weer weg. Uitkomst: er staan
    # altijd twee opdrachten, of geen enkele. Nooit alleen een verwijdering.

    # ---- 1. Alles voorbereiden. Hier mag het misgaan; er is nog niets weg. ----
    if platform == "vinted":
        delay_minutes = random.randint(VINTED_DELAY_MIN_MINUTES, VINTED_DELAY_MAX_MINUTES)
    else:
        delay_minutes = random.randint(RELIST_DELAY_MIN_MINUTES, RELIST_DELAY_MAX_MINUTES)
    scheduled_for = (now + timedelta(minutes=delay_minutes)).isoformat()

    if new_price is not None:
        if new_price <= 0:
            raise RefreshError("Price must be greater than 0")
        relist_price = round(new_price, 2)
        (await naast_de_lus(lambda: db.table("items").update({"price": relist_price}).eq("id", item_id).execute(), herkans=True))
    else:
        # Slight variation so the new listing isn't byte-identical to the old one —
        # legitimate reasons (price update, reordered photos), not spoofing.
        relist_price = _jittered_price(float(item.get("price") or 0)) or item.get("price")

    # Publish in the platform's own language, exactly like the original publish
    # did. Without this the recreate posts the raw English DB row to
    # marktplaats/2dehands, so a relisted item silently loses its Dutch title.
    from backend.services.crosslist import localize_item_for_platform
    localized = _met_slottekst(await localize_item_for_platform(item, platform),
                               platform, user_id)

    create_payload = {
        **localized,
        "price": relist_price,
        # WELKE RIJ VERVANGT DEZE PLAATSING? (05-09-2026, Amanda Haas)
        #
        # Een herplaatsing zet de OUDE rij op 'relisting' en laat zijn
        # advertentienummer staan. Kwam de nieuwe advertentie binnen, dan zocht
        # _rond_publicatie_af een rij zonder nummer, vond die niet, en zette er
        # een NIEUWE rij naast. De oude bleef dus eeuwig op 'relisting' staan —
        # en de reddingsronde (herstel_vastgelopen_werk) ziet zo'n rij als
        # "hangt halverwege" en zette er elke ronde weer een plaatsing voor
        # klaar. Gemeten bij Amanda: drie artikelen met elk drie tot vier
        # identieke Marktplaats-advertenties naast elkaar, elke dag eentje erbij.
        # Dat is precies het dubbel plaatsen waar Marktplaats accounts voor
        # blokkeert.
        #
        # Met dit merkteken weet de afronding welke rij hij moet bijwerken in
        # plaats van welke rij hij ernaast moet zetten.
        "_vervangt_listing_id": listing["id"],
        # Keep the EXACT original photo order — photo 1 must stay photo 1 (it's the
        # cover image the seller chose). The recreate already gets genuinely new
        # images because each photo is re-encoded on upload, so there's no need to
        # shuffle the order for uniqueness, and shuffling silently changed which
        # photo showed as the cover.
        "photo_urls": item.get("photo_urls") or [],
    }
    # A Vinted account lives on ONE country domain (e.g. vinted.nl). The create
    # form must be opened on that same domain, otherwise the recreate lands on
    # the wrong catalog — the same domain trap that broke delete. Carry the real
    # origin (recovered from the old listing URL) so the extension opens
    # {origin}/items/new instead of a hardcoded vinted.com.
    # Ook bij automatisch herplaatsen vraagt Marktplaats om de verantwoordelijke
    # partij. Zonder deze regel staat de nachtelijke ronde stil op drie rode
    # velden in een tabblad dat niemand ziet.
    # De titel waaronder de advertentie ECHT online staat. Werd hieronder al
    # opgehaald voor het verwijderen; nu ook nodig om de advertentie bij de
    # verkoper terug te vinden als we haar adres niet kennen.
    from backend.services.crosslist import _last_listed_title
    gepubliceerde_titel = _last_listed_title(db, item_id, platform, item.get("title", ""))
    if platform in ("marktplaats", "2dehands"):
        from backend.services.instellingen import (fabrikant as _fabrikant,
                                                   verzendkeuzes, locatie as _locatie)
        create_payload.update(_fabrikant(user_id))
        create_payload.update(_locatie(user_id))
        create_payload.update(verzendkeuzes(user_id, create_payload.get("price")))
        # DE ADVERTENTIE KOMT TERUG IN ZIJN EIGEN CATEGORIE.
        #
        # Amanda, 30-08-2026: "als je een advertentie van marktplaats laat
        # refreshen gaat dat goed, tot het punt dat de advertentie is geplaatst:
        # hij zet deze dan in de verkeerde categorie. Dit kun je bij MP niet
        # aanpassen, dus moet je de advertentie weer in zijn geheel handmatig
        # plaatsen."
        #
        # Bij het importeren wordt de categorie geráden uit titel en tekst, uit
        # een lijst die veel kleiner is dan de boom van Marktplaats. Voor
        # brocante, munten, boeken en postzegels bestaat er in die lijst
        # helemaal geen goede doos, dus werd het altijd de verkeerde. Terwijl de
        # oude advertentie — die op dit moment nog gewoon online staat — zijn
        # échte categorie zelf op de pagina zet.
        #
        # Dit gebeurt in stap 1, dus VÓÓR het verwijderen. Lukt het niet, dan
        # blijft alles bij het oude: een gemiste categorie mag nooit een
        # advertentie kosten.
        #
        # EN IN ZIJN EIGEN ADVERTENTIEVORM (03-09-2026, Amanda Haas).
        #
        # Dezelfde pagina zegt ook of het een vraagprijs is of "Bieden". Bij
        # het importeren nemen we alleen een échte vraagprijs over, dus een
        # bied-advertentie staat bij ons op 0 — en een vraagprijs van 0 is voor
        # Marktplaats een leeg prijsveld: "Geen prijs ingevuld". Het tabblad
        # bleef dan open staan wachten op de verkoper, terwijl de oude
        # advertentie al weg was. Elf van haar advertenties stonden daardoor
        # nergens meer. Eén ophaalronde levert nu allebei op.
        #
        # EN ALS WIJ DE ADVERTENTIE ZELF HEBBEN GEPLAATST (05-09-2026,
        # Zilverwebsite). Dan kennen we alleen /seller/view/{nummer}, en die
        # pagina is alleen zichtbaar voor wie is ingelogd — de regel hierboven
        # gaf dus een leeg blok terug en het herplaatsen viel alsnog terug op de
        # geraden categorie. Gemeten bij hem: 398 van zijn 968 lopende
        # advertenties staan op zo'n adres, en 82 daarvan zouden bij de volgende
        # verversing verhuizen. De openbare zoek-API kent ze wel; zie
        # kenmerken_via_zoeken.
        if listing.get("platform_listing_url") or gepubliceerde_titel:
            from backend.services.mp_enrich import (advertentie_kenmerken,
                                                    kenmerken_via_zoeken)
            kenmerken = {}
            if listing.get("platform_listing_url"):
                kenmerken = await advertentie_kenmerken(listing["platform_listing_url"])
            if not (kenmerken.get("mp_category") or {}).get("l1"):
                alsnog = await kenmerken_via_zoeken(db, user_id, platform, gepubliceerde_titel)
                if (alsnog.get("mp_category") or {}).get("l1"):
                    kenmerken = alsnog
            mp_cat = kenmerken.get("mp_category") or {}
            # Niet gelezen, of de vorige herplaatsing ging met een geraden
            # rubriek de deur uit (dan zegt de huidige pagina de verkeerde):
            # de rubriek die we eerder al meestuurden. Zie _bekende_rubriek.
            eerder, vorige_geraden = await naast_de_lus(lambda: _bekende_rubriek(
                db, item_id, platform, create_payload.get("category")))
            if eerder and (vorige_geraden or not mp_cat):
                mp_cat = eerder
            if mp_cat:
                create_payload["mp_category"] = mp_cat
                logger.info("[relist] item %s komt terug in zijn eigen categorie: %s",
                            item_id, mp_cat.get("l2_naam") or mp_cat)
            # De advertentievorm ALLEEN overnemen als dit artikel geen echte
            # vraagprijs heeft. Met een prijs > 0 is "Vraagprijs" de enige vorm
            # die klopt, en de vorm die we van de oude advertentie teruglezen kan
            # onze eigen fout van vroeger zijn: Zilverwebsite had advertenties die
            # vóór de fix van 05-09 als "Zie omschrijving" waren geplaatst, en bij
            # elke verversing lazen we die vorm terug en stuurden hem weer mee.
            # Dezelfde les als in de extensie (mpPrijsvorm): de prijs bepaalt de
            # vorm, niet wat er toevallig online staat.
            mp_vorm = kenmerken.get("mp_prijstype") or {}
            if mp_vorm and not (relist_price and relist_price > 0):
                create_payload["mp_prijstype"] = mp_vorm
                logger.info("[relist] item %s komt terug als %s", item_id, mp_vorm.get("soort"))
    if platform == "vinted" and listing.get("platform_listing_url"):
        try:
            from urllib.parse import urlparse
            p = urlparse(listing["platform_listing_url"])
            if p.scheme and p.netloc:
                create_payload["_create_origin"] = f"{p.scheme}://{p.netloc}"
        except Exception:
            pass

    # Marktplaats/2dehands publish under a Dutch-translated title (never
    # persisted anywhere), so the delete automation must search for that
    # exact title, not item["title"] — otherwise it can't find the listing
    # on the overview page. Recover it from the last "create" job's payload.
    delete_payload = {
        **item,
        "title": gepubliceerde_titel,
        "platform_listing_id": listing["platform_listing_id"],
        "platform_listing_url": listing["platform_listing_url"],
        # If the delist fails the whole relist aborts (the paired create is
        # skipped in /jobs/pending), so undo the cooldown/quota here too.
        "_refresh_rollback": rollback,
        # Alleen de handmatige verversknop valt onder de 3-per-dag-grens; het
        # nachtelijke herplaatsen heeft zijn eigen, ruimere grens. Zonder dit
        # merkteken telde de dagteller ze allebei. Zie _check_and_increment_quota.
        "_handmatige_verversing": not eigen_quotum,
    }

    # EEN HERPLAATSING IN EEN BEKENDE BETALENDE RUBRIEK WORDT NIET EENS KLAARGEZET.
    #
    # WAAROM (23-11-2026, Mieneke / Voordeelsieraden 09e089ec). Haar antieke
    # sieraden (Marktplaats-rubriek 1826/13) staan op 2dehands in een rubriek die
    # geld kost (sinds 12-11 bekend). De uitgifte in jobs.py nam elke herplaatsing
    # daar terecht terug (_herplaatsing_in_betaalde_rubriek), maar pas NA het
    # klaarzetten: de oudste advertenties, precies die rubriek, kwamen elke ronde
    # als eerste aan de beurt, vulden de dagruimte (op 21-11 32 van 52, op 23-11
    # 40 van 53) en stonden daarna in het scherm als "Herplaatsen mislukt". Hier
    # dezelfde vraag, vóór er iets in de wachtrij staat: de planner slaat de
    # advertentie over (RefreshError telt daar niet mee voor het dagquotum) en
    # komt bij de volgende toe. Er wordt niets weggehaald.
    if strategy == "relist" and platform in ("marktplaats", "2dehands"):
        betaald = False
        try:
            from backend.api.jobs import (_betaald_gecachet, _betaalde_rubriek_bekend,
                                          _rubriek_sleutel)
            sleutel = _rubriek_sleutel(create_payload)
            betaald = bool(sleutel) and await naast_de_lus(
                lambda: _betaald_gecachet(
                    (user_id, platform, sleutel),
                    lambda: _betaalde_rubriek_bekend(db, user_id, platform, sleutel)))
        except Exception as e:  # noqa: BLE001 — een rem mag het herplaatsen nooit omgooien
            logger.warning("betaalde rubriek niet na te gaan voor item %s: %s", item_id, e)
        if betaald:
            from backend.api.jobs import HERPLAATSING_BETAALDE_RUBRIEK
            _onthoud_betaalde_rubriek(user_id, platform, item_id)
            if not eigen_quotum:
                try:
                    rollback_refresh(rollback, user_id)   # handmatig: quotum teruggeven
                except Exception as e:  # noqa: BLE001
                    logger.warning("quotum niet teruggegeven voor item %s: %s", item_id, e)
            if listing.get("error_message") != HERPLAATSING_BETAALDE_RUBRIEK:
                try:
                    await _exec(db.table("listings")
                                .update({"error_message": HERPLAATSING_BETAALDE_RUBRIEK})
                                .eq("id", listing["id"]))
                except Exception as e:  # noqa: BLE001
                    logger.warning("melding niet gezet voor listing %s: %s", listing["id"], e)
            logger.info("[relist] item %s overgeslagen: rubriek kost geld op %s", item_id, platform)
            raise RefreshError(HERPLAATSING_BETAALDE_RUBRIEK)

    # ---- 2. Nu pas wegschrijven. Vanaf hier is er geen voorbereiding meer. ----
    # De verwijdering moet als eerste in de database staan: het dispatch-filter in
    # jobs.py zoekt de bijbehorende verwijdering op created_at <= die van de
    # herplaatsing. Draai je dit om, dan vindt hij hem niet en vuurt de
    # herplaatsing terwijl de oude advertentie nog online staat (dubbele
    # advertentie).
    # Het id zelf bepalen. Valt de verbinding weg terwijl het ANTWOORD onderweg
    # is, dan staat de opdracht er misschien al; een herhaalde poging loopt dan
    # op een dubbele sleutel en dat betekent "stond er al" — geen tweede
    # opdracht, en dus geen tweede advertentie. Zonder dit zou herkansen op een
    # insert het probleem alleen maar verplaatsen.
    verwijder_id = str(uuid.uuid4())
    await _exec(db.table("jobs").insert({
        "id": verwijder_id,
        "user_id": user_id,
        "item_id": item_id,
        "platform": platform,
        "action": "delete",
        "status": "pending",
        "payload": delete_payload,
    }), dubbel_is_ok=True)

    try:
        await _exec(db.table("jobs").insert({
            "id": str(uuid.uuid4()),
            "user_id": user_id,
            "item_id": item_id,
            "platform": platform,
            "action": "create",
            "status": "pending",
            "payload": create_payload,
            "scheduled_for": scheduled_for,
        }), dubbel_is_ok=True)
    except Exception as e:  # noqa: BLE001
        # De herplaatsing kon niet worden vastgelegd. Dan mag de verwijdering
        # ook niet blijven staan — anders haalt de extensie straks een
        # advertentie weg die nooit meer terugkomt. Liever een mislukte
        # verversing dan een verdwenen advertentie.
        if verwijder_id:
            try:
                (await naast_de_lus(lambda: db.table("jobs").delete().eq("id", verwijder_id).execute(), herkans=True))
            except Exception:  # noqa: BLE001
                # Lukt zelfs dat niet, dan zetten we hem op geannuleerd; de
                # extensie pakt alleen "pending" op.
                try:
                    (await naast_de_lus(lambda: db.table("jobs").update({
                        "status": "cancelled",
                        "result": {"error": "Relist aborted before the recreate was queued."},
                    }).eq("id", verwijder_id).execute(), herkans=True))
                except Exception:  # noqa: BLE001
                    logger.error(
                        "KRITIEK: verwijderopdracht %s kon niet worden teruggedraaid voor item %s op %s",
                        verwijder_id, item_id, platform)
        logger.error("Herplaatsen afgebroken voor item %s op %s: %s", item_id, platform, e)
        raise RefreshError(
            "The connection dropped while setting up the relist, so nothing was "
            "changed and your listing is still live. Please try again."
        ) from e

    _update_listing_refresh_state(db, listing["id"], {
        "status": "relisting",
        "last_refreshed_at": now.isoformat(),
        "refresh_count": (listing.get("refresh_count") or 0) + 1,
        "last_refresh_strategy": "relist",
    })

    logger.info(f"Queued relist for item {item_id} on {platform}, recreate scheduled in {delay_minutes}min")
    return {
        "strategy": "relist",
        "status": "queued",
        "recreate_scheduled_for": scheduled_for,
        "new_price": relist_price,
        "message": f"Old listing removed now; new listing will be created in ~{delay_minutes} min to avoid a scripted-looking pattern.",
    }


def _shuffled_photos(photo_urls: list[str]) -> list[str]:
    if len(photo_urls) < 2:
        return photo_urls
    shuffled = photo_urls[:]
    random.shuffle(shuffled)
    return shuffled


async def refresh_stale_listings(user_id: str, platform: str, older_than_days: int = 30, limit: int = 5) -> list[dict]:
    """
    Bulk entry point: refresh the user's oldest eligible listings on one platform,
    capped by the same daily quota (so this can't be used to blast every item at once).
    """
    db = get_db()
    cutoff = (datetime.now(timezone.utc) - timedelta(days=older_than_days)).isoformat()
    cooldown_cutoff = (datetime.now(timezone.utc)
                       - timedelta(days=_cooldown_days(platform))).isoformat()

    item_ids = [r["id"] for r in fetch_all(
        lambda: db.table("items").select("id").eq("user_id", user_id))]
    if not item_ids:
        return []

    # In brokken: boven ~639 item-id's wordt de URL van dit filter te lang en
    # gooit httpx een uitzondering (zie database.IN_BROK). Bij een grote winkel
    # liep het opnieuw-plaatsen daar dus stil op stuk.
    def _brok(stuk):
        return (db.table("listings").select("*").in_("item_id", stuk)
                .eq("platform", platform).eq("status", "active")
                .lt("listed_at", cutoff).order("listed_at").limit(limit)
                .execute().data or [])

    def _alles():
        rijen = []
        for i in range(0, len(item_ids), IN_BROK):
            rijen.extend(_brok(item_ids[i:i + IN_BROK]))
        rijen.sort(key=lambda l: l.get("listed_at") or "")
        return rijen[:limit]

    candidates = [
        l for l in (await naast_de_lus(_alles))
        if not l.get("last_refreshed_at") or l["last_refreshed_at"] < cooldown_cutoff
    ]

    from backend.services.crosslist import VertalingOnbeschikbaar

    results = []
    for listing in candidates:
        try:
            res = await refresh_listing(listing["item_id"], platform, user_id, "relist")
            results.append({"item_id": listing["item_id"], **res})
        except RefreshError as e:
            results.append({"item_id": listing["item_id"], "status": "skipped", "reason": str(e)})
            break  # quota hit — stop trying the rest
        except VertalingOnbeschikbaar as e:
            # Ligt de vertaling plat, dan geldt dat voor alle advertenties in deze
            # ronde. Stoppen en het morgen opnieuw proberen; er is niets weggehaald,
            # dus er staat ook niets offline.
            results.append({"item_id": listing["item_id"], "status": "skipped", "reason": str(e)})
            break
    return results


async def renew_etsy_listing(item_id: str, user_id: str) -> dict:
    """
    Etsy's own official renewal action (PATCH state=active). Real money changes
    hands here — Etsy charges the normal listing fee — so this is deliberately
    NOT bundled into the daily refresh quota used by the other platforms; it's
    a one-click "pay to renew" action the user explicitly triggers, same as
    clicking Renew on etsy.com.
    """
    db = get_db()
    item_resp = (await naast_de_lus(lambda: db.table("items").select("*").eq("id", item_id).eq("user_id", user_id).execute(), herkans=True))
    if not item_resp.data:
        raise RefreshError("Item not found")

    listing_resp = (
        (await naast_de_lus(lambda: db.table("listings")
        .select("*")
        .eq("item_id", item_id)
        .eq("platform", "etsy")
        .in_("status", ["active", "sold", "error"])
        .execute()))
    )
    if not listing_resp.data:
        raise RefreshError("No Etsy listing found for this item")
    listing = listing_resp.data[0]
    if not listing.get("platform_listing_id"):
        raise RefreshError("This Etsy listing has no known listing ID")

    creds_resp = (
        (await naast_de_lus(lambda: db.table("platform_credentials")
        .select("*")
        .eq("user_id", user_id)
        .eq("platform", "etsy")
        .execute()))
    )
    if not creds_resp.data:
        raise RefreshError("Etsy isn't connected")
    credentials = creds_resp.data[0]

    platform = get_platform("etsy")
    result = await platform.renew_listing(listing["platform_listing_id"], credentials)

    now = datetime.now(timezone.utc).isoformat()
    (await naast_de_lus(lambda: db.table("listings").update({
        "status": "active",
        "last_refreshed_at": now,
        "refresh_count": (listing.get("refresh_count") or 0) + 1,
    }).eq("id", listing["id"]).execute()))

    return {"strategy": "renew", "status": "renewed", "etsy_state": result.get("state")}


async def relist_ended_ebay_listing(item_id: str, user_id: str) -> dict:
    """
    Republish an ENDED eBay offer via eBay's own relist mechanism. Refuses to run
    if the listing is still active — eBay's duplicate-listing policy prohibits two
    live listings for the same item, so this only ever touches offers that have
    already ended (sold, withdrawn, or expired).
    """
    db = get_db()
    item_resp = (await naast_de_lus(lambda: db.table("items").select("*").eq("id", item_id).eq("user_id", user_id).execute(), herkans=True))
    if not item_resp.data:
        raise RefreshError("Item not found")

    listing_resp = (
        (await naast_de_lus(lambda: db.table("listings")
        .select("*")
        .eq("item_id", item_id)
        .eq("platform", "ebay")
        .execute()))
    )
    if not listing_resp.data:
        raise RefreshError("No eBay listing found for this item")
    listing = listing_resp.data[0]
    offer_id = listing.get("platform_offer_id") or listing.get("platform_listing_id")
    if not offer_id:
        raise RefreshError("This eBay listing has no known offer ID")

    creds_resp = (
        (await naast_de_lus(lambda: db.table("platform_credentials")
        .select("*")
        .eq("user_id", user_id)
        .eq("platform", "ebay")
        .execute()))
    )
    if not creds_resp.data:
        raise RefreshError("eBay isn't connected")
    credentials = creds_resp.data[0]

    platform = get_platform("ebay")
    try:
        result = await platform.relist_ended(offer_id, credentials)
    except RuntimeError as e:
        raise RefreshError(str(e))

    now = datetime.now(timezone.utc).isoformat()
    (await naast_de_lus(lambda: db.table("listings").update({
        "status": "active",
        "platform_listing_id": result["platform_listing_id"],
        "platform_listing_url": result["platform_listing_url"],
        "listed_at": now,
        "last_refreshed_at": now,
        "refresh_count": (listing.get("refresh_count") or 0) + 1,
    }).eq("id", listing["id"]).execute()))

    return {"strategy": "relist_ended", "status": "relisted", **result}
