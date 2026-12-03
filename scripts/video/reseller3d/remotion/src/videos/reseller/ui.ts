// Flat product screens drawn on canvases: listing with channel chips, margin calculator, posting progress, stale list,
// notification cards and the end card. One drawing function per kind, keyed by its JSON so each state is drawn once.
import * as THREE from "three";

export type Row = { n: string; s: string; x?: string };
export type Screen = {
  kind: "listing" | "calc" | "progress" | "stale" | "cta" | "ping" | "inbox";
  title?: string; price?: string; rows?: Row[]; banner?: string; bannerCol?: string; hood?: string;
  calc?: [string, string][]; profit?: string; items?: { n: string; p: number }[]; sub?: string; l1?: string; l2?: string; app?: string; col?: string; nl?: boolean;
};
// NL-video's (03-12-2026): sp.nl zet de vaste schermteksten in het Nederlands
const NLT: Record<string, string> = { now: "nu", "Margin calculator": "Margecalculator", "Stale stock": "Blijft liggen", "Posting to every site": "Overal plaatsen", "Your profit": "Jouw winst", "1 in stock": "1 op voorraad", LIVE: "ONLINE", SOLD: "VERKOCHT", REMOVED: "OFFLINE", PENDING: "BEZIG", POSTING: "BEZIG", STALE: "LIGT STIL", DONE: "KLAAR" };
let NLON = false;
const T = (s: string) => (NLON ? NLT[s] ?? s : s);
const INK = "#241726";
const TEAL = "#12a594";
const STATUS: Record<string, [string, string, string]> = {
  live: ["LIVE", "#3fbf6a", "#ffffff"], sold: ["SOLD", "#ffb400", INK], removed: ["REMOVED", "#9aa0ab", "#ffffff"], pending: ["PENDING", "#4a90e2", "#ffffff"],
  posting: ["POSTING", "#4a90e2", "#ffffff"], stale: ["STALE", "#f08a2c", "#ffffff"], done: ["DONE", "#3fbf6a", "#ffffff"], none: ["", "#e3e6ec", INK],
};
const rr = (g: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) => {
  g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
};
const card = (g: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, fill = "#ffffff", r = 22, lw = 5) => {
  rr(g, x, y, w, h, r); g.fillStyle = fill; g.fill(); g.lineWidth = lw; g.strokeStyle = INK; g.stroke();
};
const txt = (g: CanvasRenderingContext2D, s: string, x: number, y: number, size: number, col = INK, align: CanvasTextAlign = "left", w = "bold") => {
  g.font = `${w} ${size}px 'Helvetica Neue', Arial, sans-serif`; g.fillStyle = col; g.textAlign = align; g.textBaseline = "middle"; g.fillText(s, x, y);
};
const chip = (g: CanvasRenderingContext2D, st: string, x: number, y: number, h: number, extra?: string) => {
  const [label, bg, fg] = STATUS[st] ?? STATUS.none;
  const t = extra ?? T(label); if (!t) return;
  g.font = `bold ${h * 0.5}px 'Helvetica Neue', Arial, sans-serif`;
  const w = g.measureText(t).width + h * 0.9;
  card(g, x - w, y - h / 2, w, h, bg, h / 2, 4);
  txt(g, t, x - w / 2, y + 1, h * 0.5, fg, "center");
};
export const hoodie = (g: CanvasRenderingContext2D, cx: number, cy: number, s: number, col: string) => {
  g.save(); g.translate(cx, cy); g.scale(s, s); g.lineWidth = 6 / s; g.strokeStyle = INK; g.fillStyle = col; g.lineJoin = "round";
  g.beginPath(); g.moveTo(-60, -50); g.lineTo(-100, -20); g.lineTo(-92, 40); g.lineTo(-64, 30); g.lineTo(-64, 80); g.lineTo(64, 80); g.lineTo(64, 30); g.lineTo(92, 40); g.lineTo(100, -20); g.lineTo(60, -50);
  g.quadraticCurveTo(0, -20, -60, -50); g.closePath(); g.fill(); g.stroke();
  g.beginPath(); g.ellipse(0, -52, 40, 24, 0, 0, Math.PI * 2); g.fillStyle = "#00000022"; g.fill(); g.stroke();
  g.strokeStyle = "#ffffffcc"; g.lineWidth = 5 / s; g.beginPath(); g.moveTo(-14, -30); g.lineTo(-14, 6); g.moveTo(14, -30); g.lineTo(14, 6); g.stroke();
  g.restore();
};
const header = (g: CanvasRenderingContext2D, W: number, label = "Omnivaleur") => {
  g.fillStyle = TEAL; g.fillRect(0, 0, W, 86); g.fillStyle = INK; g.fillRect(0, 84, W, 5);
  txt(g, label, 36, 44, 44, "#ffffff");
  for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(W - 120 + i * 40, 44, 11, 0, 7); g.fillStyle = "#ffffffcc"; g.fill(); }
};

export const drawScreen = (g: CanvasRenderingContext2D, W: number, H: number, sp: Screen) => {
  NLON = !!sp.nl; g.fillStyle = "#f4f7fb"; g.fillRect(0, 0, W, H);
  if (sp.kind === "ping") {
    g.fillStyle = sp.col ?? "#09b1ba"; g.fillRect(0, 0, W, H);
    card(g, 24, H * 0.2, W - 48, H * 0.6, "#ffffff", 30, 6);
    g.beginPath(); g.arc(90, H * 0.2 + 80, 40, 0, 7); g.fillStyle = sp.col ?? "#09b1ba"; g.fill(); g.lineWidth = 5; g.strokeStyle = INK; g.stroke();
    txt(g, sp.app ?? "Vinted", 150, H * 0.2 + 70, 44, INK); txt(g, T("now"), W - 50, H * 0.2 + 70, 34, "#777", "right", "normal");
    txt(g, sp.l1 ?? "", 50, H * 0.2 + 175, 50, INK); txt(g, sp.l2 ?? "", 50, H * 0.2 + 250, 40, "#444", "left", "normal");
    return;
  }
  header(g, W);
  if (sp.kind === "cta") {
    g.fillStyle = TEAL; g.fillRect(0, 89, W, H); hoodie(g, W / 2, H * 0.38, W / 420, "#ffd23f");
    const fit = (t: string, size: number) => { g.font = `bold ${size}px 'Helvetica Neue', Arial, sans-serif`; const w = g.measureText(t).width; return w > W * 0.88 ? size * (W * 0.88) / w : size; };
    const l1 = sp.l1 ?? "omnivaleur.com", l2 = sp.l2 ?? "";
    txt(g, l1, W / 2, H * 0.68, fit(l1, W / 11), "#ffffff", "center");
    txt(g, l2, W / 2, H * 0.8, fit(l2, W / 17), "#e8fffb", "center");
    return;
  }
  if (sp.kind === "listing") {
    card(g, 30, 118, W - 60, 230, "#ffffff"); hoodie(g, 150, 235, 0.95, sp.hood ?? "#2f4a8a");
    txt(g, sp.title ?? "Navy hoodie, size M", 290, 175, 38); txt(g, sp.price ?? "€28", 290, 240, 54, TEAL);
    txt(g, T("1 in stock"), 290, 305, 30, "#666", "left", "normal");
    if (sp.banner) { card(g, 30, 372, W - 60, 76, sp.bannerCol ?? "#ffb400", 18, 5); txt(g, sp.banner, W / 2, 411, 36, INK, "center"); }
    const rows = sp.rows ?? []; const top = sp.banner ? 470 : 380, rh = Math.min(104, (H - top - 20) / Math.max(1, rows.length));
    rows.forEach((r, i) => { const y = top + i * rh; card(g, 30, y, W - 60, rh - 14, "#ffffff", 16, 4); txt(g, r.n, 60, y + rh / 2 - 7, 36); chip(g, r.s, W - 56, y + rh / 2 - 7, 50, r.x); });
    return;
  }
  if (sp.kind === "calc") {
    txt(g, sp.title ?? T("Margin calculator"), 36, 150, 42, INK);
    const rows = sp.calc ?? []; const rh = 92;
    rows.forEach(([a, b], i) => { const y = 190 + i * rh; card(g, 30, y, W - 60, rh - 12, "#ffffff", 16, 4); txt(g, a, 60, y + 40, 36, "#444", "left", "normal"); txt(g, b, W - 60, y + 40, 40, INK, "right"); });
    const y = 190 + rows.length * rh + 10;
    card(g, 30, y, W - 60, 150, "#3fbf6a", 22, 6); txt(g, sp.sub ?? T("Your profit"), 60, y + 45, 34, "#ffffff", "left", "normal"); txt(g, sp.profit ?? "", W / 2, y + 100, 74, "#ffffff", "center");
    return;
  }
  if (sp.kind === "progress") {
    txt(g, sp.title ?? T("Posting to every site"), 36, 150, 40, INK);
    (sp.items ?? []).forEach((it, i) => {
      const y = 190 + i * 112; card(g, 30, y, W - 60, 98, "#ffffff", 16, 4); txt(g, it.n, 60, y + 32, 34);
      rr(g, 60, y + 58, W - 280, 20, 10); g.fillStyle = "#e3e6ec"; g.fill();
      rr(g, 60, y + 58, Math.max(20, (W - 280) * it.p), 20, 10); g.fillStyle = it.p >= 1 ? "#3fbf6a" : "#4a90e2"; g.fill();
      chip(g, it.p >= 1 ? "done" : "posting", W - 56, y + 49, 46);
    });
    return;
  }
  if (sp.kind === "stale") {
    txt(g, T("Stale stock"), 36, 150, 42); txt(g, sp.sub ?? "", W - 36, 150, 38, "#f08a2c", "right");
    (sp.rows ?? []).forEach((r, i) => { const y = 190 + i * 100; card(g, 30, y, W - 60, 88, "#ffffff", 16, 4); txt(g, r.n, 60, y + 44, 34); chip(g, "stale", W - 56, y + 44, 46, r.x); });
    return;
  }
};

const cache = new Map<string, THREE.CanvasTexture>();
export const screenTex = (sp: Screen, W: number, H: number) => {
  const k = `${W}x${H}|${JSON.stringify(sp)}`; let t = cache.get(k);
  if (!t) {
    const cv = document.createElement("canvas"); cv.width = W; cv.height = H;
    const g = cv.getContext("2d")!; drawScreen(g, W, H, sp);
    // bezel
    g.lineWidth = 16; g.strokeStyle = INK; g.strokeRect(0, 0, W, H);
    t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; cache.set(k, t);
  }
  return t;
};
