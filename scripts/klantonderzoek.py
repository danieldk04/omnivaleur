#!/usr/bin/env python3
"""Klantonderzoek: wat doen de betalende klanten eigenlijk met Omnivaleur (alleen lezen).

Aanleiding (14-12-2026, Daniel): "meer tijd besteden aan begrijpen waarom deze vijftien
mensen Omnivaleur nodig hebben". Dit script legt per betalende klant vast wat hij doet, zodat
een mens (of ChatGPT in het klantonderzoek) patronen kan zoeken in plaats van te gokken.

Per klant (pseudoniem K01, K02, ...; geen e-mailadres tenzij `--met-namen`):
  plan en status, weken sinds aanmelding, of ze via een verwijslink kwamen,
  voorraad (aantal, groepen, merken, mediane prijs, inkoopprijs ingevuld ja/nee),
  import, op welke kanalen advertenties staan, verkocht (aantal, omzet, kanaal),
  opdrachten laatste 30 dagen (foutpercentage), extensie laatst gezien, laatste login.

Daarna patronen. Dit script beantwoordt WAAROM niet: dat doet een gesprek.

    python3.13 scripts/klantonderzoek.py                    # markdown naar het scherm
    python3.13 scripts/klantonderzoek.py --csv              # ook CSV in ~/.omnivaleur/klantonderzoek/
    python3.13 scripts/klantonderzoek.py --met-namen        # met e-mailadres, voor Daniels eigen opvolging
    python3.13 scripts/klantonderzoek.py --ook-opgezegd     # ook wie ooit betaalde en weg is

Zet de uitvoer ZONDER `--met-namen` in ChatGPT: er staan dan geen persoonsgegevens in.
"""
from __future__ import annotations

import argparse
import csv
import statistics
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

DAGEN_GEBRUIK = 30
ACTIEF_STATUSSEN = ("active", "past_due")


def _t(s) -> datetime | None:
    if not s:
        return None
    try:
        return datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None


def _pct(n: int, d: int) -> int | None:
    return round(100 * n / d) if d else None


def kanaalmix(sold_per_kanaal: Counter) -> str:
    totaal = sum(sold_per_kanaal.values())
    return ", ".join(f"{k} {_pct(n, totaal)}%" for k, n in sold_per_kanaal.most_common(3)) or "-"


def klant_rij(uid: str, account: dict, abo: dict, db, nu: datetime) -> dict:
    """Alles over één klant. Elke vraag is per user_id en pagineert, zodat niets stil afkapt."""
    import nieuwe_klanten as N

    items, _ = N._alle(lambda: db.table("items").select(
        "id,category,brand,price,purchase_price,created_at").eq("user_id", uid))
    adv, _ = N._alle(lambda: db.table("listings").select(
        "id,platform,status,sold_at,sold_price,items!inner(user_id)").eq("items.user_id", uid))
    kandidaten, _ = N._alle(lambda: db.table("import_candidates").select("id,platform,status")
                            .eq("user_id", uid))
    grens = (nu - timedelta(days=DAGEN_GEBRUIK)).isoformat()
    jobs, _ = N._alle(lambda: db.table("jobs").select("id,platform,action,status,created_at")
                      .eq("user_id", uid).gte("created_at", grens))
    hart = (db.table("extension_heartbeat").select("last_seen,ext_version").eq("user_id", uid)
            .limit(1).execute().data or [{}])[0]
    verw = (db.table("referrals").select("code").eq("user_id", uid).limit(1).execute().data or [{}])[0]

    aangemeld = account["aangemeld"]
    eerste_artikel = min((_t(i["created_at"]) for i in items if i.get("created_at")), default=None)
    prijzen = [float(i["price"]) for i in items if i.get("price")]
    verkocht = [a for a in adv if a.get("sold_at") or a.get("status") == "sold"]
    omzet = sum(float(a["sold_price"]) for a in verkocht if a.get("sold_price"))
    live = Counter(a["platform"] for a in adv if a["status"] in ("active", "listed", "live"))
    sold_kanaal = Counter(a["platform"] for a in verkocht)
    imp = sum(1 for k in kandidaten if k["status"] == "imported")
    jobsoort = Counter(j["action"] for j in jobs)
    fouten = sum(1 for j in jobs if j["status"] == "error")
    laatst = _t(hart.get("last_seen"))
    login = account.get("laatste_login")
    groepen = Counter(N.categoriegroep(i.get("category")) for i in items).most_common(2)

    return {
        "uid": uid, "email": account["email"],
        "plan": abo.get("plan") or "?", "status": abo.get("status") or "?",
        "weken_klant": round((nu - aangemeld).days / 7, 1) if aangemeld else None,
        "dagen_tot_artikel": round((eerste_artikel - aangemeld).total_seconds() / 86400, 1)
        if aangemeld and eerste_artikel and eerste_artikel >= aangemeld else None,
        "via_code": bool(verw.get("code")),
        "artikelen": len(items),
        "groepen": ", ".join(f"{g} {n}" for g, n in groepen) or "-",
        "merken": ", ".join(b for b, _ in Counter(i["brand"] for i in items if i.get("brand")).most_common(3)) or "-",
        "prijs_mediaan": round(statistics.median(prijzen), 2) if prijzen else None,
        "inkoop_ingevuld_pct": _pct(sum(1 for i in items if i.get("purchase_price")), len(items)),
        "import_gelukt": imp,
        "live_per_kanaal": ", ".join(f"{k} {n}" for k, n in live.most_common()) or "-",
        "aantal_kanalen_live": len(live),
        "verkocht": len(verkocht), "omzet_verkocht": round(omzet, 2),
        "verkocht_per_kanaal": kanaalmix(sold_kanaal),
        "opdrachten_30d": len(jobs), "plaatsingen_30d": jobsoort.get("create", 0),
        "verwijderingen_30d": jobsoort.get("delete", 0), "fout_pct_30d": _pct(fouten, len(jobs)),
        "extensie_dagen_stil": (nu - laatst).days if laatst else None,
        "extensie_versie": hart.get("ext_version") or "-",
        "login_dagen_geleden": (nu - login).days if login else None,
    }


def patronen(rijen: list[dict]) -> list[str]:
    """Wat de cijfers laten zien. Feiten met n erbij; geen oorzaken verzinnen."""
    n = len(rijen)
    if not n:
        return ["Geen klanten gevonden."]
    uit = [f"n = {n} betalende klanten. Verband is geen oorzaak; onder n=30 is alles richting."]
    zware = sorted(rijen, key=lambda r: -r["artikelen"])
    top3 = sum(r["artikelen"] for r in zware[:3])
    alle = sum(r["artikelen"] for r in rijen) or 1
    uit.append(f"Concentratie: de 3 grootste klanten hebben {_pct(top3, alle)}% van alle artikelen "
               f"({', '.join(r['pseudoniem'] for r in zware[:3])}).")
    uit.append("Aantal kanalen waarop een klant live staat: " + ", ".join(
        f"{k} klant(en) op {a}" for a, k in sorted(Counter(r["aantal_kanalen_live"] for r in rijen).items())) + ".")
    kanaal = Counter()
    for r in rijen:
        for stuk in r["live_per_kanaal"].split(", "):
            if stuk != "-":
                kanaal[stuk.rsplit(" ", 1)[0]] += 1
    uit.append("Klanten per kanaal (live): " + ", ".join(f"{k} {v}" for k, v in kanaal.most_common()) + ".")
    verkopers = [r for r in rijen if r["verkocht"]]
    uit.append(f"Verkopen: {len(verkopers)} van {n} klanten hebben iets verkocht via Omnivaleur-advertenties "
               f"(totaal {sum(r['verkocht'] for r in rijen)}, € {sum(r['omzet_verkocht'] for r in rijen):.0f}).")
    stil = [r for r in rijen if r["extensie_dagen_stil"] is None or r["extensie_dagen_stil"] > 7]
    uit.append(f"Slapers: {len(stil)} klant(en) met extensie langer dan 7 dagen stil of nooit gemeld "
               f"({', '.join(r['pseudoniem'] for r in stil) or '-'}); betalen ze nog uit gewoonte?")
    ingevuld = [r for r in rijen if (r["inkoop_ingevuld_pct"] or 0) >= 50]
    uit.append(f"Inkoopprijs bij >=50% van de artikelen ingevuld: {len(ingevuld)} klant(en) "
               "(wie marge bijhoudt gebruikt het als bedrijfsmiddel, niet alleen als plaatshulp).")
    imp = [r for r in rijen if r["import_gelukt"] >= 20]
    uit.append(f"Import van 20+ artikelen: {len(imp)} klant(en); de rest typt zelf in of plaatst weinig.")
    meerdere = [r for r in rijen if r["aantal_kanalen_live"] >= 3]
    uit.append(f"Op 3+ kanalen tegelijk: {len(meerdere)} klant(en) (de kernbelofte: een keer invoeren, overal live).")
    via = sum(1 for r in rijen if r["via_code"])
    uit.append(f"Via een verwijslink binnengekomen: {via} van {n}.")
    return uit


KOLOMMEN = ["pseudoniem", "plan", "status", "weken_klant", "dagen_tot_artikel", "via_code", "artikelen",
            "groepen", "merken", "prijs_mediaan", "inkoop_ingevuld_pct", "import_gelukt", "live_per_kanaal",
            "aantal_kanalen_live", "verkocht", "omzet_verkocht", "verkocht_per_kanaal", "opdrachten_30d",
            "plaatsingen_30d", "verwijderingen_30d", "fout_pct_30d", "extensie_dagen_stil",
            "extensie_versie", "login_dagen_geleden"]


def markdown(rijen: list[dict], met_namen: bool) -> str:
    kol = (["email"] if met_namen else []) + KOLOMMEN
    regels = ["# Klantonderzoek betalende klanten", "",
              "| " + " | ".join(kol) + " |", "|" + "---|" * len(kol)]
    for r in rijen:
        regels.append("| " + " | ".join("-" if r.get(k) is None else str(r.get(k)) for k in kol) + " |")
    regels += ["", "## Patronen", ""] + [f"- {p}" for p in patronen(rijen)]
    return "\n".join(regels)


def main() -> None:
    import mail_analyse as A
    import nieuwe_klanten as N

    A._omgeving_uit_env_bestand()
    ap = argparse.ArgumentParser(description="Per betalende klant wat hij doet (alleen lezen).")
    ap.add_argument("--csv", action="store_true")
    ap.add_argument("--met-namen", action="store_true")
    ap.add_argument("--ook-opgezegd", action="store_true")
    args = ap.parse_args()

    sys.path.insert(0, str(N.REPO))
    from backend.database import get_admin_db, get_db
    nu = datetime.now(timezone.utc)
    alle = N.accounts(get_admin_db())
    db = get_db()
    statussen = ACTIEF_STATUSSEN + (("canceled",) if args.ook_opgezegd else ())
    subs, _ = N._alle(lambda: db.table("subscriptions").select(
        "user_id,status,plan,stripe_subscription_id,created_at").in_("status", list(statussen)))
    betalend = [s for s in subs if s.get("stripe_subscription_id") and s["user_id"] in alle
                and not alle[s["user_id"]]["email"].lower().endswith(N.EIGEN_DOMEINEN)]
    if not betalend:
        raise SystemExit("Nul betalende klanten gelezen: dat is een kapotte meting (verkeerde sleutel?), geen lege lijst.")
    rijen = [klant_rij(s["user_id"], alle[s["user_id"]], s, db, nu) for s in betalend]
    rijen.sort(key=lambda r: -r["artikelen"])
    for i, r in enumerate(rijen, 1):
        r["pseudoniem"] = f"K{i:02d}"
    print(markdown(rijen, args.met_namen))
    if args.csv:
        uitmap = Path.home() / ".omnivaleur" / "klantonderzoek"
        uitmap.mkdir(parents=True, exist_ok=True)
        pad = uitmap / f"klanten-{nu:%Y-%m-%d}{'-met-namen' if args.met_namen else ''}.csv"
        kol = (["email"] if args.met_namen else []) + KOLOMMEN
        with open(pad, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=kol, extrasaction="ignore")
            w.writeheader()
            w.writerows(rijen)
        print(f"\nCSV: {pad}", file=sys.stderr)


if __name__ == "__main__":
    main()
