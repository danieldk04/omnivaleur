// 12-12-2026, tfezza85: "Universele maat" bleef bij petten leeg, terwijl de
// lijst "One size fits all" biedt. Draaien: node tests/universele-maat-pet-test.js
const fs = require("fs"), path = require("path"), vm = require("vm");
const { execSync } = require("child_process");
const WORTEL = path.join(__dirname, "..");
function laadCL(bron) {
  const zand = { console: { log() {}, warn() {}, error() {} }, setTimeout, clearTimeout,
    Event: function (t) { this.type = t; },
    MutationObserver: function () { this.observe = () => {}; this.disconnect = () => {}; } };
  zand.window = zand; zand.self = zand;
  zand.document = { body: { click() {}, contains: () => false }, querySelectorAll: () => [], querySelector: () => null,
    getElementById: () => null, createElement: () => ({ style: {}, setAttribute() {}, appendChild() {} }), addEventListener() {} };
  zand.HTMLSelectElement = function () {};
  Object.defineProperty(zand.HTMLSelectElement.prototype, "value", { configurable: true,
    get() { return this._v || ""; }, set(v) { this._v = v; } });
  vm.createContext(zand); vm.runInContext(bron, zand, { filename: "shared.js" });
  return zand.window.CL;
}
const PET = ["57 cm (M, 7⅛ inch) of minder", "58 of 59 cm (L, 7¼ of ⅜ inch)", "60 cm (XL, 7½ inch) of meer", "One size fits all"];
function kies(CL, maat) {
  const el = { tagName: "SELECT", dispatchEvent() { return true; },
    options: [{ value: "", text: "Kies..." }].concat(PET.map((t) => ({ value: t, text: t }))) };
  CL.kiesMetTerugval(el, "Maat", maat);
  return el._v || "";
}
const nu = laadCL(fs.readFileSync(path.join(WORTEL, "extension/content/shared.js"), "utf8"));
const oud = laadCL(execSync("git show 07755ea8:extension/content/shared.js", { cwd: WORTEL, maxBuffer: 1 << 24 }).toString());
let fout = 0;
const check = (naam, ok) => { console.log(`  ${ok ? "ok  " : "FOUT"} ${naam}`); if (!ok) fout++; };
check("oude code liet de maat leeg", kies(oud, "Universele maat") === "");
check("Universele maat wordt One size fits all", kies(nu, "Universele maat") === "One size fits all");
check("een echte maat blijft een echte maat", kies(nu, "58") === PET[1]);
process.exit(fout ? 1 : 0);
