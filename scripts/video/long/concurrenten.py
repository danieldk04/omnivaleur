#!/usr/bin/env python3
"""Wat werkt er bij anderen? Zoekt per concurrentkanaal de lange video's die ver boven hun eigen normaal uitkomen (python 3.13).

  concurrenten.py meet                     alle kanalen meten en de uitschieters tonen (ongeveer 3 punten per kanaal, geen zoekopdrachten)
  concurrenten.py voeg <video-id> [...]    het kanaal achter een video gaan volgen
Een uitschieter = minstens 3 keer de middelste video van datzelfde kanaal. Zo telt een groot kanaal niet zwaarder dan een klein.
Kijk van de beste zelf de titel, thumbnail en eerste 30 seconden na en leg het patroon vast als idee: logboek.py idee "..." --bron <video-id>.
Neem het patroon over, nooit de woorden of beelden."""
import json
import re
import statistics
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from kansen import _vraag  # noqa: E402

LIJST = Path(__file__).with_name("concurrenten.json")
UIT = Path(__file__).resolve().parents[3] / "data" / "youtube" / "concurrenten-meting.json"
KEER = 3
MIN_MIDDEN = 50     # een kanaal dat normaal 9 weergaven haalt, maakt van alles een uitschieter


def seconden(duur: str) -> int:
    g = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", duur)
    return sum(int(x or 0) * y for x, y in zip(g.groups(), (86400, 3600, 60, 1))) if g else 0


def uitschieters(videos: list[dict], keer: float = KEER) -> list[dict]:
    """videos van één kanaal: weergaven, dagen, sec. Alleen lang (3 min+) en minstens 7 dagen oud; onder 8 video's is er geen normaal."""
    lang = [v for v in videos if v["sec"] >= 180 and v["dagen"] >= 7]
    if len(lang) < 8:
        return []
    midden = statistics.median(v["weergaven"] for v in lang)
    if midden < MIN_MIDDEN:
        return []
    return sorted(({**v, "keer": round(v["weergaven"] / midden, 1)} for v in lang if v["weergaven"] >= keer * midden), key=lambda v: -v["keer"])


def kanaal(k: dict) -> dict:
    nu = datetime.now(timezone.utc)
    ids = [i["contentDetails"]["videoId"] for i in _vraag("playlistItems", part="contentDetails", playlistId="UU" + k["id"][2:], maxResults=50)["items"]]
    vids = _vraag("videos", part="snippet,statistics,contentDetails", id=",".join(ids))["items"]
    rij = [{"id": v["id"], "titel": v["snippet"]["title"], "weergaven": int(v["statistics"].get("viewCount", 0)), "sec": seconden(v["contentDetails"].get("duration", "")),
            "dagen": (nu - datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))).days, "reacties": int(v["statistics"].get("commentCount", 0))} for v in vids]
    lang = [v["weergaven"] for v in rij if v["sec"] >= 180]
    return {**k, "lange_videos": len(lang), "midden": round(statistics.median(lang)) if lang else 0, "uitschieters": uitschieters(rij)}


def main() -> None:
    d = json.loads(LIJST.read_text()) if LIJST.exists() else []
    if len(sys.argv) > 2 and sys.argv[1] == "voeg":
        kan = {v["snippet"]["channelId"]: v["snippet"]["channelTitle"] for v in _vraag("videos", part="snippet", id=",".join(sys.argv[2:]))["items"]}
        d += [{"id": i, "naam": n} for i, n in kan.items() if i not in {k["id"] for k in d}]
        LIJST.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
        print(len(d), "kanalen:", ", ".join(k["naam"] for k in d))
    elif sys.argv[1:] == ["meet"]:
        def veilig(k):
            try:
                return kanaal(k)
            except (RuntimeError, OSError) as e:
                print("niet gelukt:", k["naam"], e)
        with ThreadPoolExecutor(8) as ex:
            r = [k for k in ex.map(veilig, d) if k]
        UIT.parent.mkdir(parents=True, exist_ok=True)
        UIT.write_text(json.dumps({"op": datetime.now(timezone.utc).date().isoformat(), "kanalen": r}, ensure_ascii=False, indent=1))
        for k in r:
            print(f"\n{k['naam']}: {k['lange_videos']} lange video's, midden {k['midden']} weergaven")
            for v in k["uitschieters"][:5]:
                print(f"  {v['keer']:>5}x {v['weergaven']:>8}  {v['sec'] // 60}:{v['sec'] % 60:02}  {v['dagen']:>4} d  {v['id']}  {v['titel'][:90]}")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
