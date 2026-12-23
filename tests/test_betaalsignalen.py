"""Seintjes over stille betalers en chargebacks (Daniel, 23-12-2026)."""
import asyncio
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import backend.database as database  # noqa: E402
from backend.config import settings  # noqa: E402
from backend.services import betaalsignalen as mod  # noqa: E402
from backend.services import email as email_mod  # noqa: E402

NU = datetime(2026, 12, 29, 9, 20, tzinfo=timezone.utc)


def _iso(dagen): return (NU - timedelta(days=dagen)).isoformat()


class _Q:
    def __init__(self, db, tabel): self.db, self.tabel, self.f, self.rij, self.sorteer = db, tabel, [], None, None
    def select(self, *_a): return self
    def limit(self, _n): return self
    def eq(self, k, v): self.f.append(lambda r: r.get(k) == v); return self
    def neq(self, k, v): self.f.append(lambda r: r.get(k) != v); return self
    def gte(self, k, v): self.f.append(lambda r: str(r.get(k) or "") >= v); return self
    def order(self, k, desc=False): self.sorteer = k; return self
    def upsert(self, rij, on_conflict=None): self.rij = rij; return self

    def execute(self):
        if self.tabel in self.db.stuk:
            raise RuntimeError("database weg")
        if self.rij:
            self.db.opslag[self.rij["naam"]] = self.rij["inhoud"]
            return NS(data=[self.rij])
        rijen = ([{"naam": k, "inhoud": v} for k, v in self.db.opslag.items()]
                 if self.tabel == "leadgen_opslag" else self.db.rijen.get(self.tabel, []))
        rijen = [r for r in rijen if all(f(r) for f in self.f)]
        if self.sorteer:
            rijen = sorted(rijen, key=lambda r: r.get(self.sorteer) or "", reverse=True)
        return NS(data=rijen)


class _DB:
    def __init__(self):
        self.opslag, self.stuk, self.mail_lukt, self.login = {}, set(), True, _iso(90)
        self.rijen = {"subscriptions": [{"user_id": "u", "plan": "pro", "status": "active", "created_at": _iso(140),
                                         "stripe_subscription_id": "sub", "current_period_end": _iso(-10)}],
                      "jobs": [{"user_id": "u", "action": "create", "created_at": _iso(85)}]}
        self.auth = NS(admin=NS(get_user_by_id=lambda uid: NS(
            user=NS(email=f"{uid}@klant.nl", last_sign_in_at=self.login))))

    def table(self, naam): return _Q(self, naam)


@pytest.fixture
def omg(monkeypatch):
    db, mails = _DB(), []
    monkeypatch.setattr(database, "get_db", lambda: db)
    monkeypatch.setattr(database, "get_admin_db", lambda: db)
    monkeypatch.setattr(settings, "stripe_secret_key", "sk_test_x")
    monkeypatch.setattr(mod, "_al_opgezegd", lambda _s: False)
    monkeypatch.setattr(mod, "_abonnement_stand", lambda _k: "LOOPT NOG")
    monkeypatch.setattr(email_mod, "send_email", lambda s, b, to=None: mails.append((to, s, b)) or db.mail_lukt)
    return db, mails


def _stil(now=NU): return asyncio.run(mod.meld_stille_betalers(now))


def test_stille_betaler_een_keer_en_alleen_naar_daniel(omg):
    db, mails = omg
    assert _stil() == 1 and _stil(NU + timedelta(days=1)) == 0
    assert [m[0] for m in mails] == [mod.NAAR]
    assert "u@klant.nl" in mails[0][2] and "85 dagen geleden" in mails[0][2]


@pytest.mark.parametrize("tabel,rij", [
    ("jobs", {"user_id": "u", "action": "create", "created_at": _iso(3)}),
    ("items", {"user_id": "u", "created_at": _iso(3)}),
    ("listings", {"items.user_id": "u", "created_at": _iso(3)}),
    ("listings", {"items.user_id": "u", "created_at": _iso(80), "sold_at": _iso(3)}),
])
def test_wie_iets_deed_wordt_niet_gemeld(omg, tabel, rij):
    db, _ = omg
    db.rijen.setdefault(tabel, []).append(rij)
    assert _stil() == 0


def test_login_telt_als_gebruik(omg):
    omg[0].login = _iso(2)
    assert _stil() == 0


@pytest.mark.parametrize("actie", ["scan", "extend"])
def test_werk_van_de_server_zelf_telt_niet(omg, actie):
    omg[0].rijen["jobs"].append({"user_id": "u", "action": actie, "created_at": _iso(1)})
    assert _stil() == 1


def test_opgezegd_of_net_begonnen_niet(omg, monkeypatch):
    db, _ = omg
    monkeypatch.setattr(mod, "_al_opgezegd", lambda _s: True)
    assert _stil() == 0
    monkeypatch.setattr(mod, "_al_opgezegd", lambda _s: False)
    db.rijen["subscriptions"][0]["created_at"] = _iso(10)
    assert _stil() == 0


@pytest.mark.parametrize("tabel", ["jobs", "listings", "leadgen_opslag"])
def test_storing_is_geen_stilte(omg, tabel):
    omg[0].stuk = {tabel}
    assert _stil() == 0 and omg[1] == []


def test_opnieuw_stil_na_nieuw_gebruik(omg):
    db, _ = omg
    assert _stil() == 1
    db.rijen["jobs"].append({"user_id": "u", "action": "create", "created_at": (NU + timedelta(days=5)).isoformat()})
    assert _stil(NU + timedelta(days=20)) == 0
    assert _stil(NU + timedelta(days=36)) == 1


def test_mislukte_mail_komt_later_opnieuw(omg):
    db, mails = omg
    db.mail_lukt = False
    assert _stil() == 0
    db.mail_lukt = True
    assert _stil() == 1 and len(mails) == 2


def _dispute(id_, **k):
    return {"id": id_, "amount": 2419, "reason": "customer_initiated", "status": "lost",
            "balance_transactions": [{"fee": 1500}],
            "charge": {"customer": "cus", "created": 1794223173, "billing_details": {"email": "x@y.nl"}}, **k}


def test_chargebacks_samen_en_een_keer(omg, monkeypatch):
    import stripe
    gevraagd = {}

    def lijst(**k):
        gevraagd.update(k)
        return NS(auto_paging_iter=lambda: iter([_dispute("du_1"), _dispute("du_2")]))
    monkeypatch.setattr(stripe.Dispute, "list", lijst)
    assert asyncio.run(mod.meld_chargebacks(NU)) == 2
    assert asyncio.run(mod.meld_chargebacks(NU)) == 0
    (naar, onderwerp, tekst), = omg[1]
    assert naar == mod.NAAR and "2 chargebacks" in onderwerp and "€ 78,38" in onderwerp
    assert "x@y.nl" in tekst and "LOOPT NOG" in tekst
    assert gevraagd["created"]["gte"] >= mod.CHARGEBACKS_VANAF.timestamp()


def test_verweertermijn_staat_in_de_mail(omg):
    _, tekst = mod.chargeback_mail([_dispute("du_3", status="needs_response",
                                             evidence_details={"due_by": 1798848000})])
    assert "bewijs insturen tot 02-01-2027" in tekst


def test_stripe_storing_meldt_niets(omg, monkeypatch):
    import stripe

    def stuk(**_k): raise RuntimeError("stripe weg")
    monkeypatch.setattr(stripe.Dispute, "list", stuk)
    assert asyncio.run(mod.meld_chargebacks(NU)) == 0 and omg[1] == []


def test_beide_staan_in_de_planner():
    bron = (Path(__file__).resolve().parents[1] / "backend/scheduler.py").read_text()
    assert "_off_the_request_loop(meld_stille_betalers)" in bron
    assert "_off_the_request_loop(meld_chargebacks)" in bron
