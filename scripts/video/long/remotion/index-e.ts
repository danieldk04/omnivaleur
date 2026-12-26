import { registerRoot, Composition } from "remotion"; import React from "react"; import { VE, total } from "./time";
const h = React.createElement;
registerRoot(() => h(React.Fragment, null, h(Composition, { id: "VE", component: VE, durationInFrames: total, fps: 30, width: 1920, height: 1080 } as any)));
