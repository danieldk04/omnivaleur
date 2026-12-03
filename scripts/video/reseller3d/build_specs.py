"""build_specs.py: schrijft per video de shotlijst (camera, poppetjes, schermen, effecten) als JSON voor de Remotion-compositie.
Tijden in een shot zijn lokale seconden; tw(i, 'woord') geeft het moment waarop dat woord in shot i begint (uit de stem)."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
VOICE = os.path.expanduser('~/shorts-3d/reseller-short/voice')
OUT = os.path.expanduser('~/shorts-3d/src/videos/reseller/specs')
FPS = 30

def load(name):
    sh = json.load(open(f'{VOICE}/{name}.shots.json')); words = json.load(open(f'{VOICE}/{name}.words.json'))
    # emotietags ([sighs], [curious]) kwamen als woord in de ondertitels ("SERIOUS JAY SOLD"); 03-12-2026: eruit filteren
    lines = json.load(open(f'{HERE}/scripts.json'))[name]['lines']
    tags = [t.lower() for l in lines for t in re.findall(r'\[([^\]]+)\]', l)]
    keep = []
    for w in words:
        k = w['w'].lower().strip('.,!?')
        if tags and k == tags[0].split()[0]:
            tags[0] = ' '.join(tags[0].split()[1:]); tags = tags if tags[0] else tags[1:]; continue
        keep.append(w)
    words = keep
    out = []
    for w in words:
        t = w['w']
        t = re.sub(r'omnivaleur', 'Omnivaleur', t, flags=re.I) if t.lower().startswith('omnivaleur') else t
        out.append({'w': t, 's': w['s'], 'e': w['e']})
    ws = []; i = 0
    while i < len(out):
        if out[i]['w'].lower() == 'dot' and i + 1 < len(out) and out[i + 1]['w'].lower().startswith('com') and ws:
            ws[-1] = {'w': ws[-1]['w'].rstrip('.') + '.com' + ('.' if out[i + 1]['w'].endswith('.') else ''), 's': ws[-1]['s'], 'e': out[i + 1]['e']}; i += 2; continue
        ws.append(out[i]); i += 1
    return sh, ws

class B:
    def __init__(self, name, room):
        self.name = name; self.sh, self.words = load(name); self.room = room; self.shots = []; self.sfx = []
    def tw(self, i, sub, d=0.0):
        a = self.sh['shots'][i][0] / FPS; b = self.sh['shots'][i][1] / FPS
        for w in self.words:
            if a - 0.2 <= w['s'] < b and sub.lower() in w['w'].lower(): return round(max(0, w['s'] - a + d), 2)
        raise SystemExit(f'woord niet gevonden: {sub} in shot {i}')
    def dur(self, i): return (self.sh['shots'][i][1] - self.sh['shots'][i][0]) / FPS
    def shot(self, cam, cast=None, screens=None, fx=None, dof=None, kicks=None, light='day', sfx=None, sunAz=None):
        i = len(self.shots); a, b = self.sh['shots'][i]
        cast = cast or []; screens = screens or []
        if self.name.startswith('nl-'):
            for sc in screens:
                for _, st in sc['st']: st['nl'] = True
        cta = any(sc['st'][0][1].get('kind') == 'cta' for sc in screens)
        if cta:
            for sc in screens: sc.update(at=[0.75, 1.95, 0.3], w=1.4, h=2.1, yaw=-0.1, pxw=700)
            cam = [K([0.15, 1.5, 6.4], [0.15, 1.0, 0.3], 52, push=0.03)]
            for c in cast: c['x'] = -0.85; c['scale'] = 0.78
        else:
            dy = -0.65 if screens else -0.3
            for k in cam: k['look'][1] += dy
            if len(cast) >= 2 and not screens:
                for k in cam: k['fov'] += 12; k['pos'][2] += 1.0
            if (fx or []) and not screens:
                import math
                for k in cam:
                    d = [k['pos'][j] - k['look'][j] for j in range(3)]; L = math.sqrt(sum(v * v for v in d))
                    if L < 5.0 and L > 0: k['pos'] = [k['look'][j] + d[j] / L * 5.0 for j in range(3)]; k['look'][1] += 0.25
        if screens:
            for k in cam: k['push'] = min(k.get('push', 0.05), 0.02)
            if not cta and len(screens) == 1:
                for k in cam: k['look'][0] = 0.2; k['pos'][0] = 0.1; k['fov'] = max(k['fov'], 48)
                for sc in screens: sc['at'][0] = 0.66; sc['w'] *= 0.82; sc['h'] *= 0.82
                for c in cast: c['x'] = -0.42; c['scale'] = 0.8
        s = {'a': a, 'b': b, 'light': light, 'cam': cam, 'cast': cast, 'screens': screens, 'fx': fx or [], 'kicks': kicks or []}
        if dof: s['dof'] = dof
        if sunAz is not None: s['sunAz'] = sunAz
        self.shots.append(s)
        self.sfx.append([round(a / FPS, 2), 'whoosh'])
        for f in s['fx']:
            self.sfx.append([round(a / FPS + f['t'], 2), {'check': 'ding', 'coin': 'ding', 'cross': 'thud', 'exclaim': 'pop', 'question': 'pop', 'pill': 'pop', 'ping': 'ping', 'stars': 'pop', 'sweat': 'pop', 'burst': 'thud'}.get(f['kind'], 'pop')])
        for t in s['kicks']: self.sfx.append([round(a / FPS + t, 2), 'thud'])
        for sc in s['screens']:
            for t, _ in sc['st'][1:]: self.sfx.append([round(a / FPS + t, 2), 'tick'])
        for t, _ in [(x, 0) for x in (sfx or [])]: self.sfx.append([round(a / FPS + t, 2), 'pop'])
    def write(self):
        assert len(self.shots) == len(self.sh['shots']), (len(self.shots), len(self.sh['shots']))
        spec = {'name': self.name, 'total': self.sh['total'], 'room': self.room, 'shots': self.shots, 'sfx': sorted(self.sfx)}
        os.makedirs(OUT, exist_ok=True); json.dump({'spec': spec, 'words': self.words}, open(f'{OUT}/{self.name}.json', 'w'))
        print(self.name, len(self.shots), 'shots', self.sh['total'] / FPS, 's')

def K(pos, look, fov=40, roll=0, push=0.06, t=0, cut=False, dur=0.8):
    return {'t': t, 'pos': pos, 'look': look, 'fov': fov, 'roll': roll, 'push': push, 'cut': cut, 'dur': dur}
def P(i, x, z, ex=None, g=None, **kw):
    d = {'id': i, 'x': x, 'z': z};
    if ex: d['ex'] = ex
    if g: d['g'] = g
    d.update(kw); return d
def FX(t, kind, pos, size=0.6, dur=1.3, **kw):
    pos = list(pos)
    if kind in ('pill', 'stars', 'exclaim', 'question', 'sweat') and pos[1] > 2.0: pos[1] = round(2.0 + (pos[1] - 2.0) * 0.4, 2)  # hou labels in beeld
    return {'t': t, 'kind': kind, 'pos': pos, 'size': size, 'dur': dur, **kw}
def SCR(at, st, w=0.9, h=1.1, yaw=0, pitch=0, pxw=700): return {'at': at, 'w': w, 'h': h, 'yaw': yaw, 'pitch': pitch, 'st': st, 'pxw': pxw}
def SITES(states):
    names = ['Vinted', 'Marktplaats', '2dehands', 'eBay', 'Shopify']
    return [{'n': n, 's': s} for n, s in zip(names, states)]
YEL = '#e8c45a'

# ---------------------------------------------------------------- 1. double
def double():
    b = B('double', {'pal': 'a', 'rail': True, 'shelves': True, 'parcels': True, 'desk': True})
    J = lambda **k: P('jay', k.pop('x', 0), k.pop('z', 0.8), **k)
    b.shot([K([0.6, 2.3, 7.0], [0, 1.2, 0.2], 50, push=0.07), K([0.2, 1.5, 3.6], [0, 1.25, 0.8], 38, t=b.tw(0, 'twice', -0.3), dur=0.6)],
           [J(ex=[[0, 'neutral'], [b.tw(0, 'twice', -0.1), 'shock']], g=[[0, 'phone']], hop=[[b.tw(0, 'twice', -0.1), b.tw(0, 'twice', 0.4)]])],
           fx=[FX(b.tw(0, 'twice'), 'exclaim', [0.7, 2.35, 0.8], 0.5), FX(b.tw(0, 'afternoon', -0.1), 'pill', [0, 2.7, 0.8], 0.9, text='SOLD x2', bg='#e2453c')], kicks=[b.tw(0, 'twice')], dof={'c': 6, 'focus': [0, 1.3, 0.8]})
    sa = [[0, {'kind': 'ping', 'app': 'Vinted', 'l1': 'Item sold!', 'l2': 'Navy hoodie · €28', 'col': '#09b1ba'}]]
    sb = [[b.tw(1, 'Marktplaats', -0.2), {'kind': 'ping', 'app': 'Marktplaats', 'l1': 'Item sold!', 'l2': 'Navy hoodie · €28', 'col': '#f26b21'}]]
    sa[0][0] = b.tw(1, 'Vinted', -0.2)
    b.shot([K([0, 1.55, 4.6], [0, 1.4, 0.5], 50, push=0.04)],
           [J(ex=[[0, 'neutral'], [b.tw(1, 'Marktplaats'), 'smile']], g=[[0, 'phone']])],
           [SCR([-0.62, 1.6, 0.9], sa, 0.5, 0.88, 0.25), SCR([0.62, 1.6, 0.9], sb, 0.5, 0.88, -0.25)],
           [FX(b.tw(1, 'Vinted'), 'ping', [-0.62, 2.2, 0.9], 0.35, 0.9), FX(b.tw(1, 'Marktplaats'), 'ping', [0.62, 2.2, 0.9], 0.35, 0.9)], dof={'c': 8, 'focus': [0, 1.4, 0.8]})
    t3 = b.tw(2, 'dance')
    b.shot([K([-1.2, 1.2, 4.4], [0, 1.3, 0.6], 46, roll=-0.04, push=0.04), K([1.4, 1.0, 3.8], [0, 1.3, 0.6], 44, roll=0.05, t=t3 - 0.1, cut=True)],
           [J(ex=[[0, 'grin'], [t3, 'laugh']], g=[[0, 'cheer']], hop=[[0.3, b.dur(2)]])],
           fx=[FX(0.2, 'coin', [-0.9, 2.1, 0.8], 0.5), FX(0.6, 'coin', [0.9, 2.2, 0.8], 0.5), FX(t3, 'note', [0.8, 2.4, 0.8], 0.4, 1.4)], kicks=[0.25, 0.65], dof={'c': 0})
    tb = b.tw(3, 'Two')
    b.shot([K([0, 1.6, 6.4], [0, 1.3, 0.2], 50, push=0.05), K([0, 1.5, 4.8], [0, 1.3, 0.3], 44, t=b.tw(3, 'Two', -0.2), dur=0.5)],
           [J(ex=[[0, 'neutral'], [b.tw(3, 'One'), 'nervous']], g=[[0, 'shrug']]),
            P('buyerA', -4.6, 1.0, [[0, 'stern']], x1=-1.0, z1=0.7, mv=[tb - 0.2, tb + 0.9]), P('buyerB', 4.6, 1.0, [[0, 'stern']], x1=1.0, z1=0.7, mv=[tb - 0.2, tb + 0.9])],
           fx=[FX(b.tw(3, 'One'), 'question', [0, 2.5, 0.8], 0.45)], dof={'c': 0})
    b.shot([K([0.2, 1.5, 4.3], [0, 1.3, 0.5], 42, push=0.05)],
           [J(x=-0.2, ex=[[0, 'nervous'], [b.tw(4, 'sorry'), 'pained']], g=[[0, 'shrug']]), P('buyerA', -1.0, 0.7, [[0, 'smile']], g=[[0, 'cheer']], scale=0.85), P('buyerB', 1.0, 0.7, [[0, 'stern'], [b.tw(4, 'told'), 'pained']])],
           fx=[FX(b.tw(4, 'sorry', -0.1), 'sweat', [0.3, 2.35, 0.8], 0.35, 1.5)], dof={'c': 0})
    tr = b.tw(5, 'review')
    b.shot([K([1.0, 1.55, 3.0], [1.4, 1.5, 0.8], 36, roll=0.05, push=0.05)],
           [P('buyerB', 1.4, 0.8, [[0, 'stern']], g=[[0, 'phone']], scale=0.9), P('jay', -0.4, 0.8, [[0, 'pained']], scale=0.85)],
           fx=[FX(tr, 'stars', [1.4, 2.5, 0.8], 0.8, 2.2, n=1), FX(b.tw(5, 'Never'), 'pill', [1.3, 2.05, 0.9], 0.7, 1.8, text='NEVER AGAIN', bg='#e2453c')], kicks=[b.tw(5, 'Never')], dof={'c': 10, 'focus': [1.4, 1.5, 0.8]})
    t7 = b.tw(6, 'five')
    names = ['Vinted', 'Marktplaats', '2dehands', 'eBay', 'Shopify']; cols = ['#09b1ba', '#f26b21', '#e8963a', '#3f6fb5', '#5d7a3a']
    pos7 = [[-0.9, 2.3, 0.7], [0.9, 2.5, 0.7], [-1.0, 1.4, 0.9], [1.0, 1.5, 0.9], [0, 2.9, 0.7]]
    b.shot([K([0.3, 1.5, 5.4], [0, 1.4, 0.5], 46, push=0.06)],
           [J(ex=[[0, 'neutral'], [t7 - 0.8, 'dazed']], g=[[t7 - 0.6, 'head']])],
           fx=[FX(t7 - 0.2 + i * 0.28, 'pill', pos7[i], 0.55, 2.2, text=names[i], bg=cols[i]) for i in range(5)], dof={'c': 0})
    ll = lambda st, ban=None, bc=None: {'kind': 'listing', 'title': 'Navy hoodie, size M', 'price': '€28', 'hood': '#e8c45a', 'rows': SITES(st), 'banner': ban, 'bannerCol': bc}
    t8a, t8b = b.tw(7, 'sells'), b.tw(7, 'down')
    b.shot([K([-0.9, 1.55, 4.8], [0.4, 1.45, 0.4], 46, push=0.05), K([-0.3, 1.55, 4.6], [0.45, 1.45, 0.4], 46, t=t8a, dur=0.9)],
           [J(x=-0.9, ex=[[0, 'smile'], [t8a, 'grin']], g=[[0, 'point']])],
           [SCR([0.55, 1.5, 0.5], [[0, ll(['live'] * 5)], [t8a + 0.2, ll(['sold', 'live', 'live', 'live', 'live'], 'SOLD on Vinted', '#ffb400')], [t8b + 0.1, ll(['sold', 'removed', 'removed', 'removed', 'removed'], 'Removed everywhere else', '#3fbf6a')]], 0.95, 1.4, -0.15, pxw=760)],
           [FX(t8b + 0.2, 'check', [0.55, 2.4, 0.5], 0.5, 1.6)], dof={'c': 0})
    b.shot([K([0.3, 1.5, 4.2], [0, 1.3, 0.6], 42, push=0.05)],
           [J(x=0.5, ex=[[0, 'grin']], g=[[0, 'hold']], item=YEL), P('buyerA', -1.2, 0.9, [[0, 'laugh']], g=[[0, 'cheer']], hop=[[0.5, 1.5]])],
           fx=[FX(b.tw(8, 'happy'), 'check', [-1.2, 2.45, 0.9], 0.45, 1.6), FX(0.4, 'coin', [0.6, 2.4, 0.8], 0.4, 1.4)], dof={'c': 6, 'focus': [0, 1.3, 0.8]})
    b.shot([K([0.2, 1.6, 6.6], [0.2, 1.5, 0.3], 48, push=0.03)],
           [J(x=-1.1, ex=[[0, 'grin']], g=[[0, 'cheer']], hop=[[0.2, 3]])],
           [SCR([0.55, 1.55, 0.3], [[0, {'kind': 'cta', 'l1': 'omnivaleur.com', 'l2': '7 days free'}]], 1.0, 1.5, -0.1, pxw=700)], dof={'c': 0})
    b.write()

# ---------------------------------------------------------------- 2. price
def price():
    b = B('price', {'pal': 'b', 'rail': True, 'shelves': False, 'parcels': True, 'desk': True})
    Jd = lambda **k: P('jade', k.pop('x', 0), k.pop('z', 0.8), **k)
    b.shot([K([0.4, 2.2, 6.8], [0, 1.3, 0.2], 50, push=0.06), K([0.4, 1.5, 3.7], [0, 1.3, 0.8], 38, t=b.tw(0, 'four', -0.3), dur=0.7)],
           [Jd(ex=[[0, 'neutral'], [b.tw(0, 'sat'), 'nervous']], g=[[0, 'shrug']])],
           fx=[FX(b.tw(0, 'One'), 'pill', [-1.0, 2.7, 0.8], 0.8, 2.2, text='€15', bg='#3fbf6a'), FX(b.tw(0, 'other'), 'pill', [1.0, 2.7, 0.8], 0.8, 2.6, text='€80', bg='#e2453c')], dof={'c': 0})
    b.shot([K([-0.4, 1.5, 3.8], [0, 1.4, 0.8], 40, roll=0.04, push=0.06)],
           [Jd(ex=[[0, 'smile'], [b.tw(1, 'priced'), 'pained']], g=[[0, 'shrug']])],
           fx=[FX(0.2, 'pill', [-0.9, 2.55, 0.8], 0.8, 2.0, text='SOLD IN 4 MIN', bg='#3fbf6a'), FX(b.tw(1, 'low', -0.1), 'cross', [0.8, 2.4, 0.8], 0.5, 1.8)], kicks=[b.tw(1, 'low')], dof={'c': 8, 'focus': [0, 1.4, 0.8]})
    b.shot([K([0.2, 1.6, 5.2], [0, 1.4, 0.6], 44, push=0.05)],
           [Jd(x=-0.8, ex=[[0, 'neutral'], [b.tw(2, 'thirty'), 'shock']]), P('buyerC', 1.0, 0.8, [[0, 'smile'], [b.tw(2, 'thirty'), 'laugh']], g=[[0, 'phone']])],
           fx=[FX(b.tw(2, 'fifteen'), 'pill', [-0.8, 2.5, 0.8], 0.7, 1.3, text='€15', bg='#9aa0ab'), FX(b.tw(2, 'thirty'), 'pill', [1.0, 2.6, 0.8], 0.8, 1.8, text='€35', bg='#3fbf6a'), FX(b.tw(2, 'thirty', 0.1), 'coin', [1.0, 3.1, 0.8], 0.4, 1.5)], dof={'c': 0})
    b.shot([K([0.8, 1.2, 4.0], [0, 1.4, 0.5], 42, roll=-0.05, push=0.06)],
           [Jd(x=0, ex=[[0, 'neutral'], [b.tw(3, 'Nobody'), 'dazed']], g=[[0, 'shrug']])],
           fx=[FX(0.2, 'pill', [0, 2.65, 0.8], 0.8, 2.5, text='€80', bg='#e2453c'), FX(b.tw(3, 'Nobody'), 'pill', [0, 2.15, 0.9], 0.8, 2.0, text='0 MESSAGES', bg='#9aa0ab'), FX(b.tw(3, 'asked'), 'question', [-0.9, 2.3, 0.8], 0.4)], dof={'c': 0})
    b.shot([K([0, 1.5, 4.6], [0, 1.35, 0.7], 40, push=0.07)],
           [Jd(ex=[[0, 'neutral'], [b.tw(4, 'problem'), 'stern']], g=[[0, 'shrug']])],
           fx=[FX(b.tw(4, 'guesses') - 0.1, 'question', [-0.8, 2.4, 0.8], 0.45), FX(b.tw(4, 'guesses') + 0.2, 'question', [0.9, 2.3, 0.8], 0.4)], kicks=[b.tw(4, 'problem')], dof={'c': 8, 'focus': [0, 1.5, 0.8]})
    lst = lambda rows: {'kind': 'listing', 'title': 'Denim jacket, size L', 'price': '', 'hood': '#6d7fb0', 'rows': rows}
    t6a, t6b = b.tw(5, 'asking'), b.tw(5, 'sold')
    b.shot([K([-0.7, 1.55, 5.0], [0.35, 1.45, 0.4], 46, push=0.05)],
           [Jd(x=-0.8, ex=[[0, 'smile'], [t6b, 'grin']], g=[[0, 'point']])],
           [SCR([0.55, 1.5, 0.5], [[0, lst([])], [t6a, lst([{'n': 'Asking €80', 's': 'stale', 'x': 'NOT SOLD'}, {'n': 'Asking €65', 's': 'stale', 'x': 'NOT SOLD'}])], [t6b + 0.2, lst([{'n': 'Asking €80', 's': 'stale', 'x': 'NOT SOLD'}, {'n': 'Asking €65', 's': 'stale', 'x': 'NOT SOLD'}, {'n': 'SOLD for €38', 's': 'sold', 'x': '€38'}, {'n': 'SOLD for €41', 's': 'sold', 'x': '€41'}])]], 0.95, 1.4, -0.15, pxw=760)],
           [FX(t6b + 0.2, 'check', [0.55, 2.4, 0.5], 0.45, 1.6)], dof={'c': 0})
    cs = lambda n, prof=None: {'kind': 'calc', 'calc': [['Bought for', '€6.00'], ['Fees', '€2.40'], ['Postage', '€4.50'], ['You want to earn', '€12.00']][:n], 'profit': prof or '', 'sub': 'Price to list'}
    tc = [b.tw(6, 'cost'), b.tw(6, 'fees'), b.tw(6, 'postage'), b.tw(6, 'earn')]
    b.shot([K([-0.5, 1.5, 4.8], [0.4, 1.45, 0.4], 44, push=0.05)],
           [Jd(x=-0.8, ex=[[0, 'smile']], g=[[0, 'point']])],
           [SCR([0.55, 1.5, 0.5], [[tc[0] - 0.1, cs(1)], [tc[1] - 0.1, cs(2)], [tc[2] - 0.1, cs(3)], [tc[3] - 0.1, cs(4, '€24.90')]], 0.95, 1.4, -0.15, pxw=760)], dof={'c': 0})
    pc = lambda: {'kind': 'calc', 'calc': [['Bought for', '€6.00'], ['Fees', '€2.40'], ['Postage', '€4.50'], ['Listed at', '€24.90']], 'profit': '€12.00', 'sub': 'Your profit'}
    b.shot([K([-0.3, 1.55, 4.8], [0.4, 1.45, 0.5], 46, push=0.02)],
           [Jd(x=-0.7, ex=[[0, 'grin']], g=[[0, 'point']])],
           [SCR([0.5, 1.5, 0.5], [[0, pc()]], 0.95, 1.4, -0.1, pxw=760)], fx=[FX(b.tw(7, 'profit'), 'coin', [0.5, 2.5, 0.5], 0.45, 1.6)], dof={'c': 0})
    b.shot([K([0.6, 1.3, 4.2], [0, 1.3, 0.8], 42, roll=0.04, push=0.06)],
           [Jd(ex=[[0, 'grin'], [b.tw(8, 'stop'), 'laugh']], g=[[0, 'cheer']], hop=[[b.tw(8, 'stop'), b.dur(8)]])],
           fx=[FX(0.3, 'coin', [-0.9, 2.2, 0.8], 0.45), FX(0.7, 'coin', [0.9, 2.3, 0.8], 0.45), FX(b.tw(8, 'guessing'), 'check', [0, 2.8, 0.8], 0.5, 1.5)], dof={'c': 0})
    b.shot([K([0.2, 1.6, 6.6], [0.2, 1.5, 0.3], 48, push=0.03)],
           [Jd(x=-1.1, ex=[[0, 'grin']], g=[[0, 'point']])],
           [SCR([0.55, 1.55, 0.3], [[0, {'kind': 'cta', 'l1': 'Follow for tips', 'l2': 'one reseller tip every week'}]], 1.0, 1.5, -0.1, pxw=700)], dof={'c': 0})
    b.write()

# ---------------------------------------------------------------- 3. time
def timev():
    b = B('time', {'pal': 'c', 'rail': True, 'shelves': True, 'parcels': True, 'desk': True})
    Sm = lambda **k: P('sam', k.pop('x', 0), k.pop('z', 0.8), **k)
    names = ['Vinted', 'Marktplaats', '2dehands', 'eBay', 'Shopify']; cols = ['#09b1ba', '#f26b21', '#e8963a', '#3f6fb5', '#5d7a3a']
    pos = [[-1.0, 2.5, 0.7], [1.0, 2.7, 0.7], [-1.1, 1.5, 0.9], [1.1, 1.6, 0.9], [0, 3.0, 0.7]]
    b.shot([K([0.5, 2.0, 7.0], [0, 1.3, 0.2], 50, push=0.06), K([0.3, 1.5, 3.8], [0, 1.3, 0.8], 40, t=b.tw(0, 'Sunday', -0.5), dur=0.7)],
           [Sm(ex=[[0, 'smile'], [b.tw(0, 'Sunday'), 'nervous']], g=[[0, 'shrug']])],
           fx=[FX(b.tw(0, 'five') + i * 0.18, 'pill', pos[i], 0.5, 2.0, text=names[i], bg=cols[i]) for i in range(5)] + [FX(b.tw(0, 'Sunday'), 'pill', [0, 2.65, 0.8], 0.8, 2.0, text='SUNDAY', bg='#e8963a')], dof={'c': 0})
    pg = lambda title, ps: {'kind': 'progress', 'title': title, 'items': [{'n': n, 'p': p} for n, p in zip(['Title', 'Photos', 'Description'], ps)]}
    def site(i, title, ex):
        tt = [b.tw(i, 'title'), b.tw(i, 'photos'), b.tw(i, 'escription')]
        st = [[0, pg(title, [0, 0, 0])]]
        for k in range(3):
            for q in range(1, 5): st.append([tt[k] + q * 0.12, pg(title, [1 if j < k else (q / 4 if j == k else 0) for j in range(3)])])
            st.append([tt[k] + 0.6, pg(title, [1 if j <= k else 0 for j in range(3)])])
        st.sort(key=lambda x: x[0])
        return st
    for i, (title, ex) in enumerate([('Site 1: Vinted', 'neutral'), ('Site 2: Marktplaats', 'nervous'), ('Site 3: eBay', 'dazed')], start=1):
        b.shot([K([-0.6 + 0.3 * i, 1.5, 4.8], [0.35, 1.45, 0.4], 44, roll=0.02 * i, push=0.05)],
               [Sm(x=-0.9, ex=[[0, ex]], g=[[0, 'phone']] if i == 1 else [[0, 'shrug']])],
               [SCR([0.55, 1.5, 0.5], site(i, title, ex), 0.95, 1.1, -0.15, pxw=760)],
               fx=[FX(b.dur(i) - 1.6, 'sweat', [-0.7, 2.4, 0.8], 0.35, 1.5)] if i == 3 else [], dof={'c': 0})
    cs = lambda n, prof=None: {'kind': 'calc', 'title': 'Copy & paste time', 'calc': [['Items', '20'], ['Sites each', '5'], ['Minutes each', '4']][:n], 'profit': prof or '', 'sub': 'Total minutes'}
    tc = [b.tw(4, 'Twenty'), b.tw(4, 'five'), b.tw(4, 'four')]
    b.shot([K([-0.4, 1.5, 4.6], [0.4, 1.45, 0.4], 44, push=0.05)],
           [Sm(x=-0.9, ex=[[0, 'neutral'], [tc[2], 'nervous']], g=[[0, 'point']])],
           [SCR([0.55, 1.5, 0.5], [[tc[0] - 0.1, cs(1)], [tc[1] - 0.1, cs(2)], [tc[2] - 0.1, cs(3, '400')]], 0.95, 1.4, -0.15, pxw=760)], dof={'c': 0})
    b.shot([K([0, 1.5, 4.4], [0, 1.4, 0.7], 42, roll=-0.04, push=0.07)],
           [Sm(ex=[[0, 'stern'], [b.tw(5, 'seven'), 'shock']], g=[[b.tw(5, 'nearly'), 'head']])],
           fx=[FX(b.tw(5, 'nearly'), 'pill', [0, 2.7, 0.8], 1.0, 3.0, text='6 H 40 MIN', bg='#e2453c'), FX(b.tw(5, 'Of'), 'exclaim', [0.9, 2.3, 0.8], 0.45)], kicks=[b.tw(5, 'seven')], dof={'c': 8, 'focus': [0, 1.5, 0.8]})
    b.shot([K([0.5, 1.5, 4.2], [0, 1.3, 0.8], 40, push=0.05)],
           [Sm(ex=[[0, 'smile_closed'], [b.tw(6, 'never'), 'pained']], g=[[0, 'shrug']])], dof={'c': 6, 'focus': [0, 1.4, 0.8]})
    allp = lambda p: {'kind': 'progress', 'title': 'Listing everywhere', 'items': [{'n': n, 'p': p} for n in names]}
    t8 = b.tw(7, 'once')
    st8 = [[0, allp(0)]] + [[t8 + 0.3 + q * 0.18, allp(min(1, q / 6))] for q in range(0, 7)]
    b.shot([K([-0.6, 1.5, 4.8], [0.4, 1.45, 0.4], 46, push=0.05)],
           [Sm(x=-0.9, ex=[[0, 'smile'], [t8 + 0.4, 'grin']], g=[[0, 'point'], [t8 + 1.6, 'cheer']])],
           [SCR([0.55, 1.5, 0.5], st8, 0.95, 1.4, -0.15, pxw=760)], fx=[FX(t8 + 1.5, 'check', [0.55, 2.4, 0.5], 0.5, 1.6)], dof={'c': 0})
    b.shot([K([0.8, 1.2, 4.4], [0, 1.3, 0.8], 42, roll=0.04, push=0.05)],
           [Sm(ex=[[0, 'laugh']], g=[[0, 'cheer']], hop=[[0.3, b.dur(8)]])],
           fx=[FX(0.3, 'note', [-0.8, 2.3, 0.8], 0.4, 1.8), FX(0.8, 'note', [0.8, 2.5, 0.8], 0.4, 1.8)], light='golden', sunAz=30, dof={'c': 0})
    b.shot([K([0.2, 1.6, 6.6], [0.2, 1.5, 0.3], 48, push=0.03)],
           [Sm(x=-1.1, ex=[[0, 'grin']], g=[[0, 'point']])],
           [SCR([0.55, 1.55, 0.3], [[0, {'kind': 'cta', 'l1': 'Send this to a reseller', 'l2': 'omnivaleur.com'}]], 1.0, 1.5, -0.1, pxw=700)], dof={'c': 0})
    b.write()

# ---------------------------------------------------------------- 4. shelf
def shelf():
    b = B('shelf', {'pal': 'd', 'rail': True, 'shelves': True, 'parcels': True, 'desk': True})
    Mn = lambda **k: P('mina', k.pop('x', 0), k.pop('z', 0.8), **k)
    b.shot([K([0.3, 1.5, 3.4], [0, 1.4, 0.8], 36, push=0.05), K([0.2, 1.5, 4.4], [0, 1.3, 0.8], 42, t=b.tw(0, 'sitting', -0.4), dur=0.7)],
           [Mn(ex=[[0, 'smile'], [b.tw(0, 'How'), 'neutral']], g=[[0, 'point']])],
           fx=[FX(b.tw(0, 'How'), 'question', [0.9, 2.5, 0.8], 0.5, 2.5)], dof={'c': 8, 'focus': [0, 1.4, 0.8]})
    sx = 2.5
    b.shot([K([0.6, 1.5, 3.2], [2.2, 1.3, -1.8], 46, push=0.05), K([1.2, 1.6, 2.6], [2.6, 1.4, -1.9], 40, t=b.tw(1, 'counted', -0.3), dur=0.9)],
           [Mn(x=1.5, z=-0.6, ex=[[0, 'neutral'], [b.tw(1, 'counted'), 'smile']], g=[[0, 'point']], scale=0.85)],
           fx=[FX(b.tw(1, 'counted') + 0.1 + i * 0.5, 'pill', [2.6, 2.6 - 0.25 * i, -1.2], 0.35, 0.8, text=str(i + 1), bg='#12a594') for i in range(3)], dof={'c': 6, 'focus': [2.2, 1.3, -1.8]})
    stl = lambda n: {'kind': 'stale', 'sub': '41 items', 'rows': [{'n': 'Denim jacket', 'x': '94 days'}, {'n': 'Nike hoodie', 'x': '71 days'}, {'n': 'Leather boots', 'x': '66 days'}, {'n': 'Wool coat', 'x': '58 days'}, {'n': 'Vintage tee', 'x': '52 days'}][:n]}
    t3 = b.tw(2, 'months')
    b.shot([K([-0.5, 1.5, 4.8], [0.4, 1.45, 0.4], 44, push=0.05)],
           [Mn(x=-0.9, ex=[[0, 'shock'], [t3, 'pained']], g=[[0, 'shrug']])],
           [SCR([0.55, 1.5, 0.5], [[b.tw(2, 'online') - 0.4, stl(1)], [b.tw(2, 'online'), stl(2)], [b.tw(2, 'months', -0.2), stl(3)], [t3 + 0.2, stl(4)], [t3 + 0.5, stl(5)]], 0.95, 1.4, -0.15, pxw=760)],
           fx=[FX(0.2, 'pill', [-0.9, 2.65, 0.8], 0.7, 1.8, text='41 ITEMS', bg='#12a594')], dof={'c': 0})
    b.shot([K([0.6, 1.2, 4.3], [0, 1.3, 0.8], 42, roll=-0.04, push=0.06)],
           [Mn(ex=[[0, 'pained'], [b.tw(3, 'Doing'), 'dazed']], g=[[0, 'shrug']])],
           fx=[FX(0.2, 'pill', [0, 2.7, 0.8], 1.0, 3.0, text='€900', bg='#e2453c'), FX(0.4, 'coin', [-0.9, 2.2, 0.8], 0.4, 2.0, rise=-0.2), FX(0.8, 'coin', [0.9, 2.4, 0.8], 0.4, 2.0, rise=-0.2), FX(b.tw(3, 'Doing'), 'sweat', [0.8, 2.3, 0.8], 0.35, 1.5)], dof={'c': 0})
    b.shot([K([0, 1.5, 4.4], [0, 1.35, 0.7], 40, push=0.07)],
           [Mn(ex=[[0, 'neutral'], [b.tw(4, 'fix'), 'stern']], g=[[0, 'shrug']])],
           fx=[FX(b.tw(4, 'see'), 'question', [-0.8, 2.4, 0.8], 0.4), FX(b.tw(4, 'fix') - 0.1, 'cross', [0.9, 2.4, 0.8], 0.4, 1.4)], kicks=[b.tw(4, 'fix')], dof={'c': 8, 'focus': [0, 1.5, 0.8]})
    b.shot([K([0.4, 1.55, 5.0], [0, 1.4, 0.6], 44, push=0.05)],
           [Mn(ex=[[0, 'neutral'], [b.tw(5, 'Refresh'), 'smile'], [b.tw(5, 'let'), 'smile_closed']], g=[[0, 'shrug'], [b.tw(5, 'Refresh'), 'point']])],
           fx=[FX(b.tw(5, 'Lower'), 'pill', [-0.8, 2.7, 0.8], 0.8, 1.6, text='LOWER THE PRICE', bg='#4a90e2'), FX(b.tw(5, 'Refresh'), 'pill', [0.8, 2.4, 0.8], 0.8, 1.6, text='NEW PHOTOS', bg='#e8963a'), FX(b.tw(5, 'let'), 'pill', [0, 3.0, 0.8], 0.8, 1.6, text='LET IT GO', bg='#9aa0ab')], dof={'c': 0})
    st7 = {'kind': 'stale', 'sub': '7 items', 'rows': [{'n': 'Denim jacket', 'x': '94 days'}, {'n': 'Nike hoodie', 'x': '71 days'}, {'n': 'Leather boots', 'x': '66 days'}, {'n': 'Wool coat', 'x': '58 days'}, {'n': 'Vintage tee', 'x': '52 days'}]}
    b.shot([K([-0.6, 1.5, 4.8], [0.4, 1.45, 0.4], 46, push=0.05), K([-0.2, 1.55, 3.9], [0.45, 1.45, 0.4], 42, t=b.tw(6, 'list', -0.6), dur=0.9)],
           [Mn(x=-0.9, ex=[[0, 'smile'], [b.tw(6, 'one'), 'grin']], g=[[0, 'point']])],
           [SCR([0.55, 1.5, 0.5], [[0, st7]], 0.95, 1.4, -0.15, pxw=760)], fx=[FX(b.tw(6, 'one'), 'check', [0.55, 2.4, 0.5], 0.45, 1.6)], dof={'c': 0})
    b.shot([K([0.7, 1.2, 4.4], [0, 1.3, 0.8], 42, roll=0.04, push=0.05)],
           [Mn(x=-0.3, ex=[[0, 'laugh']], g=[[0, 'hold']], item='#c79a5b', hop=[[0.4, b.dur(7)]])],
           fx=[FX(0.4, 'check', [0.9, 2.3, 0.8], 0.45, 1.6), FX(0.9, 'coin', [-0.9, 2.3, 0.8], 0.4, 1.6)], dof={'c': 0})
    b.shot([K([0.3, 1.5, 4.0], [0, 1.3, 0.8], 40, push=0.05)],
           [Mn(ex=[[0, 'smile'], [b.tw(8, 'Sell'), 'grin']], g=[[0, 'point']])], light='golden', sunAz=30, dof={'c': 6, 'focus': [0, 1.4, 0.8]})
    b.shot([K([0.2, 1.6, 6.6], [0.2, 1.5, 0.3], 48, push=0.03)],
           [Mn(x=-1.1, ex=[[0, 'grin']], g=[[0, 'cheer']], hop=[[0.2, 3]])],
           [SCR([0.55, 1.55, 0.3], [[0, {'kind': 'cta', 'l1': 'List once. Sell everywhere.', 'l2': 'omnivaleur.com'}]], 1.0, 1.5, -0.1, pxw=700)], dof={'c': 0})
    b.write()

if __name__ == '__main__':
    todo = sys.argv[1:] or ['double', 'price', 'time', 'shelf']
    {'double': double, 'price': price, 'time': timev, 'shelf': shelf}.__getitem__
    for n in todo: {'double': double, 'price': price, 'time': timev, 'shelf': shelf}[n]()
