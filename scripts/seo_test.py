"""
SEO-kennislogboek (python 3.13), opslag in backend/content/seo_logboek.json.

  meet               haal de metingen van de server en bewaar ze in het logboek
  bewijs             welke pagina's halen aantoonbaar te weinig klikken (verandert niets)
  bewaak             weektotalen (lange lijn) en wat er zakte sinds vorige maand/kwartaal
  toepassen ID       zet de nieuwe titels of omschrijvingen van een voorstel live

Een voorstel wijzigt titels, of met "veld": "omschrijving" per pagina alleen de
omschrijving. Eén test = één van de twee, anders weet je niet wat het deed.

meet, bewijs en bewaak hebben het dashboardtoken nodig: draai ze via de GitHub-taak
`gh workflow run seo-test.yml -f opdracht="meet"`.
"""
import json
import sys
from datetime import date, timedelta
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from backend.config import settings  # noqa: E402
from backend.content import seo_kennis as sk  # noqa: E402
from backend.content import seo_test as st  # noqa: E402
from backend.database import get_db  # noqa: E402

SITE = "https://omnivaleur.com/api/content/"


def haal(pad: str, **params) -> dict:
    r = httpx.get(SITE + pad, timeout=180, params={"token": settings.analytics_dashboard_token, **params})
    r.raise_for_status()
    return r.json()


def meet() -> None:
    nieuw = {w["id"]: w for w in haal("seo-kennis")["wijzigingen"]}
    alle = sk.lees()
    for w in alle:
        w["metingen"] = {**w.get("metingen", {}), **nieuw.get(w["id"], {}).get("metingen", {})}
        for dag, m in w["metingen"].items():
            print(f"{w['id']} dag {dag}: {json.dumps(m, ensure_ascii=False)}")
    sk.schrijf(alle)
    for les in sk.lessen(alle):
        print("LES", json.dumps(les, ensure_ascii=False))


def bewijs() -> None:
    eind = date.today() - timedelta(days=3)
    vensters = {"start": (eind - timedelta(days=89)).isoformat(), "end": eind.isoformat()}
    data = st.per_slug(haal("zoekvenster", **vensters)["pages"])
    kromme = st.ctr_kromme(data)
    zoek: dict = {}
    for r in haal("zoekvenster", dimensions="page,query", **vensters)["pages"]:
        url, vraag = r["keys"]
        zoek.setdefault(url.rstrip("/").rsplit("/", 1)[-1], []).append((r["impressions"], vraag, r["position"]))
    log = sk.lees()
    rijen = get_db().table("content_pages").select("slug,language,title,primary_keyword") \
        .eq("status", "published").limit(1000).execute().data
    uit, testbaar = [], 0
    for r in rijen:
        d = data.get(r["slug"])
        if not d or not d["impressions"]:
            continue
        b = st.bewijs(d, kromme)
        testbaar += (b["vertoningen"] >= 300 and b["klikken"] < b["verwacht"]
                     and not sk.vrij_vanaf(r["slug"], log))
        top = [{"vraag": q, "vertoningen": i, "positie": round(p, 1)}
               for i, q, p in sorted(zoek.get(r["slug"], []), reverse=True)[:4]]
        if b["bewezen"]:
            uit.append({**r, **b, "vrij_vanaf": sk.vrij_vanaf(r["slug"], log), "zoekvragen": top})
    uit.sort(key=lambda x: x["klikken"] - x["verwacht"])
    sk.KANSEN.write_text(json.dumps({"gemeten_op": date.today().isoformat(), "testbaar": testbaar, "paginas": uit},
                                    ensure_ascii=False, indent=1) + "\n")
    for x in uit:
        print(f"KANS {x['slug']}: {x['klikken']} van {x['verwacht']} verwachte klikken, "
              f"vrij vanaf {x['vrij_vanaf'] or 'nu'}")


def per_vraag(rijen: list[dict]) -> dict:
    uit: dict = {}
    for r in rijen:
        t = uit.setdefault(r["keys"][1], {"clicks": 0, "impressions": 0, "pos_som": 0.0})
        t["clicks"] += r["clicks"]
        t["impressions"] += r["impressions"]
        t["pos_som"] += r["position"] * r["impressions"]
    return uit


def bewaak(weken_terug: int = 26) -> None:
    eind = date.today() - timedelta(days=3)

    def haal_venster(tot: date, dagen: int, dimensies: str = "page") -> list[dict]:
        return haal("zoekvenster", start=(tot - timedelta(days=dagen - 1)).isoformat(),
                    end=tot.isoformat(), dimensions=dimensies)["pages"]

    oud = sk.historie()
    weken = {w["tot"]: w for w in oud["weken"]}
    zondag = eind - timedelta(days=(eind.weekday() + 1) % 7)
    for n in range(int(weken_terug)):
        tot = zondag - timedelta(weeks=n)
        if tot.isoformat() not in weken:
            totaal = st.week_totaal(st.per_slug(haal_venster(tot, 7)))
            if totaal:
                weken[tot.isoformat()] = {"tot": tot.isoformat(), **totaal}

    nu_p, nu_v = st.per_slug(haal_venster(eind, 28)), per_vraag(haal_venster(eind, 28, "page,query"))
    if not nu_p:
        sys.exit("Search Console gaf geen cijfers, niets bewaard")
    gezakt: dict = {}
    for sinds, dagen in (("maand", 28), ("kwartaal", 84)):
        toen = eind - timedelta(days=dagen)
        for soort, nu, was, minimum in (
                ("pagina", nu_p, st.per_slug(haal_venster(toen, 28)), 200),
                ("zoekwoord", nu_v, per_vraag(haal_venster(toen, 28, "page,query")), 100)):
            for d in st.dalers(nu, was, minimum)[:8]:
                gezakt.setdefault((soort, d["naam"]), {**d, "soort": soort, "sinds": sinds})
    sk.HISTORIE.write_text(json.dumps(
        {"gemeten_op": date.today().isoformat(), "weken": [weken[k] for k in sorted(weken)],
         "dalers": list(gezakt.values())}, ensure_ascii=False, indent=1) + "\n")
    for w in sorted(weken)[-6:]:
        print("WEEK", json.dumps(weken[w]))
    for d in gezakt.values():
        print("DALER", json.dumps(d, ensure_ascii=False))


def toepassen(ident: str) -> None:
    alle = sk.lees()
    w = next(w for w in alle if w["id"] == ident and w["status"] == "voorstel")
    db = get_db()
    soorten = {p.get("veld", "titel") for p in w["paginas"]}
    assert len(soorten) == 1, "één voorstel wijzigt titels óf omschrijvingen, niet allebei"
    veld = soorten.pop()
    kolom, maximum = {"titel": ("title", 60), "omschrijving": ("meta_description", 155)}[veld]
    for p in w["paginas"]:
        assert p.get("nieuw") and len(p["nieuw"]) <= maximum, f"geen geldige nieuwe {veld}: {p['slug']}"
        nu = db.table("content_pages").select(kolom).eq("slug", p["slug"]).execute().data[0][kolom]
        if nu != p["oud"]:
            sys.exit(f"{p['slug']}: {veld} is intussen gewijzigd, voorstel eerst bijwerken")
    for p in w["paginas"]:
        db.table("content_pages").update({kolom: p["nieuw"]}).eq("slug", p["slug"]).execute()
    w["status"], w["datum"] = "loopt", date.today().isoformat()
    sk.schrijf(alle)
    print(f"{len(w['paginas'])} keer {veld} live, klok gestart.")


if __name__ == "__main__":
    wat, *rest = sys.argv[1:] or ["meet"]
    {"meet": meet, "bewijs": bewijs, "bewaak": bewaak, "toepassen": toepassen}[wat](*rest)
