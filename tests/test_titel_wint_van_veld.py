"""De titel wint van maat, staat en kleur (Heidi 03-12-2026, artikel 1007: titel
"Men L", Vinted kreeg M uit de Shopify-optie)."""
import asyncio

from backend.platforms.shopify_importer import _convert, titel_correcties, titelfeiten
from backend.services.crosslist import _titel_wint

T = "(1007) Black Ralph Lauren Zip Vest - Men L - Very Good"


def test_feiten_uit_titel():
    assert titelfeiten(T) == {"size": "Men L", "condition": "good", "color": "Black"}


def test_maat_in_optie_tegen_titel_wint_titel():
    p = {"id": 1, "title": T, "options": [{"name": "Size", "values": ["M"]}], "variants": [{"sku": "1007"}]}
    assert _convert(p)["size"] == "Men L"


def test_botsing_wordt_gecorrigeerd_en_gelijk_blijft_ongemoeid():
    assert titel_correcties({"title": T, "size": "M", "condition": "good", "color": "Black"}) == {"size": "Men L"}
    assert titel_correcties({"title": T, "size": "Men L", "condition": "good", "color": "black"}) == {}
    assert titel_correcties({"title": T, "size": None, "condition": None, "color": None}) == {
        "size": "Men L", "condition": "good", "color": "Black"}


def test_meerkleurig_met_titelkleur_is_geen_botsing():
    t = "(5) Blue Zara Shirt - Women S - Very Good"
    assert "color" not in titel_correcties({"title": t, "size": "S", "condition": "good", "color": "Blue/White"})


def test_geen_gok_zonder_echte_maat():
    assert "size" not in titelfeiten("Haarklem rechthoek - creme Plastic")
    assert titelfeiten("Gewone titel zonder streepjes") .get("size") is None


class _Q:
    def __init__(self, log): self.log = log
    def update(self, v): self.log.append(v); return self
    def eq(self, *a): return self
    def execute(self): return self


class _DB:
    def __init__(self): self.log = []
    def table(self, _): return _Q(self.log)


def test_vlak_voor_plaatsen_wordt_item_rechtgezet_en_bewaard(monkeypatch):
    async def exec_(q, dubbel_is_ok=False): q.execute(); return q
    monkeypatch.setattr("backend.services.crosslist._exec", exec_)
    db = _DB()
    item = {"id": "x", "title": T, "size": "M", "condition": "good", "color": "Black"}
    nieuw = asyncio.run(_titel_wint(db, item))
    assert nieuw["size"] == "Men L" and db.log == [{"size": "Men L"}]
