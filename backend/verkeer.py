"""Teller voor uitgaand verkeer per route (01-12-2026).

WAAROM: Railway rekent uitgaand verkeer (83 GB = USD 4,17 in de cyclus 22-10 tot
22-11) maar toont geen verdeling per route. Statische bestanden komen uit de
Cloudflare-cache, dus het zijn API-antwoorden. Zonder getal per route is
optimaliseren raden.

WAT: een ASGI-laag die de bytes van elk antwoord optelt per routegroep (id's en
lange stukken vervangen) en elke 10 minuten de top 8 in het log zet, regel
"verkeer: ...". Daarna begint hij opnieuw, dus het geheugen blijft klein (max 200
sleutels). Telt het lichaam zoals het de app verlaat (na gzip van de app zelf).
"""
from __future__ import annotations

import logging
import re
import time

logger = logging.getLogger(__name__)

_ID = re.compile(r"^(?:[0-9a-fA-F-]{16,}|\d+)$")
_MAX_SLEUTELS = 200
_ELKE_SECONDEN = 600


def groep(pad: str) -> str:
    delen = [("{id}" if _ID.match(d) else d[:30]) for d in pad.split("/") if d]
    return "/" + "/".join(delen[:4])


class VerkeerTeller:
    def __init__(self, app):
        self.app = app
        self.bytes: dict[str, int] = {}
        self.aantal: dict[str, int] = {}
        self.sinds = time.monotonic()

    def _tel(self, sleutel: str, n: int) -> None:
        if sleutel not in self.bytes and len(self.bytes) >= _MAX_SLEUTELS:
            sleutel = "(overig)"
        self.bytes[sleutel] = self.bytes.get(sleutel, 0) + n
        self.aantal[sleutel] = self.aantal.get(sleutel, 0) + 1

    def _log_en_reset(self) -> None:
        if not self.bytes:
            self.sinds = time.monotonic()
            return
        totaal = sum(self.bytes.values())
        top = sorted(self.bytes.items(), key=lambda kv: -kv[1])[:8]
        regel = "; ".join(f"{k} {v / 1048576:.1f} MB ({self.aantal[k]}x)" for k, v in top)
        logger.info("verkeer %.0f s, totaal %.1f MB: %s",
                    time.monotonic() - self.sinds, totaal / 1048576, regel)
        self.bytes.clear()
        self.aantal.clear()
        self.sinds = time.monotonic()

    async def __call__(self, scope, receive, send):
        if scope.get("type") != "http":
            return await self.app(scope, receive, send)
        sleutel = f'{scope.get("method", "?")} {groep(scope.get("path", ""))}'
        n = 0

        async def send_telt(bericht):
            nonlocal n
            if bericht.get("type") == "http.response.body":
                n += len(bericht.get("body") or b"")
            await send(bericht)

        try:
            await self.app(scope, receive, send_telt)
        finally:
            try:
                self._tel(sleutel, n)
                if time.monotonic() - self.sinds >= _ELKE_SECONDEN:
                    self._log_en_reset()
            except Exception:  # noqa: BLE001
                pass
