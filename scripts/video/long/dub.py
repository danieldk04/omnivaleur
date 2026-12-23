"""dub.py <naam> <nl|de|fr>: nagesproken versie op de tijden van de Engelse video, uit <naam>.<taal>.srt. Draai met de kit-python (zie voice.py).
Per alinea past de stem in het vak van de Engelse alinea; hooguit 18% sneller, anders stopt het script en moet de vertaling korter.
Maakt data/youtube/dub/<naam>.<taal>.m4a (met muziek, onder 10 MB voor Studio) en laat Gemini elke alinea terugluisteren.
Drie aanvragen per taal; gemini-3.8-flash-tts mag er ongeveer tien per dag. MODEL=gemini-3.8-flash-lite-tts heeft een eigen limiet."""
import base64, difflib, hashlib, json, os, re, subprocess, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np, soundfile as sf
n, taal = sys.argv[1:3]; HIER = os.path.dirname(os.path.abspath(__file__)); SH = os.path.expanduser('~/shorts-3d'); SR = 48000; MAX = 1.18
MODEL = os.environ.get('MODEL', 'gemini-3.8-flash-tts'); T = f'{SH}/long-takes/{n}-{taal}'; UIT = os.path.abspath(f'{HIER}/../../../data/youtube/dub'); [os.makedirs(d, exist_ok=True) for d in (T, UIT)]
S = json.load(open(f'{HIER}/{n}.json')); J = json.load(open(f'{SH}/src/videos/long/{n}.json')); segs = J['segs']
KEY = re.sub(r'^[A-Za-z_]*=', '', open(os.path.expanduser('~/.omnivaleur/gemini-gratis.txt')).read().strip())
STIJL = {'nl': 'Lees rustig en zakelijk voor, als een ervaren docent, in natuurlijk Nederlands:', 'de': 'Lies ruhig und sachlich vor, wie ein erfahrener Lehrer, in natürlichem Deutsch:', 'fr': "Lis calmement et posément, comme un professeur expérimenté, en français naturel :"}[taal]
sec = lambda t: sum(float(x) * y for x, y in zip(t.replace(',', '.').split(':'), (3600, 60, 1)))
def gemini(model, body, wacht=280):
    r = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent', data=json.dumps(body).encode(), headers={'x-goog-api-key': KEY, 'content-type': 'application/json'})
    try: return json.load(urllib.request.urlopen(r, timeout=wacht))['candidates'][0]['content']['parts']
    except urllib.error.HTTPError as e: q = e.read().decode(); sys.exit(f'{model} {e.code} {re.findall(r"quotaId.: .([^,]+)|retryDelay.: .([^,]+)", q) or q[:300]}')
cues = [(sec(b.split('\n')[1].split(' --> ')[0]), ' '.join(b.split('\n')[2:])) for b in open(f'{HIER}/{n}.{taal}.srt', encoding='utf8').read().strip().split('\n\n')]
grens = [s['s'] - .2 for s in segs] + [1e9]; tekst = [' '.join(t for a, t in cues if grens[i] <= a < grens[i + 1]) for i in range(len(segs))]; assert all(tekst), 'alinea zonder tekst'
KORT = json.load(open(f'{HIER}/{n}.dub.json')).get(taal, {}) if os.path.exists(f'{HIER}/{n}.dub.json') else {}   # kortere spreektekst waar de vertaling niet past
def take(g):
    f = f"{T}/{'k' if len(g) < 5 else ''}{g[0]:02d}-{hashlib.md5((STIJL + MODEL + ''.join(tekst[i] for i in g)).encode()).hexdigest()[:8]}.wav"
    if not os.path.exists(f):
        q = base64.b64decode(gemini(MODEL, {'contents': [{'parts': [{'text': STIJL + '\n\n' + '\n\n'.join(tekst[i] for i in g)}]}], 'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': S['voice']}}}}})[0]['inlineData']['data'])
        open(f, 'wb').write(q) if q[:4] == b'RIFF' else sf.write(f, np.frombuffer(q, '<i2'), 24000)
    return f
def knip(f, g):
    """Alineagrenzen: de lange stiltes die het best passen bij de lengte van de teksten."""
    x, sr = sf.read(f, dtype='float32'); env = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, 'same')); stil = env < .006; r = []; j = 0
    while j < len(x):
        if stil[j]:
            k = j
            while k < len(x) and stil[k]: k += 1
            if (k - j) / sr > .22: r.append(((j + k) / 2 / sr, (k - j) / sr))
            j = k
        else: j += 1
    spr = np.where(~stil)[0]; a, b = spr[0] / sr, spr[-1] / sr; L = np.array([len(tekst[i]) for i in g], float); doel = L / L.sum() * (b - a); K = len(g)
    P = [(a, 1)] + [p for p in r if a < p[0] < b] + [(b, 1)]; best = {0: (0, None)}; lagen = [best]
    for k in range(K):
        nu = {}
        for q in range(1, len(P)):
            if (q == len(P) - 1) != (k == K - 1): continue
            c = [(v[0] + ((P[q][0] - P[p][0] - doel[k]) / doel[k]) ** 2 * 12 - min(P[q][1], 1.2) * 1.5, p) for p, v in lagen[-1].items() if p < q]
            if c: nu[q] = min(c)
        lagen.append(nu)
    q = len(P) - 1; ks = [q]
    for k in range(K, 0, -1): q = lagen[k][q][1]; ks.append(q)
    c = [P[q][0] for q in reversed(ks)]; print(f'opname {g[0]}: {b - a:.0f}s, {len(r)} pauzes'); return x, sr, [p for p, _ in r], c
def stuk(x, sr, c0, c1): y = x[max(0, int((c0 - .02) * sr)):int((c1 + .05) * sr)]; nz = np.where(np.abs(y) > .01)[0]; return y[max(0, nz[0] - 700):nz[-1] + 1800] if len(nz) else y
K = len(segs); tot = np.cumsum([len(t) for t in tekst]); G = [[i for i in range(K) if int((tot[i] - 1) * 3 / tot[-1]) == g] for g in range(3)]
with ThreadPoolExecutor(3) as ex: F = list(ex.map(take, G))
MODELLEN = ('gemini-3.1-flash-lite', 'gemini-3.5-flash-lite', 'gemini-flash-lite-latest')
def luister(i, y):   # een fragment per aanvraag: in een bundel schuiven de antwoorden een plaats op
    p = f'{T}/hoor-{i:02d}'; sf.write(p + '.wav', y, 24000); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', p + '.wav', '-b:a', '48k', p + '.mp3'], check=True); q = open(p + '.mp3', 'rb').read(); c = f"{T}/hoorde-{hashlib.md5(y.tobytes()).hexdigest()[:10]}.txt"
    if os.path.exists(c): return open(c).read()
    for poging in range(20):
        try: r = ''.join(p.get('text', '') for p in gemini(MODELLEN[(i + poging) % len(MODELLEN)], {'contents': [{'parts': [{'text': 'Transcribe this audio literally in its own language, from the very first word. Only the transcript, do not correct or add anything.'}, {'inlineData': {'mimeType': 'audio/mp3', 'data': base64.b64encode(q).decode()}}]}], 'generationConfig': {'temperature': 0}}, 30) if not p.get('thought')).strip(); open(c, 'w').write(r); return r
        except (OSError, SystemExit, KeyError): time.sleep(4)
    return ''
w = lambda t: re.findall(r'\w+', t.lower())
def mist(t, h): return sum(max(a1 - a0, b1 - b0) for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, w(t), w(h), False).get_opcodes() if op != 'equal')
def grenzen(f, g):
    """Zet elke grens op de pauze voor de eerste woorden van de alinea, volgens wat er echt te horen is. Zo valt ook een hardop gelezen regieaanwijzing weg."""
    x, sr, pauzes, c = knip(f, g); geweest = set(); beste = {}
    for ronde in range(6):
        Y = [stuk(x, sr, c0, c1) for c0, c1 in zip(c, c[1:])]; H = [luister(i, y) for i, y in zip(g, Y)]; nu = list(c)
        fout = [mist(tekst[i], h) for i, h in zip(g, H)]
        for k in range(len(g)):   # per grens de plek onthouden waarbij de twee alinea's ernaast het best kloppen
            f0 = fout[k] + (fout[k - 1] if k else 0)
            if f0 < beste.get(k, (1e9,))[0]: beste[k] = (f0, c[k])
        for k, i in enumerate(g):
            deel = [(c[q], c[q + 1], w(H[q])) for q in (k - 1, k) if q >= 0 and H[q]]; doel = ' '.join(w(tekst[i])[:6]); best = (0, None, 0)
            for t0, t1, ws in deel:
                for j in range(len(ws)):
                    q = difflib.SequenceMatcher(None, doel, ' '.join(ws[j:j + 6])).ratio() - (0 if j == 0 and t0 == c[k] else .03)
                    if q > best[0]: best = (q, t0 + (t1 - t0) * len(' '.join(ws[:j])) / max(1, len(' '.join(ws))), -1 if t0 != c[k] else 1 if j else 0)
            if best[0] > .6 and best[2]:   # staat er iets voor de eerste woorden, dan altijd een andere pauze, aan die kant
                geweest.add((k, c[k])); kant = [p for p in pauzes if (p - c[k]) * best[2] > .1 and (k, p) not in geweest]; nu[k] = min(kant, key=lambda p: abs(p - best[1])) if kant else c[k]
        for k in range(1, len(nu)): nu[k] = nu[k] if nu[k] > nu[k - 1] + 1 else c[k]
        if nu == c: break
        print(f'  opname {g[0]} ronde {ronde}: verschoven', [(segs[g[k]]['id'] , round(p, 1), round(q, 1)) for k, (p, q) in enumerate(zip(c, nu)) if p != q]); c = nu
    c = [beste[k][1] for k in range(len(g))] + [c[-1]]; Y = [stuk(x, sr, c0, c1) for c0, c1 in zip(c, c[1:])]; H = [luister(i, y) for i, y in zip(g, Y)]
    return Y, H
KI = [i for i in range(K) if segs[i]['id'] in KORT]; Y, gehoord = [None] * K, [''] * K
def zet(f, g):
    for i, y, h in zip(g, *grenzen(f, g)): Y[i], gehoord[i] = y, h
with ThreadPoolExecutor(3) as ex: list(ex.map(zet, F, G))
if KI:   # te lange alinea's: een aparte opname met de kortere tekst
    for i in KI: tekst[i] = KORT[segs[i]['id']]
    zet(take(KI), KI)
sr = 24000
stem = np.zeros(int(J['total'] / 30 * SR), np.float32); L0, _ = sf.read(f'{SH}/public/long/{n}.wav', dtype='float32'); stem = np.zeros(len(L0), np.float32); fout = []; deel = []
if 1:
    for i, y in enumerate(Y):
        s = segs[i]; vak = (segs[i + 1]['s'] if i + 1 < K else s['e'] + 1) - s['s'] - .15; d = len(y) / sr; tempo = max(d / vak, 1) if d > s['e'] - s['s'] else 1
        if tempo > MAX: fout.append((s['id'], round(d, 1), round(vak, 1), round(tempo, 2))); tempo = min(tempo, 1.6)
        p = f'{T}/deel-{i:02d}.wav'; sf.write(p, y, sr); z = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-af', f'atempo={tempo:.4f}', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).copy()
        z *= .09 / np.sqrt(np.mean(z[np.abs(z) > .01] ** 2)); o = int(s['s'] * SR); stem[o:o + len(z)] += z[:len(stem) - o]; deel.append((s['id'], round(d, 1), round(vak, 1), round(tempo, 2)))
print('tempo', ' '.join(f'{a}:{t}' for a, _, _, t in deel)); fout and print('TE LANG, vertaling korter maken:', fout)
sf.write(f'{T}/stem.wav', np.clip(stem, -1, 1), SR)
mis = []
for i, h in enumerate(gehoord):
    a, b = w(tekst[i]), w(h)
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, a, b, False).get_opcodes():
        if op == 'equal' or re.sub(r'\W', '', ''.join(a[a0:a1])) == ''.join(b[b0:b1]): continue
        regel = f"{segs[i]['id']}: {' '.join(a[a0:a1])} -> {' '.join(b[b0:b1])}"; print('  gehoord anders', regel); abs((a1 - a0) - (b1 - b0)) >= 3 and mis.append(regel)
    if not h: mis.append(segs[i]['id'] + ': niet gehoord')
print('ONTBREEKT OF TE VEEL:' if mis else 'elke zin is te horen', *mis, sep='\n  ')
subprocess.run([sys.executable, f'{HIER}/audio.py', n, f'{T}/stem.wav', f'{T}/mix.wav'], check=True)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{T}/mix.wav', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', f'{UIT}/{n}.{taal}.m4a'], check=True); print('klaar', f'{UIT}/{n}.{taal}.m4a', os.path.getsize(f'{UIT}/{n}.{taal}.m4a') // 1024, 'KB')
sys.exit(1 if fout or mis else 0)
