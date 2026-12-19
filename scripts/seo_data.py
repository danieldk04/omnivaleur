"""Echte zoekcijfers uit Bing (python 3.13).
  seo_data.py volume "vinted bundel" "bundel maken vinted" [--land nl|be|gb|us]
  seo_data.py eigen        onze zoekvragen in Bing, laatste drie maanden
Google-cijfers: Search Console en Analytics (zie docs/routines/seo-tweewekelijks.md)."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from backend.services import bing

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("wat", choices=["volume", "eigen"])
a.add_argument("woorden", nargs="*")
a.add_argument("--land", default="nl", choices=sorted(bing.TALEN))
o = a.parse_args()
if not bing.sleutel():
    sys.exit("Geen Bing-sleutel (BING_API_KEY of ~/.omnivaleur/bing-sleutel.txt).")
if o.wat == "volume":
    for w in o.woorden:
        v = bing.zoekvolume(w, o.land)
        uit = "mislukt" if v is None else v or "te weinig"
        print(f"{uit:>8}  {w}  (Bing {o.land}, per maand)")
else:
    for q in bing.eigen_zoekvragen()[:40]:
        print(f"{q['impressions']:>6} vert.  {q['clicks']:>3} klik  pos {q['position']:>5}  {q['query']}")
