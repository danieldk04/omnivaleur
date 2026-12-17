"""Voorbeeld van de blokstijl in het Engels (opzet voor de wekelijkse EN-routine; niet ingepland, niet hergebruiken als video)."""
from videos2 import C
from videos7 import JIJ, ZIJ, P, J, Z, b

def blok_en(stem, beats):  # stem: 'callum' of 'dex', om en om
    return dict(lang='en', eentake=stem, stability=0.5, tempo=1.2, maxpauze=0.22, muziek=False, tail=2.0, blok=True,
                end='Omnivaleur. 7 days free.', chars={'jij': (JIJ, 'jij'), 'zij': (ZIJ, 'zij')}, beats=beats)

beats = [
  b("[excited] Sunday night. Your girlfriend wants the table back.", cast=[Z(0, e='angry', pose='hands_hips')], props=[P('berg', -1.0, z=0.9), P('doos', 1.1, z=0.9)], cam='wide'),
  b("She has one rule:", cast=[Z(0, e='angry', pose='arms_cross')], cam='med'),
  b("[shouting] NO parcels where we eat!", cast=[Z(0, e='woest', pose='point', z=0.3)], cam='close', fx=['sting'], shake=True),
  b("So you, [sarcastically] total genius, put them in the bed.", cast=[J(0, e='smug', hold='parcel')], cam='med', fx=['boing']),
  b("Then you think: Omnivaleur.", cast=[J(0, e='shock', pose='point')], cam='close', fx=['ding']),
  b("One photo. It writes the listing. One button: Vinted and eBay.", cast=[J(0, e='happy', hold='phone')], phone='nieuw:🦆|Stuffed duck, one eye|Left eye is loose. Has seen things.', fx=['pop', ('pop', 1.2), ('ding', 2.6)]),
  b("[excited] Ping. Ping! PING!", cast=[J(0, e='happy', hold='phone')], phone='meld:Sold £9~Stuffed duck|Sold £4~Lamp that sometimes works|Offer £1~Her dad\'s coat', fx=['cash', ('cash', 0.5), ('cash', 1.0)]),
  b("[deadpan] She sold the bed. With you in it.", cast=[J(0, e='huil', pose='think')], cam='close', fx=['rimshot']),
]
VIDEOS = {'en-voorbeeld': blok_en('callum', beats)}
