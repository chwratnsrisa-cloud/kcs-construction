# python3 voice.py N WORKDIR : trims and places the voice of episode N so the clip is about 80 s, finds when each word is said; writes WORKDIR/vo.f32 and tl/N.json
import subprocess,numpy as np,json,sys,os
n,W=sys.argv[1:3];SR=48000;h=480;TGT=80.;TAIL=2.6;L=json.load(open('lines.json'))[n];C=json.load(open('chunks.json'))[n];os.makedirs('tl',exist_ok=True)
def load(i,sp):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'aud/ep{int(n):02d}/l{i:02d}.mp3','-af',f'atempo={sp}','-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    e=np.array([np.sqrt((a[j:j+h]**2).mean()) for j in range(0,len(a)-h,h)]);on=np.where(e>.010)[0];s=[[on[0],on[0]]]
    for x in on[1:]:
        if x-s[-1][1]>13:s.append([x,x])
        s[-1][1]=x
    return a,s
def plan(D,cap,lead):
    t=.12;o=[]
    for a,s in D:
        p=[]
        for k,(x,y) in enumerate(s):
            p.append(t);t+=(y-x+1)/100+(min(cap,(s[k+1][0]-y)/100) if k<len(s)-1 else 0)
        o.append(p);t+=lead
    return o,t-lead+TAIL
best=None
for sp in (1.0,1.03,1.06,1.09,1.12,1.16):
    D=[load(i,sp) for i in range(len(L))]
    for cap in (.42,.36,.3,.25,.2):
        for lead in (.42,.34,.26):
            o,E=plan(D,cap,lead)
            if E<=TGT+1 and (best is None or abs(E-TGT)<abs(best[0]-TGT)-.6):best=(E,sp,cap,lead)
    if best and best[0]>TGT-1.5:break
E,sp,cap,lead=best;D=[load(i,sp) for i in range(len(L))];o,E=plan(D,cap,lead);E=round(E,1);v=np.zeros(int(E*SR)+SR,np.float32);tl=[]
def align(x,seg): # phrases (split at spaces) -> speech segments, by matching length
    P=[];i=0
    for w in x.split(' '):
        if w:P.append([i,i+len(w)])
        i+=len(w)+1
    seg=[list(s) for s in seg]
    while len(seg)>len(P):
        g=[seg[i+1][0]-seg[i][1] for i in range(len(seg)-1)];i=int(np.argmin(g));seg[i][1]=seg[i+1][1];del seg[i+1]
    A=np.array([b-a for a,b in P],float);A/=A.sum();B=np.array([b-a for a,b in seg],float);B/=B.sum();m,q=len(A),len(B);ca=np.r_[0,np.cumsum(A)];F=np.full((q+1,m+1),9e9);F[0,0]=0;R={}
    for i in range(1,q+1):
        for j in range(i,m+1):
            for k in range(i-1,j):
                c=F[i-1,k]+(ca[j]-ca[k]-B[i-1])**2/(B[i-1]+.02)
                if c<F[i,j]:F[i,j]=c;R[i,j]=k
    j=m;out=[]
    for i in range(q,0,-1):k=R[i,j];out.append((P[k][0],P[j-1][1],*seg[i-1]));j=k
    return out[::-1]
for i,((a,s),p) in enumerate(zip(D,o)):
    seg=[]
    for (x,y),t in zip(s,p):
        w=a[max(0,(x-3)*h):(y+7)*h].copy();m=300;w[:m]*=np.linspace(0,1,m);w[-m:]*=np.linspace(1,0,m);j=max(0,int((t-.03)*SR));v[j:j+len(w)]+=w;seg.append([t,t+(y-x+1)/100])
    M=align(L[i]['x'],seg)
    def tm(c):
        for a0,b0,t0,t1 in M:
            if c<a0:return t0
            if c<=b0:return t0+(t1-t0)*(c-a0)/(b0-a0)
        return M[-1][3]
    tl.append(dict(a=round(seg[0][0],2),b=round(seg[-1][1],2),sub=[[round(tm(q[0]),2),round(tm(q[1]),2),q[2]] for q in C[i]],cue=[[round(tm(q[0]),2),q[1]] for q in L[i]['c']]))
v=v[:int(E*SR)];v.tofile(W+'/vo.f32');e=[]
for f in range(int(E*60)+2):
    c=int(f/60*SR);w=v[max(0,c-700):c+700];e.append(float(np.sqrt(np.mean(w**2))) if len(w) else 0)
e=np.array(e);e=np.clip(e/np.percentile(e[e>.01],88),0,1)**.8;e[e<.09]=0;s=e.copy()
for i in range(1,len(e)):s[i]=e[i]*.7+s[i-1]*.3
json.dump(dict(end=E,tl=tl,env=[round(float(a),3) for a in s]),open(f'tl/{n}.json','w'),ensure_ascii=False)
g=[q[1]-q[0] for l in tl for q in l['sub']];print('EP',n,'end',E,'tempo',sp,'pause',cap,'lead',lead,'subs',len(g),'median %.2f max %.2f'%(np.median(g),max(g)))
