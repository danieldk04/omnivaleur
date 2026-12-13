"""Montage 'twee keer verkocht': vier sprekende Freefield-scenes + terugspoelen + eindkaart. Draaien in een lege werkmap."""
import os, json, subprocess as sp, urllib.request
from PIL import Image, ImageDraw, ImageFont
H = os.path.expanduser
D = H('~/Downloads/omnivaleur-twee-keer-verkocht'); FONT = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
ASSET = H('~/Projects/omnivaleur/scripts/video/assets/'); MUS = H('~/shorts-3d/reseller-short/music/mixkit-135-lofi.mp3')
def run(*a): sp.run(['ffmpeg', '-y', '-v', 'error', *a], check=True)
def text(d, t, y, size, fill, stroke=0):
    while d.textlength(t, font=ImageFont.truetype(FONT, size)) > 960: size -= 2
    d.text((540, y), t, font=ImageFont.truetype(FONT, size), fill=fill, anchor='mm', stroke_width=stroke, stroke_fill='black')
def seg(clip, a, b, out, top=(), sub=(), zoom=1.0, cy=.5, speed=1.0, reverse=False):
    src = sp.run(['find', f'{D}/clips/{clip}', '-name', '*.mp4'], capture_output=True, text=True).stdout.split('\n')[0]
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(top): text(d, l, 230 + i * 110, 94, 'white', 11)
    for i, l in enumerate(sub): text(d, l, 1420 + i * 90, 70, (255, 224, 80), 9)
    im.save('cap.png')
    w, h = int(1080 * zoom / 2) * 2, int(1920 * zoom / 2) * 2
    v = f'trim={a}:{b},setpts=PTS-STARTPTS' + (',reverse' if reverse else '') + f',setpts=PTS/{speed},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920:(iw-1080)/2:(ih-1920)*{cy},fps=24'
    au = f'atrim={a}:{b},asetpts=PTS-STARTPTS' + (',areverse' if reverse else '')
    s = speed
    while s > 2: au += ',atempo=2'; s /= 2
    au += f',atempo={s},aresample=48000,aformat=channel_layouts=stereo'
    run('-i', src, '-i', 'cap.png', '-filter_complex', f'[0:v]{v}[b];[b][1:v]overlay[v];[0:a]{au}[a]', '-map', '[v]', '-map', '[a]',
        '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', out)
def endcard(out, secs):
    im = Image.new('RGB', (1080, 1920), (10, 25, 54)); d = ImageDraw.Draw(im)
    mk = Image.open(ASSET + 'mark.png').convert('RGBA'); mk.thumbnail((170, 170)); im.paste(mk, ((1080 - mk.width) // 2, 220), mk)
    text(d, 'Verkocht op Vinted?', 510, 80, 'white'); text(d, 'Marktplaats gaat vanzelf offline.', 620, 70, (133, 237, 188))
    dash = Image.open(ASSET + 'dashboard-overview.webp').convert('RGB').crop((225, 420, 985, 683))
    im.paste(dash.resize((1000, int(1000 * dash.height / dash.width)), Image.LANCZOS), (40, 790))
    text(d, '7 dagen gratis', 1340, 88, 'white'); text(d, 'omnivaleur.com', 1460, 62, (255, 210, 63))
    text(d, 'Chrome met onze uitbreiding moet aanstaan.', 1600, 34, (150, 165, 195)); im.save('end.png')
    run('-loop', '1', '-t', str(secs), '-i', 'end.png', '-f', 'lavfi', '-t', str(secs), '-i', 'anullsrc=r=48000:cl=stereo', '-r', '24',
        '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', out)
def dur(p): return float(sp.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
def voice(t):
    if not os.path.exists('vo.mp3'):
        key = open(H('~/.omnivaleur/elevenlabs-sleutel.txt')).read().strip()
        body = json.dumps({'text': t, 'model_id': 'eleven_v3', 'voice_settings': {'stability': .5, 'similarity_boost': .75, 'style': .3}}).encode()
        req = urllib.request.Request('https://api.elevenlabs.io/v1/text-to-speech/IKne3meq5aSn9XLyUdCD?output_format=mp3_44100_128', data=body,
                                     headers={'xi-api-key': key, 'content-type': 'application/json'})
        open('vo.mp3', 'wb').write(urllib.request.urlopen(req, timeout=180).read())
    return 'vo.mp3'
def tone(out, notes):  # eenvoudige meldingstoon / deurbel
    inp = []; f = []
    for i, (hz, at, long) in enumerate(notes):
        inp += ['-f', 'lavfi', '-t', str(long), '-i', f'sine=frequency={hz}:sample_rate=48000']
        f.append(f'[{i}]afade=t=out:st=0.02:d={long - .02},adelay={int(at * 1000)}[n{i}]')
    f.append(''.join(f'[n{i}]' for i in range(len(notes))) + f'amix=inputs={len(notes)}:normalize=0,aformat=channel_layouts=stereo')
    run(*inp, '-filter_complex', ';'.join(f), out)

seg('4', 1.0, 3.45, 's3.mov', sub=['Ik heb er maar één.'], zoom=1.12, cy=.3)
seg('1', 0.6, 4.0, 's0.mov', top=['Eén jas.', 'Twee kopers.'], sub=['Verkocht!', 'Eindelijk is die jas weg.'])
seg('2', 0.4, 4.04, 's1.mov', sub=['Nee.', 'Op Marktplaats ook verkocht?'], zoom=1.08)
seg('3-62', 1.6, 4.04, 's2.mov', sub=['Hallo, ik kom voor de jas.'])
for n, (c, a, b) in enumerate([('4', 1.0, 3.45), ('3-62', 1.6, 4.0), ('2', .4, 4.0)]):
    seg(c, a, b, f'r{n}.mov', top=['Even terug...'], speed=8, reverse=True)
speech = voice('Met Omnivaleur gaat de andere advertentie vanzelf offline.')
endcard('s4.mov', round(dur(speech) + 1.0, 2))
order = ['s0', 's1', 's2', 's3', 'r0', 'r1', 'r2', 's4']
open('list.txt', 'w').write(''.join(f"file '{s}.mov'\n" for s in order))
run('-f', 'concat', '-safe', '0', '-i', 'list.txt', '-c', 'copy', 'cat.mov')
start = {s: sum(dur(f'{x}.mov') for x in order[:i]) for i, s in enumerate(order)}
tone('ding.wav', [(1320, 0, .35), (1760, .12, .45)]); tone('bel.wav', [(784, 0, .7), (622, .45, .9)])
extra = [('ding.wav', .15, .5), ('ding.wav', start['s1'] + .25, .6), ('bel.wav', start['s2'], .6), (speech, start['s4'] + .35, 1.4)]
inp = ['-i', 'cat.mov', '-stream_loop', '-1', '-i', MUS]; f = ['[0:a]volume=1.2[fx]', '[1:a]volume=0.07,aresample=48000,aformat=channel_layouts=stereo[mu]']; mix = '[fx][mu]'
for k, (p, at, vol) in enumerate(extra):
    ms = int(at * 1000); inp += ['-i', p]; f.append(f'[{k+2}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[x{k}]'); mix += f'[x{k}]'
f.append(f'{mix}amix=inputs={2+len(extra)}:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=9[a]')
run(*inp, '-filter_complex', ';'.join(f), '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', f'{D}/twee-keer-verkocht.mp4')
print(dur(f'{D}/twee-keer-verkocht.mp4'))
