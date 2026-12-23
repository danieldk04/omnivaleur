"""audio.py <naam> [stem.wav uit.wav]: muziek (echte Mixkit-nummers), zachte effecten op het woord, stem erboven. Schrijft ~/shorts-3d/public/long/<naam>-mix.wav, -14 LUFS."""
import json, os, sys, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
from scipy.ndimage import uniform_filter1d
n = sys.argv[1]; SH = os.path.expanduser('~/shorts-3d'); SR = 48000; here = os.path.dirname(os.path.abspath(__file__))
J = json.load(open(f'{SH}/src/videos/long/{n}.json')); CFG = json.load(open(f'{here}/{n}.json')); cue = CFG['geluid']; voice, _ = sf.read(sys.argv[2] if len(sys.argv) > 3 else f'{SH}/public/long/{n}.wav', dtype='float32'); N = len(voice); rng = np.random.default_rng(4)
seg = {s['id']: s for s in J['segs']}; norm = lambda w: ''.join(c for c in w.lower() if c.isalnum())
def at(i, w, k=0): return [x['s'] for x in J['words'] if x['l'] == i and norm(x['w']) == w][k]
T = lambda d: np.arange(int(d * SR)) / SR; f = lambda x, a, b: sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
def whoosh(): t = T(.42); x = rng.normal(0, 1, len(t)); return (f(x, 300, 1400) * (1 - t / .42) + f(x, 1200, 5000) * (t / .42)) * np.sin(np.pi * t / .42) ** 2 * .5
def pop(): t = T(.11); return np.sin(2 * np.pi * np.cumsum(190 + 420 * np.exp(-t * 45)) / SR) * np.exp(-t * 34) * .6
def thud(): t = T(.4); return np.sin(2 * np.pi * np.cumsum(48 + 80 * np.exp(-t * 22)) / SR) * np.exp(-t * 9) + f(rng.normal(0, 1, len(t)), 200, 2200) * np.exp(-t * 45) * .7
def tick(): t = T(.05); return f(rng.normal(0, 1, len(t)), 1800, 6000) * np.exp(-t * 95) * .9
def ding(): t = T(.8); return (np.sin(2 * np.pi * 1046.5 * t) + .5 * np.sin(2 * np.pi * 1568 * t)) * np.exp(-t * 6) * .35
fx = np.zeros((N + SR, 2), np.float32); G = dict(whoosh=.10, pop=.16, thud=.2, tick=.12, ding=.12)
def put(k, s, g=1):
    x = globals()[k]().astype(np.float32); x *= G[k] * g / (np.abs(x).max() + 1e-9); i = int(max(0, s) * SR); p = rng.uniform(.35, .65); fx[i:i + len(x), 0] += x * (1 - p) * 1.6; fx[i:i + len(x), 1] += x * p * 1.6
ch = lambda i: i.rstrip('0123456789')
for p, s in zip(J['segs'], J['segs'][1:]):
    if 'muziek' not in CFG or ch(p['id']) != ch(s['id']): put('whoosh', s['s'] - .42, .8)   # met een muzieklijst: alleen bij een nieuw hoofdstuk
for i, w, k, kind in cue: put(kind, at(i, w, k) - .06)
bed = np.zeros((N, 2), np.float32); M = f'{SH}/reseller-short/music/'
for a, b, file in CFG.get('muziek') or [('hook1', 'filter1', 'mixkit-480-chill.mp3'), ('filter1', 'hidden1', 'mixkit-282-lofi.mp3'), ('hidden1', 'myth1', 'mixkit-480-chill.mp3'), ('myth1', 'more1', 'mixkit-135-lofi.mp3'), ('more1', None, 'mixkit-282-lofi.mp3')]:
    s0 = int(max(0, seg[a]['s'] - .5) * SR); s1 = int((seg[b]['s'] + .3) * SR) if b else N
    m = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-stream_loop', '-1', '-i', M + file, '-t', str((s1 - s0) / SR), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)[:s1 - s0].copy()
    m *= .03 / np.sqrt(np.mean(m ** 2)); r = int(.8 * SR); m[:r] *= np.linspace(0, 1, r)[:, None]; m[-r:] *= np.linspace(1, 0, r)[:, None]; bed[s0:s0 + len(m)] += m
sp = np.zeros(N, np.float32)
for s in J['segs']: sp[int((s['s'] - .1) * SR):int((s['e'] + .1) * SR)] = 1
bed *= (1.35 - .6 * uniform_filter1d(sp, int(.4 * SR)))[:, None]
if 'hook1' in seg: ns, ne = at('hook1', 'nothing') - .25, seg['hook1']['e'] + .1; hush = np.ones(N, np.float32); hush[int(ns * SR):int(ne * SR)] = .1; bed *= uniform_filter1d(hush, int(.12 * SR))[:, None]   # muziek valt weg op 'nothing'
v = sosfilt(butter(2, 75, 'high', fs=SR, output='sos'), voice)[:, None]; mix = v + bed + fx[:N]; db = lambda x: 20 * np.log10(np.sqrt(np.mean(x[sp > 0] ** 2)) + 1e-9)
print('stem', round(db(v), 1), 'muziek', round(db(bed), 1), 'effecten', round(db(fx[:N]), 1)); raw = (sys.argv[3] if len(sys.argv) > 3 else f'{SH}/public/long/{n}') + '-raw.wav'; out = sys.argv[3] if len(sys.argv) > 3 else f'{SH}/public/long/{n}-mix.wav'; sf.write(raw, mix * .7, SR)
e = subprocess.run(['ffmpeg', '-nostats', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; q = json.loads(e[e.rindex('{'):e.rindex('}') + 1])
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', raw, '-af', f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={q['input_i']}:measured_TP={q['input_tp']}:measured_LRA={q['input_lra']}:measured_thresh={q['input_thresh']}:offset={q['target_offset']}", '-ar', '48000', out], check=True); os.remove(raw); print(out)
