import { registerRoot, Composition } from "remotion"; import React from "react"; import { SD1, SD2, SE1, SE2, len } from "./kort";
const h = React.createElement, K: any = { SD1, SD2, SE1, SE2 };
registerRoot(() => h(React.Fragment, null, ...Object.keys(K).map((id) => h(Composition, { key: id, id, component: K[id], durationInFrames: (len as any)[id], fps: 30, width: 1080, height: 1920 } as any))));
