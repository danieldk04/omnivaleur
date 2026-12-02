import React from "react";
import { Composition } from "remotion";
import { BridgeShort, BRIDGE_FRAMES } from "./videos/bridge/Bridge";
import { ResellerShort } from "./videos/reseller/Reseller";
import specs from "./videos/reseller/specs";
export const Root: React.FC = () => (
  <>
    <Composition id="BridgeShort" component={BridgeShort} durationInFrames={BRIDGE_FRAMES} fps={30} width={1080} height={1920} />
    {Object.entries(specs).map(([k, v]) => (
      <Composition key={k} id={"R-" + k} component={ResellerShort as any} durationInFrames={v.spec.total} fps={30} width={1080} height={1920} defaultProps={{ spec: v.spec, words: v.words }} />
    ))}
  </>
);
