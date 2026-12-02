"""python genassets.py [naam..]: tekent per video personages (alleen persoon op effen achtergrond) en lege decors met Z-Image-Turbo (mflux), knipt de personages uit met rembg. -> assets_c/<naam>/<naam>-<id>.png (RGBA personage) of bg-<id>.png"""
import json, os, sys
from mflux.models.common.config import ModelConfig
from mflux.models.z_image import ZImageTurbo
A = json.load(open('week49c-assets.json')); only = sys.argv[1:] or list(A)
model = ZImageTurbo(model_config=ModelConfig.z_image_turbo(), model_path="filipstrand/Z-Image-Turbo-mflux-4bit")
for n in only:
    v = A[n]; os.makedirs(f'assets_c/{n}', exist_ok=True)
    for k, (cid, desc) in enumerate(v['chars'].items()):
        out = f'assets_c/{n}/raw-{cid}.png'
        if os.path.exists(out): continue
        p = f"{v['style']}. {desc}, waist-up portrait, centered, standing, plain solid light gray studio background, nothing else in the picture, no text, no watermark."
        model.generate_image(seed=300 + k, prompt=p, num_inference_steps=9, height=1024, width=576).save(out); print('ok', out, flush=True)
    for k, (bid, desc) in enumerate(v['bgs'].items()):
        out = f'assets_c/{n}/bg-{bid}.png'
        if os.path.exists(out): continue
        p = f"{v['style']}. {desc}. Vertical 9:16 composition, no text, no watermark."
        model.generate_image(seed=400 + k + int(os.environ.get('SEEDADD', 0)), prompt=p, num_inference_steps=9, height=1024, width=576).save(out); print('ok', out, flush=True)
