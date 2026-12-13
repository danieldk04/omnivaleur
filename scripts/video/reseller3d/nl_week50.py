"""nl_week50.py: shotlijsten van de Nederlandse video's van week 50 (meerdere plekken). python3 nl_week50.py [namen...]"""
import sys
from build_specs import K, P, FX, SCR, SITES
from nl_specs import B as NLB, ll, RED, GREEN, ORANGE, TEAL, BLUE, GREY
from week_specs import W, wide, mid, close, END, PLACES

LEER, JAS, TRUI, DOOS = '#7a4a2c', '#5d7a3a', '#2f4a8a', '#c79a5b'


class N(W, NLB):
    """W verschuift naar een plek, de NL-klasse zet de tekstpillen in beeld."""
    def shot(self, *a, **kw):
        super().shot(*a, **kw)
        import math
        s = self.shots[-1]
        for f in s['fx']:
            if f['kind'] != 'pill': continue
            k = [c for c in s['cam'] if c['t'] <= f['t'] + 0.01][-1]
            hh = math.tan(math.radians(k['fov'] / 2)) * max(1.0, math.dist(k['pos'], k['look']) - 0.3)
            f['pos'][1] = round(f['pos'][1] - 0.12 * hh, 2)  # platformknoppen en de inzoom: niet tegen de bovenrand


def mk(name, pal, places):
    return N(name, {'pal': pal, 'rail': True, 'shelves': True, 'parcels': True, 'desk': True, 'places': places})


def pill(t, text, bg, dur=1.6): return FX(t, 'pill', [0, 2.4, 0.8], 0.8, dur, text=text, bg=bg)
def ping(app, l1, l2, col, t=0): return SCR([0.55, 1.5, 0.5], [[t, {'kind': 'ping', 'app': app, 'l1': l1, 'l2': l2, 'col': col}]], 0.8, 1.3, -0.18)
def scr(states, h=1.35): return SCR([0.55, 1.5, 0.5], states, 0.95, h, -0.15, pxw=760)
def scam(): return [K([-0.8, 1.55, 4.8], [0.4, 1.45, 0.4], 46)]


def nogerbij():
    b = mk('nl-nogerbij', 'c', ['bedroom', 'park', 'street'])
    b.go('room', [mid(0.2, 5.4)], [P('sam', -0.9, 0.8, [[0, 'neutral'], [b.tw(0, 'vraagt'), 'smile']], [[0, 'phone']])],
         [ping('Marktplaats', 'Nieuw bericht', 'Is de jas er nog?', '#f26b21', b.tw(0, 'vraagt', -0.3))])
    t = b.tw(1, 'tien', -0.1)
    b.go('bedroom', [mid(-0.4, 5.0), close(0.3, 4.1, t=t, dur=0.5)],
         [P('sam', -1.6, 0.9, [[0, 'grin']], [[0, 'phone']], x1=0.1, z1=0.7, mv=[0, t + 0.4])],
         fx=[pill(t, '10 SECONDEN', GREEN, 2.0), FX(b.tw(1, 'hoor'), 'check', [0.6, 2.2, 0.8], 0.45, 1.4)])
    b.go('park', [mid(-0.5, 4.8, 1.4), close(0.2, 4.1, 1.4, t=b.tw(2, 'week', -0.3), dur=0.6)],
         [P('sam', 0.1, -0.55, [[0, 'neutral'], [b.tw(2, 'week'), 'dazed']], [[0, 'phone'], [b.tw(2, 'week'), 'head']], sit=True, y=0.24)],
         fx=[pill(b.tw(2, 'uur'), '1 UUR', GREY, 1.0), pill(b.tw(2, 'week'), '1 WEEK', GREY, 1.4)])
    tp = b.tw(3, 'ping', -0.1)
    b.go('bedroom', [mid(0.5, 5.2), close(0.0, 3.9, t=tp, dur=0.3, roll=0.04)],
         [P('sam', -0.2, 0.7, [[0, 'smile_closed'], [tp, 'shock']], [[0, 'shrug'], [tp, 'phone']], hop=[[tp, tp + 0.5]])],
         fx=[pill(b.tw(3, 'kwart'), '02:45', '#4a4f7a', 1.6), FX(tp, 'ping', [0.6, 2.2, 0.9], 0.6, 0.9)], kicks=[tp], light='golden', sunAz=30)
    b.go('kitchen', scam(), [P('sam', -0.9, 0.8, [[0, 'dazed']], [[0, 'head']])], [ping('Marktplaats', 'Is hij er nog?', '3 weken later', '#f26b21')])
    b.go('street', [mid(0.4, 5.4), mid(-0.1, 4.8, t=b.tw(5, 'altijd', -0.2), dur=0.6)],
         [P('sam', -2.4, 1.0, [[0, 'smile']], [[0, 'point']], x1=-0.2, z1=0.9, mv=[0, 1.4])],
         fx=[pill(b.tw(5, 'Stuur'), 'STUUR DIT DOOR', TEAL, b.dur(5))])
    b.write()


def maat():
    b = mk('nl-maat', 'b', ['bedroom', 'wall', 'kitchen', 'park'])
    b.go('bedroom', [mid(-0.3, 5.2), close(0.2, 4.1, t=b.tw(0, 'echt', -0.4), dur=0.6)],
         [P('jade', -0.3, 0.7, [[0, 'neutral'], [b.tw(0, 'echt'), 'dazed']], [[0, 'hold'], [b.tw(0, 'echt'), 'shrug']], item=TRUI)],
         fx=[FX(b.tw(0, 'maat'), 'question', [0.7, 2.3, 0.8], 0.6, 1.6)])
    tx = b.tw(1, 'XL', -0.1)
    b.go('wall', [wide(-0.8, 1.9, 6.4), mid(0.3, 5.0, t=tx, dur=0.5)],
         [P('jade', -2.4, 0.6, [[0, 'smile'], [tx, 'shock']], [[0, 'hold'], [tx, 'head']], x1=-0.7, z1=-0.8, mv=[0, tx], item=TRUI)],
         fx=[pill(b.tw(1, 'Maat'), 'MAAT M', BLUE, tx), pill(tx, 'XL?', RED, 1.6)], kicks=[tx])
    to, tl = b.tw(2, 'oksel', -0.1), b.tw(2, 'lengte', -0.1)
    b.go('kitchen', [mid(-0.5, 4.9), close(0.3, 4.0, t=to, dur=0.6), mid(0.4, 4.6, t=tl, dur=0.5)],
         [P('jade', -1.2, 0.9, [[0, 'neutral'], [to, 'smile']], [[0, 'hold'], [to, 'point']], x1=0.1, z1=0.6, mv=[0, to], item=TRUI)],
         fx=[pill(to, 'OKSEL TOT OKSEL', TEAL, tl - to), pill(tl, 'EN DE LENGTE', TEAL, 1.6)])
    tg = b.tw(3, 'getallen', -0.1)
    lst = lambda title: {'kind': 'listing', 'title': title, 'price': '€18', 'hood': TRUI, 'rows': SITES(['live'] * 3)}
    b.go('room', scam(), [P('jade', -0.9, 0.8, [[0, 'smile'], [tg, 'grin']], [[0, 'point']])],
         [scr([[0, lst('Trui, maat M')], [tg, lst('Trui, 54 x 68 cm')]])], fx=[FX(tg + 0.3, 'check', [0.55, 2.15, 0.5], 0.45, 1.4)])
    tv = b.tw(4, 'Volg', -0.1)
    b.go('park', [wide(-0.4, 1.9, 6.4), mid(0.4, 5.0, t=tv, dur=0.6)],
         [P('jade', -2.0, 0.9, [[0, 'grin']], [[0, 'phone'], [tv, 'cheer']], hop=[[tv, b.dur(4)]], x1=0, z1=0.9, mv=[0, tv])],
         fx=[pill(tv, 'VOLG VOOR TIPS', TEAL, b.dur(4)), FX(tv + 0.2, 'note', [0.9, 2.3, 0.8], 0.4, 1.4)])
    b.write()


def tape():
    b = mk('nl-tape', 'a', ['kitchen', 'street', 'bedroom'])
    tn = b.tw(0, 'Nul', -0.1)
    b.go('room', [wide(0.6, 2.0, 6.4), mid(0.3, 4.9, t=tn, dur=0.5)],
         [P('mina', -0.2, 0.8, [[0, 'neutral'], [tn, 'shock']], [[0, 'hold'], [tn, 'head']], item=DOOS)],
         fx=[pill(b.tw(0, 'Negen'), '9 PAKKETJES', ORANGE, tn - b.tw(0, 'Negen')), pill(tn, '0 TAPE', RED, 1.6)], kicks=[tn], light='golden', sunAz=30)
    to, tk, tg = b.tw(1, 'opladers', -0.1), b.tw(1, 'kerstbal', -0.1), b.tw(1, 'geen', -0.1)
    b.go('kitchen', [mid(-0.8, 4.9), close(-0.2, 4.0, t=to, dur=0.5), close(0.4, 3.7, t=tg, dur=0.4, roll=0.04)],
         [P('mina', -0.6, 0.6, [[0, 'nervous'], [tg, 'pained']], [[0, 'point'], [to, 'hold'], [tg, 'shrug']], item='#3b3f4a')],
         fx=[pill(to, '3 OPLADERS', GREY, tk - to), pill(tk, '1 KERSTBAL', RED, tg - tk), pill(tg, 'GEEN TAPE', RED, 1.2)])
    b.go('street', [mid(0.8, 5.4, 1.2, 46, roll=-0.04), mid(-0.6, 5.0, 1.3, 46, lx=-0.6, t=0.4, dur=1.2)],
         [P('mina', 2.4, 1.0, [[0, 'pained']], x1=-1.6, z1=1.0, mv=[0, b.dur(2)])], fx=[FX(0.3, 'sweat', [1.2, 2.3, 1.0], 0.4, 1.0)])
    tr = b.tw(3, 'rendieren', -0.2)
    b.go('street', [mid(0.0, 5.2), close(0.4, 4.3, t=tr, dur=0.5)],
         [P('mina', -0.7, 0.9, [[0, 'neutral'], [tr, 'dazed']], [[0, 'shrug']]),
          P('buyerC', 0.7, 0.8, [[0, 'smile'], [tr, 'grin']], [[0, 'hold']], item=RED)],
         fx=[FX(tr, 'question', [-0.6, 2.3, 0.9], 0.5, 1.4)])
    tp = b.tw(4, 'pakketje', -0.1)
    b.go('room', [mid(0.6, 5.2), close(0.1, 3.9, t=tp, dur=0.4)],
         [P('mina', 1.8, 0.8, [[0, 'neutral'], [tp, 'shock']], [[0, 'point'], [tp + 0.5, 'head']], x1=0, z1=0.8, mv=[0, tp], item=DOOS)],
         fx=[pill(tp, 'DAAR LAG HIJ', GREEN, 1.6), FX(tp + 0.3, 'exclaim', [0.6, 2.2, 0.8], 0.5, 1.2)], kicks=[tp])
    b.go('bedroom', [mid(-0.3, 5.0), close(0.2, 4.2, t=b.tw(5, 'kwijt', -0.3), dur=0.6)],
         [P('mina', -0.1, 0.7, [[0, 'smile']], [[0, 'point'], [b.tw(5, 'kwijt'), 'shrug']])],
         fx=[pill(0.2, 'WAT RAAK JIJ KWIJT?', TEAL, b.dur(5))])
    b.write()


def kringloop():
    b = mk('nl-kringloop', 'b', ['kringloop', 'kitchen', 'park', 'bedroom'])
    ta = b.tw(0, 'acht', -0.2)
    b.go('kringloop', [wide(0.6), mid(0.2, 4.8, t=ta, dur=0.6)],
         [P('jade', -2.4, 0.9, [[0, 'smile'], [ta, 'grin']], [[0, 'phone'], [ta, 'hold']], x1=-0.1, z1=0.9, mv=[0, ta], item=JAS)],
         fx=[pill(ta, '€8', GREEN, 1.8)])
    tv, tw_ = b.tw(1, 'vijftien', -0.1), b.tw(1, 'winst', -0.1)
    b.go('room', [mid(-0.2, 5.2), close(0.3, 4.2, t=tw_, dur=0.5)],
         [P('jade', -0.1, 0.8, [[0, 'smile'], [tv, 'grin']], [[0, 'phone'], [tw_, 'cheer']], hop=[[tw_, b.dur(1)]])],
         fx=[pill(tv, 'VERKOCHT €15', GREEN, tw_ - tv), pill(tw_, '€7 WINST?', TEAL, 1.6), FX(tv, 'coin', [0.8, 2.0, 0.8], 0.4, 1.2)])
    rows = [['Verkocht voor', '€15'], ['Gekocht voor', '€8'], ['Stomerij', '€5'], ['Benzine en tasje', '€2']]
    cs = lambda n, p='': {'kind': 'calc', 'title': 'Even tellen', 'calc': rows[:n], 'profit': p, 'sub': 'Jouw winst'}
    ts, tb = b.tw(2, 'stomerij', -0.1), b.tw(2, 'benzine', -0.1)
    b.go('kitchen', scam(), [P('jade', -0.9, 0.8, [[0, 'neutral'], [ts, 'nervous'], [tb, 'pained']], [[0, 'point'], [tb, 'head']])],
         [scr([[0, cs(2, '€7')], [ts, cs(3, '€2')], [tb, cs(4, '€0')]], 1.4)])
    tz = b.tw(3, 'nul', -0.1)
    b.go('park', [mid(-0.5, 4.6, 1.4), close(0.3, 4.0, 1.4, t=b.tw(3, 'Precies', -0.2), dur=0.6)],
         [P('jade', 0.1, -0.55, [[0, 'dazed'], [b.tw(3, 'Precies'), 'pained']], sit=True, y=0.24)],
         fx=[pill(tz, 'WINST: €0', RED, b.dur(3))], kicks=[tz])
    tf = b.tw(4, 'vooraf', -0.1)
    good = {'kind': 'calc', 'title': 'Margecalculator', 'calc': [['Inkoop', '€8'], ['Stomerij', '€5'], ['Benzine en tasje', '€2'], ['Vraagprijs', '€22']], 'profit': '€7', 'sub': 'Jouw winst'}
    b.go('bedroom', scam(), [P('jade', -0.9, 0.8, [[0, 'smile'], [tf, 'grin']], [[0, 'point']])],
         [scr([[0, good]], 1.4)], fx=[FX(tf + 0.2, 'check', [0.55, 2.15, 0.5], 0.45, 1.6)])
    b.go('room', [mid()], [P('jade', -1.1, 0.8, [[0, 'grin']], [[0, 'cheer']], hop=[[0.2, 3]])], [END('omnivaleur.com/nl', '7 dagen gratis')])
    b.write()


def ophalen():
    b = mk('nl-ophalen', 'd', ['street', 'kitchen', 'park'])
    tz = b.tw(0, 'zeven', -0.1)
    b.go('room', [wide(0.6, 2.0, 6.4), mid(0.2, 4.9, t=tz, dur=0.5)],
         [P('jay', -0.2, 0.8, [[0, 'smile']], [[0, 'hold']], item=JAS)], fx=[pill(tz, '19:00', BLUE, 2.0)])
    tw_ = b.tw(1, 'wisselgeld', -0.1)
    b.go('street', [mid(-0.3, 5.2), close(0.2, 4.1, t=tw_, dur=0.6)],
         [P('jay', -1.6, -0.6, [[0, 'smile'], [tw_, 'grin']], [[0, 'hold']], x1=-0.1, z1=0.4, mv=[0, 1.2], item=JAS)],
         fx=[FX(tw_, 'coin', [0.7, 2.1, 0.8], 0.45, 1.4)])
    to = b.tw(2, 'onderweg', -0.3)
    b.go('street', scam(), [P('jay', -0.9, 0.8, [[0, 'neutral'], [to + 0.3, 'smile']], [[0, 'phone']])],
         [ping('Marktplaats', 'Ik ben onderweg', '20:00', '#f26b21', to)])
    tt, tm = b.tw(3, 'tien', -0.1), b.tw(3, 'morgen', -0.1)
    b.go('kitchen', [mid(-0.5, 4.9), close(0.3, 4.0, t=tm, dur=0.4)],
         [P('jay', -0.1, 0.7, [[0, 'stern'], [tm, 'pained']], [[0, 'phone'], [tm, 'head']])],
         fx=[pill(tt, '22:00', '#4a4f7a', tm - tt), pill(tm, 'TOCH MORGEN', RED, 1.4)], kicks=[tm], light='golden', sunAz=30)
    tv = b.tw(4, 'verkoop', -0.1)
    b.go('park', [mid(-0.2, 5.0), close(0.2, 4.4, t=tv, dur=0.6)],
         [P('jay', -0.7, 0.9, [[0, 'smile'], [tv, 'grin']], [[0, 'hold'], [tv + 0.6, 'cheer']], item=JAS),
          P('buyerA', 2.8, 0.8, [[0, 'smile']], [[tv, 'point']], x1=0.7, z1=0.8, mv=[0, tv + 0.2])],
         fx=[FX(tv + 0.4, 'coin', [0.0, 2.2, 0.9], 0.45, 1.4)])
    tb = b.tw(5, 'bel', -0.2)
    b.go('street', [mid(0.4, 5.6), mid(-0.3, 5.0, t=tb, dur=0.3, roll=0.05)],
         [P('buyerB', 3.0, 0.2, [[0, 'smile']], x1=0.8, z1=-0.6, mv=[0, tb]), P('jay', -0.8, 0.8, [[0, 'neutral'], [tb, 'shock']], [[tb, 'head']])],
         fx=[FX(tb, 'exclaim', [-0.6, 2.3, 0.9], 0.6, 1.4)], kicks=[tb])
    b.go('room', [mid(0.1, 5.0), close(0.0, 4.3, t=b.tw(6, 'morgen', -0.3), dur=0.6)],
         [P('jay', -1.2, 0.8, [[0, 'grin']], [[0, 'point'], [1.3, 'shrug']], x1=0, z1=0.8, mv=[0, 0.9])],
         fx=[pill(0.3, 'STUUR DIT DOOR', TEAL, b.dur(6))])
    b.write()


def honderddagen():
    b = mk('nl-honderddagen', 'c', ['bedroom', 'wall', 'park'])
    th, tn = b.tw(0, 'Honderd', 0), b.tw(0, 'Nul', -0.1)
    b.go('bedroom', [mid(-0.4, 5.2), close(0.2, 4.2, t=tn, dur=0.5)],
         [P('mina', -0.2, 0.7, [[0, 'neutral'], [tn, 'pained']], [[0, 'phone'], [tn, 'head']])],
         fx=[pill(th, '100 DAGEN', ORANGE, tn - th), pill(tn, '0 BIEDINGEN', RED, 1.8)], kicks=[tn])
    tf, tz = b.tw(1, 'foto', -0.3), b.tw(1, 'zin', -0.2)
    b.go('wall', [wide(-0.8, 1.9, 6.4), mid(0.3, 5.0, t=tf, dur=0.6)],
         [P('mina', -2.5, 0.5, [[0, 'smile']], [[0, 'hold'], [tf + 0.2, 'phone']], x1=-0.7, z1=-0.8, mv=[0, tf], item=TRUI)],
         fx=[FX(tf + 0.6, 'burst', [0.75, 1.7, -2.0], 0.9, 0.35), pill(tf, 'NIEUWE FOTO', BLUE, tz - tf), pill(tz, 'NIEUWE ZIN', BLUE, 1.4)])
    te = b.tw(2, 'euro', -0.2)
    b.go('kitchen', [mid(0.5, 4.9), close(-0.1, 4.0, t=te, dur=0.4)],
         [P('mina', 0, 0.8, [[0, 'smile'], [te, 'grin']], [[0, 'phone']])], fx=[pill(te, 'PAAR EURO ERAF', GREEN, 1.2)])
    tb = b.tw(3, 'bovenaan', -0.3)
    rows = lambda: [{'n': 'Winterjas', 'x': '100 dagen'}, {'n': 'Blauwe hoodie', 'x': '71 dagen'}, {'n': 'Leren laarzen', 'x': '66 dagen'}, {'n': 'Sjaal', 'x': '58 dagen'}]
    b.go('room', scam(), [P('mina', -0.9, 0.8, [[0, 'neutral'], [tb, 'smile']], [[0, 'shrug'], [tb, 'point']])],
         [scr([[0, {'kind': 'stale', 'sub': 'oudste eerst', 'rows': rows()}]], 1.2)], fx=[FX(tb, 'check', [0.55, 2.15, 0.5], 0.45, 1.4)])
    b.go('park', [mid(-0.3, 4.9)], [P('mina', -1.8, 0.9, [[0, 'grin']], [[0, 'point']], x1=0, z1=0.9, mv=[0, 0.6])],
         fx=[pill(0.1, 'VOLG VOOR TIPS', TEAL, b.dur(4))])
    b.write()


def laarzen():
    b = mk('nl-laarzen', 'd', ['bedroom', 'street', 'kitchen'])
    t1, t2 = b.tw(0, 'Twee', 0), b.tw(0, 'laarzen', -0.2)
    b.go('room', [K([0, 1.55, 4.6], [0, 1.4, 0.5], 50, push=0.04)],
         [P('sam', 0, 0.8, [[0, 'neutral'], [t2, 'shock']], [[0, 'phone'], [t2 + 0.4, 'head']])],
         [SCR([-0.62, 1.6, 0.9], [[t1 + 0.1, {'kind': 'ping', 'app': 'Vinted', 'l1': 'Verkocht!', 'l2': 'Leren laarzen', 'col': '#09b1ba'}]], 0.5, 0.88, 0.25),
          SCR([0.62, 1.6, 0.9], [[t2, {'kind': 'ping', 'app': 'Marktplaats', 'l1': 'Verkocht!', 'l2': 'Leren laarzen', 'col': '#f26b21'}]], 0.5, 0.88, -0.25)],
         kicks=[t2])
    tp = b.tw(1, 'voeten', -0.3)
    b.go('bedroom', [mid(-0.3, 5.0), close(0.3, 4.0, t=tp, dur=0.6)],
         [P('sam', -0.2, 0.7, [[0, 'nervous'], [tp, 'dazed']], [[0, 'hold'], [tp, 'shrug']], item=LEER)],
         fx=[pill(b.tw(1, 'paar'), '1 PAAR', ORANGE, 1.6)])
    tt = b.tw(2, 'teleurstellen', -0.3)
    b.go('street', [mid(0.0, 5.8), mid(0.0, 5.0, t=tt, dur=0.5)],
         [P('sam', 0, 0.8, [[0, 'nervous'], [tt, 'pained']], [[0, 'shrug'], [tt, 'head']]),
          P('buyerA', -3.4, 1.0, [[0, 'stern']], x1=-1.0, z1=0.8, mv=[0, tt]), P('buyerB', 3.4, 1.0, [[0, 'stern']], x1=1.0, z1=0.8, mv=[0, tt])],
         fx=[FX(tt, 'sweat', [0.4, 2.2, 0.9], 0.4, 1.0)])
    tv, to = b.tw(3, 'verkocht', -0.1), b.tw(3, 'offline', -0.2)
    boot = lambda st, ban=None, bc=None: ll('Leren laarzen, maat 39', st, ban, bc, price='€35', hood=LEER)
    b.go('room', scam(), [P('sam', -0.9, 0.8, [[0, 'smile'], [to, 'grin']], [[0, 'point'], [to + 0.6, 'cheer']])],
         [scr([[0, boot(['live'] * 5)], [tv, boot(['sold', 'live', 'live', 'live', 'live'], 'VERKOCHT op Vinted', '#ffb400')], [to, boot(['sold', 'removed', 'removed', 'removed', 'removed'], 'Overal offline', GREEN)]], 1.4)],
         fx=[FX(to + 0.2, 'check', [0.55, 2.15, 0.5], 0.5, 1.6)])
    b.go('kitchen', [mid()], [P('sam', -1.1, 0.8, [[0, 'grin']], [[0, 'cheer']], hop=[[0.2, 3]])], [END('omnivaleur.com/nl', '7 dagen gratis')])
    b.write()


ALL = {'nl-' + f.__name__: f for f in (nogerbij, maat, tape, kringloop, ophalen, honderddagen, laarzen)}
if __name__ == '__main__':
    for n in sys.argv[1:] or list(ALL): ALL[n]()
