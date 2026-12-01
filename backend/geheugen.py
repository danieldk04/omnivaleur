"""Geheugenbeheer voor de Railway-server (01-12-2026).

WAAROM DIT BESTAAT
Railway rekent geheugen per GB-minuut en dat was in de cyclus 22 okt tot 22 nov
73% van de rekening (USD 13,87 van 18,92). De grafiek van de laatste week liet
een zaagtand zien: het geheugen liep per dag op tot 4 à 5 GB en viel alleen terug
bij een herstart (elke deploy). Terwijl het proces na een verse start op zo'n
150 tot 200 MB zit.

OORZAAK (aannemelijk, nog te bevestigen aan de nieuwe grafiek)
Ons eigen werk draait in tot 48 werkdraden (zie lifespan in main.py), en glibc
geeft elke werkdraad een eigen geheugengebied (arena). Grote antwoorden en
lijsten van duizenden artikelen worden daar opgebouwd en vrijgegeven, maar de
arena geeft het geheugen niet aan het besturingssysteem terug. Dat is een
bekende valkuil bij Python met veel draden, geen lek in onze eigen code.

WAT HIER GEBEURT
1. `beperk_arenas()` zet het aantal arena's op 2 (M_ARENA_MAX), vóór de eerste
   werkdraad. Moet dus bovenaan main.py draaien, niet later.
2. `trim_lus()` roept elke 5 minuten malloc_trim(0) aan: dat geeft vrije
   geheugenpagina's terug. Elke keer staat de RSS in het log, zodat de winst
   meetbaar is ("geheugen: ... MB -> ... MB").
Beide doen niets op een systeem zonder glibc (Mac, Windows): dan stil overslaan.
"""
from __future__ import annotations

import asyncio
import ctypes
import logging

logger = logging.getLogger(__name__)

_M_ARENA_MAX = -8


def _libc():
    try:
        return ctypes.CDLL("libc.so.6")
    except OSError:
        return None


def beperk_arenas(maximaal: int = 2) -> bool:
    libc = _libc()
    if libc is None:
        return False
    try:
        return bool(libc.mallopt(_M_ARENA_MAX, maximaal))
    except Exception:  # noqa: BLE001
        return False


def rss_mb() -> float | None:
    try:
        with open("/proc/self/status", encoding="utf-8") as f:
            for regel in f:
                if regel.startswith("VmRSS:"):
                    return int(regel.split()[1]) / 1024
    except OSError:
        pass
    return None


def trim_nu() -> tuple[float | None, float | None]:
    voor = rss_mb()
    libc = _libc()
    if libc is not None:
        try:
            libc.malloc_trim(0)
        except Exception:  # noqa: BLE001
            pass
    return voor, rss_mb()


async def trim_lus(elke_seconden: int = 300) -> None:
    while True:
        await asyncio.sleep(elke_seconden)
        try:
            voor, na = await asyncio.to_thread(trim_nu)
            if voor is not None and na is not None:
                logger.info("geheugen: %.0f MB -> %.0f MB na trim", voor, na)
        except Exception as e:  # noqa: BLE001
            logger.warning("geheugentrim mislukt: %s", e)
