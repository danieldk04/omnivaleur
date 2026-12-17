// Procedural low-poly 3D characters (own build, no downloads): sphere head with eyes, eyebrows and a mouth driven by the voice
// envelope, capsule torso, jointed arms and legs. Everything is posed per frame from tracks (see Poly.tsx).
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";

export type Look = { skin: string; hair: string; hairStyle: "short" | "long" | "bald" | "cap" | "bun"; shirt: string; pants: string; shoes?: string;
  blok?: boolean; glasses?: boolean; tie?: string; vest?: string; scale?: number; hat?: string; stubble?: boolean };

const mat = (c: string, r = 0.75, m = 0) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: m });
const mesh = (g: THREE.BufferGeometry, m: THREE.Material, cast = true) => { const o = new THREE.Mesh(g, m); o.castShadow = cast; o.receiveShadow = true; return o; };

export type Rig = {
  root: THREE.Group; body: THREE.Group; head: THREE.Group; mouth: THREE.Mesh; browL: THREE.Mesh; browR: THREE.Mesh; eyeL: THREE.Mesh; eyeR: THREE.Mesh;
  shL: THREE.Group; shR: THREE.Group; elL: THREE.Group; elR: THREE.Group; hipL: THREE.Group; hipR: THREE.Group; held: THREE.Group;
  skin?: THREE.MeshStandardMaterial; blos?: THREE.Object3D; zweet?: THREE.Object3D;
};

// Blokstijl (Daniel, 17-12, voorbeeld BUSTED-filmpje): grote hoekige kop, blokken lijf, gezicht dat kleurt.
const blokChar = (look: Look): Rig => {
  const root = new THREE.Group(), body = new THREE.Group(); root.add(body); root.scale.setScalar(look.scale ?? 1);
  const flat = (c: string, r = 0.75) => new THREE.MeshStandardMaterial({ color: c, roughness: r, flatShading: true });
  const skin = flat(look.skin, 0.6), shirt = flat(look.shirt), pants = flat(look.pants, 0.85), shoes = flat(look.shoes ?? "#f2f2f2", 0.5), hair = flat(look.hair);
  const blk = (w: number, h: number, d: number, m: THREE.Material, x = 0, y = 0, z = 0, r = 0.04) => { const o = mesh(new RoundedBoxGeometry(w, h, d, 1, Math.min(r, w / 2.2, h / 2.2, d / 2.2)), m); o.position.set(x, y, z); return o; };
  const leg = (x: number) => { const h = new THREE.Group(); h.position.set(x, 0.82, 0); h.add(blk(0.21, 0.74, 0.24, pants, 0, -0.37), blk(0.23, 0.13, 0.34, shoes, 0, -0.76, 0.05)); body.add(h); return h; };
  const hipL = leg(-0.13), hipR = leg(0.13);
  body.add(blk(0.56, 0.66, 0.36, shirt, 0, 1.15));
  if (look.tie) body.add(blk(0.08, 0.36, 0.03, mat(look.tie), 0, 1.2, 0.19));
  const arm = (side: number) => { const sh = new THREE.Group(); sh.position.set(side * 0.38, 1.42, 0); sh.add(blk(0.17, 0.32, 0.2, shirt, 0, -0.14)); const el = new THREE.Group(); el.position.y = -0.3; sh.add(el); el.add(blk(0.14, 0.28, 0.17, skin, 0, -0.13), blk(0.17, 0.15, 0.19, skin, 0, -0.32)); body.add(sh); return { sh, el }; };
  const L = arm(-1), R = arm(1);
  const held = new THREE.Group(); held.position.set(0, -0.36, 0.08); R.el.add(held);
  const head = new THREE.Group(); head.position.y = 1.9; body.add(head);
  head.add(blk(0.18, 0.12, 0.18, skin, 0, -0.38), blk(0.76, 0.68, 0.6, skin, 0, 0, 0, 0.09), blk(0.1, 0.16, 0.12, skin, -0.41, -0.02), blk(0.1, 0.16, 0.12, skin, 0.41, -0.02), blk(0.11, 0.12, 0.1, skin, 0, -0.05, 0.33, 0.03));
  const eyeM = mat("#15121a", 0.25);
  const eye = (x: number) => { const p = mesh(new THREE.SphereGeometry(0.05, 10, 8), eyeM, false); p.position.set(x * 0.17, 0.05, 0.3); head.add(p); return p; };
  const eyeL = eye(-1), eyeR = eye(1);
  const brow = (x: number) => { const b = blk(0.19, 0.045, 0.04, hair, x * 0.17, 0.135, 0.31, 0.012); head.add(b); return b; };
  const browL = brow(-1), browR = brow(1);
  const mouth = blk(0.19, 0.07, 0.04, mat("#2b0f12", 0.9), 0, -0.2, 0.295, 0.02); head.add(mouth);
  const blos = new THREE.Group(); for (const x of [-1, 1]) blos.add(blk(0.13, 0.08, 0.02, mat("#ff6b7a", 0.9), x * 0.25, -0.1, 0.3, 0.02)); blos.visible = false; head.add(blos);
  const zweet = new THREE.Group(); for (const [x, y] of [[-0.3, 0.2], [0.31, 0.12]]) { const d = mesh(new THREE.SphereGeometry(0.045, 8, 8), mat("#aee3ff", 0.1), false); d.scale.set(1, 1.5, 0.7); d.position.set(x, y, 0.33); zweet.add(d); } zweet.visible = false; head.add(zweet);
  if (look.glasses) { const gm = mat("#1b1b1f", 0.3); for (const x of [-1, 1]) { const r = mesh(new THREE.TorusGeometry(0.095, 0.014, 4, 4), gm, false); r.rotation.z = Math.PI / 4; r.position.set(x * 0.17, 0.05, 0.34); head.add(r); } head.add(blk(0.12, 0.015, 0.015, gm, 0, 0.07, 0.34, 0.004)); }
  if (look.hairStyle !== "bald") head.add(blk(0.82, 0.18, 0.68, hair, 0, 0.36, -0.02, 0.07));
  if (look.hairStyle === "short") head.add(blk(0.56, 0.13, 0.3, hair, 0.06, 0.45, 0.14, 0.05), blk(0.8, 0.45, 0.1, hair, 0, 0.12, -0.3));
  if (look.hairStyle === "long") head.add(blk(0.84, 0.86, 0.16, hair, 0, -0.08, -0.29), blk(0.12, 0.66, 0.46, hair, -0.42, 0.02, -0.06), blk(0.12, 0.66, 0.46, hair, 0.42, 0.02, -0.06));
  if (look.hairStyle === "bun") head.add(blk(0.3, 0.26, 0.3, hair, 0, 0.55, -0.08, 0.1), blk(0.8, 0.45, 0.12, hair, 0, 0.12, -0.29));
  return { root, body, head, mouth, browL, browR, eyeL, eyeR, shL: L.sh, shR: R.sh, elL: L.el, elR: R.el, hipL, hipR, held, skin, blos, zweet };
};

export const makeChar = (look: Look): Rig => {
  if (look.blok) return blokChar(look);
  const root = new THREE.Group(), body = new THREE.Group(); root.add(body);
  const skin = mat(look.skin, 0.6), shirt = mat(look.shirt, 0.8), pants = mat(look.pants, 0.85), shoes = mat(look.shoes ?? "#2a2a2e", 0.5), hair = mat(look.hair, 0.7);
  const s = look.scale ?? 1; root.scale.setScalar(s);
  // legs (pivot at hip)
  const leg = (x: number) => {
    const h = new THREE.Group(); h.position.set(x, 0.92, 0);
    const l = mesh(new THREE.CylinderGeometry(0.095, 0.085, 0.86, 10), pants); l.position.y = -0.43; h.add(l);
    const f = mesh(new THREE.BoxGeometry(0.17, 0.09, 0.3), shoes); f.position.set(0, -0.88, 0.05); h.add(f);
    body.add(h); return h;
  };
  const hipL = leg(-0.12), hipR = leg(0.12);
  // torso
  const torso = mesh(new THREE.CapsuleGeometry(0.21, 0.36, 6, 14), shirt); torso.scale.set(1.18, 1, 0.82); torso.position.y = 1.28; body.add(torso);
  const belt = mesh(new THREE.CylinderGeometry(0.235, 0.235, 0.09, 16), pants); belt.scale.set(1.18, 1, 0.82); belt.position.y = 1.0; body.add(belt);
  if (look.vest) { const v = mesh(new THREE.CapsuleGeometry(0.22, 0.3, 6, 14), mat(look.vest, 0.8)); v.scale.set(1.22, 1, 0.86); v.position.set(0, 1.28, 0.01); body.add(v); }
  if (look.tie) { const t = mesh(new THREE.BoxGeometry(0.07, 0.34, 0.03), mat(look.tie)); t.position.set(0, 1.3, 0.2); body.add(t); }
  // arms (shoulder pivot, elbow pivot)
  const arm = (side: number) => {
    const sh = new THREE.Group(); sh.position.set(side * 0.31, 1.52, 0);
    const up = mesh(new THREE.CylinderGeometry(0.065, 0.06, 0.32, 10), shirt); up.position.y = -0.16; sh.add(up);
    const el = new THREE.Group(); el.position.y = -0.32; sh.add(el);
    const lo = mesh(new THREE.CylinderGeometry(0.055, 0.05, 0.3, 10), skin); lo.position.y = -0.15; el.add(lo);
    const hand = mesh(new THREE.SphereGeometry(0.07, 10, 8), skin); hand.position.y = -0.32; el.add(hand);
    body.add(sh); return { sh, el };
  };
  const L = arm(-1), R = arm(1);
  const held = new THREE.Group(); held.position.set(0, -0.36, 0.04); R.el.add(held);
  // head
  const head = new THREE.Group(); head.position.y = 1.86; body.add(head);
  const neck = mesh(new THREE.CylinderGeometry(0.07, 0.08, 0.14, 10), skin); neck.position.y = -0.2; head.add(neck);
  const skull = mesh(new THREE.SphereGeometry(0.265, 24, 18), skin); skull.scale.set(1, 1.06, 1); head.add(skull);
  const ear = (x: number) => { const e = mesh(new THREE.SphereGeometry(0.05, 8, 6), skin); e.position.set(x * 0.262, -0.01, 0); head.add(e); }; ear(-1); ear(1);
  const nose = mesh(new THREE.SphereGeometry(0.04, 8, 6), skin); nose.position.set(0, -0.03, 0.262); head.add(nose);
  const eyeM = mat("#15121a", 0.25);
  const eye = (x: number) => {
    const w = mesh(new THREE.SphereGeometry(0.055, 12, 10), mat("#ffffff", 0.3), false); w.scale.set(1, 1.25, 0.5); w.position.set(x * 0.095, 0.05, 0.235); head.add(w);
    const p = mesh(new THREE.SphereGeometry(0.03, 10, 8), eyeM, false); p.position.set(x * 0.095, 0.045, 0.262); head.add(p); return p;
  };
  const eyeL = eye(-1), eyeR = eye(1);
  const brow = (x: number) => { const b = mesh(new THREE.BoxGeometry(0.1, 0.022, 0.02), hair, false); b.position.set(x * 0.095, 0.135, 0.255); head.add(b); return b; };
  const browL = brow(-1), browR = brow(1);
  const mouth = mesh(new THREE.BoxGeometry(0.12, 0.05, 0.03), mat("#2b0f12", 0.9), false); mouth.position.set(0, -0.125, 0.248); head.add(mouth);
  if (look.stubble) { const st = mesh(new THREE.SphereGeometry(0.268, 18, 12, Math.PI * 0.2, Math.PI * 1.6, Math.PI * 0.64, Math.PI * 0.22), mat("#b09280", 0.95), false); st.scale.set(1.002, 1.06, 1.002); head.add(st); }
  if (look.glasses) {
    const gm = mat("#1b1b1f", 0.3);
    for (const x of [-1, 1]) { const r = mesh(new THREE.TorusGeometry(0.075, 0.011, 6, 20), gm, false); r.position.set(x * 0.095, 0.05, 0.262); head.add(r); }
    const br = mesh(new THREE.BoxGeometry(0.05, 0.01, 0.01), gm, false); br.position.set(0, 0.06, 0.265); head.add(br);
  }
  // hair
  if (look.hairStyle === "short" || look.hairStyle === "cap") {
    const h = mesh(new THREE.SphereGeometry(0.29, 22, 14, 0, Math.PI * 2, 0, Math.PI * 0.5), hair); h.scale.set(1, 1.06, 1.02); h.position.set(0, 0.012, -0.03); h.rotation.x = -0.5; head.add(h);
  }
  if (look.hairStyle === "long") {
    const h = mesh(new THREE.SphereGeometry(0.295, 22, 14, 0, Math.PI * 2, 0, Math.PI * 0.52), hair); h.scale.set(1, 1.06, 1.04); h.position.set(0, 0.012, -0.035); h.rotation.x = -0.5; head.add(h);
    const b = mesh(new THREE.CapsuleGeometry(0.2, 0.3, 4, 12), hair); b.scale.set(1.1, 1, 0.55); b.position.set(0, -0.12, -0.14); head.add(b);
  }
  if (look.hairStyle === "bun") {
    const h = mesh(new THREE.SphereGeometry(0.29, 22, 14, 0, Math.PI * 2, 0, Math.PI * 0.5), hair); h.scale.set(1, 1.06, 1.02); h.position.set(0, 0.012, -0.03); h.rotation.x = -0.5; head.add(h);
    const b = mesh(new THREE.SphereGeometry(0.1, 12, 10), hair); b.position.set(0, 0.3, -0.1); head.add(b);
  }
  if (look.hat) {
    const hm = mat(look.hat, 0.7);
    const c = mesh(new THREE.SphereGeometry(0.285, 22, 14, 0, Math.PI * 2, 0, Math.PI * 0.47), hm); c.scale.set(1, 1.0, 1.04); c.position.set(0, 0.03, -0.03); c.rotation.x = -0.35; head.add(c);
    const bill = mesh(new THREE.BoxGeometry(0.3, 0.02, 0.2), hm); bill.position.set(0, 0.13, 0.28); bill.rotation.x = 0.2; head.add(bill);
  }
  return { root, body, head, mouth, browL, browR, eyeL, eyeR, shL: L.sh, shR: R.sh, elL: L.el, elR: R.el, hipL, hipR, held };
};

// Arm poses: [left shoulder x, left shoulder z, left elbow x, right shoulder x, right shoulder z, right elbow x] (radians).
export const POSES: Record<string, number[]> = {
  idle: [0.05, -0.08, -0.15, 0.05, 0.08, -0.15],
  hands_hips: [0.1, -0.55, -1.5, 0.1, 0.55, -1.5],
  shrug: [-0.1, -0.7, -1.2, -0.1, 0.7, -1.2],
  point: [0.05, -0.08, -0.15, -1.5, 0.15, -0.1],
  phone: [0.05, -0.08, -0.15, -0.9, 0.25, -1.6],
  both_up: [-2.7, -0.4, -0.2, -2.7, 0.4, -0.2],
  hold_out: [-1.2, -0.1, -0.3, -1.2, 0.1, -0.3],
  think: [0.05, -0.08, -0.15, -1.0, 0.3, -2.1],
  arms_cross: [-0.5, 0.45, -1.9, -0.5, -0.45, -1.9],
  fists: [-0.4, -0.2, -1.9, -0.4, 0.2, -1.9],
  hold_low: [0.05, -0.08, -0.15, -0.55, 0.12, -1.0],
  wave: [0.05, -0.08, -0.15, -2.6, 0.5, -0.4],
};
export const EXPR: Record<string, { brow: number; browY: number; eye: number }> = {
  neutral: { brow: 0, browY: 0, eye: 1 }, happy: { brow: 0.1, browY: 0.01, eye: 0.9 }, shock: { brow: 0.2, browY: 0.03, eye: 1.4 },
  angry: { brow: -0.45, browY: -0.01, eye: 0.9 }, sad: { brow: 0.35, browY: 0, eye: 0.85 }, smug: { brow: -0.15, browY: 0.0, eye: 0.7 },
  worry: { brow: 0.4, browY: 0.02, eye: 1.1 }, ziek: { brow: 0.45, browY: 0.02, eye: 0.7 }, woest: { brow: -0.55, browY: -0.02, eye: 1.1 }, huil: { brow: 0.5, browY: 0.02, eye: 0.25 }, deadpan: { brow: 0, browY: -0.01, eye: 0.6 },
};
