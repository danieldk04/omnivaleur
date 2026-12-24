// 2D flat-stickfigure shorts (22-12-2026): the viral "storytime animation" look (Stick Motion, Stickfall, Ricks Clips): flat colour
// backgrounds, thick black outlines, round-headed characters, one big caption style, zooms and shakes. Spec comes from stick_specs.py.
import React from "react";
import { AbsoluteFill, getInputProps, useCurrentFrame, interpolate, Easing } from "remotion";
import { Captions } from "../reseller/captions";

type Char = { id: string; x: number; y?: number; pose?: string; ex?: string; color?: string; skin?: string; scale?: number; flip?: boolean; talk?: boolean; hair?: string; hat?: string; hold?: string; enter?: string; walkTo?: number };
type Item = { kind: string; text?: string; sub?: string; x: number; y: number; size?: number; color?: string; t?: number; rot?: number; bg?: string };
type Shot = { a: number; b: number; bg: string; scene?: string; cast: Char[]; items?: Item[]; zoom?: [number, number]; pan?: [number, number]; shake?: number; flash?: boolean };
type Spec = { total: number; shots: Shot[] };
const W = 1080, H = 1920, INK = "#1a1020";
const POSES: Record<string, [number, number, number, number]> = { // [left arm angle, right arm angle, left elbow bend, right elbow bend] (0 = down, 90 = out sideways, 180 = up)
  idle: [18, 18, 0, 0], point: [18, 92, 0, 0], cheer: [150, 150, 10, 10], shrug: [62, 62, -40, 40], hips: [48, 48, -70, 70], hold: [30, 70, 0, -60], phone: [20, 55, 0, -90], fists: [35, 35, 60, -60], stop: [20, 120, 0, -20], run: [60, 60, 0, 0],
};
const ARM = 110, LEG = 120;
const face = (ex: string, talking: boolean, f: number) => {
  const open = talking && Math.floor(f / 5) % 2 === 0;
  const mouth =
    ex === "shock" ? <ellipse cx={0} cy={26} rx={13} ry={17} fill={INK} /> :
    ex === "sad" ? <path d="M-18 34 Q0 14 18 34" fill="none" stroke={INK} strokeWidth={7} strokeLinecap="round" /> :
    ex === "angry" ? (open ? <path d="M-18 24 L18 24 L12 38 L-12 38 Z" fill={INK} /> : <path d="M-18 32 L18 32" stroke={INK} strokeWidth={7} strokeLinecap="round" />) :
    ex === "smile" || ex === "grin" ? <path d={open ? "M-20 20 Q0 48 20 20 Z" : "M-20 22 Q0 44 20 22"} fill={open ? INK : "none"} stroke={INK} strokeWidth={7} strokeLinecap="round" /> :
    ex === "scared" ? <path d="M-16 34 Q-8 24 0 34 Q8 24 16 34" fill="none" stroke={INK} strokeWidth={6} strokeLinecap="round" /> :
    open ? <ellipse cx={0} cy={28} rx={11} ry={9} fill={INK} /> : <path d="M-14 28 L14 28" stroke={INK} strokeWidth={7} strokeLinecap="round" />;
  const eyeR = ex === "shock" || ex === "scared" ? 13 : 8;
  const brows = ex === "angry" ? <><path d="M-34 -22 L-8 -12" stroke={INK} strokeWidth={8} strokeLinecap="round" /><path d="M34 -22 L8 -12" stroke={INK} strokeWidth={8} strokeLinecap="round" /></> :
    ex === "sad" || ex === "scared" ? <><path d="M-34 -12 L-8 -24" stroke={INK} strokeWidth={7} strokeLinecap="round" /><path d="M34 -12 L8 -24" stroke={INK} strokeWidth={7} strokeLinecap="round" /></> : null;
  const blink = f % 90 > 86;
  return <g>{brows}{blink ? <><path d="M-32 -2 L-14 -2" stroke={INK} strokeWidth={6} /><path d="M14 -2 L32 -2" stroke={INK} strokeWidth={6} /></> : <><circle cx={-24} cy={-2} r={eyeR} fill={INK} /><circle cx={24} cy={-2} r={eyeR} fill={INK} /></>}{mouth}</g>;
};
const limb = (x: number, y: number, ang: number, bend: number, len: number) => {
  const r1 = (ang * Math.PI) / 180, r2 = ((ang + bend) * Math.PI) / 180;
  const mx = x + Math.sin(r1) * len * 0.5, my = y + Math.cos(r1) * len * 0.5;
  return { mx, my, ex: mx + Math.sin(r2) * len * 0.5, ey: my + Math.cos(r2) * len * 0.5 };
};
const Person: React.FC<{ c: Char; f: number; local: number }> = ({ c, f, local }) => {
  const pose = POSES[c.pose || "idle"] || POSES.idle, sc = (c.scale ?? 1) * 1.6, bob = Math.sin(f / 7 + (c.x * 9)) * 4;
  const enter = c.enter === "pop" ? Math.min(1, local / 8) : c.enter === "slide" ? Math.min(1, local / 14) : 1;
  const ease = 1 - Math.pow(1 - enter, 3);
  const x = c.walkTo !== undefined ? c.x * W + (c.walkTo - c.x) * W * Math.min(1, local / 40) : c.x * W - (c.enter === "slide" ? (1 - ease) * 500 : 0);
  const y = (c.y ?? 0.4) * H + bob, flip = c.flip ? -1 : 1, color = c.color || "#e8553b", skin = c.skin || "#f6c9a0";
  const walking = c.pose === "run" || c.walkTo !== undefined, sw = walking ? Math.sin(f / 3) * 28 : 0;
  const hip = { x: 0, y: 150 }, sh = { x: 0, y: 5 };
  const aL = limb(-28, 14, -(pose[0] + sw), -pose[2], ARM * 1.6), aR = limb(28, 14, pose[1] + sw, pose[3], ARM * 1.6);
  const lL = limb(-16, hip.y, -(6 + sw * 0.8), 3, LEG * 1.15), lR = limb(16, hip.y, 6 + sw * 0.8, -3, LEG * 1.15);
  const L = (p: any, w = 22) => <polyline points={`${p.x0},${p.y0} ${p.mx},${p.my} ${p.ex},${p.ey}`} fill="none" stroke={INK} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" />;
  return (
    <g transform={`translate(${x},${y}) scale(${sc * flip},${sc}) scale(${0.7 + 0.3 * ease})`} style={{ opacity: enter }}>
      <ellipse cx={0} cy={hip.y + LEG * 1.15 + 6} rx={80} ry={14} fill="rgba(0,0,0,0.18)" />
      {L({ x0: -16, y0: hip.y, ...lL })}{L({ x0: 16, y0: hip.y, ...lR })}
      <rect x={-46} y={-14} width={92} height={178} rx={42} fill={color} stroke={INK} strokeWidth={9} />
      {L({ x0: -28, y0: 14, ...aL }, 20)}{L({ x0: 28, y0: 14, ...aR }, 20)}
      <circle cx={aL.ex} cy={aL.ey} r={13} fill={skin} stroke={INK} strokeWidth={6} /><circle cx={aR.ex} cy={aR.ey} r={13} fill={skin} stroke={INK} strokeWidth={6} />
      {c.hold ? <text x={aR.ex} y={aR.ey + 14} fontSize={64} textAnchor="middle">{c.hold}</text> : null}
      <g transform="translate(0,-80)">
        {c.hair ? <ellipse cx={0} cy={-52} rx={66} ry={40} fill={c.hair} stroke={INK} strokeWidth={8} /> : null}
        <circle cx={0} cy={0} r={78} fill={skin} stroke={INK} strokeWidth={9} />
        {c.hair ? <path d="M-74 -14 Q0 -92 74 -14 Q40 -50 0 -46 Q-40 -50 -74 -14 Z" fill={c.hair} stroke={INK} strokeWidth={7} /> : null}
        {c.hat ? <path d="M-80 -24 Q0 -120 80 -24 Z M-92 -22 L92 -22" fill={c.hat} stroke={INK} strokeWidth={8} strokeLinejoin="round" /> : null}
        {face(c.ex || "neutral", !!c.talk, f)}
      </g>
    </g>
  );
};
const Scene: React.FC<{ s: Shot; f: number }> = ({ s, f }) => {
  const sc = s.scene || "room";
  return (
    <g>
      <rect width={W} height={H} fill={s.bg} />
      {sc === "night" ? <>{Array.from({ length: 26 }).map((_, i) => <circle key={i} cx={(i * 197) % W} cy={(i * 331) % 900 + 40} r={(i % 3) + 2} fill="#fff" opacity={0.5 + 0.5 * Math.abs(Math.sin(f / 20 + i))} />)}<circle cx={850} cy={260} r={90} fill="#fff6c8" /><rect y={1150} width={W} height={H} fill="#0e1228" /></> : null}
      {sc === "room" ? <><rect y={1200} width={W} height={H} fill="rgba(0,0,0,0.16)" /><rect x={90} y={520} width={260} height={320} rx={10} fill="rgba(255,255,255,0.55)" stroke={INK} strokeWidth={9} /><path d="M220 520 V840 M90 680 H350" stroke={INK} strokeWidth={7} /></> : null}
      {sc === "street" ? <><rect y={1200} width={W} height={H} fill="#7d8591" /><rect y={1190} width={W} height={26} fill="#c9ced6" />{[120, 420, 720].map((x) => <rect key={x} x={x} y={560} width={220} height={640} fill="rgba(255,255,255,0.28)" stroke={INK} strokeWidth={8} />)}</> : null}
      {sc === "shelf" ? <><rect y={1200} width={W} height={H} fill="rgba(0,0,0,0.2)" />{[420, 700, 980].map((y) => <rect key={y} x={0} y={y} width={W} height={20} fill="rgba(0,0,0,0.35)" />)}{Array.from({ length: 12 }).map((_, i) => <rect key={i} x={20 + i * 88} y={(i % 3) * 280 + 280} width={70} height={120} rx={8} fill={["#e8553b", "#3b8be8", "#f2c230"][i % 3]} stroke={INK} strokeWidth={6} opacity={0.85} />)}</> : null}
      {sc === "chat" ? <><rect width={W} height={230} fill="#1b2250" /><circle cx={120} cy={115} r={52} fill="#ffd23f" stroke={INK} strokeWidth={7} /><text x={200} y={135} fontSize={58} fontFamily="Arial Black, Helvetica, Arial" fill="#fff">Marktplaats-koper</text></> : null}
      {sc === "void" ? <rect y={1200} width={W} height={H} fill="rgba(0,0,0,0.12)" /> : null}
    </g>
  );
};
const ItemView: React.FC<{ it: Item; local: number }> = ({ it, local }) => {
  const t = it.t ?? 0, p = Math.max(0, Math.min(1, (local / 30 - t) * 6)); if (local / 30 < t) return null;
  const pop = 1 + 0.25 * Math.max(0, 1 - p) + 0.0, s = (it.size ?? 1) * (0.6 + 0.4 * p) * pop;
  const tr = `translate(${it.x * W},${it.y * H}) rotate(${it.rot ?? 0}) scale(${s})`;
  if (it.kind === "emoji") return <text transform={tr} fontSize={200} textAnchor="middle" dominantBaseline="middle">{it.text}</text>;
  if (it.kind === "title") { const n = (it.text || "").length, fs = Math.min(92, 1000 / Math.max(6, n) * 1.15), w = Math.min(980, n * fs * 0.72 + 90); return <g transform={tr}><rect x={-w / 2} y={-74} width={w} height={148} rx={28} fill={it.bg || "#ffd23f"} stroke={INK} strokeWidth={10} /><text textAnchor="middle" dominantBaseline="central" fontSize={fs} fontFamily="Arial Black, Helvetica, Arial" fontWeight={900} fill={it.color || INK}>{it.text}</text></g>; }
  if (it.kind === "card") return <g transform={tr}><rect x={-330} y={-90} width={660} height={180} rx={34} fill="#fff" stroke={INK} strokeWidth={9} /><circle cx={-250} cy={0} r={38} fill={it.bg || "#3fbf6a"} stroke={INK} strokeWidth={6} /><text x={-190} y={-14} fontSize={46} fontFamily="Arial Black, Helvetica, Arial" fill={INK}>{it.text}</text><text x={-190} y={44} fontSize={36} fontFamily="Helvetica, Arial" fill="#555">{it.sub}</text></g>;
  if (it.kind === "bubble") { const wrap = (t: string, n: number) => { const o: string[] = []; let l = ""; for (const w of t.split(" ")) { if ((l + " " + w).trim().length > n) { o.push(l); l = w; } else l = (l + " " + w).trim(); } if (l) o.push(l); return o; }; const ls = wrap(it.text || "", 24), hh = ls.length * 58 + 56, w = 780, right = it.sub === "r"; return <g transform={tr}><rect x={right ? 0 : -w} y={-hh / 2} width={w} height={hh} rx={44} fill={right ? "#3b8be8" : "#ffffff"} stroke={INK} strokeWidth={9} />{ls.map((t, i) => <text key={i} x={right ? w / 2 : -w / 2} y={-hh / 2 + 28 + 58 * (i + 1) - 10} textAnchor="middle" fontSize={50} fontFamily="Helvetica, Arial" fontWeight={700} fill={right ? "#fff" : INK}>{t}</text>)}</g>; }
  if (it.kind === "big") return <text transform={tr} fontSize={150} fontFamily="Arial Black, Helvetica, Arial" fontWeight={900} textAnchor="middle" dominantBaseline="middle" fill={it.color || "#fff"} stroke={INK} strokeWidth={16} paintOrder="stroke">{it.text}</text>;
  if (it.kind === "num") return <text transform={tr} fontSize={220} fontFamily="Arial Black, Helvetica, Arial" fontWeight={900} textAnchor="middle" dominantBaseline="middle" fill={it.color || "#fff"} stroke={INK} strokeWidth={18} paintOrder="stroke">{it.text}</text>;
  return null;
};
export const StickShort: React.FC<{ spec: Spec; words: any[] }> = ({ spec, words }) => {
  const f = useCurrentFrame();
  const s = spec.shots.find((x) => f >= x.a && f < x.b) || spec.shots[spec.shots.length - 1];
  const local = f - s.a, dur = s.b - s.a, pr = Math.min(1, local / Math.max(1, dur));
  const z = interpolate(pr, [0, 1], s.zoom || [1.0, 1.08], { easing: Easing.out(Easing.quad) });
  const px = interpolate(pr, [0, 1], s.pan || [0, 0]);
  const sh = s.shake ? [Math.sin(f * 2.3) * s.shake * Math.max(0, 1 - local / 12), Math.cos(f * 3.1) * s.shake * Math.max(0, 1 - local / 12)] : [0, 0];
  return (
    <AbsoluteFill style={{ background: s.bg }}>
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute" }}>
        <g transform={`translate(${W / 2 + px + sh[0]},${H * 0.55 + sh[1]}) scale(${z}) translate(${-W / 2},${-H * 0.55})`}>
          <Scene s={s} f={f} />
          {s.cast.map((c, i) => <Person key={i} c={c} f={f} local={local} />)}
          {(s.items || []).map((it, i) => <ItemView key={i} it={it} local={local} />)}
        </g>
      </svg>
      {s.flash && local < 5 ? <AbsoluteFill style={{ background: "#fff", opacity: 0.8 - local * 0.16 }} /> : null}
      <Captions words={words} />
    </AbsoluteFill>
  );
};
