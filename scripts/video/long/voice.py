"""voice.py <naam> [kokoro|elevenlabs]: voice-over per alinea; alle tijden in de video volgen hieruit, dus van stem wisselen mag altijd.
Draai met ~/claude-animation-skills/kit/.venv/bin/python. Bestaande takes blijven staan (map ~/shorts-3d/long-takes).
Schrijft ~/shorts-3d/public/long/<naam>.wav en ~/shorts-3d/src/videos/long/<naam>.json (woorden en alineatijden)."""
import json, os, sys, re, base64, urllib.request, subprocess, hashlib, difflib, numpy as np, soundfile as sf
from concurrent.futures import ThreadPoolExecutor
n = sys.argv[1]; eng = sys.argv[2] if len(sys.argv) > 2 else 'kokoro'
here = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(f'{here}/{n}.json')); SH = os.path.expanduser('~/shorts-3d'); KIT = os.path.expanduser('~/claude-animation-skills/kit')
T = f'{SH}/long-takes/{n}'; [os.makedirs(d, exist_ok=True) for d in (T, f'{SH}/public/long', f'{SH}/src/videos/long')]
SR = 48000; GAP, GAP_CH = 0.3, 0.8; SAY = S.get('say', {})
h = lambda s: hashlib.md5(s.encode()).hexdigest()[:8]
def spoken(t):
    for a, b in SAY.items(): t = t.replace(a, b)
    return t
if eng == 'elevenlabs':
    key = open(os.path.expanduser('~/.omnivaleur/elevenlabs-sleutel.txt')).read().strip(); path = lambda i, t: f"{T}/{i}-{h(S['voice'] + t)}.mp3"
    def take(l):
        i, t = l; p = path(i, t)
        if os.path.exists(p): return 0
        body = json.dumps({"text": t, "model_id": "eleven_v3", "voice_settings": {"stability": .5, "similarity_boost": .8, "use_speaker_boost": True}}).encode()
        try: d = urllib.request.urlopen(urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{S['voice']}?output_format=mp3_44100_128", data=body, headers={"xi-api-key": key, "content-type": "application/json"}), timeout=120).read()
        except urllib.error.HTTPError as e: sys.exit(f'{i} {e.code} {e.read()[:200]}')   # stopt meteen, zodat een leeg tegoed niet half opgaat
        open(p, 'wb').write(d); return len(t)
    with ThreadPoolExecutor(2) as ex: print('tekens gebruikt', sum(ex.map(take, S['lines']))); tempo = 1.06
else:
    from kokoro_onnx import Kokoro
    V, SP = S.get('kokoro', 'am_michael'), S.get('speed', 1.08); path = lambda i, t: f"{T}/{i}-{h(V + str(SP) + spoken(t))}.wav"; tempo = 1.0; k = None
    for i, t in S['lines']:
        if os.path.exists(path(i, t)): continue
        k = k or Kokoro(f'{KIT}/models/kokoro-v1.0.onnx', f'{KIT}/models/voices-v1.0.bin'); out = []
        for q in re.split(r'(?<=[.!?])\s+', spoken(t)):
            y, sr = k.create(q, voice=V, speed=SP, lang='en-us'); nz = np.where(np.abs(y) > .008)[0]; y = y[max(0, nz[0] - 480):nz[-1] + 1400]
            out += [y, np.zeros(int(sr * (.13 if len(q) < 14 else .24)), y.dtype)]
        sf.write(path(i, t), np.concatenate(out[:-1]), sr)
load = lambda p, sr: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-af', f'atempo={tempo}', '-f', 'f32le', '-ac', '1', '-ar', str(sr), '-'], capture_output=True, check=True).stdout, np.float32)
sys.path.insert(0, KIT); import words as W
rec = W.recognizer(); W.recognizer = lambda: rec     # model een keer laden
t = 0.35; parts, words, segs, prev = [], [], [], None
for i, txt in S['lines']:
    ch = i.rstrip('0123456789'); t += 0 if not prev else GAP_CH if ch != prev else GAP; prev = ch
    x = load(path(i, txt), SR).copy(); x[-1200:] *= np.linspace(1, 0, 1200); x *= 0.09 / np.sqrt(np.mean(x[np.abs(x) > .01] ** 2)); d = len(x) / SR
    heard = W.recognise(np.concatenate([np.zeros(3200, np.float32), load(path(i, txt), 16000)])); al = W.follow_script([[w, max(0, s - .2)] for w, s in heard], txt)
    a, b = re.sub('[^a-z0-9 ]', '', txt.lower()).split(), re.sub('[^a-z0-9 ]', '', ' '.join(w for w, _ in heard).lower()).split()
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, a, b, False).get_opcodes():
        if op != 'equal': print('  gehoord anders', i, a[a0:a1], '->', b[b0:b1])
    for j, (w, s) in enumerate(al): words.append({'w': w, 's': round(t + s, 3), 'e': round(t + (al[j + 1][1] if j + 1 < len(al) else d), 3), 'l': i})
    segs.append({'id': i, 's': round(t, 3), 'e': round(t + d, 3)}); parts.append((t, x)); t += d
tot = t + 6; out = np.zeros(int(tot * SR), np.float32)
for s, x in parts: out[int(s * SR):int(s * SR) + len(x)] += x
sf.write(f'{SH}/public/long/{n}.wav', np.clip(out, -1, 1), SR); json.dump({'total': round(tot * 30), 'segs': segs, 'words': words}, open(f'{SH}/src/videos/long/{n}.json', 'w'))
print('duur', round(tot, 1), 's'); print(' | '.join(f"{s['id']} {s['s']:.1f}+{s['e'] - s['s']:.1f}" for s in segs))
