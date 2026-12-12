/**
 * Een merk langer dan het veld toestaat (25 tekens op Marktplaats) wordt op een
 * woordgrens afgekort in plaats van de advertentie te laten falen (tfezza85, 12-12-2026).
 * Draaien:  node tests/merk-te-lang-test.js
 */
const fs = require("fs");
const src = fs.readFileSync(__dirname + "/../extension/content/shared.js", "utf8");
const m = src.match(/function merkTekortOpLengte[\s\S]*?\n  }\n/);
let fout = 0;
const eis = (ok, t) => { if (!ok) { fout++; console.error("FOUT: " + t); } else console.log("ok: " + t); };
eis(!!m, "functie bestaat");
const f = new Function(m[0] + "; return merkTekortOpLengte;")();
eis(f("New Amsterdam Surf Association", {}) === "New Amsterdam Surf", "30 tekens wordt 'New Amsterdam Surf'");
eis(f("Nike", {}) === "Nike", "kort merk blijft gelijk");
eis(f("A".repeat(30), {}).length === 25, "zonder spatie harde knip op 25");
eis(f("New Amsterdam Surf Association", { maxLength: 40 }) === "New Amsterdam Surf Association", "ruimer veld laat staan");
eis(src.includes("brand = merkTekortOpLengte(brand, el);"), "fillBrandField gebruikt het");
process.exit(fout ? 1 : 0);
