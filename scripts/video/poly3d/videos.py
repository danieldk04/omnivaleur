"""Regie per video: beats (wie zegt wat) en director (waar staat wie, wat doet wie, welke camera). Tijden komen uit de stem."""
from build import cam

JAY = dict(skin='#e8b894', hair='#3b2a20', hairStyle='short', shirt='#12a594', pants='#3d4a5c', shoes='#f2f2f2')
DEX = dict(skin='#f0c8a0', hair='#c9a14a', hairStyle='short', shirt='#e9eef5', vest='#5b6b7f', tie='#c0392b', pants='#2b2f38', stubble=True)
B1 = dict(skin='#c98e6b', hair='#2a1a12', hairStyle='long', shirt='#e07a9a', pants='#2c5f9e')
B2 = dict(skin='#8d5a3c', hair='#111111', hairStyle='short', shirt='#d9a21b', pants='#3b3b44', hat='#2c5f9e')
MAIL = dict(skin='#f0c8a0', hair='#6b4a2f', hairStyle='short', shirt='#2c5f9e', pants='#1f2a44', hat='#1f3a7a')
GREEN = '#2e7d5b'

# gedeelde cameras (kamer-set, personages op x -0.55 en 0.55)
W = lambda dz=0: cam([0, 1.5, 6.2 - dz], [0, 1.3, 0.4], 40)
WW = cam([0, 1.5, 6.6], [0, 1.25, 0.2], 50)
CJ = lambda dz=0, fov=34: cam([-0.2, 1.68, 3.1 - dz], [-0.55, 1.62, 0.4], fov)
CD = lambda dz=0, fov=34: cam([0.2, 1.68, 3.1 - dz], [0.55, 1.62, 0.4], fov)


def v1(L, S, total):
    S.hook = dict(text='pov: he asks how you track 43 listings', s=0.0, e=3.4)
    S.end = dict(text='Tag a reseller who runs on memory', s=total - 2.4)
    jay = S.char('jay', JAY, -0.55, 0.4, 0.5); dex = S.char('dex', DEX, 0.55, 0.4, -0.5)
    b1 = S.char('b1', B1, 3.2, -0.5, -1.2); b2 = S.char('b2', B2, -3.2, -0.5, 1.2)
    S.prop('gj', 'jacket', [0, 0, 0], color=GREEN, scale=0.7)
    l = [x for x in L if x]
    # shots
    S.shot(0, l[0].e + 0.1, 'room', W(), W(0.7))
    S.shot(l[1].s - 0.05, l[1].e + 0.05, 'room', CJ(), CJ(0.3))
    S.shot(l[2].s - 0.05, l[2].e + 0.05, 'room', CD(), CD(0.3, 30))
    S.shot(l[3].s - 0.05, l[3].s + 2.0, 'room', CJ(0, 36), CJ(0.3, 33))
    S.shot(l[3].s + 2.0, l[3].e + 0.05, 'room', W(), W(0.5))
    S.shot(l[4].s - 0.05, l[4].e + 0.05, 'room', CD(), CD(0.5, 28), shake=[[l[4].s + 0.1, 0.4, 0.03]])
    S.shot(l[5].s - 0.05, l[5].e + 0.05, 'room', CJ(0, 32), CJ(0.4, 30))
    S.shot(l[6].s - 0.05, l[6].e + 0.05, 'room', CD(0, 32), CD(0.3, 32))
    S.shot(l[7].s - 0.05, l[7].e + 0.7, 'room', CJ(0.2, 30), CJ(0.8, 28))
    S.shot(l[7].e + 0.7, l[8].s - 0.05, 'room', W(), W(0.4), shake=[[l[7].e + 0.75, 0.3, 0.02]])
    S.shot(l[8].s - 0.05, l[9].e + 0.2, 'room', WW, WW)
    S.shot(l[10].s - 0.05, l[10].e + 0.55, 'room', CJ(0, 36), CJ(0.8, 28))
    S.shot(l[10].e + 0.55, total, 'room', CD(0, 34), CD(0.4, 30))
    # Jay
    S.tr(jay, 'expr', 0, l[1].s, name='smug'); S.tr(jay, 'pose', l[0].e - 0.9, l[1].s + 0.1, name='think')
    S.tr(jay, 'pose', l[1].s + 0.1, l[1].e, name='hands_hips'); S.tr(jay, 'expr', l[1].s, l[1].e + 0.2, name='happy')
    S.tr(jay, 'pose', l[3].s, l[7].e + 0.9, name='hold_low'); S.tr(jay, 'hold', l[3].s, total, item='jacket')
    S.tr(jay, 'expr', l[3].s, l[4].e, name='smug'); S.tr(jay, 'expr', l[5].s, l[5].e, name='happy'); S.tr(jay, 'expr', l[7].s, l[7].e + 0.8, name='smug')
    S.tr(jay, 'expr', l[8].s, l[10].s, name='worry'); S.tr(jay, 'pose', l[7].e + 0.9, total, name='hold_low'); S.tr(jay, 'expr', l[10].s, total, name='worry')
    S.tr(jay, 'turn', l[8].s - 0.2, l[9].s + 0.4, a=0.5, b=0.1)
    # jacket prop: in Jays hand vanaf zin 4
    S.tr('gj', 'show', l[3].s, total + 1); S.tr('gj', 'hold', l[3].s, total + 1, who='jay')
    # Dex
    S.tr(dex, 'expr', 0, l[1].s, name='shock'); S.tr(dex, 'pose', 0, l[0].e, name='shrug')
    S.tr(dex, 'expr', l[1].e, l[3].s, name='worry'); S.tr(dex, 'expr', l[3].e, l[5].s, name='shock'); S.tr(dex, 'hop', l[4].s + 0.1, l[4].s + 0.5, n=1, h=0.1)
    S.tr(dex, 'pose', l[5].e, total, name='arms_cross'); S.tr(dex, 'expr', l[5].e, total, name='deadpan')
    S.tr(dex, 'pose', l[3].s, l[5].e, name='hold_out'); S.tr(dex, 'expr', l[5].s, l[5].e, name='deadpan')
    S.tr(dex, 'expr', l[10].s, total, name='deadpan')
    # buyers lopen binnen bij de deurbel
    t0 = l[8].s - 1.1
    S.tr(b1, 'move', t0, l[8].s - 0.1, x0=3.2, z0=-0.5, x1=1.15, z1=-0.55, ryEnd=-0.5); S.tr(b2, 'move', t0, l[9].s - 0.1, x0=-3.2, z0=-0.5, x1=-1.2, z1=-0.55, ryEnd=0.5)
    S.tr(b1, 'pose', l[8].s, total, name='wave'); S.tr(b1, 'expr', l[8].s, total, name='happy'); S.tr(b2, 'pose', l[9].s, total, name='point'); S.tr(b2, 'expr', l[9].s, total, name='happy')
    # b1 en b2 blijven buiten beeld voor die tijd (ver weg), dan zichtbaar via positie
    # geluid
    S.fx(l[7].e + 0.75, 'doorbell'); S.fx(l[4].s + 0.1, 'sting', 0.5); S.fx(l[10].s - 0.4, 'sting', 0.5)
    for t in (l[8].s - 1.0, l[8].s - 0.7, l[8].s - 0.4): S.fx(t, 'step', 0.6)
    S.fx(total - 2.4, 'tada', 0.4)


VIDEOS = {
    'memory': dict(director=v1, beats=[
        dict(who='dex', text='[incredulous] Wait. Your whole inventory system is... your memory?'),
        dict(who='jay', text='[proud] It\'s free. And it\'s only failed me twice.'),
        dict(who='dex', text='[skeptical] Twice?'),
        dict(who='jay', text='The green jacket. I sold it on Vinted... and on Marktplaats.'),
        dict(who='dex', text='[shocked] To two different people?!'),
        dict(who='jay', text='[cheerful] They\'re both really excited.'),
        dict(who='dex', text='[deadpan] There are apps for this, you know.'),
        dict(who='jay', text='[confident] I have a memory.', gap=0.2),
        dict(pause=1.2),
        dict(who='buyer1', text='[cheerful] Hi! I\'m here for the green jacket!', gap=0.05),
        dict(who='buyer2', text='[cheerful] Hi! I\'m here for the green jacket!', gap=0.35),
        dict(who='jay', text='[nervous] Dex. How do you feel about jackets?', gap=0.35),
        dict(who='dex', text='[flat] No.', gap=0.1),
    ], tail=1.6),
}


# ---------------------------------------------------------------- video 2: ketting "dus je ..." (jasjes stapelen op tot een bus)
def v2(L, S, total):
    S.hook = dict(text='how a €5 jacket turns into a van', s=0.0, e=3.2)
    S.end = dict(text='Send this to the reseller with a van', s=total - 2.4)
    l = [x for x in L if x]
    jay = S.char('jay', JAY, 0.0, 0.5, 0.0); j2 = S.char('jay2', JAY, 1.0, 0.3, -0.4, set='street', voice='jay')
    S.prop('hj', 'jacket', [0, 0, 0], color=GREEN, scale=0.7); S.prop('vn', 'van', [-1.3, 0, 0.2], set='street', scale=1.0)
    S.tr('vn', 'show', 0, total + 2); S.tr('hj', 'show', 0, l[8].s - 0.2); S.tr('hj', 'hold', 0, l[8].s - 0.2, who='jay')
    S.tr(jay, 'pose', 0, l[8].s, name='hold_low'); S.tr(jay, 'hold', 0, l[8].s, item='jacket'); S.tr(jay, 'expr', 0, l[1].s, name='happy')
    # jasjes die bijkomen bij elke "dus je"
    import math
    cols = ['#c0392b', '#2c5f9e', '#d9a21b', '#7a4a2c', '#5b3a8c', '#222831', '#e07a9a', '#2e7d5b']
    spots = [(-1.5, 0.6), (-1.0, -0.6), (1.4, 0.7), (1.0, -0.5), (-0.6, 1.1), (0.6, 1.2), (-1.8, -0.3), (1.8, 0.0), (-0.2, -0.9), (0.2, 1.6), (-1.4, 1.2), (1.5, 1.4)]
    when = [l[2].s + 0.3, l[4].s + 0.6, l[5].s + 0.3, l[5].e - 0.5, l[6].s + 0.1, l[6].s + 0.5, l[6].s + 0.9, l[6].e - 1.0, l[6].e - 0.7, l[7].s + 0.1, l[7].s + 0.35, l[7].s + 0.6]
    for i, ((x, z), tt) in enumerate(zip(spots, when)):
        pid = f'pj{i}'; S.prop(pid, 'jacket', [x, 0.62, z], color=cols[i % 8], scale=0.9)
        S.tr(pid, 'show', tt, total + 2); S.tr(pid, 'scale', tt, tt + 0.25, a=0.01, b=0.9); S.fx(tt, 'pop', 0.5)
    S.shot(0, l[0].e + 0.1, 'room', CJ(0, 38), CJ(0.5, 34))
    S.shot(l[1].s - 0.05, l[1].e + 0.1, 'room', W(), W(0.6))
    S.shot(l[2].s - 0.05, l[2].e + 0.1, 'room', cam([0.4, 1.7, 3.4], [0, 1.5, 0.4], 36), cam([0.4, 1.7, 3.0], [0, 1.5, 0.4], 32))
    S.shot(l[3].s - 0.05, l[3].e + 0.1, 'room', CJ(0, 30), CJ(0.4, 28), shake=[[l[3].s, 0.4, 0.03]])
    S.shot(l[4].s - 0.05, l[4].e + 0.1, 'room', W(), W(0.5))
    S.shot(l[5].s - 0.05, l[5].e + 0.1, 'room', cam([0, 2.0, 6.0], [0, 1.0, 0.4], 44), cam([0, 2.2, 5.0], [0, 0.9, 0.4], 44))
    S.shot(l[6].s - 0.05, l[6].e + 0.1, 'room', cam([0, 2.4, 6.4], [0, 0.9, 0.4], 50), cam([0, 2.6, 6.8], [0, 0.8, 0.4], 56))
    S.shot(l[7].s - 0.05, l[7].e + 0.1, 'room', cam([0, 2.6, 6.8], [0, 0.8, 0.4], 56), cam([0, 3.0, 7.2], [0, 0.7, 0.4], 60), shake=[[l[7].s, 0.5, 0.03]])
    S.shot(l[8].s - 0.05, l[8].e + 0.3, 'street', cam([-0.1, 1.7, 8.2], [-0.1, 1.2, 0.3], 50), cam([-0.1, 1.7, 7.4], [-0.1, 1.2, 0.3], 48))
    S.shot(l[9].s - 0.05, total, 'street', cam([0.7, 1.7, 3.6], [1.0, 1.6, 0.3], 34), cam([0.7, 1.7, 3.2], [1.0, 1.6, 0.3], 31))
    # Jay reageert
    S.tr(jay, 'expr', l[1].s, l[2].s, name='sad'); S.tr(jay, 'expr', l[2].s, l[3].s, name='happy'); S.tr(jay, 'expr', l[3].s, l[4].e, name='shock')
    S.tr(jay, 'pose', l[3].s, l[3].e + 0.2, name='both_up'); S.tr(jay, 'hop', l[3].s + 0.1, l[3].s + 0.5, n=1, h=0.15)
    S.tr(jay, 'expr', l[4].e, l[6].s, name='sad'); S.tr(jay, 'expr', l[6].s, l[8].s, name='worry'); S.tr(jay, 'shake', l[7].s, l[8].s - 0.3, amp=0.02)
    # straat: Jay naast de bus
    S.tr('jay2', 'pose', l[8].s, total, name='hands_hips'); S.tr('jay2', 'expr', l[8].s, total, name='smug')
    S.tr('jay2', 'pose', l[9].s + 0.4, l[9].e, name='point'); S.tr('jay2', 'expr', l[9].s, l[9].e, name='happy'); S.tr('jay2', 'hop', l[10].s + 0.1, l[10].s + 0.6, n=2, h=0.12)
    S.tr('jay2', 'pose', l[10].s, total, name='both_up'); S.tr('jay2', 'expr', l[10].s, total, name='happy')
    # tekst en geluid
    S.text('★☆☆☆☆', l[4].s + 0.8, l[4].e + 0.2, bg='#17141c', fg='#ffd23f', size=90)
    S.text('-€12', l[5].s + 0.9, l[5].e, bg='#e2453c')
    S.text('x43', l[7].s + 0.4, l[7].e + 0.4, bg='#12a594')
    S.fx(l[3].s + 0.05, 'sting', 0.6); S.fx(l[4].s + 0.8, 'buzz', 0.5); S.fx(l[8].s - 0.05, 'whoosh', 0.7); S.fx(l[8].s + 0.1, 'tada', 0.5)


# ---------------------------------------------------------------- video 3: "houd het in" (opbouwende grap met terugverwijzing)
def v3(L, S, total):
    S.hook = dict(text='when a buyer offers €2 for your €30 hoodie', s=0.0, e=3.4)
    S.end = dict(text="Send this to someone who's held it in", s=total - 2.4)
    l = [x for x in L if x]
    jay = S.char('jay', JAY, 0.0, 0.5, 0.0); j2 = S.char('jay2', JAY, -0.55, 0.3, 0.5, set='street', voice='jay'); ml = S.char('mail', MAIL, 0.6, 0.3, -0.5, set='street')
    S.prop('ph', 'phone', [0, 0, 0], scale=1.6); S.prop('ph2', 'phone', [0, 0, 0], scale=1.6, set='street'); S.prop('btn', 'button', [0, 1.5, 0.5], scale=1.5)
    S.tr('ph', 'show', 0, l[4].s + 1.0); S.tr('ph', 'hold', 0, l[4].s + 1.0, who='jay'); S.tr(jay, 'pose', 0, l[4].s + 0.9, name='phone'); S.tr(jay, 'hold', 0, l[4].s + 0.9, item='phone')
    S.tr('ph2', 'show', l[6].s, total + 2); S.tr('ph2', 'hold', l[6].s, total + 2, who='jay2'); S.tr('jay2', 'hold', l[6].s, total, item='phone')
    SW, LJ, LM = 1.7, 2.0, 2.2   # opgeblazen schaal en hoogte
    S.shot(0, l[0].e + 0.1, 'room', CJ(0, 38), CJ(0.6, 32))
    S.shot(l[1].s - 0.05, l[2].e + 0.1, 'room', cam([0.0, 1.7, 3.2], [0, 1.6, 0.4], 34), cam([0.0, 1.7, 2.6], [0, 1.6, 0.4], 30))
    S.shot(l[3].s - 0.05, l[3].e + 0.2, 'room', W(), W(0.5))
    S.shot(l[4].s - 0.05, l[4].e + 0.3, 'room', cam([0, 2.0, 6.8], [0, 1.4, 0.4], 48), cam([0, 2.2, 7.6], [0, 1.6, 0.4], 54), shake=[[l[4].s, 2.5, 0.015]])
    S.shot(l[5].s - 0.05, l[5].e + 0.5, 'room', cam([0, 2.0, 7.4], [0, 1.9, 0.4], 56), cam([0.5, 2.2, 6.0], [0.3, 2.0, 0.4], 46), shake=[[l[5].s + 0.1, 0.5, 0.04]])
    S.shot(l[6].s - 0.05, l[7].e + 0.2, 'street', cam([0, 1.6, 6.6], [0, 1.3, 0.3], 48), cam([0, 1.7, 5.8], [0, 1.4, 0.3], 44))
    S.shot(l[8].s - 0.05, l[8].e + 0.1, 'street', cam([0, 1.8, 7.0], [0, 1.5, 0.3], 50), cam([0, 3.8, 10.0], [0, 3.6, 0.3], 54))
    S.shot(l[9].s - 0.05, l[10].s - 0.05, 'street', cam([0, 3.8, 10.0], [0, 3.6, 0.3], 54), cam([0, 3.9, 9.0], [0, 3.8, 0.3], 50))
    S.shot(l[10].s - 0.05, l[10].s + 0.75, 'street', cam([-0.2, 4.2, 6.2], [-0.5, 4.2, 0.3], 38), cam([-0.2, 4.2, 5.4], [-0.5, 4.2, 0.3], 34), shake=[[l[10].s, 0.7, 0.05]])
    S.shot(l[10].s + 0.75, total, 'street', cam([0, 2.6, 8.4], [0, 2.2, 0.3], 56), cam([0, 1.8, 7.2], [0, 1.5, 0.3], 50), shake=[[l[10].s + 0.75, 0.5, 0.05]])
    # Jay (kamer)
    S.tr(jay, 'expr', 0, l[1].s, name='deadpan'); S.tr(jay, 'expr', l[1].s, l[2].e, name='happy'); S.tr(jay, 'expr', l[2].s + 0.4, l[3].s, name='angry'); S.tr(jay, 'expr', l[3].s, l[5].e, name='angry')
    S.tr(jay, 'pose', l[4].s + 0.9, l[5].e + 0.4, name='fists'); S.tr(jay, 'scale', l[4].s + 0.2, l[4].e - 0.1, a=1.0, b=2.2, wobble=True)
    S.tr(jay, 'scale', l[4].e - 0.1, l[4].e + 0.2, a=2.2, b=2.0); S.tr(jay, 'shake', l[3].s, l[5].s, amp=0.015)
    S.tr('btn', 'show', l[4].e + 0.4, l[4].e + 1.2); S.tr('btn', 'move', l[4].e + 0.4, l[4].e + 0.9, a=[0.0, 1.7, 0.8], b=[-3.5, 1.2, -1.8], arc=0.6, spin=20)
    S.text('€2', 0.9, l[0].e, bg='#e2453c', size=110, y=420); S.text('€30', l[0].s + 1.0, l[0].e, bg='#3fbf6a', size=110, y=420)
    S.fx(0.8, 'buzz', 0.7); S.fx(l[4].s + 0.3, 'inflate', 0.9); S.fx(l[4].e + 0.4, 'bigpop', 0.5); S.fx(l[4].e + 0.9, 'thud', 0.6)
    # straat: Jay en postbode zwellen op, zweven, pop
    tp = l[10].s + 0.7
    S.tr('jay2', 'move', l[6].s - 0.1, l[6].s + 0.6, x0=-3.2, z0=0.3, x1=-0.55, z1=0.3, ryEnd=0.5)
    S.tr('jay2', 'expr', l[6].s, tp, name='angry'); S.tr('mail', 'expr', l[6].s, tp, name='angry'); S.tr('jay2', 'pose', l[6].s + 0.7, tp, name='fists'); S.tr('mail', 'pose', l[6].s, tp, name='fists')
    S.tr('jay2', 'scale', l[6].s + 1.4, l[8].s + 0.8, a=1.0, b=SW, wobble=True); S.tr('mail', 'scale', l[6].s + 1.4, l[8].s + 0.8, a=1.0, b=SW + 0.1, wobble=True)
    S.tr('jay2', 'lift', l[8].s + 0.5, l[8].e, a=0, b=LJ); S.tr('mail', 'lift', l[8].s + 0.5, l[8].e, a=0, b=LM)
    S.tr('jay2', 'expr', l[9].s, l[10].s + 0.65, name='worry')
    # pop: lucht eruit, tollen naar beneden, weer normaal
    S.tr('jay2', 'scale', tp, tp + 0.3, a=SW, b=0.25); S.tr('mail', 'scale', tp, tp + 0.3, a=SW + 0.1, b=0.25)
    S.tr('jay2', 'lift', tp, tp + 1.1, a=LJ, b=0); S.tr('mail', 'lift', tp, tp + 1.1, a=LM, b=0)
    S.tr('jay2', 'scale', tp + 0.8, tp + 1.2, a=0.25, b=1.0); S.tr('mail', 'scale', tp + 0.8, tp + 1.2, a=0.25, b=1.0)
    S.tr('jay2', 'spin', tp, tp + 0.7, turns=2); S.tr('jay2', 'expr', tp + 0.3, total, name='happy'); S.tr('mail', 'expr', tp + 0.3, total, name='happy')
    S.tr('mail', 'pose', tp + 0.3, total, name='both_up'); S.tr('jay2', 'pose', tp + 1.2, total, name='both_up')
    S.fx(l[6].s + 1.4, 'inflate', 0.9); S.fx(l[8].s + 0.4, 'boing', 0.5); S.fx(l[9].s + 0.2, 'buzz', 0.9); S.fx(tp, 'bigpop', 1.0); S.fx(tp + 0.1, 'deflate', 0.8); S.fx(tp + 1.5, 'tada', 0.35)
    S.text("Last price?", l[9].s + 0.5, l[10].s + 0.4, bg='#ffffff', fg='#17141c', size=88, y=420)


VIDEOS['chain'] = dict(director=v2, beats=[
    dict(who='narr', text="[matter-of-fact] You find a jacket for five euro."),
    dict(who='narr', text="So you list it on Vinted. But nobody sees it."),
    dict(who='narr', text="So you list it on Marktplaats too. Now it sells twice."),
    dict(who='jay', text="[panicked] Wait. Twice?!"),
    dict(who='narr', text="So you cancel one. And get a one-star review."),
    dict(who='narr', text="So you give the next buyer a discount to fix it. Now the discount is bigger than your profit."),
    dict(who='narr', text="So you buy more stock to make up for it."),
    dict(who='narr', text="[building] Forty-three jackets later... you need a van.", gap=0.3),
    dict(who='narr', text="That's not a mistake. That's how every reseller starts.", gap=0.25),
    dict(who='jay', text="[proud] Honestly? The van is nice.", gap=0.2),
    dict(who='narr', text="[dry] Welcome to reselling.", gap=0.1),
], tail=1.6)

VIDEOS['hold'] = dict(director=v3, beats=[
    dict(who='narr', text="[dry] Last price? You listed the hoodie at thirty. He offers two."),
    dict(who='narr', text="You're a professional. So you reply:"),
    dict(who='jay', text="[through gritted teeth] Hi! Let me check!"),
    dict(who='narr', text="Your thumbs stay polite. So you hold it in."),
    dict(who='narr', text="[building] You swell. Your face. Your neck. Your hoodie.", gap=0.5),
    dict(who='narr', text="And a button shoots across the room."),
    dict(who='narr', text="So you go outside to let it out. The mailman had the same idea."),
    dict(who='mail', text="[strained] Don't. Say. Anything.", gap=0.2),
    dict(who='narr', text="You both hold it in. And float over the street.", gap=0.5),
    dict(who='narr', text="[dry] Then your phone buzzes.", gap=0.35),
    dict(who='jay', text="[screaming] I SAID THIRTY!", gap=1.3),
    dict(who='mail', text="[relieved, exhaling] Oh, thank goodness.", gap=0.1),
], tail=1.4)

import videos2
VIDEOS.update(videos2.VIDEOS)
import videos3
VIDEOS.update(videos3.VIDEOS)
import videos4
VIDEOS.update(videos4.VIDEOS)
import videos5
VIDEOS.update(videos5.VIDEOS)
import videos6
VIDEOS.update(videos6.VIDEOS)
import videos7
VIDEOS.update(videos7.VIDEOS)
import videos8
VIDEOS.update(videos8.VIDEOS)

import videos_en
VIDEOS.update(videos_en.VIDEOS)

import videos9
VIDEOS.update(videos9.VIDEOS)

import videos10
VIDEOS.update(videos10.VIDEOS)

import videos11
VIDEOS.update(videos11.VIDEOS)
