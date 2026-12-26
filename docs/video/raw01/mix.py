# two shouting voices over self-made war drums, distorted bass and hits; the music drops out for the broken moment
import json,subprocess,numpy as np
S='/tmp/claude-0/s/186562664521/scratchpad/';J=json.load(open('tl.json'));Q=J['q'];SR=48000;N=int(J['N']/30*SR);rg=np.random.default_rng(4)
v=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i','vo.mp3','-af','aresample=48000,highpass=f=70,bass=g=3:f=140,treble=g=2:f=5000,acompressor=threshold=0.12:ratio=3:attack=4:release=120:makeup=1.6','-ac','1','-ar','48000','-f','f32le','-']),np.float32);v=np.pad(v,(0,max(0,N-len(v))))[:N].astype(float)
A=[q['a'] for q in Q];END=N/SR;T=lambda d:np.arange(int(d*SR))/SR;mu=np.zeros(N);fx=np.zeros(N)
def add(b,a,x,g=1.):
    i=int(max(0,a)*SR);x=x[:max(0,N-i)];b[i:i+len(x)]+=x*g
def verb(x,d,tau,seed):
    r=np.random.default_rng(seed);ir=r.normal(0,1,int(d*SR))*np.exp(-T(d)/tau);ir=np.convolve(ir,np.ones(8)/8,'same');ir[:600]=0;ir/=np.sqrt((ir**2).sum());n=2**int(np.ceil(np.log2(N+len(ir))));return np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(ir,n),n)[:N]
def low(x,k):return np.convolve(x,np.ones(k)/k,'same')
def kick(b,a,g):t=T(.5);add(b,a,np.tanh(2.2*np.sin(2*np.pi*(44*t+95*.035*(1-np.exp(-t/.035))))*np.exp(-t/.13)),g)
def tom(a,g,w=78):t=T(.6);add(mu,a,np.sin(2*np.pi*(w*t+40*.06*(1-np.exp(-t/.06))))*np.exp(-t/.17)+low(rg.normal(0,1,len(t)),30)*np.exp(-t/.03)*1.5,g)
def snare(a,g):t=T(.3);add(mu,a,(rg.normal(0,1,len(t))*np.exp(-t/.07)*.6+np.sin(2*np.pi*185*t)*np.exp(-t/.05)),g)
def bass(a,d,m,g):t=T(d);w=440*2**((m-69)/12);add(mu,a,low(np.tanh(5*(np.sin(2*np.pi*w*t)+.5*np.sin(2*np.pi*w*1.006*t))),18)*np.clip(t/.005,0,1)*np.clip((d-t)/.03,0,1),g)
b=60/148
def beat(a0,a1,lvl,notes=(33,33,36,32)):
    n=0;a=a0
    while a<a1-.05:
        s=n%16
        if s in(0,3,6,8,11,14):kick(mu,a,.9*lvl)
        if s in(4,12):snare(a,.55*lvl)
        if s in(2,7,10,13,15):tom(a,.4*lvl,70+8*(s%3))
        bass(a,b/2*.85,notes[(n//16)%4]+(12 if s in(7,15) else 0),.3*lvl);n+=1;a=a0+n*b/2
beat(0,A[8],1);beat(A[9],A[12],1.1,(32,32,33,33));
a=A[12]
while a<A[16]:kick(mu,a,.45);bass(a,1.3,33,.13);a+=b*4/2
beat(A[16],A[19],1);
for i,a in enumerate(np.arange(A[19]+.1,A[24]-.3,.92)):kick(mu,a,.4+.05*i);kick(mu,a+.2,.25+.04*i)   # heartbeat
t=T(4.4);add(mu,A[19],np.sin(2*np.pi*220*t)*np.sin(np.pi*t/4.4)*.05+np.sin(2*np.pi*261.6*t)*np.sin(np.pi*t/4.4)*.04)
beat(A[24],A[27],1.15,(33,36,38,40));beat(A[27],A[30],.7)
for i in range(3):kick(fx,A[30]+(0,.33,.62)[i],1.1);t=T(.8);add(fx,A[30]+(0,.33,.62)[i],sum(np.sin(2*np.pi*w*t) for w in(620,934,1480))*np.exp(-t/.22),.1)  # count bell
for i in range(14):tom(A[31]+i*(A[33]-A[31])/14,.25+.045*i,64+i*3)
beat(A[33],END-.25,1.4,(40,40,45,45))
def hit(a,g):t=T(1.1);kick(fx,a,1.1*g);add(fx,a,low(rg.normal(0,1,len(t)),5)*np.exp(-t/.09),.8*g);add(fx,a,np.sin(2*np.pi*(36*t+3*(1-np.exp(-t/.1))))*np.exp(-t/.35),.7*g)
def swish(a,g,d=.26):n=int(d*SR);x=rg.normal(0,1,n);s=np.linspace(0,1,n);add(fx,a,(low(x,24)*(1-s)*2+low(x,4)*s)*np.sin(np.pi*s**1.6),g)
for i in(0,1,4,9,18,23,25,26,32,33):hit(A[i],1)
for i in(2,5,8,11,14,16,17,24,28,29):hit(A[i],.5)
for i in range(1,len(A)):
    if i not in(20,21,22):swish(A[i]-.14,.3)
for i in range(28):t=T(.03);add(fx,A[5]+.05+i*.035,rg.normal(0,1,len(t))*np.exp(-t/.005),.14)
swish(A[2],.5,.6);swish(A[11]+.05,.7,.4);swish(A[12],.4,.4)
for i in range(5):t=T(.04);add(fx,A[6]+.1+i*.17,rg.normal(0,1,len(t))*np.exp(-t/.006)+np.sin(2*np.pi*900*t)*np.exp(-t/.01),.18)
fx+=verb(fx,1.,.25,5)*.3;mu+=verb(mu,.8,.2,6)*.18
e=np.sqrt(low(v*v,2400));d=1-.55*np.clip(e/.08,0,1);d=low(d,4800);rm=lambda x:np.sqrt((x**2).mean())
mu*=rm(v)*.42/rm(mu);fx*=rm(v)*.36/rm(fx);vv=v+verb(v,.6,.13,7)*.1
for i,g in((7,.4),(8,.3),(25,.5),(27,.22)):  # words the drums were covering
    q_=np.ones(N);q_[int((A[i]-.08)*SR):int(Q[i]['z']*SR)]=g;q_=low(q_,2400);mu*=q_;fx*=q_
fade=np.ones(N);fade[-int(.12*SR):]=np.linspace(1,0,int(.12*SR));y=np.tanh((vv+(mu+fx)*d)*1.25)*fade;y.astype(np.float32).tofile(S+'rw.f32')
L=['-f','f32le','-ar','48000','-ac','1','-i',S+'rw.f32'];F='loudnorm=I=-14:TP=-1.5:LRA=9'
o=subprocess.run(['ffmpeg','-hide_banner',*L,'-af',F+':print_format=json','-f','null','-'],capture_output=True,text=True).stderr;q=json.loads(o[o.rindex('{'):])
subprocess.run(['ffmpeg','-v','error','-y',*L,'-af',F+f":measured_I={q['input_i']}:measured_TP={q['input_tp']}:measured_LRA={q['input_lra']}:measured_thresh={q['input_thresh']}:offset={q['target_offset']}:linear=true",'-ar','48000','-ac','2',S+'rw.wav'],check=True)
print('in',q['input_i'],'voice/music dB',round(20*np.log10(rm(v)/rm(mu*d)),1),'voice/fx',round(20*np.log10(rm(v)/rm(fx*d)),1))
