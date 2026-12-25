"""persoon.py <map>: plakt de Flow-clips van een verzonnen pratende persoon aan elkaar tot beeld/basis.mp4 en basis.json, voor montage.py met "basis": true.
script.json: lines (een per clip), clips (bestanden), knip [[voor, na]] in seconden rond de spraak."""
import json, os, re, subprocess as sp, sys, difflib
from faster_whisper import WhisperModel
os.chdir(os.path.expanduser(sys.argv[1])); S = json.load(open('script.json')); m = WhisperModel('small', compute_type='int8'); nz = lambda x: re.sub(r'[^a-z0-9]', '', x.lower().replace('é', 'e')); os.makedirs('beeld', exist_ok=True); at, words, t, fc, inp = [], [], 0.0, '', []
for i, (l, c) in enumerate(zip(S['lines'], S['clips'])):
    s, _ = m.transcribe(c, language='nl', word_timestamps=True, initial_prompt=l); W = [(nz(w.word), float(w.start), float(w.end)) for q in s for w in q.words]; a = [nz(w) for w in l.split()]; tm = [None] * len(a)
    for k in difflib.SequenceMatcher(None, a, [w[0] for w in W], False).get_matching_blocks():
        for q in range(k.size): tm[k.a + q] = W[k.b + q][1:]
    g = [x for x in tm if x]; v, n = S['knip'][i]; b = max(0, W[0][1] - v); e = min(8, W[-1][2] + n); b, e = round(b * 30) / 30, round(e * 30) / 30
    print(c, len(g), '/', len(a), 'woorden herkend, knip', b, e, '' if len(g) == len(a) else [w for w, x in zip(l.split(), tm) if not x])
    at.append((t + g[0][0] - b, t + g[-1][1] - b)); words += [(w, (t + x[0] - b, t + x[1] - b) if x else None) for w, x in zip(l.split(), tm)]
    inp += ['-i', c]; fc += f"[{i}:v]trim={b}:{e},setpts=PTS-STARTPTS,fps=30,scale=1080:1920:flags=lanczos,setsar=1[v{i}];[{i}:a]atrim={b}:{e},asetpts=PTS-STARTPTS,aresample=48000,loudnorm=I=-18:TP=-2,aresample=48000,afade=t=in:d=0.02,afade=t=out:st={e - b - .03}:d=0.03[a{i}];"; t += e - b
fc += ''.join(f'[v{i}][a{i}]' for i in range(len(at))) + f'concat=n={len(at)}:v=1:a=1[v][a]'
sp.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', *inp, '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', 'beeld/basis.mp4'], check=True)
json.dump(dict(at=at, words=words), open('beeld/basis.json', 'w')); print('duur', round(t, 1), [tuple(round(z, 1) for z in x) for x in at])
