"""python assemble_flow.py: cat.mp4 (Flow-clips aan elkaar) + words.json -> final.mp4 (1080x1920): bijschriften per 3 woorden, dashboardkaart bij 'Omnivaleur', eindkaart, -14 LUFS."""
import json, re, subprocess
from PIL import Image, ImageDraw, ImageFont
W_, H_ = 1080, 1920; FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
words = json.load(open('words.json'))
for w in words:
    if re.match(r'omni', w['w'], re.I): w['w'] = 'Omnivaleur'
    if w['w'].lower() == 'vinted': w['w'] = 'Vinted'
dur = float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','cat.mp4'],capture_output=True,text=True).stdout)
groups, cur = [], []
for w in words:
    cur.append(w); t = ' '.join(x['w'] for x in cur)
    if re.search(r'[.,?!:]$', w['w']) or len(cur) >= 3 or len(t) > 16: groups.append(cur); cur = []
if cur: groups.append(cur)
inputs = ['-i', 'cat.mp4']; flt = []; last = '[0:v]scale=1080:1920:flags=lanczos[b]'; flt.append(last); last = '[b]'
d0 = ImageDraw.Draw(Image.new('RGB', (4, 4)))
for k, g in enumerate(groups):
    txt = re.sub(r'[.,?!:;]+$', '', ' '.join(x['w'] for x in g)).upper()
    f = ImageFont.truetype(FONT, 100); wd = d0.textlength(txt, font=f)
    if wd > 960: f = ImageFont.truetype(FONT, int(100 * 960 / wd)); wd = d0.textlength(txt, font=f)
    im = Image.new('RGBA', (W_, 1920), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    key = bool(re.search(r'omnivaleur|free', txt, re.I))
    dr.text(((W_ - wd) / 2, 1500), txt, font=f, fill=(255, 214, 10, 255) if key else 'white', stroke_width=13, stroke_fill=(0, 0, 0, 255)); p = f'cap{k}.png'; im.save(p)
    t0 = float(g[0]['s']); t1 = float(groups[k + 1][0]['s']) if k + 1 < len(groups) else float(g[-1]['e']) + .4
    inputs += ['-i', p]; flt.append(f"{last}[{len(inputs)//2-0}:v]overlay=enable='between(t,{t0:.2f},{min(t1,dur):.2f})'[c{k}]".replace(f"[{len(inputs)//2-0}:v]", f"[{k+1}:v]")); last = f'[c{k}]'
# dashboardkaart
t_om = next(float(w['s']) for w in words if w['w'] == 'Omnivaleur')
d = Image.open('assets/dashboard-overview.webp').convert('RGB'); d.thumbnail((820, 520))
card = Image.new('RGBA', (d.width + 40, d.height + 40), (0, 0, 0, 0)); ImageDraw.Draw(card).rounded_rectangle((0, 0, card.width - 1, card.height - 1), 36, fill=(255, 255, 255, 255)); card.paste(d, (20, 20)); card.save('dashcard.png')
inputs += ['-i', 'dashcard.png']; n = len(groups) + 1
flt.append(f"{last}[{n}:v]overlay=x=(W-w)/2:y=170:enable='between(t,{t_om:.2f},{t_om+2.4:.2f})'[vv]")
subprocess.run(['ffmpeg','-y','-v','error'] + inputs + ['-filter_complex', ';'.join(flt), '-map', '[vv]', '-map', '0:a', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', 'body.mp4'], check=True)
# eindkaart
card = Image.new('RGB', (1080, 1920), (10, 25, 54)); dr = ImageDraw.Draw(card)
dash = Image.open('assets/dashboard-overview.webp').convert('RGB'); dash.thumbnail((960, 700)); card.paste(dash, ((1080 - dash.width) // 2, 560))
mk = Image.open('assets/mark.png').convert('RGBA'); mk.thumbnail((200, 200)); card.paste(mk, ((1080 - mk.width) // 2, 240), mk)
def ct(t, y, s, fill): f = ImageFont.truetype(FONT, s); dr.text(((1080 - dr.textlength(t, font=f)) / 2, y), t, font=f, fill=fill)
ct('List once, sell everywhere', 1400, 70, 'white'); ct('7 days free', 1500, 84, (133, 237, 188)); ct('omnivaleur.com', 1630, 64, (255, 210, 63)); card.save('end.png')
subprocess.run(['ffmpeg','-y','-v','error','-loop','1','-t','1.8','-i','end.png','-f','lavfi','-t','1.8','-i','anullsrc=r=44100:cl=stereo','-r','24','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-c:a','aac','end.mp4'],check=True)
subprocess.run(['ffmpeg','-y','-v','error','-i','body.mp4','-i','end.mp4','-filter_complex','[0:v]fps=24[a];[1:v]fps=24[b];[a][0:a][b][1:a]concat=n=2:v=1:a=1[v][au];[au]aformat=sample_rates=44100:channel_layouts=stereo,loudnorm=I=-14:TP=-2:LRA=7[a2]','-map','[v]','-map','[a2]','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','final.mp4'],check=True)
print('klaar')
