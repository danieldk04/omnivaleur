"""music3d.py: muziek in code die niet als standaard AI-pad klinkt: echte groove (swing, timing- en velocity-variatie), akkoorden met 7e en 9e,
instrumenten met een eigen klank (FM-elektrisch piano, Karplus-Strong gitaar, bas, drums uit ruis) en een korte kamerhal. Zes sferen, per video te kiezen.

    from music3d import make_music;  mus = make_music(style, seconds, seed)   # mono float32, 44100 Hz
Stijlen: lofi (rustig verhaal), funk (opgewekt tip-video), acoustic (warm, storytime), jazz (nonchalant), tense (drama, spanning), bounce (speels, snel).
"""
import numpy as np
from scipy.signal import lfilter, butter, fftconvolve
SR = 44100
NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def hz(name):  # 'C4', 'Eb3', 'F#2'
    n = NOTE[name[0]]; o = int(name[-1]); mod = name[1:-1]
    n += 1 if mod == '#' else -1 if mod == 'b' else 0
    return 440.0 * 2 ** ((n + 12 * (o + 1) - 69) / 12)
def lp(x, fc, o=2): b, a = butter(o, min(0.99, fc / (SR / 2))); return lfilter(b, a, x)
def hp(x, fc, o=2): b, a = butter(o, fc / (SR / 2), 'high'); return lfilter(b, a, x)
def put(buf, x, t0, g=1.0):
    i = int(t0 * SR)
    if i < 0 or i >= len(buf): return
    x = x[:len(buf) - i]; buf[i:i + len(x)] += x * g

def epiano(f, d=1.4, vel=0.8):
    t = np.arange(int(d * SR)) / SR
    idx = (1.6 + 2.2 * vel) * np.exp(-t * 3.2)
    y = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t)) * np.exp(-t * 2.2)
    y += 0.25 * np.sin(2 * np.pi * f * 4 * t + 0.6 * idx * np.sin(2 * np.pi * f * 4 * t)) * np.exp(-t * 7)   # tine
    return (y * np.minimum(1, t / 0.004) * vel * 0.30).astype(np.float32)
def pluck(f, d=1.2, vel=0.8, bright=0.5, rng=None):
    n = int(SR / f); rng = rng or np.random.default_rng(1)
    burst = lp(rng.uniform(-1, 1, n), 2500 + 6000 * bright, 1)
    N = int(d * SR); a = np.zeros(n + 2); a[0] = 1; a[n] = -0.5 * 0.996; a[n + 1] = -0.5 * 0.996
    y = lfilter([1.0], a, np.concatenate([burst, np.zeros(N - n)]))
    return (y * vel * 0.9).astype(np.float32)
def bass(f, d=0.5, vel=0.8):
    t = np.arange(int(d * SR)) / SR
    y = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 9)) * np.exp(-t * 4.5) * np.minimum(1, t / 0.006)
    return (y * vel * 0.55).astype(np.float32)
def kick(vel=1.0):
    t = np.arange(int(0.32 * SR)) / SR
    return (np.sin(2 * np.pi * (48 + 110 * np.exp(-t * 28)) * t) * np.exp(-t * 11) * vel * 0.9).astype(np.float32)
def snare(rng, vel=0.8, rim=False):
    t = np.arange(int(0.22 * SR)) / SR
    n = hp(lp(rng.normal(0, 1, len(t)), 9000), 1500) * np.exp(-t * (30 if rim else 16))
    tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 28)
    return ((n * 0.6 + tone * 0.5) * vel * 0.6).astype(np.float32)
def hat(rng, vel=0.5, open_=False):
    t = np.arange(int((0.16 if open_ else 0.05) * SR)) / SR
    return (hp(rng.normal(0, 1, len(t)), 7000) * np.exp(-t * (14 if open_ else 70)) * vel * 0.28).astype(np.float32)
def shaker(rng, vel=0.5):
    t = np.arange(int(0.07 * SR)) / SR
    return (hp(rng.normal(0, 1, len(t)), 5000) * np.sin(np.pi * np.minimum(1, t / 0.07)) ** 2 * vel * 0.25).astype(np.float32)
def room(x, rng, sec=0.7, wet=0.22):
    n = int(sec * SR); ir = rng.normal(0, 1, n) * np.exp(-np.arange(n) / SR * 6.5); ir = lp(ir, 5000)
    w = fftconvolve(x, ir / np.abs(ir).sum() * 3, mode='full')[:len(x)]
    return x * (1 - wet) + w * wet

# akkoorden als noten (onderste = bas)
PROG = {
 'lofi':   [['D2', 'F3', 'A3', 'C4', 'E4'], ['G2', 'F3', 'B3', 'E4'], ['C2', 'E3', 'G3', 'B3', 'D4'], ['A1', 'E3', 'G3', 'C#4']],
 'funk':   [['E2', 'D3', 'G3', 'B3'], ['A2', 'C4', 'E4', 'G4'], ['D2', 'C3', 'F#3', 'A3'], ['G2', 'B3', 'D4', 'F4']],
 'acoustic': [['C2', 'G3', 'C4', 'E4'], ['G2', 'G3', 'B3', 'D4'], ['A2', 'A3', 'C4', 'E4'], ['F2', 'A3', 'C4', 'F4']],
 'jazz':   [['D2', 'C3', 'F3', 'A3', 'E4'], ['G2', 'F3', 'B3', 'E4'], ['C2', 'B2', 'E3', 'G3', 'D4'], ['A1', 'G3', 'C#4', 'F4']],
 'tense':  [['A1', 'E3', 'A3', 'C4'], ['A1', 'Eb3', 'A3', 'C4'], ['F1', 'C3', 'F3', 'A3'], ['E1', 'B2', 'G#3', 'D4']],
 'bounce': [['C2', 'E3', 'G3', 'C4'], ['F2', 'F3', 'A3', 'C4'], ['G2', 'D3', 'G3', 'B3'], ['C2', 'E3', 'G3', 'C4']],
}
BPM = {'lofi': 80, 'funk': 106, 'acoustic': 94, 'jazz': 96, 'tense': 100, 'bounce': 118}
SWING = {'lofi': 0.18, 'funk': 0.08, 'acoustic': 0.04, 'jazz': 0.30, 'tense': 0.0, 'bounce': 0.1}

def make_music(style, seconds, seed=1):
    rng = np.random.default_rng(seed); N = int((seconds + 1.0) * SR); out = np.zeros(N, np.float32)
    bpm = BPM[style]; beat = 60 / bpm; sw = SWING[style]; prog = PROG[style]
    def at(step, k=0.0):  # tijd van een zestiende-stap, met swing op de oneven stappen en menselijke afwijking
        t = step * beat / 4; t += (beat / 4) * sw if step % 2 else 0
        return t + rng.normal(0, 0.006) + k
    chords = np.zeros(N, np.float32); drums = np.zeros(N, np.float32); bs = np.zeros(N, np.float32)
    bar_len = 16; nbars = int(seconds / (beat * 4)) + 2
    for bar in range(nbars):
        ch = prog[bar % 4]; base = bar * bar_len
        # akkoorden
        if style in ('lofi', 'jazz'):
            hits = [0, 6, 10] if style == 'lofi' else [0, 5, 8, 14]
            for h in hits:
                for k, nme in enumerate(ch[1:]): put(chords, epiano(hz(nme), 1.5, 0.55 + 0.25 * rng.random()), at(base + h, 0.012 * k), 0.8)
        elif style == 'funk':
            for h in [2, 3, 6, 10, 11, 14]:
                for nme in ch[1:]: put(chords, pluck(hz(nme) * 2, 0.25, 0.7 + 0.2 * rng.random(), 0.85, rng), at(base + h), 0.5)
        elif style == 'acoustic':
            order = [1, 2, 3, 2, 1, 2, 3, 2] if len(ch) > 3 else [1, 2, 1, 2, 1, 2, 1, 2]
            for j in range(8):
                nme = ch[order[j % len(order)] % len(ch) or 1]; put(chords, pluck(hz(nme) * (2 if j % 4 == 3 else 1), 0.9, 0.5 + 0.3 * rng.random(), 0.45, rng), at(base + 2 * j), 0.8)
        elif style == 'tense':
            for h in [0, 8]:
                for nme in ch[1:3]: put(chords, pluck(hz(nme), 0.6, 0.5, 0.2, rng), at(base + h), 0.5)
            for h in range(0, 16, 2): put(drums, kick(0.35 + 0.1 * (h % 8 == 0)), at(base + h), 0.8)
        else:  # bounce
            for h in [0, 4, 8, 12]:
                for nme in ch[1:]: put(chords, epiano(hz(nme) * 2, 0.35, 0.6), at(base + h), 0.6)
        # bas
        root = hz(ch[0]); fifth = root * 1.5
        pats = {'lofi': [(0, root, .8), (7, root, .5), (10, fifth, .6)], 'jazz': [(0, root, .8), (4, fifth, .6), (8, root * 1.122, .6), (12, fifth, .6)],
                'funk': [(0, root, .9), (3, root, .6), (6, root * 2, .6), (10, root, .8), (14, fifth, .6)], 'acoustic': [(0, root, .7), (8, fifth, .6)],
                'tense': [(0, root, .8)], 'bounce': [(0, root, .8), (4, root, .6), (8, fifth, .7), (12, root, .6)]}[style]
        for h, f, v in pats: put(bs, bass(f * (1 if style != 'funk' else 1), 0.45, v * (0.8 + 0.2 * rng.random())), at(base + h), 1.0)
        # drums
        for h in range(16):
            v = 0.7 + 0.3 * rng.random(); tt = at(base + h)
            if style == 'lofi':
                if h in (0, 10): put(drums, kick(0.9 * v), tt)
                if h in (4, 12): put(drums, snare(rng, 0.7 * v), tt)
                if h % 2 == 0: put(drums, hat(rng, 0.5 * v), tt)
            elif style == 'jazz':
                if h % 4 == 0: put(drums, kick(0.35), tt)
                if h in (4, 12): put(drums, snare(rng, 0.3 * v, True), tt)
                if h % 4 in (0, 3) or h % 4 == 2: put(drums, hat(rng, 0.35 * v), tt)
            elif style == 'funk':
                if h in (0, 7, 10): put(drums, kick(v), tt)
                if h in (4, 12): put(drums, snare(rng, v), tt)
                if h % 2 == 0 or h in (3, 15): put(drums, hat(rng, 0.5 * v, h == 14), tt)
            elif style == 'acoustic':
                if h in (0, 8): put(drums, kick(0.5 * v), tt)
                if h in (4, 12): put(drums, snare(rng, 0.4 * v, True), tt)
                if h % 2 == 0: put(drums, shaker(rng, v), tt)
            elif style == 'bounce':
                if h % 4 == 0: put(drums, kick(v), tt)
                if h in (4, 12): put(drums, snare(rng, v), tt)
                put(drums, hat(rng, 0.4 * v), tt)
    chords = room(chords, rng); chords = lp(chords, 6500)
    mix = chords * 1.0 + bs * 0.9 + drums * (0.7 if style != 'tense' else 0.9)
    if style == 'lofi':  # vinyl, wow en warm filter
        crack = np.zeros(N, np.float32)
        for _ in range(int(seconds * 6)): put(crack, (rng.normal(0, 1, 60) * np.exp(-np.arange(60) / 8)).astype(np.float32), rng.random() * seconds, 0.05)
        mix = lp(mix, 4200) + crack + lp(rng.normal(0, 0.004, N), 900)
    return (mix / (np.abs(mix).max() + 1e-6) * 0.8).astype(np.float32)

if __name__ == '__main__':
    import sys, wave
    st = sys.argv[1]; x = make_music(st, 20)
    with wave.open(f'/tmp/music_{st}.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
    print('klaar', st)
