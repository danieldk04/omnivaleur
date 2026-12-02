#!/usr/bin/env python3
"""python puppet.py <naam> [vanaf_s tot_s]: poppenspel-animatie uit uitgeknipte personages + decors.
Leest assets_c/<naam>/cut-*.png en bg-*.png, vo/<naam>.mp3 + .words.json + .lines.json, week49c-direct.json.
Elk personage praat (springt op het volume van de stem), ademt, reageert; de camera knipt ongeveer elke 1,2 s (wijd, close, reactie)
met zoom, pan en inslag; kaarten (chat, stempel, echt dashboard) springen veer-achtig in; bijschriften per 3 woorden met pop.
Schrijft out/<naam>.silent.mp4 (30 fps, 1080x1920) en out/<naam>.cues.json (voor audio2.py)."""
import json, math, os, random, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
name = sys.argv[1]
T_FROM = float(sys.argv[2]) if len(sys.argv) > 2 else 0
T_TO = float(sys.argv[3]) if len(sys.argv) > 3 else None
D = json.load(open('week49c-direct.json'))[name]
words = json.load(open(f'vo/{name}.words.json')); lines = json.load(open(f'vo/{name}.lines.json'))
FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
rnd = random.Random(name)
A = f'assets_c/{name}'

# ---------- assets
def load_char(cid):
    im = Image.open(f'{A}/cut-{cid}.png').convert('RGBA')
    bb = im.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox()
    keep = D['chars'][cid].get('keep', 1.0)
    im = im.crop((bb[0], bb[1], bb[2], bb[1] + int((bb[3] - bb[1]) * keep)))
    return im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
CH = {cid: load_char(cid) for cid in D['chars']}
for cid, c in D['chars'].items():
    if c.get('flip'): CH[cid] = CH[cid].transpose(Image.FLIP_LEFT_RIGHT)
def load_bg(b):
    im = Image.open(f'{A}/bg-{b}.png').convert('RGB')
    big = im.resize((int(W * 1.3), int(H * 1.3)), Image.LANCZOS)
    return big, big.filter(ImageFilter.GaussianBlur(9))
BG = {b: load_bg(b) for b in D['bgs']}

# ---------- audio-envelop en wie praat
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'vo/{name}.mp3', '-f', 'f32le', '-ac', '1', '-ar', '8000', '-'], capture_output=True, check=True).stdout
au = np.abs(np.frombuffer(raw, dtype=np.float32))
hop = 8000 // FPS
env = np.array([au[i:i + hop].mean() if i < len(au) else 0 for i in range(0, len(au) + hop, hop)])
env = env / (np.percentile(env, 95) + 1e-9); env = np.clip(env, 0, 1.2)
env = np.convolve(env, [.25, .5, .25], mode='same')
def env_at(t): return float(env[min(len(env) - 1, max(0, int(t * FPS)))])
def spk_at(t):
    for w in words:
        if w['s'] - .05 <= t <= w['e'] + .18: return D['spk'][w['spk']]
    return None
speaker_names = list(D['chars'])
main = [c for c in D['chars'] if not D['chars'][c].get('back')]
dur_speech = words[-1]['e']
END_T = dur_speech + .25; TOTAL = END_T + 1.7

# ---------- regie: shots
line_t = [words[i]['s'] for i in lines]
shots = []   # dict(t0,t1,kind,focus,bg,z0,z1,px,py)
prev_spk = None; gi = 0
for li, i0 in enumerate(lines):
    t0 = 0.0 if li == 0 else words[i0]['s'] - .04
    t1 = words[lines[li + 1]]['s'] - .04 if li + 1 < len(lines) else END_T
    sp = D['spk'][words[i0]['spk']]
    cand = [c for c in main if c != sp]
    lis = prev_spk if (prev_spk and prev_spk != sp) else (cand[0] if cand else sp)
    if li + 1 < len(lines) and False: pass
    n = max(1, round((t1 - t0) / 1.15))
    wst = [words[k]['s'] for k in range(i0, (lines[li + 1] if li + 1 < len(lines) else len(words)))]
    cuts = [t0]
    for k in range(1, n):
        target = t0 + (t1 - t0) * k / n
        snap = min(wst, key=lambda x: abs(x - target)) - .03 if wst else target
        if snap - cuts[-1] >= .6 and t1 - snap >= .5: cuts.append(snap)
    cuts.append(t1)
    seq_by_n = {1: ['close'], 2: ['wide', 'close'], 3: ['wide', 'close', 'react'], 4: ['close', 'react', 'wide', 'close2'], 5: ['wide', 'close', 'react', 'close2', 'two'], 6: ['wide', 'close', 'react', 'close2', 'two', 'close']}
    seq = seq_by_n[min(6, len(cuts) - 1)]
    if li % 2 == 1 and len(seq) > 1: seq = seq[1:] + seq[:1]   # varieer begin
    for k in range(len(cuts) - 1):
        kind = seq[k % len(seq)]
        shots.append(dict(t0=cuts[k], t1=cuts[k + 1], kind=kind, sp=sp, lis=lis, bg=D['bgs'][(li + (k // 3)) % len(D['bgs'])], dirn=rnd.choice([-1, 1]), li=li))
    prev_spk = sp
shots[0]['t0'] = 0.0
def shot_at(t):
    for s in shots:
        if s['t0'] <= t < s['t1']: return s
    return shots[-1]

# ---------- plaatsing in de wereld
BASE_Y = H + 40
def face_world(cid):
    c = D['chars'][cid]; return c['x'], BASE_Y - c.get('h', 1100) * (1 - c.get('fy', .3))

def camera(s, t):
    """-> (cx, cy, zoom) in wereldcoordinaten"""
    p = (t - s['t0']) / max(.2, s['t1'] - s['t0']); e = p * p * (3 - 2 * p)
    k = s['kind']; d = s['dirn']
    if k == 'wide':
        cx, cy, z = 540 + d * 40 * (e - .5), 960, 1.0 + .07 * e
    elif k in ('close', 'close2'):
        fx, fy = face_world(s['sp']); z0, z1 = (1.55, 1.75) if k == 'close' else (1.85, 1.62)
        z = z0 + (z1 - z0) * e; cx = fx + d * 18 * (e - .5); cy = fy + .06 * H / z
    elif k == 'react':
        fx, fy = face_world(s['lis']); z = 1.5 + .22 * e; cx = fx + d * 30 * (e - .5); cy = fy + .06 * H / z
    else:  # two
        a, b = face_world(s['sp']), face_world(s['lis']); z = 1.28 + .08 * e; cx = (a[0] + b[0]) / 2 + d * 20 * (e - .5); cy = (a[1] + b[1]) / 2 + .15 * H / z
    # inslag: korte punch-in bij elke cut
    q = t - s['t0']
    if q < .16: z *= 1 + .07 * (1 - q / .16) ** 2
    # handheld
    cx += 3.2 * math.sin(t * 7.3) + 1.6 * math.sin(t * 13.1); cy += 2.8 * math.sin(t * 6.1 + 1)
    return cx, cy, z

def draw_bg(cv, s, cam):
    cx, cy, z = cam
    big, blur = BG[s['bg']]
    bz = 1 + (z - 1) * .55
    img = blur if s['kind'] != 'wide' else big
    vw, vh = big.width / bz / 1.3, big.height / bz / 1.3
    # kijkvak in 'big'-coordinaten (big = 1.3 x canvas, midden = wereldmidden)
    ox = (cx - W / 2) * .35 * 1.3; oy = (cy - H / 2) * .35 * 1.3
    mx = big.width / 2 + ox; my = big.height / 2 + oy
    box = (mx - vw * 1.3 / 2, my - vh * 1.3 / 2, mx + vw * 1.3 / 2, my + vh * 1.3 / 2)
    box = (max(0, box[0]), max(0, box[1]), min(big.width, box[2]), min(big.height, box[3]))
    cv.paste(img.resize((W, H), Image.BILINEAR, box=box), (0, 0))

def char_state(cid, t, s):
    """schaal-vermenigvuldiger, rotatie (graden), dx, dy"""
    spk = spk_at(t) == cid; e = env_at(t)
    ph = hash(cid) % 7
    br = math.sin(t * 2 * math.pi * .85 + ph)
    sx, sy, rot, dx, dy = 1 - .004 * br, 1 + .010 * br, 1.1 * math.sin(t * 1.7 + ph), 0, 0
    if spk:
        dy -= e * 26; sy += .05 * e; sx -= .02 * e; rot += 2.6 * math.sin(t * 2 * math.pi * 2.6) * min(1, e * 1.5)
    else:
        dy += 4 * math.sin(t * 3.3 + ph)
    # lijn-start: kleine inslag van de spreker
    for li, ts in enumerate(line_t):
        q = t - ts
        if 0 <= q < .3 and spk:
            kick = math.sin(q / .3 * math.pi); sy += .06 * kick; sx += .03 * kick
        # reactie van de luisteraar op uitroep/vraag in de vorige regel
    # woorden met ! of ? : spreker springt, luisteraar schrikt een beetje
    for w in words:
        if re.search(r'[!?]$', w['w']):
            q = t - w['e']
            if 0 <= q < .35:
                k = math.sin(q / .35 * math.pi)
                if D['spk'][w['spk']] == cid: dy -= 36 * k; rot += 3 * k
                elif not D['chars'][cid].get('back'): sx += .05 * k; sy += .05 * k; rot -= 2.5 * k; dx += 8 * math.sin(q * 55) * k
    if t < .6:
        q = t / .6; dy += (1 - spring(q * 1.3)) * 500
    return sx, sy, rot, dx, dy

def draw_chars(cv, s, cam, t):
    cx, cy, z = cam
    order = sorted(D['chars'], key=lambda c: (not D['chars'][c].get('back'), 0))
    cur = spk_at(t) or s['sp']
    order = [c for c in D['chars'] if D['chars'][c].get('back') and c != cur] + [c for c in D['chars'] if not D['chars'][c].get('back') and c != cur] + [cur]
    # sprekers vooraan als ze dicht bij de camera zijn
    for cid in order:
        c = D['chars'][cid]; im = CH[cid]
        sx, sy, rot, dx, dy = char_state(cid, t, s)
        sc = c.get('h', 1100) / im.height * z
        w = int(im.width * sc * sx); h = int(im.height * sc * sy)
        if w < 8 or h < 8: continue
        r = im.resize((w, h), Image.BILINEAR)
        if abs(rot) > .05: r = r.rotate(rot, resample=Image.BILINEAR, expand=True)
        sxp = W / 2 + (c['x'] - cx) * z + dx * z
        syp = H / 2 + (BASE_Y - cy) * z + dy * z - h / 2
        cv.paste(r, (int(sxp - r.width / 2), int(syp - r.height / 2 + (r.height - h) / 2)), r)

# ---------- kaarten
def font(sz): return ImageFont.truetype(FONT, sz)
def rounded(w, h, rad, fill, outline=None, ow=0):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), rad, fill=fill, outline=outline, width=ow); return im
def card_img(cd):
    k = cd['kind']
    if k == 'chat':
        f1, f2 = font(44), font(66); text = cd['text']; head = cd.get('head', '')
        # tekstafbreking
        d0 = ImageDraw.Draw(Image.new('RGB', (4, 4))); words_ = text.split(); rows = []; cur = ''
        for wd in words_:
            tst = (cur + ' ' + wd).strip()
            if d0.textlength(tst, font=f2) > 760 and cur: rows.append(cur); cur = wd
            else: cur = tst
        rows.append(cur)
        h = 150 + len(rows) * 84 + 40; im = rounded(900, h, 50, (255, 255, 255, 255)); dr = ImageDraw.Draw(im)
        dr.rounded_rectangle((0, 0, 899, 110), 50, fill=(36, 99, 235, 255)); dr.rectangle((0, 60, 899, 110), fill=(36, 99, 235, 255))
        dr.text((40, 28), head, font=f1, fill='white')
        for i, rw in enumerate(rows): dr.text((50, 140 + i * 84), rw, font=f2, fill=(20, 24, 40, 255))
        return im
    if k == 'stamp':
        col = {'green': (22, 160, 90), 'red': (222, 40, 50)}.get(cd.get('color', 'red'), (222, 40, 50))
        f = font(104); d0 = ImageDraw.Draw(Image.new('RGB', (4, 4))); tw = d0.textlength(cd['text'], font=f)
        if tw > 880: f = font(int(104 * 880 / tw)); tw = d0.textlength(cd['text'], font=f)
        w, h = int(tw + 100), 190
        im = rounded(w, h, 28, (255, 255, 255, 235), col + (255,), 12); dr = ImageDraw.Draw(im)
        dr.text(((w - tw) / 2, 28), cd['text'], font=f, fill=col + (255,)); return im
    if k == 'dash':
        d = Image.open('assets/dashboard-overview.webp').convert('RGB'); d.thumbnail((720, 470))
        im = rounded(d.width + 40, d.height + 40, 40, (255, 255, 255, 255)); im.paste(d, (20, 20)); return im
def spring(q):
    if q < 0: return 0
    return 1 - math.exp(-q * 9) * math.cos(q * 17) if q < 2 else 1
cards = []; cue_pops = []
for cd in D['cards']:
    seen = 0
    for i, w in enumerate(words):
        if w['w'] == cd['at'] or w['w'].lower().startswith(cd['at'].lower().rstrip('!?,.')) and cd['at'][0].lower() == w['w'][0].lower() and len(cd['at']) <= len(w['w']) + 1:
            t0 = w['s']; break
    else:
        print('kaart niet gevonden:', cd['at']); continue
    cards.append(dict(cd, t0=t0, im=card_img(cd))); cue_pops.append(t0)
def draw_cards(cv, t):
    for c in cards:
        q = t - c['t0']; q2 = c['t0'] + c['dur'] - t
        if q < 0 or q2 < -.2: continue
        sc = spring(q) * (1 if q2 > 0 else max(0, 1 + q2 / .2)); im = c['im']
        if sc <= .02: continue
        k = c['kind']; ang = {'chat': -3, 'stamp': -7, 'dash': 2}[k] * (1 + .5 * math.exp(-q * 6) * math.cos(q * 20))
        y = {'chat': 400, 'stamp': 470, 'dash': 330}[k] + 10 * math.sin(t * 3)
        r = im.resize((max(4, int(im.width * sc)), max(4, int(im.height * sc))), Image.BILINEAR).rotate(ang, resample=Image.BILINEAR, expand=True)
        sh = Image.new('RGBA', r.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 90), mask=r.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(14))
        cv.paste(sh, (int(W / 2 - r.width / 2) + 8, int(y - r.height / 2) + 16), sh); cv.paste(r, (int(W / 2 - r.width / 2), int(y - r.height / 2)), r)

# ---------- bijschriften
groups, cur = [], []
for w in words:
    cur.append(w); tx = ' '.join(x['w'] for x in cur)
    if re.search(r'[.,?!:]$', w['w']) or len(cur) >= 3 or len(tx) > 16: groups.append(cur); cur = []
if cur: groups.append(cur)
CAPS = []
for gi_, g in enumerate(groups):
    txt = re.sub(r'[.,?!:;]+$', '', ' '.join(x['w'] for x in g)).upper()
    f = font(104); d0 = ImageDraw.Draw(Image.new('RGB', (4, 4))); wd = d0.textlength(txt, font=f)
    if wd > 960: f = font(int(104 * 960 / wd)); wd = d0.textlength(txt, font=f)
    im = Image.new('RGBA', (int(wd) + 60, 190), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    key = bool(re.search(r'omnivaleur|gratis|live', txt, re.I))
    dr.text((30, 30), txt, font=f, fill=(255, 214, 10, 255) if key else 'white', stroke_width=14, stroke_fill=(0, 0, 0, 255))
    t1 = (groups[gi_ + 1][0]['s'] if gi_ + 1 < len(groups) else g[-1]['e'] + .4)
    CAPS.append((g[0]['s'], min(t1, g[-1]['e'] + .5), im))
def draw_caps(cv, t):
    for t0, t1, im in CAPS:
        if t0 <= t < t1:
            q = (t - t0) / .12; sc = min(1, .78 + .22 * (1 - (1 - min(1, q)) ** 3)) + (.05 * math.sin(min(1, q) * math.pi) if q < 1 else 0)
            r = im.resize((int(im.width * sc), int(im.height * sc)), Image.BILINEAR)
            cv.paste(r, (int(W / 2 - r.width / 2), int(1380 - r.height / 2)), r)

# ---------- eindkaart
def end_card(t):
    q = t - END_T
    cv = Image.new('RGB', (W, H), (10, 25, 54)); dr = ImageDraw.Draw(cv)
    d = Image.open('assets/dashboard-overview.webp').convert('RGB'); d.thumbnail((960, 700))
    s1 = spring(q * 1.2); r = d.resize((max(4, int(d.width * s1)), max(4, int(d.height * s1))), Image.BILINEAR)
    cv.paste(r, ((W - r.width) // 2, 560 + (d.height - r.height) // 2))
    mk = Image.open('assets/mark.png').convert('RGBA'); mk.thumbnail((200, 200)); s0 = spring(q * 1.5)
    m2 = mk.resize((max(4, int(mk.width * s0)), max(4, int(mk.height * s0))), Image.BILINEAR); cv.paste(m2, ((W - m2.width) // 2, 240 + (mk.height - m2.height) // 2), m2)
    def ct(tx, y, sz, fill, delay):
        if q < delay: return
        f = font(sz); a = min(1, (q - delay) / .2); yy = y + int((1 - a) * 40); c2 = tuple(int(10 + (v - 10) * a) for v in fill)
        dr.text(((W - dr.textlength(tx, font=f)) / 2, yy), tx, font=f, fill=c2)
    ct('Eén keer plaatsen, overal live', 1400, 64, (255, 255, 255), .25); ct('7 dagen gratis', 1500, 84, (133, 237, 188), .45); ct('omnivaleur.com/nl', 1630, 64, (255, 210, 63), .65)
    return cv

# ---------- vignet en korrel
yy, xx = np.mgrid[0:H, 0:W]; rr = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
VIG = (1 - .22 * np.clip(rr - .55, 0, 1) ** 1.5).astype(np.float32)[..., None]
grain_rng = np.random.default_rng(5)

def frame(t):
    if t >= END_T:
        cv = end_card(t)
    else:
        s = shot_at(t); cam = camera(s, t)
        cv = Image.new('RGB', (W, H)); draw_bg(cv, s, cam); draw_chars(cv, s, cam, t); draw_cards(cv, t); draw_caps(cv, t)
    a = np.asarray(cv, dtype=np.float32) * VIG + grain_rng.normal(0, 2.2, (H, W, 1)).astype(np.float32)
    return np.clip(a, 0, 255).astype(np.uint8)

# ---------- schrijven
out = f'out/{name}.silent.mp4' if T_TO is None else f'out/{name}.test.mp4'
os.makedirs('out', exist_ok=True)
t_end = TOTAL if T_TO is None else T_TO
p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
n0, n1 = int(T_FROM * FPS), int(t_end * FPS)
for i in range(n0, n1):
    p.stdin.write(frame(i / FPS).tobytes())
    if i % 90 == 0: print(f'{name} {i}/{n1}', flush=True)
p.stdin.close(); p.wait()
cues = [[s['t0'], 'whoosh'] for s in shots[1:] if s['kind'] in ('wide', 'two')] + [[t, 'pop'] for t in cue_pops] + [[END_T, 'ding']]
json.dump({'cues': cues, 'duration': TOTAL - .3}, open(f'out/{name}.cues.json', 'w'))
print(name, 'klaar', out, round(TOTAL, 1), 's', len(shots), 'shots')
