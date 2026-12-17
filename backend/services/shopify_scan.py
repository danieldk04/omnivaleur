"""Bestaande Shopify-producten inlezen als importkandidaten.

WAAROM (23-09-2026, Goudlief)
Een winkelier met zijn voorraad in Shopify wil die vanuit Shopify op Marktplaats
en de rest krijgen. Tot nu toe kon Omnivaleur alleen NAAR Shopify schrijven;
inlezen ging alleen vanuit Marktplaats, 2dehands en Vinted. Voor Goudlief was dat
de reden om niet te beginnen ("voor mij is het een must").

HOE
Anders dan de andere kanalen heeft de extensie hier niets te doen: de server
heeft de sleutel van de winkel al (dezelfde die het publiceren gebruikt, met
read_products erin). We lezen de actieve producten via de Admin API en geven ze
aan precies dezelfde opslag als een Marktplaats- of Vinted-scan
(jobs._store_scan_results). Daardoor werkt alles erna vanzelf mee: de
te-beoordelen lijst, koppelen aan een bestaand artikel, bulk importeren, en het
bijschrijven van de advertentierij met het Shopify-productnummer. Dat laatste is
wat een verkoop in de winkel later aan het artikel koppelt
(shopify_orders.match_shopify_sale matcht op product_id).
"""
from __future__ import annotations

import logging
import re
from collections import Counter
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

API_VERSIE = "2024-01"          # dezelfde als ShopifyClient en de verkoopcontrole
PER_PAGINA = 250                # het maximum dat Shopify per keer toestaat
MAX_PAGINAS = 80                # 20.000 producten: ruim, maar nooit eindeloos
VELDEN = ("id,title,body_html,vendor,handle,images,variants,options,tags,"
          "product_type,status,published_at,created_at")


def volgende_pagina(link_header: str | None) -> str | None:
    """page_info van de volgende pagina uit Shopify's Link-kop, of None."""
    for deel in (link_header or "").split(","):
        if 'rel="next"' in deel:
            m = re.search(r"page_info=([^&>]+)", deel)
            if m:
                return m.group(1)
    return None


def uitverkocht(product: dict) -> bool:
    """Alle varianten worden bijgehouden en staan op nul of minder.

    Een variant zonder voorraadbeheer telt als leverbaar: dan weten we het niet,
    en een artikel dat er wél is weglaten kost meer dan er één te veel tonen."""
    varianten = product.get("variants") or []
    if not varianten:
        return False
    for v in varianten:
        if v.get("inventory_management") != "shopify":
            return False
        if (v.get("inventory_quantity") or 0) > 0:
            return False
    return True


def winkelnaam_als_merk(producten: list[dict]) -> str | None:
    """De vendor die Shopify invult als niemand een merk opgaf: de winkelnaam.

    Staat bij (vrijwel) elk product dezelfde vendor, dan is dat geen merk maar de
    winkel zelf, en die hoort niet als merk op Marktplaats te belanden."""
    namen = [(p.get("vendor") or "").strip() for p in producten]
    namen = [n for n in namen if n]
    if len(namen) < 10:
        return None
    naam, aantal = Counter(namen).most_common(1)[0]
    return naam if aantal / len(producten) >= 0.9 else None


def naar_scanregel(product: dict, shop: str, winkelnaam: str | None = None) -> dict:
    """Eén Shopify-product in de vorm die _store_scan_results verwacht."""
    from backend.platforms.shopify_importer import _convert

    basis = _convert(product)
    fotos = [u for u in (basis.get("photo_urls") or []) if u]
    vendor = (product.get("vendor") or "").strip()
    merk = basis.get("brand") or (vendor if vendor and vendor != winkelnaam else None)
    handle = product.get("handle") or ""
    # Materiaal opnieuw zoeken in de platte tekst, die zijn regels nog heeft.
    # _convert zoekt in html waarvan elke <br> een spatie werd, en pakte daardoor
    # de rest van de omschrijving mee: "Merino Wool Fit: Slim Fit Questions
    # welcome…" (gemeten op een echte winkel, 23-09-2026).
    materiaal = basis.get("material")
    m = re.search(r"Material:\s*([^\n]+)", basis.get("description") or "", re.IGNORECASE)
    if m:
        materiaal = m.group(1).strip().rstrip(".")
    elif materiaal and len(materiaal) > 40:
        materiaal = None     # liever leeg dan een halve zin als materiaal
    # Jongen of meisje staat bij veel winkels alleen in de labels (Janneke,
    # 18-10-2026: "meisje", "jongen", "unisex"; haar titels zeggen het nooit). Een
    # kinderrubriek die zo vaststaat gaat mee in de kandidaat, en wint bij het
    # importeren van de rubriekvraag (_item_data_from_candidate). Zonder label, of
    # zonder kinderrubriek: leeg, dan beslist de import zoals altijd.
    from backend.api.imports import _infer_attributes, geslacht_uit_labels
    geslacht = geslacht_uit_labels(product.get("tags"), product.get("product_type"))
    kind = (_infer_attributes(basis.get("title"), basis.get("description"), geslacht)
            if geslacht else {})
    if kind.get("gender") != "kinderen" or not kind.get("category"):
        kind = {}
    # Anders het producttype van de winkel zelf, als we dat zeker kennen
    # (Voordeelsieraden en Goudlief, 28-10-2026: "Kettingen", "Ringen").
    if not kind:
        from backend.api.imports import rubriek_uit_producttype
        kind = rubriek_uit_producttype(product.get("product_type"))
    return {
        "platform_listing_id": str(product["id"]),
        "platform_listing_url": f"https://{shop}/products/{handle}" if handle else None,
        "platform_listed_at": product.get("published_at") or product.get("created_at"),
        "title": basis.get("title") or "",
        "price": basis.get("price") or None,
        "photo_url": fotos[0] if fotos else None,
        "photo_urls": fotos,
        "description": basis.get("description") or None,
        "brand": merk,
        "size": basis.get("size"),
        "color": basis.get("color"),
        "material": materiaal,
        "gender": kind.get("gender"),
        "category": kind.get("category"),
        "is_closed": uitverkocht(product),
        # Het artikelnummer van de winkelier. Bij Shopify staat dat niet in de
        # titel ("(694) Grey…") maar op de variant, dus zonder dit veld zag de
        # scan een product dat al in Omnivaleur stond als nieuw. Gemeten bij
        # Revaleur: 16 producten stonden twee keer in de winkel, met hetzelfde
        # nummer, en werden als "New item" aangeboden (23-09-2026).
        "sku": ((product.get("variants") or [{}])[0].get("sku") or "").strip() or None,
    }


async def lees_producten(shop: str, token: str) -> list[dict]:
    """Alle actieve producten van de winkel, pagina voor pagina."""
    import httpx

    kop = {"X-Shopify-Access-Token": token}
    basis = f"https://{shop}/admin/api/{API_VERSIE}/products.json"
    producten: list[dict] = []
    page_info = None
    async with httpx.AsyncClient(timeout=httpx.Timeout(60.0, connect=10.0)) as c:
        for _ in range(MAX_PAGINAS):
            # Met page_info mag Shopify geen andere filters meer krijgen dan
            # limit en fields; status zit dan al in de cursor.
            params = {"limit": PER_PAGINA, "fields": VELDEN}
            if page_info:
                params["page_info"] = page_info
            else:
                params["status"] = "active"
            r = await c.get(basis, params=params, headers=kop)
            if r.status_code in (401, 403):
                raise PermissionError(r.status_code)
            r.raise_for_status()
            producten += r.json().get("products", [])
            page_info = volgende_pagina(r.headers.get("link"))
            if not page_info:
                return producten
    logger.warning("shopify-scan %s: gestopt na %d pagina's", shop, MAX_PAGINAS)
    return producten


def fotos_aanvullen(db, user_id: str, regels: list[dict]) -> int:
    """Artikelen met hooguit één foto krijgen de fotoreeks van hun Shopify-product.

    De gewone scan vult alleen LEGE velden aan, dus een artikel met één foto
    kreeg er nooit meer bij. Bij Revaleur stonden 35 gekoppelde artikelen op één
    foto terwijl hun Shopify-product er 5 tot 9 had (23-09-2026). Alleen op het
    productnummer (zeker dezelfde advertentie), nooit op titel of artikelnummer,
    en nooit minder foto's dan er stonden. Shopify's CDN is openbaar
    (access-control-allow-origin: *), dus de extensie kan ze gewoon ophalen."""
    from backend.database import fetch_all, fetch_all_in

    per_product = {r["platform_listing_id"]: r["photo_urls"] for r in regels
                   if len(r.get("photo_urls") or []) > 1}
    if not per_product:
        return 0
    items = fetch_all(lambda: db.table("items").select("id,photo_urls").eq("user_id", user_id))
    arm = {i["id"] for i in items if len(i.get("photo_urls") or []) <= 1}
    if not arm:
        return 0
    rijen = fetch_all_in(lambda: db.table("listings").select("item_id,platform,platform_listing_id"),
                         "item_id", list(arm))
    bijgewerkt = 0
    for l in rijen:
        fotos = per_product.get(str(l.get("platform_listing_id")))
        if l.get("platform") != "shopify" or not fotos or l["item_id"] not in arm:
            continue
        db.table("items").update({"photo_urls": fotos}).eq("id", l["item_id"]).execute()
        arm.discard(l["item_id"])
        bijgewerkt += 1
    return bijgewerkt


async def tel_concepten(shop: str, token: str) -> int:
    """Hoeveel producten staan in de winkel als concept (draft).

    WAAROM (08-10-2026, Janneke 31d28378): "kan nog niet alle producten vinden".
    De scan leest alleen actieve producten, en een concept bleef zo stil weg.
    Met dit getal zegt het dashboard waar de rest is. Mislukt het tellen, dan
    0: de scan zelf mag hier nooit op stuklopen."""
    import httpx

    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(20.0, connect=10.0)) as c:
            r = await c.get(f"https://{shop}/admin/api/{API_VERSIE}/products/count.json",
                            params={"status": "draft"},
                            headers={"X-Shopify-Access-Token": token})
            if r.status_code != 200:
                return 0
            return int((r.json() or {}).get("count") or 0)
    except Exception:  # noqa: BLE001
        return 0


async def scan_winkel(user_id: str, job_id: str) -> None:
    """Draait als achtergrondtaak na /imports/scan/shopify. Sluit de opdracht
    altijd af, met 'done' of met een 'error' die de verkoper kan lezen: een
    opdracht die op 'claimed' blijft hangen leest als een kapotte scan."""
    from backend.database import get_db, naast_de_lus
    from backend.platforms.shopify import _shop_creds
    from backend.api.jobs import _store_scan_results

    db = get_db()

    async def zet(velden: dict) -> None:
        # Een tijdstip bij elke voortgangsmelding: zonder "at" ziet de
        # opruimregel in jobs._recover_stale_claims de scan als vastgelopen.
        prog = (velden.get("result") or {}).get("_progress")
        if isinstance(prog, dict):
            prog["at"] = datetime.now(timezone.utc).isoformat()
        await naast_de_lus(lambda: db.table("jobs").update(velden).eq("id", job_id).execute(),
                           herkans=True)

    async def fout(tekst: str) -> None:
        await zet({"status": "error", "done_at": datetime.now(timezone.utc).isoformat(),
                   "result": {"error": tekst}})

    try:
        rij = ((await naast_de_lus(lambda: db.table("platform_credentials")
                                   .select("user_id,access_token,extra_data")
                                   .eq("user_id", user_id).eq("platform", "shopify")
                                   .limit(1).execute(), herkans=True)).data or [])
        if not rij:
            await fout("Your Shopify store isn't connected yet. Connect it under Platforms first.")
            return
        shop, token = await _shop_creds({**rij[0], "user_id": user_id})
        if not (shop and token):
            await fout("Your Shopify connection is incomplete. Reconnect it under Platforms.")
            return

        await zet({"result": {"_progress": {"stage": "listing",
                                            "message": "Reading the products in your Shopify store…"}}})
        try:
            producten = await lees_producten(shop, token)
        except PermissionError:
            await fout("Shopify refused access to your products. Reconnect your store under "
                       "Platforms and make sure read_products is among the permissions.")
            return

        # Een winkel met voorraad krijgt meteen de vlag, zodat zijn eerste verkoop
        # elders het product niet wist. Zie backend/services/shopify_voorraad.py.
        try:
            from backend.services.shopify_voorraad import markeer_als_voorraadwinkel
            await markeer_als_voorraadwinkel(db, user_id, producten)
        except Exception:  # noqa: BLE001 — de scan gaat voor
            logger.exception("shopify-scan: voorraadvlag niet gezet voor %s", user_id)

        winkelnaam = winkelnaam_als_merk(producten)
        regels = [naar_scanregel(p, shop, winkelnaam) for p in producten]
        await zet({"result": {"_progress": {"stage": "saving", "current": len(regels),
                                            "total": len(regels),
                                            "message": f"Saving {len(regels)} products to your dashboard…"}}})
        job = {"id": job_id, "user_id": user_id, "platform": "shopify"}
        # Vóór het opslaan: dat overschrijft wat we van de vorige keer wisten.
        from backend.services.webshop_fotos import uit_scanregels
        await uit_scanregels(db, user_id, "shopify", regels)
        await naast_de_lus(lambda: _store_scan_results(db, job, regels))
        try:
            n = await naast_de_lus(lambda: fotos_aanvullen(db, user_id, regels))
            if n:
                logger.info("shopify-scan %s: %d artikelen kregen hun Shopify-foto's", user_id, n)
        except Exception:  # noqa: BLE001 — foto's aanvullen mag de scan niet laten falen
            logger.exception("shopify-scan: foto's aanvullen mislukt voor %s", user_id)

        concepten = await tel_concepten(shop, token)
        te_koop = [r for r in regels if not r["is_closed"]]
        logger.info("shopify-scan %s (%s): %d producten, %d te koop, %d uitverkocht",
                    user_id, shop, len(regels), len(te_koop), len(regels) - len(te_koop))
        await zet({"status": "done", "done_at": datetime.now(timezone.utc).isoformat(),
                   "result": {"listings": [{"platform_listing_id": r["platform_listing_id"]}
                                           for r in te_koop],
                              "scan_meta": {"gevonden": len(te_koop),
                                            "uitverkocht": len(regels) - len(te_koop),
                                            "concepten": concepten}}})
    except Exception as e:  # noqa: BLE001
        logger.exception("shopify-scan mislukt voor %s", user_id)
        try:
            await fout(f"The Shopify scan failed ({type(e).__name__}). Try again in a moment.")
        except Exception:  # noqa: BLE001
            logger.exception("shopify-scan: kon de opdracht niet afsluiten")
