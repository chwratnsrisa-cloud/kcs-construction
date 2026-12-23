import json,numpy as np,subprocess,wave
t=json.load(open('tl7.json')); SR=44100; T=t['total']; N=int(T*SR)+SR
out=np.zeros(N,np.float32); rng=np.random.default_rng(7); EV=[]
def add(sig,at,g,name):
    i=int(at*SR); out[i:i+len(sig)]+=sig[:max(0,N-i)]*g; EV.append((round(at,2),name))
def whoosh(d=.34):
    n=int(d*SR); w=rng.standard_normal(n).astype(np.float32); y=np.zeros(n,np.float32); a=0
    for k in range(n):
        c=0.02+0.22*np.sin(np.pi*k/n); a+=c*(w[k]-a); y[k]=a
    return y*np.sin(np.pi*np.arange(n)/n)**2*3
def pop(f0=420,f1=1500,d=.1):
    n=int(d*SR); x=np.arange(n)/SR; f=f0+(f1-f0)*x/x[-1]; return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x*30)
def ding(f=1320):
    n=int(.6*SR); x=np.arange(n)/SR; return (np.sin(2*np.pi*f*x)+0.5*np.sin(2*np.pi*f*1.5*x))*np.exp(-x*7)*0.5
def thump():
    n=int(.22*SR); x=np.arange(n)/SR; return np.sin(2*np.pi*(85-35*x/x[-1])*x)*np.exp(-x*15)
def tick(): 
    n=int(.06*SR); x=np.arange(n)/SR; return np.sin(2*np.pi*2200*x)*np.exp(-x*90)
def buzz():
    n=int(.7*SR); x=np.arange(n)/SR; env=((np.floor(x*10)%2)==0).astype(np.float32); return np.sign(np.sin(2*np.pi*150*x))*0.35*env*np.exp(-x*1.5)
def moo():  # same recipe as the app's "มอ~" (two buzzy voices, soft lowpass, slide down, wobble)
    L=0.95; n=int(L*SR); x=np.arange(n)/SR; f0=130.0
    fr=np.where(x<L*.25,f0*(0.92+0.08*x/(L*.25)),f0*np.exp(np.log(.72)*(x-L*.25)/(L*.75)))+3.5*np.sin(2*np.pi*5.5*x)
    ph=2*np.pi*np.cumsum(fr)/SR; ph2=2*np.pi*np.cumsum(fr*2.01)/SR
    saw=2*((ph/(2*np.pi))%1)-1; tri=2*np.abs(2*((ph2/(2*np.pi))%1)-1)-1; sig=saw+tri
    fc=np.interp(x,[0,L*.35,L],[520,1100,420]); y=np.zeros(n); lp=0; bp=0; q=1/4
    for i in range(n):  # state-variable lowpass with resonance
        f=2*np.sin(np.pi*fc[i]/SR); lp+=f*bp; hp=sig[i]-lp-q*bp; bp+=f*hp; y[i]=lp
    env=np.interp(x,[0,.07,L*.7,L],[0,1,.9,0]); return (y*env/np.max(np.abs(y))).astype(np.float32)
def coins(n=6):
    y=np.zeros(int(1.0*SR),np.float32)
    for j in range(n):
        f=2400+rng.random()*1800;s=int(j*0.07*SR);m=int(.25*SR);x=np.arange(m)/SR
        y[s:s+m]+=(np.sin(2*np.pi*f*x)+0.4*np.sin(2*np.pi*f*2.7*x))*np.exp(-x*22)*0.5
    return y
def riser(d=1.0):
    n=int(d*SR);w=rng.standard_normal(n).astype(np.float32);x=np.arange(n)/n;y=np.zeros(n,np.float32);a=0
    for k in range(n):
        c=0.01+0.25*x[k]**2;a+=c*(w[k]-a);y[k]=a
    return y*x**1.5*3
def slam(): return thump()*1.0+np.pad(pop(250,700,.12),(0,int(.1*SR)))[:int(.22*SR)]*0.5
def ticks(t0,d,n,g=0.5,nm='count'):
    for j in range(n): add(tick(),t0+j*d/n,g,nm if j==0 else nm+'+')
sh=t['shots'];s0=lambda i:sh[i]['t0']
for i in range(1,len(sh)):
    if sh[i].get('flash',True) is not False: add(whoosh(.28),s0(i)-0.08,0.55,'cut %d'%i)
add(riser(1.0),0.2,0.5,'hook riser'); add(slam(),1.15,1.0,'-4.6 slam'); add(buzz(),1.2,0.35,'drop buzz')
add(pop(500,1300),s0(1)+1.25,0.7,'buy'); add(pop(300,900),s0(1)+2.05,0.7,'run')
add(slam(),s0(2)+0.05,0.7,'calm'); add(ding(1568),s0(2)+3.1,0.6,'one by one')
add(slam(),s0(3)+0.05,0.8,'first news')
add(slam(),s0(4)+1.0,0.8,'chip ban'); add(slam(),s0(4)+2.4,0.9,'sell'); add(coins(6),s0(4)+2.45,0.5,'coins fall')
add(pop(600,1400),s0(5)+0.6,0.6,'news hl'); add(slam(),s0(5)+2.0,0.6,'wait sign')
add(slam(),s0(6)+0.05,0.8,'good news?')
ticks(s0(7)+1.3,0.6,5,0.4,'year ticks'); add(slam(),s0(7)+1.3,0.9,'20 years'); add(ding(1760),s0(7)+1.95,0.6,'years ding')
add(slam(),s0(8)+1.75,1.0,'stuck'); add(buzz(),s0(8)+1.8,0.3,'stuck buzz')
add(slam(),s0(9)+0.05,0.8,'spoon'); add(slam(),s0(9)+1.4,0.7,'5 steps')
for j,x in enumerate([0.3,1.0,1.7]): add(pop(600+j*200,1500+j*200),s0(10)+x,0.6,'step %d'%(j+1))
add(tick(),s0(11)+1.1,0.9,'tap'); add(ding(2093),s0(11)+1.3,0.7,'ticked')
add(pop(500,1300),s0(12)+0.4,0.6,'row hl'); add(pop(),s0(12)+1.6,0.6,'news')
add(slam(),s0(13)+0.5,0.8,'no guarantee')
add(pop(),s0(14)+0.05,0.9,'cta'); add(ding(1760),s0(14)+1.6,0.8,'aom'); add(coins(8),s0(14)+1.7,0.5,'sparkle')
print('sfx events',len(EV)); assert len(EV)<=60
def rd(f):
    w=wave.open(f);x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    return x.reshape(-1,w.getnchannels()).mean(1) if w.getnchannels()>1 else x
VG=1.0; v=rd('vo.wav')*VG; win=int(.05*SR)
wr=lambda a:np.array([np.sqrt(np.mean(a[i:i+win]**2)) for i in range(0,len(a)-win,win)])
vm=np.median([r for r in wr(v) if r>0.02]); sm=np.max(wr(out))
out*=vm*10**(-7.5/20)/sm
db=lambda a:20*np.log10(a)
print('voice median %.1f dB, loudest sfx window %.1f dB, gap %.1f dB'%(db(vm),db(np.max(wr(out))),db(vm)-db(np.max(wr(out)))))
with wave.open('sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes())
VCH=("highpass=f=85,equalizer=f=200:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=4,equalizer=f=7500:t=q:w=1:g=2.5,"
     "acompressor=threshold=-22dB:ratio=3.5:attack=6:release=120:makeup=4dB")
fc=(f"[0:a]{VCH},aformat=channel_layouts=stereo,volume={VG},apad=whole_dur={T}[vo];[vo]asplit=2[v1][v3];"
    f"[v3]aecho=0.8:0.6:27|41:0.22|0.17,highpass=f=350,lowpass=f=6000,volume=0.45,adelay=0|11[wet];"
    f"[1:a]aformat=channel_layouts=stereo[s];"
    f"[v1][wet][s]amix=inputs=3:normalize=0,alimiter=limit=0.9,loudnorm=I=-14:TP=-2.2:LRA=11[a]")
subprocess.run(['ffmpeg','-y','-v','error','-i','vo.wav','-i','sfx.wav','-filter_complex',fc,'-map','[a]','-ar','48000','-t',str(T),'mix.wav'],check=True)
json.dump(EV,open('sfx_events.json','w'),ensure_ascii=False); print('ok')
