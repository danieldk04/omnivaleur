import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
import activatie_trechter as T  # noqa: E402

T0 = datetime(2026, 12, 1, 10, tzinfo=timezone.utc)


def prof(uid, bevestigd=True, ext=False, items=0, gelukt=False, kaart=False, eerste_uur=None):
    return {
        "user_id": uid * 8, "aangemeld": T0, "bevestigd": bevestigd,
        "extensie": {"laatst": T0 if ext else None},
        "voorraad": {"aantal": items, "eerste": (T0 + timedelta(hours=eerste_uur)) if eerste_uur is not None else None},
        "eerste_gelukt": {"marktplaats": T0 + timedelta(hours=5)} if gelukt else {},
        "abonnement": {"kaart": kaart}, "koppelingen": [],
    }


def test_laatste_stap_per_profiel():
    assert T.laatste_stap(prof("a", bevestigd=False)) == "aangemeld"
    assert T.laatste_stap(prof("a")) == "bevestigd"
    assert T.laatste_stap(prof("a", ext=True)) == "extensie"
    assert T.laatste_stap(prof("a", ext=True, items=3)) == "artikel"
    assert T.laatste_stap(prof("a", ext=True, items=3, gelukt=True)) == "geplaatst"
    assert T.laatste_stap(prof("a", ext=True, items=3, gelukt=True, kaart=True)) == "betalend"


def test_stap_telt_alleen_als_de_vorige_gehaald_is():
    # Artikelen ingelezen via de server zonder dat de extensie zich ooit meldde: telt niet als artikel-stap.
    p = prof("a", ext=False, items=5)
    assert T.laatste_stap(p) == "bevestigd"


def test_trechter_telt_en_percentages():
    ps = [prof("a"), prof("b", ext=True), prof("c", ext=True, items=2), prof("d", ext=True, items=2, gelukt=True)]
    tr = {r["stap"]: r for r in T.trechter(ps)}
    assert [tr[s]["aantal"] for s in ("aangemeld", "bevestigd", "extensie", "artikel", "geplaatst", "betalend")] == [4, 4, 3, 2, 1, 0]
    assert tr["extensie"]["van_begin"] == 75 and tr["geplaatst"]["van_vorige"] == 50


def test_lege_lijst_deelt_niet_door_nul():
    tr = T.trechter([])
    assert all(r["aantal"] == 0 and r["van_begin"] is None for r in tr)


def test_tempo_mediaan():
    ps = [prof("a", ext=True, items=1, gelukt=True, eerste_uur=1), prof("b", ext=True, items=1, gelukt=True, eerste_uur=3)]
    t = T.tempo(ps)
    assert t["uren_tot_artikel_mediaan"] == 2.0 and t["uren_tot_plaatsing_mediaan"] == 5.0


def test_tekst_waarschuwt_bij_kleine_steekproef():
    assert "te klein voor een conclusie" in T.tekst([prof("a")], 30)
