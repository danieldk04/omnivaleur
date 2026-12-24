import torch,torchaudio as ta,json,sys,time
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
m=ChatterboxMultilingualTTS.from_pretrained(device="mps"); L=json.load(open("v2/script.json"))["lines"]; t=time.time()
# (nummer, overdrijving, cfg, temperatuur): eerst de haak in drie smaken, daarna alles twee keer
plan=[(0,s,e,c,T) for s,e,c,T in ((1,.7,.4,.8),(2,1.0,.3,.85),(3,1.3,.3,.9))]+[(i,1,.8,.35,.8) for i in range(1,len(L))]+[(i,2,1.05,.3,.85) for i in range(1,len(L))]
for i,s,e,c,T in plan:
    torch.manual_seed(100*s+i); w=m.generate(L[i],language_id="nl",audio_prompt_path="ref-echt.wav",exaggeration=e,cfg_weight=c,temperature=T); ta.save(f"v2/r{s}-{i:02d}.wav",w,m.sr); print(i,s,round(w.shape[-1]/m.sr,1),"s",round(time.time()-t),flush=True)
print("KLAAR",flush=True)
