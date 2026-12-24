"""Het beheerscherm controleert zichzelf (Daniel, 24-12-2026: "dat ik er voor altijd vanuit kan
gaan dat dit beheerscherm alles dekt en betrouwbaar is").

Bij elke berekening leggen we de cijfers naast een tweede, onafhankelijke bron. Klopt er iets
niet, dan staat dat bovenaan het scherm en krijgt Daniel een mail. Niet kunnen controleren is
ook geen "klopt": dat meldt het scherm apart.

Nieuw cijfer op het scherm? Voeg hier een controle toe (zie CLAUDE.md, "Het beheerscherm").
"""
from __future__ import annotations

import logging
from datetime import date, datetime, timedelta, timezone

from backend.services.trechter_tijd import EXTENSIE_SINDS

logger = logging.getLogger(__name__)

OPSLAG = "beheer_controle"
WACHT = timedelta(hours=6)      # een hapering van een bron is geen fout; pas daarna mailen
VERS = timedelta(hours=30)      # de server rekent minstens eens per dag


def _uit(naam: str, ok: bool | None, uitleg: str) -> dict:
    return {"naam": naam, "ok": ok, "uitleg": uitleg}


def _eur(cent: float) -> str:
    return "€ " + f"{cent / 100:,.2f}".replace(",", " ").replace(".", ",").replace(" ", ".")


def controles(*, groei: dict, vorige: dict | None, subs, facturen, open_facturen, boekingen, saldo,
              abo_rijen, aantal_accounts: int, eigen: int, inst: dict, bezoek, social, jobs, nu: float,
              extensie: set | None = None) -> list[dict]:
    """ok=True klopt, False klopt niet, None kon niet gecontroleerd worden."""
    uit = []
    r = groei["reeksen"]
    vandaag = datetime.fromtimestamp(nu, timezone.utc).date()

    # 1. Elke euro: facturen tegen de boekingen van Stripe, en de boekingen tegen het saldo.
    if boekingen is None or facturen is None:
        uit.append(_uit("Betalingen", None, "Stripe gaf geen boekingen of facturen."))
    else:
        geboekt = sum(b["amount"] for b in boekingen if b.get("type") in ("payment", "charge", "payment_failure_refund"))
        betaald = sum(f.get("amount_paid") or 0 for f in facturen)
        onderweg = sum(f.get("amount_due") or 0 for f in open_facturen or [])
        verschil = geboekt - betaald
        uit.append(_uit("Betalingen", -50 <= verschil <= onderweg + 50,
                        f"Facturen {_eur(betaald)}, onderweg {_eur(onderweg)}, geboekt bij Stripe {_eur(geboekt)}."))
        if saldo is None:
            uit.append(_uit("Saldo bij Stripe", None, "Saldo niet op te halen."))
        else:
            netto = sum(b.get("net") or 0 for b in boekingen)
            uit.append(_uit("Saldo bij Stripe", abs(netto - saldo) <= 100,
                            f"Alle boekingen samen {_eur(netto)}, saldo volgens Stripe {_eur(saldo)}."))

    # 2. Betalende klanten: Stripe tegen onze eigen database.
    if subs is None or abo_rijen is None:
        uit.append(_uit("Betalende klanten", None, "Stripe of de klantenlijst ontbrak."))
    else:
        stripe = {s["klant"] for s in subs if s.get("status") == "active"}
        eigen_db = {a.get("stripe_customer_id") for a in abo_rijen if a.get("status") == "active" and a.get("stripe_subscription_id")}
        los = stripe ^ eigen_db
        uit.append(_uit("Betalende klanten", not los,
                        f"Stripe {len(stripe)}, eigen database {len(eigen_db)}" + (f", {len(los)} niet gelijk." if los else ".")))
        zonder = [s for s in subs if s.get("status") == "active" and not s.get("jaar")
                  and max((t for t, _ in s.get("bedragen") or []), default=0) < nu - 45 * 86400]
        uit.append(_uit("Elke betaler heeft een factuur", not zonder,
                        f"{len(zonder)} actieve klanten zonder betaalde factuur in 45 dagen." if zonder else "Bij iedereen in de laatste 45 dagen."))

    # 3. Aanmeldingen: elk account zit in precies één week.
    geteld = sum(x or 0 for x in r["aanmeldingen"])
    uit.append(_uit("Aanmeldingen", geteld + eigen == aantal_accounts,
                    f"{geteld} in de grafiek plus {eigen} eigen accounts, {aantal_accounts} accounts in totaal."))

    # 3a. De trechter per maand: niemand dubbel of kwijt, en een latere stap is nooit groter dan de vorige.
    maanden = groei["trechter"]["maanden"]
    in_maanden = sum(m["aanmeldingen"] for m in maanden)
    krom = [m["maand"] for m in maanden if m["groot"][0] > m["artikelen"][0] or m["artikelen"][0] > m["aanmeldingen"]]
    uit.append(_uit("Trechter per maand", in_maanden + eigen == aantal_accounts and not krom,
                    f"{in_maanden} aanmeldingen verdeeld over {len(maanden)} maanden, plus {eigen} eigen accounts, {aantal_accounts} in totaal."
                    + (f" Stappen kloppen niet in {', '.join(krom)}." if krom else "")))

    # 3b. De extensiemeting tegen het werk zelf: wie iets op een marktplaats plaatste, had de extensie.
    if extensie is None or jobs is None:
        uit.append(_uit("Extensiemeting", None, "Extensie of klussen niet te lezen."))
    else:
        werkers = {j["user_id"] for j in jobs if j.get("action") == "create" and j.get("platform") in ("marktplaats", "2dehands", "vinted")
                   and str(j.get("done_at")) >= EXTENSIE_SINDS}
        mist = len(werkers - extensie)
        uit.append(_uit("Extensiemeting", not mist, f"{len(werkers)} klanten plaatsten iets, bij {mist} ontbreekt de extensie."))

    # 4. De geschiedenis mag niet ongemerkt veranderen.
    if vorige and vorige.get("rekenwijze") == groei.get("rekenwijze"):
        anders = []
        for k in ("betalers", "mrr", "actief"):
            oud = dict(zip(vorige.get("weken") or [], (vorige.get("reeksen") or {}).get(k) or []))
            for w, v in list(zip(groei["weken"], r[k]))[:-3]:
                if oud.get(w) is not None and (v is None or abs(v - oud[w]) > 0.02):
                    anders.append(f"{k} week {w}")
        uit.append(_uit("Oude weken ongewijzigd", not anders,
                        "Gelijk aan de vorige berekening." if not anders else "Veranderd: " + ", ".join(anders[:4]) + "."))

    # 5. Lopen alle meters door?
    stuk = groei.get("bronnen_stuk") or []
    uit.append(_uit("Bronnen bereikbaar", not stuk, "Alle bronnen gaven antwoord." if not stuk else "Geen antwoord: " + ", ".join(stuk) + "."))
    if bezoek is None:
        uit.append(_uit("Bezoekmeting", None, "Google Analytics niet bereikbaar."))
    else:
        drie = sum(v for d, v in bezoek.items() if d >= (vandaag - timedelta(days=3)).isoformat())
        uit.append(_uit("Bezoekmeting", drie > 0, f"{drie} bezoeken in de laatste drie dagen."))
    klik = [w for w, v in zip(groei["weken"], r["google_klikken"]) if v is not None]
    leeftijd = (vandaag - date.fromisoformat(klik[-1])).days - 6 if klik else None
    uit.append(_uit("Google-klikken", leeftijd is not None and leeftijd <= 21,
                    "Nog geen cijfers." if leeftijd is None else f"Laatste week is {leeftijd} dagen oud (maandag bijgewerkt)."))
    recent = datetime.fromtimestamp(nu, timezone.utc) - timedelta(hours=48)
    uit.append(_uit("Klantactiviteit", None if jobs is None else any(str(j.get("done_at")) >= recent.isoformat()[:19] for j in jobs[-5000:]),
                    "Klussen van klanten in de laatste 48 uur."))
    if not social or not social.get("bijgewerkt"):
        uit.append(_uit("Sociale rondes", None, "Nog niets doorgegeven."))
    else:
        t = datetime.fromisoformat(str(social["bijgewerkt"]).replace("Z", "+00:00"))
        t = t if t.tzinfo else t.replace(tzinfo=timezone.utc)
        uren = (nu - t.timestamp()) / 3600
        uit.append(_uit("Sociale rondes", uren <= 48, f"Laatste stand is {uren:.0f} uur oud."))
    peil = inst.get("kosten_peildatum")
    oud = (vandaag - date.fromisoformat(peil)).days if peil else 999
    uit.append(_uit("Vaste kosten", oud <= 40, f"Gemeten {oud} dagen geleden."))
    return uit


def te_melden(oud: dict, lijst: list[dict], nu: datetime) -> tuple[dict, list[dict]]:
    """Wat er nu gemaild moet worden: alles wat langer dan zes uur niet klopt, één keer per
    periode. Klopt het weer, dan begint de telling opnieuw."""
    nieuw, melden = {}, []
    for c in lijst:
        if c["ok"] is True:
            continue
        st = dict(oud.get(c["naam"]) or {"sinds": nu.isoformat(), "gemeld": False})
        if not st["gemeld"] and nu - datetime.fromisoformat(st["sinds"]) >= WACHT:
            st["gemeld"] = True
            melden.append(c)
        nieuw[c["naam"]] = st
    return nieuw, melden


def bewaak() -> int:
    """Elk uur vanaf de server: klopt het laatst berekende scherm nog, en is het vers?"""
    from backend.services import betaalsignalen as b
    from backend.services.week_dashboard import _db
    db = _db()
    stand, cache = b._lees(db, OPSLAG), b._lees(db, "groei_cache")
    if stand is None or cache is None:
        return 0
    nu = datetime.now(timezone.utc)
    lijst = list(cache.get("controles") or [])
    try:
        oud = nu - datetime.fromisoformat(cache["tijd"])
    except (KeyError, ValueError):
        oud = VERS * 2
    lijst.append(_uit("Scherm is vers", oud <= VERS, f"Laatst berekend {oud.total_seconds() / 3600:.0f} uur geleden."))
    nieuw, melden = te_melden(stand, lijst, nu)
    if melden:
        tekst = "Op het beheerscherm klopt iets al langer dan zes uur niet:\n\n" + "\n".join(
            f"- {c['naam']}: {c['uitleg']}" for c in melden) + "\n\nhttps://omnivaleur.com/beheer\n"
        b._meld(db, OPSLAG, stand, nieuw, "Beheerscherm: " + ", ".join(c["naam"] for c in melden), tekst)
    elif nieuw != stand:
        b._schrijf(db, OPSLAG, nieuw)
    return len(melden)
