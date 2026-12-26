"""De aanvulronde van de leads: OSM-filter, verse wachtrij en eerlijk stoppen.

AANLEIDING, 26-12-2026. Van 57 OSM-leads moesten er 38 weer weg (autobedrijven),
beide Serper-rondes draaiden terwijl de wachtrij al vol was, en het zoeken op
Marktplaats gaf na zo'n duizend verzoeken stil alleen nog lege pagina's.
Niets hier raakt het net, Supabase of de sheet.
"""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

REPO = Path(__file__).parent.parent
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO))
import leadgen_aanvullen as aanvullen  # noqa: E402
import leadgen_mail as lm  # noqa: E402
import leadgen_osm as osm  # noqa: E402
from scripts import leadgen_marktplaats as mp  # noqa: E402

# ---------------------------------------------------------------- OpenStreetMap

# Naam, website en shop-tag zoals ze op 26-12-2026 op de kaart stonden.
WEG = [
    ("Gallery Aaldering", "gallery-aaldering.com", "car"),
    ("Youngtimer La Haye", "youngtimerlahaye.nl", "car"),
    ("Andriessen Bedrijfswagens", "andriessenbedrijfswagens.nl", "car"),
    ("Dubbelbeek Occasion Center", "dubbelbeek.nl", "car"),
    ("Holland Cars Eindhoven", "holland-cars.nl", "car"),
    ("HOC", "hoczeeland.nl", "car"),
    ("Bloemendal & Lam", "bloemendalenlam.nl", "car_repair"),
    ("De Bumperspecialist", "bumperspecialist.com", "car_parts"),
    ("Strijker Caravans", "strijkercaravans.nl", "caravan"),
    ("Beerens Motoren", "beerensmotoren.nl", "motorcycle_repair"),
    ("Zon Witgoed", "zonwitgoed.nl", "appliance"),
    ("Vramac", "vramac.com", "wholesale"),
    ("OntmoetKRing", "pgterneuzen.nl", "charity"),
    ("Onbekend soort", "voorbeeld.nl", "clothes;furniture"),
    ("Zonder soort", "voorbeeld.nl", ""),
]
BLIJFT = [
    ("'t Ezelsoor", "ezelsoor.com", "books"),
    ("Reba", "rebaboekenmuziek.nl", "books"),
    ("Attic", "atticmaastricht.com", "clothes"),
    ("Vintage aan de Rotte", "vintagerotterdam.nl", "interior_decoration"),
    ("The Book Exchange", "bookexchange.nl", "books"),
    ("Antiquariaat De Boekenkist", "deboekenkist.nl", "books"),
    ("Tweedehands", "voorbeeld.nl", "clothes;shoes"),
]


@pytest.mark.parametrize("naam,site,soort", WEG)
def test_osm_soort_valt_af(naam, site, soort):
    assert not osm.soort_past({"shop": soort})


@pytest.mark.parametrize("naam,site,soort", BLIJFT)
def test_osm_winkel_blijft(naam, site, soort):
    assert osm.soort_past({"shop": soort})
    assert not osm.NIET.search(f"{naam} {site}")


@pytest.mark.parametrize("naam", ["Tess Cars", "Garage Brouwers", "CD Occasions", "BK Motors",
                                  "Beerens Motoren", "Strijker Caravans", "Zon Witgoed"])
def test_osm_naam_valt_af_ook_met_goede_soort(naam):
    assert osm.NIET.search(naam)


def test_osm_sitetekst():
    assert osm.verkoopt_voertuigen("Bekijk onze occasions. Bouwjaar 2019, APK tot 2027")
    # Twee vormen van hetzelfde woord zijn één signaal, en één woord is geen bewijs.
    assert not osm.verkoopt_voertuigen("Vintage caravan op de foto, wij houden van caravans")
    assert not osm.verkoopt_voertuigen("Kleding, servies en soms klein witgoed")


def _osm_ronde(monkeypatch, capsys, winkels, teksten):
    nep = SimpleNamespace(_db_lees=lambda naam, std: std)
    monkeypatch.setattr(osm.S, "_env", lambda: nep)
    monkeypatch.setattr(osm, "haal_winkels", lambda: winkels)
    monkeypatch.setattr(osm.S, "lees_site", lambda d: {
        "systeem": "", "tekst": "", "email": f"info@{d}", "zichtbaar": teksten.get(d, "")})
    monkeypatch.setattr(sys, "argv", ["leadgen_osm.py"])
    osm.main()
    return capsys.readouterr().out


def test_osm_hele_ronde(monkeypatch, capsys):
    winkels = [{"name": n, "website": s, "shop": soort, "second_hand": "only", "_land": "NL"}
               for n, s, soort in WEG + BLIJFT if s != "voorbeeld.nl"]
    winkels.append({"name": "Jansen Tweedehands", "website": "jansen-tweedehands.nl",
                    "shop": "second_hand", "_land": "NL"})
    uit = _osm_ronde(monkeypatch, capsys, winkels,
                     {"jansen-tweedehands.nl": "Onze occasions: bouwjaar 2015, met apk"})
    for naam, site, _ in WEG:
        assert site == "voorbeeld.nl" or f"  {naam} |" not in uit
    for naam, site, _ in BLIJFT:
        assert site == "voorbeeld.nl" or f"  {naam} |" in uit
    assert "Jansen Tweedehands" not in uit


# ---------------------------------------------------------------- aanvullen


@pytest.fixture
def opslag(monkeypatch, tmp_path):
    """Nagebootste Supabase onder de echte _db_lees, zodat het geheugen van
    leadgen_mail echt meedoet. Schrijven kan niet."""
    db = {"mail_state": {}, "mp_leads": [], "2dh_leads": [],
          "extra_leads": [{"email": f"a{i}@winkel.nl"} for i in range(28)]}

    def get(url, params=None, **_):
        naam = params["naam"].removeprefix("eq.")
        rij = json.loads(json.dumps([{"inhoud": db[naam]}]))
        return SimpleNamespace(raise_for_status=lambda: None, json=lambda: rij)

    import httpx
    monkeypatch.setattr(httpx, "get", get)
    monkeypatch.setattr(httpx, "post", lambda *a, **k: pytest.fail("schreef naar Supabase"))
    monkeypatch.setattr(lm, "_supabase", lambda: ("https://nep.test", "nep"))
    monkeypatch.setattr(lm, "_GELEZEN", {})
    monkeypatch.setattr(lm, "_wachtrij", lambda st, budget: lm._leads())
    for naam in ("MP_LEADS", "TWEEDEHANDS_LEADS"):
        pad = tmp_path / f"{getattr(lm, naam).stem}.json"
        pad.write_text("[]")
        monkeypatch.setattr(lm, naam, pad)
    monkeypatch.setattr(aanvullen, "_env", lambda: None)
    monkeypatch.setattr(sys, "argv", ["leadgen_aanvullen.py"])
    return db


def _stappen(monkeypatch, db, erbij, discover_code=0):
    """`erbij`: hoeveel leads het losse proces zelf in Supabase zet."""
    gedaan = []

    def stap(*args):
        gedaan.append(args[0] + (" --steden" if "--steden" in args else ""))
        n = erbij.get(gedaan[-1], 0)
        db["extra_leads"] = db["extra_leads"] + [
            {"email": f"b{len(gedaan)}x{i}@winkel.nl"} for i in range(n)]
        return discover_code if "discover" in args else 0

    monkeypatch.setattr(aanvullen, "_stap", stap)
    aanvullen.main()
    return gedaan


def test_oude_kopie_was_de_oorzaak(opslag):
    """Het bewijs: zonder vergeten ziet _db_lees de winst van een ander proces niet."""
    lm._db_lees("extra_leads", [])
    opslag["extra_leads"] = opslag["extra_leads"] + [{"email": "nieuw@winkel.nl"}]
    assert len(lm._db_lees("extra_leads", [])) == 28
    lm.vergeet_gelezen()
    assert len(lm._db_lees("extra_leads", [])) == 29


def test_geen_serper_als_osm_genoeg_gaf(opslag, monkeypatch, capsys):
    gedaan = _stappen(monkeypatch, opslag, {"scripts/leadgen_osm.py": 57})
    assert "scripts/leadgen_osm.py" in gedaan
    assert not [g for g in gedaan if "serper" in g]
    assert "wachtrij na OpenStreetMap: 85" in capsys.readouterr().out


def test_tweede_serper_ronde_alleen_als_nodig(opslag, monkeypatch):
    gedaan = _stappen(monkeypatch, opslag, {"scripts/leadgen_serper.py": 20})
    assert [g for g in gedaan if "serper" in g] == ["scripts/leadgen_serper.py"]


def test_beide_serper_rondes_als_het_dun_blijft(opslag, monkeypatch):
    gedaan = _stappen(monkeypatch, opslag, {})
    assert [g for g in gedaan if "serper" in g] == [
        "scripts/leadgen_serper.py", "scripts/leadgen_serper.py --steden"]


def test_aanvullen_meldt_knijpen(opslag, monkeypatch, capsys):
    assert aanvullen.GEKNEPEN == mp.GEKNEPEN
    _stappen(monkeypatch, opslag, {}, discover_code=mp.GEKNEPEN)
    assert "afgekapt door de site (marktplaats, 2dehands)" in capsys.readouterr().out


# ---------------------------------------------------------------- Marktplaats


class NepSite:
    """Geeft `goed` keer advertenties en daarna wat `daarna(params)` teruggeeft."""

    def __init__(self, goed, daarna):
        self.goed, self.daarna, self.gevraagd = goed, daarna, 0

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def get(self, url, params=None):
        if params.get("limit") == 1:         # subrubrieken
            return SimpleNamespace(status_code=200, json=lambda: {})
        self.gevraagd += 1
        code, n = (200, 1) if self.gevraagd <= self.goed else self.daarna(params)
        rijen = [{"sellerInformation": {"sellerId": self.gevraagd, "isVerified": True,
                                        "sellerName": "Winkel"}}] * n
        return SimpleNamespace(status_code=code, json=lambda: {"listings": rijen})


def _discover(monkeypatch, tmp_path, site):
    monkeypatch.setattr(mp, "_client", lambda: site)
    monkeypatch.setattr(mp, "OUT", tmp_path)
    monkeypatch.setattr(mp, "SELLERS", tmp_path / "sellers.json")
    # Eén werker, zodat het aantal verzoeken vaststaat.
    return mp.discover(SimpleNamespace(categories=["kleding-dames", "kleding-heren"],
                                       depth=2000, workers=1))


@pytest.mark.parametrize("code", [429, 403])
def test_discover_stopt_bij_weigering(monkeypatch, tmp_path, capsys, code):
    site = NepSite(50, lambda p: (code, 0))
    assert _discover(monkeypatch, tmp_path, site) == mp.GEKNEPEN
    uit = capsys.readouterr().out
    assert f"HTTP {code}" in uit and "GESTOPT na 51 van 334" in uit and "NIET AF" in uit
    assert site.gevraagd == 51 and "283 verzoeken niet gedaan" in uit
    assert len(json.loads((tmp_path / "sellers.json").read_text())) == 50  # vondst bewaard


def test_discover_stopt_bij_alleen_lege_paginas(monkeypatch, tmp_path, capsys):
    site = NepSite(50, lambda p: (200, 0))
    assert _discover(monkeypatch, tmp_path, site) == mp.GEKNEPEN
    uit = capsys.readouterr().out
    assert "alleen lege pagina's, ook op een volle rubriek (status 200)" in uit
    assert "200 leeg:" in uit


def test_discover_loopt_door_bij_kleine_rubriek(monkeypatch, tmp_path, capsys):
    """Voorbij het eind van een rubriek is leeg normaal; de volle rubriek antwoordt nog."""
    site = NepSite(50, lambda p: (200, 0 if p["offset"] else 1))
    assert _discover(monkeypatch, tmp_path, site) == 0
    uit = capsys.readouterr().out
    assert "GESTOPT" not in uit and "NIET AF" not in uit


def test_wacht_stopt_pas_na_reeks_serverfouten():
    w = mp.Knijpwacht(lambda: pytest.fail("geen controle nodig"))
    for _ in range(mp.FOUTEN_OP_RIJ - 1):
        w.zie(0, 503)
    w.zie(5, 200)
    w.zie(0, "ReadTimeout")
    assert not w.reden
    for _ in range(mp.FOUTEN_OP_RIJ):
        w.zie(0, 503)
    assert "503" in w.reden


def test_profiel_429_is_niet_dood():
    client = SimpleNamespace(get=lambda url: SimpleNamespace(status_code=429, text=""))
    assert mp._profile(client, 1) == (None, True)
