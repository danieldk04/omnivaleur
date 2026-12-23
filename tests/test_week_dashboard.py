"""Het weekdashboard rekent per week (ma..zo) uit ruwe bronnen.

WAAROM DIT ER IS
Als een week een uur verschuift, of een churn-formule de verkeerde noemer pakt,
staat er een mooi getal op het scherm dat niets betekent. Deze tests leggen vast:
de weekgrens, de MRR-reconstructie uit Stripe-abonnementen, de churn-formule en
dat een onbekende bron nooit een nul wordt.
"""
import pytest
import sys
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.services import week_dashboard as W  # noqa: E402


def ts(y, m, d, h=0, mi=0, s=0):
    return datetime(y, m, d, h, mi, s, tzinfo=timezone.utc).timestamp()


# 2026-12-07 is een maandag
MAANDAGEN = [date(2026, 11, 30), date(2026, 12, 7), date(2026, 12, 14)]


def test_weekgrenzen_zondag_laat_en_maandag_vroeg():
    assert W.week_van(ts(2026, 12, 6, 23, 59, 59), MAANDAGEN) == 0   # zondag 23:59:59 hoort bij week 0
    assert W.week_van(ts(2026, 12, 7, 0, 0, 0), MAANDAGEN) == 1      # maandag 00:00:00 al bij week 1
    assert W.week_van(ts(2026, 12, 13, 23, 59, 59), MAANDAGEN) == 1
    assert W.week_van(ts(2026, 11, 29, 12), MAANDAGEN) is None       # voor het venster
    assert W.week_van(None, MAANDAGEN) is None


def test_weekreeks_eindigt_op_lopende_maandag():
    r = W.weekreeks(12, date(2026, 12, 15))
    assert r[-1] == date(2026, 12, 14) and len(r) == 13 and r[0] == date(2026, 9, 21)
    assert all(m.weekday() == 0 for m in r)


def _sub(sid, klant, maand_eur=19.99, ended=None, canceled=None, feedback=None, jaar=False):
    prijs = {"unit_amount": int(maand_eur * 100 * (12 if jaar else 1)),
             "recurring": {"interval": "year" if jaar else "month"}}
    return {"id": sid, "customer": klant, "status": "canceled" if ended else "active", "start_date": ts(2026, 10, 1),
            "ended_at": ended, "canceled_at": canceled,
            "cancellation_details": {"feedback": feedback},
            "items": {"data": [{"price": prijs, "quantity": 1}]}}


def test_maandbedrag_jaar_gedeeld_door_twaalf_en_maal_aantal():
    s = _sub("a", "c1", 20.0, jaar=True)
    s["items"]["data"][0]["quantity"] = 3
    assert W.maandbedrag_cent(s) == 6000          # 3 x (20 x 12 / 12)


def test_eerste_betaling_negeert_nulfacturen_en_pakt_de_vroegste():
    f = [{"customer": "c1", "status": "paid", "amount_paid": 0, "status_transitions": {"paid_at": ts(2026, 10, 1)}},
         {"customer": "c1", "status": "paid", "amount_paid": 1999, "status_transitions": {"paid_at": ts(2026, 11, 3)}},
         {"customer": "c1", "status": "paid", "amount_paid": 1999, "status_transitions": {"paid_at": ts(2026, 12, 3)}},
         {"customer": "c2", "status": "open", "amount_paid": 0, "created": ts(2026, 12, 1)}]
    e = W.eerste_betaling_per_klant(f)
    assert e == {"c1": ts(2026, 11, 3)}


def test_mrr_en_churn_met_nagemaakte_stripe_data():
    # c1 betaalt sinds 3-11 en blijft; c2 betaalt sinds 10-11 en eindigt 9-12 (week 1);
    # c3 betaalt pas 15-12 (na het venster); c4 heeft nooit betaald (proef)
    subs = W.normaliseer_abonnementen([
        _sub("s1", "c1", 20.0),
        _sub("s2", "c2", 10.0, ended=ts(2026, 12, 9), canceled=ts(2026, 12, 2), feedback="too_expensive"),
        _sub("s3", "c3", 30.0),
        _sub("s4", "c4", 99.0),
    ])
    eerste = {"c1": ts(2026, 11, 3), "c2": ts(2026, 11, 10), "c3": ts(2036, 1, 1)}
    mrr = W.mrr_per_week(subs, eerste, MAANDAGEN[:2])
    assert mrr[0] == 30.0          # einde week 0 (6-12): c1 + c2
    assert mrr[1] == 20.0          # einde week 1 (13-12): c2 is weg; c3 en c4 tellen niet
    ch = W.churn_per_week(subs, eerste, MAANDAGEN[:2])
    assert ch[0]["begin"] == 2 and ch[0]["weg"] == 0 and ch[0]["pct"] == 0.0
    assert ch[1]["begin"] == 2 and ch[1]["weg"] == 1 and ch[1]["pct"] == 50.0   # 1 van 2 betalers aan het begin
    assert ch[0]["gevraagd"] == 1 and ch[0]["redenen"] == {"too_expensive": 1}
    assert W.nieuwe_betalers_per_week({"c1": ts(2026, 12, 8), "c2": ts(2026, 12, 8), "c9": ts(2026, 12, 1)},
                                      MAANDAGEN) == [1, 2, 0]


def test_churn_zonder_betalers_is_onbekend_en_geen_nul():
    ch = W.churn_per_week([], {}, MAANDAGEN)
    assert all(c["pct"] is None for c in ch)


def test_opzegreden_leeg_wordt_onbekend_en_niet_weggelaten():
    subs = W.normaliseer_abonnementen([_sub("s1", "c1", canceled=ts(2026, 12, 8), feedback=None)])
    ch = W.churn_per_week(subs, {"c1": ts(2026, 11, 1)}, MAANDAGEN)
    assert ch[1]["redenen"] == {"onbekend": 1}


def _job(uid, item, plat, actie, dag, **extra):
    return {"id": f"{uid}{item}{plat}{actie}{dag}", "user_id": uid, "item_id": item, "platform": plat,
            "action": actie, "done_at": datetime(2026, 12, dag, 12, tzinfo=timezone.utc).isoformat(), **extra}


def test_functiegebruik_definities():
    jobs = [_job("u1", "i1", "vinted", "create", 8), _job("u1", "i1", "marktplaats", "create", 9),   # crosslisten
            _job("u2", "i2", "vinted", "create", 8), _job("u2", "i2", "vinted", "create", 9),         # zelfde platform: niet
            _job("u3", "i3", "marktplaats", "extend", 10),                                            # verversen
            _job("u4", "i4", "marktplaats", "delete", 10),                                            # auto-delist (geschat)
            _job("u5", "i5", "vinted", "delete", 10),                                                 # handmatig: sold_at ontbreekt
            _job("u6", "i6", "vinted", "delete", 10, reden="elders_verkocht"),                        # gemeten
            _job("u7", "i7", "marktplaats", "create", 11, vervangt="abc")]                            # herplaatsing
    creates = [j for j in jobs if j["action"] == "create"]
    verkocht = [{"item_id": "i4", "platform": "vinted", "sold_at": datetime(2026, 12, 9, 12, tzinfo=timezone.utc).isoformat()}]
    r = W.functiegebruik(jobs, MAANDAGEN, creates, verkocht)["weken"][1]
    assert r["actief"] == 7
    assert r["crosslisten"] == 1                 # alleen u1
    assert r["refreshen"] == 1
    assert r["auto_delisten"] == 2               # u4 geschat, u6 gemeten
    assert r["auto_delisten_gemeten"] == 1
    assert r["relisten"] == 1
    assert r["geen_van_drie"] == 7 - 4           # u1,u3,u4,u6 gebruiken er een van de drie


def test_opvallend_negeert_ruis_en_noemt_richting():
    kaarten = [{"label": "Aanmeldingen", "waarde": 10, "vorige": 4, "tekst": "10", "goed": "op", "drempel": 2},
               {"label": "Churn", "waarde": 3.0, "vorige": 2.8, "tekst": "3,0%", "goed": "neer", "drempel": 1},
               {"label": "Onbekend", "waarde": None, "vorige": 3, "tekst": "onbekend", "goed": "op"}]
    z = W.opvallend(kaarten)
    assert len(z) == 1 and "Aanmeldingen" in z[0] and "beter" in z[0]


def test_kanalen_noemt_zonder_opgave_en_laat_betalend_onbekend_zonder_stripe():
    gebruikers = [{"id": "a", "aangemeld": ts(2026, 12, 8), "bron": "instagram"},
                  {"id": "b", "aangemeld": ts(2026, 12, 9), "bron": None},
                  {"id": "c", "aangemeld": ts(2026, 12, 9), "bron": "bestaat-niet"}]
    k = W.kanalen(gebruikers, None, {}, {}, {}, MAANDAGEN)
    assert k["zonder_opgave"] == 2 and k["totaal"] == 3
    assert all(r["betalend"] is None and r["conversie_pct"] is None for r in k["rijen"])
    # met Stripe: a is klant van c1, die betaalde
    k = W.kanalen(gebruikers, {"c1": ts(2026, 12, 9)}, {"a": "c1"}, {}, {}, MAANDAGEN)
    insta = [r for r in k["rijen"] if r["kanaal"] == "Instagram"][0]
    assert insta["betalend"] == 1 and insta["conversie_pct"] == 100.0 and insta["weinig_data"]


# ---------------------------------------------------------------------------
# Inzichtenlog: groeit mee, vervalt, respecteert keuzes van de eigenaar
# ---------------------------------------------------------------------------
def _ins(id_="lead-grootte", waarde=4.8, n=100, sterkte="sterk"):
    return {"id": id_, "kop": "k", "tekst": "t", "stap": "s", "sterkte": sterkte, "bewijs": "b",
            "horizon": "lang", "thema": "80/20", "metric": {"waarde": waarde, "n": n}}


def test_log_nieuw_en_bevestigd_per_dag_niet_per_berekening():
    d1 = datetime(2026, 12, 15, 9, tzinfo=timezone.utc)
    log = W.log_bijwerken({}, [_ins()], d1)
    log = W.log_bijwerken(log, [_ins()], d1.replace(hour=15))               # zelfde dag: niet dubbel
    log = W.log_bijwerken(log, [_ins(n=140)], datetime(2026, 12, 16, tzinfo=timezone.utc))
    r = W.log_lijst(log)[0]
    assert r["keer_bevestigd"] == 2 and r["eerst_gezien"] == "2026-12-15" and r["laatst_gezien"] == "2026-12-16"
    assert r["n_groei"] == [100, 140]                                     # de steekproef groeide
    assert [v["n"] for v in r["verloop"]] == [100, 140]


def test_log_verloopt_na_veertien_dagen_en_komt_terug():
    log = W.log_bijwerken({}, [_ins()], datetime(2026, 12, 1, tzinfo=timezone.utc))
    log = W.log_bijwerken(log, [], datetime(2026, 12, 10, tzinfo=timezone.utc))
    assert log["lead-grootte"]["status"] == "actief"                      # nog geen 14 dagen
    log = W.log_bijwerken(log, [], datetime(2026, 12, 16, tzinfo=timezone.utc))
    assert log["lead-grootte"]["status"] == "vervallen"
    log = W.log_bijwerken(log, [_ins()], datetime(2026, 12, 20, tzinfo=timezone.utc))
    assert log["lead-grootte"]["status"] == "actief"                      # weer van toepassing


def test_log_laat_keuzes_van_de_eigenaar_staan():
    log = W.log_bijwerken({}, [_ins()], datetime(2026, 12, 1, tzinfo=timezone.utc))
    log["lead-grootte"]["status"] = "gedaan"
    log = W.log_bijwerken(log, [], datetime(2027, 1, 30, tzinfo=timezone.utc))
    assert log["lead-grootte"]["status"] == "gedaan"                      # niet vervallen
    log = W.log_bijwerken(log, [_ins()], datetime(2027, 1, 31, tzinfo=timezone.utc))
    assert log["lead-grootte"]["status"] == "gedaan"                      # en niet teruggezet


def test_pareto_top_twintig_procent_en_te_kleine_groep():
    klanten = [{"_uid": f"u{i}", "email": f"u{i}@x.nl", "groep": "Betalend", "ontdekt": "Koude mail",
                "producten": "Antiek", "items": 10, "verkocht": 0} for i in range(10)]
    werk = Counter({f"u{i}": w for i, w in enumerate([800, 100, 20, 20, 10, 10, 10, 10, 10, 10])})
    p = W.pareto(klanten, werk, None)
    assert p["werk"]["top_n"] == 2 and p["werk"]["aandeel_pct"] == 90 and p["werk"]["n"] == 10
    assert W.pareto(klanten[:4], Counter({"u0": 5, "u1": 1, "u2": 1, "u3": 1}), None)["werk"] is None   # n < 5


def test_koude_mail_onderzoek_telt_alleen_aanmeldingen_na_de_eerste_mail():
    state = {"a@x.nl": {"verstuurd": [{"op": "2026-12-01T10:00:00", "beurt": "mail1"}]},
             "b@x.nl": {"verstuurd": [{"op": "2026-12-01T10:00:00", "beurt": "mail1"}]},
             "c@x.nl": {"verstuurd": [{"op": "2026-12-01T10:00:00", "beurt": "mail1"}]}}
    pools = {"mp_leads": [{"email": "a@x.nl", "ads": 900, "platform": "MP", "bron": "Google"},
                          {"email": "b@x.nl", "ads": 20, "platform": "webshop"}]}
    aang = {"a@x.nl": ts(2026, 12, 5), "b@x.nl": ts(2026, 11, 20)}       # b meldde zich VOOR de mail aan
    r = W.koude_mail_onderzoek(state, [{"adres": "a@x.nl", "beurt": "mail1", "soort": "warm"}], pools, aang, {"a@x.nl"})
    assert r["trechter"] == {"benaderd": 3, "reactie": 1, "warm": 1, "aangemeld": 1, "betalend": 1}
    groot = [x for x in r["per_grootte"] if x["segment"] == "500-1999"][0]
    assert groot["aangemeld"] == 1 and groot["betalend"] == 1
    assert r["dagen_tot_aanmelding"] == 3.6          # 1-12 10:00 tot 5-12 00:00


def test_verschil_toets_vraagt_genoeg_mails():
    from backend.services.week_dashboard import verschil_toets, nodig_per_groep
    assert not verschil_toets(5, 20, 1, 20)["betrouwbaar"]        # te klein
    assert verschil_toets(220, 1000, 125, 1000)["betrouwbaar"]    # 22% tegen 12,5%
    assert not verschil_toets(110, 1000, 100, 1000)["betrouwbaar"]  # 11% tegen 10% is ruis
    assert nodig_per_groep(0.22, 0.125) < nodig_per_groep(0.11, 0.10)


def test_wachtrij_en_patronen():
    from backend.services.week_dashboard import wachtrij_uit_warme_leads, patronen_uit_advies
    w = wachtrij_uit_warme_leads({"tijd": "2026-12-15", "leads": [
        {"bal": "jij", "naam": "A", "status": "Video gestuurd, nog nooit opgevolgd", "dagen_stil": 10},
        {"bal": "jij", "naam": "B", "status": "Doodgelopen", "dagen_stil": 120},
        {"bal": "klaar", "naam": "C", "status": "Account genomen", "account": True}]})
    assert w["aan_zet"] == 2 and w["video_nooit_opgevolgd"] == 1 and w["account"] == 1
    assert w["lijst"][0]["naam"] == "A"
    assert wachtrij_uit_warme_leads(None) is None
    p = patronen_uit_advies({"op": "2026-12-14T10:00", "tekst": "PATRONEN\n19 | Heeft al een koppeling | uitleg\nruis"})
    assert p["patronen"][0]["aantal"] == 19


def test_mrr_lopende_week_telt_alles_wat_stripe_actief_noemt():
    """De live strook (beheer._geld) en de weekkaart mogen niet uiteenlopen:
    een actief abonnement zonder betaalde factuur boven nul telt nu wel mee."""
    nu = datetime.now(timezone.utc).timestamp()
    subs = W.normaliseer_abonnementen([_sub("a", "k1", 19.99), _sub("b", "k2", 19.99)])
    eerste = {"k1": nu - 40 * 86400}          # k2 heeft nog geen betaalde factuur
    reeks = W.mrr_per_week(subs, eerste, W.weekreeks(3))
    assert reeks[-1] == pytest.approx(39.98, abs=0.05)  # beide abonnementen tellen mee


def test_niet_getelde_voorraad_is_onbekend_en_niet_klein():
    """23-12-2026: webshopleads krijgen ads=0 mee (niet geteld) en telden als kleine lead."""
    from backend.services.week_dashboard import grootte_klasse
    assert grootte_klasse(0) == grootte_klasse("0") == grootte_klasse(None) == "onbekend"
    assert grootte_klasse(12) == "onder 100"
    assert grootte_klasse(700) == "500-1999"
