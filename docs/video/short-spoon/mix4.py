import json,numpy as np,subprocess,wave
t=json.load(open('tl4.json')); SR=44100; T=t['total']; N=int(T*SR)+SR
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
s0=lambda i:t['shots'][i]['t0']
add(thump(),0.05,1.0,'hook slam')
add(pop(700,1400),0.80,0.8,'buy point')
add(pop(900,180,.35),1.10,0.9,'price drops')
add(pop(300,900),1.60,1.0,'stamp')
add(whoosh(),s0(1),0.7,'whip to title')
add(moo(),s0(1)+1.45,1.0,'มอ~ (once)')
add(ding(1760),s0(1)+1.48,0.5,'3D reveal sparkle')
add(whoosh(),s0(2),0.6,'circle to principle')
add(pop(500,1300),s0(2)+0.38,0.7,'budget splits')
for j,lt in enumerate([1.55,2.15,2.85]): add(tick(),s0(2)+lt,0.8,'step %d'%(j+1))
add(whoosh(.3),s0(3),0.6,'whip to app')
add(tick(),s0(3)+0.45,0.9,'tap PTT'); add(tick(),s0(3)+1.75,0.9,'tap 3 ไม้')
add(whoosh(.3),s0(4),0.6,'circle to rings')
add(whoosh(.3),s0(5),0.6,'whip to average')
add(ding(1568),s0(5)+1.35,0.7,'-4% badge')
add(tick(),s0(6)+0.45,0.9,'tick step 1')
add(thump(),s0(6)+1.70,0.9,'padlock lands')
add(buzz(),s0(7)+0.45,0.6,'phone buzz')
add(whoosh(.3),s0(8),0.6,'circle to checks')
add(pop(),s0(10),1.0,'cta card')
add(ding(1760),s0(10)+0.7,0.8,'ช้อน')
print('sfx events',len(EV)); assert len(EV)<=25
def rd(f):
    w=wave.open(f);x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    return x.reshape(-1,w.getnchannels()).mean(1) if w.getnchannels()>1 else x
VG=2.0; v=rd('vo.wav')*VG; win=int(.05*SR)
wr=lambda a:np.array([np.sqrt(np.mean(a[i:i+win]**2)) for i in range(0,len(a)-win,win)])
vm=np.median([r for r in wr(v) if r>0.02]); sm=np.max(wr(out))
out*=vm*10**(-6.5/20)/sm
db=lambda a:20*np.log10(a)
print('voice median %.1f dB, loudest sfx window %.1f dB, gap %.1f dB'%(db(vm),db(np.max(wr(out))),db(vm)-db(np.max(wr(out)))))
with wave.open('sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes())
import os
MV=float(os.environ.get('MV','0.7'))
VCH=("highpass=f=85,equalizer=f=200:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=4,equalizer=f=7500:t=q:w=1:g=2.5,"
     "acompressor=threshold=-22dB:ratio=3.5:attack=6:release=120:makeup=4dB")
fc=(f"[0:a]{VCH},aformat=channel_layouts=stereo,volume={VG},apad=whole_dur={T}[vo];[vo]asplit=3[v1][v2][v3];"
    f"[v3]aecho=0.8:0.6:27|41:0.22|0.17,highpass=f=350,lowpass=f=6000,volume=0.45,adelay=0|11[wet];"
    f"[1:a]aformat=channel_layouts=stereo,atrim=start=4.15:duration={T},asetpts=PTS-STARTPTS,volume={MV},volume='if(lt(t,4.1),1.41,1)':eval=frame,equalizer=f=2800:t=q:w=0.9:g=-8,equalizer=f=6500:t=q:w=1:g=-5,"
    f"afade=t=in:d=0.04,afade=t=out:st={T-1.5}:d=1.5[m];"
    f"[m][v2]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=320:knee=4[md];"
    f"[2:a]aformat=channel_layouts=stereo[s];"
    f"[v1][wet][md][s]amix=inputs=4:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
subprocess.run(['ffmpeg','-y','-v','error','-i','vo.wav','-i','aud/pocket.wav','-i','sfx.wav','-filter_complex',fc,'-map','[a]','-ar','48000','mix.wav'],check=True)
json.dump(EV,open('sfx_events.json','w'),ensure_ascii=False); print('ok')
