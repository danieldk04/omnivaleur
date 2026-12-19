"""Echte zoekcijfers uit Google Keyword Planner en Bing (python 3.13).
  seo_data.py volume "vinted bundel" "bundel maken vinted" [--land nl|be|gb|us]
  seo_data.py eigen        onze zoekvragen in Bing, laatste drie maanden
Google-cijfers: Search Console en Analytics (zie docs/routines/seo-tweewekelijks.md)."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from backend.services import bing, google_ads

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("wat", choices=["volume", "eigen"])
a.add_argument("woorden", nargs="*")
a.add_argument("--land", default="nl", choices=sorted(bing.TALEN))
o = a.parse_args()
def toon(v):
    return "onbekend" if v is None else v or "te weinig"


if o.wat == "volume":
    google = google_ads.zoekvolumes(o.woorden, (o.land,))
    print(f"{'Google':>10}{'Bing':>10}  per maand, {o.land}")
    for w in o.woorden:
        b = bing.zoekvolume(w, o.land) if bing.sleutel() else None
        print(f"{toon(google.get(w)):>10}{toon(b):>10}  {w}")
else:
    for q in bing.eigen_zoekvragen()[:40]:
        print(f"{q['impressions']:>6} vert.  {q['clicks']:>3} klik  pos {q['position']:>5}  {q['query']}")
