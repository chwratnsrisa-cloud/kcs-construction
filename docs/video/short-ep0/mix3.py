import json,numpy as np,subprocess,wave
t=json.load(open('tl3.json')); SR=44100; T=t['total']; N=int(T*SR)+SR
out=np.zeros(N,np.float32); rng=np.random.default_rng(7); EV=[]
def add(sig,at,g,name):
    i=int(at*SR); out[i:i+len(sig)]+=sig[:max(0,N-i)]*g; EV.append((round(at,2),name))
def whoosh(d=.38):
    n=int(d*SR); w=rng.standard_normal(n).astype(np.float32); y=np.zeros(n,np.float32); a=0
    for k in range(n):
        c=0.02+0.22*np.sin(np.pi*k/n); a+=c*(w[k]-a); y[k]=a
    return y*np.sin(np.pi*np.arange(n)/n)**2*3
def pop(f0=420,f1=1500):
    n=int(.1*SR); x=np.arange(n)/SR; f=f0+(f1-f0)*x/x[-1]; return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x*30)
def ding(f=1320):
    n=int(.6*SR); x=np.arange(n)/SR; return (np.sin(2*np.pi*f*x)+0.5*np.sin(2*np.pi*f*1.5*x))*np.exp(-x*7)*0.5
def thump():
    n=int(.22*SR); x=np.arange(n)/SR; return np.sin(2*np.pi*(85-35*x/x[-1])*x)*np.exp(-x*15)
add(thump(),0.05,1.0,'hook slam')
add(whoosh(),0.78,0.8,'money flies')
add(whoosh(.3),2.20,0.7,'whip to promise')
add(ding(1568),3.62,0.8,'14 reached')
add(pop(300,900),4.27,1.0,'stamp')
for s in t['shots']:
    if s.get('n'): add(pop(500+s['n']*40,1700+s['n']*40),s['t0']+0.02,0.75,'number %d'%s['n'])
add(thump(),19.72,0.7,'debt shock')
add(whoosh(.3),23.64+1.75,0.6,'pass tick')
add(pop(),36.75,1.0,'cta card')
add(ding(1760),37.5,0.8,'ออม')
print('sfx events',len(EV))
# level: loudest 50 ms of effects must sit >= 6 dB under the voice's median speech level (voice gain included)
def rd(f):
    w=wave.open(f);x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    return x.reshape(-1,w.getnchannels()).mean(1) if w.getnchannels()>1 else x
VG=2.0; v=rd('vo.wav')*VG; win=int(.05*SR)
wr=lambda a:np.array([np.sqrt(np.mean(a[i:i+win]**2)) for i in range(0,len(a)-win,win)])
vm=np.median([r for r in wr(v) if r>0.02]); sm=np.max(wr(out))
target=vm*10**(-6.5/20); out*=target/sm
db=lambda a:20*np.log10(a)
print('voice median %.1f dB, loudest sfx window %.1f dB, gap %.1f dB'%(db(vm),db(np.max(wr(out))),db(vm)-db(np.max(wr(out)))))
with wave.open('sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes())
fc=(f"[0:a]aformat=channel_layouts=stereo,volume={VG},apad=whole_dur={T}[vo];[vo]asplit[v1][v2];"
    f"[1:a]aformat=channel_layouts=stereo,volume=0.40,atrim=0:{T},afade=t=in:d=0.3,afade=t=out:st={T-1.5}:d=1.5[m];"
    f"[m][v2]sidechaincompress=threshold=0.04:ratio=6:attack=20:release=220[md];"
    f"[2:a]aformat=channel_layouts=stereo[s];"
    f"[v1][md][s]amix=inputs=3:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
subprocess.run(['ffmpeg','-y','-v','error','-i','vo.wav','-i','../vid/aud/music_long.wav','-i','sfx.wav','-filter_complex',fc,'-map','[a]','-ar','48000','mix.wav'],check=True)
json.dump(EV,open('sfx_events.json','w'),ensure_ascii=False); print('ok')
