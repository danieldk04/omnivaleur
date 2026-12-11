"""Een tweede poging mag niet naast het oude, ingevulde formulier komen te staan.

11-12-2026, Deco & Stones: zes artikelen dubbel op Marktplaats. De eerste
plaatsing mislukte (tabblad bleef open om af te maken), de verkoper publiceerde
opnieuw, en beide formulieren werden verstuurd. De extensieproef draait de echte
functie uit background.js in Node; de serverproef de echte complete_job-helper.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.api import jobs as J  # noqa: E402
from tests.test_vinted_titelgenoot_niet_koppelen import _DB  # noqa: E402

NODE = shutil.which("node")


def _draai(tabbladen: dict, urls: dict, job: dict) -> dict:
    if NODE is None:
        pytest.skip("node is niet geïnstalleerd")
    bron = (ROOT / "extension/background.js").read_text()
    start = bron.index("const PLAATSFORMULIER")
    eind = bron.index("async function processJob(")
    driver = f"""
const opslag = {json.dumps(tabbladen)}, urls = {json.dumps(urls)}, dicht = [];
const chrome = {{
  storage: {{ local: {{ get: async () => ({{ ...opslag }}), remove: async (k) => {{ delete opslag[k]; }} }} }},
  tabs: {{ get: async (id) => {{ if (!urls[id]) throw new Error("weg"); return {{ url: urls[id] }}; }} }},
}};
const clearJobWatchdog = () => {{}};
const sluitWerkTabblad = (id) => dicht.push(id);
{bron[start:eind]}
sluitVervangenTabbladen({json.dumps(job)}).then(() =>
  console.log(JSON.stringify({{ dicht, over: Object.keys(opslag) }})));
"""
    r = subprocess.run([NODE, "-e", driver], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout.strip().splitlines()[-1])


def _meta(item, platform="marktplaats", **extra):
    return {"jobId": "oud", "item_id": item, "platform": platform, "action": "create", **extra}


NIEUW = {"id": "nieuw", "item_id": "A", "platform": "marktplaats", "action": "create"}
FORM = "https://www.marktplaats.nl/plaats/1/23?title="


def test_oud_formulier_van_hetzelfde_artikel_gaat_dicht():
    uit = _draai({"jobtab_1": _meta("A", awaitingManualFinish=True),
                  "jobtab_2": _meta("B", awaitingManualFinish=True),
                  "jobtab_3": _meta("A", platform="2dehands")},
                 {1: FORM, 2: FORM, 3: "https://www.2dehands.be/plaats/1/23"}, NIEUW)
    assert uit == {"dicht": [1], "over": ["jobtab_2", "jobtab_3"]}


def test_tabblad_dat_ergens_anders_staat_blijft_open():
    uit = _draai({"jobtab_1": _meta("A")}, {1: "https://www.marktplaats.nl/v/x/m123-jas"}, NIEUW)
    assert uit == {"dicht": [], "over": []}


def test_verwijderen_sluit_niets():
    uit = _draai({"jobtab_1": _meta("A")}, {1: FORM}, {**NIEUW, "action": "delete"})
    assert uit == {"dicht": [], "over": ["jobtab_1"]}


def test_oude_poging_geplaatst_dan_vervalt_de_wachtende():
    basis = {"user_id": "u", "item_id": "A", "platform": "marktplaats", "action": "create"}
    db = _DB(jobs=[{**basis, "id": "oud", "status": "done"},
                   {**basis, "id": "nieuw", "status": "pending"},
                   {**basis, "id": "herplaats", "status": "pending", "scheduled_for": "2099-01-01"},
                   {**basis, "id": "2dh", "platform": "2dehands", "status": "pending"}])
    assert J._annuleer_herkansingen(db, db.tabellen["jobs"][0]) == 1
    assert [j["status"] for j in db.tabellen["jobs"]] == ["done", "cancelled", "pending", "pending"]
