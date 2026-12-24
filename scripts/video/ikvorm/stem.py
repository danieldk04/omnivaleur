import torch,torchaudio as ta,json,sys,time
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
torch.manual_seed(int(sys.argv[1])); m=ChatterboxMultilingualTTS.from_pretrained(device="mps"); L=json.load(open("script.json"))["lines"]; idx=[int(x) for x in sys.argv[2].split(",")] if len(sys.argv)>2 else range(len(L)); t=time.time()
for i in idx:
    w=m.generate(L[i],language_id="nl",audio_prompt_path="ref.wav",exaggeration=0.5,cfg_weight=0.35,temperature=0.7); ta.save(f"r{sys.argv[1]}-{i:02d}.wav",w,m.sr); print(i,round(w.shape[-1]/m.sr,1),"s",round(time.time()-t),flush=True)
