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


def test_bewijs_alleen_bij_echte_achterstand():
    kromme = {"7 tot 10": 0.01}
    slecht = {"clicks": 1, "impressions": 900, "pos_som": 900 * 8}
    gewoon = {"clicks": 7, "impressions": 900, "pos_som": 900 * 8}
    klein = {"clicks": 0, "impressions": 100, "pos_som": 100 * 8}
    assert st.bewijs(slecht, kromme)["bewezen"]
    assert not st.bewijs(gewoon, kromme)["bewezen"]
    assert not st.bewijs(klein, kromme)["bewezen"]


def test_achteraf_is_nooit_bewezen():
    from backend.content import seo_kennis as sk
    m = {"56": {"kans": 99, "vertoningen": 1000, "ctr_effect": 1, "positie_effect": 0}}
    achteraf = {"soort": "titel", "datum": "2026-01-01", "opzet": "achteraf", "metingen": m}
    assert sk.lessen([achteraf])[0]["stand"].startswith("aanwijzing")
    assert sk.lessen([{**achteraf, "opzet": "test"}])[0]["stand"] == "bewezen: helpt"


def test_controlegroep_slaat_gewijzigde_paginas_over():
    from backend.content import seo_kennis as sk
    data = rijen({"a": 1, "b": 1, "c": 1})
    w = {"id": "1", "datum": "2026-01-01", "slugs": ["a"]}
    ander = {"id": "2", "datum": "2026-01-20", "slugs": ["b"]}
    assert sk.controlegroep(w, [w, ander], data, data) == ["c"]


def test_dalers_alleen_bij_echte_daling():
    def p(klik, vert, pos):
        return {"clicks": klik, "impressions": vert, "pos_som": vert * pos}
    toen = {"zakt": p(2, 500, 5), "klikken-kwijt": p(20, 900, 8), "gelijk": p(10, 500, 6), "klein": p(9, 50, 3)}
    nu = {"zakt": p(2, 500, 9), "klikken-kwijt": p(7, 900, 8), "gelijk": p(9, 500, 6.5), "klein": p(0, 50, 20)}
    assert [d["naam"] for d in st.dalers(nu, toen, 200)] == ["klikken-kwijt", "zakt"]


def test_latere_wijziging_maakt_lange_meting_ongeldig():
    from backend.content import seo_kennis as sk
    data = rijen({"a": 5, "b": 5})
    w = {"id": "1", "datum": "2026-01-01", "slugs": ["a"]}
    later = {"id": "2", "datum": "2026-03-01", "slugs": ["a"]}
    uit = sk.meet_wijziging(w, [w, later], lambda b, e: data, date(2026, 12, 1))
    assert list(uit) == ["28", "56"]
