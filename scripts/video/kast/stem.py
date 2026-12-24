"""stem.py [kast|bank|mok]: haalt stiltes uit voice/nl-<naam>.wav en schrijft de woordtijden (src/videos/kast/tijd-<naam>.json; kast: tijd.json)."""
import json, os, sys, wave, numpy as np
N = sys.argv[1] if len(sys.argv) > 1 else 'kast'
H = os.path.expanduser('~/shorts-3d'); V = f'{H}/reseller-short/voice/nl-{N}'; SR = 48000; MAXP = 0.34   # langste stilte; 0.18 vond Daniel te gehaast (24-12-2026)
here = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(f'{here}/../reseller3d/scripts.json'))[f'nl-{N}']['lines']
w = wave.open(V + '.wav'); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32768; W = json.load(open(V + '.words.json'))
h = SR // 100; r = np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)); stil = r < max(.006, .05 * np.percentile(r, 95)); keep = np.ones(len(r), bool); i = 0
while i < len(r):
    j = i
    while j < len(r) and stil[j] == stil[i]: j += 1
    m = int(MAXP * 100)
    if stil[i] and j - i > m: keep[i + m // 2:j - (m - m // 2)] = False
    i = j
nieuw = np.concatenate([[0], np.cumsum(keep)]) / 100; f = lambda t: float(np.interp(t, np.arange(len(nieuw)) / 100, nieuw))
y = x[:len(r) * h].reshape(-1, h)[keep].ravel(); y *= .12 / np.sqrt((y[np.abs(y) > .01] ** 2).mean())
for q in W: q['s'], q['e'] = round(f(q['s']), 3), round(f(q['e']), 3)
for q, v in zip(W, W[1:]): q['e'] = round(min(q['e'], v['s'] - .05), 3)   # nooit twee woorden tegelijk geel
C = []; n = 0
for l in L: k = len(l.split()); C.append([q['s'] for q in W[n:n + k]]); n += k
T = len(y) / SR; tot = W[-1]['e'] + 2.3
with wave.open(f'{H}/reseller-short/voice/nl-{N}-kort.wav', 'wb') as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes())
json.dump({'words': W, 'cues': C, 'total': round(tot * 30)}, open(f'{H}/src/videos/kast/tijd{"" if N == "kast" else "-" + N}.json', 'w'))
print(N, 'woorden per seconde', round(len(W) / W[-1]['e'], 2), '(doel 2,8 tot 3,4)'); print('was', round(len(x) / SR, 1), 'nu', round(T, 1), 'video', round(tot, 1)); print(' '.join(f"{q['w']}@{q['s']:.1f}" for q in W))
