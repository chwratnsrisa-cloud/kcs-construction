s=open('stage.html').read()
open('stage_v3.html','w').write(s)
# 1) layered mode for t<8.9 on 'his' shots
old="if(sh.k==='his'){const f=Math.min(Math.round(t*30),T.lastFrame);BG.style.display='block';"
assert old in s
s=s.replace(old,"if(sh.k==='his'){const f=Math.min(Math.round(t*30),T.lastFrame);BG.style.display=(t<8.55)?'none':'block';")
old="  if(t<7.75) h=hook(t)+h;"
assert old in s
s=s.replace(old,"  if(t<8.9) h=layered(t)+h;")
# glitch/tint off in layered time
old="  const gw=(t>=2.0&&t<2.42)||(t>=3.28&&t<3.48);"
assert old in s
s=s.replace(old,"  const gw=false;")
old="  if(t<4.9){const p=cl((t-0.4)/0.4)"
assert old in s
s=s.replace(old,"  if(t<8.9){TN.style.background='none';} else if(t<4.9){const p=cl((t-0.4)/0.4)")
# fx A teaser only from 8.55 (layered draws it before)
old="if(t>=6.7&&t<9.4){dim=win(t,6.7,9.4,.3,.3);"
assert old in s
s=s.replace(old,"if(t>=8.55&&t<9.4){dim=win(t,8.55,9.4,.3,.3);")
s=s.replace("</style>",""".lay{position:absolute;inset:0;overflow:hidden}
.pres{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:50% 100%}
.pres img{position:absolute;left:0;top:0;width:1080px;height:1920px;-webkit-mask-size:1080px 1920px;-webkit-mask-repeat:no-repeat}
.grid{position:absolute;left:-200px;right:-200px;top:0;height:2200px;background-image:linear-gradient(rgba(255,255,255,.07) 2px,transparent 2px),linear-gradient(90deg,rgba(255,255,255,.07) 2px,transparent 2px);background-size:90px 90px}
</style>""",1)
js=r"""
function mockA(t){const a=sp(cl((t-6.72)/0.5)),f=sp(cl((t-7.7)/0.6)),out=eo(cl((t-8.9)/0.45));
 const x=560-200*f+out*600,y=260+(1-a)*1400-out*200,ry=-25+25*f-60*out,rz=-8+8*f;const bl=t<7.7?14:14*(1-eo(cl((t-7.7)/0.2)));
 return `<div style="filter:blur(${bl}px)">`+mock('a_home.jpg',x,y,6*(1-f),ry,rz,0.95+0.12*f,1,-60+cl((t-7.8)/0.7)*260,t>7.8&&t<8.9)+`</div>`}
function layered(t){const f=Math.min(Math.round(t*30),271),id=String(f).padStart(5,'0');
 window.__pre=new Promise(r=>{const i=new Image();i.onload=i.onerror=r;i.src='mt/'+id+'.png'});
 const env=(T.henv[Math.round(t*30)]||0);const green=t>=4.9;const fl=green?cl((t-4.9)/0.45):0;
 // ---- presenter motion (layer 3)
 let ps=1,px=0,py=0,pr=0;
 const a0=eo(cl(t/0.4));ps=1.32-0.32*a0;py=(1-a0)*260;
 if(t>=2.0&&t<2.6){const k=1-(t-2.0)/0.6;ps+=0.09*k;px+=Math.sin(t*90)*18*k;}
 if(t>=3.2&&t<4.9){const k=eo(cl((t-3.2)/0.4));px+=70*k;pr+=-3*k;}
 if(t>=4.9){const k=sp(cl((t-4.9)/0.5)),b=1-eo(cl((t-6.5)/0.5));px+=70*(1-k)-150*k*b;pr+=-3*(1-k);}
 if(t>=6.7){const k=eo(cl((t-6.7)/0.5));px+=-140*k;}
 ps*=1+0.035*env;py-=14*env;
 // ---- background (layer 1) moves opposite
 const bx=-px*0.35+Math.sin(t*0.6)*20,by=(t*-22)%90;
 const red=`radial-gradient(circle at 50% 35%,#991b1b,#3b0606 75%)`,grn=`radial-gradient(circle at 50% 35%,#22c55e,#052e16 78%)`;
 let h=`<div class="lay"><div style="position:absolute;inset:0;background:${red}"></div><div style="position:absolute;inset:0;background:${grn};opacity:${fl}"></div>`;
 h+=`<div class="grid" style="transform:translate(${bx}px,${by}px)"></div>`;
 if(green)h+=`<div class="ray" style="opacity:${fl*0.8};transform:rotate(${t*14}deg)"></div>`;
 // ---- layer 2 graphics (mid parallax)
 const gx=-px*0.6;let g='';
 if(t>=0.12&&t<5.2){const o=t<4.9?1:1-cl((t-4.9)/0.3);let c='';
  for(let k=0;k<14;k++){const tk=0.15+k*0.2+(k>=9?0.45:0);if(t<tk)continue;const a=eo(cl((t-tk)/0.15));
   const base=[300,250,330,230,310,200,280,180,260,380,470,560,650,720][k];const up=k%3===1&&k<9;const hgt=up?90:(k>=9?95:70);
   const x=80+k*66,y=base+330;c+=`<rect x="${x+22}" y="${y-30}" width="6" height="${hgt+60}" fill="${up?'#4ade80':'#f87171'}" opacity="${a}"/><rect x="${x}" y="${y}" width="50" height="${hgt*a}" rx="6" fill="${up?'#22c55e':'#ef4444'}" stroke="#111" stroke-width="5"/>`;}
  g+=`<svg style="position:absolute;left:${gx}px;top:0;opacity:${o}" width="1080" height="1300">${c}</svg>`;}
 if(t<0.6){const p=eo(cl(t/0.25)),o=1-cl((t-0.35)/0.25);g+=`<svg style="position:absolute;left:0;top:0;opacity:${o}" width="1080" height="1500"><path d="M-40 260 L${-40+1200*p} ${260+900*p}" stroke="#ef4444" stroke-width="40" stroke-linecap="round"/><path d="M-40 260 L${-40+1200*p} ${260+900*p}" stroke="#fff" stroke-width="12" stroke-linecap="round"/></svg>`;}
 if(t>=4.9&&t<6.9){const o=1-cl((t-6.6)/0.3);
  for(let k=0;k<5;k++){const a=eo(cl((t-4.95-k*0.08)/0.35));const y=560+k*100;g+=`<div style="position:absolute;left:${300+gx}px;top:${y}px;width:${720*a}px;border-top:9px dashed #bbf7d0;opacity:${o}"></div><div class="chip" style="left:${880+gx}px;top:${y-32}px;font-size:30px;padding:2px 16px 6px;opacity:${o*a}">ไม้ ${k+1}</div>`;}}
 if(t>=6.7) g+=mockA(t);
 h+=g;
 // ---- layer 3 presenter with shadow + rim light, glitch copies
 const tr=`translate(${px}px,${py}px) rotate(${pr}deg) scale(${ps})`;const mk=`-webkit-mask-image:url(mt/${id}.png)`;
 const rim=green?'rgba(187,247,208,.9)':'rgba(255,200,120,.75)';
 h+=`<div class="pres" style="transform:translate(${px*0.85+30}px,${py+24}px) rotate(${pr}deg) scale(${ps*1.02});filter:blur(14px) brightness(0);opacity:.55"><img src="fr/${id}.jpg" style="${mk}"></div>`;
 h+=`<div class="pres" style="transform:${tr};filter:drop-shadow(0 0 3px ${rim}) drop-shadow(0 0 14px ${rim})"><img src="fr/${id}.jpg" style="${mk}"></div>`;
 const gw=(t>=2.0&&t<2.42)||(t>=3.28&&t<3.48);
 if(gw){const j=Math.floor(t*30);for(const k of [0,1]){const off=(k?-1:1)*(12+((j*37+k*11)%16));const y0=(j*53+k*190)%700+1100;
  h+=`<div class="pres" style="transform:${tr} translateX(${off}px);mix-blend-mode:screen;opacity:.7;filter:${k?'sepia(1) hue-rotate(150deg) saturate(6)':'sepia(1) hue-rotate(-50deg) saturate(8)'};clip-path:inset(${y0}px 0 ${Math.max(0,1920-y0-200)}px 0)"><img src="fr/${id}.jpg" style="${mk}"></div>`;}}
 // ---- layer 4 front text / mascots
 let fr='';
 if(t<2.0){const a=cl(t/0.22),s=3.2-2.2*eo(a)+(a>=1?0.06*Math.exp(-(t-0.22)*8)*Math.sin((t-0.22)*40):0);fr+=`<div class="hk" style="top:250px;font-size:130px;transform:scale(${s});filter:blur(${(1-a)*10}px);opacity:${cl(a*3)}">จับจังหวะหุ้น</div>`;}
 if(t>=2.0&&t<4.9){const a=sp(cl((t-2.0)/0.3)),up=eo(cl((t-3.2)/0.3));const jit=t<2.5?Math.sin(t*95)*8:0;
  fr+=`<div class="hk" style="top:${230-up*40}px;font-size:${170-up*40}px;color:#ff3b3b;transform:translateX(${jit}px) scale(${0.4+0.6*a}) rotate(${-4+jit*0.3}deg)">โคตรยาก!?</div>`;
  if(t>=3.2){const b=sp(cl((t-3.2)/0.3));fr+=`<div class="hk" style="top:420px;font-size:96px;transform:scale(${b}) rotate(3deg)">ยากมาก ๆ</div>`;}
  if(t>=4.2){const b=sp(cl((t-4.2)/0.25));fr+=`<div class="hk" style="top:560px;font-size:110px;color:#FFE135;transform:scale(${b}) rotate(-5deg)">โอ้โห!</div>`;}
  if(t>=3.3){const a=sp(cl((t-3.3)/0.3));fr+=`<div class="hk" style="top:${780}px;left:40px;right:auto;font-size:150px;color:#ef4444;transform:scale(${a}) rotate(-18deg)">▼</div>`;}}
 if(t>=3.3&&t<5.0){const a=sp(cl((t-3.3)/0.4)),o=1-cl((t-4.85)/0.15);fr+=`<div style="position:absolute;left:${-40-(1-a)*360}px;top:900px;width:330px;opacity:${o};transform:rotate(${(1-a)*-25+Math.sin(t*30)*2}deg)"><img src="img/w3_shock.png" style="width:330px;filter:drop-shadow(0 12px 16px rgba(0,0,0,.4))"></div>`;}
 if(t>=4.9&&t<6.9){const o=1-cl((t-6.6)/0.3),b=sp(cl((t-4.9)/0.35));
  fr+=`<div class="hk" style="top:230px;font-size:104px;opacity:${o};transform:scale(${b})">แต่ผม <span style="color:#4ade80;font-size:170px">ชิว</span></div>`+
   `<div style="position:absolute;left:0;right:0;top:0;height:1920px;overflow:hidden;opacity:${o}"><div class="sweep" style="left:${-50+cl((t-4.95)/0.6)*170}%;width:30%"></div></div>`;
  if(t<5.3){const k=1-(t-4.9)/0.4;fr+=`<div style="position:absolute;inset:0;background:#fff;opacity:${0.7*k}"></div>`;}}
 if(t>=6.7&&t<7.75){const a=sp(cl((t-6.7)/0.3));fr+=`<div class="hk" style="top:180px;left:40px;right:auto;font-size:96px;transform:scale(${a}) rotate(-4deg)">เพราะ...</div>`;
  const q=sp(cl((t-6.8)/0.4)),qo=1-cl((t-7.68)/0.12);fr+=`<div class="hk" style="top:420px;left:560px;right:auto;width:420px;font-size:330px;color:#FFE135;opacity:${qo};transform:scale(${q*(1+0.06*Math.sin(t*14))}) rotate(${8*Math.sin(t*5)}deg)">?</div>`;}
 if(t>=7.7&&t<8.1){const k=1-(t-7.7)/0.4;fr+=`<div style="position:absolute;left:760px;top:620px;width:10px;height:10px;box-shadow:0 0 ${220*k}px ${170*k}px rgba(255,255,255,${0.85*k})"></div>`;}
 if(t>=7.75&&t<8.6){const b=sp(cl((t-7.75)/0.4));fr+=`<div class="hk" style="top:200px;left:30px;right:auto;font-size:84px;transform:scale(${b}) rotate(-6deg)">Aom-T</div>`;}
 h+=fr+'</div>';
 const fo=t<8.55?1:1-eo(cl((t-8.55)/0.35));
 return `<div style="position:absolute;inset:0;opacity:${fo}">${h}</div>`}
function Rf(f){S(f/30)}"""
s=s.replace("function Rf(f){S(f/30)}",js)
open('stage.html','w').write(s)
r=open('rend.js').read()
r=r.replace("const wait=()=>p.evaluate(()=>Promise.all([...document.images].map(i=>i.complete?0:new Promise(r=>{i.onload=i.onerror=r}))));",
"const wait=()=>p.evaluate(()=>Promise.all([...document.images].map(i=>i.complete?0:new Promise(r=>{i.onload=i.onerror=r}))).then(()=>window.__pre||0).then(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))))));")
open('rend.js','w').write(r)
print('ok')
