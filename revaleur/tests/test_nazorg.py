"""Revaleur na de betaling: verzonden, bezorgd, retour, terugbetalen, contact, beheer (wat Shopify eerst deed)."""
import asyncio
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from revaleur.shop_api import mail, nazorg


class _Q:
    def __init__(self, db, t):
        self.db, self.t, self.op, self.filt, self.payload = db, t, "select", [], None

    def select(self, *_): self.op = "select"; return self
    def insert(self, p): self.op, self.payload = "insert", p; return self
    def update(self, p): self.op, self.payload = "update", p; return self
    def eq(self, k, v): self.filt.append(lambda r: r.get(k) == v); return self
    def is_(self, k, v): self.filt.append(lambda r: r.get(k) is None); return self
    def gte(self, k, v): self.filt.append(lambda r: str(r.get(k)) >= str(v)); return self
    def order(self, *a, **k): return self
    def limit(self, *_): return self

    def execute(self):
        rijen = self.db.t.setdefault(self.t, [])
        if self.op == "select":
            return SimpleNamespace(data=[dict(r) for r in rijen if all(f(r) for f in self.filt)])
        if self.op == "insert":
            rij = {"id": f"{self.t}-{len(rijen) + 1}", "nummer": len(rijen) + 1, "status": "aangevraagd", **self.payload}
            rijen.append(rij)
            return SimpleNamespace(data=[dict(rij)])
        for r in rijen:
            if all(f(r) for f in self.filt): r.update(self.payload)
        return SimpleNamespace(data=[])


class FakeDb:
    def __init__(self):
        nu = datetime.now(timezone.utc)
        self.t = {"bestellingen": [{
            "id": "b1", "nummer": 7, "stripe_sessie": "cs_1", "payment_intent": "pi_1", "email": "Klant@Voorbeeld.nl",
            "naam": "Sanne de Vries", "taal": "nl", "status": "betaald", "betaald_op": nu.isoformat(),
            "adres": {"line1": "Straat 1", "postal_code": "1234 AB", "city": "Utrecht", "country": "NL"}, "land": "NL",
            "artikelen": [{"product_id": "p1", "sku": "11", "titel": "Trui", "prijs": 40.0},
                          {"product_id": "p2", "sku": "12", "titel": "Polo", "prijs": 20.0}],
            "subtotaal": 60.0, "verzendkosten": 3.95, "totaal": 63.95, "terugbetaald": 0}], "retouren": []}

    def table(self, t): return _Q(self, t)


@pytest.fixture
def omgeving(monkeypatch):
    db = FakeDb()
    mails, refunds = [], []
    monkeypatch.setattr(nazorg, "get_db", lambda: db)
    monkeypatch.setattr(mail, "stuur", lambda aan, o, t, antwoord_naar=None: mails.append((aan, o, t)))
    monkeypatch.setattr(nazorg.stripe.Refund, "create", staticmethod(lambda **kw: refunds.append(kw)))
    monkeypatch.setattr(nazorg.settings, "koppeling_geheim", "geheim")
    monkeypatch.setattr(nazorg.settings, "beheer_sleutel", "")
    return SimpleNamespace(db=db, mails=mails, refunds=refunds, sleutel=nazorg.beheer_sleutel())


def run(c):
    return asyncio.run(c)


def test_verzonden_mailt_klant_met_postnl_link_en_maar_een_keer(omgeving):
    b = omgeving.db.t["bestellingen"][0]
    run(nazorg.beheer_verzonden("b1", nazorg.VerzondenIn(track_trace="3SABC123", vervoerder="postnl"), omgeving.sleutel))
    assert b["status"] == "verzonden" and b["mail_verzonden_op"]
    aan, onderwerp, tekst = omgeving.mails[0]
    assert aan == "Klant@Voorbeeld.nl" and "onderweg" in onderwerp
    assert "https://jouw.postnl.nl/track-and-trace/3SABC123-NL-1234AB" in tekst and "sorry" not in tekst.lower()
    run(nazorg.beheer_verzonden("b1", nazorg.VerzondenIn(track_trace="3SABC123"), omgeving.sleutel))
    assert len(omgeving.mails) == 1


def test_beheer_zonder_juiste_sleutel_geweigerd(omgeving):
    with pytest.raises(HTTPException) as e:
        run(nazorg.beheer_bestellingen("fout"))
    assert e.value.status_code == 401
    assert len(run(nazorg.beheer_bestellingen(omgeving.sleutel))["bestellingen"]) == 1


def test_postnl_bezorgd_zet_afgeleverd_en_mailt_retourlink(omgeving, monkeypatch):
    b = omgeving.db.t["bestellingen"][0]
    b.update(status="verzonden", track_trace="3SABC123", vervoerder="postnl", verzonden_op=datetime.now(timezone.utc).isoformat())
    monkeypatch.setattr(nazorg, "postnl_bezorgd", lambda b: True)
    assert nazorg.volg_bezorging_een_keer() == 1
    assert b["status"] == "afgeleverd" and b["afgeleverd_op"]
    assert "bezorgd" in omgeving.mails[0][1] and "/nl/pages/returns" in omgeving.mails[0][2]
    assert nazorg.volg_bezorging_een_keer() == 0


def test_postnl_antwoord_herkennen(monkeypatch):
    antwoord = {"colli": {"3SABC": {"statusPhase": {"index": 4, "message": "Pakket is bezorgd"}}}}
    monkeypatch.setattr(nazorg.httpx, "get", lambda *a, **k: SimpleNamespace(status_code=200, json=lambda: antwoord))
    assert nazorg.postnl_bezorgd({"track_trace": "3SABC", "adres": {"country": "NL", "postal_code": "1234 AB"}})
    antwoord["colli"]["3SABC"]["statusPhase"] = {"index": 3, "message": "Pakket is onderweg"}
    assert not nazorg.postnl_bezorgd({"track_trace": "3SABC", "adres": {"country": "NL", "postal_code": "1234 AB"}})


def test_klant_status_vraagt_juist_email(omgeving):
    with pytest.raises(HTTPException):
        run(nazorg.bestelling_status(nazorg.KlantIn(nummer="7", email="ander@x.nl")))
    s = run(nazorg.bestelling_status(nazorg.KlantIn(nummer="#7", email=" klant@voorbeeld.nl ")))
    assert s["status"] == "betaald" and s["retour_open"] and all(a["retour_mogelijk"] for a in s["artikelen"])


def test_retour_aanvragen_ontvangen_en_terugbetalen(omgeving):
    r = run(nazorg.retour_aanvragen(nazorg.RetourIn(nummer="7", email="klant@voorbeeld.nl", product_ids=["p1", "x"], reden="te klein")))
    assert r["ok"] and omgeving.db.t["retouren"][0]["product_ids"] == ["p1"]
    klant, daniel = omgeving.mails
    assert "Kleine Melanen 5" in klant[2] and "R1" in klant[2] and daniel[0] == nazorg.settings.mail_antwoord
    # hetzelfde artikel kan niet nog eens
    with pytest.raises(HTTPException):
        run(nazorg.retour_aanvragen(nazorg.RetourIn(nummer="7", email="klant@voorbeeld.nl", product_ids=["p1"])))
    uit = run(nazorg.beheer_retour_ontvangen("retouren-1", omgeving.sleutel))
    assert uit["bedrag"] == 40.0 and omgeving.refunds[0]["amount"] == 4000 and omgeving.refunds[0]["payment_intent"] == "pi_1"
    b = omgeving.db.t["bestellingen"][0]
    assert b["status"] == "deels_terugbetaald" and b["terugbetaald"] == 40.0
    assert "terugbetaling" in omgeving.mails[-1][1].lower()
    # tweede retour maakt de bestelling compleet: verzendkosten gaan mee terug
    run(nazorg.retour_aanvragen(nazorg.RetourIn(nummer="7", email="klant@voorbeeld.nl", product_ids=["p2"])))
    uit = run(nazorg.beheer_retour_ontvangen("retouren-2", omgeving.sleutel))
    assert uit["bedrag"] == 23.95 and b["status"] == "terugbetaald"


def test_retour_na_termijn_geweigerd(omgeving):
    b = omgeving.db.t["bestellingen"][0]
    b["afgeleverd_op"] = (datetime.now(timezone.utc) - timedelta(days=15)).isoformat()
    with pytest.raises(HTTPException) as e:
        run(nazorg.retour_aanvragen(nazorg.RetourIn(nummer="7", email="klant@voorbeeld.nl", product_ids=["p1"])))
    assert e.value.status_code == 409


def test_terugbetalen_niet_meer_dan_betaald(omgeving):
    with pytest.raises(HTTPException):
        run(nazorg.beheer_terugbetalen("b1", nazorg.BedragIn(bedrag=100), omgeving.sleutel))
    run(nazorg.beheer_terugbetalen("b1", nazorg.BedragIn(bedrag=None), omgeving.sleutel))
    assert omgeving.refunds[0]["amount"] == 6395 and omgeving.db.t["bestellingen"][0]["status"] == "terugbetaald"


def test_terugbetaling_vanuit_stripe_dashboard_wordt_geboekt_en_niet_dubbel(omgeving):
    db = omgeving.db
    nazorg.verwerk_stripe_terugbetaling(db, {"payment_intent": "pi_1", "amount_refunded": 2000})
    assert db.t["bestellingen"][0]["terugbetaald"] == 20.0 and len(omgeving.mails) == 1
    nazorg.verwerk_stripe_terugbetaling(db, {"payment_intent": "pi_1", "amount_refunded": 2000})
    assert len(omgeving.mails) == 1


def test_contact_stuurt_naar_daniel_met_antwoord_naar_klant(omgeving, monkeypatch):
    gestuurd = []
    monkeypatch.setattr(mail, "aan_daniel", lambda o, t, antwoord_naar=None: gestuurd.append((o, t, antwoord_naar)))
    run(nazorg.contact(nazorg.ContactIn(naam="Piet", email="piet@x.nl", bericht="Heb je deze in M?")))
    assert gestuurd[0][2] == "piet@x.nl" and "Heb je deze in M?" in gestuurd[0][1]
    run(nazorg.contact(nazorg.ContactIn(email="bot@x.nl", bericht="spam", website="http://spam")))
    assert len(gestuurd) == 1


def test_daniel_krijgt_verzendadres(omgeving):
    o, t = mail.bericht_daniel_bestelling(omgeving.db.t["bestellingen"][0], "https://api/beheer")
    assert "#7" in o and "1234 AB Utrecht" in t and "https://api/beheer" in t


def test_gender_vastzetten_en_terug_naar_automatisch(omgeving, monkeypatch):
    from revaleur.shop_api import koppeling
    gebouwd = []
    monkeypatch.setattr(koppeling, "bouw_site_opnieuw", lambda: gebouwd.append(1))
    omgeving.db.t["producten"] = [
        {"id": "p1", "handle": "h1", "titel": "Grey Ralph Lauren Sweater -  XL - Very Good", "tags": ["Mens Sweater", "Womens Sweater"],
         "fotos": [{"src": "https://x/a.jpg"}], "status": "beschikbaar", "merk": "Ralph Lauren"},
        {"id": "p2", "handle": "h2", "titel": "Blue Hoodie - Women S", "tags": [], "fotos": [], "status": "beschikbaar"}]
    lijst = run(nazorg.beheer_producten(omgeving.sleutel))["producten"]
    assert [(p["id"], p["gender"], p["handmatig"]) for p in lijst] == [("p1", "unisex", False), ("p2", "dames", False)]
    uit = run(nazorg.beheer_product_gender("p1", nazorg.GenderIn(gender="dames"), omgeving.sleutel))
    assert uit["gender"] == "dames" and uit["handmatig"] and gebouwd
    assert omgeving.db.t["producten"][0]["tags"] == ["Mens Sweater", "Womens Sweater", "gender:dames"]
    run(nazorg.beheer_product_gender("p1", nazorg.GenderIn(gender="auto"), omgeving.sleutel))
    assert "gender:dames" not in omgeving.db.t["producten"][0]["tags"]
    with pytest.raises(HTTPException):
        run(nazorg.beheer_product_gender("p1", nazorg.GenderIn(gender="alien"), omgeving.sleutel))
    with pytest.raises(HTTPException):
        run(nazorg.beheer_producten("fout"))
