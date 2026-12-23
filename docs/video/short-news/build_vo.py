import numpy as np,wave,subprocess,json
SR=44100
def rd(f):
  w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
def wr(f,x):
  with wave.open(f,'wb') as o:o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes())
W=rd('aud/w.wav');B=rd('aud/b.wav')
wl=[(0,6.94),(8.19,9.72),(11.05,12.54),(13.82,17.63),(18.84,25.57),(26.68,32.6)]
bl=[(0,5.06),(6.36,14.70),(15.74,22.41),(23.40,29.50),(30.50,34.1)]
TEMPO=1.13;GAP=0.06
def cut(x,a,b):
  s=x[int(max(0,a-0.03)*SR):int((b+0.05)*SR)];open('t.raw','wb').write(s.astype(np.float32).tobytes())
  return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar','44100','-ac','1','-i','t.raw','-af',f'atempo={TEMPO}','-f','f32le','-'],capture_output=True).stdout,np.float32)
def med(x):
  h=2205;r=np.array([np.sqrt(np.mean(x[i:i+h]**2)) for i in range(0,len(x)-h,h)]);return np.median(r[r>0.02])
SRC={}
for i in range(6): SRC[('w',i)]=(W,wl[i])
for i in range(5): SRC[('b',i)]=(B,bl[i])
order=[('w',0),('b',0),('w',1),('b',1),('w',2),('b',2),('w',3),('b',3),('w',4),('b',4),('w',5)]
t=0.05;trk={'w':np.zeros(70*SR,np.float32),'b':np.zeros(70*SR,np.float32)};lines=[]
for sp,i in order:
  src,rg=SRC[(sp,i)];seg=cut(src,*rg);trk[sp][int(t*SR):int(t*SR)+len(seg)]+=seg
  lines.append(dict(sp=sp,i=i,t0=round(t,2),t1=round(t+len(seg)/SR,2)));t+=len(seg)/SR+GAP
END=round(t+2.0,1)
w=trk['w'][:int(END*SR)];b=trk['b'][:int(END*SR)];w*=med(b)/med(w)
k=0.95/max(np.max(np.abs(w+b)),1e-9);w*=k;b*=k
wr('vo_w.wav',w);wr('vo_b.wav',b);wr('vo.wav',w+b)
json.dump(dict(total=END,lines=lines),open('lines.json','w'),indent=0)
print('total',END);[print(l) for l in lines]
