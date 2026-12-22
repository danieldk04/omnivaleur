"""Kansmeting voor YouTube-onderwerpen: telt wat een klein kanaal kan halen, zonder netwerk."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("kansen", Path(__file__).resolve().parents[1] / "scripts/video/long/kansen.py")
k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(k)


def _rij(per_dag=50, abonnees=1000, maanden=6, raak=True):
    return {"per_dag": per_dag, "abonnees": abonnees, "maanden": maanden, "titel_raak": raak}


def test_titel_raakt_alleen_als_alle_kernwoorden_er_staan():
    assert k.raakt("How To Make BUNDLES on Vinted", "how to make a bundle on vinted")
    assert not k.raakt("Vinted selling tips", "vinted bundle")


def test_kleine_kanalen_geven_meer_kans_dan_grote():
    assert k.score([_rij()] * 10)["kans"] > k.score([_rij(abonnees=500_000)] * 10)["kans"]


def test_vraag_telt_minder_als_de_titels_over_iets_anders_gaan():
    """Weergaven van video's over een ander onderwerp bewijzen deze vraag niet."""
    ander, raak = k.score([_rij(per_dag=300, raak=False)] * 10), k.score([_rij(per_dag=300)] * 3 + [_rij(per_dag=300, raak=False)] * 7)
    assert ander["kans"] < raak["kans"]


def test_geen_resultaten_is_geen_kans():
    assert k.score([])["kans"] == 0
