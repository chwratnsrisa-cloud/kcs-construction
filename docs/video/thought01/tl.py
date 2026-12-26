import json,subprocess,difflib,re,numpy as np
from faster_whisper import WhisperModel
S='/tmp/claude-0/s/186562664521/scratchpad/'
st=[0,2.96,6.08,13.36,16.72,19.68,21.92,25.12,27.84,28.88,37.36,43.533,44.56,47.2,51.44,55.4]
who='NTNNNTNTNNNTNNN'
P=["|ข่าวร้าย.../ไม่มีใคร|สนใจคุณเลย","|ไม่จริง.../ทุกคนกำลัง|มองฉันอยู่","|ปีสองพัน/นักจิตวิทยา|ให้นักศึกษา/ใส่เสื้อ|ที่น่าอาย/แล้ว|เดินเข้าห้อง/ที่มีแต่|คนแปลกหน้า","|เขาคิดว่า/เกือบ|ครึ่งห้อง/|ต้องเห็นแน่","|ความจริง.../เห็นไม่ถึง|หนึ่งในสี่","|แต่.../ก็ยังมี|คนเห็นนะ","|ใช่.../แต่ไม่ใช่|ทั้งโลก/อย่างที่|ใจคุณบอก","แล้วไฟที่|ส่องฉันอยู่.../|มาจากไหน?","จาก|มือคุณเอง","จักรพรรดิ|มาร์คัส ออเรลิอุส/|เคยสงสัยว่า/ทำไมคนเรา|รักตัวเองที่สุด/แต่กลับเชื่อ|สายตาคนอื่น/มากกว่า|ใจตัวเอง","เพลงที่|ไม่กล้าร้อง.../งานที่|ไม่กล้าส่ง.../คำที่|ไม่กล้าพูด.../คุณซ่อนมัน|จากใคร?","|จากฉันเอง","|ไม่มีใครมอง.../แปลว่าคุณ|เป็นอิสระ","เริ่มเงียบๆ|ก็ได้/แค่|จดเงินวันนี้/บรรทัดเดียว|ก็นับ","ไฟยังอยู่|ในมือคุณ.../|คราวนี้/จะส่องไป|ทางไหน?"]
show={'ปีสองพัน':'ปี 2000'}
show.update({z:z.replace('...','…') for q in P for z in re.split('[/|]',q) if '...' in z})
dec=lambda sr:np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i','vo.mp3','-ac','1','-ar',str(sr),'-f','f32le','-']),np.float32)
a=dec(16000);m=WhisperModel('medium',device='cpu',compute_type='int8',cpu_threads=4)
n=lambda s:re.sub(r'[\s!?.,|/]','',s);Q=[]
for i,p in enumerate(P):
    ph=p.split('/');x=a[int(st[i]*16000):int(st[i+1]*16000)]
    s,_=m.transcribe(x,language='th',beam_size=1,word_timestamps=True);h='';T=[]
    for g in s:
        for w in g.words:
            c=n(w.word);T+=[w.start+(w.end-w.start)*j/max(1,len(c)) for j in range(len(c))];h+=c
    r=n(p);sm=difflib.SequenceMatcher(None,r,h,autojunk=False);print(i,round(sm.ratio()*100),h)
    X=[0];Y=[0]
    for b in sm.get_matching_blocks():
        for j in range(b.size):X.append(b.a+j+.01);Y.append(T[b.b+j])
    X.append(len(r)+1);Y.append(st[i+1]-st[i]);k=0
    for z in ph:
        t=float(np.interp(k,X,Y)) if k else 0;k+=len(n(z));u,v=z.split('|');Q.append(dict(l=i,w=who[i],a=round(st[i]+max(0,t-.04),3),s=show.get(u,u),t=show.get(v,v)))
for i,q in enumerate(Q):q['z']=Q[i+1]['a'] if i+1<len(Q) else st[-1]
N=int(st[-1]*30);v=dec(48000);v=np.concatenate([v,np.zeros(48000)])
am=np.array([np.sqrt((v[int(f*1600):int(f*1600)+1600]**2).mean()) for f in range(N)]);am=np.clip(am/np.percentile(am,92),0,1)
json.dump(dict(N=N,q=Q,amp=[round(float(x),2) for x in am]),open('tl.json','w'),ensure_ascii=False)
for i,q in enumerate(Q):print(i,q['a'],round(q['z']-q['a'],2),q['s'],'|',q['t'])
