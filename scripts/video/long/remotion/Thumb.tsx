import React from "react"; import { AbsoluteFill } from "remotion"; import { C, DISP, Jacket } from "./kit";
export const Thumb: React.FC = () => <AbsoluteFill style={{ background: C.field, overflow: "hidden" }}>
  <div style={{ position: "absolute", left: 690, top: -40, width: 640, height: 860, background: C.mint, transform: "rotate(6deg)" }} /><div style={{ position: "absolute", left: 690, top: 90, transform: "rotate(-5deg)" }}><Jacket w={570} /></div>
  <div style={{ position: "absolute", left: 56, top: 70, fontFamily: DISP, fontSize: 190, lineHeight: 0.92, letterSpacing: "-.03em", color: C.paper }}>11<br />views?</div>
  <div style={{ position: "absolute", left: 56, top: 476, fontFamily: DISP, fontSize: 82, lineHeight: 1, color: C.ink, background: C.sun, padding: "24px 34px 30px", transform: "rotate(-2deg)" }}>Vinted's own<br />rules, decoded</div></AbsoluteFill>;
