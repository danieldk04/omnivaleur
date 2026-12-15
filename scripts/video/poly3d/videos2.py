"""Reeks 2: snelle beats via dsl.auto. Per beat: who, text, set, cast[c,x,pose,e,a,mv,hold], props, fx, txt, cam, shake."""
JAY = dict(skin='#e8b894', hair='#3b2a20', hairStyle='short', shirt='#12a594', pants='#3d4a5c', shoes='#f2f2f2')
JUDGE = dict(skin='#f0c8a0', hair='#e8e8e8', hairStyle='short', shirt='#1a1a1a', pants='#1a1a1a', stubble=False)
MAIL = dict(skin='#f0c8a0', hair='#6b4a2f', hairStyle='short', shirt='#2c5f9e', pants='#1f2a44', hat='#1f3a7a')
MINA = dict(skin='#c98e6b', hair='#2a1a12', hairStyle='long', shirt='#e9eef5', pants='#2b2f38', hat=None)
B1 = dict(skin='#c98e6b', hair='#2a1a12', hairStyle='long', shirt='#e07a9a', pants='#2c5f9e')
GOOSE = dict(skin='#ffd23f', hair='#ffffff', hairStyle='short', shirt='#ffffff', pants='#ff9f1c', shoes='#ff9f1c', scale=0.55)
def C(c, x=0, **k): return dict(c=c, x=x, **k)
VIDEOS = {}

VIDEOS['sock'] = dict(tempo=1.14, gap=0.07, tail=1.6, hook='pov: your dryer ate a sock', end='Still the dryer\'s fault',
  chars={'jay': (JAY, 'jay'), 'dex': (JUDGE, 'dex'), 'mail': (MAIL, 'mail')}, beats=[
  dict(who='narr', text="[dry] Your dryer eats one sock.", set='room', cast=[C('jay', 0, hold='sock', e='shock')], fx=['pop']),
  dict(who='jay', text="[panicked] Where is it?!", cast=[C('jay', 0, e='shock', a='shake')], shake=1),
  dict(who='narr', text="So you sue the dryer.", set='church', cast=[C('jay', -0.8, e='angry', pose='point'), C('dex', 0.8, e='deadpan')], fx=['ding']),
  dict(who='dex', text="[deep voice] The dryer pleads the fifth.", cast=[C('jay', -0.8, e='angry', pose='fists'), C('dex', 0.8, e='deadpan')], fx=['rimshot']),
  dict(who='narr', text="So you sue the judge.", cast=[C('jay', -0.8, e='smug', a='hop'), C('dex', 0.8, e='shock')], fx=['pop']),
  dict(who='dex', text="[furious] Bailiff! Remove this man!", cast=[C('jay', -0.8, e='shock'), C('dex', 0.8, e='angry', pose='point')], fx=['thud'], shake=1),
  dict(who='narr', text="So you escape through a window.", set='street', cast=[C('jay', 3.0, e='worry', mv=(-4, 0.4), mt=1.1)], fx=['whoosh', 'crash']),
  dict(who='narr', text="And hide at the post office.", set='post', cast=[C('jay', -0.75, e='worry')], fx=['doorbell']),
  dict(who='narr', text="Disguised as a parcel.", cast=[C('jay', -0.75, e='deadpan', a='tiny')], props=[dict(kind='parcel', pos=[-0.75, 0, 0.5], scale=1.4, stay=False)], fx=['pop']),
  dict(who='mail', text="[deadpan] Sir. This parcel is blinking.", cast=[C('jay', -0.75, e='worry', a='tiny'), C('mail', 0.75, e='deadpan', pose='arms_cross')]),
  dict(who='narr', text="They ship you to the moon. Cheapest rate.", set='moon', cast=[C('jay', 0, e='shock', a='lift')], fx=['whoosh', 'bigpop']),
  dict(who='narr', text="No sock up here either.", cast=[C('jay', 0, e='sad', pose='shrug')]),
  dict(who='jay', text="[into radio] Houston. I lost a sock.", cast=[C('jay', 0, e='sad', pose='phone')], fx=['beep']),
  dict(who='robot', text="Houston here. Have you checked inside your other sock?", cast=[C('jay', 0, e='shock', pose='phone')], fx=['beep']),
  dict(who='jay', text="[stunned] ...What?", cast=[C('jay', 0, e='shock')], fx=['sting']),
  dict(who='narr', text="You pull off your shoe.", cast=[C('jay', 0, e='worry', pose='hold_low')], props=[dict(kind='sock', pos=[0.3, 0.15, 0.6], scale=2.2, color='#e2453c')], fx=['pop']),
  dict(who='narr', text="[dry] The sock was inside the other sock. All along.", cast=[C('jay', 0, e='deadpan', pose='hands_hips')], props=[dict(kind='sock', pos=[0.3, 0.15, 0.6], scale=2.2, color='#e2453c')], fx=['sting', 'rimshot']),
  dict(who='jay', text="[quietly] I hate this planet.", cast=[C('jay', 0, e='sad', pose='arms_cross')], fx=['tick']),
])

VIDEOS['monday'] = dict(tempo=1.14, gap=0.07, tail=1.5, hook='pov: you try to return a Monday', end='Press 3 to cry',
  chars={'jay': (JAY, 'jay'), 'mina': (MINA, 'mina')}, beats=[
  dict(who='robot', text="Thank you for calling. Your call is important to us.", set='room', cast=[C('jay', 0, hold='phone', e='neutral')], fx=['beep']),
  dict(who='robot', text="Press one for existing problems. Press two for new problems. Press three to cry.", cast=[C('jay', 0, hold='phone', e='worry')], txt=('PRESS 3 TO CRY', '#ffd23f', '#1a1a1a')),
  dict(who='jay', text="[sighs] Three.", cast=[C('jay', 0, hold='phone', e='sad')], fx=['beep']),
  dict(who='robot', text="Crying selected. Please hold.", cast=[C('jay', 0, hold='phone', e='sad', a='hop')], fx=['ding']),
  dict(who='mina', text="[bright] Hello! How can I help you today?", set='call', cast=[C('mina', 0, e='happy')], fx=['doorbell']),
  dict(who='jay', text="I'd like to return my Monday.", set='room', cast=[C('jay', 0, hold='phone', e='deadpan')]),
  dict(who='mina', text="[confused] ...Is it damaged?", set='call', cast=[C('mina', 0, e='worry')]),
  dict(who='jay', text="[deadpan] Emotionally.", set='room', cast=[C('jay', 0, hold='phone', e='deadpan')], fx=['rimshot']),
  dict(who='mina', text="[professional] Do you have the receipt?", set='call', cast=[C('mina', 0, e='smug')]),
  dict(who='jay', text="It's in my other Monday.", set='room', cast=[C('jay', 0, hold='phone', e='sad')], fx=['tick']),
  dict(who='mina', text="Sir, Mondays are only returnable within thirty days.", set='call', cast=[C('mina', 0, e='smug', pose='hands_hips')]),
  dict(who='jay', text="[outraged] It's been thirty YEARS!", set='room', cast=[C('jay', 0, hold='phone', e='angry', a='shake')], shake=1, fx=['thud']),
  dict(who='mina', text="[sweetly] Then congratulations. It's yours.", set='call', cast=[C('mina', 0, e='happy', pose='both_up')], fx=['tada']),
  dict(who='jay', text="[desperate] Can I swap it for a Friday?", set='room', cast=[C('jay', 0, hold='phone', e='worry', a='hop')]),
  dict(who='mina', text="Fridays are sold out. May I offer you a Sunday evening?", set='call', cast=[C('mina', 0, e='happy')]),
  dict(who='jay', text="[long pause] ...That's worse.", set='room', cast=[C('jay', 0, hold='phone', e='shock')], fx=['sting']),
  dict(who='mina', text="[cheerful] Everyone says that!", set='call', cast=[C('mina', 0, e='happy', a='hop')], fx=['pop']),
  dict(who='robot', text="This call may be recorded for training purposes. Mondays.", set='room', cast=[C('jay', 0, hold='phone', e='sad')], fx=['beep']),
])

VIDEOS['goose'] = dict(tempo=1.14, gap=0.07, tail=1.5, hook='pov: the mailman has an excuse', end='Tracking: married to a goose',
  chars={'b1': (B1, 'buyer1'), 'mail': (MAIL, 'mail'), 'goose': (GOOSE, 'goose')}, beats=[
  dict(who='buyer1', text="[furious] WHERE IS MY PARCEL?!", set='post', cast=[C('b1', -0.75, e='angry', a='shake'), C('mail', 0.75, e='worry')], shake=1, fx=['thud']),
  dict(who='mail', text="[calm] Ma'am. A goose took it.", cast=[C('b1', -0.75, e='shock'), C('mail', 0.75, e='deadpan')]),
  dict(who='buyer1', text="[flat] A goose.", cast=[C('b1', -0.75, e='deadpan'), C('mail', 0.75, e='deadpan')], fx=['tick']),
  dict(who='mail', text="Big goose. Very rude.", set='park', cast=[C('mail', -0.75, e='worry', hold='parcel'), C('goose', 1.0, e='smug')], fx=['whoosh']),
  dict(who='goose', text="[smug] Honk.", cast=[C('mail', -0.75, e='shock', hold='parcel'), C('goose', 1.0, e='smug', hold='parcel', a='hop')], fx=['honk', 'pop']),
  dict(who='mail', text="So I chased him through three parks.", set='park', cast=[C('mail', 0.5, e='angry', mv=(-3, 0.4), mt=1.2), C('goose', 2.0, e='smug', mv=(0.8, 0.4), mt=1.2)], fx=['whoosh', 'step']),
  dict(who='goose', text="Honk.", set='street', cast=[C('mail', -0.5, e='angry', mv=(-3, 0.4), mt=0.9), C('goose', 1.2, e='smug', mv=(0, 0.4), mt=0.9)], fx=['honk']),
  dict(who='mail', text="Over a bridge. Through a car wash.", set='shop', cast=[C('mail', -0.5, e='worry', mv=(-3, 0.4), mt=0.9), C('goose', 1.2, e='smug', mv=(0, 0.4), mt=0.9)], fx=['splash', 'whoosh']),
  dict(who='mail', text="He ran into a church. I followed.", set='church', cast=[C('mail', -0.8, e='worry', mv=(-3.5, 0.4), mt=0.8), C('goose', 0.8, e='smug', mv=(0, 0.4), mt=0.8)], fx=['doorbell']),
  dict(who='mail', text="[quietly] And somehow... we got married.", cast=[C('mail', -0.6, e='shock', pose='both_up'), C('goose', 0.6, e='happy', hold='ring', hold_scale=2.0)], props=[dict(kind='ring', pos=[0, 1.8, 0.6], scale=3.0, dt=0.3)], fx=['tada', 'ding']),
  dict(who='goose', text="[proud] Honk.", cast=[C('mail', -0.6, e='happy'), C('goose', 0.6, e='happy', a='hop')], txt=('JUST MARRIED', '#ff4d8d', '#fff'), fx=['honk', 'cash']),
  dict(who='buyer1', text="[shaking] I ordered... socks.", set='post', cast=[C('b1', -0.75, e='angry', a='shake'), C('mail', 0.75, e='happy')], fx=['sting']),
  dict(who='mail', text="[proud] He's wearing them. They look great.", cast=[C('b1', -0.75, e='shock'), C('mail', 0.75, e='happy', pose='point')], fx=['rimshot']),
  dict(who='buyer1', text="[defeated] Can I at least get an invite?", cast=[C('b1', -0.75, e='sad'), C('mail', 0.75, e='happy')]),
  dict(who='mail', text="[warm] Plus one. Bring socks.", cast=[C('b1', -0.75, e='happy'), C('mail', 0.75, e='happy', pose='wave')], fx=['tada']),
])
