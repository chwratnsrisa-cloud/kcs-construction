// What the mascot does in a shot: act(name, seconds since the shot started, length, p) changes the pose p. Arms: R = his right (left of the screen), L = his left (towards the prop)
import {cl,lerp,E,K,ring,pulse,A,gait,walkMix,hopArc,impact} from '/ad/kit.js';
const P={...A,pt:{w:[.95,.58,.25],e:[.3,-1,-.2],d:[1,.3,.15],n:[0,.2,1],c:[0,1,1,1]},palm:{w:[.84,.34,.38],e:[.8,-.8,-.3],d:[.85,.35,.45],n:[-.1,.9,.3],c:[0,0,0,0]},push:{w:[.48,.42,.86],e:[1,-.5,-.2],d:[.05,.9,.35],n:[0,-.2,1],c:[.1,.1,.1,0]},cheek:{w:[.50,.86,.52],e:[1,-.7,0],d:[-.25,1,-.1],n:[-1,0,-.1],c:[.15,.15,.15,.1]},brow:{w:[.34,1.28,.66],e:[1,-.2,0],d:[-1,.2,.1],n:[0,-1,.2],c:[0,0,0,.2]},cam:{w:[.22,.52,.98],e:[1,-.5,-.3],d:[-.12,.16,1],n:[0,-1,.2],c:[0,1,1,1]},wide:{w:[1.0,.52,.05],e:[.2,-1,-.2],d:[1,.12,0],n:[0,.2,1],c:[0,0,0,-.2]},hang:{w:[.52,-.08,.26],e:[1,-.1,-.6],d:[.05,-1,.2],n:[-1,0,.1],c:[.3,.3,.3,.2]},mouth:{w:[.30,.72,.74],e:[1,-.7,0],d:[-.75,.55,.1],n:[-.2,-.1,-1],c:[.2,.2,.2,.1]},hold:{w:[.62,.62,.66],e:[1,-.8,0],d:[.1,.6,.8],n:[-.6,-.6,.2],c:[.85,.85,.85,.7]},fly:{w:[.72,.95,.35],e:[1,-.3,0],d:[.5,1,.2],n:[0,0,1],c:[0,0,0,0]}};
export {P};const shock=(p,o=1)=>{p.eye=1.3;p.brow=1.4;p.browA=.35;p.mt=o?'o':'';p.ms=-.3;return p};
const go=(u,a,b,s=0,d=.24)=>K(u,[[0,a],[s,a],[s+d,b,'b']]);
export function act(n,u,D,p,k){const F=(u*2.0)%1,run=(d,m=1)=>walkMix(p,gait(d),m),air=y=>{p.pos.y+=y},arms=(r,l=r,s=0)=>{p.R=go(u,A.rest,r,s);p.L=go(u,A.rest,l,s)},sw=f=>{const a=Math.sin(u*f);return a};
 p.hyaw=.0;p.gx=0;const look=(y,h=0)=>{p.hyaw=go(u,0,y,0,.3);p.hp+=h;p.gx=y*1.6};
 const bob=(a=.05,f=9)=>{p.hy+=Math.abs(Math.sin(u*f*.5))*a};
 switch(n){
 case'runfwd':{const z=lerp(-3.6,0,E.o(cl(u/.9)));p.pos.z+=z;const m=1-cl((u-.75)/.25);run(u*3.4,m);p.R={...P.flail,w:[.8,.7+sw(24)*.2*m,.3]};p.L={...P.flail,w:[.8,.7-sw(24)*.2*m,.3]};if(u>.9){p.R=go(u-.9,p.R,P.stop);p.L=go(u-.9,p.L,P.stop)}shock(p);break}
 case'chase':run(u*3.2,.9);p.R={...P.up,w:[.5,.95+sw(9)*.1,.45],c:[0,0,0,0]};p.L={...P.up,w:[.5,.85-sw(9)*.1,.5],c:[0,0,0,0]};p.hp=-.32;shock(p);p.pos.z+=-.5+u*.2;break;
 case'runaway':p.pos.z+=lerp(-1.6,.7,cl(u/D));run(u*3.8,1);p.yaw=sw(5)*.12;p.R={...P.flail,w:[.8,.8+sw(22)*.22,.2]};p.L={...P.flail,w:[.8,.8-sw(22)*.22,.2]};shock(p);p.hyaw=sw(4)*.4;break;
 case'runaround':{const a=u*2.4;p.pos.x+=Math.sin(a)*1.25;p.pos.z+=Math.cos(a)*.9-.9;p.yaw=a+1.57;p.hyaw=0;run(u*3.2,1);p.R=mixA(A.swL,A.swB,.5+.5*sw(16));p.L=mixA(A.swB,A.swL,.5+.5*sw(16));p.happy=F<.5;break}
 case'walk':p.pos.x+=lerp(-1.1,1.0,cl(u/D));p.yaw=1.2;p.hyaw=-.7;run(u*1.7,1);p.R=mixA(A.swL,A.swB,.5+.5*sw(9));p.L=mixA(A.swB,A.swL,.5+.5*sw(9));break;
 case'climb':run(u*1.4,.8);p.R=mixA(A.swL,P.pt,.4+.4*sw(7));p.L=go(u,A.rest,P.pt);look(.45);bob(.05);break;
 case'think':arms(P.think,P.akimbo);p.hyaw=.28+sw(1.6)*.12;p.hp-=.1;p.gx=.8;p.gy=.7;p.browA=.2;p.hr=.1;break;
 case'shrug':arms(P.palm);p.hr=.16*Math.sin(Math.min(u*3,1.57))+sw(2)*.04;p.hy+=.03*pulse(u,.05,.5);p.R.w=[.84,.34+.1*pulse(u,.1,.5),.38];p.browA=-.35;p.brow=1;p.ms=-.3;look(.12);break;
 case'sad':arms(P.hang);p.hp=.2;p.browA=-.45;p.brow=.6;p.ms=-.9;p.lean+=.1;p.gy=-.6;p.hyaw=sw(1.8)*.12;break;
 case'shock':arms(P.cheek);shock(p);p.mo=Math.max(p.mo||0,.5*Math.exp(-u*1.2));p.hy+=ring(u,.02,.12,22,6);look(.3);p.hr+=ring(u,0,.12,20,5);break;
 case'lookup':arms(P.akimbo,P.brow);p.hp=-.3;p.hyaw=.3+sw(1.5)*.14;p.gy=1;p.brow=1;break;
 case'akimbo':arms(P.akimbo);p.hyaw=.1+sw(1.4)*.08;bob(.02,5);p.lean-=.04;break;
 case'push':{arms(P.push);const q=pulse((u*1.1)%1,.0,.6);p.lean+=.12+.1*q;p.yaw+=.55;p.hyaw=-.2;break}
 case'happy':arms(P.fly);p.happy=1;bob(.13,13);p.hr=sw(6)*.07;break;
 case'up':arms(P.akimbo,P.up);p.L=go(u,A.rest,{...P.up,w:[.58,1.02+Math.abs(sw(7))*.05,.2]});bob(.05,8);p.happy=u>.2&&u<.9;p.hyaw=.1;break;
 case'thumb':arms(P.thumb,P.akimbo);p.happy=u>.25&&u<.75;p.hr=-.06;p.R=go(u,A.rest,{...P.thumb,w:[.46,.36+ring(u,.24,.12,20,7),.7]});break;
 case'faint':{const q=E.i(cl((u-.15)/.4));p.rx=-1.35*q+ring(u,.55,.1,20,7);p.pos.z-=q*.7;p.pos.y+=.32*q;arms(P.wide);p.blink=u>.5?1:0;p.eye=1.2;p.mt='o';p.brow=1;break}
 case'jump':air(hopArc(u%.62,.06,.46)*.55);p.sq=1+.07*Math.sin(u*10);arms(P.fly);p.FR.p=p.FL.p=.25;p.happy=u%1.2>.6;break;
 case'inflate':arms(P.mouth);p.mt='o';p.mo=.5+.2*sw(9);p.eye=1.15;p.brow=1;p.lean+=.06*sw(4.5);p.sq=1+.04*sw(9);look(.35);p.browA=.3;break;
 case'blown':{const q=E.o(cl(u/.7));p.pos.z+=-2.2*q;p.pos.y+=1.3*Math.sin(q*3.14)*.9;p.rx=-.9*Math.sin(q*3.14);arms(P.wide,P.wide,-1);p.R={...P.wide,w:[1,.5+sw(20)*.2,.3]};shock(p);p.mo=.9;impact(p,u,.72,.9);if(u>.72){p.mo=0;p.mt='';p.ms=-.6}break}
 case'whisper':p.R=go(u,A.rest,P.akimbo);p.L=go(u,A.rest,{...P.call,w:[.56,.86,.62],d:[-.1,1,.1],n:[-1,0,.1],c:[0,0,0,.1]});p.lean+=.2;p.hyaw=-.12;p.hr=-.1;p.gx=sw(2.4)*.9;p.pos.z+=.35*E.o(cl(u/.4));p.hy-=.05;break;
 case'slidein':{const q=E.o(cl(u/.55));p.pos.x+=lerp(-5,0,q);p.roll+=lerp(-.35,0,q)+ring(u,.5,.1,18,6);p.R=go(u,P.wide,P.akimbo,.5);p.L=go(u,P.wide,P.palm,.5);p.happy=u>.6&&u<1;break}
 case'kick':{const q=pulse(u,.12,.5);p.FR.y+=q*.75;p.FR.z+=q*.75;p.FR.p=-q*.9;p.lean-=q*.35;p.yaw+=.35;arms(P.wide);p.hy+=q*.05;p.ms=1;break}
 case'count2':case'count3':{const f=n=='count2'?2:3,i=Math.min(f,1+Math.floor(cl(u/D)*f*1.15)),c=i==1?[0,1,1,1]:i==2?[0,0,1,1]:[0,0,0,1];p.R=go(u,A.rest,{...P.three,c,w:[.78,.62+.06*pulse((u*f*1.15/D)%1,0,.5),.46]});p.L=go(u,A.rest,P.akimbo);p.hyaw=-.1;break}
 case'surf':p.pos.y+=.95+sw(3.4)*.22;p.roll+=sw(2.6)*.2;p.yaw=.7;p.hyaw=-.5;p.hy-=.14;p.R={...P.wide,w:[1,.5+sw(5)*.2,.2]};p.L={...P.wide,w:[1,.5-sw(5)*.2,.2]};p.eye=1.2;p.brow=1;p.lean+=.1;break;
 case'call':arms(P.akimbo,P.call);p.hr=.1;p.hyaw=.1;bob(.02);break;
 case'hot':p.R=go(u,A.rest,{...P.wave,w:[.62+sw(17)*.12,.86,.55],d:[-.2+sw(17)*.5,1,.1]});p.L=go(u,A.rest,P.brow);p.hp=-.05;p.browA=-.4;p.ms=-.6;p.roll+=sw(3)*.06;p.hr=sw(3)*.08;p.sq=.97;break;
 case'watering':p.R=go(u,A.rest,P.akimbo);p.L=go(u,A.rest,P.hold);p.yaw+=.3;p.hyaw=.25;p.lean+=.07;bob(.03,7);p.happy=u%2>1.5;break;
 case'peekcrack':p.pos.x+=sw(2.2)*.35;p.hr=sw(2.2)*.22;p.lean+=.22;p.eye=1.25;p.brow=1;arms(P.mouth,P.brow);p.gx=-sw(2.2);p.hy-=.1;break;
 case'detective':p.R=go(u,A.rest,P.think);p.L=go(u,A.rest,P.back);p.yaw+=.45;p.lean+=.2;p.hyaw=.2+sw(1.7)*.12;p.gx=1;p.browA=.35;p.blink=u%1.8<.12?1:0;p.pos.x+=.15*sw(1.4);break;
 case'wave':p.L=go(u,A.rest,{...P.wave,w:[.86+sw(12)*.13,.7,.2],d:[.12+sw(12)*.5,1,.05]});p.R=go(u,A.rest,P.akimbo);p.happy=u<1;p.hr=.08;break;
 case'paddle':p.pos.y+=.42+sw(4)*.08;p.hy-=.18;p.roll+=sw(4)*.12;p.R={...P.hold,w:[.72,.35+sw(8)*.2,.55+Math.cos(u*8)*.3]};p.L={...P.hold,w:[.72,.35-sw(8)*.2,.55-Math.cos(u*8)*.3]};shock(p);p.mo=Math.max(p.mo||0,.35);break;
 case'dodge':{const q=E.o(cl((u-.12)/.25));p.pos.x-=q*.5;p.roll+=.28*q*Math.exp(-Math.max(0,u-.5)*2);arms(P.stop,P.stop);shock(p);impact(p,u,.38,.6);break}
 case'buried':p.pos.y-=1.15*E.o(cl((u-.1)/.3))-.12*Math.abs(sw(5));p.R={...P.flail,w:[.75,.95+sw(15)*.15,.4]};p.L={...P.flail,w:[.75,.95-sw(15)*.15,.4]};shock(p);p.hr=sw(8)*.1;break;
 case'burst':{const q=E.b(cl(u/.4));p.pos.y+=lerp(-1.6,0,q)+.5*hopArc(u,.1,.5);arms(P.fly,P.fly,0);p.eye=1.2;p.brow=1;p.hely=Math.max(0,ring(u,.3,.3,9,4));break}
 case'wakeup':{const q=E.b(cl((u-.16)/.22));p.rx=lerp(-1.25,0,q);p.pos.y+=.35*(1-q);p.pos.z-=.6*(1-q);p.R=u<.2?P.hang:P.cheek;p.L=u<.2?P.hang:P.cheek;p.blink=u<.2?1:0;if(u>.2)shock(p,0);p.hr=ring(u,.3,.15,20,5);break}
 case'sleep':p.rx=-1.38;p.pos.y+=.98;p.pos.z-=.55;p.R=p.L=P.chest;p.blink=1;p.happy=0;p.sq=1+.03*sw(2.5);p.ms=.8;break;
 case'dropin':k.lift(p,4.2*(1-E.i(cl(u/.32))),.4);impact(p,u,.32,1.1);p.R=K(u,[[0,P.up],[.32,A.plant],[.75,A.plant],[.95,P.up,'b']]);p.L=K(u,[[0,P.up],[.32,A.plant],[.75,A.plant],[.95,P.up,'b']]);p.eye=1.1;break;
 case'pointcam':arms(P.cam,P.akimbo);p.lean+=.12;p.R=go(u,A.rest,{...P.cam,w:[.22,.52,.98+ring(u,.24,.12,20,6)]});p.browA=.3;break;
 case'dance':{const b=sw(9);p.R={...P.up,w:[.62,.75+b*.28,.3]};p.L={...P.up,w:[.62,.75-b*.28,.3]};p.roll+=b*.1;p.hx=b*.1;bob(.12,18);p.yaw=sw(4.5)*.4;p.happy=u%1>.5;break}
 case'tangle':p.R={...P.hold,w:[.5,.7+sw(13)*.15,.6]};p.L={...P.hold,w:[.5,.7-sw(13)*.15,.6]};p.roll+=sw(11)*.12;p.hyaw=sw(7)*.3;p.browA=.35;p.mo=Math.max(p.mo||0,.2);break;
 case'dig':{const q=.5+.5*sw(5);p.R=mixA({...A.plant},{...P.hold,w:[.3,.7,.7]},q);p.L=mixA({...A.plant,w:[.8,-.05,.6]},{...P.hold,w:[.85,.9,.6]},q);p.lean+=.28*(1-q);p.yaw+=.4;break}
 case'juggle':p.R={...P.palm,w:[.75,.42+.25*sw(8),.55]};p.L={...P.palm,w:[.75,.42-.25*sw(8),.55]};p.hp=-.28;p.hyaw=sw(4)*.3;p.gy=1;p.roll+=sw(4)*.07;p.eye=1.15;p.pos.x+=sw(3)*.18;p.mo=Math.max(p.mo||0,.15);break;
 case'hammer':{const c=u%.62,q=c<.36?E.s(c/.36):1-E.i(cl((c-.36)/.12));p.L=mixA(P.hold,{...P.up,w:[.62,1.0,.0],c:[.9,.9,.9,.8]},q);p.R=go(u,A.rest,P.akimbo);p.yaw+=.4;p.lean+=.1*(1-q);break}
 case'split':{const q=E.o(cl((u-.1)/D*1.6));p.FR.x-=.55*q;p.FL.x+=.55*q;p.hy-=.32*q;p.R={...P.wide,w:[1.02,.45+sw(20)*.03,.1]};p.L={...P.wide,w:[1.02,.45-sw(20)*.03,.1]};shock(p);p.browA=.4;p.mo=Math.max(p.mo||0,.4);p.hr=sw(16)*.03;break}
 case'ride':p.pos.y+=.35+sw(3)*.3;arms(P.fly);p.roll+=sw(3)*.1;p.happy=sw(3)>.2;break;
 case'float':p.pos.y+=.5+sw(2.4)*.15;p.roll+=sw(1.7)*.12;p.hy-=.1;p.R=go(u,A.rest,P.akimbo);p.L=go(u,A.rest,P.brow);p.hyaw=.3;break;
 case'dive':{const q=E.s(cl((u-.05)/.6));p.rx=1.1*q;p.pos.y+=2.4+hopArc(u,0,.7)*.7-3.0*E.s(cl(u/D))*1.0;p.pos.z+=.2;p.R=P.up;p.L=P.up;p.FR.p=p.FL.p=.8;p.hp=-.5;p.eye=1.15;break}
 case'swat':{const c=(u*1.6)%1,q=c<.5?1:0;p.R=mixA(P.wide,{...P.push,w:[.12,.95,.7]},E.s(cl(Math.sin(u*10)*.8+.5)));p.L=mixA(P.wide,{...P.push,w:[.12,.95,.7]},E.s(cl(Math.sin(u*10)*.8+.5)));p.hyaw=sw(5)*.4;p.gx=sw(5);p.browA=.4;break}
 case'grab':p.R=go(u,A.rest,P.stop,.0,.12);p.L=go(u,A.rest,{...P.hold,w:[.55,.95,.7]},0,.12);shock(p);p.lean+=.1;p.hy+=ring(u,.12,.08,24,6);look(.25);break;
 case'turn':p.R=go(u,A.rest,P.akimbo);p.L=go(u,A.rest,{...P.hold,w:[.8+.06*sw(6),.55,.55],d:[.3+.5*sw(6),.8,.4]});p.yaw+=.35;p.hyaw=.15;break;
 case'pushdoor':p.L=go(u,A.rest,{...P.push,w:[.85,.42,.55+.22*sw(4)]});p.R=go(u,A.rest,P.akimbo);p.yaw+=.4;p.lean+=.08*sw(4);p.hyaw=.1;break;
 case'slip':{const q=E.s(cl((u-.1)/D));p.pos.y+=.75*Math.sin(q*2.6);p.rx=-1.15*q;p.FR.z+=.4*q;p.FL.z+=.55*q;p.FL.y+=.2;p.R={...P.wide,w:[1,.75+sw(6)*.15,.1]};p.L={...P.wide,w:[1,.75-sw(6)*.15,.1]};shock(p);p.mo=Math.max(p.mo||0,.6);p.hely=.1*q;break}
 case'slip2':p.hy-=.34;p.FR.z+=.42;p.FL.z+=.42;p.FR.p=p.FL.p=-.6;p.R=go(u,A.rest,A.plant);p.L=go(u,A.rest,{...P.brow,w:[.42,1.2,.45]});p.hp=.1;p.browA=-.45;p.ms=-.8;p.hr=sw(2)*.08;break;
 case'hold':p.L=go(u,A.rest,{...P.hold,w:[.85,.5,.5]});p.R=go(u,A.rest,P.akimbo);p.happy=u>.4&&u<1;p.hyaw=.1;p.yaw+=.2;break;
 case'trip':{const q=pulse(u,.15,.8);p.lean+=.5*q;p.hy-=.1*q;p.FR.y+=.35*q;p.FR.z-=.3*q;p.R={...P.flail,w:[.85,.6+q*.3+sw(20)*.1*q,.5]};p.L={...P.flail,w:[.85,.6-sw(20)*.1*q,.5]};shock(p);p.pos.x+=.3*E.o(cl(u/.8));break}
 case'chest':p.R=go(u,A.rest,P.chest);p.L=go(u,A.rest,A.rest);p.hr=.08;p.ms=1;p.browA=-.15;p.blink=u%2.6<.35?1:0;p.happy=0;p.hyaw=sw(.9)*.1;break;
 case'conduct':p.R={...P.up,w:[.7,.75+.3*sw(5),.4]};p.L={...P.up,w:[.7,.75+.3*sw(5),.4]};p.hp=-.12;bob(.06,10);p.eye=1.1;break;
 case'spin':p.yaw+=E.s(cl(u/1.1))*6.283;arms(P.wide);p.hy+=.1*pulse(u,0,1.1);p.happy=u>1.1&&u<1.7;break;
 case'fly':p.pos.y+=.8+sw(3)*.15;arms(P.fly);p.FR.p=p.FL.p=.4;p.rx=.1*sw(2);p.happy=u%1.4>.9;break;
 case'stop':arms(P.stop,P.akimbo);p.lean-=.06;p.browA=.35;p.R=go(u,A.rest,{...P.stop,w:[.44,.44+ring(u,.22,.1,22,7),.85]},0,.16);break;
 case'point':arms(P.akimbo,P.pt);p.hyaw=.28*(Math.sin(u*1.6)*.5+.5);p.L=go(u,A.rest,{...P.pt,w:[.95+.04*sw(9),.58,.25]});break;
 case'talk':{const c=u%2.6,q=E.s(cl(Math.sin(u*2.4)*1.6*.5+.5));p.R=go(u,A.rest,mixA(P.palm,P.akimbo,q));p.L=go(u,A.rest,mixA({...P.up,w:[.62,.8,.35],c:[0,1,1,1]},P.palm,q));p.hyaw=.16*sw(1.7);p.hr=.06*sw(2.3);bob(.03,7);break}
 case'phone':p.R=go(u,A.rest,{...P.pt,w:[.85,.72,.3],d:[.8,.7,.1]});p.L=go(u,A.rest,P.akimbo);p.hyaw=-.3;p.hp=-.1;bob(.03,7);break;
 case'point2':p.R=go(u,A.rest,{...P.up,w:[.66,1.0+.05*sw(8),.3],c:[0,1,1,1]});p.L=go(u,A.rest,P.akimbo);p.hp=-.16;p.hyaw=-.15;bob(.03,7);break;
 case'vsL':p.R=go(u,A.rest,P.pt);p.L=go(u,A.rest,P.akimbo);p.hyaw=-.35;p.browA=.35;p.ms=-.4;break;case'vsR':p.L={...P.thumb,w:[.62,.5,.6]};p.R=P.akimbo;p.hyaw=.3;p.ms=1;break;
 case'num1':case'num2':case'num3':case'num4':case'num5':{const i=+n[3],c=i==1?[0,1,1,1]:i==2?[0,0,1,1]:i==3?[0,0,0,1]:i==4?[0,0,0,1]:[0,0,0,-.2];p.R=go(u,A.rest,{...P.three,c,w:[.76,.66+.05*sw(9),.46]});p.L=go(u,A.rest,P.akimbo);p.hyaw=-.12;bob(.04,8);break}
 case'card':p.R=go(u,A.rest,P.akimbo);p.L=go(u,A.rest,{...P.up,w:[.55,1.0+.04*sw(7),.35],c:[0,1,1,1]});p.hp=-.12;p.hyaw=.1*sw(1.8);bob(.03,7);break;
 }return p}
const mixA=(a,b,k)=>K(k,[[0,{w:a.w,e:a.e,d:a.d,n:a.n,c:a.c}],[1,{w:b.w,e:b.e,d:b.d,n:b.n,c:b.c},'l']]);
