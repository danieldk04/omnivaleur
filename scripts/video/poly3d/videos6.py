"""Vervangers voor de twee afgekeurde POV-video's (Daniel, 17-12: "optimaliseer voor optimale comedie").
Korte replieken, een stilte vóór de clou ('pre'), elke beat erger dan de vorige, slot roept beat 1 tot 3 terug."""
from videos2 import JAY, B1, C

TANTE = dict(skin='#f0c8a0', hair='#b0522a', hairStyle='bun', shirt='#2e7d5b', pants='#7a2f4a', glasses=True, scale=0.94)
MA = dict(skin='#e8b894', hair='#cccccc', hairStyle='long', shirt='#6b4a7a', pants='#2b2f38')
VIDEOS = {}
def P(kind, x, y=0.0, z=0.6, **k): return dict(kind=kind, pos=[x, y, z], **k)
def K(x=0.75, **k): return C('koper', x, **k)
def J(x=-0.75, **k): return C('jay', x, **k)

VIDEOS['nl-lamp'] = dict(lang='nl', tempo=1.14, gap=0.05, tail=1.7, hook='pov: lamp te koop, vijf euro', end='Kun je dat bewijzen?',
  chars={'jay': (JAY, 'jay'), 'koper': (B1, 'sarah'), 'ma': (MA, 'alice')}, beats=[
  dict(who='sarah', text="[cheerful] Hoi! Doet de lamp het?", set='street', cast=[C('koper', 0, e='happy', hold='phone')], fx=['ding']),
  dict(who='jay', text="Ja.", set='room', cast=[C('jay', 0, e='neutral', hold='phone')]),
  dict(who='sarah', text="[suspicious] Kun je dat bewijzen?", set='street', cast=[C('koper', 0, e='smug', pose='arms_cross')], pre=0.2, fx=['sting']),
  dict(who='narr', text="Dus je stuurt een filmpje. Lamp aan.", set='room', cast=[J(e='worry', hold='phone')], props=[P('lamp', 0.3, z=1.1)], fx=['tick'], cam='two'),
  dict(who='narr', text="Lamp uit.", set='room', cast=[J(e='worry', hold='phone')], props=[P('lampuit', 0.3, z=1.1)], fx=['tick'], cam='two'),
  dict(who='narr', text="Lamp aan.", set='room', cast=[J(e='deadpan', hold='phone')], props=[P('lamp', 0.3, z=1.1)], fx=['tick'], cam='two'),
  dict(who='sarah', text="[serious] En doet hij het ook op dinsdag?", set='street', cast=[C('koper', 0, e='worry', hold='phone')], fx=['ding']),
  dict(who='sarah', text="[serious] Heeft hij ooit iets ergs meegemaakt?", cast=[C('koper', 0, e='sad', pose='shrug')], pre=0.15),
  dict(who='sarah', text="[shy] Mag ik hem eerst leren kennen?", cast=[C('koper', 0, e='happy', pose='both_up')], pre=0.25, fx=['pop']),
  dict(who='narr', text="[dry] Dus nu zit je lamp bij haar ouders aan tafel.", set='room', cast=[K(-0.9, e='happy'), C('ma', 0.9, e='deadpan', pose='arms_cross')], props=[P('lamp', 0.0, scale=1.0)], fx=['doorbell'], cam='wide'),
  dict(who='alice', text="[disapproving] Hij is wel erg stil.", cast=[K(-0.9, e='worry'), C('ma', 0.9, e='deadpan', pose='arms_cross')], props=[P('lamp', 0.0, scale=1.0)], pre=0.3, fx=['rimshot'], cam='wide'),
  dict(who='narr', text="Drie weken later zijn ze verloofd.", set='church', cast=[K(-0.6, e='happy', pose='both_up', a='hop'), J(1.3, e='shock')], props=[P('lamp', 0.3, scale=1.0), P('ring', 0.3, 1.5, 0.8, scale=2.5)], txt=('VERLOOFD', '#d98ab0', '#fff', 100, 1580), fx=['tada'], cam='wide'),
  dict(who='jay', text="[carefully] En mijn vijf euro?", cast=[K(e='happy'), J(e='worry', pose='shrug')], pre=0.3),
  dict(who='sarah', text="[sweetly] Oh! We dachten: als huwelijkscadeau.", cast=[K(e='happy', pose='both_up'), J(e='shock')], fx=['pop']),
  dict(who='sarah', text="Trouwens, hij doet het niet. Mag ik mijn geld terug?", set='street', cast=[K(e='angry', pose='point'), J(e='deadpan')], pre=0.6, fx=['buzz']),
  dict(who='jay', text="[stunned] Je hebt niet betaald.", cast=[K(e='neutral'), J(e='shock', a='shake')], pre=0.2),
  dict(who='sarah', text="[calm] Kun je dat bewijzen?", cast=[C('koper', 0, e='smug', pose='arms_cross')], pre=0.7, fx=['rimshot']),
])

VIDEOS['nl-trui'] = dict(lang='nl', tempo=1.2, gap=0.05, tail=1.8, hook='pov: tante Ria heeft weer gebreid', end='Eén ster.',
  chars={'jay': (JAY, 'jay'), 'tante': (TANTE, 'alice')}, beats=[
  dict(who='alice', text="[excited] Zelf gebreid! Speciaal voor jou!", set='room', cast=[J(e='shock'), C('tante', 0.75, e='happy')], props=[P('trui', 0.25, 1.0, 1.2)], fx=['tada'], cam='two'),
  dict(who='jay', text="[forced] Wauw. Een eland. Met drie ogen.", cast=[J(e='worry'), C('tante', 0.95, e='happy')], props=[P('trui', 0.1, 1.05, 1.5)], pre=0.3, fx=['sting'], cam='two'),
  dict(who='narr', text="Dus jij moet heel even naar de wc. Vinted open.", cast=[C('jay', 0, e='smug', hold='phone')], fx=['tick']),
  dict(who='narr', text="Binnen tien seconden een bod. Twee euro. Verkocht!", cast=[C('jay', 0, e='happy', hold='phone', a='hop')], txt=('VERKOCHT € 2', '#2e7d5b', '#fff', 90, 1580), fx=['cash']),
  dict(who='alice', text="[thrilled] Kijk nou! Ik koop net precies zo'n trui als die van jou!", cast=[C('tante', 0, e='happy', hold='phone', a='hop')], pre=0.4, fx=['ding', 'sting']),
  dict(who='jay', text="[nervous] Wat toevallig.", cast=[J(e='shock'), C('tante', 0.75, e='happy', hold='phone')], pre=0.5),
  dict(who='alice', text="Trek die van jou eens aan. Dan zijn we tweeling!", cast=[J(e='shock'), C('tante', 0.75, e='happy', pose='both_up')], fx=['pop']),
  dict(who='narr', text="[dry] Dus jij zegt dat hij in de was zit.", cast=[J(e='smug', pose='shrug'), C('tante', 0.75, e='neutral')], fx=['tick']),
  dict(who='alice', text="Nu al? Je hebt hem vier minuten.", cast=[J(e='worry'), C('tante', 0.75, e='deadpan', pose='arms_cross')], pre=0.3, fx=['rimshot']),
  dict(who='jay', text="[panicking] Ik zweet heel snel.", cast=[J(e='sad', a='shake'), C('tante', 0.75, e='deadpan', pose='arms_cross')], pre=0.2),
  dict(who='narr', text="Dus je verstuurt hem stiekem. In wc-papier.", set='post', cast=[C('jay', -0.7, e='worry', hold='parcel', hold_scale=0.9)], fx=['whoosh']),
  dict(who='narr', text="Een uur later. Cadeautje van tante Ria.", set='room', cast=[J(e='happy'), C('tante', 0.75, e='happy', hold='parcel', hold_scale=0.9)], pre=0.3, fx=['doorbell']),
  dict(who='alice', text="[sweetly] Deze heb ik niet gebreid. Gekocht. Van ene Jay.", cast=[J(e='shock'), C('tante', 0.95, e='smug')], props=[P('trui', 0.15, 1.05, 1.4)], pre=0.5, fx=['sting'], cam='two'),
  dict(who='alice', text="[calm] Eén ster. Hij rook naar wc.", cast=[J(e='sad'), C('tante', 0.75, e='deadpan', pose='arms_cross')], pre=0.6, fx=['buzz']),
  dict(who='jay', text="[quietly] Wauw.", cast=[C('jay', -0.45, e='deadpan')], props=[P('trui', 0.45, 1.0, 1.0)], pre=0.8, fx=['rimshot'], cam='two'),
])
