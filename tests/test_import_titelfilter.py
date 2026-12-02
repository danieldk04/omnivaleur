"""Zoeken in het importscherm (02-12-2026): de titelfilter mag geen PostgREST-syntax doorlaten."""
from backend.api.imports import _titelfilter


class Q:
    def __init__(self): self.calls = []
    def ilike(self, kolom, patroon):
        self.calls.append((kolom, patroon)); return self


def test_filter_zoekt_op_titel():
    q = Q(); _titelfilter(q, "Thorens"); assert q.calls == [("title", "%Thorens%")]


def test_leeg_filter_doet_niets():
    q = Q(); assert _titelfilter(q, "  ") is q and q.calls == []; assert _titelfilter(q, None) is q and q.calls == []


def test_syntaxtekens_gaan_eruit():
    q = Q(); _titelfilter(q, "a%,b(c)*d:e"); assert q.calls == [("title", "%abcde%")]
