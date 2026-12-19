"""Samengevoegde overstappagina's sturen per taal door naar de pagina die bleef."""
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.api import content


def test_doorverwijzing(monkeypatch):
    app = FastAPI()
    app.include_router(content.router)
    client = TestClient(app)
    for oud, nieuw in [
        ("/crosslisting/how-to-crosslist-from-etsy-to-ebay-automatically-for-resellers", "/crosslisting/etsy-to-ebay-crosslisting"),
        ("/crosslisting/how-to-crosslist-from-marktplaats-to-shopify", "/crosslisting/marktplaats-to-shopify-crosslisting"),
        ("/nl/crosslisten/how-to-crosslist-from-marktplaats-to-shopify", "/nl/crosslisten/marktplaats-naar-shopify-crosslisting"),
        ("/nl/crosslisten/marktplaats-naar-etsy-crosslisting", "/nl/crosslisten/marktplaats-naar-etsy-crosslisten"),
        ("/crosslisting/marktplaats-to-etsy-crosslisting-2026", "/crosslisting/cross-list-from-marktplaats-to-etsy"),
    ]:
        r = client.get(oud, follow_redirects=False)
        assert (r.status_code, r.headers["location"]) == (301, nieuw), oud
