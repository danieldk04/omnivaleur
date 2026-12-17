// Poly: low-poly 3D dialogue shorts. A spec (from build.py) holds characters, props, tracks, shots, voice envelopes and words.
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { makeChar, Rig, Look, POSES, EXPR } from "./chars";
import { buildRoom, buildStreet, jacket, parcel, phone, button, bell, note, van, JACKET_COLORS } from "./sets";
import { Captions } from "../reseller/captions";
import { buildShop, buildPost, buildWarehouse, buildCall, buildMoon, buildPark, buildChurch } from "./sets2";

type Tr = { t0: number; t1: number; k: string; [k: string]: any };
type CharSpec = { id: string; voice?: string; look: Look; x: number; z: number; ry: number; set: string; tracks: Tr[] };
type PropSpec = { id: string; kind: string; color?: string; pos: number[]; scale?: number; set: string; tracks: Tr[] };
type Cam = { pos: number[]; look: number[]; fov: number };
type Shot = { a: number; b: number; set: string; from: Cam; to?: Cam; shake?: number[][] };
export type PolySpec = { total: number; fps: number; chars: CharSpec[]; props: PropSpec[]; shots: Shot[]; lines: { who: string; s: number; e: number; env: number[] }[];
  hook?: { text: string; s: number; e: number }; phones?: { screen: string; s: number; e: number }[]; blok?: boolean; lang?: string; texts?: { text: string; s: number; e: number; y?: number; bg?: string; fg?: string; size?: number }[]; end?: { text: string; sub?: string; s: number }; bg: Record<string, string>; sets: Record<string, number> };

const ease = (x: number) => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
const lerp = (a: number, b: number, x: number) => a + (b - a) * x;
let PLACE: Record<string, number> = { room: 0, street: 60 };

const makeProp = (p: PropSpec) => {
  const k = p.kind; let o: THREE.Object3D;
  if (k === "jacket") o = jacket(p.color ?? "#2e7d5b"); else if (k === "parcel") o = parcel(p.color); else if (k === "phone") o = phone(); else if (k === "button") o = button();
  else if (k === "bell") o = bell(); else if (k === "note") o = note(); else if (k === "van") o = van();
  else if (k === "sock") { const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: p.color ?? "#e2453c", roughness: 0.9 }); const l = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.3, 10), m); l.position.y = 0.2; const f = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.09, 0.22), m); f.position.set(0, 0.04, 0.08); const c = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.075, 0.06, 10), new THREE.MeshStandardMaterial({ color: "#fff" })); c.position.y = 0.36; g.add(l, f, c); o = g; }
  else if (k === "umbrella") { const g = new THREE.Group(); const c = new THREE.Mesh(new THREE.ConeGeometry(0.45, 0.22, 16), new THREE.MeshStandardMaterial({ color: p.color ?? "#2c5f9e", roughness: 0.7 })); c.position.y = 0.55; const s = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.7, 6), new THREE.MeshStandardMaterial({ color: "#222" })); s.position.y = 0.2; g.add(c, s); o = g; }
  else if (k === "envelope") { const g = new THREE.Group(); const e = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.22, 0.02), new THREE.MeshStandardMaterial({ color: "#f6f1e4" })); const f = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.02, 0.025), new THREE.MeshStandardMaterial({ color: "#e2453c" })); f.position.y = 0.04; g.add(e, f); o = g; }
  else if (k === "banana") { const m = new THREE.Mesh(new THREE.CapsuleGeometry(0.035, 0.2, 4, 8), new THREE.MeshStandardMaterial({ color: "#ffd23f", roughness: 0.6 })); m.rotation.z = 1.2; const g = new THREE.Group(); g.add(m); o = g; }
  else if (k === "ring") { o = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.015, 8, 18), new THREE.MeshStandardMaterial({ color: "#ffd23f", metalness: 0.8, roughness: 0.25 })); }
  else if (k === "ball") { o = new THREE.Mesh(new THREE.SphereGeometry(0.12, 12, 10), new THREE.MeshStandardMaterial({ color: p.color ?? "#e2453c", roughness: 0.5 })); }
  else if (k === "lamp") { const g = new THREE.Group(); const zw = new THREE.MeshStandardMaterial({ color: "#3a3a44", roughness: 0.5 }); const voet = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.25, 0.07, 16), zw); voet.position.y = 0.035; const stang = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.2, 8), zw); stang.position.y = 0.65; const kap = new THREE.Mesh(new THREE.ConeGeometry(0.34, 0.36, 18, 1, true), new THREE.MeshStandardMaterial({ color: "#ffd23f", emissive: new THREE.Color("#ffb52e"), emissiveIntensity: 0.6, side: THREE.DoubleSide })); kap.position.y = 1.35; g.add(voet, stang, kap); o = g; }
  else if (k === "lampuit") { const g = new THREE.Group(); const zw = new THREE.MeshStandardMaterial({ color: "#3a3a44", roughness: 0.5 }); const voet = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.25, 0.07, 16), zw); voet.position.y = 0.035; const stang = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.2, 8), zw); stang.position.y = 0.65; const kap = new THREE.Mesh(new THREE.ConeGeometry(0.34, 0.36, 18, 1, true), new THREE.MeshStandardMaterial({ color: "#6d6a62", side: THREE.DoubleSide })); kap.position.y = 1.35; g.add(voet, stang, kap); o = g; }
  else if (k === "trui") { const g = new THREE.Group(); const m = (c: string) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.95 }); const add = (geo: THREE.BufferGeometry, c: string, x: number, y: number, z: number, rz = 0) => { const q = new THREE.Mesh(geo, m(c)); q.position.set(x, y, z); q.rotation.z = rz; g.add(q); }; add(new THREE.BoxGeometry(0.62, 0.72, 0.08), "#c0392b", 0, 0, 0); add(new THREE.BoxGeometry(0.2, 0.66, 0.08), "#c0392b", -0.43, -0.02, 0, -0.45); add(new THREE.BoxGeometry(0.2, 0.66, 0.08), "#c0392b", 0.43, -0.02, 0, 0.45); add(new THREE.BoxGeometry(0.64, 0.08, 0.1), "#f4f1e8", 0, -0.34, 0); add(new THREE.SphereGeometry(0.17, 18, 14), "#7a4a22", 0, -0.04, 0.03); add(new THREE.BoxGeometry(0.26, 0.04, 0.04), "#e0b070", -0.17, 0.18, 0.08, -0.5); add(new THREE.BoxGeometry(0.26, 0.04, 0.04), "#e0b070", 0.17, 0.18, 0.08, 0.5); for (const [x, y] of [[-0.085, 0.01], [0.085, 0.01], [0, 0.1]]) { add(new THREE.SphereGeometry(0.048, 12, 10), "#ffffff", x, y, 0.19); add(new THREE.SphereGeometry(0.022, 8, 8), "#111111", x, y, 0.235); } add(new THREE.SphereGeometry(0.05, 10, 8), "#d0342c", 0, -0.12, 0.2); o = g; }
  else if (k === "doos") { const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: p.color ?? "#c9a06a", roughness: 0.9, flatShading: true }); const b = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.45, 0.5), m); b.position.y = 0.225; const t = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.46, 0.51), new THREE.MeshStandardMaterial({ color: "#e8d9b5" })); t.position.y = 0.225; g.add(b, t); o = g; }
  else if (k === "berg") { const g = new THREE.Group(); const kl = ["#e2453c", "#2c5f9e", "#d9a21b", "#2e7d5b", "#e07a9a", "#5b3a8c", "#f4f1e8"]; for (let i = 0; i < 70; i++) { const a = i * 2.4, lv = Math.floor(i / 16), rr = (0.75 - lv * 0.15) * ((i % 16) / 16 * 0.7 + 0.3); const q = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.11, 0.24), new THREE.MeshStandardMaterial({ color: kl[(i * 3) % 7], roughness: 0.95, flatShading: true })); q.position.set(Math.cos(a) * rr, 0.07 + lv * 0.13, Math.sin(a) * rr * 0.6); q.rotation.set((i % 5) * 0.08 - 0.16, a, (i % 3) * 0.1 - 0.1); g.add(q); } o = g; }
  else if (k === "klok") { const g = new THREE.Group(); const f = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.36, 0.07, 24), new THREE.MeshStandardMaterial({ color: "#f8f6f0" })); f.rotation.x = Math.PI / 2; const r = new THREE.Mesh(new THREE.TorusGeometry(0.36, 0.04, 8, 28), new THREE.MeshStandardMaterial({ color: "#e2453c" })); const zw = new THREE.MeshStandardMaterial({ color: "#15121a" }); const h = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.24, 0.02), zw); h.position.set(0, 0.11, 0.05); const u = new THREE.Mesh(new THREE.BoxGeometry(0.19, 0.045, 0.02), zw); u.position.set(-0.08, 0, 0.05); g.add(f, r, h, u); o = g; }
  else if (k === "bank") { const g = new THREE.Group(); const mm = new THREE.MeshStandardMaterial({ color: p.color ?? "#b5523b", roughness: 0.95 }); const b = (w: number, h: number, d: number, x: number, y: number, z: number) => { const x_ = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mm); x_.position.set(x, y, z); x_.receiveShadow = true; g.add(x_); }; b(1.9, 0.42, 0.8, 0, 0.3, 0); b(1.9, 0.75, 0.22, 0, 0.75, -0.34); b(0.24, 0.62, 0.85, -0.98, 0.43, 0); b(0.24, 0.62, 0.85, 0.98, 0.43, 0); o = g; }
  else if (k === "fiets") { const g = new THREE.Group(); const zw = new THREE.MeshStandardMaterial({ color: "#1d1d22", roughness: 0.7 }); const fr = new THREE.MeshStandardMaterial({ color: "#2c5f9e", roughness: 0.5 }); for (const x of [-0.5, 0.5]) { const w = new THREE.Mesh(new THREE.TorusGeometry(0.34, 0.04, 8, 24), zw); w.position.set(x, 0.38, 0); g.add(w); } const buis = (x: number, y: number, l: number, r: number) => { const t = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, l, 8), fr); t.position.set(x, y, 0); t.rotation.z = r; g.add(t); }; buis(0, 0.62, 0.8, Math.PI / 2); buis(-0.3, 0.5, 0.5, -0.9); buis(0.3, 0.5, 0.5, 0.9); buis(0.45, 0.75, 0.5, 0.25); buis(-0.3, 0.75, 0.3, -0.2); const stuur = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.04, 0.05), zw); stuur.position.set(0.38, 1.0, 0); g.add(stuur); const zadel = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.06, 0.1), zw); zadel.position.set(-0.33, 0.92, 0); g.add(zadel); o = g; }
  else if (k === "bad") { const g = new THREE.Group(); const wit = new THREE.MeshStandardMaterial({ color: "#f4f6f8", roughness: 0.3 }); const b = (w: number, h: number, d: number, x: number, y: number, z: number, m: THREE.Material = wit) => { const x_ = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); x_.position.set(x, y, z); g.add(x_); }; b(1.4, 0.12, 0.8, 0, 0.1, 0); b(1.4, 0.45, 0.08, 0, 0.35, 0.4); b(1.4, 0.45, 0.08, 0, 0.35, -0.4); b(0.08, 0.45, 0.8, -0.7, 0.35, 0); b(0.08, 0.45, 0.8, 0.7, 0.35, 0); b(1.32, 0.05, 0.72, 0, 0.44, 0, new THREE.MeshStandardMaterial({ color: "#7cc7f0", roughness: 0.1 })); o = g; }
  else if (k === "kalkoen") { const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: "#e3b49a", roughness: 0.55 }); const l = new THREE.Mesh(new THREE.SphereGeometry(0.22, 16, 12), m); l.scale.set(1.25, 0.9, 1); l.position.y = 0.2; g.add(l); for (const z of [-0.12, 0.12]) { const poot = new THREE.Mesh(new THREE.CapsuleGeometry(0.06, 0.16, 4, 8), m); poot.position.set(0.27, 0.27, z); poot.rotation.z = -0.9; g.add(poot); const bot = new THREE.Mesh(new THREE.SphereGeometry(0.035, 8, 6), new THREE.MeshStandardMaterial({ color: "#fff" })); bot.position.set(0.38, 0.36, z); g.add(bot); } o = g; }
  else if (k === "eend") { const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: "#ffd23f", roughness: 0.4 }); const l = new THREE.Mesh(new THREE.SphereGeometry(0.11, 12, 10), m); l.scale.set(1.2, 0.85, 1); g.add(l); const h = new THREE.Mesh(new THREE.SphereGeometry(0.07, 12, 10), m); h.position.set(0.09, 0.13, 0); g.add(h); const s = new THREE.Mesh(new THREE.ConeGeometry(0.03, 0.07, 8), new THREE.MeshStandardMaterial({ color: "#ff7a1a" })); s.position.set(0.17, 0.12, 0); s.rotation.z = -Math.PI / 2; g.add(s); for (const z of [-0.045, 0.045]) { const oog = new THREE.Mesh(new THREE.SphereGeometry(0.018, 8, 8), new THREE.MeshStandardMaterial({ color: "#111" })); oog.position.set(0.145, 0.16, z); g.add(oog); } const plank = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.05, 0.22), new THREE.MeshStandardMaterial({ color: "#6f4a2c" })); plank.position.y = -0.11; g.add(plank); g.rotation.y = -1.0; o = new THREE.Group(); o.add(g); }
  else o = new THREE.Group();
  o.traverse((c) => { (c as any).castShadow = true; }); o.scale.setScalar(p.scale ?? 1); return o;
};

class Poly {
  root = new THREE.Group(); rigs: Record<string, Rig> = {}; props: Record<string, THREE.Object3D> = {}; setG: Record<string, THREE.Group> = {};
  constructor(public s: PolySpec) {
    PLACE = { ...s.sets };
    const B: Record<string, () => THREE.Group> = { room: () => buildRoom("warm"), street: buildStreet, shop: buildShop, post: buildPost, warehouse: buildWarehouse, call: buildCall, moon: buildMoon, park: buildPark, church: buildChurch };
    for (const name of Object.keys(s.sets)) { const g = B[name](); g.position.x = PLACE[name]; this.setG[name] = g; this.root.add(g); }
    for (const [name, g] of Object.entries(this.setG)) {
      const out = name === "street" || name === "park" || name === "moon"; const key = new THREE.DirectionalLight(name === "moon" ? "#ffffff" : "#fff1d6", out ? 2.4 : 1.9); key.position.set(PLACE[name] + 4, 7, 6); key.castShadow = true; key.target.position.set(PLACE[name], 0, 0);
      key.shadow.mapSize.set(2048, 2048); const sc = key.shadow.camera as THREE.OrthographicCamera; sc.left = -7; sc.right = 7; sc.top = 7; sc.bottom = -4; sc.near = 1; sc.far = 25; key.shadow.bias = -0.0004;
      const hemi = new THREE.HemisphereLight("#dfeaff", "#a88a66", out ? 1.0 : 0.85);
      const fill = new THREE.PointLight("#ffd9a0", 14, 12); fill.position.set(PLACE[name] - 2.5, 2.6, 3.5);
      g.add(key, key.target, hemi, fill);
    }
    for (const c of s.chars) { const r = makeChar(c.look); this.rigs[c.id] = r; this.root.add(r.root); }
    for (const p of s.props) { const o = makeProp(p); this.props[p.id] = o; this.root.add(o); }
  }
  update(f: number, cam: THREE.PerspectiveCamera) {
    const s = this.s, t = f / s.fps;
    let si = 0; while (si + 1 < s.shots.length && t >= s.shots[si + 1].a) si++;
    const shot = s.shots[si]; const set = shot.set;
    for (const [n, g] of Object.entries(this.setG)) g.visible = n === set;
    // characters
    for (const c of s.chars) {
      const r = this.rigs[c.id]; let cs = c.set, cx = c.x, cz = c.z, cry = c.ry, atT = -1;
      for (const k of c.tracks) if (k.k === "at" && t >= k.t0) { cs = k.set; cx = k.x; cz = k.z; cry = k.ry; atT = k.t0; }
      const off = PLACE[cs] ?? 0; r.root.visible = cs === set;
      let x = cx, z = cz, ry = cry, sc = 1, lift = 0, hop = 0, shake = 0, walk = 0, spin = 0, pose = "idle", expr = "neutral", headYaw = 0, hold = "";
      const trs = [...c.tracks].sort((a, b) => a.t0 - b.t0);
      for (const k of trs) {
        const u = k.t1 > k.t0 ? (t - k.t0) / (k.t1 - k.t0) : (t >= k.t0 ? 1 : 0);
        const inside = t >= k.t0 && t < k.t1;
        if (k.k === "move" && t >= k.t0 && k.t0 >= atT) { const e = ease(u); x = lerp(k.x0, k.x1, e); z = lerp(k.z0, k.z1, e); if (inside) { walk = 1; const dx = k.x1 - k.x0, dz = k.z1 - k.z0; if (k.face !== false) ry = Math.atan2(dx, dz); } else if (k.face !== false && k.ryEnd !== undefined) ry = k.ryEnd; }
        if (k.k === "turn" && t >= k.t0) ry = lerp(k.a, k.b, ease(u));
        if (k.k === "scale" && t >= k.t0) sc = lerp(k.a, k.b, ease(u)) * (inside && k.wobble ? 1 + 0.03 * Math.sin(t * 40) : 1);
        if (k.k === "lift" && t >= k.t0) lift = lerp(k.a, k.b, ease(u));
        if (k.k === "hop" && inside) hop += Math.abs(Math.sin(u * Math.PI * (k.n ?? 1))) * (k.h ?? 0.3);
        if (k.k === "shake" && inside) shake = k.amp ?? 0.03;
        if (k.k === "spin" && t >= k.t0) spin = lerp(0, k.turns * Math.PI * 2, ease(u));
        if (k.k === "pose" && inside) pose = k.name;
        if (k.k === "expr" && inside) expr = k.name;
        if (k.k === "head" && inside) headYaw = k.yaw;
        if (k.k === "hold" && inside) hold = k.item;
      }
      r.root.position.set(off + x, lift + hop, z); r.root.rotation.y = ry + spin;
      const base = c.look.scale ?? 1; r.root.scale.set(base * sc, base * (sc < 1 ? sc : 1 + (sc - 1) * 0.45), base * sc);
      if (shake) r.root.position.x += Math.sin(t * 90) * shake;
      // voice envelope
      let env = 0;
      for (const l of s.lines) if (l.who === (c.voice ?? c.id) && t >= l.s && t < l.e) { const i = Math.floor((t - l.s) * s.fps); env = l.env[Math.min(l.env.length - 1, i)] ?? 0; }
      const talking = env > 0.02 || s.lines.some((l) => l.who === (c.voice ?? c.id) && t >= l.s - 0.05 && t < l.e);
      r.mouth.scale.set(1 - 0.25 * env, 0.3 + 1.7 * env, 1);
      // walk cycle
      const ph = t * 9, sw = walk ? Math.sin(ph) * 0.7 : 0;
      r.hipL.rotation.x = sw; r.hipR.rotation.x = -sw;
      r.body.position.y = walk ? Math.abs(Math.sin(ph)) * 0.05 : Math.sin(t * 2 + c.x) * 0.008;
      // arms: pose plus talking gesture
      const P = POSES[pose] ?? POSES.idle; const g = talking && pose === "idle" ? 1 : 0; const gs = Math.sin(t * 5 + c.x * 3) * 0.25 * env * 3 * g;
      const wsw = walk ? Math.sin(ph) * 0.6 : 0;
      r.shL.rotation.set(P[0] + wsw + gs * 0.6, 0, P[1] + (g ? 0.1 : 0)); r.shR.rotation.set(P[3] - wsw + (g ? -gs : 0), 0, P[4]);
      r.elL.rotation.x = P[2] - (g ? gs * 0.4 : 0); r.elR.rotation.x = P[5] - (g ? gs * 0.5 : 0);
      // head
      r.head.rotation.set(talking ? Math.sin(t * 3.1 + c.x) * 0.04 + env * 0.06 : 0, headYaw + (talking ? Math.sin(t * 2.3 + c.x) * 0.05 : 0), 0);
      // expression + blink
      const E = EXPR[expr] ?? EXPR.neutral; const blink = (t * 0.33 + c.x * 0.37) % 1 < 0.035 ? 0.1 : 1;
      r.eyeL.scale.set(1, E.eye * blink, 1); r.eyeR.scale.set(1, E.eye * blink, 1);
      r.browL.rotation.z = -E.brow; r.browR.rotation.z = E.brow;
      r.browL.position.y = 0.135 + E.browY; r.browR.position.y = 0.135 + E.browY;
      if (r.skin) r.skin.color.set(expr === "ziek" ? "#b9d98a" : expr === "woest" ? "#f0a08c" : c.look.skin);
      if (r.blos) r.blos.visible = expr === "woest" || expr === "happy";
      if (r.zweet) r.zweet.visible = expr === "ziek" || expr === "worry" || expr === "huil";
      r.held.visible = !!hold;
      (r.root as any).__hold = hold;
    }
    this.root.updateMatrixWorld(true);
    // props
    for (const p of s.props) {
      const o = this.props[p.id], off = PLACE[p.set] ?? 0; let vis = false; let pos = [p.pos[0], p.pos[1], p.pos[2]]; let sc = p.scale ?? 1; let rot = [0, 0, 0]; let hold: string | null = null;
      const trs = [...p.tracks].sort((a, b) => a.t0 - b.t0);
      for (const k of trs) {
        const u = k.t1 > k.t0 ? (t - k.t0) / (k.t1 - k.t0) : (t >= k.t0 ? 1 : 0); const inside = t >= k.t0 && t < k.t1;
        if (k.k === "show" && inside) vis = true;
        if (k.k === "move" && t >= k.t0) { const e = ease(u); pos = [lerp(k.a[0], k.b[0], e), lerp(k.a[1], k.b[1], e) + (k.arc ?? 0) * Math.sin(Math.min(1, Math.max(0, u)) * Math.PI), lerp(k.a[2], k.b[2], e)]; if (k.spin) rot[2] = u * k.spin; }
        if (k.k === "scale" && t >= k.t0) sc = lerp(k.a, k.b, ease(u));
        if (k.k === "rot" && t >= k.t0) rot = [lerp(k.a[0], k.b[0], ease(u)), lerp(k.a[1], k.b[1], ease(u)), lerp(k.a[2], k.b[2], ease(u))];
        if (k.k === "hold" && inside) hold = k.who;
        if (k.k === "bob" && inside) pos[1] += Math.sin(t * (k.f ?? 12)) * (k.amp ?? 0.02);
      }
      o.visible = vis && p.set === set;
      if (hold) { const r = this.rigs[hold]; const v = new THREE.Vector3(); r.held.getWorldPosition(v); o.position.copy(v); const q = new THREE.Quaternion(); r.held.getWorldQuaternion(q); o.quaternion.copy(q); }
      else { o.position.set(off + pos[0], pos[1], pos[2]); o.rotation.set(rot[0], rot[1], rot[2]); }
      o.scale.setScalar(sc);
    }
    // camera
    const a = shot.from, b = shot.to ?? shot.from, u = ease((t - shot.a) / Math.max(0.01, shot.b - shot.a)); const o = PLACE[set] ?? 0;
    cam.position.set(o + lerp(a.pos[0], b.pos[0], u), lerp(a.pos[1], b.pos[1], u), lerp(a.pos[2], b.pos[2], u));
    cam.fov = lerp(a.fov, b.fov, u); cam.updateProjectionMatrix();
    let sh = 0; for (const [ts, d, amp] of shot.shake ?? []) if (t >= ts && t < ts + d) sh = amp * (1 - (t - ts) / d);
    cam.position.x += Math.sin(t * 70) * sh + Math.sin(t * 2.1) * 0.02 + Math.sin(t * 5.3) * 0.006; cam.position.y += Math.cos(t * 83) * sh + Math.cos(t * 1.7) * 0.016;
    cam.lookAt(o + lerp(a.look[0], b.look[0], u), lerp(a.look[1], b.look[1], u), lerp(a.look[2], b.look[2], u));
    return this.s.bg[set] ?? "#cfe3f2";
  }
}

const Inner: React.FC<{ spec: PolySpec }> = ({ spec }) => {
  const f = useCurrentFrame(); const { camera, scene } = useThree();
  const w = useMemo(() => new Poly(spec), [spec]);
  const bg = w.update(f, camera as THREE.PerspectiveCamera); scene.background = new THREE.Color(bg);
  return <primitive object={w.root} dispose={null} />;
};

const BlokTekst: React.FC<{ words: { w: string; s: number; e: number }[] }> = ({ words }) => {
  const t = useCurrentFrame() / 30;
  const cs = useMemo(() => { const out: (typeof words)[] = []; let cur: typeof words = []; for (const w of words) { cur.push(w); if (cur.length >= 3 || /[.!?:,]$/.test(w.w) || cur.map((x) => x.w).join(" ").length > 14) { out.push(cur); cur = []; } } if (cur.length) out.push(cur); return out; }, [words]);
  const c = cs.find((ch, i) => t >= ch[0].s - 0.05 && t < (cs[i + 1] ? cs[i + 1][0].s - 0.05 : ch[ch.length - 1].e + 0.5));
  if (!c) return null;
  return (<AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 1370, pointerEvents: "none" }}>
    <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "0 24px", maxWidth: 1000, fontFamily: "Impact, 'Avenir Next Condensed', sans-serif", fontSize: 108, textTransform: "uppercase", textAlign: "center" }}>
      {c.map((w, i) => <span key={i} style={{ color: t >= w.s - 0.02 && t < w.e + 0.04 ? "#ffb52e" : "#fff", WebkitTextStroke: "16px #140e18", paintOrder: "stroke fill" }}>{w.w.replace(/^["']|["']$/g, "")}</span>)}
    </div></AbsoluteFill>);
};

// Telefoon met het app-scherm groot in beeld, achtergrond vaag (zoals in het voorbeeld).
const Telefoon: React.FC<{ screen: string; u: number; lang?: string }> = ({ screen, u, lang }) => {
  // Alleen 'nieuw', 'meld' en 'adv' zijn taalvrij; form, omni, plat, verkocht en gratis zijn Nederlands.
  const L = lang === "en" ? { nieuw: "New listing", ai: "AI is writing…", titel: "Title", tekst: "Description", klaar: "Posted ✓", plaats: "Post listing", meld: "Notifications" }
    : { nieuw: "Nieuw artikel", ai: "AI schrijft…", titel: "Titel", tekst: "Beschrijving", klaar: "Geplaatst ✓", plaats: "Artikel plaatsen", meld: "Meldingen" };
  const [naam, arg] = screen.split(":");
  const veld = (label: string, val: string, van: number) => <div style={{ marginTop: 22 }}><div style={{ fontSize: 26, color: "#8a8794" }}>{label}</div><div style={{ border: "3px solid #e3e1e8", borderRadius: 16, padding: "14px 20px", fontSize: 32, minHeight: 44 }}>{val.slice(0, Math.max(0, Math.floor((u - van) * 30)))}</div></div>;
  const knop = (tekst: string, kleur: string) => <div style={{ marginTop: 30, background: kleur, color: "#fff", borderRadius: 20, padding: "26px 0", textAlign: "center", fontWeight: 800, fontSize: 36 }}>{tekst}</div>;
  const foto = <div style={{ height: 300, borderRadius: 20, background: "#e9e4da", display: "flex", justifyContent: "center", alignItems: "center", marginTop: 20 }}><div style={{ position: "relative", width: 170, height: 200, background: "#c0392b", borderRadius: 18 }}><div style={{ position: "absolute", left: -55, top: 6, width: 60, height: 150, background: "#c0392b", borderRadius: 14, transform: "rotate(28deg)" }} /><div style={{ position: "absolute", right: -55, top: 6, width: 60, height: 150, background: "#c0392b", borderRadius: 14, transform: "rotate(-28deg)" }} /><div style={{ position: "absolute", left: 55, top: 70, width: 60, height: 60, borderRadius: 30, background: "#7a4a22" }} /></div></div>;
  let body: React.ReactNode = null;
  if (naam === "form") body = <><div style={{ fontWeight: 900, fontSize: 44, color: arg === "Marktplaats" ? "#e6812f" : "#09808a" }}>{arg}</div>{foto}{veld("Titel", "Rode trui met eland", 0.1)}{veld("Beschrijving", "Hele mooie trui, bijna niet gedragen, uit rookvrij huis", 0.5)}{veld("Prijs", "€ 8,00", 1.6)}{knop("Plaatsen", "#8a8794")}</>;
  if (naam === "omni") body = <><div style={{ fontWeight: 900, fontSize: 44 }}>Nieuw artikel</div>{foto}<div style={{ marginTop: 22, fontSize: 28, color: "#6c4cf1", fontWeight: 800 }}>AI schrijft…</div>{veld("Titel", "Rode gebreide trui met eland", 0.3)}{veld("Beschrijving", "Warme rode trui met elandmotief. Maat M, nette staat.", 0.8)}{knop(u > 2.2 ? "Geplaatst ✓" : "Artikel plaatsen", u > 2.2 ? "#2e9d5b" : "#6c4cf1")}</>;
  if (naam === "plat") body = <><div style={{ fontWeight: 900, fontSize: 44, marginBottom: 20 }}>Eén keer ingevuld</div>{["Vinted", "Marktplaats", "2dehands"].map((n, i) => <div key={n} style={{ display: "flex", justifyContent: "space-between", border: "3px solid #e3e1e8", borderRadius: 20, padding: "44px 30px", marginTop: 26, fontSize: 42, fontWeight: 800, opacity: u > i * 0.45 ? 1 : 0.25 }}><span>{n}</span><span style={{ color: "#2e9d5b" }}>{u > i * 0.45 + 0.2 ? "✓ online" : "…"}</span></div>)}</>;
  if (naam === "verkocht") body = <><div style={{ fontWeight: 900, fontSize: 44, marginBottom: 6 }}>Meldingen</div>{[["Trui met eland", "€ 8"], ["Lamp (doet het soms)", "€ 5"], ["Opgezette eend", "€ 40"], ["Eettafel", "€ 60"], ["Bank", "€ 75"], ["Jas van haar vader", "€ 19"]].map(([n, pr], i) => (u > i * 0.32 ? <div key={n} style={{ background: "#eafaf0", border: "3px solid #2e9d5b", borderRadius: 20, padding: "20px 24px", marginTop: 16, fontSize: 30 }}><b style={{ color: "#2e9d5b" }}>Verkocht {pr}</b><br />{n}</div> : null))}</>;
  if (naam === "gratis") body = <><div style={{ fontWeight: 900, fontSize: 44, color: "#e6812f" }}>Marktplaats</div><div style={{ height: 420, borderRadius: 20, background: "#4f7f8a", marginTop: 20, position: "relative" }}><div style={{ position: "absolute", left: 140, top: 90, width: 240, height: 220, borderRadius: 34, background: "#f1c7a3" }}><div style={{ position: "absolute", left: -8, right: -8, top: -26, height: 70, borderRadius: 24, background: "#4a2c1c" }} /><div style={{ position: "absolute", left: 58, top: 90, width: 30, height: 30, borderRadius: 15, background: "#15121a" }} /><div style={{ position: "absolute", right: 58, top: 90, width: 30, height: 30, borderRadius: 15, background: "#15121a" }} /><div style={{ position: "absolute", left: 80, top: 160, width: 80, height: 16, background: "#2b0f12" }} /></div><div style={{ position: "absolute", left: 120, bottom: 0, width: 280, height: 110, borderRadius: "30px 30px 0 0", background: "#12a594" }} /></div><div style={{ fontSize: 44, fontWeight: 900, marginTop: 24 }}>Man, 31 jaar</div><div style={{ fontSize: 40, fontWeight: 800, color: "#2e9d5b" }}>Gratis af te halen</div><div style={{ fontSize: 30, color: "#55525e", marginTop: 8 }}>Snurkt. Moet vandaag weg.</div></>;
  // vrije schermen voor nieuwe verhalen: onderdelen gescheiden door |
  const d = screen.slice(naam.length + 1).split("|");
  const plaatje = (e: string) => <div style={{ height: 300, borderRadius: 20, background: "#e9e4da", display: "flex", justifyContent: "center", alignItems: "center", marginTop: 20, fontSize: 190 }}>{e}</div>;
  if (naam === "nieuw") body = <><div style={{ fontWeight: 900, fontSize: 44 }}>{L.nieuw}</div>{plaatje(d[0])}<div style={{ marginTop: 22, fontSize: 28, color: "#6c4cf1", fontWeight: 800 }}>{L.ai}</div>{veld(L.titel, d[1], 0.3)}{veld(L.tekst, d[2], 0.8)}{knop(u > 2.4 ? L.klaar : L.plaats, u > 2.4 ? "#2e9d5b" : "#6c4cf1")}</>;
  if (naam === "meld") body = <><div style={{ fontWeight: 900, fontSize: 44, marginBottom: 6 }}>{L.meld}</div>{d.map((r, i) => { const [kop, sub] = r.split("~"); return u > i * 0.4 ? <div key={i} style={{ background: "#eafaf0", border: "3px solid #2e9d5b", borderRadius: 20, padding: "22px 24px", marginTop: 18, fontSize: 31 }}><b style={{ color: "#2e9d5b" }}>{kop}</b><br />{sub}</div> : null; })}</>;
  if (naam === "adv") body = <><div style={{ fontWeight: 900, fontSize: 44, color: d[0] === "Vinted" ? "#09808a" : "#e6812f" }}>{d[0]}</div>{plaatje(d[1])}<div style={{ fontSize: 44, fontWeight: 900, marginTop: 24 }}>{d[2]}</div><div style={{ fontSize: 40, fontWeight: 800, color: "#2e9d5b" }}>{d[3]}</div><div style={{ fontSize: 32, color: "#55525e", marginTop: 10 }}>{d[4]}</div></>;
  const in_ = Math.min(1, u * 7);
  return (<AbsoluteFill style={{ backdropFilter: "blur(14px)", background: "rgba(10,14,18,0.45)", alignItems: "center", paddingTop: 290 }}>
    <div style={{ width: 640, height: 1050, borderRadius: 80, border: "18px solid #17141c", background: "#fff", color: "#17141c", fontFamily: "'Helvetica Neue', Arial, sans-serif", padding: "34px 40px", boxSizing: "border-box", overflow: "hidden", transform: `scale(${0.9 + 0.1 * in_})` }}><div style={{ zoom: 1.04 }}>{body}</div></div>
  </AbsoluteFill>);
};

export const PolyShort: React.FC<{ spec: PolySpec; words: { w: string; s: number; e: number }[] }> = ({ spec, words }) => {
  const f = useCurrentFrame(), t = f / spec.fps;
  const hook = spec.hook && t >= spec.hook.s && t < spec.hook.e ? spec.hook : null;
  const end = spec.end && t >= spec.end.s ? spec.end : null;
  const pop = (s0: number) => { const x = Math.min(1, (t - s0) * 6); return 0.85 + 0.15 * (1 - Math.pow(1 - x, 3)); };
  return (
    <AbsoluteFill style={{ background: "#cfe3f2" }}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05 }} camera={{ fov: 40, near: 0.1, far: 300 }}>
        <Inner spec={spec} />
      </ThreeCanvas>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(20,10,0,0.28) 100%)", pointerEvents: "none" }} />
      {hook ? (
        <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 300, pointerEvents: "none" }}>
          <div style={{ transform: `scale(${pop(hook.s)})`, maxWidth: 900, padding: "22px 34px", borderRadius: 26, background: "rgba(16,16,20,0.82)", color: "#fff", fontFamily: "'Helvetica Neue', Arial, sans-serif", fontWeight: 800, fontSize: 60, lineHeight: 1.12, textAlign: "center" }}>{hook.text}</div>
        </AbsoluteFill>
      ) : null}
      {(spec.texts ?? []).filter((x) => t >= x.s && t < x.e).map((x, i) => (
        <AbsoluteFill key={i} style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: x.y ?? 330, pointerEvents: "none" }}>
          <div style={{ transform: `scale(${pop(x.s)})`, padding: "14px 34px", borderRadius: 22, background: x.bg ?? "#e2453c", color: x.fg ?? "#fff", fontFamily: "'Helvetica Neue', Arial, sans-serif", fontWeight: 900, fontSize: x.size ?? 84, lineHeight: 1.1, textAlign: "center" }}>{x.text}</div>
        </AbsoluteFill>
      ))}
      {(spec.phones ?? []).filter((x) => t >= x.s && t < x.e).map((x, i) => <Telefoon key={i} screen={x.screen} u={t - x.s} lang={spec.lang} />)}
      {spec.blok ? <div style={{ position: "absolute", top: 200, width: "100%", textAlign: "center", fontFamily: "'Arial Black', Arial", fontWeight: 900, fontSize: 40, color: "#fff", letterSpacing: 1, textShadow: "0 3px 8px rgba(0,0,0,0.5)" }}>omni<span style={{ color: "#ffb52e" }}>valeur</span></div> : null}
      {spec.blok ? <BlokTekst words={words} /> : <Captions words={words} />}
      {end ? (
        <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: spec.blok ? 1650 : 300, pointerEvents: "none" }}>
          <div style={{ transform: `scale(${pop(end.s)})`, maxWidth: 900, padding: "24px 38px", borderRadius: 28, background: "#ffd23f", color: "#17141c", fontFamily: "'Helvetica Neue', Arial, sans-serif", fontWeight: 900, fontSize: 64, lineHeight: 1.1, textAlign: "center" }}>
            {end.text}{end.sub ? <div style={{ fontSize: 40, fontWeight: 700, marginTop: 10 }}>{end.sub}</div> : null}
          </div>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};
