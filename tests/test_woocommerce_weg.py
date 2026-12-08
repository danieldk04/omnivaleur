"""Weggegooid in de webshop = elders weg, en nooit meer herplaatst (De Juiste Toon, 08-12-2026)."""
import asyncio
from datetime import datetime, timedelta, timezone

from backend.services import woocommerce_weg as W


def test_wat_telt_als_niet_meer_te_koop():
    assert W.niet_meer_te_koop(None)
    assert W.niet_meer_te_koop({"status": "trash", "stock_status": "instock"})
    assert W.niet_meer_te_koop({"status": "publish", "stock_status": "outofstock"})
    assert not W.niet_meer_te_koop({"status": "publish", "stock_status": "instock"})
    assert not W.niet_meer_te_koop({"status": "draft", "stock_status": "instock"})


def _rij(platform, nummer, status="active"):
    return {"platform": platform, "platform_listing_id": nummer, "status": status}


def test_alleen_artikelen_die_elders_nog_staan():
    per_item = {
        "a": [_rij("woocommerce", "1"), _rij("marktplaats", "m1")],
        "b": [_rij("woocommerce", "2"), _rij("marktplaats", "m2", "delisted")],
        "c": [_rij("marktplaats", "m3")],
        "d": [_rij("woocommerce", "4", "delisted"), _rij("vinted", "9", "sold_unconfirmed")],
    }
    assert W.kandidaten(per_item) == {"a": ["1"], "d": ["4"]}


class _Query:
    def __init__(self, data):
        self.data = data

    def __getattr__(self, naam):
        return lambda *a, **k: self

    def execute(self):
        return self


class _Db:
    def __init__(self, extra):
        self.extra = extra

    def table(self, naam):
        if naam == "listings":
            return _Query([{"platform_listing_id": "46828"}])
        return _Query([{"user_id": "u", "extra_data": self.extra}])


def _vraag(monkeypatch, extra):
    from backend.services import woocommerce_auto_import
    monkeypatch.setattr(woocommerce_auto_import, "is_bron", lambda db, uid: True)
    return asyncio.run(W.reden_om_niet_te_herplaatsen(_Db(extra), "item", "u"))


def test_afgeschermde_winkel_die_lang_niet_is_nagekeken_niet_herplaatsen(monkeypatch):
    assert _vraag(monkeypatch, {"via_browser": True}) == W.NIET_NAGEKEKEN
    oud = (datetime.now(timezone.utc) - timedelta(hours=W.VERS_UUR + 1)).isoformat()
    assert _vraag(monkeypatch, {"via_browser": True, W.STEMPEL: oud}) == W.NIET_NAGEKEKEN


def test_afgeschermde_winkel_net_nagekeken_mag_herplaatsen(monkeypatch):
    nu = datetime.now(timezone.utc).isoformat()
    assert _vraag(monkeypatch, {"via_browser": True, W.STEMPEL: nu}) is None


def test_publiceren_van_een_artikel_loopt_nooit_dubbel():
    from backend.services.crosslist import _een_tegelijk_per_artikel
    bezig, ergste = [0], [0]

    @_een_tegelijk_per_artikel
    async def nep(item_id, platforms, user_id):
        bezig[0] += 1
        ergste[0] = max(ergste[0], bezig[0])
        await asyncio.sleep(0.02)
        bezig[0] -= 1
        return []

    async def twee():
        await asyncio.gather(nep("x", [], "u"), nep("x", [], "u"))

    asyncio.run(twee())
    assert ergste[0] == 1


def test_tweede_advertentie_naast_een_verkochte_gaat_ook_weg():
    """Het poefkussen van 08-12: oude advertentie verkocht, een tweede bleef staan."""
    from backend.services.crosslist import _kanaal_afgesloten
    verkocht = _rij("marktplaats", "m1", "sold")
    tweede = _rij("marktplaats", "m2")
    rijen = [verkocht, tweede, _rij("vinted", "9")]
    assert _kanaal_afgesloten(tweede, rijen, False)
    assert not _kanaal_afgesloten(tweede, rijen, True)
    assert _kanaal_afgesloten(_rij("marktplaats", "m1"), rijen, True)
    assert _kanaal_afgesloten(_rij("marktplaats", None, "pending"), rijen, True)
    assert not _kanaal_afgesloten(rijen[2], rijen, False)
