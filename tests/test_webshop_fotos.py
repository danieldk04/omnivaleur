"""Gewijzigde webshopfoto's komen op het artikel; de rest blijft met rust.

17-12-2026, De Juiste Toon: foto's aangepast in WooCommerce, wij bleven met de
oude plaatsen.
"""
import asyncio
from types import SimpleNamespace

from backend.services import photo_mirror, webshop_fotos as W

OUD = ["https://winkel.nl/u/a.jpg", "https://winkel.nl/u/b.jpg"]
NIEUW = ["https://winkel.nl/u/c.jpg", "https://winkel.nl/u/a.jpg"]


class _DB:
    """Kleine nagemaakte database: tabellen als lijsten met rijen."""
    def __init__(self, **tabellen):
        self.t = tabellen

    def table(self, naam):
        rijen = self.t[naam]

        class Q:
            def __init__(q): q.f, q.patch = [], None
            def select(q, *_a, **_k): return q
            def limit(q, *_a): return q
            def order(q, *_a, **_k): return q
            def range(q, a, b): q.bereik = (a, b); return q
            def eq(q, k, v): q.f.append(lambda r: r.get(k) == v); return q
            def in_(q, k, v): q.f.append(lambda r: r.get(k) in v); return q
            def update(q, p): q.patch = p; return q
            def execute(q):
                uit = [r for r in rijen if all(f(r) for f in q.f)]
                if q.patch is not None:
                    for r in uit: r.update(q.patch)
                a, b = getattr(q, "bereik", (0, 10**6))
                return SimpleNamespace(data=[dict(r) for r in uit][a:b + 1])
        return Q()


def _winkel(n=1, fotos=OUD):
    return _DB(
        import_candidates=[{"id": f"k{i}", "user_id": "u", "platform": "woocommerce", "status": "imported",
                            "platform_listing_id": str(i), "photo_urls": list(fotos)} for i in range(n)],
        listings=[{"item_id": f"i{i}", "platform": "woocommerce", "platform_listing_id": str(i)} for i in range(n)],
        items=[{"id": f"i{i}", "user_id": "u", "photo_urls": ["https://img.omnivaleur.com/oud.jpg"]} for i in range(n)])


def _kopie(monkeypatch):
    async def kopie(urls, _u, *a, **k):
        return [u.replace("winkel.nl", "img.omnivaleur.com") for u in urls]
    monkeypatch.setattr(photo_mirror, "mirror_photos", kopie)
    monkeypatch.setattr(photo_mirror, "is_mirrored", lambda u: "img.omnivaleur.com" in u)


def _draai(db, fotos, user="u"):
    return asyncio.run(W.neem_fotos_over(db, user, "woocommerce", fotos))


def test_nieuwe_fotos_komen_op_het_artikel(monkeypatch):
    _kopie(monkeypatch)
    db = _winkel()
    assert _draai(db, {"0": NIEUW})["bijgewerkt"] == 1
    assert db.t["items"][0]["photo_urls"] == ["https://img.omnivaleur.com/u/c.jpg",
                                              "https://img.omnivaleur.com/u/a.jpg"]
    assert db.t["import_candidates"][0]["photo_urls"] == NIEUW
    assert _draai(db, {"0": NIEUW})["gewijzigd"] == 0


def test_winkel_niet_veranderd_dan_blijft_de_eigen_keuze_staan(monkeypatch):
    _kopie(monkeypatch)
    db = _winkel()
    _draai(db, {"0": [OUD[0].replace("winkel.nl", "cdn.winkel.nl") + "?v=2", OUD[1]]})
    assert db.t["items"][0]["photo_urls"] == ["https://img.omnivaleur.com/oud.jpg"]


def test_nooit_leegmaken_en_niet_van_een_ander(monkeypatch):
    _kopie(monkeypatch)
    db = _winkel()
    _draai(db, {"0": []})
    _draai(db, {"0": NIEUW}, user="ander")
    assert db.t["items"][0]["photo_urls"] == ["https://img.omnivaleur.com/oud.jpg"]


def test_alles_tegelijk_anders_dan_alleen_onthouden(monkeypatch):
    _kopie(monkeypatch)
    db = _winkel(n=100)
    uit = _draai(db, {str(i): NIEUW for i in range(100)})
    assert uit["gewijzigd"] == 100 and uit["bijgewerkt"] == 0
    assert db.t["import_candidates"][0]["photo_urls"] == NIEUW
