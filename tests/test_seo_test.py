from datetime import date

from backend.content import seo_test as st


def rijen(klikken):
    return st.per_slug([{"url": f"https://omnivaleur.com/reseller-tools/{s}", "clicks": k,
                         "impressions": 1000, "position": 8} for s, k in klikken.items()])


TEST = [f"t{i}" for i in range(10)]
CONTROLE = [f"c{i}" for i in range(10)]


def test_stijging_alleen_in_testgroep_werkt():
    voor = rijen({s: 5 for s in TEST + CONTROLE})
    na = rijen({**{s: 15 for s in TEST}, **{s: 5 for s in CONTROLE}})
    assert st.meet(voor, na, TEST, CONTROLE)["oordeel"] == "werkt"


def test_stijging_in_beide_groepen_is_geen_bewijs():
    voor = rijen({s: 5 for s in TEST + CONTROLE})
    na = rijen({s: 15 for s in TEST + CONTROLE})
    assert st.meet(voor, na, TEST, CONTROLE)["oordeel"] == "niet aantoonbaar"


def test_verdeling_even_groot_en_per_taal():
    p = [{"slug": f"s{i}", "language": "nl" if i % 2 else "en", "impressions": 100 + i} for i in range(20)]
    test, controle = st.verdeel(p, "x")
    assert len(test) == len(controle) == 10
    assert [x["language"] for x in test] == [x["language"] for x in controle]
    assert not {x["slug"] for x in test} & {x["slug"] for x in controle}


def test_metingen_pas_als_de_cijfers_er_zijn():
    start = date(2026, 1, 1)
    assert st.vensters(start, date(2026, 1, 20)) == {}
    assert list(st.vensters(start, date(2026, 3, 5))) == [28, 56]
