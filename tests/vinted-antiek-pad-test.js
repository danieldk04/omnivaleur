// 13-12-2026, brocantedepot: "antiques" en "crystal glassware" bestaan niet op Vinted.
// Elk antiekpad moet een blad in Vinteds eigen boom zijn. Draaien: node tests/vinted-antiek-pad-test.js
const fs = require("fs"), path = require("path");
const W = path.join(__dirname, "..");
const bron = fs.readFileSync(path.join(W, "extension/content/vinted.js"), "utf8");
function blok(naam) {
  const i = bron.indexOf(`  function ${naam}(`);
  if (i < 0) return "";
  return bron.slice(i, bron.indexOf("\n  }\n", i) + 4);
}
const antiekPad = new Function(blok("keukenPad") + blok("antiekPad") + "return antiekPad;")();
const boom = JSON.parse(fs.readFileSync(path.join(W, "tests/fixtures/vinted_catalogus_en_15-10-2026.json"), "utf8")).boom;
const ouders = new Set(Object.values(boom).map((v) => String(v[1])));
const bladen = new Set(Object.keys(boom).filter((i) => !ouders.has(i)).map((i) => {
  const r = []; for (let k = i; boom[k]; k = String(boom[k][1])) r.unshift(boom[k][0]); return r.join(" > ");
}));
let fout = 0;
const check = (n, ok) => { console.log(`  ${ok ? "ok  " : "FOUT"} ${n}`); if (!ok) fout++; };
for (const [cat, titel, blad] of [
  ["antiek curiosa en brocante", "Frans Saksisch schaaltje op voet", "Dinnerware > Bowls"],
  ["antiek glas en kristal", "Kristallen karaf", "Serveware > Jugs"],
  ["antiek goud en zilver", "Zilveren theelepels", "Cutlery > Spoons"],
  ["antiek curiosa en brocante", "Wit porseleinen hertje", "Sculptures & figurines"],
  ["antiek overige antiek", "Koperen kandelaar", "Candle holders"],
  ["antiek curiosa en brocante", "Oud ding uit opa's schuur", "Decorative accessories > Ornaments"],
]) {
  const pad = antiekPad(cat, { title: titel });
  check(`${titel} -> ${blad}`, !!pad && pad.join(" > ").endsWith(blad) && bladen.has(pad.join(" > ")));
}
check("een ring blijft bij de oude weg", antiekPad("antiek goud en zilver", { title: "Zilveren ring" }) === null);
check("kleding en andere takken blijven ongemoeid", antiekPad("heren truien", { title: "Trui" }) === null);
process.exit(fout ? 1 : 0);
