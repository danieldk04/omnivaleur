"""Het weekdashboard rekent per week (ma..zo) uit ruwe bronnen.

WAAROM DIT ER IS
Als een week een uur verschuift, of een churn-formule de verkeerde noemer pakt,
staat er een mooi getal op het scherm dat niets betekent. Deze tests leggen vast:
de weekgrens, de MRR-reconstructie uit Stripe-abonnementen, de churn-formule en
dat een onbekende bron nooit een nul wordt.
"""
import sys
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
