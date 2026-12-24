"""stick_specs.py: shotlijsten voor de 2D-stickstijl (Stick.tsx). python3 stick_specs.py [namen...]
Schrijft ~/shorts-3d/src/videos/stick/specs/<naam>.json en index.ts."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'reseller3d'))
from build_specs import load, FPS
OUT = os.path.expanduser('~/shorts-3d/src/videos/stick/specs'); os.makedirs(OUT, exist_ok=True)

class S:
    def __init__(self, name): self.name = name; self.sh, self.words = load(name); self.shots = []; self.sfx = []
    def tw(self, i, sub, d=0.0):
        a, b = self.sh['shots'][i][0] / FPS, self.sh['shots'][i][1] / FPS
        for w in self.words:
            if a - 0.2 <= w['s'] < b and sub.lower() in w['w'].lower(): return round(max(0, w['s'] - a + d), 2)
        raise SystemExit(f'woord niet gevonden: {sub} in shot {i}')
    def shot(self, bg, cast, items=None, scene='room', zoom=(1.0, 1.1), pan=(0, 0), shake=0, flash=False, sfx=()):
        i = len(self.shots); a, b = self.sh['shots'][i]
        self.shots.append(dict(a=a, b=b, bg=bg, scene=scene, cast=cast, items=items or [], zoom=list(zoom), pan=list(pan), shake=shake, flash=flash))
        self.sfx.append([round(a / FPS, 2), 'whoosh'])
        for t, k in sfx: self.sfx.append([round(a / FPS + t, 2), k])
        for it in items or []: self.sfx.append([round(a / FPS + it.get('t', 0), 2), 'pop'])
    def write(self):
        assert len(self.shots) == len(self.sh['shots']), (len(self.shots), len(self.sh['shots']))
        spec = dict(name=self.name, total=self.sh['total'], shots=self.shots, sfx=sorted(self.sfx))
        json.dump({'spec': spec, 'words': self.words}, open(f'{OUT}/{self.name}.json', 'w'))
        names = sorted(f[:-5] for f in os.listdir(OUT) if f.endswith('.json'))
        imp = '\n'.join(f'import s{i} from "./{n}.json";' for i, n in enumerate(names))
        body = ', '.join(f'"{n}": mk(s{i})' for i, n in enumerate(names))
        open(f'{OUT}/index.ts', 'w').write(f'{imp}\nconst mk = (j: any) => ({{ spec: j.spec, words: j.words }});\nexport default {{ {body} }} as Record<string, {{ spec: any; words: any }}>;\n')
        print(self.name, len(self.shots), 'shots', self.sh['total'] / FPS, 's')

def title(t, text, y=0.2, bg='#ffd23f', color='#1a1020', size=1.0): return dict(kind='title', text=text, x=0.5, y=y, t=t, bg=bg, color=color, size=size)
def emoji(t, e, x=0.5, y=0.4, size=1.0, rot=0): return dict(kind='emoji', text=e, x=x, y=y, t=t, size=size, rot=rot)
def card(t, a, b, x=0.5, y=0.3, bg='#3fbf6a'): return dict(kind='card', text=a, sub=b, x=x, y=y, t=t, bg=bg)
def num(t, text, x=0.5, y=0.3, color='#fff', size=1.0): return dict(kind='num', text=text, x=x, y=y, t=t, color=color, size=size)
HERO = dict(id='you', color='#3b8be8', hair='#3a2a1f')
def hero(x=0.5, **k): return {**HERO, 'x': x, **k}
BUYER = dict(id='buyer', color='#2fa86a', hair='#d9a441')
def buyer(x=0.5, **k): return {**BUYER, 'x': x, **k}

def rules1():
    s = S('rules1'); N, SH = '#1b2250', '#262c66'
    s.shot(N, [hero(0.5, ex='neutral', talk=True, enter='pop')], [title(s.tw(0, 'Night'), 'NIGHT 1 OF 7', 0.1), title(s.tw(0, 'rules'), '7 RULES', 0.2, '#e8553b', '#fff', 0.8)], 'night', (1.0, 1.12))
    s.shot(SH, [hero(0.36, ex='scared', pose='stop', talk=True)], [title(0, 'RULE 1', 0.1, '#e8553b', '#fff'), emoji(s.tw(1, 'parcels'), '📦', 0.82, 0.5, 1.2), emoji(s.tw(1, 'know'), '👀', 0.82, 0.36, 0.9)], 'shelf', (1.0, 1.1))
    s.shot(N, [hero(0.4, ex='neutral', pose='point', talk=True)], [title(0, 'RULE 2', 0.1, '#e8553b', '#fff'), emoji(s.tw(2, 'three'), '🌙', 0.84, 0.3, 1.0), num(s.tw(2, 'three'), '3 AM', 0.74, 0.5, '#ffd23f', 0.6)], 'night', (1.0, 1.1))
    s.shot(N, [hero(0.5, ex='shock', pose='phone', hold='📱')], [card(s.tw(3, 'Is'), 'New message', 'Is this still available?', 0.5, 0.1)], 'night', (1.08, 1.2), shake=14, flash=True, sfx=[(0.1, 'ping')])
    s.shot(SH, [hero(0.5, ex='scared', pose='idle', talk=True)], [emoji(0.2, '🕸️', 0.2, 0.12, 1.3), emoji(s.tw(4, 'October'), '🍂', 0.84, 0.5, 1.0)], 'shelf', (1.0, 1.15))
    s.shot(N, [hero(0.5, ex='sad', pose='phone', hold='📱', talk=True)], [], 'night', (1.0, 1.15))
    s.shot(SH, [hero(0.5, ex='shock', pose='shrug', talk=True)], [emoji(s.tw(6, 'Where'), '❓', 0.5, 0.12, 1.6)], 'void', (1.0, 1.2), shake=10, sfx=[(0.1, 'thud')])
    s.shot(N, [hero(0.5, ex='grin', pose='point', talk=True)], [title(s.tw(7, 'Follow'), 'NIGHT 2 TOMORROW', 0.1, '#ffd23f')], 'night', (1.0, 1.1))
    s.write()

def dilemma():
    s = S('dilemma'); WARM, CALM, ALERT = '#ffd9a0', '#bfe3ff', '#ffb7b7'
    s.shot(WARM, [hero(0.5, ex='smile', pose='hold', hold='👕', talk=True, enter='pop')], [title(0.2, '£3 BAG', 0.1, '#3fbf6a', '#fff')], 'room', (1.0, 1.1))
    s.shot(WARM, [hero(0.34, ex='neutral', pose='phone', hold='📱'), buyer(0.74, ex='smile', pose='idle', talk=True, enter='slide')], [card(s.tw(1, 'Is'), 'New message', 'Is that a real one? £20?', 0.5, 0.1)], 'room', (1.0, 1.1), sfx=[(0.2, 'ping')])
    s.shot(CALM, [hero(0.5, ex='shock', pose='hold', hold='👕', talk=True)], [num(s.tw(2, 'four'), '£400', 0.5, 0.12, '#fff', 0.9)], 'void', (1.05, 1.2), shake=10)
    s.shot(CALM, [buyer(0.5, ex='smile', pose='cheer', talk=True)], [emoji(s.tw(3, 'life'), '⭐', 0.5, 0.12, 1.2)], 'void', (1.0, 1.15))
    s.shot(CALM, [buyer(0.5, ex='sad', pose='hips', talk=True)], [emoji(s.tw(4, 'nice'), '🎓', 0.5, 0.12, 1.2)], 'void', (1.0, 1.15))
    s.shot(ALERT, [hero(0.5, ex='scared', pose='shrug', talk=True)], [emoji(0.2, '🤫', 0.5, 0.1, 1.3)], 'room', (1.0, 1.15))
    s.shot(WARM, [hero(0.3, ex='sad', pose='hold', hold='👕'), hero(0.7, ex='neutral', pose='phone', hold='💷', id='you2', color='#3b8be8')], [], 'room', (1.0, 1.1))
    s.shot(ALERT, [buyer(0.5, ex='sad', pose='phone', hold='📱', talk=True)], [emoji(s.tw(7, 'typing'), '💬', 0.7, 0.3, 1.2)], 'void', (1.0, 1.2), shake=8)
    s.shot(CALM, [hero(0.5, ex='smile', pose='hold', hold='🌍', talk=True)], [], 'void', (1.0, 1.1))
    s.shot(WARM, [hero(0.3, ex='neutral', pose='point', talk=True)], [title(0.1, 'SELL', 0.09, '#3fbf6a', '#fff', 0.7), title(s.tw(9, 'tell'), 'OR TELL?', 0.2, '#e8553b', '#fff', 0.8)], 'room', (1.0, 1.1))
    s.write()

def whydouble():
    s = S('whydouble'); BG = '#c9f0ff'
    s.shot(BG, [hero(0.5, ex='neutral', pose='hips', talk=True, enter='pop')], [title(0.1, 'WHY TWICE?', 0.1, '#ffd23f')], 'room', (1.0, 1.1))
    s.shot(BG, [hero(0.5, ex='smile', pose='point', talk=True)], [emoji(s.tw(1, 'maths'), '🧮', 0.82, 0.3, 1.2)], 'room', (1.0, 1.12))
    s.shot(BG, [hero(0.5, ex='neutral', pose='hold', hold='🧥', talk=True)], [card(s.tw(2, 'jacket'), 'Vinted', 'Jacket, £20', 0.5, 0.07, '#09b1ba'), card(s.tw(2, 'three'), 'eBay', 'Jacket, £20', 0.5, 0.15, '#e8963a'), card(s.tw(2, 'only'), 'Other app', 'Jacket, £20', 0.5, 0.23, '#9aa0ab')], 'room', (1.0, 1.08))
    s.shot('#ffe3b0', [buyer(0.28, ex='smile', pose='phone', hold='💷'), buyer(0.72, ex='smile', pose='phone', hold='💷', id='buyer2', color='#9b59d0')], [emoji(s.tw(3, 'Both'), '✅', 0.5, 0.12, 1.2)], 'room', (1.0, 1.1), sfx=[(0.5, 'ping')])
    s.shot('#ffd2d2', [hero(0.5, ex='shock', pose='shrug', hold='🧥', talk=True)], [emoji(s.tw(4, 'one'), '1️⃣', 0.5, 0.12, 1.4)], 'room', (1.0, 1.2), shake=12, sfx=[(0.1, 'thud')])
    s.shot('#ffd2d2', [hero(0.4, ex='sad', pose='hold', hold='✉️', talk=True), buyer(0.8, ex='angry', pose='fists', enter='slide')], [], 'room', (1.0, 1.1))
    s.shot(BG, [hero(0.5, ex='grin', pose='phone', hold='📱', talk=True)], [card(s.tw(6, 'sells'), 'Sold: jacket', 'Removed from your other apps', 0.5, 0.2, '#3fbf6a')], 'room', (1.0, 1.1), sfx=[(0.4, 'ding')])
    s.shot(BG, [hero(0.34, ex='smile', pose='point', talk=True)], [title(0.1, 'OMNIVALEUR.COM', 0.1, '#3fbf6a', '#fff', 0.9), title(s.tw(7, 'seven'), '7 DAYS FREE', 0.2, '#ffd23f')], 'room', (1.0, 1.1))
    s.write()


# ---- NL-reeks 24-12-2026 (vier vormen voor de test "zeven vormen"): regels, dilemma, chatverhaal, tekstanimatie ----
def big(t, text, x=0.5, y=0.3, color='#fff', size=1.0): return dict(kind='big', text=text, x=x, y=y, t=t, color=color, size=size)
def bubble(t, text, side, y): return dict(kind='bubble', text=text, sub=side, x=0.8 if side == 'l' else 0.2, y=y, t=t)

def nl_regels1():
    s = S('nl-regels1'); N, SH = '#1b2250', '#262c66'
    s.shot(N, [hero(0.5, ex='neutral', talk=True, enter='pop')], [title(s.tw(0, 'Nacht'), 'NACHT 1 VAN 7', 0.1), title(s.tw(0, 'regels'), '7 REGELS', 0.2, '#e8553b', '#fff', 0.8)], 'night', (1.0, 1.12))
    s.shot(SH, [hero(0.36, ex='scared', pose='stop', talk=True)], [title(0, 'REGEL 1', 0.1, '#e8553b', '#fff'), emoji(s.tw(1, 'pakketjes'), '📦', 0.82, 0.5, 1.2), emoji(s.tw(1, 'kijkt'), '👀', 0.82, 0.36, 0.9)], 'shelf', (1.0, 1.1))
    s.shot(N, [hero(0.4, ex='neutral', pose='point', talk=True)], [title(0, 'REGEL 2', 0.1, '#e8553b', '#fff'), emoji(s.tw(2, 'drie'), '🌙', 0.84, 0.3, 1.0), num(s.tw(2, 'drie'), '3 UUR', 0.74, 0.5, '#ffd23f', 0.6)], 'night', (1.0, 1.1))
    s.shot(N, [hero(0.5, ex='shock', pose='phone', hold='📱')], [card(s.tw(3, 'trilt'), 'Nieuw bericht', 'Is die jas nog te koop?', 0.5, 0.1)], 'night', (1.08, 1.2), shake=14, flash=True, sfx=[(0.1, 'ping')])
    s.shot(SH, [hero(0.5, ex='scared', pose='idle', talk=True)], [emoji(0.2, '🕸️', 0.2, 0.12, 1.3), emoji(s.tw(4, 'oktober'), '🍂', 0.84, 0.5, 1.0)], 'shelf', (1.0, 1.15))
    s.shot(N, [hero(0.5, ex='sad', pose='phone', hold='📱', talk=True)], [], 'night', (1.0, 1.15))
    s.shot(SH, [hero(0.5, ex='shock', pose='shrug', talk=True)], [emoji(s.tw(6, 'Waar'), '❓', 0.5, 0.12, 1.6)], 'void', (1.0, 1.2), shake=10, sfx=[(0.1, 'thud')])
    s.shot(N, [hero(0.5, ex='grin', pose='point', talk=True)], [title(s.tw(7, 'Volg'), 'NACHT 2 MORGEN', 0.1, '#ffd23f')], 'night', (1.0, 1.1))
    s.write()

def nl_dilemma():
    s = S('nl-dilemma'); WARM, CALM, ALERT = '#ffd9a0', '#bfe3ff', '#ffb7b7'
    s.shot(WARM, [hero(0.5, ex='smile', pose='hold', hold='🎮', talk=True, enter='pop')], [title(0.2, '€ 4 KRINGLOOP', 0.1, '#3fbf6a', '#fff')], 'room', (1.0, 1.1))
    s.shot(WARM, [hero(0.5, ex='shock', pose='hold', hold='📼', talk=True)], [emoji(s.tw(1, 'verpakking'), '✨', 0.8, 0.3, 1.3)], 'room', (1.0, 1.15))
    s.shot(WARM, [hero(0.34, ex='neutral', pose='phone', hold='📱'), buyer(0.74, ex='smile', pose='idle', talk=True, enter='slide')], [card(s.tw(2, 'stuurt'), 'Nieuw bericht', 'Dertig euro voor alles?', 0.5, 0.1)], 'room', (1.0, 1.1), sfx=[(0.2, 'ping')])
    s.shot(CALM, [hero(0.5, ex='shock', pose='phone', hold='📱', talk=True)], [num(s.tw(3, 'honderden'), '€ 100+', 0.5, 0.22, '#fff', 0.8)], 'void', (1.05, 1.2), shake=10)
    s.shot(CALM, [buyer(0.5, ex='smile', pose='cheer', talk=True)], [emoji(s.tw(4, 'aardig'), '🎓', 0.5, 0.12, 1.2)], 'void', (1.0, 1.15))
    s.shot(ALERT, [hero(0.5, ex='scared', pose='shrug', talk=True)], [emoji(0.2, '🤫', 0.5, 0.1, 1.3)], 'room', (1.0, 1.15))
    s.shot(ALERT, [buyer(0.5, ex='sad', pose='phone', hold='📱', talk=True)], [emoji(s.tw(6, 'typt'), '💬', 0.7, 0.3, 1.2)], 'void', (1.0, 1.2), shake=8)
    s.shot(CALM, [hero(0.5, ex='smile', pose='hold', hold='🌍', talk=True)], [], 'void', (1.0, 1.1))
    s.shot(WARM, [hero(0.3, ex='neutral', pose='point', talk=True)], [title(0.1, 'VERKOPEN', 0.09, '#3fbf6a', '#fff', 0.7), title(s.tw(8, 'vertellen'), 'OF VERTELLEN?', 0.2, '#e8553b', '#fff', 0.8)], 'room', (1.0, 1.1))
    s.write()

def nl_chat():
    s = S('nl-chat'); BG = '#e9eef7'; msgs = []
    def view(new, extra=()):
        """de laatste vijf berichten, de oude staan er al, de nieuwe ploppen op hun woord"""
        for m in new: msgs.append(m)
        vis = msgs[-4:]; items = []
        for k, (side, text, t) in enumerate(vis):
            items.append(bubble(t if (side, text, t) in new else 0, text, side, 0.2 + k * 0.1))
        return items + list(extra)
    s.shot(BG, [], [title(0.2, 'GEBASEERD OP EEN WAAR VERHAAL', 0.1, '#e8553b', '#fff', 0.6), emoji(s.tw(0, 'koper'), '💬', 0.5, 0.5, 1.6)], 'chat', (1.0, 1.05))
    s.shot(BG, [], view([('l', 'Is hij nog beschikbaar?', s.tw(1, 'Is'))]), 'chat', (1.0, 1.05), sfx=[(0.1, 'ping')])
    s.shot(BG, [], view([('r', 'Ja', s.tw(2, 'zegt')), ('l', 'Kan hij morgen?', s.tw(2, 'kan')), ('r', 'Ja', s.tw(2, 'ja', 1.2))]), 'chat', (1.0, 1.05), sfx=[(0.1, 'ping')])
    s.shot(BG, [], view([('l', 'Ik ben er om 8 uur', s.tw(3, 'schrijft'))]), 'chat', (1.0, 1.05), sfx=[(0.1, 'ping')])
    s.shot(BG, [], view([], [big(s.tw(4, 'Acht'), '20:00', 0.5, 0.82, '#ffd23f', 0.8), big(s.tw(4, 'Niemand'), 'NIEMAND', 0.5, 0.92, '#fff', 0.7)]), 'chat', (1.0, 1.08), shake=6)
    s.shot(BG, [], view([('l', 'Sorry, wie bent u?', s.tw(5, 'sorry'))]), 'chat', (1.0, 1.05), shake=10, flash=True, sfx=[(0.1, 'ping')])
    s.shot(BG, [], view([('r', 'De verkoper van de bank', s.tw(6, 'schrijft')), ('l', 'Welke bank?', s.tw(6, 'welke'))]), 'chat', (1.0, 1.05), sfx=[(0.1, 'ping')])
    s.shot('#ffd2d2', [], [big(s.tw(7, 'negen'), '9 x JA', 0.5, 0.4, '#fff', 1.4), emoji(s.tw(7, 'niet'), '🤦', 0.5, 0.65, 1.8)], 'void', (1.0, 1.2), shake=10)
    s.shot(BG, [], [title(s.tw(8, 'Volg'), 'DEEL 2 MORGEN', 0.4, '#ffd23f'), emoji(s.tw(8, 'bank'), '🛋️', 0.5, 0.6, 1.6)], 'void', (1.0, 1.1))
    s.write()

def nl_tekst():
    s = S('nl-tekst'); C = ['#ff6b6b', '#4d96ff', '#6bcb77', '#ffb703', '#9b5de5', '#ef476f', '#118ab2']
    s.shot(C[0], [], [big(s.tw(0, 'Vijf'), '5', 0.5, 0.3, '#fff', 2.2), title(s.tw(0, 'reseller'), 'JE BENT EEN RESELLER', 0.55, '#ffd23f', '#1a1020', 0.9), emoji(s.tw(0, 'vierde'), '💔', 0.5, 0.78, 1.5)], 'void', (1.0, 1.1))
    s.shot(C[1], [], [big(0.05, '1', 0.5, 0.25, '#fff', 2.4), title(s.tw(1, 'merkjes'), 'EERST DE MERKJES', 0.55, '#ffd23f'), emoji(s.tw(1, 'kringloop'), '🏷️', 0.5, 0.8, 1.6)], 'void', (1.0, 1.1))
    s.shot(C[2], [], [big(0.05, '2', 0.5, 0.25, '#fff', 2.4), title(s.tw(2, 'tape'), 'VEEL TAPE, GEEN TAPE', 0.55, '#ffd23f', '#1a1020', 0.85), emoji(s.tw(2, 'nooit'), '📦', 0.5, 0.8, 1.6)], 'void', (1.0, 1.1))
    s.shot(C[3], [], [big(0.05, '3', 0.5, 0.25, '#fff', 2.4), title(s.tw(3, 'pakketje'), 'NOG ÉÉN PAKKETJE', 0.55, '#1a1020', '#ffd23f'), num(s.tw(3, 'negen'), '9', 0.5, 0.8, '#fff', 1.2)], 'void', (1.0, 1.1))
    s.shot(C[5], [], [big(0.05, '4', 0.5, 0.25, '#fff', 2.4), title(s.tw(4, 'online'), 'WAT STAAT ER ONLINE?', 0.55, '#ffd23f', '#1a1020', 0.85), emoji(s.tw(4, 'Niemand'), '❓', 0.5, 0.8, 1.8)], 'void', (1.0, 1.12), shake=8)
    s.shot(C[4], [], [big(0.05, '5', 0.5, 0.25, '#fff', 2.4), title(s.tw(5, 'bank'), 'DE BANK PAST?', 0.55, '#ffd23f', '#1a1020', 0.9), emoji(s.tw(5, 'gefotografeerd'), '🛋️', 0.5, 0.8, 1.6)], 'void', (1.0, 1.1))
    s.shot(C[6], [], [title(s.tw(6, 'Stuur'), 'STUUR DIT DOOR', 0.4, '#ffd23f'), emoji(s.tw(6, 'reseller'), '📲', 0.5, 0.65, 1.8)], 'void', (1.0, 1.1))
    s.write()

ALL = {f.__name__: f for f in (rules1, dilemma, whydouble, nl_regels1, nl_dilemma, nl_chat, nl_tekst)}
if __name__ == '__main__':
    for n in sys.argv[1:] or list(ALL): ALL[n]()
