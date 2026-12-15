"""Reeks 3 (herschreven na humoronderzoek, zie docs/social-video-humor-gids.md): oorzaak-gevolgketens met terugslag."""
from videos2 import JAY, MAIL, B1, C
B2 = dict(skin='#8d5a3c', hair='#111111', hairStyle='short', shirt='#d9a21b', pants='#3b3b44', hat='#2c5f9e')
DAD = dict(skin='#f0c8a0', hair='#c9c9c9', hairStyle='short', shirt='#6b4a2f', vest='#8a8f99', pants='#2b2f38', stubble=True)
MOM = dict(skin='#c98e6b', hair='#2a1a12', hairStyle='long', shirt='#9b6fd0', pants='#2c5f9e')
VIDEOS = {}

# A: geen product. Herkenbaar: "is dit nog beschikbaar?" onder een verkocht artikel. Terugslag: dezelfde vraag aan het eind.
VIDEOS['available'] = dict(tempo=1.18, gap=0.05, tail=1.5, hook='pov: your jacket is sold', end='Is this still available?',
  chars={'jay': (JAY, 'jay'), 'b2': (B2, 'buyer2')}, beats=[
  dict(who='narr', text="[dry] You sell a jacket for forty euros. Four minutes. Gone. Nice.", set='room', cast=[C('jay', 0, e='happy', hold='jacket')], fx=['cash']),
  dict(who='buyer2', text="[cheerful] Hi! Is this still available?", set='street', cast=[C('b2', 0, e='happy', hold='phone')], fx=['ding']),
  dict(who='narr', text="It says SOLD. In red. Next to the photo.", set='room', cast=[C('jay', 0, e='shock')], txt=('SOLD', '#e2453c', '#fff', 120, 520), fx=['sting']),
  dict(who='narr', text="So you, being polite, reply: sold, sorry.", cast=[C('jay', 0, e='smug', hold='phone')]),
  dict(who='buyer2', text="[cheerful] Great! What's your last price?", set='street', cast=[C('b2', 0, e='happy', hold='phone', a='hop')], fx=['ding']),
  dict(who='narr', text="So you block him.", set='room', cast=[C('jay', 0, e='angry', pose='point')], fx=['buzz']),
  dict(who='narr', text="He makes a new account. Same question.", set='street', cast=[C('b2', 0, e='smug', hold='phone')], txt=('NEW ACCOUNT', '#2c5f9e', '#fff', 80, 520)),
  dict(who='buyer2', text="[cheerful] Hi! Is this still available?", cast=[C('b2', 0, e='happy', hold='phone', a='hop')], fx=['ding']),
  dict(who='narr', text="So you delete the listing. Genius.", set='room', cast=[C('jay', 0, e='smug', pose='hands_hips')], fx=['tada']),
  dict(who='narr', text="Wait. He found it on your other app.", set='street', cast=[C('b2', 0, e='happy', hold='phone')], fx=['sting']),
  dict(who='buyer2', text="[triumphant] Found it on three apps! Last price?", cast=[C('b2', 0, e='happy', hold='phone', a='hop')], fx=['ding', 'ding']),
  dict(who='narr', text="So you throw the jacket in a pond.", set='park', cast=[C('jay', -0.75, e='angry', pose='point')], props=[dict(kind='jacket', pos=[-0.5, 1.2, 0.6], move=[2.6, 0.1, 1.4], mt=0.7, arc=1.6, scale=0.7, color='#2e7d5b')], fx=['whoosh', 'splash']),
  dict(who='narr', text="He fishes it out. Soaking wet.", cast=[C('jay', -0.75, e='shock'), C('b2', 0.75, e='happy', hold='jacket')], fx=['splash']),
  dict(who='buyer2', text="[cheerful] It's wet now. What's your last price?", cast=[C('jay', -0.75, e='deadpan'), C('b2', 0.75, e='happy', hold='jacket')], fx=['rimshot']),
  dict(who='narr', text="So you sell it to him for five euros. Peace.", set='room', cast=[C('jay', -0.75, e='sad', pose='both_up'), C('b2', 0.75, e='happy', hold='jacket')], fx=['cash']),
  dict(who='buyer2', text="[cheerful] Perfect! Do you have it in blue?", cast=[C('jay', -0.75, e='shock'), C('b2', 0.75, e='happy')], fx=['sting']),
  dict(who='narr', text="[dry] You list a new jacket. Four minutes. Gone. Four hours later...", cast=[C('jay', 0, e='worry', hold='phone')], fx=['cash', 'doorbell']),
  dict(who='buyer2', text="[cheerful] Hi! Is this still available?", set='street', cast=[C('b2', 0, e='happy', hold='phone')], fx=['ding', 'sting']),
])

# B: product als troef, statusomkeer. Terugslag: "That's a button" -> "It's a very good button".
VIDEOS['button'] = dict(tempo=1.12, gap=0.06, tail=1.6, hook="pov: dad says reselling isn't a real job", end='One click. Five apps. One dog.',
  chars={'jay': (JAY, 'jay'), 'dex': (DAD, 'dex'), 'mina': (MOM, 'mina')}, beats=[
  dict(who='dex', text="[stern] So what do you actually do all day?", set='room', cast=[C('dex', 0.75, e='deadpan', pose='arms_cross'), C('jay', -0.75, e='worry', hold='phone')]),
  dict(who='jay', text="I sell clothes.", cast=[C('dex', 0.75, e='deadpan', pose='arms_cross'), C('jay', -0.75, e='neutral', hold='phone')]),
  dict(who='dex', text="[flat] On your phone.", cast=[C('dex', 0.75, e='smug', pose='arms_cross'), C('jay', -0.75, e='neutral', hold='phone')]),
  dict(who='jay', text="On five apps.", cast=[C('dex', 0.75, e='shock'), C('jay', -0.75, e='smug', hold='phone')], fx=['ding']),
  dict(who='dex', text="[scoffs] Five? I can't even work one remote.", cast=[C('dex', 0.75, e='worry', pose='shrug'), C('jay', -0.75, e='deadpan', hold='phone')], fx=['rimshot']),
  dict(who='jay', text="One click. Omnivaleur puts it on all five.", cast=[C('dex', 0.75, e='deadpan'), C('jay', -0.75, e='smug', hold='phone', a='hop')], fx=['pop', 'ding']),
  dict(who='dex', text="[flat] That's not a job. That's a button.", cast=[C('dex', 0.75, e='smug', pose='arms_cross'), C('jay', -0.75, e='deadpan', hold='phone')]),
  dict(who='jay', text="[calm] Correct.", cast=[C('dex', 0.75, e='shock'), C('jay', -0.75, e='smug', hold='phone')], fx=['sting']),
  dict(who='mina', text="[excited] Honey! Your old jacket from the attic sold. To Germany!", cast=[C('dex', 0.9, e='shock'), C('mina', -0.1, e='happy', pose='both_up', z=-0.5), C('jay', -0.9, e='happy', hold='phone')], fx=['cash', 'tada']),
  dict(who='dex', text="[shocked] My nineteen ninety-four jacket?", cast=[C('dex', 0.9, e='shock'), C('mina', -0.1, e='happy', z=-0.5), C('jay', -0.9, e='smug', hold='phone')]),
  dict(who='jay', text="One hundred eighty euros.", cast=[C('dex', 0.9, e='shock'), C('mina', -0.1, e='happy', z=-0.5), C('jay', -0.9, e='smug', hold='phone')], txt=('EUR 180', '#2e7d5b', '#fff', 90, 520), fx=['cash']),
  dict(who='dex', text="[quietly] ...Where's the button?", cast=[C('dex', 0.75, e='worry'), C('jay', -0.75, e='smug', pose='point')], fx=['tick']),
  dict(who='mina', text="[suspicious] Henk. Why is the dog listed?", cast=[C('dex', 0.9, e='worry'), C('mina', -0.1, e='shock', pose='point', z=-0.5), C('jay', -0.9, e='shock')], fx=['sting']),
  dict(who='dex', text="[proud] Five apps. One click.", cast=[C('dex', 0.9, e='happy', pose='hands_hips'), C('mina', -0.1, e='shock', z=-0.5), C('jay', -0.9, e='shock')], fx=['pop']),
  dict(who='jay', text="[panicking] Delist the dog!", cast=[C('dex', 0.9, e='happy'), C('mina', -0.1, e='shock', z=-0.5), C('jay', -0.9, e='angry', a='shake')], fx=['buzz'], shake=1),
  dict(who='dex', text="[sheepish] Sold. To Belgium.", cast=[C('dex', 0.75, e='sad', pose='shrug'), C('jay', -0.75, e='shock')], fx=['cash', 'rimshot']),
  dict(who='jay', text="[long pause] ...It's a very good button.", cast=[C('dex', 0.75, e='happy'), C('jay', -0.75, e='deadpan', pose='arms_cross')], fx=['tada']),
])

# C: pijnketting, product pas in de terugslag. Terugslag: de kopers vragen om een hoed.
VIDEOS['double'] = dict(tempo=1.18, gap=0.05, tail=1.5, hook='pov: you sold it twice', end='Sold once.',
  chars={'jay': (JAY, 'jay'), 'b1': (B1, 'buyer1'), 'b2': (B2, 'buyer2')}, beats=[
  dict(who='narr', text="[dry] You list a jacket on two apps. Forty euros.", set='room', cast=[C('jay', 0, e='happy', hold='phone')]),
  dict(who='narr', text="Same minute, it sells on both. Congratulations.", cast=[C('jay', 0, e='shock', hold='phone')], txt=('SOLD x2', '#e2453c', '#fff', 110, 520), fx=['ding', 'ding', 'sting']),
  dict(who='narr', text="So you, being honest, cancel one.", cast=[C('jay', 0, e='worry', pose='point')], fx=['tick']),
  dict(who='buyer2', text="[calm] Cancel? I already told my wife it's coming.", set='street', cast=[C('b2', 0, e='worry', pose='shrug')], fx=['sting']),
  dict(who='narr', text="So you buy the jacket back from the other buyer.", set='post', cast=[C('jay', -0.75, e='worry'), C('b1', 0.75, e='smug')], fx=['whoosh']),
  dict(who='buyer1', text="[sweetly] Sure. Two hundred euros.", cast=[C('jay', -0.75, e='shock'), C('b1', 0.75, e='happy')], fx=['cash']),
  dict(who='narr', text="You pay two hundred. For a forty euro jacket. Genius.", cast=[C('jay', -0.75, e='sad', pose='hold_low'), C('b1', 0.75, e='happy', pose='both_up')], fx=['cash', 'tada']),
  dict(who='narr', text="Wait. You still have to ship it to the wife.", set='street', cast=[C('jay', -0.75, e='worry', hold='parcel'), C('b2', 0.75, e='happy')], fx=['sting']),
  dict(who='buyer2', text="[confused] This is a jacket. We wanted a hat.", cast=[C('jay', -0.75, e='shock'), C('b2', 0.75, e='worry', hold='parcel')], fx=['rimshot']),
  dict(who='narr', text="So you refund him. He leaves one star.", set='room', cast=[C('jay', 0, e='sad')], txt=('1 STAR', '#ffd23f', '#1a1a1a', 100, 520), fx=['buzz']),
  dict(who='narr', text="[dry] Total: minus one hundred sixty euros. One star. And a jacket.", cast=[C('jay', 0, e='deadpan', hold='jacket')], fx=['thud']),
  dict(who='narr', text="Or. You list it once with Omnivaleur. When it sells, it leaves your other apps.", cast=[C('jay', 0, e='happy', hold='phone', a='hop')], fx=['pop', 'ding']),
  dict(who='narr', text="Sold once. Finally.", cast=[C('jay', 0, e='happy', pose='both_up')], fx=['tada']),
  dict(who='buyer2', text="[hopeful] Do you have it in a hat?", set='street', cast=[C('b2', 0, e='happy', hold='phone')], fx=['rimshot']),
  dict(who='jay', text="[deadpan] No.", set='room', cast=[C('jay', 0, e='deadpan')], fx=['thud']),
])
