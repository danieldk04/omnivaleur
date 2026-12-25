/**
 * Janneke (31d28378), 15-10-2026:
 *   "Deze blijft haken. Ik denk weer door de categorie"
 *   "Het gaat echt wel beter, maar ik kan er nog niet blind op vertrouwen dat
 *    het geplaatst wordt."
 *
 * WAT HAAR OPDRACHTEN ZEGGEN. Elke Vinted-plaatsing bij haar meldt "stap
 * category: NIET gelukt". Op haar 29 geplaatste jassen en truien koos Vinted de
 * categorie zelf uit de foto: meisjesjassen bij Jongenskleding, en bij de
 * tienermaten (152) weigerde het formulier met "Kies een subcategorie" en "Vul
 * je maat in" (aceee8b4 en ccb9798e, 15-10 19:21 en 19:31 UTC).
 *
 * WAT ERONDER ZAT. De extensie kiest op Engelse namen ("Kids", "Girls
 * clothing"). Daniels Vinted staat in het Engels (html lang="en-NL"), haar
 * Vinted in het Nederlands ("Kinderen", "Meisjeskleding"). Dan raakt geen
 * enkele regel. Elke regel draagt wel een vast nummer (id="catalog-1195", in
 * de zoekresultaten "catalog-search-2548-result"), in elke taal hetzelfde.
 *
 * Deze proef bouwt Vinted's kiezer na uit de ECHTE boom (opgehaald op
 * 15-10-2026, in het Nederlands en het Engels, fixtures hieronder), laat de
 * echte categoriecode van de extensie erop los, en meet waar het artikel
 * terechtkomt. De oude code (ef85fbd3, extensie 1.0.389) moet hier falen.
 *
 * Draaien: node tests/vinted-elke-taal-test.js
 */
const fs = require("fs");
const path = require("path");
const { execFileSync } = require("child_process");
const { maakKiezer, draai, engels, isBlad, idVoorEngelsPad } = require("./vinted-kiezer-nabouw.js");

const WORTEL = path.join(__dirname, "..");
const NIEUW = fs.readFileSync(path.join(WORTEL, "extension", "content", "vinted.js"), "utf8");
const VOOR = "ef85fbd3";
const OUD = execFileSync("git", ["show", `${VOOR}:extension/content/vinted.js`], { cwd: WORTEL }).toString();

let mislukt = 0;
function check(naam, voorwaarde, uitleg) {
  if (voorwaarde) { console.log(`  ok   ${naam}`); return; }
  mislukt++;
  console.log(`  FOUT ${naam}${uitleg ? " — " + uitleg : ""}`);
}

(async () => {
  const DAMES_PARKA = idVoorEngelsPad(["Women", "Clothing", "Outerwear", "Coats", "Parkas"]);
  const JONGENS_FLEECE = idVoorEngelsPad(["Kids", "Boys clothing", "Outerwear", "Jackets", "Fleece jackets"]);
  const MEISJES_FLEECE = idVoorEngelsPad(["Kids", "Girls clothing", "Outerwear", "Jackets", "Fleece jackets"]);

  const gevallen = [
    {
      naam: "tienermeisje, Vinted gokt een damesparka (aceee8b4)",
      item: { title: "Tussenjas Only maat 152", description: "Nieuw met labels", title_en: "Transitional jacket Only size 152",
              category: "tieners meisjes", gender: "kinderen" },
      voorstel: [DAMES_PARKA], verwachtBegin: "Kids > Girls clothing > Outerwear > Jackets",
    },
    {
      naam: "meisjeskleding, Vinted gokt jongens-fleece",
      item: { title: "Tussenjas Noppies maat 134", description: "", title_en: "Transitional jacket Noppies size 134",
              category: "meisjes kleding", gender: "kinderen" },
      voorstel: [JONGENS_FLEECE], verwachtBegin: "Kids > Girls clothing > Outerwear > Jackets",
    },
    {
      naam: "babykleding (jongen of meisje onbekend), Vinted stelt jongens-fleece voor",
      item: { title: "Tussenjas Noppies maat 68", description: "", title_en: "Transitional jacket Noppies size 68",
              category: "babykleding", gender: "kinderen" },
      voorstel: [JONGENS_FLEECE], verwachtBegin: "Kids > Boys clothing > Outerwear > Jackets > Fleece jackets",
    },
    {
      naam: "jongenstrui zonder voorstel",
      item: { title: "Trui Lyle & Scott maat 110-116", description: "", title_en: "Sweater Lyle & Scott size 110-116",
              category: "jongens kleding", gender: "kinderen" },
      voorstel: [], verwachtBegin: "Kids > Boys clothing > Jumpers & hoodies",
    },
    {
      naam: "meisjesjas, Vinted stelt meisjes-fleece voor: dat voorstel volgen",
      item: { title: "Tussenjas Daily Seven maat 92", description: "", title_en: "Transitional jacket Daily Seven size 92",
              category: "meisjes kleding", gender: "kinderen" },
      voorstel: [MEISJES_FLEECE], verwachtBegin: "Kids > Girls clothing > Outerwear > Jackets > Fleece jackets",
    },
    {
      // Live op een Nederlandse Vinted (15-10-2026): dit geval loopt via zoeken.
      naam: "babykleding zonder jongen/meisje en zonder voorstel (via zoeken)",
      item: { title: "Tussenjas Noppies maat 68", description: "", title_en: "Transitional jacket Noppies size 68",
              category: "babykleding", gender: "kinderen" },
      voorstel: [], verwachtBegin: "Kids > Boys clothing > Outerwear > Jackets",
    },
  ];

  for (const taal of ["nl", "en"]) {
    console.log(`\nVinted in het ${taal === "nl" ? "Nederlands (Janneke)" : "Engels (Daniel)"}`);
    for (const g of gevallen) {
      const nieuw = await draai(NIEUW, maakKiezer(taal, g.voorstel), { ...g.item });
      const pad = engels(nieuw.id);
      check(`nieuw: ${g.naam} → ${pad}`,
            isBlad(nieuw.id) && pad.startsWith(g.verwachtBegin),
            `verwacht een blad onder ${g.verwachtBegin}${nieuw.fout ? `, fout ${nieuw.fout}` : ""}`);
      check(`nieuw: ${g.naam}: niet op de conceptknop gedrukt`, nieuw.opgeslagen === 0, `${nieuw.opgeslagen}x`);
    }
  }

  console.log(`\nOude code (${VOOR}) op Janneke's Nederlandse Vinted: moet falen`);
  let oudGoed = 0, oudOpgeslagen = 0;
  for (const g of gevallen) {
    const oud = await draai(OUD, maakKiezer("nl", g.voorstel), { ...g.item });
    const pad = engels(oud.id);
    const goed = isBlad(oud.id) && pad.startsWith(g.verwachtBegin);
    if (goed) oudGoed++;
    oudOpgeslagen += oud.opgeslagen;
    console.log(`  oud: ${g.naam} → ${pad}${oud.opgeslagen ? ` en ${oud.opgeslagen}x op "Opslaan" gedrukt` : ""}${oud.fout ? ` (${oud.fout})` : ""}`);
  }
  // 12 van Janneke's 13 plaatsingen die na 3 minuten stilvielen waren babykleding.
  check("de oude code drukt op de Nederlandse conceptknop", oudOpgeslagen > 0, "nooit");
  check("de oude code zet geen enkel geval goed", oudGoed === 0, `${oudGoed} goed`);

  console.log(mislukt ? `\n${mislukt} fout(en)` : "\nalles goed");
  process.exit(mislukt ? 1 : 0);
})();
