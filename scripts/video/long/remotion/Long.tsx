import React from "react";
import { AbsoluteFill } from "remotion";
import { PartA } from "./a"; import { PartB } from "./b"; import { PartC } from "./c";
export const Long: React.FC = () => <AbsoluteFill style={{ background: "#0b1024" }}><PartA /><PartB /><PartC /></AbsoluteFill>;
