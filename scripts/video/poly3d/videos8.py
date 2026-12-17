"""Kerstreeks in de blokstijl van videos7 (Daniel, 17-12: "allebei goed, wissel af en plan een aantal videos zoals deze in")."""
from videos2 import C
from videos7 import JIJ, ZIJ, PA, MA, P, J, Z, Pa, b, GROND

OOM = dict(blok=True, skin='#eab690', hair='#6a5040', hairStyle='bald', shirt='#3f6fb0', pants='#4a3f36', scale=1.06)
def O(x=0.0, **k): return C('oom', x, **k)
def Ma(x=0.0, **k): return C('ma', x, **k)
def maak(stem, beats):
    return dict(lang='nl', eentake=stem, stability=0.5, tempo=1.2, maxpauze=0.22, muziek=False, tail=2.0, blok=True, caps={'tweedehands.': '2dehands.'}, end='Omnivaleur. 7 dagen gratis.',
                chars={'jij': (JIJ, 'jij'), 'zij': (ZIJ, 'zij'), 'pa': (PA, 'pa'), 'ma': (MA, 'ma'), 'oom': (OOM, 'oom')}, beats=beats)

BERG = [P('berg', 0.0, z=0.4, scale=1.1)]
HANDEL = [P('berg', -1.1, z=0.8), P('doos', 1.15, z=0.8), P('doos', 1.2, 0.45, 0.8, scale=0.8), P('lamp', 1.6, z=0.0), P('eend', 1.15, 1.0, 0.8, scale=1.6)]
EEND = [P('eend', 0.0, 1.0, 0.95, scale=1.5)]
KADO = dict(hold='parcel', hold_color='#c0392b')
KLOK = P('klok', -0.6, 2.35, 0.2, scale=1.3)
TAFEL = [P('doos', 0.0, z=0.8, scale=1.5), P('kalkoen', 0.0, 0.7, 0.85, scale=1.4)]

# 24 december
cadeau = [
  b("[excited] Kerstavond. Vier uur. Alle winkels zijn dicht.", cast=[J(0, e='shock', pose='both_up')], props=[KLOK], cam='wide'),
  b("En jij hebt geen cadeau.", cast=[J(0, e='worry', pose='shrug')], cam='close', fx=['sting']),
  b("Je vriendin heeft één regel:", cast=[Z(0, e='smug', pose='arms_cross')], cam='med'),
  b("[shouting] NIKS uit je handel!", cast=[Z(0, e='woest', pose='point', z=0.3)], cam='close', fx=['pop'], shake=True),
  b("Vorig jaar kreeg ze een broodrooster.", cast=[Z(0, e='happy', pose='hold_out')], props=[P('doos', 0.0, 0.9, 0.9, scale=0.9)], cam='med'),
  b("Met het brood van de vorige eigenaar er nog in.", cast=[Z(0, e='woest', pose='fists', a='shake')], cam='close', fx=['rimshot']),
  b("Dus jij kijkt tussen je spullen.", cast=[J(0, e='neutral', pose='think', z=0.0)], props=HANDEL, cam='wide'),
  b("Een lamp. Een halve gourmetset. En [sarcastically] de eend.", cast=[J(0, e='smug', pose='hold_out')], props=EEND, cam='med', fx=['boing']),
  b("Jij, slimmerik, pakt de eend in.", cast=[J(0, e='happy', **KADO)], cam='med', fx=['tada']),
  b("In de folder van de supermarkt.", cast=[J(0, e='happy', **KADO)], cam='close', fx=['tick']),
  b("Acht uur. Ze pakt hem uit.", cast=[Z(0.5, e='happy', **KADO), J(-0.55, e='happy')], props=[KLOK], cam='wide'),
  b("Ze zegt niks. Heel lang niks.", cast=[Z(0.0, e='angry')], props=EEND, cam='close'),
  b("[suspicious] Is dat de eend uit de gang?", cast=[Z(0, e='woest', pose='point')], cam='med', fx=['sting']),
  b("Je zegt: [nervously] nee, een nieuwe eend.", cast=[J(0, e='worry', pose='shrug')], cam='med'),
  b("Zijn oog valt eraf.", cast=[J(0, e='ziek')], props=EEND, cam='close', fx=['rimshot']),
  b("Jij slaapt op de bank. Met de eend.", cast=[J(0.0, e='huil', lift=-0.5, z=0.2)], props=[P('bank', 0.0, z=-0.2), P('eend', 0.55, 0.75, 0.7, scale=1.4)], cam='wide'),
  b("Midden in de nacht denk je: Omnivaleur.", cast=[J(0, e='shock', pose='point')], cam='close', fx=['ding']),
  b("Eén foto, hij schrijft de tekst. Eén knop: Vinted, Marktplaats, tweedehands.", cast=[J(0, e='happy', hold='phone')], phone='nieuw:🦆|Opgezette eend met één oog|Sierstuk. Linkeroog zit los. Heeft veel meegemaakt.', fx=['pop', ('pop', 1.2), ('ding', 2.6)]),
  b("Kerstochtend. [excited] Verkocht! Veertig euro!", cast=[J(0, e='happy', pose='both_up', a='hop')], cam='med', fx=['cash']),
  b("Jij koopt iets moois. Iets nieuws. Iets met een bonnetje.", cast=[J(0, e='happy', **KADO)], cam='med', fx=['tada']),
  b("Ze pakt het uit. Het is een eend.", cast=[Z(0, e='deadpan', pose='hold_out')], props=EEND, cam='med', pre=0.2),
  b("[deadpan] Je had niks anders in huis. Ze had hem gekocht.", cast=[J(0, e='ziek'), Z(0.75, e='smug', pose='arms_cross')], cam='two', fx=['rimshot']),
]
# De clou moet kloppen: zij koopt de eend en geeft hem terug aan hem.
cadeau[-2] = b("Dan krijg jij jouw cadeau. Je pakt het uit.", cast=[J(0, e='happy', **KADO)], cam='med')
cadeau[-1] = b("[deadpan] Het is de eend. Zij was de koper.", cast=[J(-0.55, e='ziek'), Z(0.55, e='smug', pose='arms_cross')], props=[P('eend', 0.0, 1.0, 1.0, scale=1.5)], cam='two', fx=['rimshot'])
del cadeau[-4:-2]
cadeau.insert(-2, b("Kerstochtend. [excited] Verkocht! Veertig euro!", cast=[J(0, e='happy', pose='both_up', a='hop')], cam='med', fx=['cash']))

# 25 december
oom = [
  b("[excited] Eerste kerstdag. Je zit net aan tafel.", cast=[J(-0.7, e='happy'), Z(0.7, e='happy')], props=TAFEL, cam='wide'),
  b("En je vriendin heeft één regel: niet over je handel.", cast=[Z(0, e='angry', pose='point')], cam='med'),
  b("Dan komt ome Henk binnen.", cast=[O(0, e='happy', pose='wave')], cam='med', fx=['doorbell']),
  b("[loudly] Jij doet toch iets met dat internet?", cast=[O(0, e='happy', pose='point', z=0.4)], cam='close', shake=True),
  b("Je zegt nee.", cast=[J(0, e='worry', pose='shrug')], cam='close'),
  b("Je moeder zegt ja.", cast=[Ma(0, e='happy', pose='point')], cam='close', fx=['rimshot']),
  b("Ome Henk heeft een aanhanger vol meegenomen.", set='street', cast=[O(-0.6, e='happy', pose='hold_out')], props=[P('berg', 0.7, z=0.6, scale=1.2), P('doos', 1.5, z=0.3), P('fiets', 0.6, z=-0.2)], cam='wide', fx=['honk']),
  b("Een hometrainer. Zeven videobanden. En zijn eigen gebit van reserve.", cast=[O(0, e='happy', pose='hold_out')], props=BERG, cam='med', fx=['boing']),
  b("[loudly] Voor het toetje verkocht, hè!", cast=[O(0, e='smug', pose='arms_cross')], cam='close'),
  b("Jij, slimmerik, zegt: tuurlijk.", cast=[J(0, e='happy', pose='wave')], cam='med'),
  b("Onder de tafel zet je het online.", cast=[J(0, e='neutral', hold='phone', lift=-0.55)], props=TAFEL, cam='med'),
  b("Met Omnivaleur. Eén foto, hij schrijft de tekst, alles staat overal.", cast=[J(0, e='happy', hold='phone')], phone='nieuw:🚲|Hometrainer van ome Henk|Bijna niet gebruikt. Eigenlijk helemaal niet gebruikt.', fx=['pop', ('pop', 1.2), ('ding', 2.6)]),
  b("[suspicious] Waarom trilt de tafel?", cast=[Z(0, e='woest', pose='arms_cross')], cam='close', fx=['buzz']),
  b("Je zegt: [nervously] de kalkoen.", cast=[J(0, e='worry', pose='shrug')], cam='med'),
  b("De kalkoen is al drie uur dood.", cast=[J(0, e='ziek')], props=TAFEL, cam='med', fx=['rimshot']),
  b("[excited] Ping. Ping! PING!", cast=[J(0, e='happy', hold='phone')], phone='meld:Verkocht € 45~Hometrainer|Verkocht € 7~Zeven videobanden|Bod € 2~Gebit, nette staat|Verkocht € 30~Stoel waar je moeder op zit', fx=['cash', ('cash', 0.4), ('cash', 0.8), ('cash', 1.2)]),
  b("Die laatste had je niet moeten plaatsen.", cast=[Ma(0, e='woest', lift=-0.7, pose='both_up')], props=[P('doos', 0.9, z=0.5)], cam='wide', fx=['sting']),
  b("Toetje. Ome Henk is zo blij dat hij morgen terugkomt.", cast=[O(0, e='happy', pose='both_up', a='hop')], cam='med', fx=['tada']),
  b("[deadpan] Met twee aanhangers.", cast=[J(0, e='huil', pose='think')], cam='close', fx=['rimshot']),
]
# 26 december
ruilen = [
  b("[excited] Tweede kerstdag. Het grote verkopen is begonnen.", cast=[J(0, e='happy', pose='both_up', a='hop')], cam='med'),
  b("Iedereen zet zijn cadeaus online. Jij ook.", cast=[J(0, e='smug', hold='phone')], cam='med'),
  b("En je vriendin heeft één regel:", cast=[Z(0, e='smug', pose='arms_cross')], cam='med'),
  b("[shouting] Van MIJN cadeau blijf je af!", cast=[Z(0, e='woest', pose='point', z=0.3)], cam='close', fx=['sting'], shake=True),
  b("Ze heeft drie avonden gebreid.", cast=[Z(0, e='happy', pose='hold_out')], props=[P('trui', 0.0, 1.1, 1.0)], cam='med'),
  b("Een trui. Met jullie twee erop. Levensgroot.", cast=[J(0, e='shock')], props=[P('trui', 0.0, 1.1, 1.4, scale=1.4)], cam='med', fx=['boing']),
  b("Ze heeft gelijk. Daar blijf je van af.", cast=[J(0, e='worry', pose='shrug')], cam='close'),
  b("Twaalf minuten later staat hij online.", cast=[J(0, e='smug', hold='phone')], props=[KLOK], cam='wide', fx=['tick', ('tick', 0.5)]),
  b("Eén foto. Omnivaleur schrijft de tekst, en hij staat overal.", cast=[J(0, e='happy', hold='phone')], phone='nieuw:👕|Gebreide trui met stel erop|Uniek. Echt heel uniek. Gezichten lijken niet.', fx=['pop', ('pop', 1.2), ('ding', 2.6)]),
  b("Jij, slimmerik, zet er zes euro op.", cast=[J(0, e='happy', pose='wave')], cam='med'),
  b("Binnen een minuut heeft iemand hem geliket.", cast=[J(0, e='happy', hold='phone')], phone='meld:Nieuwe like~Je trui is geliket|Nieuw bericht~Is dit een grap?|Bod € 1~Voor de hele trui|Bod € 500~van: je_vriendin', fx=['ding', ('ding', 0.4), ('ding', 0.8), ('sting', 1.2)]),
  b("Vijfhonderd euro. Van je eigen vriendin.", cast=[J(0, e='ziek')], cam='close', fx=['rimshot']),
  b("[suspicious] En? Ga je hem aan mij verkopen?", cast=[Z(0, e='smug', pose='hands_hips', z=0.3)], cam='close'),
  b("Je denkt na. Het is wel vijfhonderd euro.", cast=[J(0, e='smug', pose='think')], cam='med'),
  b("Je zegt: [nervously] ja.", cast=[J(0, e='worry', pose='wave')], cam='close', pre=0.2),
  b("Negen uur. Ze heeft de trui terug.", cast=[Z(0, e='happy', pose='hold_out')], props=[P('trui', 0.0, 1.1, 1.0)], cam='med'),
  b("Jij hebt niks ontvangen.", cast=[J(0, e='neutral', pose='shrug')], cam='close'),
  b("En ze breit alweer.", cast=[Z(0, e='happy', pose='hold_low')], props=[P('berg', 0.0, z=0.9, scale=0.5)], cam='med', fx=['whoosh']),
  b("[deadpan] Dit keer met haar moeder erop.", cast=[J(0, e='huil', pose='think')], cam='close', fx=['rimshot']),
]
VIDEOS = {'nl-cadeau': maak('dex', cadeau), 'nl-omehenk': maak('callum', oom), 'nl-breitrui': maak('dex', ruilen)}
