"""mkvoice_gemini.py <naam> [stem]: noodstem zonder ElevenLabs (24-12-2026). Zelfde uitvoer als mkvoice3.py (voice/<naam>.wav, .words.json, .shots.json),
maar de stem is Gemini (standaard Achird, door Daniel gekozen) en de woordtijden komen van faster-whisper. Eén aanvraag per video; de zinnen worden daarna op woordtelling gesplitst."""
import json, os, re, sys, base64, urllib.request, urllib.error, wave, io, difflib, subprocess, numpy as np
name = sys.argv[1]
here = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(f'{here}/scripts.json'))[name]
voice = sys.argv[2] if len(sys.argv) > 2 else S.get('stem', 'Achird'); TAAL = S.get('taal', 'nl'); HER = os.environ.get('HERGEBRUIK')   # HERGEBRUIK=1: ruwe opname opnieuw gebruiken (ander tempo, geen tegoed)
OUT = os.path.expanduser('~/shorts-3d/reseller-short/voice'); os.makedirs(OUT, exist_ok=True)
SR, FPS, TEMPO, LEAD = 48000, 30, float(os.environ.get('TEMPO', 1.0)), 0.25
clean = lambda l: re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', ' ', l)).strip()
lines = [clean(l) for l in S['lines']]
key = re.sub(r'^[A-Za-z_]*=', '', open(os.path.expanduser('~/.omnivaleur/gemini-gratis.txt')).read().strip())
stijl = S.get('regie') or ("Vertel dit in het Nederlands als een droge, snelle, grappige verteller die een anekdote aan een vriend vertelt. Natuurlijk, spreektaal, "
        "kleine pauzes tussen de zinnen, geen reclametoon. Lees alleen de tekst na de dubbele punt voor.")
tmp = f'{OUT}/_{name}.g.wav'
from faster_whisper import WhisperModel
W = WhisperModel('small', compute_type='int8')
def vraag(m, extra, taal):
    sc = {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}, **({"languageCode": {"nl": "nl-NL", "en": "en-GB"}[TAAL]} if taal else {})}
    body = json.dumps({"contents": [{"parts": [{"text": stijl + extra + "\n\n" + "\n".join(lines)}]}], "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": sc}}).encode()
    d = json.load(urllib.request.urlopen(urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent', data=body, headers={'x-goog-api-key': key, 'content-type': 'application/json'}), timeout=100))
    return base64.b64decode(d['candidates'][0]['content']['parts'][0]['inlineData']['data'])
# Gemini leest soms Nederlands met een zwaar Engels accent (24-12-2026, nl-mok). Daarom: taal van de opname meten en weigeren onder de 90% Nederlands.
ACC = {"nl": " Je bent een geboren Nederlander uit Utrecht: puur Nederlandse uitspraak, geen enkel Engels accent.", "en": " Natural British English accent."}[TAAL]
pcm = None
for m, extra, taal in () if HER else (('gemini-3.8-flash-tts', ACC, True), ('gemini-3.8-flash-lite-tts', ACC, True), ('gemini-3.8-flash-lite-tts', ACC, False), ('gemini-3.8-flash-lite-tts', ACC + " ", True)):
    try: p = vraag(m, extra, taal)
    except (urllib.error.HTTPError, KeyError, TimeoutError) as e: print('gemini', m, getattr(e, 'code', e), (e.read()[:200] if hasattr(e, 'read') else '')); continue
    with wave.open(tmp, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(p)
    s, i = W.transcribe(tmp); nl = dict(i.all_language_probs or []).get(TAAL, 0); print(m, TAAL, round(nl, 2))
    if nl >= .9: pcm = p; break
if HER: w = wave.open(tmp); pcm = w.readframes(w.getnframes())
if pcm is None: sys.exit('Geen bruikbare Nederlandse stem; de oude opname is niet overschreven')
segs, _ = W.transcribe(tmp, language=TAAL, word_timestamps=True, initial_prompt=' '.join(lines))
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
