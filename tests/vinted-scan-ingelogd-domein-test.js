// De Vinted-scan begint op het domein waar de verkoper is ingelogd, niet vast op vinted.nl.
// Draaien: node tests/vinted-scan-ingelogd-domein-test.js
const fs = require("fs");
const path = require("path");
const assert = require("assert");
const src = fs.readFileSync(path.join(__dirname, "..", "extension", "background.js"), "utf8");

const scan = src.slice(src.indexOf("async function bgScanVinted("));
const opening = scan.slice(0, scan.indexOf("try {"));
assert(!opening.includes('openWorkerTab("https://www.vinted.nl/"'), "scan opent nog vast vinted.nl");
assert(opening.includes("vintedScanStart()"), "scan vraagt het ingelogde domein niet op");

const a = src.indexOf("async function vintedScanStart(");
const code = src.slice(a, src.indexOf("\n}\n", a) + 3);
const maak = (antwoord) => new Function("vintedIngelogdOrigin", code + "return vintedScanStart;")(antwoord);

(async () => {
  assert.strictEqual(await maak(async () => "https://www.vinted.com")(), "https://www.vinted.com");
  assert.strictEqual(await maak(async () => false)(), "https://www.vinted.nl");
  assert.strictEqual(await maak(async () => null)(), "https://www.vinted.nl");
  assert.strictEqual(await maak(async () => { throw new Error("net"); })(), "https://www.vinted.nl");
  console.log("OK: vinted-scan begint op het ingelogde domein");
})();
