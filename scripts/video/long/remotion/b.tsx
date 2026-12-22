import React from "react";
import { C, DISP, BODY, seg, at, cl, out, io, pop, mix, rnd, Box, Big, Txt, Cam, Scene, Jacket, Garment, Card, Mini, Tick, Chip, Stamp, Hand, Pic, Type } from "./kit";
import { Doc } from "./a";
const S = (id: string, d = 0.22) => seg(id).s - d;
const Words1 = () => <Scene a={S("words1") - 0.25} b={S("words2")} bg={C.paper} by="up">{(t) => {
  const d = at("words1", "description"), m = at("words1", "matches"), ty = at("words1", "write"), hit = ["denim", "jacket", "blue", "men's"], line = "Blue denim trucker jacket by Levi's, men's large. Chest 56 cm, length 64 cm. Light wear on one cuff.";
  return <Cam t={t} keys={[{ t: S("words1"), x: 960, y: 480, s: 1.08 }, { t: m, x: 960, y: 540, s: 1, d: 1.2 }]}>
    <Box x={260} y={110} w={1400}><div style={{ background: "#fff", border: `6px solid ${C.ink}`, borderRadius: 70, padding: "34px 60px", fontFamily: BODY, fontWeight: 700, fontSize: 66, color: C.ink, height: 170, boxSizing: "border-box" }}><Type t={t} a={ty - 0.2} cps={11}>{"blue men's denim jacket"}</Type></div></Box>
    <Box x={260} y={mix(1100, 370, out(t, S("words1") + 0.5, 0.6))} w={1400}><div style={{ background: C.ink, borderRadius: 30, padding: "60px 70px", fontFamily: BODY, fontWeight: 600, fontSize: 66, lineHeight: 1.5, color: C.paper }}>{line.split(" ").map((w, i) => { const k = hit.findIndex((h) => w.toLowerCase().replace(/[,.]/g, "") === h), a = ty + 0.35 + [1.05, 1.6, 0, 0.45][Math.max(0, k)], p = k >= 0 ? out(t, a, 0.3) : 0; return <span key={i} style={{ background: `linear-gradient(${C.mint},${C.mint}) 0 50%/${p * 100}% 88% no-repeat`, color: p > 0.5 ? C.ink : C.paper, borderRadius: 8, padding: "0 7px" }}>{w} </span>; })}</div></Box>
  </Cam>;
}}</Scene>;
const Words2 = () => <Scene a={S("words2")} b={S("words3")} bg={C.field} by="left">{(t) => {
  const nob = at("words2", "nobody"), now = at("words2", "now"), P = [["Levi's", "brand", "levis"], ["denim", "fabric", "denim"], ["trucker", "model", "trucker"], ["jacket", "item", "jacket"], ["blue", "colour", "blue"], ["men's large", "size", "mens"]] as string[][], g = at("words2", "gorgeous");
  return <>{t < now - 0.1 ? <Cam t={t} keys={[{ t: S("words2"), x: 960, y: 540, s: 1 }, { t: nob, x: 960, y: 560, s: 1.08, d: 1 }]}><Big x={130} y={230} t={t} a={S("words2") + 0.12} size={210} c={C.paper}>{"Gorgeous jacket,\nmust see!"}</Big><div style={{ position: "absolute", left: 120, top: 555, width: 830 * out(t, nob + 0.9, 0.5), height: 22, background: C.bad, borderRadius: 11 }} /><Box x={130} y={770} o={out(t, nob, 0.3)}><Chip bg={C.paper} c={C.ink} size={56}>{"Nobody types “must see” into a search bar"}</Chip></Box></Cam>
    : <Cam t={t} keys={[{ t: now, x: 960, y: 540, s: 1.06 }, { t: at("words2", "every"), x: 960, y: 560, s: 1, d: 1 }]}><div style={{ position: "absolute", left: 120, top: 130, width: 1700, display: "flex", flexWrap: "wrap", gap: "34px 30px" }}>{P.map(([w, l, k], i) => { const a = at("words2", k, k === "jacket" ? 1 : 0), e = at("words2", "every") + i * 0.16; return <div key={w} style={{ transform: `translateY(${(1 - pop(t, a - 0.1, 0.35)) * 60}px)`, opacity: out(t, a - 0.1, 0.2) }}><div style={{ background: C.mint, color: C.ink, fontFamily: DISP, fontSize: 146, lineHeight: 1, padding: "18px 38px 26px", borderRadius: 24 }}>{w}</div><div style={{ fontFamily: BODY, fontWeight: 700, fontSize: 48, color: C.paper, marginTop: 16, marginLeft: 12, opacity: out(t, e, 0.3) }}>{l}</div></div>; })}</div></Cam>}</>;
}}</Scene>;
const Words3 = () => <Scene a={S("words3")} b={S("hidden1") - 0.25} bg={C.paper2} by="right">{(t) => {
  const m = at("words3", "measurements"), f = at("words3", "fabric"), fl = at("words3", "flaw"), ph = at("words3", "photos"), L = { stroke: C.field, strokeWidth: 7, fill: "none", strokeLinecap: "round" } as any;
  return <Cam t={t} keys={[{ t: S("words3"), x: 960, y: 560, s: 0.95 }, { t: m - 0.2, x: 960, y: 540, s: 1.05, d: 0.7 }, { t: fl - 0.1, x: 1230, y: 730, s: 2.1, d: 0.8 }, { t: ph - 0.5, x: 1060, y: 540, s: 1, d: 0.8 }]}>
    <Box x={510} y={70}><Jacket w={900} flaw={1} /></Box>
    <svg width="1920" height="1080" style={{ position: "absolute" }}><path d="M735 610 H1185" {...L} strokeDasharray="450" strokeDashoffset={450 * (1 - out(t, m, 0.6))} /><path d="M690 170 V880" {...L} strokeDasharray="710" strokeDashoffset={710 * (1 - out(t, m + 0.25, 0.7))} /></svg>
    {[["What's the chest size?", 90, 190], ["Is it cotton?", 1420, 330], ["Any damage?", 130, 640]].map(([q, x, y]: any, i) => <Box key={q} x={x} y={y} s={pop(t, S("words3") + 0.8 + i * 0.75, 0.35)} o={1 - out(t, m - 0.3, 0.25)}><Chip bg={C.ink} c={C.paper} size={46}>{q}</Chip></Box>)}
    <Box x={860} y={628} s={pop(t, m + 0.35, 0.35)}><Chip bg={C.field} size={44}>56 cm</Chip></Box><Box x={490} y={470} s={pop(t, m + 0.6, 0.35)}><Chip bg={C.field} size={44}>64 cm</Chip></Box>
    <Box x={1430} y={150} s={pop(t, f - 0.1, 0.4)} r={7} org="0 0"><div style={{ background: "#fff", padding: "34px 44px", borderRadius: 14, fontFamily: BODY, fontWeight: 700, fontSize: 50, color: C.ink, boxShadow: "0 16px 40px rgba(8,16,48,.2)" }}>100% cotton</div></Box>
    <svg width="1920" height="1080" style={{ position: "absolute" }}><circle cx="1305" cy="712" r="92" fill="none" stroke={C.bad} strokeWidth="12" strokeDasharray="580" strokeDashoffset={580 * (1 - out(t, fl, 0.6))} /></svg>
    <Box x={1425} y={690} s={pop(t, fl + 0.35, 0.35)} org="0 50%"><Chip bg={C.bad} size={38}>Worn cuff</Chip></Box>
  </Cam>;
}}</Scene>;
// ---------- verborgen ----------
const Hid1 = () => <Scene a={S("hidden1") - 0.25} b={S("hidden2")} bg={C.ink} by="iris">{(t) => {
  const h = at("hidden1", "hidden");
  return <><Cam t={t} keys={[{ t: S("hidden1"), x: 960, y: 540, s: 1 }, { t: h - 0.7, x: 1067, y: 540, s: 2.3, d: 1.2 }]}>{Array.from({ length: 21 }, (_, i) => { const mine = i === 10 + 0, x = 45 + (i % 7) * 266 + 0, y = 150 + Math.floor(i / 7) * 268; return <Box key={i} x={x} y={y}>{i === 10 ? <div style={{ position: "relative", width: 236, height: 236 }}><div style={{ opacity: 1 - out(t, h - 0.1, 0.5) }}><Mini i={0} w={236} mine /></div><div style={{ position: "absolute", inset: 0, color: C.bad, opacity: out(t, h, 0.4) }}><div style={{ position: "absolute", inset: 0, border: `6px dashed ${C.bad}`, borderRadius: 20 }} /><div style={{ padding: 22 }}><Jacket w={192} ghost /></div></div></div> : <div style={{ opacity: mix(1, 0.35, out(t, h - 0.6, 0.8)) }}><Mini i={i + 3} w={236} /></div>}</Box>; })}</Cam>
    <Stamp t={t} a={h + 0.05} x={960} y={880} size={130}>Hidden</Stamp></>;
}}</Scene>;
const Hid2 = () => <Scene a={S("hidden2")} b={S("hidden3")} bg={C.bad} by="left">{(t) => {
  const a = [at("hidden2", "wrong"), at("hidden2", "photos"), at("hidden2", "string"), at("hidden2", "hashtags"), at("hidden2", "catches")];
  const body = [<><div style={{ textDecoration: "line-through", color: C.bad }}>Jumpers</div><div>Jackets</div></>, <div style={{ filter: "blur(9px)", marginTop: -30 }}><Jacket w={330} /></div>, <>Zara Nike Gucci H&amp;M Dior</>, <span style={{ color: C.field }}>#vintage #y2k #ootd #denim #sale #look #cute</span>, <>“Also for sale on my <span style={{ background: `linear-gradient(${C.sun},${C.sun}) 0 50%/${out(t, at("hidden2", "marketplace") - 0.15, 0.4) * 100}% 90% no-repeat` }}>other shop</span>”</>], ti = ["Wrong category", "Poor photos", "Unrelated brands", "Too many hashtags", "Promoting another marketplace"];
  const cx = [620, 1240, 1860, 2480, 3100], k = a.filter((x) => t >= x - 0.15).length;
  return <Cam t={t} keys={[{ t: S("hidden2"), x: 760, y: 540, s: 1 }, ...a.slice(1).map((x, i) => ({ t: x - 0.35, x: cx[i + 1], y: 540, s: i === 3 ? 1.28 : 1.05, d: 0.6, r: i === 3 ? 0 : i % 2 ? 1 : -1 }))]}>
    <Big x={-120} y={420} w={500} t={t} a={S("hidden2") + 0.2} size={110} c={C.paper}>{"Why it\ngets\nhidden"}</Big>
    {ti.map((s, i) => <Box key={s} x={cx[i] - 270} y={170 + (i % 2) * 40} r={[-3, 2, -2, 3, 0][i]} s={mix(0.9, 1, pop(t, a[i] - 0.15, 0.35))} o={mix(0.25, 1, out(t, a[i] - 0.15, 0.25))}><div style={{ width: 540, height: 660, background: "#fff", borderRadius: 30, padding: 44, boxSizing: "border-box", display: "flex", flexDirection: "column", boxShadow: "0 30px 70px rgba(60,0,0,.3)" }}><div style={{ flex: 1, fontFamily: BODY, fontWeight: 700, fontSize: 58, lineHeight: 1.3, color: C.ink, overflow: "hidden" }}>{body[i]}</div><div style={{ display: "flex", gap: 20, alignItems: "center" }}><Tick bad s={78} p={out(t, a[i] + 0.1, 0.4)} /><div style={{ fontFamily: DISP, fontSize: 50, lineHeight: 1, color: C.ink }}>{s}</div></div></div></Box>)}
  </Cam>;
}}</Scene>;
const Hid3 = () => <Scene a={S("hidden3")} b={S("time1") - 0.25} bg={C.mint} by="up">{(t) => {
  const fx = at("hidden3", "fix"), v = at("hidden3", "visible"), ap = at("hidden3", "appeal"), p = out(t, v - 0.1, 0.5);
  return <Cam t={t} keys={[{ t: S("hidden3"), x: 900, y: 540, s: 1.1 }, { t: v - 0.3, x: 960, y: 540, s: 1, d: 0.8 }]}>
    <Box x={260} y={mix(140, 110, p)} r={mix(-3, 0, p)}><div style={{ position: "relative" }}><div style={{ opacity: mix(0.3, 1, p), filter: `grayscale(${1 - p})` }}><Card w={620} price="€30" title="Levi's denim trucker jacket" meta="Men's L · Very good"><Jacket w={520} /></Card></div><div style={{ position: "absolute", inset: -10, border: `8px dashed ${C.ink}`, borderRadius: 36, opacity: 1 - p }} /></div></Box>
    <Box x={1000} y={270}><div style={{ width: 760, background: "#fff", borderRadius: 26, padding: "30px 44px", boxSizing: "border-box", fontFamily: BODY }}><div style={{ fontWeight: 600, fontSize: 36, color: C.muted }}>Category</div><div style={{ fontWeight: 800, fontSize: 74, color: t > fx + 0.45 ? C.ink : C.bad }}>{t > fx + 0.45 ? "Jackets" : "Jumpers"}</div></div></Box>
    <Hand x={mix(1700, 1420, io(t, fx - 0.5, 0.8))} y={mix(980, 400, io(t, fx - 0.5, 0.8))} tap={cl((t - fx - 0.4) / 0.5)} />
    <Box x={1000} y={520} s={pop(t, v - 0.05)} org="0 50%"><Chip bg={C.ink} c={C.mint} size={80}>Visible again</Chip></Box>
    <Box x={1000} y={700} s={pop(t, ap - 0.3)} org="0 50%"><Chip bg={C.paper} c={C.ink} size={52}>No appeal needed</Chip></Box>
  </Cam>;
}}</Scene>;
// ---------- tijd: een doorlopende kalender ----------
const Time1 = () => <Scene a={S("time1") - 0.25} b={at("time2", "upload") - 0.3} bg={C.sun} by="iris">{(t) => {
  const f = at("time1", "first"), wh = at("time1", "when");
  return <Cam t={t} keys={[{ t: S("time1"), x: 960, y: 420, s: 0.95 }, { t: at("time1", "time") - 0.1, x: 960, y: 270, s: 1.5, d: 0.9 }, { t: wh - 0.2, x: 960, y: 560, s: 0.8, d: 1 }, { t: S("time2"), x: 960, y: 840, s: 1.5, d: 0.9 }]}><div style={{ position: "absolute", top: 60, left: 0 }}><Doc t={t} hi={t < S("time2") ? 0 : 7} k={t < S("time2") ? f - 0.4 : at("time2", "listing") - 0.1} /></div></Cam>;
}}</Scene>;
const Time2 = () => <Scene a={at("time2", "upload") - 0.3} b={S("myth1") - 0.25} bg={C.paper} by="up">{(t) => {
  const D = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], X = (i: number) => 60 + i * 260, pile = at("time2", "pile"), pr = at("time2", "proportionate"), su = at("time2", "sunday"), full = at("time2", "full"), sp = at("time3", "spread"), day = at("time3", "day");
  return <Cam t={t} keys={[{ t: S("time2"), x: 960, y: 540, s: 1 }, { t: pile - 0.2, x: 1500, y: 600, s: 1.45, d: 0.9 }, { t: at("time2", "way", 1), x: 1330, y: 560, s: 1.2, d: 1.1 }, { t: sp - 0.5, x: 960, y: 540, s: 1, d: 0.9 }]}>
    {D.map((d, i) => <Box key={d} x={X(i)} y={150} o={out(t, S("time2") + i * 0.05, 0.3)}><div style={{ width: 240, height: 860, background: i === 6 && t > pile && t < sp ? "#ffe9b0" : C.paper2, borderRadius: 24 }}><div style={{ fontFamily: DISP, fontSize: 58, color: C.ink, padding: "22px 26px" }}>{d}</div></div></Box>)}
    {Array.from({ length: 20 }, (_, i) => { const a = pile + i * 0.05, d = Math.min(1, cl((t - a) / 0.35)), px = X(6) + 30 + (rnd(i) - 0.5) * 50, py = 760 - i * 24, to = Math.floor(i / 3), m = io(t, sp + 0.2 + i * 0.15, 0.7), tx = X(to) + 34, ty = 270 + (i % 3) * 240, lit = cl((t - day + 1.2 - to * 0.17) / 0.25); return <Box key={i} x={mix(px, tx, m)} y={mix(mix(-300, py, d * d), ty, m) - Math.sin(m * Math.PI) * 90} r={mix((rnd(i + 9) - 0.5) * 22, 0, m)} z={i + 1} s={1 + Math.sin(lit * Math.PI) * 0.12}><Mini i={i} w={172} mine={i === 7} /></Box>; })}
    {t > pr - 0.3 && t < sp + 0.2 && <Box x={1010} y={430} o={out(t, pr - 0.3, 0.3)}><div style={{ width: 520, background: C.ink, borderRadius: 26, padding: "34px 40px", boxSizing: "border-box", fontFamily: BODY, color: C.paper }}><div style={{ fontWeight: 600, fontSize: 36 }}>{t < full - 1.2 ? "Vinted's wording" : "How we read it"}</div><div style={{ fontFamily: DISP, fontSize: 64, lineHeight: 1.02, marginTop: 14, color: C.mint, whiteSpace: "pre-line" }}>{t < full - 1.2 ? "“in a\nproportionate\nway”" : "20 listings,\nnot 20\nfull pushes"}</div></div></Box>}
    {t > at("time3", "three") - 0.2 && <Box x={60} y={36}><div style={{ fontFamily: DISP, fontSize: 88, color: C.field }}>Three a day</div></Box>}
  </Cam>;
}}</Scene>;
// ---------- mythes ----------
const Myth1 = () => <Scene a={S("myth1") - 0.25} b={S("myth2")} bg={C.field} by="left">{(t) => {
  const tw = at("myth1", "twice"), r = at("myth1", "removed"), k = io(t, r + 0.35, 0.8);
  return <Cam t={t} keys={[{ t: S("myth1"), x: 960, y: 540, s: 1 }, { t: at("myth1", "rule") - 0.1, x: 660, y: 540, s: 1.08, d: 0.4 }, { t: tw - 0.4, x: 960, y: 560, s: 1.1, d: 1 }]}>
    {t < at("myth1", "rule") && <Big x={110} y={360} t={t} a={S("myth1") + 0.1} size={210} c={C.paper}>{"Delete and relist.\nDoes it work?"}</Big>}
    {t >= at("myth1", "rule") && [0, 1].map((i) => <Box key={i} x={(i ? 1010 : 400) + (i ? k * 260 : 0)} y={mix(1200, 170, pop(t, (i ? tw - 0.35 : at("myth1", "rule")), 0.5)) + (i ? k * k * 1100 : 0)} r={(i ? 4 : -4) + (i ? k * 40 : 0)}><div style={{ position: "relative" }}><Card w={500} price="€30" title="Levi's denim trucker jacket" meta={i ? "Uploaded today" : "Uploaded 6 weeks ago"}><Jacket w={420} /></Card>{i ? <Stamp t={t} a={at("myth1", "duplicate") - 0.05} x={250} y={260} size={82}>Duplicate</Stamp> : null}</div></Box>)}
  </Cam>;
}}</Scene>;
const Myth2 = () => <Scene a={S("myth2")} b={S("myth3")} bg={C.ink} by="up">{(t) => {
  const c = at("myth2", "cent"), rs = at("myth2", "resets"), nc = at("myth2", "confirm"), g = at("myth2", "guess"), ang = 360 * ((t - S("myth2")) / 3.2);
  return <Cam t={t} keys={[{ t: S("myth2"), x: 620, y: 540, s: 1.25 }, { t: at("myth2", "page") - 0.2, x: 960, y: 540, s: 1, d: 1 }]}>
    <Box x={130} y={300}><div style={{ fontFamily: DISP, fontSize: 300, color: C.paper, letterSpacing: "-.03em", lineHeight: 1 }}>€{t < c ? "30.00" : "29.99"}</div></Box><Box x={140} y={620} o={out(t, c, 0.3) * (1 - out(t, nc - 0.4, 0.3))}><Chip bg={C.sun} c={C.ink} size={54}>One cent less. New again?</Chip></Box>
    <Box x={1190} y={210} o={out(t, at("myth2", "page"), 0.4)}><svg width="560" viewBox="0 0 200 200"><circle cx="100" cy="100" r="92" fill={C.paper} />{Array.from({ length: 12 }, (_, i) => <path key={i} d="M100 16 V28" stroke={C.ink} strokeWidth="5" transform={`rotate(${i * 30} 100 100)`} />)}<path d="M100 100 V48" stroke={C.ink} strokeWidth="9" strokeLinecap="round" transform={`rotate(${ang / 9} 100 100)`} /><path d="M100 104 V28" stroke={C.bad} strokeWidth="5" strokeLinecap="round" transform={`rotate(${ang} 100 100)`} /><circle cx="100" cy="100" r="8" fill={C.ink} /></svg></Box>
    <Box x={1170} y={810} o={out(t, rs - 0.2, 0.3)} w={640}><div style={{ fontFamily: BODY, fontWeight: 700, fontSize: 48, color: C.mint, textAlign: "center" }}>Time since upload keeps running</div></Box>
    <Box x={140} y={620} o={out(t, nc - 0.2, 0.3)}><Chip bg={C.bad} size={62}>Not confirmed by Vinted</Chip></Box><Stamp t={t} a={g - 0.05} x={620} y={440} size={190} c={C.sun} r={-7}>A guess</Stamp>
  </Cam>;
}}</Scene>;
const Myth3 = () => <Scene a={S("myth3")} b={S("bump1") - 0.25} bg={C.mint} by="right">{(t) => {
  const r = at("myth3", "real"), n = Math.round(mix(30, 24, out(t, r, 0.7)));
  return <Cam t={t} keys={[{ t: S("myth3"), x: 960, y: 540, s: 1 }, { t: r - 0.2, x: 1130, y: 560, s: 1.18, d: 0.8 }]}><Box x={190} y={140}><Jacket w={800} /></Box>
    <Box x={900} y={250} r={Math.sin((t - r) * 5) * 9 * Math.exp(-Math.max(0, t - r) * 1.4) * (t > r ? 1 : 0.15)} org="6% 12%"><div style={{ background: t > r ? C.bad : C.ink, color: "#fff", borderRadius: "40px 60px 60px 40px", padding: "60px 90px 70px 130px", fontFamily: DISP, fontSize: 330, lineHeight: 0.9, letterSpacing: "-.03em" }}><div style={{ position: "absolute", left: 40, top: 50, width: 52, height: 52, borderRadius: 52, background: C.mint }} />€{n}</div></Box>
    <Box x={920} y={120} s={pop(t, at("myth3", "price") - 0.2)} o={1 - out(t, r - 0.3, 0.3)} org="0 50%"><Chip bg={C.paper} c={C.ink} size={48}>On the page: item price</Chip></Box>
    <Box x={1010} y={770} o={out(t, at("myth3", "notice") - 0.4, 0.3)}><div style={{ fontFamily: DISP, fontSize: 84, color: C.ink }}>A drop you can see</div></Box></Cam>;
}}</Scene>;
export const PartB = () => <><Words1 /><Words2 /><Words3 /><Hid1 /><Hid2 /><Hid3 /><Time1 /><Time2 /><Myth1 /><Myth2 /><Myth3 /></>;
