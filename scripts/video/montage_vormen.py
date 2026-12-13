"""Drie UGC-vormen naast 'vs': ergernissen (lijst), 'is hij er nog' (chatgrap) en 'dat verkoop je nooit' (stapel).
Draai in een lege werkmap; clips komen uit ~/Downloads/omnivaleur-ugc/clips/<naam>/. Geen stem, geen oproep.
Uitvoer per video: <naam>.mp4 (met vrije muziek, voor Instagram en YouTube) en <naam>-tiktok.mp4 (alleen omgevingsgeluid,
TikTok krijgt via Schedchie een nummer uit de Commercial Music Library)."""
import os, glob, subprocess as sp
from PIL import Image, ImageDraw, ImageFont
D = os.path.expanduser('~/Downloads/omnivaleur-ugc')
MUZIEK = os.path.expanduser('~/shorts-3d/reseller-short/music')
FONT = '/System/Library/Fonts/Avenir Next Condensed.ttc'
def run(*a): sp.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', *a], check=True)
def clip(n): return glob.glob(f'{D}/clips/{n}/*.mp4')[0]
def font(s): return ImageFont.truetype(FONT, s, index=2)


def kop(d, regels, y, size=72):  # zwart label per regel, zoals de tekstfunctie van TikTok
    f = font(size)
    for t in regels:
        w = d.textlength(t, font=f)
        d.rounded_rectangle((540 - w / 2 - 26, y - size * .72, 540 + w / 2 + 26, y + size * .72), 16, fill=(0, 0, 0, 225))
        d.text((540, y), t, font=f, fill='white', anchor='mm'); y += size * 1.55


def bericht(d, t, y):  # binnenkomend chatballonnetje
    f = font(62); w = d.textlength(t, font=f)
    d.rounded_rectangle((110, y - 62, 110 + w + 76, y + 62), 52, fill=(255, 255, 255, 245))
    d.text((148, y), t, font=f, fill=(20, 20, 20), anchor='lm')


def antwoord(d, t, y):  # eigen antwoord, rechts
    f = font(62); w = d.textlength(t, font=f)
    d.rounded_rectangle((970 - w - 76, y - 62, 970, y + 62), 52, fill=(31, 122, 108, 245))
    d.text((932, y), t, font=f, fill='white', anchor='rm')


def laag(kopregels=(), chat=(), y=430):
    im = Image.new('RGBA', (1080, 1920)); d = ImageDraw.Draw(im)
    kop(d, kopregels, y)
    cy = 1180
    for wie, t in chat:
        (bericht if wie == 'zij' else antwoord)(d, t, cy); cy += 150
    return im


def video(naam, delen, muziek, begin=0):
    """delen: (clip, start, duur, overlay)"""
    lijst = []
    for i, (n, a, t, im) in enumerate(delen):
        im.save(f'o{i}.png')
        run('-ss', str(a), '-t', str(t), '-i', clip(n), '-i', f'o{i}.png', '-filter_complex',
            '[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,noise=alls=4:allf=t[v0];[v0][1:v]overlay[v]',
            '-map', '[v]', '-map', '0:a', '-t', str(t), '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', '-ar', '48000', '-ac', '2', f's{i}.mov')
        lijst.append(f"file 's{i}.mov'\n")
    open('list.txt', 'w').write(''.join(lijst))
    run('-f', 'concat', '-safe', '0', '-i', 'list.txt', '-c:v', 'copy', '-af', 'loudnorm=I=-18:TP=-2', '-c:a', 'aac', '-ar', '48000', '-b:a', '160k', '-movflags', '+faststart', f'{D}/{naam}-tiktok.mp4')
    totaal = sum(x[2] for x in delen)
    run('-i', f'{D}/{naam}-tiktok.mp4', '-ss', str(begin), '-i', f'{MUZIEK}/{muziek}.mp3', '-filter_complex',
        f'[0:a]volume=0.45[a0];[1:a]volume=0.9,afade=t=out:st={totaal - 0.6:.2f}:d=0.6[a1];[a0][a1]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5[a]',
        '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-ar', '48000', '-b:a', '160k', '-movflags', '+faststart', f'{D}/{naam}.mp4')


K = ['dingen waar ik', 'gek van word als', 'verkoper']
video('9-ergernissen-NL', [
    ('telefoon', 0.2, 1.7, laag(K)),
    ('telefoon', 1.9, 2.0, laag(['1. "laatste prijs?"'], [('zij', 'wat is je laatste prijs?')])),
    ('meten', 1.0, 2.0, laag(['2. ’s avonds alles', 'nog opmeten'])),
    ('lijst', 0.6, 1.8, laag(['3. vier keer', 'dezelfde foto uploaden'])),
    ('inpakken', 0.5, 2.0, laag(['4. tape kwijt'])),
    ('pakketjes', 0.4, 2.2, laag(['welke is die van jou?'])),
], 'mixkit-872-funk')
video('10-is-hij-er-nog-NL', [
    ('deurjas', 0.0, 2.6, laag(chat=[('zij', 'is de jas er nog?')])),
    ('telefoon', 1.2, 1.8, laag(chat=[('zij', 'is de jas er nog?'), ('ik', 'ja hoor!')])),
    ('deurjas', 1.4, 2.4, laag(['3 dagen later'])),
    ('telefoon', 2.2, 1.6, laag(['eindelijk, een berichtje'])),
    ('deurjas', 2.0, 2.6, laag(chat=[('zij', 'is de jas er nog?')])),
], 'mixkit-135-lofi', 4)
video('11-dat-verkoop-je-nooit-NL', [
    ('stapel', 0.0, 2.8, laag(['"dat verkoop je', 'nooit allemaal"'])),
    ('lijst', 1.0, 1.3, laag(['oké.'])),
    ('meten', 2.0, 1.2, laag()),
    ('inpakken', 1.2, 1.2, laag()),
    ('haul', 1.0, 1.2, laag()),
    ('inpakken', 2.6, 1.0, laag()),
    ('pakketjes', 0.2, 2.8, laag(['ik ben begonnen.'])),
], 'mixkit-644-jazz', 6)

# 'wat ik vind vs' uit montage_ugc.py: zelfde beeld, muziek erbij voor Instagram en YouTube
src = f'{D}/2-wat-ik-vind-NL.mp4'
if not os.path.exists(f'{D}/2-wat-ik-vind-NL-tiktok.mp4'):
    os.rename(src, f'{D}/2-wat-ik-vind-NL-tiktok.mp4')
    run('-i', f'{D}/2-wat-ik-vind-NL-tiktok.mp4', '-i', f'{MUZIEK}/mixkit-480-chill.mp3', '-filter_complex',
        '[0:a]volume=0.45[a0];[1:a]volume=0.9[a1];[a0][a1]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5[a]',
        '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-ar', '48000', '-b:a', '160k', '-movflags', '+faststart', src)
