# narrator + character, own synthesised score and effects, ducked under the voices
import json,subprocess,numpy as np
S='/tmp/claude-0/s/186562664521/scratchpad/';J=json.load(open('tl.json'));Q=J['q'];SR=48000;N=int(J['N']/30*SR);rg=np.random.default_rng(9)
v=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i','vo.mp3','-af','aresample=48000,bass=g=3:f=130,treble=g=1.5:f=6000','-ac','1','-ar','48000','-f','f32le','-']),np.float32);v=np.pad(v,(0,max(0,N-len(v))))[:N].astype(float)
A=[q['a'] for q in Q];T=lambda d:np.arange(int(d*SR))/SR
def add(b,a,x,g=1.):
    i=int(max(0,a)*SR);x=x[:max(0,N-i)];b[i:i+len(x)]+=x*g
def verb(x,d=1.6,tau=.5,seed=1):
    r=np.random.default_rng(seed);ir=r.normal(0,1,int(d*SR))*np.exp(-T(d)/tau);ir=np.convolve(ir,np.ones(12)/12,'same');ir[:700]=0;ir/=np.sqrt((ir**2).sum());n=2**int(np.ceil(np.log2(N+len(ir))));return np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(ir,n),n)[:N]
f=lambda m:440*2**((m-69)/12)
mu=np.zeros(N);fx=np.zeros(N)
def pad(a,d,notes,g):
    t=T(d);e=np.clip(t/1.6,0,1)*np.clip((d-t)/1.8,0,1)
    for m in notes:
        for dt in(-.06,.05):
            w=f(m+dt);add(mu,a,(np.sin(2*np.pi*w*t+dt*40)+.35*np.sin(4*np.pi*w*t)+.12*np.sin(6*np.pi*w*t))*e*(1+.12*np.sin(2*np.pi*.23*t+m)),g/len(notes))
def key(a,m,g=.2,d=3.2):
    t=T(d);w=f(m);x=sum(np.sin(2*np.pi*w*k*(1+.0004*k*k)*t)*np.exp(-t*(1.1+.75*k))/k**1.25 for k in range(1,8));add(mu,a,x*np.clip(t/.006,0,1),g)
# act 1 A minor, act 2 (the study) sparse, act 3 F, act 4 opens to C major
pad(0,7.4,(45,52,57),.16);pad(6,11,(41,48,57),.13);pad(16.7,11.4,(38,45,53),.15);pad(27.84,9.8,(41,48,53,60),.15);pad(37.2,7.6,(40,47,55,59),.14);pad(44.4,7.4,(48,55,60,64),.2);pad(51.2,4.4,(41,48,57,60,64),.2)
for a,m in[(1.3,69),(2.1,72),(6.1,64),(7.5,69),(9.3,72),(10.7,71),(12,64),(13.4,62),(14.9,65),(21.9,64),(23,69),(25.1,72),(28.9,65),(30.1,69),(31.4,72),(32.7,76),(34.5,74),(36.3,69),(37.4,67),(39.4,71),(40.7,74),(42.4,76)]:key(a,m,.15)
for i in range(18):key(44.56+i*.375,(60,64,67,72,76,79,76,72,67)[i%9],.12+.004*i)
for a,m in[(51.4,65),(51.8,69),(52.2,72),(52.6,76),(53.5,77),(54.2,79),(54.9,84)]:key(a,m,.17)
mu=mu+verb(mu,2.2,.7,3)*.55
def boom(a,g):t=T(1.6);add(fx,a,np.sin(2*np.pi*(34*t+26*.12*(1-np.exp(-t/.12))))*np.exp(-t/.38),g)
def click(a,g):t=T(.05);add(fx,a,rg.normal(0,1,len(t))*np.exp(-t/.004),g);add(fx,a,np.sin(2*np.pi*190*t)*np.exp(-t/.012),g)
def air(a,d,g,lo=.02,up=True):
    n=rg.normal(0,1,int(d*SR));s=np.linspace(0,1,len(n));e=np.sin(np.pi*(s**(.6 if not up else 1.7)));y=0;o=np.empty(len(n));c=lo*(1+5*(s if up else 1-s))
    for i in range(len(n)):y+=c[i]*(n[i]-y);o[i]=y
    add(fx,a,o*e,g)
click(0,.5);boom(0,.9);air(A[1]+.05,1.1,.9,up=False);[click(A[1]+.15+i*.07,.05) for i in range(9)];boom(A[3],.5)
air(A[4],.8,.5);click(A[6]+.05,.12);air(A[7]-.1,1.2,1.);[click(A[10]+i*.016,.045) for i in range(46)];click(A[12],.5);boom(A[12],.8);[click(A[13]+.0+i*.026,.06) for i in range(23)]
air(A[17],1.,.5);air(A[18],.7,1.2);boom(A[18]+.55,.6);air(A[20],.9,.7);click(A[21],.5);boom(A[21],1);[click(A[i]+.08,.14) for i in(27,28,29)];air(A[30],1.1,.6,up=False);boom(A[31],.55)
[air(A[32]+.2+i*.22,.35,.55) for i in range(7)];click(A[35]+.7,.1);boom(A[37],.5);air(A[38],.8,.6);air(A[39],1.1,.8);click(J['N']/30-.12,.35)
fx=fx+verb(fx,1.4,.35,5)*.35
e=np.sqrt(np.convolve(v*v,np.ones(2400)/2400,'same'));d=1-.5*np.clip(e/.06,0,1);d=np.convolve(d,np.ones(9600)/9600,'same')
rm=lambda x:np.sqrt((x**2).mean());vv=v+verb(v,.9,.18,7)*.1
mu*=rm(v)*.34/rm(mu);fx*=.16*np.abs(v).max()/.5
q_=np.ones(N);q_[int(47.0*SR):int(51.2*SR)]=.45;q_=np.convolve(q_,np.ones(14400)/14400,'same');mu*=q_;fx*=q_;v[int(47.2*SR):int(48.95*SR)]*=1.25;vv=v+verb(v,.9,.18,7)*.1  # quiet line: give it room
fade=np.ones(N);fade[-int(.35*SR):]=np.linspace(1,0,int(.35*SR));y=np.tanh((vv+(mu*d+fx*d))*1.15*fade);y.astype(np.float32).tofile(S+'th.f32')
L=['-f','f32le','-ar','48000','-ac','1','-i',S+'th.f32'];F='loudnorm=I=-15:TP=-1.5:LRA=9'
o=subprocess.run(['ffmpeg','-hide_banner',*L,'-af',F+':print_format=json','-f','null','-'],capture_output=True,text=True).stderr;q=json.loads(o[o.rindex('{'):])
subprocess.run(['ffmpeg','-v','error','-y',*L,'-af',F+f":measured_I={q['input_i']}:measured_TP={q['input_tp']}:measured_LRA={q['input_lra']}:measured_thresh={q['input_thresh']}:offset={q['target_offset']}:linear=true",'-ar','48000','-ac','2',S+'th.wav'],check=True)
print('in',q['input_i'],q['input_tp'],'voice/music dB',round(20*np.log10(rm(v)/rm(mu*d)),1),'voice/fx',round(20*np.log10(rm(v)/rm(fx*d)),1))
