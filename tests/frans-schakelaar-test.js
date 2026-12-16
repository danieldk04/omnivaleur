/**
 * Mieneke (Voordeelsieraden), 15-12-2026: "Zoekertje ook in het Frans" standaard aan op 2dehands.
 * Nagemeten op het echte formulier: input#syi-multilingual-switch-input, daarna verschijnen
 * title_fr-BE en description_fr-BE (door 2dehands vertaald). Deze proef draait de ECHTE code
 * uit shared.js op een nagemaakt formulier.  Draaien: node tests/frans-schakelaar-test.js
 */
const fs = require("fs"), path = require("path"), vm = require("vm");
let mislukt = 0;
const check = (n, ok, u) => { if (ok) console.log(`  ok   ${n}`); else { mislukt++; console.log(`  FOUT ${n}${u ? " — " + u : ""}`); } };

function formulier({ klikWerkt = true, vertaling = true } = {}) {
  const f = { sw: null, titel: { _v: "", get value() { return this._v; }, set value(v) { this._v = v; } },
              besch: { _v: "", value: "", textContent: "" } };
  f.sw = { tagName: "INPUT", type: "checkbox", id: "syi-multilingual-switch-input", checked: false,
    click() { if (!klikWerkt) return; this.checked = !this.checked;
      if (this.checked && vertaling) { f.titel._v = "Titre"; f.besch.value = "Description"; } } };
  return f;
}
function draai(f) {
  const document = {
    querySelector(sel) {
      if (sel === "input#syi-multilingual-switch-input" || sel === '#syi-multilingual-switch input[type="checkbox"]') return f.sw;
      if (sel === 'input[name="title_fr-BE"]') return f.sw.checked ? f.titel : null;
      if (sel === '[name="description_fr-BE"]') return f.sw.checked ? f.besch : null;
      return null;
    },
    querySelectorAll() { return []; }, getElementById() { return null; },
    documentElement: {}, contains() { return true; }, body: { innerText: "" },
  };
  const sandbox = { console: { log: (...a) => { if (process.env.DBG) console.log(...a); }, warn() {} }, setTimeout, clearTimeout, setInterval, clearInterval, document,
    MutationObserver: class { observe() {} disconnect() {} }, Event: class {}, KeyboardEvent: class {}, InputEvent: class {},
    chrome: { runtime: { sendMessage(m, cb) { if (cb) cb(); } } } };
  sandbox.window = sandbox;
  sandbox.window.HTMLSelectElement = class {}; sandbox.window.HTMLInputElement = function () {};
  Object.defineProperty(sandbox.window.HTMLInputElement.prototype, "value", { set(v) { this._v = v; }, configurable: true }); sandbox.window.HTMLTextAreaElement = function () {};
  vm.createContext(sandbox);
  vm.runInContext(fs.readFileSync(path.join(__dirname, "..", "extension", "content", "shared.js"), "utf8"), sandbox);
  return sandbox.window.CL;
}
(async () => {
  { const f = formulier(); const u = await draai(f).zetFransAan({ tweedehands_frans: "aan" });
    check("aan: schakelaar aan en vertaling binnen", u === true && f.sw.checked, `u=${u} aan=${f.sw.checked} t=${f.titel._v}`); }
  { const f = formulier(); const u = await draai(f).zetFransAan({});
    check("zonder instelling: niets aangeraakt", u === null && !f.sw.checked); }
  { const f = formulier(); const u = await draai(f).zetFransAan({ tweedehands_frans: "uit" });
    check("instelling uit: niets aangeraakt", u === null && !f.sw.checked); }
  { const f = formulier({ vertaling: false }); const u = await draai(f).zetFransAan({ tweedehands_frans: "aan" });
    check("geen vertaling: schakelaar weer uit, geen fout", u === false && !f.sw.checked); }
  { const f = formulier({ klikWerkt: false }); const u = await draai(f).zetFransAan({ tweedehands_frans: "aan" });
    check("klik werkt niet: false, geen fout", u === false); }
  { const f = formulier(); f.sw.checked = true; f.titel._v = "x"; f.besch.value = "y";
    const u = await draai(f).zetFransAan({ tweedehands_frans: "aan" });
    check("stond al aan: blijft aan", u === true && f.sw.checked); }
  { const f = formulier(); f.sw.checked = true; f.besch.value = "y";
    f.titel._v = "Grande bague pour dames en or 14 carats avec un diamant taille poire très luxueuse"; f.titel.dispatchEvent = () => {};
    const u = await draai(f).zetFransAan({ tweedehands_frans: "aan" });
    check("te lange Franse titel: ingekort tot 60", u === true && f.titel.value.length <= 60 && f.titel.value.startsWith("Grande bague"), `${f.titel.value.length}`); }
  console.log(mislukt ? `\n${mislukt} FOUT` : "\nalles goed"); process.exit(mislukt ? 1 : 0);
})();
