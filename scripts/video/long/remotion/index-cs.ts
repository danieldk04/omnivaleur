import { registerRoot, Composition } from "remotion"; import React from "react"; import { SC1, SC2, C1len, C2len } from "./ship-short";
const h = React.createElement;
registerRoot(() => h(React.Fragment, null, ...[["SC1", SC1, C1len], ["SC2", SC2, C2len]].map(([id, c, n]: any) => h(Composition, { key: id, id, component: c, durationInFrames: n, fps: 30, width: 1080, height: 1920 } as any))));
