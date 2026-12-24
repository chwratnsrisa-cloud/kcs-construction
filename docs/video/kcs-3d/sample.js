import * as T from 'three';import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';import {makeK,V} from './rig.js';import {makeSet,makeHouse,makeFX} from './scene.js';
const $=i=>document.getElementById(i),cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),lerp=(a,b,k)=>a+(b-a)*k;
const E={s:k=>k*k*(3-2*k),o:k=>1-(1-k)**3,i:k=>k*k*k,b:k=>1+2.2*(k-1)**3+1.2*(k-1)**2,l:k=>k};
// keyframes: [time,value,ease into this key]
const mix=(a,b,k)=>typeof a==='number'?lerp(a,b,k):Array.isArray(a)?a.map((v,i)=>mix(v,b[i],k)):Object.fromEntries(Object.keys(a).map(q=>[q,mix(a[q],b[q],k)]));
const K=(t,ks)=>{if(t<=ks[0][0])return ks[0][1];for(let i=1;i<ks.length;i++)if(t<ks[i][0])return mix(ks[i-1][1],ks[i][1],E[ks[i][2]||'s']((t-ks[i-1][0])/(ks[i][0]-ks[i-1][0])));return ks[ks.length-1][1]};
const ring=(t,t0,a,f=26,d=8)=>t<t0?0:a*Math.exp(-(t-t0)*d)*Math.sin((t-t0)*f);
const pulse=(t,t0,d)=>t>t0&&t<t0+d?Math.sin((t-t0)/d*Math.PI):0;
export const TL={skid:.72,stop:1.22,crouch:4.62,jump:4.9,land:5.42,end:8.6,L:[.3,1.35,5.42]};
const v0=7.2,X0=0,zS=-1.45,zE=zS+v0*(TL.stop-TL.skid)/2; // .35
// arm poses, chest space (mirrored per side): w wrist, e elbow, d finger dir, n palm normal, c curls [near thumb..far, thumb]
const A={rest:{w:[.66,.02,.14],e:[1,0,-.6],d:[.3,-1,.1],n:[-1,0,.2],c:[.35,.35,.35,.2]},plan:{w:[.66,.12,.32],e:[1,-.2,-.6],d:[.1,-.25,1],n:[-1,0,.0],c:[.82,.82,.82,.8]},planUp:{w:[.50,.38,.72],e:[1,-.7,-.2],d:[-.15,.8,.6],n:[-.5,-.4,.8],c:[.82,.82,.82,.8]},
 flail:{w:[.86,.62,-.12],e:[.6,-1,-.3],d:[.7,.7,-.1],n:[0,.3,1],c:[0,0,0,-.2]},stop:{w:[.44,.40,.76],e:[1,-.6,0],d:[.02,1,-.08],n:[0,.05,1],c:[0,0,0,-.2]},three:{w:[.78,.62,.42],e:[1,-.7,0],d:[.12,1,.05],n:[0,0,1],c:[0,0,0,1]},
 pointPlan:{w:[.10,.42,.84],e:[1,-.5,.1],d:[-1,.1,.12],n:[0,-.2,-1],c:[0,1,1,1]},back:{w:[.62,.12,-.34],e:[.7,-.2,-1],d:[.3,-.9,-.5],n:[-.7,0,.6],c:[.7,.7,.7,.6]},up:{w:[.62,.98,.10],e:[1,-.2,0],d:[.15,1,.1],n:[0,0,1],c:[1,1,1,1]},plant:{w:[.62,-.12,.52],e:[1,0,-.4],d:[.2,-1,.3],n:[-.2,.1,-1],c:[.3,.3,.3,.2]},
 show:{w:[.92,.60,-.02],e:[.2,-1,-.2],d:[.95,.35,-.25],n:[0,.75,.65],c:[0,0,0,0]},thumb:{w:[.46,.34,.66],e:[1,-.8,0],d:[-.9,.0,.35],n:[-.2,.05,-1],c:[1,1,1,-.4]},chest:{w:[.18,.22,.60],e:[1,-.4,0],d:[-.95,.1,.1],n:[0,0,-1],c:[.2,.2,.2,0]}};
let env=[];
function runCycle(t){const step=.172,ph=t/step,o={};for(const [n,off,s] of[['FR',0,-1],['FL',1,1]]){const c=((ph+off)/2)%1,st=.25;let z,y,p;const Lh=v0*step*2*st/2;if(c<st){const k=c/st;z=lerp(Lh,-Lh,k);y=0;p=k>.75?(k-.75)*1.6:0}else{const k=(c-st)/(1-st);z=lerp(-Lh,Lh,E.s(k));y=Math.sin(k*Math.PI)*.40;p=lerp(1.0,-.25,E.s(k))}o[n]={x:s*.2,y,z:z+.02,p,yaw:0}}
 const sw=Math.sin(ph*Math.PI+.6);o.sw=sw;o.bob=Math.abs(Math.sin(ph*Math.PI+.35));return o}
const steps={R:[[1.22,{x:-.3,z:.42,yaw:-.25}],[2.42,2.64,{x:-.32,z:.62,yaw:-.2}],[3.72,3.92,{x:-.26,z:.52,yaw:.2}]],L:[[1.22,{x:.3,z:.30,yaw:.25}],[3.60,3.80,{x:.30,z:.42,yaw:.55}]]};
const after={R:[[5.42,{x:-.42,z:1.0,yaw:-.4}],[6.0,6.2,{x:-.36,z:1.12,yaw:-.55}],[7.38,7.6,{x:-.32,z:1.12,yaw:-.25}]],L:[[5.42,{x:.42,z:1.0,yaw:.4}],[6.12,6.32,{x:.28,z:1.0,yaw:-.05}],[7.5,7.72,{x:.30,z:1.02,yaw:.3}]]};
const foot=(t,l)=>{let s=l[0][1],y=0,p=0;for(let i=1;i<l.length;i++){const[a,b,n]=l[i];if(t<=a)break;const k=cl((t-a)/(b-a));s=mix(s,n,E.s(k));y=Math.sin(k*Math.PI)*.2;p=Math.sin(k*Math.PI)*.35}return{...s,y,p}};
function poseAt(t){const p={sq:1};let dx=0;const J=TL.jump,D=TL.land;
 // ---- path of the body
 let z,x=0,y=0;if(t<TL.skid)z=zS+v0*(t-TL.skid);else if(t<TL.stop){const T0=TL.stop-TL.skid,u=(t-TL.skid)/T0;z=zS+v0*T0*(u-u*u/2)}else z=K(t,[[TL.stop,zE],[2.4,zE],[2.7,.52,'s'],[3.6,.52],[3.95,.42]]);
 if(t>J){const u=cl((t-J)/(D-J));z=lerp(.42,1.0,u);y=t<D?6.2*4*u*(1-u)/4*1.0:0}
 p.pos=V(x,0,z);
 p.yaw=K(t,[[1.2,0],[2.4,0],[2.65,-.12],[3.6,-.12],[3.92,.38],[4.6,.38],[4.9,.0],[5.40,Math.PI*2,'l']]);if(t>=D)p.yaw=K(t,[[D,0],[5.95,0],[6.3,-.62,'b'],[7.36,-.62],[7.68,.12,'b']]);
 const r=runCycle(t),run=1-E.s(cl((t-TL.skid)/.14));
 // ---- hips / spine
 const breathe=Math.sin(t*4.2)*.008;
 p.hy=K(t,[[TL.skid,.74],[.86,.60],[1.12,.56],[1.34,.76,'b'],[1.5,.72],[2.38,.72],[2.5,.66],[2.68,.73],[3.7,.72],[3.8,.69],[3.95,.72],[TL.crouch,.72],[4.84,.44,'s'],[J,.62,'o'],[J+.06,.80]])+breathe;
 if(t<TL.skid+.14)p.hy=lerp(p.hy,.68+r.bob*.16,run);
 if(t>=D)p.hy=K(t,[[D,.70],[D+.09,.40,'o'],[5.66,.43],[5.92,.76,'b'],[6.05,.72],[7.4,.72],[7.55,.68],[7.72,.73]])+breathe;
 p.lean=K(t,[[.68,.34],[.86,-.42,'o'],[1.12,-.36],[1.34,.22,'b'],[1.52,.06],[2.42,.04],[2.7,.20,'b'],[3.55,.15],[3.85,.05],[4.6,.05],[4.84,.42],[J+.05,-.12,'o'],[5.2,.05],[D,.2]]);
 if(t>=D)p.lean=K(t,[[D,.2],[D+.1,.46,'o'],[5.66,.42],[5.94,-.10,'b'],[6.1,-.02],[7.4,-.04],[7.75,.08,'b']]);
 p.twist=run*r.sw*.28+K(t,[[1.2,0],[1.4,-.12],[2.4,-.1],[2.7,.1],[3.6,.08],[3.9,0]])*(t<4.6?1:0);p.roll=run*r.sw*.05+K(t,[[.8,0],[1.0,.07],[1.35,-.03],[1.6,0],[2.5,0],[2.75,-.06],[3.5,-.05],[3.8,0]])*(t<4.6?1:0)+(t>6?K(t,[[6,0],[6.4,.05],[7.4,.05],[7.7,-.05]]):0);
 p.sq=1+K(t,[[4.6,0],[4.84,-.10],[J+.04,.13,'o'],[5.2,.03],[D-.03,.08]])*(t<D?1:0)+ring(t,1.18,-.05,24,9)+(t>=D?-.17*Math.exp(-(t-D)*9)*Math.cos((t-D)*20):0);
 // ---- feet
 if(t<TL.stop){const k=E.o(cl((t-TL.skid)/.12)),sk={R:{x:-.27,y:.02,z:.44,p:-.20,yaw:-.25},L:{x:.27,y:.02,z:.30,p:-.16,yaw:.25}};const end=E.s(cl((t-1.08)/.14));for(const s of['R','L']){const a=r['F'+s],b={...sk[s]};b.p*=1-end;b.y*=1-end;b.z=lerp(b.z,s=='R'?.42-zE:.30-zE,end);p['F'+s]={x:lerp(a.x,b.x,k),y:lerp(a.y,b.y,k),z:lerp(a.z,b.z,k),p:lerp(a.p,b.p,k),yaw:lerp(0,b.yaw,k)}}}
 else{const S=t>=D?after:steps;for(const s of['R','L']){const f=foot(t,S[s]),X=f.x-x,Z=f.z-z,c=Math.cos(-p.yaw),n=Math.sin(-p.yaw);p['F'+s]={x:X*c+Z*n,y:f.y,z:-X*n+Z*c,yaw:f.yaw-p.yaw,p:f.p}}
  if(t>J-.05&&t<D){const k=E.s(cl((t-J+.05)/.12)),l=E.s(cl((t-D+.13)/.13)),sg={R:-1,L:1};for(const s of['R','L']){const f=p['F'+s],air={x:sg[s]*.3,y:y+.10+(s=='R'?.16:.02),z:s=='R'?.02:-.16,p:s=='R'?.35:.75,yaw:sg[s]*.2},ld={x:sg[s]*.42,y:y,z:.0,p:-.05,yaw:sg[s]*.4};const g=mix(t<J?{...f,yaw:f.yaw}:air,air,k);p['F'+s]=mix(g,ld,l);if(t<J)p['F'+s].y=k*.02}p.hy+=y}}
 // ---- arms
 const sw=r.sw,runR={w:[.52,.20+Math.max(0,sw)*.30,.10+sw*.52],e:[.6,-.4,-1],d:[-.05,.75,.65],n:[-1,0,0],c:[.9,.9,.9,.8]},runL={w:[.54,.20+Math.max(0,-sw)*.26,.10-sw*.46],e:[.6,-.4,-1],d:[.05,.2,1],n:[-1,0,0],c:A.plan.c};
 const wav=Math.sin(t*9)*.03,th=a=>({...a,w:[a.w[0]+wav*.5,a.w[1]+Math.abs(wav)*.6,a.w[2]]});
 p.R=t<TL.skid?runR:t<D?K(t,[[TL.skid,runR],[.88,A.flail,'o'],[1.05,A.flail],[1.26,A.stop,'b'],[2.36,A.stop],[2.62,th(A.three),'b'],[3.6,th(A.three)],[3.88,A.pointPlan,'b'],[4.05,{...A.pointPlan,w:[.16,.44,.84]}],[4.2,A.pointPlan],[4.35,{...A.pointPlan,w:[.16,.44,.84]}],[4.5,A.pointPlan],[4.82,A.back],[J+.10,A.up,'o'],[5.22,A.up],[D,A.flail]]):K(t,[[D,A.flail],[D+.10,A.plant,'o'],[5.7,A.plant],[6.02,A.chest],[6.32,A.show,'b'],[7.36,A.show],[7.66,A.thumb,'b']]);
 p.L=t<TL.skid?runL:t<D?K(t,[[TL.skid,runL],[.90,{...A.flail,c:A.plan.c,n:[-1,0,.2]},'o'],[1.08,{...A.flail,c:A.plan.c,n:[-1,0,.2]}],[1.32,A.plan,'b'],[3.58,A.plan],[3.86,A.planUp,'b'],[4.6,A.planUp],[4.82,{...A.back,c:A.plan.c}],[J+.12,{...A.flail,c:A.plan.c,n:[-1,0,.2]},'o'],[D,{...A.flail,c:A.plan.c,n:[-1,0,.2]}]]):K(t,[[D,{...A.flail,c:A.plan.c,n:[-1,0,.2]}],[D+.12,{...A.back,c:A.plan.c},'o'],[5.7,{...A.back,c:A.plan.c}],[6.05,A.plan]]);
 // ---- head: leads the turn, lags the body on impacts
 p.hp=K(t,[[.6,-.22],[.9,.30],[1.1,.20],[1.32,-.16,'b'],[1.55,-.04],[2.5,-.02],[2.75,-.12],[3.6,-.08],[3.85,.14],[4.5,.10],[4.84,-.22],[J+.1,.05],[D,-.1]]);if(t>=D)p.hp=K(t,[[D,-.1],[D+.12,.12,'o'],[5.62,-.28],[5.95,-.02,'b'],[6.3,-.1],[7.4,-.08],[7.7,-.06]]);p.hp+=Math.sin(t*13)*.025*(p_env(t)>.2?1:.2);
 p.hyaw=K(t,[[1.3,0],[3.6,.08],[3.86,.0],[3.98,-.22],[4.14,.2],[4.30,-.2],[4.48,.1],[4.7,0]])*(t<D?1:0)+(t>5.9?K(t,[[5.9,0],[6.12,-.42],[6.62,-.42],[6.92,.55],[7.3,.55],[7.6,-.05]]):0);
 p.hr=K(t,[[1.3,0],[1.6,.05],[2.4,.04],[2.7,-.10],[3.5,-.08],[3.8,.03]])*(t<4.6?1:0)+(t>6.8?K(t,[[6.8,0],[7.1,.08],[7.4,.06],[7.75,-.12,'b']]):0);
 p.hely=Math.abs(run*r.bob*.03)+Math.max(0,ring(t,1.0,.09,22,8))+(t>J+.18&&t<D+.05?.10*pulse(t,J+.18,D-J-.13):0)+Math.max(0,ring(t,D+.03,.07,24,8));p.helx=ring(t,.98,.12,20,7)+ring(t,D+.02,.10,22,8);p.helz=ring(t,D+.02,.05,18,7);
 // ---- face
 const e=p_env(t);p.mo=t<.42?.55:Math.max(e,t>4.88&&t<5.42?.75:0);p.mw=.17+.03*Math.min(1,e)+(t>7.6?.01:0);p.ms=K(t,[[0,.7],[.8,.1],[1.3,.3],[2.4,.8],[3.6,.2],[4.5,.3],[4.8,1]]);p.mt=(t>.74&&t<1.2)||(t>3.95&&t<4.1)||(t>4.92&&t<5.3)?'o':'';
 const bl=[1.75,2.4,3.62,4.7,5.94,6.6,8.35];p.blink=Math.max(...bl.map(b=>Math.max(0,1-Math.abs(t-b)/.065)));p.happy=t>6.7&&t<7.05||t>7.95&&t<8.3;if(p.happy)p.blink=1;
 p.brow=K(t,[[.6,0],[.85,1.6],[1.5,1.2],[2.4,.2],[2.7,1.3],[3.6,.6],[3.85,-.7],[4.6,-.4],[4.95,1.4],[5.45,-.4],[5.9,.8]])+e*.35;p.browA=K(t,[[.7,0],[.9,.28],[1.5,.15],[2.5,0],[3.6,0],[3.85,-.35],[4.6,-.3],[4.9,.1],[5.45,-.35],[5.8,0]]);p.eye=1+K(t,[[.7,0],[.85,.12],[1.4,.05],[2,0],[4.9,0],[5,.08],[5.5,0]]);
 return p}
const p_env=t=>{const f=t*60,i=Math.floor(f);return lerp(env[i]||0,env[i+1]||0,f-i)};
// ---- camera: [time,[px,py,pz, tx,ty,tz, fov, roll],ease]
const CAM=[[0,[1.0,.75,3.9,0,1.5,-5,46,.07]],[.55,[.75,.62,4.6,0,1.35,-2,46,.05],'l'],[.95,[.2,1.0,6.0,0,1.5,.3,40,0],'s'],[1.10,[.15,1.4,6.0,0,1.62,.3,40,-.02],'s'],[1.27,[.05,1.95,4.9,0,1.92,.4,34,-.03],'o'],[2.38,[-.55,1.98,4.8,-.02,1.88,.4,34,.0],'s'],[2.72,[-1.4,1.75,7.5,-.08,2.3,.5,38,.03],'o'],[3.6,[-.7,1.8,7.1,-.06,2.3,.5,38,.01],'s'],[3.95,[1.5,2.0,5.4,.12,1.62,.5,34,-.03],'s'],[4.6,[1.1,1.9,5.3,.1,1.5,.5,34,-.01],'s'],[4.9,[.4,.55,6.6,0,1.5,.5,42,0],'s'],[5.16,[.1,.45,7.4,0,2.4,.7,46,0],'o'],[5.42,[0,1.2,7.8,0,1.5,.9,46,0],'s'],[5.72,[-1.2,3.0,10.0,.1,2.0,0,48,0],'o'],[6.4,[-6.2,5.2,12.6,.2,2.6,-3.6,50,.0],'s'],[7.3,[4.6,5.0,13.0,.1,2.6,-3.4,50,0],'s'],[7.75,[1.5,2.7,8.0,.0,2.35,.6,46,-.02],'s'],[8.48,[.9,2.4,7.4,.0,2.35,.6,46,0],'s'],[8.62,[.9,2.4,7.4,7,2.35,.6,46,0],'i']];
const SUB=[[.45,1.25,'<b>เดี๋ยวก่อน!</b>'],[1.45,2.34,'จะสร้างบ้าน'],[2.6,3.16,'เช็ก <b>3 เรื่อง</b>นี้'],[3.16,3.72,'<b>3 เรื่อง</b>นี้'],[3.8,4.62,'ก่อน<b>เซ็นสัญญา!</b>'],[5.56,6.28,'ผม<b>น้องเค</b>'],[6.28,7.05,'จาก <b>K.C.S</b>'],[7.05,7.95,'ช่างก่อสร้าง'],[7.95,8.7,'<b>K.C.S</b> ช่างก่อสร้าง']];
let r3,sc,cam,ch,house,fx,sun,grid,roll,o2=$('out').getContext('2d'),f2=$('fx').getContext('2d');
function world(t){ch.pose(poseAt(t));house.set(t-TL.land-.02);fx.set(t);const g=cl((t-TL.land)/.35)*(1-cl((t-6.5)/.5));grid.visible=g>0;grid.material.opacity=g*.9;
 const c=K(t,CAM);const sh=ring(t,1.18,.05,60,9)+ring(t,TL.land,.26,64,7);cam.position.set(c[0]+sh*.5,c[1]+sh,c[2]);cam.up.set(Math.sin(c[7]),Math.cos(c[7]),0);cam.fov=c[6];cam.updateProjectionMatrix();cam.lookAt(c[3]+sh*.3,c[4]+sh*.5,c[5]);cam.updateMatrixWorld()}
const FPS=30;
window.R=(f,ss=1)=>{const t=f/FPS;const fast=t<1.35||(t>4.75&&t<7.0)||(t>2.38&&t<2.75)||(t>3.6&&t<3.95)||(t>7.35&&t<7.7)||t>8.45;const n=ss>1&&fast?ss:1;for(let i=0;i<n;i++){world(Math.max(0,t+(n>1?(i/(n-1)-.5)*.55/FPS:0)));r3.render(sc,cam);o2.globalAlpha=1/(i+1);o2.drawImage(r3.domElement,0,0)}world(t);
 // 2D: speed lines (run + jump) and impact flash
 f2.clearRect(0,0,1080,1920);const sl=Math.max(t<.8?1-cl((t-.6)/.2):0,pulse(t,1.08,.32),pulse(t,4.92,.34));if(sl>0){let s=f*97+13;const q=()=>(s=(s*16807)%2147483647)/2147483647;f2.fillStyle='#fff';for(let i=0;i<34;i++){const a=q()*6.283,r=760+q()*260,w=.006+q()*.014,R=1500;f2.globalAlpha=sl*(.25+q()*.45);f2.beginPath();f2.moveTo(540+Math.cos(a)*r*.72,900+Math.sin(a)*r*1.05);f2.lineTo(540+Math.cos(a-w)*R,900+Math.sin(a-w)*R);f2.lineTo(540+Math.cos(a+w)*R,900+Math.sin(a+w)*R);f2.fill()}f2.globalAlpha=1}
 const fl=t>=TL.land&&t<TL.land+.1?.42*(1-(t-TL.land)/.1):0;if(fl){f2.fillStyle=`rgba(255,236,200,${fl})`;f2.fillRect(0,0,1080,1920)}
 const pop=(el,a,b,html,rot=0)=>{const on=t>=a&&t<b;el.style.visibility=on?'visible':'hidden';if(!on)return;if(el.dataset.h!==html){el.innerHTML=html;el.dataset.h=html}const u=t-a,s=1-Math.pow(2,-14*(u+.05))*Math.cos(14*u),o=cl((b-t)/.1);el.style.transform=`scale(${s*(.8+.2*o)}) rotate(${rot}deg)`;el.style.opacity=o};
 pop($('h1'),.62,1.17,'<b>หยุด!</b>',-4);if(t<3.7)pop($('h2'),2.6,3.7,'เช็ก <b>3 เรื่อง</b><br>ก่อนเซ็นสัญญา',-2);else pop($('h2'),7.62,8.8,'<b>K.C.S</b> ช่างก่อสร้าง');
 const s=SUB.find(s=>t>=s[0]&&t<s[1])||null;const S=$('sub');const skip=s&&(s[0]===.45||s[0]===7.95);if(!s||s[0]===7.95)S.style.visibility='hidden';else pop(S,s[0],s[1],s[2]);
 const L=$('lab');if(t>6.02&&t<7.0){const v=V(-3,.3,2.86).add(house.g.position).project(cam),x=(v.x+1)*540,y=(1-v.y)*960;L.textContent='ฐานรากแผ่ ไม่ลงเสาเข็ม';L.style.visibility='visible';const k=E.o(cl((t-6.02)/.18))*cl((7.0-t)/.12);L.style.opacity=k;L.style.left=cl(x-200,40,60)+'px';L.style.top=(y+34)+'px';f2.globalAlpha=k;f2.strokeStyle='#ffd400';f2.lineWidth=6;f2.beginPath();f2.arc(x,y,16,0,7);f2.moveTo(x,y+16);f2.lineTo(x,y+36);f2.stroke();f2.globalAlpha=1}else L.style.visibility='hidden';
 $('note').style.visibility=t>5.6?'visible':'hidden'};
window.dbg=f=>{world(f/FPS);ch.root.updateMatrixWorld(true);const g=o=>o.getWorldPosition(new T.Vector3()).toArray();return{w:{FR:g(ch.leg[0].b),FL:g(ch.leg[1].b),WR:g(ch.arm[0].hand.g),WL:g(ch.arm[1].hand.g)}}};
(async()=>{env=await (await fetch('env.json')).json();await document.fonts.load('100px Kn');await document.fonts.load('700 40px An');
 r3=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r3.setSize(1080,1920,false);r3.shadowMap.enabled=true;r3.shadowMap.type=T.PCFSoftShadowMap;r3.toneMapping=T.NeutralToneMapping;r3.toneMappingExposure=1.02;
 sc=new T.Scene();sc.fog=new T.Fog(0xffd2a0,18,75);sc.environment=new T.PMREMGenerator(r3).fromScene(new RoomEnvironment(),.04).texture;sc.environmentIntensity=.42;cam=new T.PerspectiveCamera(40,1080/1920,.1,200);
 sun=new T.DirectionalLight(0xffe2b8,3.0);sun.position.set(6,10,9);sun.target.position.set(0,0,-3);sun.castShadow=true;sun.shadow.mapSize.set(3072,3072);Object.assign(sun.shadow.camera,{left:-11,right:11,top:11,bottom:-11,near:1,far:40});sun.shadow.bias=-.0004;sun.shadow.normalBias=.03;sun.shadow.radius=4;sc.add(sun,sun.target);
 const rim=new T.DirectionalLight(0x9fd0ff,1.3);rim.position.set(-6,5,-8);sc.add(rim,new T.HemisphereLight(0xcfe6ff,0xb98a5a,.75));
 makeSet(sc);house=makeHouse();house.g.position.set(0,0,-6);sc.add(house.g);grid=new T.GridHelper(1,16,0x39c8ff,0x39c8ff);grid.scale.set(10,1,7);grid.position.set(0,.03,-6);grid.material.transparent=true;sc.add(grid);
 fx=makeFX(sc);const rn=fx.rnd;
 for(const c of CONT)fx.puff(c.t,V(c.x,.08,c.z),V((rn()-.5)*1.2,.7,-1.4),.45,.25,.95,0xe6c8a0,.55);
 for(let i=0;i<26;i++){const t=.76+i*.017;fx.puff(t,V((i%2?-.3:.3)+(rn()-.5)*.15,.1,poseAt(t).pos.z+.45),V((rn()-.5)*2.6,.7+rn(),1.6+rn()*1.6),.6+rn()*.3,.25,1.25+rn()*.5,0xe3c092,.6)}
 for(let i=0;i<34;i++){const a=i/34*6.283;fx.puff(TL.land,V(Math.cos(a)*.5,.1,1+Math.sin(a)*.4),V(Math.cos(a)*(5+rn()*3),.4+rn()*.9,Math.sin(a)*(5+rn()*3)),.7+rn()*.35,.35,1.7+rn()*.8,0xe3c092,.62)}
 for(let i=0;i<30;i++){const a=rn()*6.283,s=2+rn()*3;fx.chip(TL.land,V(Math.cos(a)*.5,.1,1+Math.sin(a)*.4),V(Math.cos(a)*s,3+rn()*3.4,Math.sin(a)*s),.07+rn()*.11,[0xa77b4c,0x8a6038,0xc9a06d][i%3])}
 fx.ring(TL.land,V(0,.05,1),6.5,.5,0xffffff);fx.ring(TL.land+.07,V(0,.06,1),9,.65,0xffb347,.75);
 const pb=[.18,.38,.5,.62,.72,.8,.9,1.15];for(const q of pb)for(let i=0;i<5;i++)fx.puff(TL.land+q+.5,V(-4+i*2+(rn()-.5),.2,-3.2),V((rn()-.5)*2,.5,1.4),.55,.4,1.5,0xe3c092,.38);
 ch=await makeK();sc.add(ch.root);
 // rolled house plan, really held: child of the left hand
 const g=new T.Group();const pm=new T.MeshPhysicalMaterial({color:0x1d6fe0,roughness:.55,side:T.DoubleSide});const c=new T.Mesh(new T.CylinderGeometry(.075,.075,1.0,28,1,true),pm),wm=new T.MeshStandardMaterial({color:0xffffff,side:T.DoubleSide}),c2=new T.Mesh(new T.CylinderGeometry(.062,.062,1.0,28,1,true),wm);const bd=new T.Mesh(new T.CylinderGeometry(.079,.079,.07,28,1,true),wm);bd.position.y=.3;const bd2=bd.clone();bd2.position.y=-.3;g.add(c,c2,bd,bd2);g.rotation.z=Math.PI/2;g.traverse(m=>m.castShadow=true);ch.arm[1].hand.grip.add(g);ch.arm[1].hand.grip.position.set(0,.15,.135);
 window.N=Math.round(TL.end*FPS);R(0);window.ok=1})();
const CONT=[];for(let i=0;i<5;i++){const t=.02+i*.172;if(t<.72)CONT.push({t,x:i%2?.2:-.2,z:zS+v0*(t-.72)})}window.CONT=CONT;
