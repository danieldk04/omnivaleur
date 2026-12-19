"""
SEO-kennislogboek (python 3.13), opslag in backend/content/seo_logboek.json.

  meet               haal de metingen van de server en bewaar ze in het logboek
  bewijs             welke pagina's halen aantoonbaar te weinig klikken (verandert niets)
  toepassen ID       zet de nieuwe titels van een voorstel live en start de klok

meet en bewijs hebben het dashboardtoken nodig: draai ze via de GitHub-taak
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
    uit = []
    for r in rijen:
        d = data.get(r["slug"])
        if not d or not d["impressions"]:
            continue
        b = st.bewijs(d, kromme)
        top = [{"vraag": q, "vertoningen": i, "positie": round(p, 1)}
               for i, q, p in sorted(zoek.get(r["slug"], []), reverse=True)[:4]]
        if b["bewezen"]:
            uit.append({**r, **b, "vrij_vanaf": sk.vrij_vanaf(r["slug"], log), "zoekvragen": top})
    uit.sort(key=lambda x: x["klikken"] - x["verwacht"])
    sk.KANSEN.write_text(json.dumps({"gemeten_op": date.today().isoformat(), "paginas": uit},
                                    ensure_ascii=False, indent=1) + "\n")
    for x in uit:
        print(f"KANS {x['slug']}: {x['klikken']} van {x['verwacht']} verwachte klikken, "
              f"vrij vanaf {x['vrij_vanaf'] or 'nu'}")


def toepassen(ident: str) -> None:
    alle = sk.lees()
    w = next(w for w in alle if w["id"] == ident and w["status"] == "voorstel")
    db = get_db()
    for p in w["paginas"]:
        assert p.get("nieuw") and len(p["nieuw"]) <= 60, f"geen geldige nieuwe titel: {p['slug']}"
        nu = db.table("content_pages").select("title").eq("slug", p["slug"]).execute().data[0]["title"]
        if nu != p["oud"]:
            sys.exit(f"{p['slug']}: titel is intussen gewijzigd, voorstel eerst bijwerken")
    for p in w["paginas"]:
        db.table("content_pages").update({"title": p["nieuw"]}).eq("slug", p["slug"]).execute()
    w["status"], w["datum"] = "loopt", date.today().isoformat()
    sk.schrijf(alle)
    print(f"{len(w['paginas'])} titels live, klok gestart.")


if __name__ == "__main__":
    wat, *rest = sys.argv[1:] or ["meet"]
    {"meet": meet, "bewijs": bewijs, "toepassen": toepassen}[wat](*rest)
