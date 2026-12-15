// Extra stages for reeks 2: shop, post office, warehouse, call centre, moon, park, church. Built from boxes; each is a Group centred on x=0.
import * as THREE from "three";
import { jacket, parcel, JACKET_COLORS } from "./sets";
const mat = (c: string, r = 0.85) => new THREE.MeshStandardMaterial({ color: c, roughness: r });
const box = (w: number, h: number, d: number, c: string, x = 0, y = 0, z = 0, r = 0.85) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat(c, r)); o.position.set(x, y, z); o.castShadow = true; o.receiveShadow = true; return o; };
const emis = (o: THREE.Mesh, c: string, i = 0.8) => { const m = o.material as THREE.MeshStandardMaterial; m.emissive = new THREE.Color(c); m.emissiveIntensity = i; return o; };
const shell = (g: THREE.Group, floor: string, wall: string, side = true) => {
  g.add(box(16, 0.1, 12, floor, 0, -0.05, 0, 0.7)); g.add(box(16, 5.5, 0.2, wall, 0, 2.75, -2.6, 0.95));
  if (side) { g.add(box(0.2, 5.5, 12, wall, -5, 2.75, 0, 0.95)); g.add(box(0.2, 5.5, 12, wall, 5, 2.75, 0, 0.95)); }
};
const rack = (x: number, z: number, n = 8) => {
  const r = new THREE.Group(); r.add(box(2.2, 0.05, 0.05, "#9aa0a8", 0, 1.7, 0, 0.3));
  for (const s of [-1, 1]) { r.add(box(0.05, 1.7, 0.05, "#9aa0a8", s * 1.05, 0.85, 0, 0.3)); r.add(box(0.05, 0.05, 0.7, "#9aa0a8", s * 1.05, 0.03, 0, 0.3)); }
  for (let i = 0; i < n; i++) { const j = jacket(JACKET_COLORS[(i * 3) % 8]); j.position.set(-0.9 + i * (1.8 / n), 1.72, 0); j.rotation.y = 0.45; j.scale.setScalar(0.8); r.add(j); }
  r.position.set(x, 0, z); return r;
};
const shelf = (x: number, z: number, rows = 4, w = 2.0, h = 2.6) => {
  const g = new THREE.Group(); for (const s of [-1, 1]) g.add(box(0.08, h, 0.6, "#4a5a78", s * w / 2, h / 2, 0));
  for (let r = 0; r < rows; r++) { g.add(box(w, 0.06, 0.6, "#5b6d8f", 0, 0.1 + r * (h / rows), 0)); for (let k = 0; k < 4; k++) { const p = parcel(["#c9a06a", "#d8b27d", "#b98e58"][(r + k) % 3]); p.scale.set(0.9, 0.9, 0.9); p.position.set(-0.7 + k * 0.48, 0.13 + r * (h / rows), 0); g.add(p); } }
  g.position.set(x, 0, z); return g;
};
export const buildShop = () => { const g = new THREE.Group(); shell(g, "#9aa9b5", "#f1d77a"); g.add(rack(-2.2, -1.6)); g.add(rack(2.2, -1.6, 10)); g.add(rack(0, -2.1, 9));
  g.add(box(2.4, 1.0, 0.7, "#8b5a3a", 3.2, 0.5, 0.8)); g.add(emis(box(0.5, 0.35, 0.05, "#55c1ff", 3.0, 1.2, 0.8), "#55c1ff", 0.9)); g.add(emis(box(2.6, 0.5, 0.1, "#e2453c", 0, 3.6, -2.45), "#e2453c", 0.5)); return g; };
export const buildPost = () => { const g = new THREE.Group(); shell(g, "#cfd3d8", "#3d63a0"); g.add(box(5.5, 1.1, 0.8, "#e9e9e6", 0, 0.55, -1.2)); g.add(box(5.5, 1.1, 0.05, "#bfe3ff", 0, 1.7, -1.2, 0.2));
  g.add(emis(box(0.9, 0.5, 0.05, "#ffd23f", 0, 3.4, -2.45), "#ffd23f", 0.6));
  for (let i = 0; i < 4; i++) { const p = parcel(); p.position.set(-4 + i * 0.7, 0, -2.0); g.add(p); const q = parcel("#d8b27d"); q.position.set(-4 + i * 0.7, 0.35, -2.0); g.add(q); }
  for (const x of [-1.8, 1.8]) { g.add(box(0.06, 0.9, 0.06, "#222", x, 0.45, 1.6)); } g.add(box(3.6, 0.05, 0.05, "#c0392b", 0, 0.85, 1.6)); return g; };
export const buildWarehouse = () => { const g = new THREE.Group(); shell(g, "#8f9399", "#b8bcc2"); for (let i = 0; i < 5; i++) g.add(shelf(-3.6 + i * 1.8, -2.0)); for (let i = 0; i < 4; i++) g.add(shelf(-2.7 + i * 1.8, -0.4));
  for (let i = 0; i < 6; i++) { const p = parcel(); p.position.set(-3 + i * 1.2, 0, 1.6 + (i % 2) * 0.5); g.add(p); } return g; };
export const buildCall = () => { const g = new THREE.Group(); shell(g, "#6f7c8f", "#cfd8e3");
  for (let i = 0; i < 5; i++) { const x = -3.6 + i * 1.8; g.add(box(1.5, 0.05, 0.8, "#e9edf2", x, 0.78, -1.6)); g.add(box(1.5, 1.4, 0.06, "#7d92b3", x, 0.7, -2.0)); g.add(emis(box(0.6, 0.4, 0.04, "#1d2330", x, 1.1, -1.7), "#55c1ff", 0.7)); }
  g.add(box(3, 0.05, 1, "#ffffff", 0, 0.78, 0.6)); g.add(box(0.08, 0.78, 0.8, "#444", -1.4, 0.39, 0.6)); g.add(box(0.08, 0.78, 0.8, "#444", 1.4, 0.39, 0.6)); return g; };
export const buildMoon = () => { const g = new THREE.Group(); g.add(box(60, 0.2, 40, "#9a9aa6", 0, -0.1, 0, 1));
  for (let i = 0; i < 9; i++) { const c = new THREE.Mesh(new THREE.SphereGeometry(0.5 + (i % 3) * 0.4, 14, 8), mat("#8a8a96", 1)); c.scale.y = 0.25; c.position.set(-6 + i * 1.6, 0.0, -2.5 - (i % 4)); g.add(c); }
  const earth = new THREE.Mesh(new THREE.SphereGeometry(2.2, 28, 20), mat("#3f7fd0", 0.6)); earth.position.set(2.5, 5.5, -12); g.add(earth);
  const land = new THREE.Mesh(new THREE.SphereGeometry(2.23, 16, 12, 0, 2.0, 0.8, 1.2), mat("#4a9a52", 0.8)); land.position.copy(earth.position); g.add(land);
  const pts = new Float32Array(300 * 3); for (let i = 0; i < 300; i++) { pts[i * 3] = (Math.random() - 0.5) * 60; pts[i * 3 + 1] = Math.random() * 20 + 1; pts[i * 3 + 2] = -18 - Math.random() * 10; }
  const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.BufferAttribute(pts, 3)); g.add(new THREE.Points(geo, new THREE.PointsMaterial({ color: "#ffffff", size: 0.12 })));
  const flag = box(0.04, 1.6, 0.04, "#ddd", -2.8, 0.8, -1.2); g.add(flag); g.add(box(0.7, 0.45, 0.03, "#e2453c", -2.45, 1.4, -1.2)); return g; };
export const buildPark = () => { const g = new THREE.Group(); g.add(box(40, 0.1, 30, "#5fae55", 0, -0.05, 0, 1)); g.add(box(2.2, 0.03, 30, "#d8c9a0", 0, 0.01, 0, 1));
  for (const [x, z] of [[-3.5, -2.5], [3.8, -3.2], [-6, -4], [6.5, -1.5]]) { g.add(box(0.28, 2.0, 0.28, "#6b4a2f", x, 1.0, z)); const c = new THREE.Mesh(new THREE.SphereGeometry(1.3, 14, 10), mat("#3f8f4b")); c.position.set(x, 2.8, z); c.castShadow = true; g.add(c); }
  g.add(box(1.6, 0.08, 0.5, "#8b5a3a", -2.3, 0.5, -0.5)); g.add(box(1.6, 0.5, 0.06, "#8b5a3a", -2.3, 0.8, -0.75)); const pond = new THREE.Mesh(new THREE.CylinderGeometry(2.0, 2.0, 0.04, 28), mat("#6fc3e8", 0.2)); pond.position.set(3.2, 0.02, 1.4); g.add(pond); return g; };
export const buildChurch = () => { const g = new THREE.Group(); shell(g, "#c9b89a", "#f2ece0");
  for (const s of [-1, 1]) for (let i = 0; i < 3; i++) { g.add(box(1.5, 0.5, 0.5, "#7a4a2c", s * 2.4, 0.25, 0.6 + i * 1.1)); g.add(box(1.5, 0.6, 0.08, "#7a4a2c", s * 2.4, 0.8, 0.35 + i * 1.1)); }
  g.add(box(2.6, 0.3, 1.6, "#a88c68", 0, 0.15, -1.7)); const arch = new THREE.Mesh(new THREE.TorusGeometry(1.1, 0.07, 8, 24, Math.PI), mat("#f6f6f6")); arch.position.set(0, 1.9, -2.3); g.add(arch);
  g.add(emis(box(0.9, 1.8, 0.05, "#ffb347", -3.6, 2.6, -2.45), "#ffb347", 0.6)); g.add(emis(box(0.9, 1.8, 0.05, "#6fc3e8", 3.6, 2.6, -2.45), "#6fc3e8", 0.6)); return g; };
