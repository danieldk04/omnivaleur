import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame, continueRender, delayRender } from "remotion";
import data from "./vinted-algorithm.json";
// ---------- kleur en letter (zelfde als frontend/assets/site/site.css) ----------
export const C = { field: "oklch(46% 0.205 262)", deep: "oklch(36% 0.17 262)", mint: "oklch(87% 0.12 162)", mintD: "oklch(70% 0.14 162)", ink: "oklch(20% 0.055 262)", ink2: "oklch(28% 0.07 262)", paper: "oklch(98% 0.004 240)", paper2: "oklch(93.5% 0.013 240)", rule: "oklch(85% 0.018 250)", muted: "oklch(48% 0.03 258)", bad: "oklch(63% 0.21 30)", sun: "oklch(85% 0.15 85)", denim: "#4a6fa5", denimD: "#34527f" };
export const DISP = "Clash", BODY = "Hanken";
if (typeof document !== "undefined") {
  const h = delayRender("fonts");
  Promise.all([new FontFace("Clash", `url(${staticFile("long/fonts/clash-grotesk-600.woff2")})`, { weight: "600" }), new FontFace("Hanken", `url(${staticFile("long/fonts/hanken-grotesk-var.woff2")})`, { weight: "100 900" })].map((f) => f.load().then((x) => (document.fonts as any).add(x)))).then(() => continueRender(h));
}
// ---------- tijd ----------
const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9]/g, "");
export const seg = (id: string) => { const s = data.segs.find((x) => x.id === id); if (!s) throw new Error("geen alinea " + id); return s; };
export const at = (id: string, word: string, nth = 0) => { const h = data.words.filter((w) => w.l === id && norm(w.w) === norm(word)); if (!h[nth]) throw new Error(`woord ${word} niet in ${id}`); return h[nth].s; };
export const total = data.total;
export const useT = () => useCurrentFrame() / 30;
export const cl = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const out = (t: number, a: number, d = 0.45) => 1 - Math.pow(1 - cl((t - a) / d), 4);
export const io = (t: number, a: number, d = 0.8) => { const p = cl((t - a) / d); return p < 0.5 ? 8 * p ** 4 : 1 - Math.pow(-2 * p + 2, 4) / 2; };
export const pop = (t: number, a: number, d = 0.5) => { const p = cl((t - a) / d); return p <= 0 ? 0 : p >= 1 ? 1 : 1 + 2.4 * Math.pow(p - 1, 3) + 1.4 * Math.pow(p - 1, 2); };
export const mix = (a: number, b: number, p: number) => a + (b - a) * p;
export const rnd = (i: number) => { const x = Math.sin(i * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x); };
// ---------- bouwstenen ----------
export const Box: React.FC<{ x: number; y: number; w?: number; h?: number; s?: number; r?: number; o?: number; z?: number; org?: string; style?: React.CSSProperties; children?: React.ReactNode }> = ({ x, y, w, h, s = 1, r = 0, o = 1, z, org = "50% 50%", style, children }) =>
  o <= 0.001 || s <= 0.001 ? null : <div style={{ position: "absolute", left: x, top: y, width: w, height: h, transform: `rotate(${r}deg) scale(${s})`, transformOrigin: org, opacity: o, zIndex: z, ...style }}>{children}</div>;
export const Big: React.FC<{ x: number; y: number; w?: number; size?: number; c?: string; a?: number; t: number; lh?: number; align?: any; children: string }> = ({ x, y, w = 1700, size = 120, c = C.ink, a = 0, t, lh = 0.98, align = "left", children }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, fontFamily: DISP, fontWeight: 600, fontSize: size, lineHeight: lh, color: c, letterSpacing: "-0.02em", textAlign: align }}>
    {children.split("\n").map((l, i) => <div key={i} style={{ overflow: "hidden", paddingBottom: size * 0.14, marginBottom: -size * 0.14 }}><div style={{ transform: `translateY(${(1 - out(t, a + i * 0.09, 0.5)) * 115}%)` }}>{l}</div></div>)}
  </div>
);
export const Txt: React.FC<{ x: number; y: number; w?: number; size?: number; c?: string; o?: number; we?: number; align?: any; children: React.ReactNode }> = ({ x, y, w = 900, size = 34, c = C.ink, o = 1, we = 600, align = "left", children }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, fontFamily: BODY, fontWeight: we, fontSize: size, lineHeight: 1.25, color: c, opacity: o, textAlign: align }}>{children}</div>
);
export type Key = { t: number; x: number; y: number; s: number; r?: number; d?: number };
export const Cam: React.FC<{ t: number; keys: Key[]; children: React.ReactNode }> = ({ t, keys, children }) => {
  let c = { ...keys[0], r: keys[0].r || 0 };
  for (const k of keys.slice(1)) { const p = io(t, k.t, k.d || 0.9); c = { t: 0, x: mix(c.x, k.x, p), y: mix(c.y, k.y, p), s: mix(c.s, k.s, p), r: mix(c.r, k.r || 0, p) }; }
  const z = c.s * (1 + 0.0035 * Math.min(7, t - keys[0].t));
  return <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, transformOrigin: "0 0", transform: `translate(960px,540px) rotate(${c.r + Math.sin(t * 0.6) * 0.22}deg) scale(${z}) translate(${-c.x + Math.sin(t * 0.83) * 9}px,${-c.y + Math.cos(t * 0.67) * 7}px)` }}>{children}</div>;
};
/** scene met veeg: up, left, right, cut, iris */
export const Scene: React.FC<{ a: number; b: number; bg: string; by?: "up" | "left" | "right" | "cut" | "iris" | "down"; children: (t: number) => React.ReactNode }> = ({ a, b, bg, by = "up", children }) => {
  const t = useT(); if (t < a || t >= b + 0.45) return null;
  const p = by === "cut" ? 1 : io(t, a, 0.42), q = (1 - p) * 100;
  const clip = by === "up" ? `inset(${q}% 0 0 0)` : by === "down" ? `inset(0 0 ${q}% 0)` : by === "left" ? `inset(0 0 0 ${q}%)` : by === "right" ? `inset(0 ${q}% 0 0)` : by === "iris" ? `circle(${p * 62}% at 50% 50%)` : undefined;
  return <AbsoluteFill style={{ background: bg, clipPath: p < 1 ? clip : undefined, overflow: "hidden" }}>{children(t)}</AbsoluteFill>;
};
// ---------- kleding ----------
export const Jacket: React.FC<{ w: number; flaw?: number; c?: string; d?: string; ghost?: boolean }> = ({ w, flaw = 0, c = C.denim, d = C.denimD, ghost }) => {
  const st = { fill: "none", stroke: "#e8b45a", strokeWidth: 2.2, strokeDasharray: "6 4" } as any;
  if (ghost) return <svg width={w} viewBox="0 0 400 400"><path d="M140 40 L52 84 L14 292 L76 306 L98 190 L98 356 L302 356 L302 190 L324 306 L386 292 L348 84 L260 40 Q200 84 140 40Z" fill="none" stroke="currentColor" strokeWidth="5" strokeDasharray="14 12" /></svg>;
  return (
    <svg width={w} viewBox="0 0 400 400" style={{ display: "block" }}>
      <path d="M140 40 L52 84 L14 292 L76 306 L108 150Z" fill={d} /><path d="M260 40 L348 84 L386 292 L324 306 L292 150Z" fill={d} />
      <path d="M12 272 L18 296 L76 308 L82 284Z" fill={c} /><path d="M388 272 L382 296 L324 308 L318 284Z" fill={c} />
      <path d="M128 44 L98 96 L98 338 L302 338 L302 96 L272 44 Q200 96 128 44Z" fill={c} />
      <path d="M160 58 Q200 82 240 58 L232 40 Q200 52 168 40Z" fill="#22344f" />
      <path d="M98 332 h204 v30 h-204Z" fill={d} /><path d="M194 74 h12 v288 h-12Z" fill={d} opacity=".6" />
      <path d="M150 28 L116 62 L160 104 L198 70 Q170 60 150 28Z" fill={d} /><path d="M250 28 L284 62 L240 104 L202 70 Q230 60 250 28Z" fill={d} />
      <path d="M98 138 H194 M206 138 H302 M130 138 L148 332 M178 138 L166 332 M270 138 L252 332 M222 138 L234 332" {...st} />
      <path d="M116 138 h62 v34 l-31 14 l-31 -14Z" fill={d} /><path d="M222 138 h62 v34 l-31 14 l-31 -14Z" fill={d} /><path d="M120 142 h54 v28 l-27 12 l-27 -12Z M226 142 h54 v28 l-27 12 l-27 -12Z M102 346 H298" {...st} />
      {[100, 150, 200, 250, 300, 347].map((y) => <circle key={y} cx="200" cy={y} r="5.5" fill="#d99a3c" stroke="#8a5a17" strokeWidth="1.5" />)}<circle cx="147" cy="173" r="4" fill="#d99a3c" /><circle cx="253" cy="173" r="4" fill="#d99a3c" />
      {flaw > 0 && <path d="M326 286 l12 6 l8 -5 l9 7 l10 -6 l12 5" stroke="#dfe8f4" strokeWidth="6" fill="none" strokeLinecap="round" />}
    </svg>
  );
};
const PAL = ["#c4553b", "#d8a441", "#3f7d63", "#8a5a83", "#e3d9c6", "#4b4f63", "#b9c7d6", "#a8603d", "#6f8f4e", "#d98c8c"];
export const Garment: React.FC<{ kind: number; w: number; c?: string }> = ({ kind, w, c }) => {
  const k = kind % 6, f = c || PAL[Math.floor(rnd(kind + 11) * 10)], s = "rgba(0,0,0,.16)";
  const p = [
    <><path d="M140 60 L40 120 L74 190 L112 168 V350 H288 V168 L326 190 L360 120 L260 60 Q200 110 140 60Z" fill={f} /><path d="M140 60 Q200 110 260 60 L248 54 Q200 90 152 54Z" fill={s} /></>,
    <><path d="M130 80 L40 140 L30 320 L82 326 L108 190 V350 H292 V190 L318 326 L370 320 L360 140 L270 80Z" fill={f} /><path d="M130 92 Q134 28 200 26 Q266 28 270 92 Q200 148 130 92Z" fill={f} /><path d="M150 88 Q156 50 200 48 Q244 50 250 88 Q200 126 150 88Z M140 260 H260 L276 322 H124Z" fill={s} /><path d="M184 112 V178 M216 112 V178" stroke="#fff" strokeWidth="5" /></>,
    <><path d="M120 40 H280 L306 368 H222 L200 150 L178 368 H94Z" fill={f} /><path d="M120 40 H280 L282 66 H118Z" fill={s} /><path d="M130 76 Q150 112 176 80 M270 76 Q250 112 224 80 M200 66 V150" stroke={s} strokeWidth="6" fill="none" /></>,
    <><path d="M150 40 L136 96 L158 170 L84 356 Q200 388 316 356 L242 170 L264 96 L250 40 L232 40 Q200 100 168 40Z" fill={f} /><path d="M156 164 H244 L250 184 H150Z" fill={s} /></>,
    <><path d="M44 250 Q48 178 84 172 Q130 214 176 176 Q222 226 318 240 Q364 250 362 290 H44Z" fill={f} /><path d="M40 288 H364 V312 Q364 320 354 320 H52 Q40 320 40 308Z" fill="#fff" stroke={s} strokeWidth="4" /><path d="M176 178 L214 246 M202 198 L238 250 M128 206 L112 284" stroke="#fff" strokeWidth="7" /></>,
    <><path d="M140 62 L58 106 L22 316 L74 326 L108 180 V350 H292 V180 L326 326 L378 316 L342 106 L260 62 Q200 92 140 62Z" fill={f} /><path d="M108 210 H292 M108 246 H292" stroke="#fff" strokeWidth="14" opacity=".75" /><path d="M108 330 H292 V356 H108Z" fill={s} /></>,
  ][k];
  return <svg width={w} viewBox="0 0 400 400" style={{ display: "block" }}>{p}</svg>;
};
// ---------- advertentiekaart ----------
export const Card: React.FC<{ w: number; children?: React.ReactNode; title?: string; price?: string; meta?: string; bg?: string; foot?: React.ReactNode; dim?: boolean }> = ({ w, children, title, price, meta, bg = "#dfe7f2", foot }) => (
  <div style={{ width: w, background: "#fff", borderRadius: w * 0.045, overflow: "hidden", boxShadow: `0 ${w * 0.03}px ${w * 0.1}px rgba(8,16,48,.2)`, fontFamily: BODY, color: C.ink }}>
    <div style={{ height: w * 0.98, background: bg, display: "flex", alignItems: "center", justifyContent: "center" }}>{children}</div>
    {(title || price) && <div style={{ padding: `${w * 0.05}px ${w * 0.06}px ${w * 0.06}px` }}><div style={{ fontWeight: 800, fontSize: w * 0.085 }}>{price}</div><div style={{ fontWeight: 600, fontSize: w * 0.058, marginTop: w * 0.012, lineHeight: 1.2 }}>{title}</div>{meta && <div style={{ color: C.muted, fontWeight: 500, fontSize: w * 0.048, marginTop: w * 0.012 }}>{meta}</div>}{foot}</div>}
  </div>
);
export const Mini: React.FC<{ i: number; w: number; mine?: boolean; c?: string }> = ({ i, w, mine, c }) => <div style={{ width: w, height: w, borderRadius: w * 0.09, background: mine ? C.mint : ["#e6ebf4", "#f1ebdf", "#e2eee8", "#f0e4e4"][i % 4], display: "flex", alignItems: "center", justifyContent: "center" }}>{mine ? <Jacket w={w * 0.82} /> : <Garment kind={i} w={w * 0.8} c={c} />}</div>;
export const Tick: React.FC<{ s: number; p: number; c?: string; bad?: boolean }> = ({ s, p, c = C.mintD, bad }) => <svg width={s} height={s} viewBox="0 0 100 100"><circle cx="50" cy="50" r={48 * cl(p * 1.6)} fill={bad ? C.bad : c} />{bad ? <path d="M32 32 L68 68 M68 32 L32 68" stroke="#fff" strokeWidth="11" strokeLinecap="round" strokeDasharray="110" strokeDashoffset={110 * (1 - p)} /> : <path d="M28 52 L44 68 L74 34" fill="none" stroke="#fff" strokeWidth="11" strokeLinecap="round" strokeLinejoin="round" strokeDasharray="80" strokeDashoffset={80 * (1 - p)} />}</svg>;
export const Chip: React.FC<{ children: React.ReactNode; bg?: string; c?: string; size?: number }> = ({ children, bg = C.ink, c = "#fff", size = 40 }) => <div style={{ display: "inline-block", background: bg, color: c, fontFamily: BODY, fontWeight: 700, fontSize: size, padding: `${size * 0.32}px ${size * 0.62}px`, borderRadius: size * 0.36, whiteSpace: "nowrap" }}>{children}</div>;
export const Stamp: React.FC<{ children: string; t: number; a: number; x: number; y: number; r?: number; c?: string; size?: number }> = ({ children, t, a, x, y, r = -9, c = C.bad, size = 92 }) => { const p = cl((t - a) / 0.16); return p <= 0 ? null : <div style={{ position: "absolute", left: x, top: y, zIndex: 9, transform: `translate(-50%,-50%) rotate(${r}deg) scale(${mix(2.1, 1, p * p)})`, opacity: p, border: `${size * 0.09}px solid ${c}`, color: c, background: "rgba(255,255,255,.92)", fontFamily: DISP, fontWeight: 600, fontSize: size, lineHeight: 1, padding: `${size * 0.18}px ${size * 0.3}px`, borderRadius: size * 0.14, whiteSpace: "nowrap" }}>{children}</div>; };
export const Hand: React.FC<{ x: number; y: number; tap?: number }> = ({ x, y, tap = 0 }) => <div style={{ position: "absolute", left: x, top: y, zIndex: 20 }}><div style={{ position: "absolute", left: -44, top: -44, width: 88, height: 88, borderRadius: 88, border: `5px solid ${C.field}`, transform: `scale(${0.4 + tap})`, opacity: tap > 0 && tap < 1 ? 1 - tap : 0 }} /><svg width="58" viewBox="0 0 40 52" style={{ transform: `scale(${tap > 0 && tap < 0.4 ? 0.86 : 1})`, transformOrigin: "0 0", filter: "drop-shadow(0 5px 7px rgba(0,0,0,.35))" }}><path d="M3 2 L3 38 L12 30 L18 46 L26 43 L20 28 L33 28Z" fill="#fff" stroke="#0d1530" strokeWidth="3" strokeLinejoin="round" /></svg></div>;
export const Pic: React.FC<{ src: string; style?: React.CSSProperties }> = ({ src, style }) => <Img src={staticFile("long/" + src)} style={style} />;
export const Type: React.FC<{ t: number; a: number; cps?: number; children: string }> = ({ t, a, cps = 26, children }) => { const n = Math.floor(cl((t - a) * cps, 0, children.length)); return <>{children.slice(0, n)}{t > a - 0.3 && n < children.length ? <span style={{ borderRight: "4px solid currentColor", marginLeft: 3 }} /> : null}</>; };
