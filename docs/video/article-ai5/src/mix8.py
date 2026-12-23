import json,numpy as np,subprocess,wave
import sys
KEY=sys.argv[1]
t=json.load(open(f'{KEY}_tl.json')); SR=44100; T=t['total']; N=int(T*SR)+SR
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
sh=t['shots']
for i,s in enumerate(sh):
    t0=s['t0']
    if i>0 and s.get('flash',True) is not False: add(whoosh(.28),t0-0.08,0.5,'cut %d'%i)
    for k in s.get('kt',[]):
        a=t0+k['at']
        if k.get('nosfx'): continue
        if k.get('count'): ticks(a,k['count'][2],6,0.35); add(ding(1568),a+k['count'][2],0.55,'count end')
        elif k.get('anim')=='slam': add(slam(),a,0.8 if not k.get('pill') else 0.6,'slam')
        elif k.get('pill'): add(pop(500,1300),a,0.6,'pill')
        elif k.get('anim') in ('left','right'): add(whoosh(.2),a-0.05,0.4,'slide in')
    for p in s.get('panels',[]):
        if p['at']>=0: add(pop(400,1100),t0+p['at'],0.45,'panel')
        n=0
        for an in p.get('anim',[]):
            a=t0+an['at']
            if an['at']<0: continue
            if an['type']=='bar': add(riser(0.5)*0.5,a,0.35,'bar')
            elif an['type']=='count': add(ding(1320),a+an.get('d',0.9),0.45,'count')
            elif an['type']=='show' and n<6 and not an['sel'].startswith('.g'): add(pop(600,1500),a,0.5,'show'); n+=1
            elif an['type']=='hl': add(ding(1760),a,0.7,'cta')
        if any(an['sel'].startswith('.g') for an in p.get('anim',[])): ticks(t0+0.95,1.5,10,0.25,'grid')
    if s.get('phone'):
        add(whoosh(.3),t0+s['phone'].get('at',0),0.35,'phone in')
        for h in s['phone'].get('hl',[]): add(pop(600,1500),t0+h[0],0.55,'hl')
    for c in s.get('conf',[]): add(coins(8),t0+c['at'],0.45,'sparkle')
    for b in s.get('shake',[]): add(buzz(),t0+b[0],0.2,'shake')
add(riser(1.0),0.0,0.45,'hook riser')
print('sfx events',len(EV)); assert len(EV)<=600
def rd(f):
    w=wave.open(f);x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    return x.reshape(-1,w.getnchannels()).mean(1) if w.getnchannels()>1 else x
VG=1.0; v=rd(f'{KEY}_vo.wav')*VG; win=int(.05*SR)
wr=lambda a:np.array([np.sqrt(np.mean(a[i:i+win]**2)) for i in range(0,len(a)-win,win)])
vm=np.median([r for r in wr(v) if r>0.02]); sm=np.max(wr(out))
out*=vm*10**(-7.5/20)/sm
db=lambda a:20*np.log10(a)
print('voice median %.1f dB, loudest sfx window %.1f dB, gap %.1f dB'%(db(vm),db(np.max(wr(out))),db(vm)-db(np.max(wr(out)))))
with wave.open(f'{KEY}_sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes())
VCH=("highpass=f=85,equalizer=f=200:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=4,equalizer=f=7500:t=q:w=1:g=2.5,"
     "acompressor=threshold=-22dB:ratio=3.5:attack=6:release=120:makeup=4dB")
fc=(f"[0:a]{VCH},aformat=channel_layouts=stereo,volume={VG},apad=whole_dur={T}[vo];[vo]asplit=2[v1][v3];"
    f"[v3]aecho=0.8:0.6:27|41:0.22|0.17,highpass=f=350,lowpass=f=6000,volume=0.45,adelay=0|11[wet];"
    f"[1:a]aformat=channel_layouts=stereo[s];"
    f"[v1][wet][s]amix=inputs=3:normalize=0,alimiter=limit=0.9,loudnorm=I=-14:TP=-2.2:LRA=11[a]")
subprocess.run(['ffmpeg','-y','-v','error','-i',f'{KEY}_vo.wav','-i',f'{KEY}_sfx.wav','-filter_complex',fc,'-map','[a]','-ar','48000','-t',str(T),f'{KEY}_mix.wav'],check=True)
json.dump(EV,open(f'{KEY}_sfx.json','w'),ensure_ascii=False); print('ok')
