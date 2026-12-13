// Extra locaties naast de kamer (08-12-2026, Daniel: meerdere plekken per video). Elke plek staat op een eigen x-offset;
// de shotlijst verschuift camera, poppetjes en effecten met dezelfde offset (week_specs.py, PLACES).
import * as THREE from "three";
import { Batch, boxGeo, V, lam, quad } from "./geo";
import { ctex } from "./paint";
import { buildRoom, hoodieMesh, PALS } from "./set";
import { hoodie } from "./ui";

export const PLACES: Record<string, number> = { room: 0, street: 60, parcel: 120, market: 180, bedroom: -60, kitchen: -120, park: -180, wall: 240, closed: 300, kringloop: 360 };
const col = (c: string) => lam("c" + c, () => ({ color: c }));
const box = (b: Batch, c: string, cx: number, cy: number, cz: number, w: number, h: number, d: number, rotY = 0) => {
  const g = boxGeo(V(-w / 2, -h / 2, -d / 2), V(w / 2, h / 2, d / 2), 0, true);
  b.add(g, col(c), new THREE.Matrix4().compose(V(cx, cy, cz), new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), rotY), V(1, 1, 1)));
};
const ground = (b: Batch, c: string, x0: number, x1: number, z0: number, z1: number, y = 0) => b.add(quad(V(x0, y, z1), V(x1, y, z1), V(x1, y, z0), V(x0, y, z0)), col(c));
const ball = (b: Batch, c: string, x: number, y: number, z: number, r: number) => b.add(new THREE.IcosahedronGeometry(r, 1), col(c), new THREE.Matrix4().makeTranslation(x, y, z));
const sign = (b: Batch, text: string, bg: string, x: number, y: number, z: number, w: number, h: number) => {
  const m = lam("sign" + text + bg, () => ({ map: ctex("sign" + text + bg, 1024, Math.round((1024 * h) / w), (g) => {
    const H = Math.round((1024 * h) / w); g.fillStyle = bg; g.fillRect(0, 0, 1024, H); g.strokeStyle = "#241726"; g.lineWidth = 22; g.strokeRect(0, 0, 1024, H);
    let s = H * 0.58; g.font = `bold ${s}px 'Helvetica Neue', Arial, sans-serif`; const tw = g.measureText(text).width; if (tw > 920) s *= 920 / tw;
    g.font = `bold ${s}px 'Helvetica Neue', Arial, sans-serif`; g.fillStyle = "#ffffff"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(text, 512, H / 2);
  }) }));
  b.add(quad(V(x - w / 2, y - h / 2, z), V(x + w / 2, y - h / 2, z), V(x + w / 2, y + h / 2, z), V(x - w / 2, y + h / 2, z)), m);
};
const tree = (b: Batch, x: number, z: number, s = 1) => { box(b, "#7a4f33", x, 0.8 * s, z, 0.24 * s, 1.6 * s, 0.24 * s); ball(b, "#4f9c46", x, 2.1 * s, z, 0.85 * s); ball(b, "#5db04f", x - 0.5 * s, 1.75 * s, z + 0.2, 0.55 * s); ball(b, "#438a3d", x + 0.55 * s, 1.8 * s, z - 0.1, 0.6 * s); };
const bench = (b: Batch, x: number, z: number) => {
  for (const sx of [-0.8, 0.8]) { box(b, "#3b3f4a", x + sx, 0.24, z, 0.08, 0.48, 0.5); box(b, "#3b3f4a", x + sx, 0.72, z - 0.26, 0.08, 0.7, 0.06); }
  for (const [y, dz] of [[0.5, -0.14], [0.5, 0.1], [0.85, -0.28], [1.05, -0.3]]) box(b, "#b98456", x, y, z + dz, 1.9, 0.09, 0.18);
};
const house = (b: Batch, x: number, w: number, h: number, wall: string, door: string, z = -3.2) => {
  box(b, wall, x, h / 2, z - 0.3, w, h, 0.6); box(b, "#8c3b4a", x, h + 0.14, z - 0.2, w + 0.1, 0.28, 0.9);
  box(b, "#f7f1e6", x - w * 0.22, 1.0, z + 0.02, 0.78, 2.0, 0.08); box(b, door, x - w * 0.22, 0.96, z + 0.07, 0.62, 1.88, 0.05); box(b, "#e8c45a", x - w * 0.22 + 0.2, 0.95, z + 0.12, 0.06, 0.06, 0.04);
  for (const [dx, y] of [[w * 0.25, 1.35], [w * 0.25, 2.85], [-w * 0.22, 2.85]]) { box(b, "#f7f1e6", x + dx, y, z + 0.02, 0.78, 0.8, 0.08); box(b, "#9fd0f0", x + dx, y, z + 0.07, 0.66, 0.68, 0.04); box(b, "#f7f1e6", x + dx, y, z + 0.1, 0.04, 0.68, 0.03); }
};

const street = (b: Batch) => {
  ground(b, "#c9bfb0", -14, 14, -4, 3.2); ground(b, "#5d6068", -14, 14, 3.2, 12, -0.01); ground(b, "#8f8a80", -14, 14, -20, -4, -0.01);
  box(b, "#e8e2d6", 0, 0.05, 3.2, 28, 0.1, 0.18);
  house(b, -5.6, 2.6, 3.6, "#d89a62", "#2f4a8a"); house(b, -2.8, 2.9, 4.1, "#e9d8bd", "#3f8f5a"); house(b, 0.2, 2.9, 3.5, "#c46a6a", "#f2e6cf"); house(b, 3.2, 2.9, 4.0, "#7aa6a1", "#e2453c"); house(b, 6.1, 2.7, 3.4, "#6d7fb0", "#5a3b2a");
  box(b, "#3b3f4a", 2.0, 1.5, -2.2, 0.09, 3.0, 0.09); box(b, "#fff4c2", 2.0, 3.1, -2.2, 0.32, 0.26, 0.32);
};
const parcel = (b: Batch) => {
  ground(b, "#c2c6cf", -12, 12, -4, 12);
  box(b, "#f2e6cf", 0, 2.2, -3.4, 12, 4.4, 0.3); box(b, "#2f4a8a", 0, 3.55, -3.2, 12, 0.14, 0.12);
  sign(b, "PARCEL POINT", "#e8963a", 0, 3.05, -3.15, 3.0, 0.6);
  box(b, "#3b3f4a", -0.15, 1.3, -3.1, 3.5, 2.6, 0.3);
  const cs = ["#4a90e2", "#5aa0ea"];
  for (let i = 0; i < 5; i++) for (let j = 0; j < 4; j++) { const x = -1.5 + i * 0.67, y = 0.4 + j * 0.6; if (i === 2 && j === 1) { box(b, "#1d1f27", x, y, -2.93, 0.6, 0.52, 0.04); continue; } box(b, cs[(i + j) % 2], x, y, -2.91, 0.6, 0.52, 0.06); box(b, "#f7f1e6", x + 0.2, y, -2.86, 0.07, 0.14, 0.03); }
  box(b, "#c25a4c", 2.4, 0.5, -2.7, 0.55, 1.0, 0.5); box(b, "#c79a5b", -2.45, 0.22, -2.4, 0.6, 0.44, 0.5, 0.3);
};
const stall = (b: Batch, x: number, z: number, awning: string, goods: string[]) => {
  box(b, "#b98456", x, 0.78, z, 1.9, 0.08, 0.8); for (const sx of [-0.88, 0.88]) { box(b, "#6b4a33", x + sx, 0.39, z + 0.3, 0.08, 0.78, 0.08); box(b, "#6b4a33", x + sx, 1.35, z - 0.36, 0.07, 2.7, 0.07); }
  for (let i = 0; i < 6; i++) box(b, i % 2 ? "#f7f1e6" : awning, x - 0.86 + i * 0.345, 2.72, z - 0.05, 0.345, 0.12, 1.1);
  goods.forEach((c, i) => { box(b, c, x - 0.6 + i * 0.6, 0.9, z, 0.46, 0.1, 0.4); box(b, c, x - 0.6 + i * 0.6, 1.0, z, 0.4, 0.09, 0.36, 0.15); });
};
const market = (b: Batch, name = "FLEA MARKET") => {
  ground(b, "#c9b79a", -14, 14, -14, 12);
  stall(b, -2.6, -2.4, "#e2453c", ["#2f4a8a", "#e8c45a", "#5d7a3a"]); stall(b, 0, -2.9, "#12a594", ["#e2453c", "#7b5ac9", "#f2e6cf"]); stall(b, 2.7, -2.4, "#4a6fb5", ["#c25a7a", "#3f6fb5", "#e8963a"]);
  box(b, "#3b3f4a", 1.75, 1.75, -1.2, 1.2, 0.05, 0.05); for (const x of [1.15, 2.35]) box(b, "#3b3f4a", x, 0.88, -1.2, 0.05, 1.75, 0.05);
  ["#5a3b2a", "#2f4a8a", "#8c3b4a"].forEach((c, i) => hoodieMesh(b, 1.4 + i * 0.35, 1.4, -1.2, c));
  house(b, -6, 3.4, 4.0, "#e9d8bd", "#3f8f5a", -8); house(b, -2, 3.6, 4.6, "#d89a62", "#2f4a8a", -8); house(b, 2.2, 3.6, 3.8, "#7aa6a1", "#e2453c", -8); house(b, 6.2, 3.4, 4.4, "#c46a6a", "#f2e6cf", -8);
  sign(b, name, "#8c3b4a", 0, 3.35, -3.2, 2.4, 0.5);
};
const park = (b: Batch) => {
  ground(b, "#7fbf5a", -16, 16, -20, 12); ground(b, "#d8c69a", -16, 16, -0.4, 1.9, 0.01);
  tree(b, -2.6, -3.0, 1.1); tree(b, 2.7, -2.6, 0.95); tree(b, 0.6, -6.5, 1.4); tree(b, -5, -7, 1.5); tree(b, 5.5, -6, 1.2);
  bench(b, 0, -1.0);
  for (const [x, z, c] of [[-1.8, -1.6, "#e8c45a"], [1.9, -1.4, "#e2453c"], [-2.4, 2.6, "#f7f1e6"], [2.2, 2.4, "#e8c45a"]] as const) ball(b, c, x, 0.1, z, 0.09);
};
const wallHoodie = (b: Batch) => { box(b, "#f4f0e8", 0.75, 1.3, -2.55, 2.0, 2.6, 0.2); box(b, "#6b4a33", 0.75, 2.12, -2.4, 0.3, 0.06, 0.12);
  const m = lam("wallhoodie", () => ({ map: ctex("wallhoodie", 512, 512, (g) => { g.fillStyle = "#f4f0e8"; g.fillRect(0, 0, 512, 512); hoodie(g, 256, 235, 2.35, "#2f4a8a"); g.fillStyle = "#ffffff"; g.strokeStyle = "#241726"; g.lineWidth = 5; g.fillRect(232, 175, 48, 30); g.strokeRect(232, 175, 48, 30); g.fillStyle = "#241726"; g.font = "bold 20px Arial"; g.textAlign = "center"; g.fillText("M", 256, 197); }) }));
  b.add(quad(V(0.1, 0.9, -2.42), V(1.4, 0.9, -2.42), V(1.4, 2.2, -2.42), V(0.1, 2.2, -2.42)), m); };
const shutter = (b: Batch) => { for (let i = 0; i < 12; i++) box(b, i % 2 ? "#9aa0ab" : "#b7bcc6", -0.15, 0.12 + i * 0.22, -2.7, 3.7, 0.2, 0.08); sign(b, "CLOSED", "#e2453c", -0.15, 1.5, -2.62, 1.8, 0.55); };
const bedroomProps = (b: Batch) => {
  box(b, "#6b4a33", 1.5, 0.22, -1.9, 2.0, 0.34, 2.4); box(b, "#f7f1e6", 1.5, 0.46, -1.9, 1.9, 0.18, 2.3); box(b, "#7b5ac9", 1.5, 0.58, -1.5, 1.94, 0.12, 1.5); box(b, "#ffffff", 1.5, 0.64, -2.75, 1.3, 0.18, 0.42); box(b, "#5a3b2a", 1.5, 0.75, -3.18, 2.05, 1.0, 0.1);
  box(b, "#b98456", -1.5, 0.35, -2.9, 0.6, 0.7, 0.5); box(b, "#3b3f4a", -1.5, 0.82, -2.9, 0.06, 0.24, 0.06); box(b, "#fff4c2", -1.5, 1.02, -2.9, 0.38, 0.26, 0.38);
  box(b, "#e2453c", 0.7, 0.67, -1.0, 0.34, 0.06, 0.2, 0.6); box(b, "#f2e6cf", -0.9, 0.05, -1.4, 0.4, 0.08, 0.28, 0.4);
};
const kitchenProps = (b: Batch) => {
  box(b, "#f7f1e6", -1.3, 0.45, -2.95, 2.4, 0.9, 0.6); box(b, "#6b4a33", -1.3, 0.93, -2.95, 2.5, 0.07, 0.66);
  for (const x of [-2.1, -1.3, -0.5]) box(b, "#d89a62", x, 0.45, -2.63, 0.7, 0.74, 0.04);
  box(b, "#e8e8ee", 2.35, 1.0, -2.9, 0.8, 2.0, 0.7); box(b, "#3b3f4a", 2.05, 1.3, -2.53, 0.05, 0.5, 0.04);
  box(b, "#e2453c", -1.9, 1.1, -2.95, 0.26, 0.28, 0.26); box(b, "#4a90e2", -0.7, 1.06, -2.95, 0.18, 0.2, 0.18);
  box(b, "#b98456", 1.25, 0.76, -1.0, 1.2, 0.07, 0.8); for (const sx of [-0.52, 0.52]) for (const sz of [-1.32, -0.68]) box(b, "#6b4a33", 1.25 + sx, 0.38, sz, 0.07, 0.76, 0.07);
  box(b, "#f7f1e6", 1.15, 0.81, -0.95, 0.4, 0.02, 0.28, 0.2); box(b, "#5aa58a", 1.6, 0.87, -1.15, 0.16, 0.16, 0.16);
};

export const buildPlaces = (root: THREE.Object3D, names: string[]) => {
  for (const n of names) {
    const x = PLACES[n]; if (x === undefined || n === "room") continue;
    const g = new THREE.Group(); g.position.x = x; root.add(g); const b = new Batch();
    if (n === "bedroom" || n === "kitchen") {
      buildRoom(g, n === "bedroom" ? PALS.e : PALS.f, { rail: false, shelves: false, parcels: false, desk: false });
      (n === "bedroom" ? bedroomProps : kitchenProps)(b);
    } else ({ street, parcel, market, park, wall: street, closed: parcel, kringloop: (bb: Batch) => market(bb, "KRINGLOOP") } as Record<string, (b: Batch) => void>)[n](b);
    if (n === "wall") wallHoodie(b);
    if (n === "closed") shutter(b);
    b.build(g);
  }
};
