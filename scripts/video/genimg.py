import json, os, sys
from mflux.models.common.config import ModelConfig
from mflux.models.z_image import ZImageTurbo
D = json.load(open('week49b-shots.json')); only = sys.argv[1:] or list(D)
model = ZImageTurbo(model_config=ModelConfig.z_image_turbo(), model_path="filipstrand/Z-Image-Turbo-mflux-4bit")
for n in only:
    v = D[n]
    for i, (_, scene) in enumerate(v['shots']):
        out = f'img/{n}-{i}.png'
        if os.path.exists(out): continue
        prompt = f"{v['style']}. {v['who']}, {scene}. Vertical 9:16 composition, no text, no watermark."
        model.generate_image(seed=100 + i, prompt=prompt, num_inference_steps=9, height=1024, width=576).save(out)
        print('ok', out, flush=True)
