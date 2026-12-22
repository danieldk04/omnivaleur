import React from "react";
import { C, DISP, BODY, seg, at, cl, out, io, pop, mix, rnd, total, Box, Big, Txt, Cam, Scene, Jacket, Garment, Card, Mini, Tick, Chip, Stamp, Hand, Pic, Type } from "./kit";
const S = (id: string, d = 0.22) => seg(id).s - d;
const Bump1 = () => <Scene a={S("bump1") - 0.25} b={S("bump2")} bg={C.field} by="up">{(t) => {
  const up = at("bump1", "higher"), th = at("bump1", "three"), sv = at("bump1", "seven"), so = at("bump1", "sells"), pay = at("bump1", "pay"), p = io(t, up - 0.3, 1);
  return <Cam t={t} keys={[{ t: S("bump1"), x: 700, y: 620, s: 1.15 }, { t: up - 0.4, x: 900, y: 500, s: 1.02, d: 1.1 }]}>
    <Box x={170} y={-60}><div style={{ width: 760, height: 1300, background: C.paper, borderRadius: 60, padding: 34, boxSizing: "border-box" }} /></Box>
    {Array.from({ length: 12 }, (_, i) => { const mine = i === 10, slot = mine ? mix(10, 0, p) : i < 10 ? i + (p > (10 - i) / 10.5 ? 1 : 0) : i, cx = slot % 2, r = Math.floor(slot + 0.001); return <Box key={i} x={210 + (mine ? mix(0, 0, p) : (r % 2) * 350)} y={mine ? mix(1040, 90, p) : 90 + Math.floor(r / 2) * 352} z={mine ? 5 : 1} s={mine ? 1 + Math.sin(p * Math.PI) * 0.18 : 1} o={i === 11 ? 0 : 1}><Mini i={i + 7} w={330} mine={mine} /></Box>; })}
    <Big x={1040} y={120} t={t} a={S("bump1") + 0.1} size={116} c={C.paper}>Pay to bump?</Big>
    {[["3 days", th], ["7 days", sv], ["or until sold", so]].map(([l, a]: any, i) => <Box key={l} x={1040 + [0, 330, 0][i]} y={[390, 390, 530][i]} s={pop(t, a - 0.1, 0.35)} org="0 50%"><Chip bg={C.mint} c={C.ink} size={62}>{l}</Chip></Box>)}
    <Box x={1040} y={740} o={out(t, pay, 0.3)}><div style={{ fontFamily: BODY, fontWeight: 600, fontSize: 48, color: C.paper, width: 760, lineHeight: 1.3 }}>The price depends on the item. You see it at checkout.</div></Box>
  </Cam>;
}}</Scene>;
const Bump2 = () => <Scene a={S("bump2")} b={S("bump3")} bg={C.paper} by="left">{(t) => {
  const U = 48, B: any = (y: number, ks: [string, number, number, string, string][], lab: React.ReactNode, a0: number) => <><Box x={90} y={y} s={pop(t, a0, 0.4)}>{lab}</Box><div style={{ position: "absolute", left: 360, top: y, display: "flex", height: 250 }}>{ks.map(([l, v, a, bg, c]) => <div key={l} style={{ width: v * U * out(t, a, 0.5), background: bg, color: c, overflow: "hidden", position: "relative", fontFamily: DISP }}><div style={{ position: "absolute", left: v < 3 ? 0 : 22, right: v < 3 ? 0 : undefined, textAlign: v < 3 ? "center" : "left", top: v < 3 ? 100 : 26, fontSize: v < 2 ? 34 : v < 3 ? 60 : 96, lineHeight: 1, whiteSpace: "nowrap" }}>€{v}</div></div>)}</div>{ks.map(([l, v, a], i) => { const x0 = 360 + ks.slice(0, i).reduce((s, k) => s + k[1], 0) * U; return <Txt key={l} x={x0 + (l === "bump" ? -4 : 6)} y={l === "bump" ? y - 52 : y + 262} size={36} we={700} o={out(t, a, 0.3)} c={C.ink}>{l}</Txt>; })}</>;
  const g = (w: string, n = 0) => at("bump2", w, n) - 0.1, one = at("bump2", "euro");
  return <Cam t={t} keys={[{ t: S("bump2"), x: 960, y: 340, s: 1.12 }, { t: g("now"), x: 960, y: 560, s: 1, d: 0.9 }, { t: one - 0.5, x: 700, y: 780, s: 1.7, d: 0.8 }]}>
    {B(170, [["bought for", 12, g("twelve"), C.ink, "#fff"], ["bump", 2, g("two"), C.bad, "#fff"], ["you keep", 16, g("sixteen"), C.mint, C.ink]], <Jacket w={240} />, S("bump2"))}
    {t > g("now") && B(610, [["bought for", 4, g("four"), C.ink, "#fff"], ["bump", 1, g("bump", 1), C.bad, "#fff"], ["you keep", 1, g("one", 1), C.mint, C.ink]], <Garment kind={0} w={240} c="#d8a441" />, g("tshirt"))}
    <Box x={1230} y={30} o={out(t, S("bump2") + 0.3)}><Txt x={0} y={0} size={34} w={540} c={C.muted} align="right">Example amounts</Txt></Box>
  </Cam>;
}}</Scene>;
const Bump3 = () => <Scene a={S("bump3")} b={S("more1") - 0.25} bg={C.bad} by="right">{(t) => {
  const m = at("bump3", "more"), n = t < m ? 1 : 1 + Math.floor(cl((t - m) / 1.3) * 17);
  return <Cam t={t} keys={[{ t: S("bump3"), x: 960, y: 560, s: 2.6 }, { t: m - 0.3, x: 960, y: 540, s: 1, d: 1.3 }]}>{Array.from({ length: 18 }, (_, j) => { const i = j, sl = [8, 7, 9, 2, 14, 6, 10, 1, 3, 13, 15, 0, 4, 12, 16, 5, 11, 17][i]; return i < n ? <Box key={i} x={36 + (sl % 6) * 310} y={70 + Math.floor(sl / 6) * 318} s={i ? pop(t, m + (i / 17) * 1.3, 0.3) : 1}><div style={{ width: 290, height: 290, background: "#e8edf5", borderRadius: 24, overflow: "hidden", position: "relative" }}><div style={{ filter: "blur(7px)", transform: "rotate(24deg) translate(30px,40px)" }}><Jacket w={290} /></div><div style={{ position: "absolute", left: 18, bottom: 16, fontFamily: BODY, fontWeight: 700, fontSize: 30, color: C.ink }}>nice jacket</div></div></Box> : null; })}</Cam>;
}}</Scene>;
// ---------- meer markten ----------
const R = [[520, 560, 400, "vinted.png"], [1270, 330, 230, "ebay.webp"], [1540, 780, 250, "marktplaats.png"]] as [number, number, number, string][];
const More1 = () => <Scene a={S("more1") - 0.25} b={S("more2")} bg={C.ink} by="iris">{(t) => {
  const al = at("more1", "already"), p = at("more1", "person"), e = at("more1", "ebay"), m = at("more1", "marktplaats");
  return <Cam t={t} keys={[{ t: S("more1"), x: 520, y: 560, s: 1.35 }, { t: p - 0.3, x: 960, y: 540, s: 1, d: 1.2 }, { t: e, x: 1300, y: 520, s: 1.35, d: 0.9 }]}>
    {R.map(([x, y, r, l], i) => { const a = [S("more1"), e - 0.6, m - 0.6][i], s = pop(t, a, 0.5); return <Box key={i} x={x - r} y={y - r} s={s}><div style={{ width: 2 * r, height: 2 * r, borderRadius: "50%", background: [C.field, C.ink2, C.ink2][i], position: "relative" }}>{Array.from({ length: i ? 60 : 170 }, (_, k) => { if (k > (t - a) * 75) return null; const g = k * 2.39996, q = Math.sqrt((k + 0.5) / (i ? 60 : 170)) * r * 0.9, her = i === 2 && k === 31; return <div key={k} style={{ position: "absolute", left: r + Math.cos(g + t * 0.05) * q - 11, top: r + Math.sin(g + t * 0.05) * q - 11, width: 22, height: 22, borderRadius: 22, background: her ? C.sun : i ? C.muted : C.mint, transform: `scale(${her ? 1 + 1.3 * pop(t, m) : 1})`, opacity: her ? 1 : 0.85 }} />; })}<div style={{ position: "absolute", left: r - 80, top: r - 80, width: 160, height: 160, borderRadius: 38, background: "#fff", display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "0 12px 40px rgba(0,0,0,.4)" }}>{i === 0 && t < al ? <Jacket w={136} /> : <Pic src={l} style={{ maxWidth: 118, maxHeight: 118, borderRadius: 16 }} />}</div></div></Box>; })}
  </Cam>;
}}</Scene>;
const More2 = () => <Scene a={S("more2")} b={S("more3")} bg={C.paper} by="left">{(t) => {
  const a = at("more2", "there"), tw = at("more2", "twice");
  return <Cam t={t} keys={[{ t: S("more2"), x: 960, y: 540, s: 1 }, { t: tw - 0.6, x: 960, y: 560, s: 1.12, d: 0.9 }]}>{[0, 1, 2].map((i) => <Box key={i} x={[110, 700, 1290][i]} y={mix(1200, 170, pop(t, a - 0.5 + i * 0.16, 0.5))} r={[-3, 0, 3][i]}><div style={{ position: "relative" }}><Card w={520} price="€30" title="Levi's denim trucker jacket"><Jacket w={430} /></Card><div style={{ position: "absolute", left: 24, top: 24, background: "#fff", borderRadius: 22, padding: 12, height: 72 }}><Pic src={["vinted.png", "ebay.webp", "marktplaats.png"][i]} style={{ height: 72, borderRadius: 12 }} /></div>{i !== 1 && <Stamp t={t} a={tw - (i ? 0.02 : 0.42)} x={260} y={290} r={i ? 8 : -9} size={120}>Sold</Stamp>}</div></Box>)}</Cam>;
}}</Scene>;
const UI: React.FC<{ dir: string; f: number }> = ({ dir, f }) => <div style={{ width: 1920, height: 1080, borderRadius: 26, overflow: "hidden", boxShadow: "0 50px 140px rgba(2,6,30,.55)" }}><Pic src={`ui/${dir}/${String(Math.max(0, Math.floor(f))).padStart(4, "0")}.jpg`} style={{ width: 1920, height: 1080, display: "block" }} /></div>;
const More3 = () => <Scene a={S("more3")} b={S("more4")} bg={C.field} by="up">{(t) => {
  const s = S("more3"), f = cl((t - s) * 30 * 0.72 + 8, 0, 101);
  return <><Cam t={t} keys={[{ t: s, x: 960, y: 560, s: 0.82 }, { t: s + 0.7, x: 960, y: 520, s: 1.62, d: 0.9 }, { t: at("more3", "pick") - 0.1, x: 960, y: 690, s: 2.1, d: 0.8 }]}><UI dir="new" f={f} /></Cam><div style={{ position: "absolute", right: 40, bottom: 36 }}><Chip bg={C.ink} size={28}>Demo account</Chip></div></>;
}}</Scene>;
const More4 = () => <Scene a={S("more4")} b={S("recap1") - 0.25} bg={C.field} by="cut">{(t) => {
  const so = at("more4", "sells"), f = cl((t - so + 1.0) * 30, 0, 179), fr = at("more4", "free"), dn = at("more4", "do", 0), p = io(t, at("more4", "you") - 0.2, 0.7), q = io(t, dn - 0.15, 0.4);
  return <><Cam t={t} keys={[{ t: S("more4"), x: 960, y: 540, s: 1.05 }, { t: so - 0.5, x: 1200, y: 425, s: 1.36, d: 1 }]}><UI dir="sale" f={f} /></Cam><div style={{ position: "absolute", right: 40, bottom: 36 }}><Chip bg={C.ink} size={28}>Demo account</Chip></div>
    <div style={{ position: "absolute", inset: 0, background: C.field, clipPath: `inset(${(1 - p) * 100}% 0 0 0)` }}><Pic src="logo-omni.png" style={{ position: "absolute", left: 120, top: 150, height: 190, borderRadius: 30 }} /><Big x={345} y={176} t={t} a={at("more4", "you")} size={140} c={C.paper}>Omnivaleur</Big><Big x={120} y={470} t={t} a={fr - 0.35} size={230} c={C.mint}>7 days free</Big><Txt x={128} y={780} size={56} c={C.paper} o={out(t, fr, 0.4)}>omnivaleur.com</Txt></div>
    <div style={{ position: "absolute", inset: 0, background: C.paper, clipPath: `inset(0 0 0 ${(1 - q) * 100}%)` }}><Big x={120} y={390} t={t} a={dn} size={210}>Free part first.</Big></div></>;
}}</Scene>;
// ---------- samenvatting en slot ----------
const Recap = () => <Scene a={S("recap1") - 0.25} b={S("recap3")} bg={C.mint} by="iris">{(t) => {
  const L = [["Category, brand, size, colour", at("recap1", "colour")], ["Title a buyer would type", at("recap1", "type")], ["Measurements, fabric, flaws", at("recap1", "flaws")], ["Nothing on the hidden list", at("recap2", "applies")], ["Uploads spread out", at("recap2", "uploads")], ["Bump only if the sum works", at("recap2", "works")]] as [string, number][];
  const y = L.filter(([, a]) => t > a).length;
  return <Cam t={t} keys={[{ t: S("recap1"), x: 700, y: 540, s: 1.1 }, { t: seg("recap1").s + 0.2, x: 960, y: 540, s: 1, d: 0.9 }]}>
    <Box x={110} y={190} r={-3 + Math.sin(t) * 0.6}><Card w={560} price="€30" title={t > L[1][1] ? "Levi's denim trucker jacket, blue, men's L" : "Gorgeous jacket, must see!"} meta={t > L[2][1] ? "56 × 64 cm · cotton · worn cuff" : "—"}><Jacket w={460} flaw={t > L[2][1] ? 1 : 0} /></Card></Box>
    {L.map(([l, a], i) => <Box key={l} x={790} y={105 + i * 148} o={out(t, seg("recap1").s + 0.4 + i * 0.12, 0.35)}><div style={{ width: 1060, height: 126, background: t > a ? C.ink : "#fff", color: t > a ? C.paper : C.ink, borderRadius: 24, display: "flex", alignItems: "center", gap: 32, padding: "0 34px", boxSizing: "border-box", fontFamily: DISP, fontSize: 60, transform: `scale(${1 + 0.05 * cl(1 - Math.abs(t - a - 0.12) / 0.15)})` }}><div style={{ width: 74 }}><div style={{ position: "absolute", width: 66, height: 66, top: 26, borderRadius: 66, border: `5px solid ${t > a ? C.mint : C.rule}` }} /><div style={{ position: "absolute", top: 25, left: 33 }}><Tick s={78} p={out(t, a, 0.4)} /></div></div>{l}</div></Box>)}
  </Cam>;
}}</Scene>;
const Recap3 = () => <Scene a={S("recap3")} b={S("end") - 0.25} bg={C.sun} by="left">{(t) => {
  const n = at("recap3", "tonight"), w = at("recap3", "week"), o = at("recap3", "own"), q = at("recap3", "including");
  return <Cam t={t} keys={[{ t: S("recap3"), x: 960, y: 540, s: 1 }, { t: o - 0.2, x: 960, y: 560, s: 1.06, d: 1 }]}>
    {[["Tonight", n], ["In a week", w]].map(([l, a]: any, i) => <Box key={l} x={i ? 990 : 150} y={150} s={pop(t, i ? a - 0.3 : S("recap3") + 0.1, 0.4)} r={i ? 1.5 : -1.5}><div style={{ width: 780, height: 520, background: "#fff", borderRadius: 34, padding: 50, boxSizing: "border-box" }}><div style={{ fontFamily: BODY, fontWeight: 700, fontSize: 54, color: C.muted }}>{l}</div><div style={{ fontFamily: DISP, fontSize: 280, lineHeight: 1.05, color: i ? C.field : C.ink }}>{t > a - 0.1 ? (i ? "?" : "11") : ""}</div><div style={{ fontFamily: BODY, fontWeight: 600, fontSize: 44, color: C.ink }}>views</div></div></Box>)}
    <Big x={150} y={740} t={t} a={o - 0.15} size={112}>{"Your numbers beat any secret."}</Big>{t > q && <Txt x={156} y={890} size={54} we={700} o={out(t, q, 0.3)}>Including ours.</Txt>}
  </Cam>;
}}</Scene>;
const End = () => <Scene a={S("end") - 0.25} b={total / 30} bg={C.field} by="up">{(t) => {
  const c = at("end", "comments"), s = at("end", "slowest"), e = seg("end").e + 0.35, z = io(t, e, 0.8);
  return <><div style={{ opacity: 1 - z }}><Big x={120} y={130} t={t} a={S("end")} size={100} c={C.paper}>Check it yourself</Big><Box x={120} y={275} s={pop(t, at("end", "linked"), 0.4)} org="0 50%"><Chip bg={C.paper} c={C.ink} size={64}>vinted.co.uk/help/409</Chip></Box>
    <Big x={120} y={560} w={1200} t={t} a={c - 0.2} size={140} c={C.mint}>{"What's the slowest\nthing in your closet?"}</Big><Box x={1390} y={420} r={Math.sin(t * 2) * 4} s={pop(t, S("end") + 0.4)}><Jacket w={470} /></Box></div>
    <div style={{ opacity: z }}><Pic src="logo-omni.png" style={{ position: "absolute", left: 120, top: 90, height: 110, borderRadius: 20 }} /><Txt x={260} y={112} size={56} c={C.paper} we={800}>Omnivaleur</Txt>{[0, 1].map((i) => <div key={i} style={{ position: "absolute", left: i ? 990 : 120, top: 290, width: 810, height: 456, borderRadius: 24, background: C.deep, border: `5px solid ${C.mint}`, boxSizing: "border-box" }} />)}<Txt x={120} y={800} size={48} c={C.paper}>Watch next</Txt><Txt x={120} y={980} w={1700} size={28} we={500} c={C.paper}>Based on Vinted's public help pages, read on 22 December 2026. Not affiliated with Vinted.</Txt></div></>;
}}</Scene>;
export const PartC = () => <><Bump1 /><Bump2 /><Bump3 /><More1 /><More2 /><More3 /><More4 /><Recap /><Recap3 /><End /></>;
