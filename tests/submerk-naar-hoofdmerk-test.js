/**
 * Klant a65cf085, 04-12-2026: "LEGO City" en "LEGO Technic" in Speelgoed >
 * Duplo en Lego op Marktplaats geweigerd met "These fields were left empty on
 * the form: brand". "LEGO" (57x) en "LEGO Duplo" lukten wel: de merkkiezer kent
 * het submerk niet. Nu valt _mwFillBrand terug op het hoofdmerk, alleen bij een
 * EXACTE pil.
 *
 * Draait de ECHTE _mwFillBrand uit background.js, nu en (met --oud) van voor
 * de reparatie via git show.
 * Draaien: node tests/submerk-naar-hoofdmerk-test.js
 */
const fs = require("fs");
const path = require("path");
const vm = require("vm");
const { execSync } = require("child_process");

const WORTEL = path.join(__dirname, "..");
let mislukt = 0;
function check(naam, ok, uitleg) {
  if (ok) { console.log(`  ok   ${naam}`); return; }
  mislukt++;
  console.log(`  FOUT ${naam}${uitleg ? " — " + uitleg : ""}`);
}

function haalFunctie(bron) {
  const start = bron.indexOf("async function _mwFillBrand(");
  let diepte = 0, i = bron.indexOf("{", start);
  for (; i < bron.length; i++) {
    if (bron[i] === "{") diepte++;
    else if (bron[i] === "}") { diepte--; if (diepte === 0) break; }
  }
  return bron.slice(start, i + 1);
}

// Nepformulier: een merkveld dat een modal opent met pillen; typen in het
// zoekveld filtert de lijst op "bevat".
function pagina(merken) {
  const trigger = { value: "", scrollIntoView() {}, focus() {}, click() { modalOpen = true; } };
  let modalOpen = false, filter = "";
  const zoekveld = { focus() {} };
  const pil = (t) => ({ textContent: t, offsetParent: {}, scrollIntoView() {}, getAttribute: () => null,
    click() { trigger.value = t; modalOpen = false; } });
  const modal = {
    querySelectorAll: () => merken.filter((m) => !filter || m.toLowerCase().includes(filter)).map(pil),
    querySelector: (q) => (q.includes("input") ? zoekveld : null),
    dispatchEvent() {},
  };
  const document = {
    querySelector: (q) => {
      if (q.includes("attribute-autocomplete")) return trigger;
      if (q.includes("ReactModal__Content") || q.includes("dialog")) return modalOpen ? modal : null;
      return null;
    },
    dispatchEvent() {},
    execCommand: (cmd, _, tekst) => { if (cmd === "insertText") filter = String(tekst).toLowerCase(); return true; },
  };
  return { trigger, document };
}

async function draai(bron, merk, merken) {
  const p = pagina(merken);
  const zand = { document: p.document, setTimeout, Date, KeyboardEvent: function () {}, console };
  vm.createContext(zand);
  vm.runInContext(haalFunctie(bron) + "; this._f = _mwFillBrand;", zand);
  const ok = await zand._f(merk);
  return { ok, waarde: p.trigger.value };
}

(async () => {
  const nu = fs.readFileSync(path.join(WORTEL, "extension/background.js"), "utf8");
  const versies = [["nu", nu]];
  if (process.argv.includes("--oud")) {
    versies.push(["oud", execSync("git show HEAD:extension/background.js", { cwd: WORTEL }).toString()]);
  }
  const MERKEN = ["LEGO", "LEGO Duplo", "Playmobil", "Mega Bloks"];
  for (const [naam, bron] of versies) {
    console.log(`${naam}:`);
    let r = await draai(bron, "LEGO City", MERKEN);
    check(`${naam} LEGO City wordt LEGO`, r.ok && r.waarde === "LEGO", JSON.stringify(r));
    r = await draai(bron, "LEGO Technic", MERKEN);
    check(`${naam} LEGO Technic wordt LEGO`, r.ok && r.waarde === "LEGO", JSON.stringify(r));
    r = await draai(bron, "LEGO Duplo", MERKEN);
    check(`${naam} LEGO Duplo blijft LEGO Duplo`, r.ok && r.waarde === "LEGO Duplo", JSON.stringify(r));
    r = await draai(bron, "Mega Construx", MERKEN);
    check(`${naam} Mega Construx landt niet op Mega Bloks`, !r.ok && r.waarde === "", JSON.stringify(r));
  }
  process.exit(mislukt ? 1 : 0);
})();
