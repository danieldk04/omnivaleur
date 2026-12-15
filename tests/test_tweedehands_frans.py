"""Mieneke 15-12-2026: instelling tweedehands_frans gaat alleen mee als de verkoper "aan" koos."""
from backend.services import instellingen as i


def test_sleutel_en_keuzes():
    assert i.TWEEDEHANDS_FRANS == "tweedehands_frans"
    assert i.TWEEDEHANDS_FRANS_KEUZES == ("uit", "aan")
    assert i.STANDAARD[i.TWEEDEHANDS_FRANS] == "uit"
