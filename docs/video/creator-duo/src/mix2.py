import json,numpy as np,subprocess,wave
d=json.load(open('tl.json'));SR=48000;N=int(d['total']*SR)+SR
SRC='/root/.claude/uploads/555236dc-1701-5cae-8774-83e43b63c52c/1d7b0224-b450840340094e4a8b30693f76cf92df.mp4'
src=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',SRC,'-f','s16le','-ac','1','-ar','48000','-'],capture_output=True).stdout,np.int16)/32768
def rd(f):
  w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768
voice=np.zeros(N);his=[];ai=[]
for a in d['audio']:
  if a['k']=='his':
    x=src[int(a['a']*SR):int(a['b']*SR)].copy();f=int(.015*SR);x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f);his.append(x)
  else: x=rd(a['f']);ai.append(x)
  a['x']=x
def lvl(xs):
  y=np.concatenate(xs);y=y[np.abs(y)>0.01];return np.sqrt((y**2).mean())
g=lvl(his)/lvl(ai)
for a in d['audio']:
  x=a['x']*(1 if a['k']=='his' else g);i=int(a['at']*SR);voice[i:i+len(x)]+=x[:N-i]
rng=np.random.default_rng(3);sfx=np.zeros(N)
def add(t,x,v):i=int(t*SR);sfx[i:i+len(x)]+=x[:N-i]*v
def whoosh(dur=.45):
  n=int(dur*SR);w=rng.standard_normal(n);env=np.sin(np.linspace(0,np.pi,n))**2
  y=np.convolve(w,np.ones(30)/30,'same');return y*env/np.abs(y).max()
def pop():
  n=int(.09*SR);t=np.arange(n)/SR;f=900-6000*t;return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*45)
def ding():
  n=int(.7*SR);t=np.arange(n)/SR;return (np.sin(2*np.pi*1568*t)+.5*np.sin(2*np.pi*2093*t))*np.exp(-t*6)/1.5
def thump():
  n=int(.18*SR);t=np.arange(n)/SR;return np.sin(2*np.pi*(90-200*t)*t)*np.exp(-t*25)
def click():
  n=int(.025*SR);t=np.arange(n)/SR;return rng.standard_normal(n)*np.exp(-t*300)
def sparkle():
  y=np.zeros(int(.6*SR))
  for k,f in enumerate([2093,2637,3136,3951]):
    n=int(.35*SR);t=np.arange(n)/SR;s=int(k*.07*SR);y[s:s+n]+=np.sin(2*np.pi*f*t)*np.exp(-t*12)
  return y/3
sh=d['shots']
for k in range(1,len(sh)):
  b=sh[k]['t0']
  if sh[k]['k']!=sh[k-1]['k']: add(b-0.22,whoosh(),.5)
  else: add(b,thump(),.6)
add(2.0,thump(),.7)
for t in [7.35,21.75,25.0,27.8,54.75,57.15,59.3,68.85,70.8]: add(t,whoosh(.4),.35)
for k in range(6): add(77.75+k*0.15,whoosh(.3),.18)
for t in [7.75,25.9,30.0,40.3,63.16,75.6,54.9,72.93,73.15,73.6,73.85]: add(t,pop(),.42)
add(33.29,ding(),.38); add(37.9,thump(),.6); add(64.95,sparkle(),.3); add(81.8,whoosh(.3),.25)
for k in range(13): add(24.99+k*0.06,click(),.12)
for k in range(5): add(82.15+k*0.12,click(),.3)
for s in sh:
  if s['k']!='ai':continue
  for l in s['lines']:
    off={0:[1.9,3.3],1:[1.8],2:[0.5],3:[0.3,1.9],4:[0.9,2.0],5:[0.0]}.get(l['i'],[])
    for o in off: add(l['t0']+o,pop(),.4)
for nm,y in [('voice.wav',voice),('sfx.wav',sfx)]:
  o=wave.open(nm,'wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes());o.close()
