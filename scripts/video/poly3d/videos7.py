"""Proefvideo in de stijl die Daniel aanwees (17-12): één verteller die "je" zegt, steeds erger, alles zichtbaar, app in het verhaal."""
from videos2 import C

JIJ = dict(blok=True, skin='#f1c7a3', hair='#4a2c1c', hairStyle='short', shirt='#12a594', pants='#2f3b56')
ZIJ = dict(blok=True, skin='#f4cdae', hair='#e8b94a', hairStyle='long', shirt='#e8739f', pants='#3b4f7a', scale=0.96)
PA = dict(blok=True, skin='#e8b894', hair='#bdbdbd', hairStyle='short', shirt='#8c3b34', pants='#2b2f38', glasses=True)
MA = dict(blok=True, skin='#f0c8a8', hair='#8a5a7a', hairStyle='bun', shirt='#d9a21b', pants='#3a3a44', scale=0.93)
N = 'adam'

def P(kind, x, y=0.0, z=0.6, **k): return dict(kind=kind, pos=[x, y, z], **k)
def J(x=0.0, **k): return C('jij', x, **k)
def Z(x=0.0, **k): return C('zij', x, **k)
def b(text, **k): return dict(who=N, text=text, set=k.pop('set', 'room'), **k)

ROMMEL = [P('berg', -1.05, z=0.9), P('doos', 1.1, z=0.9), P('doos', 1.15, 0.45, 0.9, scale=0.8), P('doos', -0.9, z=-0.3), P('eend', 0.95, 1.0, 0.9, scale=1.6),
          P('lamp', 1.6, z=0.0), P('berg', 0.2, z=1.7, scale=0.6)]
ZOCK = [P('berg', 0.0, z=0.4, scale=1.15)]
LEEG = []

VIDEOS = {'nl-schoonouders': dict(lang='nl', tempo=1.18, gap=0.03, tail=2.2, blok=True, caps={'Tweedehands.': '2dehands.'}, end='Omnivaleur. 7 dagen gratis.',
  chars={'jij': (JIJ, 'jij'), 'zij': (ZIJ, 'zij'), 'pa': (PA, 'pa'), 'ma': (MA, 'ma')}, beats=[
  b("Je vriendin geeft je precies twee uur.", cast=[Z(0, e='woest', pose='arms_cross', z=0.2)], props=ROMMEL, cam='wide'),
  b("Haar ouders komen eten.", cast=[Z(0, e='angry', pose='hands_hips', z=0.2)], props=ROMMEL, cam='med'),
  b("En jouw teringhandel ligt óveral.", cast=[Z(0.55, e='woest', pose='point', z=0.2), J(-0.55, e='worry', z=0.2)], props=ROMMEL, cam='wide', fx=['sting'], shake=True),
  b("Tachtig truien. Veertien lampen.", cast=[J(0, e='neutral', pose='shrug', z=0.0)], props=ROMMEL, cam='far'),
  b("En één opgezette eend.", cast=[J(0, e='happy', pose='hold_out')], props=[P('eend', 0.0, 1.0, 0.95, scale=1.5)], cam='close', fx=['boing'], pre=0.15),
  b("Vorige keer ging haar vader op een doos zitten.", cast=[C('pa', 0, e='happy', pose='idle', z=0.2)], props=[P('doos', 0.0, z=0.75, scale=1.5)], cam='med'),
  b("Vol gordijnhaakjes.", cast=[C('pa', 0, e='woest', pose='both_up', a='hop', z=0.6)], props=[P('doos', 0.0, z=0.7, scale=1.2)], cam='close', fx=['scream'], shake=True),
  b("Dus jij gaat alles online zetten. Nu.", cast=[J(0, e='smug', hold='phone', z=0.3)], props=ROMMEL, cam='med'),
  b("Eerst Vinted. Foto, titel, prijs, beschrijving.", cast=[J(0, e='neutral', hold='phone')], phone='form:Vinted', fx=['tick', ('tick', 0.5), ('tick', 1.0), ('tick', 1.6)]),
  b("Dan Marktplaats. Alles. Fucking. Opnieuw.", cast=[J(0, e='neutral', hold='phone')], phone='form:Marktplaats', fx=['tick', ('tick', 0.6), ('buzz', 1.4)]),
  b("Een uur later heb je drie truien online.", cast=[J(0.55, e='worry', hold='phone')], props=ROMMEL + [P('klok', -0.6, 2.35, 0.2, scale=1.3)], cam='wide', fx=['tick', ('tick', 0.4), ('tick', 0.8)]),
  b("Drie.", cast=[J(0, e='ziek')], props=ZOCK, cam='close', pre=0.2, fx=['rimshot']),
  b("Je huilt op een berg sokken.", cast=[J(0, e='huil', pose='think', z=-0.5)], props=ZOCK, cam='med', pre=0.15),
  b("Dan denk je: Omnivaleur.", cast=[J(0, e='shock', pose='point')], props=ZOCK, cam='close', fx=['ding']),
  b("Eén foto. Hij schrijft zelf de tekst.", cast=[J(0, e='happy', hold='phone')], phone='omni', fx=['pop', ('pop', 1.0)]),
  b("Eén knop. Vinted, Marktplaats én Tweedehands.", cast=[J(0, e='happy', hold='phone')], phone='plat', fx=['ding', ('ding', 0.6), ('ding', 1.1)]),
  b("Je telefoon gaat helemaal los.", cast=[J(0, e='happy', hold='phone')], phone='verkocht', fx=['cash', ('cash', 0.35), ('cash', 0.7), ('cash', 1.0), ('cash', 1.35)]),
  b("Verkocht? Dan haalt hij hem overal zelf weg.", cast=[J(0, e='happy', pose='both_up', a='hop')], cam='med', fx=['tada']),
  b("Half negen. Het huis is leeg.", cast=[J(-0.55, e='happy', pose='hands_hips'), Z(0.55, e='shock')], cam='wide', pre=0.15),
  b("Heel leeg. Haar ouders eten op de grond.", cast=[C('pa', -0.75, e='deadpan', lift=-0.72, pose='hold_low'), C('ma', 0.75, e='deadpan', lift=-0.72, pose='hold_low')], props=[P('doos', 0.0, z=0.9)], cam='wide', fx=['rimshot']),
  b("Haar vader vraagt waar zijn jas is.", cast=[C('pa', 0, e='worry', pose='shrug')], cam='close'),
  b("Negentien euro. Hij wordt morgen opgehaald.", cast=[J(0, e='smug', pose='shrug')], cam='close', fx=['cash'], pre=0.25),
  b("Je vriendin pakt haar telefoon.", cast=[Z(0, e='smug', hold='phone')], cam='med', pre=0.2, fx=['sting']),
  b("Jij staat erop.", cast=[Z(0, e='smug', hold='phone')], phone='gratis', pre=0.35, fx=['rimshot']),
])}
