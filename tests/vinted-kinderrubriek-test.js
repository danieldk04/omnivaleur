/**
 * Platformcontrole 25-12-2026, gemeten op vinted.nl/items/new met extensie 1.0.457:
 *   - meisjesschoentjes EU 26 kwamen onder Kids > Boys clothing > Shoes > Baby shoes;
 *   - een meisjeswinterjas maat 116 kwam onder Jackets > Windbreakers.
 *
 * WAT ERONDER ZAT. Kinderschoenen hadden geen vast pad en liepen via zoeken op
 * "shoes". Daar telde jongen of meisje niet mee, en bij een gelijke stand won de
 * kortste tekst: "boys" van "girls" en "baby shoes" van alles. Een winterjas kreeg
 * bij Jackets het vangblad voor een lichte jas.
 *
 * De oude code (b8c83c09, extensie 1.0.457) moet op de gemeten gevallen falen.
 *
 * Draaien: node tests/vinted-kinderrubriek-test.js
 */
const fs = require("fs");
const path = require("path");
const { execFileSync } = require("child_process");
const { WORTEL, maakKiezer, draai, engels, isBlad, idVoorEngelsPad } = require("./vinted-kiezer-nabouw.js");

const NIEUW = fs.readFileSync(path.join(WORTEL, "extension", "content", "vinted.js"), "utf8");
const VOOR = "b8c83c09";
let OUD = null;
try {
  OUD = execFileSync("git", ["show", `${VOOR}:extension/content/vinted.js`], { cwd: WORTEL }).toString();
} catch (_) { /* ondiepe kloon: alleen de nieuwe code meten */ }

let mislukt = 0;
function check(naam, voorwaarde, uitleg) {
  if (voorwaarde) { console.log(`  ok   ${naam}`); return; }
  mislukt++;
  console.log(`  FOUT ${naam}${uitleg ? " — " + uitleg : ""}`);
}

const id = (...pad) => idVoorEngelsPad(["Kids", ...pad]);
const schoen = (title, size, meer = {}) => ({ title, size, description: "", category: "kinderen schoenen", gender: "kinderen", ...meer });
const jas = (title, category, meer = {}) => ({ title, size: "116", description: "", category, gender: "kinderen", ...meer });
const G = "Kids > Girls clothing > ", B = "Kids > Boys clothing > ";
const SNEAKER = "Shoes > Trainers > Lace-up trainers";

// [naam, artikel, voorstellen van Vinted, verwacht blad]
const GEMETEN = [
  ["proef 1: Nike schoentjes roze", { ...schoen("Nike schoentjes roze kinderen", "EU 26"), gender: "meisjes" }, [], G + SNEAKER],
  ["proef 2: Zara winterjas", { ...jas("Zara winterjas roze meisjes", "meisjes kleding"), gender: "meisjes" }, [], G + "Outerwear > Jackets > Puffer jackets"],
];
const GEVALLEN = [
  ...GEMETEN,
  // Jongen of meisje.
  ["meisje in een samengesteld woord", schoen("Meisjesschoenen Geox maat 30", "EU 30"), [], G + SNEAKER],
  ["jongen in de omschrijving", schoen("Schoenen Geox", "EU 30", { description: "Gedragen door mijn zoon" }), [], B + SNEAKER],
  ["titel gaat voor de omschrijving", schoen("Jongens sneakers Geox", "EU 30", { description: "Kan ook voor meisjes" }), [], B + SNEAKER],
  ["onbekend, zonder voorstel", schoen("Schoenen Jopper schoenmaat 31", "EU 31", { color: "Navy" }), [], B + SNEAKER],
  ["onbekend maar roze", schoen("Schoenen Jopper schoenmaat 31", "EU 31", { color: "Pink" }), [], G + SNEAKER],
  ["onbekend: Vinteds voorstel beslist over tak en blad", schoen("Schoenen Jopper schoenmaat 31", "EU 31"),
    [id("Girls clothing", "Shoes", "Boots", "Ankle boots")], G + "Shoes > Boots > Ankle boots"],
  ["meisje bekend: een jongensvoorstel telt niet", schoen("Meisjesschoenen maat 31", "EU 31"),
    [id("Boys clothing", "Shoes", "Slippers")], G + SNEAKER],
  // Soort schoen.
  ["regenlaarzen", schoen("Schoenen | Regenlaarzen Bergstein schoenmaat 27", "EU 27"), [], B + "Shoes > Boots > Wellington boots"],
  ["snowboots", schoen("Snowboots Antarctica schoenmaat 23-24", "EU 23"), [], B + "Shoes > Boots > Snow boots"],
  ["chelseaboot", schoen("Chelseaboot Bergstein schoenmaat 27", "EU 27", { color: "Purple" }), [], B + "Shoes > Boots > Ankle boots"],
  ["laarsjes in de omschrijving", schoen("Schoenen HIP Shoestyle maat 24", "EU 24", { description: "Gave gevoerde laarsjes" }), [], B + "Shoes > Boots > Ankle boots"],
  ["sandalen meisje", schoen("Sandalen meisjes Hip", "EU 27"), [], G + "Shoes > Flip-flops, sandals & slides > Sandals"],
  ["pantoffels", schoen("Pantoffels jongen", "EU 27"), [], B + "Shoes > Slippers"],
  ["voetbalschoenen", schoen("Voetbalschoenen Nike jongens", "EU 34"), [], B + "Shoes > Sports shoes > Football boots"],
  ["heelys", schoen("Heelys rolschoenen zwart/roze", "EU 35"), [], G + "Shoes > Sports shoes > Roller skates & inline skates"],
  ["crocs jongen", schoen("Crocs jongens", "EU 28"), [], B + "Shoes > Flip-flops, sandals & slides > Clogs & mules"],
  ["crocs meisje", schoen("Crocs meisjes", "EU 28"), [], G + "Shoes > Clogs & mules"],
  ["ballerina's", schoen("Ballerina's meisjes H&M", "EU 28"), [], G + "Shoes > Flat shoes > Ballerinas, Mary Janes & T-bar shoes"],
  ["klittenband", schoen("Sneakers met klittenband jongens", "EU 28"), [], B + "Shoes > Trainers > Hook-and-loop trainers"],
  ["nette schoentjes gaat over de staat", schoen("Nike schoentjes roze", "EU 26", { description: "Nette schoentjes, weinig gedragen." }), [], G + SNEAKER],
  ["maat 18 zonder soort is een babyschoen", schoen("Schoenen Pinocchio schoenmaat 18", "EU 18"), [], B + "Shoes > Baby shoes"],
  ["maat 31 is geen babyschoen, ook niet als Vinted dat voorstelt", schoen("Schoenen Jopper schoenmaat 31", "EU 31"),
    [id("Girls clothing", "Shoes", "Baby shoes")], G + SNEAKER],
  ["sokken horen niet bij de schoenen", schoen("Sokken Ewers schoenmaat 35-36", "EU 35"), [], B + "Underwear & socks > Socks"],
  // Jassen.
  ["winterjas: Vinteds voorstel uit de foto gaat voor", jas("Winterjas Noppies maat 122", "meisjes kleding"),
    [id("Girls clothing", "Outerwear", "Coats", "Parkas")], G + "Outerwear > Coats > Parkas"],
  ["winterjas met 'winter coat' in het Engels", jas("Winterjas Name it", "jongens kleding", { title_en: "Winter coat Name it" }), [], B + "Outerwear > Jackets > Puffer jackets"],
  ["winterjas met parka in de titel", jas("Winterjas parka Name it", "jongens kleding"), [], B + "Outerwear > Coats > Parkas"],
  ["fleecevoering maakt een winterjas geen fleecejack", jas("Winterjas Name it", "jongens kleding", { description: "Binnenkant van fleece, met vestje" }), [], B + "Outerwear > Jackets > Puffer jackets"],
  ["tussenjas blijft een lichte jas", jas("Tussenjas Noppies", "meisjes kleding"), [], G + "Outerwear > Jackets > Windbreakers"],
  ["trenchcoat", jas("Trenchcoat Zara", "meisjes kleding"), [], G + "Outerwear > Coats > Trench coats"],
];

// De boom valt weg (Vinted te traag): dan beslist de zoekterugval met score().
const zonderBoom = (bron) => bron.replace("if (await walkVintedCategoryPath(item, cat, gender)) return true;", "");

(async () => {
  for (const taal of ["nl", "en"]) {
    console.log(`\nVinted in het ${taal === "nl" ? "Nederlands" : "Engels"}`);
    for (const [naam, item, voorstel, verwacht] of GEVALLEN) {
      const r = await draai(NIEUW, maakKiezer(taal, voorstel), { ...item });
      check(`${naam} → ${engels(r.id)}`, isBlad(r.id) && engels(r.id) === verwacht, `verwacht ${verwacht}${r.fout ? `, fout ${r.fout}` : ""}`);
    }
  }

  console.log("\nZoekterugval (boom weggevallen)");
  check("de terugval is echt los te draaien", zonderBoom(NIEUW) !== NIEUW);
  for (const [naam, item, tak] of [
    ["meisjesschoenen", schoen("Meisjesschoenen Nike", "EU 26"), G],
    ["jongensschoenen", schoen("Jongensschoenen Nike", "EU 26"), B],
  ]) {
    const r = await draai(zonderBoom(NIEUW), maakKiezer("en", []), { ...item });
    const pad = engels(r.id);
    check(`${naam} → ${pad}`, isBlad(r.id) && pad.startsWith(tak) && !/Baby shoes/.test(pad), r.fout);
  }

  if (OUD) {
    console.log(`\nOude code (${VOOR}): moet falen op wat er op vinted.nl gemeten is`);
    for (const [naam, item, voorstel, verwacht] of GEMETEN) {
      const r = await draai(OUD, maakKiezer("en", voorstel), { ...item });
      check(`oud ging mis bij ${naam} → ${engels(r.id)}`, engels(r.id) !== verwacht);
    }
  }
  console.log(mislukt ? `\n${mislukt} FOUT` : "\nalles ok");
  process.exit(mislukt ? 1 : 0);
})();
