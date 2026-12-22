"""Rondes van de A/B-tests: een winnaar blijft, de verliezer wordt na Daniels akkoord vervangen.

Een voorstel staat in `tests.json` onder `voorstel` ({nr, kant, naam, wat, mails, uitslag}).
Daniels besluiten staan in leadgen_opslag/test_besluiten. Niets wordt vanzelf verstuurd:
pas na "Akkoord" en daarna "Staat erin" (hij plakte de tekst in de tab Mailteksten) begint
een nieuwe ronde, en tellen alleen mails van daarna.
"""
from __future__ import annotations

from datetime import datetime, timezone

# Van welke stand mag je naar welke: een voorstel zonder akkoord kan nooit live staan.
MAG = {None: {"akkoord", "afgewezen"}, "akkoord": {"live", "afgewezen"}}


def ronde_sinds(besluiten: list[dict] | None) -> dict[str, float]:
    """Per test het moment waarop de laatste nieuwe uitdager live ging."""
    uit: dict[str, float] = {}
    for b in besluiten or []:
        if b.get("status") == "live":
            dag = datetime.fromisoformat(b["datum"]).replace(tzinfo=timezone.utc).timestamp()
            uit[b["test"]] = max(dag, uit.get(b["test"], 0))
    return uit


def besluit(besluiten: list[dict] | None, tests: list[dict], test_id: str, status: str, datum: str) -> list[dict]:
    """De nieuwe lijst besluiten, of ValueError als deze stap niet mag."""
    voorstel = next((t.get("voorstel") for t in tests if t["id"] == test_id), None)
    if not voorstel or voorstel.get("kant") not in ("a", "b"):
        raise ValueError("geen voorstel")
    lijst = [dict(b) for b in besluiten or []]
    huidig = next((b for b in lijst if b["test"] == test_id and b["nr"] == voorstel["nr"]), None)
    if status not in MAG.get(huidig and huidig["status"], set()):
        raise ValueError("stap niet toegestaan")
    if huidig is None:
        huidig = {"test": test_id, "nr": voorstel["nr"]}
        lijst.append(huidig)
    huidig.update(status=status, datum=datum, voorstel=voorstel)
    return lijst


def samenvoegen(tests: list[dict], besluiten: list[dict] | None) -> list[dict]:
    """Zoals het scherm de tests toont: live uitdagers ingevuld, open voorstel met zijn stand."""
    uit = []
    for t in tests:
        t = dict(t)
        eigen = sorted((b for b in besluiten or [] if b["test"] == t["id"]), key=lambda b: b["nr"])
        for b in eigen:
            if b["status"] == "live":
                v = b["voorstel"]
                t[v["kant"]] = {k: v[k] for k in ("naam", "wat", "mails") if k in v}
        t["lessen_rondes"] = [b["voorstel"]["uitslag"] for b in eigen
                              if b["status"] == "live" and b["voorstel"].get("uitslag")]
        v = t.pop("voorstel", None)
        if v:
            stand = next((b["status"] for b in eigen if b["nr"] == v["nr"]), "open")
            if stand in ("open", "akkoord"):
                t["voorstel"] = {**v, "stand": stand}
        uit.append(t)
    return uit
