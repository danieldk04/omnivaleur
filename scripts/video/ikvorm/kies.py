import json,re,glob,shutil,difflib,wave,sys
from faster_whisper import WhisperModel
m=WhisperModel("small",compute_type="int8",cpu_threads=5); L=json.load(open(sys.argv[1]+"/script.json"))["lines"]; nz=lambda x:re.sub(r"[^a-z0-9 ]","",x.lower().replace("344","driehonderdvierenveertig").replace("2dehands","tweedehands").replace("1 ","een ").replace("é","e")).split()
for i,l in enumerate(L):
    best=None
    for f in sorted(glob.glob(f"{sys.argv[1]}/r*-{i:02d}.wav")):
        s,inf=m.transcribe(f,language="nl"); s=list(s); h=" ".join(x.text.strip() for x in s); a,b=nz(l),nz(h); r=difflib.SequenceMatcher(None,a,b).ratio(); p=sum(x.avg_logprob for x in s)/max(1,len(s)); w=len(l.split())/inf.duration; sc=r+.25*p-(.3 if w>4.6 else 0)
        print(i,f,round(r,2),round(p,2),round(w,1),"w/s",h)
        if best is None or sc>best[0]: best=(sc,f)
    shutil.copy(best[1],f"{sys.argv[1]}/stem/{i:02d}.wav"); print("   ->",best[1])
