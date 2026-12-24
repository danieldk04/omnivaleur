"""montage.py [hoodies|magazijn]: korte video's uit Daniels eigen opnames (24-12-2026). Geen AI-stem, geen gegenereerd beeld.
Vorm afgekeken van wat bij kleine reseller-apps en resellers aantoonbaar werkt (docs/social-video-trends-onderzoek.md): hard gesneden echt beeld,
kleine tekst in gewone letters, muziek, app pas aan het eind. Sneden vallen op de tel van de muziek. Bron: map MEDIA (blijft buiten git)."""
import subprocess as sp, sys, os, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter
M = os.path.expanduser('~/Documents/CGI Presentatie/media/'); MUZ = os.path.expanduser('~/shorts-3d/reseller-short/music/')
OUT = os.path.expanduser('~/Downloads/omnivaleur-nl-week-53/echt/'); T = os.path.expanduser('~/tts-lokaal/echt/'); [os.makedirs(d, exist_ok=True) for d in (OUT, T)]
HOOD, BAAL, VOL2 = 'revaleur-levering-60-stussy-hoodies-20-maart-2025.jpg', 'revaleur-vintage-dozen-levering-12-augustus-2025.jpg', 'revaleur-vol-magazijn-2-30-januari-2026.jpg'
VOL, LEEG, DOOS, TAS, APP = 'revaleur-vol-magazijn-13-oktober-2024.mp4', 'revaleur-leeg-magazijn-12-oktober-2025.mp4', 'revaleur-outlet-inkoop-29-oktober-2025.mp4', 'revaleur-outlet-inkopen-5-september-2025.mp4', 'revaleur-inkoop-24-augustus-2026.mp4'
# shot: (bron, tellen, tekst, opties). ss = start; van/naar = (x, y, zoom) van de uitsnede bij een foto; app = seconde in de app-opname; vaag = blokken (x, y, w, h) in 1080x1920
V = {
 'hoodies': ('mixkit-872-funk.mp3', 8, [
   (HOOD, 5, '60 hoodies.', dict(van=(.5, .35, 1.0), naar=(.5, .5, 1.0))),
   (HOOD, 4, '4 platforms.', dict(van=(.15, .52, 1.9), naar=(.6, .5, 1.9))),
   (HOOD, 6, '240 advertenties.\nMet de hand.', dict(van=(.85, .62, 1.9), naar=(.8, .98, 1.5))),
   (LEEG, 5, 'Of je voert elk stuk\néén keer in', dict(ss=3.2, app=6.3, traag=1.9)),
   (LEEG, 6, 'en vinkt aan\nwaar het heen mag.', dict(ss=4.4, app=7.35))]),
 'magazijn': ('mixkit-282-lofi.mp3', 10, [
   (VOL, 4, 'oktober 2024\nkasten vol', dict(ss=0.4)),
   (HOOD, 2, 'maart 2025\n60 hoodies erbij', dict(van=(.5, .42, 1.0), naar=(.5, .5, 1.0))),
   (BAAL, 2, 'augustus\ntwee dozen vintage', dict(van=(.5, .3, 1.0), naar=(.55, .35, 1.0), vaag=[(510, 410, 290, 200)])),
   (TAS, 3, 'september\nnog even langs de outlet', dict(ss=0.0)),
   (LEEG, 4, '12 oktober\nkasten leeg', dict(ss=1.2)),
   (DOOS, 3, '29 oktober\nen weer opnieuw', dict(ss=0.2, vaag=[(60, 730, 480, 350)])),
   (VOL2, 4, 'januari 2026\nweer vol', dict(van=(.12, .5, 1.0), naar=(.95, .5, 1.0))),
   (LEEG, 5, 'En elk stuk moest ook\nnog online. Overal.', dict(ss=3.4, app=7.0))]),
}
def beat(f):
    x = np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-i', MUZ + f, '-t', '60', '-ac', '1', '-ar', '11025', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    e = np.abs(np.fft.rfft(x[:len(x) // 256 * 256].reshape(-1, 256) * np.hanning(256), axis=1)); o = np.maximum(0, np.diff(np.log1p(e * 10), axis=0)).sum(1); o -= o.mean(); fr = 11025 / 256
    best = max(np.arange(80, 150, .25), key=lambda b: sum(np.interp(np.arange(40) * 60 / b * fr * k + p, np.arange(len(o)), o).sum() * 0 for k in (1,) for p in (0,)) + max(np.interp(np.arange(0, 55, 60 / b) * fr + p, np.arange(len(o)), o).mean() for p in np.linspace(0, 60 / b * fr, 12)))
    fase = max(np.linspace(0, 60 / best, 24), key=lambda p: np.interp((np.arange(0, 55, 60 / best) + p) * fr, np.arange(len(o)), o).mean()); return 60 / best, fase
def tekst(s, p):
    im = Image.new('RGBA', (1080, 1920)); d = ImageDraw.Draw(im); F = '/System/Library/Fonts/HelveticaNeue.ttc'; y = 400
    for i, r in enumerate(s.split('\n')):
        f = ImageFont.truetype(F, 62, index=1); w = d.textlength(r, font=f); d.text(((1080 - w) / 2, y), r, font=f, fill='white', stroke_width=5, stroke_fill=(0, 0, 0, 235)); y += 80
    im.save(p)
def shot(a):
    n, i, src, dur, txt, o = a; png = f'{T}{n}{i}.png'; tekst(txt, png); uit = f'{T}{n}{i}.mp4'; N = round(dur * 30); inp = []; fc = ''
    if src.endswith('.jpg'):
        from PIL import ImageOps; im = ImageOps.exif_transpose(Image.open(M + src)).convert('RGB'); W, H = im.size
        pr = sp.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', f'{T}b{n}{i}.mp4'], stdin=sp.PIPE)
        rng = np.random.default_rng(i); k = np.arange(N); jx = 3 * np.sin(k / 9 + rng.random() * 6) + 2 * np.sin(k / 4.3); jy = 4 * np.sin(k / 11 + 1) + 2 * np.sin(k / 5.1)
        for j in range(N):
            t = j / max(1, N - 1); cx, cy, z = [u + (v - u) * t for u, v in zip(o['van'], o['naar'])]; h = min(H, W * 16 / 9) / z * .985; w = h * 9 / 16
            x = np.clip(cx * W - w / 2 + jx[j] * .6, 0, W - w); y = np.clip(cy * H - h / 2 + jy[j] * .6, 0, H - h); pr.stdin.write(im.resize((1080, 1920), Image.BICUBIC, box=(x, y, x + w, y + h)).tobytes())
        pr.stdin.close(); pr.wait(); inp = ['-i', f'{T}b{n}{i}.mp4']
    else: inp = ['-ss', str(o['ss']), '-i', M + src]
    fc = '[0:v]fps=30,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=4' + (',boxblur=14:2,eq=brightness=-0.08' if o.get('app') else '') + '[v0];'; inp += ['-i', png]; v = 'v0'
    for q, (x, y, w, h) in enumerate(o.get('vaag', [])): 
        mk = Image.new('L', (w, h)); ImageDraw.Draw(mk).rounded_rectangle((34, 34, w - 34, h - 34), 40, fill=255); mk.filter(ImageFilter.GaussianBlur(13)).save(f'{T}m{n}{i}{q}.png')
        k = sum(a == '-i' for a in inp); inp += ['-loop', '1', '-i', f'{T}m{n}{i}{q}.png']
        fc += f'[{v}]split[a{q}][b{q}];[b{q}]crop={w}:{h}:{x}:{y},boxblur=20:3,format=rgba[c{q}];[{k}:v]format=gray[k{q}];[c{q}][k{q}]alphamerge[e{q}];[a{q}][e{q}]overlay={x}:{y}:shortest=1[w{q}];'; v = f'w{q}'
    if o.get('app'):   # onderste 78% van de telefoonopname; daarboven zit een ingebrande Engelse tekst
        inp += ['-ss', str(o['app']), '-i', M + APP, '-i', f'{T}rond.png']; fc += f'[2:v]setpts=(PTS-STARTPTS)*{o.get('traag', 1)},fps=30,crop=1080:1490:0:430,scale=780:1076,format=rgba,tpad=stop_mode=clone:stop_duration=4[ap];[3:v]format=rgba,alphaextract[al];[ap][al]alphamerge[app];[{v}][app]overlay=150:610[x];'; v = 'x'
    fc += f'[{v}][1:v]overlay=0:0,setsar=1,format=yuv420p[u]'
    sp.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', *inp, '-filter_complex', fc, '-map', '[u]', '-frames:v', str(N), '-r', '30', '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-color_range', 'tv', uit], check=True); return uit
m = Image.new('RGBA', (780, 1076)); ImageDraw.Draw(m).rounded_rectangle((0, 0, 779, 1075), 44, fill='white'); m.save(T + 'rond.png')
for n in sys.argv[1:] or V:
    muz, st, S = V[n]; b, fase = beat(muz); b = b if b > .5 else b * (2 if b < .36 else 1)
    ed = np.round(np.cumsum([0] + [s[1] for s in S]) * b * 30) / 30
    with ThreadPoolExecutor(4) as ex: L = list(ex.map(shot, [(n, i, s[0], ed[i + 1] - ed[i], s[2], s[3]) for i, s in enumerate(S)]))
    d = ed[-1]; s0 = fase + round(st / b) * b
    sp.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', *[y for p in L for y in ('-i', p)], '-ss', f'{s0:.3f}', '-i', MUZ + muz, '-t', f'{d:.3f}', '-filter_complex', ''.join(f'[{i}:v]setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,setsar=1[s{i}];' for i in range(len(L))) + ''.join(f'[s{i}]' for i in range(len(L))) + f'concat=n={len(L)}:v=1:a=0[v];[{len(L)}:a]loudnorm=I=-16:TP=-1.5,afade=t=out:st={d - .5:.2f}:d=0.5[a]', '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '18', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', f'{OUT}{n}.mp4'], check=True)
    sp.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', f'{OUT}{n}.mp4', '-vf', f'fps=16/{d:.2f},scale=250:-1,tile=8x2', '-frames:v', '1', f'{T}blad-{n}.jpg'], check=True); print(n, round(d, 1), 's tel', round(b, 3))
