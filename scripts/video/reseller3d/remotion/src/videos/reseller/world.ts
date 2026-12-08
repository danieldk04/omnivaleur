// The reseller world: one three.js scene (room + sky), posed per frame from a shot spec (JSON from build_specs.py).
import * as THREE from "three";
import { Batch } from "./geo";
import { buildRoom, PALS, LAPTOP } from "./set";
import { buildPlaces } from "./places";
import { screenTex, Screen } from "./ui";
import { cloudHD } from "./paint";
import { Pen, Expr, Outfit, SKINS, INK, fxBurst, fxNote, fxPill, fxStarsRow, fxCheck, fxCross, fxPing, fxCoinC, fxSweat, fxExclaim, fxQuestion } from "./toon";
import { LIGHTS, LOOK, LightPreset } from "./lights";
import { TONE, CHAR, untone } from "./shade";
import { NOINK } from "./ink";
import { Pool, Actor, Fx, FxPlace, Place, Stage, person, viewOf, lidAt, blob, findSun, setLight, SUN, hh } from "./cast";
import { V3, FPS, clamp01, smooth } from "./story";

export type Key = { t: number; cut?: boolean; dur?: number; pos: V3; look: V3; fov?: number; roll?: number; push?: number };
export type CastSpec = { id: string; x: number; z: number; x1?: number; z1?: number; mv?: [number, number]; y?: number; ex?: [number, Expr][]; g?: [number, string][]; item?: string;
  hop?: [number, number][]; scale?: number; face?: number; mirror?: boolean; sit?: boolean };
export type ScreenSpec = { at: "laptop" | V3; w?: number; h?: number; yaw?: number; pitch?: number; st: [number, Screen][]; pxw?: number };
export type FxSpec = { t: number; kind: string; pos: V3; size?: number; dur?: number; text?: string; bg?: string; n?: number; col?: string; rise?: number };
export type ShotSpec = { a: number; b: number; light?: "day" | "golden"; cam: Key[]; cast?: CastSpec[]; screens?: ScreenSpec[]; fx?: FxSpec[]; dof?: { c: number; focus?: V3 }; kicks?: number[]; sunAz?: number; sunEl?: number };
export type RoomSpec = { pal: string; rail?: boolean; shelves?: boolean; parcels?: boolean; desk?: boolean; sale?: boolean; places?: string[] };
export type VideoSpec = { name: string; total: number; room: RoomSpec; shots: ShotSpec[]; sfx?: [number, string][] };

export const OUTFITS: Record<string, Outfit> = {
  jay: { jacket: "#2f4a8a", pants: "#3b3f52", boots: "#f4f1ea", hat: "hair", hair: "#3a2a20", skin: SKINS[1], build: "adult" },
  jade: { jacket: "#e8c45a", pants: "#3b3f52", boots: "#8c3b4a", hat: "hair", hair: "#a0522d", skin: SKINS[2] },
  sam: { jacket: "#3f8f5a", pants: "#3b4a63", boots: "#f4f1ea", hat: "cap", cap: "#e2453c", skin: SKINS[0] },
  mina: { jacket: "#c25a7a", pants: "#3b3f52", boots: "#5a3b2a", hat: "hair", hair: "#241726", skin: SKINS[3] },
  buyerA: { jacket: "#09b1ba", pants: "#3b3f52", boots: "#2a2530", hat: "hair", hair: "#d9a441", skin: SKINS[0] },
  buyerB: { jacket: "#f08a2c", pants: "#2f3a52", boots: "#2a2530", hat: "cap", cap: "#3a3d47", skin: SKINS[2], moustache: "#4a3020" },
  buyerC: { jacket: "#7b5ac9", pants: "#3b3f52", boots: "#5a3b2a", hat: "hair", hair: "#5a3b2a", skin: SKINS[3] },
};
const IDX: Record<string, number> = { jay: 1, jade: 2, sam: 3, mina: 4, buyerA: 5, buyerB: 6, buyerC: 7 };

export const glide = (u: number) => { const x = clamp01(u); return x * x * x * (x * (6 * x - 15) + 10); };
const mixCam = (a: Key, b: Key, k: number) => ({
  pos: a.pos.map((v, i) => v + (b.pos[i] - v) * k) as V3, look: a.look.map((v, i) => v + (b.look[i] - v) * k) as V3,
  fov: (a.fov ?? 40) + ((b.fov ?? 40) - (a.fov ?? 40)) * k, roll: (a.roll ?? 0) + ((b.roll ?? 0) - (a.roll ?? 0)) * k,
});
/** camera at local time t: each key slowly pushes toward its look point, keys glide (or cut) into each other */
export const camAt = (s: ShotSpec, t: number) => {
  const at = (k: Key, tt: number) => {
    const e = Math.exp(-(k.push ?? 0.06) * Math.max(0, tt - k.t));
    return { ...k, pos: k.pos.map((v, i) => k.look[i] + (v - k.look[i]) * e) as V3 };
  };
  let cur = at(s.cam[0], t);
  for (let i = 1; i < s.cam.length; i++) {
    const k = s.cam[i];
    if (t < k.t) break;
    cur = k.cut ? at(k, t) : mixCam(cur, at(k, t), glide((t - k.t) / (k.dur ?? 0.8))) as unknown as typeof cur;
  }
  const c = cur as { pos: V3; look: V3; fov?: number; roll?: number };
  let a = 0;
  for (const t0 of s.kicks ?? []) { const n = Math.floor((t - t0) * FPS + 1e-6); if (n >= 0 && n < 7) a += (n % 2 ? -1 : 1) * (1 - n / 7) ** 1.5; }
  if (!a) return { pos: c.pos, look: c.look, fov: c.fov ?? 40, roll: c.roll ?? 0 };
  const d = [c.look[0] - c.pos[0], c.look[1] - c.pos[1], c.look[2] - c.pos[2]], L = Math.hypot(d[0], d[1], d[2]), h = Math.hypot(d[0], d[2]) || 1;
  const m = (3 / 640) * Math.tan(((c.fov ?? 40) * Math.PI) / 360) * L * a;
  return { pos: c.pos, look: [c.look[0] - (d[2] / h) * m, c.look[1] + 0.6 * m, c.look[2] + (d[0] / h) * m] as V3, fov: c.fov ?? 40, roll: (c.roll ?? 0) + a * 0.004 };
};
const stepVal = <T,>(l: [number, T][] | undefined, t: number, d: T): T => { let v = d; for (const [t0, x] of l ?? []) if (t >= t0) v = x; return v; };
const q = (v: number, n = 100) => Math.round(v * n) / n;

const FXS: Record<string, { cw: number; ch: number; draw: (p: Pen, s: FxSpec, u: number) => void; ar: number }> = {
  ping: { cw: 500, ch: 500, ar: 1, draw: (p, _s, u) => fxPing(p, u, "#ffffff") },
  check: { cw: 500, ch: 500, ar: 1, draw: (p) => fxCheck(p) },
  cross: { cw: 500, ch: 500, ar: 1, draw: (p) => fxCross(p) },
  coin: { cw: 500, ch: 500, ar: 1, draw: (p) => fxCoinC(p) },
  sweat: { cw: 500, ch: 500, ar: 1, draw: (p) => fxSweat(p) },
  exclaim: { cw: 500, ch: 500, ar: 1, draw: (p) => fxExclaim(p) },
  question: { cw: 500, ch: 500, ar: 1, draw: (p) => fxQuestion(p) },
  burst: { cw: 500, ch: 500, ar: 1, draw: (p, _s, u) => fxBurst(p, u) },
  note: { cw: 220, ch: 260, ar: 1.18, draw: (p) => fxNote(p, 0) },
  stars: { cw: 600, ch: 200, ar: 0.333, draw: (p, s) => fxStarsRow(p, s.n ?? 1) },
  pill: { cw: 600, ch: 220, ar: 0.367, draw: (p, s) => fxPill(p, s.text ?? "", s.bg ?? "#12a594", s.col ?? "#ffffff") },
};

export class World {
  root = new THREE.Group();
  private pool = new Pool(); private actors: Actor[] = []; private fxs: Fx[] = [];
  private hemi: THREE.HemisphereLight; private sun: THREE.DirectionalLight;
  private sky: THREE.Mesh; private skyMat: THREE.ShaderMaterial; private fog = new THREE.Fog("#bccbec", 60, 400);
  private screenMeshes: THREE.Mesh[] = []; private sunCache = new Map<number, THREE.Vector3>();
  private clouds: THREE.Mesh[] = [];
  private frustum = new THREE.Frustum(); private m4 = new THREE.Matrix4(); private sph = new THREE.Sphere(); private v = new THREE.Vector3();

  constructor(private spec: VideoSpec) {
    const R = this.root;
    this.skyMat = new THREE.ShaderMaterial({
      uniforms: { c0: { value: new THREE.Color() }, c1: { value: new THREE.Color() }, c2: { value: new THREE.Color() }, c3: { value: new THREE.Color() }, c4: { value: new THREE.Color() }, e: { value: new THREE.Vector4() } },
      vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: `uniform vec3 c0, c1, c2, c3, c4; uniform vec4 e; varying vec3 vP;
        void main(){ float el = asin(clamp(normalize(vP).y, -1.0, 1.0));
          vec3 c = mix(c0, c1, smoothstep(0.0, e.x, el)); c = mix(c, c2, smoothstep(e.x, e.y, el)); c = mix(c, c3, smoothstep(e.y, e.z, el)); c = mix(c, c4, smoothstep(e.z, e.w, el));
          gl_FragColor = vec4(c, 1.0); }`,
      side: THREE.BackSide, depthWrite: false, fog: false,
    });
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(900, 48, 24), this.skyMat);
    this.sky.renderOrder = -1; this.sky.frustumCulled = false; this.sky.layers.set(NOINK); R.add(this.sky);
    this.hemi = new THREE.HemisphereLight("#cfe6ff", "#6c5c8c", 1.1);
    this.sun = new THREE.DirectionalLight("#fff0d6", 2.6); this.sun.castShadow = true; this.sun.shadow.mapSize.set(4096, 4096);
    R.add(this.hemi, this.sun, this.sun.target);
    for (let i = 0; i < 7; i++) {
      const a = (i / 7) * Math.PI * 2 + 0.3, d = 500 + (i % 3) * 50;
      const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: cloudHD(i % 4, LOOK.day.cloud), color: new THREE.Color(1.1, 1.1, 1.1), transparent: true, depthWrite: false, fog: false }));
      const w = 130 + (i % 4) * 30; m.position.set(Math.cos(a) * d, 100 + (i % 4) * 30, Math.sin(a) * d); m.scale.set(w, w / 2, 1); m.layers.set(NOINK); this.clouds.push(m); R.add(m);
    }
    const r = spec.room; buildRoom(R, PALS[r.pal] ?? PALS.a, r); buildPlaces(R, r.places ?? []);
    // screens (one reusable plane per screen slot, textured per state)
    const nScreens = Math.max(0, ...spec.shots.map((s) => s.screens?.length ?? 0));
    for (let i = 0; i < nScreens; i++) {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.95, 0.95, 0.95), side: THREE.DoubleSide }));
      m.layers.set(NOINK); m.visible = false; R.add(m); this.screenMeshes.push(m);
    }
  }
  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }
  private shotSun(i: number, s: ShotSpec, L: LightPreset) {
    let v = this.sunCache.get(i); if (v) return v;
    let fx = 0, fz = 0;
    for (let t = 0; t < (s.b - s.a) / FPS; t += 0.1) { const c = camAt(s, t), x = c.look[0] - c.pos[0], z = c.look[2] - c.pos[2], n = Math.hypot(x, z) || 1; fx += x / n; fz += z / n; }
    const n = Math.hypot(fx, fz) || 1; fx /= n; fz /= n;
    const az = THREE.MathUtils.degToRad(s.sunAz ?? (s.light === "golden" ? L.az : 125)), el = THREE.MathUtils.degToRad(s.sunEl ?? (s.light === "golden" ? L.el : 55));
    const hx = fx * Math.cos(az) - fz * Math.sin(az), hz = fz * Math.cos(az) + fx * Math.sin(az);
    v = new THREE.Vector3(hx * Math.cos(el), Math.sin(el), hz * Math.cos(el)).normalize(); this.sunCache.set(i, v); return v;
  }

  update(si: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const s = this.spec.shots[si], t = (f - s.a) / FPS, light = s.light ?? "day", L = LIGHTS[light], K = LOOK[light];
    const c = camAt(s, t);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll);
    cam.fov = c.fov; cam.near = 0.1; cam.far = 1500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    const focus = new THREE.Vector3(...c.look), dist = cam.position.distanceTo(focus);
    cam.layers.enable(NOINK);
    const sunDir = this.shotSun(si, s, L);
    this.hemi.color.set(L.sky); this.hemi.groundColor.set(L.ground); this.hemi.intensity = L.hemiI;
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI;
    const Rr = THREE.MathUtils.clamp(dist * 1.1 + 6, 9, 14);
    const sx = Math.round(c.look[0] / 60) * 60; this.sun.position.set(sx, 1.2, -0.5).addScaledVector(sunDir, 60); this.sun.target.position.set(sx, 1.2, -0.5);
    const sc = this.sun.shadow.camera; sc.left = -9; sc.right = 9; sc.top = 9; sc.bottom = -9; sc.near = 5; sc.far = 140; sc.updateProjectionMatrix();
    void Rr;
    this.sun.shadow.bias = L.bias; this.sun.shadow.normalBias = L.normalBias * 0.8;
    TONE.uLitCol.value.set(...L.lit); TONE.uShadeCol.value.set(...L.shade); TONE.uShadeLift.value.set(...L.lift);
    TONE.uLambert.value = L.lambert; TONE.uSideK.value = L.sideK; TONE.uTerm.value = L.term; TONE.uBounce.value.set(...K.bounce); TONE.uSat.value = K.sat;
    CHAR.uCharTint.value.set(...L.charTint); CHAR.uCharShade.value = L.charShade; CHAR.uGrad.value = L.charGrad; CHAR.uBodyGrad.value = L.bodyGrad; CHAR.uSideTint.value.set(...L.sideTint);
    const su = this.skyMat.uniforms; K.sky.c.forEach((h, i) => untone(h, su["c" + i].value));
    const e = K.sky.e.map((d) => THREE.MathUtils.degToRad(d)); su.e.value.set(e[1], e[2], e[3], e[4]);
    this.sky.position.copy(cam.position); untone(L.fog, this.fog.color); this.fog.near = 60; this.fog.far = 400; scene.fog = this.fog; scene.background = null;
    for (const m of this.clouds) m.lookAt(cam.position.x, m.position.y, cam.position.z);
    // screens
    this.screenMeshes.forEach((m, i) => {
      const sp = s.screens?.[i];
      if (!sp) { m.visible = false; return; }
      const sp1 = stepVal(sp.st, t, null as unknown as Screen); if (!sp1) { m.visible = false; return; }
      const lap = sp.at === "laptop";
      const w = lap ? LAPTOP.w - 0.04 : sp.w ?? 1, h = lap ? LAPTOP.h - 0.05 : sp.h ?? 0.6;
      const px = sp.pxw ?? (lap ? 1000 : 900), py = Math.round(px * (h / w));
      (m.material as THREE.MeshBasicMaterial).map = screenTex(sp1, px, py); (m.material as THREE.MeshBasicMaterial).needsUpdate = true;
      m.visible = true; m.scale.set(w, h, 1);
      if (lap) { m.position.set(LAPTOP.pos[0], LAPTOP.pos[1], LAPTOP.pos[2] + 0.03); m.rotation.set(-0.12, 0, 0); }
      else { { const A = sp.at as V3; m.position.set(A[0], A[1], A[2]); } m.rotation.set(sp.pitch ?? 0, sp.yaw ?? 0, 0); }
    });
    // cast + effects
    setLight(light); const right = new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 0);
    const st: Stage = { places: [], fx: [] }; const ci = { pos: cam.position, right, sun: sunDir };
    findSun(ci, SUN);
    for (const m of s.cast ?? []) this.person(m, t, ci, st);
    for (const e of s.fx ?? []) this.effect(e, t, st);
    this.frustum.setFromProjectionMatrix(this.m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    let ai = 0; const used: Actor[] = [];
    for (const p of st.places) {
      const sc2 = p.scale ?? 1;
      if (!this.frustum.intersectsSphere(this.sph.set(this.v.set(p.x, p.y + 1.0 * sc2, p.z), 3))) continue;
      const a = this.actor(ai++); const [w, h, k] = p.size ?? [300, 500, 0.5];
      a.r = this.pool.req(p.key, w, h, k, p.draw); a.mesh.visible = true; a.mesh.position.set(p.x, p.y, p.z);
      a.mesh.rotation.set(0, p.yaw ?? Math.atan2(cam.position.x - p.x, cam.position.z - p.z), p.roll ?? 0);
      a.mesh.scale.set(p.mirror ? -sc2 : sc2, sc2, sc2); a.mesh.castShadow = L.actorShadow; used.push(a);
    }
    for (let i = ai; i < this.actors.length; i++) this.actors[i].mesh.visible = false;
    let fi = 0; const fused: Fx[] = [];
    for (const p of st.fx) {
      const ee = this.fx(fi++); ee.r = this.pool.req(p.key, p.cw, p.ch, 1, p.draw); ee.use(!!p.soft); ee.mesh.visible = true; ee.mesh.position.set(p.x, p.y, p.z);
      if (p.flat) ee.mesh.rotation.set(-Math.PI / 2, 0, p.rot ?? 0); else { ee.mesh.quaternion.copy(cam.quaternion); ee.mesh.rotateZ(p.rot ?? 0); }
      ee.mesh.scale.set(p.w, p.h, 1); fused.push(ee);
    }
    for (let i = fi; i < this.fxs.length; i++) this.fxs[i].mesh.visible = false;
    this.pool.flush(); for (const a of used) a.bind(); for (const ee of fused) ee.bind();
    return focus;
  }

  private person(m: CastSpec, t: number, cam: { pos: THREE.Vector3; right: THREE.Vector3; sun: THREE.Vector3 }, out: Stage) {
    const o = OUTFITS[m.id], i = IDX[m.id] ?? 9, [m0, m1] = m.mv ?? [0, 1.2];
    const u = m.x1 !== undefined || m.z1 !== undefined ? smooth((t - m0) / Math.max(0.01, m1 - m0)) : 0;
    const x = m.x + ((m.x1 ?? m.x) - m.x) * u, z = m.z + ((m.z1 ?? m.z) - m.z) * u;
    const moving = u > 0.001 && u < 0.999, dx = (m.x1 ?? m.x) - m.x, dz = (m.z1 ?? m.z) - m.z;
    let hop = 0; for (const [h0, h1] of m.hop ?? []) if (t >= h0 && t < h1) hop = 0.13 * Math.abs(Math.sin(((t - h0) / (h1 - h0)) * Math.PI * 3));
    const expr = stepVal(m.ex, t, "neutral" as Expr), gest = stepVal(m.g, t, "") as string, y = (m.y ?? 0) + hop, sc = m.scale ?? 0.85;
    const view = moving ? viewOf(cam as never, x, z, dx, dz) : { side: false, mirror: false, fs: 1 };
    const phase = (t * 1.5) % 1, blink = lidAt(t, i);
    const gw = Math.sin(t * 11);
    const fo = { phase: moving ? phase : 0, expr, mode: (m.sit ? "sit" : moving ? "stroll" : "stand") as "sit" | "stroll" | "stand", blink, look: 0, gest: (gest || undefined) as never, item: m.item, gw, lift: 60 };
    const so = { phase: moving ? phase : 0, expr, mode: (moving ? "march" : "stand") as "march" | "stand", blink, stride: view.fs };
    out.places.push({ ...person(cam as never, { i, o, okey: m.id }, x, y, z, view, fo, so, sc), yaw: m.face });
    blob(out, x, m.y ?? 0, z, sc);
  }

  private effect(e: FxSpec, t: number, out: Stage) {
    const d = FXS[e.kind]; const dur = e.dur ?? 1.2, age = t - e.t; if (!d || age < 0 || age > dur) return;
    const pop = Math.min(1, age * 7), fade = age > dur - 0.2 ? Math.max(0, (dur - age) / 0.2) : 1, sz = (e.size ?? 0.6) * (0.4 + 0.6 * pop) * (0.2 + 0.8 * fade) * (1 + 0.04 * Math.sin(age * 9));
    const u = q((age / dur), 20), rise = (e.rise ?? 0.15) * age;
    out.fx.push({ key: `${e.kind}|${e.text ?? ""}|${e.bg ?? ""}|${e.n ?? 0}|${e.col ?? ""}|${e.kind === "ping" || e.kind === "burst" ? u : 0}`, cw: d.cw, ch: d.ch, draw: (p) => d.draw(p, e, u),
      x: e.pos[0], y: e.pos[1] + rise, z: e.pos[2], w: sz, h: sz * d.ar });
  }
}
void hh; void INK;
