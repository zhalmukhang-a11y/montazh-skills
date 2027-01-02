# «Олжас» стилі: титр, сурет, экран. Мұны өзгертпе — мазмұн scenes.py ішінде жазылады.
import json
import math,random
random.seed(4)
W='data-fx="words" data-wdur="0.5" data-wdy="44" data-wblur="14"'
SC=[]
def scene(s,e,items,cam=1.0,full='',inner='',push=0.03):
  h=f'<section class="scene {full}" data-s="{s}" data-e="{e}" data-cam="{cam}" data-cy="45" data-push="{push}" data-tr="none" data-sfx="none">{inner}'
  for (cls,txt,top,size,ts,*o) in items:
    o=o[0] if o else {}
    t=[round(max(0,x-s-0.03),2) for x in ts]
    ex=''.join(f' data-{k}="{v if k not in("out",) else round(v-s,2)}"' for k,v in o.items() if k not in('x','dx'))
    dx=o.get('dx',0)
    h+=f'<div class="{cls} cx" style="top:{top if 'hw' not in cls else top-16}px;font-size:{size if 'hw' not in cls else round(size*1.28)}px;margin-left:{dx}px" {W} data-in="{min(t)}" data-w="{" ".join(map(str,t))}"{ex}>{txt}</div>'
  SC.append(h+'</section>')
Y='yb';B='yb bh';H='hw'; K='yb ink'; HK='hw ink'

C=1.3
# ---------- суреттер (ақ экранға) ----------
def rows(items,s0,icon='ok',y=600,step=215):
  """Тізім: items=[(сөз, дауыстағы уақыты)], icon: ok (галочка), q (сұрақ), up (көрсеткі)"""
  ic={'ok':'<path d="M30 54 l16 16 l30 -34" fill="none" stroke="#1d1d1d" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>',
      'q':'<path d="M36 40 q0 -16 16 -16 q16 0 16 15 q0 9 -10 14 q-6 3 -6 11 M52 78 v1" fill="none" stroke="#1d1d1d" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>',
      'up':'<path d="M52 78 V30 M32 48 L52 28 L72 48" fill="none" stroke="#1d1d1d" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>'}[icon]
  return ''.join(f'<div class="row abs" style="left:110px;top:{y+i*step}px" data-in="{max(0,round(ts-s0-.03,2))}" data-fx="blur" data-from="bottom" data-dist="70" data-dur="0.45"><svg width="104" height="104" viewBox="0 0 104 104"><circle cx="52" cy="52" r="50" fill="#FFE838"/>{ic}</svg><b>{txt}</b></div>' for i,(txt,ts) in enumerate(items))
leg=lambda x,d:f'<g transform="translate({x} 0)"><path d="M-62 0 C-70 150 -104 230 -84 360 C-72 440 -50 500 -48 560 C-62 600 -84 640 -70 690 C-58 724 -20 726 0 760 C18 792 20 836 34 866 C44 888 120 890 142 872 C160 852 138 826 116 800 C88 764 66 700 56 640 C48 590 50 540 58 470 C70 380 70 180 62 0" fill="#fff" stroke="#1d1d1d" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"/><path d="M84 846 q10 14 8 34 M112 842 q12 12 10 32" fill="none" stroke="#1d1d1d" stroke-width="7" stroke-linecap="round"/><g class="pt" data-on="{d}"><path d="M-100 850 V752 M-132 786 L-100 748 L-68 786" fill="none" stroke="#FFD400" stroke-width="22" stroke-linecap="round" stroke-linejoin="round"/></g></g>'
def legs(a,b):
  """Аяғының ұшымен тұрған аяқтар; a, b — сары көрсеткілер шығатын уақыт"""
  return f'<svg class="abs" style="left:140px;top:640px" width="800" height="960" viewBox="0 0 800 960" data-in="0" data-fx="blur" data-from="bottom" data-dist="60">{leg(250,a)}{leg(540,b)}<path d="M60 892 H760" stroke="#1d1d1d" stroke-width="10" stroke-linecap="round"/></svg>'
def pt(x,y,on,r=46): return f'<g class="pt" data-on="{on}"><circle cx="{x}" cy="{y}" r="{r}" fill="#FFE838" fill-opacity=".55"/><circle cx="{x}" cy="{y}" r="{r*.42:.0f}" fill="#FFD400" stroke="#1d1d1d" stroke-width="6"/></g>'
POS={'қол':[(116,392,46),(584,392,46)],'аяқ':[(232,846,46),(468,846,46)],'бас':[(350,120,46)],'мойын':[(350,374,40)],'дене':[(350,500,54)]}
def body(on):
  """Сәби; on=[('қол',41.0),('бас',42.1)…] — сол жері сары болып жанады"""
  baby='<svg class="abs" style="left:190px;top:640px" width="700" height="980" viewBox="0 0 700 980" data-in="0" data-fx="blur" data-from="bottom" data-dist="60"><g fill="#fff" stroke="#1d1d1d" stroke-width="9" stroke-linejoin="round" stroke-linecap="round">'\
 '<path d="M262 395 C190 400 130 372 96 318 C76 286 32 300 42 340 C70 430 150 492 246 494 Z"/><path d="M438 395 C510 400 570 372 604 318 C624 286 668 300 658 340 C630 430 550 492 454 494 Z"/>'\
 '<path d="M256 660 C190 700 160 770 196 850 C206 890 180 905 196 926 C222 950 280 940 282 896 C286 850 270 810 340 760 Z"/><path d="M444 660 C510 700 540 770 504 850 C494 890 520 905 504 926 C478 950 420 940 418 896 C414 850 430 810 360 760 Z"/>'\
 '<path d="M300 352 C250 372 228 440 226 540 C222 660 250 770 350 776 C450 770 478 660 474 540 C472 440 450 372 400 352 Z"/><path d="M232 640 C300 700 400 700 468 640" fill="none"/>'\
 '<path d="M172 200 q-34 -4 -30 34 q6 36 42 26 M528 200 q34 -4 30 34 q-6 36 -42 26"/><path d="M350 28 C470 28 534 112 530 204 C526 306 446 366 350 366 C254 366 174 306 170 204 C166 112 230 28 350 28Z"/><path d="M350 28 q-14 34 14 44 q26 4 18 -20" fill="none"/>'\
 '<path d="M262 220 q22 18 44 0 M394 220 q22 18 44 0 M318 288 q32 26 64 0" fill="none"/></g>'\
 +''.join(pt(x,y,t,r) for k,t in on for x,y,r in POS[k])+'</svg>'
  return baby
def head_flat(t):
  """Желкесі жалпайған бас (жоғарыдан); t — жалпая бастайтын уақыт"""
  return '''<svg data-flat="{t}" class="abs" style="left:190px;top:720px" width="700" height="760" viewBox="0 0 700 760" data-in="0" data-fx="blur" data-from="bottom" data-dist="60">
<path d="M350 60 C540 60 590 220 590 380 C590 570 500 690 350 690 C200 690 110 570 110 380 C110 220 160 60 350 60Z" fill="none" stroke="#b9b9b4" stroke-width="5" stroke-dasharray="14 16"/>
<path id="hd" fill="#fff" stroke="#1d1d1d" stroke-width="9" stroke-linejoin="round"/>
<path d="M318 66 Q350 14 382 66" fill="#fff" stroke="#1d1d1d" stroke-width="9" stroke-linecap="round"/>
<path d="M112 330 q-50 -10 -46 50 q4 52 50 40 M588 330 q50 -10 46 50 q-4 52 -50 40" fill="#fff" stroke="#1d1d1d" stroke-width="9" stroke-linecap="round"/>
<path id="hz" fill="none" stroke="#FFD400" stroke-width="26" stroke-linecap="round"/></svg>'''.replace('{t}',str(t))
def uzi(): return '<div class="uz abs" style="left:110px;top:860px;width:860px;height:700px" data-in="0" data-fx="blur" data-from="bottom" data-dist="90" data-dur="0.5"><canvas id="uz" width="860" height="700"></canvas></div>'
def xray():
  v=''
  pts=[]
  for i in range(7):
    u=i/6; x=560-70*math.sin(u*math.pi)+ (30*u); y=640+u*720; a=-14+28*u; w=150+ i*10; h=78
    v+=f'<g transform="translate({x:.0f} {y:.0f}) rotate({a:.1f})"><rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="20" fill="url(#bn)" stroke="#dff1ff" stroke-opacity=".75" stroke-width="4"/><path d="M{w/2-6} -18 q60 -6 96 22 q56 14 {90+i*9} 46 q-40 22 -96 2 q-60 -8 -100 -38z" fill="#bfe0f7" fill-opacity=".42" stroke="#dff1ff" stroke-opacity=".5" stroke-width="3"/></g>'
  _r=f'''<svg class="abs xr" width="1080" height="1920" viewBox="0 0 1080 1920" data-in="0" data-fx="blur" data-dur="0.5"><defs><linearGradient id="bn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#eaf6ff" stop-opacity=".85"/><stop offset=".5" stop-color="#9cc6e2" stop-opacity=".45"/><stop offset="1" stop-color="#eaf6ff" stop-opacity=".8"/></linearGradient><filter id="sf" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="26"/></filter><filter id="s2"><feGaussianBlur stdDeviation="2.2"/></filter></defs>
  <path d="M330 380 C330 640 380 760 350 980 C330 1200 260 1400 180 1560 L980 1560 C860 1380 850 1180 850 980 C850 760 900 600 900 380Z" fill="#7fb4d6" fill-opacity=".20" filter="url(#sf)"/><g filter="url(#s2)">{v}</g></svg>'''
  return _r
# ---------- парақ ----------
css='''@font-face{font-family:Druk;src:url(a/Druk.ttf)}@font-face{font-family:Hand;src:url(a/KZScript.ttf)}
.cam{-webkit-mask-image:none!important;mask-image:none!important}
#shade{background:linear-gradient(180deg,rgba(0,0,0,.35) 0%,rgba(0,0,0,0) 34%,rgba(0,0,0,0) 52%,rgba(0,0,0,.62) 100%)!important}
.yb{font-family:Druk;color:#FFE838;text-transform:uppercase;line-height:.9;letter-spacing:1px;white-space:nowrap;text-shadow:0 6px 30px rgba(0,0,0,.3)}
.yb .w,.hw .w{display:inline-block}.hw{font-family:Hand;color:#fff;line-height:1.1;white-space:nowrap;z-index:5;-webkit-text-stroke:1.2px currentColor;text-shadow:0 2px 14px rgba(0,0,0,.65)}
.ink{color:#1d1d1d!important;text-shadow:none!important}
.uz{border-radius:44px;overflow:hidden;background:#06090d;box-shadow:0 40px 90px rgba(0,0,0,.28)}
.xbg{--bg:radial-gradient(ellipse at 52% 48%,#17354a 0%,#071421 55%,#02060b 100%)}
.pt{transform-box:fill-box;transform-origin:center}.row{display:flex;align-items:center;gap:38px}.row b{font-family:Druk;font-weight:400;font-size:168px;line-height:.9;text-transform:uppercase;color:#1d1d1d;white-space:nowrap}'''
js='''document.fonts.load('10px Druk','Әқ');document.fonts.load('10px Hand','Әқ');
const o=window.render;let fit=0;
const cv=document.getElementById('uz'),g=cv&&cv.getContext('2d'),hs=document.querySelector('[data-flat]');
function uz(t){const W=860,H=700;const R=(i)=>{const x=Math.sin(i*12.9898)*43758.5453;return x-Math.floor(x)};
 g.fillStyle='#06090d';g.fillRect(0,0,W,H);g.save();g.beginPath();g.arc(430,-190,860,Math.PI*.29,Math.PI*.71);g.arc(430,-190,250,Math.PI*.71,Math.PI*.29,true);g.closePath();g.clip();
 g.fillStyle='#10161c';g.fillRect(0,0,W,H);const f=Math.floor(t*12);
 for(let i=0;i<15000;i++){const x=R(i*1.7)*W,y=R(i*3.1+7)*H;const d1=y-(210+40*Math.sin(x/170+t*.5)),d2=y-(390+34*Math.sin(x/150+1+t*.5));
  let b=.16+.12*R(i+f*31);if(Math.abs(d1)<9||Math.abs(d2)<9)b=.95;else if(d1>0&&d2<0)b=.10+.35*(Math.sin((y+x*.16)/7)>.72);const e=Math.hypot((x-600)/90,(y-520)/62);if(e<1)b=.03;else if(e<1.13)b=.8;
  g.fillStyle=`rgba(214,230,240,${b})`;g.fillRect(x,y,5,3)}
 g.restore();const s=(t*.45)%1;g.fillStyle='rgba(255,232,26,.0)';}
function hd(k){const D=[350,60,540,60,590,220,590,380,592,480,565,560,520,610,470,665,410,690,350,690,200,690,110,570,110,380,110,220,160,60,350,60],E=[350,60,540,60,590,220,586,350,580,400,560,430,535,455,480,520,410,590,345,650,200,690,110,570,110,380,110,220,160,60,350,60];
 const p=D.map((v,i)=>v+(E[i]-v)*k);document.getElementById('hd').setAttribute('d',`M${p[0]} ${p[1]}C${p.slice(2,8)}C${p.slice(8,14)}C${p.slice(14,20)}C${p.slice(20,26)}C${p.slice(26,32)}Z`);
 const z=document.getElementById('hz');z.setAttribute('d',`M${p[12]+14} ${p[13]-14}C${p.slice(14,20)}`);z.style.opacity=k}
window.render=async t=>{if(!fit){fit=1;await document.fonts.ready;document.querySelectorAll('.hw').forEach(e=>e.dataset.max=930);document.querySelectorAll('[data-fitw],[data-max]').forEach(e=>{const sec=e.closest('section'),d=sec&&sec.style.display,ed=e.style.display;if(sec)sec.style.display='block';e.style.display='block';const w=e.offsetWidth;if(e.dataset.fitw)e.style.fontSize=100*(+e.dataset.fitw)/w+'px';else if(w>930)e.style.fontSize=parseFloat(e.style.fontSize)*930/w+'px';if(sec)sec.style.display=d;e.style.display=ed})}
 document.querySelectorAll('[data-on]').forEach(e=>{const k=Math.min(1,Math.max(0,(t-e.dataset.on)/.35));e.style.opacity=k;e.style.transform=`scale(${.6+.4*k+.18*Math.sin(k*Math.PI)})`});
 if(hs){const k=Math.min(1,Math.max(0,(t-hs.dataset.flat)/.55));hd(1-Math.pow(1-k,3))}
 if(cv){const s=cv.closest('section');if(t>=+s.dataset.s-.1&&t<+s.dataset.e+.1)uz(t)}
 await o(t);}'''

def build(tail=0):
  m=json.load(open('meta.json'));N=m[-1][0]+m[-1][1]-1
  open('video.html','w').write(f'<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="style.css"><style>{css}</style></head><body data-frames="{N}" data-dur="{N/30:.3f}" data-ty="0" data-intro="none"><div id="stage"><div id="cam" class="cam"><img id="vid"></div><div id="behind"></div><div id="camc" class="cam"><img id="cut"></div><div id="shade"></div>\n'+'\n'.join(SC)+f'</div><script src="engine.js"></script><script>{js}</script></body></html>')
  print('кадр',N,'| секунд',round(N/30,2),'| сахна',len(SC))
