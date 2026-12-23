"""Thumbnails voor de verzendvideo (C1, C2, C3). Draait op zichzelf: python3.13 verzend.py <map met concurrent-thumbnails, mag leeg>. Letters uit frontend/assets."""
import os,sys,re,glob
from playwright.sync_api import sync_playwright
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); L=os.path.expanduser('~/shorts-3d/public/long/fonts/hanken-grotesk-var.woff2'); UIT=sys.argv[1]
CSS=f"@font-face{{font-family:H;src:url('file://{L}');font-weight:100 900}}"+"""*{box-sizing:border-box;margin:0}body{background:#222}.t{position:relative;width:1280px;height:720px;overflow:hidden;font-family:H;font-weight:900;letter-spacing:-.035em;line-height:.9}.t>*{position:absolute}.p{border-radius:16px;padding:8px 28px 22px;white-space:nowrap}"""
K='#0c1430'
def gezicht(haar,trui,mond,huid='#f3bd90'):
    return f'''<g stroke="{K}" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"><path d="M110 300C60 90 180 6 300 10C430 6 530 100 486 320C520 420 500 470 470 500H130C90 460 90 400 110 300Z" fill="{haar}"/><path d="M40 700C50 540 160 490 300 490C440 490 550 540 560 700Z" fill="{trui}"/><path d="M244 400V492C266 524 334 524 356 492V400Z" fill="#dfa273"/>
<path d="M150 230C150 110 214 74 300 74C386 74 450 110 450 230C450 370 390 446 300 446C210 446 150 370 150 230Z" fill="{huid}"/><path d="M146 240C140 130 210 60 300 62C260 130 200 150 176 160C160 190 154 210 146 240Z M454 240C460 130 390 60 300 62C330 130 400 150 424 160C440 190 446 210 454 240Z" fill="{haar}"/>
<ellipse cx="236" cy="252" rx="44" ry="50" fill="#fff"/><ellipse cx="364" cy="252" rx="44" ry="50" fill="#fff"/><circle cx="224" cy="262" r="18" fill="{K}"/><circle cx="352" cy="262" r="18" fill="{K}"/><path d="M186 182L270 170M414 182L330 170" fill="none" stroke-width="15"/><path d="M296 290C312 314 304 324 290 326" fill="none"/>{mond}</g>'''
OPEN=f'<ellipse cx="300" cy="384" rx="36" ry="34" fill="#7b1530"/>'
def handen(huid='#f3bd90',mouw='#1436c4'): return f'<g stroke="{K}" stroke-width="10" stroke-linejoin="round"><path d="M70 720C40 560 80 420 130 350L196 392C176 470 170 600 190 720Z" fill="{mouw}"/><path d="M530 720C560 560 520 420 470 350L404 392C424 470 430 600 410 720Z" fill="{mouw}"/><path d="M118 362C100 300 120 240 152 232C196 236 214 330 196 396Z" fill="{huid}"/><path d="M482 362C500 300 480 240 448 232C404 236 386 330 404 396Z" fill="{huid}"/></g>'
b=lambda w,h:'<svg width="%d" height="%d" viewBox="0 0 60 10" preserveAspectRatio="none">%s</svg>'%(w,h,''.join(f'<rect x="{i*3}" width="{1+(i*7)%3*.7}" height="10" fill="{K}"/>' for i in range(20)))
label=lambda w:f'<div style="width:{w}px;background:#fff;border-radius:10px;padding:{w*.07}px;border:6px solid {K}"><div style="width:34%;height:{w*.1}px;background:#1436c4;border-radius:5px"></div><div style="width:66%;height:{w*.05}px;background:#c6cede;margin-top:{w*.06}px;border-radius:5px"></div><div style="width:48%;height:{w*.05}px;background:#c6cede;margin:{w*.05}px 0 {w*.07}px;border-radius:5px"></div>{b(int(w*.8),int(w*.24))}</div>'
doos=lambda w:f'<svg width="{w}" viewBox="0 0 400 320" style="display:block"><g stroke="{K}" stroke-width="9" stroke-linejoin="round"><path d="M10 70L60 12H340L390 70Z" fill="#b98549"/><path d="M10 70H390V310H10Z" fill="#dba96b"/><path d="M168 70H232V160H168Z" fill="#f3e2c0"/><path d="M180 12H220L232 70H168Z" fill="#e8cfa0"/></g></svg>'
src=open(os.path.expanduser('~/shorts-3d/src/videos/long/ship.tsx')).read()
T={}
T['C1']=f'''<div class="t" style="background:#ff6b4a"><svg style="left:0;top:0" width="1280" height="720"><circle cx="930" cy="380" r="430" fill="#ff8f72"/></svg><svg style="left:640px;top:10px" width="640" viewBox="0 0 600 710">{gezicht('#2b1a14','#1436c4',OPEN)}{handen()}</svg>
<div style="left:44px;top:46px;font-size:168px;color:#fff">SOLD,</div><div style="left:44px;top:198px;font-size:168px;color:#fff">THEN…</div><div class="p" style="left:34px;top:392px;background:#ffd23f;color:{K};font-size:128px;transform:rotate(-4deg);z-index:4">CANCELLED</div><div class="p" style="left:44px;top:572px;background:{K};color:#fff;font-size:84px;padding-bottom:18px">VINTED</div></div>'''
T['C2']=f'''<div class="t" style="background:#ffd23f"><div style="left:560px;top:120px;transform:rotate(-5deg)">{doos(690)}</div><div style="left:860px;top:330px;transform:rotate(-5deg)">{label(280)}</div>
<svg style="left:760px;top:150px" width="480" viewBox="0 0 200 200"><path d="M24 24L176 176M176 24L24 176" stroke="#fff" stroke-width="46" stroke-linecap="round"/><path d="M24 24L176 176M176 24L24 176" stroke="#e02d3c" stroke-width="30" stroke-linecap="round"/></svg>
<div style="left:44px;top:60px;font-size:176px;color:{K}">DON’T</div><div style="left:44px;top:222px;font-size:176px;color:{K}">SHIP</div><div style="left:44px;top:384px;font-size:176px;color:{K}">YET</div><div class="p" style="left:36px;top:566px;background:#1436c4;color:#fff;font-size:92px;transform:rotate(-3deg)">VINTED</div></div>'''
T['C3']=f'''<div class="t" style="background:#1436c4"><svg style="left:0;top:0" width="1280" height="720"><circle cx="900" cy="370" r="400" fill="#2c50e6"/></svg><svg style="left:560px;top:20px" width="600" viewBox="0 0 600 710">{gezicht('#c65a1e','#7fe8bd','<path d="M250 398C272 366 328 366 350 398" fill="none" stroke-width="14"/>','#f7cda6')}</svg>
<div style="left:870px;top:330px;transform:rotate(6deg)"><div style="width:360px;background:#fff;border-radius:40px;border:12px solid {K};padding:34px 26px 40px;text-align:center"><div style="font-size:56px;color:{K}">max.</div><div style="font-size:160px;color:#e02d3c;margin-top:16px">$15</div></div></div>
<div style="left:44px;top:60px;font-size:160px;color:#fff">PARCEL</div><div style="left:44px;top:206px;font-size:190px;color:#ffd23f">LOST?</div><div class="p" style="left:36px;top:520px;background:#ffd23f;color:{K};font-size:112px;transform:rotate(-3deg)">VINTED</div></div>'''
open(UIT+'/t.html','w').write(f'<meta charset=utf-8><style>{CSS}</style>'+''.join(f'<div id={k}>{v}</div>' for k,v in T.items()))
with sync_playwright() as p:
    br=p.chromium.launch(channel='chrome');g=br.new_page(viewport={'width':1280,'height':800});g.goto('file://'+UIT+'/t.html');g.wait_for_timeout(700)
    for k in T: g.locator('#'+k+'>.t').screenshot(path=f'{UIT}/{k}.png'); Image.open(f'{UIT}/{k}.png').convert('RGB').save(f'{H}/{k}.jpg',quality=90)
    br.close()
an=[Image.open(f).convert('RGB') for f in sorted(glob.glob(UIT+'/x*.jpg'))]; on=[Image.open(f'{H}/{k}.jpg') for k in T]
M=[on[0]]+an[:3]+[an[3],on[1]]+an[4:6]+an[6:8]+[on[2]]+an[8:9]; F=Image.new('RGB',(4*250,-(-len(M)//4)*146),'white')
for i,m in enumerate(M): F.paste(m.resize((246,138)),(i%4*250,i//4*146))
F.save(UIT+'/naast.png'); W=Image.new('RGB',(1930,362),'white'); [W.paste(o.resize((640,360)),(i*645,0)) for i,o in enumerate(on)]; W.save(UIT+'/drie.png')
