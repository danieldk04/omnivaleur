"""week_specs.py: shotlijsten met meerdere plekken per video (week 50, 08-12-2026). python3 week_specs.py [namen...]
Posities zijn per plek lokaal (zoals de kamer); `at='street'` verschuift camera, poppetjes, schermen en effecten naar die plek."""
import sys
from build_specs import B, K, P, FX, SCR, SITES

PLACES = {'room': 0, 'street': 60, 'parcel': 120, 'market': 180, 'bedroom': -60, 'kitchen': -120, 'park': -180, 'wall': 240, 'closed': 300, 'kringloop': 360}


class W(B):
    def go(self, at, cam, cast=None, screens=None, fx=None, **kw):
        self.shot(cam, cast, screens, fx, **kw)
        if at != 'room' and at not in self.room['places']: self.room['places'].append(at)
        s, dx = self.shots[-1], PLACES[at]
        for k in s['cam']:
            k['pos'] = [k['pos'][0] + dx, k['pos'][1], k['pos'][2]]; k['look'] = [k['look'][0] + dx, k['look'][1], k['look'][2]]
        for c in s['cast']:
            c['x'] += dx
            if 'x1' in c: c['x1'] += dx
        for sc in s['screens']: sc['at'] = [sc['at'][0] + dx, sc['at'][1], sc['at'][2]]
        for f in s['fx']: f['pos'] = [f['pos'][0] + dx, f['pos'][1], f['pos'][2]]
        if s.get('dof', {}).get('focus'): f = s['dof']['focus']; s['dof'] = dict(s['dof'], focus=[f[0] + dx, f[1], f[2]])


def mk(name, pal, places):
    return W(name, {'pal': pal, 'rail': True, 'shelves': True, 'parcels': True, 'desk': True, 'places': places})


def wide(x=0, y=1.9, z=6.6, fov=48, **kw): return K([x, y, z], [0, 1.3, 0], fov, **kw)
def mid(x=0, z=5.0, y=1.55, fov=42, lx=0, **kw): return K([x, y, z], [lx, 1.35, 0.5], fov, **kw)
def close(x=0, z=3.7, y=1.55, fov=38, lx=0, **kw): return K([x, y, z], [lx, 1.5, 0.8], fov, **kw)
END = lambda l1, l2: SCR([0.55, 1.55, 0.3], [[0, {'kind': 'cta', 'l1': l1, 'l2': l2}]], 1.0, 1.5, -0.1, pxw=700)
RED, GRN, GRY, ORA, TEAL = '#e2453c', '#3fbf6a', '#9aa0ab', '#e8963a', '#12a594'
LEATHER = '#7a4a2c'


def jacket():
    b = mk('jacket', 'a', ['market', 'street', 'park'])
    t = b.tw(0, 'Done', -0.2)
    b.go('market', [wide(0.5), mid(0.2, 4.8, t=b.tw(0, 'market', -0.2), dur=0.7)],
         [P('mina', -0.7, 0.9, [[0, 'smile'], [t, 'grin']], [[0, 'hold'], [b.tw(0, 'Cash', -0.1), 'cheer']], item=LEATHER),
          P('buyerC', 2.6, 0.7, [[0, 'smile']], x1=0.8, z1=0.8, mv=[0.1, 1.3])],
         fx=[FX(b.tw(0, 'Cash'), 'coin', [-0.7, 2.4, 0.9], 0.5, 1.6)])
    tz = b.tw(1, 'buzzed', -0.1)
    b.go('street', [mid(-0.6, 5.6), mid(0.3, 4.6, t=tz, dur=0.5)],
         [P('mina', -2.4, 1.0, [[0, 'smile_closed'], [tz, 'neutral']], [[0, 'phone']], x1=0, z1=1.0, mv=[0, tz])],
         fx=[FX(tz, 'ping', [0.5, 2.3, 1.0], 0.6, 1.0)], kicks=[tz])
    b.go('street', [mid(0.1, 4.8)],
         [P('mina', 0, 1.0, [[0, 'neutral'], [b.tw(2, 'same'), 'shock']], [[0, 'phone']], hop=[[b.tw(2, 'same'), b.tw(2, 'same') + 0.5]])],
         [SCR([0.6, 1.55, 0.9], [[0, {'kind': 'ping', 'app': 'Vinted', 'l1': 'Item sold!', 'l2': 'Leather jacket', 'col': '#09b1ba'}]], 0.66, 1.1, -0.2)])
    b.go('street', [mid(0.6, 5.6, 1.2, 46, roll=-0.05), mid(-0.9, 5.2, 1.3, 46, lx=-0.8, roll=0.04, t=0.5, dur=1.4)],
         [P('mina', 2.4, 1.0, [[0, 'pained']], x1=-2.0, z1=1.1, mv=[0, b.dur(3)])],
         fx=[FX(0.3, 'sweat', [1.4, 2.3, 1.0], 0.4, 1.2)])
    tg = b.tw(4, 'So', -0.1)
    b.go('market', [mid(0.2, 4.8), close(0.5, 4.0, t=tg, dur=0.5)],
         [P('mina', 2.5, 1.0, [[0, 'shock'], [tg, 'pained']], [[0, 'head']], x1=0.2, z1=1.0, mv=[0, 0.8])],
         fx=[FX(b.tw(4, 'gone'), 'question', [-0.8, 2.3, 0.6], 0.55, 1.5)])
    b.go('park', [mid(-0.5, 4.6, 1.4), close(0.2, 3.9, 1.4, t=b.tw(5, 'red', -0.4), dur=0.7)],
         [P('mina', 0.1, -0.55, [[0, 'pained'], [b.tw(5, 'red'), 'nervous']], sit=True, y=0.24)],
         fx=[FX(b.tw(5, 'cancelled'), 'cross', [0.9, 1.9, -0.4], 0.5, 1.5)])
    n = ['Vinted', 'Marktplaats', '2dehands']; cs = ['#09b1ba', '#f26b21', '#e8963a']; pos = [[-0.85, 2.3, 0.7], [0.85, 2.5, 0.7], [0.9, 1.5, 0.9]]
    b.go('room', [mid(0.4, 5.4, fov=46), close(-0.2, 4.2, t=b.tw(6, 'memory', -0.2), dur=0.6)],
         [P('mina', -0.2, 0.8, [[0, 'neutral'], [b.tw(6, 'memory'), 'dazed']], [[0, 'point'], [b.tw(6, 'memory'), 'head']])],
         fx=[FX(0.3 + i * 0.4, 'pill', pos[i], 0.55, 2.4, text=n[i], bg=cs[i]) for i in range(3)])
    t8, t9 = b.tw(7, 'sold', -0.1), b.tw(7, 'down', -0.1)
    ll = lambda st, ban=None, bc=None: {'kind': 'listing', 'title': 'Leather jacket, size M', 'price': '€45', 'hood': LEATHER, 'rows': SITES(st), 'banner': ban, 'bannerCol': bc}
    b.go('room', [K([-0.8, 1.55, 4.8], [0.4, 1.45, 0.4], 46)],
         [P('mina', -0.9, 0.8, [[0, 'smile'], [t9, 'grin']], [[0, 'point'], [t9 + 0.6, 'cheer']])],
         [SCR([0.55, 1.5, 0.5], [[0, ll(['live'] * 5)], [t8, ll(['sold', 'live', 'live', 'live', 'live'], 'Marked as sold', '#ffb400')], [t9, ll(['sold', 'removed', 'removed', 'removed', 'removed'], 'Removed everywhere else', GRN)]], 0.95, 1.4, -0.15, pxw=760)],
         fx=[FX(t9 + 0.2, 'check', [0.55, 2.4, 0.5], 0.5, 1.6)])
    b.go('room', [mid()], [P('mina', -1.1, 0.8, [[0, 'grin']], [[0, 'cheer']], hop=[[0.2, 3]])], [END('omnivaleur.com', '7 days free')])
    b.write()


def lowball():
    b = mk('lowball', 'd', ['street', 'kitchen'])
    t = b.tw(0, 'two', -0.1)
    b.go('room', [mid(0.1, 5.6, fov=46), mid(0.0, 4.9, t=t, dur=0.5)],
         [P('jay', -0.6, 0.8, [[0, 'neutral'], [t, 'shock']], [[0, 'phone']]), P('buyerB', 0.65, 0.8, [[0, 'smile']], [[0, 'point']])],
         fx=[FX(t, 'pill', [0.55, 2.25, 0.9], 1.0, 2.2, text='€2', bg=RED)])
    b.go('room', [close(-0.5, 4.4, lx=-0.2), mid(0.5, 5.2, t=b.tw(1, 'man', -0.2), dur=0.6)],
         [P('jay', -0.8, 0.8, [[0, 'stern'], [b.tw(1, 'price'), 'dazed']], [[0, 'shrug']]), P('buyerB', 0.85, 0.8, [[0, 'neutral'], [b.tw(1, 'last'), 'grin']], [[b.tw(1, 'man'), 'shrug']])],
         fx=[FX(b.tw(1, 'last'), 'question', [0.9, 2.4, 0.8], 0.55, 1.6)])
    b.go('kitchen', [mid(-0.4, 4.9), close(0.3, 4.2, t=b.tw(2, 'man', -0.2), dur=0.6)],
         [P('jay', -0.4, 0.7, [[0, 'stern'], [b.tw(2, 'three'), 'pained']], [[0, 'phone'], [b.tw(2, 'three'), 'head']])],
         fx=[FX(b.tw(2, 'thirty'), 'pill', [-0.9, 2.3, 0.8], 0.65, 1.2, text='€30', bg=GRN), FX(b.tw(2, 'three'), 'pill', [0.7, 2.3, 0.8], 0.65, 1.4, text='€3', bg=RED)], kicks=[b.tw(2, 'three')])
    b.go('street', [wide(0.8, 2.0, 6.8), mid(-0.2, 4.7, t=b.tw(3, 'door', -0.2), dur=0.7)],
         [P('buyerB', 3.0, 0.2, [[0, 'smile']], x1=-0.5, z1=-1.4, mv=[0, b.dur(3) - 0.2])])
    b.go('street', [close(0.1, 4.2), close(-0.4, 3.6, roll=0.05, t=b.tw(4, 'bag', -0.2), dur=0.5)],
         [P('buyerB', -0.1, 0.7, [[0, 'grin']], [[0, 'hold']], item='#c79a5b')],
         fx=[FX(b.tw(4, 'two'), 'coin', [0.8, 2.2, 0.9], 0.5, 1.6)])
    b.go('kitchen', [mid(-0.8, 5.0, lx=0.2), close(0.7, 3.9, lx=0.5, t=b.tw(5, 'card', -0.2), dur=0.7)],
         [P('jay', -1.8, 1.0, [[0, 'neutral'], [b.tw(5, 'card'), 'smile']], [[b.tw(5, 'card'), 'point']], x1=0.2, z1=0.4, mv=[0, b.tw(5, 'card')])])
    tn = b.tw(6, 'number', -0.1)
    b.go('kitchen', [close(0.2, 4.0)], [P('jay', -0.3, 0.8, [[0, 'smile']], [[0, 'hold']], item='#f7f1e6')],
         fx=[FX(tn, 'pill', [0.35, 2.15, 0.9], 0.95, 3.5, text='MIN €25', bg=TEAL)], kicks=[tn])
    tno = b.tw(7, 'no', -0.1)
    b.go('street', [mid(0.3, 5.4), mid(-0.2, 4.9, t=b.tw(7, 'debate', -0.2), dur=0.6)],
         [P('jay', -0.65, 0.8, [[0, 'smile_closed']], [[0, 'shrug'], [b.tw(7, 'debate'), 'point']]),
          P('buyerB', 0.6, 0.8, [[0, 'neutral'], [tno, 'dazed']], x1=3.2, z1=0.8, mv=[b.tw(7, 'essay'), b.dur(7)])],
         fx=[FX(tno, 'cross', [0.5, 2.25, 0.8], 0.55, 1.5)])
    b.go('room', [mid()], [P('jay', -1.1, 0.8, [[0, 'grin']], [[0, 'point']])], [END('Send this', 'to the friend who says yes too fast')])
    b.write()


def photo():
    b = mk('photo', 'b', ['bedroom', 'wall'])
    b.go('bedroom', [mid(-0.3, 5.2), close(0.2, 4.0, t=b.tw(0, 'hoodie', -0.3), dur=0.6)],
         [P('jade', -0.4, 0.7, [[0, 'nervous']], [[0, 'phone']])], fx=[FX(b.tw(0, 'nobody'), 'question', [0.7, 2.35, 0.8], 0.6, 1.8)])
    b.go('bedroom', [K([0.2, 2.2, 5.8], [0.1, 1.1, -1.0], 48), K([-0.2, 1.9, 5.0], [-0.1, 1.1, -0.8], 46, t=b.tw(1, 'lamp', -0.2), dur=0.8)],
         [P('jade', -0.5, 0.2, [[0, 'pained']], [[0, 'point']])], fx=[FX(b.tw(1, 'sock'), 'cross', [0.7, 1.8, -0.4], 0.6, 1.3)])
    th = b.tw(2, 'Hang', -0.2)
    b.go('wall', [wide(-0.8, 1.9, 6.4), mid(0.3, 5.0, t=th, dur=0.6)],
         [P('jade', -2.6, 0.6, [[0, 'grin']], [[0, 'hold'], [th + 0.3, 'point']], x1=-0.75, z1=-1.0, mv=[0, th], item='#2f4a8a')])
    tl = b.tw(3, 'close', -0.2)
    b.go('wall', [K([-0.2, 1.6, 4.4], [0.35, 1.4, -1.5], 46), K([0.45, 1.7, 1.9], [0.45, 1.6, -2.4], 38, t=tl, dur=0.8)],
         [P('jade', -0.1, -1.1, [[0, 'smile']], [[0, 'phone']])], fx=[FX(0.5, 'burst', [0.75, 1.7, -2.0], 0.9, 0.35), FX(tl + 0.7, 'check', [1.2, 2.1, -2.0], 0.45, 1.4)], kicks=[0.5])
    b.go('room', [mid()], [P('jade', -1.1, 0.8, [[0, 'grin']], [[0, 'cheer']], hop=[[0.2, 3]])], [END('Follow for tips', 'one reseller tip a week')])
    b.write()


def typing():
    b = mk('typing', 'c', ['bedroom', 'park'])
    t = b.tw(0, 'Eighty', -0.1)
    b.go('bedroom', [mid(-0.5, 5.2), close(0.2, 4.2, t=t, dur=0.4)],
         [P('jay', -0.4, 0.7, [[0, 'neutral'], [t, 'shock']], [[0, 'phone'], [t, 'head']])],
         fx=[FX(t, 'pill', [0.4, 2.3, 0.8], 0.9, 1.8, text='80 LISTINGS', bg=RED)], kicks=[t])
    b.go('bedroom', [K([-0.2, 1.7, 3.8], [0.9, 1.0, -0.7], 42), K([0.5, 1.5, 3.0], [1.0, 1.0, -0.7], 40, t=b.tw(1, 'midnight', -0.3), dur=0.8)],
         [P('jay', 0.9, -0.6, [[0, 'dazed'], [b.tw(1, 'midnight'), 'pained']], sit=True, y=0.18)],
         fx=[FX(b.tw(1, 'midnight'), 'pill', [0.3, 2.0, -0.5], 0.6, 1.5, text='00:04', bg='#4a4f7a')], light='golden', sunAz=30)
    b.go('room', [K([-0.8, 1.55, 4.8], [0.4, 1.45, 0.4], 46)],
         [P('jade', -0.9, 0.8, [[0, 'smile'], [b.tw(2, 'Omnivaleur'), 'grin']], [[0, 'point']])],
         [SCR([0.55, 1.5, 0.5], [[0, {'kind': 'progress', 'title': 'List once', 'items': [{'n': n, 'p': 0} for n in ['Vinted', 'Marktplaats', '2dehands', 'eBay']]}]] +
              [[b.tw(2, 'post', -0.3) + q * 0.16, {'kind': 'progress', 'title': 'List once', 'items': [{'n': n, 'p': min(1, max(0, q / 3 - i * 0.2))} for i, n in enumerate(['Vinted', 'Marktplaats', '2dehands', 'eBay'])]}] for q in range(1, 6)], 0.95, 1.2, -0.15, pxw=760)])
    b.go('park', [wide(-0.5, 1.9, 6.4), mid(0.6, 5.2, lx=0.5, t=0.4, dur=1.2)],
         [P('jade', -2.0, 0.9, [[0, 'smile_closed']], x1=1.2, z1=0.9, mv=[0, b.dur(3)])], 
         fx=[FX(0.4, 'note', [0.4, 2.4, 0.9], 0.4, 1.2)])
    b.go('park', [mid()], [P('jade', -1.1, 0.8, [[0, 'grin']], [[0, 'cheer']], hop=[[0.2, 3]])], [END('List once. Sell everywhere.', 'omnivaleur.com')])
    b.write()


def parcels():
    b = mk('parcels', 'a', ['street', 'parcel', 'closed'])
    t = b.tw(0, 'nine', -0.1)
    b.go('room', [wide(0.8, 2.0, 6.4), mid(0.6, 5.0, lx=0.4, t=t, dur=0.5)],
         [P('sam', -0.3, 0.8, [[0, 'neutral'], [t, 'shock']], [[0, 'head']])],
         fx=[FX(t, 'pill', [0.6, 2.35, 0.8], 0.85, 1.8, text='9 PARCELS', bg=ORA)])
    b.go('room', [K([0.6, 1.4, 4.2], [0.8, 0.9, 0.3], 44), close(0, 4.0, t=b.tw(1, 'labels', -0.4), dur=0.6)],
         [P('sam', 0.4, 0.9, [[0, 'nervous'], [b.tw(1, 'labels'), 'pained']], [[0, 'hold'], [b.tw(1, 'labels'), 'shrug']], item='#c79a5b')],
         fx=[FX(b.tw(1, 'labels'), 'question', [-0.5, 2.3, 0.9], 0.5, 1.4)])
    b.go('street', [mid(0.8, 5.4, 1.2, 46, roll=-0.05), mid(-0.6, 5.0, 1.3, 46, lx=-0.6, t=0.4, dur=1.2)],
         [P('sam', 2.4, 1.0, [[0, 'pained']], x1=-1.8, z1=1.0, mv=[0, b.dur(2)])], fx=[FX(0.3, 'sweat', [1.2, 2.3, 1.0], 0.4, 1.2)])
    tw_ = b.tw(3, 'Which', -0.1)
    b.go('street', [mid(-0.5, 5.0), close(0.2, 3.9, t=tw_, dur=0.5)],
         [P('sam', 0, 0.9, [[0, 'neutral'], [tw_, 'shock']], [[0, 'hold']], item='#c79a5b')],
         fx=[FX(tw_, 'question', [0.55, 2.3, 0.9], 0.55, 1.8), FX(tw_ + 0.3, 'question', [-0.55, 2.15, 0.9], 0.4, 1.5)])
    a, c = b.tw(4, 'Wrong', -0.1), b.tw(4, 'Also', -0.1)
    b.go('street', [K([0.5, 0.9, 4.4], [0, 1.1, 0.6], 44), K([-0.6, 1.9, 4.0], [0, 1.0, 0.7], 42, t=b.tw(4, 'another', -0.2), cut=True)],
         [P('sam', 0, 0.8, [[0, 'nervous'], [a, 'pained'], [c, 'dazed']], [[0, 'hold'], [a, 'shrug'], [b.tw(4, 'another'), 'hold'], [c, 'head']], item='#e2453c')],
         fx=[FX(a, 'cross', [0.8, 2.1, 0.8], 0.5, 1.0), FX(c, 'cross', [-0.8, 2.1, 0.8], 0.5, 1.2)])
    b.go('closed', [wide(1.0, 2.0, 6.8), mid(0.4, 5.2, t=b.tw(5, 'front', -0.2), dur=0.6)],
         [P('sam', 3.0, 0.6, [[0, 'pained'], [b.tw(5, 'comes'), 'shock']], x1=0.6, z1=-0.4, mv=[0, b.tw(5, 'front')])], kicks=[b.tw(5, 'comes')])
    tl = b.tw(6, 'Label', -0.1)
    b.go('kitchen', [mid(-0.5, 4.9), close(0.3, 4.1, t=tl, dur=0.5)],
         [P('sam', -0.2, 0.7, [[0, 'neutral'], [tl, 'smile']], [[0, 'shrug'], [tl, 'hold']], item='#c79a5b')],
         fx=[FX(tl + 0.4, 'check', [0.5, 2.2, 0.8], 0.55, 1.6)])
    b.go('parcel', [wide(-0.9, 1.9, 6.4), mid(0.2, 5.0, t=b.tw(7, 'door', -0.2), dur=0.8)],
         [P('sam', -2.6, 0.6, [[0, 'grin']], [[0, 'hold']], x1=-0.2, z1=-0.8, mv=[0, b.tw(7, 'first')], item='#c79a5b')],
         fx=[FX(b.tw(7, 'first'), 'check', [0.6, 2.3, -0.6], 0.5, 1.6)])
    b.go('room', [mid()], [P('sam', -1.1, 0.8, [[0, 'smile']], [[0, 'point']])], [END('Tell me below', 'what goes wrong on shipping day?')])
    b.write()


def ninety():
    b = mk('ninety', 'd', ['bedroom', 'wall'])
    t = b.tw(0, 'ninety', -0.1)
    b.go('room', [K([-0.6, 1.6, 3.4], [-2.4, 1.3, -0.6], 46), K([0.0, 1.6, 3.2], [-2.6, 1.35, -0.6], 40, t=t, dur=0.9)],
         [P('mina', -1.7, 0.2, [[0, 'neutral']], [[0, 'point']], mirror=True)],
         fx=[FX(t, 'pill', [-2.0, 2.25, 0.0], 0.8, 1.9, text='94 DAYS', bg=RED)], kicks=[t])
    b.go('room', [mid(0.6, 5.4, fov=46)], [P('mina', -1.2, 0.9, [[0, 'smile_closed']], x1=0.8, z1=0.9, mv=[0, b.dur(1)])],
         fx=[FX(0.2, 'note', [-0.8, 2.3, 0.9], 0.4, 1.2)])
    b.go('kitchen', [mid(-0.4, 4.8), close(0.3, 4.0, t=b.tw(2, 'Someone', -0.2), dur=0.5)],
         [P('mina', -0.2, 0.7, [[0, 'neutral'], [b.tw(2, 'Someone'), 'grin']], [[0, 'shrug'], [b.tw(2, 'want'), 'point']])])
    tn = b.tw(3, 'Not', -0.1)
    b.go('bedroom', [close(0.6, 4.2, lx=0.2), mid(-0.5, 5.0, t=tn, cut=True)],
         [P('mina', -0.2, 0.7, [[0, 'pained'], [tn, 'dazed']], [[0, 'head'], [tn, 'shrug']])],
         fx=[FX(b.tw(3, 'price'), 'cross', [0.55, 2.25, 0.8], 0.5, 1.4)])
    th = b.tw(4, 'photo', -0.3)
    b.go('wall', [wide(-0.8, 1.9, 6.4), mid(0.3, 5.0, t=th, dur=0.6)],
         [P('mina', -2.6, 0.5, [[0, 'smile']], [[0, 'hold'], [th + 0.2, 'phone']], x1=-0.7, z1=-0.8, mv=[0, th], item='#2f4a8a')],
         fx=[FX(th + 0.6, 'burst', [0.75, 1.7, -2.0], 0.9, 0.35)])
    tf = b.tw(5, 'Five', -0.1)
    b.go('bedroom', [mid(0.5, 4.8), close(-0.2, 4.1, t=tf, dur=0.4)],
         [P('mina', 0, 0.8, [[0, 'smile'], [tf, 'grin']], [[0, 'phone']])],
         fx=[FX(tf, 'pill', [0.5, 2.3, 0.8], 0.7, 1.4, text='€5 LESS', bg=GRN)])
    st = {'kind': 'stale', 'sub': 'oldest first', 'rows': [{'n': 'Winter coat', 'x': '94 days'}, {'n': 'Nike hoodie', 'x': '71 days'}, {'n': 'Leather boots', 'x': '66 days'}, {'n': 'Wool scarf', 'x': '58 days'}]}
    b.go('room', [K([-0.6, 1.5, 4.8], [0.4, 1.45, 0.4], 46)], [P('mina', -0.9, 0.8, [[0, 'smile']], [[0, 'point']])],
         [SCR([0.55, 1.5, 0.5], [[0, st]], 0.95, 1.2, -0.15, pxw=760)])
    tp, tg = b.tw(7, 'ping', -0.1), b.tw(7, 'gone', -0.1)
    b.go('park', [mid(-0.5, 5.0), close(0.3, 4.2, t=tg, dur=0.4)],
         [P('mina', 0, 0.9, [[0, 'neutral'], [tp, 'shock'], [tg, 'laugh']], [[0, 'phone'], [tg, 'cheer']], hop=[[tg, b.dur(7)]])],
         fx=[FX(tp, 'ping', [0.6, 2.3, 0.9], 0.6, 0.9), FX(tg, 'coin', [-0.8, 2.3, 0.9], 0.5, 1.4)])
    b.go('room', [mid()], [P('mina', -1.1, 0.8, [[0, 'grin']], [[0, 'point']])], [END('Send this', 'to the friend with a full rack')])
    b.write()


def profit():
    b = mk('profit', 'b', ['bedroom', 'kitchen', 'park'])
    t = b.tw(0, 'money', -0.2)
    b.go('room', [wide(0.6, 2.1, 6.6), mid(0.2, 4.8, t=t, dur=0.5)],
         [P('jade', 0, 0.8, [[0, 'smile'], [t, 'shock']], [[0, 'cheer'], [t, 'shrug']])],
         fx=[FX(b.tw(0, 'forty'), 'pill', [-0.7, 2.35, 0.8], 0.8, 1.8, text='40 SALES', bg=GRN)])
    a, c = b.tw(1, 'bag', -0.2), b.tw(1, 'Under', -0.2)
    b.go('bedroom', [mid(-0.4, 4.8), close(0.6, 4.0, lx=0.3, t=a, cut=True), K([0.0, 2.3, 5.0], [0.25, 0.8, -0.4], 48, t=c, cut=True)],
         [P('jade', -0.2, 0.6, [[0, 'nervous'], [c, 'pained']], [[0, 'shrug'], [a, 'hold'], [c, 'point']], item='#c25a7a')],
         fx=[FX(c + 0.2, 'question', [0.8, 1.6, -0.2], 0.6, 1.2)])
    th = b.tw(2, 'hoodie', -0.2)
    b.go('kitchen', [mid(-0.6, 5.0), close(0.2, 4.1, t=th, dur=0.6)],
         [P('jade', -2.0, 1.0, [[0, 'neutral'], [th, 'smile']], [[th, 'hold']], x1=-0.1, z1=0.6, mv=[0, th], item='#2f4a8a')],
         fx=[FX(b.tw(2, 'twelve'), 'pill', [0.8, 2.25, 0.8], 0.65, 1.4, text='€12', bg=GRN)])
    rows = [['Sold for', '€12.00'], ['Paid for it', '€6.00'], ['Shipping', '€4.50'], ['Bag and tape', '€1.00']]
    cs = lambda n, prof=None: {'kind': 'calc', 'title': 'One hoodie', 'calc': rows[:n], 'profit': prof or '', 'sub': 'Profit'}
    def som(i, states, ex, g):
        b.go('kitchen', [K([-0.6 + 0.2 * (i % 3), 1.55, 4.8], [0.4, 1.45, 0.4], 46, roll=0.02 * (i - 4))],
             [P('jade', -0.9, 0.8, ex, g)], [SCR([0.55, 1.5, 0.5], states, 0.95, 1.4, -0.15, pxw=760)])
    som(3, [[0, cs(1)], [b.tw(3, 'six', -0.1), cs(2)], [b.tw(3, 'four', -0.1), cs(3)]], [[0, 'neutral'], [b.tw(3, 'four'), 'nervous']], [[0, 'point']])
    som(4, [[0, cs(3)], [b.tw(4, 'euro', -0.2), cs(4)]], [[0, 'nervous']], [[0, 'shrug']])
    tp = b.tw(5, 'fifty', -0.1)
    b.go('kitchen', [mid(0.4, 5.0), close(-0.1, 3.8, roll=0.05, t=tp, dur=0.3)],
         [P('jade', 0, 0.8, [[0, 'neutral'], [tp, 'shock']], [[0, 'phone'], [tp, 'head']])],
         fx=[FX(tp, 'pill', [0.5, 2.3, 0.8], 0.8, 1.6, text='€0.50', bg=RED)], kicks=[tp])
    b.go('park', [mid(-0.5, 4.6, 1.4), close(0.3, 4.0, 1.4, t=b.tw(6, 'nothing', -0.4), dur=0.7)],
         [P('jade', 0.1, -0.55, [[0, 'dazed'], [b.tw(6, 'nothing'), 'pained']], sit=True, y=0.24)])
    tm = b.tw(7, 'margin', -0.2)
    good = {'kind': 'calc', 'title': 'Margin calculator', 'calc': [['Paid for it', '€6.00'], ['Shipping', '€4.50'], ['Packing', '€1.00'], ['List it at', '€19.50']], 'profit': '€8.00', 'sub': 'Profit'}
    b.go('room', [K([-0.8, 1.55, 4.8], [0.4, 1.45, 0.4], 46)], [P('jade', -0.9, 0.8, [[0, 'smile'], [b.tw(7, 'checks'), 'grin']], [[0, 'point']])],
         [SCR([0.55, 1.5, 0.5], [[0, good]], 0.95, 1.4, -0.15, pxw=760)], fx=[FX(b.tw(7, 'checks'), 'check', [0.55, 2.4, 0.5], 0.45, 1.5)])
    b.go('room', [mid()], [P('jade', -1.1, 0.8, [[0, 'grin']], [[0, 'cheer']], hop=[[0.2, 3]])], [END('omnivaleur.com', '7 days free')])
    b.write()


ALL = {f.__name__: f for f in (jacket, lowball, photo, typing, parcels, ninety, profit)}
if __name__ == '__main__':
    for n in sys.argv[1:] or list(ALL): ALL[n]()
