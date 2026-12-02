"""python cutout.py [naam..] (met ~/cut-venv): assets_c/<naam>/raw-<id>.png -> cut-<id>.png (RGBA, rembg isnet), rand 1 px kleiner tegen een lichte rand."""
import glob, os, sys
from rembg import remove, new_session
from PIL import Image, ImageFilter
s = new_session("isnet-general-use")
for n in (sys.argv[1:] or [os.path.basename(p) for p in glob.glob('assets_c/*')]):
    for raw in glob.glob(f'assets_c/{n}/raw-*.png'):
        out = raw.replace('raw-', 'cut-')
        if os.path.exists(out): continue
        o = remove(Image.open(raw).convert('RGB'), session=s)
        a = o.split()[3].filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.6)); o.putalpha(a); o.save(out); print('knip', out, flush=True)
