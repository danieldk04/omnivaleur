/**
 * De gratis-keuze ("Hoe wil je adverteren?") wordt afgewacht voor er geplaatst wordt.
 *
 * WAAROM (11-12-2026, Deco & Stones): drie zoekertjes bleven onderaan hangen bij
 * "Plaats je gratis advertentie" met "Free option: knop niet gevonden". De
 * keuze was nog niet getekend toen de extensie één keer klikte en doorging.
 *
 * Draaien:  node tests/gratis-keuze-wachten-test.js
 */
const fs = require("fs");
const src = fs.readFileSync(__dirname + "/../extension/content/shared.js", "utf8");
let fout = 0;
const eis = (ok, tekst) => { if (!ok) { fout++; console.error("FOUT: " + tekst); } else console.log("ok: " + tekst); };

const wacht = src.indexOf("for (let i = 0; i < 30 && !vindGratisKeuze(); i++) await sleep(500);");
const klik = src.indexOf("let gratisGekozen = await klikGratis();");
const plaats = src.indexOf("btn.click();\n    clog(\"plaatsen: op de knop geklikt");
eis(wacht > 0, "er wordt tot 15 seconden op de gratis-keuze gewacht");
eis(klik > wacht, "pas na het wachten wordt geklikt");
eis(plaats > klik, "de plaatsknop komt na de gratis-keuze");
eis(/niet gevonden/.test(src.slice(klik, klik + 300)), "bij 'niet gevonden' wordt opnieuw geprobeerd");
eis(src.includes("_laatsteGratisKlik = gratisGekozen;"), "de uitkomst blijft in de foutmelding");
process.exit(fout ? 1 : 0);
