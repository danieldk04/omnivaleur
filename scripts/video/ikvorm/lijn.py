# python3.13 lijn.py <script.json> <opname.wav>...: woordtijden voor "heel" in montage.py
import json,re,sys,difflib
from faster_whisper import WhisperModel
m=WhisperModel("small",compute_type="int8",cpu_threads=6); L=json.load(open(sys.argv[1]))["lines"]; nz=lambda x:re.sub(r"[^a-z0-9]","",x.lower().replace("é","e").replace("ó","o"))
for f in sys.argv[2:]:
    s,i=m.transcribe(f,language="nl",word_timestamps=True,initial_prompt=" ".join(L)); W=[(w.word.strip(),w.start,w.end) for q in s for w in q.words]; _,i2=m.transcribe(f); a=[nz(w) for l in L for w in l.split()]; b=[nz(w[0]) for w in W]; tm=[None]*len(a)
    for k in difflib.SequenceMatcher(None,a,b,False).get_matching_blocks():
        for q in range(k.size): tm[k.a+q]=W[k.b+q][1:]
    n=0; at=[]
    for l in L:
        k=len(l.split()); t=[x for x in tm[n:n+k] if x]; at.append((t[0][0],t[-1][1]) if t else None); n+=k
    json.dump(dict(at=at,words=[(w,x) for w,x in zip([w for l in L for w in l.split()],tm)]),open(f[:-4]+".json","w")); print(f,"nl",round(dict(i2.all_language_probs).get("nl",0),2),"herkend",sum(x is not None for x in tm),"/",len(tm),"w/s",round(len(a)/(at[-1][1]-at[0][0]),2),[tuple(round(z,1) for z in x) for x in at]); print("  "," ".join(w[0] for w in W))
