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
    escaleren.py koppel | luister | stuur "tekst"   # Telegram: eenmalig koppelen, meeluisteren, bericht sturen
    escaleren.py test-bel                 # één proefgesprek (zonder punten)
"""
from __future__ import annotations

import fcntl
import json
import os
import re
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
                   f"Routine {rid} begon om {begon.astimezone():%H:%M}, loopt al {m} minuten en is nog niet klaar (normaal hooguit {max_min}).",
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


def kanaal(cfg: dict) -> str:
    return cfg.get("kanaal") or ("telegram" if cfg.get("telegram_chat_id") else "bellen")


def beslis(rij: list[dict], log: list[dict], cfg: dict, moment: datetime | None = None) -> tuple[bool, str]:
    """Moet er nu gebeld worden? Geeft (ja/nee, reden)."""
    moment = moment or nu()
    open_ = [p for p in rij if p["status"] == "open"]
    if not open_:
        return False, "niets open"
    if stil_nu(moment, cfg):
        return False, "stiltetijd"
    vandaag = [g for g in log if (_t(g["tijd"]) or moment).astimezone().date() == moment.astimezone().date()]
    tg = kanaal(cfg) == "telegram"
    max_dag = cfg.get("max_per_dag", 8 if tg else MAX_PER_DAG)
    min_uur = cfg.get("min_tussen_uur", 1 if tg else MIN_TUSSEN_BELLEN_UUR)
    if len(vandaag) >= max_dag:
        return False, f"al {max_dag} keer gebeld vandaag"
    if log:
        laatste = _t(log[-1]["tijd"])
        wacht = HERHAAL_NA_MIN if log[-1].get("uitkomst") == "niet bereikt" else min_uur * 60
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


def _tg(methode: str, body: dict, http=None, timeout: int = 70) -> dict:
    """Telegram-aanroep. Het token staat in ~/.omnivaleur/telegram-token.txt (nooit in git of logs)."""
    token = Path(os.path.expanduser(os.environ.get("TELEGRAM_TOKEN_BESTAND", "~/.omnivaleur/telegram-token.txt"))).read_text().strip()
    url = f"https://api.telegram.org/bot{token}/{methode}"
    if http:
        return http("POST", url, token, body)
    req = urllib.request.Request(url, method="POST", headers={"Content-Type": "application/json"}, data=json.dumps(body).encode())
    # Telegram heeft meerdere adressen en een daarvan hangt soms: kort wachten en opnieuw proberen (11:46 zat een melding vast).
    for poging in range(3 if timeout < 60 else 1):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read())
        except (urllib.error.URLError, OSError):
            if poging >= 2 or timeout >= 60:
                raise
            time.sleep(2)


def stuur(cfg: dict, tekst: str, http=None) -> int:
    """Eén bericht aan Daniel. Geeft het message_id (nodig om antwoorden te herkennen)."""
    uit = _tg("sendMessage", {"chat_id": cfg["telegram_chat_id"], "text": tekst[:4000]}, http, timeout=15)
    if not uit.get("ok"):
        raise RuntimeError(f"telegram: {uit}")
    return uit["result"]["message_id"]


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


def _pmset_batt() -> str:
    try:
        return subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True, timeout=10).stdout
    except Exception:  # noqa: BLE001
        return ""


def accu_check(cfg: dict, http=None, uitvoer: str | None = None) -> str:
    """Meldt aan Daniel als de Mac op de accu gaat, bij 30%, 15%, 5% en 1%, en als de stroom terug is.
    Waarom: met de slaapstand uit blijft de Mac draaien tot de accu leeg is, en dan hoort Daniel niets meer."""
    import re
    t = uitvoer if uitvoer is not None else _pmset_batt()
    m = re.search(r"(\d+)%", t)
    if not m or not cfg.get("telegram_chat_id"):
        return "geen accu-info"
    pct, op_accu = int(m.group(1)), "Battery Power" in t
    st = _lees("accu.json", {"op_accu": False, "gemeld": []})
    uit = ""
    if op_accu and not st["op_accu"]:
        stuur(cfg, f"Let op: de Mac draait nu op de accu ({pct}%). Ik werk door, maar ik waarschuw je bij 30%, 15%, 5% en 1%.", http)
        st["gemeld"], uit = [], "accu begonnen"
    elif not op_accu and st["op_accu"]:
        stuur(cfg, f"De stroom is terug. Accu {pct}%.", http)
        st["gemeld"], uit = [], "stroom terug"
    if op_accu:
        for drempel in (30, 15, 5, 1):
            if pct <= drempel and drempel not in st["gemeld"]:
                stuur(cfg, f"Accu nog {pct}%. " + ("Sluit hem binnen een paar uur aan de lader." if drempel == 30
                                                    else "De Mac valt straks uit en dan werkt niets meer. Sluit hem aan de lader." if drempel == 15
                                                    else "De Mac valt over enkele minuten uit. Nu aan de lader, anders stoppen alle routines."), http)
                st["gemeld"].append(drempel)
                uit = f"waarschuwing {drempel}%"
    st["op_accu"] = op_accu
    _schrijf("accu.json", st)
    return uit or "accu ok"


def dagrapport(cfg: dict, moment: datetime | None = None, http=None) -> str:
    """Eén kort bericht per dag (vanaf dagrapport_tijd, standaard 19:00): wat lukte. Stilte betekent dus ook echt 'alles goed'."""
    moment = moment or nu()
    lt = moment.astimezone()
    if kanaal(cfg) != "telegram" or not (cfg.get("dagrapport_tijd", "19:00") <= lt.strftime("%H:%M") < cfg.get("stil_van", "22:00")):
        return ""
    vandaag = lt.strftime("%Y-%m-%d")
    with Slot():
        if _lees("dagrapport.json", {}).get("datum") == vandaag:
            return ""
        h = _lees("hartslag.json", {})
        rij = [p for p in _lees("wachtrij.json", []) if p.get("status") in ("open", "gebeld")]
    klaar, fout, bezig, uitslag = [], [], [], {}
    for rid, hs in h.items():
        e = _t(hs.get("einde")) or _t(hs.get("begon"))
        if not e or e.astimezone().strftime("%Y-%m-%d") != vandaag:
            continue
        kort = rid.replace("omnivaleur-", "")
        {"klaar": klaar, "mislukt": fout}.get(hs.get("status"), bezig).append(kort)
        if hs.get("status") in ("klaar", "mislukt"):
            uitslag[kort] = (hs.get("tekst") or "").strip()[:110]
    verwacht = set()
    try:
        for r in json.loads(SCHEMA.read_text()).get("routines", []):
            if not r.get("aan", True) or not r.get("cron"):
                continue
            m = lt.replace(hour=0, minute=0, second=0, microsecond=0)
            while m <= lt:
                if cron_past(r["cron"], m):
                    verwacht.add(r["id"].replace("omnivaleur-", ""))
                    break
                m += timedelta(minutes=1)
    except (OSError, ValueError):
        pass
    stil = sorted(verwacht - set(klaar) - set(fout) - set(bezig))
    regels = [f"Dagverslag: {len(klaar)} routine(s) gelukt vandaag" + (f", {len(fout)} mislukt ({', '.join(fout)})" if fout else "") + "."]
    for k in klaar:
        regels.append(f"✔ {k}" + (f": {uitslag[k]}" if uitslag.get(k) else ""))
    for k in fout:
        regels.append(f"✖ {k}" + (f": {uitslag[k]}" if uitslag.get(k) else ""))
    if stil:
        regels.append(f"? Geen bericht ontvangen van: {', '.join(stil)}.")
    if bezig:
        regels.append(f"Nog bezig: {', '.join(bezig)}.")
    regels.append(f"Open voor jou: {len(rij)}." if rij else "Niets open voor jou.")
    try:
        accu = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True, timeout=10).stdout
        m = re.search(r"(\d+)%", accu)
        if m and "Battery Power" in accu:
            regels.append(f"Mac op accu: {m.group(1)}%.")
    except Exception:  # noqa: BLE001
        pass
    stuur(cfg, "\n".join(regels), http)
    with Slot():
        _schrijf("dagrapport.json", {"datum": vandaag})
    return "dagverslag verstuurd"


def tik(droog: bool = False, moment: datetime | None = None, http=_http) -> str:
    moment = moment or nu()
    cfg = config()
    if cfg.get("hartslag_url") and not droog and http is _http:
        try:  # dode-mansknop: een gratis dienst (bijv. healthchecks.io) meldt aan Daniel als deze ping 20 minuten uitblijft
            urllib.request.urlopen(cfg["hartslag_url"], timeout=10).read()
        except Exception:  # noqa: BLE001
            pass
    uit = []
    if not droog:
        try:
            r = accu_check(cfg, http if http is not _http else None)
            if r not in ("accu ok", "geen accu-info"):
                uit.append(r)
        except Exception as e:  # noqa: BLE001
            uit.append(f"accucheck mislukt: {type(e).__name__}")
    nieuw = waakhond(moment)
    if nieuw:
        uit.append(f"waakhond: {', '.join(nieuw)}")
    if not droog:
        try:
            r = dagrapport(cfg, moment, http if http is not _http else None)
            if r:
                uit.append(r)
        except Exception as e:  # noqa: BLE001
            uit.append(f"dagverslag mislukt: {type(e).__name__}")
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
        # 1b. Telegram-bericht dat 4 uur onbeantwoord bleef: een keer opnieuw meenemen.
        for g in log:
            if g.get("uitkomst") == "verstuurd" and moment - _t(g["tijd"]) > timedelta(hours=4):
                g["uitkomst"] = "onbeantwoord"
                for p in rij:
                    if p["id"] in g["punten"] and p["status"] == "gebeld" and p["pogingen"] < 1:
                        p["status"] = "open"
                        p["pogingen"] += 1
        # 2. Moet er gebeld worden?
        ja, waarom = beslis(rij, log, cfg, moment)
        if any(g.get("uitkomst") == "loopt" for g in log):
            ja, waarom = False, "er loopt al een gesprek"
        if ja:
            punten = [p for p in rij if p["status"] == "open"]
            tekst = samenvatting(punten)
            if kanaal(cfg) == "telegram" and not droog:
                kop = f"Hulp nodig bij {len(punten)} ding(en). Antwoord maar kort:\n\n"
                try:
                    mid = stuur(cfg, kop + tekst, http if http is not _http else None)
                except Exception as e:  # noqa: BLE001
                    uit.append(f"telegram mislukt: {e}")
                else:
                    for p in punten:
                        p["status"] = "gebeld"
                    log.append({"tijd": moment.isoformat(), "kanaal": "telegram", "message_id": mid,
                                "uitkomst": "verstuurd", "punten": [p["id"] for p in punten]})
                    uit.append(f"telegram verstuurd over {len(punten)} punten ({waarom})")
            elif droog or not cfg.get("agent_id"):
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


# ------------------------------------------------------------------ Telegram: luisteren
MAX_SESSIES_PER_DAG = 10
STIJL = "Schrijf het in simpel Nederlands voor iemand die geen programmeur is: hooguit 2 korte zinnen, geen bestandsnamen, commando's of vaktaal."


def _claude_exe() -> str | None:
    import shutil
    app = sorted((Path.home() / "Library/Application Support/Claude/claude-code").glob("*/*/claude.app/Contents/MacOS/claude"),
                 key=lambda x: [int(d) if d.isdigit() else 0 for d in x.parts[-6].split(".")])  # nieuwste versie laatst
    exe = shutil.which("claude") or (str(app[-1]) if app else str(Path.home() / ".local" / "bin" / "claude"))
    return exe if Path(exe).exists() else None


def start_sessie(opdracht: str, info: dict | None = None) -> bool:
    """Start een sessie op Daniels abonnement, via `draai`: die meldt live aan Daniel en schrijft het logboek."""
    exe = _claude_exe()
    if not exe:
        return False
    st = _lees("sessies.json", {"dag": "", "n": 0})
    vandaag = datetime.now().strftime("%Y-%m-%d")
    if st["dag"] != vandaag:
        st = {"dag": vandaag, "n": 0}
    if st["n"] >= MAX_SESSIES_PER_DAG:
        return False
    st["n"] += 1
    _schrijf("sessies.json", st)
    (MAP / "sessies").mkdir(parents=True, exist_ok=True)
    stempel = datetime.now().strftime("%Y%m%d-%H%M%S")
    pad = MAP / "sessies" / f"{stempel}.json"
    pad.write_text(json.dumps({"opdracht": opdracht, "info": info or {}, "exe": exe, "stempel": stempel}, ensure_ascii=False))
    omg = dict(os.environ)
    omg.pop("ANTHROPIC_API_KEY", None)
    with open(MAP / "sessies" / f"{stempel}.wrapper.log", "w") as uit:
        subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "draai", str(pad)], cwd=str(REPO), env=omg,
                         stdin=subprocess.DEVNULL, stdout=uit, stderr=subprocess.STDOUT, start_new_session=True)
    return True


LOG = REPO / "docs" / "escalatie-log.md"
SESSIE_MAX_MIN = 45
UPDATE_TUSSEN_SEC = 30


def _kort(tekst: str, n: int = 90) -> str:
    """Kort en zonder geheimen: lange sleutelachtige reeksen worden weggelaten."""
    import re
    t = re.sub(r"[A-Za-z0-9_\-:]{28,}", "…", " ".join(str(tekst).split()))
    return t if len(t) <= n else t[: n - 1] + "…"


def _stap(blok: dict) -> str | None:
    """Een tool-aanroep als één korte regel. Lezen en zoeken tellen niet mee."""
    naam, inp = blok.get("name", ""), blok.get("input", {}) or {}
    if naam == "Bash":
        return _kort(inp["description"], 70) if inp.get("description") else "een opdracht uitgevoerd"
    if naam in ("Edit", "Write", "NotebookEdit"):
        return "iets aangepast aan " + _kort(Path(inp.get("file_path", "")).name or "een bestand", 50)
    if naam.startswith("mcp__") and "browser" not in naam:
        return "een koppeling gebruikt"
    return None


def schrijf_logboek(info: dict, resultaat: str, gelukt: bool, stappen: int, stempel: str, push=True) -> str:
    """Eén blok in docs/escalatie-log.md, zodat Daniel, de andere ontwikkelaar en elke sessie het kunnen lezen."""
    nu_l = datetime.now()
    punten = info.get("punten") or []
    kop = punten[0]["bron"] if punten else "opdracht"
    regel = [f"\n## {nu_l:%d-%m-%Y %H:%M}: {kop}: {'gelukt' if gelukt else 'MISLUKT'}"]
    if punten:
        for p in punten:
            regel.append(f"- Aanleiding ({p['bron']}): {p['tekst']}" + (f" ({p['aantal']}x)" if p.get('aantal', 1) > 1 else ""))
    regel.append(f"- Opdracht van Daniel via Telegram: {info.get('antwoord', '')}")
    regel.append(f"- Wat de sessie deed ({stappen} acties): {_kort(resultaat, 900)}")
    regel.append(f"- Logboek van de sessie (alleen op Daniels Mac): data/escalaties/sessies/{stempel}.log")
    blok = "\n".join(regel) + "\n"
    if not LOG.exists():
        LOG.write_text("# Escalatielog\n\nElk punt dat Daniel via Telegram heeft beantwoord of opgedragen, en wat er daarna gebeurde. "
                       "Nieuwste onderaan. Geschreven door scripts/escaleren.py.\n")
    with LOG.open("a") as f:
        f.write(blok)
    if not push:
        return "niet gepusht"
    try:
        git = ["git", "-C", str(REPO)]
        subprocess.run(git + ["add", str(LOG)], check=True, capture_output=True, timeout=60)
        subprocess.run(git + ["commit", "--only", str(LOG), "-m", f"Escalatielog {nu_l:%d-%m %H:%M}: {kop}\n\n"
                              "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"], check=True, capture_output=True, timeout=60)
        subprocess.run(git + ["push", "origin", "main"], check=True, capture_output=True, timeout=120)
        return "gepusht"
    except Exception as e:  # noqa: BLE001
        return f"niet gepusht ({type(e).__name__})"


def draai(pad: str, http=None) -> int:
    """Voert de sessie uit en meldt live: start, korte voortgang (gebundeld per 30 s), eind. Dan het logboek."""
    import threading
    d = json.loads(Path(pad).read_text())
    cfg, info, stempel = config(), d.get("info", {}), d["stempel"]

    def zeg(t: str):
        try:
            stuur(cfg, t, http)
        except Exception as e:  # noqa: BLE001
            print("telegram mislukt:", e, flush=True)

    punten = info.get("punten") or []
    wat = "; ".join(_kort(p["tekst"], 90) for p in punten[:2]) or _kort(info.get("antwoord", "je opdracht"), 90)
    zeg(f"▶ Bezig met: {wat}")
    logpad = MAP / "sessies" / f"{stempel}.log"
    proc = subprocess.Popen([d["exe"], "-p", d["opdracht"], "--output-format", "stream-json", "--verbose",
                             "--dangerously-skip-permissions"], cwd=str(REPO), stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    timer = threading.Timer(SESSIE_MAX_MIN * 60, proc.kill)
    timer.start()
    buf, laatste, stappen, resultaat, fout = [], time.time(), 0, "", False
    with logpad.open("w") as log:
        for lijn in proc.stdout:
            log.write(lijn)
            log.flush()
            try:
                ev = json.loads(lijn)
            except ValueError:
                continue
            if ev.get("type") == "assistant":
                for blok in (ev.get("message", {}).get("content") or []):
                    if blok.get("type") == "tool_use":
                        r = _stap(blok)
                        if r:
                            stappen += 1
                            buf.append("• " + r)
            elif ev.get("type") == "result":
                resultaat, fout = ev.get("result") or "", bool(ev.get("is_error"))
            if buf and time.time() - laatste >= UPDATE_TUSSEN_SEC:
                zeg("\n".join(buf[:8]) + (f"\n(+{len(buf) - 8} meer)" if len(buf) > 8 else ""))
                buf, laatste = [], time.time()
    proc.wait()
    timer.cancel()
    if buf:
        zeg("\n".join(buf[:8]) + (f"\n(+{len(buf) - 8} meer)" if len(buf) > 8 else ""))
    gelukt = proc.returncode == 0 and not fout and bool(resultaat)
    if not resultaat:
        resultaat = f"geen eindbericht (stopcode {proc.returncode}); mogelijk na {SESSIE_MAX_MIN} minuten afgebroken"
    gitstand = schrijf_logboek(info, resultaat, gelukt, stappen, stempel)
    zeg(("✔ Klaar: " if gelukt else "✖ Niet gelukt: ") + _kort(resultaat, 350))
    return 0 if gelukt else 1


def verwerk_bericht(upd: dict, cfg: dict, http=None, start=start_sessie) -> str:
    """Eén bericht van Telegram. Alleen Daniels eigen chat telt, de rest wordt genegeerd."""
    m = upd.get("message") or {}
    tekst = (m.get("text") or "").strip()
    if not tekst or str(m.get("chat", {}).get("id")) != str(cfg.get("telegram_chat_id")):
        return "genegeerd"
    if tekst.lower() in ("/log", "log"):
        stuur(cfg, (LOG.read_text()[-1800:] if LOG.exists() else "Nog geen incidenten in het logboek."), http)
        return "log"
    if tekst.lower() in ("/status", "status"):
        open_ = [p for p in _lees("wachtrij.json", []) if p["status"] != "opgelost"]
        stuur(cfg, "Niets open." if not open_ else "\n".join(f"- {p['status']}: {p['tekst']}" for p in open_)[:3500], http)
        return "status"
    # Een los /woord is een commando en nooit een antwoord: "/beheer" werd op 23-12 als besluit bij 13 punten geboekt.
    if tekst.startswith("/") and len(tekst.split()) == 1:
        if tekst.lower() == "/beheer":
            stuur(cfg, "Het groeischerm: https://omnivaleur.com/beheer", http)
            return "beheer"
        stuur(cfg, "Dat commando ken ik niet. Wel: /status (wat staat er open), /log (wat is er gedaan) en /beheer (link naar het groeischerm).", http)
        return "onbekend commando"
    antw_op = (m.get("reply_to_message") or {}).get("message_id")
    # Antwoord op het social-dagbericht ("gedaan"): alleen vastleggen, geen sessie (Daniel, 03-12-2026).
    try:
        import social_dagbericht  # noqa: PLC0415
        bevestiging = social_dagbericht.noteer_gedaan(tekst, antw_op)
    except Exception:  # noqa: BLE001
        bevestiging = None
    if bevestiging:
        stuur(cfg, bevestiging, http)
        return "dagbericht"
    with Slot():
        rij, log = _lees("wachtrij.json", []), _lees("gesprekken.json", [])
        ids: list[str] = []
        for g in log:
            if g.get("message_id") and g["message_id"] == antw_op:
                ids = g["punten"]
        if not ids and not tekst.startswith("!"):
            ids = [p["id"] for p in rij if p["status"] == "gebeld"]  # losse tekst: antwoord op wat openstaat
        mijn = [p for p in rij if p["id"] in ids and p["status"] in ("gebeld", "open")]
        for p in mijn:
            p["status"] = "beantwoord"
            p["antwoord"] = tekst
            p["beantwoord_op"] = nu().isoformat()
        _schrijf("wachtrij.json", rij)
    if mijn:
        punten = "\n".join(f"- {p['sleutel']}: {p['tekst']}" for p in mijn)
        opdracht = (f"Je werkt voor Daniel aan Omnivaleur in {REPO}. Lees CLAUDE.md en docs/escalatie.md. Daniel antwoordde via Telegram "
                    f"op deze punten:\n{punten}\n\nZijn antwoord: {tekst}\n\nVoer dat uit zoals hij het zegt. Sluit elk punt met "
                    f"`python3.13 scripts/escaleren.py afhandelen <sleutel> \"wat je deed\"`. Je voortgang gaat vanzelf live naar Daniel. "
                    f"Eindig met je eindbericht. {STIJL} Noem wat het probleem was (en welke routine), wat je deed en de uitkomst, of waar je vastzit. "
                    f"Zet bij een code- of beleidswijziging ook een gedateerd blokje in docs/team-notes.md.")
    else:
        opdracht = (f"Je werkt voor Daniel aan Omnivaleur in {REPO}. Lees CLAUDE.md. Daniel stuurde via Telegram deze opdracht:\n"
                    f"{tekst.lstrip('!').strip()}\n\nVoer hem uit en werk alles bij wat CLAUDE.md vraagt. Je voortgang gaat vanzelf live naar Daniel. "
                    f"Eindig met je eindbericht. {STIJL} Noem wat je deed en de uitkomst, of waar je vastzit.")
    if not mijn and not tekst.startswith("!") and len(tekst.split()) <= 3:
        stuur(cfg, "Er staat niets open om op te antwoorden. Wil je een opdracht geven, zet dan ! voor je bericht (bijvoorbeeld !kijk naar de leads).", http)
        return "niets open"
    gestart = start(opdracht, {"antwoord": tekst.lstrip("!").strip(), "punten": [
        {"bron": p["bron"], "sleutel": p["sleutel"], "tekst": p["tekst"], "aantal": p["aantal"]} for p in mijn]})
    if not gestart:  # gestart: de sessie meldt zichzelf met "Gestart"
        try:
            stuur(cfg, "Ontvangen, maar ik kon geen sessie starten (limiet of claude niet gevonden). Het punt staat als beantwoord in de wachtrij.", http)
        except Exception:  # noqa: BLE001
            pass
    return "sessie gestart" if gestart else "sessie niet gestart"


def luister(http=None) -> None:
    """Blijft draaien (LaunchAgent met KeepAlive). Lange peiling van 50 s: in rust vrijwel geen CPU."""
    cfg = config()
    offset = _lees("telegram-offset.json", {"o": 0})["o"]
    while True:
        try:
            uit = _tg("getUpdates", {"offset": offset, "timeout": 50}, http)
            for upd in uit.get("result", []):
                offset = upd["update_id"] + 1
                _schrijf("telegram-offset.json", {"o": offset})
                try:
                    print(datetime.now().strftime("%d-%m %H:%M"), verwerk_bericht(upd, cfg or config()), flush=True)
                except Exception as e:  # noqa: BLE001
                    print("fout bij bericht:", type(e).__name__, e, flush=True)
        except Exception as e:  # noqa: BLE001
            print("peiling mislukt:", type(e).__name__, e, flush=True)
            time.sleep(30)
        cfg = config()


def koppel() -> str:
    """Eenmalig: stuur je bot een bericht en dit pakt je chat-id op en bewaart het."""
    print("Stuur nu een bericht naar je bot in Telegram (bijvoorbeeld 'hoi')...", flush=True)
    for _ in range(12):
        for upd in _tg("getUpdates", {"timeout": 50}).get("result", []):
            cid = (upd.get("message") or {}).get("chat", {}).get("id")
            if cid:
                cfg = config()
                cfg["telegram_chat_id"] = cid
                CONFIG.parent.mkdir(parents=True, exist_ok=True)
                CONFIG.write_text(json.dumps(cfg, indent=1))
                os.chmod(CONFIG, 0o600)
                stuur(cfg, "Gekoppeld. Vanaf nu krijg je hier de punten die jouw hulp nodig hebben.")
                return str(cid)
    return ""


# ------------------------------------------------------------------ opdrachtregel
def main(argv: list[str]) -> int:
    # De hulpvlag mag nooit iets doen: "melden -h" maakte een leeg punt in de wachtrij (11-12).
    if len(argv) < 2 or "-h" in argv[2:] or "--help" in argv[2:]:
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
    elif c == "draai" and rest:
        return draai(rest[0])
    elif c == "luister":
        luister()
    elif c == "koppel":
        print("gekoppeld:", koppel() or "geen bericht gezien")
    elif c == "stuur" and rest:
        stuur(config(), " ".join(rest))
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
