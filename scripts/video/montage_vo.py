"""POV-clips met Nederlandse voice-over (reeks 51, 17-12): de stem bepaalt de lengte van elk shot, ondertitels uit de woordtijden.
Uitvoer in ~/Downloads/omnivaleur-nl-week-51/: <naam>.mp4 (met zachte vrije muziek) en <naam>-tiktok.mp4 (zonder)."""
import os, sys, glob, wave, subprocess as sp, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'poly3d'))
from build import tts, decode, SR
CLIPS = os.path.expanduser('~/Downloads/omnivaleur-ugc/clips'); MUZ = os.path.expanduser('~/shorts-3d/reseller-short/music')
UIT = os.path.expanduser('~/Downloads/omnivaleur-nl-week-51'); FONT = '/System/Library/Fonts/Avenir Next Condensed.ttc'
def run(*a): sp.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', *a], check=True)
F = lambda s: ImageFont.truetype(FONT, s, index=8)

def laag(woorden, actief, kop):
    im = Image.new('RGBA', (1080, 1920)); d = ImageDraw.Draw(im)
    if kop:
        y = 330
        for t in kop:
            f = F(72); w = d.textlength(t, font=f)
            d.rounded_rectangle((540 - w / 2 - 26, y - 52, 540 + w / 2 + 26, y + 52), 16, fill=(0, 0, 0, 225))
            d.text((540, y), t, font=f, fill='white', anchor='mm'); y += 112
    size = 88; tekst = [w.upper() for w in woorden]
    while d.textlength(' '.join(tekst), font=F(size)) > 960: size -= 4
    f = F(size); x = 540 - d.textlength(' '.join(tekst), font=f) / 2
    for i, t in enumerate(tekst):
        d.text((x, 1240), t, font=f, fill=(255, 214, 40) if i == actief else 'white', anchor='lm', stroke_width=8, stroke_fill=(10, 10, 10))
        x += d.textlength(t + ' ', font=f)
    return im

def maak(naam, stem, kop, regels, muziek, tempo=1.1):
    os.makedirs(UIT, exist_ok=True); W = tempfile.mkdtemp(); delen = []; stemspoor = []; t_tot = 0
    for i, (clip, start, tekst) in enumerate(regels):
        x, woorden = decode(tts(stem, tekst, 'nl'), tempo); duur = round((len(x) / SR + 0.18) * 30) / 30
        stemspoor.append(np.pad(x, (0, max(0, int(duur * SR) - len(x))))[:int(duur * SR)])
        bron = glob.glob(f'{CLIPS}/{clip}/*.mp4')[0]
        beeld = f'{W}/b{i}.mp4'
        run('-ss', str(start), '-i', bron, '-t', str(duur), '-vf', 'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,tpad=stop_mode=clone:stop_duration=4', '-an', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', beeld)
        groepen = [woorden[k:k + 3] for k in range(0, len(woorden), 3)]
        inputs = ['-i', beeld]; filt = []; vorige = '0:v'; n = 0
        momenten = [(g, j) for g in groepen for j in range(len(g))]
        for m, (g, j) in enumerate(momenten):
            a = 0 if m == 0 else g[j][1]; b = momenten[m + 1][0][momenten[m + 1][1]][1] if m + 1 < len(momenten) else duur
            png = f'{W}/c{i}_{m}.png'; laag([w[0] for w in g], j, kop if i == 0 else None).save(png); inputs += ['-i', png]
            n += 1; filt.append(f"[{vorige}][{n}:v]overlay=enable='between(t,{a:.3f},{b - 0.001:.3f})'[v{n}]"); vorige = f'v{n}'
        uit = f'{W}/s{i}.mp4'
        run(*inputs, '-filter_complex', ';'.join(filt), '-map', f'[{vorige}]', '-t', str(duur), '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', uit)
        delen.append(f"file '{uit}'\n"); t_tot += duur
    open(f'{W}/l.txt', 'w').write(''.join(delen)); run('-f', 'concat', '-safe', '0', '-i', f'{W}/l.txt', '-c', 'copy', f'{W}/beeld.mp4')
    v = np.concatenate(stemspoor)
    with wave.open(f'{W}/stem.wav', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(v, -1, 1) * 32767).astype('<i2').tobytes())
    enc = ['-c:v', 'copy', '-c:a', 'aac', '-ar', '48000', '-ac', '2', '-b:a', '192k', '-shortest', '-movflags', '+faststart']
    run('-i', f'{W}/beeld.mp4', '-i', f'{W}/stem.wav', '-map', '0:v', '-map', '1:a', '-af', 'loudnorm=I=-15:TP=-1.5', *enc, f'{UIT}/omnivaleur-{naam}-tiktok.mp4')
    run('-i', f'{W}/beeld.mp4', '-i', f'{W}/stem.wav', '-i', f'{MUZ}/{muziek}.mp3', '-filter_complex',
        f'[2:a]volume=0.14,afade=t=out:st={t_tot - 0.6:.2f}:d=0.6[m];[1:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5[a]', '-map', '0:v', '-map', '[a]', *enc, f'{UIT}/omnivaleur-{naam}.mp4')
    print(naam, round(t_tot, 1), 's', sum(len(r[2]) for r in regels), 'tekens')

maak('nl-week51-checken', 'sarah', ['3 checks bij', 'de kringloop'], [
    ('rek', 0.3, 'Drie dingen die ik check voor ik iets meeneem.'),
    ('shirt', 0.2, 'Eén. Oksels en kraag. Vlek? Laten hangen.'),
    ('jas', 0.3, 'Twee. De rits. Helemaal open, helemaal dicht.'),
    ('trui', 0.2, 'Drie. Even ruiken. Ja, waar iedereen bij staat.'),
    ('zijde', 0.3, 'Muf wil er nog wel uit. Rook bijna niet.'),
    ('tas', 0.4, 'Welke check vergeet jij altijd?'),
], 'mixkit-282-lofi')
maak('nl-week51-kerstavond', 'will', ['kerstavond als', 'je verkoopt'], [
    ('thuis', 0.3, 'Kerstavond. Iedereen zit aan tafel.'),
    ('inpakken', 0.4, 'En jij zit op de grond met een rol tape.'),
    ('trui', 1.2, 'Want gisteren verkocht je een kersttrui.'),
    ('telefoon', 0.8, 'En de koper vraagt: komt die nog voor kerst?'),
    ('pakketjes', 0.3, 'Het is zes uur. Op kerstavond.'),
    ('telefoon', 2.0, 'Dus jij antwoordt: ja hoor. Voor kerst.'),
    ('stapel', 0.4, 'Welke kerst, heb je niet gezegd.'),
], 'mixkit-644-jazz')
