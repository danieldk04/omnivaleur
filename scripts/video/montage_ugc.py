"""'What I find vs. how I list it': korte POV-clips (Freefield video-t2v) + opname van het demodashboard.
Eerst ugc_app_opname.py draaien in dezelfde map. Geen stem, geen eindkaart, geen oproep."""
import os, glob, subprocess as sp
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.expanduser('~/Downloads/omnivaleur-ugc')
FONT = ('/System/Library/Fonts/Avenir Next Condensed.ttc', 2)  # demi bold
def run(*a): sp.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', *a], check=True)
def plain(t, p):  # witte tekst met zachte schaduw, zoals in de app zelf getypt
    f = ImageFont.truetype(FONT[0], 66, index=FONT[1]); sh = Image.new('RGBA', (1080, 1920)); ImageDraw.Draw(sh).text((540, 920), t, font=f, fill=(0, 0, 0, 230), anchor='mm', stroke_width=3)
    im = sh.filter(ImageFilter.GaussianBlur(5)); ImageDraw.Draw(im).text((540, 918), t, font=f, fill='white', anchor='mm', stroke_width=1, stroke_fill=(0, 0, 0, 160)); im.save(p)
def boxed(t, p, y=915):
    f = ImageFont.truetype(FONT[0], 66, index=FONT[1]); im = Image.new('RGBA', (1080, 1920)); d = ImageDraw.Draw(im)
    w = d.textlength(t, font=f); d.rounded_rectangle((540 - w / 2 - 28, y - 52, 540 + w / 2 + 28, y + 52), 18, fill='black'); d.text((540, y), t, font=f, fill='white', anchor='mm'); im.save(p)
def part(src, a, b, cap, out, audio=None):
    ai = ['-ss', str(a), '-t', str(b - a), '-i', audio or src]
    run('-ss', str(a), '-t', str(b - a), '-i', src, *ai, '-i', cap, '-filter_complex',
        '[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,noise=alls=4:allf=t[v0];[v0][2:v]overlay[v]',
        '-map', '[v]', '-map', '1:a', '-t', str(b - a), '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', '-ar', '48000', '-ac', '2', out)
def clip(n): return glob.glob(f'{D}/clips/{n}/*.mp4')[0]
CUT = {'rek': (2.0, 3.6), 'shirt': (2.4, 4.0), 'schoen': (0.7, 2.2), 'jas': (2.0, 3.6), 'tas': (2.2, 3.9), 'thuis': (0.0, 1.8),
       'lijst': (0.8, 2.4), 'servies': (0.3, 1.9), 'markt': (2.0, 3.7), 'trui': (0.4, 2.0), 'lp': (1.8, 3.5), 'haul': (1.0, 2.8), 'laars': (0.0, 1.6), 'zijde': (1.6, 3.2)}
def video(name, lang, item, finds, first, second):
    if os.path.exists(f'{D}/{name}.mp4'): return
    plain(first, 'a.png'); boxed(second, 'b.png'); parts = []
    for i, n in enumerate(finds):
        part(clip(n), *CUT[n], 'a.png', f'p{i}.mov'); parts.append(f'p{i}.mov')
    part(f'app-{lang}-{item}.mp4', 0.3, float(open(f'end-{lang}-{item}.txt').read()), 'b.png', 'app.mov', audio='room.wav'); parts.append('app.mov')
    open('list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
    run('-f', 'concat', '-safe', '0', '-i', 'list.txt', '-c:v', 'copy', '-af', 'loudnorm=I=-18:TP=-2', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', f'{D}/{name}.mp4')
run('-stream_loop', '-1', '-i', clip('thuis'), '-t', '9', '-vn', '-af', 'volume=0.35', 'room.wav')
video('1-what-i-find-EN', 'en', 'jas', ['rek', 'shirt', 'schoen', 'jas'], 'What I find vs....', 'How I list it...')
video('2-wat-ik-vind-NL', 'nl', 'jas', ['jas', 'tas', 'rek', 'shirt'], 'Wat ik vind vs....', 'Hoe ik het online zet...')
video('3-het-leuke-deel-NL', 'nl', 'jas', ['schoen', 'tas', 'thuis'], 'Het leuke deel vs....', 'Het deel dat ik 1x doe...')
video('4-what-i-thrifted-EN', 'en', 'camera', ['lijst', 'servies', 'lp', 'markt'], 'what i thrifted vs....', 'how i list it...')
video('5-wat-ik-scoorde-NL', 'nl', 'kan', ['markt', 'lijst', 'lp', 'servies'], 'wat ik scoorde vs....', 'hoe ik het online zet...')
video('6-sweater-season-EN', 'en', 'trui', ['zijde', 'laars', 'trui'], 'what i thrifted vs....', 'how i list it...')
video('7-kringloop-NL', 'nl', 'trui', ['laars', 'zijde', 'jas', 'trui'], 'kringloopvondsten vs....', 'hoe ik ze online zet...')
video('8-the-haul-EN', 'en', 'lijst', ['haul', 'servies', 'lijst'], 'the haul vs....', 'listing it once...')
