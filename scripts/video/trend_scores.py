#!/usr/bin/env python3
"""Langetermijntrend en backtest van de social video's (CTA, hook, verhaalvorm, pijnpunt, stem, lengte).

    python3 scripts/video/trend_scores.py [csv] [--aantal 4] [--schrijf]

Leest docs/social-video-metingen.csv (kolommen format, hook_type, cta, pain, voice, lengte_s, week, platform, weergaven, ...).
1. Elke plaatsing krijgt een score (zelfde weging als format_scores.py: aanmeldingen en betalend het zwaarst, dan gedeeld en bewaard,
   dan percentage bekeken, 3 seconden behoud, kijktijd, reacties, volgers; per platform genormaliseerd).
2. Per niveau van elke factor: gemiddelde score met tijdverval (halfwaardetijd 6 weken, dus oude weken tellen minder), aantal plaatsingen,
   aantal weken en een 80%-interval (bootstrap). 'Onzeker' bij minder dan 3 plaatsingen of minder dan 2 weken.
3. Backtest (leave-future-out): voor elke week vanaf week 3 voorspelt het model de score van elke video uit alleen eerdere weken
   (gemiddelde van de factorniveaus, naar 1,0 getrokken bij weinig data) en vergelijkt dat met wat er echt gebeurde (Spearman en
   'was de als beste voorspelde video boven de mediaan'). Pas als het model beter voorspelt dan toeval telt de keuze 'winnaar'.
4. Advies voor de komende week: verdeel N video's over winnaars (exploit) en tests (explore) met Thompson-sampling over de intervallen.
   Elke test verandert precies één factor ten opzichte van de winnende combinatie, zodat de uitkomst te lezen is.
"""
import csv, math, os, random, statistics, sys, collections, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from format_scores import lees, scores  # zelfde scoring als het weekadvies

FACTOREN = ['format', 'hook_type', 'cta', 'pain', 'promo', 'music', 'voice', 'lengte_bak', 'stijl']
HALF = 6.0  # weken
MIN_N, MIN_WEKEN = 3, 2

# promo: 0 = puur waarde (geen woord over Omnivaleur), 1 = zacht (Omnivaleur even in beeld als oplossing), 2 = direct (proef-CTA)
def bak(l):
    try: l = float(l)
    except (TypeError, ValueError): return None
    return '<30s' if l < 30 else '30-45s' if l < 45 else '45s+'

def prepare(pad):
    res = scores(lees(pad)); out = []
    for r, s in res:
        r = dict(r); r['lengte_bak'] = bak(r.get('lengte_s')); r['score'] = s
        try: r['week'] = int(r['week'])
        except (TypeError, ValueError): continue
        out.append(r)
    return out

def per_video(rows):
    """één regel per video (gemiddelde over platforms), want een video is de eenheid van een keuze"""
    g = collections.defaultdict(list)
    for r in rows: g[r['video_id']].append(r)
    vids = []
    for vid, rs in g.items():
        v = dict(rs[0]); v['score'] = statistics.mean(x['score'] for x in rs); v['platforms'] = len(rs); vids.append(v)
    return vids

def level_stats(vids, nu, factor, seed=1):
    rnd = random.Random(seed); g = collections.defaultdict(list)
    for v in vids:
        k = v.get(factor)
        if k: g[k].append((v['score'], 0.5 ** ((nu - v['week']) / HALF), v['week']))
    out = {}
    for k, xs in g.items():
        w = sum(b for _, b, _ in xs); m = sum(a * b for a, b, _ in xs) / w
        boots = []
        for _ in range(300):
            s = [rnd.choice(xs) for _ in xs]; ww = sum(b for _, b, _ in s); boots.append(sum(a * b for a, b, _ in s) / ww)
        boots.sort()
        out[k] = {'mean': m, 'n': len(xs), 'weken': len({x[2] for x in xs}), 'lo': boots[int(0.1 * len(boots))], 'hi': boots[int(0.9 * len(boots)) - 1],
                  'sd': statistics.pstdev(boots) or 0.3}
    return out

def spearman(a, b):
    def rk(x):
        s = sorted(range(len(x)), key=lambda i: x[i]); r = [0.0] * len(x)
        for p, i in enumerate(s): r[i] = p
        return r
    ra, rb = rk(a), rk(b); n = len(a)
    if n < 3: return None
    ma, mb = sum(ra) / n, sum(rb) / n
    cov = sum((x - ma) * (y - mb) for x, y in zip(ra, rb)); va = sum((x - ma) ** 2 for x in ra); vb = sum((y - mb) ** 2 for y in rb)
    return cov / math.sqrt(va * vb) if va and vb else None

def predict(history, v, nu):
    """voorspelde score van video v uit eerdere weken: gemiddelde van de factorniveaus, naar 1,0 getrokken (n/(n+3))"""
    ps = []
    for f in FACTOREN:
        st = level_stats(history, nu, f).get(v.get(f))
        if st: k = st['n'] / (st['n'] + 3); ps.append(1.0 + k * (st['mean'] - 1.0))
    return statistics.mean(ps) if ps else 1.0

def backtest(vids):
    weken = sorted({v['week'] for v in vids}); pairs = []; per_week = []
    for w in weken[2:]:
        hist = [v for v in vids if v['week'] < w]; cur = [v for v in vids if v['week'] == w]
        if len(hist) < 6 or len(cur) < 3: continue
        pr = [predict(hist, v, w) for v in cur]; ac = [v['score'] for v in cur]
        rho = spearman(pr, ac); med = statistics.median(ac); top = max(range(len(cur)), key=lambda i: pr[i])
        per_week.append((w, len(cur), rho, ac[top] > med)); pairs += list(zip(pr, ac))
    rho = spearman([p for p, _ in pairs], [a for _, a in pairs]) if len(pairs) >= 12 else None
    hit = (sum(1 for *_, h in per_week if h) / len(per_week)) if per_week else None
    return rho, hit, per_week, len(pairs)

def advies(vids, nu, n, nuttig):
    rnd = random.Random(nu * 7919)
    lv = {f: level_stats(vids, nu, f) for f in FACTOREN}
    def kies(f, explore=False):
        st = lv[f]
        if not st: return None
        if explore: return min(st, key=lambda k: (st[k]['n'], rnd.random()))      # het minst geteste niveau
        return max(st, key=lambda k: rnd.gauss(st[k]['mean'], st[k]['sd']))          # Thompson-sampling
    plan = []
    n_exploit = max(1, round(n * 0.5)) if nuttig else 0
    best = {f: kies(f) for f in FACTOREN}
    for _ in range(n_exploit): plan.append(('winnaar', {f: kies(f) for f in FACTOREN}))
    tests = [f for f in ['cta', 'promo', 'hook_type', 'format', 'pain', 'music', 'voice'] if lv[f]]
    i = 0
    while len(plan) < n and tests:
        f = tests[i % len(tests)]; i += 1
        combo = dict(best); alt = kies(f, explore=True)
        if alt is None or alt == best[f]: continue
        combo[f] = alt; plan.append((f'test: alleen {f} verandert', combo))
        if i > 20: break
    return plan, lv

def main():
    a = [x for i, x in enumerate(sys.argv[1:], 1) if not x.startswith('--') and sys.argv[i - 1] != '--aantal']; pad = a[0] if a else 'docs/social-video-metingen.csv'
    n = int(sys.argv[sys.argv.index('--aantal') + 1]) if '--aantal' in sys.argv else 4
    rows = prepare(pad)
    if not rows: print('Nog geen gemeten plaatsingen: trendanalyse start zodra de eerste week is ingevuld.'); return
    vids = per_video(rows); nu = max(v['week'] for v in vids); weken = len({v['week'] for v in vids})
    md = [f'# Trendrapport social video\'s (bijgewerkt met week {nu})', '', f'{len(vids)} video\'s, {len(rows)} plaatsingen, {weken} weken. Score 1,0 = mediaan van het platform; hoger is beter.', '']
    for f in FACTOREN:
        st = level_stats(vids, nu, f)
        if not st: continue
        md += [f'## {f}', '', '| niveau | score | 80%-interval | video\'s | weken | oordeel |', '|---|---|---|---|---|---|']
        for k, s in sorted(st.items(), key=lambda t: -t[1]['mean']):
            ok = s['n'] >= MIN_N and s['weken'] >= MIN_WEKEN
            md.append(f"| {k} | {s['mean']:.2f} | {s['lo']:.2f} tot {s['hi']:.2f} | {s['n']} | {s['weken']} | {'betrouwbaar genoeg' if ok else 'onzeker'} |")
        md.append('')
    rho, hit, pw, np_ = backtest(vids)
    md += ['## Backtest', '']
    if rho is None: md.append(f'Nog te weinig data ({np_} voorspelde video\'s, nodig 12 en minstens 3 weken met 3 video\'s): het model kan zichzelf nog niet toetsen. Verdeel de video\'s gelijk over de niveaus.')
    else:
        md.append(f'Voorspelling uit eerdere weken tegen de echte score: Spearman {rho:.2f} over {np_} video\'s, de als beste voorspelde video lag in {hit * 100:.0f}% van de weken boven de mediaan.')
        md.append('Oordeel: ' + ('het model voorspelt beter dan toeval, de winnaars tellen.' if rho > 0.2 and (hit or 0) >= 0.55 else 'het model voorspelt niet beter dan toeval: de verschillen zijn nog ruis, blijf testen en trek geen conclusie.'))
        md += ['', '| week | video\'s | Spearman | beste voorspelling boven mediaan |', '|---|---|---|---|'] + [f"| {w} | {c} | {'' if r is None else f'{r:.2f}'} | {'ja' if h else 'nee'} |" for w, c, r, h in pw]
    nuttig = rho is not None and rho > 0.2 and (hit or 0) >= 0.55
    plan, _ = advies(vids, nu, n, nuttig)
    md += ['', f'## Advies voor week {nu + 1} ({n} video\'s)', '', 'Winnaars alleen als de backtest hierboven klopt; anders alles testen.', '']
    for soort, c in plan: md.append(f"- **{soort}**: " + ', '.join(f'{f}={v}' for f, v in c.items() if v))
    out = '\n'.join(md); print(out)
    if '--schrijf' in sys.argv:
        doel = 'social-video-trends-nl.md' if pad.endswith('-nl.csv') else 'social-video-trends.md'  # NL eigen bestand (03-12-2026)
        open(os.path.join(os.path.dirname(pad), doel), 'w').write(out + '\n'); print(f'\ngeschreven: docs/{doel}')

if __name__ == '__main__': main()
