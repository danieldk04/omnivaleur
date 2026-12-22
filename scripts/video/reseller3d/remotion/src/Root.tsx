import React from "react";
import { Composition } from "remotion";
import { BridgeShort, BRIDGE_FRAMES } from "./videos/bridge/Bridge";
import { ResellerShort } from "./videos/reseller/Reseller";
import specs from "./videos/reseller/specs";
import { PolyShort } from "./videos/poly/Poly";
import polySpecs from "./videos/poly/specs";
import { StickShort } from "./videos/stick/Stick";
import stickSpecs from "./videos/stick/specs";
export const Root: React.FC = () => (
  <>
    <Composition id="BridgeShort" component={BridgeShort} durationInFrames={BRIDGE_FRAMES} fps={30} width={1080} height={1920} />
    {Object.entries(specs).map(([k, v]) => (
      <Composition key={k} id={"R-" + k} component={ResellerShort as any} durationInFrames={v.spec.total} fps={30} width={1080} height={1920} defaultProps={{ spec: v.spec, words: v.words }} />
    ))}
    {Object.entries(polySpecs).map(([k, v]) => (
      <Composition key={"p" + k} id={"P-" + k} component={PolyShort as any} durationInFrames={v.spec.total} fps={30} width={1080} height={1920} defaultProps={{ spec: v.spec, words: v.words }} />
    ))}
    {Object.entries(stickSpecs).map(([k, v]) => (
      <Composition key={"s" + k} id={"S-" + k} component={StickShort as any} durationInFrames={v.spec.total} fps={30} width={1080} height={1920} defaultProps={{ spec: v.spec, words: v.words }} />
    ))}
  </>
);
