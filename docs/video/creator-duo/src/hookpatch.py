s=open('stage.html').read()
open('stage_v2.html','w').write(s)
lines=s.split('\n')
i=lines.index("  if(t<7.7){const fade=cl((7.6-t)/0.3);")
del lines[i:i+3]; lines.insert(i,"  if(t<7.75) h=hook(t)+h;")
s='\n'.join(lines)
s=s.replace('<div id="bgw"><img id="bg"></div>','<div id="bgw"><img id="bg"><img id="g1" class="gl"><img id="g2" class="gl"><div id="tint"></div></div>')
s=s.replace("</style>",""".gl{position:absolute;inset:0;width:1080px;height:1920px;display:none;opacity:.55;mix-blend-mode:screen}
#tint{position:absolute;inset:0;pointer-events:none}
.hk{position:absolute;left:0;right:0;text-align:center;font-weight:900;color:#fff;-webkit-text-stroke:16px #111;paint-order:stroke fill;line-height:1.15}
</style>""",1)
old="BG.style.transformOrigin=`${c[1]*100}% ${c[2]*100}%`;BG.style.transform=`translate(${sx}px,${sy}px) rotate(${c[3]}deg) scale(${c[0]*pz})`;}"
assert old in s
s=s.replace(old,"""BG.style.transformOrigin=`${c[1]*100}% ${c[2]*100}%`;BG.style.transform=`translate(${sx}px,${sy}px) rotate(${c[3]}deg) scale(${c[0]*pz})`;
  const gw=(t>=2.0&&t<2.42)||(t>=3.28&&t<3.48);const G=[document.getElementById('g1'),document.getElementById('g2')];
  G.forEach((g,k)=>{g.style.display=gw?'block':'none';if(gw){if(g.getAttribute('src')!==src)g.src=src;const j=Math.floor(t*30);const off=(k?-1:1)*(10+((j*37+k*11)%14));const y0=(j*53+k*190)%1500;
   g.style.transformOrigin=BG.style.transformOrigin;g.style.transform=BG.style.transform+` translateX(${off}px)`;g.style.filter=k?'sepia(1) hue-rotate(150deg) saturate(6)':'sepia(1) hue-rotate(-50deg) saturate(8)';g.style.clipPath=`inset(${y0}px 0 ${Math.max(0,1920-y0-260-(j%3)*120)}px 0)`;}});
  const TN=document.getElementById('tint');
  if(t<4.9){const p=cl((t-0.4)/0.4)*(0.55+0.25*Math.sin(t*7.5));TN.style.background=`radial-gradient(circle at 50% 40%,transparent 35%,rgba(220,20,20,${0.55*p}) 100%)`;}
  else if(t<7.0){const p=1-eo(cl((t-4.9)/2.0));TN.style.background=`radial-gradient(circle at 50% 40%,transparent 35%,rgba(34,197,94,${0.5*p}) 100%),rgba(34,197,94,${0.22*(1-cl((t-4.9)/0.35))})`;}
  else TN.style.background='none';}""")
old="else {BG.style.display='none';h+=aiScene(sh,t)}"
assert old in s
s=s.replace(old,"else {BG.style.display='none';document.getElementById('g1').style.display=document.getElementById('g2').style.display='none';document.getElementById('tint').style.background='none';h+=aiScene(sh,t)}")
old="const CAM=[[0,1.02,.45,.75,0],[1.9,1.03,.45,.75,0],[2.1,1.13,.45,.78,-1.5],[2.7,1.07,.45,.75,0],[7.7,1.11,.45,.72,0],"
assert old in s
s=s.replace(old,"const CAM=[[0,1.42,.45,.78,4],[0.38,1.06,.45,.75,0],[1.95,1.09,.45,.76,0],[2.08,1.17,.45,.8,-2],[2.6,1.1,.45,.76,-1],[3.2,1.1,.45,.76,0],[3.5,1.13,.42,.78,-4],[4.85,1.12,.42,.78,-3.5],[5.15,1.02,.5,.7,0],[6.7,1.04,.5,.7,0],[7.7,1.12,.45,.72,0],")
old="if(t>2.0&&t<2.6){sx+=Math.sin(t*90)*16;sy+=Math.cos(t*70)*12}"
assert old in s
s=s.replace(old,"if(t>2.0&&t<2.6){const k=1-(t-2)/0.6;sx+=Math.sin(t*90)*22*k;sy+=Math.cos(t*70)*16*k}if(t>3.28&&t<3.7){const k=1-(t-3.28)/0.42;sx+=Math.sin(t*80)*14*k;sy+=Math.cos(t*66)*10*k}")
old="if(t>=7.3&&t<9.4){dim=win(t,7.3,9.4,.3,.3);const a=sp(cl((t-7.35)/0.5))"
assert old in s
s=s.replace(old,"if(t>=6.7&&t<9.4){dim=win(t,6.7,9.4,.3,.3);const a=sp(cl((t-6.72)/0.5))")
old="h+=mock('a_home.jpg',x,y,6*(1-f),ry,rz,0.95+0.12*f,1,-60+cl((t-7.8)/0.7)*260,t>7.8&&t<8.9);"
assert old in s
s=s.replace(old,"""const bl=t<7.7?14:14*(1-eo(cl((t-7.7)/0.2)));h+=`<div style="filter:blur(${bl}px)">`+mock('a_home.jpg',x,y,6*(1-f),ry,rz,0.95+0.12*f,1,-60+cl((t-7.8)/0.7)*260,t>7.8&&t<8.9)+`</div>`;
  if(t<7.8){const q=sp(cl((t-6.8)/0.4)),qo=1-cl((t-7.68)/0.12);h+=`<div class="hk" style="top:380px;left:520px;right:auto;width:420px;font-size:330px;color:#FFE135;opacity:${qo};transform:scale(${q*(1+0.06*Math.sin(t*14))}) rotate(${8*Math.sin(t*5)}deg)">?</div>`;}
  if(t>=7.7&&t<8.1){const k=1-(t-7.7)/0.4;h+=`<div style="position:absolute;left:${x+165}px;top:${y+350}px;width:10px;height:10px;box-shadow:0 0 ${200*k}px ${160*k}px rgba(255,255,255,${0.8*k})"></div>`;}""")
js=r"""
function hook(t){let h='';
 if(t>=0.12&&t<5.25){const o=t<4.9?1:1-cl((t-4.9)/0.3);const N=14;let c='';
  for(let k=0;k<N;k++){const tk=0.15+k*0.2+(k>=9?0.45:0);if(t<tk)continue;const a=eo(cl((t-tk)/0.15));
   const base=[300,250,330,230,310,200,280,180,260,380,470,560,650,720][k];const up=k%3===1&&k<9;const hgt=up?90:(k>=9?95:70);
   const x=80+k*66,y=base+180;c+=`<rect x="${x+22}" y="${y-30}" width="6" height="${hgt+60}" fill="${up?'#22c55e':'#ef4444'}" opacity="${a}"/><rect x="${x}" y="${y}" width="50" height="${hgt*a}" rx="6" fill="${up?'#22c55e':'#ef4444'}" stroke="#111" stroke-width="5"/>`;}
  h+=`<svg style="position:absolute;left:0;top:0;opacity:${o*0.95}" width="1080" height="1100">${c}</svg>`;
  if(t>=3.3&&t<4.9){const a=sp(cl((t-3.3)/0.3));h+=`<div class="hk" style="top:740px;left:620px;right:auto;font-size:150px;color:#ef4444;transform:scale(${a}) rotate(18deg)">▼</div>`;}}
 if(t<0.6){const p=eo(cl(t/0.25)),o=1-cl((t-0.35)/0.25);h+=`<svg style="position:absolute;left:0;top:0;opacity:${o}" width="1080" height="1300"><path d="M-40 200 L${-40+1200*p} ${200+800*p}" stroke="#ef4444" stroke-width="34" stroke-linecap="round"/><path d="M-40 200 L${-40+1200*p} ${200+800*p}" stroke="#fff" stroke-width="10" stroke-linecap="round"/></svg>`;}
 h=`<div class="dim" style="opacity:${t<4.9?0.85:0.85*(1-cl((t-6.6)/0.3))}"></div>`+h;
 if(t<2.0){const a=cl(t/0.22),s=3.2-2.2*eo(a)+(a>=1?0.06*Math.exp(-(t-0.22)*8)*Math.sin((t-0.22)*40):0);h+=`<div class="hk" style="top:250px;font-size:130px;transform:scale(${s});filter:blur(${(1-a)*10}px);opacity:${cl(a*3)}">จับจังหวะหุ้น</div>`;}
 if(t>=2.0&&t<4.9){const a=sp(cl((t-2.0)/0.3)),up=eo(cl((t-3.2)/0.3));const jit=t<2.5?Math.sin(t*95)*8:0;
  h+=`<div class="hk" style="top:${230-up*40}px;font-size:${170-up*40}px;color:#ff3b3b;transform:translateX(${jit}px) scale(${0.4+0.6*a}) rotate(${-4+jit*0.3}deg)">โคตรยาก!?</div>`;
  if(t>=3.2){const b=sp(cl((t-3.2)/0.3));h+=`<div class="hk" style="top:420px;font-size:96px;transform:scale(${b}) rotate(3deg)">ยากมาก ๆ</div>`;}
  if(t>=4.2){const b=sp(cl((t-4.2)/0.25));h+=`<div class="hk" style="top:560px;font-size:110px;color:#FFE135;transform:scale(${b}) rotate(-5deg)">โอ้โห!</div>`;}}
 if(t>=3.3&&t<5.0){const a=sp(cl((t-3.3)/0.4)),o=1-cl((t-4.85)/0.15);h+=`<div style="position:absolute;left:${-40-(1-a)*360}px;top:600px;width:330px;opacity:${o};transform:rotate(${(1-a)*-25+Math.sin(t*30)*2}deg)"><img src="img/w3_shock.png" style="width:330px;filter:drop-shadow(0 12px 16px rgba(0,0,0,.4))"></div>`;}
 if(t>=4.9&&t<6.9){const o=1-cl((t-6.6)/0.3);let L='';
  for(let k=0;k<5;k++){const a=eo(cl((t-4.95-k*0.08)/0.35));const y=470+k*95;L+=`<div style="position:absolute;left:120px;top:${y}px;width:${840*a}px;border-top:8px dashed #22c55e;opacity:${o}"></div><div class="chip" style="left:60px;top:${y-30}px;font-size:30px;padding:2px 16px 6px;opacity:${o*a}">ไม้ ${k+1}</div>`;}
  const b=sp(cl((t-4.9)/0.35));
  h+=L+`<div class="hk" style="top:200px;font-size:104px;opacity:${o};transform:scale(${b})">แต่ผม <span style="color:#22c55e;font-size:170px">ชิว</span></div>`+
   `<div style="position:absolute;left:0;right:0;top:0;height:1100px;overflow:hidden;opacity:${o}"><div class="sweep" style="left:${-50+cl((t-4.95)/0.6)*170}%;width:30%"></div></div>`;}
 if(t>=6.7&&t<7.75){const a=sp(cl((t-6.7)/0.3));h+=`<div class="hk" style="top:180px;left:40px;right:auto;font-size:96px;transform:scale(${a}) rotate(-4deg)">เพราะ...</div>`;}
 return h}
function Rf(f){S(f/30)}"""
s=s.replace("function Rf(f){S(f/30)}",js)
open('stage.html','w').write(s)
print('patched')
