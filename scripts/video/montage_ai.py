"""python montage.py lawine|jas -> ~/Downloads/omnivaleur-stijlproef-13-12/test-<naam>.mp4"""
import sys, os, json, base64, subprocess as sp, urllib.request
from PIL import Image, ImageDraw, ImageFont
H = os.path.expanduser
D = H('~/Downloads/omnivaleur-stijlproef-13-12'); FONT = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
ASSET = H('~/Projects/omnivaleur/scripts/video/assets/'); MUS = H('~/shorts-3d/reseller-short/music/')
def run(*a): sp.run(['ffmpeg', '-y', '-v', 'error', *a], check=True)
def center(d, text, y, size, fill, stroke=0):
    f = ImageFont.truetype(FONT, size)
    d.text((540, y), text, font=f, fill=fill, anchor='mm', stroke_width=stroke, stroke_fill='black')
def caption(lines, p, y=300):
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        s = 92
        while d.textlength(l, font=ImageFont.truetype(FONT, s)) > 940: s -= 2
        center(d, l, y + i * 108, s, 'white', 11)
    im.save(p)
def seg(src, a, b, zoom, lines, out, speed=1.0, reverse=False, cy=.5):
    caption(lines, 'cap.png')
    v = f'trim={a}:{b},setpts=(PTS-STARTPTS)' + (',reverse' if reverse else '') + f',setpts=PTS/{speed}'
    w, h = int(1080 * zoom / 2) * 2, int(1920 * zoom / 2) * 2
    v += f',scale={w}:{h}:flags=lanczos,crop=1080:1920:(iw-1080)/2:(ih-1920)*{cy},unsharp=5:5:0.4,fps=24'
    au = f'atrim={a}:{b},asetpts=PTS-STARTPTS' + (',areverse' if reverse else '')
    s = speed
    while s > 2: au += ',atempo=2'; s /= 2
    au += f',atempo={s},aresample=48000,aformat=channel_layouts=stereo'
    run('-i', src, '-i', 'cap.png', '-filter_complex', f'[0:v]{v}[b];[b][1:v]overlay[v];[0:a]{au}[a]', '-map', '[v]', '-map', '[a]',
        '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', out)
def endcard(top, cta, out, secs=2.2):
    im = Image.new('RGB', (1080, 1920), (10, 25, 54)); d = ImageDraw.Draw(im)
    mk = Image.open(ASSET + 'mark.png').convert('RGBA'); mk.thumbnail((170, 170)); im.paste(mk, ((1080 - mk.width) // 2, 230), mk)
    center(d, top[0], 520, 78, 'white'); center(d, top[1], 620, 78, 'white')
    dash = Image.open(ASSET + 'dashboard-overview.webp').convert('RGB').crop((225, 420, 985, 683))
    dash = dash.resize((1000, int(1000 * dash.height / dash.width)), Image.LANCZOS); im.paste(dash, (40, 790))
    center(d, cta, 1360, 88, (133, 237, 188)); center(d, 'omnivaleur.com', 1480, 60, (255, 210, 63)); im.save('end.png')
    run('-loop', '1', '-t', str(secs), '-i', 'end.png', '-f', 'lavfi', '-t', str(secs), '-i', 'anullsrc=r=48000:cl=stereo', '-r', '24',
        '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', out)
def voice(i, text):
    p = f'vo{i}.mp3'
    if not os.path.exists(p):
        key = open(H('~/.omnivaleur/elevenlabs-sleutel.txt')).read().strip()
        body = json.dumps({'text': text, 'model_id': 'eleven_v3', 'voice_settings': {'stability': .4, 'similarity_boost': .75, 'style': .5}}).encode()
        req = urllib.request.Request('https://api.elevenlabs.io/v1/text-to-speech/IKne3meq5aSn9XLyUdCD?output_format=mp3_44100_128', data=body,
                                     headers={'xi-api-key': key, 'content-type': 'application/json'})
        open(p, 'wb').write(urllib.request.urlopen(req, timeout=180).read())
    return p
name = sys.argv[1]; src = f'{D}/ruw/{name}.mp4'
if name == 'lawine':
    seg(src, 0.0, 3.8, 1.0, ['"I\'ll list it', 'tomorrow."'], 's0.mov')
    seg(src, 0.0, 3.8, 1.0, ['rewind'], 's1.mov', speed=4.5, reverse=True)
    seg(src, 0.3, 2.3, 1.7, ['every. single. time.'], 's2.mov', speed=.8, cy=.42)
    seg(src, 5.7, 8.0, 1.0, ['List it once.', 'Today.'], 's3.mov')
    endcard(['List once.', 'Sell everywhere.'], '7 days free', 's4.mov')
    segs, track, vo = 5, 'mixkit-872-funk.mp3', []
else:
    seg(src, 0.0, 1.8, 1.0, ['Dag 94.'], 's0.mov')
    seg(src, 1.8, 4.2, 1.45, ['Ik hang hier al', 'sinds september.'], 's1.mov', cy=.46)
    seg(src, 4.2, 5.8, 1.0, ['Niemand ziet mij.'], 's2.mov')
    seg(src, 5.8, 8.0, 1.2, ['Eén foto.', 'Meer vraag ik niet.'], 's3.mov', cy=.4)
    endcard(['Eén keer online zetten.', 'Overal te koop.'], '7 dagen gratis', 's4.mov')
    segs, track = 5, 'mixkit-135-lofi.mp3'
    vo = [(voice(0, '[sighs] Pssst.'), 500), (voice(1, '[tired] Ik hang hier al sinds september.'), 2000),
          (voice(2, '[sad] Niemand ziet mij.'), 4350), (voice(3, '[pleading] Eén foto. Meer vraag ik niet.'), 5900)]
open('list.txt', 'w').write(''.join(f"file 's{i}.mov'\n" for i in range(segs)))
run('-f', 'concat', '-safe', '0', '-i', 'list.txt', '-c', 'copy', 'cat.mov')
inp = ['-i', 'cat.mov', '-i', MUS + track]; f = ['[0:a]volume=%s[fx]' % ('0.45' if vo else '1.0'), '[1:a]volume=%s,aresample=48000[mu]' % ('0.10' if vo else '0.22')]; mix = '[fx][mu]'
for k, (p, ms) in enumerate(vo):
    inp += ['-i', p]; f.append(f'[{k+2}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},volume=1.5[v{k}]'); mix += f'[v{k}]'
f.append(f'{mix}amix=inputs={2+len(vo)}:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=9[a]')
run(*inp, '-filter_complex', ';'.join(f), '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', f'{D}/test-{name}.mp4')
for p in vo: print(p[0], sp.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p[0]], capture_output=True, text=True).stdout.strip(), 's')
