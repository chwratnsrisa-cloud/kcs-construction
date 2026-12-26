# two voices (statue lowered + stone-hall echo), synthesised effects ducked under them, no music
import json,subprocess,numpy as np
S='/tmp/claude-0/s/186562664521/scratchpad/';src=open('../kcs-s20/mix.py').read();J=json.load(open('tl.json'));Q=J['q']
SR=48000;rg=np.random.default_rng(5)
def dec(f):return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i','vo.mp3','-af',f,'-ac','1','-ar','48000','-f','f32le','-']),np.float32)
m=dec('aresample=48000');lo=dec('aresample=48000,asetrate=43200,aresample=48000,atempo=1.1111111,bass=g=4:f=140');N=int(J['N']/30*SR)
fit=lambda x:np.pad(x,(0,max(0,N-len(x))))[:N]
assert abs(len(lo)-len(m))<2400,(len(lo),len(m))  # the lowered voice must stay in time
m=fit(m);lo=fit(lo);k=np.zeros(N)
for q in Q:
    if q['w']=='S':k[int(q['a']*SR):int(q['z']*SR)]=1
env=lambda x:np.sqrt((x[:N//480*480].reshape(-1,480)**2).mean(1))
a_,b_=env(m),env(lo);lag=max(range(-30,31),key=lambda d:(a_[40:-40]*np.roll(b_,d)[40:-40]).sum());print('lag ms',lag*10)
if lag:lo=np.roll(lo,lag*480)
k=np.convolve(k,np.ones(960)/960,'same');st=lo*k
ir=rg.normal(0,1,int(1.1*SR))*np.exp(-np.arange(int(1.1*SR))/SR/.22);ir[:900]=0;ir=np.convolve(ir,np.ones(9)/9,'same');ir/=np.sqrt((ir**2).sum())
n=2**int(np.ceil(np.log2(N+len(ir))));wet=np.fft.irfft(np.fft.rfft(st,n)*np.fft.rfft(ir,n),n)[:N]
v=m*(1-k)+st+wet*.2;fx=np.zeros(N)
exec(src[src.index('def add('):src.index('J=json.load')])
A=[q['a'] for q in Q]
def boom(a,g=.8):add(a,thump(.7,90,32,.17),g);add(a,shut(),.3)
def crack(a,g=.3):
    for i in range(7):add(a+rg.random()*.25,clack(),g*(.4+rg.random()*.6))
def deep(a,d=1.5,g=.3):t=T(d);add(a,np.sin(2*np.pi*(52-8*t/d)*t)*np.sin(np.pi*t/d),g)
prev=''
for i,q in enumerate(Q):
    if i:add(q['a']-.12,whoosh(.28,300,3800),.17 if q['w']!=prev else .1)
    prev=q['w']
boom(.0,1);deep(0,1.6,.4);boom(A[1],1);crack(A[1]);add(A[2],shut(),.4);boom(A[4],.6)
[add(A[5]+i/24,pop(500+i*14),.13) for i in range(30)]
boom(A[7],.5);deep(A[8]+.1);t=T(.9);add(A[9],np.sin(2*np.pi*np.cumsum(900*np.exp(-t*2)+120)/SR)*np.exp(-t/.4),.14);deep(A[11],1.4,.5);boom(A[11],.6)
add(A[12]+.1,whoosh(.4,500,6000),.3);[add(A[13]+i*.17,whoosh(.2,1200,5000),.12) for i in range(6)]
add(A[15]+.05,boing(),.16);add(A[16]+.1,clack(),.4);[add(A[18]+i*.17,pop(620+i*90),.34) for i in range(4)];[add(A[19]+i*.2,clack(),.12) for i in range(2)];boom(A[19]+.55,.8)
[add(A[21]+i*.33,coin(),.16) for i in range(3)];boom(A[22],1);crack(A[22]);add(A[25],whoosh(.3,600,6000),.3);boom(A[25]+.22,.7)
add(A[26]+.08,pop(700),.35);[add(A[27]+i*.14,coin(),.14) for i in range(5)];[add(A[29]+.05+i*.1,thump(.2,150,60,.05),.6) for i in range(6)];boom(A[30],1)
add(A[31],ding(),.12);add(A[32],riser(.5),.12);[add(A[32]+i*.12,ding(),.12) for i in range(6)]
boom(A[37],.8);add(A[39]+.1,pop(800),.3);add(A[39]+.45,ding(),.22);deep(A[41],1.4,.3);add(A[42]+.3,riser(1.1),.3)
e=np.sqrt(np.convolve(v*v,np.ones(2400)/2400,'same'));d=1-.55*np.clip(e/.08,0,1);d=np.convolve(d,np.ones(4800)/4800,'same')
y=np.tanh((v*1.5+fx*d*.55)*1.1);y.astype(np.float32).tofile(S+'rj.f32')
L=['-f','f32le','-ar','48000','-ac','1','-i',S+'rj.f32'];F='loudnorm=I=-14.5:TP=-1.5:LRA=7'
o=subprocess.run(['ffmpeg','-hide_banner',*L,'-af',F+':print_format=json','-f','null','-'],capture_output=True,text=True).stderr;q=json.loads(o[o.rindex('{'):])
subprocess.run(['ffmpeg','-v','error','-y',*L,'-af',F+f":measured_I={q['input_i']}:measured_TP={q['input_tp']}:measured_LRA={q['input_lra']}:measured_thresh={q['input_thresh']}:offset={q['target_offset']}:linear=true",'-ar','48000','-ac','2',S+'rj.wav'],check=True);print(q['input_i'],len(y)/SR)
