"""render_explainer.py <naam>: tekent een explainer-video (klei-personage in standen, kaartjes, bijschriften per woord) met PIL en zet hem met ffmpeg in elkaar.
Gebruik: ~/cut-venv/bin/python render_explainer.py hoodie|tips [--stills]"""
import json, math, re, subprocess, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 720, 1280, 30
NAME = sys.argv[1]; STILLS = '--stills' in sys.argv
T = json.load(open(f'timing/{NAME}.json')); WORDS = T['words']; ENV = T['env']; DUR = T['dur'] + 1.4
for w in WORDS: w['w'] = re.sub(r'omniv[a-z]*', 'Omnivaleur', w['w'], flags=re.I)
_m = []
for w in WORDS:
    if _m and w['w'].startswith('.'): _m[-1]['w'] += w['w']; _m[-1]['e'] = w['e']
    else: _m.append(w)
WORDS[:] = _m
FB = '/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf'; FK = '/System/Library/Fonts/Supplemental/Arial Black.ttf'
def font(p, s): return ImageFont.truetype(p, int(s))
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
NW = [norm(w['w']) for w in WORDS]
def find(phrase, after=0.0):
    toks = [norm(t) for t in phrase.split()]
    for i in range(len(NW) - len(toks) + 1):
        if WORDS[i]['s'] >= after - 0.001 and NW[i:i + len(toks)] == toks:
            return WORDS[i]['s'], WORDS[i + len(toks) - 1]['e']
    raise SystemExit('niet gevonden: ' + phrase)
# ---- achtergrond: papier met scheurranden
rng = np.random.default_rng(3)
def paper():
    base = np.zeros((H, W, 3), np.float32); base[:] = (214, 205, 192)
    g = np.linspace(0, 1, H)[:, None, None]; base += (1 - g) * 10 - 6
    n = rng.normal(0, 3.2, (H, W, 1)); base += n
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
    d = ImageDraw.Draw(im, 'RGBA')
    for (cx, cy, r, c) in [(60, 90, 220, (190, 180, 166, 120)), (680, 1000, 260, (200, 190, 175, 110)), (640, 160, 160, (228, 220, 208, 120))]:
        pts = [(cx + (r + rng.integers(-40, 40)) * math.cos(a), cy + (r + rng.integers(-40, 40)) * math.sin(a) * 0.7) for a in np.linspace(0, 2 * math.pi, 18)]
        d.polygon(pts, fill=c)
    return im.convert('RGBA')
BG = paper()
# ---- standen
POSE = {n: Image.open(f'poses/{n}.png').convert('RGBA') for n in ['arms-wide', 'serious', 'knowing', 'shrug', 'point', 'thumbs-up']}
MOUTH = {'serious': (138, 162), 'knowing': (181, 164), 'shrug': (306, 154), 'point': (146, 153)}  # in spritecoördinaten
K = 1.2
SPR = {n: im.resize((int(im.width * K), int(im.height * K)), Image.LANCZOS) for n, im in POSE.items()}
def ease(t): return 0 if t <= 0 else 1 - math.exp(-t * 9) * math.cos(t * 15)
# ---- kaartjes
def shadow(im, off=10, blur=0):
    out = Image.new('RGBA', (im.width + 30, im.height + 30), (0, 0, 0, 0))
    s = Image.new('RGBA', im.size, (60, 40, 20, 255)); s.putalpha(im.getchannel('A').point(lambda v: v * 70 // 255)); out.alpha_composite(s, (15, 15 + off)); out.alpha_composite(im, (15, 15)); return out
def card(w, h, fill=(255, 255, 255, 255), r=34):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=fill); return im
def text_card(lines, size=64, color=(40, 44, 52), fill=(255, 255, 255, 255), pad=36, fnt=FK):
    f = font(fnt, size); d0 = ImageDraw.Draw(Image.new('RGB', (4, 4)))
    ws = [d0.textlength(l, font=f) for l in lines]; w = int(max(ws) + pad * 2); h = int(len(lines) * size * 1.2 + pad * 1.4)
    im = card(w, h, fill); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines): d.text(((w - ws[i]) / 2, pad * 0.6 + i * size * 1.2), l, font=f, fill=color)
    return shadow(im)
def stamp(txt, color, size=110, bgc=(255, 255, 255, 235)):
    f = font(FK, size); d0 = ImageDraw.Draw(Image.new('RGB', (4, 4))); tw = d0.textlength(txt, font=f); w = int(tw + 70); h = int(size * 1.45)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 22, fill=bgc, outline=color, width=10); d.text((35, size * 0.17), txt, font=f, fill=color); return shadow(im)
def vinted():
    im = Image.new('RGBA', (230, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, 229, 229), 52, fill=(0, 128, 140)); d.text((70, 20), 'V', font=font(FK, 190), fill=(235, 245, 245)); return shadow(im)
def ebay():
    f = font(FB, 110); cols = [(229, 50, 56), (0, 100, 210), (245, 175, 2), (134, 184, 23)]; im = card(330, 170, r=40); d = ImageDraw.Draw(im); x = 28
    for ch, c in zip('eBay', cols): d.text((x, 20), ch, font=f, fill=c); x += d.textlength(ch, font=f) + 2
    return shadow(im)
def sticky(txt='forgot it'):
    im = Image.new('RGBA', (300, 300), (255, 216, 77, 255)); d = ImageDraw.Draw(im); f = font(FB, 62); w = d.textlength(txt, font=f); d.text(((300 - w) / 2, 112), txt, font=f, fill=(58, 47, 27)); return shadow(im, 12)
def face(color, glyph, label):
    im = card(310, 380); d = ImageDraw.Draw(im); d.ellipse((55, 28, 255, 228), fill=color); f = font(FK, 120); w = d.textlength(glyph, font=f); d.text((155 - w / 2, 60), glyph, font=f, fill=(255, 255, 255))
    f2 = font(FB, 52); w2 = d.textlength(label, font=f2); d.text((155 - w2 / 2, 270), label, font=f2, fill=color); return shadow(im)
def dash(w=600):
    d = Image.open('../assets/dashboard-overview.webp').convert('RGB'); d.thumbnail((w, 420)); c = card(d.width + 36, d.height + 36); c.paste(d, (18, 18)); return shadow(c)
def numcard(n, title, sub=None):
    im = card(640, 330 if sub else 280); d = ImageDraw.Draw(im); d.ellipse((30, 30, 190, 190), fill=(214, 65, 42)); f = font(FK, 120); w = d.textlength(str(n), font=f); d.text((110 - w / 2, 38), str(n), font=f, fill='white')
    d.text((215, 50), title[0], font=font(FK, 50), fill=(40, 44, 52)); 
    if len(title) > 1: d.text((215, 120), title[1], font=font(FK, 50), fill=(40, 44, 52))
    if sub: d.text((40, 225), sub, font=font(FB, 44), fill=(90, 96, 110))
    return shadow(im)
def sun():
    im = Image.new('RGBA', (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for a in range(0, 360, 30):
        x, y = 150 + 120 * math.cos(math.radians(a)), 150 + 120 * math.sin(math.radians(a)); d.line((150 + 80 * math.cos(math.radians(a)), 150 + 80 * math.sin(math.radians(a)), x, y), fill=(250, 190, 30), width=14)
    d.ellipse((85, 85, 215, 215), fill=(255, 205, 50)); return shadow(im)
def bubbles():
    im = Image.new('RGBA', (460, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 10, 300, 120), 36, fill=(255, 255, 255)); d.text((28, 34), 'Is it still', font=font(FB, 40), fill=(60, 60, 70)); d.text((28, 76), 'available?', font=font(FB, 40), fill=(60, 60, 70))
    d.rounded_rectangle((150, 160, 450, 280), 36, fill=(0, 128, 140)); d.text((178, 190), 'Yes! Sending', font=font(FB, 40), fill='white'); d.text((178, 230), 'today.', font=font(FB, 40), fill='white'); return shadow(im)
def logo_wordmark():
    d = Image.open('../assets/dashboard-overview.webp'); mk = Image.open('../assets/mark.png').convert('RGBA'); mk.thumbnail((120, 120))
    im = card(640, 170); im.alpha_composite(mk, (30, 25)); ImageDraw.Draw(im).text((165, 55), 'Omnivaleur', font=font(FK, 56), fill=(22, 32, 62)); return shadow(im)
def bigx():
    im = Image.new('RGBA', (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.line((40, 40, 260, 260), fill=(214, 65, 42), width=34); d.line((260, 40, 40, 260), fill=(214, 65, 42), width=34); return im
CARDS = {}
def C(name, fn):
    if name not in CARDS: CARDS[name] = fn()
    return CARDS[name]
# ---- planning van beats: (start, einde, kaart, positie (cx, cy), hoek, aankomst)
def B(a, b, name, fn, pos=(360, 270), ang=0, enter='pop'): return {'a': a, 'b': b, 'name': name, 'img': C(name, fn), 'pos': pos, 'ang': ang, 'enter': enter}
beats = []
if NAME == 'hoodie':
    t0, _ = find('your hoodie'); _, tw = find('twice'); td, _ = find('delete'); _, tf = find('fast')
    s_v, _ = find('vinted'); s_e, _ = find('ebay'); s_tw, _ = find('twice'); s_fg, _ = find('you forget'); s_oc, _ = find('of course'); _, e_oc = find('of course you forget')
    s_by, _ = find('so one buyer'); s_ot, _ = find('the other one'); s_om, _ = find('omnivaleur fixes'); _, e_fx = find('fixes that')
    s_li, _ = find('list it once'); _, e_li = find('list it once'); s_mo, _ = find('the moment'); s_dis, _ = find('disappears'); _, e_el = find('everywhere else')
    s_try, _ = find('try it'); s_com, _ = find('omnivaleurcom')
    beats += [B(s_v, td, 'vinted', vinted, (200, 300), -7), B(s_e, td, 'ebay', ebay, (500, 290), 6), B(s_tw, td, 'x2', lambda: stamp('x2', (214, 65, 42), 120), (360, 120), -6),
              B(td, s_fg, 'vinted', vinted, (200, 300), -7), B(td + 0.15, s_fg, 'ebay', ebay, (500, 290), 6), B(td + 0.9, s_fg, 'x', bigx, (500, 290), 8), B(tf - 0.4, s_fg, 'fast', lambda: stamp('FAST!', (214, 65, 42), 120), (360, 120), -4),
              B(s_fg, s_by, 'sticky', sticky, (360, 270), -6, 'drop'), B(s_by, s_ot, 'happy', lambda: face((47, 158, 91), ':)', 'Buyer 1'), (360 - 180, 280), -4), B(s_ot, s_om, 'happy', lambda: face((47, 158, 91), ':)', 'Buyer 1'), (360 - 180, 280), -4),
              B(s_ot, s_om, 'angry', lambda: face((214, 65, 42), '>:(', 'Buyer 2'), (360 + 180, 280), 4),
              B(s_om, s_li, 'logo', logo_wordmark, (360, 260), -4), B(s_li, s_mo, 'dash', dash, (360, 270), -2), B(s_mo, s_try, 'dash', dash, (360, 270), -2), B(s_dis - 0.2, s_try, 'sold', lambda: stamp('SOLD', (47, 158, 91), 130), (360, 110), -6),
              B(s_try, s_com - 0.6, 'dash', dash, (360, 240), 2), B(s_com - 0.6, 99, 'url', lambda: text_card(['omnivaleur.com'], 58), (360, 270), 0)]
    poses = ['arms-wide', 'serious', 'shrug', 'knowing', 'point', 'serious', 'thumbs-up']
else:
    s_fo, _ = find('four tips'); s1, _ = find('one'); s2, _ = find('two'); s3, _ = find('three', s2); s4, _ = find('four', s3)
    s_on, _ = find('list it once'); s_try, _ = find('try it'); s_com, _ = find('omnivaleurcom')
    beats += [B(0.2, s1, 'tips4', lambda: text_card(['4 tips to', 'sell faster'], 74), (360, 270), -2),
              B(s1, s2, 'n1', lambda: numcard(1, ['Shoot in', 'daylight']), (360, 200), -2), B(s1 + 0.6, s2, 'sun', sun, (360, 430), 0),
              B(s2, s3, 'n2', lambda: numcard(2, ['Brand, item', 'and size'], 'in the title'), (360, 250), 2),
              B(s3, s4, 'n3', lambda: numcard(3, ['Price with', 'room'], 'for offers'), (360, 250), -2),
              B(s4, s_on, 'n4', lambda: numcard(4, ['Reply the', 'same day']), (360, 200), 2), B(s4 + 0.6, s_on, 'bub', bubbles, (360, 478), 0),
              B(s_on, s_try, 'dash', dash, (360, 260), -2), B(s_try, s_com - 0.6, 'dash', dash, (360, 240), 2), B(s_com - 0.6, 99, 'url', lambda: text_card(['omnivaleur.com'], 58), (360, 270), 0)]
    poses = ['arms-wide', 'knowing', 'serious', 'shrug', 'point', 'serious', 'knowing', 'point', 'serious', 'shrug', 'knowing', 'point', 'thumbs-up']
# standen per zin
sent_starts = [0.0] + [WORDS[i + 1]['s'] for i in range(len(WORDS) - 1) if re.search(r'[.?!,]$', WORDS[i]['w'])]
POOL = ['serious', 'knowing', 'shrug', 'point']
LAST = find('try it')[0]
PLAN = ['arms-wide', 'arms-wide', 'serious', 'arms-wide', 'serious', 'serious', 'shrug', 'shrug', 'serious', 'shrug', 'knowing', 'point', 'knowing', 'point', 'thumbs-up'] if NAME == 'hoodie' else \
       ['arms-wide', 'knowing', 'point', 'point', 'knowing', 'point', 'point', 'knowing', 'knowing', 'knowing', 'point', 'shrug', 'point', 'point', 'serious', 'knowing', 'point', 'thumbs-up']
def pose_at(t):
    idx = max(i for i, s in enumerate(sent_starts) if s <= t + 0.001)
    if t >= LAST - 0.001: return 'thumbs-up'
    return PLAN[min(idx, len(PLAN) - 1)]
# bijschriften
groups, cur = [], []
for w in WORDS:
    cur.append(w); tx = ' '.join(x['w'] for x in cur)
    if re.search(r'[.,?!:]$', w['w']) or len(cur) >= 3 or len(tx) > 17: groups.append(cur); cur = []
if cur: groups.append(cur)
KEY = re.compile(r'omnivaleur|free|once|daylight|brand|offer|sells|sell|twice', re.I)
KEYT = [w['s'] for w in WORDS if KEY.search(w['w'])]
def draw_caption(layer, t):
    for k, g in enumerate(groups):
        t0 = g[0]['s']; t1 = groups[k + 1][0]['s'] if k + 1 < len(groups) else g[-1]['e'] + 0.5
        if t0 <= t < t1:
            d = ImageDraw.Draw(layer); f = font(FB, 74); parts = [(x['w'].rstrip('.,?!:;'), x) for x in g]
            tw = [d.textlength(p + ' ', font=f) for p, _ in parts]; total = sum(tw); x0 = (W - total) / 2; y = 585
            if total > 680: f = font(FB, int(74 * 680 / total)); tw = [d.textlength(p + ' ', font=f) for p, _ in parts]; total = sum(tw); x0 = (W - total) / 2
            for (p, x), wd in zip(parts, tw):
                col = (255, 214, 10, 255) if KEY.search(p) else (255, 255, 255, 255)
                d.text((x0, y), p, font=f, fill=col, stroke_width=9, stroke_fill=(35, 25, 15, 255)); x0 += wd
            return
def place(layer, im, cx, cy, scale=1.0, ang=0.0, alpha=1.0):
    if scale <= 0.02: return
    s = im if scale == 1.0 else im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if ang: s = s.rotate(ang, expand=True, resample=Image.BICUBIC)
    if alpha < 1: s = s.copy(); s.putalpha(s.getchannel('A').point(lambda v: int(v * alpha)))
    layer.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))
POSEIM = SPR
def frame_at(t, fi):
    im = BG.copy(); _o = int(t * 14) % W; im = Image.fromarray(np.roll(np.asarray(im), -_o, axis=1)) if False else im
    for b in beats:
        if b['a'] <= t < b['b']:
            lt = t - b['a']; e = ease(lt)
            if b['enter'] == 'drop': y = b['pos'][1] - (1 - min(1, lt * 3)) * 500; place(im, b['img'], b['pos'][0], y, 1, b['ang'] - lt * 0)
            else: place(im, b['img'], b['pos'][0], b['pos'][1], min(1.15, max(0.0, e)), b['ang'] + (1 - min(1, e)) * 10, 1.0)
    p = pose_at(t); ps = [s for s in sent_starts if s <= t + 0.001][-1]
    env = ENV[min(len(ENV) - 1, int(t * 30))] if t < T['dur'] else 0
    o = min(1.0, max(0.0, (env - 0.05) * 2.5))
    sway = math.sin(t * 1.7) * 7; bob = math.sin(t * 3.1) * 4 - o * 6 - 26 * math.exp(-(t - ps) * 8) * abs(math.sin((t - ps) * 9))
    pop = 1 + 0.04 * (1 - min(1, (t - ps) * 6)) if t - ps < 0.17 else 1
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    def put(name, alpha):
        spr = POSEIM[name]; sx = pop * (1 - 0.018 * o); sy = pop * (1 + 0.035 * o)
        sp = spr.resize((int(spr.width * sx), int(spr.height * sy)), Image.BILINEAR)
        if alpha < 1: sp = sp.copy(); sp.putalpha(sp.getchannel('A').point(lambda v: int(v * alpha)))
        layer.alpha_composite(sp, (int(W / 2 - sp.width / 2 + sway), int(H - sp.height + 28 + bob)))
    pp = pose_at(max(0, t - 0.14))
    if pp != p:
        f = min(1.0, (t - (ps)) / 0.14) if t >= ps else 1.0
        put(pp, 1.0); put(p, max(0.0, min(1.0, f)))
    else: put(p, 1.0)
    im.alpha_composite(layer)
    # cameraleven: langzame push-in per zin, punch op sleutelwoorden, lichte slingering
    sl = max(0.8, next((x for x in sent_starts if x > ps + 0.01), T['dur']) - ps)
    z = 1.045 + 0.05 * min(1.0, (t - ps) / sl)
    for kw in KEYT:
        d_ = t - kw
        if 0 <= d_ < 0.5: z += 0.06 * math.exp(-d_ * 9)
    ang = 0.9 * math.sin(t * 0.8) + (1.2 * math.exp(-(t - ps) * 7) * (1 if int(ps * 10) % 2 else -1) if t >= ps else 0)
    im = im.convert('RGB').rotate(ang, resample=Image.BICUBIC, center=(W / 2, H * 0.62))
    cxz, cyz = W / 2 + math.sin(t * 0.6) * 6, H * 0.55
    im = im.transform((W, H), Image.AFFINE, (1 / z, 0, cxz - cxz / z, 0, 1 / z, cyz - cyz / z), resample=Image.BICUBIC).convert('RGBA')
    cl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); draw_caption(cl, t); im.alpha_composite(cl)
    return im.convert('RGB')
n = int(DUR * FPS)
json.dump({'cards': [{'t': b['a'], 'n': b['name'] if 'name' in b else ''} for b in beats], 'sent': sent_starts, 'key': KEYT, 'dur': DUR, 'words': [[w['w'], w['s']] for w in WORDS]}, open(f'timing/{NAME}-events.json', 'w'))
if STILLS:
    for tt in [float(a) for a in sys.argv[2:] if a != '--stills']:
        frame_at(tt, int(tt * FPS)).save(f'still-{NAME}-{tt}.png')
    sys.exit()
out = f'out/{NAME}-silent.mp4'; import os; os.makedirs('out', exist_ok=True)
pr = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
for i in range(n): pr.stdin.write(frame_at(i / FPS, i).tobytes())
pr.stdin.close(); pr.wait()
subprocess.run(['python3', 'audio_fx.py', NAME], check=True)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', out, '-i', f'audio/{NAME}-mix.wav', '-filter_complex', '[1:a]loudnorm=I=-14:TP=-1.5:LRA=7,apad[a]', '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', f'out/{NAME}.mp4'], check=True)
print('klaar', f'out/{NAME}.mp4')
