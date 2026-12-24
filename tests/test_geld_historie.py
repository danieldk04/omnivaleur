"""Omzet uit echte facturen, en de zelfcontrole van het beheerscherm (24-12-2026)."""
from datetime import date, datetime, timedelta, timezone

from backend.services import beheer_controle as bc
from backend.services import geld_historie as gh
from backend.services import mail_antwoorden as ma
from backend.services import week_dashboard as W


def ts(j, m, d):
    return datetime(j, m, d, 12, tzinfo=timezone.utc).timestamp()


COUPONS = {"vast": {"id": "vast", "duration": "forever", "amount_off": 1901}, "eenmalig": {"id": "eenmalig", "duration": "once", "percent_off": 25}}


def factuur(abo, wanneer, bedrag, ex=None, kortingen=None, **x):
    return {"created": wanneer, "status": "paid", "subtotal": bedrag, "subtotal_excluding_tax": ex or bedrag, "amount_paid": bedrag,
            "parent": {"subscription_details": {"subscription": abo}}, "discounts": kortingen or [],
            "lines": {"data": [{"amount": bedrag, "period": {"start": wanneer, "end": wanneer + 30 * 86400}}]}, **x}


def test_geschiedenis_verspringt_niet_bij_een_prijsverhoging():
    """Op 01-01-2027 gaan klanten van 19,99 naar 49 met blijvende korting naar 29,99."""
    sub = {"id": "s", "customer": "k", "status": "active", "discounts": [{"source": {"coupon": "vast"}}],
           "items": {"data": [{"price": {"unit_amount": 4900}, "quantity": 1}]}}
    s = W.normaliseer_abonnementen([sub], [factuur("s", ts(2026, 12, 1), 1999)], COUPONS)[0]
    assert s["maand_cent"] == 2999 and s["lijst_cent"] == 4900
    assert gh.bedrag_op(s, ts(2026, 12, 20)) == 1999


def test_light_is_inclusief_btw_en_eenmalige_korting_telt_niet():
    b = gh.bedragen_per_abo([factuur("light", 1.0, 999, 826), factuur("pro", 1.0, 1999, kortingen=[{"coupon": {"id": "eenmalig"}}])], COUPONS)
    assert b == {"light": [(1.0, 826.0)], "pro": [(1.0, 1999.0)]}
    assert round(gh.zonder_btw({"unit_amount": 999, "tax_behavior": "inclusive"})) == 826


def test_per_maand_trekt_terugboeking_en_stripe_af():
    f = [{**factuur("s", ts(2026, 11, 5), 2419), "total": 2419, "total_excluding_tax": 1999}]
    boek = [{"type": "payment", "created": ts(2026, 11, 5), "amount": 2419, "fee": 60},
            {"type": "adjustment", "created": ts(2026, 12, 22), "amount": -2419, "fee": 1500}]
    nov, dec = gh.per_maand(f, boek, {"kosten_historie": [{"vanaf": "2026-11-01", "bedrag": 10}, {"vanaf": "2026-12-01", "bedrag": 5}]}, ts(2026, 12, 24))
    assert (nov["binnen"], nov["stripe"], nov["over"]) == (19.99, 0.6, 9.39)
    assert (dec["terug"], dec["stripe"], dec["over"], dec["lopend"]) == (19.99, 15.0, -39.99, True)


def test_komend_kent_opzegging_en_prijsstap():
    subs = [{"klant": "a", "status": "active", "maand_cent": 1999, "stopt_op": ts(2027, 1, 4)},
            {"klant": "b", "status": "active", "maand_cent": 1999}]
    schemas = [{"customer": "b", "status": "active", "phases": [
        {"start_date": ts(2026, 12, 1), "items": [{"price": "oud"}]},
        {"start_date": ts(2027, 1, 1), "items": [{"price": "nieuw"}], "discounts": [{"coupon": "vast"}]}]}]
    prijzen = {"oud": {"unit_amount": 1999}, "nieuw": {"unit_amount": 4900}}
    assert gh.komend(subs, schemas, prijzen, COUPONS, ts(2026, 12, 24)) == [
        {"datum": "2027-01-01", "soort": "prijsstap", "aantal": 1, "bedrag": 10.0},
        {"datum": "2027-01-04", "soort": "opgezegd", "aantal": 1, "bedrag": -19.99}]


def test_incasso_onderweg_is_geen_wanbetaling():
    open_ = [{"customer": "a", "amount_due": 2419}, {"customer": "b", "amount_due": 2419}]
    p = gh.open_posten(open_, [], [{"klant": "a", "status": "active"}, {"klant": "b", "status": "past_due"}], ts(2026, 12, 24))
    assert (p["achterstallig"], p["onderweg"]) == (1, 1)


def test_reactie_per_cohort_telt_leads_niet_mails():
    ma1, ma2 = date(2026, 11, 2), date(2026, 12, 21)
    stuur = lambda d, n: {f"{d}-{i}@x.nl": {"verstuurd": [{"beurt": "mail1", "op": d}, {"beurt": "mail2", "op": d}]} for i in range(n)}
    state = {**stuur("2026-11-03", 20), **stuur("2026-12-22", 20)}
    terug = [{"adres": "2026-11-03-1@x.nl", "op": "2026-12-22"}]
    assert W.reactie_per_cohort(state, terug, [ma1, ma2], ts(2026, 12, 24)) == [5.0, None]   # te vers: onbekend


def test_afwijzing_is_niet_warm_maar_twijfel_blijft_staan():
    nee = ["Niet nodig", "Bedankt voor je aanbod. We zullen er geen gebruik van maken.", "sorry ben niet geintereseerd"]
    ja = ["Stuur het filmpje maar", "Ik verkoop niet op Vinted maar wil de video wel zien",
          "Prima!\n\nOp 3 dec 2026 schreef Daniel:\n> niet nodig om iets te doen"]
    lijst = ma.herzien([{"soort": "warm", "tekst": t} for t in nee + ja])
    assert [r["soort"] for r in lijst] == ["afwijzing"] * 3 + ["warm"] * 3


def _groei(mrr=(10, 10, 10, 10)):
    weken = ["2026-11-30", "2026-12-07", "2026-12-14", "2026-12-21"]
    return {"rekenwijze": 2, "weken": weken, "bronnen_stuk": [], "reeksen": {
        "aanmeldingen": [1, 1, 0, 0], "betalers": [1] * 4, "mrr": list(mrr), "actief": [1] * 4, "google_klikken": [5, 5, None, None]},
        "trechter": {"maanden": [{"maand": "2026-12", "aanmeldingen": 2, "artikelen": [1, 2], "groot": [1, 2]}]}}


def _controle(**x):
    nu = ts(2026, 12, 24)
    basis = dict(groei=_groei(), vorige=_groei(), subs=[{"klant": "k", "status": "active", "bedragen": [(nu - 86400, 1999)]}],
                 facturen=[{"amount_paid": 2419}], open_facturen=[], boekingen=[{"type": "payment", "amount": 2419, "net": 2350}], saldo=2350,
                 abo_rijen=[{"status": "active", "stripe_customer_id": "k", "stripe_subscription_id": "s"}], aantal_accounts=3, eigen=1,
                 inst={"kosten_peildatum": "2026-12-01"}, bezoek={"2026-12-23": 4}, social={"bijgewerkt": "2026-12-24T08:00:00Z"},
                 jobs=[{"done_at": "2026-12-24T09:00:00+00:00"}], extensie=set(), nu=nu)
    return {c["naam"]: c["ok"] for c in bc.controles(**{**basis, **x})}


def test_zelfcontrole_slaat_alleen_aan_als_er_iets_mis_is():
    assert set(_controle().values()) == {True}
    assert _controle(saldo=9999)["Saldo bij Stripe"] is False
    assert _controle(facturen=[{"amount_paid": 100}])["Betalingen"] is False
    assert _controle(abo_rijen=[])["Betalende klanten"] is False
    assert _controle(aantal_accounts=9)["Aanmeldingen"] is False and _controle(aantal_accounts=9)["Trechter per maand"] is False
    krom = _groei(); krom["trechter"]["maanden"][0]["groot"] = [2, 2]      # meer mensen met 30 artikelen dan met artikelen
    assert _controle(groei=krom)["Trechter per maand"] is False
    assert _controle(groei=_groei((12, 10, 10, 10)))["Oude weken ongewijzigd"] is False
    assert _controle(boekingen=None)["Betalingen"] is None          # niet kunnen kijken is geen "klopt"
    assert _controle(bezoek={})["Bezoekmeting"] is False


def test_mail_pas_na_zes_uur_en_maar_een_keer():
    nu, fout = datetime(2026, 12, 24, 8, tzinfo=timezone.utc), [{"naam": "Saldo", "ok": False, "uitleg": ""}]
    st, m = bc.te_melden({}, fout, nu)
    assert not m
    st, m = bc.te_melden(st, fout, nu + timedelta(hours=7))
    assert len(m) == 1
    st, m = bc.te_melden(st, fout, nu + timedelta(hours=9))
    assert not m
    assert bc.te_melden(st, [{"naam": "Saldo", "ok": True, "uitleg": ""}], nu)[0] == {}


def test_controle_wie_plaatste_heeft_de_extensie():
    werk = [{"done_at": "2026-12-24T09:00:00+00:00", "user_id": "a", "action": "create", "platform": "vinted"}]
    assert _controle(jobs=werk, extensie={"a"})["Extensiemeting"] is True
    assert _controle(jobs=werk, extensie=set())["Extensiemeting"] is False
    assert _controle(jobs=werk, extensie=None)["Extensiemeting"] is None
