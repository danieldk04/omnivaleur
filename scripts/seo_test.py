"""
SEO-testlogboek (python 3.13), logboek in docs/seo-tests.json.

  kandidaten NAAM   stel een test- en controlegroep voor (verandert niets)
  meet              meet alle lopende tests
  toepassen NAAM    zet de nieuwe titels van de testgroep live en start de klok

kandidaten en meet hebben Search Console nodig: draai ze via de GitHub-taak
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
from backend.content import seo_test as st  # noqa: E402
from backend.database import get_db  # noqa: E402
from backend.services import search_console as gsc  # noqa: E402

LOG = ROOT / "docs" / "seo-tests.json"


def venster(begin: date, eind: date) -> dict:
    if gsc.is_configured():
        rijen = gsc.query_window(["page"], begin.isoformat(), eind.isoformat(), row_limit=2000)
    else:
        r = httpx.get("https://omnivaleur.com/api/content/zoekvenster", timeout=90, params={
            "token": settings.analytics_dashboard_token, "start": begin.isoformat(), "end": eind.isoformat()})
        r.raise_for_status()
        rijen = r.json()["pages"]
    if not rijen:
        sys.exit("Geen Search Console-cijfers gekregen.")
    return st.per_slug(rijen)


def tests() -> list[dict]:
    return json.loads(LOG.read_text()) if LOG.exists() else []


def kandidaten(naam: str) -> None:
    eind = date.today() - timedelta(days=3)
    data = venster(eind - timedelta(days=55), eind)
    leerlog = (ROOT / "docs" / "seo-leerlog.md").read_text()
    bezet = {p["slug"] for t in tests() for p in t["test"] + t["controle"]}
    rijen = get_db().table("content_pages").select("id,slug,language,translation_of,title,primary_keyword") \
        .eq("status", "published").limit(1000).execute().data
    # Recent gewijzigd (leerlog, 8 weken) en hun vertaling blijven erbuiten.
    geraakt = {r["id"] for r in rijen if r["slug"] in leerlog or r["slug"] in bezet}
    geraakt |= {r["translation_of"] for r in rijen if r["id"] in geraakt and r["translation_of"]}
    paginas = []
    for r in rijen:
        d = data.get(r["slug"])
        if r["id"] in geraakt or r["translation_of"] in geraakt or not d or d["impressions"] < 100:
            continue
        paginas.append({"slug": r["slug"], "language": r["language"], "title": r["title"],
                        "keyword": r["primary_keyword"], "impressions": d["impressions"],
                        "clicks": d["clicks"], "position": round(d["pos_som"] / d["impressions"], 1)})
    paginas = sorted((p for p in paginas if p["position"] <= 20), key=lambda p: -p["impressions"])[:60]
    test, controle = st.verdeel(paginas, naam)
    print("JSON:" + json.dumps({"naam": naam, "test": test, "controle": controle}, ensure_ascii=False))


def meet() -> None:
    lopend = [t for t in tests() if t.get("status") == "loopt"]
    if not lopend:
        print("Geen lopende tests.")
    for t in lopend:
        start = date.fromisoformat(t["start"])
        momenten = st.vensters(start, date.today())
        if not momenten:
            print(f"{t['naam']}: gestart {t['start']}, eerste meting na {start + timedelta(days=31)}.")
        for dag, (voor, na) in momenten.items():
            uit = st.meet(venster(*voor), venster(*na), [p["slug"] for p in t["test"]],
                          [p["slug"] for p in t["controle"]])
            if dag == 28:
                uit["oordeel"] = "tussenstand: " + uit["oordeel"]
            print(f"{t['naam']} dag {dag}: {json.dumps(uit, ensure_ascii=False)}")


def toepassen(naam: str) -> None:
    alle = tests()
    t = next(t for t in alle if t["naam"] == naam and t["status"] == "voorstel")
    for p in t["test"]:
        assert p.get("nieuw") and len(p["nieuw"]) <= 60, f"geen geldige nieuwe titel: {p['slug']}"
    db = get_db()
    for p in t["test"]:
        nu = db.table("content_pages").select("title").eq("slug", p["slug"]).execute().data[0]["title"]
        if nu != p["title"]:
            sys.exit(f"{p['slug']}: titel is intussen gewijzigd, voorstel eerst bijwerken")
    for p in t["test"]:
        db.table("content_pages").update({"title": p["nieuw"]}).eq("slug", p["slug"]).execute()
    t["status"], t["start"] = "loopt", date.today().isoformat()
    LOG.write_text(json.dumps(alle, ensure_ascii=False, indent=1) + "\n")
    print(f"{len(t['test'])} titels live, klok gestart.")


if __name__ == "__main__":
    wat, *rest = sys.argv[1:] or ["meet"]
    {"kandidaten": kandidaten, "meet": meet, "toepassen": toepassen}[wat](*rest)
