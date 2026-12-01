#!/usr/bin/env python3
"""python3 still_video.py <naam>: beelden (img/<naam>-N.png) + vo/<naam>.mp3/.words.json -> out/<naam>.mp4 (1080x1920).
Per shot een camerabeweging (zoom/pan), harde sneden op het ankerwoord, bijschriften als PNG-lagen, laatste shot = eindkaart met echt dashboardbeeld."""
import json, re, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
n = sys.argv[1]; D = json.load(open('week49b-shots.json'))[n]; W = json.load(open(f'vo/{n}.words.json'))
FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
dur = W[-1]['e'] + 1.8
def idx(rx): return next(i for i, w in enumerate(W) if re.search(rx, w['w'], re.I))
starts = [0.0] + [max(0.3, W[idx(rx)]['s'] - .05) for rx, _ in D['shots'][1:]]
end_t = W[-3]['s'] - .1
bounds = starts + [dur]
os.makedirs('out/frames', exist_ok=True)
MOVES = ["zoompan=z='1.0+0.0016*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'",           # inzoomen
         "zoompan=z='1.18-0.0014*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'",           # uitzoomen
         "zoompan=z='1.15':x='(iw-iw/zoom)*on/{n}':y='ih/2-(ih/zoom/2)'",                  # pan rechts
         "zoompan=z='1.15':x='(iw-iw/zoom)*(1-on/{n})':y='ih/2-(ih/zoom/2)'",              # pan links
         "zoompan=z='1.0+0.0018*on':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*0.2'"]
segs = []
for i, (rx, _) in enumerate(D['shots']):
    t0, t1 = bounds[i], bounds[i + 1] if i + 1 < len(D['shots']) else end_t
    if i + 1 == len(D['shots']): t1 = end_t
    frames = max(2, round((t1 - t0) * 30)); mv = MOVES[i % len(MOVES)].replace('{n}', str(frames))
    out = f'out/frames/{n}-seg{i}.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-i', f'img/{n}-{i}.png', '-vf', f"scale=1620:2880:flags=lanczos,{mv}:d={frames}:s=1080x1920:fps=30,noise=alls=5:allf=t", '-frames:v', str(frames), '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', out], check=True)
    segs.append(out)
# eindkaart: echt dashboard in telefoonkader + cta
dash = Image.open('assets/dashboard-overview.webp').convert('RGB'); card = Image.new('RGB', (1080, 1920), (10, 25, 54)); d = ImageDraw.Draw(card)
dash.thumbnail((960, 700)); card.paste(dash, ((1080 - dash.width) // 2, 560))
mk = Image.open('assets/mark.png').convert('RGBA'); mk.thumbnail((200, 200)); card.paste(mk, ((1080 - mk.width) // 2, 240), mk)
def ctext(dr, t, y, s, fill):
    f = ImageFont.truetype(FONT, s); dr.text(((1080 - dr.textlength(t, font=f)) / 2, y), t, font=f, fill=fill)
ctext(d, 'List once, sell everywhere', 1400, 70, 'white'); ctext(d, '7 days free', 1500, 80, (133, 237, 188)); ctext(d, 'omnivaleur.com', 1620, 64, (255, 210, 63)); card.save(f'out/frames/{n}-end.png')
elen = dur - end_t
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-t', f'{elen:.2f}', '-i', f'out/frames/{n}-end.png', '-r', '30', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', f'out/frames/{n}-segend.mp4'], check=True)
segs.append(f'out/frames/{n}-segend.mp4')
open(f'out/frames/{n}-list.txt', 'w').write(''.join(f"file '{os.path.abspath(s)}'\n" for s in segs))
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'out/frames/{n}-list.txt', '-c', 'copy', f'out/{n}.base.mp4'], check=True)
# bijschriften: groepjes van max 3 woorden, PNG-laag per groep, overlay met enable
groups, cur = [], []
for w in W:
    cur.append(w); t = ' '.join(x['w'] for x in cur)
    if re.search(r'[.,?!:]$', w['w']) or len(cur) >= 3 or len(t) > 16: groups.append(cur); cur = []
if cur: groups.append(cur)
f = ImageFont.truetype(FONT, 96); inputs = ['-i', f'out/{n}.base.mp4']; flt = []; last = '[0:v]'
caps = [g for g in groups if g[0]['s'] < end_t - .2]
for k, g in enumerate(caps):
    txt = re.sub(r'[.,?!:;]+$', '', ' '.join(x['w'] for x in g)).upper()
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); wd = dr.textlength(txt, font=f)
    ff = f if wd <= 980 else ImageFont.truetype(FONT, int(96 * 980 / wd)); wd = dr.textlength(txt, font=ff); dr.text(((1080 - wd) / 2, 1320), txt, font=ff, fill='white', stroke_width=12, stroke_fill=(0, 0, 0, 240)); p = f'out/frames/{n}-cap{k}.png'; im.save(p)
    inputs += ['-i', p]; t0 = g[0]['s']; t1 = min(end_t, (caps[k + 1][0]['s'] if k + 1 < len(caps) else g[-1]['e'] + .4))
    flt.append(f"{last}[{k+1}:v]overlay=enable='between(t,{t0:.2f},{t1:.2f})'[v{k}]"); last = f'[v{k}]'
subprocess.run(['ffmpeg', '-y', '-v', 'error'] + inputs + ['-filter_complex', ';'.join(flt), '-map', last, '-r', '30', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', f'out/{n}.silent.mp4'], check=True)
json.dump({'cues': [[starts[i], 'pop'] for i in range(1, len(starts))], 'duration': dur - 1.8 + .3}, open(f'out/{n}.cues.json', 'w'))
print(n, 'silent klaar', round(dur, 1), 's')
