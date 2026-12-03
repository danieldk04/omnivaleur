"""mkvoice3.py <naam>: ElevenLabs v3 per zin, shots volgen de stem. Schrijft voice/<naam>.wav, voice/<naam>.words.json, voice/<naam>.shots.json"""
import json, os, sys, base64, urllib.request, subprocess, wave, numpy as np
name=sys.argv[1]; here=os.path.dirname(os.path.abspath(__file__))
S=json.load(open(f'{here}/scripts.json'))[name]; key=open(os.path.expanduser('~/.omnivaleur/elevenlabs-sleutel.txt')).read().strip()
OUT=os.path.expanduser('~/shorts-3d/reseller-short/voice'); os.makedirs(OUT,exist_ok=True)
VOICE=S.get('voice_id') or os.environ.get('VOICE_ID') or 'onwK4e9ZLuTAKqWW03F9'  # NL-video's (03-12-2026): eigen stem per script mogelijk
SR=48000; FPS=30; GAP=float(os.environ.get('GAP', 0.14)); LEAD=0.25; TEMPO=float(os.environ.get('TEMPO', 1.12))  # sneller tempo (Daniel 02-12): spraak 12% sneller, kortere pauzes
chunks=[]; words=[]; shots=[]; t=LEAD
for i,line in enumerate(S['lines']):
    body=json.dumps({"text":line,"model_id":"eleven_v3","voice_settings":{"stability":.4,"similarity_boost":.75,"style":.45,"use_speaker_boost":True}}).encode()
    req=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128",data=body,headers={"xi-api-key":key,"content-type":"application/json"})
    r=json.loads(urllib.request.urlopen(req,timeout=180).read()); tmp=f'{OUT}/_{name}.mp3'; open(tmp,'wb').write(base64.b64decode(r['audio_base64']))
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',tmp,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,dtype=np.float32)
    nz=np.where(np.abs(x)>.01)[0]; lo=max(0,nz[0]-int(.03*SR)); hi=min(len(x),nz[-1]+int(.1*SR)); x=x[lo:hi]; trim=lo/SR
    if TEMPO != 1.0: x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'atempo={TEMPO}','-f','f32le','-'],input=x.tobytes(),capture_output=True,check=True).stdout,dtype=np.float32)
    chunks.append((t,x)); dur=len(x)/SR
    al=r['alignment']; cur='';s0=0;pe=0;intag=False
    for c,s,e in zip(al['characters'],al['character_start_times_seconds'],al['character_end_times_seconds']):
        if c=='[': intag=True; continue
        if c==']': intag=False; continue
        if intag: continue  # emotietags niet als woord (03-12-2026)
        if c.isspace():
            if cur: words.append({'w':cur,'s':round(t+(s0-trim)/TEMPO,3),'e':round(t+(pe-trim)/TEMPO,3)}); cur=''
            continue
        if not cur: s0=s
        cur+=c; pe=e
    if cur: words.append({'w':cur,'s':round(t+(s0-trim)/TEMPO,3),'e':round(t+(pe-trim)/TEMPO,3)})
    a=round((t-0.12 if i else 0)*FPS); t+=dur+GAP; shots.append([a,round((t-0.12)*FPS)]); print(i,round(dur,2))
total=t+0.9; shots[-1][1]=round(total*FPS); out=np.zeros(int(total*SR),dtype=np.float32)
for t0,x in chunks: out[int(t0*SR):int(t0*SR)+len(x)]+=x
with wave.open(f'{OUT}/{name}.wav','wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(out,-1,1)*32767).astype('<i2').tobytes())
json.dump(words,open(f'{OUT}/{name}.words.json','w')); json.dump({'shots':shots,'total':shots[-1][1]},open(f'{OUT}/{name}.shots.json','w'))
print('totaal',round(total,1),'s')
