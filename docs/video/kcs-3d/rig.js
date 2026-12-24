// น้องเค: a real jointed 3D character (three.js). Everything is posed from numbers, no still pictures.
// Units: character is 3.0 tall. +z = the way he faces. side s: -1 = his right, +1 = his left.
import * as T from 'three';
import {TTFLoader} from 'three/addons/loaders/TTFLoader.js';
import {Font} from 'three/addons/loaders/FontLoader.js';
import {TextGeometry} from 'three/addons/geometries/TextGeometry.js';
import {TessellateModifier} from 'three/addons/modifiers/TessellateModifier.js';
export const V=(x,y,z)=>new T.Vector3(x,y,z);
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const toy=(c,r=.34,cc=.55)=>new T.MeshPhysicalMaterial({color:c,roughness:r,clearcoat:cc,clearcoatRoughness:.22,envMapIntensity:.8});
export const M={skin:toy(0xffc39a,.45,.3),teal:toy(0x0a7fae,.4,.4),yel:toy(0xffd21a),org:toy(0xff8400,.3,.6),white:toy(0xffffff,.35,.5),boot:toy(0xa8611c,.33,.7),sole:toy(0x74400f,.6,.1),eye:toy(0x1d0b06,.12,1),hi:new T.MeshBasicMaterial({color:0xffffff}),brow:toy(0x4a2412,.5,.2),blue:toy(0x1668d8,.5,.2),lid:toy(0xf5b48b,.5,.2)};
const sh=m=>{m.castShadow=m.receiveShadow=true;return m};
// ---- superellipsoid helpers (rounded toy shapes)
const se=(d,a,b,c,n)=>Math.pow(Math.pow(Math.abs(d.x/a),n)+Math.pow(Math.abs(d.y/b),n)+Math.pow(Math.abs(d.z/c),n),-1/n);
function superG(a,b,c,n,seg=64){const g=new T.SphereGeometry(1,seg,seg*3/4),p=g.attributes.position,v=V();
  for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i).normalize();v.multiplyScalar(se(v,a,b,c,n));p.setXYZ(i,v.x,v.y,v.z)}g.computeVertexNormals();fixSeam(g);return g}
function fixSeam(g){const p=g.attributes.position,n=g.attributes.normal,w=g.parameters.widthSegments+1,h=p.count/w;const a=V(),b=V();
  for(let r=0;r<h;r++){const i=r*w,j=i+w-1;a.fromBufferAttribute(n,i);b.fromBufferAttribute(n,j);a.add(b).normalize();n.setXYZ(i,a.x,a.y,a.z);n.setXYZ(j,a.x,a.y,a.z)}
  for(let i=0;i<w;i++){n.setXYZ(i,0,1,0);n.setXYZ(p.count-w+i,0,-1,0)}}
const zOn=(x,y,a,b,c,n)=>c*Math.pow(Math.max(0,1-Math.pow(Math.abs(x/a),n)-Math.pow(Math.abs(y/b),n)),1/n);
const H={a:.82,b:.62,c:.72,n:2.35}, B={a:.48,b:.53,c:.43,n:2.15};
const headZ=(x,y)=>zOn(x,y,H.a,H.b,H.c,H.n);
// ---- bendy limb: tube through shoulder/elbow/wrist, rebuilt every frame
class Limb{constructor(u0,u1,rad,mat,N=18,R=20){Object.assign(this,{u0,u1,rad,N,R});const g=new T.BufferGeometry(),ix=[];
  for(let i=0;i<N;i++)for(let j=0;j<R;j++){const a=i*(R+1)+j,b=a+R+1;ix.push(a,a+1,b,b,a+1,b+1)}
  g.setIndex(ix);g.setAttribute('position',new T.BufferAttribute(new Float32Array((N+1)*(R+1)*3),3));g.setAttribute('normal',new T.BufferAttribute(new Float32Array((N+1)*(R+1)*3),3));
  this.mesh=sh(new T.Mesh(g,mat));this.mesh.frustumCulled=false}
 set(a,k,b){const {N,R,u0,u1,rad}=this,P=this.mesh.geometry.attributes.position,Q=this.mesh.geometry.attributes.normal;
  const c=k.clone().multiplyScalar(1.7).addScaledVector(a,-.35).addScaledVector(b,-.35);
  const at=u=>a.clone().multiplyScalar((1-u)*(1-u)).addScaledVector(c,2*u*(1-u)).addScaledVector(b,u*u);
  const tan=u=>a.clone().multiplyScalar(-2*(1-u)).addScaledVector(c,2-4*u).addScaledVector(b,2*u).normalize();
  let nx=null;const q=new T.Quaternion();let pt=null;const rs=[];
  for(let i=0;i<=N;i++){const w=i/N,u=u0+(u1-u0)*Math.min(1,w*1.0);const t=tan(u),p=at(u);
   if(!nx){nx=V(1,0,0);if(Math.abs(t.x)>.8)nx.set(0,0,1);nx.addScaledVector(t,-nx.dot(t)).normalize()}else{q.setFromUnitVectors(pt,t);nx.applyQuaternion(q)}pt=t;
   const by=t.clone().cross(nx),r=rad(w);for(let j=0;j<=R;j++){const f=j/R*Math.PI*2,cs=Math.cos(f),sn=Math.sin(f);const n=nx.clone().multiplyScalar(cs).addScaledVector(by,sn);
    P.setXYZ(i*(R+1)+j,p.x+n.x*r,p.y+n.y*r,p.z+n.z*r);Q.setXYZ(i*(R+1)+j,n.x,n.y,n.z)}}
  P.needsUpdate=Q.needsUpdate=true}}
// ---- hand with 3 fingers + thumb. local +y = finger direction, +z = palm side
function finger(r,l1,l2){const g=new T.Group(),a=sh(new T.Mesh(new T.CapsuleGeometry(r,l1,6,14),M.skin)),k=new T.Group(),b=sh(new T.Mesh(new T.CapsuleGeometry(r*.96,l2,6,14),M.skin));
 a.position.y=l1/2;k.position.y=l1;b.position.y=l2/2;g.add(a,k);k.add(b);g.k=k;return g}
class Hand{constructor(s){this.s=s;const g=this.g=new T.Group();const palm=sh(new T.Mesh(superG(.155,.16,.105,2.2,32),M.skin));palm.position.y=.08;g.add(palm);
  this.f=[-1,0,1].map((k,i)=>{const f=finger(.056,i==1?.1:.085,.07);f.position.set(k*.098,.19-(k?.02:0),0);f.base=-k*.16;g.add(f);return f});
  const t=this.t=finger(.062,.10,.085);t.position.set(-s*.115,.05,.035);g.add(t);this.grip=new T.Group();this.grip.position.set(0,.16,.13);g.add(this.grip)}
 curl(c){ // c=[f nearest thumb.. far, thumb] 0 open 1 closed
  const o=this.s>0?[0,1,2]:[2,1,0];o.forEach((fi,i)=>{const f=this.f[fi],v=c[i];f.rotation.set(v*1.55,0,f.base*(1-v));f.k.rotation.x=v*1.75});
  const v=c[3],s=this.s;this.t.rotation.set(v*.95,0,s*(v<0?.95-v*1.5:.95-v*1.5));this.t.k.rotation.set(Math.max(0,v)*.9,0,-s*Math.max(0,v)*.35)}}
// ---- boot
function boot(){const g=new T.Group();const u=superG(.215,.25,.33,2.25,40),p=u.attributes.position;
 for(let i=0;i<p.count;i++){let x=p.getX(i),y=p.getY(i),z=p.getZ(i);if(z<0)z*=.72;if(y>0&&z>0)y*=1-.28*(z/.33);if(y<-.12)y=-.12;p.setXYZ(i,x,y+.2,z+.05)}u.computeVertexNormals();fixSeam(u);g.add(sh(new T.Mesh(u,M.boot)));
 const s=new T.Shape(),W=.225,z0=-.2,z1=.17;s.absarc(0,z1+.02,W,0,Math.PI);s.absarc(0,z0+.02,W*.98,Math.PI,Math.PI*2);
 const e=new T.ExtrudeGeometry(s,{depth:.055,bevelEnabled:true,bevelSize:.018,bevelThickness:.018,bevelSegments:4,curveSegments:24});e.rotateX(Math.PI/2);e.translate(0,.09,0);const so=sh(new T.Mesh(e,M.sole));g.add(so);
 // e is mirrored in z by the rotate; toe is +z
 return g}
function headPatch(){const X=.68,y0=-.52,y1=.05,nx=48,ny=30,g=new T.PlaneGeometry(1,1,nx,ny),p=g.attributes.position,uv=g.attributes.uv;
 for(let i=0;i<p.count;i++){const x=(uv.getX(i)*2-1)*X,y=y0+(y1-y0)*uv.getY(i);p.setXYZ(i,x*1.003,y*1.003,headZ(x,y)+.004)}g.computeVertexNormals();
 const c=document.createElement('canvas');c.width=1224;c.height=513;const tx=new T.CanvasTexture(c);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=8;
 const m=new T.Mesh(g,new T.MeshPhysicalMaterial({map:tx,transparent:true,roughness:.4,clearcoat:.3,polygonOffset:true,polygonOffsetFactor:-2,envMapIntensity:.6}));m.receiveShadow=true;return{m,c,tx,X,y0,y1}}
export async function makeK(){const root=new T.Group(),hips=new T.Group(),head=new T.Group(),hel=new T.Group();root.add(hips);
 // body
 const body=sh(new T.Mesh(superG(B.a,B.b,B.c,B.n),M.teal));body.position.y=.25;hips.add(body);
 {const s=new T.Shape(),w=.2,h=.13,r=.07;s.moveTo(-w,h);s.lineTo(w,h);s.lineTo(w,-h+r);s.quadraticCurveTo(w,-h,w-r,-h);s.lineTo(-w+r,-h);s.quadraticCurveTo(-w,-h,-w,-h+r);s.lineTo(-w,h);
  let g=new T.ExtrudeGeometry(s,{depth:.02,bevelEnabled:true,bevelSize:.012,bevelThickness:.012,bevelSegments:3,curveSegments:10});g=new TessellateModifier(.05,6).modify(g.toNonIndexed());const p=g.attributes.position;
  for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i)+.29;p.setXYZ(i,x,y+.25,zOn(x,y,B.a,B.b,B.c,B.n)+p.getZ(i)-.006)}g.computeVertexNormals();hips.add(sh(new T.Mesh(g,M.yel)))}
 // head
 head.position.set(0,.7,.0);hips.add(head);const sk=new T.Group();sk.position.y=.5;head.add(sk);
 sk.add(sh(new T.Mesh(superG(H.a,H.b,H.c,H.n,80),M.skin)));
 const face=headPatch();sk.add(face.m);
 const eyes=[-1,1].map(s=>{const g=new T.Group(),x=s*.325,y=.02,e=1e-3,z=headZ(x,y),n=V(-(headZ(x+e,y)-z)/e,-(headZ(x,y+e)-z)/e,1).normalize();g.position.set(x,y,z-.012);g.quaternion.setFromUnitVectors(V(0,0,1),n);
  const o=new T.Group();g.add(o);o.add(sh(new T.Mesh(superG(.148,.158,.05,2,36),M.eye)));const a=new T.Mesh(new T.SphereGeometry(1,20,16),M.hi),b=a.clone();a.scale.set(.05,.05,.014);a.position.set(.05,.062,.043);b.scale.set(.026,.026,.01);b.position.set(-.05,-.062,.042);o.add(a,b);
  const lid=new T.Mesh(new T.TorusGeometry(.12,.017,10,28,Math.PI),M.brow);lid.scale.y=.45;lid.position.z=.03;g.add(lid);sk.add(g);
  const br=sh(new T.Mesh(new T.CapsuleGeometry(.021,.15,6,12),M.brow));br.rotation.z=Math.PI/2;const bg=new T.Group();bg.add(br);bg.position.set(x,.215,headZ(x,.24)+.012);bg.rotation.y=s*.4;sk.add(bg);return{g,o,lid,bg,s}});
 // helmet
 hel.position.y=.27;sk.add(hel);const D={a:.835,b:.80,c:.77};
 {const g=new T.SphereGeometry(1,72,40,0,Math.PI*2,0,Math.PI/2);g.scale(D.a,D.b,D.c);hel.add(sh(new T.Mesh(g,M.org)));
  const pr=[],r0=.80,r1=.955,h=.085;pr.push(new T.Vector2(r0,-h));for(let i=0;i<=8;i++){const f=-Math.PI/2+i/8*Math.PI/2;pr.push(new T.Vector2(r1-.05+.05*Math.cos(f),-h+.05+.05*Math.sin(f)))}for(let i=0;i<=8;i++){const f=i/8*Math.PI/2;pr.push(new T.Vector2(r1-.07+.07*Math.cos(f),h-.07+.07*Math.sin(f)))}pr.push(new T.Vector2(r0,h));
  const b=new T.LatheGeometry(pr,96);b.scale(1,1,.95);const m=sh(new T.Mesh(b,M.org));m.position.y=.0;hel.add(m);
  const rg=new T.Mesh(new T.CapsuleGeometry(.03,.9,6,16),M.org)}
 const f=new Font(new TTFLoader().parse(await (await fetch('/fonts/Kanit-Bold.ttf')).arrayBuffer()));
 const bend=g=>{g=new TessellateModifier(.045,7).modify(g.index?g.toNonIndexed():g);const p=g.attributes.position,q=V(),n=V();for(let i=0;i<p.count;i++){const ph=.60+p.getY(i)/.80,th=p.getX(i)/(.835*Math.cos(ph)),d=p.getZ(i);
   q.set(D.a*Math.sin(th)*Math.cos(ph),D.b*Math.sin(ph),D.c*Math.cos(th)*Math.cos(ph));n.set(q.x/D.a**2,q.y/D.b**2,q.z/D.c**2).normalize();q.addScaledVector(n,d-.012);p.setXYZ(i,q.x,q.y,q.z)}g.deleteAttribute('normal');g.computeVertexNormals();return g};
 const bev={bevelEnabled:true,bevelSize:.007,bevelThickness:.012,bevelSegments:3,curveSegments:10};
 const tg=new TextGeometry('KCS',{font:f,size:.235,depth:.04,...bev});tg.computeBoundingBox();const bb=tg.boundingBox;tg.translate(-(bb.max.x+bb.min.x)/2,-.185,0);const sx=.70/(bb.max.x-bb.min.x);tg.scale(sx,1,1);hel.add(sh(new T.Mesh(bend(tg),M.white)));
 {const s=new T.Shape();s.moveTo(-.23,.10);s.lineTo(0,.205);s.lineTo(.23,.10);s.lineTo(.23,.155);s.lineTo(0,.262);s.lineTo(-.23,.155);s.closePath();hel.add(sh(new T.Mesh(bend(new T.ExtrudeGeometry(s,{depth:.04,...bev})),M.white)))}
 // limbs
 const arm=[-1,1].map(s=>{const fore=new Limb(.36,1,w=>.112-.012*w,M.skin),slv=new Limb(0,.5,w=>w>.97?.10:.152+.022*w,M.teal),hand=new Hand(s);root.add(fore.mesh,slv.mesh,hand.g);return{s,fore,slv,hand}});
 const leg=[-1,1].map(s=>{const l=new Limb(0,.97,w=>w>.97?.1:.2+.02*w,M.teal),b=boot();root.add(l.mesh,b);return{s,l,b}});
 function mouth(o,w,sm,type){const {c,tx,X,y0,y1}=face,g=c.getContext('2d'),k=c.width/(2*X);g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,c.width,c.height);g.setTransform(k,0,0,-k,c.width/2,c.height*(y1/(y1-y0)));
  g.fillStyle='#f58a8a';for(const s of[-1,1]){g.beginPath();g.ellipse(s*.53,-.17,.105,.085,0,0,7);g.fill()}
  const my=-.215;if(o<.06){g.strokeStyle='#4a1d10';g.lineWidth=.032;g.lineCap='round';g.beginPath();g.moveTo(-w,my+.02*sm);g.quadraticCurveTo(0,my-.13*sm,w,my+.02*sm);g.stroke();tx.needsUpdate=true;return}
  const h=.05+.25*o,P=new Path2D();if(type==='o'){P.ellipse(0,my-.07,w*.62,h*.62,0,0,7)}else{const u=.02+.05*sm;P.moveTo(-w,my+u);P.quadraticCurveTo(-w*.5,my-.035,0,my-.035);P.quadraticCurveTo(w*.5,my-.035,w,my+u);P.bezierCurveTo(w*1.02,my-h*.75,w*.5,my-.02-h,0,my-.02-h);P.bezierCurveTo(-w*.5,my-.02-h,-w*1.02,my-h*.75,-w,my+u)}
  g.fillStyle='#4a0a0c';g.fill(P);g.save();g.clip(P);const by=type==='o'?my-.07-h*.62:my-.02-h;g.fillStyle='#f0596a';g.beginPath();g.ellipse(0,by+.015,w*.72,.085+h*.12,0,0,7);g.fill();if(o>.35&&type!=='o'){g.fillStyle='#fff';g.beginPath();g.ellipse(0,my+.0,w*.72,.05,0,0,7);g.fill()}g.restore();g.strokeStyle='#5a1a10';g.lineWidth=.012;g.stroke(P);tx.needsUpdate=true}
 const S=V(),tmpQ=new T.Quaternion();
 // p: full pose for one instant
 function pose(p){root.position.copy(p.pos);root.rotation.set(0,p.yaw,0);
  hips.position.set(p.hx||0,p.hy,p.hz||0);hips.rotation.set(p.lean,p.twist,p.roll,'YXZ');const q=p.sq||1;hips.scale.set(1/Math.sqrt(q),q,1/Math.sqrt(q));
  head.rotation.set(p.hp,p.hyaw,p.hr,'YXZ');hel.rotation.set(p.helx||0,0,p.helz||0);hel.position.y=.27+(p.hely||0);
  eyes.forEach((e,i)=>{const b=cl(p.blink);e.o.visible=b<.8;e.o.scale.set(p.eye||1,(p.eye||1)*(1-b*.92),1);e.lid.visible=b>=.8;e.lid.rotation.z=p.happy?0:Math.PI;e.bg.position.y=.212+p.brow*.035;e.bg.rotation.z=e.s*(p.browA||0);e.o.position.set((p.gx||0)*.02,(p.gy||0)*.02,0);e.bg.visible=true});
  mouth(p.mo,p.mw,p.ms,p.mt);root.updateMatrix();hips.updateMatrix();const rInv=root.matrix.clone().invert();
  arm.forEach((a,i)=>{const t=i?p.L:p.R,s=a.s;const sh0=V(s*.36,.48,.0).applyMatrix4(hips.matrix),w=V(s*t.w[0],t.w[1],t.w[2]).applyMatrix4(hips.matrix);
   if(t.wk){const yy=V(s*t.d[0],t.d[1],t.d[2]).transformDirection(hips.matrix),q=t.W.clone().applyMatrix4(rInv).addScaledVector(yy,-(t.tip??.38));w.lerp(q,t.wk)}
   const L=.36*(1+((t.st||1)-1)*(t.wk||0)),d=w.clone().sub(sh0);let l=d.length();const mx=L*2*1.12;if(l>mx){w.copy(sh0).addScaledVector(d,mx/l);d.setLength(mx);l=mx}
   const h=Math.sqrt(Math.max(0,L*L-l*l/4)),dn=d.clone().normalize(),pole=V(s*t.e[0],t.e[1],t.e[2]).transformDirection(hips.matrix);pole.addScaledVector(dn,-pole.dot(dn)).normalize();
   const el=sh0.clone().addScaledVector(d,.5).addScaledVector(pole,h);a.slv.set(sh0,el,w);a.fore.set(sh0,el,w);
   const y=V(s*t.d[0],t.d[1],t.d[2]).transformDirection(hips.matrix),z=V(s*t.n[0],t.n[1],t.n[2]).transformDirection(hips.matrix);z.addScaledVector(y,-z.dot(y)).normalize();const x=y.clone().cross(z);
   a.hand.g.position.copy(w).addScaledVector(y,-.03);a.hand.g.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,z));a.hand.curl(t.c)});
  leg.forEach((a,i)=>{const t=i?p.FL:p.FR,s=a.s;const hp=V(s*.215,-.1,0).applyMatrix4(hips.matrix);a.b.position.set(t.x,t.y,t.z);a.b.rotation.set(t.p||0,t.yaw||0,0,'YXZ');a.b.updateMatrix();const an=V(0,.26,-.03).applyMatrix4(a.b.matrix);
   const d=an.clone().sub(hp),l=d.length(),Lg=.27,h=Math.sqrt(Math.max(0,Lg*Lg-l*l/4)),f=V(s*.25,0,1).transformDirection(hips.matrix);f.addScaledVector(d,-f.dot(d)/(l*l)).normalize();a.l.set(hp,hp.clone().addScaledVector(d,.5).addScaledVector(f,h),an)})}
 return{root,hips,head,pose,arm,leg}}
