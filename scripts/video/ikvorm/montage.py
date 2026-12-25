"""montage.py <map>: video in de ik-vorm met Daniels eigen beelden en stem (24-12-2026, vorm van "Tijd om tijd te besparen").
De map (blijft buiten git) bevat script.json (lines, haak, shots), stem/NN.wav (gekozen opname per zin) en beeld/. Schrijft uit.mp4."""
import json, os, subprocess as sp, sys, wave, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.expanduser(sys.argv[1])); S = json.load(open('script.json')); SR = 48000; W, H = 1080, 1920; F = '/System/Library/Fonts/HelveticaNeue.ttc'; os.makedirs('tmp', exist_ok=True)
def run(*a): sp.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', *a], check=True)
def lees(p, tempo): return np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-i', p, '-af', f'atempo={tempo}', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
# stem: stilte aan begin en eind eraf, gelijk volume, vaste adempauze
T = S.get('tempo', 1.0); P = S.get('pauzes', {}); t = .15; at = []; uit = [np.zeros(int(.15 * SR), np.float32)]
woorden = None
if S.get('basis'):   # een pratende persoon (persoon.py): beeld en geluid blijven gelijk lopen, andere shots liggen er alleen als beeld overheen
    J = json.load(open('beeld/basis.json')); x = lees('beeld/basis.mp4', 1).copy(); x *= .11 / np.sqrt((x[np.abs(x) > .01] ** 2).mean()); at = J['at']; woorden = [[w, *(t_ or (None, None))] for w, t_ in J['words']]; uit = [x]; t = len(x) / SR; S['uitloop'] = 0
elif S.get('heel'):   # een doorlopende opname (Gemini) met tijden uit lijn.py: adem en pauzes blijven zoals ze zijn
    J = json.load(open(S['heel'][:-4] + '.json')); x = lees(S['heel'], T).copy(); x *= .11 / np.sqrt((x[np.abs(x) > .01] ** 2).mean()); o0 = max(0, J['at'][0][0] / T - .1); x = x[int(o0 * SR):]; V = .08
    at = [(V + a / T - o0, V + b / T - o0) for a, b in J['at']]; woorden = [[w, *(None, None)] if t_ is None else [w, V + t_[0] / T - o0, V + t_[1] / T - o0] for w, t_ in J['words']]; uit = [np.zeros(int(V * SR), np.float32), x]; t = at[-1][1] + .1
for i, l in enumerate([] if S.get('heel') or S.get('basis') else S['lines']):
    x = lees(f'stem/{i:02d}.wav', T); h = SR // 100; r = np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)); k = r > .08 * np.percentile(r, 95); j = 0; keep = np.ones(len(r), bool)
    while j < len(r):   # stiltes binnen de zin langer dan 0,3 s inkorten, begin en eind weg
        e = j
        while e < len(r) and k[e] == k[j]: e += 1
        if not k[j]:
            if j == 0: keep[:max(0, e - 4)] = False
            elif e == len(r): keep[j + 9:] = False
            elif e - j > 30: keep[j + 15:e - 15] = False
        j = e
    x = x[:len(r) * h].reshape(-1, h)[keep].ravel().copy(); x *= .11 / np.sqrt((x[np.abs(x) > .01] ** 2).mean()); n = int(.012 * SR); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    p = P.get(str(i), .28); at.append((t, t + len(x) / SR)); uit += [x, np.zeros(int(p * SR), np.float32)]; t += len(x) / SR + p
tot = t + S.get('uitloop', .9); y = np.concatenate(uit + [np.zeros(int((tot - t) * SR) + SR, np.float32)])[:int(tot * SR)]
if S.get('kamer'): z = np.cumsum(np.random.default_rng(1).normal(size=len(y))); z -= np.convolve(z, np.ones(2400) / 2400, 'same'); y = y + (z / z.std() * S['kamer']).astype(np.float32)
with wave.open('tmp/stem.wav', 'wb') as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes())
nw = sum(len(l.split()) for l in S['lines']); print('duur', round(tot, 1), 's,', round(nw / (at[-1][1] - .15), 2), 'woorden per seconde')
# shots: [zin, deel van de zin 0..1, bestand, start, opties]; een shot loopt tot het volgende
sh = S['shots']; st = [0.0 if j == 0 else at[s[0]][0] - .06 + s[1] * (at[s[0]][1] - at[s[0]][0]) for j, s in enumerate(sh)] + [tot]
def shot(j):
    _, _, f, ss, o = (sh[j] + [{}])[:5]; a, b = round(st[j] * 30), round(st[j + 1] * 30); v = o.get('v', 1); hdr = 'smpte2084' in sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_transfer', '-of', 'csv=p=0', f'beeld/{f}'], capture_output=True, text=True).stdout or 'arib' in sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_transfer', '-of', 'csv=p=0', f'beeld/{f}'], capture_output=True, text=True).stdout
    z = o.get('z', 1.0); y0 = o.get('y', .5); vf = f'setpts=(PTS-STARTPTS)/{v},fps=30,scale={int(W * z) // 2 * 2}:{int(H * z) // 2 * 2}:force_original_aspect_ratio=increase,crop={W}:{H}:(iw-ow)/2:(ih-oh)*{y0}'
    if f == 'basis.mp4': ss = a / 30
    if o.get('licht'): vf += f",eq=brightness={o['licht']}:contrast=1.06:saturation=1.08"
    if o.get('scherm'): vf = f'setpts=(PTS-STARTPTS)/{v},fps=30,crop=iw:ih*0.93:0:ih*0.05,scale=-2:1230,pad={W}:{H}:(ow-iw)/2:130:color=0x101014'
    run('-ss', str(ss), '-i', f'beeld/{f}', '-frames:v', str(b - a), '-an', '-vf', vf + ',tpad=stop_mode=clone:stop_duration=4,setsar=1,format=yuv420p', '-r', '30', '-c:v', 'libx264', '-crf', '15', '-preset', 'fast', f'tmp/s{j:02d}.mp4')
with ThreadPoolExecutor(3) as e: list(e.map(shot, range(len(sh))))
# ondertitels: klein, wit, in stukken van hooguit zes woorden; haak als balk zoals op TikTok
def png(regels, pad, y, px, balk=False, kleur='white'):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); f = ImageFont.truetype(F, px, index=1 if px < 80 else 9)
    for r in regels:
        w = d.textlength(r, font=f)
        if balk: d.rectangle((0, y - 14, W, y + px + 22), fill=(20, 20, 20, 170))
        d.text(((W - w) / 2, y), r, font=f, fill=kleur, stroke_width=0 if balk else (3 if px < 80 else 9), stroke_fill=(0, 0, 0, 190 if px < 80 else 255)); y += int(px * 1.28)
    im.save(pad)
caps = []; wn = 0
for i, l in enumerate(S['ondertitels'] if 'ondertitels' in S else S['lines']):
    w = l.split(); st2 = []; cur = []; gr = i in S.get('groot', [])   # groot: roepende zinnen, weinig woorden tegelijk
    for q in w:
        cur.append(q)
        if q[-1] in '.?!' or len(cur) >= (3 if gr else 6) or (gr and q[-1] == ',') or (q[-1] == ',' and len(cur) >= 3): st2.append(cur); cur = []
    if cur: st2.append(cur)
    if woorden and len(w) == len(S['lines'][i].split()):   # ondertitels op de echte woordtijden
        ks = 0
        for c in st2: g = [z for z in woorden[wn + ks:wn + ks + len(c)] if z[1] is not None]; ks += len(c); g and caps.append((g[0][1] - .04, g[-1][2] + .12, ' '.join(c).rstrip('.,').upper() if gr else ' '.join(c).rstrip('.,').lower(), gr))
        wn += len(w); continue
    wn += len(S['lines'][i].split())
    L = [sum(len(q) + 1 for q in c) + (3 if c[-1][-1] in '.?!' else 0) for c in st2]; a, b = at[i]; acc = 0
    for c, n in zip(st2, L): caps.append((a + (b - a) * acc / sum(L), a + (b - a) * (acc + n) / sum(L), ' '.join(c).rstrip('.,').upper() if gr else ' '.join(c).rstrip('.,').lower(), gr)); acc += n
WOORD = S.get('stijl') == 'woord'
if WOORD:   # stijl van "Tijd om rijk te worden": steeds een woord, klein, wit, onafgebroken op de stem
    ow = [w for l in S.get('ondertitels', S['lines']) for w in l.split()]; assert woorden and len(ow) == len(woorden); caps = []; tt = [z[1] for z in woorden]; te = [z[2] for z in woorden]
    for q in range(len(tt)):
        if tt[q] is None: v2 = next(k for k in range(q, len(tt)) if tt[k] is not None); a0 = te[q - 1]; tt[q] = a0 + (tt[v2] - a0) * .5 / (v2 - q + 1); te[q] = tt[q] + .1
    fw = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Black.ttf', 45); lijst = []; nu = 0; Image.new('RGBA', (W, 120)).save('tmp/w_leeg.png')
    def zet(n_, tot_):
        global nu
        f_ = round(tot_ * 30) - round(nu * 30)
        if f_ > 0: lijst.append(f"file '{n_}'\nduration {f_ / 30:.5f}"); nu = round(tot_ * 30) / 30
    for q, w in enumerate(ow):
        im = Image.new('RGBA', (W, 120)); d = ImageDraw.Draw(im); x_ = (W - d.textlength(w.lower(), font=fw)) / 2
        d.text((x_ + 3, 28), w.lower(), font=fw, fill=(0, 0, 0, 150), stroke_width=4, stroke_fill=(0, 0, 0, 150)); d.text((x_, 25), w.lower(), font=fw, fill='white', stroke_width=3, stroke_fill='black'); im.save(f'tmp/w{q:03d}.png')
        zet('w_leeg.png', tt[q] - .03); eind = te[q] + .6 if q + 1 == len(ow) else (tt[q + 1] - .03 if tt[q + 1] - te[q] < .5 else te[q] + .3); zet(f'w{q:03d}.png', eind)
    zet('w_leeg.png', tot + 1); open('tmp/w.txt', 'w').write('\n'.join(lijst) + "\nfile 'w_leeg.png'\n")
inp = []; [inp.extend(['-i', f'tmp/s{j:02d}.mp4']) for j in range(len(sh))]; n = len(sh); fc = ''.join(f'[{j}:v]' for j in range(n)) + f'concat=n={n}:v=1:a=0[v0];'; v = 'v0'
caps = [(a, min(b, caps[q + 1][0]) if q + 1 < len(caps) else b, s, gr) for q, (a, b, s, gr) in enumerate(caps)]   # nooit twee ondertitels tegelijk
for q, (a, b, s, gr) in enumerate(caps):
    r = [s]; w = s.split()
    if len(s) > (13 if gr else 27) and len(w) > 1: m = min(range(1, len(w)), key=lambda k: abs(len(' '.join(w[:k])) - len(s) / 2)); r = [' '.join(w[:m]), ' '.join(w[m:])]
    png(r, f'tmp/c{q:02d}.png', 1010 if gr else 1400, 128 if gr and max(map(len, r)) < 11 else (104 if gr else 60), kleur='#ffd23f' if gr and s.endswith('!') else 'white'); inp += ['-i', f'tmp/c{q:02d}.png']; fc += f"[{v}][{n + q}:v]overlay=enable='between(t,{a:.3f},{b:.3f})'[w{q}];"; v = f'w{q}'
k = n + len(caps)
if WOORD:   # balk zoals op Snapchat, met emoji
    inp += ['-f', 'concat', '-safe', '0', '-i', 'tmp/w.txt']; fc += f"[{k}:v]fps=30,format=rgba[wl];[{v}][wl]overlay=0:1380:eof_action=pass[wv];"; v = 'wv'; k += 1
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); f = ImageFont.truetype(F, 46); em = ImageFont.truetype('/System/Library/Fonts/Apple Color Emoji.ttc', 160); R = S['haak']; y0 = 400; d.rectangle((0, y0, W, y0 + 36 + 57 * len(R)), fill=(18, 18, 18, 205))
    for j, r_ in enumerate(R):
        e_ = r_[-1] if ord(r_[-1]) > 0x1F000 else ''; r_ = r_[:-1] if e_ else r_; b_ = d.textlength(r_, font=f); x_ = (W - b_ - (54 if e_ else 0)) / 2; d.text((x_, y0 + 16 + 57 * j), r_, font=f, fill='white')
        if e_: g_ = Image.new('RGBA', (190, 190)); ImageDraw.Draw(g_).text((10, 10), e_, font=em, embedded_color=True); g_ = g_.crop(g_.getbbox()).resize((54, 54), Image.LANCZOS); im.alpha_composite(g_, (int(x_ + b_), y0 + 14 + 57 * j))
    im.save('tmp/haak.png')
else: png([S.get('haak', '')], 'tmp/haak.png', 430, 50, bool(S.get('haak')))
inp += ['-i', 'tmp/haak.png']; fc += f"[{v}][{k}:v]overlay=enable='lt(t,{S.get('haak_tot', 5)})'[h];"; v = 'h'; k += 1
for q, (i, u, s, y) in enumerate(S.get('labels', [])):   # groot label op een zin
    png([s], f'tmp/l{q}.png', y, 92); inp += ['-i', f'tmp/l{q}.png']; a = at[i][0] + u * (at[i][1] - at[i][0]); fc += f"[{v}][{k}:v]overlay=enable='between(t,{a:.3f},{at[i][1] + .15:.3f})'[x{q}];"; v = f'x{q}'; k += 1
fx = np.zeros(len(y), np.float32); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'poly3d'))
if S.get('geluid'):   # [zin, deel, naam uit poly3d SFX, sterkte]
    from build import SFX
    for i, u, nm, g in S['geluid']: f_, vol = SFX[nm]; z = np.asarray(f_(), np.float32) * vol * g * .5; p0 = int((at[i][0] + u * (at[i][1] - at[i][0])) * SR); z = z[:max(0, len(fx) - p0)]; fx[p0:p0 + len(z)] += z
with wave.open('tmp/fx.wav', 'wb') as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(fx, -1, 1) * 32767).astype('<i2').tobytes())
inp += ['-i', 'tmp/stem.wav']; mz = S.get('muziek'); af = f'[{k}:a]acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120[a0];'
if mz: inp += ['-ss', str(S.get('muziek_start', 0)), '-i', os.path.expanduser(mz)]; af += f'[{k + 1}:a]volume={S.get("muziek_vol", .07)},afade=t=out:st={tot - 1.2:.2f}:d=1.2[m];[a0][m]amix=inputs=2:duration=first:normalize=0[a1];'
kx = k + (2 if mz else 1); inp += ['-i', 'tmp/fx.wav']; af += f"[{'a1' if mz else 'a0'}][{kx}:a]amix=inputs=2:duration=first:normalize=0[a2];"
af += f"[a2]loudnorm=I=-14.5:TP=-1.5[a]"
run(*inp, '-filter_complex', fc + af, '-map', f'[{v}]', '-map', '[a]', '-t', f'{tot:.3f}', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', 'uit.mp4')
