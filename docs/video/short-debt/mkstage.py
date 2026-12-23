import re
s=open('../vid4/stage4.html',encoding='utf8').read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)>=1, a[:60]
    s=s.replace(a,b,cnt)
# speaker chip css
rep('.actor{position:absolute;','.spk{position:absolute;left:540px;top:1112px;transform:translate(-50%,-50%);font:800 40px/1.2 Anuphan;color:#0b0f0d;padding:4px 24px 9px;border-radius:999px;border:5px solid #0b0f0d;z-index:81;white-space:nowrap;box-shadow:0 5px 0 rgba(0,0,0,.3)}\n.actor{position:absolute;')
rep('let TL,cur=-1,SHOT,el={};','let TL,cur=-1,SHOT,el={},FR=0;')
# Wawa mouth opens with her voice
rep('function wmouth(m){','function wmouth(m,op){\n  if(op>0.08&&m!==\'think\')return `<ellipse cx="60" cy="78" rx="${6+3*op}" ry="${2+7.5*op}" fill="#7f1d1d" stroke="#0a0a0a" stroke-width="2.5"/>`;')
rep('function wawaSVG(m,blink,pose,k){','function wawaSVG(m,blink,pose,k,op){op=op||0;')
rep('${wmouth(m)}','${wmouth(m,op)}')
rep("const op_=a.talk?cl(rms*1.15,0,1):0;","const rr_=(a.who==='buff'?TL.rmsB:TL.rmsW)[FR]||0;const op_=a.talk?cl(rr_*1.15,0,1):0;")
rep("buffSVG(mood,blink,op_,pose,k):wawaSVG(mood,blink,pose,k)","buffSVG(mood,blink,op_,pose,k):wawaSVG(mood,blink,pose,k,op_)")
# 3D images bounce while their speaker talks
rep("const br=Math.sin(t*4.2+a.x)*0.025;sy*=1+br;sx*=1-br*0.6;","const br=Math.sin(t*4.2+a.x)*0.025;sy*=1+br;sx*=1-br*0.6;\n    if(a.sp){const v=(a.sp==='b'?TL.rmsB:TL.rmsW)[FR]||0;sy*=1+0.045*v;sx*=1-0.02*v;y-=v*8;}")
rep("function R(f){const t=f/TL.fps;","function R(f){FR=f;const t=f/TL.fps;")
# captions: speaker colour + name chip
rep("el.cap=H('div','cap',L);","el.cap=H('div','cap',L);el.spk=H('div','spk',L);")
rep("let txt=null,ts=0;for(const c of TL.cap){if(c[0]<=t){txt=c[1];ts=c[0];}else break;}",
    "let txt=null,ts=0,sp=null;for(const c of TL.cap){if(c[0]<=t){txt=c[1];ts=c[0];sp=c[2];}else break;}\n  if(txt&&s.g!=='cta'&&sp){el.spk.textContent=sp==='w'?'วาวา':'พี่ทุน';el.spk.style.background=sp==='w'?'#4ade80':'#e7b94c';el.spk.style.opacity=1;}else el.spk.style.opacity=0;")
rep("let col='#e7b94c';if(txt[0]==='!')","let col=sp==='w'?'#4ade80':'#e7b94c';if(txt[0]==='!')")
# warn board configurable
i=s.index("if(s.g==='warn'){const b=");j=s.index("\n",s.index("['ไม้ช้อน",i))
seg=s[i:j]
seg=seg.replace("ไม่ใช่คำแนะนำการลงทุน</div>`+","${s.head||'ไม่ใช่คำแนะนำการลงทุน'}</div>`+")
seg=seg.replace("['ไม้ช้อนช่วยวางแผน","(s.lines||['ไม้ช้อนช่วยวางแผน").replace("'ใช้เงินเย็นเท่านั้น'].map","'ใช้เงินเย็นเท่านั้น']).map")
s=s[:i]+seg+s[j:]
k=s.index("[...el.board.querySelectorAll('.wl')]");kk=s.index("\n",k)
s=s[:k]+s[k:kk].replace("i===4","i===(s.lines?-1:4)").replace("j*0.45","j*(s.step||0.45)")+s[kk:]
i=s.index("if(s.g==='warn'){const b=");j=s.index("if(s.g==='cta')",i)
s=s[:i]+s[i:j].replace("i===4","i===(s.lines?-1:4)")+s[j:]
# CTA configurable
rep('<div class="w">ช้อน</div><div class="b">เดี๋ยวพี่ทุนส่งลิงก์ให้</div>','<div class="w">${s.word||\'ช้อน\'}</div><div class="b">${s.sub||\'\'}</div>')
rep("const E=3.35;","const E=s.E||3.35;")
rep("if(s.g==='cta'&&lt>3.35)op*=Math.max(0,1-(lt-3.35)/0.3);","if(s.g==='cta'&&lt>(s.E||3.35))op*=Math.max(0,1-(lt-(s.E||3.35))/0.3);")
rep("ไม่ใช่คำแนะนำการลงทุน · การลงทุนมีความเสี่ยง</div>`;","${s.foot||'ไม่ใช่คำแนะนำการลงทุน · การลงทุนมีความเสี่ยง'}</div>`;")
# new scene blocks
BUILD=open('blocks_build.js',encoding='utf8').read()
GFX=open('blocks_gfx.js',encoding='utf8').read()
rep("  if(s.g==='warn'){const b=",BUILD+"  if(s.g==='warn'){const b=")
rep("  if(s.g==='warn'){const p=spring",GFX+"  if(s.g==='warn'){const p=spring")
s=s.replace('.cap{position:absolute;left:540px;top:1160px;','.cap{position:absolute;left:540px;top:1196px;')
rep("o.hand.style.left=(x-30)+'px';","if(o.flip!=null&&lt>=o.flip)o.hand.style.opacity=0; /*HIDEHAND*/o.hand.style.left=(x-30)+'px';")
open('stage5.html','w',encoding='utf8').write(s)
print('ok',len(s.splitlines()))
