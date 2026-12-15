"""Reeks 4: breed publiek, geen product. Andere stemmen, poppetjes en plekken. Zie docs/social-video-humor-gids.md (rol D)."""
from videos2 import C
SUIT = dict(skin='#e8b894', hair='#ffffff', hairStyle='cap', shirt='#f4f4f4', pants='#f4f4f4', shoes='#8a8a8a')
SUIT2 = dict(skin='#8d5a3c', hair='#ffffff', hairStyle='cap', shirt='#f4f4f4', pants='#f4f4f4', shoes='#8a8a8a')
NASA = dict(skin='#f0c8a0', hair='#cccccc', hairStyle='bald', shirt='#ffffff', tie='#1d2330', pants='#2b2f38', glasses=True)
DORIS = dict(skin='#f0c8a0', hair='#e6e6e6', hairStyle='bun', shirt='#d98ab0', pants='#6b4a7a', scale=0.92)
GREG = dict(skin='#f0c8a0', hair='#6b4a2f', hairStyle='short', shirt='#cfd8e3', tie='#2c5f9e', pants='#2b2f38', glasses=True)
HR = dict(skin='#c98e6b', hair='#111111', hairStyle='long', shirt='#7a2f4a', pants='#2b2f38')
GRAN = dict(skin='#f0c8a0', hair='#eeeeee', hairStyle='bun', shirt='#9b6fd0', pants='#444a5c', glasses=True, scale=0.9)
CLERK = dict(skin='#e8b894', hair='#222222', hairStyle='cap', shirt='#c0392b', pants='#2b2f38', hat='#c0392b')
VIDEOS = {}

VIDEOS['oven'] = dict(tempo=1.16, gap=0.05, tail=1.5, hook='pov: you just landed on the moon', end='One small step. One hot iron.',
  chars={'neil': (SUIT, 'will'), 'buzz': (SUIT2, 'callum'), 'nasa': (NASA, 'bill'), 'doris': (DORIS, 'alice')}, beats=[
  dict(who='will', text="[radio voice] Houston. Small problem.", set='moon', cast=[C('neil', -0.6, e='worry', pose='phone'), C('buzz', 0.7, e='deadpan', pose='arms_cross')], fx=['beep']),
  dict(who='bill', text="[tense] Is it the engine?", set='call', cast=[C('nasa', 0, e='shock', pose='both_up')], fx=['beep']),
  dict(who='will', text="[stammering] I think... I left the oven on.", set='moon', cast=[C('neil', -0.6, e='sad', pose='phone'), C('buzz', 0.7, e='deadpan', pose='arms_cross')], fx=['sting']),
  dict(who='bill', text="[flat] ...The oven.", set='call', cast=[C('nasa', 0, e='deadpan')], fx=['tick'], gap=-0.25),
  dict(who='callum', text="[muttering] He does this every mission.", set='moon', cast=[C('neil', -0.6, e='sad', pose='phone'), C('buzz', 0.7, e='deadpan', pose='shrug')], fx=['rimshot']),
  dict(who='bill', text="Neil. You are two hundred forty thousand miles from that oven.", set='call', cast=[C('nasa', 0, e='angry', pose='point')]),
  dict(who='will', text="[panicking] That's what makes it worse!", set='moon', cast=[C('neil', -0.6, e='shock', a='hop'), C('buzz', 0.7, e='deadpan', pose='arms_cross')], fx=['sting']),
  dict(who='bill', text="[sighing] Fine. I'll call the neighbor.", set='call', cast=[C('nasa', 0, e='sad', pose='phone')], fx=['beep', 'beep']),
  dict(who='alice', text="[sleepy, British] Hello? It's four in the morning.", set='room', cast=[C('doris', 0, e='worry', pose='phone')], fx=['doorbell']),
  dict(who='bill', text="Ma'am, this is NASA. Could you check Neil's oven?", set='call', cast=[C('nasa', 0, e='happy', pose='phone')]),
  dict(who='alice', text="[puzzled] Neil? He's on the moon, dear.", set='room', cast=[C('doris', 0, e='deadpan', pose='phone')], fx=['pop']),
  dict(who='bill', text="[tired] Yes, ma'am. That's the problem.", set='call', cast=[C('nasa', 0, e='sad', pose='phone')]),
  dict(who='alice', text="[checking, a pause] ...Oven's off.", set='room', cast=[C('doris', 0, e='happy', a='hop')], fx=['ding']),
  dict(who='will', text="[relieved] Oh, thank goodness. Okay! One small step.", set='moon', cast=[C('neil', -0.6, e='happy', pose='both_up', a='hop'), C('buzz', 0.7, e='happy', pose='wave')], fx=['tada']),
  dict(who='alice', text="[sweetly, over the radio] But dear. You left the iron on.", set='room', cast=[C('doris', 0, e='smug', pose='phone')], fx=['sting', 'rimshot']),
  dict(who='will', text="[whispering] ...Buzz. We're going home.", set='moon', cast=[C('neil', -0.6, e='shock'), C('buzz', 0.7, e='deadpan', pose='arms_cross')], fx=['thud']),
  dict(who='callum', text="[flat] I knew it.", cast=[C('neil', -0.6, e='sad'), C('buzz', 0.7, e='smug', pose='arms_cross')], fx=['tick']),
])

VIDEOS['mustard'] = dict(tempo=1.2, gap=0.04, tail=1.5, hook='pov: someone eats your office lunch', end='Mystery solved.',
  chars={'greg': (GREG, 'eric'), 'hr': (HR, 'laura')}, beats=[
  dict(who='narr', text="[dry] Someone eats your lunch from the office fridge. Every. Single. Day.", set='call', cast=[C('greg', 0, e='angry', pose='fists')], fx=['buzz']),
  dict(who='narr', text="You wake up every morning with a stomach ache and mustard on your face. Unrelated.", set='room', cast=[C('greg', 0, e='sad', pose='hands_hips')], fx=['tick']),
  dict(who='narr', text="So you write your name on the sandwich.", set='call', cast=[C('greg', 0, e='smug', pose='point')], txt=('GREG', '#ffd23f', '#1a1a1a', 100, 520), fx=['pop']),
  dict(who='narr', text="It's gone by lunch.", cast=[C('greg', 0, e='shock', a='shake')], fx=['sting']),
  dict(who='narr', text="So you write: POISON.", cast=[C('greg', 0, e='smug', pose='point')], txt=('POISON', '#e2453c', '#fff', 110, 520), fx=['pop']),
  dict(who='narr', text="Gone by lunch. Whoever it is, is brave.", cast=[C('greg', 0, e='shock', a='hop')], fx=['sting']),
  dict(who='narr', text="So you buy a safe. For a sandwich. Two hundred euros.", cast=[C('greg', 0, e='smug', pose='hands_hips')], props=[dict(kind='parcel', pos=[0.9, 0, 0.5], scale=1.6, color='#444a5c')], fx=['cash', 'thud']),
  dict(who='narr', text="[beat] The safe is gone too.", cast=[C('greg', 0, e='shock')], fx=['sting', 'crash']),
  dict(who='laura', text="[carefully] Greg. HR checked the cameras.", cast=[C('greg', -0.75, e='worry'), C('hr', 0.75, e='deadpan', pose='arms_cross')]),
  dict(who='eric', text="[hopeful] You found him?", cast=[C('greg', -0.75, e='happy'), C('hr', 0.75, e='deadpan', pose='arms_cross')]),
  dict(who='laura', text="[gently] Greg. It's you.", cast=[C('greg', -0.75, e='shock'), C('hr', 0.75, e='worry')], fx=['sting']),
  dict(who='eric', text="[long pause] ...That explains the mustard.", cast=[C('greg', -0.75, e='deadpan'), C('hr', 0.75, e='worry')], fx=['rimshot']),
  dict(who='laura', text="And the safe is in your garage.", cast=[C('greg', -0.75, e='shock'), C('hr', 0.75, e='worry', pose='point')], fx=['thud']),
  dict(who='eric', text="[proud] ...Good safe.", cast=[C('greg', -0.75, e='happy', pose='hands_hips'), C('hr', 0.75, e='deadpan')], fx=['tada']),
])

VIDEOS['checkout'] = dict(tempo=1.18, gap=0.04, tail=1.5, hook='pov: grandma at self-checkout', end='Unexpected grandmother',
  chars={'gran': (GRAN, 'alice'), 'clerk': (CLERK, 'will')}, beats=[
  dict(who='robot', text="Unexpected item in bagging area.", set='shop', cast=[C('gran', 0, e='worry', hold='banana', hold_scale=2.2)], fx=['beep', 'buzz']),
  dict(who='alice', text="[sweetly] It's a banana, dear.", cast=[C('gran', 0, e='happy', hold='banana', hold_scale=2.2)]),
  dict(who='robot', text="Please remove the item.", cast=[C('gran', 0, e='deadpan', hold='banana', hold_scale=2.2)], fx=['beep']),
  dict(who='alice', text="[patient] I did, dear. Now there's nothing.", cast=[C('gran', 0, e='worry', pose='shrug')]),
  dict(who='robot', text="Unexpected nothing in bagging area.", cast=[C('gran', 0, e='shock', pose='shrug')], fx=['buzz', 'sting']),
  dict(who='alice', text="[confused] ...Now it wants the nothing back?", cast=[C('gran', 0, e='worry', pose='hold_low')], fx=['tick']),
  dict(who='will', text="[tired] Ma'am, step back. Let me.", cast=[C('gran', -0.75, e='worry'), C('clerk', 0.75, e='deadpan', pose='hands_hips')], fx=['step']),
  dict(who='robot', text="Unexpected clerk in bagging area.", cast=[C('gran', -0.75, e='worry'), C('clerk', 0.75, e='shock')], fx=['beep', 'buzz']),
  dict(who='will', text="[flat] I'm standing three feet away.", cast=[C('gran', -0.75, e='deadpan'), C('clerk', 0.75, e='angry', pose='point')], fx=['rimshot']),
  dict(who='robot', text="Please wait for assistance.", cast=[C('gran', -0.75, e='worry'), C('clerk', 0.75, e='deadpan')], fx=['beep']),
  dict(who='will', text="[shouting] I AM the assistance!", cast=[C('gran', -0.75, e='shock'), C('clerk', 0.75, e='angry', a='shake')], shake=1, fx=['thud']),
  dict(who='robot', text="Unexpected assistance.", cast=[C('gran', -0.75, e='shock'), C('clerk', 0.75, e='shock')], fx=['buzz', 'sting']),
  dict(who='alice', text="[kindly] Dear, I'll just pay for the banana.", cast=[C('gran', 0, e='happy', hold='banana', hold_scale=2.2)], fx=['pop']),
  dict(who='robot', text="Thank you for shopping. Please take your unexpected grandmother.", cast=[C('gran', 0, e='smug', pose='hands_hips')], fx=['beep', 'tada']),
  dict(who='alice', text="[proud] Thank you, dear.", cast=[C('gran', 0, e='happy', pose='wave')], fx=['pop']),
])
