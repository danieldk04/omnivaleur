"""Bewaakt de meetafspraak achter de links naar de site.

Aanleiding, 29-08-2026. Daniel wil kunnen zien waar bezoek vandaan komt, maar
had nog geen enkele getagde link. Zonder tags komt bezoek uit een bio in een
telefoon-app bij Google Analytics binnen als "direct" — dan staat er wel
verkeer, maar is niet te zien wélk kanaal het opleverde.

Die tags zijn losse tekst in een URL en dus stil kapot te maken. Eén hoofdletter
of streepje verschil (`TikTok`, `tik-tok`) en Analytics telt hetzelfde kanaal
als twee, waarna geen enkel totaal meer klopt. Daarom staat de afspraak op één
plek (KANAAL_LINKS in backend/api/content.py) en wordt hij hier nagerekend.
"""
import re
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

REPO = Path(__file__).parent.parent
sys.path.insert(0, str(REPO / "scripts"))

from backend.api.content import (  # noqa: E402
    FB_GROEP_LINK, FB_PROFIEL_LINK, KANAAL_LINKS, MAIL_LINK, kanaal_link, korte_link,
)
from backend.main import KORTE_LINKS  # noqa: E402
from backend.services import ga4  # noqa: E402
import leadgen_mail as L  # noqa: E402

ALLE = KANAAL_LINKS + [MAIL_LINK, FB_GROEP_LINK, FB_PROFIEL_LINK]


def _tags(link: str) -> dict:
    return {k: v[0] for k, v in parse_qs(urlparse(link).query).items()}


def test_elke_link_draagt_bron_medium_en_campagne():
    """Mist er één van de drie, dan valt de link in Analytics terug op 'direct'
    of op 'niet toegewezen' en is hij dus onvindbaar."""
    for k in ALLE:
        tags = _tags(kanaal_link(k, "https://omnivaleur.com"))
        assert tags.get("utm_source"), k["kanaal"]
        assert tags.get("utm_medium"), k["kanaal"]
        assert tags.get("utm_campaign"), k["kanaal"]


def test_geen_hoofdletters_of_spaties_in_de_tags():
    """Analytics is hoofdlettergevoelig: `TikTok` en `tiktok` zijn twee kanalen."""
    for k in ALLE:
        for veld in ("source", "medium", "campagne"):
            waarde = k[veld]
            assert waarde == waarde.lower(), f"{k['kanaal']}: {veld}={waarde}"
            assert re.fullmatch(r"[a-z0-9-]+", waarde), f"{k['kanaal']}: {veld}={waarde}"


def test_medium_is_een_woord_dat_analytics_zelf_herkent():
    """Alleen `social` en `email` komen in de standaard kanaalgroepering terecht.
    Een eigen vondst als `cold_email` belandt in de bak 'niet toegewezen'."""
    for k in ALLE:
        assert k["medium"] in ("social", "email"), f"{k['kanaal']}: {k['medium']}"


def test_analytics_herkent_elke_social_bron_als_platform():
    """De per-platform tabel in het weekrapport draait op ga4.platform_of. Een
    bron die daar niet in staat, valt uit het rapport."""
    for k in KANAAL_LINKS:
        assert ga4.platform_of(k["source"]), k["source"]


def test_nederlands_en_engels_zijn_uit_elkaar_te_houden():
    """Beide Instagram-accounts hebben dezelfde bron. Zonder verschil in
    campagne zijn ze in geen enkel rapport te scheiden."""
    per_bron: dict[str, set] = {}
    for k in KANAAL_LINKS:
        per_bron.setdefault(k["source"], set()).add(k["campagne"])
    for bron, campagnes in per_bron.items():
        aantal = sum(1 for k in KANAAL_LINKS if k["source"] == bron)
        assert len(campagnes) == aantal, f"{bron}: {aantal} kanalen, {len(campagnes)} campagnes"


def test_de_maillink_is_kort_en_de_omleiding_draagt_de_tags():
    """Het model dat de koude mail schrijft typt deze link over. Een lange URL
    met parameters is iets wat het kan verhaspelen; /mp niet."""
    assert L.VIDEO.endswith("/mp"), L.VIDEO
    doel = KORTE_LINKS["mp"]
    tags = _tags(doel)
    assert tags["utm_source"] == MAIL_LINK["source"]
    assert tags["utm_medium"] == MAIL_LINK["medium"]
    assert tags["utm_campaign"] == MAIL_LINK["campagne"]
    assert doel.startswith(MAIL_LINK["pad"] + "?")


def test_elk_kanaal_heeft_een_eigen_korte_link():
    """Twee kanalen met dezelfde korte code betekent dat er één stil overschreven
    wordt, en dat de helft van je bezoek onder het verkeerde kanaal terechtkomt."""
    codes = [k["kort"] for k in ALLE]
    assert len(codes) == len(set(codes)), codes
    for code in codes:
        assert re.fullmatch(r"[a-z0-9-]+", code), code


def test_wat_je_plakt_is_kort_en_wat_analytics_ziet_draagt_de_tags():
    """Instagram en TikTok tonen de link letterlijk onder je naam. Wat de
    bezoeker daar ziet mag kort zijn, zolang hij op de getagde URL landt."""
    from fastapi.testclient import TestClient
    from backend.main import app

    client = TestClient(app)
    for k in ALLE:
        zichtbaar = korte_link(k, "https://omnivaleur.com")
        assert len(zichtbaar) <= 32, zichtbaar
        antwoord = client.get("/" + k["kort"], follow_redirects=False)
        assert antwoord.status_code == 307, k["kort"]
        doel = antwoord.headers["location"]
        assert _tags(doel) == {
            "utm_source": k["source"],
            "utm_medium": k["medium"],
            "utm_campaign": k["campagne"],
        }, k["kort"]


def test_een_korte_link_kaapt_geen_bestaande_pagina():
    """/th of /pin mag nooit een echte pagina overschaduwen — dan verdwijnt die
    pagina zonder dat er ergens een foutmelding komt."""
    from backend.main import app

    bezet = set()
    for route in app.routes:
        pad = getattr(route, "path", "")
        naam = getattr(getattr(route, "endpoint", None), "__name__", "")
        if naam == "omleiding":       # de korte links zelf tellen niet mee
            continue
        if pad.count("/") == 1 and "{" not in pad and pad != "/":
            bezet.add(pad)
    for k in ALLE:
        assert "/" + k["kort"] not in bezet, k["kort"]
        # StaticFiles(html=True) serveert frontend/<naam>.html op hetzelfde pad.
        assert not (REPO / "frontend" / f"{k['kort']}.html").exists(), k["kort"]


def test_geen_getagde_links_binnen_de_eigen_site():
    """Analytics bepaalt de herkomst bij binnenkomst. Komt er halverwege een
    andere utm_source langs, dan begint er een nieuwe sessie met een nieuwe
    bron: één bezoeker wordt twee bezoeken en de herkomst is weg."""
    fout = []
    for pad in (REPO / "frontend").rglob("*.html"):
        for regel in re.findall(r'href="(/[^"]*)"', pad.read_text(errors="ignore")):
            if "utm_" in regel:
                fout.append(f"{pad.name}: {regel}")
    assert not fout, "getagde interne links: " + ", ".join(fout)


def test_demolink_in_mailteksten_is_de_korte_vorm():
    """04-10-2026: Daniels videomails (en het Gemini-brein waar hij ze uit haalt)
    wezen naar de lange /mp-video zonder tags. Analytics telde elk mailbezoek als
    "direct", en een maand lang stond er 0 bezoek uit de koude mail. Alleen de korte
    /mp zet de herkomst."""
    for naam in ("docs/klantenservice-brein.md", "docs/schrijfstijl-daniel.md"):
        tekst = (REPO / naam).read_text(encoding="utf-8")
        for m in re.finditer(r"https://omnivaleur\.com/mp-video\b(?!\?)", tekst):
            regel = tekst[max(0, tekst.rfind("\n", 0, m.start())):tekst.find("\n", m.end())]
            assert "Nooit de lange" in regel or "lange /mp-video" in regel, (
                f"{naam}: lange demolink zonder tags: {regel.strip()[:120]}")


def test_videopagina_meldt_start_voortgang_en_einde():
    """De YouTube-embed zonder enablejsapi meldde niets aan Analytics, dus er was
    geen enkel kijkcijfer per bezoeker. Zonder deze drie delen blijft de meting stil."""
    html = (REPO / "frontend" / "mp-video.html").read_text(encoding="utf-8")
    assert "enablejsapi=1" in html
    assert "youtube.com/iframe_api" in html
    for naam in ("video_start", "video_progress", "video_complete"):
        assert f"'{naam}'" in html


def test_lange_maillink_telt_net_als_de_korte():
    """07-10-2026: Daniel stuurt soms /mp-video in plaats van /mp. Beide moeten in
    Analytics als mail tellen, dus de lange link zonder tags krijgt dezelfde
    omleiding. Een klik vanaf de eigen site en een zoekmachine niet, en een link
    die al tags draagt blijft gewoon de pagina."""
    from fastapi.testclient import TestClient
    from backend.main import app

    client = TestClient(app)
    mp = client.get("/mp", follow_redirects=False).headers["location"]
    lang = client.get("/mp-video", follow_redirects=False)
    assert lang.status_code == 307 and lang.headers["location"] == mp

    getagd = client.get(mp, follow_redirects=False)
    assert getagd.status_code == 200
    intern = client.get("/mp-video", follow_redirects=False,
                        headers={"referer": "https://omnivaleur.com/nl"})
    assert intern.status_code == 200
    robot = client.get("/mp-video", follow_redirects=False,
                       headers={"user-agent": "Mozilla/5.0 (compatible; Googlebot/2.1)"})
    assert robot.status_code == 200
    webmail = client.get("/mp-video", follow_redirects=False,
                         headers={"referer": "https://mail.google.com/"})
    assert webmail.status_code == 307


def test_rapport_telt_oude_bezoeken_op_de_lange_link_als_mail():
    sys.path.insert(0, str(REPO / "scripts"))
    import mp_video_rapport as R

    def rij(pad, src, med):
        return {"landingPagePlusQueryString": pad, "sessionSource": src, "sessionMedium": med}

    assert R._lange_maillink(rij("/mp-video", "(direct)", "(none)"))
    assert R._lange_maillink(rij("/mp-video", "mail.google.com", "referral"))
    assert not R._lange_maillink(rij("/mp-video?utm_source=koude-mail", "koude-mail", "email"))
    assert not R._lange_maillink(rij("/mp-video", "google", "organic"))
    assert R._lange_maillink(rij("/mp-video?utm_source=email", "email", "cold_email"))
    assert not R._lange_maillink(rij("/mp-video?utm_source=threads", "threads", "social"))
