"""JouwWeb als bron: nieuwe jurken, prijzen en uitverkocht vanzelf volgen (04-12-2026).

AANLEIDING. Nikita Bruidsmode (±600 trouwjurken op JouwWeb) wil dat JouwWeb haar
centrale systeem blijft en dat Omnivaleur de rest doet. JouwWeb heeft geen koppeling
die wij kunnen gebruiken (geen API gevonden, zie docs/onderzoek-bestandsimport.md),
maar de openbare pagina's zijn leesbaar (sitemap + schema.org, platforms/webshop_lezer.py,
bewezen op 154 producten van Brocante Depot en op de sitemap van Nikita zelf).

DEZE RONDE (elk uur, alleen met de vlag JOUWWEB_KOPPELING_AAN):
  1. Leest de hele winkel (±1 minuut voor 600 pagina's, gemeten).
  2. Nieuwe producten die te koop zijn en een prijs hebben worden een artikel in
     Omnivaleur (zelfde vorm als scripts/winkel_inlezen.py). Plaatsen op de kanalen
     blijft de gewone stap: Items, selecteren, Plaatsen op.
  3. Verandert de prijs in JouwWeb, dan krijgt het artikel die prijs en gaat hij via
     crosslist.sync_price_to_platforms naar de kanalen waar hij staat.
  4. Staat een product in JouwWeb op uitverkocht, dan geldt dat als verkocht: het
     artikel gaat overal weg (crosslist.handle_item_sold, bewijs: het kanaal zegt het zelf).
  5. Verdwijnt een product uit JouwWeb, dan WACHTEN we twee rondes (een pagina die een
     keer niet lukt is geen verdwenen product) en stellen dan de vraag "Is dit verkocht?"
     op de advertenties. Nooit stil weghalen.

ALLEEN LEZEN. Er gaat niets naar JouwWeb: geen API, en het zou ook niet nodig zijn
voor wie in de winkel verkoopt. Verkoopt het artikel eerst elders, dan haalt de
verkoper het zelf uit JouwWeb (zoals bij elke webshop zonder koppeling, zie
klantenservice-brein).

VEILIGHEID.
  - Een leesronde met veel minder pagina's dan vorige keer, of waarin ineens veel meer
    producten uitverkocht staan (storing, onderhoudsmodus) doet niets destructiefs.
  - Een pagina die niet te lezen was verandert niets.
  - De staat per product staat in een eigen rij (`_jouwweb` in platform_credentials, net
    als `_controle` en `_settings`): geen nieuwe tabel, dus geen SQL die eerst met de hand
    moet draaien.
"""
from __future__ import annotations

import asyncio
import logging
import re
import uuid
from datetime import datetime, timezone

from backend.config import settings
from backend.database import fetch_all, get_db, naast_de_lus
from backend.platforms.webshop_lezer import Ronde, WinkelFout, lees_ronde, normaliseer

logger = logging.getLogger(__name__)

RIJ = "_jouwweb"
PLATFORM = "jouwweb"            # alleen als naam van de bron bij een verkoop, nooit een kanaal om te plaatsen

MAX_NIEUW_PER_RONDE = 150       # de rest volgt het volgende uur; zo blijft een ronde kort
MAX_ARTIKELEN = 1500            # grens van het grootste plan met grens (Plus)
WEG_RONDES = 2                  # zoveel rondes achter elkaar weg voor de vraag "verkocht?"
VERDACHT_AANDEEL = 0.3          # zoveel van de bekende producten ineens uitverkocht/weg = storing
VERDACHT_MIN = 10               # onder dit aantal is een groot aandeel gewoon toeval
SITEMAP_MIN_AANDEEL = 0.5       # een sitemap met minder dan dit aandeel van wat we kennen is onbetrouwbaar


# ── Pure beslissingen (geen database, geen netwerk) ───────────────────────────

def _prijs(p: dict) -> float | None:
    try:
        v = float(p.get("price"))
    except (TypeError, ValueError):
        return None
    return round(v, 2) if v > 0 else None


def kort_titel(titel: str, lengte: int = 100) -> str:
    """Hoogstens `lengte` tekens, afgekapt op een heel woord."""
    t = " ".join((titel or "").split())
    if len(t) <= lengte:
        return t
    knip = t[:lengte].rsplit(" ", 1)[0]
    return (knip if len(knip) >= lengte // 2 else t[:lengte]).rstrip(" ,;:-–|")


def plan(snap: dict, ronde: Ronde) -> dict:
    """Wat moet er gebeuren, gegeven wat we vorige keer wisten en wat we nu lazen.

    snap: {productnummer: {"i": item_id of None, "p": prijs, "d": uitverkocht, "w": rondes weg}}
    Past `snap` NIET aan voor wat nog mislukken kan (prijs, verkocht, nieuw artikel):
    dat doet de uitvoerder pas als het gelukt is, zodat een mislukte poging de volgende
    ronde opnieuw komt. Wel bijgewerkt: nieuwe regels, de teller "weg" en heropenen.
    """
    uit = {"nieuw": [], "prijs": [], "dicht": [], "vraag": [], "heropend": 0,
           "weg_betrouwbaar": True, "verdacht": False}
    gelezen_nrs: set[str] = set()

    for p in ronde.gelezen:
        nr = str(p.get("platform_listing_id") or "").strip()
        if not nr:
            continue
        gelezen_nrs.add(nr)
        prijs = _prijs(p)
        dicht = bool(p.get("is_closed"))
        e = snap.get(nr)
        if e is None or e.get("i") is None:
            # Onbekend, of eerder overgeslagen (uitverkocht of zonder prijs): komt pas
            # binnen zodra het te koop staat en een prijs heeft.
            snap[nr] = {"i": None, "p": prijs, "d": dicht, "w": 0}
            if not dicht and prijs:
                uit["nieuw"].append(p)
            continue
        e["w"] = 0
        e.pop("q", None)
        if prijs and not e.get("p"):
            e["p"] = prijs
        if dicht and not e.get("d"):
            uit["dicht"].append((nr, e["i"]))
        elif not dicht and e.get("d"):
            e["d"] = False          # weer te koop: niet terughalen, wel onthouden
            uit["heropend"] += 1
        if not dicht and prijs and e.get("p") and abs(prijs - float(e["p"])) >= 0.005:
            uit["prijs"].append((nr, e["i"], float(e["p"]), prijs))

    bekend = {nr: e for nr, e in snap.items() if e.get("i")}
    if len(bekend) >= VERDACHT_MIN and len(ronde.in_sitemap) < SITEMAP_MIN_AANDEEL * len(bekend):
        uit["weg_betrouwbaar"] = False
    for nr, e in bekend.items():
        if nr in gelezen_nrs or nr in ronde.mislukt:
            continue
        if nr in ronde.verdwenen or nr not in ronde.in_sitemap:
            if uit["weg_betrouwbaar"]:
                e["w"] = int(e.get("w") or 0) + 1
                if e["w"] >= WEG_RONDES and not e.get("d") and not e.get("q"):
                    uit["vraag"].append((nr, e["i"]))

    open_bekend = [nr for nr, e in bekend.items() if not e.get("d")]
    if (len(open_bekend) >= VERDACHT_MIN
            and len(uit["dicht"]) + len(uit["vraag"]) > VERDACHT_AANDEEL * len(open_bekend)):
        uit["verdacht"] = True      # de uitvoerder doet dan geen enkele verkoop en geen enkele vraag
    return uit


# ── Opslag van de staat ───────────────────────────────────────────────────────

def lees_rij(db, user_id: str) -> dict | None:
    rij = (db.table("platform_credentials").select("extra_data")
           .eq("user_id", user_id).eq("platform", RIJ).limit(1).execute().data or [])
    return (rij[0].get("extra_data") or {}) if rij else None


def bewaar_rij(db, user_id: str, data: dict) -> None:
    db.table("platform_credentials").upsert(
        {"user_id": user_id, "platform": RIJ, "extra_data": data},
        on_conflict="user_id,platform").execute()


def staat_aan() -> bool:
    return bool(getattr(settings, "jouwweb_koppeling_aan", False))


CATEGORIE_TROUW = "kleding trouwkleding"


def koppel(user_id: str, adres: str, categorie: str | None = None,
           plaats_op: list | None = None, alleen_titel: str | None = None) -> dict:
    """Een winkeladres aan een account hangen. Leest nog niets en maakt niets aan."""
    db = get_db()
    basis = normaliseer(adres)
    oud = lees_rij(db, user_id) or {}
    nieuw = {"adres": basis, "aan": True, "categorie": categorie or oud.get("categorie"),
             "plaats_op": plaats_op if plaats_op is not None else (oud.get("plaats_op") or []),
             "alleen_titel": alleen_titel if alleen_titel is not None else oud.get("alleen_titel"),
             "snap": oud.get("snap") or {}, "stand": oud.get("stand") or {}}
    bewaar_rij(db, user_id, nieuw)
    return nieuw


def los(user_id: str) -> None:
    """Niet meer volgen. De artikelen blijven staan."""
    db = get_db()
    oud = lees_rij(db, user_id)
    if oud is not None:
        bewaar_rij(db, user_id, {**oud, "aan": False})


# ── Uitvoeren ─────────────────────────────────────────────────────────────────

def _norm(t: str | None) -> str:
    return re.sub(r"\W+", " ", (t or "").lower()).strip()


def _artikel(p: dict, staat: str, categorie: str | None = None) -> dict:
    from backend.models import ItemCreate
    nr = str(p["platform_listing_id"])
    kw: dict = dict(
        title=kort_titel(p.get("title") or "") or f"JouwWeb {nr}",
        description=p.get("description"),
        price=_prijs(p) or 0,
        sku=(p.get("sku") or nr),
        photo_urls=p.get("photo_urls") or [],
        brand=p.get("brand"),
        condition=staat,
        category=categorie or None,
    )
    if categorie == CATEGORIE_TROUW:
        # Marktplaats en 2dehands eisen geslacht, merk, maat en kleur; zie bruidsgegevens.
        from backend.services.bruidsgegevens import velden
        extra = velden(p.get("title") or "", p.get("description") or "")
        if kw["brand"]:
            extra.pop("brand")
        kw.update(extra)
    return ItemCreate(**kw).model_dump()


async def _maak_artikelen(db, user_id: str, nieuw: list[dict], staat: str, categorie: str | None = None) -> tuple[dict[str, str], int]:
    """Zet nieuwe producten in het account. Geeft ({nummer: item_id}, aantal gekoppeld aan bestaand).

    Een product dat al als artikel bestaat (zelfde artikelnummer of dezelfde titel) wordt
    gekoppeld en nooit nog een keer aangemaakt.
    """
    bestaand = await naast_de_lus(lambda: fetch_all(
        lambda: db.table("items").select("id,sku,title").eq("user_id", user_id)))
    per_sku = {str(r["sku"]).strip().lower(): r["id"] for r in bestaand if r.get("sku")}
    per_titel: dict[str, str | None] = {}
    for r in bestaand:
        k = _norm(r.get("title"))
        if k:
            per_titel[k] = None if k in per_titel else r["id"]   # dubbel = niet gebruiken

    koppelingen: dict[str, str] = {}
    gekoppeld = 0
    aan_te_maken: list[tuple[str, dict]] = []
    gezien_sku: set[str] = set()
    for p in nieuw:
        nr = str(p["platform_listing_id"])
        art = _artikel(p, staat, categorie)
        sku = str(art["sku"]).strip().lower()
        gevonden = per_sku.get(sku) or per_titel.get(_norm(art["title"]))
        if gevonden:
            koppelingen[nr] = gevonden
            gekoppeld += 1
            continue
        if sku in gezien_sku:                       # twee producten met hetzelfde nummer in de winkel
            art["sku"] = f"{art['sku']}-{nr}"
        gezien_sku.add(sku)
        aan_te_maken.append((nr, art))

    if aan_te_maken:
        try:
            from backend.services.photo_mirror import mirror_photos_bulk
            fotos = await mirror_photos_bulk([a["photo_urls"] for _, a in aan_te_maken], user_id)
        except Exception:  # noqa: BLE001 — dan blijven het de adressen van de winkel zelf
            logger.exception("jouwweb: foto's niet gespiegeld voor %s", user_id)
            fotos = [None] * len(aan_te_maken)
        for (nr, art), f in zip(aan_te_maken, fotos):
            art["photo_urls"] = f or art["photo_urls"]
            art["id"] = str(uuid.uuid4())
            art["user_id"] = user_id
            koppelingen[nr] = art["id"]
        rijen = [a for _, a in aan_te_maken]
        for i in range(0, len(rijen), 50):
            blok = rijen[i:i + 50]
            await naast_de_lus(lambda blok=blok: db.table("items").insert(blok).execute())
    _MAAKTE_NET.clear()
    _MAAKTE_NET.update(a["id"] for _, a in aan_te_maken)
    return koppelingen, gekoppeld


# Artikelen die de laatste _maak_artikelen echt aanmaakte (niet: aan een bestaand gekoppeld).
_MAAKTE_NET: set[str] = set()
MAX_PLAATSEN_PER_RONDE = 20


async def _plaats(user_id: str, item_ids: list[str], kanalen: list[str], uit: dict) -> None:
    """Zet nieuwe artikelen op de gekozen kanalen. Mist een artikel iets wat het kanaal vraagt
    (maat, merk, kleur), dan wordt het overgeslagen en geteld, nooit half geplaatst."""
    from backend.services import crosslist
    kanalen = [k for k in kanalen if k in ("marktplaats", "2dehands")]
    try:
        from backend.services import instellingen
        uitgezet = set(await naast_de_lus(lambda: instellingen.kanalen_uit(user_id)))
        kanalen = [k for k in kanalen if k not in uitgezet]
    except Exception:  # noqa: BLE001
        logger.exception("jouwweb: kanaalvoorkeuren niet gelezen voor %s", user_id)
    if not kanalen:
        return
    for item_id in item_ids[:MAX_PLAATSEN_PER_RONDE]:
        try:
            await crosslist.publish_to_platforms(item_id, kanalen, user_id)
            uit["geplaatst"] += 1
        except Exception:  # noqa: BLE001 — CrosslistValidationError: mist een veld; de rest gaat door
            uit["niet_geplaatst"] += 1
    uit["niet_geplaatst"] += max(0, len(item_ids) - MAX_PLAATSEN_PER_RONDE)


async def voer_uit(user_id: str, snap: dict, acties: dict, staat: str,
                   categorie: str | None = None, plaats_op: list | None = None) -> dict:
    """Doet wat plan() zegt en werkt `snap` bij voor wat echt gelukt is."""
    from backend.services import crosslist
    db = get_db()
    uit = {"nieuw": 0, "gekoppeld": 0, "prijs": 0, "verkocht": 0, "gevraagd": 0,
           "mislukt": 0, "uitgesteld": 0, "geplaatst": 0, "niet_geplaatst": 0}

    nieuw = acties["nieuw"]
    bestaand_aantal = sum(1 for e in snap.values() if e.get("i"))
    ruimte = max(0, MAX_ARTIKELEN - bestaand_aantal)
    te_doen = nieuw[:min(MAX_NIEUW_PER_RONDE, ruimte)]
    uit["uitgesteld"] = len(nieuw) - len(te_doen)
    if te_doen:
        try:
            koppelingen, gekoppeld = await _maak_artikelen(db, user_id, te_doen, staat, categorie)
            for p in te_doen:
                nr = str(p["platform_listing_id"])
                if nr in koppelingen:
                    snap[nr]["i"] = koppelingen[nr]
                    snap[nr]["p"] = _prijs(p)
            uit["gekoppeld"] = gekoppeld
            uit["nieuw"] = len(koppelingen) - gekoppeld
            if plaats_op:
                await _plaats(user_id, [i for i in koppelingen.values() if i in _MAAKTE_NET],
                              plaats_op, uit)
        except Exception:  # noqa: BLE001 — niets in snap gezet, dus volgend uur opnieuw
            logger.exception("jouwweb: nieuwe artikelen mislukt voor %s", user_id)
            uit["mislukt"] += len(te_doen)

    for nr, item_id, oud, nieuw_prijs in acties["prijs"]:
        try:
            await naast_de_lus(lambda: db.table("items").update({"price": nieuw_prijs})
                               .eq("id", item_id).eq("user_id", user_id).execute())
            snap[nr]["p"] = nieuw_prijs
            uit["prijs"] += 1
            try:
                await crosslist.sync_price_to_platforms(item_id, user_id)
            except Exception:  # noqa: BLE001 — de prijs staat; de kanalen volgen bij de volgende wijziging
                logger.exception("jouwweb: prijs niet doorgezet naar kanalen voor %s", item_id)
        except Exception:  # noqa: BLE001
            logger.exception("jouwweb: prijs niet bijgewerkt voor %s", item_id)
            uit["mislukt"] += 1

    if acties["verdacht"]:
        logger.warning("jouwweb %s: %d uitverkocht en %d verdwenen is te veel ineens, niets afgemeld",
                       user_id, len(acties["dicht"]), len(acties["vraag"]))
        return {**uit, "verdacht": True}

    for nr, item_id in acties["dicht"]:
        try:
            await crosslist.handle_item_sold(
                item_id, PLATFORM, sold_price=None, bewijs=crosslist.BEWIJS_KANAAL_ZEGT_VERKOCHT)
            snap[nr]["d"] = True
            uit["verkocht"] += 1
        except Exception:  # noqa: BLE001 — niet als gedaan onthouden: volgend uur opnieuw
            logger.exception("jouwweb: verkoop niet afgehandeld voor %s", item_id)
            uit["mislukt"] += 1

    for nr, item_id in acties["vraag"]:
        try:
            rijen = (await naast_de_lus(lambda: db.table("listings").select("platform,status")
                     .eq("item_id", item_id).in_("status", ["active", "relisting", "hidden", "pending"])
                     .execute())).data or []
            for platform in sorted({r["platform"] for r in rijen}):
                await crosslist._vraag_het_de_verkoper(db, item_id, platform)
            snap[nr]["q"] = True        # één keer vragen per verdwijning
            uit["gevraagd"] += 1
        except Exception:  # noqa: BLE001
            logger.exception("jouwweb: vraag niet klaargezet voor %s", item_id)
            uit["mislukt"] += 1
    return uit


async def ronde_voor(user_id: str, droog: bool = False, negeer_vlag: bool = False) -> dict:
    """Eén winkel. droog=True: lezen en plannen, niets schrijven (ook de staat niet)."""
    if not (negeer_vlag or staat_aan()):
        return {"overgeslagen": "vlag uit"}
    db = get_db()
    rij = await naast_de_lus(lambda: lees_rij(db, user_id))
    if not rij or not rij.get("aan") or not rij.get("adres"):
        return {"overgeslagen": "niet gekoppeld"}
    if not droog:
        from backend.services import shopify_auto_import as sai
        if not await sai._mag_importeren(user_id):
            return {"overgeslagen": "geen toegang"}

    nu = datetime.now(timezone.utc).isoformat()
    stand = dict(rij.get("stand") or {})
    try:
        ronde = await asyncio.to_thread(lees_ronde, rij["adres"])
    except WinkelFout as e:
        stand.update({"fout": str(e), "poging": nu})
        if not droog:
            await naast_de_lus(lambda: bewaar_rij(db, user_id, {**rij, "stand": stand}))
        return {"overgeslagen": f"winkel niet gelezen: {e}"}

    if rij.get("alleen_titel"):
        # Alleen producten waarvan de titel past (bijv. "tweedehands|preloved"). De rest wordt
        # niet gelezen als nieuw, maar blijft in_sitemap en telt dus nooit als "weg".
        try:
            past = re.compile(rij["alleen_titel"], re.I)
            ronde.gelezen = [p for p in ronde.gelezen if past.search(p.get("title") or "")]
        except re.error:
            return {"overgeslagen": "ongeldig titelfilter"}

    snap = {k: dict(v) for k, v in (rij.get("snap") or {}).items()}
    acties = plan(snap, ronde)
    samenvatting = {"gelezen": len(ronde.gelezen), "mislukt": len(ronde.mislukt),
                    "nieuw": len(acties["nieuw"]), "prijs": len(acties["prijs"]),
                    "dicht": len(acties["dicht"]), "vraag": len(acties["vraag"]),
                    "verdacht": acties["verdacht"], "weg_betrouwbaar": acties["weg_betrouwbaar"]}
    if droog:
        return {"droog": True, **samenvatting}

    from backend.services import instellingen
    inst = await naast_de_lus(lambda: instellingen.lees(user_id))
    staat_item = inst.get(instellingen.IMPORT_STAAT)
    if staat_item not in instellingen.STATEN:
        staat_item = "good"
    gedaan = await voer_uit(user_id, snap, acties, staat_item,
                              rij.get("categorie"), rij.get("plaats_op"))
    stand.update({"gecontroleerd": nu, "fout": None, "laatste": {**samenvatting, **gedaan}})
    if gedaan.get("nieuw") or gedaan.get("gekoppeld"):
        stand["laatst_toegevoegd_om"] = nu
    await naast_de_lus(lambda: bewaar_rij(db, user_id, {**rij, "snap": snap, "stand": stand}))
    logger.info("jouwweb %s: %s", user_id, stand["laatste"])
    return {**samenvatting, **gedaan}


async def ronde_alle_winkels() -> dict:
    if not staat_aan():
        return {"overgeslagen": "vlag uit"}
    db = get_db()
    rijen = ((await naast_de_lus(lambda: db.table("platform_credentials").select("user_id,extra_data")
              .eq("platform", RIJ).execute())).data or [])
    totaal = {"winkels": 0, "nieuw": 0, "prijs": 0, "verkocht": 0}
    for r in rijen:
        if not (r.get("extra_data") or {}).get("aan"):
            continue
        totaal["winkels"] += 1
        try:
            uit = await ronde_voor(r["user_id"])
            for k in ("nieuw", "prijs", "verkocht"):
                totaal[k] += int(uit.get(k) or 0)
        except Exception:  # noqa: BLE001 — één winkel mag de rest niet blokkeren
            logger.exception("jouwweb-ronde mislukt voor %s", r["user_id"])
    return totaal
