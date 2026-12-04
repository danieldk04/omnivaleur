---
name: revaleur-koppelen-controle
description: Eenmalig: controleert of alle Shopify-artikelen van Daniel aan het Revaleur-kanaal gekoppeld zijn, zonder tweelingen
---

Je werkt aan Omnivaleur/Revaleur in /Users/danieldekoning/Projects/omnivaleur. Lees CLAUDE.md en de onderste regels van docs/team-notes.md (03-12-2026: "Revaleur is een kanaal in Omnivaleur" en het koppelen van de 303 Shopify-artikelen) en revaleur/docs/koppeling.md.

Hartslag: begin met `python3.13 scripts/escaleren.py routine begin revaleur-koppelen-controle`, eindig met `routine klaar revaleur-koppelen-controle "samenvatting"` of `routine mislukt revaleur-koppelen-controle "reden"`.

Controleer met de Omnivaleur-database (.env in de repo, SUPABASE_URL en SUPABASE_SERVICE_KEY, python3.13 met supabase):
1. Tabel listings, platform 'revaleur': hoeveel active, pending, error. Verwacht: rond de 303 active, 0 pending, 0 error. Geen platform_listing_id die met 'omv-' begint bij artikelen die ook een actieve Shopify-listing hebben (dat zou een tweeling zijn).
2. Staan er nog rijen op pending ouder dan 30 minuten, dan loopt de herstelronde (backend/services/publicatie_herstel.py, elke 10 minuten, 25 per ronde) vast: lees de error_message van nieuwe fouten en zoek de oorzaak in backend/platforms/revaleur.py en revaleur/shop_api/plaatsen.py.
3. https://revaleur-shop.pages.dev/search-index.json (met browser-User-Agent): geen handles die eindigen op '-imp-' plus 8 hextekens (dat waren de tweelingen van de eerste poging), en het aantal producten is niet gedaald ten opzichte van 257.
4. Nooit iets aan Shopify veranderen, nooit revaleur.com omzetten, niets betalen.

Repareer zelf wat misgaat als het binnen deze code valt (tests in revaleur/tests en tests/test_revaleur_kanaal.py moeten groen blijven, daarna committen bij naam, pushen naar main, `bash revaleur/sync_naar_shoprepo.sh`, en https://omnivaleur.com/health controleren). Voeg onderaan docs/team-notes.md een gedateerde regel met de uitkomst toe, commit en push. Rapporteer aan Daniel in vier blokjes met urgentielabels (zie CLAUDE.md).