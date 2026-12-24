# python3 voice.py ep01 WORKDIR tempo lead0,lead1,.. : trims pauses, sets the tempo, places the lines; writes WORKDIR/vo.f32, ep01/env.json (mouth) and ep01/phr.json (phrase times)
import subprocess,numpy as np,json,sys
EP,W,SP,L=sys.argv[1:5];SP=float(SP);W+="/";SR=48000;GAP=.13;lead=[float(x) for x in L.split(",")]
t=0;v=np.zeros(SR*60,np.float32);ph=[]
for i in range(len(lead)):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'aud/{EP}/l{i:02d}.mp3','-af',f'atempo={SP}','-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    h=480;e=np.array([np.sqrt((a[j:j+h]**2).mean()) for j in range(0,len(a)-h,h)]);on=np.where(e>.010)[0];seg=[[on[0],on[0]]]
    for x in on[1:]:
        if x-seg[-1][1]>13:seg.append([x,x])
        seg[-1][1]=x
    t+=lead[i];p=[]
    for k,(x,y) in enumerate(seg):
        s=a[max(0,(x-3)*h):(y+7)*h].copy();n=300;s[:n]*=np.linspace(0,1,n);s[-n:]*=np.linspace(1,0,n);j=int(t*SR);v[j:j+len(s)]+=s;p.append([round(t+.03,2),round(t+len(s)/SR-.05,2)]);t+=len(s)/SR-.06+(GAP if k<len(seg)-1 else 0)
    ph.append(p)
END=round(t+1.6,1);v=v[:int(END*SR)];v.tofile(W+'vo.f32')
e=[]
for f in range(int(END*60)+2):
    c=int(f/60*SR);w=v[max(0,c-700):c+700];e.append(float(np.sqrt(np.mean(w**2))) if len(w) else 0)
e=np.array(e);e=np.clip(e/np.percentile(e[e>.01],88),0,1)**.8;e[e<.09]=0;s=e.copy()
for i in range(1,len(e)):s[i]=e[i]*.7+s[i-1]*.3
json.dump([round(float(a),3) for a in s],open(EP+'/env.json','w'));json.dump(dict(end=END,ph=ph),open(EP+'/phr.json','w'));print(END)
for i,p in enumerate(ph):print(i,p)
