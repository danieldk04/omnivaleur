"""cut_sheet.py: knipt de 6 standen uit het karakterblad (sheet-7.png) en maakt per stand een transparante png in poses/."""
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
im = Image.open('sheet-7.png').convert('RGB'); a = np.asarray(im).astype(float)
H, W, _ = a.shape
border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]); bg = np.median(border, axis=0)
# achtergrond heeft een lichte kleurverloop: vergelijk met lokale mediaan van de rand via grote blur van de randpixels
dist = np.sqrt(((a - bg) ** 2).sum(axis=2))
is_bg = dist < 22
lab, n = ndi.label(is_bg)
edge_labels = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bgmask = np.isin(lab, list(edge_labels))
fg = ~bgmask
fg = ndi.binary_opening(fg, iterations=2); fg = ndi.binary_fill_holes(fg)
lab2, n2 = ndi.label(fg)
sizes = ndi.sum(fg, lab2, range(1, n2 + 1))
keep = [i + 1 for i, s in enumerate(sizes) if s > 20000]
print('figuren', len(keep), [int(sizes[k - 1]) for k in keep])
objs = ndi.find_objects(lab2)
names = {}
# volgorde: rij voor rij, links naar rechts
cands = []
for k in keep:
    sl = objs[k - 1]; cy = (sl[0].start + sl[0].stop) / 2; cx = (sl[1].start + sl[1].stop) / 2
    cands.append((0 if cy < H / 2 else 1, cx, k, sl))
cands.sort(key=lambda t: (t[0], t[1]))
order = ['arms-wide', 'serious', 'knowing', 'shrug', 'point', 'thumbs-up']
for name, (_, _, k, sl) in zip(order, cands):
    m = (lab2 == k).astype(np.uint8) * 255
    m = Image.fromarray(m).filter(ImageFilter.GaussianBlur(1.2))
    rgba = im.copy().convert('RGBA'); rgba.putalpha(m)
    y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
    pad = 6
    rgba = rgba.crop((max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad), min(H, y1 + pad)))
    rgba.save(f'poses/{name}.png'); print(name, rgba.size, (x0, y0, x1, y1))
