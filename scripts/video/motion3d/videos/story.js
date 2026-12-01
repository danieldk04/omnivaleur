// Generieke korte verhaalscene (01-12-2026): beats op woorden, één bureau, wisselende camera. Stijl en kleuren komen uit de wrapper.
import { studio, laptopProp } from '../sets.js';
export const makeStory = cfg => async function build(K) {
  const { X, THREE, set, shot, actor, prop, label, stamp, orbit, dolly, stat, pop, cue, endCard, image, words } = K;
  const PI = Math.PI;
  const th = cfg.theme || {};
  set('s', (X, g) => { studio(X, g, { wall: th.wall || '#f6c9a0', floor: th.floor || '#efe0c8' }); X.box(g, [1.8, .1, 1.1], [1.6, .82, -2.7], th.desk || '#d9b98a'); [[-.8, -.45], [.8, -.45], [-.8, .45], [.8, .45]].forEach(([a, b]) => X.box(g, [.1, .8, .1], [1.6 + a, .4, -2.7 + b], '#a47c48')); return { bg: th.wall || '#f6c9a0' }; });
  const hero = actor({ skin: th.skin || '#e0ac85', shirt: th.shirt || '#2f6fe0', pants: '#2a2f45', hairStyle: th.hair || 'short', sleeves: true });
  const pTex = await image('assets/platforms-connected.webp'), dTex = await image('assets/items-crosslisted.webp');
  const lap = prop(laptopProp(X, null, 1)); const scr = t => { const m = lap.userData.screen.material; m.map = t; m.needsUpdate = true; };
  const chan = ['Vinted', 'Marktplaats', 'eBay', 'Your shop'].map((n, i) => label(n, { h: .36, bg: ['#09b1ba', '#2f6fe0', '#e53238', '#6b46c1'][i], fg: '#fff' }));
  const ok = ['Vinted ✓', 'Marktplaats ✓', 'eBay ✓', 'Your shop ✓'].map(n => label(n, { h: .36, bg: '#1faa6b', fg: '#fff' }));
  const bigs = {}; (cfg.bigs || []).forEach(([k, text, bg, fg]) => { bigs[k] = label(text, { h: .6, bg: bg || '#0a1936', fg: fg || '#fff' }); });
  const sold = [stamp('SOLD', '#e53935', { h: .55 }), stamp('SOLD', '#e53935', { h: .55 })];
  const CAMS = [
    orbit([1.6, 0, -2.2], 3.6, 1.9, .2, -.5, 48, 1.2),
    dolly([4.6, 2.0, 6.2], [3.2, 1.7, 3.6], [1, 1.2, -2.2], [1.2, 1.2, -2.2], 50, 0, 0),
    dolly([2.9, 1.85, -.3], [2.5, 1.7, -.8], [1.6, 1.2, -2.7], [1.6, 1.2, -2.7], 44, 4, 0),
    dolly([1.5, 1.25, -1.4], [1.6, 1.2, -1.9], [1.6, 1.15, -2.7], [1.6, 1.15, -2.7], 38, 0, 0),
    stat([1.2, 1.65, 1.5], [1.2, 1.4, -1.5], 42, 0),
  ];
  const idx = re => { const i = words.findIndex(w => new RegExp(re, 'i').test(w.w)); if (i < 0) throw new Error('anker ' + re); return i; };
  cfg.beats.forEach(([re, type, arg], n) => {
    const s = Math.max(0, words[idx(re)].s - .05), cam = CAMS[(cfg.camOffset || 0) + n < 0 ? 0 : ((cfg.camOffset || 0) + n) % 4];
    const sit = (lt, a) => { a.put(hero, [1.2, 0, -1.7], PI, 'type', lt, { sit: 1 }); a.at(lap, 1.6, .87, -2.7); };
    if (type === 'desk') shot(s, 's', cam, (lt, T, a) => { sit(lt, a); scr(arg === 'dash' ? dTex : pTex); }, { shake: .006 });
    else if (type === 'labels') shot(s, 's', cam, (lt, T, a) => { sit(lt, a); scr(pTex); (arg === 'ok' ? ok : chan).forEach((l, i) => { a.at(l, 1.6, 1.95 + i * .3, -2.7); a.sc(l, pop(lt, .15 + i * .22, .3)); }); }, { shake: .006 });
    else if (type === 'big') shot(s, 's', cam, (lt, T, a) => { sit(lt, a); scr(pTex); a.at(bigs[arg], 1.6, 2.2, -2.7); a.sc(bigs[arg], pop(lt, .1, .3)); cue(s, 'pop'); }, { shake: .006 });
    else if (type === 'sold') shot(s, 's', CAMS[4], (lt, T, a) => { a.put(hero, [1.2, 0, -1.2], 0, 'panic', lt); sold.forEach((st, i) => { a.at(st, .4 + i * 1.6, 2.1 + i * .2, -1.2); a.sc(st, pop(lt, .1 + i * .35, .3)); }); }, { shake: .01 });
    else if (type === 'react') shot(s, 's', CAMS[4], (lt, T, a) => { a.put(hero, [1.2, 0, -1.2], 0, arg || 'cheer', lt); if (arg === 'cheer') ok.forEach((l, i) => { a.at(l, 1.2, 2.55 + i * .3, -1.2); a.sc(l, pop(lt, .1 + i * .15, .25)); }); }, { shake: .01 });
  });
  const last = words.length - 3; endCard(Math.max(0, words[last].s - .1)); cue(words[last].s, 'pop');
};
