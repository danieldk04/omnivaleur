"""Eenmalig toestemming geven voor Google Ads (python 3.13). Opent de inlogpagina
en bewaart de refresh token in ~/.omnivaleur/google-ads.json."""
import http.server
import json
import secrets
import subprocess
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from backend.services import google_ads as ga

d = json.loads(ga.PAD.read_text())
staat = secrets.token_urlsafe(24)
antwoord = {}


class Ontvanger(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        q = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(self.path).query))
        if q.get("state") == staat:
            antwoord.update(q)
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write("Gelukt, je kunt dit tabblad sluiten.".encode())

    def log_message(self, *a):
        pass


server = http.server.HTTPServer(("127.0.0.1", 0), Ontvanger)
terug = f"http://127.0.0.1:{server.server_port}"
url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
    "client_id": d["client_id"], "redirect_uri": terug, "response_type": "code",
    "scope": "https://www.googleapis.com/auth/adwords", "access_type": "offline",
    "prompt": "consent", "state": staat, "login_hint": "dkresellacademy@gmail.com"})
subprocess.run(["open", "-a", "Google Chrome", url])
print("Wacht op toestemming in Chrome...", flush=True)
while not antwoord:
    server.handle_request()
if "code" not in antwoord:
    sys.exit(f"Geen toestemming: {antwoord.get('error')}")
t = ga._post(ga.TOKEN_URL, urllib.parse.urlencode({
    "code": antwoord["code"], "client_id": d["client_id"], "client_secret": d["client_secret"],
    "redirect_uri": terug, "grant_type": "authorization_code"}).encode(), {})
d["refresh_token"] = t["refresh_token"]
ga.PAD.write_text(json.dumps(d))
print("Toestemming opgeslagen.")
