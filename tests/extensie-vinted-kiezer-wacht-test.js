/**
 * 29-11-2026 (96e30080): de Vinted-categoriekiezer kreeg na een klik een vaste
 * 1,1 s en de afdaling hield op als Vinted trager was. wachtOpKiezer wacht tot er
 * een rubriek staat of de opties veranderen. Draaien: node tests/extensie-vinted-kiezer-wacht-test.js
 */
const fs = require("fs");
const bron = fs.readFileSync(__dirname + "/../extension/content/vinted.js", "utf8");
const a = bron.indexOf("async function wachtOpKiezer");
const b = bron.indexOf('// "ER STAAT IETS IN HET VELD"');
if (a < 0 || b < 0) { console.log("FOUT: wachtOpKiezer niet gevonden"); process.exit(1); }
const fnBron = bron.slice(a, b).trim().replace(/\}\s*\/\/[^\n]*$/, "}");
let mislukt = 0;
const check = (n, g) => { console.log(`  ${g ? "ok  " : "FOUT"} ${n}`); if (!g) mislukt++; };
const maak = (staat) => new Function("catCellen", "sleep", `return (${fnBron.replace(/^async function wachtOpKiezer/, "async function")});`);
(async () => {
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const t0 = Date.now();
  // 1: nieuwe laag verschijnt pas na 2,5 s
  let lijst = [{ textContent: "oud" }];
  setTimeout(() => { lijst = [{ textContent: "nieuw" }]; }, 2500);
  const f = maak()(() => lijst, sleep);
  const inp = { value: "" };
  await f(inp, "oud", 7000);
  const d1 = Date.now() - t0;
  check(`wacht op een trage nieuwe laag (${d1} ms, moet > 2000)`, d1 > 2000 && d1 < 4500);
  // 2: rubriek wordt vastgelegd na 1,5 s, lijst verdwijnt
  const inp2 = { value: "" }; let l2 = [{ textContent: "x" }];
  setTimeout(() => { inp2.value = "Blankets"; l2 = []; }, 1500);
  const t1 = Date.now();
  const r2 = await maak()(() => l2, sleep)(inp2, "x", 7000);
  check(`stopt zodra de rubriek vastligt (${Date.now() - t1} ms)`, r2 === true && Date.now() - t1 < 3000);
  // 3: er gebeurt niets, hij geeft op na de maximale tijd
  const t2 = Date.now();
  const r3 = await maak()(() => [{ textContent: "x" }], sleep)({ value: "" }, "x", 1500);
  check("geeft op na de maximale tijd", Date.now() - t2 >= 1500 && Date.now() - t2 < 3000);
  // 4: het veld is al door Vinted gevuld: toch wachten op de volgende laag
  let l4 = [{ textContent: "x" }];
  setTimeout(() => { l4 = [{ textContent: "volgende" }]; }, 2000);
  const t3 = Date.now();
  await maak()(() => l4, sleep)({ value: "Hoodies" }, "x", 7000);
  check("een al gevuld veld kort het wachten niet in", Date.now() - t3 >= 2000);
  process.exit(mislukt ? 1 : 0);
})();
