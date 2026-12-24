import React from "react";
import * as THREE from "three";
import { AbsoluteFill, useCurrentFrame, registerRoot, Composition } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { Captions } from "../reseller/captions";
import { Wereld } from "./wereld";
import { Bank } from "./bank";
import { Mok } from "./mok";
import { Natuur } from "./natuur";
import { TruiVerhaal } from "./trui";
import { Mama } from "./mama";
import natuur from "./tijd-natuur.json";
import trui from "./tijd-trui.json";
import mama from "./tijd-mama.json";
import { Schuur } from "./schuur";
import { Oma } from "./oma";
import schuur from "./tijd-schuur.json";
import oma from "./tijd-oma.json";
import { Basis } from "./basis";
import kast from "./tijd.json";
import bank from "./tijd-bank.json";
import mok from "./tijd-mok.json";
const V: Record<string, { tijd: any; maak: () => Basis }> = { kast: { tijd: kast, maak: () => new Wereld() }, bank: { tijd: bank, maak: () => new Bank(bank as any) }, mok: { tijd: mok, maak: () => new Mok(mok as any) }, natuur: { tijd: natuur, maak: () => new Natuur(natuur as any) }, trui: { tijd: trui, maak: () => new TruiVerhaal(trui as any) }, mama: { tijd: mama, maak: () => new Mama(mama as any) }, schuur: { tijd: schuur, maak: () => new Schuur(schuur as any) }, oma: { tijd: oma, maak: () => new Oma(oma as any) } };
const Teken: React.FC<{ v: string }> = ({ v }) => { // eigen scene in plaats van die van fiber, zodat achtergrond en mist per plek wisselen
  const f = useCurrentFrame(); const { gl, set } = useThree(); const k = React.useMemo(() => ({ w: V[v].maak(), c: new THREE.PerspectiveCamera(35, 1080 / 1920, 0.3, 120) }), []);
  React.useLayoutEffect(() => { gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap; gl.toneMapping = THREE.NoToneMapping; set({ scene: k.w.scene as any, camera: k.c as any }); }, []);
  React.useLayoutEffect(() => { k.w.teken(f / 30, k.c); }, [f]);
  return null;
};
export const KastShort: React.FC<{ v: string }> = ({ v }) => (
  <AbsoluteFill style={{ background: "#e58a6a" }}>
    <ThreeCanvas width={1080} height={1920} gl={{ antialias: true, preserveDrawingBuffer: true }} dpr={1}><Teken v={v} /></ThreeCanvas>
    <Captions words={V[v].tijd.words} />
  </AbsoluteFill>
);
registerRoot(() => <>{Object.keys(V).map((v) => <Composition key={v} id={v} component={KastShort as any} defaultProps={{ v }} durationInFrames={V[v].tijd.total} fps={30} width={1080} height={1920} />)}</>);
