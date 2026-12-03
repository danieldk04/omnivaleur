// usage: node scripts/multi-stills.mjs <jobs.json>  jobs: [{comp, frames:[..], prefix}]  bundelt één keer (03-12-2026, NL-routine)
import fs from "node:fs";
if (process.env.REMOTION_TMP) { fs.mkdirSync(process.env.REMOTION_TMP, { recursive: true }); process.env.TEMP = process.env.TMP = process.env.REMOTION_TMP; }
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";
const jobs = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const chromiumOptions = { gl: "angle" };
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts"), publicDir: path.resolve("public") });
for (const j of jobs) {
  const composition = await selectComposition({ serveUrl, id: j.comp, chromiumOptions });
  for (const f of j.frames) {
    await renderStill({ composition, serveUrl, frame: f, output: `${j.prefix}${f}.jpg`, imageFormat: "jpeg", jpegQuality: 85, scale: 0.4, chromiumOptions, timeoutInMilliseconds: 180000,
      onBrowserLog: (l) => { if (l.type === "error") console.log("[err]", l.text.slice(0, 200)); } });
  }
  console.log("klaar", j.comp);
}
