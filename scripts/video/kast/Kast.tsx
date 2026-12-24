import React from "react";
import * as THREE from "three";
import { AbsoluteFill, useCurrentFrame, registerRoot, Composition } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { Captions } from "../reseller/captions";
import { Wereld } from "./wereld";
import { Bank } from "./bank";
import { Mok } from "./mok";
import { Basis } from "./basis";
import kast from "./tijd.json";
import bank from "./tijd-bank.json";
import mok from "./tijd-mok.json";
const V: Record<string, { tijd: any; maak: () => Basis }> = { kast: { tijd: kast, maak: () => new Wereld() }, bank: { tijd: bank, maak: () => new Bank(bank as any) }, mok: { tijd: mok, maak: () => new Mok(mok as any) } };
const Teken: React.FC<{ v: string }> = ({ v }) => { // eigen scene in plaats van die van fiber, zodat achtergrond en mist per plek wisselen
  const f = useCurrentFrame(); const { gl, set } = useThree(); const k = React.useMemo(() => ({ w: V[v].maak(), c: new THREE.PerspectiveCamera(35, 1080 / 1920, 0.05, 120) }), []);
  React.useLayoutEffect(() => { gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap; gl.toneMapping = THREE.NoToneMapping; set({ scene: k.w.scene as any, camera: k.c as any }); }, []);
  React.useLayoutEffect(() => { k.w.teken(f / 30, k.c); }, [f]);
  return null;
};
const Slot: React.FC<{ v: string }> = ({ v }) => { const t = useCurrentFrame() / 30 - (V[v].tijd.total / 30 - 1.75); if (t < 0) return null; const u = Math.min(1, t / 0.18); return (
  <AbsoluteFill style={{ alignItems: "center", paddingTop: 1330, opacity: u, transform: `translateY(${(1 - u) * 30}px)` }}>
    <div style={{ background: "#fffdf5", border: "8px solid #1a1020", borderRadius: 34, padding: "26px 44px", textAlign: "center", fontFamily: "'Arial Black', Arial, sans-serif", color: "#1a1020", fontSize: 58, lineHeight: 1.12 }}>Omnivaleur<div style={{ fontSize: 38, fontFamily: "Arial, sans-serif", fontWeight: 700, marginTop: 6 }}>Voor als je wél wilt verkopen.</div></div>
  </AbsoluteFill>); };
export const KastShort: React.FC<{ v: string }> = ({ v }) => (
  <AbsoluteFill style={{ background: "#e58a6a" }}>
    <ThreeCanvas width={1080} height={1920} gl={{ antialias: true, preserveDrawingBuffer: true }} dpr={1}><Teken v={v} /></ThreeCanvas>
    <Slot v={v} />
    <Captions words={V[v].tijd.words} />
  </AbsoluteFill>
);
registerRoot(() => <>{Object.keys(V).map((v) => <Composition key={v} id={v} component={KastShort as any} defaultProps={{ v }} durationInFrames={V[v].tijd.total} fps={30} width={1080} height={1920} />)}</>);
