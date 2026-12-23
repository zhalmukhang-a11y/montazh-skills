import {createCanvas,loadImage,GlobalFonts,Path2D} from '@napi-rs/canvas';
import fs from 'fs'; import {spawn} from 'child_process';
import {REELS,ACC} from './reels.mjs';
const [k,mode,...rest]=process.argv.slice(2), R=REELS[k], P='../', W=1080,H=1920;
const DUR=JSON.parse(fs.readFileSync(P+'cuts.json'))[k].dur, TAIL=R.cta?3.6:0,N=Math.round((DUR+TAIL)*30);
GlobalFonts.registerFromPath('fonts/Druk.ttf','Druk');
for(const w of [300,700]){GlobalFonts.registerFromPath(`fonts/M${w}cyrillic.ttf`,'MC'+w);GlobalFonts.registerFromPath(`fonts/M${w}latin.ttf`,'ML'+w);}
const MF=(w,s)=>`${s}px MC${w}, ML${w}`, DF=s=>`${s}px Druk`;
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), eo=x=>1-(1-cl(x))**3, ei=x=>cl(x)**3, eio=x=>{x=cl(x);return x<.5?4*x**3:1-(-2*x+2)**3/2};
const bg={}; for(const n of fs.readdirSync('bg')) bg[n.slice(0,-4)]=await loadImage('bg/'+n);
const FE=JSON.parse(fs.readFileSync('node_modules/@iconify-json/fluent-emoji/icons.json')).icons, MD=JSON.parse(fs.readFileSync('node_modules/@iconify-json/mdi/icons.json')).icons;
const c0=createCanvas(W,H),g=c0.getContext('2d');
const AVA=await loadImage('ava.png');
// ---- stickers: b/w cutout with white outline
const stk={};
async function sticker(n){const S=520,b=FE[n].body; const im=await loadImage(Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="${S}" height="${S}">${b}</svg>`));
 const a=createCanvas(S+80,S+80),x=a.getContext('2d'); x.drawImage(im,40,40,S,S); x.globalCompositeOperation='source-in'; x.fillStyle='#fff'; x.fillRect(0,0,S+80,S+80);
 const o=createCanvas(S+80,S+80),y=o.getContext('2d'); for(let i=0;i<32;i++) y.drawImage(a,Math.cos(i*Math.PI/16)*12,Math.sin(i*Math.PI/16)*12);
 const q=createCanvas(S,S),z=q.getContext('2d'); z.drawImage(im,0,0,S,S); const d=z.getImageData(0,0,S,S); for(let i=0;i<d.data.length;i+=4){let v=.3*d.data[i]+.59*d.data[i+1]+.11*d.data[i+2]; v=cl((v-128)*1.15+118,12,240); d.data[i]=d.data[i+1]=d.data[i+2]=v;} z.putImageData(d,0,0);
 y.drawImage(q,40,40); stk[n]=o;}
for(const a of R.acc||[]) if(a.stk&&!stk[a.stk]) await sticker(a.stk);
for(const s of R.scenes) for(const e of s.el) if(e.stk&&!stk[e.stk]) await sticker(e.stk);
// ---- people silhouettes
function limb(p,x1,y1,x2,y2,a,b){const t=Math.atan2(y2-y1,x2-x1),nx=-Math.sin(t),ny=Math.cos(t);p.beginPath();p.moveTo(x1+nx*a,y1+ny*a);p.lineTo(x2+nx*b,y2+ny*b);p.lineTo(x2-nx*b,y2-ny*b);p.lineTo(x1-nx*a,y1-ny*a);p.fill();p.beginPath();p.arc(x1,y1,a,0,7);p.fill();p.beginPath();p.arc(x2,y2,b,0,7);p.fill();}
function person(p,x,y,h,ph,o={}){p.save();p.translate(x,y);p.scale(h*(o.dir||1),h);p.fillStyle=o.c||'#050505';
 const A=o.still?.04:.42, hip=-.5+Math.abs(Math.cos(ph))*.012;
 const leg=q=>{const th=A*Math.sin(q),kn=o.still?0:Math.max(0,.75*Math.sin(q-1.9))+.06; const kx=Math.sin(th)*.245,ky=hip+Math.cos(th)*.245,ax=kx+Math.sin(th-kn)*.235,ay=ky+Math.cos(th-kn)*.235;
  limb(p,0,hip,kx,ky,o.f?.05:.055,.036);limb(p,kx,ky,ax,ay,.036,.022);limb(p,ax,ay+.008,ax+.062,ay+.012,.017,.011);};
 leg(ph+Math.PI);leg(ph);
 const arm=(q,bend)=>{const t=A*.8*Math.sin(q);const ex=Math.sin(t)*.165,ey=-.79+Math.cos(t)*.165;limb(p,0,-.79,ex,ey,.034,.025);limb(p,ex,ey,ex+Math.sin(t+bend)*.15,ey+Math.cos(t+bend)*.15,.025,.016);return [ex+Math.sin(t+bend)*.15,ey+Math.cos(t+bend)*.15]};
 arm(ph,.35);
 p.beginPath();p.moveTo(-.055,-.835);p.bezierCurveTo(-.085,-.8,-.085,-.66,-.07,-.58);p.lineTo(o.f?-.1:-.075,o.f?-.36:-.44);p.lineTo(o.f?.1:.072,o.f?-.36:-.44);p.lineTo(.068,-.6);p.bezierCurveTo(.09,-.7,.075,-.81,.045,-.84);p.fill();
 limb(p,.004,-.84,.014,-.89,.026,.024);
 if(o.hood){p.beginPath();p.ellipse(.0,-.915,.066,.08,.1,0,7);p.fill();limb(p,-.02,-.86,.02,-.84,.05,.045);}
 else{p.beginPath();p.ellipse(.016,-.932,.046,.06,.08,0,7);p.fill();p.beginPath();p.moveTo(.052,-.94);p.lineTo(.071,-.92);p.lineTo(.054,-.912);p.fill();
 if(o.f){p.beginPath();p.moveTo(.03,-.992);p.bezierCurveTo(-.07,-1.01,-.075,-.9,-.075,-.8);p.lineTo(-.01,-.8);p.lineTo(.01,-.95);p.fill();}
 else{p.beginPath();p.ellipse(.0,-.955,.052,.045,0,0,7);p.fill();}}
 if(o.phone){limb(p,0,-.79,.06,-.66,.034,.026);limb(p,.06,-.66,.15,-.76,.025,.017);p.save();p.translate(.165,-.79);p.rotate(.3);p.fillRect(-.012,-.045,.022,.08);p.restore();}
 else if(o.bag){limb(p,0,-.79,-.06,-.64,.034,.025);limb(p,-.06,-.64,-.13,-.52,.025,.017);p.lineWidth=.012;p.strokeStyle=p.fillStyle;p.beginPath();p.moveTo(-.13,-.52);p.lineTo(-.215,-.3);p.stroke();p.save();p.translate(-.25,-.165);p.rotate(.33);p.beginPath();p.roundRect(-.085,-.15,.17,.29,.025);p.fill();p.restore();p.beginPath();p.arc(-.275,-.018,.02,0,7);p.arc(-.18,-.022,.018,0,7);p.fill();}
 else arm(ph+Math.PI,.35);
 p.restore();}
// ---- text helpers
function fit(txt,max,size){g.font=DF(size);const w=g.measureText(txt).width;return w>max?size*max/w:size}
function shadow(b,c='rgba(0,0,0,.6)',y=0){g.shadowBlur=b;g.shadowColor=c;g.shadowOffsetY=y;}
function noSh(){g.shadowBlur=0;g.shadowColor='transparent';g.shadowOffsetY=0;}
function accent(a,t){ // thin grey line + typed yellow word(s)
 const lt=t-a.t, end=a.e-t; if(lt<0||end<=0)return; const op=cl(end/.14)*1;
 g.save();g.globalAlpha=cl(lt/.2)*op;const gr=g.createLinearGradient(0,880,0,H);gr.addColorStop(0,'rgba(0,0,0,0)');gr.addColorStop(.45,'rgba(4,2,6,.72)');gr.addColorStop(1,'rgba(4,2,6,.96)');g.fillStyle=gr;g.fillRect(0,880,W,H-880);
 const lines=a.big, sizes=lines.map(l=>fit(l,a.w||900,a.size||250)), s=Math.min(...sizes.map((v,i)=>v)); const same=lines.length>1&&!a.free;
 let y=a.y||(lines.length>1?1270:1360); const X=90;
 if(a.stk){const k=eo((lt-.12)/.4),q=stk[a.stk],z=a.ss||330;g.globalAlpha=op*cl((lt-.12)/.12);g.save();g.translate((a.sx||870),(a.sy||(y-330))+(1-k)*160);g.rotate((a.sr||.1)+(1-k)*.4+Math.sin(t*2)*.015);shadow(30);g.drawImage(q,-z/2,-z/2,z,z);noSh();g.restore();}
 const kS=eo(lt/.35);g.globalAlpha=op*cl(lt/.25);g.font=MF(300,58);g.fillStyle='#e4e1e6';shadow(12);
 const s0=lines.length?(same?s:sizes[0]):100; g.fillText(a.small,X+4+(1-kS)*200,y-s0*.86-26); noSh();
 let sh=0; const typed=(lt-(a.d||.1))/ (a.sp||.042);
 for(const [i,l] of lines.entries()){const sz=same?s:sizes[i]; if(i)y+=sz*.86+16; g.font=DF(sz);const n=Math.floor(cl(typed-sh,0,l.length));const sub=l.slice(0,n);
  g.globalAlpha=op;const gy=g.createLinearGradient(0,y-sz*.75,0,y);gy.addColorStop(0,'#fff23a');gy.addColorStop(1,'#f2d400');g.fillStyle=gy;shadow(22,'rgba(0,0,0,.55)',4);g.fillText(sub,X,y);noSh();
  if(typed-sh>=0&&(n<l.length||(i==lines.length-1&&lt%.5<.25&&typed-sh<l.length+22))){const w=g.measureText(sub).width;g.fillStyle='#fff27a';g.fillRect(X+w+12,y-sz*.78,6,sz*.84);} sh+=l.length;}
 g.restore();}
function caps(t){if((R.acc||[]).some(a=>t>=a.t-.05&&t<a.e))return; const sc=R.scenes.find(s=>t>=s.t&&t<s.e); if(sc)return;
 const c=CAPS.find(c=>t>=c.s-.05&&t<c.e); if(!c)return; g.save();g.font=MF(700,47);const lh=62;let i=0;const Y=1395;
 const gr=g.createLinearGradient(0,1200,0,1560);gr.addColorStop(0,'rgba(0,0,0,0)');gr.addColorStop(.5,'rgba(0,0,0,.34)');gr.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=gr;g.fillRect(0,1200,W,360);
 const ws=c.lines.map(l=>g.measureText(l.map(w=>w[1]).join(' ')).width), X=(W-Math.max(...ws))/2;
 c.lines.forEach((l,j)=>{let x=X;for(const [st,w] of l){const q=t-st+.06;if(q>0){g.globalAlpha=cl(q/.09)*.55+cl((q-.1)/.12)*.45;g.fillStyle=q<.16?'#b9b4bd':'#fff';shadow(14,'rgba(0,0,0,.85)',2);g.fillText(w,x,Y+j*lh);}x+=g.measureText(w+' ').width;}});g.restore();}
// ---- scenes
// вставки ролика 2: карта, крючок с картой, пропавший чемодан, звонок, стакан, переключатель RU/EN
const PIN=[[180,1330],[180,1090],[430,1090],[430,860],[760,860],[760,1190],[560,1190],[560,1420],[900,1420],[900,1010],[640,1010]];
const rnd=i=>{const v=Math.sin(i*127.1)*43758.5453;return v-Math.floor(v)};
const FX={
 letters(e,t,lt,op){const z=fit(e.x,e.w||900,e.s||230);g.font=DF(z);const w=g.measureText(e.x).width;let x=(W-w)/2;[...e.x].forEach((c,i)=>{const cw=g.measureText(c).width,k=eo((lt-i*.028)/.3);if(k>0){const d=e.drift?eio((lt-.55)/1.6):0;g.save();g.globalAlpha=op*k;g.translate(x+cw/2+d*(rnd(i+3)-.5)*70,e.py-z*.36+(1-k)*70+(e.wave?Math.sin(t*4.2+i*.75)*20:0)+d*(rnd(i+9)-.5)*190);g.rotate(d*(rnd(i+5)-.5)*1.1+(e.wave?Math.cos(t*4.2+i*.75)*.05:0));shadow(26,'rgba(0,0,0,.75)',8);g.fillStyle=e.c||'#fff';g.fillText(c,-cw/2,z*.36);g.restore();}x+=cw;});},
 map(e,t,lt,op){g.save();g.translate(W/2,H/2);g.rotate(-.1);g.translate(-W/2-lt*14,-H/2-lt*22);g.fillStyle='#1b2129';g.fillRect(-500,-500,W+1000,H+1000);
  for(let a=-3,n=0;a<9;a++)for(let b=-3;b<13;b++,n++){const x=a*165-60,y=b*165+20,v=rnd(n+1);g.fillStyle=v>.88?'#1f3a30':v>.5?'#2a323d':'#252c36';g.beginPath();g.roundRect(x+12,y+12,141,141,10);g.fill();if(v<.6){g.fillStyle='rgba(255,255,255,.035)';g.fillRect(x+26,y+26,50+v*60,48);g.fillRect(x+26,y+88,40+v*70,46);}}
  g.strokeStyle='#1d4a66';g.lineWidth=92;g.lineCap='round';g.beginPath();g.moveTo(-300,420);g.bezierCurveTo(200,560,700,250,1400,470);g.stroke();
  let L=0;const seg=PIN.slice(1).map((p,i)=>{const l=Math.hypot(p[0]-PIN[i][0],p[1]-PIN[i][1]);L+=l;return l});let q=L*cl(.12+lt/2.1),pt=PIN[0];
  g.beginPath();g.moveTo(...PIN[0]);for(let i=0;i<seg.length&&q>0;i++){const f=Math.min(1,q/seg[i]);pt=[PIN[i][0]+(PIN[i+1][0]-PIN[i][0])*f,PIN[i][1]+(PIN[i+1][1]-PIN[i][1])*f];g.lineTo(...pt);q-=seg[i];}
  g.setLineDash([4,30]);g.lineWidth=13;g.strokeStyle='#ffe11a';g.lineJoin='round';g.stroke();g.setLineDash([]);
  const pu=(t*1.3)%1;g.fillStyle=`rgba(255,225,26,${.35*(1-pu)})`;g.beginPath();g.arc(...pt,30+80*pu,0,7);g.fill();shadow(24,'rgba(0,0,0,.6)',8);g.translate(...pt);const m=ICON('map-marker');g.save();g.scale(7.5,7.5);g.translate(-12,-22);g.fillStyle='#ffe11a';g.fill(m);g.restore();noSh();g.restore();
  [[210,1010,.45],[890,760,.8],[330,1390,1.1]].forEach(([x,y,d],i)=>{const k=eo((lt-d)/.3);if(k<=0)return;g.save();g.globalAlpha=op*k;g.translate(x,y);g.rotate((i-1)*.2);g.font=DF(190*k);g.fillStyle='#fff';shadow(24);g.fillText('?',-40,60);g.restore();});},
 hookc(e,t,lt,op){const k=eo(lt/.5),y=790-(1-k)*700+Math.sin(t*2.4)*14,a=Math.sin(t*2.1)*.07;for(let i=0;i<16;i++){const p=(t*.16+rnd(i))%1;g.strokeStyle=`rgba(190,235,245,${.3*(1-p)})`;g.lineWidth=3;g.beginPath();g.arc(rnd(i+40)*W+Math.sin(t+i)*14,H-p*H,6+rnd(i+80)*18,0,7);g.stroke();}
  g.translate(W/2,-60);g.rotate(a);g.strokeStyle='rgba(255,255,255,.75)';g.lineWidth=4;g.beginPath();g.moveTo(0,0);g.lineTo(0,y-250);g.stroke();
  g.save();g.translate(-4,y+190);g.rotate(.2+Math.sin(t*2.1+1)*.09);shadow(40,'rgba(0,0,0,.55)',18);const cg=g.createLinearGradient(-230,-150,230,150);cg.addColorStop(0,'#fff04a');cg.addColorStop(1,'#d9a800');g.fillStyle=cg;g.beginPath();g.roundRect(-235,-148,470,296,30);g.fill();noSh();g.fillStyle='#1a1408';g.fillRect(-235,-96,470,56);g.fillStyle='#f7f2d0';g.beginPath();g.roundRect(-195,-5,82,62,10);g.fill();g.fillStyle='rgba(26,20,8,.75)';for(let i=0;i<4;i++){g.beginPath();g.roundRect(-195+i*100,88,76,16,8);g.fill();}g.restore();
  g.lineCap='round';g.lineWidth=24;const hg=g.createLinearGradient(-90,0,30,0);hg.addColorStop(0,'#8d99a3');hg.addColorStop(.5,'#ffffff');hg.addColorStop(1,'#9aa6af');g.strokeStyle=hg;shadow(16,'rgba(0,0,0,.5)',6);g.beginPath();g.moveTo(0,y-225);g.lineTo(0,y+40);g.arc(-80,y+40,80,0,Math.PI*.98);g.lineTo(-160,y-12);g.stroke();g.beginPath();g.moveTo(-160,y-12);g.lineTo(-124,y+30);g.lineWidth=16;g.stroke();g.beginPath();g.arc(0,y-250,22,0,7);g.lineWidth=13;g.stroke();},
 lost(e,t,lt,op){const k=eo(lt/.35),q=cl((t-e.gone)/.35),z=560;g.translate(W/2,1120);g.fillStyle=`rgba(0,0,0,${.4*k*(1-q)})`;g.beginPath();g.ellipse(0,265,220,34,0,0,7);g.fill();
  if(q<1){g.save();g.globalAlpha=op*k*(1-q);g.translate(q*q*620,-q*60);g.rotate(q*.35);g.drawImage(stk[e.stk],-z/2,-z/2,z,z);g.restore();}
  if(q>0){g.globalAlpha=op*q;g.setLineDash([26,20]);g.lineDashOffset=-t*40;g.lineWidth=8;g.strokeStyle='#fff';shadow(16);g.beginPath();g.roundRect(-160,-130,320,370,36);g.stroke();g.beginPath();g.roundRect(-72,-238,144,108,20);g.stroke();g.setLineDash([]);g.font=DF(250);g.fillStyle='#ffe11a';const w=g.measureText('?').width;g.fillText('?',-w/2,150);}},
 call(e,t,lt,op){const k=eo(lt/.4),b=Math.sin(t*46)*(Math.sin(t*5)>-.2?1:0);g.translate(W/2+b*5,925+(1-k)*900);g.rotate(-.05+b*.007);g.scale(.91,.91);shadow(90,'rgba(255,40,40,.5)');g.fillStyle='#0a0a0d';g.beginPath();g.roundRect(-290,-590,580,1180,84);g.fill();noSh();g.lineWidth=6;g.strokeStyle='#4b4b55';g.stroke();const q=g.createLinearGradient(0,-560,0,560);q.addColorStop(0,'#3a0d18');q.addColorStop(1,'#120309');g.fillStyle=q;g.beginPath();g.roundRect(-264,-564,528,1128,64);g.fill();g.fillStyle='#000';g.beginPath();g.roundRect(-75,-542,150,38,19);g.fill();
  const tx=(s,f,y,c)=>{g.font=f;g.fillStyle=c;g.fillText(s,-g.measureText(s).width/2,y)};for(let i=0;i<3;i++){const p=(t*.8+i/3)%1;g.strokeStyle=`rgba(255,90,90,${.5*(1-p)})`;g.lineWidth=4;g.beginPath();g.arc(0,-270,100+p*110,0,7);g.stroke();}g.fillStyle='#5b1524';g.beginPath();g.arc(0,-270,100,0,7);g.fill();g.save();g.translate(0,-270);g.scale(5.6,5.6);g.translate(-12,-12);g.fillStyle='#fff';g.fill(ICON('incognito'));g.restore();
  tx('Неизвестный',MF(700,52),-70,'#fff');tx('номер',MF(700,52),-8,'#fff');tx('входящий звонок',MF(300,34),48,'#e9c9cf');
  for(const [x,c,i,r] of[[-130,'#d8232f','phone-hangup',0],[130,'#27a34a','phone',0]]){g.fillStyle=c;g.beginPath();g.arc(x,400,70,0,7);g.fill();g.save();g.translate(x,400);g.scale(3.2,3.2);g.translate(-12,-12);g.fillStyle='#fff';g.fill(ICON(i));g.restore();}},
 tape(e,t,lt,op){const k=eo(lt/.3),z=130;g.translate(W/2,e.py);g.rotate(e.r||0);g.translate((1-k)*(e.dir||1)*1500,0);shadow(34,'rgba(0,0,0,.6)',12);g.fillStyle='#ffe11a';g.fillRect(-900,-88,1800,176);noSh();g.fillStyle='#0b0b0b';g.fillRect(-900,-80,1800,7);g.fillRect(-900,73,1800,7);g.font=DF(z);const s=e.x+'   ',w=g.measureText(s).width,n=g.measureText(e.x).width;for(let i=-2;i<3;i++)g.fillText(e.x,-n/2+i*w+(e.dir||1)*(-lt*26+13),z*.36);},
 glass(e,t,lt,op){const T=590,B=1090,cx=W/2,a=250,b=195,h=e.hit,fill=t<h?.72+.24*eio(lt/(h-e.t)):1,wob=t<h?3:18*Math.exp(-(t-h)*2.2),xw=y=>b+(a-b)*(B-y)/(B-T),ly=B-28-(B-28-T)*fill-(t>h?8:0);
  g.save();const kk=eo(lt/.35);g.globalAlpha=op*kk;g.beginPath();const pts=[];for(let i=0;i<=40;i++){const u=i/20-1,x=cx+u*(xw(ly)-14);pts.push([x,ly+Math.sin(u*9+t*11)*wob*(1-u*u*.4)-(t>h?16*(1-u*u):0)]);}g.moveTo(...pts[0]);pts.forEach(p=>g.lineTo(...p));g.lineTo(cx+xw(B-26)-14,B-26);g.lineTo(cx-xw(B-26)+14,B-26);g.closePath();const wg=g.createLinearGradient(0,T,0,B);wg.addColorStop(0,'#8fe0ff');wg.addColorStop(1,'#1766a8');g.fillStyle=wg;shadow(60,'rgba(70,180,255,.45)');g.fill();noSh();
  if(t>h){const q=eo((t-h)/.7);for(const d of[-1,1]){g.strokeStyle='rgba(143,224,255,.9)';g.lineWidth=20;g.lineCap='round';g.beginPath();g.moveTo(cx+d*(a-8),T-4);g.quadraticCurveTo(cx+d*(a+20),T+6,cx+d*(xw(T+60)+14),T+60);const yy=T+60+(B-T-70)*q;g.lineTo(cx+d*(xw(yy)+14),yy);g.stroke();}g.fillStyle='rgba(110,200,245,.55)';g.beginPath();g.ellipse(cx,B+22,300*q+60,24*q,0,0,7);g.fill();}
  g.strokeStyle='rgba(255,255,255,.85)';g.lineWidth=9;g.lineJoin='round';g.lineCap='round';g.beginPath();g.moveTo(cx-a,T);g.lineTo(cx-b,B);g.lineTo(cx+b,B);g.lineTo(cx+a,T);g.stroke();g.strokeStyle='rgba(255,255,255,.35)';g.lineWidth=14;g.beginPath();g.moveTo(cx-a+48,T+90);g.lineTo(cx-b+36,B-90);g.stroke();g.restore();
  const D=(x,y,r,al=1)=>{g.save();g.globalAlpha=op*al;g.translate(x,y);g.beginPath();g.moveTo(0,-r*1.9);g.bezierCurveTo(r*.5,-r,r,-r*.4,r,r*.15);g.arc(0,r*.15,r,0,Math.PI);g.bezierCurveTo(-r,-r*.4,-r*.5,-r,0,-r*1.9);const q=g.createLinearGradient(0,-r*2,0,r);q.addColorStop(0,'#e6f8ff');q.addColorStop(1,'#45b4f0');g.fillStyle=q;shadow(36,'rgba(90,200,255,.8)');g.fill();g.restore();};
  if(t<h){const p=cl((t-(h-.42))/.42);D(cx,250+(T-280)*p*p,46*eo(lt/.4));}else for(let i=0;i<9;i++){const v=t-h,an=-Math.PI/2+(i-4)*.27,sp=620+rnd(i)*380;D(cx+Math.cos(an)*sp*v,T-20+Math.sin(an)*sp*v+1500*v*v,9+rnd(i+20)*13,cl(1-v/.75));}},
 toggle(e,t,lt,op){const k=eo(lt/.4),q=eio((t-e.flip)/.3),y=e.py;g.translate(W/2,y);g.scale(.8+.2*k,.8+.2*k);g.globalAlpha=op*k;const w=760,h=300;shadow(50+50*q,q>.5?'rgba(255,225,26,.45)':'rgba(0,0,0,.5)');g.fillStyle=`rgb(${60+195*q},${28+197*q},${40-14*q})`;g.beginPath();g.roundRect(-w/2,-h/2,w,h,h/2);g.fill();noSh();
  const T2=(s,x,c)=>{g.font=DF(190);g.fillStyle=c;g.fillText(s,x-g.measureText(s).width/2,68)};const X=-w/4-10+(w/2+20)*q;T2('RU',-w/4+6,`rgba(30,14,18,${.55*q})`);T2('EN',w/4-6,`rgba(255,255,255,${.35*(1-q)})`);g.fillStyle='#fff';shadow(24,'rgba(0,0,0,.45)',8);g.beginPath();g.roundRect(X-168,-h/2+18,336,h-36,(h-36)/2);g.fill();noSh();T2(q<.5?'RU':'EN',X,'#14080c');}};
const ICON=n=>new Path2D((MD[n].body.match(/ d="([^"]+)"/)||[])[1]);
function element(e,t,s){const lt=t-e.t;if(lt<0||(e.e&&t>e.e))return;const op=e.e?cl((e.e-t)/.12):1;g.save();g.globalAlpha=op;
 if(e.k==='white'){const z=fit(e.x,e.w||800,e.s||190);g.font=DF(z);g.translate(e.px||W/2,e.py);g.rotate(e.r||0);const w=g.measureText(e.x).width,k=eo(lt/.35);g.beginPath();g.rect(-w/2-30,-z*1.2,(w+60)*k,z*1.6);g.clip();g.fillStyle='#fff';shadow(24,'rgba(0,0,0,.75)',8);g.fillText(e.x,-w/2+(1-k)*60,0);}
 if(e.k==='plate'){const z=fit(e.x,e.w||800,e.s||210);g.font=DF(z);const w=g.measureText(e.x).width,k=eo(lt/.25),q=eo((lt-.12)/.35),h=z*1.0;g.translate(e.px||W/2,e.py);g.rotate(e.r||0);shadow(40,'rgba(0,0,0,.5)',14);g.fillStyle=e.bk?'#fff':'#fff';g.fillRect(-(w/2+46),-h+h*.06,(w+92)*k,h*1.12);noSh();g.beginPath();g.rect(-w/2-10,-h*1.2,(w+20)*q,h*1.6);g.clip();const gr=g.createLinearGradient(0,-z*.75,0,0);if(e.bk){gr.addColorStop(0,'#111');gr.addColorStop(1,'#000')}else{gr.addColorStop(0,'#a3122a');gr.addColorStop(1,'#4c0512')}g.fillStyle=gr;g.fillText(e.x,-w/2,-h*.0);}
 if(e.k==='band'){const z=fit(e.x,930,e.s||220),k=eo(lt/.35);g.font=DF(z);const w=g.measureText(e.x).width,h=z*1.02;g.translate((1-k)*W,0);shadow(30,'rgba(0,0,0,.4)',8);g.fillStyle='#fff';g.fillRect(-10,e.py-z*.88,W+20,h);noSh();g.fillStyle='#080808';g.fillText(e.x,(W-w)/2+(1-k)*200,e.py);}
 if(e.k==='ghost'){const z=fit(e.x,940,e.s||240);g.font=DF(z);const w=g.measureText(e.x).width,k=eo(lt/.45);g.globalAlpha=op*k;g.translate(W/2,e.py+(1-k)*50);g.fillStyle='rgba(255,255,255,.55)';shadow(20,'rgba(0,0,0,.35)');g.fillText(e.x,-w/2,0);noSh();g.lineWidth=3;g.strokeStyle='rgba(255,255,255,.95)';g.strokeText(e.x,-w/2,0);}
 if(e.k==='floor'){const z=fit(e.x,e.w||900,e.s||200);g.font=DF(z);const w=g.measureText(e.x).width,k=eo(lt/.4);g.globalAlpha=op*cl(lt/.12);g.translate(W/2,e.py);
  g.save();g.scale(1,-.35*k);g.globalAlpha*=.16;g.fillStyle='#cfd6d6';g.fillText(e.x,-w/2,0);g.restore();
  g.transform(1+.12*(1-k),0,(1-k)*.5,Math.max(.05,k),0,0);const gr=g.createLinearGradient(0,-z*.75,0,0);const c=e.red?['#ff5a4d','#8f0f12']:['#ffffff','#878c8c'];gr.addColorStop(0,c[0]);gr.addColorStop(1,c[1]);for(let i=7;i>0;i--){g.fillStyle=e.red?'#3d0506':'#3c4242';g.fillText(e.x,-w/2+i*.6,i*1.1);}shadow(30,'rgba(0,0,0,.8)',10);g.fillStyle=gr;g.fillText(e.x,-w/2,0);}
 if(e.k==='hud'){const k=eo(lt/.45),cx=W/2,cy=e.py||690,r=230*(.7+.3*k),L=70;g.translate(cx,cy);g.globalAlpha=op*k;g.strokeStyle='#e0761c';g.lineWidth=4;shadow(18,'rgba(255,120,20,.7)');for(const a of[-1,1])for(const b of[-1,1]){g.beginPath();g.moveTo(a*(r-L*1.7),b*r);g.lineTo(a*(r-L*.35),b*r);g.lineTo(a*r,b*(r-L*.35));g.lineTo(a*r,b*(r-L*1.7));g.stroke();}
  g.lineWidth=2;g.strokeStyle='rgba(224,118,28,.45)';for(let i=0;i<9;i++){g.beginPath();g.moveTo(-r-18,-60+i*15);g.lineTo(-r-(i%4?28:40),-60+i*15);g.stroke();}
  const sy=((t*.55)%1)*2*r-r;g.fillStyle='rgba(255,150,40,.16)';g.fillRect(-r+14,sy,2*r-28,3);
  const sx=Math.cos((1-k)*Math.PI*1.5)*(1+.0)*(1-.06*Math.abs(Math.sin(t*1.6))),S=(e.is||270)/24*(1+.02*Math.sin(t*3));g.scale(sx*S,S);g.translate(-12,-12);const gr=g.createLinearGradient(0,2,0,22);const cc=e.red?['#ff8a70','#d81e1e']:['#ffe27a','#d99a12'];gr.addColorStop(0,cc[0]);gr.addColorStop(1,cc[1]);g.fillStyle=gr;shadow(46,e.red?'rgba(255,50,30,.85)':'rgba(255,190,40,.8)');if(e.i==='eng'){g.translate(12,11.6);g.beginPath();g.roundRect(-11.5,-8.2,23,15,2.6);g.moveTo(-6.5,6);g.lineTo(-6.5,11.6);g.lineTo(-.8,6);g.fill();noSh();g.font=DF(12.4);g.fillStyle='#0b0f0f';const w=g.measureText('ENGLISH').width,q=Math.min(1,19.5/w);g.scale(q,q);g.fillText('ENGLISH',-w/2,-.7/q+4.4);}else{const p=e._p||(e._p=ICON(e.i));g.fill(p);}}
 if(FX[e.k])FX[e.k](e,t,lt,op);
 if(e.k==='walk'){const x=e.x0+(e.v||0)*lt;if(e.b)g.filter=`blur(${e.b}px)`;person(g,x,e.py,e.h,lt*(e.still?0:6.2)+(e.ph||0),e);}
 if(e.k==='stk'){const k=eo(lt/.4),z=e.z||360;g.globalAlpha=op*cl(lt/.12);g.translate(e.px+(e.vx||0)*lt,e.py+(e.vy||0)*lt+(1-k)*(e.from??180));g.rotate((e.r||0)+(1-k)*.4+Math.sin(t*2)*.02);shadow(34,'rgba(0,0,0,.45)',10);g.drawImage(stk[e.stk],-z/2,-z/2,z,z);}
 g.restore();}
const layer=createCanvas(W,H);
function scene(s,t){const lt=t-s.t,p=lt/(s.e-s.t);g.save();const tk=s.tilt?eio((t-s.tilt)/.5):0;g.translate(W/2,H/2);g.rotate(-.2*tk);const z=1.02+.07*p+.3*tk;
 g.save();g.scale(z,z);if(s.grad){const q=g.createRadialGradient(0,-100,60,0,0,1300);s.grad.forEach((c,i)=>q.addColorStop(i/(s.grad.length-1),c));g.fillStyle=q;g.fillRect(-W,-H,2*W,2*H);}else{const im=bg[s.bg],sc=Math.max(W/im.width,H/im.height)*1.1;g.drawImage(im,-im.width*sc/2+(s.pan||0)*lt,-im.height*sc/2,im.width*sc,im.height*sc);}g.restore();
 g.fillStyle=`rgba(${s.tint||'8,4,10'},${s.dim??.25})`;g.fillRect(-W,-H,2*W,2*H);
 if(s.dimAt){g.fillStyle=`rgba(5,2,6,${.24*cl((t-s.dimAt)/.4)})`;g.fillRect(-W,-H,2*W,2*H);}
 const v=g.createRadialGradient(0,0,500,0,0,1200);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,'rgba(0,0,0,.6)');g.fillStyle=v;g.fillRect(-W,-H,2*W,2*H);
 const zz=1+.025*p;g.scale(zz,zz);g.translate(-W/2,-H/2);for(const e of s.el)element(e,t,s);g.restore();}
// ---- account + CTA
function tick(x,y,r,c='#ffe11a'){g.save();g.translate(x,y);g.fillStyle=c;g.beginPath();g.arc(0,0,r,0,7);g.fill();noSh();g.strokeStyle='#111';g.lineWidth=r*.24;g.lineCap='round';g.lineJoin='round';g.beginPath();g.moveTo(-r*.42,r*.02);g.lineTo(-r*.1,r*.34);g.lineTo(r*.45,-r*.32);g.stroke();g.restore();}
function handle(t){if(t>=DUR)return;g.save();g.globalAlpha=cl(t/.3)*.95;g.font=MF(700,38);const s='@'+ACC.handle,w=g.measureText(s).width,x=(W-w-44)/2,y=1580;shadow(14,'rgba(0,0,0,.9)',2);g.fillStyle='#fff';g.fillText(s,x,y);tick(x+w+28,y-13,17,'#fff');g.restore();}
function cta(t){const l=t-DUR;g.save();g.save();g.filter='blur(26px)';g.drawImage(spkC,-60,-60,W+120,H+120);g.restore();g.fillStyle=`rgba(8,3,12,${.35+.4*eo(l/.4)})`;g.fillRect(0,0,W,H);
 const pop=(d,f)=>{const k=eo((l-d)/.4);if(k<=0)return;g.save();g.globalAlpha=cl((l-d)/.15);g.translate(W/2,(1-k)*70);f(k);g.restore();};
 pop(.05,()=>{g.fillStyle='#ffe11a';shadow(40,'rgba(255,225,26,.45)');g.beginPath();g.arc(0,480,157,0,7);g.fill();noSh();g.save();g.beginPath();g.arc(0,480,149,0,7);g.clip();g.drawImage(AVA,-149,331,298,298);g.restore();});
 pop(.2,()=>{g.font=MF(700,62);const s=ACC.handle,w=g.measureText(s).width;g.fillStyle='#fff';g.fillText(s,-w/2-32,732);tick(w/2+12,711,26);g.font=MF(300,38);const q=ACC.line,z=g.measureText(q).width;g.fillStyle='#e4e1e6';g.fillText(q,-z/2,796);});
 const big=R.cta;big.forEach((b,i)=>pop(.45+i*.15,()=>{const z=fit(b,860,220);g.font=DF(z);const w=g.measureText(b).width,y=1035+i*215;const gy=g.createLinearGradient(0,y-160,0,y);gy.addColorStop(0,'#fff23a');gy.addColorStop(1,'#f2d400');g.fillStyle=gy;shadow(22,'rgba(0,0,0,.5)',4);g.fillText(b,-w/2,y);}));
 pop(.85,()=>{const on=l>1.75,c=l-1.6,sc=c>0&&c<.3?1-.08*Math.sin(c/.3*Math.PI):1+.012*Math.sin(t*6);g.translate(0,1375);g.scale(sc,sc);g.fillStyle=on?'#fff':'#a3122a';shadow(36,'rgba(163,18,42,.6)');g.beginPath();g.roundRect(-300,-62,600,124,62);g.fill();noSh();g.font=MF(700,50);const s=on?'Вы подписаны':'Подписаться',w=g.measureText(s).width;g.fillStyle=on?'#111':'#fff';g.fillText(s,-w/2-(on?26:0),18);if(on)tick(w/2+14,0,24);});
 pop(1.05,()=>{g.font=MF(700,40);const s=ACC.link,w=g.measureText(s).width,q=Math.min(1,900/w);g.scale(q,1);g.fillStyle='#fff';g.fillText(s,-w/2,1520);});
 if(l<.2){g.fillStyle=`rgba(255,236,205,${.7*(1-l/.2)})`;g.fillRect(0,0,W,H);}g.restore();}
// ---- sources
function reader(f,pf,b){const p=spawn('ffmpeg',['-v','error','-threads','1',...(SN?['-ss',((SN-.5)/30).toFixed(4)]:[]),'-i',P+f,'-f','rawvideo','-pix_fmt',pf,'-']);const it=p.stdout[Symbol.asyncIterator]();let buf=Buffer.alloc(0);const q=[];let len=0;return async()=>{while(len<b){const r=await it.next();if(r.done)return null;q.push(r.value);len+=r.value.length;}const a=Buffer.concat(q);q.length=0;const o=a.subarray(0,b);const rest=a.subarray(b);q.push(rest);len=rest.length;return o;}}
const CAPS=JSON.parse(fs.readFileSync(P+`caps_${k}.json`));
const spkC=createCanvas(W,H),sx=spkC.getContext('2d'),cutC=createCanvas(W,H),cx=cutC.getContext('2d');
const D=.5;
function frame(t,rgba,mk){const id=sx.createImageData(W,H);id.data.set(rgba);sx.putImageData(id,0,0);
 g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.filter='none';
 if(t>=DUR){cta(t);return;}
 const i=R.scenes.findIndex(s=>t>=s.t&&t<s.e),s=R.scenes[i];
 if(!s){ // speaker
  const pv=R.scenes.findLast(q=>q.e<=t),d=pv?t-pv.e:9; g.save();if(d<.35){const z=1+.22*(1-eo(d/.35));g.translate(W/2,700);g.scale(z,z);g.translate(-W/2,-700);}g.drawImage(spkC,0,0);g.restore();
  const v=g.createRadialGradient(W/2,820,520,W/2,820,1250);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,'rgba(6,0,10,.62)');g.fillStyle=v;g.fillRect(0,0,W,H);
  if(d<.3){g.fillStyle=`rgba(255,236,205,${.9*(1-d/.3)**1.5})`;g.fillRect(0,0,W,H);}
  for(const a of R.acc||[])accent(a,t);caps(t);
 }else{const lt=t-s.t,prev=R.scenes[i-1],chain=prev&&Math.abs(prev.e-s.t)<.02;
  if(chain&&lt<.34){const e=eio(lt/.34);for(const [q,dy] of[[prev,e*H],[s,(e-1)*H]]){const o=e>.05&&e<.95?[-34,0,34]:[0];o.forEach((b,j)=>{g.save();g.globalAlpha=j?1/(j+1):1;g.beginPath();g.rect(0,dy+b,W,H);g.clip();g.translate(0,dy+b);scene(q,q===prev?q.e-.001:t);g.restore();});}}
  else if(!chain&&lt<D){const e=lt/D;g.drawImage(spkC,0,0);g.save();g.globalAlpha=cl(e/.35);g.translate(0,-140*(1-eo(e)));scene(s,t);g.restore();
   const m=cx.createImageData(W,H);for(let a=0,b=0;b<mk.length;a+=4,b++){m.data[a]=rgba[a];m.data[a+1]=rgba[a+1];m.data[a+2]=rgba[a+2];m.data[a+3]=mk[b];}cx.putImageData(m,0,0);
   const f=ei((e-.12)/.88);shadow(50,'rgba(0,0,0,.6)');g.drawImage(cutC,0,f*1700);noSh();}
  else scene(s,t);
  if(s.e-t<.1){g.fillStyle=`rgba(255,236,205,${R.scenes[i+1]&&Math.abs(R.scenes[i+1].t-s.e)<.02?0:.6*(1-(s.e-t)/.1)})`;g.fillRect(0,0,W,H);}
 }}
// sfx list
const S=[];for(const [i,s] of R.scenes.entries()){const ch=i&&Math.abs(R.scenes[i-1].e-s.t)<.02;S.push([s.t-.05,ch?'whoosh':'cin2',ch?.16:.2]);if(s.bg==='stage')S.push([s.t+.3,'boom',.22]);for(const e of s.el){if(['plate','band','floor','tape'].includes(e.k))S.push([e.t,'thud',.2]);if(['white','ghost','stk','letters','map','hookc','lost'].includes(e.k))S.push([e.t,'pop',.12]);if(e.k==='lost')S.push([e.gone,'whoosh',.12]);if(e.k==='call')S.push([e.t+.05,'click',.2],[e.t+.4,'click',.16]);if(e.k==='glass')S.push([e.hit,'boom',.24],[e.hit,'pop',.2]);if(e.k==='toggle')S.push([e.flip,'click',.35],[e.flip+.1,'thud',.18]);}const nx=R.scenes[i+1];if(!nx||nx.t-s.e>.02)S.push([s.e-.08,'whoosh',.14]);}
for(const a of R.acc||[]){const n=a.big.join('').length;for(let j=0;j<n;j+=2)S.push([a.t+(a.d||.1)+j*(a.sp||.042),'tick',.1]);if(a.stk)S.push([a.t+.12,'pop',.12]);}
if(R.cta)S.push([DUR-.05,'whoosh',.16],[DUR+.45,'thud',.2],[DUR+1.6,'click',.3]);
if(mode==='sfx'){fs.writeFileSync(P+`sfx_${k}.json`,JSON.stringify(S));process.exit();}
if(mode==='stills'){const out=[];for(const t of rest.map(Number)){const get=(f,pf)=>new Promise(r=>{const p=spawn('ffmpeg',['-v','error','-ss',String(Math.min(t,DUR-.1)),'-i',P+f,'-frames:v','1','-f','rawvideo','-pix_fmt',pf,'-']);const b=[];p.stdout.on('data',d=>b.push(d));p.on('close',()=>r(Buffer.concat(b)))});
  let a=await get(`spk_${k}.mp4`,'rgba'),m=await get(`msk_${k}.mp4`,'gray');frame(t,a,m);if(R.cta)handle(t);const c=createCanvas(360,640);c.getContext('2d').drawImage(c0,0,0,360,640);out.push(c);if(process.env.FULL)fs.writeFileSync(P+`st_${k}_${t}.jpg`,c0.toBuffer('image/jpeg',93));}
 const n=6,r=Math.ceil(out.length/n),S=createCanvas(360*n,640*r),x=S.getContext('2d');out.forEach((c,i)=>x.drawImage(c,360*(i%n),640*Math.floor(i/n)));fs.writeFileSync(P+`sheet_${k}.jpg`,S.toBuffer('image/jpeg',88));process.exit();}
const F0=+(rest[0]||0),F1=Math.min(N,+(rest[1]||N)),SN=Math.min(F0,Math.round(DUR*30)-1);let la,lm;
const ra=reader(`spk_${k}.mp4`,'rgba',W*H*4),rm=reader(`msk_${k}.mp4`,'gray',W*H);
const enc=spawn('ffmpeg',['-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',`${W}x${H}`,'-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p',P+`vid_${k}${rest[0]?'_'+rest[0]:''}.mp4`],{stdio:['pipe','inherit','inherit']});
const T0=Date.now();for(let i=F0;i<F1;i++){const a=await ra()||la,m=await rm()||lm;la=a;lm=m;frame(i/30,a,m);if(R.cta)handle(i/30);const d=g.getImageData(0,0,W,H).data;if(!enc.stdin.write(Buffer.from(d.buffer,d.byteOffset,d.length)))await new Promise(r=>enc.stdin.once('drain',r));if(i%150===0)console.log(k,i,N,((Date.now()-T0)/1000).toFixed(0)+'s');}
enc.stdin.end();await new Promise(r=>enc.on('close',r));console.log('done',k);process.exit();
