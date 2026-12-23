"""De uitklapmenu's in de kopregel (23-12-2026)."""
import re
from pathlib import Path

import pytest

from backend.api.content import templates
from backend.functies_data import FUNCTIES, KANALEN, functie_pad
from backend.kanalen_data import kanaal_pad
from backend.menu_data import BLOG, ICONEN
from backend.tools_data import TOOLS, tool_pad

FRONT = Path(__file__).parent.parent / "frontend"


@pytest.mark.parametrize("taal", ["en", "nl"])
def test_alles_staat_in_het_menu(taal):
    h = templates.env.get_template("_nav.html").render(taal=taal, pad="/nl/functies/crosslisten" if taal == "nl" else "/features/cross-listing")
    for pad in [functie_pad(f, taal) for f in FUNCTIES] + [kanaal_pad(k, taal) for k in KANALEN] + [tool_pad(t, taal) for t in TOOLS] + [b[0] for b in BLOG[taal]]:
        assert f'href="{pad}"' in h, pad
    assert h.count('class="nav-pijl"') == 4 and h.count('aria-expanded="false"') == 4
    assert h.count('class="nav-item active"') == 1
    ids = re.findall(r'aria-controls="([^"]+)"', h)
    assert all(h.count(f'id="{i}"') == 1 for i in ids)
    for beeld in re.findall(r'data-src="([^"]+)"', h):
        assert (FRONT / beeld.lstrip("/")).exists(), beeld
    assert "—" not in h and "–" not in h


def test_elke_functie_heeft_een_icoon():
    assert set(ICONEN) == {f["key"] for f in FUNCTIES}
