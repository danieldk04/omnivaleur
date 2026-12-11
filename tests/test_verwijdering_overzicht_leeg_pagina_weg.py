"""Overzicht leeg, eigen pagina in storing, openbare pagina weg: verwijdering is gelukt.

11-12-2026, De Juiste Toon, rendiervacht Rh1: de 2dehands-advertentie (openbaar 410)
bleef staan omdat de extensie een HTTP 500 op de eigen pagina kreeg. De fout is
letterlijk die uit productie.

Draaien:  python3 -m pytest tests/test_verwijdering_overzicht_leeg_pagina_weg.py -q
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import httpx
import pytest

from backend.api import jobs

ECHT = ("Error: Couldn't read your 2dehands listings overview — no ads rendered on "
        "https://www.2dehands.be/my-account/sell/index.html, and the advert's own page gave no answer "
        "either. Make sure you're still logged in on 2dehands. Nothing was deleted. | Advert page: HTTP 500 "
        "via /v/huis-en-inrichting/woonaccessoires-overige/m2414173792-rendierhuid-125-100-cm [extensie 1.0.445]")
JOB = {"action": "delete", "platform": "2dehands", "payload": {"platform_listing_id": "m2414173792"}}


class _A:
    def __init__(self, s): self.status_code = s


@pytest.fixture
def kanaal(monkeypatch):
    def zet(status):
        gevraagd = []

        def get(url, **kw):
            gevraagd.append(url)
            if isinstance(status, Exception):
                raise status
            return _A(status)
        monkeypatch.setattr(httpx, "get", get)
        return gevraagd
    return zet


def test_pagina_weg_is_gelukt(kanaal):
    for s in (404, 410):
        g = kanaal(s)
        assert jobs._verwijdering_nooit_online_maar_pagina_weg(JOB, ECHT) is True
        assert g == ["https://www.2dehands.be/m2414173792"]


def test_pagina_staat_er_nog_blijft_fout(kanaal):
    kanaal(200)
    assert jobs._verwijdering_nooit_online_maar_pagina_weg(JOB, ECHT) is False


def test_storing_of_blokkade_is_geen_bewijs(kanaal):
    for s in (403, 429, 500, httpx.ConnectError("weg")):
        kanaal(s)
        assert jobs._verwijdering_nooit_online_maar_pagina_weg(JOB, ECHT) is False


def test_andere_fouten_en_andere_kanalen_niet(kanaal):
    g = kanaal(410)
    assert jobs._verwijdering_nooit_online_maar_pagina_weg(JOB, "Error: Delete control not found") is False
    assert jobs._verwijdering_nooit_online_maar_pagina_weg({**JOB, "action": "create"}, ECHT) is False
    assert jobs._verwijdering_nooit_online_maar_pagina_weg({**JOB, "platform": "vinted"}, ECHT) is False
    assert jobs._verwijdering_nooit_online_maar_pagina_weg(
        {**JOB, "payload": {"platform_listing_id": "123"}}, ECHT) is False
    assert g == []
