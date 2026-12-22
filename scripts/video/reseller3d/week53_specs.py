"""week53_specs.py: drie extra EN-video's in andere vormen (22-12-2026): commentary, signs, fourminutes. python3 week53_specs.py [namen...]"""
import sys
from build_specs import B, K, P, FX, SCR
from week_specs import W, mk, wide, mid, close, END, RED, GRN, GRY, ORA, LEATHER

PING = lambda app, l1, l2, col: SCR([0.6, 1.55, 0.9], [[0, {'kind': 'ping', 'app': app, 'l1': l1, 'l2': l2, 'col': col}]], 0.66, 1.1, -0.2)


def commentary():
    b = mk('commentary', 'c', ['bedroom', 'kitchen', 'park'])
    b.go('room', [wide(0.4, 2.0, 6.6), mid(0.2, 4.8, t=b.tw(0, 'thirty', -0.2), dur=0.6)],
         [P('sam', -0.4, 0.8, [[0, 'grin']], [[0, 'cheer']])],
         fx=[FX(b.tw(0, 'thirty'), 'pill', [0.8, 2.3, 0.8], 0.8, 2.0, text='31 ITEMS', bg=ORA)])
    b.go('room', [mid(-0.3, 4.8), close(0.4, 3.8, t=b.tw(1, 'flash', -0.3), dur=0.5)],
         [P('sam', -0.2, 0.9, [[0, 'neutral'], [b.tw(1, 'flash'), 'grin']], [[0, 'phone']])],
         fx=[FX(b.tw(1, 'flash'), 'stars', [0.6, 2.2, 0.9], 0.6, 1.4)])
    b.go('room', [mid(0.5, 5.0), close(-0.2, 4.0, t=b.tw(2, 'jacket', -0.3), dur=0.5)],
         [P('sam', -0.5, 0.8, [[0, 'neutral'], [b.tw(2, 'jacket'), 'nervous']], [[0, 'point']])],
         fx=[FX(b.tw(2, 'jacket'), 'question', [0.6, 2.2, 0.8], 0.55, 1.4)])
    b.go('bedroom', [mid(-0.4, 5.0), close(0.3, 4.0, t=b.tw(3, 'restless', -0.4), dur=0.7)],
         [P('sam', 0.1, 0.8, [[0, 'neutral'], [b.tw(3, 'restless'), 'pained']], [[0, 'shrug']])],
         fx=[FX(b.tw(3, 'restless'), 'sweat', [0.9, 2.2, 0.8], 0.5, 1.4)])
    b.go('kitchen', [mid(0.3, 5.0), close(-0.3, 4.0, t=b.tw(4, 'third', -0.8), dur=0.8)],
         [P('sam', 0.0, 0.8, [[0, 'pained'], [b.tw(4, 'third'), 'dazed']], [[0, 'phone'], [b.tw(4, 'third'), 'head']])],
         fx=[FX(b.tw(4, 'again'), 'pill', [0.7, 2.2, 0.8], 0.7, 1.6, text='AGAIN', bg=RED)])
    b.go('kitchen', [mid(-0.5, 4.8), close(0.3, 3.8, roll=0.05, t=b.tw(5, 'four', -0.4), dur=0.5)],
         [P('sam', 0.2, 0.8, [[0, 'dazed'], [b.tw(5, 'four'), 'pained']], [[0, 'head']])],
         fx=[FX(b.tw(5, 'Half'), 'pill', [-0.7, 2.3, 0.8], 0.8, 1.8, text='11:30 PM', bg=RED)], kicks=[b.tw(5, 'four')])
    t6 = b.tw(6, 'Omnivaleur')
    b.go('room', [mid(0.3, 5.0), close(-0.1, 4.0, t=t6, dur=0.5)],
         [P('sam', -0.5, 0.8, [[0, 'shock'], [t6, 'grin']], [[0, 'phone'], [t6, 'cheer']])],
         [SCR([0.6, 1.55, 0.9], [[0, {'kind': 'ping', 'app': 'Vinted', 'l1': 'Listed', 'l2': 'Jacket, size M', 'col': '#09b1ba'}],
                                 [b.tw(6, 'every'), {'kind': 'ping', 'app': 'eBay', 'l1': 'Listed', 'l2': 'Jacket, size M', 'col': '#e8963a'}]], 0.66, 1.1, -0.2)],
         fx=[FX(b.tw(6, 'every'), 'check', [-0.8, 2.3, 0.6], 0.5, 1.5)])
    b.go('park', [mid(-0.5, 4.6, 1.4), close(0.3, 4.0, 1.4, t=b.tw(7, 'Incredible', -0.3), dur=0.7)],
         [P('sam', 0.1, -0.55, [[0, 'grin'], [b.tw(7, 'Incredible'), 'laugh']], [[0, 'cheer']], sit=True, y=0.24)],
         fx=[FX(b.tw(7, 'Incredible'), 'stars', [0.9, 1.9, -0.4], 0.6, 1.6)])
    b.go('room', [mid()], [P('sam', -1.1, 0.8, [[0, 'grin']], [[0, 'cheer']], hop=[[0.2, 3]])], [END('omnivaleur.com', '7 days free')])
    b.write()


def signs():
    b = mk('signs', 'd', ['street', 'bedroom', 'kitchen'])
    b.go('room', [wide(0.4, 2.0, 6.6), mid(0.2, 4.8, t=b.tw(0, 'secretly', -0.2), dur=0.6)],
         [P('mina', -0.3, 0.8, [[0, 'smile'], [b.tw(0, 'secretly'), 'grin']], [[0, 'point']])],
         fx=[FX(b.tw(0, 'secretly'), 'question', [0.8, 2.3, 0.8], 0.55, 1.5)])
    b.go('street', [mid(-0.6, 5.4), close(0.4, 4.0, t=b.tw(1, 'forty', -0.3), dur=0.6)],
         [P('mina', -2.0, 1.0, [[0, 'neutral'], [b.tw(1, 'forty'), 'grin']], [[0, 'hold'], [b.tw(1, 'forty'), 'point']], x1=-0.2, z1=1.0, mv=[0, 1.5], item=LEATHER)],
         fx=[FX(b.tw(1, 'forty'), 'pill', [0.8, 2.2, 0.9], 0.8, 1.8, text='£40 COAT', bg=GRN)])
    b.go('bedroom', [mid(-0.4, 4.8), close(0.3, 4.0, t=b.tw(2, 'postal', -0.4), dur=0.7)],
         [P('mina', 0.1, 0.0, [[0, 'laugh'], [b.tw(2, 'postal'), 'smile']], [[0, 'head']], sit=True, y=0.24, item='#c25a7a')],
         fx=[FX(b.tw(2, 'postal'), 'pill', [0.9, 2.0, 0.0], 0.7, 1.8, text='POST OFFICE', bg=ORA)])
    b.go('room', [mid(0.4, 5.0), close(-0.2, 3.8, t=b.tw(3, 'December', -0.4), dur=0.6)],
         [P('mina', -0.4, 0.8, [[0, 'nervous'], [b.tw(3, 'December'), 'pained']], [[0, 'shrug']])],
         fx=[FX(b.tw(3, 'December'), 'pill', [0.8, 2.3, 0.8], 0.8, 1.8, text='DEC 22', bg=RED)])
    b.go('kitchen', [mid(0.2, 5.0), close(-0.3, 4.0, t=b.tw(4, 'twice', -0.3), dur=0.5)],
         [P('mina', 0.0, 0.8, [[0, 'pained'], [b.tw(4, 'twice'), 'shock']], [[0, 'phone'], [b.tw(4, 'twice'), 'head']])],
         fx=[FX(b.tw(4, 'twice'), 'pill', [0.8, 2.2, 0.8], 0.8, 1.6, text='SOLD TWICE', bg=RED)], kicks=[b.tw(4, 'twice')])
    b.go('kitchen', [close(0.1, 3.8, roll=0.05)], [P('mina', 0.1, 0.8, [[0, 'pained'], [b.tw(5, 'hurts'), 'dazed']], [[0, 'head']])],
         fx=[FX(b.tw(5, 'hurts'), 'cross', [0.9, 2.0, 0.8], 0.5, 1.4)])
    t6 = b.tw(6, 'offline')
    b.go('room', [mid(0.3, 5.0), close(-0.1, 4.0, t=t6, dur=0.5)],
         [P('mina', -0.5, 0.8, [[0, 'neutral'], [t6, 'grin']], [[0, 'phone'], [t6, 'cheer']])],
         [PING('Omnivaleur', 'Sold: jumper', 'Removed from your other apps', '#3fbf6a')],
         fx=[FX(t6, 'check', [-0.8, 2.3, 0.6], 0.5, 1.5)])
    b.go('room', [mid()], [P('mina', -1.1, 0.8, [[0, 'grin']], [[0, 'point']])], [END('Send this', 'to a reseller who needs it')])
    b.write()


def fourminutes():
    b = mk('fourminutes', 'a', ['street', 'park', 'kitchen'])
    t0 = b.tw(0, 'four', -0.2)
    b.go('room', [wide(0.4, 2.0, 6.6), mid(0.2, 4.8, t=t0, dur=0.5)],
         [P('jay', -0.5, 0.8, [[0, 'smile'], [t0, 'shock']], [[0, 'phone'], [t0, 'head']])],
         [PING('Vinted', 'Item sold!', 'Jacket, size M', '#09b1ba')],
         fx=[FX(b.tw(0, 'four'), 'pill', [-0.8, 2.3, 0.8], 0.8, 1.8, text='4 MIN', bg=RED)], kicks=[t0])
    b.go('room', [mid(-0.3, 4.8), close(0.4, 3.8, t=b.tw(1, 'priced', -0.3), dur=0.5)],
         [P('jay', -0.2, 0.9, [[0, 'neutral'], [b.tw(1, 'priced'), 'nervous']], [[0, 'point']])],
         fx=[FX(b.tw(1, 'priced'), 'question', [0.6, 2.2, 0.9], 0.55, 1.4)])
    b.go('kitchen', [mid(0.4, 5.0), close(-0.3, 4.0, t=b.tw(2, 'twelve', -0.4), dur=0.6)],
         [P('jay', -0.3, 0.8, [[0, 'smile'], [b.tw(2, 'twelve'), 'nervous']], [[0, 'hold']], item=LEATHER)],
         fx=[FX(b.tw(2, 'twenty'), 'pill', [0.8, 2.3, 0.8], 0.7, 1.4, text='£20', bg=GRY), FX(b.tw(2, 'twelve'), 'pill', [-0.7, 2.0, 0.8], 0.7, 1.6, text='£12', bg=RED)])
    b.go('kitchen', [mid(-0.5, 4.8), close(0.3, 3.9, roll=0.04, t=b.tw(3, 'tea', -0.5), dur=0.6)],
         [P('jay', 0.1, 0.8, [[0, 'neutral'], [b.tw(3, 'tea'), 'pained']], [[0, 'shrug']])],
         fx=[FX(b.tw(3, 'tea'), 'sweat', [0.9, 2.2, 0.8], 0.5, 1.4)])
    b.go('park', [mid(-0.5, 4.6, 1.4), close(0.3, 4.0, 1.4, t=b.tw(4, 'gone', -0.6), dur=0.7)],
         [P('jay', 0.1, -0.55, [[0, 'neutral'], [b.tw(4, 'twenty'), 'pained']], sit=True, y=0.24)],
         fx=[FX(b.tw(4, 'twenty'), 'pill', [0.9, 1.9, -0.4], 0.8, 1.8, text='£23 GONE', bg=RED)])
    b.go('room', [mid(0.4, 5.0), close(-0.2, 3.8, t=b.tw(5, 'test', -0.3), dur=0.5)],
         [P('jay', -0.4, 0.8, [[0, 'neutral'], [b.tw(5, 'minutes'), 'nervous']], [[0, 'point']])],
         fx=[FX(b.tw(5, 'test'), 'question', [0.8, 2.3, 0.8], 0.55, 1.4)])
    good = {'kind': 'calc', 'title': 'Margin calculator', 'calc': [['Paid for it', '£6.00'], ['Shipping', '£3.50'], ['Packing', '£1.00'], ['List it at', '£22.00']], 'profit': '£11.50', 'sub': 'Profit'}
    t6 = b.tw(6, 'margin')
    b.go('room', [K([-0.8, 1.55, 4.8], [0.4, 1.45, 0.4], 46)], [P('jay', -0.9, 0.8, [[0, 'smile'], [b.tw(6, 'price'), 'grin']], [[0, 'point']])],
         [SCR([0.55, 1.5, 0.5], [[0, good]], 0.95, 1.4, -0.15, pxw=760)], fx=[FX(b.tw(6, 'price'), 'check', [0.55, 2.4, 0.5], 0.45, 1.5)])
    b.go('room', [mid()], [P('jay', -1.1, 0.8, [[0, 'grin']], [[0, 'cheer']], hop=[[0.2, 3]])], [END('omnivaleur.com', '7 days free')])
    b.write()


ALL = {f.__name__: f for f in (commentary, signs, fourminutes)}
if __name__ == '__main__':
    for n in sys.argv[1:] or list(ALL): ALL[n]()
