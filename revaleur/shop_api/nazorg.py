"""Alles na de betaling, wat Shopify eerst deed: verzonden, bezorgd, retour, terugbetalen, contact, en Daniels beheerpagina.

  Klant (openbaar, via de site):
    POST /api/revaleur/bestelling-status   {nummer, email}            -> status, track & trace, wat je kunt retourneren
    POST /api/revaleur/retour              {nummer, email, product_ids, reden}
    POST /api/revaleur/contact             {naam, email, bericht, website(honeypot)}
  Daniel (header X-Beheer-Sleutel, zie beheer_sleutel()):
    GET  /api/revaleur/beheer                                         -> de beheerpagina (html)
    GET  /api/revaleur/beheer/bestellingen
    POST /api/revaleur/beheer/bestelling/{id}/verzonden  {track_trace, vervoerder}
    POST /api/revaleur/beheer/bestelling/{id}/afgeleverd
    POST /api/revaleur/beheer/bestelling/{id}/terugbetalen {bedrag}   (leeg = alles wat nog openstaat)
    POST /api/revaleur/beheer/retour/{id}/ontvangen                   -> terugbetalen + mail
    POST /api/revaleur/beheer/retour/{id}/afwijzen
Bezorgd zetten gaat vanzelf voor PostNL (volg_bezorging, elke 2 uur); de knop is er voor de andere vervoerders.
"""
import asyncio
import hashlib
import hmac
import logging
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx
import stripe
from fastapi import APIRouter, Header, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from . import mail
from .config import settings
from .db import get_db

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/revaleur", tags=["revaleur-nazorg"])

RETOUR_DAGEN = 14            # na bezorging (retourbeleid)
RETOUR_DAGEN_ZONDER_BEZORGDATUM = 30   # na betaling, als de bezorgdatum onbekend is


def _nu() -> datetime:
    return datetime.now(timezone.utc)


def beheer_sleutel() -> str:
    """Eigen variabele REVALEUR_BEHEER_SLEUTEL, anders afgeleid van het koppelingsgeheim (zodat er geen nieuwe Railway-variabele nodig is)."""
    if settings.beheer_sleutel:
        return settings.beheer_sleutel
    if not settings.koppeling_geheim:
        return ""
    return hmac.new(settings.koppeling_geheim.encode(), b"revaleur-beheer-v1", hashlib.sha256).hexdigest()[:32]


def _check(sleutel: str | None) -> None:
    echt = beheer_sleutel()
    if not echt or not hmac.compare_digest(echt, sleutel or ""):
        raise HTTPException(401, "Geen toegang")


def _bestelling(db, bid: str) -> dict:
    rij = db.table("bestellingen").select("*").eq("id", bid).limit(1).execute().data
    if not rij:
        raise HTTPException(404, "Bestelling niet gevonden")
    return rij[0]


def _zoek_klantbestelling(db, nummer: str, email: str) -> dict:
    nr = re.sub(r"\D", "", str(nummer or ""))
    if not nr or not email:
        raise HTTPException(400, "nummer en email zijn nodig")
    rij = db.table("bestellingen").select("*").eq("nummer", int(nr)).limit(1).execute().data
    if not rij or (rij[0].get("email") or "").strip().lower() != email.strip().lower():
        raise HTTPException(404, "Bestelling niet gevonden")
    return rij[0]


def _tijd(s: str | None) -> datetime | None:
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None


def retour_tot(b: dict) -> datetime | None:
    if b.get("afgeleverd_op"):
        return _tijd(b["afgeleverd_op"]) + timedelta(days=RETOUR_DAGEN)
    if b.get("betaald_op"):
        return _tijd(b["betaald_op"]) + timedelta(days=RETOUR_DAGEN_ZONDER_BEZORGDATUM)
    return None


# ------------------------------------------------------------------ acties (ook los te testen)
def zet_verzonden(db, b: dict, track_trace: str, vervoerder: str = "postnl") -> dict:
    upd = {"status": "verzonden", "track_trace": (track_trace or "").strip() or None, "vervoerder": (vervoerder or "postnl").lower(),
           "verzonden_op": b.get("verzonden_op") or _nu().isoformat()}
    db.table("bestellingen").update(upd).eq("id", b["id"]).execute()
    b = {**b, **upd}
    if b.get("email") and not b.get("mail_verzonden_op"):
        mail.stuur(b["email"], *mail.bericht_verzonden(b))
        db.table("bestellingen").update({"mail_verzonden_op": _nu().isoformat()}).eq("id", b["id"]).execute()
    return b


def zet_afgeleverd(db, b: dict) -> dict:
    upd = {"afgeleverd_op": b.get("afgeleverd_op") or _nu().isoformat()}
    if b.get("status") in ("betaald", "verzonden"):
        upd["status"] = "afgeleverd"
    db.table("bestellingen").update(upd).eq("id", b["id"]).execute()
    b = {**b, **upd}
    if b.get("email") and not b.get("mail_afgeleverd_op"):
        mail.stuur(b["email"], *mail.bericht_afgeleverd(b))
        db.table("bestellingen").update({"mail_afgeleverd_op": _nu().isoformat()}).eq("id", b["id"]).execute()
    return b


def open_bedrag(b: dict) -> float:
    return round(float(b.get("totaal") or 0) - float(b.get("terugbetaald") or 0), 2)


def _payment_intent(b: dict) -> str:
    if b.get("payment_intent"):
        return b["payment_intent"]
    s = stripe.checkout.Session.retrieve(b["stripe_sessie"], api_key=settings.stripe_secret_key)
    pi = s.get("payment_intent")
    if not pi:
        raise HTTPException(409, "Geen betaling gevonden bij deze bestelling")
    return pi


def boek_terugbetaling(db, b: dict, bedrag: float, mailen: bool = True) -> dict:
    """Legt een (al in Stripe gedane) terugbetaling vast en mailt de klant."""
    totaal_terug = round(float(b.get("terugbetaald") or 0) + bedrag, 2)
    status = "terugbetaald" if totaal_terug >= float(b.get("totaal") or 0) - 0.005 else "deels_terugbetaald"
    upd = {"terugbetaald": totaal_terug, "terugbetaald_op": _nu().isoformat(), "status": status}
    db.table("bestellingen").update(upd).eq("id", b["id"]).execute()
    b = {**b, **upd}
    if mailen and b.get("email"):
        try:
            mail.stuur(b["email"], *mail.bericht_terugbetaald(b, bedrag))
        except Exception as e:  # noqa: BLE001
            logger.error("[revaleur] mail terugbetaling #%s mislukt: %s", b.get("nummer"), e)
    return b


def terugbetalen(db, b: dict, bedrag: float | None = None) -> dict:
    rest = open_bedrag(b)
    bedrag = round(float(bedrag if bedrag is not None else rest), 2)
    if bedrag <= 0 or bedrag > rest + 0.005:
        raise HTTPException(400, f"Bedrag moet tussen 0 en {rest:.2f} liggen")
    stripe.Refund.create(api_key=settings.stripe_secret_key, payment_intent=_payment_intent(b),
                         amount=int(round(bedrag * 100)), metadata={"bron": "revaleur-beheer", "bestelling": str(b.get("nummer"))})
    return boek_terugbetaling(db, b, bedrag)


def verwerk_stripe_terugbetaling(db, charge: dict) -> None:
    """Webhook charge.refunded: terugbetaling vanuit het Stripe-dashboard. Die van de beheerpagina is al geboekt."""
    pi = charge.get("payment_intent")
    if not pi:
        return
    rij = db.table("bestellingen").select("*").eq("payment_intent", pi).limit(1).execute().data
    if not rij:
        return
    b = rij[0]
    stripe_terug = round((charge.get("amount_refunded") or 0) / 100, 2)
    verschil = round(stripe_terug - float(b.get("terugbetaald") or 0), 2)
    if verschil > 0.005:
        boek_terugbetaling(db, b, verschil)


# ------------------------------------------------------------------ PostNL: bezorgd vanzelf herkennen
def postnl_bezorgd(b: dict) -> bool:
    code = (b.get("track_trace") or "").strip()
    adres = b.get("adres") or {}
    if not code or code.startswith("http"):
        return False
    land = (adres.get("country") or b.get("land") or "NL").upper()
    postcode = (adres.get("postal_code") or "").replace(" ", "").upper()
    r = httpx.get(f"https://jouw.postnl.nl/track-and-trace/api/trackAndTrace/{code}-{land}-{postcode}?language=nl",
                  headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
    if r.status_code != 200:
        return False
    colli = (r.json() or {}).get("colli") or {}
    for c in colli.values():
        fase = (c.get("statusPhase") or {})
        if c.get("isDelivered") or fase.get("index") == 4 or "bezorgd" in (fase.get("message") or "").lower():
            return True
    return False


def volg_bezorging_een_keer() -> int:
    db = get_db()
    sinds = (_nu() - timedelta(days=30)).isoformat()
    rijen = (db.table("bestellingen").select("*").eq("status", "verzonden").is_("afgeleverd_op", "null")
             .gte("verzonden_op", sinds).execute().data or [])
    klaar = 0
    for b in rijen:
        if (b.get("vervoerder") or "postnl") != "postnl":
            continue
        try:
            if postnl_bezorgd(b):
                zet_afgeleverd(db, b)
                klaar += 1
        except Exception as e:  # noqa: BLE001
            logger.warning("[revaleur] bezorgstatus #%s niet op te halen: %s", b.get("nummer"), e)
    return klaar


async def volg_bezorging_lus() -> None:
    while True:
        try:
            await asyncio.to_thread(volg_bezorging_een_keer)
        except Exception as e:  # noqa: BLE001
            logger.warning("[revaleur] bezorgcontrole mislukt: %s", e)
        await asyncio.sleep(2 * 3600)


# ------------------------------------------------------------------ klant
class KlantIn(BaseModel):
    nummer: str
    email: str


class RetourIn(KlantIn):
    product_ids: list[str] = Field(..., min_length=1, max_length=20)
    reden: str = ""


class ContactIn(BaseModel):
    naam: str = ""
    email: str
    bericht: str = Field(..., min_length=2, max_length=5000)
    website: str = ""        # honeypot: mensen laten dit leeg
    taal: str = "en"


def _al_geretourneerd(db, bid: str) -> set[str]:
    rijen = db.table("retouren").select("product_ids,status").eq("bestelling_id", bid).execute().data or []
    return {p for r in rijen if r["status"] != "afgewezen" for p in r["product_ids"]}


@router.post("/bestelling-status")
async def bestelling_status(body: KlantIn):
    db = get_db()
    b = _zoek_klantbestelling(db, body.nummer, body.email)
    tot = retour_tot(b)
    weg = _al_geretourneerd(db, b["id"])
    return {"nummer": b["nummer"], "status": b.get("status"), "betaald_op": b.get("betaald_op"),
            "verzonden_op": b.get("verzonden_op"), "afgeleverd_op": b.get("afgeleverd_op"),
            "tracking_url": mail.tracking_url(b), "terugbetaald": float(b.get("terugbetaald") or 0),
            "artikelen": [{**a, "retour_mogelijk": a.get("product_id") not in weg} for a in b.get("artikelen") or []],
            "retour_tot": tot.isoformat() if tot else None,
            "retour_open": bool(tot and _nu() <= tot and b.get("status") != "terugbetaald")}


@router.post("/retour")
async def retour_aanvragen(body: RetourIn):
    db = get_db()
    b = _zoek_klantbestelling(db, body.nummer, body.email)
    tot = retour_tot(b)
    if not tot or _nu() > tot or b.get("status") == "terugbetaald":
        raise HTTPException(409, "retour_termijn_voorbij")
    in_bestelling = {a.get("product_id"): a for a in b.get("artikelen") or []}
    ids = [i for i in dict.fromkeys(body.product_ids) if i in in_bestelling and i not in _al_geretourneerd(db, b["id"])]
    if not ids:
        raise HTTPException(400, "geen_geldige_artikelen")
    r = db.table("retouren").insert({"bestelling_id": b["id"], "product_ids": ids, "reden": body.reden[:1000]}).execute().data[0]
    titels = [in_bestelling[i].get("titel") or i for i in ids]
    try:
        mail.stuur(b["email"], *mail.bericht_retour(b, r, titels))
        mail.aan_daniel(f"Retour R{r['nummer']} aangevraagd (bestelling #{b['nummer']})",
                        "Retour aangemeld voor:\n" + "\n".join(f"- {t}" for t in titels) +
                        f"\n\nReden: {body.reden or '-'}\nKlant: {b.get('naam')} <{b.get('email')}>\n\n"
                        f"Pakket binnen en in orde? Klik 'Ontvangen, terugbetalen' op {settings.api_url.rstrip('/')}/api/revaleur/beheer",
                        antwoord_naar=b.get("email"))
    except Exception as e:  # noqa: BLE001
        logger.error("[revaleur] retourmail R%s mislukt: %s", r.get("nummer"), e)
    return {"ok": True, "retour": r["nummer"]}


@router.post("/contact")
async def contact(body: ContactIn):
    if body.website:
        return {"ok": True}          # robot
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", body.email.strip()):
        raise HTTPException(400, "ongeldig_email")
    try:
        mail.aan_daniel(f"Contactformulier revaleur.com: {body.naam or body.email}",
                        f"Van: {body.naam} <{body.email}>\nTaal: {body.taal}\n\n{body.bericht}", antwoord_naar=body.email.strip())
    except Exception as e:  # noqa: BLE001
        logger.error("[revaleur] contactformulier niet doorgestuurd: %s", e)
        raise HTTPException(503, "niet_verstuurd")
    return {"ok": True}


# ------------------------------------------------------------------ Daniel
class VerzondenIn(BaseModel):
    track_trace: str = ""
    vervoerder: str = "postnl"


class BedragIn(BaseModel):
    bedrag: float | None = None


@router.get("/beheer", response_class=HTMLResponse)
async def beheerpagina():
    return HTMLResponse((Path(__file__).parent / "beheer.html").read_text(encoding="utf-8"),
                        headers={"X-Robots-Tag": "noindex", "Cache-Control": "no-store"})


@router.get("/beheer/bestellingen")
async def beheer_bestellingen(x_beheer_sleutel: str | None = Header(None)):
    _check(x_beheer_sleutel)
    db = get_db()
    best = db.table("bestellingen").select("*").order("nummer", desc=True).limit(200).execute().data or []
    ret = db.table("retouren").select("*").order("nummer", desc=True).limit(200).execute().data or []
    return {"bestellingen": best, "retouren": ret}


@router.post("/beheer/bestelling/{bid}/verzonden")
async def beheer_verzonden(bid: str, body: VerzondenIn, x_beheer_sleutel: str | None = Header(None)):
    _check(x_beheer_sleutel)
    db = get_db()
    return {"ok": True, "bestelling": zet_verzonden(db, _bestelling(db, bid), body.track_trace, body.vervoerder)}


@router.post("/beheer/bestelling/{bid}/afgeleverd")
async def beheer_afgeleverd(bid: str, x_beheer_sleutel: str | None = Header(None)):
    _check(x_beheer_sleutel)
    db = get_db()
    return {"ok": True, "bestelling": zet_afgeleverd(db, _bestelling(db, bid))}


@router.post("/beheer/bestelling/{bid}/terugbetalen")
async def beheer_terugbetalen(bid: str, body: BedragIn, x_beheer_sleutel: str | None = Header(None)):
    _check(x_beheer_sleutel)
    db = get_db()
    return {"ok": True, "bestelling": terugbetalen(db, _bestelling(db, bid), body.bedrag)}


def retour_bedrag(b: dict, product_ids: list[str], al_terug: set[str]) -> float:
    """Artikelen van de retour; plus de verzendkosten als daarmee de hele bestelling terug is (retourbeleid)."""
    prijzen = {a.get("product_id"): float(a.get("prijs") or 0) for a in b.get("artikelen") or []}
    bedrag = sum(prijzen.get(i, 0) for i in product_ids)
    if set(prijzen) <= (al_terug | set(product_ids)):
        bedrag += float(b.get("verzendkosten") or 0)
    return round(min(bedrag, open_bedrag(b)), 2)


@router.post("/beheer/retour/{rid}/ontvangen")
async def beheer_retour_ontvangen(rid: str, x_beheer_sleutel: str | None = Header(None)):
    _check(x_beheer_sleutel)
    db = get_db()
    r = (db.table("retouren").select("*").eq("id", rid).limit(1).execute().data or [None])[0]
    if not r or r["status"] != "aangevraagd":
        raise HTTPException(409, "Retour is al afgehandeld of bestaat niet")
    b = _bestelling(db, r["bestelling_id"])
    eerder = {p for x in (db.table("retouren").select("product_ids,status").eq("bestelling_id", b["id"]).eq("status", "ontvangen")
                          .execute().data or []) for p in x["product_ids"]}
    bedrag = retour_bedrag(b, r["product_ids"], eerder)
    b = terugbetalen(db, b, bedrag) if bedrag > 0 else b
    db.table("retouren").update({"status": "ontvangen", "bedrag": bedrag, "afgehandeld_op": _nu().isoformat()}).eq("id", rid).execute()
    return {"ok": True, "bedrag": bedrag, "bestelling": b}


@router.post("/beheer/retour/{rid}/afwijzen")
async def beheer_retour_afwijzen(rid: str, x_beheer_sleutel: str | None = Header(None)):
    _check(x_beheer_sleutel)
    get_db().table("retouren").update({"status": "afgewezen", "afgehandeld_op": _nu().isoformat()}).eq("id", rid).execute()
    return {"ok": True}


# ---------------------------------------------------------------- producten: gender (04-12-2026)
# De site leidt het gender af uit de titel (Men/Women/Boys) of de tags. Wijkt dat af, dan zet Daniel het hier vast
# als tag gender:<keuze>; die tag blijft staan als Omnivaleur het stuk opnieuw publiceert (plaatsen.py).
GENDERS = ("heren", "dames", "kinderen", "unisex")


def afgeleid_gender(titel: str, tags: list) -> str:
    """Zelfde regel als gender() in site/bouw.py, zonder de handmatige tag."""
    m = re.search(r"\b(Men|Mens|Women|Womens|Boys|Girls|Kids)\b", titel or "", re.I)
    if m:
        w = m.group(1).lower()
        return "dames" if w.startswith("women") else "kinderen" if w in ("boys", "girls", "kids") else "heren"
    t = " ".join(str(x) for x in tags or []).lower()
    h, d = bool(re.search(r"\bmen'?s?\b", t)), bool(re.search(r"\bwomen'?s?\b", t))
    return "unisex" if h and d else "dames" if d else "heren"


class GenderIn(BaseModel):
    gender: str = Field(..., description="heren, dames, kinderen, unisex of auto (= weer afleiden uit de titel)")


@router.get("/beheer/producten")
async def beheer_producten(x_beheer_sleutel: str | None = Header(None)):
    _check(x_beheer_sleutel)
    rijen = (get_db().table("producten").select("id,handle,titel,merk,tags,fotos,status")
             .eq("status", "beschikbaar").order("gemaakt_op", desc=True).limit(1000).execute().data or [])
    uit = []
    for r in rijen:
        vast = next((str(t)[7:] for t in r.get("tags") or [] if str(t).startswith("gender:")), "")
        foto = (r.get("fotos") or [{}])[0].get("src", "")
        uit.append({"id": r["id"], "handle": r["handle"], "titel": r["titel"], "merk": r.get("merk") or "", "foto": foto,
                    "gender": vast or afgeleid_gender(r["titel"], r.get("tags")), "handmatig": bool(vast)})
    return {"producten": uit}


@router.post("/beheer/product/{pid}/gender")
async def beheer_product_gender(pid: str, body: GenderIn, x_beheer_sleutel: str | None = Header(None)):
    _check(x_beheer_sleutel)
    keuze = body.gender.strip().lower()
    if keuze not in GENDERS + ("auto",):
        raise HTTPException(422, "Kies heren, dames, kinderen, unisex of auto")
    db = get_db()
    rij = db.table("producten").select("id,titel,tags").eq("id", pid).limit(1).execute().data
    if not rij:
        raise HTTPException(404, "Product niet gevonden")
    tags = [t for t in (rij[0].get("tags") or []) if not str(t).startswith("gender:")]
    if keuze != "auto":
        tags.append(f"gender:{keuze}")
    db.table("producten").update({"tags": tags, "bijgewerkt_op": _nu().isoformat()}).eq("id", pid).execute()
    from . import koppeling
    koppeling.bouw_site_opnieuw()
    return {"ok": True, "gender": keuze if keuze != "auto" else afgeleid_gender(rij[0]["titel"], tags), "handmatig": keuze != "auto"}
