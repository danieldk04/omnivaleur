"""'Clear queue' gooit de afmelding van een verkocht artikel niet weg (5aae4954, 07-12-2026)."""
import backend.api.jobs as J


def _db(rijen, verkocht, geannuleerd):
    class _Vraag:
        def __init__(self, tabel):
            self.tabel, self.ids, self.wijziging = tabel, [], None

        def __getattr__(self, naam):
            return lambda *a, **k: self

        def in_(self, kolom, waarden):
            self.ids = list(waarden)
            return self

        def update(self, velden):
            self.wijziging = velden
            return self

        def execute(self):
            class R:
                data = []
            if self.tabel == "listings" and self.wijziging is None:
                R.data = [{"item_id": i} for i in self.ids if i in verkocht]
            elif self.tabel == "jobs" and self.wijziging:
                geannuleerd.extend(self.ids)
                R.data = [{"id": i} for i in self.ids]
            return R

    class _Db:
        def table(self, naam):
            return _Vraag(naam)

    return _Db()


def test_verkochte_afmelding_blijft_staan(monkeypatch):
    rijen = [
        {"id": "weg-verkocht", "action": "delete", "item_id": "A", "platform": "marktplaats", "payload": {}},
        {"id": "weg-gewoon", "action": "delete", "item_id": "B", "platform": "marktplaats", "payload": {}},
        {"id": "plaats", "action": "create", "item_id": "C", "platform": "marktplaats", "payload": {}},
    ]
    geannuleerd = []
    monkeypatch.setattr(J, "get_db", lambda: _db(rijen, {"A"}, geannuleerd))
    monkeypatch.setattr(J, "fetch_all", lambda *a, **k: list(rijen))
    uit = J.cancel_queued_jobs(user_id="u")
    assert sorted(geannuleerd) == ["plaats", "weg-gewoon"]
    assert uit["cancelled"] == 2
