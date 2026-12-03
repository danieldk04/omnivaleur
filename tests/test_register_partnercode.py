"""Partnercode bij aanmelden (03-12-2026, voorstel mary715 op Indie Hackers).

Wie op de telefoon op een creatorlink klikt en zich op de laptop aanmeldt, raakte
zijn partner kwijt. Nu kan hij de code intikken. Beproefd:
  * een geldige code wordt gekoppeld als er geen gevolgde link is;
  * een gevolgde link gaat altijd voor (laatste klik wint, /affiliate);
  * een onbekende of inactieve code weigert het aanmelden hardop, VOOR er een account is;
  * een databasestoring houdt het aanmelden niet tegen.
"""
import asyncio
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from backend.api import auth
from backend.services import referral_codes

CODES = {"anna": {"code": "anna", "active": True}, "oud": {"code": "oud", "active": False}}


def _draai(monkeypatch, **velden):
    gekoppeld, aangemeld = [], []
    client = SimpleNamespace(auth=SimpleNamespace(
        sign_up=lambda p: aangemeld.append(p) or SimpleNamespace(user=SimpleNamespace(id="u1"))))
    monkeypatch.setattr(auth, "get_db", lambda: None)
    monkeypatch.setattr(auth, "verse_auth_client", lambda: client)
    monkeypatch.setattr(auth, "registreer_verwijzing", lambda uid, code: gekoppeld.append(code))
    monkeypatch.setattr(referral_codes, "eigenaar_van_code", lambda c: CODES.get(c))
    asyncio.run(auth.register(auth.AuthRequest(email="a@b.nl", password="x" * 8, **velden)))
    return gekoppeld, aangemeld


def test_ingetikte_code_wordt_gekoppeld(monkeypatch):
    assert _draai(monkeypatch, partnercode="  Anna ")[0] == ["anna"]


def test_gevolgde_link_gaat_voor(monkeypatch):
    assert _draai(monkeypatch, ref="piet", partnercode="anna")[0] == ["piet"]


@pytest.mark.parametrize("code", ["bestaatniet", "oud", "an na!"])
def test_onbekende_code_weigert_voor_er_een_account_is(monkeypatch, code):
    aangemeld = []
    monkeypatch.setattr(auth, "verse_auth_client", lambda: aangemeld.append(1))
    monkeypatch.setattr(referral_codes, "eigenaar_van_code", lambda c: CODES.get(c))
    with pytest.raises(HTTPException) as e:
        asyncio.run(auth.register(auth.AuthRequest(email="a@b.nl", password="x" * 8, partnercode=code)))
    assert e.value.detail == auth.ONBEKENDE_PARTNERCODE and not aangemeld


def test_storing_houdt_aanmelden_niet_tegen(monkeypatch):
    def kapot(c):
        raise RuntimeError("db weg")
    gekoppeld, aangemeld = [], []
    client = SimpleNamespace(auth=SimpleNamespace(
        sign_up=lambda p: aangemeld.append(p) or SimpleNamespace(user=SimpleNamespace(id="u1"))))
    monkeypatch.setattr(auth, "get_db", lambda: None)
    monkeypatch.setattr(auth, "verse_auth_client", lambda: client)
    monkeypatch.setattr(auth, "registreer_verwijzing", lambda uid, code: gekoppeld.append(code))
    monkeypatch.setattr(referral_codes, "eigenaar_van_code", kapot)
    asyncio.run(auth.register(auth.AuthRequest(email="a@b.nl", password="x" * 8, partnercode="anna")))
    assert aangemeld and gekoppeld == [None]


def test_leeg_veld_is_geen_code(monkeypatch):
    assert _draai(monkeypatch, partnercode="  ")[0] == [None]
