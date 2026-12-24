// One caption style for every video: big white uppercase words with a thick dark outline, 3 to 4 words at a time,
// the spoken word highlighted in yellow with a small pop. Sits at 64 % of the height (clear of the platform buttons).
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
type W = { w: string; s: number; e: number };
const chunks = (words: W[]) => {
  const out: W[][] = []; let cur: W[] = [];
  for (const w of words) {
    cur.push(w);
    const end = /[.!?]$/.test(w.w), comma = /[,;:]$/.test(w.w);
    if (cur.length >= 4 || end || (comma && cur.length >= 2)) { out.push(cur); cur = []; }
  }
  if (cur.length) out.push(cur);
  return out;
};
export const Captions: React.FC<{ words: W[] }> = ({ words }) => {
  const t = useCurrentFrame() / 30;
  const cs = React.useMemo(() => chunks(words), [words]);
  const c = cs.find((ch, i) => t >= ch[0].s - 0.05 && t < (cs[i + 1] ? cs[i + 1][0].s - 0.05 : ch[ch.length - 1].e + 0.5));
  if (!c) return null;
  return (
    <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 1330, pointerEvents: "none" }}>
      <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "6px 26px", maxWidth: 960, fontFamily: "'Arial Black', 'Helvetica Neue', Arial, sans-serif", fontWeight: 900, fontSize: Math.min(84, 1130 / Math.max(...c.map((w) => w.w.length))), lineHeight: 1.05, textTransform: "uppercase", textAlign: "center" }}>
        {c.map((w, i) => {
          const on = t >= w.s - 0.02 && t < w.e + 0.04, past = t >= w.e + 0.04;
          const pop = on ? 1 + 0.12 * Math.max(0, 1 - (t - w.s) * 8) : 1;
          return (
            <span key={i} style={{ color: on ? "#ffd23f" : "#ffffff", opacity: t < w.s - 0.02 ? 0.55 : 1, transform: `scale(${pop})`, display: "inline-block",
              WebkitTextStroke: "14px #1a1020", paintOrder: "stroke fill", textShadow: "0 6px 0 #1a1020", filter: past ? "none" : "none" }}>{w.w.replace(/^["']|["']$/g, "")}</span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
