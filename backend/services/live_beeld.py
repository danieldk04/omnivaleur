"""
Het live beeld voor het beheerscherm (tab Live): wie is er, wat gebeurt er nu, hoe ver zijn
nieuwe klanten en welke functies worden gebruikt. Alles rechtstreeks uit banen, hartslag,
accounts en schermgebruik; wat niet te lezen is wordt None, nooit 0.
"""
from __future__ import annotations

import logging
import time
from collections import Counter
from datetime import datetime, timedelta, timezone

from backend.database import execute_with_retry, get_admin_db

logger = logging.getLogger(__name__)

NIEUW_DAGEN = 14
FUNCTIES = [("create", "Plaatsen"), ("delete", "Delisten"), ("extend", "Verlengen"),
            ("content_refresh", "Inhoud verversen"), ("scan", "Importeren")]
_gebruikers_cache: tuple[float, list] = (0.0, [])


def _alles(maak_query, grens: int = 40000) -> list[dict]:
    uit: list[dict] = []
    while len(uit) < grens:
        deel = execute_with_retry(maak_query().range(len(uit), len(uit) + 999)).data or []
        uit += deel
        if len(deel) < 1000:
            break
    return uit


def _gebruikers() -> list[dict]:
    """Accounts veranderen weinig en de lijst is duur: een minuut bewaren."""
    global _gebruikers_cache
    if time.time() - _gebruikers_cache[0] > 60:
        from backend.services.week_dashboard import _gebruikers as vers
        _gebruikers_cache = (time.time(), vers())
    return _gebruikers_cache[1]


# Uit de Drive-sheet "Kosten en doelen" (bunq leidend). Bijwerken als de sheet wijzigt.
KOSTEN_PEILDATUM = "december 2026"
KOSTEN = [("Supabase", 21.50), ("Claude Pro", 18.00), ("Anthropic API", 15.32), ("Railway", 9.55),
          ("Google Gemini", 8.00), ("Google One", 6.99), ("ElevenLabs", 4.40), ("CapCut", 2.60),
          ("Hostinger", 1.59), ("Zoho Mail", 0.90)]


_geplaatst: set = set()
_geplaatst_op = 0.0


def ooit_geplaatst(db, ids) -> set:
    """Wie heeft ooit zelf via Omnivaleur geplaatst? Ingelezen advertenties tellen niet mee.
    Ja blijft ja; wie nog niet, wordt hooguit elke tien minuten opnieuw nagekeken."""
    global _geplaatst_op
    if time.time() - _geplaatst_op > 600:
        for k in set(ids) - _geplaatst:
            if execute_with_retry(db.table("jobs").select("id").eq("user_id", k)
                                  .eq("action", "create").eq("status", "done").limit(1)).data:
                _geplaatst.add(k)
        _geplaatst_op = time.time()
    return _geplaatst


def naam(email: str | None) -> str:
    """Kort en herkenbaar: bij info@ en consorten zegt het domein meer dan het deel ervoor."""
    voor, _, domein = (email or "?").partition("@")
    if voor.lower() in {"info", "contact", "hallo", "hello", "sales", "shop", "mail", "admin", "verkoop", "support"} and domein:
        return domein.rsplit(".", 1)[0]
    return voor


def functie_gebruik(banen: list[dict], nieuw: set, grens_iso: str) -> list[dict]:
    """Per functie: hoeveel klanten in de laatste 7 dagen, hoeveel daarvan nieuw, en de week ervoor."""
    uit = []
    for actie, label in FUNCTIES:
        eigen = [b for b in banen if b.get("action") == actie]
        nu = {b["user_id"] for b in eigen if b.get("done_at", "") >= grens_iso}
        eerder = {b["user_id"] for b in eigen if b.get("done_at", "") < grens_iso}
        uit.append({"actie": actie, "label": label, "klanten": len(nu), "nieuw": len(nu & nieuw),
                    "vorige_week": len(eerder),
                    "klussen": sum(1 for b in eigen if b.get("done_at", "") >= grens_iso)})
    return sorted(uit, key=lambda f: (-f["klanten"], -f["klussen"]))


def bouw() -> dict:
    db = get_admin_db()
    nu = datetime.now(timezone.utc)
    vandaag = nu.replace(hour=0, minute=0, second=0, microsecond=0)
    week_iso = (nu - timedelta(days=7)).isoformat()
    from backend.config import settings
    eigen = {e.strip().lower() for e in (settings.owner_email or "").split(",") if e.strip()}

    gebruikers = {u["id"]: u for u in _gebruikers() if (u.get("email") or "").lower() not in eigen}
    nieuw = {k for k, u in gebruikers.items()
             if (u.get("aangemeld") or 0) >= (nu - timedelta(days=NIEUW_DAGEN)).timestamp()}

    hartslag = {h["user_id"]: h.get("last_seen") for h in
                _alles(lambda: db.table("extension_heartbeat").select("user_id,last_seen"))}
    online_grens = (nu - timedelta(minutes=5)).isoformat()
    online = {k for k, t in hartslag.items() if k in gebruikers and t and t >= online_grens}

    # 14 dagen banen is zwaar voor elke 15 seconden: alleen de week-op-week cijfers, apart en traag.
    banen = _alles(lambda: db.table("jobs").select("id,user_id,item_id,platform,action,done_at")
                   .eq("status", "done").gte("done_at", (nu - timedelta(hours=24)).isoformat())
                   .order("done_at", desc=True))
    banen = [b for b in banen if b.get("user_id") in gebruikers]

    ids = list({b["item_id"] for b in banen[:60] if b.get("item_id")})
    titels = {}
    if ids:
        titels = {i["id"]: i.get("title") for i in
                  execute_with_retry(db.table("items").select("id,title").in_("id", ids)).data or []}

    def regel(b):
        return {"id": b["id"], "klant": b["user_id"], "platform": b.get("platform"),
                "actie": b.get("action"), "t": b.get("done_at"), "titel": titels.get(b.get("item_id"))}

    verkocht = None
    try:
        verkocht = execute_with_retry(db.table("listings").select("id", count="exact")
                                      .gte("sold_at", vandaag.isoformat()).limit(1)).count or 0
    except Exception as e:  # noqa: BLE001
        logger.warning("live: verkocht vandaag: %s", e)

    schermen, scherm_reden = {}, None
    try:
        from backend.api.gebruik import lezen
        schermen = lezen()
    except Exception as e:  # noqa: BLE001
        scherm_reden = str(e)[:120]

    def scherm_nu(klant):
        rij = (schermen.get(nu.date().isoformat()) or {}).get(klant)
        if rij and rij.get("t", "") >= (nu - timedelta(minutes=10)).isoformat():
            return rij.get("nu")
        return None

    per_klant: dict[str, list] = {}
    for b in banen:
        per_klant.setdefault(b["user_id"], []).append(b)
    zichtbaar = set(per_klant) | online | {k for k in gebruikers if scherm_nu(k)}
    klanten = [{"id": k, "naam": naam(gebruikers[k]["email"]), "nieuw": k in nieuw, "online": k in online,
                "klussen": len(per_klant.get(k, [])), "scherm": scherm_nu(k)}
               for k in zichtbaar if k in gebruikers]
    klanten.sort(key=lambda k: (not k["online"], -k["klussen"]))

    scherm_week: dict[str, dict] = {}
    for dag, per in schermen.items():
        if dag < week_iso[:10]:
            continue
        for klant, rij in per.items():
            for s, n in rij["n"].items():
                t = scherm_week.setdefault(s, {"scherm": s, "keer": 0, "klanten": set(), "nieuw": set()})
                t["keer"] += n
                t["klanten"].add(klant)
                if klant in nieuw:
                    t["nieuw"].add(klant)

    geplaatst = ooit_geplaatst(db, gebruikers)
    return {
        "tijd": nu.isoformat(),
        "nu": {"online": len(online), "actief_24u": len(per_klant),
               "klussen_uur": sum(1 for b in banen if b["done_at"] >= (nu - timedelta(hours=1)).isoformat()),
               "klussen_24u": len(banen), "verkocht_vandaag": verkocht,
               "nieuw": len(nieuw)},
        "klanten": klanten,
        "accounts": [{"id": k, "email": u["email"], "naam": naam(u["email"]), "bron": u.get("bron"),
                      "aangemeld": u.get("aangemeld"), "bevestigd": u.get("bevestigd", False),
                      "nieuw": k in nieuw, "online": k in online, "extensie": k in hartslag,
                      "gezien": hartslag.get(k), "klussen": len(per_klant.get(k, [])), "scherm": scherm_nu(k),
                      "geplaatst": k in geplaatst}
                     for k, u in gebruikers.items()],
        "kosten": {"peildatum": KOSTEN_PEILDATUM, "regels": [{"naam": n, "bedrag": b} for n, b in KOSTEN]},
        "platforms": dict(Counter(b.get("platform") for b in banen)),
        "klussen": [regel(b) for b in banen[:400]],
        "nieuwe": _nieuwe_klanten(db, gebruikers, nieuw, hartslag, online, scherm_nu),
        "schermen": sorted(({**t, "klanten": len(t["klanten"]), "nieuw": len(t["nieuw"])}
                            for t in scherm_week.values()), key=lambda t: (-t["klanten"], -t["keer"])),
        "schermen_sinds": min(schermen) if schermen else None,
        "schermen_reden": scherm_reden,
    }


def _nieuwe_klanten(db, gebruikers, nieuw, hartslag, online, scherm_nu) -> list[dict]:
    ids = sorted(nieuw, key=lambda k: -(gebruikers[k].get("aangemeld") or 0))[:20]
    if not ids:
        return []
    betaalt = {a["user_id"] for a in execute_with_retry(
        db.table("subscriptions").select("user_id,status,stripe_subscription_id").in_("user_id", ids)).data or []
        if a.get("status") == "active" and a.get("stripe_subscription_id")}
    uit = []
    for k in ids:
        artikelen = execute_with_retry(db.table("items").select("id", count="exact")
                                       .eq("user_id", k).limit(1)).count or 0
        geplaatst = execute_with_retry(db.table("jobs").select("id", count="exact").eq("user_id", k)
                                       .eq("action", "create").eq("status", "done").limit(1)).count or 0
        laatste = execute_with_retry(db.table("jobs").select("action,platform,status,done_at,created_at")
                                     .eq("user_id", k).order("created_at", desc=True).limit(1)).data or []
        u = gebruikers[k]
        uit.append({"naam": naam(u["email"]), "bron": u.get("bron"),
                    "aangemeld": datetime.fromtimestamp(u["aangemeld"], timezone.utc).isoformat(),
                    "online": k in online, "scherm": scherm_nu(k),
                    "stappen": [True, u.get("bevestigd", False), k in hartslag, artikelen > 0,
                                geplaatst > 0, k in betaalt],
                    "artikelen": artikelen, "geplaatst": geplaatst,
                    "laatste": laatste[0] if laatste else None})
    return uit


def functies_week() -> list[dict]:
    """Week-op-week per functie (zwaarder: 14 dagen banen)."""
    db = get_admin_db()
    nu = datetime.now(timezone.utc)
    nieuw = {u["id"] for u in _gebruikers()
             if (u.get("aangemeld") or 0) >= (nu - timedelta(days=NIEUW_DAGEN)).timestamp()}
    banen = _alles(lambda: db.table("jobs").select("user_id,action,done_at").eq("status", "done")
                   .gte("done_at", (nu - timedelta(days=14)).isoformat()).order("done_at", desc=True),
                   grens=80000)
    return functie_gebruik(banen, nieuw, (nu - timedelta(days=7)).isoformat())
