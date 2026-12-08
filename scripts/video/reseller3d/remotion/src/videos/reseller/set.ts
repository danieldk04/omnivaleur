// The reseller's room: floor, three walls (the fourth is the camera), window, desk with laptop, clothes rail with
// hoodies, shelves with boxes and folded stock, parcel stack, rug and plant. Everything is boxes with painted
// textures and two-tone materials, so the ink pass draws the outlines.
import * as THREE from "three";
import { Batch, boxGeo, V, lam, quad } from "./geo";
import { ctex, planksHD, rep, rng } from "./paint";

export type Pal = { wall: string; wain: string; rug: string; accent: string; floor?: string };
export const PALS: Record<string, Pal> = {
  a: { wall: "#e9d8bd", wain: "#7aa6a1", rug: "#d9604c", accent: "#2f4a8a" },
  b: { wall: "#cfe3d4", wain: "#d89a62", rug: "#4a6fb5", accent: "#c25a7a" },
  c: { wall: "#f0d3c4", wain: "#6d7fb0", rug: "#e0b04a", accent: "#2f8f6a" },
  d: { wall: "#d8dcec", wain: "#c46a6a", rug: "#5aa58a", accent: "#e8963a" },
  e: { wall: "#8f9bd0", wain: "#4a4f7a", rug: "#c25a7a", accent: "#e8c45a" },
  f: { wall: "#f3e7b8", wain: "#5aa58a", rug: "#e2453c", accent: "#2f4a8a" },
};
export const LAPTOP = { pos: [0, 1.03, -2.9] as [number, number, number], w: 0.72, h: 0.45 };
const col = (c: string) => lam("c" + c, () => ({ color: c }));
const box = (b: Batch, m: THREE.Material, cx: number, cy: number, cz: number, w: number, h: number, d: number, rotY = 0) => {
  const g = boxGeo(V(-w / 2, -h / 2, -d / 2), V(w / 2, h / 2, d / 2), 0, true);
  b.add(g, m, new THREE.Matrix4().compose(V(cx, cy, cz), new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), rotY), V(1, 1, 1)));
};
const wallTex = (p: Pal) => ctex("wall" + p.wall + p.wain, 512, 1024, (g, r) => {
  g.fillStyle = p.wall; g.fillRect(0, 0, 512, 1024);
  for (let i = 0; i < 90; i++) { g.fillStyle = r() > 0.5 ? "rgba(255,255,255,0.12)" : "rgba(120,90,60,0.07)"; g.beginPath(); g.arc(r() * 512, r() * 700, 20 + r() * 60, 0, 7); g.fill(); }
  g.fillStyle = p.wain; g.fillRect(0, 700, 512, 324);
  g.fillStyle = "rgba(0,0,0,0.12)"; g.fillRect(0, 696, 512, 8);
  g.strokeStyle = "rgba(0,0,0,0.14)"; g.lineWidth = 4;
  for (let x = 0; x < 512; x += 128) { g.strokeRect(x + 14, 730, 100, 260); }
});
const cardboard = () => ctex("cardboard", 256, 256, (g, r) => {
  g.fillStyle = "#c79a5b"; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 40; i++) { g.fillStyle = r() > 0.5 ? "rgba(255,230,180,0.18)" : "rgba(90,60,30,0.12)"; g.fillRect(r() * 256, r() * 256, 40 + r() * 80, 5 + r() * 12); }
  g.fillStyle = "#e8d3a8"; g.fillRect(0, 108, 256, 40);
});
export const hoodieMesh = (b: Batch, x: number, y: number, z: number, c: string) => {
  const m = col(c), dark = col("#2a2530");
  box(b, m, x, y, z, 0.5, 0.62, 0.14); box(b, m, x - 0.3, y + 0.05, z, 0.14, 0.5, 0.12, 0.2); box(b, m, x + 0.3, y + 0.05, z, 0.14, 0.5, 0.12, -0.2);
  box(b, m, x, y + 0.36, z - 0.01, 0.3, 0.14, 0.18); box(b, dark, x, y + 0.5, z, 0.04, 0.34, 0.04);
};
const folded = (b: Batch, x: number, y: number, z: number, cs: string[], w = 0.5) => cs.forEach((c, i) => box(b, col(c), x, y + 0.07 + i * 0.12, z, w, 0.11, 0.38));

export const buildRoom = (root: THREE.Object3D, p: Pal, opt: { rail?: boolean; shelves?: boolean; parcels?: boolean; desk?: boolean; sale?: boolean } = {}) => {
  const b = new Batch();
  const floor = lam("floorHD", () => ({ map: rep(planksHD(), 4, 4) }));
  const wall = lam("wall" + p.wall + p.wain, () => ({ map: wallTex(p) }));
  const X = 3.4, Zb = -3.3, Zf = 9, Hh = 3.4;
  b.add(quad(V(-X, 0, Zf), V(X, 0, Zf), V(X, 0, Zb), V(-X, 0, Zb), 4, 4), floor);
  b.add(quad(V(-X, 0, Zb), V(X, 0, Zb), V(X, Hh, Zb), V(-X, Hh, Zb), 2, 1.6), wall);
  b.add(quad(V(-X, 0, Zf), V(-X, 0, Zb), V(-X, Hh, Zb), V(-X, Hh, Zf), 2.2, 1.6), wall);
  b.add(quad(V(X, 0, Zb), V(X, 0, Zf), V(X, Hh, Zf), V(X, Hh, Zb), 2.2, 1.6), wall);
  const trim = col("#f7f1e6");
  box(b, trim, 0, 0.07, Zb + 0.04, 6.8, 0.14, 0.08); box(b, trim, -X + 0.04, 0.07, 0, 0.08, 0.14, 6.9); box(b, trim, X - 0.04, 0.07, 0, 0.08, 0.14, 6.9);
  // window: frame, sill, curtains (glass is a bright quad)
  const wx = 1.7, wy = 1.9, frame = col("#f7f1e6");
  box(b, frame, wx, wy, Zb + 0.06, 1.5, 1.5, 0.1); box(b, col("#bfe2f7"), wx, wy, Zb + 0.12, 1.3, 1.3, 0.04);
  box(b, frame, wx, wy, Zb + 0.15, 0.06, 1.3, 0.05); box(b, frame, wx, wy, Zb + 0.15, 1.3, 0.06, 0.05); box(b, frame, wx, wy - 0.78, Zb + 0.14, 1.7, 0.07, 0.2);
  box(b, col(p.accent), wx - 0.95, wy, Zb + 0.16, 0.32, 1.7, 0.1); box(b, col(p.accent), wx + 0.95, wy, Zb + 0.16, 0.32, 1.7, 0.1);
  // rug
  const rug = new THREE.CylinderGeometry(1.7, 1.7, 0.03, 40); b.add(rug, col(p.rug), new THREE.Matrix4().makeTranslation(0, 0.016, 0.3));
  const ring = new THREE.CylinderGeometry(1.2, 1.2, 0.035, 40); b.add(ring, col("#f2e6cf"), new THREE.Matrix4().makeTranslation(0, 0.02, 0.3));
  if (opt.desk !== false) {
    const wood = col("#b98456"), leg = col("#6b4a33");
    box(b, wood, 0, 0.76, -2.75, 2.8, 0.07, 0.85);
    for (const sx of [-1.3, 1.3]) for (const sz of [-3.1, -2.4]) box(b, leg, sx, 0.38, sz, 0.08, 0.76, 0.08);
    box(b, col("#d4d7dd"), 0, 0.82, -2.62, 0.74, 0.04, 0.5); // laptop base
    box(b, col("#ced1d8"), 0, 1.04, -2.9, 0.78, 0.5, 0.04); // screen back (the picture is a separate quad)
    box(b, col("#fff4c2"), -1.1, 0.86, -2.9, 0.12, 0.2, 0.12); box(b, col("#e2453c"), -1.1, 1.1, -2.9, 0.34, 0.1, 0.34); // lamp
    box(b, col("#eee"), 1.05, 0.83, -2.6, 0.3, 0.07, 0.3); box(b, col("#5aa58a"), 1.05, 0.92, -2.6, 0.24, 0.11, 0.24); // mug / tape
    box(b, col("#f7f1e6"), 1.0, 0.82, -2.9, 0.4, 0.06, 0.32);
  }
  if (opt.rail !== false) {
    const bar = col("#3b3f4a");
    box(b, bar, -X + 0.5, 1.75, -0.3, 0.05, 0.05, 4.2); box(b, bar, -X + 0.5, 0.88, -2.4, 0.06, 1.75, 0.06); box(b, bar, -X + 0.5, 0.88, 1.8, 0.06, 1.75, 0.06);
    box(b, bar, -X + 0.5, 0.02, -2.4, 0.5, 0.04, 0.06); box(b, bar, -X + 0.5, 0.02, 1.8, 0.5, 0.04, 0.06);
    ["#2f4a8a", "#e2453c", "#e8c45a", "#3f6fb5", "#8c3b4a", "#5d7a3a", "#7b5ac9", "#b5653f", "#2f5f6a", "#c25a7a"].forEach((c, i) => hoodieMesh(b, -X + 0.5, 1.4, -2.0 + i * 0.4, c));
  }
  if (opt.shelves !== false) {
    const sh = col("#9a6a44"), side = col("#7a4f33");
    for (const z of [-3.0, -1.2]) box(b, side, X - 0.3, 1.1, z, 0.5, 2.3, 0.06);
    for (const y of [0.1, 0.8, 1.5, 2.2]) box(b, sh, X - 0.3, y, -2.1, 0.5, 0.06, 1.9);
    const cb = lam("cardboard", () => ({ map: cardboard() }));
    box(b, cb, X - 0.3, 0.37, -2.55, 0.42, 0.6, 0.6); box(b, cb, X - 0.3, 0.37, -1.65, 0.42, 0.6, 0.55);
    folded(b, X - 0.3, 0.83, -2.55, ["#e2453c", "#2f4a8a", "#e8c45a"], 0.36); folded(b, X - 0.3, 0.83, -1.65, ["#5d7a3a", "#f2e6cf", "#7b5ac9", "#c25a7a"], 0.36);
    box(b, cb, X - 0.3, 1.85, -2.5, 0.42, 0.5, 0.55); folded(b, X - 0.3, 1.53, -1.7, ["#3f6fb5", "#e8c45a", "#e2453c"], 0.36);
    box(b, col("#fff"), X - 0.3, 2.45, -2.2, 0.3, 0.4, 0.5);
  }
  if (opt.parcels !== false) {
    const cb = lam("cardboard", () => ({ map: cardboard() }));
    box(b, cb, 2.0, 0.28, 0.3, 0.7, 0.56, 0.55, 0.3); box(b, cb, 2.4, 0.2, 0.9, 0.5, 0.4, 0.4, -0.2); box(b, cb, 2.05, 0.8, 0.32, 0.5, 0.4, 0.4, 0.35);
    box(b, col("#fff"), 1.5, 0.09, 1.0, 0.45, 0.18, 0.3, 0.5);
  }
  // plant
  box(b, col("#c25a4c"), -2.4, 0.22, -2.8, 0.36, 0.44, 0.36);
  for (const [dx, dy, dz, s] of [[0, 0.72, 0, 0.5], [-0.14, 0.95, 0.08, 0.38], [0.15, 0.92, -0.05, 0.36]] as const) b.add(new THREE.IcosahedronGeometry(s / 2, 1), col("#4f9c46"), new THREE.Matrix4().makeTranslation(-2.4 + dx, dy, -2.8 + dz));
  if (opt.sale) box(b, col("#e2453c"), -1.3, 2.2, Zb + 0.08, 1.3, 0.5, 0.05);
  b.build(root);
};
export { rng };
