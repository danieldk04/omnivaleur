#!/usr/bin/env python3
"""JouwWeb-koppeling instellen en proefdraaien (service door Daniel, zie services/jouwweb_sync.py).

  koppel ADRES --user-id UUID     winkeladres aan het account hangen (leest en schrijft nog geen artikelen)
  proef --user-id UUID            leest de winkel en toont wat er zou gebeuren; schrijft NIETS
  ronde --user-id UUID --uitvoeren  één echte ronde nu (ook als de vlag JOUWWEB_KOPPELING_AAN uit staat)
  status --user-id UUID           stand van de laatste ronde
  los --user-id UUID              niet meer volgen (artikelen blijven staan)

De automatische ronde (elk uur) draait alleen als JOUWWEB_KOPPELING_AAN op de server aan staat.
Alleen voor een klant die erom gevraagd heeft en alleen NA zijn aanmelding.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.database import get_db  # noqa: E402
from backend.services import jouwweb_sync as js  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--trouwkleding", action="store_true", help="nieuwe artikelen in rubriek Trouwkleding")
    ap.add_argument("--plaats-op", default="", help="komma-lijst: marktplaats,2dehands (leeg = niet vanzelf plaatsen)")
    ap.add_argument("--alleen-titel", default=None, help="regex: alleen producten waarvan de titel past (bijv. 'tweedehands|pre-?loved')")
    ap.add_argument("opdracht", choices=["koppel", "proef", "ronde", "status", "los"])
    ap.add_argument("adres", nargs="?")
    ap.add_argument("--user-id", required=True)
    ap.add_argument("--uitvoeren", action="store_true")
    a = ap.parse_args()
    if a.opdracht == "koppel":
        if not a.adres:
            sys.exit("Geef het winkeladres op.")
        print(json.dumps(js.koppel(a.user_id, a.adres, js.CATEGORIE_TROUW if a.trouwkleding else None,
                                    [k for k in a.plaats_op.split(",") if k], a.alleen_titel), indent=2, ensure_ascii=False)[:400])
    elif a.opdracht == "proef":
        print(json.dumps(asyncio.run(js.ronde_voor(a.user_id, droog=True, negeer_vlag=True)), indent=2))
    elif a.opdracht == "ronde":
        if not a.uitvoeren:
            sys.exit("Voeg --uitvoeren toe voor een echte ronde, of gebruik 'proef'.")
        print(json.dumps(asyncio.run(js.ronde_voor(a.user_id, negeer_vlag=True)), indent=2))
    elif a.opdracht == "status":
        rij = js.lees_rij(get_db(), a.user_id)
        if not rij:
            sys.exit("Niet gekoppeld.")
        print(json.dumps({"adres": rij.get("adres"), "aan": rij.get("aan"),
                          "bekende_producten": len(rij.get("snap") or {}),
                          "met_artikel": sum(1 for e in (rij.get("snap") or {}).values() if e.get("i")),
                          "stand": rij.get("stand")}, indent=2, ensure_ascii=False))
    elif a.opdracht == "los":
        js.los(a.user_id)
        print("Niet meer gevolgd.")


if __name__ == "__main__":
    main()
