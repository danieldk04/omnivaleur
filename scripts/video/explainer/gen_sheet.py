import sys
from mflux.models.common.config import ModelConfig
from mflux.models.z_image import ZImageTurbo
model = ZImageTurbo(model_config=ModelConfig.z_image_turbo(), model_path="filipstrand/Z-Image-Turbo-mflux-4bit")
P = ("Character pose sheet, six poses of the exact same claymation stop-motion man arranged in a clean grid of 3 columns and 2 rows, plain flat light grey background, plenty of space between figures. "
 "Same character in every pose: friendly young man, messy dark brown hair, big round eyes, mustard-yellow chunky knit sweater with white collar, dark trousers, plasticine texture with fingerprints. "
 "Poses: 1 arms stretched wide open surprised; 2 hands clasped in front serious; 3 one hand in pocket knowing smile; 4 both palms up shrugging; 5 pointing finger straight at the viewer; 6 thumbs up happy. Waist-up, no text, no labels.")
for seed in map(int, sys.argv[1:] or [7]):
    model.generate_image(seed=seed, prompt=P, num_inference_steps=9, height=1024, width=1536).save(f'sheet-{seed}.png'); print('ok', seed, flush=True)
