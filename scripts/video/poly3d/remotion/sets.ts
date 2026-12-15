// Sets and props for the Poly videos. Each set lives at its own x offset so one scene holds them all; shots switch visibility.
import * as THREE from "three";
const mat = (c: string, r = 0.8, m = 0) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: m });
const box = (w: number, h: number, d: number, c: string, r = 0.8) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat(c, r)); o.castShadow = true; o.receiveShadow = true; return o; };
const at = <T extends THREE.Object3D>(o: T, x: number, y: number, z: number) => { o.position.set(x, y, z); return o; };

export const jacket = (c: string) => {
  const g = new THREE.Group();
  const t = box(0.5, 0.62, 0.16, c, 0.7); t.position.y = -0.31; g.add(t);
  for (const x of [-1, 1]) { const s = box(0.14, 0.55, 0.15, c, 0.7); s.position.set(x * 0.32, -0.3, 0); s.rotation.z = x * 0.08; g.add(s); }
  const zip = box(0.03, 0.6, 0.17, "#d8d8d8", 0.4); zip.position.set(0, -0.31, 0.01); g.add(zip);
  const col = box(0.32, 0.08, 0.2, "#1d1d22", 0.8); col.position.y = -0.03; g.add(col);
  for (const x of [-1, 1]) { const cf = box(0.15, 0.07, 0.16, "#1d1d22", 0.8); cf.position.set(x * 0.33, -0.56, 0); g.add(cf); }
  const hook = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.012, 6, 12, Math.PI * 1.4), mat("#b0b0b8", 0.3, 0.8)); hook.position.y = 0.06; g.add(hook);
  return g;
};
export const parcel = (c = "#c9a06a") => { const g = new THREE.Group(); const b = box(0.5, 0.35, 0.4, c, 0.9); b.position.y = 0.175; g.add(b); const t = box(0.07, 0.36, 0.41, "#e6d8b8", 0.6); t.position.y = 0.175; g.add(t); return g; };
export const phone = () => { const g = new THREE.Group(); const b = box(0.09, 0.17, 0.012, "#17171c", 0.3); g.add(b); const s = box(0.08, 0.155, 0.002, "#8fd1ff", 0.2); s.position.z = 0.007; (s.material as THREE.MeshStandardMaterial).emissive = new THREE.Color("#4aa8ff"); (s.material as THREE.MeshStandardMaterial).emissiveIntensity = 0.7; g.add(s); return g; };
export const button = () => { const o = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.015, 14), mat("#f4f0e6", 0.4)); o.rotation.x = Math.PI / 2; o.castShadow = true; return o; };
export const bell = () => { const g = new THREE.Group(); g.add(box(0.14, 0.2, 0.05, "#3a3a44", 0.5)); const b = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.02, 12), mat("#ffd23f", 0.3)); b.rotation.x = Math.PI / 2; b.position.set(0, 0, 0.03); g.add(b); return g; };
export const note = (txt = "") => { const g = new THREE.Group(); g.add(box(0.2, 0.2, 0.005, "#ffe66d", 0.9)); return g; };
export const van = () => {
  const g = new THREE.Group();
  const cargo = box(2.6, 1.6, 1.5, "#f3f3f1", 0.6); cargo.position.set(-0.4, 1.1, 0); g.add(cargo);
  const cab = box(1.0, 1.15, 1.5, "#e9e9e6", 0.6); cab.position.set(1.4, 0.88, 0); g.add(cab);
  const win = box(0.05, 0.5, 1.2, "#7ab8e6", 0.2); win.position.set(1.92, 1.1, 0); g.add(win);
  const stripe = box(2.62, 0.22, 1.52, "#12a594", 0.6); stripe.position.set(-0.4, 0.75, 0); g.add(stripe);
  for (const [x, z] of [[-1.1, 0.78], [-1.1, -0.78], [1.3, 0.78], [1.3, -0.78]]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.22, 16), mat("#222", 0.9)); w.rotation.x = Math.PI / 2; w.position.set(x, 0.34, z); w.castShadow = true; g.add(w); }
  return g;
};
const lamp = () => { const g = new THREE.Group(); const p = box(0.06, 1.3, 0.06, "#3a3a3a"); p.position.y = 0.65; g.add(p); const s = new THREE.Mesh(new THREE.ConeGeometry(0.28, 0.3, 16, 1, true), mat("#ffeab5", 0.8)); s.position.y = 1.4; s.material.side = THREE.DoubleSide; (s.material as any).emissive = new THREE.Color("#ffcf7a"); (s.material as any).emissiveIntensity = 0.5; g.add(s); return g; };
const plant = () => { const g = new THREE.Group(); const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.15, 0.3, 12), mat("#b9633b")); pot.position.y = 0.15; g.add(pot); for (let i = 0; i < 6; i++) { const l = new THREE.Mesh(new THREE.SphereGeometry(0.16, 8, 6), mat("#3f8f4b")); l.scale.set(0.6, 1.6, 0.4); const a = i / 6 * Math.PI * 2; l.position.set(Math.cos(a) * 0.12, 0.62, Math.sin(a) * 0.12); l.rotation.z = Math.cos(a) * 0.4; l.rotation.x = Math.sin(a) * 0.4; l.castShadow = true; g.add(l); } return g; };

export const JACKET_COLORS = ["#2e7d5b", "#c0392b", "#2c5f9e", "#d9a21b", "#7a4a2c", "#5b3a8c", "#222831", "#e07a9a"];

export const buildRoom = (variant: "warm" | "cool" = "warm") => {
  const g = new THREE.Group();
  const floor = box(14, 0.1, 10, variant === "warm" ? "#b88b5c" : "#9aa7b4", 0.7); floor.position.set(0, -0.05, 0); g.add(floor);
  const wall = box(14, 5, 0.2, variant === "warm" ? "#ecdcc0" : "#d6e0ea", 0.95); wall.position.set(0, 2.5, -2.4); g.add(wall);
  const side = box(0.2, 5, 10, variant === "warm" ? "#e4d2b4" : "#cdd8e3", 0.95); side.position.set(-4.5, 2.5, 0); g.add(side);
  const rug = box(3.6, 0.02, 2.4, "#4c7a8c", 1); rug.position.set(0, 0.01, 0.2); g.add(rug);
  // window with light
  const win = box(1.7, 1.7, 0.06, "#bfe3ff", 0.2); (win.material as THREE.MeshStandardMaterial).emissive = new THREE.Color("#9fd2ff"); (win.material as THREE.MeshStandardMaterial).emissiveIntensity = 0.9; win.position.set(-2.1, 2.5, -2.27); g.add(win);
  const fr = box(1.9, 1.9, 0.04, "#f6f6f6", 0.6); fr.position.set(-2.1, 2.5, -2.3); g.add(fr);
  // clothing rack with jackets
  const rack = new THREE.Group();
  rack.add(at(box(2.4, 0.05, 0.05, "#9aa0a8", 0.3), 0, 1.7, 0));
  for (const x of [-1.15, 1.15]) { rack.add(at(box(0.05, 1.7, 0.05, "#9aa0a8", 0.3), x, 0.85, 0)); rack.add(at(box(0.05, 0.05, 0.7, "#9aa0a8", 0.3), x, 0.03, 0)); }
  for (let i = 0; i < 9; i++) { const j = jacket(JACKET_COLORS[i % 8]); j.position.set(-1.0 + i * 0.25, 1.72, 0); j.rotation.y = 0.5; j.scale.setScalar(0.85); rack.add(j); }
  rack.position.set(2.6, 0, -1.5); g.add(rack);
  // parcels stack and boxes
  const p = new THREE.Group(); for (let i = 0; i < 3; i++) for (let j = 0; j < 3 - i; j++) { const pc = parcel(i % 2 ? "#d8b27d" : "#c9a06a"); pc.position.set(j * 0.52 - (3 - i) * 0.26, i * 0.35, 0); p.add(pc); }
  p.position.set(-3.3, 0, -1.4); g.add(p);
  // desk with laptop
  const desk = box(1.8, 0.06, 0.8, "#8b6b4a", 0.6); desk.position.set(-0.9, 0.78, -1.9); g.add(desk);
  for (const x of [-1.7, -0.1]) g.add(at(box(0.06, 0.78, 0.7, "#6f533a", 0.7), x, 0.39, -1.9));
  const lap = box(0.5, 0.02, 0.34, "#c9ccd2", 0.4); lap.position.set(-0.9, 0.82, -1.85); g.add(lap);
  const scr = box(0.5, 0.32, 0.015, "#2a2e36", 0.3); scr.position.set(-0.9, 0.99, -2.0); scr.rotation.x = -0.18; g.add(scr);
  g.add(at(lamp(), -1.6, 0.81, -2.05)); g.add(at(plant(), 4.0, 0, -0.5));
  return g;
};

export const buildStreet = () => {
  const g = new THREE.Group();
  const road = box(40, 0.1, 6, "#4b4f57", 0.95); road.position.set(0, -0.05, 3); g.add(road);
  const walk = box(40, 0.16, 3.2, "#b9b6ad", 0.95); walk.position.set(0, 0.0, -1.2); g.add(walk);
  const stripe = box(40, 0.02, 0.12, "#f2e9a0", 0.9); stripe.position.set(0, 0.01, 3.2); g.add(stripe);
  const cols = ["#c97b5c", "#d9c08c", "#8fb0c9", "#b7a1c9", "#a9c9a1"];
  for (let i = 0; i < 6; i++) {
    const b = box(3.2, 4 + (i % 3), 1.2, cols[i % 5], 0.9); b.position.set(-8 + i * 3.2, (4 + (i % 3)) / 2, -4); g.add(b);
    for (let r = 0; r < 2; r++) for (const wx of [-0.8, 0.8]) { const w = box(0.7, 0.9, 0.05, "#cfe9ff", 0.2); (w.material as THREE.MeshStandardMaterial).emissive = new THREE.Color("#8fc4ee"); (w.material as THREE.MeshStandardMaterial).emissiveIntensity = 0.35; w.position.set(-8 + i * 3.2 + wx, 1.7 + r * 1.5, -3.38); g.add(w); }
    const door = box(0.9, 1.6, 0.06, "#3d5a80", 0.7); door.position.set(-8 + i * 3.2, 0.8, -3.37); g.add(door);
  }
  for (const x of [-3.5, 4.5]) { const tr = box(0.2, 1.6, 0.2, "#6b4a2f"); tr.position.set(x, 0.8, -0.2); g.add(tr); const cr = new THREE.Mesh(new THREE.SphereGeometry(0.9, 12, 10), mat("#4e9a52")); cr.position.set(x, 2.1, -0.2); cr.castShadow = true; g.add(cr); }
  return g;
};
