// De extensie zegt "actief=1" alleen als de verkoper nu achter de computer zit.
const fs = require("fs"), vm = require("vm"), assert = require("assert");
const bron = fs.readFileSync(__dirname + "/../extension/background.js", "utf8");
const code = bron.match(/const WEG_NA_SECONDEN[\s\S]*?async function actiefVlag\(\) \{[\s\S]*?\n\}/)[0];
async function vlag(queryState) {
  const z = { chrome: { idle: { queryState } } };
  vm.createContext(z); vm.runInContext(code, z);
  return z.actiefVlag();
}
(async () => {
  assert.strictEqual(await vlag(async () => "active"), "&actief=1");
  assert.strictEqual(await vlag(async () => "idle"), "");
  assert.strictEqual(await vlag(async () => "locked"), "");
  assert.strictEqual(await vlag(async () => { throw new Error("kan niet"); }), "");
  console.log("goed");
})().catch((e) => { console.error(e); process.exit(1); });
