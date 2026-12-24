// kit.ts: bouwdozen voor de verhaalvideo's (24-12-2026): vormen, tekstvlakken en een figuur met echte armen en benen (IK), zodat hij dingen vastpakt.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export type P3 = [number, number, number];
export const cl = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
export const eo = (u: number) => 1 - Math.pow(1 - cl(u), 3);
export const eio = (u: number) => { u = cl(u); return u * u * (3 - 2 * u); };
export const back = (u: number) => { u = cl(u) - 1; return 1 + 2.7 * u * u * u + 1.7 * u * u; };
export const seg = (t: number, a: number, b: number) => cl((t - a) / (b - a));
const M = new Map<string, THREE.Material>();
export const mat = (c: string, rough = 0.78, extra: any = {}) => { const k = c + rough + JSON.stringify(extra); if (!M.has(k)) M.set(k, new THREE.MeshStandardMaterial({ color: c, roughness: rough, ...extra })); return M.get(k)!; };
const sh = <T extends THREE.Object3D>(m: T) => { m.castShadow = true; m.receiveShadow = true; return m; };
const at = <T extends THREE.Object3D>(m: T, p?: P3, r?: P3) => { if (p) m.position.set(...p); if (r) m.rotation.set(...r); return m; };
export const box = (w: number, h: number, d: number, c: string, p?: P3, r?: P3, rad = 0.03) => at(sh(new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 4, Math.min(rad, w / 2.1, h / 2.1, d / 2.1)), mat(c))), p, r);
export const cyl = (a: number, b: number, h: number, c: string, p?: P3, r?: P3, n = 28) => at(sh(new THREE.Mesh(new THREE.CylinderGeometry(a, b, h, n), mat(c))), p, r);
export const sph = (r: number, c: string, p?: P3, s?: P3) => { const m = at(sh(new THREE.Mesh(new THREE.SphereGeometry(r, 32, 24), mat(c))), p); if (s) m.scale.set(...s); return m; };
export const cone = (r: number, h: number, c: string, p?: P3, n = 24) => at(sh(new THREE.Mesh(new THREE.ConeGeometry(r, h, n), mat(c))), p);
export const grp = (...o: THREE.Object3D[]) => { const g = new THREE.Group(); o.forEach((x) => g.add(x)); return g; };
export const vlak = (w: number, h: number, draw: (c: CanvasRenderingContext2D, W: number, H: number) => void, p?: P3, r?: P3, lit = true) => {
  const cv = document.createElement("canvas"); cv.width = 1024; cv.height = Math.round((1024 * h) / w); draw(cv.getContext("2d")!, cv.width, cv.height);
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), lit ? new THREE.MeshStandardMaterial({ map: tx, roughness: 0.8, transparent: true }) : new THREE.MeshBasicMaterial({ map: tx, transparent: true, toneMapped: false }));
  m.receiveShadow = lit; return at(m, p, r);
};
const UP = V(0, 1, 0);
class Limb { // twee botten met gewricht
  a: THREE.Mesh; b: THREE.Mesh; j: THREE.Mesh;
  constructor(g: THREE.Object3D, public r1: number, public r2: number, c1: string, c2: string) { this.a = cyl(1, 1, 1, c1); this.b = cyl(1, 1, 1, c2); this.j = sph(r1 * 1.0, c2 === c1 ? c1 : c1); g.add(this.a, this.b, this.j); }
  static bone(m: THREE.Mesh, p: THREE.Vector3, q: THREE.Vector3, r: number) { const d = q.clone().sub(p), l = Math.max(1e-4, d.length()); m.position.copy(p).addScaledVector(d, 0.5); m.quaternion.setFromUnitVectors(UP, d.divideScalar(l)); m.scale.set(r, l, r); }
  set(p: THREE.Vector3, t: THREE.Vector3, l1: number, l2: number, pole: THREE.Vector3) {
    const d = t.clone().sub(p); let L = d.length(); const mx = (l1 + l2) * 0.999; if (L > mx) { d.multiplyScalar(mx / L); L = mx; } const e = p.clone().add(d); d.normalize();
    const x = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)); const n = pole.clone().addScaledVector(d, -pole.dot(d)).normalize();
    const k = p.clone().addScaledVector(d, x).addScaledVector(n, h); Limb.bone(this.a, p, k, this.r1); Limb.bone(this.b, k, e, this.r2); this.j.position.copy(k); return e;
  }
}
export type Pose = { pos?: P3; ry?: number; lean?: number; roll?: number; hip?: number; head?: P3; hl?: P3; hr?: P3; fl?: P3; fr?: P3; world?: boolean; brow?: number; browY?: number; look?: [number, number]; open?: number; smile?: number; lid?: number; squash?: number };
export type PO = { skin: string; shirt: string; pants: string; hair: string; shoe?: string; vest?: boolean; jurk?: string; pet?: boolean; bril?: boolean; haar?: "knot" | "lang" | "staart"; kind: "jij" | "koper" | "rechter" | "vrouw"; s?: number };
export class Mens {
  g = new THREE.Group(); up = new THREE.Group(); hd = new THREE.Group(); L: Limb[]; hands: THREE.Object3D[]; feet: THREE.Object3D[]; ey: THREE.Object3D[] = []; pu: THREE.Object3D[] = []; lids: THREE.Object3D[] = []; br: THREE.Object3D[] = []; mo: THREE.Mesh; tong: THREE.Mesh; sm: THREE.Mesh; smG = ""; bel = 0;
  constructor(public o: PO) {
    const { g, up, hd } = this; g.add(up); up.add(hd); const dik = o.kind === "koper" ? 1.28 : 1; this.bel = dik;
    const prof = [[0, 0], [0.2, 0.0], [0.25, 0.06], [0.265, 0.2], [0.25, 0.38], [0.2, 0.52], [0.1, 0.6], [0, 0.61]].map(([r, y]) => new THREE.Vector2(r * (y < 0.4 ? dik : 1), y));
    const torso = sh(new THREE.Mesh(new THREE.LatheGeometry(new THREE.SplineCurve(prof).getPoints(40).map((p) => new THREE.Vector2(Math.max(0, p.x), p.y)), 40), mat(o.shirt))); torso.scale.z = 0.82; up.add(torso);
    if (o.jurk) up.add(cyl(0.3, 0.5, 0.62, o.jurk, [0, -0.12, 0]), box(0.05, 0.5, 0.03, "#d8d2c6", [0, 0.28, 0.285]));
    if (o.kind === "rechter") { up.add(cyl(0.34, 0.5, 0.75, o.shirt, [0, 0.1, 0])); up.add(box(0.2, 0.26, 0.05, "#ffffff", [0, 0.48, 0.21], [-0.2, 0, 0])); }
    g.add(sph(0.235 * dik, o.pants, [0, 0, 0], [1, 0.75, 0.85])); (this as any).bil = g.children[g.children.length - 1];
    hd.position.set(0, 0.62, 0); hd.add(cyl(0.085, 0.1, 0.14, o.skin, [0, 0.02, 0]));
    const kop = sph(0.3, o.skin, [0, 0.34, 0], [0.98, 1.06, 0.94]); hd.add(kop); hd.add(sph(0.065, o.skin, [-0.3, 0.32, 0], [0.6, 1, 0.9]), sph(0.065, o.skin, [0.3, 0.32, 0], [0.6, 1, 0.9]));
    const neus = new THREE.Color(o.skin).multiplyScalar(0.88).getStyle(); hd.add(sph(o.kind === "koper" ? 0.085 : 0.055, neus, [0, 0.3, 0.3], [1, 0.95, 0.9]));
    for (const s of [-1, 1]) {
      const e = grp(sph(0.088, "#ffffff", undefined, [0.9, 1.08, 0.55])); e.position.set(s * 0.115, 0.4, 0.232); hd.add(e); this.ey.push(e);
      const p = sph(0.04, "#17131a", [0, 0, 0.04], [1, 1, 0.5]); e.add(p); this.pu.push(p);
      const l = sh(new THREE.Mesh(new THREE.SphereGeometry(0.099, 28, 18, 0, Math.PI * 2, 0, 2.0), mat(neus))); const lg = grp(l); lg.scale.set(0.97, 1.14, 0.68); e.add(lg); this.lids.push(l);
      const b = box(0.15, 0.034, 0.04, o.kind === "rechter" ? "#e6e6e6" : o.hair, [s * 0.115, 0.54, 0.27], undefined, 0.016); hd.add(b); this.br.push(b);
    }
    this.mo = sph(0.075, "#4a1420", [0, 0.165, 0.262], [1, 1, 0.3]); this.tong = sph(0.045, "#e0606c", [0, 0.13, 0.275], [1, 0.6, 0.3]); this.sm = new THREE.Mesh(new THREE.TubeGeometry(new THREE.LineCurve3(V(), V(0.1)), 8, 0.013, 8), mat("#4a1420")); hd.add(this.mo, this.tong, this.sm);
    if (o.kind === "jij") { const k = sh(new THREE.Mesh(new THREE.SphereGeometry(0.318, 32, 20, 0, 6.29, 0, 1.25), mat(o.hair))); k.position.set(0, 0.37, -0.03); k.rotation.x = -0.46; hd.add(k); [[-0.12, 0.66, 0.1, 0.4], [0.02, 0.7, 0.1, 0.1], [0.15, 0.66, 0.08, -0.35]].forEach(([x, y, z, r]) => { const c = cone(0.075, 0.2, o.hair, [x, y, z]); c.rotation.set(0.5, 0, r); hd.add(c); }); }
    if (o.kind === "vrouw") { const k = sh(new THREE.Mesh(new THREE.SphereGeometry(0.325, 32, 20, 0, 6.29, 0, 1.3), mat(o.hair))); k.position.set(0, 0.37, -0.03); k.rotation.x = -0.42; hd.add(k, sph(0.3, o.hair, [0, 0.36, -0.09], [1.06, 1.08, 0.9]));
      if (o.haar === "knot") hd.add(sph(0.15, o.hair, [0, 0.76, -0.1]), cyl(0.012, 0.012, 0.42, "#e8b04a", [0, 0.77, -0.08], [0, 0, 1.2])); if (o.haar === "lang") for (const x of [-1, 1]) hd.add(sph(0.13, o.hair, [x * 0.27, 0.12, -0.06], [0.75, 2.0, 0.9])); if (o.haar === "staart") for (const x of [-1, 1]) hd.add(sph(0.1, o.hair, [x * 0.4, 0.4, -0.06], [1, 1.5, 0.9]), sph(0.045, "#e2483a", [x * 0.32, 0.5, -0.05])); }
    if (o.bril) for (const x of [-1, 1]) { const t = new THREE.Mesh(new THREE.TorusGeometry(0.105, 0.013, 10, 28), mat("#2b2a33")); t.position.set(x * 0.118, 0.4, 0.305); hd.add(t); if (x > 0) hd.add(cyl(0.011, 0.011, 0.05, "#2b2a33", [0, 0.41, 0.315], [0, 0, Math.PI / 2])); }
    if (o.kind === "koper") { // pet, snor, bodywarmer
      const vp = prof.filter((q) => q.y > 0.05 && q.y < 0.5); const pet = sh(new THREE.Mesh(new THREE.SphereGeometry(0.322, 32, 16, 0, 6.29, 0, 1.3), mat("#d9402f"))); pet.position.set(0, 0.46, -0.015); if (o.pet !== false) hd.add(pet, box(0.4, 0.035, 0.26, "#b83022", [0, 0.585, 0.35], [0.1, 0, 0], 0.017));
      for (const s of [-1, 1]) { const c = sph(0.085, o.hair, [s * 0.075, 0.222, 0.29], [1.25, 0.5, 0.5]); c.rotation.z = -s * 0.35; hd.add(c); }
      const vest = sh(new THREE.Mesh(new THREE.LatheGeometry(new THREE.SplineCurve(vp.map((q) => new THREE.Vector2(q.x + 0.016, q.y))).getPoints(24), 40, 0.42, Math.PI * 2 - 0.84), mat("#5b6b3a", 0.8, { side: THREE.DoubleSide }))); vest.scale.z = 0.84; if (o.vest !== false) up.add(vest);
    }
    if (o.kind === "rechter") { for (let i = 0; i < 5; i++) for (const s of [-1, 1]) hd.add(cyl(0.07, 0.07, 0.17, "#f1efe8", [s * 0.31, 0.5 - i * 0.12, -0.04], [Math.PI / 2, 0, 0], 16)); for (let i = 0; i < 4; i++) hd.add(cyl(0.075, 0.075, 0.5, "#f1efe8", [0, 0.63 - Math.abs(i - 1) * 0.03, 0.14 - i * 0.13], [0, 0, Math.PI / 2], 16)); }
    const mouw = o.kind === "jij" ? o.skin : o.shirt; this.L = [new Limb(g, 0.062, 0.05, o.shirt, mouw), new Limb(g, 0.062, 0.05, o.shirt, mouw), new Limb(g, 0.095 * Math.sqrt(dik), 0.078, o.pants, o.pants), new Limb(g, 0.095 * Math.sqrt(dik), 0.078, o.pants, o.pants)];
    this.hands = [-1, 1].map((s) => { const h = grp(sph(0.075, o.skin, undefined, [0.9, 1.05, 0.75]), sph(0.032, o.skin, [-s * 0.06, 0.03, 0.03], [1, 1.5, 1])); g.add(h); return h; });
    this.feet = [-1, 1].map(() => { const f = grp(box(0.15, 0.11, 0.29, o.shoe || "#f4f1ea", [0, 0.055, 0.05], undefined, 0.05), box(0.155, 0.03, 0.3, "#d8d2c6", [0, 0.015, 0.05], undefined, 0.012)); g.add(f); return f; }); g.scale.setScalar(o.s || 1);
  }
  set(q: Pose) {
    const { g, up, hd } = this, sq = q.squash || 0; g.position.set(...(q.pos || [0, 0, 0])); g.rotation.set(0, q.ry || 0, 0); const hip = q.hip ?? 0.8; up.position.set(0, hip, 0); up.rotation.set(q.lean || 0, 0, q.roll || 0); up.scale.set(1 + sq * 0.5, 1 - sq, 1 + sq * 0.5); (this as any).bil.position.set(0, hip, 0);
    hd.rotation.set(q.head?.[0] || 0, q.head?.[1] || 0, q.head?.[2] || 0, "YXZ"); g.updateMatrixWorld(true);
    const loc = (p: P3) => (q.world ? g.worldToLocal(V(...p)) : V(...p)); const sho = (s: number) => g.worldToLocal(up.localToWorld(V(s * 0.225, 0.47, 0)));
    const def: P3[] = [[-0.36, hip - 0.02, 0.08], [0.36, hip - 0.02, 0.08]], feet: P3[] = [q.fl || [-0.13, 0, 0], q.fr || [0.13, 0, 0]];
    [-1, 1].forEach((s, i) => {
      const t = i ? q.hr : q.hl, e = this.L[i].set(sho(s), t ? loc(t) : V(...def[i]), 0.31, 0.3, V(s * 0.8, -0.7, -0.6)); this.hands[i].position.copy(e);
      const f = V(...feet[i]); this.L[2 + i].set(V(s * 0.12, hip, 0), f.clone().add(V(0, 0.1, 0)), 0.4, 0.38, V(s * 0.12, 0, 1)); this.feet[i].position.copy(f);
    });
    this.pu.forEach((p) => p.position.set((q.look?.[0] || 0) * 0.035, (q.look?.[1] || 0) * 0.04, 0.034)); const lid = q.lid ?? 0.12; this.lids.forEach((l) => { l.rotation.x = lerp(-1.62, 0.32, lid); });
    this.br.forEach((b, i) => { const s = i ? 1 : -1; b.rotation.z = -s * (q.brow || 0); b.position.y = 0.532 + Math.min(1.1, q.browY || 0) * 0.03; });
    const op = q.open || 0; this.mo.visible = this.tong.visible = op > 0.06; this.mo.scale.set(0.75 + op * 0.35, 0.15 + op * 1.0, 0.35); this.tong.scale.set(1, op * 0.6, 0.35); this.tong.position.y = 0.165 - op * 0.045; this.sm.visible = op <= 0.06;
    const k = (q.smile || 0).toFixed(2); if (k !== this.smG) { this.smG = k; const c = +k * 0.055, w = 0.085; const pts = [-1, -0.5, 0, 0.5, 1].map((x) => V(x * w, 0.165 + (x * x - 0.5) * c * 1.3, 0.277 - x * x * 0.012)); this.sm.geometry.dispose(); this.sm.geometry = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 16, 0.013, 8); }
  }
}
export const loop = (t: number, v = 1, stap = 0.3): Pose => { const f = t * v * 6.28, s = Math.sin(f), c = Math.cos(f); return { hip: 0.77 + Math.abs(c) * 0.035, fl: [-0.12, Math.max(0, -c) * 0.16, s * stap], fr: [0.12, Math.max(0, c) * 0.16, -s * stap], hl: [-0.36, 0.86, -s * 0.3 + 0.05], hr: [0.36, 0.86, s * 0.3 + 0.05] }; };
