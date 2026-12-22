"""audio3d.py <naam>: muziek + geluidseffecten onder de stem voor een reseller3d-video.
Leest voice/<naam>.wav, specs/<naam>.json (sfx-lijst en woorden), schrijft out/<naam>-mix.wav (48 kHz, -15 LUFS via ffmpeg later)."""
import json, os, sys, wave, numpy as np
from scipy.ndimage import uniform_filter1d
SR = 44100; n = sys.argv[1]
SH = os.path.expanduser('~/shorts-3d'); _sp = f'{SH}/src/videos/reseller/specs/{n}.json'; _sp = _sp if os.path.exists(_sp) else f'{SH}/src/videos/stick/specs/{n}.json'; J = json.load(open(_sp)); spec, words = J['spec'], J['words']
import subprocess
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{SH}/reseller-short/voice/{n}.wav', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
voice = np.frombuffer(raw, dtype=np.float32).copy(); N = int(spec['total'] / 30 * SR); voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
rng = np.random.default_rng(5)
def env(d, a=0.004, r=0.5):
    t = np.arange(int(d * SR)) / SR; return np.minimum(1, t / a) * np.exp(-t / r * 4)
def add(buf, x, t0, g=1.0):
    i = int(t0 * SR); x = x[:max(0, len(buf) - i)]
    if i >= 0 and len(x): buf[i:i + len(x)] += x * g
def lp(x, fc):
    from scipy.signal import butter, lfilter; b, a = butter(2, fc / (SR / 2)); return lfilter(b, a, x)
def bp(x, lo, hi):
    from scipy.signal import butter, lfilter; b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)
def whoosh(d=0.28):
    t = np.arange(int(d * SR)) / SR; x = rng.normal(0, 1, len(t)); f = 500 + 4500 * (t / d) ** 2
    y = np.zeros_like(x)
    for k in range(0, len(t), 512):
        fc = f[k]; seg = bp(x[k:k + 512 + 256], max(200, fc * 0.6), min(18000, fc * 1.4)); y[k:k + 512] = seg[:512][:len(y[k:k + 512])]
    return y * np.sin(np.pi * t / d) ** 1.5 * 0.5
def pop():
    t = np.arange(int(0.12 * SR)) / SR; return np.sin(2 * np.pi * (180 + 520 * np.exp(-t * 40)) * t) * np.exp(-t * 30)
def thud():
    t = np.arange(int(0.45 * SR)) / SR; return (np.sin(2 * np.pi * (45 + 70 * np.exp(-t * 18)) * t) * np.exp(-t * 7) + lp(rng.normal(0, 1, len(t)), 1800) * np.exp(-t * 40) * 0.6)
def ding():
    t = np.arange(int(0.9 * SR)) / SR; return (np.sin(2 * np.pi * 1318.5 * t) + 0.6 * np.sin(2 * np.pi * 1976 * t)) * np.exp(-t * 5) * 0.5
def tick():
    t = np.arange(int(0.05 * SR)) / SR; return lp(rng.normal(0, 1, len(t)), 6000) * np.exp(-t * 90) * 0.4

def ping():
    t = np.arange(int(0.5 * SR)) / SR; return (np.sin(2 * np.pi * 880 * t) + np.sin(2 * np.pi * 1320 * t) * 0.7) * np.exp(-t * 9) * 0.5
KIND = {'whoosh': (whoosh, 0.5), 'pop': (pop, 0.55), 'thud': (thud, 0.8), 'ding': (ding, 0.55), 'tick': (tick, 0.5), 'ping': (ping, 0.6)}
sfx = np.zeros(N, np.float32)
for t, k in spec['sfx']:
    f, g = KIND[k]; add(sfx, f().astype(np.float32), max(0, t - (0.1 if k == 'whoosh' else 0)), g)
# muziek: sfeer per video uit scripts.json ("music"), gemaakt door music3d.py (groove, echte instrumentklanken)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from music3d import make_music
style = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scripts.json')))[n].get('music', 'lofi')
SCR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scripts.json')))[n]
mus = np.zeros(N, np.float32)
if SCR.get('track'):   # echt nummer (vrije licentie) uit ~/shorts-3d/reseller-short/music/
    tr = SCR['track']; raw_m = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(tr.get('start', 0)), '-i', os.path.expanduser('~/shorts-3d/reseller-short/music/' + tr['file']), '-t', str(N / SR + 1), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    m_ = np.frombuffer(raw_m, dtype=np.float32).copy(); m_ = m_ / (np.sqrt(np.mean(m_ ** 2)) + 1e-9) * 0.09   # vaste RMS, dan onder de stem
    mus[:min(N, len(m_))] = m_[:N]
else: m_ = make_music(style, N / SR, seed=sum(map(ord, n))); mus[:min(N, len(m_))] = m_[:N]
sp = np.zeros(N, np.float32)
for w in words: sp[int(max(0, w['s'] - 0.08) * SR):int((w['e'] + 0.15) * SR)] = 1
duck = 1 - 0.6 * uniform_filter1d(sp, int(0.25 * SR)); mus *= duck
fade = np.ones(N, np.float32); fi = int(0.6 * SR); fade[:fi] = np.linspace(0, 1, fi); fo = int(1.4 * SR); fade[N - fo:] *= np.linspace(1, 0, fo); mus *= fade
m_ = sp > 0.5; db = lambda a: 20 * np.log10(np.sqrt(np.mean(a[m_] ** 2)) + 1e-9)
sfx *= SCR.get('sfx_gain', 1.0)  # per video zachter als de effecten te dicht op de stem zitten (08-12)
mix = voice * 1.0 + mus * 0.8 + sfx * 0.7
print(n, 'dB in spraakvenster: stem', round(db(voice), 1), 'muziek', round(db(mus * 0.8), 1), 'sfx', round(db(sfx * 0.7), 1))
x = (np.clip(mix / max(1e-6, np.abs(mix).max()) * 0.9, -1, 1) * 32767).astype(np.int16)
os.makedirs(f'{SH}/out/r', exist_ok=True)
with wave.open(f'{SH}/out/r/{n}-mix.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes())
