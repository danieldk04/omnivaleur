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
import re
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from backend.services import geld_historie, herkomst, mail_antwoorden, test_rondes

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
def maandbedrag_cent(sub: dict, coupons: dict[str, dict] | None = None) -> float:
    """Maandbedrag van NU in centen, zonder btw: jaar / 12, maal quantity, min blijvende
    kortingen. Een korting op alleen de eerste maand telt niet mee."""
    totaal = 0.0
    for regel in (sub.get("items") or {}).get("data") or []:
        prijs = regel.get("price") or {}
        bedrag = geld_historie.zonder_btw(prijs) * (regel.get("quantity") or 1)
        if (prijs.get("recurring") or {}).get("interval") == "year":
            bedrag = bedrag / 12
        totaal += bedrag
    return totaal - geld_historie.korting_cent(sub.get("discounts"), coupons or {}, totaal)


def normaliseer_abonnementen(subs: list[dict], facturen: list[dict] | None = None,
                             coupons: dict[str, dict] | None = None) -> list[dict]:
    uit = []
    bedragen = geld_historie.bedragen_per_abo(facturen or [], coupons or {})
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
            "opmerking": det.get("comment"),
            "jaar": any(((r.get("price") or {}).get("recurring") or {}).get("interval") == "year"
                        for r in (s.get("items") or {}).get("data") or []),
            "stopt_op": s.get("cancel_at") if s.get("status") == "active" else None,
            "maand_cent": maandbedrag_cent(s, coupons),
            # De lijstprijs bepaalt het plan: een Ultra met korting naar 29,99 is geen Plus.
            "lijst_cent": sum((r.get("price") or {}).get("unit_amount") or 0
                              for r in (s.get("items") or {}).get("data") or []),
            "bedragen": bedragen.get(s.get("id")) or [],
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
    """MRR (euro, zonder btw) op het einde van elke week; de lopende week meet tot nu. Oude
    weken gebruiken het bedrag van de laatste factuur van toen."""
    nu = datetime.now(timezone.utc).timestamp()
    uit = []
    for m in maandagen:
        eind = min(grens_ts(m) + 7 * 86400 - 1, nu)
        if eind >= nu:
            # Lopende week: dezelfde definitie als de live strook (beheer._geld):
            # alles wat in Stripe nu "active" is. Anders liepen de twee uiteen.
            cent = sum(s["maand_cent"] for s in subs if s.get("status") == "active")
        else:
            cent = sum(geld_historie.bedrag_op(s, eind) for s in subs if telt_mee_op(s, eerste, eind))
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


def _stripe_saldo() -> int:
    """Alles wat nu bij Stripe staat (cent, vrij plus onderweg): de tegenproef op de boekingen."""
    import httpx
    from backend.config import settings
    r = httpx.get("https://api.stripe.com/v1/balance", auth=(settings.stripe_secret_key, ""), timeout=25.0)
    r.raise_for_status()
    return sum(x.get("amount") or 0 for k in ("available", "pending") for x in r.json().get(k) or [])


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
                        "bron": meta.get("signup_bron"), "herkomst": meta.get("herkomst"),
                        "apparaat": meta.get("apparaat")})
        if len(lijst) < 1000:
            break
        pagina += 1
    return uit


def eigen_ids(gebruikers: list[dict]) -> set[str]:
    """Accounts van Daniel, de tweede ontwikkelaar en onze proefaccounts: die tellen nergens mee.
    De lijst met id's staat in leadgen_opslag/eigen_accounts, zonder mailadressen in de code."""
    from backend.services.billing import is_owner_email
    vast = set(_leadgen("eigen_accounts") or [])
    return {u["id"] for u in gebruikers if u["id"] in vast or is_owner_email(u.get("email"))
            or re.search(r"@(omnivaleur|revaleur)\.[a-z]+$", (u.get("email") or "").lower())}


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


def reactie_per_cohort(state: dict, reacties: list, maandagen: list[date], nu: float | None = None) -> list:
    """Per week: welk deel van de leads die toen mail 1 kregen, heeft ooit geantwoord. Antwoorden
    delen door alle mails van die week klopte niet: mail 2 en 3 en inhaalrondes telden mee, en in
    augustus kwam zo 84% uit de bus. Een week telt pas na tien dagen (dan zijn mail 2 en 3 weg)
    en vanaf twintig leads; anders onbekend."""
    nu = nu or datetime.now(timezone.utc).timestamp()
    terug = {str(r.get("adres", "")).lower() for r in reacties or [] if isinstance(r, dict)}
    tel = [[0, 0] for _ in maandagen]
    for adres, v in (state or {}).items():
        t = [ts_van(m["op"]) for m in (v.get("verstuurd") or [])
             if isinstance(m, dict) and m.get("beurt") == "mail1" and m.get("op")]
        i = week_van(min(t), maandagen) if t else None
        if i is not None:
            tel[i][0] += 1
            tel[i][1] += adres.lower() in terug
    return [round(100 * r / n, 1) if n >= 20 and grens_ts(m) + 17 * 86400 <= nu else None
            for (n, r), m in zip(tel, maandagen)]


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
    reacties = mail_antwoorden.herzien(_leadgen("mail_reacties"))
    extra = _leadgen("extra_leads") or []
    return {
        "reactie_cohort": reactie_per_cohort(state, reacties, maandagen),
        "leads_benaderd": _tel_per_week(eerste, maandagen),
        "leads_toegevoegd": _tel_per_week([x.get("toegevoegd") for x in extra], maandagen),
        "mails_verstuurd": _tel_per_week(verstuurd, maandagen),
        "mail1": _tel_per_week(per_beurt.get("mail1", []), maandagen),
        "antwoorden": _tel_per_week([r.get("op") for r in reacties if isinstance(r, dict)], maandagen),
        "warm": _tel_per_week([r.get("op") for r in reacties
                               if isinstance(r, dict) and r.get("soort") == "warm"], maandagen),
        "leads_totaal": len(eerste),
    }


def google_klikken(maandagen: list[date]) -> list:
    """Klikken uit Google per week, uit de bewaarde weektotalen van de SEO-ronde."""
    from backend.services.groei_dashboard import lees
    per = {date.fromisoformat(w["tot"]) - timedelta(days=6): w.get("klikken")
           for w in lees("seo_historie.json", {}).get("weken") or []}
    return [per.get(m) for m in maandagen]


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
    "reddit": "Reddit", "indiehackers": "Indie Hackers", "email": "E-mail",
    "google": "Google (zoeken)", "ai": "AI-assistent", "vriend": "Vriend / klantcode",
    "community": "Community", "blog": "Blog", "trustpilot": "Trustpilot", "anders": "Anders",
}


def kanaal_naam(u: dict, door_mail) -> str | None:
    """Waar een aanmelding vandaan komt, buiten de verwijscodes om. Eén regel voor het hele scherm.
    Volgorde: wat de klant zelf koos, dan onze koude mail, dan de automatische meting."""
    bron, gemeten = u.get("bron"), herkomst.kanaal_van(u.get("herkomst"))
    if bron in KANAAL_NAMEN and bron != "email":
        return KANAAL_NAMEN[bron]
    if (u.get("email") or "").lower() in (door_mail or ()):
        return "Koude mail"
    if gemeten not in (None, "Direct"):
        return gemeten
    return KANAAL_NAMEN.get(bron) or gemeten


def kanalen(gebruikers: list[dict], eerste_betaald: dict[str, float] | None,
            klant_van_user: dict[str, str], verwijzingen: dict[str, dict],
            codes: dict[str, dict], maandagen: list[date], door_mail: set[str] | None = None) -> dict:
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
        else:
            naam = kanaal_naam(u, door_mail)
        if naam is None:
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
        "Aantal kanalen": segment(lambda r: [{0: "Geen kanaal", 1: "1 kanaal", 2: "2 kanalen"}.get(len(r['kanalen']), "3+ kanalen")]),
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
    intern = [dict(r) for r in rijen]
    for r in rijen:
        r.pop("_top"); r.pop("_uid")
    return {"_intern": intern, "klanten": rijen, "icp": {"dimensies": dimensies, "samenvatting": bullets},
            "groepen": dict(Counter(r["groep"] for r in rijen))}


# ===========================================================================
# Onderzoek: wat werkt, wie is de ideale klant, wat nu te doen
# ===========================================================================
FUNCTIES = ("Crosslisten", "Auto-delisten", "Verversen", "Herplaatsen")


def _mediaan(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return None
    m = len(xs) // 2
    return xs[m] if len(xs) % 2 else (xs[m - 1] + xs[m]) / 2


def verschil_toets(k1: int, n1: int, k2: int, n2: int, grens: float = 1.96) -> dict:
    """Is het verschil tussen twee percentages (k1 van n1 tegen k2 van n2) meer dan toeval?
    Tweezijdige z-toets voor twee verhoudingen, grens 95%. Onder 30 per groep zeggen we
    niets: dan is elk verschil ruis."""
    if n1 < 30 or n2 < 30:
        return {"betrouwbaar": False, "reden": "te weinig mails in een van de groepen"}
    p1, p2, p = k1 / n1, k2 / n2, (k1 + k2) / (n1 + n2)
    se = (p * (1 - p) * (1 / n1 + 1 / n2)) ** 0.5
    if se == 0:
        return {"betrouwbaar": False, "reden": "geen spreiding"}
    z = (p1 - p2) / se
    return {"betrouwbaar": abs(z) >= grens, "z": round(z, 2)}


def nodig_per_groep(p1: float, p2: float) -> int | None:
    """Ongeveer hoeveel mails per groep nodig zijn om dit verschil met 80% kans te zien."""
    if p1 == p2 or p1 <= 0 or p2 <= 0:
        return None
    return int(round(((1.96 + 0.84) ** 2) * (p1 * (1 - p1) + p2 * (1 - p2)) / (p1 - p2) ** 2))


DAGEN_NL = ["maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag"]


def tijdvak(blok: str) -> str:
    """'10:00 tot 13:00' wordt 'tussen 10:00 en 13:00'; 'na 16:00' blijft staan."""
    return blok if blok.startswith(("voor", "na")) else "tussen " + blok.replace(" tot ", " en ")


def uur_blok(uur: int) -> str:
    return "voor 10:00" if uur < 10 else "10:00 tot 13:00" if uur < 13 else "13:00 tot 16:00" if uur < 16 else "na 16:00"


def patronen_uit_advies(advies: dict | None) -> dict | None:
    """De door een eerdere analyse gevonden antwoordpatronen ('19 | Titel | uitleg')."""
    if not advies or not advies.get("tekst"):
        return None
    uit = []
    for regel in str(advies["tekst"]).splitlines():
        delen = [x.strip() for x in regel.split("|")]
        if len(delen) >= 3 and delen[0].isdigit():
            uit.append({"aantal": int(delen[0]), "titel": delen[1], "uitleg": delen[2]})
    return {"op": str(advies.get("op") or "")[:10], "patronen": uit} if uit else None


def wachtrij_uit_warme_leads(warm: dict | None) -> dict | None:
    """De warme leads uit de opvolgroutine: wie wacht op wie. Bal 'jij' = Daniel is aan zet."""
    if not warm or not warm.get("leads"):
        return None
    leads = warm["leads"]
    per_status = Counter(x.get("status") for x in leads)
    aan_zet = [x for x in leads if x.get("bal") == "jij" and not x.get("account")]
    def groep(x):
        d = x.get("dagen_stil")
        return "nog warm (binnen 30 dagen)" if d is not None and d <= 30 else "afgekoeld (30 tot 90 dagen)" if d is not None and d <= 90 else "koud (ouder dan 90 dagen)"
    leeftijd = Counter(groep(x) for x in aan_zet)
    top = sorted(aan_zet, key=lambda x: x.get("dagen_stil") if x.get("dagen_stil") is not None else 9999)[:15]
    return {
        "tijd": warm.get("tijd"), "totaal": len(leads),
        "account": sum(bool(x.get("account")) for x in leads),
        "aan_zet": len(aan_zet), "per_status": [{"status": k, "aantal": v} for k, v in per_status.most_common()],
        "aan_zet_leeftijd": dict(leeftijd),
        "video_nooit_opgevolgd": sum(1 for x in aan_zet if (x.get("status") or "").startswith("Video gestuurd, nog nooit")),
        "lijst": [{"naam": x.get("naam") or x.get("adres"), "adres": x.get("adres"), "status": x.get("status"),
                   "dagen_stil": x.get("dagen_stil")} for x in top],
    }


# Mail 3 is toen herschreven; oordelen over de oude tekst heeft geen zin meer.
MAIL3_HERSCHREVEN = "2026-12-17"


def grootte_klasse(ads) -> str:
    try:
        a = int(ads)
    except (TypeError, ValueError):
        return "onbekend"
    if a <= 0:  # webshops en kaartleads krijgen ads=0 mee: niet geteld, dus niet "klein"
        return "onbekend"
    return "onder 100" if a < 100 else "100-499" if a < 500 else "500-1999" if a < 2000 else "2000+"


def koude_mail_onderzoek(state: dict, reacties: list, pools: dict[str, list],
                         aangemeld_ts: dict[str, float], betalend: set[str],
                         rondes: dict[str, float] | None = None) -> dict:
    """De koude mail als trechter en als experiment: wat levert welke soort lead,
    bron en mailbeurt op. Een aanmelding telt alleen als de mail EERST kwam (wie zich
    al had aangemeld voor onze eerste mail, is niet door de mail gekomen)."""
    lead: dict[str, dict] = {}
    for naam, lijst in pools.items():
        for x in lijst or []:
            e = str(x.get("email") or "").lower()
            if e:
                lead.setdefault(e, {**x, "_pool": naam})
    eerste: dict[str, float] = {}
    verstuurd_per_beurt: Counter = Counter()
    for k, v in (state or {}).items():
        e = k.lower()
        tijden = []
        for m in (v.get("verstuurd") or []):
            if isinstance(m, dict) and m.get("op"):
                tijden.append(ts_van(m["op"]) or 0)
                verstuurd_per_beurt[m.get("beurt")] += 1
        if tijden:
            eerste[e] = min(tijden)
    reageerde = {str(r.get("adres", "")).lower() for r in reacties or [] if isinstance(r, dict)}
    warm = {str(r.get("adres", "")).lower() for r in reacties or []
            if isinstance(r, dict) and r.get("soort") == "warm"}
    door_mail = {e for e, t0 in eerste.items() if e in aangemeld_ts and aangemeld_ts[e] >= t0 - 60}
    door_mail_betalend = door_mail & betalend
    dagen = [(aangemeld_ts[e] - eerste[e]) / 86400 for e in door_mail]

    beurten = []
    rb, wb = Counter(), Counter()
    for r in reacties or []:
        if isinstance(r, dict):
            rb[r.get("beurt")] += 1
            wb[r.get("beurt")] += r.get("soort") == "warm"
    m3 = [m["op"] for v in (state or {}).values() for m in (v.get("verstuurd") or [])
          if isinstance(m, dict) and m.get("beurt") == "mail3" and str(m.get("op") or "") >= MAIL3_HERSCHREVEN]
    mail3_nieuw = {"verstuurd": len(m3), "reacties": sum(
        1 for r in reacties or [] if isinstance(r, dict) and r.get("beurt") == "mail3" and str(r.get("op") or "") >= MAIL3_HERSCHREVEN)}
    for b, naam in (("mail1", "Mail 1"), ("mail2", "Mail 2 (na 2 dagen)"), ("mail3", "Mail 3 (na nog 4 dagen)")):
        v = verstuurd_per_beurt.get(b, 0)
        beurten.append({"beurt": naam, "verstuurd": v, "reacties": rb.get(b, 0), "warm": wb.get(b, 0),
                        "reactie_pct": round(100 * rb.get(b, 0) / v, 1) if v else None})

    tot_n, tot_r = len(eerste), len(set(eerste) & reageerde)

    def segment(sleutel_fn, min_n=1):
        tel: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0, 0, 0])
        for e in eerste:
            k = sleutel_fn(lead.get(e), e)
            tel[k][0] += 1
            tel[k][1] += e in reageerde
            tel[k][2] += e in door_mail
            tel[k][3] += e in door_mail_betalend
            tel[k][4] += e in warm
        uit = []
        for k, (a, r, m, b, w) in tel.items():
            if a < min_n:
                continue
            toets = verschil_toets(r, a, tot_r - r, tot_n - a)       # deze groep tegen alle anderen
            uit.append({"segment": k, "benaderd": a, "reacties": r, "warm": w, "aangemeld": m, "betalend": b,
                        "reactie_pct": round(100 * r / a, 1) if a else None,
                        "warm_pct": round(100 * w / a, 1) if a else None,
                        "aangemeld_pct": round(100 * m / a, 1) if a else None,
                        "betalend_pct": round(100 * b / a, 1) if a else None,
                        "betrouwbaar": toets["betrouwbaar"]})
        return sorted(uit, key=lambda x: -x["benaderd"])
    eerste_mail1: dict[str, float] = {}
    for k, v in (state or {}).items():
        t1 = [ts_van(m["op"]) for m in (v.get("verstuurd") or []) if isinstance(m, dict) and m.get("beurt") == "mail1" and m.get("op")]
        if t1:
            eerste_mail1[k.lower()] = min(t1)
    variant_van = {k.lower(): v.get("variant") for k, v in (state or {}).items()}

    def _dt(e):   # Nederlandse tijd: in UTC stond elk tijdvak een of twee uur te vroeg
        return datetime.fromtimestamp(eerste_mail1[e], ZoneInfo("Europe/Amsterdam")) if e in eerste_mail1 else None
    grootte_volgorde = ["onder 100", "100-499", "500-1999", "2000+", "onbekend"]
    per_grootte = sorted(segment(lambda l, e: grootte_klasse((l or {}).get("ads"))),
                         key=lambda x: grootte_volgorde.index(x["segment"]))
    return {
        "trechter": {"benaderd": len(eerste), "reactie": len(set(eerste) & reageerde),
                     "warm": len(set(eerste) & warm), "aangemeld": len(door_mail), "betalend": len(door_mail_betalend)},
        "dagen_tot_aanmelding": round(_mediaan(dagen), 1) if dagen else None,
        "per_beurt": beurten,
        "mail3_nieuw": mail3_nieuw,
        "per_grootte": per_grootte,
        "per_kanaal": segment(lambda l, e: (l or {}).get("platform") or "onbekend"),
        "per_toon": [x for x in segment(lambda l, e: (l or {}).get("je_jullie") or "onbekend") if x["segment"] != "onbekend"],
        "per_dag": sorted([x for x in segment(lambda l, e: DAGEN_NL[_dt(e).weekday()] if _dt(e) else "onbekend") if x["segment"] != "onbekend"],
                          key=lambda x: DAGEN_NL.index(x["segment"])),
        "per_uur": sorted([x for x in segment(lambda l, e: uur_blok(_dt(e).hour) if _dt(e) else "onbekend") if x["segment"] != "onbekend"],
                          key=lambda x: ["voor 10:00", "10:00 tot 13:00", "13:00 tot 16:00", "na 16:00"].index(x["segment"])),
        "per_variant": [x for x in segment(lambda l, e: f"Variant {variant_van.get(e)}" if variant_van.get(e) else "Variant onbekend") if x["segment"] != "Variant onbekend"],
        "reactiesoorten": [{"soort": k, "aantal": v} for k, v in Counter(
            r.get("soort") or "onbekend" for r in reacties or [] if isinstance(r, dict)).most_common()],
        "bounces": sum(1 for v in (state or {}).values() if v.get("bounce")),
        "per_bron": [x for x in segment(lambda l, e: str((l or {}).get("bron") or "onbekend")
                                        .replace(" ronde 2", "").replace(" ronde 3", "").replace(" ronde 4", "")
                                        .replace(" ronde 5", "").replace(" 12-12", ""), 25)][:8],
        "tests": mail_tests(state, lead, reageerde, warm, door_mail, rondes),
        "door_mail": sorted(door_mail),   # alleen intern gebruikt; bouw_week haalt dit uit het antwoord
    }


TEST_MIN_PER_KANT, TEST_MIN_DAGEN = 300, 14


def mail_tests(state: dict, lead: dict, reageerde: set, warm: set, door_mail: set,
               rondes: dict[str, float] | None = None, nu: float | None = None) -> list[dict]:
    """De lopende A/B-tests in de koude mail, met alleen leads waarbij echt geloot is:
    anders telt wat vóór de test verstuurd is (of een winkel, altijd A) mee voor één kant."""
    start: dict[str, float] = {}
    for k, v in (state or {}).items():
        t = [ts_van(m["op"]) for m in (v.get("verstuurd") or []) if isinstance(m, dict) and m.get("beurt") == "mail1" and m.get("op")]
        if t:
            start[k.lower()] = min(t)
    stand = {k.lower(): v for k, v in (state or {}).items()}
    b_sinds = min((t for e, t in start.items() if stand[e].get("variant") == "B"), default=None)

    def arm(adressen):
        n = len(adressen)
        return {"benaderd": n, "reacties": len(adressen & reageerde), "warm": len(adressen & warm),
                "aangemeld": len(adressen & door_mail),
                "reactie_pct": round(100 * len(adressen & reageerde) / n, 1) if n else None,
                "warm_pct": round(100 * len(adressen & warm) / n, 1) if n else None}

    def test(id_, a, b, sinds):
        ronde = (rondes or {}).get(id_)
        if ronde:    # nieuwe uitdager: alleen wat daarna verstuurd is
            a, b = {e for e in a if start[e] >= ronde}, {e for e in b if start[e] >= ronde}
            sinds = ronde
        x, y = arm(a), arm(b)
        # Op warme antwoorden: een mail die vooral "nee bedankt" uitlokt mag niet winnen.
        toets = verschil_toets(x["warm"], x["benaderd"], y["warm"], y["benaderd"])
        nodig = (nodig_per_groep(x["warm"] / x["benaderd"], y["warm"] / y["benaderd"])
                 if x["benaderd"] and y["benaderd"] else None)
        dagen = int(((nu or datetime.now(timezone.utc).timestamp()) - sinds) // 86400) if sinds else 0
        genoeg = min(x["benaderd"], y["benaderd"]) >= TEST_MIN_PER_KANT and dagen >= TEST_MIN_DAGEN
        return {"id": id_, "a": x, "b": y, "nodig_per_groep": nodig, "genoeg": genoeg, "dagen": dagen,
                "min_per_kant": TEST_MIN_PER_KANT, "min_dagen": TEST_MIN_DAGEN,
                "winnaar": ("a" if x["warm_pct"] > y["warm_pct"] else "b") if genoeg and toets["betrouwbaar"] else None,
                "sinds": datetime.fromtimestamp(sinds, timezone.utc).date().isoformat() if sinds else None}

    geloot = {e for e, t in start.items() if b_sinds and t >= b_sinds
              and (lead.get(e) or {}).get("platform") not in ("webshop", "winkel")}
    vorm = {e for e in start if stand[e].get("vorm") and str((lead.get(e) or {}).get("je_jullie", "")).lower() == "jullie"}
    return [
        test("mail-opening", {e for e in geloot if stand[e].get("variant") == "A"},
             {e for e in geloot if stand[e].get("variant") == "B"}, b_sinds),
        test("mail-vorm", {e for e in vorm if stand[e]["vorm"] == "je"},
             {e for e in vorm if stand[e]["vorm"] == "jullie"}, min((start[e] for e in vorm), default=None)),
    ]


def ideaal_profiel(klanten: list[dict]) -> dict | None:
    """De doorsnee betalende klant, uitgedrukt in wat de meesten gemeen hebben."""
    b = [k for k in klanten if k["groep"] == "Betalend"]
    if len(b) < 5:
        return None
    producten = Counter(k["producten"].split(",")[0].strip() for k in b if k["items"])
    landen = Counter(k["land"] for k in b if k["land"] != "onbekend")
    ontdekt = Counter(k["ontdekt"].split(":")[0] for k in b)
    return {
        "n": len(b),
        "producten": producten.most_common(3),
        "mediaan_items": _mediaan([k["items"] for k in b]),
        "mediaan_kanalen": _mediaan([len(k["kanalen"]) for k in b]),
        "drie_kanalen_pct": round(100 * sum(len(k["kanalen"]) >= 3 for k in b) / len(b)),
        "vijfhonderd_pct": round(100 * sum(k["items"] >= 500 for k in b) / len(b)),
        "land": landen.most_common(2),
        "ontdekt": ontdekt.most_common(4),
        "functies_gem": round(sum(len(k["gebruikt"]) for k in b) / len(b), 1),
    }


def functies_per_groep(klanten: list[dict]) -> list[dict]:
    """Per groep, onder de ACTIEVE klanten: welk deel gebruikt welke functie."""
    uit = []
    for g in ("Betalend", "In proef", "Nooit betaald"):
        actief = [k for k in klanten if k["groep"] == g and k["actief"]]
        uit.append({"groep": g, "actief": len(actief),
                    "functies": {f: (round(100 * sum(f in k["gebruikt"] for k in actief) / len(actief))
                                     if actief else None) for f in FUNCTIES},
                    "gemiddeld": round(sum(len(k["gebruikt"]) for k in actief) / len(actief), 1) if actief else None})
    return uit


def pareto(klanten: list[dict] | None, werk_per_klant: Counter, mail: dict | None) -> dict:
    """80/20: hoeveel van het resultaat komt van de top 20%. Over klanten (werk en verkopen)
    en over leadsoorten (aanmeldingen). Staat er geen groep van minstens 5, dan None."""
    uit: dict = {"werk": None, "verkocht": None, "leads": None}
    if klanten:
        def top(waarden: dict[str, float]):
            w = sorted(((k, v) for k, v in waarden.items() if v > 0), key=lambda x: -x[1])
            if len(w) < 5:
                return None
            n_top = max(1, round(0.2 * len(w)))
            totaal = sum(v for _, v in w)
            return {"n": len(w), "top_n": n_top, "aandeel_pct": round(100 * sum(v for _, v in w[:n_top]) / totaal),
                    "top": [k for k, _ in w[:n_top]]}
        mail_van = {k["_uid"]: k for k in klanten}
        werk = top({u: c for u, c in werk_per_klant.items() if u in mail_van})
        if werk:
            werk["klanten"] = [{"email": mail_van[u]["email"], "groep": mail_van[u]["groep"],
                                "ontdekt": mail_van[u]["ontdekt"], "producten": mail_van[u]["producten"],
                                "items": mail_van[u]["items"]} for u in werk.pop("top")[:8]]
        uit["werk"] = werk
        verkocht = top({k["_uid"]: k["verkocht"] for k in klanten})
        if verkocht:
            verkocht["klanten"] = [{"email": mail_van[u]["email"]} for u in verkocht.pop("top")[:5]]
        uit["verkocht"] = verkocht
    if mail and mail["trechter"]["aangemeld"] >= 5:
        segs = sorted(mail["per_grootte"], key=lambda x: -(x["aangemeld_pct"] or 0))
        totaal_a = sum(x["aangemeld"] for x in segs) or 1
        totaal_b = sum(x["benaderd"] for x in segs) or 1
        top_segs = [x for x in segs if (x["aangemeld_pct"] or 0) >= 3 and x["benaderd"] >= 20]
        if top_segs:
            uit["leads"] = {"mails_pct": round(100 * sum(x["benaderd"] for x in top_segs) / totaal_b),
                            "aanmeldingen_pct": round(100 * sum(x["aangemeld"] for x in top_segs) / totaal_a),
                            "segmenten": [x["segment"] for x in top_segs]}
    return uit


def inzichten(*, mail: dict | None, profiel: dict | None, klanten: list[dict] | None,
              kanalen_totaal: dict | None, icp: dict | None, pareto_: dict | None = None,
              functies_groep: list[dict] | None = None) -> list[dict]:
    """Stappen die de data nu aanwijst. Elke regel noemt zijn bewijs en n en zegt hoe
    sterk het is. Alleen wat de data draagt; geen regel bij te kleine aantallen."""
    uit = []

    def toevoegen(id_, kop, tekst, stap, sterkte, bewijs, horizon="lang", thema=None, metric=None):
        uit.append({"id": id_, "kop": kop, "tekst": tekst, "stap": stap, "sterkte": sterkte, "bewijs": bewijs,
                    "horizon": horizon, "thema": thema, "metric": metric})

    if mail and mail["trechter"]["benaderd"] >= 200:
        t = mail["trechter"]
        grootte = {x["segment"]: x for x in mail["per_grootte"]}
        klein, groot = grootte.get("onder 100"), [grootte[k] for k in ("500-1999", "2000+") if k in grootte]
        gb = sum(x["benaderd"] for x in groot)
        ga = sum(x["aangemeld"] for x in groot)
        gbet = sum(x["betalend"] for x in groot)
        if klein and gb >= 40 and klein["benaderd"] >= 100 and klein["aangemeld_pct"] is not None:
            gp = round(100 * ga / gb, 1)
            if ga >= 3 and gp >= 3 * max(klein["aangemeld_pct"], 0.1):
                aandeel = round(100 * klein["benaderd"] / t["benaderd"])
                toevoegen("lead-grootte", "Mail vooral leads met veel advertenties",
                          f"Leads met 500+ advertenties melden zich aan in {gp}% van de gevallen, leads onder 100 in {klein['aangemeld_pct']}%. "
                          f"{aandeel}% van alle mails gaat naar de kleine leads.",
                          "Zoek en mail leads met 500+ advertenties eerst; stuur de kleinste leads later of helemaal niet.",
                          "sterk" if ga >= 6 else "richting",
                          f"500+ advertenties: {ga} van {gb} aangemeld, {gbet} betalend. Onder 100: {klein['aangemeld']} van {klein['benaderd']} aangemeld.",
                          "lang", "80/20", {"waarde": gp, "n": gb})
        beurten = {b["beurt"][:6]: b for b in mail["per_beurt"]}
        m1, m3 = beurten.get("Mail 1"), beurten.get("Mail 3")
        if m3 and mail.get("mail3_nieuw") is not None:
            n3 = mail["mail3_nieuw"]
            m3 = {**m3, **n3, "reactie_pct": round(100 * n3["reacties"] / n3["verstuurd"], 1) if n3["verstuurd"] else None}
        if m1 and m3 and m3["verstuurd"] >= 200 and m1["reactie_pct"]:
            if m3["reactie_pct"] is not None and m3["reactie_pct"] < m1["reactie_pct"] / 4:
                toevoegen("mail-3", "Mail 3 levert bijna niets op",
                          f"Mail 3 krijgt {m3['reactie_pct']}% reactie, mail 1 {m1['reactie_pct']}%.",
                          "Herschrijf mail 3 met een nieuwe invalshoek of schrap hem; de tijd gaat beter naar nieuwe leads.",
                          "sterk" if m3["verstuurd"] >= 500 else "richting",
                          f"Mail 3: {m3['reacties']} reacties op {m3['verstuurd']} verstuurd; mail 1: {m1['reacties']} op {m1['verstuurd']}.",
                          "kort", None, {"waarde": m3["reactie_pct"], "n": m3["verstuurd"]})
        nul = [x for x in mail["per_bron"] if x["benaderd"] >= 100 and x["aangemeld"] == 0]
        if nul:
            namen = ", ".join(f"{x['segment']} ({x['benaderd']})" for x in nul[:3])
            toevoegen("bronnen-zonder-aanmelding", "Bronnen zonder één aanmelding",
                      f"Uit deze leadbronnen kwam geen enkele aanmelding: {namen}.",
                      "Stop met mailen naar deze bronnen en zoek leads waar het wél werkt.", "richting",
                      "Geen aanmelding na minstens 100 benaderde leads per bron.", "kort", None,
                      {"waarde": sum(x["benaderd"] for x in nul), "n": len(nul)})
        if t["aangemeld"] >= 5:
            toevoegen("koude-mail-opbrengst", "Koude mail levert klanten op, maar dun",
                      f"{t['benaderd']} leads benaderd gaf {t['aangemeld']} aanmeldingen en {t['betalend']} betalers, ongeveer 1 betaler per {round(t['benaderd'] / t['betalend']) if t['betalend'] else '?'} mails.",
                      "Verhoog de opbrengst met scherpere selectie (zie hierboven), niet met meer volume.", "richting",
                      f"Mediaan {mail['dagen_tot_aanmelding']} dagen tussen eerste mail en aanmelding." if mail["dagen_tot_aanmelding"] is not None else "",
                      "lang", None, {"waarde": round(100 * t["betalend"] / t["benaderd"], 2), "n": t["benaderd"]})
    if mail and mail["trechter"]["benaderd"] >= 200:
        def beste(lijst, min_n=60):
            kand = [x for x in lijst if x["benaderd"] >= min_n and x.get("reactie_pct") is not None]
            return (max(kand, key=lambda x: x["reactie_pct"]), min(kand, key=lambda x: x["reactie_pct"])) if len(kand) >= 2 else (None, None)
        hoog, laag = beste(mail.get("per_toon") or [])
        if hoog and hoog["segment"] != laag["segment"] and hoog["reactie_pct"] >= 1.4 * laag["reactie_pct"]:
            t = verschil_toets(hoog["reacties"], hoog["benaderd"], laag["reacties"], laag["benaderd"])
            toevoegen("toon", f"Aanhef '{hoog['segment']}' krijgt vaker antwoord dan '{laag['segment']}'",
                      f"{hoog['reactie_pct']}% reactie bij '{hoog['segment']}' tegen {laag['reactie_pct']}% bij '{laag['segment']}'.",
                      f"Gebruik waar het kan '{hoog['segment']}'. Let op: de aanhef hangt samen met het type lead, dus zet dit eerst als echte A/B-test uit." if t["betrouwbaar"] else
                      f"Nog geen bewijs. Blijf allebei sturen tot elke groep ongeveer {nodig_per_groep(hoog['reactie_pct']/100, laag['reactie_pct']/100) or 'meer'} mails heeft.",
                      "sterk" if t["betrouwbaar"] else "richting",
                      f"{hoog['reacties']} van {hoog['benaderd']} tegen {laag['reacties']} van {laag['benaderd']}. Verschil is {'groter dan toeval' if t['betrouwbaar'] else 'nog binnen toeval'}.",
                      "kort", None, {"waarde": hoog["reactie_pct"], "n": hoog["benaderd"]})
        hoog, laag = beste(mail.get("per_dag") or [], 80)
        if hoog and hoog["reactie_pct"] >= 1.5 * laag["reactie_pct"]:
            t = verschil_toets(hoog["reacties"], hoog["benaderd"], laag["reacties"], laag["benaderd"], grens=2.8)
            toevoegen("verzenddag", f"Mail 1 op {hoog['segment']} krijgt het meeste antwoord",
                      f"{hoog['reactie_pct']}% reactie op {hoog['segment']}, {laag['reactie_pct']}% op {laag['segment']}.",
                      f"Plan de eerste mail liefst op {hoog['segment']}; mail niet op {laag['segment']}." if t["betrouwbaar"] else
                      f"Plan de eerste mail een paar weken bewust op {hoog['segment']} en meet opnieuw: het verschil is nog niet zeker.",
                      "sterk" if t["betrouwbaar"] else "richting",
                      f"{hoog['reacties']} van {hoog['benaderd']} tegen {laag['reacties']} van {laag['benaderd']}.",
                      "kort", None, {"waarde": hoog["reactie_pct"], "n": hoog["benaderd"]})
        hoog, laag = beste(mail.get("per_uur") or [], 80)
        if hoog and hoog["reactie_pct"] >= 1.5 * laag["reactie_pct"]:
            t = verschil_toets(hoog["reacties"], hoog["benaderd"], laag["reacties"], laag["benaderd"], grens=2.8)
            toevoegen("verzenduur", f"Mail 1 {tijdvak(hoog['segment'])} krijgt het meeste antwoord",
                      f"{hoog['reactie_pct']}% reactie in dat blok, {laag['reactie_pct']}% bij {laag['segment']}.",
                      "Verstuur de eerste mail in dat tijdvak." if t["betrouwbaar"] else "Verstuur de eerste mail een paar weken in dat tijdvak en meet opnieuw.",
                      "sterk" if t["betrouwbaar"] else "richting",
                      f"{hoog['reacties']} van {hoog['benaderd']} tegen {laag['reacties']} van {laag['benaderd']}.",
                      "kort", None, {"waarde": hoog["reactie_pct"], "n": hoog["benaderd"]})
        hoog, laag = beste(mail.get("per_kanaal") or [], 60)
        if hoog and hoog["reactie_pct"] >= 1.6 * laag["reactie_pct"]:
            toevoegen("leadplatform", f"Leads van {hoog['segment']} reageren het best",
                      f"{hoog['reactie_pct']}% reactie bij {hoog['segment']}, {laag['reactie_pct']}% bij {laag['segment']}.",
                      f"Zoek meer leads van het type {hoog['segment']}.", "richting",
                      f"{hoog['reacties']} van {hoog['benaderd']} tegen {laag['reacties']} van {laag['benaderd']}.",
                      "lang", None, {"waarde": hoog["reactie_pct"], "n": hoog["benaderd"]})
        w = mail.get("wachtrij")
        if w and w["aan_zet"] >= 5:
            nog_warm = w["aan_zet_leeftijd"].get("nog warm (binnen 30 dagen)", 0)
            toevoegen("warme-leads-wachten", f"{w['aan_zet']} warme leads wachten op jou",
                      f"{w['aan_zet']} leads reageerden of kregen een video en hebben nog geen account. {w['video_nooit_opgevolgd']} kregen een video en nooit een opvolging; {nog_warm} zijn nog geen 30 dagen stil.",
                      "Volg eerst de leads op die nog geen 30 dagen stil zijn. Dat is de goedkoopste winst: zij kennen je al.",
                      "sterk", f"Stand van {str(w.get('tijd') or '')[:10]}, uit de opvolgroutine.", "kort", "80/20",
                      {"waarde": w["aan_zet"], "n": w["totaal"]})
    if kanalen_totaal and kanalen_totaal.get("zonder_opgave_pct") is not None and kanalen_totaal["zonder_opgave_pct"] >= 50 and kanalen_totaal["totaal"] >= 20:
        toevoegen("herkomst-onbekend", "Je ziet niet waar de meeste aanmeldingen vandaan komen",
                  f"{kanalen_totaal['zonder_opgave_pct']}% van de aanmeldingen heeft geen herkomst. Het veld 'Waar hoorde je van ons?' is optioneel.",
                  "Maak de vraag verplicht, of bewaar de bron en landingspagina (UTM) bij het aanmelden.", "sterk",
                  f"{kanalen_totaal['zonder_opgave']} van {kanalen_totaal['totaal']} aanmeldingen.",
                  "kort", None, {"waarde": kanalen_totaal["zonder_opgave_pct"], "n": kanalen_totaal["totaal"]})
    if klanten:
        betalers = [k for k in klanten if k["groep"] == "Betalend"]
        stil = [k for k in betalers if not k["actief"]]
        if len(betalers) >= 5 and stil:
            toevoegen("betalers-stil", "Betalende klanten die niets meer doen",
                      f"{len(stil)} van {len(betalers)} betalers had de laatste 12 weken geen enkele afgeronde klus.",
                      "Neem contact op voor ze opzeggen: vraag wat er mist.", "sterk" if len(stil) >= 2 else "richting",
                      ", ".join(k["email"] for k in stil[:4]), "kort", None, {"waarde": len(stil), "n": len(betalers)})
        klein = [k for k in klanten if k["items"] < 100]
        if len(klein) >= 20 and len(betalers) >= 5:
            kb = sum(k["groep"] == "Betalend" for k in klein)
            groot = [k for k in klanten if k["items"] >= 500]
            gb = sum(k["groep"] == "Betalend" for k in groot)
            if groot and gb / len(groot) >= 5 * max(kb / len(klein), 0.01):
                toevoegen("voorraad-bepaalt", "Voorraad bepaalt wie betaalt",
                          f"Van de klanten met 500+ artikelen betaalt {round(100 * gb / len(groot))}%, onder 100 artikelen {round(100 * kb / len(klein))}%.",
                          "Richt aanwerving en onboarding op verkopers met een grote voorraad; help kleine accounts sneller hun voorraad inlezen.",
                          "sterk", f"500+: {gb} van {len(groot)} betalen. Onder 100: {kb} van {len(klein)}.",
                          "lang", "80/20", {"waarde": round(100 * gb / len(groot)), "n": len(groot)})
    if profiel and profiel.get("n", 0) >= 5 and profiel.get("drie_kanalen_pct", 0) >= 60:
        toevoegen("meerdere-kanalen", "Betalers staan op meerdere kanalen",
                  f"{profiel['drie_kanalen_pct']}% van de betalers verkoopt op 3 of meer kanalen.",
                  "Zeg in je boodschap meteen dat je meerdere kanalen tegelijk bedient.", "richting", f"n = {profiel['n']} betalers.",
                  "lang", None, {"waarde": profiel["drie_kanalen_pct"], "n": profiel["n"]})
    if pareto_ and pareto_.get("werk") and pareto_["werk"]["aandeel_pct"] >= 55:
        w = pareto_["werk"]
        gem = Counter(k["ontdekt"].split(":")[0] for k in w["klanten"])
        toevoegen("pareto-werk", f"{w['top_n']} van {w['n']} actieve klanten doen {w['aandeel_pct']}% van het werk",
                  f"Het gebruik zit bij een klein groepje. De top komt vooral via: {', '.join(f'{k} ({v})' for k, v in gem.most_common(2))}.",
                  "Zorg dat deze klanten blijven (persoonlijk contact, snel herstellen) en zoek meer verkopers die op hen lijken.",
                  "sterk" if w["n"] >= 15 else "richting", f"Werk = afgeronde klussen in 12 weken, {w['n']} actieve klanten.",
                  "lang", "80/20", {"waarde": w["aandeel_pct"], "n": w["n"]})
    if pareto_ and pareto_.get("verkocht") and pareto_["verkocht"]["aandeel_pct"] >= 55:
        v = pareto_["verkocht"]
        toevoegen("pareto-verkocht", f"{v['top_n']} van {v['n']} verkopers zorgen voor {v['aandeel_pct']}% van de verkochte artikelen",
                  "Als een van hen weggaat, merk je dat direct in het gebruik.",
                  "Weet van elk van deze klanten wat ze het meest waarderen en wat hen zou laten vertrekken.",
                  "sterk" if v["n"] >= 15 else "richting", f"Verkochte advertenties, {v['n']} verkopers met minstens één verkoop.",
                  "lang", "80/20", {"waarde": v["aandeel_pct"], "n": v["n"]})
    if pareto_ and pareto_.get("leads"):
        l = pareto_["leads"]
        toevoegen("pareto-leads", f"{l['mails_pct']}% van de mails levert {l['aanmeldingen_pct']}% van de aanmeldingen",
                  f"Alleen leads met {' en '.join(l['segmenten'])} advertenties werken (minstens 3% meldt zich aan).",
                  "Richt je zoektocht en je mailtijd op deze groep.", "richting", "Gemeten over alle benaderde leads.",
                  "lang", "80/20", {"waarde": l["aanmeldingen_pct"], "n": 0})
    if functies_groep:
        b = next((g for g in functies_groep if g["groep"] == "Betalend"), None)
        nb = next((g for g in functies_groep if g["groep"] == "Nooit betaald"), None)
        if b and nb and b["actief"] >= 5 and nb["actief"] >= 10 and b["gemiddeld"] and nb["gemiddeld"] is not None \
                and b["gemiddeld"] >= 2 * max(nb["gemiddeld"], 0.3):
            toevoegen("activatie-functies", "Betalers gebruiken veel meer functies dan actieve niet-betalers",
                      f"Betalers gebruiken gemiddeld {b['gemiddeld']} van de 4 functies, actieve niet-betalers {nb['gemiddeld']}.",
                      "Laat nieuwe klanten in de proef eerst crosslisten en automatisch delisten gebruiken; dat is wat betalers doen.",
                      "sterk" if nb["actief"] >= 20 else "richting", f"{b['actief']} actieve betalers, {nb['actief']} actieve niet-betalers.",
                      "lang", None, {"waarde": b["gemiddeld"], "n": nb["actief"]})
    volgorde = {"sterk": 0, "richting": 1}
    return sorted(uit, key=lambda x: (volgorde.get(x["sterkte"], 2), 0 if x["thema"] == "80/20" else 1))[:10]



# ===========================================================================
# Inzichtenlog: de inzichten groeien mee
# ===========================================================================
LOG_NAAM = "weekdashboard_inzichten"
VERVAL_NA_DAGEN = 14
STATUSSEN = ("actief", "gedaan", "negeren", "vervallen")


def log_bijwerken(oud: dict, nieuw: list[dict], nu: datetime | None = None) -> dict:
    """Voeg de inzichten van deze berekening samen met wat we al wisten.

    - Een bekend inzicht (zelfde id) krijgt zijn tekst en bewijs ververst, telt als
      bevestigd op een nieuwe dag (hoe vaker, hoe betrouwbaarder) en bewaart het verloop
      van zijn meetwaarde en steekproef (n), zodat je ziet of het sterker wordt.
    - Een nieuw inzicht krijgt een eerste-gezien-datum.
    - Een inzicht dat 14 dagen niet meer opduikt, wordt 'vervallen' (blijft staan als
      geschiedenis). 'gedaan' en 'negeren' zijn keuzes van de eigenaar en blijven.
    Pure functie: geeft een nieuw dict terug."""
    nu = nu or datetime.now(timezone.utc)
    dag = nu.date().isoformat()
    uit = {k: dict(v) for k, v in (oud or {}).items()}
    gezien = set()
    for i in nieuw:
        gezien.add(i["id"])
        r = uit.get(i["id"]) or {"id": i["id"], "eerst_gezien": dag, "dagen": [], "verloop": [], "status": "actief",
                                 "n_eerst": (i.get("metric") or {}).get("n")}
        r.update({k: i[k] for k in ("kop", "tekst", "stap", "sterkte", "bewijs", "horizon", "thema")})
        r["laatst_gezien"] = dag
        if r["status"] == "vervallen":
            r["status"] = "actief"
        if dag not in r["dagen"]:
            r["dagen"] = (r["dagen"] + [dag])[-120:]
        m = i.get("metric")
        if m and m.get("waarde") is not None:
            verloop = [v for v in r["verloop"] if v["datum"] != dag] + [{"datum": dag, "waarde": m["waarde"], "n": m.get("n")}]
            r["verloop"] = verloop[-60:]
            r["n_nu"] = m.get("n")
        uit[i["id"]] = r
    for k, r in uit.items():
        if k in gezien or r.get("status") in ("gedaan", "negeren", "vervallen"):
            continue
        laatst = datetime.fromisoformat(r["laatst_gezien"]).replace(tzinfo=timezone.utc)
        if (nu - laatst).days >= VERVAL_NA_DAGEN:
            r["status"] = "vervallen"
    return uit


def log_lijst(log: dict) -> list[dict]:
    """Het log als lijst voor het scherm, met afgeleide velden: hoeveel dagen bevestigd en
    hoe de steekproef gegroeid is."""
    uit = []
    for r in log.values():
        n0, n1 = r.get("n_eerst"), r.get("n_nu")
        uit.append({**{k: v for k, v in r.items() if k != "dagen"}, "keer_bevestigd": len(r.get("dagen", [])),
                    "n_groei": [n0, n1] if n0 is not None and n1 is not None and n0 != n1 else None})
    return sorted(uit, key=lambda r: (r["status"] != "actief", {"sterk": 0, "richting": 1}.get(r.get("sterkte"), 2), r["eerst_gezien"]))


def log_laden(naam: str = LOG_NAAM) -> dict:
    rijen = _db().table("leadgen_opslag").select("inhoud").eq("naam", naam).execute().data or []
    return (rijen[0].get("inhoud") or {}) if rijen else {}


def log_opslaan(log: dict, naam: str = LOG_NAAM) -> None:
    _db().table("leadgen_opslag").upsert({"naam": naam, "inhoud": log}, on_conflict="naam").execute()


def log_status_zetten(id_: str, status: str, naam: str = LOG_NAAM) -> bool:
    if status not in STATUSSEN:
        raise ValueError("onbekende status")
    log = log_laden(naam)
    if id_ not in log:
        return False
    log[id_]["status"] = status
    log_opslaan(log, naam)
    return True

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


def bouw_week(weken: int = WEKEN_STANDAARD, bewaar: bool = False) -> dict:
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
    f_abos = start("Abonnementen (Stripe)", lambda: _stripe_paginas("subscriptions", {"status": "all", "expand[]": "data.discounts"})) \
        if settings.stripe_secret_key else None
    f_fact = start("Betalingen (Stripe)", lambda: _stripe_paginas("invoices", {"status": "paid", "expand[]": "data.discounts"})) \
        if settings.stripe_secret_key else None
    f_geld = {k: start(f"{naam} (Stripe)", lambda pad=pad, p=p: _stripe_paginas(pad, p)) for k, naam, pad, p in (
        ("coupons", "Kortingen", "coupons", {}), ("prijzen", "Prijzen", "prices", {}),
        ("schemas", "Prijsstappen", "subscription_schedules", {}), ("open", "Open facturen", "invoices", {"status": "open"}),
        ("geschillen", "Terugboekingen", "disputes", {}), ("boekingen", "Boekingen", "balance_transactions", {}))} \
        if settings.stripe_secret_key else {}
    f_saldo = start("Saldo (Stripe)", _stripe_saldo) if settings.stripe_secret_key else None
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

    def _leadlijsten():
        return {"state": _leadgen("mail_state") or {}, "reacties": mail_antwoorden.herzien(_leadgen("mail_reacties")),
                "pools": {n: _leadgen(n) or [] for n in ("mp_leads", "2dh_leads", "leads", "extra_leads")},
                "warm": _leadgen("warme_leads"), "advies": _leadgen("mail_advies")}
    f_pools = start("Leadlijsten", _leadlijsten)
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
    eigen: set[str] = set()
    alle_accounts = len(gebruikers or [])
    if gebruikers:
        eigen = bron("Eigen accounts", lambda: eigen_ids(gebruikers)) or set()
        gebruikers = [u for u in gebruikers if u["id"] not in eigen]

    def zonder_eigen(rijen):
        return None if rijen is None else [r for r in rijen if r.get("user_id") not in eigen]
    # Het groeischerm loopt vanaf de week van de eerste aanmelding; de rest houdt zijn venster.
    begin = min((u["aangemeld"] for u in gebruikers or [] if u["aangemeld"]), default=nu_ts)
    eerste_ma = maandag_van(datetime.fromtimestamp(begin, timezone.utc).date())
    alle_weken = weekreeks(max(weken, min(260, (maandagen[-1] - eerste_ma).days // 7)))
    signups = _tel_per_week([u["aangemeld"] for u in gebruikers], maandagen) if gebruikers else [None] * n
    bevestigd = _tel_per_week([u["aangemeld"] for u in gebruikers if u["bevestigd"]], maandagen) if gebruikers else [None] * n

    # -- Stripe -------------------------------------------------------------
    subs = eerste = None
    if settings.stripe_secret_key:
        ruw, fact = f_abos.result(), f_fact.result()
        if ruw is not None and fact is not None:
            coupons = {c["id"]: c for c in f_geld["coupons"].result() or []}
            subs = normaliseer_abonnementen(ruw, fact, coupons)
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
    extensie: set[str] | None = None

    def _extensie():
        return {r["user_id"] for r in _pagineer(lambda: _db().table("extension_heartbeat").select("user_id").order("user_id"))}

    def _koppelingen():
        for r in _pagineer(lambda: _db().table("subscriptions").select("user_id,stripe_customer_id").order("user_id")):
            if r.get("stripe_customer_id"):
                klant_van_user[r["user_id"]] = r["stripe_customer_id"]
        for r in _pagineer(lambda: _db().table("referrals").select("user_id,code,first_paid_at").order("user_id")):
            verwijzingen[r["user_id"]] = r
        for r in _db().table("referral_codes").select("code,creator_name,platform,kind").execute().data or []:
            codes[r["code"]] = r
    bron("Koppelingen en creatorcodes", _koppelingen)
    extensie = bron("Extensie van klanten", _extensie)

    # -- Supabase: jobs en listings (zwaarste stuk) -------------------------
    jobs, creates, verkocht = zonder_eigen(f_jobs.result()), zonder_eigen(f_creates.result()), f_verkocht.result()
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
        _kaart("mrr", "MRR (einde week)", mrr, goed="op", eenheid="€", drempel=20, reden=zonder_stripe),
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
    abo_rijen = zonder_eigen(f_abo_rijen.result())
    items, advertenties = zonder_eigen(f_items.result()), f_listings.result()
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

    # -- onderzoek: koude-mailtrechter, kanalen, ideale klant, inzichten ------
    mailonderzoek = ideaal = per_groep = None
    pl = f_pools.result()
    if pl is not None and gebruikers is not None:
        try:
            aangemeld_ts = {(u["email"] or "").lower(): u["aangemeld"] for u in gebruikers if u["email"] and u["aangemeld"]}
            betalend_mails = ({k["email"].lower() for k in profielen["klanten"] if k["groep"] == "Betalend"}
                              if profielen else set())
            mailonderzoek = koude_mail_onderzoek(pl["state"], pl["reacties"], pl["pools"], aangemeld_ts, betalend_mails,
                                                 test_rondes.ronde_sinds(_leadgen("test_besluiten")))
            mailonderzoek["wachtrij"] = wachtrij_uit_warme_leads(pl.get("warm"))
            mailonderzoek["patronen"] = patronen_uit_advies(pl.get("advies"))
        except Exception as e:  # noqa: BLE001
            logger.warning("Mailonderzoek mislukt: %s", e)
            bronnen["Koude-mailonderzoek"] = {"ok": False, "reden": f"{type(e).__name__}: {str(e)[:120]}"}
    kn = None
    if gebruikers:
        kn = kanalen(gebruikers, eerste, klant_van_user, verwijzingen, codes, alle_weken,
                     door_mail=set(mailonderzoek["door_mail"]) if mailonderzoek else None)
    if profielen:
        ideaal = ideaal_profiel(profielen["klanten"])
        per_groep = functies_per_groep(profielen["klanten"])
    werk_per_klant = Counter(j["user_id"] for j in (jobs or []) if j.get("user_id"))
    # klanten met _uid voor de 80/20-berekening (klantprofielen verwijdert die sleutel voor het scherm)
    pareto_klanten = profielen["_intern"] if profielen else None
    par = pareto(pareto_klanten, werk_per_klant, mailonderzoek)
    adviezen = inzichten(mail=mailonderzoek, profiel=ideaal, klanten=profielen["klanten"] if profielen else None,
                         kanalen_totaal=kn, icp=profielen["icp"] if profielen else None,
                         pareto_=par, functies_groep=per_groep)
    log = []
    try:
        oud = log_laden() if bewaar else {}
        nieuw_log = log_bijwerken(oud, adviezen)
        if bewaar:
            log_opslaan(nieuw_log)
        log = log_lijst(nieuw_log)
    except Exception as e:  # noqa: BLE001
        logger.warning("Inzichtenlog niet bijgewerkt: %s", e)
        bronnen["Inzichtenlog"] = {"ok": False, "reden": f"{type(e).__name__}: {str(e)[:120]}"}
        log = log_lijst(log_bijwerken({}, adviezen))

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

    groei = None
    try:
        from backend.services import beheer_controle, ga4, groei_dashboard
        mail_alle = bron("Koude mail per week", lambda: leads_en_mail(alle_weken)) or {}
        van_klant = {i["id"] for i in items or []}
        verkopen = [a["sold_at"] for a in advertenties or [] if a.get("sold_at") and a.get("item_id") in van_klant]
        tabel_voor_groei = {
            "signups": _tel_per_week([u["aangemeld"] for u in gebruikers], alle_weken) if gebruikers else None,
            "reactie_pct": mail_alle.get("reactie_cohort"), "leads": mail_alle.get("leads_benaderd"),
            "plaatsingen": _tel_per_week([c["done_at"] for c in creates], alle_weken) if creates is not None else None,
            "verkopen": _tel_per_week(verkopen, alle_weken) if advertenties is not None and items is not None else None,
            "google_klikken": google_klikken(alle_weken),
        }
        bezoek, bezoek_site = ((ga4.bezoek_per_dag(alle_weken[0].isoformat(), date.today().isoformat(), zonder_blog=z)
                                if ga is not None else None) for z in (False, True))
        inst = groei_dashboard.lees("groei_instellingen.json", {})
        g = {k: f.result() for k, f in f_geld.items()}
        geld = None
        if subs is not None and eerste is not None and g.get("boekingen") is not None:
            prijzen = {p["id"]: p for p in g.get("prijzen") or []}
            geld = {"maanden": geld_historie.per_maand(fact, g["boekingen"], inst, nu_ts),
                    "komend": geld_historie.komend(subs, g.get("schemas") or [], prijzen, coupons, nu_ts),
                    "vertrokken": geld_historie.vertrokken(subs, eerste, nu_ts),
                    "open": geld_historie.open_posten(g.get("open"), g.get("geschillen"), subs, nu_ts)}
        groei = groei_dashboard.bouw(
            maandagen=alle_weken, gebruikers=gebruikers, items=items, jobs=jobs, subs=subs, eerste=eerste,
            klant_van_user=klant_van_user, verwijzingen=verwijzingen,
            door_mail=set(mailonderzoek["door_mail"]) if mailonderzoek else set(),
            tabel=tabel_voor_groei, bezoek_per_dag=bezoek, bezoek_site=bezoek_site, mrr_standen=_leadgen("mrr_standen"),
            act_oud=_leadgen("groei_activiteit"), geld=geld, extensie=extensie,
            apparaat_oud=_leadgen("aanmeld_apparaat"))
        groei["kanalen"] = kn
        groei["verkeer"] = ga
        groei["bronnen_stuk"] = sorted(k for k, v in bronnen.items() if not v.get("ok"))
        groei["controles"] = beheer_controle.controles(
            groei=groei, vorige=_leadgen("groei_cache"), subs=subs, facturen=f_fact.result() if f_fact else None,
            open_facturen=g.get("open"), boekingen=g.get("boekingen"), saldo=f_saldo.result() if f_saldo else None,
            abo_rijen=abo_rijen, aantal_accounts=alle_accounts, eigen=len(eigen), inst=inst, bezoek=bezoek,
            social=_leadgen("social_log"), jobs=jobs, nu=nu_ts, extensie=extensie)
    except Exception as e:  # noqa: BLE001
        logger.warning("Groeischerm mislukt: %s", e)
        bronnen["Groeischerm"] = {"ok": False, "reden": f"{type(e).__name__}: {str(e)[:120]}"}

    return {
        "groei": groei,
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
            "plaatsingen": _tel_per_week([c["done_at"] for c in creates], maandagen) if creates is not None else leeg,
            "verkopen": _tel_per_week([v["sold_at"] for v in verkocht if v.get("sold_at")], maandagen) if verkocht is not None else leeg,
        },
        "opzegredenen": [{"reden": k, "aantal": v} for k, v in redenen.most_common()] if ch else None,
        "functies": functies,
        "kanalen": kn,
        "klantprofielen": ({k: v for k, v in profielen.items() if k != "_intern"} if profielen else None),
        "onderzoek": {"mail": ({k: v for k, v in mailonderzoek.items() if k != "door_mail"} if mailonderzoek else None), "ideaal": ideaal, "functies_per_groep": per_groep,
                      "inzichten": adviezen, "pareto": par, "log": log},
        "verkeer": ga,
        "support_sinds": sp["sinds"] if sp else None,
        "bronnen": bronnen,
        "notities": [
            "MRR is zonder btw. Voorgaande weken gebruiken het bedrag van de laatste factuur van toen.",
            "Een klant telt als betalend vanaf de eerste betaalde factuur met een bedrag boven nul; een proef of 100%-korting telt niet.",
            "Aanmeldingen tellen ook klanten in proef. Betalend staat er apart bij.",
            "Herkomst is wat klanten zelf opgaven of een creatorcode; wie niets invulde staat bij 'Geen opgave'. Er wordt niets verdeeld of geraden.",
            "Supportmeldingen zijn de fouten die de klantfouten-routines vastleggen (sinds 15-11). Sinds 7-12 leggen ze veel meer vast, dus een stijging kan de routine zijn en niet meer problemen bij klanten.",
            "Automatisch delisten is voor eerdere weken geschat (delete kort nadat hetzelfde item elders verkocht werd); vanaf de eerste gemarkeerde delete is het gemeten.",
        ],
    }
