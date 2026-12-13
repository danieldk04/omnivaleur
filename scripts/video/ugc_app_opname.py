"""python ugc_app_opname.py en|nl jas|camera|kan|trui|lijst : neemt de nieuw-artikel-animatie van frontend/demo-dashboard.html op als beeldenreeks."""
import asyncio, sys, pathlib, base64, time, os, json
from playwright.async_api import async_playwright
lang, item = sys.argv[1], sys.argv[2]; H = os.path.expanduser
import glob, subprocess as sp
# item: (clip, seconde, uitsnede-y, titel/omschrijving en, titel/omschrijving nl)
ITEMS = {'jas': ('jas', 2.75, 330, ('Brown leather jacket', 'Vintage, size M, soft real leather'), ('Bruine leren jas', 'Vintage, maat M, soepel echt leer')),
         'camera': ('markt', 2.7, 560, ('Vintage film camera', '35mm, metal body, leather grip'), ('Oude analoge camera', '35mm, metalen body, leren grip')),
         'kan': ('servies', 1.0, 300, ('Hand painted ceramic jug', 'Vintage stoneware, ochre glaze'), ('Handbeschilderde kan', 'Vintage aardewerk, okergeel glazuur')),
         'trui': ('trui', 2.2, 560, ('Colourful wool sweater', 'Vintage knit, size L, chunky'), ('Bonte wollen trui', 'Vintage breisel, maat L, dik')),
         'lijst': ('lijst', 2.2, 330, ('Small gold picture frame', 'Vintage, ornate, with print'), ('Klein gouden lijstje', 'Vintage, sierrand, met prent'))}
clipn, sec, cy, en, nl = ITEMS[item]
src = glob.glob(H(f'~/Downloads/omnivaleur-ugc/clips/{clipn}/*.mp4'))[0]
sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', str(sec), '-i', src, '-frames:v', '1', '-vf', f'crop=704:520:0:{cy}', f'thumb-{item}.jpg'], check=True)
thumb = 'data:image/jpeg;base64,' + base64.b64encode(open(f'thumb-{item}.jpg', 'rb').read()).decode()
tag = f'{lang}-{item}'
T = {'en': dict(title='Brown leather jacket', desc='Vintage, size M, soft real leather', head='New item', labels=['Photo', 'Title', 'AI description', 'Publish to'], btn='Publish item', busy='Publishing…', ok='Publishing to 4 platforms', sub='Filled in once'),
     'nl': dict(title='Bruine leren jas', desc='Vintage, maat M, soepel echt leer', head='Nieuw artikel', labels=['Foto', 'Titel', 'AI-omschrijving', 'Plaatsen op'], btn='Artikel plaatsen', busy='Plaatsen…', ok='Wordt op 4 platforms geplaatst', sub='Eén keer ingevuld')}[lang]
T['title'], T['desc'] = en if lang == 'en' else nl
JS = """([T, thumb]) => {
  const q = s => document.querySelector(s);
  q('.demo-platform-chip[data-p="etsy"]').remove();
  q('.demo-modal-head span').textContent = T.head;
  document.querySelectorAll('.demo-field label').forEach((l, i) => l.textContent = T.labels[i]);
  const th = q('#demo-photo-thumb'); th.textContent = ''; th.style.background = `url(${thumb}) center/cover`;
  q('.demo-photo-drop').style.height = '215px'; q('#demo-photo-placeholder').textContent = '';
  const s = q('#demo-success').children; s[1].textContent = T.ok; s[2].textContent = T.sub;
  q('#demo-modal-overlay').classList.remove = () => {};  // venster open houden, anders springt het dashboard in beeld
  const type = window.typeInto;
  window.typeInto = (el, text, speed, cb) => type(el, el.id === 'demo-title-box' ? T.title : el.id === 'demo-desc-box' ? T.desc : text, speed, cb);
  const b = q('#demo-publish-btn');
  new MutationObserver(() => { if (b.textContent === 'Publish item' && T.btn !== 'Publish item') b.textContent = T.btn; if (b.textContent === 'Publishing…' && T.busy !== 'Publishing…') b.textContent = T.busy; }).observe(b, {childList: true});
  b.textContent = T.btn;
}"""
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(channel='chrome'); pg = await br.new_page(viewport={'width': 390, 'height': 693}, device_scale_factor=2)
        await pg.goto(pathlib.Path(H('~/Projects/omnivaleur/frontend/demo-dashboard.html')).as_uri())
        await pg.evaluate(JS, [T, thumb])
        await pg.wait_for_selector('#demo-modal-overlay.show', timeout=15000)
        os.makedirs(tag, exist_ok=True); t0 = time.time(); stamps = []; done = None
        while time.time() - t0 < 11 and (done is None or time.time() - t0 < done + 1.0):
            t = time.time() - t0; stamps.append(t)
            await pg.screenshot(path=f'{tag}/{len(stamps):04d}.jpg', type='jpeg', quality=88)
            if done is None and await pg.evaluate("document.querySelector('#demo-success').classList.contains('show')"): done = t
        t = stamps + [stamps[-1] + 0.05]
        open(f'{tag}/list.txt', 'w').write(''.join(f"file '{i+1:04d}.jpg'\nduration {max(t[i+1]-t[i], 0.01):.3f}\n" for i in range(len(stamps))))
        sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tag}/list.txt', '-vf', 'fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920',
                '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', f'app-{tag}.mp4'], check=True)
        open(f'end-{tag}.txt', 'w').write(f'{done + 0.8:.2f}'); print(tag, len(stamps), 'frames, klaar op', round(done, 2))
        await br.close()
asyncio.run(main())
