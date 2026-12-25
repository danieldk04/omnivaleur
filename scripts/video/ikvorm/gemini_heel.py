# python3.13 gemini_heel.py lijst | <model> <stem> <uit.wav> <script.json>: hele tekst in een opname
import json,re,os,sys,base64,urllib.request,urllib.error,wave
key=re.sub(r'^[A-Za-z_]*=','',open(os.path.expanduser('~/.omnivaleur/gemini-gratis.txt')).read().strip()); B='https://generativelanguage.googleapis.com/v1beta/'
H={'x-goog-api-key':key,'content-type':'application/json'}
if sys.argv[1]=='lijst':
    d=json.load(urllib.request.urlopen(urllib.request.Request(B+'models?pageSize=200',headers=H),timeout=30)); print([m['name'] for m in d['models'] if 'tts' in m['name'] or 'audio' in m['name']]); sys.exit()
model,stem,uit,scr=sys.argv[1:5]; L=json.load(open(scr))['lines']
S=json.load(open(scr)); R=S.get("regie"); T=(R+"\n\n"+" ".join(L)) if R else "Lees dit voor als een Nederlandse verkoper van begin dertig die net ontploft van verontwaardiging en daarna van enthousiasme, alsof hij het lachend aan een vriend vertelt. De eerste zin roep je echt uit, met veel uitdrukking: elke 'nee' anders. Uitbundig, veel melodie, hoorbare glimlach, natuurlijke ademhaling, wisselend tempo maar altijd goed te verstaan. Puur Nederlandse uitspraak, geen Engels accent, geen nieuwslezer, geen reclamestem. Lees alleen de tekst hieronder voor.\n\n"+"\n".join(L)
b=json.dumps({"contents":[{"parts":[{"text":T}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":stem}}}}}).encode()
try: d=json.load(urllib.request.urlopen(urllib.request.Request(B+f'models/{model}:generateContent',data=b,headers=H),timeout=100)); p=base64.b64decode(d['candidates'][0]['content']['parts'][0]['inlineData']['data']); w=wave.open(uit,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(p); print('OK',model,stem,round(len(p)/48000,1),'s')
except urllib.error.HTTPError as e: print(model,e.code,re.sub(r'\s+',' ',e.read().decode())[:420])
