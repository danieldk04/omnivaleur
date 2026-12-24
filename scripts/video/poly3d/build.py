"""build.py <video> [--no-tts]: stem per personage (ElevenLabs v3), tijdlijn, spec voor Remotion, audio-mix.
Schrijft ~/shorts-3d/src/videos/poly/specs/<video>.json en ~/shorts-3d/out/p/<video>-mix.wav. Render en mux: render.sh <video>."""
from types import SimpleNamespace as NS
import json, os, sys, base64, urllib.request, hashlib, subprocess, wave
import numpy as np
from scipy.signal import butter, lfilter
HERE = os.path.dirname(os.path.abspath(__file__)); SH = os.path.expanduser('~/shorts-3d'); POLY = f'{SH}/src/videos/poly'
VO = f'{SH}/poly-voice'; OUT = f'{SH}/out/p'; MUZ = f'{SH}/reseller-short/music'
for d in (VO, OUT, f'{POLY}/specs'): os.makedirs(d, exist_ok=True)
KEY = open(os.path.expanduser('~/.omnivaleur/elevenlabs-sleutel.txt')).read().strip()
FPS, SR = 30, 48000
VOICES = {'jay': 'TxGEqnHWrfWFTfGW9XjX', 'dex': 'nPczCjzI2devNBz1zQrb', 'buyer1': 'cgSgspJ2msm6clMCkdW9', 'buyer2': 'TX3LPaxmHKxFdv7VOQHJ',
          'narr': 'JBFqnCBsd6RMkjVDRZzb', 'mail': 'iP95p4xoKVk53GoZ742B', 'mina': 'XrExE9yKIg1WjnnlVkGX', 'robot': 'iP95p4xoKVk53GoZ742B', 'goose': 'IKne3meq5aSn9XLyUdCD',
          'sarah': 'EXAVITQu4vr4xnSDxMaL', 'laura': 'FGY2WhTYpPnrIDTdsKH5', 'alice': 'Xb7hH8MSUJpSbSDYk0k2', 'lily': 'pFZP5JQG7iQjIQuC4Bku', 'daniel': 'onwK4e9ZLuTAKqWW03F9', 'bill': 'pqHfZKP75CvOlQylNhV4', 'callum': 'N2lVS1w4EtoT3dr4eOWO', 'river': 'SAz9YHcvj6GT2YYXdXww', 'will': 'bIHbv24MWmeRgasZH58o', 'eric': 'cjVigY5qzO86Huf0OWal', 'charlie': 'IKne3meq5aSn9XLyUdCD', 'adam': 'pNInz6obpgDQGcFmaJgB'}

def tts_gemini(text, voice):
    """Noodstem zonder ElevenLabs (24-12-2026): Gemini-stem + woordtijden met faster-whisper. Zelfde vorm als het ElevenLabs-antwoord."""
    import re, wave, io, difflib
    h = hashlib.sha1(('gem' + voice + text).encode()).hexdigest()[:16]; p = f'{VO}/{h}.json'
    if os.path.exists(p): return json.load(open(p))
    key = re.sub(r'^[A-Za-z_]*=', '', open(os.path.expanduser('~/.omnivaleur/gemini-gratis.txt')).read().strip())
    schoon = re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', ' ', text)).strip()
    stijl = ("Vertel dit in het Nederlands als een droge, snelle, grappige verteller die een anekdote aan een vriend vertelt. Natuurlijk, spreektaal, "
             "kleine pauzes, geen reclametoon, steeds erger en sneller naarmate het verhaal escaleert. Lees alleen de tekst na de dubbele punt voor.\n\n")
    body = json.dumps({"contents": [{"parts": [{"text": stijl + schoon}]}], "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}).encode()
    d = None
    for m in ('gemini-3.8-flash-tts', 'gemini-3.8-flash-lite-tts'):
        try: d = json.load(urllib.request.urlopen(urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent', data=body, headers={'x-goog-api-key': key, 'content-type': 'application/json'}), timeout=280)); break
        except urllib.error.HTTPError as e: print('gemini', m, e.code, e.read()[:200])
    if d is None: raise SystemExit('Gemini-stem mislukt')
    pcm = base64.b64decode(d['candidates'][0]['content']['parts'][0]['inlineData']['data'])
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
    tmp = f'{VO}/_g.wav'; open(tmp, 'wb').write(buf.getvalue())
    from faster_whisper import WhisperModel
    segs, _ = WhisperModel('small', compute_type='int8').transcribe(tmp, language='nl', word_timestamps=True, initial_prompt=schoon)
    heard = [(w.word.strip(), w.start, w.end) for sg in segs for w in sg.words if w.word.strip()]
    nz = lambda x: re.sub(r'[^a-z0-9]', '', x.lower())
    sw = schoon.split(); a = [nz(x) for x in sw]; b = [nz(x[0]) for x in heard]
    tm = [None] * len(sw)
    for blk in difflib.SequenceMatcher(None, a, b, False).get_matching_blocks():
        for k in range(blk.size): tm[blk.a + k] = (heard[blk.b + k][1], heard[blk.b + k][2])
    print('gemini woorden herkend', sum(t is not None for t in tm), 'van', len(sw))
    i = 0
    while i < len(tm):   # ontbrekende woorden: gelijk verdelen tussen de buren
        if tm[i] is None:
            j = i
            while j < len(tm) and tm[j] is None: j += 1
            lo = tm[i - 1][1] if i else 0.0; hi = tm[j][0] if j < len(tm) else len(pcm) / 2 / 24000
            for k in range(i, j): tm[k] = (lo + (hi - lo) * (k - i) / (j - i), lo + (hi - lo) * (k - i + 1) / (j - i))
            i = j
        else: i += 1
    ch, st, en = [], [], []; wi = -1; intag = False; prev_space = True
    for c in text:
        if c == '[': intag = True
        if intag or c.isspace(): ch.append(c); st.append(tm[min(wi + 1, len(tm) - 1)][0]); en.append(st[-1]); prev_space = True or c.isspace()
        else:
            if prev_space: wi += 1
            prev_space = False; ch.append(c); st.append(tm[wi][0]); en.append(tm[wi][1])
        if c == ']': intag = False
        if c.isspace(): prev_space = True
    r = {'audio_base64': base64.b64encode(buf.getvalue()).decode(), 'alignment': {'characters': ch, 'character_start_times_seconds': st, 'character_end_times_seconds': en}}
    json.dump(r, open(p, 'w')); return r

def tts(who, text, lang=None, stab=None):
    if os.environ.get('GEMINI_VOICE'): return tts_gemini(text, os.environ['GEMINI_VOICE'])
    h = hashlib.sha1((VOICES[who] + text + (lang or '') + ('' if stab is None else str(stab))).encode()).hexdigest()[:16]; p = f'{VO}/{h}.json'
    if os.path.exists(p): return json.load(open(p))
    body = json.dumps({'text': text, 'model_id': 'eleven_v3', 'voice_settings': {'stability': .4 if stab is None else stab, 'similarity_boost': .75, 'style': .45, 'use_speaker_boost': True}, **({'language_code': lang} if lang else {})}).encode()
    req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOICES[who]}/with-timestamps?output_format=mp3_44100_128', data=body, headers={'xi-api-key': KEY, 'content-type': 'application/json'})
    r = json.loads(urllib.request.urlopen(req, timeout=180).read()); json.dump(r, open(p, 'w')); return r

def decode(r, tempo, robot=False):
    tmp = f'{VO}/_t.mp3'; open(tmp, 'wb').write(base64.b64decode(r['audio_base64']))
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', tmp, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, dtype=np.float32)
    nz = np.where(np.abs(x) > .01)[0]; lo = max(0, nz[0] - int(.03 * SR)); hi = min(len(x), nz[-1] + int(.1 * SR)); x = x[lo:hi]; trim = lo / SR
    if tempo != 1.0: x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={tempo}', '-f', 'f32le', '-'], input=x.tobytes(), capture_output=True, check=True).stdout, dtype=np.float32)
    if robot: x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'aecho=0.8:0.7:8:0.6,tremolo=f=40:d=0.5,highpass=f=300', '-f', 'f32le', '-'], input=x.tobytes(), capture_output=True, check=True).stdout, dtype=np.float32)
    al = r['alignment']; words = []; cur = ''; s0 = 0; pe = 0; intag = False
    for c, s, e in zip(al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']):
        if c == '[': intag = True; continue
        if c == ']': intag = False; continue
        if intag: continue
        if c.isspace():
            if cur: words.append((cur, (s0 - trim) / tempo, (pe - trim) / tempo)); cur = ''
            continue
        if not cur: s0 = s
        cur += c; pe = e
    if cur: words.append((cur, (s0 - trim) / tempo, (pe - trim) / tempo))
    return x, words

def envelope(x):
    n = int(len(x) / SR * FPS) + 1; w = SR // FPS; e = np.array([np.sqrt(np.mean(x[i * w:(i + 1) * w] ** 2)) if len(x[i * w:(i + 1) * w]) else 0 for i in range(n)])
    e = e / (np.percentile(e, 95) + 1e-6); e = np.clip(e, 0, 1); k = np.array([.25, .5, .25]); e = np.convolve(e, k, 'same')
    return [round(float(v), 2) for v in e]

class S:  # spec builder voor de regisseur
    def __init__(s): s.chars = []; s.props = []; s.shots = []; s.sfx = []; s.hook = None; s.end = None; s.texts = []; s.phones = []; s.bg = {'room': '#cdbfa6', 'street': '#bfe0f5', 'shop': '#cdbfa6', 'post': '#cdbfa6', 'warehouse': '#9a9ea4', 'call': '#cdbfa6', 'moon': '#05060f', 'park': '#bfe0f5', 'church': '#cdbfa6'}
    def char(s, id, look, x, z, ry, set='room', voice=None): s.chars.append(dict(id=id, look=look, x=x, z=z, ry=ry, set=set, tracks=[], **({'voice': voice} if voice else {}))); return id
    def text(s, t, a, b, **kw): s.texts.append(dict(text=t, s=round(a, 3), e=round(b, 3), **kw))
    def prop(s, id, kind, pos, set='room', color=None, scale=1): s.props.append(dict(id=id, kind=kind, color=color, pos=list(pos), scale=scale, set=set, tracks=[])); return id
    def tr(s, id, k, t0, t1, **kw):
        for o in s.chars + s.props:
            if o['id'] == id: o['tracks'].append(dict(t0=round(t0, 3), t1=round(t1, 3), k=k, **kw)); return
        raise KeyError(id)
    def shot(s, a, b, set, frm, to=None, shake=None): s.shots.append(dict(a=round(a, 3), b=round(b, 3), set=set, **{'from': frm}, **({'to': to} if to else {}), **({'shake': shake} if shake else {})))
    def fx(s, t, kind, g=1.0): s.sfx.append((round(t, 3), kind, g))

OFFS = {'room': 0, 'street': 60, 'shop': 120, 'post': 180, 'warehouse': 240, 'call': 300, 'moon': 360, 'park': 420, 'church': 480}
def cam(pos, look, fov): return dict(pos=list(pos), look=list(look), fov=fov)

# ---- geluid ----
rng = np.random.default_rng(7)
def _env(d, a=0.004, r=0.5): t = np.arange(int(d * SR)) / SR; return np.minimum(1, t / a) * np.exp(-t / r * 4)
def _lp(x, fc): b, a = butter(2, fc / (SR / 2)); return lfilter(b, a, x)
def _bp(x, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)
def s_whoosh(d=0.3):
    t = np.arange(int(d * SR)) / SR; x = rng.normal(0, 1, len(t)); y = _bp(x, 400, 5000); return y * np.sin(np.pi * t / d) ** 1.5 * 0.5
def s_pop():
    t = np.arange(int(0.12 * SR)) / SR; return np.sin(2 * np.pi * (180 + 520 * np.exp(-t * 40)) * t) * np.exp(-t * 30)
def s_bigpop():
    t = np.arange(int(0.5 * SR)) / SR; return (np.sin(2 * np.pi * (90 + 300 * np.exp(-t * 30)) * t) * np.exp(-t * 9) + _lp(rng.normal(0, 1, len(t)), 3000) * np.exp(-t * 25) * 0.9) * 0.9
def s_thud():
    t = np.arange(int(0.45 * SR)) / SR; return np.sin(2 * np.pi * (45 + 70 * np.exp(-t * 18)) * t) * np.exp(-t * 7) + _lp(rng.normal(0, 1, len(t)), 1800) * np.exp(-t * 40) * 0.6
def s_ding():
    t = np.arange(int(0.9 * SR)) / SR; return (np.sin(2 * np.pi * 1318.5 * t) + 0.6 * np.sin(2 * np.pi * 1976 * t)) * np.exp(-t * 5) * 0.5
def s_doorbell():
    t = np.arange(int(1.4 * SR)) / SR; a = (np.sin(2 * np.pi * 783.99 * t) + .4 * np.sin(2 * np.pi * 1567 * t)) * np.exp(-t * 4)
    t2 = np.clip(t - 0.55, 0, None); b = (np.sin(2 * np.pi * 622.25 * t2) + .4 * np.sin(2 * np.pi * 1244 * t2)) * np.exp(-t2 * 3.5) * (t >= 0.55); return (a + b) * 0.45
def s_boing():
    t = np.arange(int(0.5 * SR)) / SR; f = 220 + 160 * np.sin(2 * np.pi * 7 * t) * np.exp(-t * 5) + 120 * np.exp(-t * 6); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) * 0.6
def s_inflate(d=2.2):
    t = np.arange(int(d * SR)) / SR; f = 180 + 700 * (t / d) ** 1.5; sq = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.35 * (1 + 0.3 * np.sin(2 * np.pi * 9 * t)); n = _bp(rng.normal(0, 1, len(t)), 800, 3000) * 0.25; return (sq + n) * np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.15)
def s_deflate(d=1.4):
    t = np.arange(int(d * SR)) / SR; f = 1100 - 800 * (t / d); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 * (1 + 0.4 * np.sin(2 * np.pi * 25 * t)); return (y + _bp(rng.normal(0, 1, len(t)), 1000, 5000) * 0.25) * np.exp(-t * 1.2)
def s_buzz():
    t = np.arange(int(0.5 * SR)) / SR; return np.sign(np.sin(2 * np.pi * 70 * t)) * 0.25 * ((t % 0.25) < 0.18) + _lp(rng.normal(0, 1, len(t)), 500) * 0.15
def s_sting():
    t = np.arange(int(0.7 * SR)) / SR; return (np.sin(2 * np.pi * 220 * t) + np.sin(2 * np.pi * 233 * t) + 0.5 * np.sin(2 * np.pi * 440 * t)) * np.exp(-t * 4) * 0.35
def s_tick():
    t = np.arange(int(0.05 * SR)) / SR; return _lp(rng.normal(0, 1, len(t)), 6000) * np.exp(-t * 90) * 0.4
def s_step():
    t = np.arange(int(0.12 * SR)) / SR; return _lp(rng.normal(0, 1, len(t)), 900) * np.exp(-t * 35) * 0.5
def s_tada():
    out = np.zeros(int(1.0 * SR))
    for i, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
        t = np.arange(int(0.6 * SR)) / SR; y = np.sin(2 * np.pi * f * t) * np.exp(-t * 4) * 0.3; o = int(i * 0.09 * SR); out[o:o + len(y)] += y[:len(out) - o]
    return out
def s_honk():
    t = np.arange(int(0.5 * SR)) / SR; return (np.sign(np.sin(2 * np.pi * 330 * t)) + np.sign(np.sin(2 * np.pi * 415 * t))) * 0.18 * np.minimum(1, (0.5 - t) / 0.05)
def s_crash():
    t = np.arange(int(0.9 * SR)) / SR; return _bp(rng.normal(0, 1, len(t)), 300, 6000) * np.exp(-t * 6) * 0.9 + np.sin(2 * np.pi * 70 * t) * np.exp(-t * 10) * 0.6
def s_cash():
    t = np.arange(int(0.8 * SR)) / SR; return (np.sin(2 * np.pi * 2093 * t) + 0.7 * np.sin(2 * np.pi * 3136 * t)) * np.exp(-t * 6) * 0.3 * (1 + (t > 0.12))
def s_splash():
    t = np.arange(int(0.7 * SR)) / SR; return _bp(rng.normal(0, 1, len(t)), 500, 4500) * np.exp(-t * 6) * 0.7
def s_scream():
    t = np.arange(int(1.0 * SR)) / SR; f = 600 + 500 * np.sin(2 * np.pi * 6 * t) * (t < 0.8) + 400 * t; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.5) * 0.3
def s_beep():
    t = np.arange(int(0.18 * SR)) / SR; return np.sin(2 * np.pi * 1000 * t) * 0.3 * np.minimum(1, (0.18 - t) / 0.02)
def s_rimshot():
    return np.concatenate([s_tick() * 2, np.zeros(int(0.12 * SR)), s_thud()[:int(0.25 * SR)] * 0.6, np.zeros(int(0.1 * SR)), s_ding()[:int(0.4 * SR)]])
SFX = {'honk': (s_honk, 0.6), 'crash': (s_crash, 0.7), 'cash': (s_cash, 0.6), 'splash': (s_splash, 0.6), 'scream': (s_scream, 0.5), 'beep': (s_beep, 0.6), 'rimshot': (s_rimshot, 0.6), 'whoosh': (s_whoosh, 0.5), 'pop': (s_pop, 0.5), 'bigpop': (s_bigpop, 0.8), 'thud': (s_thud, 0.7), 'ding': (s_ding, 0.5), 'doorbell': (s_doorbell, 0.7), 'boing': (s_boing, 0.6),
       'inflate': (s_inflate, 0.7), 'deflate': (s_deflate, 0.6), 'buzz': (s_buzz, 0.6), 'sting': (s_sting, 0.6), 'tick': (s_tick, 0.5), 'step': (s_step, 0.5), 'tada': (s_tada, 0.6)}

def run(name, tempo=1.06, music='mixkit-801-acoustic.mp3', mstart=0, mgain=0.5, tts_on=True):
    import importlib; V = importlib.import_module('videos').VIDEOS[name]
    beats = V['beats']; t = 0.3; L = []; chunks = []; words = []
    if V.get('eentake'):
        import re
        r = tts(V['eentake'], ' '.join(b['text'] for b in beats), V.get('lang'), V.get('stability', .5))
        x, w = decode(r, V.get('tempo', tempo))
        if V.get('maxpauze'):  # lange stiltes tussen woorden inkorten, tijden schuiven mee
            mp = V['maxpauze']; delen = []; vorige = 0; weg = 0.0; nw = []
            for k, (q, s0, e0) in enumerate(w):
                gat = s0 - (w[k - 1][2] if k else s0)
                if gat > mp + .05:
                    knip0 = int((w[k - 1][2] + mp * .6) * SR); knip1 = int((s0 - mp * .4) * SR)
                    delen.append(x[vorige:knip0]); vorige = knip1; weg += (knip1 - knip0) / SR
                nw.append((q, s0 - weg, e0 - weg))
            delen.append(x[vorige:]); x = np.concatenate(delen); w = nw
        chunks.append((t, x)); i = 0; env = envelope(x)
        for b in beats:
            n = len(re.sub(r'\[[^\]]*\]', ' ', b['text']).split()); ws = w[i:i + n]; i += n
            a, e = ws[0][1], ws[-1][2]
            L.append(NS(who=b['who'], s=round(t + a, 3), e=round(t + e, 3), env=env[int(a * FPS):int(e * FPS) + 1], text=b['text'], b=b))
            words += [{'w': V.get('caps', {}).get(q, q), 's': round(t + s0, 3), 'e': round(t + e0, 3), 'who': b['who']} for q, s0, e0 in ws]
        assert i == len(w), (i, len(w))
        t += len(x) / SR
        beats = []
    for b in beats:
        if 'pause' in b: t += b['pause']; L.append(None); continue
        t += b.get('pre', 0)
        r = tts(b['who'], b['text'], V.get('lang')); x, w = decode(r, b.get('tempo', V.get('tempo', tempo)), b['who'] == 'robot'); dur = len(x) / SR
        env = envelope(x); L.append(NS(who=b['who'], s=round(t, 3), e=round(t + dur, 3), env=env, text=b['text'], b=b))
        chunks.append((t, x)); words += [{'w': a, 's': round(t + s0, 3), 'e': round(t + e0, 3), 'who': b['who']} for a, s0, e0 in w]
        for wd in words: wd['w'] = V.get('caps', {}).get(wd['w'], wd['w'])
        t += dur + b.get('gap', V.get('gap', 0.16))
    total = t + V.get('tail', 1.4)
    sp = S(); V['director'](L, sp, total) if 'director' in V else __import__('dsl').auto(V, L, sp, total)
    lines = [dict(who=l.who, s=l.s, e=l.e, env=l.env) for l in L if l]
    spec = dict(total=int(round(total * FPS)), fps=FPS, chars=sp.chars, props=sp.props, shots=sp.shots, lines=lines, bg=sp.bg, sets={n: OFFS[n] for n in sorted(({x['set'] for x in sp.shots} | {c['set'] for c in sp.chars} | {p['set'] for p in sp.props} | {k['set'] for c in sp.chars for k in c['tracks'] if k['k'] == 'at'}) - {'void'})})
    if sp.hook: spec['hook'] = sp.hook
    if sp.end: spec['end'] = sp.end
    if sp.texts: spec['texts'] = sp.texts
    if sp.phones: spec['phones'] = sp.phones
    if V.get('blok'): spec['blok'] = True
    if V.get('lang'): spec['lang'] = V['lang']
    json.dump(dict(spec=spec, words=words), open(f'{POLY}/specs/{name}.json', 'w'))
    idx = sorted(f[:-5] for f in os.listdir(f'{POLY}/specs') if f.endswith('.json'))
    open(f'{POLY}/specs/index.ts', 'w').write(''.join(f'import {n.replace("-", "_")} from "./{n}.json";\n' for n in idx) + 'export default {\n' + ''.join(f'  "{n}": {{ spec: {n.replace("-", "_")}.spec, words: {n.replace("-", "_")}.words }},\n' for n in idx) + '} as Record<string, { spec: any; words: any }>;\n')
    # audio
    N = int(total * SR); voice = np.zeros(N, np.float32)
    for t0, x in chunks: voice[int(t0 * SR):int(t0 * SR) + len(x)] += x[:N - int(t0 * SR)]
    sfx = np.zeros(N, np.float32)
    for tt, k, g in sp.sfx:
        f, gg = SFX[k]; y = f().astype(np.float32); i = int(max(0, tt) * SR); y = y[:max(0, N - i)]; sfx[i:i + len(y)] += y * gg * g
    m = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(mstart), '-i', f'{MUZ}/{music}', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-t', str(total + 1), '-'], capture_output=True, check=True).stdout, dtype=np.float32)
    m = np.pad(m, (0, max(0, N - len(m))))[:N]
    ve = np.convolve(np.abs(voice), np.ones(int(.08 * SR)) / int(.08 * SR), 'same'); duck = 1 - 0.7 * np.clip(np.convolve(ve > 0.01, np.ones(int(.3 * SR)) / int(.3 * SR), 'same') * 1.5, 0, 1)
    if not V.get('muziek', True): mgain = 0
    m = m * duck * mgain * 0.35 * np.minimum(1, (total - np.arange(N) / SR) / 1.0)
    mix = voice * 1.0 + sfx * 0.7 + m
    mix2 = np.stack([mix, mix], 1)
    with wave.open(f'{OUT}/{name}-mix.wav', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix2, -1, 1) * 32767).astype('<i2').tobytes())
    print(name, 'totaal', round(total, 1), 's', 'regels', len(lines), 'tekens', sum(len(l.text) for l in L if l))

if __name__ == '__main__':
    sys.path.insert(0, HERE); run(sys.argv[1], **({'music': V} if (V := os.environ.get('MUSIC')) else {}))
