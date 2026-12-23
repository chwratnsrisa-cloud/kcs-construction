import numpy as np,wave,subprocess,json,sys
SR=44100
def rd(f):
  w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
def wr(f,x):
  with wave.open(f,'wb') as o:o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes())
CFG={
 'D':dict(w=[(0,2.6),(3.97,8.91),(10.17,13.98),(15.23,20.69)],b=[(0,9.02),(10.1,22.4),(23.08,36.19),(36.82,47.8)],
          order=[('b',0),('w',0),('b',1),('w',1),('b',2),('w',2),('b',3),('w',3)],tempo=1.08,tail=3.4),
 'A':dict(w=[(0,3.9),(4.99,7.31),(8.34,11.8)],b=[(0,13.95),(14.42,24.59),(25.37,34.77)],
          order=[('w',0),('b',0),('w',1),('b',1),('w',2),('b',2)],tempo=1.0,tail=3.6),
}
K=sys.argv[1];c=CFG[K];GAP=0.12;TEMPO=c['tempo']
W=rd(f'aud/{K}w.wav');B=rd(f'aud/{K}b.wav')
def cut(x,a,b):
  s=x[int(max(0,a-0.03)*SR):int((b+0.06)*SR)]
  if TEMPO==1.0: return s
  open('t.raw','wb').write(s.astype(np.float32).tobytes())
  return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar','44100','-ac','1','-i','t.raw','-af',f'atempo={TEMPO}','-f','f32le','-'],capture_output=True).stdout,np.float32)
def med(x):
  h=2205;r=np.array([np.sqrt(np.mean(x[i:i+h]**2)) for i in range(0,len(x)-h,h)]);return np.median(r[r>0.02])
t=0.05;trk={'w':np.zeros(120*SR,np.float32),'b':np.zeros(120*SR,np.float32)};lines=[]
for sp,i in c['order']:
  src=W if sp=='w' else B;seg=cut(src,*c[sp][i]);trk[sp][int(t*SR):int(t*SR)+len(seg)]+=seg
  lines.append(dict(sp=sp,i=i,t0=round(t,2),t1=round(t+len(seg)/SR,2)));t+=len(seg)/SR+GAP
END=round(t+c['tail'],1)
w=trk['w'][:int(END*SR)];b=trk['b'][:int(END*SR)];w*=med(b)/med(w)
k=0.95/max(np.max(np.abs(w+b)),1e-9);w*=k;b*=k
wr(f'{K}_vo_w.wav',w);wr(f'{K}_vo_b.wav',b);wr(f'{K}_vo.wav',w+b)
json.dump(dict(total=END,lines=lines),open(f'{K}_lines.json','w'),indent=0)
print(K,'total',END);[print(l) for l in lines]
