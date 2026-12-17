"""Herplaatsen haalt niets weg zolang de foto's nog alleen op de webshop staan.

GEMETEN 17-12-2026, De Juiste Toon (SV1): 14 foto-adressen op de eigen webshop,
de advertentie werd weggehaald en de nieuwe plaatsing kreeg geen enkele foto.
"""
import asyncio
import inspect

import pytest

from backend.services import crosslist, photo_mirror
from backend.services import relist as R

WINKEL = "https://dejuistetoon.eu/wp-content/uploads/2023/03/img_0733.jpeg"
EIGEN = "https://img.omnivaleur.com/u/foto1.jpg"


def _zet(monkeypatch, kopie_lukt: bool, webshop: bool = True):
    async def kopie(urls, _u, _sem=None):
        return [EIGEN if kopie_lukt and u == WINKEL else u for u in urls]

    async def exec_(q):
        class R_: data = [{"user_id": "u"}] if webshop else []
        return R_()

    monkeypatch.setattr(photo_mirror, "mirror_photos", kopie)
    monkeypatch.setattr(photo_mirror, "is_mirrored", lambda u: "img.omnivaleur.com" in u)
    monkeypatch.setattr(crosslist, "_exec", exec_)


class _DB:
    def table(self, _n):
        class Q:
            def __getattr__(self, _a):
                return lambda *a, **k: self
        return Q()


def _draai(fotos):
    item = {"id": "i", "user_id": "u", "photo_urls": list(fotos)}
    return asyncio.run(R._webshopfotos_binnenhalen(_DB(), item, "i", "u"))


def test_foto_niet_op_te_halen_dan_niets_weghalen(monkeypatch):
    _zet(monkeypatch, kopie_lukt=False)
    with pytest.raises(R.RefreshError) as fout:
        _draai([EIGEN, WINKEL])
    assert "nothing was removed" in str(fout.value)


def test_kopie_lukt_dan_gaat_herplaatsen_door(monkeypatch):
    _zet(monkeypatch, kopie_lukt=True)
    assert WINKEL not in _draai([WINKEL])["photo_urls"]


def test_zonder_webshopkoppeling_verandert_er_niets(monkeypatch):
    _zet(monkeypatch, kopie_lukt=False, webshop=False)
    assert _draai([WINKEL])["photo_urls"] == [WINKEL]


def test_de_controle_staat_voor_de_verwijderopdracht():
    bron = inspect.getsource(R.refresh_listing)
    assert bron.index("_webshopfotos_binnenhalen") < bron.index('db.table("jobs").insert')
