#!/usr/bin/env python3
"""Daniels Google Tasks lezen (alleen lezen), voor de ochtendbriefing.

    python3 scripts/google_taken.py koppel            # eenmalig: toestemming in de browser
    python3 scripts/google_taken.py overzicht         # alle lijsten: open en recent afgerond
    python3 scripts/google_taken.py overzicht --dagen 7

De OAuth-klant komt uit de .env van de oude workspace-mcp map; het token staat in
~/.omnivaleur/google-tasks-token.json. Niets hiervan komt in git.
Alleen de standaardbibliotheek, zodat een geplande run nergens van afhangt.
"""
from __future__ import annotations

import json
import os
import secrets
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

KLANT_ENV = Path.home() / "Documents/Handige Scripts Mac/Video Editor/google-workspace-mcp/.env"
TOKEN = Path(os.environ.get("OMNIVALEUR_DIR", Path.home() / ".omnivaleur")) / "google-tasks-token.json"
SCOPE = "https://www.googleapis.com/auth/tasks.readonly"
API = "https://tasks.googleapis.com/tasks/v1"


def klant() -> tuple[str, str]:
    waarden = {}
    for regel in KLANT_ENV.read_text().splitlines():
        if "=" in regel and not regel.lstrip().startswith("#"):
            k, v = regel.split("=", 1)
            waarden[k.strip().removeprefix("export ").strip()] = v.strip().strip("\"'")
    return waarden["GOOGLE_OAUTH_CLIENT_ID"], waarden["GOOGLE_OAUTH_CLIENT_SECRET"]


def _vraag(url: str, data: dict | None = None, token: str = "") -> dict:
    req = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode() if data else None)
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Google zegt {e.code}: {e.read().decode(errors='replace')[:600]}")


def koppel() -> None:
    cid, geheim = klant()
    state = secrets.token_urlsafe(16)
    uit: dict = {}

    class Vang(BaseHTTPRequestHandler):
        def do_GET(self):
            q = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(self.path).query))
            if q.get("state") == state:
                uit.update(q)
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write("Gekoppeld. Dit tabblad mag dicht.".encode())

        def log_message(self, *a):
            pass

    server = HTTPServer(("127.0.0.1", 0), Vang)
    terug = f"http://127.0.0.1:{server.server_port}"
    url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
        "client_id": cid, "redirect_uri": terug, "response_type": "code", "scope": SCOPE,
        "access_type": "offline", "prompt": "consent", "state": state,
        "login_hint": "danieldekoning66@gmail.com",
    })
    print("Open deze link en geef toestemming:\n" + url, flush=True)
    subprocess.run(["open", url], check=False)
    server.timeout = 5
    eind = datetime.now() + timedelta(minutes=20)
    while not uit and datetime.now() < eind:
        server.handle_request()
    if "code" not in uit:
        raise SystemExit("Geen toestemming ontvangen: " + uit.get("error", "tijd verstreken"))
    tok = _vraag("https://oauth2.googleapis.com/token", {
        "code": uit["code"], "client_id": cid, "client_secret": geheim,
        "redirect_uri": terug, "grant_type": "authorization_code"})
    TOKEN.parent.mkdir(parents=True, exist_ok=True)
    TOKEN.touch(mode=0o600)
    TOKEN.write_text(json.dumps({"refresh_token": tok["refresh_token"]}))
    print("Token bewaard.")


def toegang() -> str:
    if not TOKEN.exists():
        raise SystemExit("Niet gekoppeld: draai `python3 scripts/google_taken.py koppel`.")
    cid, geheim = klant()
    return _vraag("https://oauth2.googleapis.com/token", {
        "client_id": cid, "client_secret": geheim, "grant_type": "refresh_token",
        "refresh_token": json.loads(TOKEN.read_text())["refresh_token"]})["access_token"]


def _alles(pad: str, token: str, **params) -> list[dict]:
    items, pagina = [], None
    while True:
        q = dict(params, maxResults=100, **({"pageToken": pagina} if pagina else {}))
        antwoord = _vraag(f"{API}{pad}?{urllib.parse.urlencode(q)}", token=token)
        items += antwoord.get("items", [])
        pagina = antwoord.get("nextPageToken")
        if not pagina:
            return items


def indelen(taken: list[dict], vandaag: date) -> dict:
    """Verdeelt taken van een lijst. `due` is een datum zonder tijd."""
    uit: dict = {"te_laat": [], "vandaag": [], "later": [], "zonder_datum": [], "afgerond": []}
    for t in taken:
        if not t.get("title", "").strip():
            continue
        kort = {"titel": t["title"], "notitie": t.get("notes", "")[:300],
                "datum": t.get("due", "")[:10], "subtaak": bool(t.get("parent"))}
        if t.get("status") == "completed":
            kort["afgerond_op"] = t.get("completed", "")
            uit["afgerond"].append(kort)
        elif not kort["datum"]:
            kort["ongewijzigd_sinds"] = t.get("updated", "")[:10]
            uit["zonder_datum"].append(kort)
        elif kort["datum"] < vandaag.isoformat():
            uit["te_laat"].append(kort)
        elif kort["datum"] == vandaag.isoformat():
            uit["vandaag"].append(kort)
        else:
            uit["later"].append(kort)
    return uit


def overzicht(dagen: int = 2) -> dict:
    token = toegang()
    vandaag = date.today()
    sinds = (datetime.now(timezone.utc) - timedelta(days=dagen)).strftime("%Y-%m-%dT00:00:00Z")
    lijsten = {}
    for lijst in _alles("/users/@me/lists", token):
        pad = f"/lists/{lijst['id']}/tasks"
        taken = _alles(pad, token, showCompleted="false")
        taken += _alles(pad, token, showCompleted="true", showHidden="true", completedMin=sinds)
        uniek = {t["id"]: t for t in taken}
        lijsten[lijst["title"]] = indelen(list(uniek.values()), vandaag)
    return {"vandaag": vandaag.isoformat(), "afgerond_sinds": sinds[:10], "lijsten": lijsten}


def main(argv: list[str]) -> int:
    if argv[1:] == ["koppel"]:
        koppel()
    elif argv[1:2] == ["overzicht"]:
        dagen = int(argv[argv.index("--dagen") + 1]) if "--dagen" in argv else 2
        print(json.dumps(overzicht(dagen), ensure_ascii=False, indent=1))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
