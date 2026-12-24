// motion helpers shared with ../kcs-3d/full.js (poses, gait, planted feet, landing impact)
import {V} from '/k3/rig.js';
const $=i=>document.getElementById(i),cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),lerp=(a,b,k)=>a+(b-a)*k;
const E={s:k=>k*k*(3-2*k),o:k=>1-(1-k)**3,i:k=>k*k*k,b:k=>1+2.2*(k-1)**3+1.2*(k-1)**2,l:k=>k};
// keyframes: [time,value,ease into this key]
const mix=(a,b,k)=>typeof a==='number'?lerp(a,b,k):Array.isArray(a)?a.map((v,i)=>mix(v,b[i],k)):Object.fromEntries(Object.keys(a).map(q=>[q,mix(a[q],b[q],k)]));
const K=(t,ks)=>{if(t<=ks[0][0])return ks[0][1];for(let i=1;i<ks.length;i++)if(t<ks[i][0])return mix(ks[i-1][1],ks[i][1],E[ks[i][2]||'s']((t-ks[i-1][0])/(ks[i][0]-ks[i-1][0])));return ks[ks.length-1][1]};
const ring=(t,t0,a,f=26,d=8)=>t<t0?0:a*Math.exp(-(t-t0)*d)*Math.sin((t-t0)*f);
const pulse=(t,t0,d)=>t>t0&&t<t0+d?Math.sin((t-t0)/d*Math.PI):0;
const A={rest:{w:[.66,.02,.14],e:[1,0,-.6],d:[.3,-1,.1],n:[-1,0,.2],c:[.35,.35,.35,.2]},plan:{w:[.66,.12,.32],e:[1,-.2,-.6],d:[.1,-.25,1],n:[-1,0,.0],c:[.82,.82,.82,.8]},planUp:{w:[.50,.38,.72],e:[1,-.7,-.2],d:[-.15,.8,.6],n:[-.5,-.4,.8],c:[.82,.82,.82,.8]},
 flail:{w:[.86,.62,-.12],e:[.6,-1,-.3],d:[.7,.7,-.1],n:[0,.3,1],c:[0,0,0,-.2]},stop:{w:[.44,.40,.76],e:[1,-.6,0],d:[.02,1,-.08],n:[0,.05,1],c:[0,0,0,-.2]},three:{w:[.78,.62,.42],e:[1,-.7,0],d:[.12,1,.05],n:[0,0,1],c:[0,0,0,1]},
 pointPlan:{w:[.10,.42,.84],e:[1,-.5,.1],d:[-1,.1,.12],n:[0,-.2,-1],c:[0,1,1,1]},back:{w:[.62,.12,-.34],e:[.7,-.2,-1],d:[.3,-.9,-.5],n:[-.7,0,.6],c:[.7,.7,.7,.6]},up:{w:[.62,.98,.10],e:[1,-.2,0],d:[.15,1,.1],n:[0,0,1],c:[1,1,1,1]},plant:{w:[.62,-.12,.52],e:[1,0,-.4],d:[.2,-1,.3],n:[-.2,.1,-1],c:[.3,.3,.3,.2]},
 show:{w:[.92,.60,-.02],e:[.2,-1,-.2],d:[.95,.35,-.25],n:[0,.75,.65],c:[0,0,0,0]},thumb:{w:[.46,.34,.66],e:[1,-.8,0],d:[-.9,.0,.35],n:[-.2,.05,-1],c:[1,1,1,-.4]},chest:{w:[.18,.22,.60],e:[1,-.4,0],d:[-.95,.1,.1],n:[0,0,-1],c:[.2,.2,.2,0]}};
Object.assign(A,{two:{...A.three,c:[0,0,1,1]},open:{w:[.80,.30,.42],e:[1,-.6,-.2],d:[.7,.35,.5],n:[-.2,.8,.5],c:[0,0,0,0]},akimbo:{w:[.50,-.02,.22],e:[1,.1,-.7],d:[-.75,-.35,.4],n:[-.6,0,-.7],c:[.4,.4,.4,.3]},call:{w:[.90,.62,.34],e:[1,-.8,0],d:[-.25,.95,.05],n:[-.95,-.2,-.15],c:[1,1,0,-.4]},wave:{w:[.86,.68,.20],e:[1,-.6,0],d:[.12,1,.05],n:[0,0,1],c:[0,0,0,-.1]},tap:{w:[.30,.45,.70],e:[1,-.6,0],d:[-.5,.4,.8],n:[0,-.6,.6],c:[0,1,1,.8]},side:{w:[.42,.30,.80],e:[1,-.5,-.3],d:[-.1,.45,.9],n:[-1,0,.1],c:[.45,.45,.45,.35]},think:{w:[.26,.44,.68],e:[1,-.7,0],d:[-.5,.85,.0],n:[0,-.1,-1],c:[0,1,1,1]},swL:{w:[.60,.10,.42],e:[1,-.3,-.7],d:[.05,-.3,1],n:[-1,0,.1],c:[.5,.5,.5,.4]},swB:{w:[.62,.04,-.30],e:[.7,-.2,-1],d:[.1,-1,-.1],n:[-1,0,.1],c:[.5,.5,.5,.4]}});
function planted(t,m,p,w=.27){const s={R:null,L:null},k=(a,b)=>cl((t-a)/(b-a));for(const [q,sg,dl] of[['R',-1,0],['L',1,.12]]){let c=null,y=0,pt=0;for(const [T1,x,z,yaw] of m){const g={x:x+Math.cos(yaw)*sg*w,z:z-Math.sin(yaw)*sg*w,yaw:yaw+sg*.22};if(!c){c=g;continue}const u=k(T1+dl,T1+dl+.18);if(u>0){c=mix(c,g,E.s(u));y=Math.sin(u*Math.PI)*.16;pt=Math.sin(u*Math.PI)*.3}}s[q]={...c,y,p:pt}}
 for(const q of['R','L']){const f=s[q],X=f.x-p.pos.x,Z=f.z-p.pos.z,c=Math.cos(-p.yaw),n=Math.sin(-p.yaw);p['F'+q]={x:X*c+Z*n,y:f.y,z:-X*n+Z*c,yaw:f.yaw-p.yaw,p:f.p}}}
const SL=.56;function gait(dist){const ph=dist/SL,o={},st=.58;for(const [n,off,s] of[['FR',0,-1],['FL',1,1]]){const c=(((ph+off)/2)%1+1)%1,h=SL*st;let z,y=0,p=0;if(c<st){const k=c/st;z=lerp(h,-h,k);p=k<.12?-.25*(1-k/.12):k>.8?(k-.8)*2:0}else{const k=(c-st)/(1-st);z=lerp(-h,h,E.s(k));y=Math.sin(k*Math.PI)*.2;p=lerp(.5,-.25,E.s(k))}o[n]={x:s*.22,y,z,p,yaw:s*.08}}o.sw=Math.sin(ph*Math.PI+.9);o.bob=Math.abs(Math.cos(ph*Math.PI+.9));return o}
const walkMix=(p,g,k)=>{for(const q of['FR','FL'])p[q]=mix(p[q],g[q],k);p.hy+=k*(g.bob*.07-.02);p.twist+=k*g.sw*.16;p.roll+=k*g.sw*.05;p.hr-=k*g.sw*.04;p.lean+=k*.07;p.hely+=k*g.bob*.02};
const base=t=>({pos:V(0,0,0),yaw:0,hy:.72+Math.sin(t*4.2)*.010,lean:.03,twist:0,roll:Math.sin(t*2.1)*.015,sq:1,hp:-.04,hyaw:0,hr:Math.sin(t*1.7)*.03,hely:0,helx:0,helz:0,R:A.rest,L:A.rest,plan:0});
const hopArc=(t,a,d)=>{const u=cl((t-a)/d);return 4*u*(1-u)};
const impact=(p,t,T1,a=1)=>{if(t<T1)return;const e=t-T1;p.hy-=.24*a*Math.exp(-e*8)*Math.cos(e*13);p.sq+=-.15*a*Math.exp(-e*9)*Math.cos(e*20);p.lean+=.25*a*Math.exp(-e*9);p.hely+=Math.max(0,ring(t,T1+.02,.07*a,24,8));p.helx+=ring(t,T1,.09*a,22,8)};
const crouch=(p,t,T1,a=1)=>{const k=pulse(t,T1-.2,.28)*(t<T1?1:.3);p.hy-=.2*a*k;p.sq-=.06*a*k;p.lean+=.22*a*k};
const strip=a=>({w:a.w,e:a.e,d:a.d,n:a.n,c:a.c})
export {$,cl,lerp,E,mix,K,ring,pulse,A,planted,SL,gait,walkMix,base,hopArc,impact,crouch,strip};
