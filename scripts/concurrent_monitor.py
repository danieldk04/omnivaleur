"""Prijsbewaking van concurrenten (Daniel, 22-12-2026, naar playbook 4 van Dev Basu).

Leest wekelijks de openbare prijspagina's van de crosslisters die klanten met ons vergelijken
en meldt wanneer de lijst met prijzen verandert (prijsverhoging, nieuw plan). Zo kunnen we
binnen een dag rustig en feitelijk reageren, zonder een alarm aan te zetten op andermans accounts.

    python3 scripts/concurrent_monitor.py            # meet, bewaar, toon wijzigingen
    python3 scripts/concurrent_monitor.py --droog    # meet en toon, bewaar niets

Alleen openbare pagina's, gewone GET-aanroep met een herkenbare user-agent, geen omzeiling:
een pagina die niet laadt wordt gemeld, niet omzeild. Staat buiten git: data/concurrenten/.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

import httpx

REPO = Path(__file__).resolve().parent.parent
MAP = REPO / "data" / "concurrenten"
STAAT = MAP / "state.json"
RAPPORT = MAP / "laatste.txt"

# naam -> (pagina's met prijzen, wat het is). Redrip toont zijn prijzen niet zonder inlog:
# daar volgen we alleen of er prijzen op de openbare pagina's verschijnen.
CONCURRENTEN = {
    "FLUF Connect": ["https://fluf.io/pricing"],
    "Crosslee": ["https://crosslee.app/"],
    "Relistly": ["https://relistly.io/pricing"],
    "Redrip": ["https://www.redrip.app/en/", "https://www.redrip.app/nl/"],
    "Vendoo": ["https://www.vendoo.co/pricing"],
    "Crosslist": ["https://crosslist.com/pricing"],
}
UA = "Mozilla/5.0 (compatible; OmnivaleurPrijscontrole/1.0; +https://omnivaleur.com)"
PRIJS = re.compile(r"(?:€|£|\$)\s?\d+(?:[.,]\d+)?|\d+(?:[.,]\d+)?\s?€")


def tekst_van(html: str) -> str:
    html = re.sub(r"<script.*?</script>|<style.*?</style>", " ", html, flags=re.S)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()


def prijzen_in(tekst: str) -> list[str]:
    """Unieke prijzen, genormaliseerd ('€ 9,99' en '€9.99' zijn gelijk), gesorteerd."""
    uit = set()
    for p in PRIJS.findall(tekst):
        p = p.replace(" ", "").replace(",", ".")
        m = re.match(r"(\d+(?:\.\d+)?)(€)$", p)
        uit.add(f"€{m.group(1)}" if m else p)
    return sorted(uit)


def vergelijk(oud: list[str] | None, nieuw: list[str]) -> dict | None:
    """None bij gelijk of bij de eerste meting; anders wat erbij kwam en wat eraf ging."""
    if oud is None or sorted(oud) == sorted(nieuw):
        return None
    return {"erbij": sorted(set(nieuw) - set(oud)), "eraf": sorted(set(oud) - set(nieuw))}


def meet() -> dict:
    uit = {}
    with httpx.Client(follow_redirects=True, timeout=25, headers={"User-Agent": UA}) as c:
        for naam, urls in CONCURRENTEN.items():
            prijzen, fout = set(), []
            for u in urls:
                try:
                    r = c.get(u)
                    if r.status_code != 200:
                        fout.append(f"{u} gaf {r.status_code}")
                        continue
                    prijzen.update(prijzen_in(tekst_van(r.text)))
                except Exception as e:  # noqa: BLE001 - melden, niet omzeilen
                    fout.append(f"{u}: {type(e).__name__}")
            uit[naam] = {"prijzen": sorted(prijzen), "fout": fout}
    return uit


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--droog", action="store_true")
    a = ap.parse_args()
    vorig = json.loads(STAAT.read_text()) if STAAT.exists() else {}
    nu = meet()
    regels, wijzigingen = [f"Prijscontrole concurrenten {date.today():%d-%m-%Y}"], 0
    for naam, d in nu.items():
        oud = (vorig.get(naam) or {}).get("prijzen")
        if d["fout"] and not d["prijzen"]:
            # pagina laadde niet: niets overschrijven, wel melden
            regels.append(f"- {naam}: NIET GELEZEN ({'; '.join(d['fout'])}); vorige stand blijft staan")
            d["prijzen"] = oud or []
            continue
        v = vergelijk(oud, d["prijzen"])
        if oud is None:
            regels.append(f"- {naam}: eerste meting, {len(d['prijzen'])} prijzen bewaard")
        elif v:
            wijzigingen += 1
            regels.append(f"- {naam}: PRIJZEN VERANDERD. Erbij {v['erbij'] or '-'}, eraf {v['eraf'] or '-'}")
        else:
            regels.append(f"- {naam}: ongewijzigd ({len(d['prijzen'])} prijzen)")
    regels.append(f"Wijzigingen: {wijzigingen}")
    tekst = "\n".join(regels)
    print(tekst)
    if not a.droog:
        MAP.mkdir(parents=True, exist_ok=True)
        STAAT.write_text(json.dumps(nu, ensure_ascii=False, indent=1))
        RAPPORT.write_text(tekst + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
