import asyncio,os,base64
H=os.path.dirname(os.path.abspath(__file__))
CSS="""@font-face{font-family:H;src:url(src/hanken-grotesk-var.woff2);font-weight:100 900}
*{box-sizing:border-box;margin:0}body{background:#222}
.t{position:relative;width:1280px;height:720px;overflow:hidden;font-family:H;font-weight:900;letter-spacing:-.035em;line-height:.9}
.t>*{position:absolute}.k{color:#fff;text-shadow:0 6px 0 rgba(0,0,0,.25)}
.y{background:#ffd23f;color:#10131c;padding:8px 26px 18px;border-radius:14px}
.card{background:#fff;border-radius:26px;padding:16px;box-shadow:0 24px 60px rgba(0,0,0,.4)}
.card img{display:block;width:100%;border-radius:16px;object-fit:cover}
.v{color:#d7263d;display:flex;align-items:center;gap:14px;line-height:1;margin-top:12px;white-space:nowrap}
.w{filter:drop-shadow(0 0 0 #fff) drop-shadow(5px 0 0 #fff) drop-shadow(-5px 0 0 #fff) drop-shadow(0 -5px 0 #fff) drop-shadow(0 16px 26px rgba(0,0,0,.4))}"""
oog=lambda s,c='#d7263d':f'<svg width="{s}" height="{s*.7}" viewBox="0 0 60 42"><path d="M3 21C14 4 46 4 57 21C46 38 14 38 3 21Z" fill="none" stroke="{c}" stroke-width="7"/><circle cx="30" cy="21" r="8.5" fill="{c}"/></svg>'
pijl=lambda st,c='#fff',d='M10 20 C60 -10 150 10 170 90 M130 62 L172 96 L192 46':f'<svg style="{st}" viewBox="0 0 200 110"><path d="{d}" fill="none" stroke="{c}" stroke-width="15" stroke-linecap="round" stroke-linejoin="round"/></svg>'
def jas(extra='',c='#2f4fa8',d='#1d3478',k='#ffd23f'):
    return f'''<g stroke="#0c1430" stroke-width="9" stroke-linejoin="round" stroke-linecap="round">
<path d="M118 92C70 104 48 150 34 330C32 350 80 358 88 340L112 210Z" fill="{d}"/><path d="M282 92C330 104 352 150 366 330C368 350 320 358 312 340L288 210Z" fill="{d}"/>
<path d="M118 88C150 74 250 74 282 88C304 160 304 300 298 372C250 386 150 386 102 372C96 300 96 160 118 88Z" fill="{c}"/>
<path d="M146 82C150 44 250 44 254 82C240 108 160 108 146 82Z" fill="{d}"/><path d="M200 102V378" stroke="{k}" stroke-dasharray="10 9" stroke-width="7"/></g>{extra}'''
sip='''<g stroke="#0c1430" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="158" cy="196" rx="31" ry="36" fill="#fff"/><ellipse cx="242" cy="196" rx="31" ry="36" fill="#fff"/><circle cx="150" cy="210" r="13" fill="#0c1430"/><circle cx="234" cy="210" r="13" fill="#0c1430"/><path d="M120 158L176 142M280 158L224 142" fill="none" stroke-width="11"/><path d="M168 282C184 258 216 258 232 282" fill="none" stroke-width="11"/><path d="M262 236c-14 20-14 34 0 34s14-14 0-34z" fill="#8fd8ff"/></g>'''
blij='''<g stroke="#0c1430" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="158" cy="196" rx="31" ry="36" fill="#fff"/><ellipse cx="242" cy="196" rx="31" ry="36" fill="#fff"/><circle cx="162" cy="192" r="14" fill="#0c1430"/><circle cx="238" cy="192" r="14" fill="#0c1430"/><path d="M156 256C170 306 230 306 244 256Z" fill="#7b1530"/></g>'''
muur=''.join(f'<img src="src/muur/{i:03d}.jpg" style="width:183px;height:183px;object-fit:cover">' for i in [0,7,13,22,35,43,8,16,20,1,47,80,59,12,37,55,71,6,10,64,75,23,26,87,49,90,70,18][:28])
T={}
T['A1']=f'''<div class="t" style="background:radial-gradient(circle at 70% 45%,#19b5b0,#00696f 70%)">
<img class="w" src="src/cut_w_2.png" style="left:610px;top:16px;width:740px;filter:brightness(1.28) saturate(1.1) drop-shadow(5px 0 0 #fff) drop-shadow(-5px 0 0 #fff) drop-shadow(0 -5px 0 #fff)">
<div class="card" style="left:458px;top:366px;width:252px;transform:rotate(-7deg);z-index:3"><img src="src/00.jpg" style="height:210px"><div class="v" style="font-size:66px;justify-content:center">{oog(78)}11</div></div>
<div class="k" style="left:44px;top:34px;font-size:148px">ONLY 11</div><div class="k" style="left:44px;top:168px;font-size:148px">VIEWS?</div><div class="y" style="left:36px;top:372px;font-size:98px;transform:rotate(-4deg)">VINTED</div></div>'''
T['A2']=f'''<div class="t" style="background:#0d1020"><div style="left:0;top:-6px;width:1290px;display:grid;grid-template-columns:repeat(7,183px);filter:grayscale(.6) brightness(.42)">{muur}</div>
<img class="w" src="src/cut_028.png" style="left:735px;top:105px;width:480px"><svg style="left:660px;top:18px" width="620" height="690" viewBox="0 0 620 690"><path d="M330 28C120 20 26 190 34 360C42 560 190 668 340 656C520 640 598 480 586 320C574 130 440 6 250 48" fill="none" stroke="#ff2e3f" stroke-width="20" stroke-linecap="round"/></svg>
<div class="k" style="left:44px;top:120px;font-size:158px">BURIED<br>ON</div><div class="y" style="left:38px;top:432px;font-size:158px;transform:rotate(-3deg)">VINTED</div></div>'''
T['A3']=f'''<div class="t" style="background:linear-gradient(115deg,#1436c4 0 52%,#ffd23f 52.2%)">
<img class="w" src="src/cut_founder-daniel.png" style="right:-10px;bottom:-6px;width:800px;filter:drop-shadow(0 14px 24px rgba(0,0,0,.35)) contrast(1.05) saturate(1.08)">
<div class="k" style="left:44px;top:46px;font-size:300px">15</div><div class="k" style="left:50px;top:330px;font-size:104px">THINGS</div>
<div style="left:46px;top:462px;background:#fff;color:#1436c4;border-radius:14px;padding:10px 24px 20px;font-size:92px;transform:rotate(-3deg)">VINTED<br>CHECKS</div></div>'''
def rand(n):
    import math
    return ''.join(f'<svg style="position:absolute;left:{x}px;top:{y}px;transform:rotate({r}deg)" width="250" viewBox="0 20 400 380" opacity=".9">{jas(blij,c,d)}</svg>' for x,y,r,c,d in n)
T['B1']=f'''<div class="t" style="background:#7fe8bd"><svg style="left:560px;top:-20px" width="730" height="760" viewBox="0 0 730 760"><circle cx="370" cy="390" r="350" fill="#b8f5da"/></svg>
<svg style="left:620px;top:52px;transform:rotate(4deg)" width="640" viewBox="0 20 400 380">{jas(sip)}</svg>
<div class="card" style="left:640px;top:520px;padding:6px 30px 16px;transform:rotate(-5deg);border:9px solid #0c1430;box-shadow:none"><div class="v" style="font-size:104px;margin:0">{oog(120)}11</div></div>
<div style="left:44px;top:60px;font-size:172px;color:#0c1430">STUCK<br>ON</div><div style="left:36px;top:402px;background:#1436c4;color:#fff;border-radius:14px;padding:10px 28px 24px;font-size:140px;transform:rotate(-3deg)">VINTED</div></div>'''
T['B2']=f'''<div class="t" style="background:linear-gradient(90deg,#ff6b57 50%,#35cf8f 50%)">
<svg style="left:60px;top:175px" width="520" viewBox="0 20 400 380">{jas(sip)}</svg><svg style="left:700px;top:175px" width="520" viewBox="0 20 400 380">{jas(blij)}</svg>
<div style="left:0;top:26px;width:640px;text-align:center;font-size:96px;color:#fff">“nice jacket”</div><div style="left:640px;top:26px;width:640px;text-align:center;font-size:96px;color:#0c1430">“Polo fleece”</div>
<div style="left:633px;top:0;width:14px;height:720px;background:#fff"></div>
<svg style="left:530px;top:330px" width="220" viewBox="0 0 220 220"><circle cx="110" cy="110" r="100" fill="#ffd23f" stroke="#0c1430" stroke-width="12"/><path d="M58 110H156M118 66L162 110L118 154" fill="none" stroke="#0c1430" stroke-width="22" stroke-linecap="round" stroke-linejoin="round"/></svg></div>'''
hoofd='''<g stroke="#0c1430" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"><path d="M70 640C80 500 170 450 290 450C410 450 500 500 510 640Z" fill="#e8433f"/><path d="M240 380V470C262 500 318 500 340 470V380Z" fill="#d99a6c"/>
<path d="M140 210C140 90 210 50 290 50C370 50 440 90 440 210C440 350 380 420 290 420C200 420 140 350 140 210Z" fill="#f0b482"/><path d="M128 220C96 60 200 0 300 14C420 10 480 100 452 220C440 170 420 140 380 128C300 150 210 140 180 126C150 150 136 180 128 220Z" fill="#3a2119"/>
<ellipse cx="228" cy="232" rx="42" ry="48" fill="#fff"/><ellipse cx="352" cy="232" rx="42" ry="48" fill="#fff"/><circle cx="212" cy="250" r="17" fill="#0c1430"/><circle cx="336" cy="250" r="17" fill="#0c1430"/><path d="M182 176L262 158M398 158L318 164" fill="none" stroke-width="16"/><path d="M286 262C300 290 294 300 278 302" fill="none"/><ellipse cx="288" cy="356" rx="30" ry="26" fill="#7b1530"/></g>'''
T['B3']=f'''<div class="t" style="background:#ffd23f"><svg style="left:0;top:0" width="1280" height="720"><g fill="#ffe27f">{''.join(f'<path d="M860 420L{860+1200*__import__("math").cos(a*.3927)} {420+1200*__import__("math").sin(a*.3927)}L{860+1200*__import__("math").cos(a*.3927+.19)} {420+1200*__import__("math").sin(a*.3927+.19)}Z"/>' for a in range(16))}</g></svg>
<svg style="left:720px;top:40px" width="600" viewBox="30 0 520 640">{hoofd}</svg>
<div style="left:520px;top:330px;width:270px;height:470px;background:#0c1430;border-radius:44px;padding:16px;transform:rotate(-8deg)"><div style="background:#fff;border-radius:30px;height:100%;padding:16px"><div style="background:#7fe8bd;border-radius:18px;height:200px;text-align:center"><svg width="176" viewBox="0 20 400 380" style="margin-top:12px">{jas()}</svg></div><div class="v" style="font-size:96px;justify-content:center;margin-top:22px">{oog(96)}0</div></div></div>
<div style="left:44px;top:54px;font-size:170px;color:#0c1430">ZERO</div><div style="left:44px;top:220px;font-size:128px;color:#0c1430">VIEWS?</div><div style="left:38px;top:400px;background:#1436c4;color:#fff;border-radius:14px;padding:12px 26px 22px;font-size:100px;transform:rotate(-3deg)">CHECK<br>THIS</div></div>'''
open(H+'/t.html','w').write(f'<meta charset=utf-8><style>{CSS}</style>'+''.join(f'<div id={k}>{v}</div>' for k,v in T.items()))
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome');g=b.new_page(viewport={'width':1280,'height':800});g.goto('file://'+H+'/t.html');g.wait_for_timeout(900)
    for k in T: g.locator('#'+k+'>.t').screenshot(path=f'{H}/{k}.png')
    b.close()
from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',30)
W=Image.new('RGB',(1310,60+3*420),'white');d=ImageDraw.Draw(W)
for c,t in ((0,'Video A (gefilmd, staat online)'),(1,'Video B (animatie, 27 december)')): d.text((c*660+10,12),t,fill='#0c1430',font=f)
for i,k in enumerate(['A1','B1','A2','B2','A3','B3']):
    x,y=i%2*660+5,60+i//2*420; W.paste(Image.open(f'{H}/{k}.png').convert('RGB').resize((640,360),Image.LANCZOS),(x,y)); d.text((x+4,y+366),k,fill='#0c1430',font=f)
W.save(H+'/thumbnail-opties.png')
import json
r=[x for x in json.load(open(H+'/yt.json'))]
N=Image.open(H+'/niche.png')
rij=[(0,0),(2,0),(4,1),(1,2),(1,4),(2,4)]
F=Image.new('RGB',(4*250,3*146),'white')
van=[N.crop((c*328,q*205,c*328+320,q*205+180)) for c,q in rij]
on=[Image.open(f'{H}/{k}.png').convert('RGB') for k in ['A1','B1','A2','B2','A3','B3']]
mix=[on[0],van[0],on[1],van[1],van[2],on[2],van[3],on[3],on[4],van[4],on[5],van[5]]
for i,m in enumerate(mix): F.paste(m.resize((246,138)),(i%4*250,i//4*146))
F.save(H+'/naast-concurrenten.png')
