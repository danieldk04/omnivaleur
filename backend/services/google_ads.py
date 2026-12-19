"""
Echte Google-zoekvolumes uit Keyword Planner (Google Ads API, REST). Sinds
19-12-2026 met Basic-toegang op Cloud-project 997344215790; developer tokens
zijn per 9-9-2026 vervallen, de toegang hangt aan het project van de
OAuth-client.

Inloggegevens: omgevingsvariabele GOOGLE_ADS_ZOEK (JSON), anders
~/.omnivaleur/google-ads.json, met client_id, client_secret, refresh_token,
login_customer_id en customer_id. Toestemming geven: scripts/google_ads_login.py.
Zonder gegevens of bij een fout: None (onbekend), nooit 0.
"""
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://googleads.googleapis.com/v25"
TOKEN_URL = "https://oauth2.googleapis.com/token"
LANDEN = {"nl": 2528, "be": 2056, "gb": 2826, "us": 2840}
PAD = Path.home() / ".omnivaleur" / "google-ads.json"


def gegevens() -> dict:
    ruw = os.environ.get("GOOGLE_ADS_ZOEK") or (PAD.read_text() if PAD.exists() else "")
    try:
        d = json.loads(ruw)
    except ValueError:
        return {}
    nodig = ("client_id", "client_secret", "refresh_token", "login_customer_id", "customer_id")
    return d if all(d.get(k) for k in nodig) else {}


def _post(url: str, data: bytes, koppen: dict) -> dict:
    with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=koppen), timeout=45) as r:
        return json.load(r)


def zoekvolumes(woorden: list[str], landen: tuple[str, ...] = ("nl",)) -> dict[str, int | None]:
    """{woord: gemiddeld aantal Google-zoekopdrachten per maand} in de gegeven
    landen samen, alle talen. None als het niet te meten was."""
    leeg = {w: None for w in woorden}
    d = gegevens()
    if not d or not woorden:
        return leeg
    try:
        token = _post(TOKEN_URL, urllib.parse.urlencode({
            "client_id": d["client_id"], "client_secret": d["client_secret"],
            "refresh_token": d["refresh_token"], "grant_type": "refresh_token"}).encode(), {})["access_token"]
        antwoord = _post(
            f"{API}/customers/{d['customer_id']}:generateKeywordHistoricalMetrics",
            json.dumps({"keywords": woorden,
                        "geoTargetConstants": [f"geoTargetConstants/{LANDEN[x]}" for x in landen],
                        "keywordPlanNetwork": "GOOGLE_SEARCH"}).encode(),
            {"Authorization": f"Bearer {token}", "Content-Type": "application/json",
             "login-customer-id": str(d["login_customer_id"])})
    except urllib.error.HTTPError as e:
        print(f"  Google Ads mislukt: HTTP {e.code} {e.read().decode()[:400]}")
        return leeg
    except Exception as e:
        print(f"  Google Ads mislukt: {type(e).__name__}")
        return leeg
    uit = dict(leeg)
    per_tekst = {}
    for r in antwoord.get("results", []):
        v = int((r.get("keywordMetrics") or {}).get("avgMonthlySearches") or 0)
        for t in [r.get("text", "")] + (r.get("closeVariants") or []):
            per_tekst[t.lower()] = v
    for w in woorden:
        uit[w] = per_tekst.get(w.lower(), 0)
    return uit
