/**
 * 07-12-2026 (0b28c1ce, 19deaa3a, 8f91a370): Vinted vult het rubriekveld soms zelf
 * uit de foto's. De afdaling zag die tekst, klikte niet verder en meldde "gelukt":
 * herenblazer bij dames, herenhoodie bij Kids. Live nagedaan op vinted.nl.
 * Draait de echte functies, oud (d7b5d581) tegen nieuw. node tests/vinted-voorgevuld-veld-test.js
 */
const fs = require("fs");
const path = require("path");
const vm = require("vm");
const { execFileSync } = require("child_process");
const WORTEL = path.join(__dirname, "..");
const NIEUW = fs.readFileSync(path.join(WORTEL, "extension/content/vinted.js"), "utf8");
const OUD = execFileSync("git", ["show", "d7b5d581:extension/content/vinted.js"], { cwd: WORTEL, maxBuffer: 1e8 }).toString();

let mislukt = 0;
const check = (n, g, u) => { console.log(`  ${g ? "ok  " : "FOUT"} ${n}${g || !u ? "" : " — " + u}`); if (!g) mislukt++; };

function functieUit(bron, naam) {
  const m = new RegExp(`\\n  (?:async )?function ${naam}\\(`).exec(bron);
  if (!m) return "";
  return bron.slice(m.index, bron.indexOf("\n  }\n", m.index) + 4);
}
const blok = (bron, begin) => bron.slice(bron.indexOf(begin), bron.indexOf("\n  };\n", bron.indexOf(begin)) + 5);

async function loop(bron, item, boom, voorgevuld) {
  const veld = { value: voorgevuld, scrollIntoView() {} };
  let laag = null;                                   // kiezer dicht
  const cel = (naam) => ({
    naam, offsetParent: {}, textContent: naam,
    querySelector: (s) => (/Cell__title/.test(s) ? { textContent: naam } : null),
    querySelectorAll: () => [],
  });
  const document = { querySelectorAll: (s) => (/Cell__clickable/.test(s) && laag ? Object.keys(laag).map(cel) : []) };
  const s = {
    document, console, qs: () => veld, sleep: async () => {}, clog: () => {},
    realClickEl: (el) => {
      if (el === veld) { laag = boom; return; }
      const kind = laag[el.naam];
      if (kind) { laag = kind; return; }
      laag = null; veld.value = el.naam;
    },
    bladReden: null, BLAD_VOORKEUR: [[/\bgilet|\bbodywarmer|\bvest\b/i, /gilet|waistcoat|body ?warmer/i], [/blazer|colbert/i, /blazer/i]],
    enkelvoud: (w) => (w.length > 4 && /s$/.test(w) && !/ss$/.test(w) ? w.slice(0, -1) : w),
    rubriekVanOns: false, rubriekRoute: "geen", rubriekSpoor: [],
  };
  vm.createContext(s);
  vm.runInContext([
    blok(bron, "const V_PAD = {"), blok(bron, "const V_KLEDING = {"),
    ...["catCellen", "kiesBlad", "vintedPathFor", "wachtOpKiezer", "rubriekVast", "spoor",
      "vintedPadVoorItem", "unisexTak", "accessoirePad", "walkVintedCategoryPath"].map((n) => functieUit(bron, n)),
    "globalThis.__uit = walkVintedCategoryPath(" + JSON.stringify(item) + ", " + JSON.stringify(item.category) + ", " + JSON.stringify(item.gender) + ");",
  ].join("\n"), s);
  const ok = await s.__uit;
  return { ok, veld: veld.value, open: !!laag };
}

const MEN = (onder) => ({ Women: {}, Men: { Clothing: onder, Accessories: { "Hats & caps": { Beanies: null, Caps: null }, Belts: null } } });
const PAKKEN = MEN({ "Suits & blazers": { "Suit jackets & blazers": null, "Other suits & blazers": null } });

(async () => {
  const blazer = { title: "Tip de Bruin blazer maat 52", category: "heren pakken", gender: "heren" };
  const oud = await loop(OUD, blazer, PAKKEN, "Blazers");
  check("oud: meldt gelukt terwijl Vinteds gok blijft staan", oud.ok === true && oud.veld === "Blazers" && oud.open,
    JSON.stringify(oud));
  const nieuw = await loop(NIEUW, blazer, PAKKEN, "Blazers");
  check("nieuw: klikt door tot het blad", nieuw.ok && nieuw.veld === "Suit jackets & blazers" && !nieuw.open,
    JSON.stringify(nieuw));

  const muts = await loop(NIEUW, { title: "Kasteel Rouge bier muts nieuw", category: "heren accessoires", gender: "heren" },
    MEN({}), "Riding helmets");
  check("muts bij heren accessoires → Beanies, niet de ruiterhelm", muts.ok && muts.veld === "Beanies", JSON.stringify(muts));

  const jas = await loop(NIEUW, { title: "Carhartt Reworked Bodywarmer", category: "unisex jassen", gender: "unisex" },
    MEN({ Outerwear: { Coats: null, "Gilets & body warmers": null, Jackets: null } }), "Trench coats");
  check("unisex bodywarmer → Men > Outerwear > Gilets", jas.ok && jas.veld === "Gilets & body warmers", JSON.stringify(jas));

  // Zoekterugval: nooit de verkeerde afdeling.
  const s = {};
  vm.createContext(s);
  vm.runInContext(functieUit(NIEUW, "buitenDeTakVinted") + "\nglobalThis.f = buitenDeTakVinted;", s);
  check("heren: dames-T-shirt valt af", s.f("t-shirts | women > clothing > tops & t-shirts", "heren t-shirts", "heren"));
  check("heren: kinderhoodie valt af", s.f("hoodies | kids > boys clothing", "heren hoodies", "heren"));
  check("accessoires: ruiterhelm onder Sports valt af", s.f("riding hats | sports > equestrian", "unisex accessoires", "unisex"));
  check("heren: herenrij blijft", !s.f("t-shirts | men > clothing > tops & t-shirts", "heren t-shirts", "heren"));
  check("sportkleding mag onder Sports", !s.f("jerseys | sports > cycling", "heren wielrenkleding", "heren"));

  const t = {};
  vm.createContext(t);
  vm.runInContext(functieUit(NIEUW, "textielPad") + "\nglobalThis.f = textielPad;", t);
  check("zadeltas bij antiek textiel heeft een pad", String(t.f("antiek kleden en textiel", { title: "Oosterse Originele Zadeltas 115/61" })) === "Home,Textiles,Tapestries");

  process.exit(mislukt ? 1 : 0);
})();
