import { registerRoot, Composition } from "remotion"; import React from "react"; import { VC, total } from "./ship";
const h = React.createElement;
registerRoot(() => h(React.Fragment, null, h(Composition, { id: "VC", component: VC, durationInFrames: total, fps: 30, width: 1920, height: 1080 } as any)));
