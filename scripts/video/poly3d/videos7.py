"""Proefvideo in de stijl die Daniel aanwees (17-12): één verteller die "je" zegt, steeds erger, alles zichtbaar, app in het verhaal.
Verteltrucs: toegeven en herhalen ("Ze heeft gelijk..."), tijdstippen, een vraag van haar met een slechte leugen, begin komt terug.
Eén take (eentake) voor natuurlijke doorloop, geen muziek (Daniel, 17-12)."""
from videos2 import C

JIJ = dict(blok=True, skin='#f1c7a3', hair='#4a2c1c', hairStyle='short', shirt='#12a594', pants='#2f3b56')
ZIJ = dict(blok=True, skin='#f4cdae', hair='#e8b94a', hairStyle='long', shirt='#e8739f', pants='#3b4f7a', scale=0.96)
PA = dict(blok=True, skin='#e8b894', hair='#bdbdbd', hairStyle='short', shirt='#8c3b34', pants='#2b2f38', glasses=True)
MA = dict(blok=True, skin='#f0c8a8', hair='#8a5a7a', hairStyle='bun', shirt='#d9a21b', pants='#3a3a44', scale=0.93)

def P(kind, x, y=0.0, z=0.6, **k): return dict(kind=kind, pos=[x, y, z], **k)
def J(x=0.0, **k): return C('jij', x, **k)
def Z(x=0.0, **k): return C('zij', x, **k)
def Pa(x=0.0, **k): return C('pa', x, **k)
def b(text, **k): return dict(who='n', text=text, set=k.pop('set', 'room'), **k)

ROMMEL = [P('berg', -1.05, z=0.9), P('doos', 1.1, z=0.9), P('doos', 1.15, 0.45, 0.9, scale=0.8), P('doos', -0.9, z=-0.3), P('eend', 0.95, 1.0, 0.9, scale=1.6),
          P('lamp', 1.6, z=0.0), P('berg', 0.2, z=1.7, scale=0.6)]
BERG = [P('berg', 0.0, z=0.4, scale=1.15)]
SOK = [P('sock', 0.3, 0.0, 1.1, scale=1.5)]
EEND = [P('eend', 0.0, 1.0, 0.95, scale=1.5)]
GROND = dict(e='deadpan', lift=-0.72, pose='hold_low')

beats = [
  b("[excited] Haar ouders komen eten.", cast=[Z(0, e='angry', pose='hands_hips', z=0.2)], props=ROMMEL, cam='wide'),
  b("En je vriendin heeft één teringregel:", cast=[Z(0, e='angry', pose='arms_cross', z=0.2)], props=ROMMEL, cam='med'),
  b("[shouting] GEEN handel in de woonkamer!", cast=[Z(0, e='woest', pose='point', z=0.3)], props=ROMMEL, cam='close', fx=['sting'], shake=True),
  b("Vorige keer ging haar vader op een doos zitten.", cast=[Pa(0, e='happy', z=0.2)], props=[P('doos', 0.0, z=0.75, scale=1.5)], cam='med'),
  b("Ze heeft gelijk. Hij ging op een doos zitten.", cast=[Pa(0, e='shock', pose='both_up', z=0.3)], props=[P('doos', 0.0, z=0.75, scale=1.2)], cam='med'),
  b("Met vierhonderd fucking gordijnhaakjes.", cast=[Pa(0, e='woest', pose='both_up', a='hop', z=0.6)], cam='close', fx=['scream'], shake=True),
  b("Dus zij pakt alle dozen af. Zelfs je doosje met losse sokken.", cast=[Z(0.5, e='smug', hold='parcel'), J(-0.55, e='huil')], props=BERG[:0], cam='two'),
  b("Maar jij, [sarcastically] absoluut genie, hebt de eend nog.", cast=[J(0, e='happy', pose='hold_out')], props=EEND, cam='med', fx=['boing']),
  b("Dus alles moet online. Eerst Vinted. Foto, titel, prijs.", cast=[J(0, e='neutral', hold='phone')], phone='form:Vinted', fx=['tick', ('tick', 1.0), ('tick', 1.8)]),
  b("Dan Marktplaats. Foto. Titel. Prijs.", cast=[J(0, e='neutral', hold='phone')], phone='form:Marktplaats', fx=['tick', ('tick', 0.7), ('tick', 1.3)]),
  b("[suspicious] Wat ben jij aan het doen?", cast=[Z(0, e='smug', pose='arms_cross')], cam='close', fx=['pop']),
  b("Je zegt: [nervously] opruimen.", cast=[J(0, e='worry', pose='shrug')], cam='med'),
  b("Je zit al veertig minuten een sok te fotograferen.", cast=[J(-0.35, e='neutral', hold='phone', z=0.2)], props=SOK, cam='wide', fx=['tick', ('tick', 0.7), ('tick', 1.4)]),
  b("Een volwassen man. Op z'n knieën. Voor een fucking sok.", cast=[J(-0.35, e='huil', lift=-0.5, pose='think', z=0.3)], props=SOK, cam='med', fx=['rimshot']),
  b("Zes uur. Je hebt drie dingen online. [sighs] Drie.", cast=[J(0.5, e='ziek')], props=BERG + [P('klok', -0.6, 2.35, 0.2, scale=1.3)], cam='wide'),
  b("Dan denk je: Omnivaleur.", cast=[J(0, e='shock', pose='point')], props=BERG, cam='close', fx=['ding']),
  b("Eén foto, hij schrijft de tekst. Eén knop: Vinted, Marktplaats, tweedehands.", cast=[J(0, e='happy', hold='phone')], phone='omni', fx=['pop', ('pop', 1.2), ('ding', 2.6)]),
  b("[excited] Ping. Ping! PING!", cast=[J(0, e='happy', hold='phone')], phone='verkocht', fx=['cash', ('cash', 0.35), ('cash', 0.7), ('cash', 1.0), ('cash', 1.35)]),
  b("Verkocht? Dan haalt hij hem overal zelf weg.", cast=[J(0, e='happy', pose='both_up', a='hop')], cam='med', fx=['tada']),
  b("Half zeven. De eend: weg. De dozen: weg. De bank: weg.", cast=[J(0, e='smug', pose='hands_hips')], cam='wide', fx=[('cash', 0.9), ('cash', 1.7), ('cash', 2.5)]),
  b("[angry] Waar is mijn bank?", cast=[Z(0, e='woest', pose='shrug')], cam='close', shake=True),
  b("Je zegt: [nervously] bij de stomerij.", cast=[J(0, e='worry', pose='shrug')], cam='med'),
  b("Er is geen fucking stomerij.", cast=[J(0, e='ziek')], cam='close', fx=['rimshot']),
  b("Haar vader vraagt waar z'n jas is.", cast=[Pa(0, e='worry', pose='shrug')], cam='med', fx=['doorbell']),
  b("Negentien euro. Wordt morgen opgehaald.", cast=[J(0, e='smug', pose='shrug')], cam='close', fx=['cash']),
  b("Kwart over zeven. Haar ouders eten op de grond.", cast=[Pa(-0.75, **GROND), C('ma', 0.75, **GROND)], props=[P('doos', 0.0, z=0.9)], cam='wide>two'),
  b("Je vriendin zegt niks. Ze laat je haar telefoon zien.", cast=[Z(0, e='smug', hold='phone')], cam='med', fx=['sting']),
  b("[deadpan] Jij staat erop. Gratis af te halen.", cast=[Z(0, e='smug', hold='phone')], phone='gratis', fx=['rimshot']),
]

def maak(stem):
    return dict(lang='nl', eentake=stem, stability=0.5, tempo=1.2, maxpauze=0.22, muziek=False, tail=2.0, blok=True, caps={'tweedehands.': '2dehands.'}, end='Omnivaleur. 7 dagen gratis.',
                chars={'jij': (JIJ, 'jij'), 'zij': (ZIJ, 'zij'), 'pa': (PA, 'pa'), 'ma': (MA, 'ma')}, beats=beats)

VIDEOS = {'nl-schoonouders': maak('callum'), 'nl-schoonouders-b': maak('dex')}
