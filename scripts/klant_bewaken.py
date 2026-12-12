"""Eén klant live volgen (alleen lezen). Gemaakt voor Deco & Stones, 08-12-2026.

  python3.13 scripts/klant_bewaken.py USER_ID            momentopname
  python3.13 scripts/klant_bewaken.py USER_ID --volg     blijft kijken, meldt alleen veranderingen
"""
from __future__ import annotations

import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
from backend.database import fetch_all, fetch_all_in, get_admin_db  # noqa: E402

STIL_NA_MIN = 10


def stand(db, uid: str) -> dict:
    hb = db.table("extension_heartbeat").select("last_seen").eq("user_id", uid).execute().data
    stil = None
    if hb:
        gezien = datetime.fromisoformat(hb[0]["last_seen"].replace("Z", "+00:00"))
        stil = (datetime.now(timezone.utc) - gezien).total_seconds() / 60
    jobs = (db.table("jobs").select("id,platform,action,status,created_at,error:result->>error")
            .eq("user_id", uid).order("created_at", desc=True).limit(200).execute().data or [])
    items = fetch_all(lambda: db.table("items").select("id").eq("user_id", uid))
    listings = fetch_all_in(lambda: db.table("listings").select("id,item_id,platform,status"),
                            "item_id", [i["id"] for i in items]) if items else []
    return {
        "stil": stil,
        "jobs": jobs,
        "items": len(items),
        "listings": Counter(f"{l['platform']}/{l['status']}" for l in listings),
    }


def main() -> None:
    uid = sys.argv[1]
    db = get_admin_db()
    gemeld: set[str] = set()
    was_stil = False
    vorige = None
    fouten_op_rij = 0
    while True:
        try:
            s = stand(db, uid)
            fouten_op_rij = 0
        except Exception as e:  # noqa: BLE001
            fouten_op_rij += 1
            if fouten_op_rij == 5:
                print(f"BEWAKING: database 5x niet te lezen: {str(e)[:150]}", flush=True)
            time.sleep(60)
            continue
        nu = datetime.now().strftime("%H:%M")
        for j in s["jobs"]:
            if j["status"] == "error" and j["id"] not in gemeld:
                gemeld.add(j["id"])
                print(f"{nu} FOUT {j['platform']} {j['action']}: {(j.get('error') or '')[:200]}", flush=True)
            elif j["action"] != "scan" and j["status"] == "done" and j["id"] not in gemeld:
                gemeld.add(j["id"])
                print(f"{nu} GELUKT {j['platform']} {j['action']}", flush=True)
        stil = s["stil"] is not None and s["stil"] > STIL_NA_MIN
        if stil != was_stil:
            print(f"{nu} extensie " + (f"stil sinds {STIL_NA_MIN}+ minuten" if stil else "weer actief"), flush=True)
            was_stil = stil
        # Voorraad pas melden bij een grote stap, anders komt er elke tien artikelen een regel.
        beeld = (s["items"] // 100, tuple(sorted(k for k in s["listings"])))
        if beeld != vorige:
            print(f"{nu} stand: {s['items']} artikelen, {dict(s['listings'])}", flush=True)
            vorige = beeld
        if "--volg" not in sys.argv:
            return
        time.sleep(60)


if __name__ == "__main__":
    main()
