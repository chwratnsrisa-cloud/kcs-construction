# Voice + synthesized SFX, SFX ducked under speech (sidechain), 48 kHz, loudnorm -14 LUFS. No music.
import json,numpy as np,subprocess,wave
t=json.load(open('tl.json'));SR=48000;T=t['total'];N=int(T*SR)+SR;out=np.zeros(N,np.float32);rng=np.random.default_rng(3);EV=[]
def add(sig,at,g,name):i=int(at*SR);out[i:i+len(sig)]+=sig[:max(0,N-i)]*g;EV.append((round(at,2),name))
def whoosh(d=.38):
    n=int(d*SR);w=rng.standard_normal(n).astype(np.float32);y=np.zeros(n,np.float32);a=0;fc=np.linspace(350,5200,n)
    for k in range(n):c=1-np.exp(-2*np.pi*fc[k]/SR);a+=c*(w[k]-a);y[k]=a
    return y*np.sin(np.pi*np.arange(n)/n)**2
def thump():x=np.arange(int(.3*SR))/SR;return np.sin(2*np.pi*np.cumsum(np.linspace(92,42,len(x)))/SR)*np.exp(-x/.085)
def pop():x=np.arange(int(.15*SR))/SR;return np.sin(2*np.pi*760*x)*np.exp(-x/.032)
def tick():x=np.arange(int(.06*SR))/SR;return np.sin(2*np.pi*2100*x)*np.exp(-x/.010)
def ding(f=1320):x=np.arange(int(.7*SR))/SR;return (np.sin(2*np.pi*f*x)+.5*np.sin(2*np.pi*f*1.5*x))*np.exp(-x*6)*.6
def click():x=np.arange(int(.05*SR))/SR;return rng.standard_normal(len(x))*np.exp(-x/.006)
S={s['k']+str(i):s['t0'] for i,s in enumerate(t['shots'])}
sh=t['shots']
add(thump(),0.05,.52,'hook open');add(thump(),sh[1]['t0'],.6,'hook2 shake');add(whoosh(),sh[2]['t0']-.1,.34,'to hello');add(ding(),sh[2]['t0']+.2,.38,'hello')
for i in (3,4,6,7,9,11,15):add(whoosh(.3),sh[i]['t0']-.08,.3,'phone slide %d'%i)
add(pop(),sh[8]['t0']+.1,.42,'price card');add(ding(1568),sh[8]['t0']+.9,.38,'300,000')
add(tick(),sh[10]['t0']+.3,.55,'slider');add(pop(),sh[10]['t0']+.35,.42,'calc card')
add(click(),sh[12]['t0'],.46,'photo1');add(pop(),sh[12]['t0']+.25,.42,'chip1');add(click(),sh[13]['t0'],.46,'photo2');add(pop(),sh[13]['t0']+.25,.42,'chip2')
add(thump(),sh[14]['t0']+.3,.6,'stamp');add(ding(1760),sh[14]['t0']+.45,.38,'warranty')
add(whoosh(),sh[17]['t0']-.1,.34,'to end');add(pop(),sh[17]['t0']+.45,.42,'phone number');add(pop(),sh[17]['t0']+2.1,.42,'line id');add(ding(),sh[17]['t0']+3.1,.38,'page')
print('sfx',len(EV))
out=np.tanh(out*1.2)*.72
with wave.open('aud/sfx.wav','wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes())
off=int(t['off']*1000)
fc=(f"[0:a]adelay={off},apad=whole_dur={T},highpass=f=80,equalizer=f=3000:t=q:w=1.2:g=3,acompressor=threshold=-22dB:ratio=3:attack=6:release=120:makeup=3dB,asplit=2[v][key];"
    f"[1:a]apad=whole_dur={T}[s];[s][key]sidechaincompress=threshold=0.04:ratio=6:attack=4:release=220[sd];"
    f"[v][sd]amix=inputs=2:normalize=0:weights=1 0.62,loudnorm=I=-14:TP=-1.5:LRA=11,aformat=sample_rates=48000:channel_layouts=stereo[a]")
subprocess.run(['ffmpeg','-y','-v','error','-i','aud/vo.wav','-i','aud/sfx.wav','-filter_complex',fc,'-map','[a]','-ar','48000','-t',str(T),'aud/mix.wav'],check=True)
json.dump(EV,open('sfx_events.json','w'),ensure_ascii=False);print('ok')
