/**
 * 30-11-2026 (96e30080, Toon): een categoriepoging die niets vastlegt liet Vinted
 * weigeren met "Kies een subcategorie". herkansRubriekVinted probeert het pad nog
 * twee keer met een dichte kiezer. Draaien: node tests/extensie-vinted-rubriek-herkansing-test.js
 */
const fs = require("fs");
const bron = fs.readFileSync(__dirname + "/../extension/content/vinted.js", "utf8");
const a = bron.indexOf("function rubriekGekozenVinted");
const b = bron.indexOf("// Confirm the committed category text");
if (a < 0 || b < 0) { console.log("FOUT: herkansing niet gevonden"); process.exit(1); }
const fnBron = bron.slice(a, b);
let mislukt = 0;
const check = (n, g) => { console.log(`  ${g ? "ok  " : "FOUT"} ${n}`); if (!g) mislukt++; };
const i1 = bron.indexOf('await step("category",    () => fillCategoryVinted(item));');
check("fillForm roept de herkansing direct na de eerste poging aan",
  i1 > 0 && bron.slice(i1, i1 + 200).includes("await herkansRubriekVinted(item);"));

function maak(slagenBijPoging) {
  const moet = { zelf: false };
  const staat = { waarde: "", pogingen: 0, geklikt: 0, open: true };
  const qs = (sel) => sel.includes("catalog-select") ? ({ get value() { return staat.waarde; } })
    : sel.includes("title--input") ? ({}) : null;
  const catCellen = () => (staat.open ? [{}] : []);
  const sleep = () => Promise.resolve();
  const step = async (naam, fn) => { await fn(); };
  const clog = () => {};
  const realClickEl = () => { staat.geklikt++; staat.open = false; };
  const document = { dispatchEvent: () => {} };   // kiezer sluit niet op Escape
  const KeyboardEvent = function () {};
  const fillCategoryVinted = async () => { staat.pogingen++; if (staat.pogingen >= slagenBijPoging) { staat.waarde = "Blankets"; staat.vanOns = true; } };
  const V_PAD = { "wonen kussens": null };
  const spoor = () => {};
  const f = new Function("qs", "catCellen", "sleep", "step", "clog", "realClickEl", "document", "KeyboardEvent", "fillCategoryVinted", "V_PAD", "spoor", "staat", "moet",
    "const moetZelfKiezenVinted = () => moet.zelf; " + fnBron.replace(/rubriekVanOns/g, "staat.vanOns")
    + "; return { herkansRubriekVinted, sluitKiezerVinted };")
    (qs, catCellen, sleep, step, clog, realClickEl, document, KeyboardEvent, fillCategoryVinted, V_PAD, spoor, staat, moet);
  return { f, staat, moet };
}
(async () => {
  let t = maak(1); t.staat.waarde = "Blankets";
  await t.f.herkansRubriekVinted({ category: "wonen plaids en woondekens" });
  check("rubriek staat al: geen herkansing", t.staat.pogingen === 0);
  t = maak(2);
  const r = await t.f.herkansRubriekVinted({ category: "wonen plaids en woondekens" });
  check("tweede poging lukt: 1 herkansing, daarna klaar", r === true && t.staat.pogingen === 2 && t.staat.geklikt === 1);
  t = maak(99);
  const r2 = await t.f.herkansRubriekVinted({ category: "wonen plaids en woondekens" });
  check("blijft mislukken: precies 2 herkansingen, geen oneindige lus", r2 === false && t.staat.pogingen === 2);
  t = maak(99);
  await t.f.herkansRubriekVinted({ category: "wonen kussens" });
  check("rubriek zonder Vinted-plek: geen herkansing", t.staat.pogingen === 0);
  t = maak(2); t.staat.waarde = "T-shirts"; t.moet.zelf = true;
  await t.f.herkansRubriekVinted({ category: "heren t-shirts" });
  check("Vinteds eigen gok bij kleding telt niet als gekozen", t.staat.pogingen === 2);
  process.exit(mislukt ? 1 : 0);
})();
