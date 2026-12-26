import json,subprocess,difflib,re,numpy as np
from faster_whisper import WhisperModel
S='/tmp/claude-0/s/186562664521/scratchpad/'
import sys,os;os.chdir(sys.argv[1]);C=json.load(open('conf.json'));st,who,P=C['st'],C['who'],C['P']
assert len(st)==len(P)+1==len(who)+1
show={z:z.replace('...','…') for q in P for z in re.split('[/|]',q) if '...' in z}
dec=lambda sr:np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i','vo.mp3','-ac','1','-ar',str(sr),'-f','f32le','-']),np.float32)
a=dec(16000);m=WhisperModel('medium',device='cpu',compute_type='int8',cpu_threads=2)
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
