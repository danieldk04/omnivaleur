import React from "react";
import * as THREE from "three";
import { AbsoluteFill, useCurrentFrame, registerRoot, Composition } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { Captions } from "../reseller/captions";
import { Wereld } from "./wereld";
import tijd from "./tijd.json";
const Teken: React.FC = () => { // eigen scene in plaats van die van fiber, zodat achtergrond en mist per plek wisselen
  const f = useCurrentFrame(); const { gl, set } = useThree(); const k = React.useMemo(() => ({ w: new Wereld(), c: new THREE.PerspectiveCamera(35, 1080 / 1920, 0.05, 120) }), []);
  React.useLayoutEffect(() => { gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap; gl.toneMapping = THREE.NoToneMapping; set({ scene: k.w.scene as any, camera: k.c as any }); }, []);
  React.useLayoutEffect(() => { k.w.teken(f / 30, k.c); }, [f]);
  return null;
};
const Slot: React.FC = () => { const t = useCurrentFrame() / 30 - ((tijd as any).total / 30 - 1.75); if (t < 0) return null; const u = Math.min(1, t / 0.18); return (
  <AbsoluteFill style={{ alignItems: "center", paddingTop: 1330, opacity: u, transform: `translateY(${(1 - u) * 30}px)` }}>
    <div style={{ background: "#fffdf5", border: "8px solid #1a1020", borderRadius: 34, padding: "26px 44px", textAlign: "center", fontFamily: "'Arial Black', Arial, sans-serif", color: "#1a1020", fontSize: 58, lineHeight: 1.12 }}>Omnivaleur<div style={{ fontSize: 38, fontFamily: "Arial, sans-serif", fontWeight: 700, marginTop: 6 }}>Voor als je wél wilt verkopen.</div></div>
  </AbsoluteFill>); };
export const KastShort: React.FC = () => (
  <AbsoluteFill style={{ background: "#e58a6a" }}>
    <ThreeCanvas width={1080} height={1920} gl={{ antialias: true, preserveDrawingBuffer: true }} dpr={1}><Teken /></ThreeCanvas>
    <Slot />
    <Captions words={(tijd as any).words} />
  </AbsoluteFill>
);
registerRoot(() => <Composition id="kast" component={KastShort} durationInFrames={(tijd as any).total} fps={30} width={1080} height={1920} />);
