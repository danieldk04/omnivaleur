# Koppeling Revaleur en Omnivaleur

De enige verbinding. Twee berichten, beide met HMAC-SHA256 over de ruwe body in de header `X-Revaleur-Signature`, gedeeld geheim in
`REVALEUR_KOPPELING_GEHEIM` (Revaleur) en `REVALEUR_KOPPELING_GEHEIM` (Omnivaleur, in `backend/config.py` als `revaleur_koppeling_geheim`). Zonder geheim weigert elke kant alles.

| Richting | Adres | Body | Doel |
|---|---|---|---|
| Revaleur naar Omnivaleur | `POST https://omnivaleur.com/api/koppeling/revaleur/verkocht` | `{sku, bestelling, prijs}` | verkocht op revaleur.com: artikel van Marktplaats, Vinted, eBay af (`handle_item_sold`, platform `revaleur`) |
| Omnivaleur naar Revaleur | `POST https://api-production-a52c044e.up.railway.app/api/revaleur/koppeling/afmelden` | `{sku}` | elders verkocht: artikel van revaleur.com af (status `verkocht`, site opnieuw bouwen) |

Code: `revaleur/shop_api/koppeling.py` en `checkout.py` (Revaleur), `backend/api/revaleur_koppeling.py` (Omnivaleur).

- Mislukt de melding naar Omnivaleur, dan blijft `bestellingen.omnivaleur_gemeld_op` leeg; de bestelling zelf staat vast. Een herhaalronde (nog te bouwen) probeert die opnieuw.
- Omnivaleur naar Revaleur is gebouwd (27-11-2026): `handle_item_sold` roept `meld_aan_revaleur` aan (`backend/api/revaleur_koppeling.py`). Het doet niets zolang `REVALEUR_API_URL` of `REVALEUR_KOPPELING_GEHEIM` op Omnivaleurs Railway ontbreekt, en alleen voor artikelen van de Revaleur-klant.
- Artikelen zijn gekoppeld op `sku` (artikelnummer, uniek per artikel; Omnivaleur: `items.sku` van de Revaleur-klant).

## Revaleur als kanaal in Omnivaleur (03-12-2026)
Zonder Shopify moet er een manier zijn om nieuwe artikelen in de winkel te krijgen. Dat gaat nu zoals elk ander kanaal:
in Omnivaleur publiceer je een artikel naar **Revaleur** (alleen zichtbaar op het Revaleur-account, `settings.revaleur_user_id`,
via een rij `platform_credentials` met platform `revaleur`; er is geen Connect-knop).

| Omnivaleur | Revaleur-adres (ondertekend) | Wat er gebeurt |
|---|---|---|
| publiceren (`create_listing`) | `POST /api/revaleur/koppeling/plaatsen` `{sku, titel, beschrijving, prijs, retail, merk, type, fotos}` | nieuw artikel, of het bestaande met dezelfde sku bijwerken (ook de Shopify-import: nooit dubbel); in de collecties all, latest-products-1, merk en categorie; site opnieuw bouwen |
| afmelden (`delete_listing`) | `POST .../verbergen` `{id}` | status verborgen (niet verkocht) |
| prijs wijzigen | `POST .../prijs` `{id, prijs}` | nieuwe prijs |
| peiling (`get_listing_status`) | `POST .../status` `{id}` | beschikbaar = active, verborgen/onbekend = not_found (na 2x delisted); verkocht komt alleen met bewijs via /verkocht |

- Advertentienummer in `listings` is het product-id (`omv-<sku>` voor nieuwe, het Shopify-id voor overgezette). Titel: `shopify_title` als die er is, anders de Engelse titel. Prijs: `price_shopify` als die er is (de webshopprijs), anders de gewone prijs.
- Foto's: alleen adressen uit Omnivaleurs eigen opslag (Supabase of img.omnivaleur.com). Een vreemd adres (Marktplaats, Vinted) wordt eerst gekopieerd; lukt dat niet, dan gaat die foto niet mee, en zonder foto weigert het plaatsen (04-12-2026: vier artikelen met dode Marktplaats-foto's).
- Een artikel dat op een ander kanaal al verkocht is, weigert het kanaal (`elders_verkocht` in `backend/platforms/revaleur.py`); opnieuw verkopen gaat via een kopie.
- Code: `backend/platforms/revaleur.py`, `naar_revaleur` in `backend/api/revaleur_koppeling.py`, `revaleur/shop_api/plaatsen.py`. Tests: `tests/test_revaleur_kanaal.py`, `revaleur/tests/test_plaatsen.py`.
- Staat het artikel nog actief op Shopify (Daniel, 03-12: "liefst uit Shopify"), dan haalt Omnivaleur titel, html-tekst, merk, type, prijs en tags uit Shopify en stuurt `koppel_alleen` en `shopify_id` mee. Revaleur koppelt dan op het Shopify-product-id (= het product-id van de overzetting), laat de inhoud staan, zet de sku op die van Omnivaleur (Omnivaleur en Shopify verschillen soms: IMP-07733570 tegen 1003; anders vindt een verkoop het stuk niet terug) en verbergt een eerder aangemaakte `omv-`-tweeling. Foto's blijven altijd die van Omnivaleur.
- Site-bouw is gebundeld: hoogstens één Cloudflare-bouw per minuut (`BOUW_NA_SECONDEN` in `shop_api/koppeling.py`; gratis zijn er 500 per maand).
