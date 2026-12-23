/**
 * 23-12-2026 (platformcontrole): Vinted vult het kleurveld zelf uit de foto's, 0,3 s na
 * de rubriek. fillColourVinted zag "veld niet leeg" en meldde "ok": een roze jas kreeg
 * Blauw, blauwe schoentjes Wit. Live gemeten op vinted.nl/items/new.
 * Draait de echte functies, oud (93a59984) tegen nieuw. node tests/vinted-voorgevulde-kleur-test.js
 */
const fs = require("fs");
const path = require("path");
const vm = require("vm");
const { execFileSync } = require("child_process");
const WORTEL = path.join(__dirname, "..");
const NIEUW = fs.readFileSync(path.join(WORTEL, "extension/content/vinted.js"), "utf8");
let OUD = null;
try {
  OUD = execFileSync("git", ["show", "93a59984:extension/content/vinted.js"],
    { cwd: WORTEL, maxBuffer: 1e8, stdio: ["ignore", "pipe", "ignore"] }).toString();
} catch (_) { console.log("  (oude versie niet in deze kopie, alleen de nieuwe wordt getest)"); }

let mislukt = 0;
const check = (n, g, u) => { console.log(`  ${g ? "ok  " : "FOUT"} ${n}${g ? "" : " — " + u}`); if (!g) mislukt++; };

function functieUit(bron, naam) {
  const m = new RegExp(`\\n  (?:async )?function ${naam}\\(`).exec(bron);
  return bron.slice(m.index, bron.indexOf("\n  }\n", m.index) + 4);
}
const blok = (bron, begin) => bron.slice(bron.indexOf(begin), bron.indexOf("\n  };\n", bron.indexOf(begin)) + 5);

// Het paneel zoals gemeten: een kopje "Suggested" met Vinteds gok, daaronder alle tegels,
// aria-checked op de tegel, hooguit twee kleuren, veld toont de gekozen namen.
async function draai(bron, kleur, voorgevuld) {
  const NAMEN = ["Black", "White", "Pink", "Blue", "Navy", "Red"];
  let gekozen = [...voorgevuld];
  let open = false, tegels = [];
  const veld = { offsetParent: {}, scrollIntoView() {}, get value() { return gekozen.join(", "); } };
  const titel = {};
  const tegel = (naam) => ({
    naam, isConnected: true, scrollIntoView() {}, textContent: naam, firstElementChild: null,
    get outerHTML() { return naam + gekozen.includes(naam); },
    getAttribute: (a) => (a === "aria-checked" ? String(gekozen.includes(naam)) : null),
    querySelector: (s) => (/color_code_/.test(s) && !/aria/.test(s)
      ? { dataset: { testid: "color_code_" + naam.toUpperCase() }, vader: naam } : null),
  });
  const klik = (el) => {
    if (el === titel) { open = false; tegels = []; return; }
    if (el === veld) { open = true; tegels = [...voorgevuld, ...NAMEN].map(tegel); return; }
    const naam = el.naam || el.vader;
    if (!naam) return;
    if (gekozen.includes(naam)) gekozen = gekozen.filter((x) => x !== naam);
    else if (gekozen.length < 2) gekozen.push(naam);
  };
  const s = {
    console, sleep: async () => {}, clog: () => {}, CL: undefined,
    COLOUR_TRIGGER_SEL: "KLEUR", OTHER_TRIGGER_SEL: "ANDER", kleurDiagnose: "",
    qs: (sel) => (sel === "KLEUR" ? veld : titel),
    document: {
      querySelector: () => (open ? { querySelectorAll: () => tegels } : null),
      querySelectorAll: (sel) => (/filter-grid-option/.test(sel) ? tegels : []),
    },
    waitUntil: async (f) => !!f(),
    realClickEl: klik, humanClickEl: klik,
    openDropdownVinted: async (t, isOpen) => { if (!isOpen()) klik(t); return isOpen(); },
    fillAttributeVinted: async () => { throw new Error("generieke invuller hoort hier niet"); },
  };
  vm.createContext(s);
  vm.runInContext([
    blok(bron, "const COLOUR_MAP = {"), blok(bron, "const AFWERKING_MAP = {"),
    ...["colourOptionEls", "colourScopes", "colourOptionLabel", "colourOptionChecked", "clickColourOption",
      "anyOptionEls", "findColourOption", "woordTreffer", "kaartKleur", "parseColours", "fillColourVinted"]
      .map((n) => functieUit(bron, n)),
    `globalThis.__uit = fillColourVinted({ color: ${JSON.stringify(kleur)}, title: "" });`,
  ].join("\n"), s);
  return { ok: await s.__uit, veld: veld.value };
}

(async () => {
  if (OUD) {
    const r = await draai(OUD, "Roze", ["Blue"]);
    check("oude code liet Vinteds gok staan en meldde ok", r.ok && r.veld === "Blue", JSON.stringify(r));
  }
  for (const [naam, kleur, vooraf, wil] of [
    ["leeg veld", "Roze", [], "Pink"],
    ["verkeerde gok", "Roze", ["Blue"], "Pink"],
    ["twee verkeerde gokken", "Roze", ["Blue", "White"], "Pink"],
    ["goede gok blijft staan", "Blauw", ["Blue"], "Blue"],
    ["goede gok plus een verkeerde", "Blauw", ["White", "Blue"], "Blue"],
    ["onbekende kleur: Vinteds gok blijft", "xyzzy", ["Blue"], "Blue"],
  ]) {
    const r = await draai(NIEUW, kleur, vooraf);
    check(naam, r.veld === wil && (r.ok || kleur === "xyzzy"), JSON.stringify(r));
  }
  console.log(mislukt ? `\n${mislukt} controle(s) mislukt` : "\nAlles goed.");
  process.exit(mislukt ? 1 : 0);
})();
