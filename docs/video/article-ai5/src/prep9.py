# Dialogue audio -> tightened voice track, per-speaker tracks, turn timings.
# Steps: resample to 44.1k, snap turn boundaries to the quietest point nearby,
# shorten long silences (energy), speed up slightly (pitch kept), split by speaker.
import json,sys,subprocess,wave,numpy as np
SR=44100;TEMPO=1.05;MAXGAP=0.24
K=sys.argv[1];TAIL=float(sys.argv[2]) if len(sys.argv)>2 else 0.6
SPK=''.join('W' if t['speakerName']=='Wawa' else 'T' for t in json.load(open('dlg3.json'))[K])
J=json.load(open('aud3/jobs.json'))[K]['t'];assert len(J)==len(SPK),(K,len(J),len(SPK))
raw=subprocess.run(['ffmpeg','-v','error','-i',f'aud3/{K}.mp3','-ac','1','-ar',str(SR),'-af',f'atempo={TEMPO}','-f','f32le','-'],capture_output=True,check=True).stdout
x=np.frombuffer(raw,np.float32).copy()
hop=int(0.01*SR);env=np.array([np.sqrt(np.mean(x[i:i+hop]**2)) for i in range(0,len(x)-hop,hop)])
def snap(t):
  i=int(t/0.01);lo,hi=max(0,i-20),min(len(env)-1,i+20);return (lo+int(np.argmin(env[lo:hi+1])))*0.01
b=[0.0]+[snap(s/TEMPO) for s,d in J[1:]]+[len(x)/SR]
# silence map: frames under threshold
thr=max(0.008,np.percentile(env,20)*1.5);quiet=env<thr
keep=np.ones(len(x),bool);i=0
while i<len(quiet):
  if quiet[i]:
    j=i
    while j<len(quiet) and quiet[j]: j+=1
    d=(j-i)*0.01
    if d>MAXGAP:
      cut0=i*0.01+MAXGAP/2;cut1=j*0.01-MAXGAP/2;keep[int(cut0*SR):int(cut1*SR)]=False
    i=j
  else: i+=1
# leading silence
first=np.argmax(env>thr)*0.01;keep[:max(0,int((first-0.05)*SR))]=False
cum=np.cumsum(keep)/SR  # new time of each old sample
nt=lambda t:float(cum[min(len(cum)-1,int(t*SR))])
y=x[keep];nb=[nt(t) for t in b];nb[0]=0.0;nb[-1]=len(y)/SR
tracks={'W':np.zeros(len(y),np.float32),'T':np.zeros(len(y),np.float32)}
fade=int(0.012*SR)
for k,sp in enumerate(SPK):
  a,e=int(nb[k]*SR),int(nb[k+1]*SR);seg=y[a:e].copy()
  if len(seg)>2*fade: seg[:fade]*=np.linspace(0,1,fade);seg[-fade:]*=np.linspace(1,0,fade)
  tracks[sp][a:e]=seg
END=len(y)/SR+TAIL;n=int(END*SR)
pk=0.95/max(1e-9,np.max(np.abs(y)))
def wr(f,a):
  a=np.pad(a,(0,max(0,n-len(a))))[:n]*pk
  with wave.open(f,'wb') as o:o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes((np.clip(a,-1,1)*32767).astype(np.int16).tobytes())
sfx=sys.argv[3] if len(sys.argv)>3 else K
wr(f'{sfx}_vo.wav',y);wr(f'{sfx}_vo_w.wav',tracks['W']);wr(f'{sfx}_vo_b.wav',tracks['T'])
lines=[dict(sp='w' if s=='W' else 'b',i=k,t0=round(nb[k],2),t1=round(nb[k+1],2)) for k,s in enumerate(SPK)]
json.dump(dict(total=round(END,2),speech=round(len(y)/SR,2),lines=lines),open(f'{sfx}_lines.json','w'))
print(K,'raw %.1fs -> %.1fs speech, total %.1f'%(len(x)/SR*TEMPO,len(y)/SR,END))
