"""Het weekdashboard: alle sturingscijfers per week, uit de ruwe bronnen.

WAAROM DIT BESTAAT (Daniel, 15-12-2026)
Eén scherm waar je kunt zien hoe het gaat, waar klanten vandaan komen en welke
functies ze gebruiken, per week en met terugwerkende kracht. `week_metingen`
heeft alleen aanmeldingen en mailcijfers, dus dit rekent zelf per week uit
Stripe, Supabase, Search Console/GA4 en de koude-mailopslag.

REGELS
- Weken lopen maandag t/m zondag, in UTC (zoals week_meting).
- Elke bron faalt zacht en apart: een bron die eruit ligt geeft `None` met een
  reden in `bronnen`, nooit een nul. Een nul is een bewering.
- Wat een schatting is (MRR van oude weken, automatisch delisten uit het
  verleden) zegt dat in `schatting` / `notities`, zodat het scherm het kan tonen.
- De berekeningen zelf (weekgrenzen, MRR-reconstructie, churn) zijn pure
  functies zonder netwerk; tests/test_week_dashboard.py test ze met nagemaakte
  Stripe-data.
"""
from __future__ import annotations

import logging
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone

logger = logging.getLogger(__name__)

WEKEN_STANDAARD = 12
CREATE_ACTIES = ("create",)
REFRESH_ACTIES = ("extend", "content_refresh")


# ---------------------------------------------------------------------------
# Weekgrenzen
# ---------------------------------------------------------------------------
def maandag_van(d: date) -> date:
    return d - timedelta(days=d.weekday())


def weekreeks(aantal: int, vandaag: date | None = None) -> list[date]:
    """De laatste `aantal` volle weken (oudste eerst) plus de lopende week als
    laatste. Elke waarde is de maandag."""
    vandaag = vandaag or datetime.now(timezone.utc).date()
    lopend = maandag_van(vandaag)
    return [lopend - timedelta(days=7 * i) for i in range(aantal, -1, -1)]


def grens_ts(maandag: date) -> float:
    """Begin van de week als UNIX-tijd (UTC, maandag 00:00)."""
    return datetime(maandag.year, maandag.month, maandag.day, tzinfo=timezone.utc).timestamp()


def week_van(ts: float | None, maandagen: list[date]) -> int | None:
    """Index in `maandagen` van de week waar `ts` in valt, of None erbuiten.
    De week loopt van maandag 00:00 (inclusief) tot de volgende maandag (exclusief),
    dus zondag 23:59:59 hoort nog bij de week en maandag 00:00:00 al bij de volgende."""
    if ts is None:
        return None
    for i, m in enumerate(maandagen):
        begin = grens_ts(m)
        if begin <= ts < begin + 7 * 86400:
            return i
    return None


def ts_van(waarde) -> float | None:
    """ISO-tekst of UNIX-getal naar UNIX-tijd."""
    if waarde in (None, "", 0):
        return None
    if isinstance(waarde, (int, float)):
        return float(waarde)
    try:
        dt = datetime.fromisoformat(str(waarde).replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.timestamp()


# ---------------------------------------------------------------------------
# Stripe: abonnementen en eerste betalingen
# ---------------------------------------------------------------------------
def maandbedrag_cent(sub: dict) -> float:
    """Maandbedrag in centen zoals beheer._geld(): jaar / 12, maal quantity.
    Gebruikt de HUIDIGE prijs van het abonnement en negeert kortingen."""
    totaal = 0.0
    for regel in (sub.get("items") or {}).get("data") or []:
        prijs = regel.get("price") or {}
        bedrag = (prijs.get("unit_amount") or 0) * (regel.get("quantity") or 1)
        if (prijs.get("recurring") or {}).get("interval") == "year":
            bedrag = bedrag / 12
        totaal += bedrag
    return totaal


def normaliseer_abonnementen(subs: list[dict]) -> list[dict]:
    uit = []
    for s in subs:
        det = s.get("cancellation_details") or {}
        uit.append({
            "id": s.get("id"),
            "klant": s.get("customer"),
            "status": s.get("status"),
            "start": s.get("start_date") or s.get("created"),
            "ended_at": s.get("ended_at"),
            "canceled_at": s.get("canceled_at"),
            "feedback": det.get("feedback"),
            "maand_cent": maandbedrag_cent(s),
        })
    return uit


def eerste_betaling_per_klant(facturen: list[dict]) -> dict[str, float]:
    """Per Stripe-klant het moment van de eerste betaalde factuur met een bedrag
    boven nul. De `created_at` van onze eigen subscriptions-tabel is het begin
    van de proef, niet de eerste betaling, dus telt die hier niet."""
    eerste: dict[str, float] = {}
    for f in facturen:
        if (f.get("amount_paid") or 0) <= 0 or f.get("status") != "paid":
            continue
        klant = f.get("customer")
        betaald = (f.get("status_transitions") or {}).get("paid_at") or f.get("created")
        if not klant or not betaald:
            continue
        if klant not in eerste or betaald < eerste[klant]:
            eerste[klant] = float(betaald)
    return eerste


def betaald_sinds(sub: dict, eerste: dict[str, float]) -> float | None:
    return eerste.get(sub.get("klant"))


def telt_mee_op(sub: dict, eerste: dict[str, float], moment: float) -> bool:
    """Een abonnement telt als betalend op `moment` als de eerste betaling er al
    was en het niet voor die tijd is geëindigd."""
    sinds = betaald_sinds(sub, eerste)
    if sinds is None or sinds > moment:
        return False
    einde = sub.get("ended_at")
    return not einde or einde > moment


def mrr_per_week(subs: list[dict], eerste: dict[str, float], maandagen: list[date]) -> list[float]:
    """MRR (euro) op het einde van elke week; de lopende week meet tot nu.
    SCHATTING voor oude weken: huidige prijs, kortingen genegeerd."""
    nu = datetime.now(timezone.utc).timestamp()
    uit = []
    for m in maandagen:
        eind = min(grens_ts(m) + 7 * 86400 - 1, nu)
        cent = sum(s["maand_cent"] for s in subs if telt_mee_op(s, eerste, eind))
        uit.append(round(cent / 100, 2))
    return uit


def churn_per_week(subs: list[dict], eerste: dict[str, float], maandagen: list[date]) -> list[dict]:
    """Churn = abonnementen die in de week echt eindigden / betalende abonnementen
    aan het begin van die week. Aangevraagde opzeggingen (canceled_at) staan er
    apart naast: opzeggen gaat in aan het eind van de periode, dus aangevraagd en
    weg liggen weken uit elkaar."""
    uit = []
    for m in maandagen:
        begin = grens_ts(m)
        eind = begin + 7 * 86400
        start = [s for s in subs if telt_mee_op(s, eerste, begin - 1)]
        weg = [s for s in subs if s.get("ended_at") and begin <= s["ended_at"] < eind
               and betaald_sinds(s, eerste) is not None and betaald_sinds(s, eerste) < eind]
        gevraagd = [s for s in subs if s.get("canceled_at") and begin <= s["canceled_at"] < eind
                    and betaald_sinds(s, eerste) is not None and betaald_sinds(s, eerste) < eind]
        uit.append({
            "begin": len(start),
            "weg": len(weg),
            "pct": round(100 * len(weg) / len(start), 1) if start else None,
            "gevraagd": len(gevraagd),
            "redenen": dict(Counter((s.get("feedback") or "onbekend") for s in gevraagd)),
        })
    return uit


def nieuwe_betalers_per_week(eerste: dict[str, float], maandagen: list[date]) -> list[int]:
    uit = [0] * len(maandagen)
    for ts in eerste.values():
        i = week_van(ts, maandagen)
        if i is not None:
            uit[i] += 1
    return uit


# ---------------------------------------------------------------------------
# Functiegebruik uit jobs
# ---------------------------------------------------------------------------
def functiegebruik(jobs: list[dict], maandagen: list[date], alle_creates: list[dict],
                   verkocht: list[dict]) -> dict:
    """Per week welke klanten een functie gebruikten.

    DEFINITIES (staan ook op het scherm)
    - Crosslisten: de klant plaatste in de week een item waarmee dat item op 2 of
      meer verschillende platforms is geplaatst (cumulatief, dus ook als de eerste
      plaatsing eerder was). Een herplaatsing op hetzelfde platform telt niet.
    - Advertenties verversen: een voltooide extend of content_refresh.
    - Herplaatsen: een voltooide plaatsing die een bestaande vervangt
      (_vervangt_listing_id in de payload). Apart geteld, niet bij verversen.
    - Automatisch delisten: een voltooide delete-job omdat het item elders
      verkocht is. Vanaf nu gemarkeerd (payload.reden = elders_verkocht); voor
      eerdere weken geschat: een delete op platform B binnen 7 dagen nadat een
      andere advertentie van hetzelfde item verkocht is.
    """
    n = len(maandagen)
    actief = [set() for _ in range(n)]
    cross = [set() for _ in range(n)]
    refresh = [set() for _ in range(n)]
    relist = [set() for _ in range(n)]
    auto = [set() for _ in range(n)]
    auto_gemeten = [set() for _ in range(n)]

    # platformen per item, cumulatief, oudste eerst: voor de crosslist-definitie
    platforms: dict[str, set] = defaultdict(set)
    for c in sorted(alle_creates, key=lambda r: ts_van(r.get("done_at")) or 0):
        platforms[c["item_id"]].add(c.get("platform"))
        i = week_van(ts_van(c.get("done_at")), maandagen)
        if i is not None and len(platforms[c["item_id"]]) >= 2:
            cross[i].add(c["user_id"])

    verkocht_op: dict[str, list[tuple[float, str]]] = defaultdict(list)
    for v in verkocht:
        ts = ts_van(v.get("sold_at"))
        if ts and v.get("item_id"):
            verkocht_op[v["item_id"]].append((ts, v.get("platform")))

    getagd_sinds = None
    for j in jobs:
        ts = ts_van(j.get("done_at"))
        i = week_van(ts, maandagen)
        if i is None or not j.get("user_id"):
            continue
        klant, actie = j["user_id"], j.get("action")
        actief[i].add(klant)
        if actie in REFRESH_ACTIES:
            refresh[i].add(klant)
        elif actie == "create" and j.get("vervangt"):
            relist[i].add(klant)
        elif actie == "delete":
            if j.get("reden") == "elders_verkocht":
                auto[i].add(klant)
                auto_gemeten[i].add(klant)
                getagd_sinds = min(getagd_sinds or ts, ts)
            else:
                for sold_ts, sold_platform in verkocht_op.get(j.get("item_id"), []):
                    if sold_platform != j.get("platform") and 0 <= ts - sold_ts <= 7 * 86400:
                        auto[i].add(klant)
                        break

    weken = []
    for i in range(n):
        gebruikt = cross[i] | refresh[i] | auto[i]
        a = len(actief[i])
        def pct(x):
            return round(100 * len(x) / a, 1) if a else None
        weken.append({
            "actief": a,
            "crosslisten": len(cross[i] & actief[i]), "crosslisten_pct": pct(cross[i] & actief[i]),
            "refreshen": len(refresh[i]), "refreshen_pct": pct(refresh[i]),
            "relisten": len(relist[i]), "relisten_pct": pct(relist[i]),
            "auto_delisten": len(auto[i]), "auto_delisten_pct": pct(auto[i]),
            "auto_delisten_gemeten": len(auto_gemeten[i]),
            "geen_van_drie": a - len(gebruikt & actief[i]),
            "_actief_ids": actief[i], "_gebruikt_ids": gebruikt,
        })
    return {"weken": weken,
            "per_klant": {"crosslisten": set().union(*cross), "refreshen": set().union(*refresh),
                          "relisten": set().union(*relist), "auto_delisten": set().union(*auto),
                          "actief": set().union(*actief)},
            "auto_delisten_gemeten_sinds": datetime.fromtimestamp(getagd_sinds, timezone.utc).date().isoformat()
            if getagd_sinds else None}


# ---------------------------------------------------------------------------
# Verschillen en de zin bovenaan
# ---------------------------------------------------------------------------
def verschil(nu, eerder) -> dict:
    """Verschil met de week ervoor; None als een van beide onbekend is."""
    if nu is None or eerder is None:
        return {"abs": None, "pct": None}
    d = nu - eerder
    return {"abs": round(d, 2), "pct": round(100 * d / eerder) if eerder else None}


def opvallend(kaarten: list[dict]) -> list[str]:
    """Hoogstens drie korte zinnen over wat deze week afweek. Alleen echte
    bewegingen: een kleine absolute verandering (±1) op een klein getal is ruis."""
    kandidaten = []
    for k in kaarten:
        nu, eerder = k.get("waarde"), k.get("vorige")
        if nu is None or eerder is None or nu == eerder:
            continue
        d = nu - eerder
        if abs(d) < k.get("drempel", 2):
            continue
        goed = k.get("goed")
        if goed is None:
            continue
        beter = (d > 0) == (goed == "op")
        pct = f" ({'+' if d > 0 else ''}{round(100 * d / eerder)}%)" if eerder else ""
        kandidaten.append((abs(d) / (abs(eerder) or 1), f"{k['label']}: {k['tekst']}{pct}, {'beter' if beter else 'slechter'} dan de week ervoor"))
    kandidaten.sort(reverse=True)
    return [t for _, t in kandidaten[:3]]


# ===========================================================================
# Gegevens ophalen (elke bron apart, faalt zacht)
# ===========================================================================
def _stripe_paginas(pad: str, params: dict, max_paginas: int = 40) -> list[dict]:
    import httpx
    from backend.config import settings
    uit, na = [], None
    for _ in range(max_paginas):
        p = {**params, "limit": 100}
        if na:
            p["starting_after"] = na
        r = httpx.get(f"https://api.stripe.com/v1/{pad}", params=p,
                      auth=(settings.stripe_secret_key, ""), timeout=25.0)
        r.raise_for_status()
        blok = r.json()
        rijen = blok.get("data") or []
        uit.extend(rijen)
        if not blok.get("has_more") or not rijen:
            break
        na = rijen[-1]["id"]
    return uit


def _db():
    from backend.database import get_admin_db
    return get_admin_db()


def _met_herhaling(fn, pogingen: int = 4):
    """Een pagina die tegen de statement timeout loopt (de database is dan even
    druk met andere pagina's van ditzelfde scherm) opnieuw proberen, met wachttijd."""
    import time
    for p in range(pogingen):
        try:
            return fn()
        except Exception:  # noqa: BLE001
            if p == pogingen - 1:
                raise
            time.sleep(1.5 * (p + 1))


def _pagineer(bouw_query, pagina: int = 1000, max_paginas: int = 400) -> list[dict]:
    """PostgREST geeft hooguit 1000 rijen per verzoek. `bouw_query()` levert een
    verse query (met een stabiele sortering) per pagina."""
    uit = []
    for p in range(max_paginas):
        rijen = _met_herhaling(lambda: bouw_query().range(p * pagina, p * pagina + pagina - 1).execute().data) or []
        uit.extend(rijen)
        if len(rijen) < pagina:
            break
    return uit


def _op_tijd(bouw_query, kolom: str, pagina: int = 1000, max_paginas: int = 400) -> list[dict]:
    """Pagineren op een tijdkolom in plaats van met range(): een diepe offset op
    de jobs-tabel (190.000 rijen) liep vast op de statement timeout. Elke pagina
    begint bij het laatste tijdstip van de vorige; rijen die al binnen waren
    (zelfde tijdstip, via id) worden overgeslagen. Vereist `id` in de select."""
    uit, gezien, laatste = [], set(), None
    for _ in range(max_paginas):
        q = bouw_query().order(kolom).order("id").limit(pagina)
        if laatste:
            q = q.gte(kolom, laatste)
        rijen = _met_herhaling(lambda: q.execute().data) or []
        nieuw = [r for r in rijen if r["id"] not in gezien]
        uit.extend(nieuw)
        if len(rijen) < pagina or not rijen:
            break
        if rijen[-1][kolom] != laatste:
            gezien = set()
        laatste = rijen[-1][kolom]
        gezien.update(r["id"] for r in rijen if r[kolom] == laatste)
    return uit


def _gebruikers() -> list[dict]:
    uit, pagina = [], 1
    while pagina <= 50:
        res = _db().auth.admin.list_users(page=pagina, per_page=1000)
        lijst = res if isinstance(res, list) else getattr(res, "users", []) or []
        for u in lijst:
            meta = getattr(u, "user_metadata", None) or {}
            uit.append({"id": u.id, "email": u.email, "aangemeld": ts_van(str(u.created_at)),
                        "bevestigd": bool(getattr(u, "email_confirmed_at", None)),
                        "bron": meta.get("signup_bron")})
        if len(lijst) < 1000:
            break
        pagina += 1
    return uit


def _leadgen(naam: str):
    rijen = _db().table("leadgen_opslag").select("inhoud").eq("naam", naam).execute().data or []
    return rijen[0].get("inhoud") if rijen else None


def _tel_per_week(tijden: list, maandagen: list[date]) -> list[int]:
    uit = [0] * len(maandagen)
    for t in tijden:
        i = week_van(ts_van(t), maandagen)
        if i is not None:
            uit[i] += 1
    return uit


def leads_en_mail(maandagen: list[date]) -> dict:
    """Leads (eerste mail per adres, en toegevoegd aan de pool) en de koude-mailtrechter."""
    state = _leadgen("mail_state") or {}
    eerste, verstuurd, per_beurt = [], [], defaultdict(list)
    for v in state.values():
        mails = [m for m in (v.get("verstuurd") or []) if isinstance(m, dict) and m.get("op")]
        if mails:
            eerste.append(min(m["op"] for m in mails))
        for m in mails:
            verstuurd.append(m["op"])
            per_beurt[m.get("beurt")].append(m["op"])
    reacties = _leadgen("mail_reacties") or []
    extra = _leadgen("extra_leads") or []
    return {
        "leads_benaderd": _tel_per_week(eerste, maandagen),
        "leads_toegevoegd": _tel_per_week([x.get("toegevoegd") for x in extra], maandagen),
        "mails_verstuurd": _tel_per_week(verstuurd, maandagen),
        "mail1": _tel_per_week(per_beurt.get("mail1", []), maandagen),
        "antwoorden": _tel_per_week([r.get("op") for r in reacties if isinstance(r, dict)], maandagen),
        "warm": _tel_per_week([r.get("op") for r in reacties
                               if isinstance(r, dict) and r.get("soort") == "warm"], maandagen),
        "leads_totaal": len(eerste),
    }


def support(maandagen: list[date]) -> dict:
    """Supportproblemen = door de klantfouten-routines vastgelegde oordelen
    (leadgen_opslag/klantfouten_oordelen), elk met een datum. Loopt pas sinds
    15-11-2026: weken daarvoor zijn onbekend, niet nul."""
    oordelen = _leadgen("klantfouten_oordelen") or {}
    tijden = [(ts_van(v.get("wanneer")), v.get("oordeel")) for v in oordelen.values()]
    eerste = min((t for t, _ in tijden if t), default=None)
    per_week = [0] * len(maandagen)
    gerepareerd = [0] * len(maandagen)
    for t, o in tijden:
        i = week_van(t, maandagen)
        if i is not None:
            per_week[i] += 1
            if o == "gerepareerd":
                gerepareerd[i] += 1
    reeks = [None if (eerste is None or grens_ts(m) + 7 * 86400 <= eerste) else per_week[i]
             for i, m in enumerate(maandagen)]
    return {"per_week": reeks, "gerepareerd": gerepareerd,
            "sinds": datetime.fromtimestamp(eerste, timezone.utc).date().isoformat() if eerste else None}


KANAAL_NAMEN = {
    "instagram": "Instagram", "tiktok": "TikTok", "youtube": "YouTube", "pinterest": "Pinterest",
    "threads": "Threads", "facebook": "Facebook", "bluesky": "Bluesky", "x": "X / Twitter",
    "reddit": "Reddit", "indiehackers": "Indie Hackers", "email": "Koude mail / e-mail",
    "google": "Google (zoeken)", "ai": "AI-assistent", "vriend": "Vriend / klantcode",
    "community": "Community", "blog": "Blog", "trustpilot": "Trustpilot", "anders": "Anders",
}


def kanalen(gebruikers: list[dict], eerste_betaald: dict[str, float] | None,
            klant_van_user: dict[str, str], verwijzingen: dict[str, dict],
            codes: dict[str, dict], maandagen: list[date]) -> dict:
    """Waar komen aanmeldingen vandaan en welke worden klant.

    Volgorde van herkomst: een creatorcode gaat voor (die is gemeten bij de
    registratie), dan het zelf opgegeven antwoord op "Waar hoorde je van ons?"
    (optioneel, dus incompleet), anders "geen opgave". Er wordt niets verdeeld of
    geraden: het aantal zonder opgave staat er gewoon bij."""
    rijen: dict[str, dict] = {}
    creators: dict[str, dict] = {}
    zonder = 0
    for u in gebruikers:
        i = week_van(u["aangemeld"], maandagen)
        if i is None:
            continue
        code = (verwijzingen.get(u["id"]) or {}).get("code")
        info = codes.get(code) if code else None
        if code and info and info.get("kind") == "creator":
            naam = "Creator-codes"
            c = creators.setdefault(code, {"code": code, "naam": info.get("creator_name") or code,
                                           "platform": info.get("platform"), "aanmeldingen": 0, "betalend": 0})
            c["aanmeldingen"] += 1
        elif code:
            naam = "Vriend / klantcode"
        elif u.get("bron") in KANAAL_NAMEN:
            naam = KANAAL_NAMEN[u["bron"]]
        else:
            naam = "Geen opgave"
            zonder += 1
        r = rijen.setdefault(naam, {"kanaal": naam, "aanmeldingen": 0, "betalend": 0,
                                    "laatste4": 0, "per_week": [0] * len(maandagen)})
        r["aanmeldingen"] += 1
        r["per_week"][i] += 1
        if i >= len(maandagen) - 5:
            r["laatste4"] += 1
        betaald = None
        if eerste_betaald is not None:
            klant = klant_van_user.get(u["id"])
            betaald = eerste_betaald.get(klant) if klant else None
            if betaald is None and (verwijzingen.get(u["id"]) or {}).get("first_paid_at"):
                betaald = 1.0
        if betaald is not None and r["betalend"] is not None:
            r["betalend"] += 1
            if code and info and info.get("kind") == "creator":
                creators[code]["betalend"] += 1
    totaal = sum(r["aanmeldingen"] for r in rijen.values())
    for r in rijen.values():
        if eerste_betaald is None:
            r["betalend"] = None
        r["conversie_pct"] = (round(100 * r["betalend"] / r["aanmeldingen"], 1)
                              if r["betalend"] is not None and r["aanmeldingen"] else None)
        r["weinig_data"] = r["aanmeldingen"] < 10
    lijst = sorted(rijen.values(), key=lambda r: -r["aanmeldingen"])
    for c in creators.values():
        if eerste_betaald is None:
            c["betalend"] = None
        c["conversie_pct"] = (round(100 * c["betalend"] / c["aanmeldingen"], 1)
                              if c["betalend"] is not None and c["aanmeldingen"] else None)
    return {
        "rijen": lijst, "totaal": totaal, "zonder_opgave": zonder,
        "zonder_opgave_pct": round(100 * zonder / totaal) if totaal else None,
        "betaling_bekend": eerste_betaald is not None,
        "creators": sorted(creators.values(), key=lambda c: -c["aanmeldingen"])[:10],
    }


def _ga4(eerste: date, laatste: date) -> tuple[dict | None, str | None]:
    """Verkeer per kanaal en beste instappagina's over het hele venster."""
    from backend.services import ga4
    start, einde = eerste.isoformat(), laatste.isoformat()
    probe = ga4.probe(start, einde)
    if not probe.get("ok"):
        return None, probe.get("reden") or "Analytics niet bereikbaar"
    kan = ga4.channels(start, einde)
    bronnen = ga4.traffic_sources(start, einde)
    social: dict[str, int] = defaultdict(int)
    for r in bronnen:
        p = ga4.platform_of(r.get("sessionSource") or "")
        if p:
            social[p] += int(r.get("sessions") or 0)
    paginas = ga4.top_landing_pages(start, einde, limit=10)
    return {
        "kanalen": [{"kanaal": r.get("sessionDefaultChannelGroup"), "sessies": r.get("sessions", 0),
                     "nieuw": r.get("newUsers", 0), "conversies": r.get("conversions", 0)} for r in kan],
        "social": sorted(({"platform": k, "sessies": v} for k, v in social.items()), key=lambda x: -x["sessies"]),
        "paginas": [{"pagina": r.get("landingPagePlusQueryString"), "sessies": r.get("sessions", 0),
                     "conversies": r.get("conversions", 0),
                     "betrokken_pct": round(100 * float(r.get("engagementRate") or 0))} for r in paginas],
        "venster": [start, einde],
    }, None


# ===========================================================================
# Klantprofielen en het ideale klantprofiel
# ===========================================================================
LAND_VAN_PLATFORM = {"marktplaats": "Nederland", "2dehands": "België", "2ememain": "België"}
LANDNAMEN = {"NL": "Nederland", "BE": "België", "DE": "Duitsland", "FR": "Frankrijk", "GB": "Verenigd Koninkrijk"}


def voorraad_klasse(n: int) -> str:
    return "0-24" if n < 25 else "25-99" if n < 100 else "100-499" if n < 500 else "500+"


def klantprofielen(*, abo_rijen: list[dict], gebruikers: list[dict], items: list[dict], listings: list[dict],
                   functies: dict | None, eerste: dict[str, float] | None, subs: list[dict] | None,
                   land_stripe: dict[str, str], land_instelling: dict[str, str],
                   koude_mail: set[str], verwijzingen: dict[str, dict], codes: dict[str, dict],
                   categorie_groep) -> dict:
    """Per klant (iedereen met een abonnementsrij) wat hij verkoopt, waar, hoeveel,
    op welke kanalen, hoe hij ons vond en wat hij gebruikt; daarna per segment hoeveel
    daarvan betalen. Het antwoord op 'waarom betaalt hij' is AFGELEID uit gebruik
    (of de opzegreden uit Stripe) en wordt zo gelabeld: gevraagd hebben we het niet."""
    nu = datetime.now(timezone.utc).timestamp()
    mail = {u["id"]: u for u in gebruikers}
    groepen: dict[str, Counter] = defaultdict(Counter)
    aantal_items: Counter = Counter()
    eigenaar: dict[str, str] = {}
    for it in items:
        eigenaar[it["id"]] = it["user_id"]
        aantal_items[it["user_id"]] += 1
        groepen[it["user_id"]][categorie_groep(it.get("category"))] += 1
    live: Counter = Counter()
    verkocht: Counter = Counter()
    kanalen: dict[str, Counter] = defaultdict(Counter)
    for l in listings:
        uid = eigenaar.get(l.get("item_id"))
        if not uid:
            continue
        if l.get("status") == "active":
            live[uid] += 1
            kanalen[uid][l.get("platform")] += 1
        elif l.get("platform"):
            kanalen[uid].setdefault(l["platform"], 0)
        if l.get("sold_at"):
            verkocht[uid] += 1
    pk = (functies or {}).get("per_klant") or {}
    eindelijk_betalend: set[str] = set()
    klant_van_sub = {}
    rijen = []
    for a in abo_rijen:
        uid = a["user_id"]
        u = mail.get(uid) or {}
        klant = a.get("stripe_customer_id")
        betaalt_nu = ever = None
        if subs is not None and eerste is not None:
            ever = klant in eerste
            betaalt_nu = any(telt_mee_op(sb, eerste, nu) for sb in subs if sb["klant"] == klant) if ever else False
        else:
            betaaltabel = a.get("status") in ("active", "past_due") and bool(a.get("stripe_subscription_id"))
            betaalt_nu, ever = betaaltabel, betaaltabel
        groep = "Betalend" if betaalt_nu else ("Eerder betaald, weg" if ever else
                "In proef" if a.get("status") == "trialing" else "Nooit betaald")
        n_items = aantal_items.get(uid, 0)
        top = [g for g, _ in groepen[uid].most_common(2)] if groepen.get(uid) else []
        platforms = sorted(p for p in kanalen.get(uid, {}) if p)
        # land: Stripe-adres > door klant ingevuld > afgeleid uit de kanalen
        if land_stripe.get(uid):
            land, land_bron = land_stripe[uid], "Stripe-adres"
        elif land_instelling.get(uid):
            land, land_bron = land_instelling[uid], "ingevuld in Voorkeuren"
        else:
            afgeleid = sorted({LAND_VAN_PLATFORM[p] for p in platforms if p in LAND_VAN_PLATFORM})
            land, land_bron = (" + ".join(afgeleid), "afgeleid uit kanalen") if afgeleid else ("onbekend", "")
        # ontdekt
        code = (verwijzingen.get(uid) or {}).get("code")
        mailadres = (u.get("email") or "").lower()
        if code:
            info = codes.get(code) or {}
            ontdekt, ontdekt_bron = ("Creator: " + (info.get("creator_name") or code)
                                     if info.get("kind") == "creator" else "Vriend / klantcode"), "code bij aanmelden"
        elif u.get("bron"):
            ontdekt, ontdekt_bron = KANAAL_NAMEN.get(u["bron"], u["bron"]), "zelf opgegeven"
        elif mailadres and mailadres in koude_mail:
            ontdekt, ontdekt_bron = "Koude mail", "adres stond in de mailcampagne"
        else:
            ontdekt, ontdekt_bron = "Onbekend", ""
        gebruikt = [naam for sleutel, naam in (("crosslisten", "Crosslisten"), ("auto_delisten", "Auto-delisten"),
                                                ("refreshen", "Verversen"), ("relisten", "Herplaatsen"))
                    if uid in pk.get(sleutel, set())]
        if len(platforms) >= 2 and "Crosslisten" not in gebruikt and uid in pk.get("actief", set()):
            pass
        waarom = None
        if groep == "Eerder betaald, weg" and subs is not None:
            fb = [sb.get("feedback") for sb in subs if sb["klant"] == klant and sb.get("feedback")]
            waarom = ("Opzegreden: " + fb[-1]) if fb else "Opzegreden onbekend"
        elif groep in ("Betalend", "In proef"):
            r = []
            if "Auto-delisten" in gebruikt:
                r.append("dubbel verkopen voorkomen")
            if "Crosslisten" in gebruikt or len(platforms) >= 2:
                r.append("op meerdere kanalen tegelijk")
            if "Verversen" in gebruikt or "Herplaatsen" in gebruikt:
                r.append("advertenties vers houden")
            if n_items >= 100:
                r.append("grote voorraad, handwerk besparen")
            waarom = ("Afgeleid: " + ", ".join(r[:3])) if r else "Nog niet af te leiden uit gebruik"
        rijen.append({
            "email": u.get("email") or "(adres onbekend)", "groep": groep, "plan": a.get("plan"),
            "weken_klant": round((nu - (u.get("aangemeld") or nu)) / 604800, 1) if u.get("aangemeld") else None,
            "producten": ", ".join(top) or "nog niets ingelezen", "items": n_items,
            "live": live.get(uid, 0), "verkocht": verkocht.get(uid, 0),
            "kanalen": platforms, "land": land, "land_bron": land_bron,
            "ontdekt": ontdekt, "ontdekt_bron": ontdekt_bron,
            "gebruikt": gebruikt, "actief": uid in pk.get("actief", set()), "waarom": waarom,
            "_top": top[0] if top else "Onbekend", "_uid": uid,
        })
    rijen.sort(key=lambda r: ({"Betalend": 0, "In proef": 1, "Eerder betaald, weg": 2}.get(r["groep"], 3), -r["items"]))

    # ICP: per segment hoeveel van de klanten betalen (nu)
    def segment(sleutel_fn):
        tel: dict[str, list[int]] = defaultdict(lambda: [0, 0])
        for r in rijen:
            for k in sleutel_fn(r):
                tel[k][0] += 1
                tel[k][1] += r["groep"] == "Betalend"
        return sorted(({"segment": k, "klanten": a, "betalend": b, "pct": round(100 * b / a) if a else None,
                        "weinig_data": a < 5} for k, (a, b) in tel.items()), key=lambda x: -x["klanten"])
    dimensies = {
        "Wat ze verkopen": segment(lambda r: [r["_top"]]),
        "Voorraad (artikelen)": segment(lambda r: [voorraad_klasse(r["items"])]),
        "Aantal kanalen": segment(lambda r: [f"{min(len(r['kanalen']), 3)}{'+' if len(r['kanalen']) >= 3 else ''} kanaal/kanalen"]),
        "Land": segment(lambda r: [r["land"]]),
        "Hoe ze ons vonden": segment(lambda r: [r["ontdekt"].split(":")[0]]),
        "Wat ze gebruiken": segment(lambda r: r["gebruikt"] or ["Niets van de vier"]),
    }
    bullets = []
    for naam, lijst in dimensies.items():
        sterk = [x for x in lijst if not x["weinig_data"] and x["segment"] not in ("onbekend", "Onbekend")]
        if sterk:
            b = max(sterk, key=lambda x: (x["pct"], x["klanten"]))
            bullets.append(f"{naam}: '{b['segment']}' betaalt het vaakst ({b['betalend']} van {b['klanten']}, {b['pct']}%)")
    for r in rijen:
        r.pop("_top"); r.pop("_uid")
    return {"klanten": rijen, "icp": {"dimensies": dimensies, "samenvatting": bullets},
            "groepen": dict(Counter(r["groep"] for r in rijen))}


# ===========================================================================
# Alles samenvoegen
# ===========================================================================
def _label(m: date) -> str:
    return m.strftime("%d-%m")


def _kaart(key, label, reeks, *, goed, eenheid="", drempel=2, schatting=False, reden=None, decimalen=0):
    """Eén KPI-kaart: de laatste VOLLE week (voorlaatste in de reeks) naast de week ervoor."""
    nu = reeks[-2] if len(reeks) >= 2 else None
    vorige = reeks[-3] if len(reeks) >= 3 else None

    def fmt(x):
        if x is None:
            return "onbekend"
        t = f"{x:,.{decimalen}f}".replace(",", "X").replace(".", ",").replace("X", ".")
        return {"€": f"€ {t}", "%": f"{t}%"}.get(eenheid, t)
    return {"key": key, "label": label, "waarde": nu, "vorige": vorige, "tekst": fmt(nu),
            "verschil": verschil(nu, vorige), "reeks": reeks[:-1], "lopend": reeks[-1],
            "goed": goed, "eenheid": eenheid, "drempel": drempel, "schatting": schatting,
            "reden": reden if nu is None else None}


def bouw_week(weken: int = WEKEN_STANDAARD) -> dict:
    """Het complete antwoord voor het scherm. Duur: tientallen seconden, dus
    altijd achter een cache (zie beheer.py)."""
    weken = max(4, min(weken, 26))
    maandagen = weekreeks(weken)
    n = len(maandagen)
    nu_ts = datetime.now(timezone.utc).timestamp()
    bronnen: dict[str, dict] = {}

    from concurrent.futures import ThreadPoolExecutor
    pool = ThreadPoolExecutor(max_workers=4)

    def start(naam, fn):
        """Start een bron meteen op een eigen draad; `.result()` wacht erop."""
        return pool.submit(bron, naam, fn)

    def bron(naam, fn):
        try:
            res = fn()
            bronnen[naam] = {"ok": True}
            return res
        except Exception as e:  # noqa: BLE001
            logger.warning("Weekdashboard: bron %s mislukt: %s", naam, e)
            bronnen[naam] = {"ok": False, "reden": f"{type(e).__name__}: {str(e)[:120]}"}
            return None

    # Alle trage bronnen starten we tegelijk; ze zijn onafhankelijk van elkaar.
    from backend.config import settings
    f_gebruikers = start("Aanmeldingen (Supabase)", _gebruikers)
    f_abos = start("Abonnementen (Stripe)", lambda: _stripe_paginas("subscriptions", {"status": "all"})) \
        if settings.stripe_secret_key else None
    f_fact = start("Betalingen (Stripe)", lambda: _stripe_paginas("invoices", {"status": "paid"})) \
        if settings.stripe_secret_key else None
    sinds_iso = datetime.fromtimestamp(grens_ts(maandagen[0]), timezone.utc).isoformat()
    kolommen = ("id,user_id,item_id,platform,action,done_at,"
                "vervangt:payload->>_vervangt_listing_id,reden:payload->>reden")
    f_jobs = start("Werk van klanten (jobs)", lambda: _op_tijd(
        lambda: _db().table("jobs").select(kolommen).eq("status", "done")
        .gte("done_at", sinds_iso), "done_at"))
    f_creates = start("Plaatsingen (jobs)", lambda: _op_tijd(
        lambda: _db().table("jobs").select("id,user_id,item_id,platform,done_at")
        .eq("status", "done").eq("action", "create").not_.is_("done_at", "null"), "done_at"))
    f_verkocht = start("Verkopen (listings)", lambda: _op_tijd(
        lambda: _db().table("listings").select("id,item_id,platform,sold_at")
        .gte("sold_at", (datetime.fromtimestamp(grens_ts(maandagen[0]), timezone.utc)
                         - timedelta(days=8)).isoformat()), "sold_at"))
    f_abo_rijen = start("Klantenlijst (Supabase)", lambda: _pagineer(
        lambda: _db().table("subscriptions").select("user_id,status,plan,stripe_customer_id,stripe_subscription_id").order("user_id")))
    f_items = start("Artikelen (Supabase)", lambda: _op_tijd(
        lambda: _db().table("items").select("id,user_id,category,created_at"), "created_at"))
    f_listings = start("Advertenties (Supabase)", lambda: _op_tijd(
        lambda: _db().table("listings").select("id,item_id,platform,status,sold_at,created_at"), "created_at"))

    def _instel_land():
        from backend.services.instellingen import RIJ
        rijen = _pagineer(lambda: _db().table("platform_credentials")
                          .select("id,user_id,land:extra_data->>locatie_land").eq("platform", RIJ).order("id"))
        return {r["user_id"]: r["land"] for r in rijen if r.get("land")}
    f_land = start("Land uit Voorkeuren", _instel_land)
    f_klanten_stripe = start("Klantadressen (Stripe)", lambda: _stripe_paginas("customers", {})) \
        if settings.stripe_secret_key else None
    def _koude_mail_adressen():
        st = _leadgen("mail_state") or {}
        uit = {k.lower() for k in st}
        uit |= {str(r.get("adres", "")).lower() for r in (_leadgen("mail_reacties") or []) if isinstance(r, dict)}
        return uit
    f_koude = start("Koude-mailadressen", _koude_mail_adressen)
    f_lm = start("Leads en koude mail", lambda: leads_en_mail(maandagen))
    f_sp = start("Supportmeldingen", lambda: support(maandagen))
    f_ga = None
    if settings.ga4_property_id:
        def _ga_bron():
            res, rd = _ga4(maandagen[0], datetime.now(timezone.utc).date())
            if res is None:
                raise RuntimeError(rd)
            return res
        f_ga = start("Verkeer (Google Analytics)", _ga_bron)

    # -- Supabase: aanmeldingen --------------------------------------------
    gebruikers = f_gebruikers.result()
    signups = _tel_per_week([u["aangemeld"] for u in gebruikers], maandagen) if gebruikers else [None] * n
    bevestigd = _tel_per_week([u["aangemeld"] for u in gebruikers if u["bevestigd"]], maandagen) if gebruikers else [None] * n

    # -- Stripe -------------------------------------------------------------
    subs = eerste = None
    if settings.stripe_secret_key:
        ruw, fact = f_abos.result(), f_fact.result()
        if ruw is not None and fact is not None:
            subs = normaliseer_abonnementen(ruw)
            eerste = eerste_betaling_per_klant(fact)
    else:
        bronnen["Abonnementen (Stripe)"] = {"ok": False, "reden": "Geen Stripe-sleutel in deze omgeving"}
    leeg = [None] * n
    nieuwe_betalers = nieuwe_betalers_per_week(eerste, maandagen) if eerste is not None else leeg
    mrr = mrr_per_week(subs, eerste, maandagen) if subs is not None else leeg
    ch = churn_per_week(subs, eerste, maandagen) if subs is not None else None

    # -- Supabase: koppeling gebruiker -> Stripe-klant, verwijzingen --------
    klant_van_user: dict[str, str] = {}
    verwijzingen: dict[str, dict] = {}
    codes: dict[str, dict] = {}

    def _koppelingen():
        for r in _pagineer(lambda: _db().table("subscriptions").select("user_id,stripe_customer_id").order("user_id")):
            if r.get("stripe_customer_id"):
                klant_van_user[r["user_id"]] = r["stripe_customer_id"]
        for r in _pagineer(lambda: _db().table("referrals").select("user_id,code,first_paid_at").order("user_id")):
            verwijzingen[r["user_id"]] = r
        for r in _db().table("referral_codes").select("code,creator_name,platform,kind").execute().data or []:
            codes[r["code"]] = r
    bron("Koppelingen en creatorcodes", _koppelingen)

    # -- Supabase: jobs en listings (zwaarste stuk) -------------------------
    jobs, creates, verkocht = f_jobs.result(), f_creates.result(), f_verkocht.result()
    fg = functiegebruik(jobs, maandagen, creates or [], verkocht or []) if jobs is not None else None
    fweken = fg["weken"] if fg else None
    actief = [w["actief"] for w in fweken] if fweken else leeg

    # actief, gesplitst in betalend en proef
    actief_betalend = leeg
    if fweken and eerste is not None:
        actief_betalend = []
        for i, w in enumerate(fweken):
            eind = min(grens_ts(maandagen[i]) + 7 * 86400 - 1, nu_ts)
            actief_betalend.append(sum(
                1 for uid in w["_actief_ids"]
                if klant_van_user.get(uid) in (eerste or {}) and eerste[klant_van_user[uid]] <= eind))

    # -- leads, mail, support ----------------------------------------------
    lm, sp = f_lm.result(), f_sp.result()

    # -- kanalen -------------------------------------------------------------
    kn = None
    if gebruikers:
        kn = kanalen(gebruikers, eerste, klant_van_user, verwijzingen, codes, maandagen)
    ga = None
    if f_ga is not None:
        ga = f_ga.result()
    else:
        bronnen["Verkeer (Google Analytics)"] = {"ok": False, "reden": "Analytics niet gekoppeld in deze omgeving"}

    def reden(b):
        return (bronnen.get(b) or {}).get("reden")

    zonder_stripe = reden("Abonnementen (Stripe)") or reden("Betalingen (Stripe)")
    churn_reeks = [c["pct"] for c in ch] if ch else leeg
    kaarten = [
        _kaart("signups", "Aanmeldingen", signups, goed="op", reden=reden("Aanmeldingen (Supabase)")),
        _kaart("nieuwe_betalers", "Nieuwe betalers", nieuwe_betalers, goed="op", drempel=1, reden=zonder_stripe),
        _kaart("mrr", "MRR (einde week)", mrr, goed="op", eenheid="€", drempel=20, schatting=True, reden=zonder_stripe),
        _kaart("churn", "Churn", churn_reeks, goed="neer", eenheid="%", drempel=1, decimalen=1, reden=zonder_stripe),
        _kaart("actief", "Actieve klanten", actief, goed="op", reden=reden("Werk van klanten (jobs)")),
        _kaart("leads", "Nieuwe leads benaderd", lm["leads_benaderd"] if lm else leeg, goed="op",
               drempel=5, reden=reden("Leads en koude mail")),
        _kaart("support", "Supportmeldingen", sp["per_week"] if sp else leeg, goed=None, drempel=2,
               reden=reden("Supportmeldingen")),
        _kaart("opzeggingen", "Opzeggingen gevraagd", [c["gevraagd"] for c in ch] if ch else leeg,
               goed="neer", drempel=1, reden=zonder_stripe),
    ]

    # klantprofielen
    profielen = None
    abo_rijen = f_abo_rijen.result()
    items, advertenties = f_items.result(), f_listings.result()
    if abo_rijen is not None and gebruikers is not None and items is not None and advertenties is not None:
        from backend.api.beheer import _categoriegroep
        land_stripe: dict[str, str] = {}
        stripe_klanten = f_klanten_stripe.result() if f_klanten_stripe else None
        if stripe_klanten:
            per_klant = {c["id"]: (c.get("address") or {}).get("country") for c in stripe_klanten}
            for a in abo_rijen:
                c = per_klant.get(a.get("stripe_customer_id"))
                if c:
                    land_stripe[a["user_id"]] = LANDNAMEN.get(c, c)
        try:
            profielen = klantprofielen(
                abo_rijen=abo_rijen, gebruikers=gebruikers, items=items, listings=advertenties, functies=fg,
                eerste=eerste, subs=subs, land_stripe=land_stripe, land_instelling=f_land.result() or {},
                koude_mail=f_koude.result() or set(), verwijzingen=verwijzingen, codes=codes,
                categorie_groep=_categoriegroep)
        except Exception as e:  # noqa: BLE001
            logger.warning("Klantprofielen mislukt: %s", e)
            bronnen["Klantprofielen"] = {"ok": False, "reden": f"{type(e).__name__}: {str(e)[:120]}"}
    else:
        bronnen["Klantprofielen"] = {"ok": False, "reden": "Een van de bronnen (klanten, artikelen, advertenties) ontbrak"}

    # opzegredenen over het hele venster
    redenen: Counter = Counter()
    if ch:
        for c in ch[:-1]:
            redenen.update(c["redenen"])

    # klanten die niets van de drie gebruiken (laatste volle week), met adres
    risico = []
    if fweken and gebruikers is not None:
        w = fweken[-2]
        mail = {u["id"]: u["email"] for u in gebruikers}
        risico = sorted(mail.get(uid) or uid for uid in (w["_actief_ids"] - w["_gebruikt_ids"]))[:25]
    functies = None
    if fweken:
        functies = {"weken": [{k: v for k, v in w.items() if not k.startswith("_")} for w in fweken],
                    "gemeten_sinds": fg["auto_delisten_gemeten_sinds"], "risico_klanten": risico}

    return {
        "tijd": datetime.now(timezone.utc).isoformat(),
        "weken": [{"maandag": m.isoformat(), "label": _label(m), "lopend": i == n - 1}
                  for i, m in enumerate(maandagen)],
        "kaarten": kaarten,
        "opvallend": opvallend(kaarten),
        "tabel": {
            "signups": signups, "bevestigd": bevestigd, "nieuwe_betalers": nieuwe_betalers,
            "mrr": mrr, "churn_pct": churn_reeks,
            "churn_weg": [c["weg"] for c in ch] if ch else leeg,
            "opzeggingen": [c["gevraagd"] for c in ch] if ch else leeg,
            "actief": actief, "actief_betalend": actief_betalend,
            "leads_benaderd": lm["leads_benaderd"] if lm else leeg,
            "leads_toegevoegd": lm["leads_toegevoegd"] if lm else leeg,
            "mails": lm["mails_verstuurd"] if lm else leeg,
            "antwoorden": lm["antwoorden"] if lm else leeg,
            "warm": lm["warm"] if lm else leeg,
            "support": sp["per_week"] if sp else leeg,
        },
        "opzegredenen": [{"reden": k, "aantal": v} for k, v in redenen.most_common()] if ch else None,
        "functies": functies,
        "kanalen": kn,
        "klantprofielen": profielen,
        "verkeer": ga,
        "support_sinds": sp["sinds"] if sp else None,
        "bronnen": bronnen,
        "notities": [
            "MRR van voorgaande weken is een schatting: de huidige prijs van elk abonnement, kortingen en prijswijzigingen genegeerd.",
            "Een klant telt als betalend vanaf de eerste betaalde factuur met een bedrag boven nul; een proef of 100%-korting telt niet.",
            "Aanmeldingen tellen ook klanten in proef. Betalend staat er apart bij.",
            "Herkomst is wat klanten zelf opgaven of een creatorcode; wie niets invulde staat bij 'Geen opgave'. Er wordt niets verdeeld of geraden.",
            "Supportmeldingen zijn de fouten die de klantfouten-routines vastleggen (sinds 15-11). Sinds 7-12 leggen ze veel meer vast, dus een stijging kan de routine zijn en niet meer problemen bij klanten.",
            "Automatisch delisten is voor eerdere weken geschat (delete kort nadat hetzelfde item elders verkocht werd); vanaf de eerste gemarkeerde delete is het gemeten.",
        ],
    }
