"""Week 51, realistische video's (Engels): vier verschillende vormen op de bestaande Freefield-clips.
PAYOFF met bait hook, TIERLIJST, GESPREK met lus, NIVEAUS. Zelfde helpers als montage_vormen.py (die draait bij import, daarom een kopie).
Uitvoer in ~/Downloads/omnivaleur-week-51/: <naam>.mp4 (met vrije muziek) en <naam>-tiktok.mp4 (alleen omgevingsgeluid)."""
import os, glob, subprocess as sp, tempfile
from PIL import Image, ImageDraw, ImageFont
D = os.path.expanduser('~/Downloads/omnivaleur-ugc')
OUT = os.path.expanduser('~/Downloads/omnivaleur-week-51')
MUZIEK = os.path.expanduser('~/shorts-3d/reseller-short/music')
FONT = '/System/Library/Fonts/Avenir Next Condensed.ttc'
os.makedirs(OUT, exist_ok=True)
def run(*a): sp.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', *a], check=True)
def clip(n): return glob.glob(f'{D}/clips/{n}/*.mp4')[0]
def font(s, i=2): return ImageFont.truetype(FONT, s, index=i)

def kop(d, regels, y=430, size=72):
    f = font(size)
    for t in regels:
        w = d.textlength(t, font=f)
        d.rounded_rectangle((540 - w / 2 - 26, y - size * .72, 540 + w / 2 + 26, y + size * .72), 16, fill=(0, 0, 0, 225))
        d.text((540, y), t, font=f, fill='white', anchor='mm'); y += size * 1.55

def bal(d, t, y, ik):
    f = font(62); w = d.textlength(t, font=f)
    if ik:
        d.rounded_rectangle((970 - w - 76, y - 62, 970, y + 62), 52, fill=(31, 122, 108, 245)); d.text((932, y), t, font=f, fill='white', anchor='rm')
    else:
        d.rounded_rectangle((110, y - 62, 110 + w + 76, y + 62), 52, fill=(255, 255, 255, 245)); d.text((148, y), t, font=f, fill=(20, 20, 20), anchor='lm')

TIER = {'S': (255, 127, 127), 'A': (255, 191, 127), 'B': (255, 223, 127), 'C': (255, 255, 127), 'D': (191, 255, 127), 'F': (127, 255, 127)}
def tier(d, letter, text, y=430):
    f = font(70); g = font(120, 1); w = d.textlength(text, font=f)
    x0 = 540 - (w + 170) / 2
    d.rounded_rectangle((x0, y - 70, x0 + 140, y + 70), 14, fill=TIER[letter] + (255,)); d.text((x0 + 70, y), letter, font=g, fill=(20, 20, 20), anchor='mm')
    d.rounded_rectangle((x0 + 150, y - 52, x0 + 170 + w, y + 52), 14, fill=(0, 0, 0, 225)); d.text((x0 + 160, y), text, font=f, fill='white', anchor='lm')

def laag(regels=(), chat=(), tier_=None, y=430):
    im = Image.new('RGBA', (1080, 1920)); d = ImageDraw.Draw(im)
    if tier_: tier(d, *tier_, y=y)
    else: kop(d, regels, y)
    cy = 1180
    for wie, t in chat:
        bal(d, t, cy, wie == 'ik'); cy += 150
    return im

def video(naam, delen, muziek, begin=0):
    w = tempfile.mkdtemp(); lijst = []
    for i, (n, a, t, im) in enumerate(delen):
        im.save(f'{w}/o{i}.png')
        run('-ss', str(a), '-t', str(t), '-i', clip(n), '-i', f'{w}/o{i}.png', '-filter_complex',
            '[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,noise=alls=4:allf=t[v0];[v0][1:v]overlay[v]',
            '-map', '[v]', '-map', '0:a', '-t', str(t), '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', '-ar', '48000', '-ac', '2', f'{w}/s{i}.mov')
        lijst.append(f"file '{w}/s{i}.mov'\n")
    open(f'{w}/list.txt', 'w').write(''.join(lijst))
    run('-f', 'concat', '-safe', '0', '-i', f'{w}/list.txt', '-c:v', 'copy', '-af', 'loudnorm=I=-18:TP=-2', '-c:a', 'aac', '-ar', '48000', '-b:a', '160k', '-movflags', '+faststart', f'{OUT}/{naam}-tiktok.mp4')
    totaal = sum(x[2] for x in delen)
    run('-i', f'{OUT}/{naam}-tiktok.mp4', '-ss', str(begin), '-i', f'{MUZIEK}/{muziek}.mp3', '-filter_complex',
        f'[0:a]volume=0.45[a0];[1:a]volume=0.9,afade=t=out:st={totaal - 0.6:.2f}:d=0.6[a1];[a0][a1]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5[a]',
        '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-ar', '48000', '-b:a', '160k', '-movflags', '+faststart', f'{OUT}/{naam}.mp4')

if __name__ == '__main__':
    # 1. PAYOFF met bait hook: het eind staat vooraan, dan terug naar het begin
    video('w51-1-nine-parcels', [
        ('pakketjes', 0.0, 2.0, laag(['9 parcels.', '0 tape.'])),
        ('haul', 0.4, 1.7, laag(['rewind. sunday morning.'])),
        ('inpakken', 0.3, 1.9, laag(['wrapped all nine.', 'felt great.'])),
        ('pakketjes', 1.2, 1.6, laag(['reaches for the tape'])),
        ('inpakken', 2.2, 1.7, laag(['tape: not there'])),
        ('inpakken', 0.0, 2.4, laag(['found it.', 'stuck to my sleeve.'])),
    ], 'mixkit-872-funk')
    # 2. TIERLIJST
    video('w51-2-reseller-tier-list', [
        ('jas', 0.2, 1.9, laag(tier_=('S', 'finding the one'))),
        ('foto', 0.5, 1.8, laag(tier_=('B', 'taking the photos'))),
        ('meten', 0.8, 1.7, laag(tier_=('C', 'measuring it. again.'))),
        ('lijst', 0.4, 1.8, laag(tier_=('F', 'typing it 4 times'))),
        ('telefoon', 1.2, 1.8, laag(['"last price?"'], tier_=('F', '"last price?"'))),
        ('pakketjes', 0.4, 2.2, laag(['which one is yours?'])),
    ], 'mixkit-480-chill', 2)
    # 3. GESPREK met lus: begint en eindigt met dezelfde zin
    video('w51-3-just-one-look', [
        ('rek', 0.2, 2.0, laag(['me: just a quick look'])),
        ('jas', 0.6, 1.8, laag(['me: one jacket, tops'], [('zij', 'you said that last time')])),
        ('schoen', 0.4, 1.9, laag(['my back:'], [('zij', 'you are holding 14 things')])),
        ('tas', 0.8, 1.8, laag(['my wallet:'], [('zij', 'please stop')])),
        ('haul', 0.8, 1.9, laag(['3 hours later'], [('zij', 'can we go home?'), ('ik', 'just one more')])),
        ('rek', 2.0, 2.0, laag(['me: just a quick look'])),
    ], 'mixkit-801-acoustic', 3)
    # 4. NIVEAUS: steeds absurder, het laatste is de clou
    video('w51-4-reseller-levels', [
        ('shirt', 0.3, 1.9, laag(['reseller level 1:', 'checks the tag'])),
        ('schoen', 0.6, 1.8, laag(['level 2:', 'checks inside the shoe'])),
        ('jas', 0.8, 1.8, laag(['level 3:', 'smells the jacket'])),
        ('laars', 0.4, 1.8, laag(['level 4:', 'knows the brand', 'from the stitching'])),
        ('telefoon', 1.0, 2.6, laag(['level 5:', 'googling it at the till', 'with a queue behind me'])),
    ], 'mixkit-1140-funk', 1)
