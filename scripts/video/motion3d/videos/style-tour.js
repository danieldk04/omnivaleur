// Stijltour (01-12-2026): dezelfde korte scene in meerdere stijlen; de stijl komt uit de wrapper (tour-blocky/toon/real).
import { studio, laptopProp } from '../sets.js';
export async function build(K) {
  const { X, THREE, set, shot, actor, prop, label, orbit, pop, liveTex, endCard, coverTex, image } = K;
  const PI = Math.PI;
  set('s', (X, g) => { studio(X, g, { wall: '#f6c9a0', floor: '#efe0c8' }); X.box(g, [1.8, .1, 1.1], [1.6, .82, -2.7], '#d9b98a'); [[-.8, -.45], [.8, -.45], [-.8, .45], [.8, .45]].forEach(([a, b]) => X.box(g, [.1, .8, .1], [1.6 + a, .4, -2.7 + b], '#a47c48')); return { bg: '#f6c9a0' }; });
  const hero = actor({ skin: '#e0ac85', shirt: '#2f6fe0', pants: '#2a2f45', hairStyle: 'short', sleeves: true });
  const pTex = await image('assets/platforms-connected.webp');
  const lap = prop(laptopProp(X, null, 1));
  const m = lap.userData.screen.material; m.map = pTex; m.needsUpdate = true;
  const lbl = ['Vinted', 'Marktplaats', 'eBay', 'Your shop'].map((n, i) => label(n, { h: .5, bg: ['#09b1ba', '#2f6fe0', '#e53238', '#6b46c1'][i], fg: '#fff' }));
  shot(0, 's', orbit([1.6, 0, -2.2], 3.6, 1.9, .2, -.5, 48, 1.2), (lt, T, a) => {
    a.put(hero, [1.2, 0, -1.7], PI, 'type', lt, { sit: 1 }); a.at(lap, 1.6, .87, -2.7);
    lbl.forEach((l, i) => { a.at(l, 1.6, 1.95 + i * .36, -2.7); a.sc(l, pop(lt, .3 + i * .25, .3)); });
  }, { shake: .006 });
}
