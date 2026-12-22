import json,numpy as np,subprocess,wave
t=json.load(open('tl2.json')); SR=44100; T=t['total']; N=int(T*SR)+SR
out=np.zeros(N,np.float32); rng=np.random.default_rng(11)
def add(sig,at,g):
    i=int(at*SR); out[i:i+len(sig)]+=sig[:max(0,N-i)]*g
def whoosh(d=.42):
    n=int(d*SR); w=rng.standard_normal(n).astype(np.float32); y=np.zeros(n,np.float32); a=0
    for k in range(n):
        c=0.02+0.25*np.sin(np.pi*k/n); a+=c*(w[k]-a); y[k]=a
    return y*np.sin(np.pi*np.arange(n)/n)**2*3
def pop():
    n=int(.12*SR); x=np.arange(n)/SR; f=400+2200*x/x[-1]; return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x*25)
def ding():
    n=int(.7*SR); x=np.arange(n)/SR; return (np.sin(2*np.pi*1320*x)+0.6*np.sin(2*np.pi*1980*x))*np.exp(-x*6)*0.5
def tick():
    n=int(.05*SR); x=np.arange(n)/SR; return np.sin(2*np.pi*2400*x)*np.exp(-x*120)
def thump():
    n=int(.25*SR); x=np.arange(n)/SR; return np.sin(2*np.pi*(90-40*x/x[-1])*x)*np.exp(-x*14)
cuts=[s['t0'] for s in t['shots']]
for c in (3.15,9.10,16.95,35.90): add(whoosh(),c-0.12,0.34)          # 4 of 16 cuts
for s in t['shots']:
    for a in s.get('actors',[]):
        if a['inn'] in ('pop','rise') and a['at']>0.05: add(pop(),s['t0']+a['at'],0.30)
    for h in (s.get('card') or {}).get('hl',[]): add(tick(),h[0],0.5); add(ding(),h[0]+0.3,0.22)
    if s.get('shake'): add(thump(),s['t0'],0.5)
    if s.get('confetti'): add(ding(),s['confetti'],0.35); [add(pop(),s['confetti']+0.05*i,0.15) for i in range(5)]
    if s.get('passobj'): add(whoosh(.3),s['passobj'],0.25); add(pop(),s['passobj']+0.7,0.3)
for i in range(8): add(tick(),1.45+0.2+i*0.14,0.35)                     # coins leaving
add(whoosh(.25),5.86,0.3)                                                  # strike line
add(pop(),36.1,0.42); add(ding(),36.4,0.38)
for i in range(23): add(tick(),36.6+i*0.06,0.18)
out=np.clip(out,-1,1)
with wave.open('sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
fc=(f"[0:a]aformat=channel_layouts=stereo,volume=2.2,apad=whole_dur={T}[vo];[vo]asplit[v1][v2];"
    f"[1:a]aformat=channel_layouts=stereo,volume=0.42,atrim=0:{T},afade=t=in:d=0.3,afade=t=out:st={T-1.6}:d=1.6[m];"
    f"[m][v2]sidechaincompress=threshold=0.04:ratio=6:attack=20:release=220[md];"
    f"[2:a]aformat=channel_layouts=stereo[s];"
    f"[v1][md][s]amix=inputs=3:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
subprocess.run(['ffmpeg','-y','-v','error','-i','vo.wav','-i','../vid/aud/music_long.wav','-i','sfx.wav','-filter_complex',fc,'-map','[a]','-ar','48000','mix.wav'],check=True)
print('ok')
