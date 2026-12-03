"""nl_specs.py: shotlijsten van de Nederlandse video's (nl-*), zelfde wereld en hulpjes als build_specs.py. Week 49 (03-12-2026)."""
from build_specs import B as _B, K, P, FX, SCR, SITES, YEL

class B(_B):
    """Zelfde als build_specs.B, maar tekstpillen krijgen plek en grootte uit het camerabeeld: midden boven, ca. de helft van
    de beeldbreedte, één tegelijk (stills 03-12: pillen op x=+-0.8 en y=2.7 vielen buiten beeld)."""
    def shot(self, cam, cast=None, screens=None, fx=None, **kw):
        super().shot(cam, cast, screens, fx, **kw)
        import math
        s = self.shots[-1]; pills = sorted([f for f in s['fx'] if f['kind'] == 'pill'], key=lambda f: f['t'])
        for k, f in enumerate(pills):
            key = [c for c in s['cam'] if c['t'] <= f['t'] + 0.01][-1]
            d = math.dist(key['pos'], key['look']); hh = math.tan(math.radians(key['fov'] / 2)) * max(1.0, d - 0.3); hw = hh * 9 / 16
            if screens:
                f['size'] = round(0.8 * hw, 2); f['pos'] = [round(key['look'][0] - 0.45 * hw, 2), round(key['look'][1] + 0.55 * hh, 2), f['pos'][2]]
            else:
                f['size'] = round(1.1 * hw, 2); f['pos'] = [round(key['look'][0], 2), round(key['look'][1] + 0.6 * hh, 2), f['pos'][2]]
            if k + 1 < len(pills): f['dur'] = min(f['dur'], max(0.3, pills[k + 1]['t'] - f['t']))

NAMES = ['Vinted', 'Marktplaats', '2dehands', 'eBay', 'Shopify']; COLS = ['#09b1ba', '#f26b21', '#e8963a', '#3f6fb5', '#5d7a3a']
RED, GREEN, GREY, ORANGE, TEAL, BLUE = '#e2453c', '#3fbf6a', '#9aa0ab', '#e8963a', '#12a594', '#4a90e2'
def wide_in(t): return [K([0.5, 2.0, 7.0], [0, 1.3, 0.2], 50, push=0.06), K([0.3, 1.5, 3.8], [0, 1.3, 0.8], 40, t=t, dur=0.7)]
def close(r=0.0, x=0.3): return [K([x, 1.5, 4.2], [0, 1.3, 0.8], 40, roll=r, push=0.06)]
def scam(): return [K([-0.6, 1.5, 4.8], [0.4, 1.45, 0.4], 46, push=0.05)]
def scr(st, h=1.4): return SCR([0.55, 1.5, 0.5], st, 0.95, h, -0.15, pxw=760)
def cta(b, who, l1, l2):
    b.shot([K([0.2, 1.6, 6.6], [0.2, 1.5, 0.3], 48, push=0.03)], [P(who, -1.1, 0.8, [[0, 'grin']], g=[[0, 'cheer']], hop=[[0.2, 3]])],
           [SCR([0.55, 1.55, 0.3], [[0, {'kind': 'cta', 'l1': l1, 'l2': l2}]], 1.0, 1.5, -0.1, pxw=700)], dof={'c': 0})
def endpill(b, i, who, text, bg=TEAL):  # einde zonder Omnivaleur (promo 0)
    b.shot([K([0.6, 1.3, 4.6], [0, 1.3, 0.8], 44, roll=0.03, push=0.05)], [P(who, 0, 0.8, [[0, 'grin'], [1.0, 'laugh']], g=[[0, 'point'], [1.2, 'cheer']], hop=[[1.2, b.dur(i)]])],
           fx=[FX(0.3, 'pill', [0, 2.75, 0.8], 0.9, b.dur(i), text=text, bg=bg), FX(1.0, 'note', [-0.9, 2.3, 0.8], 0.4, 1.6), FX(1.4, 'note', [0.9, 2.4, 0.8], 0.4, 1.6)], dof={'c': 0})
def ll(title, st, ban=None, bc=None, price='€28', hood='#2f4a8a'):
    return {'kind': 'listing', 'title': title, 'price': price, 'hood': hood, 'rows': SITES(st), 'banner': ban, 'bannerCol': bc}

# ------------------------------------------------ nl-avond (Sam, replicatie avonden)
def avond():
    b = B('nl-avond', {'pal': 'c', 'rail': True, 'shelves': True, 'parcels': True, 'desk': True})
    S = lambda **k: P('sam', k.pop('x', 0), k.pop('z', 0.8), **k)
    b.shot(wide_in(b.tw(0, 'avond', -0.3)), [S(ex=[[0, 'neutral'], [b.tw(0, 'avond'), 'nervous']], g=[[0, 'shrug']])],
           fx=[FX(b.tw(0, 'avond'), 'pill', [0, 2.7, 0.8], 0.9, 2.5, text='MIJN AVOND', bg=ORANGE), FX(b.tw(0, 'verkopen'), 'sweat', [0.7, 2.3, 0.8], 0.35, 1.4)], light='golden', dof={'c': 0})
    b.shot(close(0.03), [S(ex=[[0, 'smile'], [b.tw(1, 'Acht'), 'neutral']], g=[[0, 'phone']])],
           fx=[FX(b.tw(1, 'Zeven'), 'pill', [-0.8, 2.7, 0.8], 0.75, 1.6, text="19:00 FOTO'S", bg=BLUE), FX(b.tw(1, 'Acht'), 'pill', [0.8, 2.45, 0.8], 0.75, 2.0, text='20:00 VINTED', bg=COLS[0])], light='golden', dof={'c': 6, 'focus': [0, 1.4, 0.8]})
    pg = lambda ps: {'kind': 'progress', 'title': 'Marktplaats: opnieuw', 'items': [{'n': n, 'p': p} for n, p in zip(['Titel', "Foto's", 'Beschrijving'], ps)]}
    t2 = b.tw(2, 'precies')
    b.shot(scam(), [S(x=-0.9, ex=[[0, 'neutral'], [t2, 'nervous']], g=[[0, 'phone']])],
           [scr([[0, pg([0, 0, 0])], [t2, pg([1, 0, 0])], [t2 + 0.5, pg([1, 1, 0])], [t2 + 1.0, pg([1, 1, 0.6])]], 1.1)],
           fx=[FX(b.tw(2, 'Negen'), 'pill', [-0.9, 2.65, 0.8], 0.7, 2.0, text='21:00', bg=COLS[1])], light='golden', dof={'c': 0})
    b.shot([K([-1.0, 1.2, 4.2], [0, 1.3, 0.7], 44, roll=-0.05, push=0.05), K([1.0, 1.3, 3.8], [0, 1.3, 0.7], 42, roll=0.05, t=b.tw(3, 'Weer', -0.1), cut=True)],
           [S(ex=[[0, 'nervous'], [b.tw(3, 'Weer'), 'dazed']], g=[[0, 'phone'], [b.tw(3, 'Weer'), 'head']])],
           fx=[FX(b.tw(3, 'Tien'), 'pill', [0, 2.7, 0.8], 0.8, 1.6, text='22:00 2DEHANDS', bg=COLS[2]), FX(b.tw(3, 'Weer'), 'sweat', [0.7, 2.3, 0.8], 0.35, 1.5)], kicks=[b.tw(3, 'Weer')], light='golden', dof={'c': 0})
    t4 = b.tw(4, 'vergeten')
    b.shot(scam(), [S(x=-0.9, ex=[[0, 'grin'], [t4, 'shock']], g=[[0, 'cheer'], [t4, 'head']])],
           [scr([[0, ll('Blauwe hoodie, maat M', ['live'] * 5)], [b.tw(4, 'verkocht'), ll('Blauwe hoodie, maat M', ['sold', 'live', 'live', 'live', 'live'], 'VERKOCHT op Vinted', '#ffb400')],
                 [t4 + 0.1, ll('Blauwe hoodie, maat M', ['sold', 'live', 'live', 'live', 'live'], 'Nog online op 4 sites!', RED)]])],
           fx=[FX(b.tw(4, 'Elf'), 'pill', [-0.9, 2.65, 0.8], 0.7, 1.6, text='23:00', bg=GREY), FX(t4 + 0.2, 'exclaim', [-0.4, 2.4, 0.8], 0.45)], kicks=[t4], light='golden', dof={'c': 0})
    t5 = b.tw(5, 'overal')
    b.shot(scam(), [S(x=-0.9, ex=[[0, 'smile'], [t5, 'grin']], g=[[0, 'point']])],
           [scr([[0, ll('Blauwe hoodie, maat M', ['none'] * 5)], [b.tw(5, 'keer'), ll('Blauwe hoodie, maat M', ['posting'] * 5)], [t5, ll('Blauwe hoodie, maat M', ['live'] * 5, 'Overal online', GREEN)]])],
           fx=[FX(t5 + 0.2, 'check', [0.55, 2.4, 0.5], 0.5, 1.6)], dof={'c': 0})
    cta(b, 'sam', 'Volg voor meer', 'herkenbare reseller-ellende')
    b.write()

# ------------------------------------------------ nl-laatsteprijs (Jay, storytime, promo 0)
def laatsteprijs():
    b = B('nl-laatsteprijs', {'pal': 'a', 'rail': True, 'shelves': True, 'parcels': True, 'desk': True})
    J = lambda **k: P('jay', k.pop('x', 0), k.pop('z', 0.8), **k)
    b.shot(wide_in(b.tw(0, 'Vijf', -0.4)), [J(ex=[[0, 'smile'], [b.tw(0, 'Vijf'), 'grin']], g=[[0, 'hold']], item='#c25a7a')],
           fx=[FX(b.tw(0, 'Marktplaats'), 'pill', [-0.8, 2.7, 0.8], 0.75, 2.4, text='MARKTPLAATS', bg=COLS[1]), FX(b.tw(0, 'Vijf'), 'pill', [0.8, 2.45, 0.8], 0.9, 1.8, text='€5', bg=GREEN)], dof={'c': 0})
    t1 = b.tw(1, 'wat')
    b.shot([K([0, 1.55, 4.6], [0, 1.4, 0.5], 50, push=0.04)], [J(ex=[[0, 'smile'], [b.tw(1, 'laatste'), 'shock']], g=[[0, 'phone']])],
           [SCR([0.62, 1.6, 0.9], [[0, {'kind': 'ping', 'app': 'Marktplaats', 'l1': ' ', 'l2': ' ', 'col': COLS[1]}], [t1 - 0.1, {'kind': 'ping', 'app': 'Marktplaats', 'l1': 'Nieuw bericht', 'l2': 'Wat is je laatste prijs?', 'col': COLS[1]}]], 0.6, 0.9, -0.2)],
           fx=[FX(t1, 'ping', [0.62, 2.2, 0.9], 0.35, 0.9), FX(b.tw(1, 'laatste'), 'exclaim', [-0.6, 2.4, 0.8], 0.45)], dof={'c': 0})
    b.shot(close(0, 0.1), [J(ex=[[0, 'stern']], g=[[0, 'shrug']])],
           fx=[FX(b.tw(2, 'Vijf'), 'pill', [0, 2.75, 0.8], 1.0, 2.2, text='€5', bg=RED)], kicks=[b.tw(2, 'laatste')], dof={'c': 8, 'focus': [0, 1.4, 0.8]})
    b.shot([K([1.0, 1.55, 3.4], [1.2, 1.45, 0.8], 38, roll=0.04, push=0.05)], [P('buyerB', 1.2, 0.8, [[0, 'smile'], [b.tw(3, 'misschien'), 'whistle']], g=[[0, 'phone']], scale=0.9)],
           fx=[FX(b.tw(3, 'twee'), 'pill', [1.2, 2.6, 0.8], 0.8, 1.8, text='€2?', bg=GREY), FX(b.tw(3, 'misschien'), 'question', [0.5, 2.3, 0.8], 0.4)], dof={'c': 8, 'focus': [1.2, 1.5, 0.8]})
    b.shot([K([0, 1.6, 5.4], [0, 1.3, 0.5], 46, push=0.07)], [J(ex=[[0, 'neutral'], [b.tw(4, 'nooit'), 'dazed']], g=[[0, 'phone']])],
           fx=[FX(0.1, 'pill', [-0.8, 2.75, 0.8], 0.7, 1.6, text='MORGEN', bg=GREY), FX(b.tw(4, 'Overmorgen'), 'pill', [0.8, 2.5, 0.8], 0.7, 1.6, text='OVERMORGEN', bg=GREY),
               FX(b.tw(4, 'nooit'), 'pill', [0, 2.95, 0.8], 0.9, 1.5, text='NOOIT', bg=RED)], kicks=[b.tw(4, 'nooit')], light='golden', dof={'c': 0})
    b.shot([K([0.6, 1.2, 4.2], [0, 1.3, 0.8], 42, roll=-0.04, push=0.05)], [J(ex=[[0, 'pained']], g=[[0, 'hold']], item='#c25a7a')],
           fx=[FX(0.3, 'sweat', [0.7, 2.3, 0.8], 0.35, 1.6)], light='golden', sunAz=30, dof={'c': 6, 'focus': [0, 1.4, 0.8]})
    endpill(b, 6, 'jay', 'STUUR DOOR', COLS[1])
    b.write()

# ------------------------------------------------ nl-foto (Mina, tip, promo 0)
def foto():
    b = B('nl-foto', {'pal': 'b', 'rail': True, 'shelves': False, 'parcels': True, 'desk': True})
    M = lambda **k: P('mina', k.pop('x', 0), k.pop('z', 0.8), **k)
    b.shot(wide_in(b.tw(0, 'niemand', -0.3)), [M(ex=[[0, 'neutral'], [b.tw(0, 'niemand'), 'nervous']], g=[[0, 'phone']])],
           fx=[FX(b.tw(0, 'niemand'), 'pill', [0, 2.7, 0.8], 0.8, 2.0, text='0 KLIKS', bg=GREY), FX(b.tw(0, 'trui', -0.1), 'question', [0.8, 2.3, 0.8], 0.45)], dof={'c': 0})
    b.shot(close(0.03), [M(ex=[[0, 'smile'], [b.tw(1, 'foto'), 'grin']], g=[[0, 'hold'], [b.tw(1, 'foto'), 'point']], item=YEL)],
           fx=[FX(b.tw(1, 'foto'), 'pill', [0, 2.75, 0.8], 0.9, 1.6, text='FOTO 1', bg=YEL)], kicks=[b.tw(1, 'foto')], dof={'c': 6, 'focus': [0, 1.4, 0.8]})
    b.shot([K([-0.8, 1.2, 4.4], [0, 1.3, 0.7], 44, roll=-0.05, push=0.05)], [M(ex=[[0, 'pained']], g=[[0, 'shrug']])],
           fx=[FX(b.tw(2, 'Donkere'), 'pill', [-0.8, 2.7, 0.8], 0.7, 1.6, text='DONKER', bg=GREY), FX(b.tw(2, 'rommelig'), 'pill', [0.8, 2.45, 0.8], 0.7, 1.4, text='ROMMEL', bg=GREY),
               FX(b.tw(2, 'Doorscrollen'), 'cross', [0, 2.9, 0.8], 0.55, 1.4)], kicks=[b.tw(2, 'Doorscrollen')], light='golden', dof={'c': 0})
    b.shot([K([0.4, 1.55, 5.0], [0, 1.4, 0.6], 44, push=0.05)], [M(ex=[[0, 'grin']], g=[[0, 'point']])],
           fx=[FX(b.tw(3, 'daglicht'), 'pill', [-0.8, 2.75, 0.8], 0.75, 2.4, text='DAGLICHT', bg=YEL), FX(b.tw(3, 'effen'), 'pill', [0.8, 2.5, 0.8], 0.75, 2.0, text='EFFEN MUUR', bg=BLUE),
               FX(b.tw(3, 'hanger'), 'pill', [0, 3.05, 0.8], 0.75, 1.6, text='AAN EEN HANGER', bg=GREEN), FX(b.tw(3, 'hanger', 0.3), 'check', [0.9, 2.2, 0.8], 0.45, 1.3)], light='golden', sunAz=30, dof={'c': 0})
    b.shot([K([0.3, 1.5, 4.0], [0, 1.3, 0.8], 40, push=0.07), K([-0.3, 1.5, 3.6], [0, 1.3, 0.8], 38, t=b.tw(4, 'Derde', -0.1), cut=True)], [M(ex=[[0, 'smile']], g=[[0, 'hold']], item=YEL)],
           fx=[FX(b.tw(4, 'Tweede'), 'pill', [0, 2.75, 0.8], 0.8, 1.9, text='FOTO 2: LABEL', bg=TEAL), FX(b.tw(4, 'Derde'), 'pill', [0, 2.75, 0.8], 0.8, 1.9, text='FOTO 3: STOF', bg=TEAL)], dof={'c': 6, 'focus': [0, 1.4, 0.8]})
    b.shot([K([0.2, 1.55, 3.6], [0.9, 1.45, 0.8], 40, push=0.05)], [P('buyerC', 0.9, 0.8, [[0, 'neutral'], [b.tw(5, 'lezen'), 'smile']], g=[[0, 'phone']], scale=0.9)],
           fx=[FX(b.tw(5, 'kijken'), 'pill', [0.9, 2.65, 0.8], 0.75, 1.4, text='1. KIJKEN', bg=BLUE), FX(b.tw(5, 'lezen'), 'pill', [0.9, 2.35, 0.8], 0.75, 1.2, text='2. LEZEN', bg=GREY)], dof={'c': 8, 'focus': [0.9, 1.5, 0.8]})
    endpill(b, 6, 'mina', 'STUUR DOOR', COLS[0])
    b.write()

# ------------------------------------------------ nl-dubbel (Jay, mini-drama, promo 2)
def dubbel():
    b = B('nl-dubbel', {'pal': 'd', 'rail': True, 'shelves': True, 'parcels': True, 'desk': True})
    J = lambda **k: P('jay', k.pop('x', 0), k.pop('z', 0.8), **k)
    td = b.tw(0, 'dezelfde')
    b.shot([K([0.6, 2.3, 7.0], [0, 1.2, 0.2], 50, push=0.07), K([0.2, 1.5, 3.6], [0, 1.25, 0.8], 38, t=td - 0.3, dur=0.6)],
           [J(ex=[[0, 'neutral'], [td, 'shock']], g=[[0, 'phone']], hop=[[td, td + 0.5]])],
           fx=[FX(td, 'exclaim', [0.7, 2.35, 0.8], 0.5), FX(b.tw(0, 'tien'), 'pill', [0, 2.7, 0.8], 0.9, 1.6, text='2x VERKOCHT', bg=RED)], kicks=[td], dof={'c': 6, 'focus': [0, 1.3, 0.8]})
    pv = lambda app, col: {'kind': 'ping', 'app': app, 'l1': 'Verkocht!', 'l2': 'Blauwe hoodie · €28', 'col': col}
    b.shot([K([0, 1.55, 4.6], [0, 1.4, 0.5], 50, push=0.04)], [J(ex=[[0, 'neutral'], [b.tw(1, 'Marktplaats'), 'nervous']], g=[[0, 'phone']])],
           [SCR([-0.62, 1.6, 0.9], [[0, {'kind': 'ping', 'app': ' ', 'l1': ' ', 'l2': ' ', 'col': '#dddddd'}], [b.tw(1, 'Vinted', -0.2), pv('Vinted', COLS[0])]], 0.5, 0.88, 0.25),
            SCR([0.62, 1.6, 0.9], [[0, {'kind': 'ping', 'app': ' ', 'l1': ' ', 'l2': ' ', 'col': '#dddddd'}], [b.tw(1, 'Marktplaats', -0.2), pv('Marktplaats', COLS[1])]], 0.5, 0.88, -0.25)],
           [FX(b.tw(1, 'Vinted'), 'ping', [-0.62, 2.2, 0.9], 0.35, 0.9), FX(b.tw(1, 'Marktplaats'), 'ping', [0.62, 2.2, 0.9], 0.35, 0.9)], dof={'c': 8, 'focus': [0, 1.4, 0.8]})
    b.shot(close(-0.04), [J(ex=[[0, 'nervous'], [b.tw(2, 'één'), 'pained']], g=[[0, 'hold']], item='#2f4a8a')],
           fx=[FX(b.tw(2, 'één'), 'pill', [0, 2.75, 0.8], 0.8, 1.4, text='MAAR 1', bg=RED)], kicks=[b.tw(2, 'één')], dof={'c': 6, 'focus': [0, 1.4, 0.8]})
    tr = b.tw(3, 'review')
    b.shot([K([0.4, 1.55, 3.9], [0.4, 1.5, 0.8], 40, roll=0.04, push=0.05)],
           [P('buyerB', 1.3, 0.8, [[0, 'stern']], g=[[0, 'phone']], scale=0.9), P('jay', -0.5, 0.8, [[0, 'pained']], g=[[0, 'shrug']], scale=0.85)],
           fx=[FX(b.tw(3, 'Geld'), 'pill', [-0.5, 2.6, 0.8], 0.7, 1.4, text='GELD TERUG', bg=GREY), FX(tr, 'stars', [1.3, 2.5, 0.8], 0.8, 1.8, n=1)], kicks=[tr], dof={'c': 8, 'focus': [1.0, 1.5, 0.8]})
    t4 = b.tw(4, 'overal')
    hp = lambda q: {'kind': 'progress', 'title': 'Met de hand plaatsen', 'items': [{'n': n, 'p': max(0.05, min(1, q - i * 0.5))} for i, n in enumerate(NAMES)]}
    b.shot(scam(), [J(x=-0.9, ex=[[0, 'neutral'], [t4, 'dazed']], g=[[0, 'phone'], [t4 + 0.4, 'head']])],
           [scr([[0, hp(0.3)]] + [[t4 - 0.4 + q * 0.25, hp(0.3 + q * 0.25)] for q in range(1, 8)])], fx=[FX(t4 + 0.3, 'sweat', [-0.6, 2.4, 0.8], 0.35, 1.4)], dof={'c': 0})
    t5a, t5b = b.tw(5, 'verkoop'), b.tw(5, 'offline')
    h = lambda st, ban=None, bc=None: ll('Blauwe hoodie, maat M', st, ban, bc)
    b.shot([K([-0.9, 1.55, 4.8], [0.4, 1.45, 0.4], 46, push=0.05)], [J(x=-0.9, ex=[[0, 'smile'], [t5b, 'grin']], g=[[0, 'point']])],
           [scr([[0, h(['live'] * 5)], [t5a + 0.2, h(['sold', 'live', 'live', 'live', 'live'], 'VERKOCHT op Vinted', '#ffb400')], [t5b, h(['sold', 'removed', 'removed', 'removed', 'removed'], 'Overal offline gehaald', GREEN)]])],
           fx=[FX(t5b + 0.2, 'check', [0.55, 2.4, 0.5], 0.5, 1.6)], dof={'c': 0})
    cta(b, 'jay', 'omnivaleur.com/nl', '7 dagen gratis')
    b.write()

# ------------------------------------------------ nl-prijs (Mina, feit-mythe, promo 0)
def prijs():
    b = B('nl-prijs', {'pal': 'c', 'rail': True, 'shelves': False, 'parcels': True, 'desk': True})
    M = lambda **k: P('mina', k.pop('x', 0), k.pop('z', 0.8), **k)
    b.shot(wide_in(b.tw(0, 'succes', -0.6)), [M(ex=[[0, 'grin'], [b.tw(0, 'geen'), 'stern']], g=[[0, 'cheer'], [b.tw(0, 'geen'), 'shrug']])],
           fx=[FX(0.15, 'pill', [0, 2.7, 0.8], 0.9, 1.7, text='VERKOCHT IN 5 MIN', bg=GREEN), FX(b.tw(0, 'succes'), 'cross', [0.8, 2.35, 0.8], 0.5, 1.4)], kicks=[b.tw(0, 'succes')], dof={'c': 0})
    b.shot(close(0.04, 0.1), [M(ex=[[0, 'pained']], g=[[0, 'head']])],
           fx=[FX(b.tw(1, 'goedkoop'), 'pill', [0, 2.75, 0.8], 0.9, 1.3, text='TE GOEDKOOP', bg=RED)], kicks=[b.tw(1, 'goedkoop')], dof={'c': 8, 'focus': [0, 1.4, 0.8]})
    tw_ = b.tw(2, 'Weg')
    b.shot([K([0.2, 1.6, 5.2], [0, 1.4, 0.6], 44, push=0.05)],
           [M(x=-0.8, ex=[[0, 'smile'], [tw_, 'shock']], g=[[0, 'hold'], [tw_, 'shrug']], item='#6d7fb0'), P('buyerA', 4.2, 1.0, [[0, 'laugh']], g=[[0, 'cheer']], x1=0.9, z1=0.8, mv=[tw_ - 0.6, tw_ + 0.1])],
           fx=[FX(b.tw(2, 'twaalf'), 'pill', [-0.8, 2.6, 0.8], 0.8, 2.0, text='€12', bg=GREEN), FX(tw_ + 0.1, 'coin', [0.9, 2.5, 0.8], 0.4, 1.4), FX(tw_ + 0.2, 'exclaim', [-0.3, 2.3, 0.8], 0.45)], kicks=[tw_], dof={'c': 0})
    b.shot([K([0.4, 1.55, 4.8], [0, 1.4, 0.6], 44, push=0.06)], [M(ex=[[0, 'neutral'], [b.tw(3, 'niet'), 'stern']], g=[[0, 'point']])],
           fx=[FX(b.tw(3, 'truc'), 'pill', [0, 2.8, 0.8], 0.8, 2.6, text='DE TRUC', bg=YEL), FX(b.tw(3, 'vragen'), 'cross', [0.8, 2.3, 0.8], 0.45, 1.2)], dof={'c': 0})
    b.shot([K([-0.3, 1.5, 4.6], [0, 1.35, 0.7], 42, roll=0.03, push=0.06)], [M(ex=[[0, 'smile'], [b.tw(4, 'maanden'), 'neutral']], g=[[0, 'point']])],
           fx=[FX(b.tw(4, 'verkocht'), 'pill', [-0.8, 2.7, 0.8], 0.75, 3.0, text='ECHT VERKOCHT', bg=GREEN), FX(b.tw(4, 'verkocht', 0.3), 'check', [-0.8, 2.25, 0.8], 0.4, 1.4),
               FX(b.tw(4, 'maanden'), 'pill', [0.8, 2.45, 0.8], 0.75, 1.6, text='MAANDEN ONLINE', bg=GREY), FX(b.tw(4, 'maanden', 0.3), 'cross', [0.8, 2.0, 0.8], 0.4, 1.2)], dof={'c': 0})
    b.shot([K([0.6, 1.2, 4.3], [0, 1.3, 0.8], 42, roll=-0.04, push=0.06)], [M(ex=[[0, 'neutral'], [b.tw(5, 'geld'), 'shock']], g=[[0, 'shrug']])],
           fx=[FX(b.tw(5, 'geld'), 'pill', [0, 2.75, 0.8], 0.85, 1.6, text='GELD LATEN LIGGEN', bg=RED), FX(b.tw(5, 'geld'), 'coin', [-0.9, 2.2, 0.8], 0.4, 1.6, rise=-0.2), FX(b.tw(5, 'geld', 0.3), 'coin', [0.9, 2.4, 0.8], 0.4, 1.6, rise=-0.2)], dof={'c': 0})
    endpill(b, 6, 'mina', 'VOLG VOOR TIPS', TEAL)
    b.write()

# ------------------------------------------------ nl-overzicht (Jade, korte test, promo 1)
def overzicht():
    b = B('nl-overzicht', {'pal': 'b', 'rail': True, 'shelves': True, 'parcels': True, 'desk': True})
    Jd = lambda **k: P('jade', k.pop('x', 0), k.pop('z', 0.8), **k)
    b.shot(wide_in(b.tw(0, 'online', -0.3)), [Jd(ex=[[0, 'smile'], [b.tw(0, 'Zonder'), 'neutral']], g=[[0, 'point']])],
           fx=[FX(b.tw(0, 'Hoeveel'), 'question', [0.8, 2.5, 0.8], 0.5, 2.6), FX(b.tw(0, 'Zonder'), 'pill', [0, 2.75, 0.8], 0.8, 1.4, text='ZONDER TE KIJKEN', bg=BLUE)], dof={'c': 0})
    t1 = b.tw(1, 'drie')
    b.shot(close(0.03), [Jd(ex=[[0, 'smile'], [t1, 'shock']], g=[[0, 'shrug'], [t1, 'head']])],
           fx=[FX(b.tw(1, 'twintig'), 'pill', [-0.8, 2.7, 0.8], 0.8, 1.6, text='20?', bg=GREY), FX(t1, 'pill', [0.8, 2.5, 0.8], 1.0, 1.8, text='43', bg=RED)], kicks=[t1], dof={'c': 6, 'focus': [0, 1.4, 0.8]})
    ts = b.tw(2, 'sites')
    pos = [[-0.9, 2.5, 0.7], [0.9, 2.7, 0.7], [0, 3.0, 0.7]]
    b.shot([K([0.3, 1.5, 5.2], [0, 1.4, 0.5], 46, push=0.06)], [Jd(ex=[[0, 'neutral'], [b.tw(2, 'maanden'), 'nervous']], g=[[0, 'shrug']])],
           fx=[FX(ts - 0.4 + i * 0.25, 'pill', pos[i], 0.6, 2.2, text=NAMES[i], bg=COLS[i]) for i in range(3)] + [FX(b.tw(2, 'maanden'), 'sweat', [0.7, 2.3, 0.8], 0.35, 1.3)], dof={'c': 0})
    b.shot([K([0.6, 1.2, 4.3], [0, 1.3, 0.8], 42, roll=-0.04, push=0.06)], [Jd(ex=[[0, 'pained']], g=[[0, 'shrug']])],
           fx=[FX(0.2, 'pill', [0, 2.75, 0.8], 0.8, 2.6, text='LIGT STIL', bg=ORANGE), FX(b.tw(3, 'geld'), 'coin', [-0.9, 2.2, 0.8], 0.4, 1.6, rise=-0.2), FX(b.tw(3, 'geld', 0.3), 'coin', [0.9, 2.4, 0.8], 0.4, 1.6, rise=-0.2)], dof={'c': 0})
    rows = [{'n': 'Spijkerjas', 'x': '94 dagen'}, {'n': 'Nike hoodie', 'x': '71 dagen'}, {'n': 'Leren laarzen', 'x': '66 dagen'}, {'n': 'Wollen jas', 'x': '58 dagen'}, {'n': 'Vintage shirt', 'x': '52 dagen'}]
    stl = lambda n: {'kind': 'stale', 'sub': '43 items', 'rows': rows[:n]}
    ta, tl = b.tw(4, 'alles'), b.tw(4, 'stilligt')
    b.shot(scam(), [Jd(x=-0.9, ex=[[0, 'smile'], [tl, 'grin']], g=[[0, 'point']])],
           [scr([[0, stl(1)], [ta, stl(2)], [ta + 0.4, stl(3)], [tl - 0.3, stl(4)], [tl, stl(5)]])], fx=[FX(tl + 0.2, 'check', [0.55, 2.4, 0.5], 0.45, 1.4)], dof={'c': 0})
    cta(b, 'jade', 'Eén keer plaatsen.', 'Overal verkopen.')
    b.write()

# ------------------------------------------------ nl-uren (Sam, som, promo 2)
def uren():
    b = B('nl-uren', {'pal': 'a', 'rail': True, 'shelves': True, 'parcels': True, 'desk': True})
    S = lambda **k: P('sam', k.pop('x', 0), k.pop('z', 0.8), **k)
    cs = lambda n, prof=None: {'kind': 'calc', 'title': 'Kopiëren en plakken', 'calc': [['Kledingstukken', '20'], ['Sites', '4'], ['Minuten per stuk', '4']][:n], 'profit': prof or '', 'sub': 'Totaal'}
    tc = [b.tw(0, 'Twintig'), b.tw(0, 'sites'), b.tw(0, 'minuten')]
    b.shot([K([-0.9, 1.7, 5.4], [0.4, 1.45, 0.4], 48, push=0.08)], [S(x=-0.9, ex=[[0, 'neutral'], [tc[2], 'nervous']], g=[[0, 'point']])],
           [scr([[0, cs(0)], [tc[0] - 0.1, cs(1)], [tc[1] - 0.1, cs(2)], [tc[2] - 0.1, cs(3)]])], dof={'c': 0})
    b.shot(close(0.04), [S(ex=[[0, 'stern']], g=[[0, 'point']])], fx=[FX(0.05, 'pill', [0, 2.75, 0.8], 0.85, 1.2, text='20 × 4 × 4', bg=BLUE)], dof={'c': 8, 'focus': [0, 1.4, 0.8]})
    tv = b.tw(2, 'vijf')
    b.shot(scam(), [S(x=-0.9, ex=[[0, 'neutral'], [tv, 'shock']], g=[[tv, 'head']])],
           [scr([[0, cs(3)], [tv - 0.1, cs(3, '320 min')]])], fx=[FX(tv, 'pill', [-0.9, 2.65, 0.8], 0.8, 2.2, text='5 UUR 20', bg=RED)], kicks=[tv], dof={'c': 0})
    b.shot([K([0.5, 1.5, 4.2], [0, 1.3, 0.8], 40, push=0.05)], [S(ex=[[0, 'dazed'], [b.tw(3, 'zondag'), 'pained']], g=[[0, 'phone']])],
           fx=[FX(b.tw(3, 'Elke'), 'pill', [-0.8, 2.7, 0.8], 0.7, 1.8, text='ELKE WEEK', bg=GREY), FX(b.tw(3, 'zondag'), 'pill', [0.8, 2.5, 0.8], 0.8, 1.6, text='ZONDAG', bg=ORANGE), FX(b.tw(3, 'zondag', 0.2), 'sweat', [0.6, 2.2, 0.8], 0.35, 1.3)],
           light='golden', sunAz=30, dof={'c': 6, 'focus': [0, 1.4, 0.8]})
    allp = lambda p: {'kind': 'progress', 'title': 'Overal plaatsen', 'items': [{'n': n, 'p': p} for n in NAMES]}
    t4 = b.tw(4, 'keer')
    b.shot(scam(), [S(x=-0.9, ex=[[0, 'smile'], [t4 + 0.4, 'grin']], g=[[0, 'point'], [t4 + 1.4, 'cheer']])],
           [scr([[0, allp(0)]] + [[t4 + 0.2 + q * 0.16, allp(min(1, q / 6))] for q in range(7)])], fx=[FX(t4 + 1.3, 'check', [0.55, 2.4, 0.5], 0.5, 1.4)], dof={'c': 0})
    cta(b, 'sam', 'omnivaleur.com/nl', '7 dagen gratis')
    b.write()

ALL = {'nl-avond': avond, 'nl-laatsteprijs': laatsteprijs, 'nl-foto': foto, 'nl-dubbel': dubbel, 'nl-prijs': prijs, 'nl-overzicht': overzicht, 'nl-uren': uren}
if __name__ == '__main__':
    import sys
    for n in sys.argv[1:] or list(ALL): ALL[n]()
