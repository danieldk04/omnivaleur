/**
 * De gratis keuze wordt ook gevonden als hij niet FREE heet (zakelijk account),
 * en er wordt nooit een vakje met een bedrag gekozen.
 *
 * Draaien:  node tests/gratis-keuze-zakelijk-test.js
 */
const fs = require("fs");
const src = fs.readFileSync(__dirname + "/../extension/content/shared.js", "utf8");
const start = src.indexOf("function keuzeTekst(el)");
const eind = src.indexOf("// Staat er geen gratis keuze, dan moet");
let fout = 0;
const eis = (ok, tekst) => { if (!ok) { fout++; console.error("FOUT: " + tekst); } else console.log("ok: " + tekst); };

const vakje = (type, ...stukken) => ({
  type,
  textContent: stukken.join(""),
  querySelectorAll: () => stukken.map((t) => ({ children: [], textContent: t })),
});
function kies(vakjes) {
  const document = { querySelectorAll: () => vakjes };
  const qs = (sel) => vakjes.find((v) => sel === `[data-testid="bundle-option-${v.type}"]`) || null;
  const f = new Function("document", "qs", src.slice(start, eind) + "; return vindGratisKeuze();");
  const r = f(document, qs);
  return r ? r.type : null;
}

const plus = vakje("PLUS", "Plus", "€ 7,99", "Standaard plus extra zichtbaarheid");
const prem = vakje("PREMIUM", "Premium", "€ 14,99");
eis(kies([vakje("FREE", "Gratis", "€ 0", "Standaard zichtbaarheid"), plus, prem]) === "FREE", "particulier: FREE");
eis(kies([vakje("SMB_CORE_BUNDLE_BASIC", "Standaard", "€ 0", "4 weken zichtbaar"), plus, prem]) === "SMB_CORE_BUNDLE_BASIC", "zakelijk: Standaard voor 0 euro");
eis(kies([vakje("BUSINESS_BUNDLE_BASIC", "Standaard", "Gratis advertenties"), plus]) === "BUSINESS_BUNDLE_BASIC", "zakelijk: Standaard zonder prijs");
eis(kies([vakje("X", "Basis", "€ 0,00"), plus]) === "X", "andere naam, prijs 0");
eis(kies([plus, prem]) === null, "alleen betaald: niets");
eis(kies([vakje("B", "Standaard", "€ 2,50"), plus]) === null, "Standaard met bedrag: niets");
eis(kies([vakje("C", "Basis", "€ 0,50")]) === null, "vijftig cent is niet gratis");
eis(kies([vakje("D", "Basis", "Meer bereik")]) === null, "onbekend zonder prijs: niets");
process.exit(fout ? 1 : 0);
