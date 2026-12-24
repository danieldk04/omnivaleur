"""geluid.py [kast|bank|mok]: stem plus geluidseffecten op de woordtijden -> ~/shorts-3d/out/k/mix-<naam>.wav (geen muziek, zoals de voorbeelden)."""
import json, os, sys, wave, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'poly3d')); from build import SFX
NM = sys.argv[1] if len(sys.argv) > 1 else 'kast'; H = os.path.expanduser('~/shorts-3d'); T = json.load(open(f'{H}/src/videos/kast/tijd{"" if NM == "kast" else "-" + NM}.json')); C = T['cues']; SR = 48000; N = int(T['total'] / 30 * SR); rng = np.random.default_rng(3)
w = wave.open(f'{H}/reseller-short/voice/nl-{NM}-kort.wav'); st = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32768; st = np.pad(st, (0, max(0, N - len(st))))[:N]; fx = np.zeros(N, np.float32)
def ruis(d, lo, hi):
    n = int(d * SR); X = np.fft.rfft(rng.normal(0, 1, n)); f = np.fft.rfftfreq(n, 1 / SR); X[(f < lo) | (f > hi)] = 0; y = np.fft.irfft(X, n); return y / np.abs(y).max()
def klop(): t = np.arange(int(.12 * SR)) / SR; return (np.sin(2 * np.pi * 190 * t) * np.exp(-t * 45) + .5 * np.sin(2 * np.pi * 410 * t) * np.exp(-t * 70)) + ruis(.12, 300, 2500) * np.exp(-t * 90) * .3
def piep(): t = np.arange(int(.42 * SR)) / SR; return ruis(.42, 1500, 5200) * np.exp(-((t - .12) / .13) ** 2) * .7 + np.sin(2 * np.pi * (2300 - 900 * t) * t) * np.exp(-((t - .14) / .12) ** 2) * .3
def golven(d): t = np.arange(int(d * SR)) / SR; return ruis(d, 150, 2200) * (.45 + .3 * np.sin(2 * np.pi * .55 * t)) * np.minimum(1, np.minimum(t, d - t) / .15)
def stap(): t = np.arange(int(.09 * SR)) / SR; return ruis(.09, 80, 1100) * np.exp(-t * 55)
def zet(t, y, g):
    i = int(max(0, t) * SR); y = y[:max(0, N - i)]; fx[i:i + len(y)] += y * g
def s(k, t, g=1): f, v = SFX[k]; zet(t, np.asarray(f(), np.float32), v * .55 * g)
def tik(): t = np.arange(int(.05 * SR)) / SR; return ruis(.05, 1800, 6000) * np.exp(-t * 130)
def fluit(): t = np.arange(int(.32 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(2700 + 700 * np.sin(2 * np.pi * 15 * t)) / SR) * np.exp(-((t - .13) / .09) ** 2)
def belletje():
    t = np.arange(int(.7 * SR)) / SR; y = np.zeros(len(t))
    for d in (0, .13): u = np.maximum(0, t - d); y += (t >= d) * np.sin(2 * np.pi * 2350 * u) * np.exp(-u * 9) + (t >= d) * .5 * np.sin(2 * np.pi * 3710 * u) * np.exp(-u * 12)
    return y / 1.6
def dreun(d=.9): t = np.arange(int(d * SR)) / SR; return ruis(d, 25, 420) * np.exp(-t * 4.5) + .5 * ruis(d, 400, 3500) * np.exp(-t * 9)
def motor(d): t = np.arange(int(d * SR)) / SR; return (ruis(d, 40, 260) * (.7 + .3 * np.sin(2 * np.pi * 14 * t))) * np.minimum(1, np.minimum(t, d - t) / .1)
def tape(): t = np.arange(int(.55 * SR)) / SR; return ruis(.55, 900, 7000) * (.5 + .5 * np.sign(np.sin(2 * np.pi * (38 + 40 * t) * t))) * np.minimum(1, t / .04) * np.minimum(1, (.55 - t) / .08)
def kast():
    s('thud', C[0][6] + .05); s('ding', C[1][0] - .05, 1.3); s('buzz', C[1][0], .35); zet(C[2][4] + .2, piep(), .16); s('honk', C[2][8] + .15, .5)
    for k in range(3): zet(C[3][1] + k * .24, klop(), .55)
    s('sting', C[4][0] - .05, .5); s('deflate', C[4][8], .3)
    for k in range(5): zet(C[5][0] + k * .19, stap(), .4)
    s('thud', C[6][8], 1.1); s('tick', C[6][8]); s('whoosh', C[7][0] - .05)
    for k in range(6): zet(C[7][0] + k * .155, stap(), .4)
    zet(C[7][3], golven(C[10][0] - C[7][3]), .1); s('splash', C[7][3], .35); s('splash', C[8][3], .5); s('pop', C[9][0]); s('sting', C[9][3] - .02, .6); s('pop', C[10][0], .8); s('rimshot', C[11][6] + .32, .55)
    for k in range(9): zet(C[12][0] + k * .147, stap(), .5)
    s('pop', C[13][4]); s('cash', C[13][7] + .3, .7); s('thud', C[14][0] + .1); s('pop', C[15][3], .9); s('rimshot', C[15][6] + .5, .9)
def bank():
    s('thud', .12, .5); s('ding', C[0][4] - .04, 1.1); s('buzz', C[0][4], .3)
    for k in range(4): zet(C[1][0] + k * .16, tik(), .5)
    s('ding', C[1][1] + .05, .6); s('whoosh', C[1][2], .5)
    for k in range(4): zet(C[2][0] + k * .1, tik(), .5)
    for i, k in ((2, 2), (4, 3), (9, 3)): s('ding', C[i][k] - .04, 1.1); zet(C[i][k], golven(C[i + 1][0] - C[i][k] - .05), .07); s('pop', C[i][k + 1] - .08, .7)
    zet(C[4][0], ruis(.65, 250, 1100) * np.hanning(int(.65 * SR)), .2); s('honk', C[4][7] + .1, .45); s('inflate', C[5][0], .7)
    for t in (C[6][0] + .15, C[6][4], C[8][1], C[12][9] + 1.75): zet(t, fluit(), .16)
    s('thud', C[7][0] + .1, .8); s('tada', C[7][5], .45); s('cash', C[7][9], .55); s('thud', C[8][3] + .1, 1); s('whoosh', C[9][0], .8)
    zet(C[10][0] - .02, belletje(), .3); zet(C[10][2], belletje(), .25); s('whoosh', C[10][3] - .05); s('splash', C[10][3] + .3, .5); s('sting', C[12][3], .5); s('deflate', C[12][9] + .15, .5); s('rimshot', C[12][9] + .75, .8)
def mok():
    s('pop', .1, .6); s('thud', C[0][4] + .06, .6); s('cash', C[0][5], .5)
    for k in range(9): zet(C[1][0] + k * .1, tik(), .3)
    s('ding', C[1][3] - .06, 1.1); s('buzz', C[1][3], .3)
    for k in range(6): zet(C[2][0] + k * .24, stap(), .45)
    s('pop', C[2][4], .8); s('inflate', C[2][6] - .05, .7)
    for k, g in ((0, .8), (2, 1.1), (5, 1.4)): s('thud', C[3][k] + .05, g)
    for k in range(3): zet(C[4][0] + k * .4, klop(), .4)
    zet(C[4][7], motor(1.4), .3); s('whoosh', C[4][7], .5); zet(C[5][0], golven(.65), .12); s('honk', C[5][0] + .02, .55); zet(C[6][0], motor(1.05), .35)
    for k in range(5): zet(C[6][0] + k * .24, stap(), .6)
    s('thud', C[7][0] + .15, 1.3); s('tada', C[7][4], .55); zet(C[8][1], tape(), .2); zet(C[8][5] - .05, tape(), .24)
    for k in range(3): zet(C[9][0] + k * .16, tik(), .7)
    s('crash', C[9][1], .4); zet(C[9][2] - .02, ruis(.4, 700, 4200) * (.5 + .5 * np.sin(2 * np.pi * 9 * np.arange(int(.4 * SR)) / SR)), .16); s('crash', C[9][3], .4)
    s('whoosh', C[10][3], .9); zet(C[11][0] - .08, dreun(), .75); s('crash', C[11][0], .6); s('splat' if 'splat' in SFX else 'thud', C[11][0] + .45, .5); s('sting', C[12][2] - .05, .6); s('pop', C[12][3] + 1.75, 1.0); s('rimshot', C[12][3] + 2.0, .7)
{'kast': kast, 'bank': bank, 'mok': mok}[NM]()
rms = lambda q: 20 * np.log10(np.sqrt((q[np.abs(st) > .02] ** 2).mean()) + 1e-9); print('stem', round(rms(st), 1), 'effecten onder de stem', round(rms(fx), 1))
m = st + fx; m /= max(1, np.abs(m).max() / .97)
with wave.open(f'{H}/out/k/mix-{NM}.wav', 'wb') as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((m * 32767).astype('<i2').tobytes())
