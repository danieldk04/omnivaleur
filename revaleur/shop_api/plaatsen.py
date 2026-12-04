"""Omnivaleur plaatst, wijzigt en haalt artikelen van revaleur.com (Revaleur als kanaal in Omnivaleur).

Daarmee is Shopify niet meer nodig om iets nieuws in de winkel te krijgen. Alle berichten zijn ondertekend zoals in
docs/koppeling.md (HMAC-SHA256 over de ruwe body, header X-Revaleur-Signature):

  POST /api/revaleur/koppeling/plaatsen   {sku, titel, beschrijving | beschrijving_html, prijs, retail?, merk?, type?,
                                           fotos:[url], tags?, koppel_alleen?, shopify_id?}
       plaatst een nieuw artikel of werkt het bestaande met dezelfde sku bij (ook de artikelen uit de Shopify-import);
       met koppel_alleen wordt een bestaand artikel alleen gekoppeld en blijft de inhoud ongemoeid
  POST /api/revaleur/koppeling/verbergen  {id}        van de site af zonder verkoop (afmelden in Omnivaleur)
  POST /api/revaleur/koppeling/prijs      {id, prijs}
  POST /api/revaleur/koppeling/status     {id}        -> {status: beschikbaar | verkocht | verborgen | onbekend}
"""
import html
import json
import logging
import re
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Request

from . import koppeling
from .config import settings
from .db import get_db

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/revaleur/koppeling", tags=["revaleur-koppeling"])

NIEUWSTE = "latest-products-1"
# Categoriecollecties van de winkel en de woorden waaraan je een artikel herkent (type en titel, Engels).
CATEGORIEEN = [
    ("suits-blazers", ("suit", "blazer", "sport coat", "sportcoat", "tuxedo")),
    ("outerwear", ("jacket", "coat", "parka", "gilet", "vest", "bodywarmer", "anorak", "overshirt", "windbreaker", "fleece")),
    ("hoodies", ("hoodie", "hooded")),
    ("jumpers-sweaters-1", ("sweater", "jumper", "cardigan", "pullover", "half zip", "half-zip", "quarter zip", "1/4 zip",
                            "sweatshirt", "knit")),
    ("shoes", ("shoe", "sneaker", "boot", "loafer", "trainer", "derby", "oxford", "brogue", "sandal")),
    ("shorts", ("shorts",)),
    ("chinos", ("chino",)),
    ("trousers", ("trousers", "pants", "jeans", "joggers", "slacks")),
    ("activewear", ("tracksuit", "track jacket", "track top", "activewear", "sportswear", "running", "training")),
    ("tops-shirts", ("shirt", "polo", "t-shirt", "tee", "top", "blouse", "henley", "rugby")),
]


def _nu() -> str:
    return datetime.now(timezone.utc).isoformat()


async def _bericht(request: Request) -> dict:
    body = await request.body()
    if not koppeling.klopt(body, request.headers.get(koppeling.KOP, "")):
        raise HTTPException(401, "Ongeldige handtekening")
    try:
        data = json.loads(body or b"{}")
    except ValueError:
        raise HTTPException(400, "Geen geldige JSON")
    if not isinstance(data, dict):
        raise HTTPException(400, "Geen geldige JSON")
    return data


def slug(tekst: str) -> str:
    t = re.sub(r"[^a-z0-9]+", "-", (tekst or "").lower()).strip("-")
    return t[:80].strip("-") or "artikel"


def beschrijving_html(tekst: str) -> str:
    """Platte tekst uit Omnivaleur naar veilige html: geen opmaak van buiten, wel de regels."""
    t = (tekst or "").replace("\r\n", "\n").strip()
    return "<br>".join(html.escape(r) for r in t.split("\n"))


def categorie_van(titel: str, type_: str) -> str | None:
    """De eerste categorie waarvan een woord in het type of de titel staat. Het type weegt eerst."""
    for bron in (type_ or "", titel or ""):
        tekst = f" {bron.lower()} "
        for handle, woorden in CATEGORIEEN:
            if any(re.search(rf"(?<![a-z]){re.escape(w)}s?(?![a-z])", tekst) for w in woorden):
                return handle
    return None


def collecties_voor(product: dict, bestaande: set[str]) -> list[str]:
    """In welke bestaande collecties dit artikel hoort: alles, nieuwste, het merk en de categorie."""
    uit = [h for h in ("all", NIEUWSTE) if h in bestaande]
    if product.get("merk") and slug(product["merk"]) in bestaande:
        uit.append(slug(product["merk"]))
    cat = categorie_van(product.get("titel", ""), product.get("type", ""))
    if cat and cat in bestaande:
        uit.append(cat)
    return uit


def _zet_in_collecties(db, product: dict) -> list[str]:
    rijen = db.table("collecties").select("handle,producten").execute().data or []
    per_handle = {r["handle"]: list(r.get("producten") or []) for r in rijen}
    gekozen = collecties_voor(product, set(per_handle))
    for h in gekozen:
        leden = per_handle[h]
        if product["id"] in leden:
            continue
        # Nieuwste bovenaan, zoals de winkel ze toont.
        db.table("collecties").update({"producten": [product["id"], *leden]}).eq("handle", h).execute()
    return gekozen


def _vrije_handle(db, basis: str) -> str:
    handle, n = basis, 2
    while db.table("producten").select("id").eq("handle", handle).execute().data:
        handle, n = f"{basis}-{n}", n + 1
    return handle


@router.post("/plaatsen")
async def plaatsen(request: Request):
    d = await _bericht(request)
    sku = str(d.get("sku") or "").strip()
    titel = str(d.get("titel") or "").strip()
    try:
        prijs = round(float(d.get("prijs")), 2)
    except (TypeError, ValueError):
        prijs = 0
    fotos = [u for u in (d.get("fotos") or []) if isinstance(u, str) and u.startswith("https://")]
    ontbreekt = [n for n, ok in (("sku", sku), ("titel", titel), ("prijs", prijs > 0), ("fotos", fotos)) if not ok]
    if ontbreekt:
        raise HTTPException(422, "Ontbreekt: " + ", ".join(ontbreekt))
    try:
        retail = round(float(d["retail"]), 2) if d.get("retail") else None
    except (TypeError, ValueError):
        retail = None
    velden = {
        "sku": sku, "titel": titel[:200], "prijs": prijs, "retail": retail if retail and retail > prijs else None,
        "merk": str(d.get("merk") or "").strip() or None, "type": str(d.get("type") or "").strip() or None,
        # Ondertekend en uit Daniels eigen Shopify: die html nemen we over zoals de import dat ook deed.
        "beschrijving_html": (str(d["beschrijving_html"]) if d.get("beschrijving_html")
                              else beschrijving_html(d.get("beschrijving") or "")),
        "fotos": [{"src": u, "b": None, "h": None} for u in fotos[:20]],
        "tags": [str(t) for t in (d.get("tags") or [])][:20],
        "status": "beschikbaar", "bijgewerkt_op": _nu(),
    }
    db = get_db()
    bestaand = db.table("producten").select("id,handle,status,sku,tags").eq("sku", sku).execute().data or []
    # Eén sku is één stuk: werk het bestaande artikel bij (ook een uit de Shopify-import), zodat er nooit twee staan.
    # Een open (niet verkocht) artikel gaat voor; anders het eerste, dat dan weer te koop komt.
    doel = next((r for r in bestaand if r["status"] != "verkocht"), bestaand[0] if bestaand else None)
    # Het Shopify-product-id is bij de overzetting het product-id hier geworden. Dat gaat voor de sku: Omnivaleur en
    # Shopify hebben niet altijd hetzelfde artikelnummer (IMP-07733570 tegen 1003), en dan gaf de sku een dubbel stuk.
    shopify_id = str(d.get("shopify_id") or "").strip()
    if shopify_id:
        via_id = db.table("producten").select("id,handle,status,sku,tags").eq("id", shopify_id).execute().data or []
        if via_id:
            doel = via_id[0]
    if doel and d.get("koppel_alleen"):
        # Alleen koppelen: de inhoud uit de Shopify-overzetting blijft zoals hij is. Een verborgen artikel komt terug,
        # en het artikelnummer wordt dat van Omnivaleur, zodat een verkoop hier het juiste stuk daar afmeldt.
        wijzig = {}
        if doel["status"] == "verborgen":
            wijzig["status"] = "beschikbaar"
        if doel.get("sku") != sku:
            wijzig["sku"] = sku
        if wijzig:
            db.table("producten").update({**wijzig, "bijgewerkt_op": _nu()}).eq("id", doel["id"]).execute()
        # Een eerder per ongeluk aangemaakte tweeling (omv-, zelfde sku) verdwijnt van de site.
        for r in bestaand:
            if r["id"] != doel["id"] and r["id"].startswith("omv-") and r["status"] == "beschikbaar":
                db.table("producten").update({"status": "verborgen", "bijgewerkt_op": _nu()}).eq("id", r["id"]).execute()
                wijzig["tweeling_verborgen"] = r["id"]
        if wijzig:
            koppeling.bouw_site_opnieuw()
        return {"id": doel["id"], "handle": doel["handle"], "nieuw": False, "collecties": [], "gekoppeld": True,
                "status": "beschikbaar" if doel["status"] == "verborgen" else doel["status"],
                "url": f"{settings.site_url.rstrip('/')}/products/{doel['handle']}"}
    if doel:
        # Een in de beheerpagina vastgezet gender (tag gender:...) overleeft het opnieuw publiceren.
        vast = [t for t in (doel.get("tags") or []) if str(t).startswith("gender:")]
        if vast:
            velden["tags"] = [t for t in velden["tags"] if not str(t).startswith("gender:")][:19] + vast[:1]
        db.table("producten").update(velden).eq("id", doel["id"]).execute()
        product = {**doel, **velden}
        nieuw = False
    else:
        product = {"id": f"omv-{slug(sku)}", "handle": _vrije_handle(db, f"{slug(titel)}-{slug(sku)}"), **velden}
        db.table("producten").insert(product).execute()
        nieuw = True
    gekozen = _zet_in_collecties(db, product)
    koppeling.bouw_site_opnieuw()
    logger.info("[plaatsen] sku %s %s als %s, collecties %s", sku, "nieuw" if nieuw else "bijgewerkt", product["id"], gekozen)
    return {"id": product["id"], "handle": product["handle"], "nieuw": nieuw, "collecties": gekozen, "status": "beschikbaar",
            "url": f"{settings.site_url.rstrip('/')}/products/{product['handle']}"}


def _id_uit(d: dict) -> str:
    i = str(d.get("id") or "").strip()
    if not i:
        raise HTTPException(400, "id ontbreekt")
    return i


@router.post("/verbergen")
async def verbergen(request: Request):
    i = _id_uit(await _bericht(request))
    db = get_db()
    db.table("producten").update({"status": "verborgen", "bijgewerkt_op": _nu()}).eq("id", i).eq("status", "beschikbaar").execute()
    koppeling.bouw_site_opnieuw()
    return {"ok": True}


@router.post("/prijs")
async def prijs(request: Request):
    d = await _bericht(request)
    i = _id_uit(d)
    try:
        nieuw = round(float(d.get("prijs")), 2)
    except (TypeError, ValueError):
        nieuw = 0
    if nieuw <= 0:
        raise HTTPException(422, "prijs ontbreekt")
    db = get_db()
    db.table("producten").update({"prijs": nieuw, "bijgewerkt_op": _nu()}).eq("id", i).execute()
    koppeling.bouw_site_opnieuw()
    return {"ok": True}


@router.post("/status")
async def status(request: Request):
    i = _id_uit(await _bericht(request))
    rij = get_db().table("producten").select("status").eq("id", i).execute().data or []
    return {"status": rij[0]["status"] if rij else "onbekend"}
