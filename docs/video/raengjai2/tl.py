import json,subprocess,difflib,re,numpy as np
from faster_whisper import WhisperModel
S='/tmp/claude-0/s/186562664521/scratchpad/'
st=[0,2.013,3.72,7.28,8.24,13.76,16,19.16,23.2,25.6,30.64,36.24,39.52,42,45.28,48.48,52.72]
who='SMSMSMSSMSSMSMSS'
P=["มึงตาย|ไปแล้ว/|สามสิบปี!","|ฮะ!?/กูเพิ่ง|สามสิบ!","|เออ!/สามสิบปีที่|ผ่านไป/เอาคืนได้|สักวันมั้ยล่ะ?","แช่งกู|เหรอ!","|เซเนกาเขียนไว้/เกือบ|สองพันปีแล้ว/ปีที่|ผ่านไป/อยู่ในมือ|ความตายหมดแล้ว","งั้นกู|ลาออก/ใช้เงิน|ให้หมดวันนี้เลย!","|เก่งมาก/แล้วพรุ่งนี้|กินอะไร/กิน|ปรัชญาเหรอ?","|บัฟเฟตต์บอก/เขาซื้อได้|แทบทุกอย่าง/แต่ซื้อ|เวลาไม่ได้","ก็เขา|รวยอะ!/กูต้อง|ขายเวลากิน!","นั่นแหละ|ประเด็น!/|ธอโรบอกว่า/ราคาของ|ทุกอย่าง/คือชีวิตที่มึง|เอาไปแลก","รองเท้า|สามพัน/ค่าแรงวันละ|ห้าร้อย/มึงไม่ได้|จ่ายเงิน/มึงจ่าย|ชีวิตไป/|หกวัน!","งั้นเงินที่กู|เก็บไว้/ก็คือวันที่|กูยังไม่ต้องขาย?","|เออ.../อันนี้กู|คิดไม่ถึงว่ะ","แล้วกูจะ|รู้ได้ไง/ว่าขายไป|กี่วันแล้ว?","|ก็จด!/|ขี้เกียจจด/ก็บอกวาวาใน|แอปออมที","|ปีที่เหลือ/กูไม่รู้ว่ามึงมี|เท่าไหร่/แต่ที่รู้|แน่ๆ คือ"]
show={'สามสิบปี!':'30 ปี!','สามสิบ!':'30!','สามสิบปีที่':'30 ปีที่','สองพันปีแล้ว':'2,000 ปีแล้ว','สามพัน':'3,000','ห้าร้อย':'500','หกวัน!':'6 วัน!','แน่ๆ คือ':'แน่ๆ คือ…','ความตายหมดแล้ว':'ความตาย','ให้หมดวันนี้เลย!':'หมดวันนี้เลย!','สักวันมั้ยล่ะ?':'สักวันมั้ย?'}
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
