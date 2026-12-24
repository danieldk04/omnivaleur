"""geluid.py: stem plus geluidseffecten op de woordtijden -> ~/shorts-3d/out/k/mix.wav (geen muziek, zoals de voorbeelden)."""
import json, os, sys, wave, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'poly3d')); from build import SFX
H = os.path.expanduser('~/shorts-3d'); T = json.load(open(f'{H}/src/videos/kast/tijd.json')); C = T['cues']; SR = 48000; N = int(T['total'] / 30 * SR); rng = np.random.default_rng(3)
w = wave.open(f'{H}/reseller-short/voice/nl-kast-kort.wav'); st = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32768; st = np.pad(st, (0, max(0, N - len(st))))[:N]; fx = np.zeros(N, np.float32)
def ruis(d, lo, hi):
    n = int(d * SR); X = np.fft.rfft(rng.normal(0, 1, n)); f = np.fft.rfftfreq(n, 1 / SR); X[(f < lo) | (f > hi)] = 0; y = np.fft.irfft(X, n); return y / np.abs(y).max()
def klop(): t = np.arange(int(.12 * SR)) / SR; return (np.sin(2 * np.pi * 190 * t) * np.exp(-t * 45) + .5 * np.sin(2 * np.pi * 410 * t) * np.exp(-t * 70)) + ruis(.12, 300, 2500) * np.exp(-t * 90) * .3
def piep(): t = np.arange(int(.42 * SR)) / SR; return ruis(.42, 1500, 5200) * np.exp(-((t - .12) / .13) ** 2) * .7 + np.sin(2 * np.pi * (2300 - 900 * t) * t) * np.exp(-((t - .14) / .12) ** 2) * .3
def golven(d): t = np.arange(int(d * SR)) / SR; return ruis(d, 150, 2200) * (.45 + .3 * np.sin(2 * np.pi * .55 * t)) * np.minimum(1, np.minimum(t, d - t) / .15)
def stap(): t = np.arange(int(.09 * SR)) / SR; return ruis(.09, 80, 1100) * np.exp(-t * 55)
def zet(t, y, g):
    i = int(max(0, t) * SR); y = y[:max(0, N - i)]; fx[i:i + len(y)] += y * g
def s(k, t, g=1): f, v = SFX[k]; zet(t, np.asarray(f(), np.float32), v * .55 * g)
s('thud', C[0][6] + .05); s('ding', C[1][0] - .05, 1.3); s('buzz', C[1][0], .35); zet(C[2][4] + .2, piep(), .16); s('honk', C[2][8] + .15, .5)
for k in range(3): zet(C[3][1] + k * .24, klop(), .55)
s('sting', C[4][0] - .05, .5); s('deflate' if 'deflate' in SFX else 'whoosh', C[4][8], .3)
for k in range(5): zet(C[5][0] + k * .19, stap(), .4)
s('thud', C[6][8], 1.1); s('tick', C[6][8]); s('whoosh', C[7][0] - .05)
for k in range(6): zet(C[7][0] + k * .155, stap(), .4)
zet(C[7][3], golven(C[10][0] - C[7][3]), .1); s('splash', C[7][3], .35); s('splash', C[8][3], .5); s('pop', C[9][0]); s('sting', C[9][3] - .02, .6); s('scream' if False else 'pop', C[10][0], .8); s('rimshot', C[11][6] + .32, .55)
for k in range(9): zet(C[12][0] + k * .147, stap(), .5)
s('pop', C[13][4]); s('cash', C[13][7] + .3, .7); s('thud', C[14][0] + .1); s('pop', C[15][3], .9); s('rimshot', C[15][6] + .5, .9)
rms = lambda q: 20 * np.log10(np.sqrt((q[np.abs(st) > .02] ** 2).mean()) + 1e-9); print('stem', round(rms(st), 1), 'effecten onder de stem', round(rms(fx), 1))
m = st + fx; m /= max(1, np.abs(m).max() / .97)
with wave.open(f'{H}/out/k/mix.wav', 'wb') as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((m * 32767).astype('<i2').tobytes())
