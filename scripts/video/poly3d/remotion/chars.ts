// Procedural low-poly 3D characters (own build, no downloads): sphere head with eyes, eyebrows and a mouth driven by the voice
// envelope, capsule torso, jointed arms and legs. Everything is posed per frame from tracks (see Poly.tsx).
import * as THREE from "three";

export type Look = { skin: string; hair: string; hairStyle: "short" | "long" | "bald" | "cap" | "bun"; shirt: string; pants: string; shoes?: string;
  glasses?: boolean; tie?: string; vest?: string; scale?: number; hat?: string; stubble?: boolean };

const mat = (c: string, r = 0.75, m = 0) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: m });
const mesh = (g: THREE.BufferGeometry, m: THREE.Material, cast = true) => { const o = new THREE.Mesh(g, m); o.castShadow = cast; o.receiveShadow = true; return o; };

export type Rig = {
  root: THREE.Group; body: THREE.Group; head: THREE.Group; mouth: THREE.Mesh; browL: THREE.Mesh; browR: THREE.Mesh; eyeL: THREE.Mesh; eyeR: THREE.Mesh;
  shL: THREE.Group; shR: THREE.Group; elL: THREE.Group; elR: THREE.Group; hipL: THREE.Group; hipR: THREE.Group; held: THREE.Group;
};

export const makeChar = (look: Look): Rig => {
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
  worry: { brow: 0.4, browY: 0.02, eye: 1.1 }, deadpan: { brow: 0, browY: -0.01, eye: 0.6 },
};
