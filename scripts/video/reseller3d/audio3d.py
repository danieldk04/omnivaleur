"""audio3d.py <naam>: muziek + geluidseffecten onder de stem voor een reseller3d-video.
Leest voice/<naam>.wav, specs/<naam>.json (sfx-lijst en woorden), schrijft out/<naam>-mix.wav (48 kHz, -15 LUFS via ffmpeg later)."""
import json, os, sys, wave, numpy as np
from scipy.ndimage import uniform_filter1d
SR = 44100; n = sys.argv[1]
SH = os.path.expanduser('~/shorts-3d'); J = json.load(open(f'{SH}/src/videos/reseller/specs/{n}.json')); spec, words = J['spec'], J['words']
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
# muziek: per video een andere sfeer
STYLE = {'double': (112, [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (261.63, 329.63, 392.0), (196.0, 246.94, 293.66)]),
         'price': (100, [(261.63, 329.63, 392.0), (220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66)]),
         'time': (92, [(174.61, 220.0, 261.63), (196.0, 246.94, 293.66), (220.0, 261.63, 329.63), (196.0, 246.94, 293.66)]),
         'shelf': (106, [(196.0, 246.94, 293.66), (220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (261.63, 329.63, 392.0)])}
bpm, bars = STYLE[n]; beat = 60 / bpm
mus = np.zeros(N, np.float32); t_ = 0.0; k = 0
while t_ < N / SR:
    ch = bars[k % 4]; d = 4 * beat; tt = np.arange(int(d * SR)) / SR
    pad = sum(np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt) for f in ch) * 0.12 * (np.minimum(1, tt / 0.2) * np.minimum(1, (d - tt) / 0.2))
    add(mus, pad.astype(np.float32), t_)
    for b in range(8):
        tb = t_ + b * beat / 2; f0 = ch[0] / 2 if b % 4 != 2 else ch[2] / 2; tt2 = np.arange(int(0.25 * SR)) / SR
        add(mus, (np.sin(2 * np.pi * f0 * tt2) * np.exp(-tt2 * 9) * 0.5).astype(np.float32), tb)
        h = lp(rng.normal(0, 1, len(tt2)), 14000); add(mus, (h * np.exp(-tt2 * 60) * (0.12 if b % 2 else 0.06)).astype(np.float32), tb)
        if b % 2 == 0 and k % 2 == 1:  # melodieje
            fm = ch[(b // 2) % 3] * 2; add(mus, (np.sin(2 * np.pi * fm * tt2) * np.exp(-tt2 * 7) * 0.18).astype(np.float32), tb + beat / 4)
    t_ += d; k += 1
mus = lp(mus, 5500)
sp = np.zeros(N, np.float32)
for w in words: sp[int(max(0, w['s'] - 0.08) * SR):int((w['e'] + 0.15) * SR)] = 1
duck = 1 - 0.6 * uniform_filter1d(sp, int(0.25 * SR)); mus *= duck
fade = np.ones(N, np.float32); fi = int(0.6 * SR); fade[:fi] = np.linspace(0, 1, fi); fo = int(1.4 * SR); fade[N - fo:] *= np.linspace(1, 0, fo); mus *= fade
m_ = sp > 0.5; db = lambda a: 20 * np.log10(np.sqrt(np.mean(a[m_] ** 2)) + 1e-9)
mix = voice * 1.0 + mus * 0.42 + sfx * 0.7
print(n, 'dB in spraakvenster: stem', round(db(voice), 1), 'muziek', round(db(mus * 0.42), 1), 'sfx', round(db(sfx * 0.7), 1))
x = (np.clip(mix / max(1e-6, np.abs(mix).max()) * 0.9, -1, 1) * 32767).astype(np.int16)
os.makedirs(f'{SH}/out/r', exist_ok=True)
with wave.open(f'{SH}/out/r/{n}-mix.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes())
