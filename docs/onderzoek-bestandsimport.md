# Onderzoek: bestandsimport door de klant zelf (28-11-2026, Claude, opdracht Daniel)

Aanleiding: JSN Modelautos vroeg of hij items kan importeren met een bestand (export van zijn webshop).
Stand nu: wij lezen een webshop voor de klant in (JouwWeb via sitemap + schema.org in
`backend/platforms/webshop_lezer.py`, WooCommerce en Shopify via koppeling). Een bestand door de klant zelf
uploaden bestaat niet. Magento (Egbert) en ShopFactory (karaoke-jo) wachten op een exportbestand.

## Wat al klaarstaat
- De rails: elke bron levert "scanregels" (titel, prijs, foto's, omschrijving, merk, maat, sku, is_closed;
  zie `woocommerce_scan.naar_scanregel`). Een bestandsimport hoeft alleen een nieuwe lezer te zijn die
  dezelfde regels maakt; matching, rubrieken en bulk-import blijven gelijk.
- `python-multipart` staat in requirements (bestanden uploaden kan al, zie `backend/api/uploads.py`).

## Per leverancier (bron per regel; NIET GEMETEN = niet met een echt bestand gecontroleerd)
| Leverancier | Productexport door klant | Foto's in het bestand | API-route |
|---|---|---|---|
| Shopify | Ja, CSV (Producten > Exporteren) | Ja, kolom Image Src (publieke URL) | Hebben we al (koppeling) |
| WooCommerce | Ja, CSV (Producten > Exporteren) | Ja, kolom Images (URL's) | Hebben we al (koppeling) |
| Wix | Ja, CSV, max 5.000 rijen per bestand, geen digitale producten | Ja, productImageUrl, tot 15 per product, gescheiden door ; (varianten en media op eigen rijen) | Wix Stores API via een Wix-app met OAuth: zwaar, goedkeuring nodig. NIET GEMETEN |
| Squarespace | Ja, CSV | Hosted image-URL's alleen bij import gedocumenteerd; export NIET GEMETEN | Commerce API: sleutel (Instellingen > Geavanceerd > Developer API Keys, rechten Products en Inventory), alleen met Commerce Advanced-abonnement |
| Magento | Ja, CSV (System > Data Transfer > Export), ~80 kolommen, via wachtrij/cron | Nee, alleen relatieve paden (`/m/b/naam.jpg`); volledige URL = winkeladres + `/media/catalog/product` + pad. NIET GEMETEN | REST met integratietoken, door de klant te maken |
| GoDaddy webshop | Ja, CSV | NIET GEMETEN | Niet onderzocht |
| Lightspeed eCom | Ja (catalogus-export CSV), NIET GEMETEN of foto-URL's meekomen | Onbekend | API-sleutel + geheim per winkel, NIET GEMETEN |
| JouwWeb | Nee: geen productexport (alleen bestellingen en facturen) | n.v.t. | Geen. Sitemap-lezer werkt al |
| ShopFactory | Onbekend | Onbekend | Onbekend |
| Mijnwebwinkel, Webador, Shoptrader | Niet gevonden, NIET GEMETEN | | |

## Betrouwbaarheid
- Het kritieke punt is de foto. Zonder publieke foto-URL in het bestand heeft een item geen foto en kan niet
  naar Marktplaats of Vinted. Shopify, Woo en Wix leveren URL's; Magento alleen paden (winkeladres nodig).
- Foto-URL's verwijzen naar de winkel zelf: haal ze binnen zolang die winkel bestaat (wij spiegelen foto's al:
  `photo_mirror`).
- Elke leverancier heeft eigen kolomnamen en varianten (meerdere rijen per product, Shopify: Handle). Per
  leverancier een eigen lezer plus een test met een ECHT bestand; een algemene "wijs kolommen aan"-stap is
  kwetsbaar voor fouten bij leken.
- Uitverkocht, verborgen en digitale producten moeten eruit; verzendkosten niet overnemen.
- Bestandsgrootte en 500-artikelengrens (inleesservice) moeten aan de serverkant afgedwongen worden.

## Advies
1. Eerst laten zien wie het vraagt: klanten met Shopify/Woo hebben al de koppeling; JouwWeb heeft de sitemap-lezer.
   Alleen Wix, Squarespace, Magento en kleine pakketten blijven over, en dat zijn weinig aanvragen (3 tot nu toe).
2. Bouwen in kleine stappen: een lezer voor Shopify-CSV-vorm en Woo-CSV-vorm (zelfde kolommen als de meeste
   anderen), dan Wix, dan Magento met winkeladres. Elk pas live na een test met een echt klantbestand.
3. API per leverancier alleen als een groep klanten erom vraagt: Wix en Squarespace vragen een goedgekeurde app of
   duur abonnement, dus bestandsimport is daar de goedkopere route.
