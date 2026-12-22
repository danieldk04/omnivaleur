import { registerRoot, Composition } from "remotion"; import React from "react"; import { Long } from "./Long"; import { Thumb } from "./Thumb"; import { total } from "./kit";
import { P1, P2, P3, proefTotal } from "./proef";
const h = React.createElement;
registerRoot(() => h(React.Fragment, null, h(Composition, { id: "Long", component: Long, durationInFrames: total, fps: 30, width: 1920, height: 1080 } as any), ...[P1, P2, P3].map((c, i) => h(Composition, { key: i, id: "P" + (i + 1), component: c, durationInFrames: proefTotal, fps: 30, width: 1920, height: 1080 } as any)), h(Composition, { id: "Thumb", component: Thumb, durationInFrames: 1, fps: 30, width: 1280, height: 720 } as any)));
