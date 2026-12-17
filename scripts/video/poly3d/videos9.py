"""EN-blokreeks 18 t/m 24-12-2026 (Daniel, 17-12: de Engelse routine nu draaien en inplannen)."""
from videos2 import C
from videos7 import JIJ, ZIJ, PA, MA, P, J, Z, b
from videos8 import OOM

def maak(stem, beats):
    return dict(lang='en', eentake=stem, stability=0.5, tempo=1.2, maxpauze=0.22, muziek=False, tail=2.0, blok=True, end='Omnivaleur. 7 days free.',
                chars={'jij': (JIJ, 'jij'), 'zij': (ZIJ, 'zij'), 'mum': (MA, 'mum'), 'dad': (PA, 'dad'), 'boss': (OOM, 'boss')}, beats=beats)

def M(x=0.0, **k): return C('mum', x, **k)
def D(x=0.0, **k): return C('dad', x, **k)
def B(x=0.0, **k): return C('boss', x, **k)
KADO = dict(hold='parcel', hold_color='#c0392b')
KLOK = P('klok', -0.6, 2.35, 0.2, scale=1.3)
BERG = [P('berg', 0.0, z=0.4, scale=1.1)]
STOCK = [P('berg', -1.1, z=0.8), P('doos', 1.15, z=0.8), P('doos', 1.2, 0.45, 0.8, scale=0.8), P('lamp', 1.6, z=0.0), P('eend', 1.15, 1.0, 0.8, scale=1.6)]
EEND = [P('eend', 0.0, 1.0, 0.95, scale=1.5)]
LAMP = [P('lamp', 0.55, z=0.6, scale=1.3)]

mum = [
  b("[excited] Your mum is coming for Christmas.", cast=[M(0, e='happy', pose='wave')], cam='med', fx=['doorbell']),
  b("She is sleeping in the spare room.", cast=[M(0, e='happy', pose='hands_hips')], cam='wide'),
  b("The spare room has not been a room since March.", cast=[J(0, e='worry', pose='shrug')], props=STOCK, cam='wide', fx=['sting']),
  b("And your mum has one rule.", cast=[M(0, e='smug', pose='arms_cross')], cam='med'),
  b("[shouting] I am NOT sleeping next to a duck!", cast=[M(0, e='woest', pose='point', z=0.3)], cam='close', fx=['pop'], shake=True),
  b("So you move the duck.", cast=[J(0, e='neutral', pose='hold_out')], props=EEND, cam='med', fx=['whoosh']),
  b("To your own bed. Your girlfriend now has one rule too.", cast=[Z(0, e='angry', pose='arms_cross')], cam='med'),
  b("[shouting] Absolutely not!", cast=[Z(0, e='woest', pose='point', z=0.3)], cam='close', shake=True),
  b("You try the bath. You try the car. You try the neighbour.", cast=[J(0, e='worry', hold='parcel')], cam='med', fx=['tick', ('tick', 0.7), ('doorbell', 1.4)]),
  b("The neighbour has seen the duck. The neighbour says no.", cast=[D(0, e='deadpan', pose='arms_cross')], cam='close', fx=['rimshot']),
  b("Then you think: Omnivaleur.", cast=[J(0, e='shock', pose='point')], cam='close', fx=['ding']),
  b("One photo, it writes the listing. One button: Vinted and eBay.", cast=[J(0, e='happy', hold='phone')], phone='nieuw:🦆|Stuffed duck, one eye|Comes with a history. Cannot share a bedroom.', fx=['pop', ('pop', 1.2), ('ding', 2.6)]),
  b("[excited] Ping. Ping! PING!", cast=[J(0, e='happy', hold='phone')], phone="meld:Sold £14~Stuffed duck|Sold £6~Lamp that sometimes works|Sold £3~Seven phone chargers|Sold £22~The spare bed", fx=['cash', ('cash', 0.4), ('cash', 0.8), ('cash', 1.2)]),
  b("The room is empty. Your mum walks in.", cast=[M(0, e='happy', pose='both_up', a='hop')], cam='wide', fx=['tada']),
  b("[suspicious] Where is the bed?", cast=[M(0, e='woest', pose='shrug')], cam='close'),
  b("[deadpan] Twenty two quid. Collected at four.", cast=[J(0, e='ziek')], cam='close', fx=['rimshot']),
  b("She is sleeping next to you. With the duck. It came back.", cast=[M(-0.55, e='smug', pose='arms_cross'), J(0.55, e='huil')], props=EEND, cam='two', fx=['rimshot']),
]
post = [
  b("[excited] Last posting day before Christmas.", cast=[J(0, e='shock', pose='both_up')], cam='med'),
  b("Quarter to five. The post office shuts at five.", cast=[J(0, e='worry')], props=[KLOK], cam='wide', fx=['tick', ('tick', 0.5), ('tick', 1.0)]),
  b("You have thirty one parcels and no car.", cast=[J(0, e='huil', pose='think')], props=BERG, cam='wide', fx=['sting']),
  b("Your girlfriend has a car. And one rule.", cast=[Z(0, e='smug', pose='arms_cross')], cam='med'),
  b("[shouting] No parcels on my seats!", cast=[Z(0, e='woest', pose='point', z=0.3)], cam='close', fx=['pop'], shake=True),
  b("You say: of course not.", cast=[J(0, e='happy', pose='wave')], cam='med'),
  b("They are on the seats. They are on the dashboard. One is wearing the seatbelt.", set='street', cast=[J(-0.8, e='smug', hold='parcel', z=1.3)], props=[P('van', 1.3, z=-1.9), P('berg', 0.7, z=1.2, scale=0.6)], cam='wide', fx=['honk', ('thud', 1.2)]),
  b("[suspicious] Is that a lamp on my steering wheel?", cast=[Z(0, e='woest', pose='point')], props=LAMP, cam='med', fx=['sting']),
  b("You say: [nervously] it is a small lamp.", cast=[J(0, e='worry', pose='shrug')], props=LAMP, cam='med', fx=['rimshot']),
  b("Two minutes to five. You drop the labels in a puddle.", cast=[J(0, e='shock', pose='both_up', a='shake')], props=[KLOK], cam='wide', fx=['splash']),
  b("The lady at the counter looks at you. Then at thirty one wet boxes.", cast=[M(0, e='deadpan', pose='arms_cross')], props=BERG, cam='med'),
  b("[deadpan] Name of the sender?", cast=[M(0, e='deadpan')], cam='close'),
  b("You say: the duck.", cast=[J(0, e='ziek')], cam='close', fx=['rimshot']),
  b("Christmas morning. Thank God for Omnivaleur: everything that sold is already off your other apps.", cast=[J(0, e='happy', hold='phone')], phone='meld:Sold £18~Removed from your other apps|Sold £7~Removed from your other apps|Sold £25~Removed from your other apps', fx=['ding', ('ding', 0.6), ('ding', 1.2)]),
  b("You have never felt so organised.", cast=[J(0, e='happy', pose='both_up', a='hop')], cam='med', fx=['tada']),
  b("[loudly] Then why is there a parcel in my glovebox?", cast=[Z(0, e='woest', hold='parcel')], cam='close', fx=['buzz'], shake=True),
  b("[deadpan] Sent to: your mum. Merry Christmas.", cast=[J(0, e='huil', pose='think')], cam='close', fx=['rimshot']),
]
bike = [
  b("[excited] Sunday. Your boyfriend goes to the shop.", cast=[J(0, e='happy', pose='wave')], cam='med', fx=['doorbell']),
  b("On the way out he gives you one rule.", cast=[J(0, e='smug', pose='arms_cross')], cam='med'),
  b("[shouting] Do NOT sell my bike!", cast=[J(0, e='woest', pose='point', z=0.3)], cam='close', fx=['sting'], shake=True),
  b("He owns one bike. He has not ridden it since the summer of the incident.", set='street', cast=[J(-0.6, e='huil')], props=[P('fiets', 0.6, z=0.3, scale=1.2)], cam='wide', fx=['crash']),
  b("It lives in the hallway. You have hit your shin on it four hundred times.", cast=[Z(0, e='woest', pose='fists', a='shake')], props=[P('fiets', 0.7, z=0.2)], cam='wide', fx=['thud', ('thud', 0.8)]),
  b("So you are not going to sell it.", cast=[Z(0, e='happy', pose='wave')], cam='med'),
  b("You are just going to see what it is worth.", cast=[Z(0, e='smug', hold='phone')], cam='close'),
  b("One photo. Omnivaleur writes the listing.", cast=[Z(0, e='happy', hold='phone')], phone='nieuw:🚲|Bike, barely used|Ridden once. It did not go well.', fx=['pop', ('pop', 1.0), ('ding', 2.4)]),
  b("Your thumb slips.", cast=[Z(0, e='shock', pose='both_up')], cam='close', fx=['boing']),
  b("[excited] Sold! Ninety pounds! Eleven seconds!", cast=[Z(0, e='shock', hold='phone')], phone='meld:Sold £90~Bike, barely used|New message~Can I pick it up in ten minutes', fx=['cash', ('cash', 0.6)]),
  b("Ten minutes later a stranger rides off on it.", set='street', cast=[B(0, e='happy', pose='wave')], props=[P('fiets', 0.0, z=0.7)], cam='wide', fx=['whoosh', 'ding']),
  b("Your boyfriend walks back up the road.", set='street', cast=[J(0, e='happy', pose='hold_low')], cam='wide'),
  b("[suspicious] That man has a nice bike.", cast=[J(0, e='happy', pose='point')], cam='med'),
  b("You say: [nervously] yes. Very nice.", cast=[Z(0, e='worry', pose='shrug')], cam='med'),
  b("He gets home. He looks at the hallway.", cast=[J(0, e='shock', pose='both_up')], cam='wide', fx=['sting']),
  b("You give him the ninety pounds. He is very quiet.", cast=[J(-0.55, e='deadpan'), Z(0.55, e='worry', pose='hold_out')], cam='two'),
  b("[deadpan] Then he asks what his games console is worth.", cast=[J(0, e='smug', hold='phone')], cam='close', fx=['rimshot']),
]
santa = [
  b("[excited] Office Secret Santa. Ten pound limit.", cast=[J(0, e='happy', **KADO)], cam='med', fx=['tada']),
  b("You pull out a name. It is your boss.", cast=[B(0, e='smug', pose='arms_cross')], cam='med', fx=['sting']),
  b("And your boss has one rule.", cast=[B(0, e='smug', pose='point')], cam='med'),
  b("[shouting] Nothing second hand!", cast=[B(0, e='woest', pose='point', z=0.4)], cam='close', fx=['pop'], shake=True),
  b("You have four hundred things at home. All of them second hand.", cast=[J(0, e='worry', pose='shrug')], props=STOCK, cam='wide'),
  b("So you take the lamp.", cast=[J(0, e='smug', pose='hold_out')], props=LAMP, cam='med', fx=['boing']),
  b("You remove the price sticker. Then the other price sticker. Then the one from nineteen ninety four.", cast=[J(0, e='neutral', pose='think')], props=LAMP, cam='close', fx=['tick', ('tick', 0.9), ('tick', 1.8)]),
  b("The office party. He unwraps it.", cast=[B(0, e='happy', **KADO)], cam='med'),
  b("He says nothing for a very long time.", cast=[B(0, e='deadpan', pose='hold_out')], props=LAMP, cam='close'),
  b("[quietly] That is my mother's lamp.", cast=[B(0, e='huil', pose='hold_out')], props=LAMP, cam='close', fx=['sting']),
  b("She gave it to a charity shop. You bought it there for two pounds.", cast=[J(0, e='ziek')], cam='close', fx=['rimshot']),
  b("You are about to be sacked. Then he asks how much.", cast=[B(-0.55, e='happy', pose='point'), J(0.55, e='shock')], props=EEND[:0], cam='two'),
  b("So you open Omnivaleur and list it in front of him.", cast=[J(0, e='happy', hold='phone')], phone='nieuw:💡|Lamp, very sentimental|Belonged to somebody important. Works on Tuesdays.', fx=['pop', ('pop', 1.2), ('ding', 2.6)]),
  b("He buys it for sixty pounds.", cast=[J(0, e='happy', hold='phone')], phone='meld:Sold £60~Lamp, very sentimental|Buyer~your boss', fx=['cash', ('cash', 0.5)]),
  b("[excited] Sixty pounds! Best Christmas ever!", cast=[J(0, e='happy', pose='both_up', a='hop')], cam='med', fx=['tada']),
  b("[deadpan] It is taken out of your salary.", cast=[B(0, e='smug', pose='arms_cross')], cam='close', fx=['rimshot']),
]
bath = [
  b("[excited] Christmas Eve. All you want is a bath.", cast=[Z(0, e='happy')], props=[P('bad', 0.0, z=0.2)], cam='wide'),
  b("Your boyfriend sells things online.", cast=[J(0, e='happy', pose='wave')], cam='med'),
  b("And you have one rule.", cast=[Z(0, e='smug', pose='arms_cross')], cam='med'),
  b("[shouting] Keep it OUT of the bath!", cast=[Z(0, e='woest', pose='point', z=0.3)], cam='close', fx=['sting'], shake=True),
  b("He nods. He is a very good nodder.", cast=[J(0, e='smug', pose='idle', a='hop')], cam='close', fx=['pop']),
  b("You open the bathroom door. Forty one coats.", cast=[Z(0, e='shock', pose='both_up')], props=[P('bad', 0.0, z=0.0), P('berg', 0.0, 0.4, 0.3, scale=0.9)], cam='wide', fx=['boing']),
  b("A mannequin's leg. A trombone. A traffic cone.", cast=[Z(0, e='woest', pose='fists')], props=BERG, cam='med', fx=['thud', ('honk', 1.0), ('pop', 2.0)]),
  b("[angry] Why is there a trombone?", cast=[Z(0, e='woest', pose='shrug')], cam='close', shake=True),
  b("He says: [nervously] it needed somewhere quiet.", cast=[J(0, e='worry', pose='shrug')], cam='med', fx=['rimshot']),
  b("You give him one hour.", cast=[Z(0, e='angry', pose='point')], props=[KLOK], cam='med', fx=['tick']),
  b("So he opens Omnivaleur. One photo per thing, it writes the rest.", cast=[J(0, e='happy', hold='phone')], phone='nieuw:🎺|Trombone, one careful owner|Lived briefly in a bath. Never been loud there.', fx=['pop', ('pop', 1.2), ('ding', 2.6)]),
  b("[excited] Ping. Ping! PING!", cast=[J(0, e='happy', hold='phone')], phone='meld:Sold £35~Trombone|Sold £8~Traffic cone|Offer £2~Leg|Sold £120~Forty one coats', fx=['cash', ('cash', 0.4), ('cash', 0.8), ('cash', 1.2)]),
  b("Fifty nine minutes. The bath is empty.", cast=[J(0, e='smug', pose='hands_hips')], props=[P('bad', 0.0, z=0.2), KLOK], cam='wide', fx=['tada']),
  b("You get in. Warm water. Bubbles. Silence.", cast=[Z(0, e='happy', lift=-0.5, z=0.1)], props=[P('bad', 0.0, z=0.35)], cam='med', fx=['splash']),
  b("Then someone knocks. A man is here for the bath.", cast=[D(0, e='happy', pose='wave')], cam='med', fx=['doorbell']),
  b("[deadpan] Ninety pounds. You are still in it.", cast=[Z(0, e='ziek')], cam='close', fx=['rimshot']),
]
VIDEOS = {'en-mum': maak('callum', mum), 'en-post': maak('dex', post), 'en-bike': maak('callum', bike), 'en-santa': maak('dex', santa), 'en-bath': maak('callum', bath)}
