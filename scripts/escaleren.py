#!/usr/bin/env python3
"""Escaleren naar Daniel: alles in één belletje, ook als de Mac dichtzit.

WAAROM DIT BESTAAT (01-12-2026)
Daniel is vaak niet achter de Mac. Een routine die vastloopt of een besluit nodig
heeft, bleef dan uren liggen. Dit bestand verzamelt zulke punten in een wachtrij
en belt Daniel, maar nooit per punt: wat in dezelfde tijd binnenkomt gaat samen
in één gesprek. Zonder AI en zonder tokens: dit script telt en belt alleen.

DRIE ONDERDELEN
1. Wachtrij   `melden`: een routine of sessie zet een punt neer (met sleutel,
              zodat hetzelfde punt niet twee keer telt).
2. Waakhond   `tik` (elke 10 minuten door een LaunchAgent): kijkt of routines die
              begonnen zijn ook klaar komen, en of routines die hadden moeten
              draaien ook echt begonnen zijn. Zo niet, dan wordt dat een punt.
3. Bellen     `tik` belt als er iets "nu" is, of als een "vandaag"-punt te lang
              ligt. Eén gesprek met alle open punten. Daarna haalt `tik` het
              transcript op en zet Daniels antwoord bij de punten.

GEBRUIK
    escaleren.py melden --bron <routine> --sleutel <k> --urgentie nu|vandaag --tekst "..." [--vraag "..."]
    escaleren.py routine begin|klaar|mislukt <id> ["tekst"]   # hartslag van een routine
    escaleren.py tik [--droog]            # waakhond + bellen + antwoord ophalen
    escaleren.py status                   # wat staat er open
    escaleren.py antwoorden               # wat Daniel heeft geantwoord
    escaleren.py afhandelen <sleutel|id> ["wat je deed"]
    escaleren.py test-bel                 # één proefgesprek (zonder punten)
"""
from __future__ import annotations

import fcntl
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MAP = Path(os.environ.get("ESCALATIE_MAP") or REPO / "data" / "escalaties")
CONFIG = Path(os.environ.get("ESCALATIE_CONFIG") or Path.home() / ".omnivaleur" / "escalatie.json")
SCHEMA = REPO / "docs" / "routines" / "schema.json"

# Spelregels. Bewust streng: één te veel telefoontje kost vertrouwen.
VERZAMEL_MIN = 10        # een punt moet zo oud zijn voor het meegaat: dan komen de rest en de bijbehorende fouten mee
VANDAAG_MAX_UUR = 6      # een "vandaag"-punt dat zo lang ligt, wordt toch een belletje
MIN_TUSSEN_BELLEN_UUR = 2
MAX_PER_DAG = 3
HERHAAL_NA_MIN = 30      # niet opgenomen: pas daarna opnieuw
MAX_PUNTEN_GESPROKEN = 6
VASTLOPER_STANDAARD_MIN = 90
ACHTERSTAND_UUR = 3      # routine had moeten draaien, maar begon niet: Mac dicht of app uit


def nu() -> datetime:
    return datetime.now(timezone.utc)


def _t(s: str | None) -> datetime | None:
    try:
        return datetime.fromisoformat(s) if s else None
    except ValueError:
        return None


# ------------------------------------------------------------------ opslag
class Slot:
    """Eén script tegelijk aan de bestanden (tik, melden en routine kunnen overlappen)."""

    def __enter__(self):
        MAP.mkdir(parents=True, exist_ok=True)
        self.f = open(MAP / ".slot", "w")
        fcntl.flock(self.f, fcntl.LOCK_EX)
        return self

    def __exit__(self, *a):
        fcntl.flock(self.f, fcntl.LOCK_UN)
        self.f.close()


def _lees(naam: str, standaard):
    p = MAP / naam
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return standaard


def _schrijf(naam: str, data) -> None:
    MAP.mkdir(parents=True, exist_ok=True)
    p = MAP / naam
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False))
    tmp.replace(p)


def config() -> dict:
    try:
        return json.loads(CONFIG.read_text())
    except (OSError, ValueError):
        return {}


# ------------------------------------------------------------------ wachtrij
def melden(bron: str, sleutel: str, urgentie: str, tekst: str, vraag: str = "",
           moment: datetime | None = None) -> dict:
    """Zet een punt in de wachtrij, of tel het op bij hetzelfde open punt."""
    moment = moment or nu()
    with Slot():
        rij = _lees("wachtrij.json", [])
        for p in rij:
            if p["sleutel"] == sleutel and p["status"] in ("open", "gebeld"):
                p["aantal"] += 1
                p["laatst"] = moment.isoformat()
                p["tekst"] = tekst
                if urgentie == "nu":
                    p["urgentie"] = "nu"
                if vraag:
                    p["vraag"] = vraag
                _schrijf("wachtrij.json", rij)
                return p
        p = {"id": uuid.uuid4().hex[:8], "sleutel": sleutel, "bron": bron,
             "urgentie": "nu" if urgentie == "nu" else "vandaag", "tekst": tekst,
             "vraag": vraag, "gemeld": moment.isoformat(), "laatst": moment.isoformat(),
             "aantal": 1, "status": "open", "antwoord": "", "pogingen": 0}
        rij.append(p)
        _schrijf("wachtrij.json", rij)
        return p


def afhandelen(wie: str, wat: str = "") -> int:
    with Slot():
        rij = _lees("wachtrij.json", [])
        n = 0
        for p in rij:
            if p["status"] != "opgelost" and wie in (p["id"], p["sleutel"]):
                p["status"] = "opgelost"
                p["afgehandeld"] = nu().isoformat()
                p["afgehandeld_door"] = wat
                n += 1
        _schrijf("wachtrij.json", rij)
        return n


# ------------------------------------------------------------------ hartslag + waakhond
def routine_hartslag(wat: str, rid: str, tekst: str = "", moment: datetime | None = None) -> None:
    moment = moment or nu()
    with Slot():
        h = _lees("hartslag.json", {})
        r = h.setdefault(rid, {})
        if wat == "begin":
            r.update(begon=moment.isoformat(), status="bezig", einde=None, tekst="")
        else:
            r.update(einde=moment.isoformat(), status="klaar" if wat == "klaar" else "mislukt", tekst=tekst)
        _schrijf("hartslag.json", h)
    if wat == "mislukt":
        melden(rid, f"mislukt:{rid}", "vandaag", f"Routine {rid} meldde zelf dat hij mislukte: {tekst or 'geen reden gegeven'}", moment=moment)
    elif wat == "klaar":
        # Een eerdere vastloper of achterstand is hiermee opgelost.
        afhandelen(f"vast:{rid}", "routine is alsnog klaar")
        afhandelen(f"achter:{rid}", "routine is alsnog gedraaid")
        afhandelen(f"mislukt:{rid}", "volgende run is klaar")


def _veld(spec: str, waarde: int, laag: int, hoog: int) -> bool:
    """Eén cronveld: *, */n, a, a-b, a-b/n, en lijsten daarvan."""
    for deel in spec.split(","):
        stap = 1
        if "/" in deel:
            deel, s = deel.split("/")
            stap = int(s)
        if deel == "*":
            a, b = laag, hoog
        elif "-" in deel:
            a, b = (int(x) for x in deel.split("-"))
        else:
            a = int(deel)
            b = hoog if stap > 1 else a
        if a <= waarde <= b and (waarde - a) % stap == 0:
            return True
    return False


def cron_past(cron: str, t: datetime) -> bool:
    m, u, dag, maand, wd = cron.split()
    cron_wd = (t.isoweekday() % 7)  # zondag = 0
    dag_ok, wd_ok = _veld(dag, t.day, 1, 31), _veld(wd, cron_wd, 0, 6)
    if dag != "*" and wd != "*":
        dagdeel = dag_ok or wd_ok  # cron-regel: bij beide ingevuld geldt "of"
    else:
        dagdeel = dag_ok and wd_ok
    return (_veld(m, t.minute, 0, 59) and _veld(u, t.hour, 0, 23)
            and _veld(maand, t.month, 1, 12) and dagdeel)


def laatst_verwacht(cron: str, voor: datetime, terug_uur: int = 48) -> datetime | None:
    """De laatste geplande start vóór `voor` (lokale tijd, zoals de app plant)."""
    t = voor.astimezone().replace(second=0, microsecond=0)
    for _ in range(terug_uur * 60):
        if cron_past(cron, t):
            return t.astimezone(timezone.utc)
        t -= timedelta(minutes=1)
    return None


def waakhond(moment: datetime | None = None) -> list[str]:
    """Maak punten van vastlopers en routines die niet draaiden. Geeft de nieuwe sleutels."""
    moment = moment or nu()
    try:
        schema = json.loads(SCHEMA.read_text())
    except (OSError, ValueError):
        return []
    h = _lees("hartslag.json", {})
    nieuw = []
    for r in schema.get("routines", []):
        rid, cron = r["id"], r.get("cron")
        if not r.get("aan", True):
            continue
        hs = h.get(rid, {})
        max_min = r.get("max_minuten", VASTLOPER_STANDAARD_MIN)
        begon = _t(hs.get("begon"))
        # Vastloper: begonnen, nooit klaar, en al te lang bezig.
        if hs.get("status") == "bezig" and begon and moment - begon > timedelta(minutes=max_min):
            m = int((moment - begon).total_seconds() // 60)
            melden(rid, f"vast:{rid}", "nu",
                   f"Routine {rid} loopt al {m} minuten en is nog niet klaar (normaal hooguit {max_min}).",
                   vraag="Zal ik hem stoppen en opnieuw laten beginnen?", moment=moment)
            nieuw.append(f"vast:{rid}")
            continue
        # Achterstand: had moeten draaien, geen begin gezien.
        # Alleen routines die al eens een hartslag gaven: anders is elke routine die de
        # regel nog niet kent een vals alarm.
        if cron and r.get("bewaken", True) and hs:
            verwacht = laatst_verwacht(cron, moment)
            if verwacht and moment - verwacht > timedelta(hours=ACHTERSTAND_UUR):
                gezien = max(filter(None, [begon, _t(hs.get("einde"))]), default=None)
                if gezien is None or gezien < verwacht - timedelta(minutes=5):
                    wanneer = verwacht.astimezone().strftime("%d-%m %H:%M")
                    melden(rid, f"achter:{rid}", "vandaag",
                           f"Routine {rid} had om {wanneer} moeten draaien en is niet begonnen. Staat de Mac uit of is de app dicht?",
                           moment=moment)
                    nieuw.append(f"achter:{rid}")
    return nieuw


# ------------------------------------------------------------------ beslissen en bellen
def stil_nu(moment: datetime, cfg: dict) -> bool:
    van, tot = cfg.get("stil_van", "22:00"), cfg.get("stil_tot", "07:30")
    lt = moment.astimezone().strftime("%H:%M")
    return (lt >= van or lt < tot) if van > tot else (van <= lt < tot)


def beslis(rij: list[dict], log: list[dict], cfg: dict, moment: datetime | None = None) -> tuple[bool, str]:
    """Moet er nu gebeld worden? Geeft (ja/nee, reden)."""
    moment = moment or nu()
    open_ = [p for p in rij if p["status"] == "open"]
    if not open_:
        return False, "niets open"
    if stil_nu(moment, cfg):
        return False, "stiltetijd"
    vandaag = [g for g in log if (_t(g["tijd"]) or moment).astimezone().date() == moment.astimezone().date()]
    if len(vandaag) >= MAX_PER_DAG:
        return False, f"al {MAX_PER_DAG} keer gebeld vandaag"
    if log:
        laatste = _t(log[-1]["tijd"])
        wacht = HERHAAL_NA_MIN if log[-1].get("uitkomst") == "niet bereikt" else MIN_TUSSEN_BELLEN_UUR * 60
        if laatste and moment - laatste < timedelta(minutes=wacht):
            return False, "laatste gesprek is te kort geleden"
    dringend = [p for p in open_ if p["urgentie"] == "nu"]
    oud = [p for p in open_ if moment - _t(p["gemeld"]) > timedelta(hours=VANDAAG_MAX_UUR)]
    trigger = dringend or oud
    if not trigger:
        return False, "alleen punten voor vandaag, nog niet oud genoeg"
    # Verzamelvenster: wacht tot het oudste dringende punt even oud is, zodat de volgende fouten meekomen.
    if min(_t(p["gemeld"]) for p in trigger) > moment - timedelta(minutes=VERZAMEL_MIN):
        return False, "even wachten of er meer binnenkomt"
    return True, "dringend" if dringend else "punt ligt te lang"


def samenvatting(punten: list[dict]) -> str:
    """Eén gesproken tekst. Dringend en vragen eerst, nooit meer dan MAX_PUNTEN_GESPROKEN."""
    rang = sorted(punten, key=lambda p: (p["urgentie"] != "nu", not p["vraag"], p["gemeld"]))
    delen = []
    for i, p in enumerate(rang[:MAX_PUNTEN_GESPROKEN], 1):
        zin = p["tekst"].rstrip(".")
        if p["aantal"] > 1:
            zin += f" (dit is {p['aantal']} keer gebeurd)"
        if p["vraag"]:
            zin += f". Vraag: {p['vraag'].rstrip('?')}?"
        else:
            zin += "."
        delen.append(f"Punt {i}. {zin}")
    rest = len(rang) - MAX_PUNTEN_GESPROKEN
    if rest > 0:
        delen.append(f"Er zijn nog {rest} kleinere punten; die staan in het overzicht.")
    return " ".join(delen)


def _sleutel(cfg: dict) -> str:
    pad = Path(os.path.expanduser(cfg.get("sleutelbestand", "~/.omnivaleur/elevenlabs-convai-sleutel.txt")))
    return pad.read_text().strip()


def _http(methode: str, url: str, sleutel: str, body: dict | None = None) -> dict:
    req = urllib.request.Request(url, method=methode, headers={"xi-api-key": sleutel, "Content-Type": "application/json"},
                                 data=json.dumps(body).encode() if body is not None else None)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def bel_uit(cfg: dict, tekst: str, aantal: int, http=_http) -> str:
    """Start het gesprek. Geeft het conversation_id (dat is wat we later ophalen)."""
    sleutel = _sleutel(cfg)
    uit = http("POST", "https://api.elevenlabs.io/v1/convai/twilio/outbound-call", sleutel, {
        "agent_id": cfg["agent_id"], "agent_phone_number_id": cfg["phone_number_id"],
        "to_number": cfg["to_number"],
        "conversation_initiation_client_data": {"dynamic_variables": {"punten": tekst, "aantal": str(aantal)}}})
    if not uit.get("success", True) or not uit.get("conversation_id"):
        raise RuntimeError(f"bellen mislukt: {uit}")
    return uit["conversation_id"]


def haal_op(cfg: dict, conv_id: str, http=_http) -> dict:
    return http("GET", f"https://api.elevenlabs.io/v1/convai/conversations/{conv_id}", _sleutel(cfg))


def verwerk_gesprek(rij: list[dict], ids: list[str], gesprek: dict) -> str:
    """Zet Daniels antwoord bij de punten van dit gesprek. Geeft de uitkomst."""
    regels = [t.get("message", "") for t in gesprek.get("transcript", []) if t.get("role") == "user" and t.get("message")]
    antwoord = " ".join(regels).strip()
    # Een opgenomen voicemail of een lege lijn telt niet als gesproken.
    if len(antwoord) < 8:
        for p in rij:
            if p["id"] in ids:
                p["status"] = "open"
                p["pogingen"] += 1
        return "niet bereikt"
    for p in rij:
        if p["id"] in ids:
            p["status"] = "beantwoord"
            p["antwoord"] = antwoord
            p["beantwoord_op"] = nu().isoformat()
    return "bereikt"


def tik(droog: bool = False, moment: datetime | None = None, http=_http) -> str:
    moment = moment or nu()
    cfg = config()
    uit = []
    nieuw = waakhond(moment)
    if nieuw:
        uit.append(f"waakhond: {', '.join(nieuw)}")
    with Slot():
        rij, log = _lees("wachtrij.json", []), _lees("gesprekken.json", [])
        # 1. Loopt er een gesprek? Haal het resultaat op.
        for g in log:
            if g.get("uitkomst") == "loopt" and cfg.get("agent_id"):
                try:
                    d = haal_op(cfg, g["conversation_id"], http)
                except (urllib.error.URLError, OSError, ValueError) as e:
                    uit.append(f"ophalen mislukt: {e}")
                    continue
                if d.get("status") in ("done", "failed"):
                    g["uitkomst"] = verwerk_gesprek(rij, g["punten"], d) if d.get("status") == "done" else "niet bereikt"
                    if g["uitkomst"] == "niet bereikt" and d.get("status") == "failed":
                        for p in rij:
                            if p["id"] in g["punten"] and p["status"] == "gebeld":
                                p["status"] = "open"
                                p["pogingen"] += 1
                    uit.append(f"gesprek {g['conversation_id'][:8]}: {g['uitkomst']}")
                elif moment - _t(g["tijd"]) > timedelta(minutes=30):
                    g["uitkomst"] = "niet bereikt"
                    for p in rij:
                        if p["id"] in g["punten"] and p["status"] == "gebeld":
                            p["status"] = "open"
                    uit.append("gesprek hing al 30 minuten, als niet bereikt gezet")
        # 2. Moet er gebeld worden?
        ja, waarom = beslis(rij, log, cfg, moment)
        if any(g.get("uitkomst") == "loopt" for g in log):
            ja, waarom = False, "er loopt al een gesprek"
        if ja:
            punten = [p for p in rij if p["status"] == "open"]
            tekst = samenvatting(punten)
            if droog or not cfg.get("agent_id"):
                uit.append(("DROOG, " if droog else "NIET GECONFIGUREERD, ") + f"zou nu bellen over {len(punten)} punten ({waarom}): {tekst}")
            else:
                try:
                    cid = bel_uit(cfg, tekst, len(punten), http)
                except Exception as e:  # noqa: BLE001
                    log.append({"tijd": moment.isoformat(), "uitkomst": "niet bereikt", "fout": str(e), "punten": []})
                    uit.append(f"bellen mislukt: {e}")
                else:
                    for p in punten:
                        p["status"] = "gebeld"
                    log.append({"tijd": moment.isoformat(), "conversation_id": cid, "uitkomst": "loopt",
                                "punten": [p["id"] for p in punten]})
                    uit.append(f"gebeld over {len(punten)} punten ({waarom})")
        else:
            uit.append(f"niet gebeld: {waarom}")
        if not droog:
            _schrijf("wachtrij.json", rij)
            _schrijf("gesprekken.json", log)
    return "; ".join(uit)


# ------------------------------------------------------------------ opdrachtregel
def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    c, rest = argv[1], argv[2:]

    def opt(naam, standaard=""):
        return rest[rest.index(naam) + 1] if naam in rest else standaard

    if c == "melden":
        p = melden(opt("--bron", "onbekend"), opt("--sleutel") or uuid.uuid4().hex[:8], opt("--urgentie", "vandaag"),
                   opt("--tekst"), opt("--vraag"))
        print(f"punt {p['id']} ({p['urgentie']}), {p['aantal']}x gemeld")
    elif c == "routine" and len(rest) >= 2 and rest[0] in ("begin", "klaar", "mislukt"):
        routine_hartslag(rest[0], rest[1], " ".join(rest[2:]))
    elif c == "tik":
        print(tik(droog="--droog" in rest))
    elif c == "status":
        for p in _lees("wachtrij.json", []):
            if p["status"] != "opgelost":
                print(f"[{p['status']:10}] {p['urgentie']:7} {p['id']} {p['sleutel']}: {p['tekst']}")
        if not any(p["status"] != "opgelost" for p in _lees("wachtrij.json", [])):
            print("Niets open.")
    elif c == "antwoorden":
        gevonden = False
        for p in _lees("wachtrij.json", []):
            if p["status"] == "beantwoord":
                gevonden = True
                print(f"{p['sleutel']} ({p['id']}): {p['tekst']}\n  Daniel zei: {p['antwoord']}\n")
        if not gevonden:
            print("Geen nieuwe antwoorden.")
    elif c == "afhandelen" and rest:
        print(f"{afhandelen(rest[0], ' '.join(rest[1:]))} punt(en) afgehandeld")
    elif c == "test-bel":
        cfg = config()
        cid = bel_uit(cfg, "Dit is een proefgesprek. Zeg gewoon hallo en zeg dat het werkt.", 1)
        print("gebeld, gesprek", cid)
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
