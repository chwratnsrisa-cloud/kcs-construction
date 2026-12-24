// Construction-site set, house that assembles itself, particles.
import * as T from 'three';import {V} from './rig.js';
const rnd=(s=>()=>(s=(s*16807)%2147483647)/2147483647)(77);
const std=(c,r=.8,o={})=>new T.MeshStandardMaterial({color:c,roughness:r,...o});
const box=(w,h,d,m)=>{const x=new T.Mesh(new T.BoxGeometry(w,h,d),m);x.castShadow=x.receiveShadow=true;return x};
function tex(w,h,f){const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=8;return t}
export function makeSet(scene){
 const sky=new T.Mesh(new T.SphereGeometry(90,32,24),new T.MeshBasicMaterial({side:T.BackSide,fog:false,map:tex(16,512,(g,w,h)=>{const q=g.createLinearGradient(0,0,0,h);q.addColorStop(0,'#1f6fc0');q.addColorStop(.33,'#58a9e6');q.addColorStop(.46,'#ffd9a0');q.addColorStop(.5,'#ffb765');q.addColorStop(1,'#c98a4a');g.fillStyle=q;g.fillRect(0,0,w,h)})}));scene.add(sky);
 const gt=tex(512,512,(g,w,h)=>{g.fillStyle='#b98f63';g.fillRect(0,0,w,h);for(let i=0;i<2600;i++){const a=rnd();g.fillStyle=a<.5?'rgba(90,58,30,.16)':'rgba(255,225,180,.16)';const r=1+rnd()*5;g.beginPath();g.ellipse(rnd()*w,rnd()*h,r*1.6,r,0,0,7);g.fill()}});gt.repeat.set(16,16);
 const gr=new T.Mesh(new T.PlaneGeometry(160,160),std(0xffffff,.95,{map:gt}));gr.rotation.x=-Math.PI/2;gr.receiveShadow=true;scene.add(gr);
 // background: scaffold, block stacks, cones, crane, trees
 const st=std(0x5b6672,.5,{metalness:.5}),pl=std(0xc9924e);
 for(const [X,Z,n] of[[-9,-13,3],[9.5,-14,4]]){const g=new T.Group();for(let f=0;f<n;f++)for(const x of[-2,0,2]){for(const z of[-.6,.6]){const p=box(.09,2,.09,st);p.position.set(x,f*2+1,z);g.add(p)}}for(let f=1;f<=n;f++){const p=box(4.6,.1,1.3,pl);p.position.y=f*2;g.add(p);for(const z of[-.6,.6]){const b=box(4.2,.06,.06,st);b.position.set(0,f*2-1,z);g.add(b)}}g.position.set(X,0,Z);scene.add(g)}
 const bl=std(0xb9b4aa,.9);for(const [X,Z,a,b] of[[-8.6,-3.4,4,3],[6.6,-4.6,4,4],[-6.5,-6,5,3]])for(let i=0;i<a;i++)for(let j=0;j<b;j++){const m=box(.72,.36,.42,bl);m.position.set(X+i*.76-(j%2)*.2,.18+j*.375,Z+(rnd()-.5)*.05);m.rotation.y=(rnd()-.5)*.06;scene.add(m)}
 const cones=[],cm=std(0xff5a12,.4),wm=std(0xffffff,.4);for(const [X,Z] of[[-2.6,.6],[2.9,-.4],[3.7,2.0],[-3.4,2.6]]){const g=new T.Group();const c=new T.Mesh(new T.CylinderGeometry(.05,.24,.75,24),cm);c.position.y=.42;const w=new T.Mesh(new T.CylinderGeometry(.115,.165,.18,24),wm);w.position.y=.47;w.scale.set(1.04,1,1.04);const b=box(.6,.06,.6,cm);b.position.y=.03;[c,w].forEach(m=>m.castShadow=true);g.add(c,w,b);g.position.set(X,0,Z);scene.add(g);cones.push(g)}
 const cr=new T.Group(),cy=std(0xf0b323,.5);const mast=box(.5,16,.5,cy);mast.position.y=8;const jib=box(15,.4,.4,cy);jib.position.set(3.5,16,0);const cab=box(4,.03,.03,st);cr.add(mast,jib);const rope=box(.05,6,.05,st);rope.position.set(8,13,0);cr.add(rope);cr.position.set(-13,0,-26);cr.rotation.y=-.3;scene.add(cr);
 const tm=std(0x4f8a3a,.9),tk=std(0x6b4a2d);for(let i=0;i<16;i++){const g=new T.Group(),s=1+rnd()*.8;const k=box(.3,2,.3,tk);k.position.y=1;const c=new T.Mesh(new T.IcosahedronGeometry(1.5,2),tm);c.position.y=2.9;c.scale.y=1.15;g.add(k,c);g.scale.setScalar(s);g.position.set(-24+i*3.3,0,-24-rnd()*6);scene.add(g)}
 return{sky,gr,cones}}
// ---- the house: single storey, on spread footings (ฐานรากแผ่, no piles), sits on a cut block of soil
export function makeHouse(pay){const g=new T.Group(),parts=[];const add=(m,t,from,sp=0)=>{if(pay)t=t<.1?-9:t<.34||(t>=.48&&t<.6)?(t-.18)*.4:t<.45?1:t>1.1?2.12:t>=.9?3+(t-.98):2+(t-.6)*.3;m.userData={p:m.position.clone(),t,from,sp};parts.push(m);g.add(m)};
 const con=std(0xc3c2be,.85),wall=std(0xfff0d0,.8),roof=std(0x39434f,.45,{metalness:.3}),dk=std(0x2a2f36,.4),gl=new T.MeshPhysicalMaterial({color:0x7cc4ea,roughness:.08,metalness:.1,clearcoat:1}),so=std(0x7a5232,1);
 const soil=box(8.4,1.1,5.4,so);soil.position.y=.55;add(soil,0,V(0,-1.6,0));const grass=box(8.44,.1,5.44,std(0x79ad48,.9));grass.position.y=1.12;add(grass,.05,V(0,-1.6,0));
 const F=[-3,0,3];F.forEach((X,i)=>{for(const z of[2.5,-2]){const x=X===0&&z>0?-1.0:X;const f=box(1.25,.24,z>0?.66:1.2,con);f.position.set(x,.3,z);add(f,.18+i*.05,V(0,5,3));const n=box(.34,.9,.34,con);n.position.set(x,.85,z);add(n,.26+i*.05,V(0,6,3));const c=box(.3,2.5,.3,con);c.position.set(x,2.55,z>0?2.0:-2);add(c,.48+i*.05,V(0,8,0),1)}});
 const slab=box(7.2,.26,5,con);slab.position.set(0,1.3,-.05);add(slab,.38,V(0,7,0));

 if(pay)for(const [w,d,x,z] of[[6.4,.2,0,2],[6.4,.2,0,-2],[.2,4,-3,0],[.2,4,3,0],[.12,4.4,-1.5,0],[.12,4.4,0,0],[.12,4.4,1.5,0]]){const b=box(w,.2,d,w>1||d<4.2?con:std(0x8d99a6,.4,{metalness:.5}));b.position.set(x,3.86,z);add(b,.4,V(0,6,0))}
 const wl=(w,h,d,x,y,z,t,from)=>{const m=box(w,h,d,wall);m.position.set(x,y,z);add(m,t,from)};
 wl(2.5,2.5,.16,-2.1,2.68,1.85,.72,V(-9,1,2));wl(1.5,2.5,.16,2.6,2.68,1.85,.78,V(9,1,2));wl(2.7,.55,.16,.5,3.65,1.85,.86,V(0,7,3));wl(.16,2.5,3.9,-3.3,2.68,-.1,.66,V(-9,2,0));wl(.16,2.5,3.9,3.3,2.68,-.1,.7,V(9,2,0));wl(6.7,2.5,.16,0,2.68,-1.95,.6,V(0,8,-3));
 const door=box(2.62,1.95,.08,gl);door.position.set(.5,2.4,1.85);add(door,.98,V(0,0,8));for(const x of[-.8,.5,1.8]){const f=box(.08,1.95,.14,dk);f.position.set(x,2.4,1.87);add(f,1.0,V(0,0,8))}
 const win=box(1.2,1.0,.08,gl);win.position.set(-2.1,2.85,1.95);add(win,1.04,V(-5,0,6));for(const [w,h,x,y] of[[1.36,.09,-2.1,3.38],[1.36,.09,-2.1,2.32],[.09,1.1,-2.75,2.85],[.09,1.1,-1.45,2.85],[.06,1.0,-2.1,2.85]]){const f=box(w,h,.12,dk);f.position.set(x,y,1.97);add(f,1.06,V(-5,0,6))}
 const rf=new T.Group();const r=box(8,.2,5.8,roof);const e=box(8.06,.3,.1,std(0xe2560d,.4));e.position.set(0,-.02,2.92);rf.add(r,e);for(let i=0;i<20;i++){const b=box(.05,.05,5.8,roof);b.position.set(-3.8+i*.4,.12,0);rf.add(b)}rf.rotation.x=-.12;rf.position.set(0,4.3,.1);add(rf,1.15,V(0,9,0));
 g.traverse(o=>{if(o.isMesh)o.castShadow=o.receiveShadow=true});
 const D=.5;function set(t){ // t seconds since impact
  g.visible=t>0;for(const m of parts){const u=m.userData,k=(t-u.t)/D;if(k<=0){m.visible=false;continue}m.visible=true;const e=1-Math.pow(1-Math.min(1,k),3);const bt=t-u.t-D;const b=bt>0?Math.exp(-bt*11)*Math.sin(bt*34)*.07:0;m.position.copy(u.p).addScaledVector(u.from,1-e);m.position.y+=b;if(!m.userData.rx)m.userData.rx=m.rotation.x||1e-9;m.rotation.x=(Math.abs(m.userData.rx)<1e-6?0:m.userData.rx)+(1-e)*(u.p.x>0?1.2:-1.2);m.rotation.z=(1-e)*(u.p.x>0?-.9:.9)}}
 return{g,set,ends:parts.map(m=>m.userData.t+D)}}
// ---- particles: every position is computed from time, so frames always match
export function makeFX(scene){const soft=(()=>{const c=document.createElement('canvas');c.width=c.height=128;const g=c.getContext('2d');const q=g.createRadialGradient(64,64,0,64,64,64);q.addColorStop(0,'rgba(255,255,255,.9)');q.addColorStop(.45,'rgba(255,255,255,.45)');q.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=q;g.fillRect(0,0,128,128);return new T.CanvasTexture(c)})();
 const list=[];
 function puff(t0,o,v,life,s0,s1,c=0xe0c19a,a=.75){const m=new T.Sprite(new T.SpriteMaterial({map:soft,color:c,transparent:true,depthWrite:false}));scene.add(m);list.push(t=>{const k=(t-t0)/life;m.visible=k>0&&k<1;if(!m.visible)return;const d=(1-Math.exp(-3*(t-t0)))/3;m.position.set(o.x+v.x*d,Math.max(.05,o.y+v.y*d),o.z+v.z*d);m.scale.setScalar(s0+(s1-s0)*Math.sqrt(k));m.material.opacity=a*(1-k)*Math.min(1,k*12)})}
 function chip(t0,o,v,s,c){const m=box(s,s*.7,s*.9,std(c,.8));scene.add(m);const w=V(rnd()*14-7,rnd()*14-7,rnd()*14-7);list.push(t=>{const u=t-t0;m.visible=u>0&&u<1.3;if(!m.visible)return;let y=o.y+v.y*u-7.5*u*u;const tl=(v.y+Math.sqrt(v.y*v.y+30*o.y))/15;const q=Math.min(u,tl);if(u>tl)y=s*.35;m.position.set(o.x+v.x*q,Math.max(s*.35,y),o.z+v.z*q);m.rotation.set(w.x*q,w.y*q,w.z*q);const f=Math.min(1,(1.3-u)*5);m.scale.setScalar(Math.max(.001,f))})}
 function ring(t0,o,r,life,c,a=.9){const m=new T.Mesh(new T.RingGeometry(.86,1,80),new T.MeshBasicMaterial({color:c,transparent:true,depthWrite:false,side:T.DoubleSide}));m.rotation.x=-Math.PI/2;m.position.copy(o);scene.add(m);list.push(t=>{const k=(t-t0)/life;m.visible=k>0&&k<1;if(!m.visible)return;m.scale.setScalar(.3+r*(1-Math.pow(1-k,3)));m.material.opacity=a*(1-k)})}
 return{puff,chip,ring,rnd,set:t=>list.forEach(f=>f(t))}}
