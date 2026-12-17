"""dsl.py: automatische regie voor snelle beats. Elke beat: text, who, set, cam, cast, props, fx, txt. Alles wat niet gegeven is erft van de vorige beat."""
from build import cam
import copy
CAMS = {
    'close': lambda cx, cz, mx: (cam([cx + 0.15, 1.6, 3.7], [cx, 1.55, cz], 34), cam([cx + 0.05, 1.6, 3.3], [cx, 1.55, cz], 32)),
    'med': lambda cx, cz, mx: (cam([cx * 0.5, 1.5, 5.4], [cx, 1.3, cz], 42), cam([cx * 0.5, 1.5, 4.8], [cx, 1.35, cz], 40)),
    'wide': lambda cx, cz, mx: (cam([0, 1.9, 8.2], [0, 1.2, 0], 48), cam([0, 1.8, 7.4], [0, 1.2, 0], 46)),
    'two': lambda cx, cz, mx: (cam([mx, 1.6, 7.0], [mx, 1.3, 0.2], 40), cam([mx, 1.6, 6.3], [mx, 1.35, 0.2], 38)),
    'low': lambda cx, cz, mx: (cam([cx, 0.5, 4.4], [cx, 1.5, cz], 46), cam([cx, 0.7, 3.8], [cx, 1.6, cz], 42)),
    'high': lambda cx, cz, mx: (cam([mx, 4.6, 7.4], [mx, 0.7, 0.2], 42), cam([mx, 4.0, 6.6], [mx, 0.8, 0.2], 40)),
    'far': lambda cx, cz, mx: (cam([0, 2.8, 12.0], [0, 1.2, 0], 50), cam([0, 2.6, 10.6], [0, 1.2, 0], 48)),
}
CYCLE1 = ['med', 'close', 'med', 'low']; CYCLE2 = ['two', 'close', 'two', 'med']


def auto(V, L, S, total):
    S.hook = V.get('hook') and dict(text=V['hook'], s=0.0, e=3.0)
    if V.get('end'): S.end = dict(text=V['end'], s=total - 2.4)
    defs = V['chars']; beats = [x.b for x in L if x]; l = [x for x in L if x]
    for cid, (look, voice) in defs.items(): S.char(cid, look, -6.0, 0.4, 0.0, set='void', voice=voice)
    starts = [0.0] + [max(0.0, x.s - 0.05) for x in l[1:]] + [total]
    prev = dict(set='room', cast=[], cam=None); ci = 0; pid = 0; state = {k: dict(sc=1.0, lift=0.0) for k in defs}
    for i, (b, x) in enumerate(zip(beats, l)):
        s0, s1 = starts[i], starts[i + 1]
        st = b.get('set', prev['set']); cast = b.get('cast', prev['cast'] if st == prev['set'] else []); cast = copy.deepcopy(cast)
        if st != prev['set'] and i: S.fx(s0, 'whoosh', 0.5)
        for k in defs:
            if not any(c['c'] == k for c in cast): S.tr(k, 'at', s0, s1, set='void', x=0, z=0, ry=0)
        n = len(cast); xs = [c.get('x', 0) for c in cast]; mx = sum(xs) / n if n else 0
        for c in cast:
            c.setdefault('x', 0); c.setdefault('z', 0.4); c.setdefault('pose', 'hold_low' if c.get('hold') else 'idle'); c.setdefault('e', 'neutral')
            if 'ry' not in c: c['ry'] = (0.45 if c['x'] < mx else -0.45) if n > 1 else 0.2 * (-1 if c['x'] > 0 else 1)
            mv = c.get('mv')
            S.tr(c['c'], 'at', s0, s1, set=st, x=(mv[0] if mv else c['x']), z=(mv[1] if mv else c['z']), ry=c['ry'])
            if mv: S.tr(c['c'], 'move', s0, min(s1, s0 + c.get('mt', 0.9)), x0=mv[0], z0=mv[1], x1=c['x'], z1=c['z'], ryEnd=c['ry'])
            S.tr(c['c'], 'pose', s0, s1, name=c['pose']); S.tr(c['c'], 'expr', s0, s1, name=c['e'])
            a = c.get('a')
            if a == 'hop': S.tr(c['c'], 'hop', s0 + 0.05, s1, n=2, h=0.2)
            if a == 'shake': S.tr(c['c'], 'shake', s0, s1, amp=0.03)
            if a == 'spin': S.tr(c['c'], 'spin', s0, s1, turns=1)
            stt = state[c['c']]; tgt = dict(swell=1.8, tiny=0.45).get(a, c.get('sc', 1.0)); lf = 1.8 if a == 'lift' else c.get('lift', 0.0)
            S.tr(c['c'], 'scale', s0, s1 if a == 'swell' else s0 + 0.2, a=stt['sc'], b=tgt, **({'wobble': True} if a == 'swell' else {}))
            S.tr(c['c'], 'lift', s0, s0 + 0.5, a=stt['lift'], b=lf); stt['sc'] = tgt; stt['lift'] = lf
            if c.get('hold'):
                S.tr(c['c'], 'hold', s0, s1, item=c['hold'])
                pidn = f'h{i}_{c["c"]}'; S.prop(pidn, c['hold'], [0, 0, 0], set=st, color=c.get('hold_color'), scale=c.get('hold_scale', 0.9)); S.tr(pidn, 'show', s0, s1); S.tr(pidn, 'hold', s0, s1, who=c['c'])
        for p in b.get('props', []):
            pid += 1; nm = f'p{pid}'; S.prop(nm, p['kind'], p.get('pos', [0, 0, 0]), set=st, color=p.get('color'), scale=p.get('scale', 1))
            until = p.get('until', s1) if not p.get('stay') else total + 3
            S.tr(nm, 'show', s0 + p.get('dt', 0), until); S.tr(nm, 'scale', s0 + p.get('dt', 0), s0 + p.get('dt', 0) + 0.2, a=0.01, b=p.get('scale', 1))
            if p.get('move'): S.tr(nm, 'move', s0 + p.get('dt', 0), s0 + p.get('dt', 0) + p.get('mt', 0.8), a=p['pos'], b=p['move'], arc=p.get('arc', 0))
            if p.get('fx'): S.fx(s0 + p.get('dt', 0), p['fx'], 0.6)
        cs = b.get('cam') or (((CYCLE2 if n > 1 else CYCLE1)[ci % 4]) if n else 'wide')
        ci += 1
        names = cs.split('>') if isinstance(cs, str) else [cs]
        cx = xs[0] if n else 0; cz = cast[0]['z'] if n else 0
        # spreker in beeld als er meer personages zijn
        if n > 1 and b['who'] != 'narr':
            for c in cast:
                if c['c'] == b['who'] or defs[c['c']][1] == b['who']: cx, cz = c['x'], c['z']
        shots = []
        if s1 - s0 > 1.9 and len(names) == 1: shots = [(s0, (s0 + s1) / 2, names[0]), ((s0 + s1) / 2, s1, ('two' if n > 1 else 'med') if names[0] == 'close' else 'close')]
        elif len(names) == 2: shots = [(s0, (s0 + s1) / 2, names[0]), ((s0 + s1) / 2, s1, names[1])]
        else: shots = [(s0, s1, names[0])]
        for a0, a1, nm in shots:
            fr, to = CAMS[nm](cx, cz, mx); S.shot(a0, a1, st, fr, to, shake=([[a0 + 0.05, 0.35, 0.04]] if b.get('shake') else None))
        for f in b.get('fx', []):
            k, dt = (f, 0.05) if isinstance(f, str) else f; S.fx(s0 + dt, k, 0.8)
        if b.get('phone'): S.phones.append(dict(screen=b['phone'], s=round(s0, 3), e=round(s1, 3)))
        if b.get('txt'):
            tt = b['txt']; S.text(tt[0], s0 + 0.1, s1 + 0.1, bg=tt[1] if len(tt) > 1 else '#e2453c', fg=tt[2] if len(tt) > 2 else '#fff', size=tt[3] if len(tt) > 3 else 84, y=tt[4] if len(tt) > 4 else 420)
        prev = dict(set=st, cast=[dict(c, **({'a': None, 'mv': None, 'hold': None})) for c in cast])
