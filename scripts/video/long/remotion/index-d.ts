import { registerRoot, Composition } from "remotion"; import React from "react"; import { VD, total } from "./cancel";
const h = React.createElement;
registerRoot(() => h(React.Fragment, null, h(Composition, { id: "VD", component: VD, durationInFrames: total, fps: 30, width: 1920, height: 1080 } as any)));
