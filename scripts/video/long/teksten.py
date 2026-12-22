"""teksten.py <naam>: ondertitels (.srt) en YouTube-tekst met hoofdstuktijden uit de voice-over. Schrijft naar ~/shorts-3d/out/long/."""
import json, os, sys
n = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__)); SH = os.path.expanduser('~/shorts-3d'); S = json.load(open(f'{here}/{n}.json')); J = json.load(open(f'{SH}/src/videos/long/{n}.json')); seg = {s['id']: s for s in J['segs']}
ts = lambda t: f"{int(t // 3600):02}:{int(t // 60) % 60:02}:{int(t) % 60:02},{int(t % 1 * 1000):03}"
rows, cur = [], []
for i, w in enumerate(J['words']):
    cur.append(w); nx = J['words'][i + 1] if i + 1 < len(J['words']) else None; L = len(' '.join(x['w'] for x in cur))
    if not nx or nx['l'] != w['l'] or (w['w'][-1] in '.?!' and L > 18) or L > 58 or (w['w'][-1] in ',:' and L > 38): rows.append(cur); cur = []
open(f'{SH}/out/long/{n}.srt', 'w').write('\n'.join(f"{k + 1}\n{ts(r[0]['s'])} --> {ts(max(r[-1]['e'], r[0]['s'] + .7))}\n{' '.join(x['w'] for x in r)}\n" for k, r in enumerate(rows)))
y = S['youtube']; ch = '\n'.join(f"{int(t // 60)}:{int(t % 60):02} {l}" for t, l in [(0 if k == 0 else seg[i]['s'], l) for k, (i, l) in enumerate(y['hoofdstukken'])])
open(f'{SH}/out/long/{n}-youtube.txt', 'w').write(f"TITEL\n{y['titel']}\n\nALTERNATIEVE TITELS\n" + '\n'.join(y['alternatieven']) + f"\n\nBESCHRIJVING\n{y['beschrijving']}\n\n{ch}\n\nTAGS\n{y['tags']}\n"); print(len(rows), 'ondertitels'); print(ch)
