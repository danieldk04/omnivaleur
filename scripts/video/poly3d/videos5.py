"""Nederlandse reeks 51 (17-12): oorzaak-gevolgketens volgens docs/social-video-humor-gids.md. lang='nl' stuurt de stemmen Nederlands aan."""
from videos2 import JAY, B1, C

GERRIT = dict(skin='#f0c8a0', hair='#8a5a2f', hairStyle='cap', shirt='#c0392b', pants='#2b2f38', hat='#d9a21b', stubble=True)
BUUR = dict(skin='#f0c8a0', hair='#d9d9d9', hairStyle='bun', shirt='#9b6fd0', pants='#444a5c', glasses=True, scale=0.93)
OMA = dict(skin='#f0c8a0', hair='#eeeeee', hairStyle='bun', shirt='#d98ab0', pants='#6b4a7a', glasses=True, scale=0.9)
AGENT = dict(skin='#8d5a3c', hair='#111111', hairStyle='cap', shirt='#1f3a7a', pants='#1d2330', hat='#1f3a7a', vest='#d9e021')
VIDEOS = {}

def P(kind, x, y=0.0, z=0.6, **k): return dict(kind=kind, pos=[x, y, z], **k)

# A, geen product: de ophaler die niet komt. Terugslag: "Is de bank er nog?"
VIDEOS['nl-bank'] = dict(lang='nl', tempo=1.14, gap=0.06, tail=1.6, hook='pov: hij komt de bank vanavond halen', end='Is de bank er nog?',
  chars={'jay': (JAY, 'jay'), 'gerrit': (GERRIT, 'bill'), 'buur': (BUUR, 'alice')}, beats=[
  dict(who='narr', text="[dry] Je zet je oude bank op Marktplaats. Vijftien euro.", set='room', cast=[C('jay', -0.9, e='happy', hold='phone')], props=[P('bank', 0.5, z=0.3)], fx=['ding'], cam='wide'),
  dict(who='bill', text="[cheerful] Gerrit uit Assen. Ik haal hem om zeven uur.", set='street', cast=[C('gerrit', 0, e='happy', hold='phone')], fx=['ding']),
  dict(who='narr', text="Om zeven uur: niks. Om negen uur appt hij.", set='room', cast=[C('jay', -0.9, e='worry', hold='phone')], props=[P('bank', 0.5, z=0.3)], txt=('21:00', '#1d2330', '#fff', 110, 250), fx=['tick', 'tick'], cam='wide'),
  dict(who='bill', text="[cheerful] Ben er bijna! Welke straat was het ook alweer?", set='street', cast=[C('gerrit', 0, e='happy', hold='phone', a='hop')], fx=['ding']),
  dict(who='narr', text="Dus jij zet de bank alvast op de stoep. Slim.", cast=[C('jay', -1.0, e='smug', pose='hands_hips')], props=[P('bank', 0.45, z=0.4)], fx=['thud', 'tada'], cam='wide'),
  dict(who='narr', text="Het begint te regenen.", cast=[C('jay', -1.0, e='shock', pose='shrug')], props=[P('bank', 0.45, z=0.4)], txt=('REGEN', '#2c5f9e', '#fff', 100, 250), fx=['splash'], cam='wide'),
  dict(who='narr', text="Dus ga je erop zitten met een paraplu. Om hem droog te houden.", cast=[C('jay', 0.45, z=0.05, e='deadpan', pose='hold_low')], props=[P('bank', 0.45, z=0.2), P('umbrella', 0.95, 1.75, 0.2, scale=1.7)], fx=['splash'], cam='wide'),
  dict(who='alice', text="[worried] Ach jongen. Ben je uit huis gezet? Hier, soep.", cast=[C('jay', 0.45, z=0.05, e='sad', pose='hold_low'), C('buur', -0.9, e='worry', pose='point')], props=[P('bank', 0.45, z=0.2), P('umbrella', 0.95, 1.75, 0.2, scale=1.7)], fx=['doorbell'], cam='wide'),
  dict(who='narr', text="[dry] Midden in de nacht komt Gerrit. Op de fiets.", cast=[C('jay', -0.8, e='shock'), C('gerrit', 0.9, e='happy', mv=(3.5, 0.4), mt=1.6)], props=[P('fiets', 1.5, z=-0.3)], fx=['sting'], cam='wide'),
  dict(who='bill', text="[cheerful] O. Die past niet. Doe je een tientje?", cast=[C('jay', -0.8, e='angry', pose='fists'), C('gerrit', 0.9, e='smug', pose='arms_cross')], props=[P('fiets', 1.5, z=-0.3)], fx=['rimshot'], cam='wide'),
  dict(who='narr', text="Dus jij zegt nee. Uit principe.", cast=[C('jay', -0.8, e='smug', pose='arms_cross'), C('gerrit', 0.9, e='shock')], fx=['pop']),
  dict(who='narr', text="Nu staat er een kletsnatte bank van nul euro in je woonkamer.", set='room', cast=[C('jay', -1.0, e='sad', pose='hands_hips')], props=[P('bank', 0.45, z=0.3)], fx=['splash', 'thud'], cam='wide'),
  dict(who='bill', text="[hopeful] Gerrit hier. Is de bank er nog?", set='street', cast=[C('gerrit', 0, e='happy', hold='phone')], fx=['ding', 'sting']),
])

# C, product in de terugslag: typen tot je oma erin staat. Terugslag: de prijs van oma.
VIDEOS['nl-oma'] = dict(lang='nl', tempo=1.14, gap=0.06, tail=1.6, hook='pov: je typt je twintigste advertentie', end='Oma: minstens een tientje',
  chars={'jay': (JAY, 'jay'), 'oma': (OMA, 'alice'), 'koper': (B1, 'sarah')}, beats=[
  dict(who='narr', text="[dry] Oma logeert. En jij wil vóór kerst twintig spullen verkopen.", set='room', cast=[C('jay', -0.8, e='happy', hold='phone'), C('oma', 0.8, e='happy', pose='wave')], fx=['pop']),
  dict(who='narr', text="Dus je typt alles op Vinted. Daarna hetzelfde op Marktplaats. Daarna op 2dehands.", cast=[C('jay', 0, e='worry', hold='phone', a='shake')], txt=('x3', '#e2453c', '#fff', 150, 250), fx=['tick', 'tick', 'tick']),
  dict(who='narr', text="Bij nummer acht staat er: broodrooster, maat M, nooit gedragen.", cast=[C('jay', 0, e='deadpan', hold='phone')], txt=('BROODROOSTER, MAAT M', '#ffd23f', '#1a1a1a', 60, 250), fx=['ding']),
  dict(who='sarah', text="[curious] Wat is de schouderbreedte?", set='street', cast=[C('koper', 0, e='worry', pose='shrug', hold=None)], fx=['ding']),
  dict(who='narr', text="Dus je typt sneller. Slim.", set='room', cast=[C('jay', 0, e='smug', hold='phone', a='hop')], fx=['tick', 'tada']),
  dict(who='narr', text="Bij nummer twaalf zet je per ongeluk je oma erin. Vijf euro.", cast=[C('jay', -0.8, e='shock', hold='phone'), C('oma', 0.8, e='neutral')], txt=('OMA  € 5', '#2e7d5b', '#fff', 110, 250), fx=['cash', 'sting']),
  dict(who='sarah', text="[cheerful] Kan zij met de post?", set='post', cast=[C('koper', -0.75, e='happy'), C('oma', 0.75, e='deadpan', pose='arms_cross')], props=[P('parcel', 0.75, z=0.9, scale=1.5)], fx=['ding']),
  dict(who='narr', text="Om vier uur staat alles online. Behalve jij. Jij slaapt met je neus op je telefoon.", set='room', cast=[C('jay', 0, e='sad', pose='hold_low')], txt=('04:00', '#1d2330', '#fff', 110, 250), fx=['thud']),
  dict(who='alice', text="[offended] Waarom sta ik voor vijf euro op Marktplaats?", cast=[C('jay', -0.8, e='shock'), C('oma', 0.8, e='angry', pose='point')], fx=['buzz'], shake=1),
  dict(who='narr', text="Of je zet het één keer in Omnivaleur, en het staat in één keer op alle drie.", cast=[C('jay', -0.8, e='happy', hold='phone', a='hop'), C('oma', 0.8, e='smug', pose='arms_cross')], fx=['pop', 'ding']),
  dict(who='alice', text="[proud] Vijf euro? Doe minstens een tientje.", cast=[C('jay', -0.8, e='deadpan'), C('oma', 0.8, e='smug', pose='hands_hips')], fx=['rimshot']),
])

# D, breed publiek: de kalkoen uit de vriezer op 23 december. Terugslag: de agent wil mayonaise.
VIDEOS['nl-kalkoen'] = dict(lang='nl', tempo=1.14, gap=0.06, tail=1.6, hook='pov: 23 december, de kalkoen is nog bevroren', end='Met mayonaise.',
  chars={'jay': (JAY, 'jay'), 'kind': (dict(skin='#e8b894', hair='#3b2a20', hairStyle='short', shirt='#ffd23f', pants='#2c5f9e', scale=0.62), 'lily'), 'agent': (AGENT, 'daniel')}, beats=[
  dict(who='narr', text="[dry] Het is half elf. De kalkoen zit nog in de vriezer. Acht kilo.", set='room', cast=[C('jay', -0.7, e='shock', pose='both_up')], props=[P('kalkoen', 0.6, 0.0, 0.7, scale=1.4)], fx=['sting'], cam='wide'),
  dict(who='narr', text="Ontdooien duurt drie dagen. Dus je legt hem in bad.", cast=[C('jay', -0.9, e='smug', pose='hands_hips')], props=[P('bad', 0.5, z=0.3), P('kalkoen', 0.5, 0.45, 0.3, scale=1.1)], fx=['splash'], cam='wide'),
  dict(who='lily', text="[excited] Mag ik erbij in bad?", cast=[C('jay', -0.9, e='shock'), C('kind', 1.4, e='happy', pose='both_up', a='hop')], props=[P('bad', 0.5, z=0.3), P('kalkoen', 0.5, 0.45, 0.3, scale=1.1)], fx=['boing'], cam='wide'),
  dict(who='narr', text="Nu heeft de kalkoen een badeendje.", cast=[C('jay', -0.9, e='deadpan'), C('kind', 1.4, e='happy')], props=[P('bad', 0.5, z=0.3), P('kalkoen', 0.3, 0.45, 0.3, scale=1.1), P('eend', 0.85, 0.55, 0.5)], fx=['honk'], cam='wide'),
  dict(who='narr', text="Dus je pakt de haardroger. Alle stoppen slaan door.", cast=[C('jay', 0, e='shock', pose='point')], props=[P('kalkoen', 0.6, 0.0, 0.8, scale=1.4)], txt=('PANG', '#ffd23f', '#1a1a1a', 140, 250), fx=['crash', 'buzz'], cam='wide'),
  dict(who='narr', text="Dus je neemt hem mee in de auto, met de verwarming op dertig.", set='street', cast=[C('jay', -1.4, e='smug', pose='wave')], props=[P('van', 0.7, z=-0.6, scale=0.62), P('kalkoen', -0.5, 0.0, 0.9, scale=1.1)], fx=['honk'], cam='wide'),
  dict(who='daniel', text="[stern] Meneer. Waarom heeft die kalkoen een gordel om?", cast=[C('jay', -0.8, e='worry'), C('agent', 0.8, e='deadpan', pose='arms_cross')], props=[P('kalkoen', 0.0, 0.0, 1.0)], fx=['beep', 'beep'], cam='two'),
  dict(who='jay', text="[nervous] Hij is nog een beetje koud, agent.", cast=[C('jay', -0.8, e='sad', pose='shrug'), C('agent', 0.8, e='shock')], props=[P('kalkoen', 0.0, 0.0, 1.0)], fx=['tick'], cam='two'),
  dict(who='daniel', text="[flat] In beslag genomen. Voor onderzoek.", cast=[C('jay', -0.8, e='shock'), C('agent', 0.8, e='smug', hold='kalkoen', hold_scale=1.0)], fx=['sting', 'thud']),
  dict(who='narr', text="Kerstavond. Je haalt friet voor twaalf man.", set='room', cast=[C('jay', 0, e='sad', hold='parcel', hold_scale=0.8)], txt=('FRIET x12', '#e2453c', '#fff', 110, 250), fx=['ding']),
  dict(who='narr', text="Om acht uur gaat de bel. De agent. Met een kalkoen.", cast=[C('jay', -0.8, e='shock'), C('agent', 0.8, e='happy', hold='kalkoen', hold_scale=1.0)], fx=['doorbell']),
  dict(who='daniel', text="[cheerful] Hij is ontdooid! Waar mag ik aanschuiven?", cast=[C('jay', -0.8, e='deadpan', pose='arms_cross'), C('agent', 0.8, e='happy', hold='kalkoen', hold_scale=1.0)], fx=['tada']),
  dict(who='daniel', text="[hopeful] Is er ook mayonaise?", cast=[C('jay', -0.8, e='deadpan', pose='arms_cross'), C('agent', 0.8, e='worry')], fx=['rimshot']),
])
