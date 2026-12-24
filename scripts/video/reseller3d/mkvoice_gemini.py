"""mkvoice_gemini.py <naam> [stem]: noodstem zonder ElevenLabs (24-12-2026). Zelfde uitvoer als mkvoice3.py (voice/<naam>.wav, .words.json, .shots.json),
maar de stem is Gemini (standaard Achird, door Daniel gekozen) en de woordtijden komen van faster-whisper. Eén aanvraag per video; de zinnen worden daarna op woordtelling gesplitst."""
import json, os, re, sys, base64, urllib.request, urllib.error, wave, io, difflib, subprocess, numpy as np
name = sys.argv[1]; voice = sys.argv[2] if len(sys.argv) > 2 else 'Achird'
here = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(f'{here}/scripts.json'))[name]
OUT = os.path.expanduser('~/shorts-3d/reseller-short/voice'); os.makedirs(OUT, exist_ok=True)
SR, FPS, TEMPO, LEAD = 48000, 30, float(os.environ.get('TEMPO', 1.1)), 0.25
clean = lambda l: re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', ' ', l)).strip()
lines = [clean(l) for l in S['lines']]
key = re.sub(r'^[A-Za-z_]*=', '', open(os.path.expanduser('~/.omnivaleur/gemini-gratis.txt')).read().strip())
stijl = S.get('regie') or ("Vertel dit in het Nederlands als een droge, snelle, grappige verteller die een anekdote aan een vriend vertelt. Natuurlijk, spreektaal, "
        "kleine pauzes tussen de zinnen, geen reclametoon. Lees alleen de tekst na de dubbele punt voor.")
body = json.dumps({"contents": [{"parts": [{"text": stijl + "\n\n" + "\n".join(lines)}]}], "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}).encode()
d = None
for m in ('gemini-3.8-flash-tts', 'gemini-3.8-flash-lite-tts'):
    try: d = json.load(urllib.request.urlopen(urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent', data=body, headers={'x-goog-api-key': key, 'content-type': 'application/json'}), timeout=280)); break
    except urllib.error.HTTPError as e: print('gemini', m, e.code, e.read()[:160])
if d is None: sys.exit('Gemini-stem mislukt')
pcm = base64.b64decode(d['candidates'][0]['content']['parts'][0]['inlineData']['data'])
tmp = f'{OUT}/_{name}.g.wav'
with wave.open(tmp, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
from faster_whisper import WhisperModel
segs, _ = WhisperModel('small', compute_type='int8').transcribe(tmp, language='nl', word_timestamps=True, initial_prompt=' '.join(lines))
heard = [(w.word.strip(), w.start, w.end) for sg in segs for w in sg.words if w.word.strip()]
nz = lambda x: re.sub(r'[^a-z0-9]', '', x.lower())
sw = ' '.join(lines).split(); a = [nz(x) for x in sw]; b = [nz(x[0]) for x in heard]; tm = [None] * len(sw)
for blk in difflib.SequenceMatcher(None, a, b, False).get_matching_blocks():
    for k in range(blk.size): tm[blk.a + k] = (heard[blk.b + k][1], heard[blk.b + k][2])
dur = len(pcm) / 2 / 24000; print('herkend', sum(t is not None for t in tm), 'van', len(sw))
i = 0
while i < len(tm):
    if tm[i] is None:
        j = i
        while j < len(tm) and tm[j] is None: j += 1
        lo = tm[i - 1][1] if i else 0.0; hi = tm[j][0] if j < len(tm) else dur
        for k in range(i, j): tm[k] = (lo + (hi - lo) * (k - i) / (j - i), lo + (hi - lo) * (k - i + 1) / (j - i))
        i = j
    else: i += 1
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', tmp, '-af', f'atempo={TEMPO}', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, dtype=np.float32)
t0 = tm[0][0] / TEMPO; x = x[int(max(0, t0 - 0.05) * SR):]; shift = LEAD - 0.05 if False else LEAD - (t0 - max(0, t0 - 0.05))
words = [{'w': w, 's': round(LEAD + (s / TEMPO - t0), 3), 'e': round(LEAD + (e / TEMPO - t0), 3)} for w, (s, e) in zip(sw, tm)]
out = np.zeros(int((LEAD + len(x) / SR + 0.9) * SR), dtype=np.float32); out[int(0.2 * SR):int(0.2 * SR) + len(x)] = x   # LEAD 0,25 min 0,05 voor het eerste woord
for wd in words: wd['s'] = round(wd['s'] - 0.05 + 0.0, 3); wd['e'] = round(wd['e'] - 0.05 + 0.0, 3)
n = 0; starts = []
for l in lines: starts.append(words[n]['s']); n += len(l.split())
total = len(out) / SR; shots = []
for k, s0 in enumerate(starts):
    a0 = 0 if k == 0 else round((s0 - 0.12) * FPS); b0 = round((starts[k + 1] - 0.12) * FPS) if k + 1 < len(starts) else round(total * FPS)
    shots.append([a0, b0])
with wave.open(f'{OUT}/{name}.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out, -1, 1) * 32767).astype('<i2').tobytes())
json.dump(words, open(f'{OUT}/{name}.words.json', 'w')); json.dump({'shots': shots, 'total': shots[-1][1]}, open(f'{OUT}/{name}.shots.json', 'w'))
print('totaal', round(total, 1), 's', len(shots), 'shots')
