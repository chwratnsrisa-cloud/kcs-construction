# python3 mix.py <clip>: voice treatment + self-made score and effects for each of the five clips
import json,subprocess,sys,os,numpy as np
from collections import defaultdict
D=sys.argv[1];os.chdir(D);S='/tmp/claude-0/s/186562664521/scratchpad/';J=json.load(open('tl.json'));Q=J['q'];SR=48000;N=int(J['N']/30*SR);rg=np.random.default_rng(3);END=N/SR
A=[q['a'] for q in Q]+[END];T=lambda d:np.arange(int(d*SR))/SR;f=lambda m:440*2**((m-69)/12);low=lambda x,k:np.convolve(x,np.ones(k)/k,'same');rm=lambda x:np.sqrt((x**2).mean())+1e-9
def dec(af):
    x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i','vo.mp3','-af',af,'-ac','1','-ar','48000','-f','f32le','-']),np.float32).astype(float);return np.pad(x,(0,max(0,N-len(x))))[:N]
def verb(x,d,tau,seed=1):
    r=np.random.default_rng(seed);ir=r.normal(0,1,int(d*SR))*np.exp(-T(d)/tau);ir=np.convolve(ir,np.ones(10)/10,'same');ir[:600]=0;ir/=np.sqrt((ir**2).sum());n=2**int(np.ceil(np.log2(N+len(ir))));return np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(ir,n),n)[:N]
mu=np.zeros(N);fx=np.zeros(N)
def add(b,a,x,g=1.):
    i=int(max(0,a)*SR);x=x[:max(0,N-i)];b[i:i+len(x)]+=x*g
def who(w):
    k=np.zeros(N)
    for q in Q:
        if q['w']==w:k[int(q['a']*SR):int(q['z']*SR)]=1
    return low(k,960)
nz=lambda d:rg.normal(0,1,int(d*SR))
def pad(a,d,ns,g,at=1.2,rl=1.5):
    t=T(d);e=np.clip(t/at,0,1)*np.clip((d-t)/rl,0,1)
    for m in ns:
        for dt in(-.05,.06):w=f(m+dt);add(mu,a,(np.sin(2*np.pi*w*t+dt*30)+.35*np.sin(4*np.pi*w*t)+.12*np.sin(6*np.pi*w*t))*e,g/len(ns))
def piano(a,m,g=.2,d=2.6):t=T(d);w=f(m);add(mu,a,sum(np.sin(2*np.pi*w*k*(1+.0004*k*k)*t)*np.exp(-t*(1.2+.8*k))/k**1.25 for k in range(1,8))*np.clip(t/.005,0,1),g)
def pluck(a,m,g=.2,b=mu,d=.5):t=T(d);w=f(m);add(b,a,sum(np.sin(2*np.pi*w*k*t)*np.exp(-t*(7+3*k))/k for k in range(1,7)),g)
def box(a,m,g=.1,b=mu):t=T(2);w=f(m);add(b,a,(np.sin(2*np.pi*w*t)+.4*np.sin(2*np.pi*w*2.76*t)*np.exp(-t*6)+.2*np.sin(2*np.pi*w*5.4*t)*np.exp(-t*12))*np.exp(-t*2.6),g)
def kick(b,a,g):t=T(.45);add(b,a,np.tanh(1.8*np.sin(2*np.pi*(46*t+80*.035*(1-np.exp(-t/.035))))*np.exp(-t/.12)),g)
def clap(a,g):
    for d in(0,.011,.024):t=T(.16);add(mu,a+d,(nz(.16)-low(nz(.16),6))*np.exp(-t/.035),g*.5)
def hat(a,g):t=T(.05);x=nz(.05);add(mu,a,(x-low(x,3))*np.exp(-t/.012),g)
def hit(a,g):t=T(1.2);kick(fx,a,g);add(fx,a,low(nz(1.2),6)*np.exp(-t/.09),.7*g);add(fx,a,np.sin(2*np.pi*36*t)*np.exp(-t/.4),.6*g)
def swish(a,g,d=.3):x=nz(d);s=np.linspace(0,1,len(x));add(fx,a,(low(x,24)*(1-s)*2+low(x,4)*s)*np.sin(np.pi*s**1.6),g)
def tick(a,g,w=1500):t=T(.04);add(fx,a,np.sin(2*np.pi*w*t)*np.exp(-t/.007)+nz(.04)*np.exp(-t/.004)*.4,g)
def bell(a,g,ws=(880,1320,1760)):t=T(1.4);add(fx,a,sum(np.sin(2*np.pi*w*t) for w in ws)*np.exp(-t/.35),g/len(ws))
def slide(a,d,w0,w1,g):t=T(d);w=w0*(w1/w0)**(t/d);add(fx,a,np.sin(2*np.pi*np.cumsum(w)/SR)*np.sin(np.pi*np.clip(t/d,0,1))**.5,g)
base='aresample=48000,highpass=f=70,bass=g=2:f=140,treble=g=1.5:f=5500';mg,fg,dk,LU=.30,.26,.5,-15
if D=='m1-ghost':
    v=dec(base);G=who('G');gh=v*G;gh2=dec(base+',asetrate=43200,aresample=48000,atempo=1.1111111')*G;v=v*(1-G)+gh*1.35+low(gh2,60)*.4+verb(gh,1.8,.45)*.14+verb(v*(1-G),.7,.15,3)*.1
    t=T(A[18]);add(mu,0,(np.sin(2*np.pi*55*t)+.8*np.sin(2*np.pi*58.3*t)+.4*np.sin(2*np.pi*(110+1.5*np.sin(t*.7))*t))*np.clip(t/1.5,0,1)*(.7+.3*np.sin(t*1.3)),.11);add(mu,0,low(nz(A[18]),200)*(.6+.4*np.sin(t*.9)),1.0)
    for i in range(int(A[18]/.95)):kick(mu,i*.95,.32);kick(mu,i*.95+.24,.2)
    for i,m in enumerate([81,80,76,77,81,84,83,80]*4):
        if .5+i*.82<A[18]:box(.5+i*.82+rg.random()*.05,m-.25*(i%3==0),.07)
    pad(A[18],A[24]-A[18],(48,55,60,64,67,72),.3,.3,.6)
    for i in range(int((A[24]-A[19])/.2)):kick(mu,A[19]+i*.4,.5) if A[19]+i*.4<A[24] else 0;box(A[19]+i*.2,(72,76,79,84)[i%4],.07) if A[19]+i*.2<A[24] else 0
    t=T(END-A[24]);add(mu,A[24],(np.sin(2*np.pi*55*t)+.8*np.sin(2*np.pi*58.3*t))*np.clip(t/.6,0,1),.14);[box(A[24]+.2+i*.7,m,.09) for i,m in enumerate((81,80,76,75))]
    hit(0,.7);hit(A[1],1);swish(A[1]-.3,.6,.4);hit(A[2],.6);[swish(A[i]-.12,.35) for i in(4,5,6,7,8,11,14,16)];[tick(A[i],.3,700) for i in(6,7,8,9)];slide(A[10]+.3,.6,500,70,.3);hit(A[10]+.95,.7);hit(A[13],.6);swish(A[17],.8,.95);hit(A[18],1.2);bell(A[18],.3,(523,784,1046,1568));hit(A[19],.7);tick(A[20]+.1,.3);slide(A[21],1.4,900,1900,.12);hit(A[21],.8);swish(A[23]+.2,.9,1.5);hit(A[23],.9);tick(A[24]+.3,.25,300);slide(A[25]+.9,.65,90,60,.4);hit(A[25]+1.45,.9);LU=-15
elif D=='m2-court':
    v=dec(base);H=who('H');v=v+verb(v,1.3,.32)*.16;mg=.24
    B=.42;ch=[(45,60,64,69),(38,57,62,65),(40,56,59,64),(45,57,60,64)];ch2=[(48,60,64,67),(41,57,60,65),(43,59,62,67),(48,60,64,72)]
    a,n=0.,0
    while a<END-1:
        c=(ch2 if a>=A[25] else ch)[(n//2)%4];pluck(a,c[0],.22);pluck(a+B,c[1],.12);pluck(a+B,c[2],.12);pluck(a+2*B,c[2],.11);pluck(a+2*B,c[3],.11);a+=3*B;n+=1
    pad(0,A[8],(45,52,57),.10);pad(A[8]-.3,A[11]-A[8]+.6,(44,45,51),.2,.3,.5);pad(A[12],A[21]-A[12],(41,48,53,57),.13);pad(A[21],A[25]-A[21],(43,50,55),.09);pad(A[25],END-A[25],(48,55,60,64,67),.2)
    for i,m in enumerate((72,76,79,77,76,74,72,67,72,76)):piano(A[26]+i*.84,m,.11) if A[26]+i*.84<END else 0
    def gavel(a,g=1):
        for d in(0,.24):t=T(.3);add(fx,a+d,(np.sin(2*np.pi*210*t)+.6*np.sin(2*np.pi*520*t))*np.exp(-t/.03)+low(nz(.3),4)*np.exp(-t/.012),g)
    gavel(.1);hit(.1,.4);swish(A[1]-.15,.4);hit(A[2],.5);[swish(A[i]-.12,.25) for i in(3,4,6,11,14,17,21,22)];[tick(A[5]+i*.1,.2,300) for i in range(13)];tick(A[7]+.2,.5,240)
    t=T(A[11]-A[7]);add(fx,A[7],(nz(len(t)/SR)[:len(t)]-low(nz(len(t)/SR)[:len(t)],3))*.05)
    [ (hit(A[i],.55),[tick(A[i]+.05+j*.03,.3,2500+j*300) for j in range(6)]) for i in(8,9,10)];hit(A[16],.8);[tick(A[18]+i*.055,.12,900) for i in range(24)];slide(A[20]+.1,.9,520,260,.12);hit(A[23]+.1,.5);[swish(A[24]+i*.45,.2,.25) for i in range(4)];gavel(A[25]+.1);bell(A[26],.2,(523,659,784));bell(A[27]+.5,.25,(1568,2093));hit(A[28]+.15,.35);gavel(A[30]+.05,1.2);hit(A[30],.4)
elif D=='m3-voyager':
    v=dec(base);sh=who('S');r=dec('aresample=48000,highpass=f=330,lowpass=f=3300,volume=1.5');r=np.tanh(r*1.7)/1.4;v=v*(1-sh)+r*sh*.95+verb(r*sh,1.6,.5)*.2+verb(v*(1-sh),1.2,.3,4)*.08
    x=nz(END);add(fx,0,(x-low(x,5))*sh,.035);mg=.34
    pad(0,A[2],(38,45,50,57),.16,.4,.3);pad(A[3]-.4,A[7]-A[3]+1,(38,45,53,57,62),.17);pad(A[7],A[12]-A[7]+1,(34,41,50,53),.16);pad(A[12],A[14]-A[12]+.8,(41,48,57,60),.12);pad(A[14],A[17]-A[14]+1.2,(46,53,58,62,65,70),.26,1.5);pad(A[17],A[23]-A[17]+1,(41,48,53,57,60),.17);pad(A[23],END-A[23],(46,53,58,62,65,69),.27,1.2,.6)
    def arp(a0,a1,ns,g,st=.2):
        i=0
        while a0+i*st<a1:t=T(.5);w=f(ns[i%len(ns)]);k=1+.0*i;add(mu,a0+i*st,(np.sin(2*np.pi*w*t)+.3*np.sign(np.sin(2*np.pi*w*t)))*np.exp(-t*7)*np.clip(t/.004,0,1),g);i+=1
    arp(A[3],A[5],(62,65,69,74,72,69),.05);arp(A[10],A[12],(58,62,65,70),.045);arp(A[14],A[17],(58,65,70,74,77,74),.06);arp(A[23],END-.6,(70,74,77,82,81,77),.065)
    for i in range(int((END-A[23])/.8)):kick(mu,A[23]+i*.8,.4)
    ping=lambda a,g=.3:(lambda t:add(fx,a,np.sin(2*np.pi*1240*t)*np.exp(-t/.16),g))(T(.9))
    hit(0,.6);[ping(.4+i*.7,.25*(1-i*.2)) for i in range(4)];slide(.5,1.4,700,110,.12);t=T(A[3]-A[2]);add(fx,A[2],np.sin(2*np.pi*440*t),.05)
    hit(A[3],.6);swish(A[4]+.2,.9,1.8);[tick(A[6]+.25+i*.26,.45,420-i*30) for i in range(5)];[hit(A[i]+.2,.35) for i in(7,8)];[ping(A[10]+i*.6,.22) for i in range(3)];slide(A[11],1.5,300,900,.06);[ping(A[12]+i*.55,.2) for i in range(7)]
    [tick(A[15]+i*.05,.12,rg.choice((900,1300,1700,2100))) for i in range(44)];hit(A[15],.6);bell(A[16],.25,(587,880,1175));[ping(A[19]+i*.4,.2) for i in range(3)];tick(A[20]+.05,.3,1200);tick(A[20]+1.05,.3,1500);swish(A[21]-.1,.3);[hit(A[i],.5) for i in(23,24,25,26)];ping(A[27]+.3);ping(A[27]+1.3,.35);fx=fx+verb(fx,1.8,.5,5)*.4
elif D=='m4-mae':
    v=dec(base);M=who('M');m2=dec(base+',asetrate=44640,aresample=48000,atempo=1.0752688');e=lambda x:np.sqrt((x[:N//480*480].reshape(-1,480)**2).mean(1));a_,b_=e(v),e(m2);lag=max(range(-25,26),key=lambda d:(a_[40:-40]*np.roll(b_,d)[40:-40]).sum());print('mae lag ms',lag*10);m2=np.roll(m2,lag*480)
    v=v*(1-M)+m2*M;v=v+verb(v,.8,.18)*.08;mg=.34;fg=.2
    pr=[(43,59,62,67),(40,55,59,64),(36,55,60,64),(38,54,57,62)];n=0;a=A[2]
    while a<END-.4:
        c=pr[(n//1)%4];L_=2.2;dim=.6 if A[11]<=a<A[14] or A[17]<=a<A[18] else 1
        for i,k in enumerate((0,1,2,3,2,1)):piano(a+i*L_/6,c[k]+(12 if a>=A[18] and k==3 else 0),(.13 if k else .17)*dim)
        a+=L_;n+=1
    for i,m in enumerate((74,71,72,69,71,67,74,76,79,78,76,74,71,72,74,79)):
        if A[14]+i*1.1<END:piano(A[14]+i*1.1,m,.13)
    pad(A[8],A[11]-A[8],(43,50,55,59),.08);pad(A[11],A[14]-A[11]+.6,(40,47,52,55),.13);pad(A[14],A[17]-A[14],(43,50,55,59),.12);pad(A[17],A[18]-A[17],(40,47,52),.1);pad(A[18],END-A[18],(43,50,55,59,62,67),.2,2.,.8)
    for j in range(3):t=T(.3);add(fx,.02+j*.5,np.sign(np.sin(2*np.pi*150*t))*(.5+.5*np.sign(np.sin(2*np.pi*22*t)))*.5,.35);[box(.02+j*.5+k*.1,(88,84,91)[k],.12,fx) for k in range(3)]
    swish(A[1]+.35,.5);tick(A[4]+1.8,.4,600);tick(A[5]+1.7,.35,420);[tick(A[7]+i*.25,.3,1100+200*(i%2)) for i in range(6)];[tick(A[10]+i*.14,.14,800) for i in range(5)]
    for i,j in((11,14),(17,18)):t=T(A[j]-A[i]);x=nz(A[j]-A[i]);add(fx,A[i],(x-low(x,12))*np.clip(t/.4,0,1)*np.clip((t[-1]-t)/.4,0,1),.09)
    [hit(A[18]+.53+i*.86,.16) for i in range(4)]
    for i in range(9):t=T(.09);x=nz(.09);add(fx,A[19]+.05+i*.2,(x-low(x,8))*np.exp(-t/.018),.22)
    swish(A[21]-.15,.3);tick(A[22]+.15,.25);[ (lambda t:add(fx,A[24]+.1+k*.95,(np.sin(2*np.pi*425*t))*np.clip(t/.02,0,1)*np.clip((.6-t)/.02,0,1),.12))(T(.6)) for k in range(2)];bell(A[25],.14,(784,1175,1568))
elif D=='w1-last':
    v=dec(base+',acompressor=threshold=0.12:ratio=3:attack=4:release=120:makeup=1.4');sh=who('S');K=who('K');lo=dec(base+',asetrate=42240,aresample=48000,atempo=1.1363636');ki=dec(base+',asetrate=53760,aresample=48000,atempo=0.8928571')
    v=v*(1-sh)*(1-K)+ki*K+v*sh*1.25+low(lo,60)*sh*.4+verb(v*sh,1.6,.4)*.13;v=v+verb(v*(1-sh),.7,.15,3)*.08;mg,fg,dk,LU=.36,.36,.5,-14
    def taiko(a,g):t=T(.7);add(mu,a,np.tanh(2*np.sin(2*np.pi*(58*t+50*.05*(1-np.exp(-t/.05))))*np.exp(-t/.17))+low(nz(.7),10)*np.exp(-t/.03)*.6,g)
    def strs(a0,a1,ns,g,st):
        i=0
        while a0+i*st<a1:
            t=T(st*.95);w=f(ns[i%len(ns)]);add(mu,a0+i*st,sum(np.sin(2*np.pi*w*k*t+k)/k for k in range(1,9))*np.exp(-t*5)*np.clip(t/.006,0,1),g);i+=1
    for a0,a1,g in((0,A[5],.55),(A[10],A[14],.8),(A[18],A[19],1.)):
        n=0
        while a0+n*.17<a1:
            if n%8 in(0,3,6):taiko(a0+n*.17,g)
            elif n%2==0:taiko(a0+n*.17,g*.35)
            n+=1
    strs(0,A[5],(50,50,57,50,53,50,57,60),.09,.17);strs(A[10],A[14],(50,57,62,57,53,58,65,62),.13,.17)
    pad(0,A[5],(38,45,50),.13,.3,.4);pad(A[5]-.2,A[10]-A[5]+.3,(38,44,45,50),.2,.4,.3);pad(A[10],A[12]-A[10],(46,53,58,62),.2,.2,.3);pad(A[12],A[14]-A[12],(48,55,60,64),.22,.2,.1)
    t=T(A[15]-A[14]);add(mu,A[14],np.sin(2*np.pi*42*t)*np.clip(t/.3,0,1),.10)
    pad(A[15],A[18]-A[15],(46,53,58,62,65),.16,.8,.3);[piano(A[15]+.1+i*.42,m,.17) for i,m in enumerate((74,77,81,82,81,77,74,77,79,81,82,84,86))]
    pad(A[18],1.5,(38,50,57,62,66,69,74),.5,.05,.7);pad(A[19],A[25]-A[19]-.1,(43,50,55,59,62),.15,.6,.4);[piano(A[19]+.1+i*.5,m,.15) for i,m in enumerate((74,71,67,71,74,79,78,74,72,71,67,69,71,74,79,81)) if A[19]+.1+i*.5<A[25]]
    t=T(END-A[25]);add(mu,A[25],(np.sin(2*np.pi*55*t)+.8*np.sin(2*np.pi*58.3*t))*np.clip(t/.1,0,1),.2)
    def horn(a,d,g):
        t=T(d);add(fx,a,(np.sign(np.sin(2*np.pi*392*t))+np.sign(np.sin(2*np.pi*494*t)))*np.clip(t/.02,0,1)*np.clip((d-t)/.05,0,1)*.4,g)
    def foot(a,g):kick(fx,a,.7*g);t=T(.16);add(fx,a,low(nz(.16),5)*np.exp(-t/.022),.8*g)
    horn(.03,.32,.5);horn(.42,.75,.4)
    for i,j in((3,5),(7,10),(12,14)):
        a=A[i]+.1
        while a<A[j]-.05:foot(a,.9 if i!=7 else .45);a+=.34
    [foot(A[0]+.35+k*.35,.5) for k in range(8)]
    for i in(1,3,5,7,10,11,12,14,15,16,19,22,24,25):swish(A[i]-.15,.42,.32)
    [hit(A[i],g) for i,g in((2,.9),(5,.5),(10,.8),(11,1.2),(12,.9),(13,.9),(14,.5),(18,1.4),(25,1.))];swish(A[11]-.4,.7,.45);swish(A[18]-.35,.9,.4)
    for k in(0,.5,1.):kick(fx,A[15]+.7+k*.5,.45);kick(fx,A[15]+.86+k*.5,.3)
    for i in range(7):t=T(.3);add(fx,A[18]+.05+i*.07,(nz(.3)-low(nz(.3),3))*np.exp(-t/.04),.35)
    tick(A[22]+.25,.3);bell(A[23]+.75,.25,(1568,2093));horn(A[25]+.2,.5,.16)
elif D=='w2-steps':
    cp=base+',acompressor=threshold=0.10:ratio=3:attack=4:release=120:makeup=1.4';v=dec(cp);bg=who('B');sh=who('S');E_=who('E');lo=dec(cp+',asetrate=43680,aresample=48000,atempo=1.0989011')
    v=v*(1-bg)*(1-sh)+lo*bg+v*sh*2.3+verb(v*E_,1.4,.35)*.12;v=v+verb(v*(1-E_),.8,.18,3)*.08;mg,fg,dk,LU=.36,.36,.5,-14
    def taiko(a,g):t=T(.7);add(mu,a,np.tanh(2*np.sin(2*np.pi*(58*t+50*.05*(1-np.exp(-t/.05))))*np.exp(-t/.17))+low(nz(.7),10)*np.exp(-t/.03)*.6,g)
    def strs(a0,a1,ns,g,st):
        i=0
        while a0+i*st<a1:
            t=T(st*.95);w=f(ns[i%len(ns)]);add(mu,a0+i*st,sum(np.sin(2*np.pi*w*k*t+k)/k for k in range(1,9))*np.exp(-t*5)*np.clip(t/.006,0,1),g);i+=1
    for a0,a1,g in((A[3],A[8],.55),(A[15],A[19],.85),(A[19],A[20],1.)):
        n=0
        while a0+n*.17<a1:
            taiko(a0+n*.17,g*(1 if n%8 in(0,3,6) else .3)) if n%8 in(0,3,6) or n%2==0 else 0;n+=1
    strs(A[3],A[8],(45,45,52,45,48,45,52,55),.09,.17);strs(A[15],A[19],(45,52,57,52,48,53,60,57),.13,.17);strs(A[19],A[20],(50,57,62,66),.13,.085)
    pad(0,A[3],(33,45,46),.18,.2,.4);pad(A[3],A[8]-A[3],(45,52,57),.12,.3,.1);pad(A[9],A[13]-A[9]+.2,(45,48,52,57),.14,1.,.4);[piano(A[9]+.2+i*.62,m,.13) for i,m in enumerate((76,72,71,69,72,71,67))];pad(A[13],A[15]-A[13],(41,48,53,56),.25,1.2,.05)
    pad(A[15],A[19]-A[15],(45,52,57,60),.2,.1,.2);pad(A[19],A[20]-A[19]+.6,(50,57,62,66,69),.45,.1,.6);pad(A[20],A[25]-A[20],(43,50,55,59,62),.15,.6,.4);[piano(A[20]+.1+i*.5,m,.15) for i,m in enumerate((74,71,67,71,74,79,78,74,76,79,83,81,79)) if A[20]+.1+i*.5<A[25]]
    pad(A[25],END-A[25],(38,50,57,62,66,69),.32,.3,1.);[taiko(A[25]+i*.68,.7) for i in range(6) if A[25]+i*.68<END-.5]
    t=T(A[13]-A[9]);x=nz(A[13]-A[9]);add(fx,A[9],(x-low(x,12))*np.clip(t/.3,0,1)*np.clip((t[-1]-t)/.3,0,1),.07)
    def foot(a,g):kick(fx,a,.7*g);t=T(.16);add(fx,a,low(nz(.16),5)*np.exp(-t/.022),.8*g)
    for i,j,g in((4,5,.6),(6,8,.9),(17,19,1.)):
        a=A[i]+.1
        while a<A[j]-.05:foot(a,g);a+=.34
    foot(A[5]+.5,.8);foot(A[16]+1.1,.5);foot(A[16]+1.5,.5)
    for i in(1,3,5,6,9,11,13,15,16,17,20,21,23,25,27):swish(A[i]-.15,.4,.32)
    [hit(A[i]+d,g) for i,d,g in((0,.05,.7),(2,0,.6),(6,0,.7),(8,.12,1.2),(13,0,.6),(15,.03,1.3),(17,0,.8),(19,.55,1.5),(27,0,.9))];slide(A[8],.9,900,160,.14);swish(A[8]+.1,.9,.9);swish(A[19],.9,.55);bell(A[23],.22,(587,880,1175));bell(A[27]+.7,.2,(1175,1568))
elif D=='w3-line':
    cp=base+',acompressor=threshold=0.10:ratio=3:attack=4:release=120:makeup=1.4';v=dec(cp);sh=who('S');E_=who('E');v=v*(1-sh)+v*sh*2.2+verb(v*E_,1.2,.3)*.08;v=v+verb(v*(1-E_),.7,.15,3)*.08;mg,fg,dk,LU=.36,.36,.5,-14
    a_={q['k']:q['a'] for q in Q}
    def taiko(a,g):t=T(.7);add(mu,a,np.tanh(2*np.sin(2*np.pi*(58*t+50*.05*(1-np.exp(-t/.05))))*np.exp(-t/.17))+low(nz(.7),10)*np.exp(-t/.03)*.6,g)
    def drums(a0,a1,g):
        n=0
        while a0+n*.17<a1:
            taiko(a0+n*.17,g*(1 if n%8 in(0,3,6) else .3)) if n%8 in(0,3,6) or n%2==0 else 0;n+=1
    def strs(a0,a1,ns,g,st=.17):
        i=0
        while a0+i*st<a1:
            t=T(st*.95);w=f(ns[i%len(ns)]);add(mu,a0+i*st,sum(np.sin(2*np.pi*w*k*t+k)/k for k in range(1,9))*np.exp(-t*5)*np.clip(t/.006,0,1),g);i+=1
    def heart(a,g):kick(fx,a,g);kick(fx,a+.2,g*.65)
    def ching(a,g=.4):
        t=T(.9);add(fx,a,sum(np.sin(2*np.pi*w*t)*np.exp(-t/d) for w,d in((2637,.22),(3951,.14),(5274,.07)))/2,g)
    def foot(a0,a1,g):
        a=a0+.1
        while a<a1-.05:t=T(.16);kick(fx,a,.7*g);add(fx,a,low(nz(.16),5)*np.exp(-t/.022),.8*g);a+=.34
    def rocket(a,d,g):t=T(d);x=low(nz(d),18);add(fx,a,x*np.sin(np.pi*np.clip(t/d,0,1)**.7)*3+np.sin(2*np.pi*np.cumsum(420-200*t/d)/SR)*.12*np.sin(np.pi*t/d),g)
    # beginning: heartbeat only, then real silence, one coin, grandma's piano
    [piano(.05+i*.56,m,.17,3.) for i,m in enumerate((67,71,74,79,78,74,71,67,69,71,74,71)) if .05+i*.56<a_['A1a']-.5];pad(0,a_['A1a']-.3,(43,50,55,59),.10,.6,.5);ching(a_['N1b']+.45,.5);ching(a_['N2a']+.55,.35);ching(a_['N2a']+1.25,.35)
    hit(a_['A1a'],.9);a=a_['A1a']+.5
    while a<a_['A3b']:heart(a,.5);a+=1.05
    pad(a_['A1a'],a_['A3b']-a_['A1a'],(33,40,45),.10,.6,.6);hit(a_['A3a'],.6);t=T(1.);add(fx,a_['A3a']+.05,low(nz(1.),12)*np.exp(-t/.3),.6)
    t=T(1.1);x=nz(1.1);add(fx,a_['Z1']+.5,(x-low(x,12))*np.clip(t/.3,0,1)*np.clip((1.1-t)/.3,0,1),.05)
    [piano(a_['A4a']+.05+i*.62,m,.14) for i,m in enumerate((67,71,74,79,78,74,71)) if a_['A4a']+i*.62<a_['A6a']];pad(a_['A4a'],a_['A6a']-a_['A4a'],(43,50,55,59),.09,1.,.4);ching(a_['A5a']+1.1,.6)
    drums(a_['A6a'],a_['B3a'],.6);strs(a_['A6a'],a_['B1a'],(50,57,62,57,53,57,62,65),.10);pad(a_['A6a'],a_['B3a']-a_['A6a'],(38,45,50,57),.14,.4,.3);hit(a_['A6c'],.6)
    # middle
    rocket(a_['B1a']-.1,1.5,.8);foot(a_['A6b'],a_['B1a'],.6);rocket(a_['R2']+.1,1.5,.7);rocket(a_['B3a']-.1,1.6,.8);pad(a_['B3a'],a_['Z2']-a_['B3a'],(38,44,50),.16,.2,.1)
    heart(a_['Z2']+.1,.8);heart(a_['Z2']+.95,.9)
    hit(a_['B6a'],.7);slide(a_['B6a'],.7,1500,500,.12);hit(a_['B6b']+.05,1.5);t=T(1.4);add(fx,a_['B6b']+.05,low(nz(1.4),12)*np.exp(-t/.4),1.3)
    pad(a_['Y1'],a_['B8a']-a_['Y1'],(41,48,53,57,60),.14,.6,.1);foot(a_['Y1'],a_['B8a'],.4);ching(a_['Y1']+.8,.3);ching(a_['Y2']+.5,.35);[ching(a_['B7a']+.1+i*.8,.4+.05*i) for i in range(3)];[piano(a_['Y1']+i*.425,m,.12) for i,m in enumerate((65,69,72,77,76,72,77,81)*2) if a_['Y1']+i*.425<a_['B8a']]
    drums(a_['B8a'],a_['Z3'],1.);strs(a_['B8a'],a_['Z3'],(52,59,64,59,55,60,67,64),.14);pad(a_['B8a'],a_['Z3']-a_['B8a'],(48,55,60,64,67),.32,.1,.08);foot(a_['B8a'],a_['Z3'],1.);hit(a_['B8a'],1.1);hit(a_['B8b'],1.3)
    # end: wind, grandma, coins
    d=a_['P1']-a_['Z3'];t=T(d);x=nz(d);add(fx,a_['Z3'],low(x,30)*(1+.5*np.sin(2*np.pi*.4*t))*np.clip(t/.3,0,1)*np.clip((d-t)/.6,0,1),.35)
    piano(a_['B9']-.1,67,.12,3.);[piano(a_['B10']+dt,m,.2,3.5) for dt,m in((0,55),(.02,62),(.05,71),(.55,74))]
    [ching(a_['P1']+.5+i*.4,.4) for i in range(3)];[ching(a_['P2']+.9+i*.09,.16) for i in range(6)]
    pad(a_['P1'],a_['B13a']-a_['P1'],(43,50,55,59,62),.17,.8,.4);[piano(a_['P1']+i*.5,m,.16) for i,m in enumerate((74,71,67,71,74,79,78,74,76,79,83,79,78,74)) if a_['P1']+i*.5<a_['B13a']]
    drums(a_['B13a'],a_['B11a']-.5,.8);strs(a_['B13a'],a_['B11a']-.5,(50,57,62,66,69,66,62,57),.12);pad(a_['B13a'],a_['B11a']-a_['B13a'],(38,50,57,62,66,69),.3,.2,.6);hit(a_['B13a'],.8);hit(a_['B13b'],.8)
    pad(a_['B11a'],END-a_['B11a'],(43,50,55,59,62),.14,.5,.8);[piano(a_['B11a']+.1+i*.5,m,.13) for i,m in enumerate((79,78,74,71,74,79)) if a_['B11a']+i*.5<END-.6];ching(a_['B11a']+.2,.3);ching(END-1.,.5)
    for k in('G1','R1','Y1','A2','A5a','A6a','B1b','B3b','B7a','B8a','B9','B10','B12a','B13a','B11a'):swish(a_[k]-.15,.3,.3)
else:
    v=dec(base+',acompressor=threshold=0.12:ratio=3:attack=4:release=120:makeup=1.4');mg,fg,dk,LU=.32,.36,.55,-14
    b=60/116;n=0;bl=(40,40,43,45,40,47,45,43)
    while n*b/2<END-.3:
        a=n*b/2;s=n%16;stop=any(A[i]<=a<A[i+1] for i in(3,10,11))
        if not stop:
            if s in(0,3,8,10):kick(mu,a,.8)
            if s in(4,12):clap(a,.8)
            hat(a,.13 if n%2 else .2)
            t=T(b/2*.9);w=f(bl[(n//2)%8]-(0 if (n//16)%2==0 else 2)+(12 if s in(3,11) else 0));add(mu,a,np.tanh(3*np.sin(2*np.pi*w*t)*np.exp(-t*7)),.4) if s not in(5,9,13) else 0
            if s in(2,6,7,14):[pluck(a,m,.09,mu,.2) for m in(64,67,71)]
            if s in(6,14):t=T(.1);add(mu,a,(np.sign(np.sin(2*np.pi*562*t))+np.sign(np.sin(2*np.pi*845*t)))*np.exp(-t/.03),.05)
        n+=1
    boing=lambda a,g=.3:(lambda t:add(fx,a,np.sin(2*np.pi*np.cumsum(190+110*np.sin(2*np.pi*14*t)*np.exp(-t*5)+90*t)/SR)*np.exp(-t/.2),g))(T(.7))
    squish=lambda a,g=.5:(lambda t:add(fx,a,low(nz(.25),14)*np.exp(-t/.05)*(1+np.sin(2*np.pi*60*t)),g*2))(T(.25))
    swish(.05,.6,.4);hit(.48,1);squish(.5);hit(A[1],.4);[boing(A[2]+i*.16,.12) for i in range(5)];hit(A[3],.8);slide(A[3],.8,900,2300,.1);swish(A[4]-.1,.3);[swish(A[i]-.1,.3) for i in(5,7,9,13,18,19,22,24,28)];hit(A[6],.8)
    slide(A[8]+.2,1.1,620,300,.15);[tick(A[10]+i*.28,.3,900) for i in range(4)];tick(A[11]+.05,.3,500);[tick(A[11]+.4+i*.12,.12,3800) for i in range(4)];hit(A[12],1.2);boing(A[13]+.3,.2);slide(A[14]+.2,1.6,500,160,.12);hit(A[15]+.35,1);squish(A[15]+.36);[tick(A[15]+.1+i*.05,.12,1200+i*50) for i in range(18)];hit(A[16],.6);boing(A[17],.45);bell(A[17]+.2,.2,(1046,1318,1568));[boing(A[20]+i*.4,.35) for i in range(3)];squish(A[21]+.2);swish(A[21],.7,1.);tick(A[22]+.65,.5,700);hit(A[23],.6)
    [tick(A[24]+.1+i*.1,.14,2600) for i in range(9)];bell(A[25]+.1,.3,(1318,1760));slide(A[26],.5,330,190,.25);hit(A[27],.5);bell(A[28]+.1,.2,(1568,2093,2637));hit(A[29],1.1);slide(A[30],.8,1500,600,.12);[tick(A[31]+i*.09,.4,260+90*(i%2)) for i in range(10)];swish(A[31]+.2,.8,.7)
if D!='m5-roach':fx=fx+verb(fx,1.2,.3,5)*.25;mu=mu+verb(mu,1.8,.55,6)*.45
e=np.sqrt(low(v*v,2400));d=1-dk*np.clip(e/.07,0,1);d=low(d,7200);mu*=rm(v)*mg/rm(mu);fx*=rm(v)*fg/rm(fx)
z=[float(a) for a in os.environ.get('SOFT','').split(',') if a]
for i in z:
    q_=np.ones(N);q_[int((A[int(i)]-.05)*SR):int(A[int(i)+1]*SR)]=.35;q_=low(q_,3000);mu*=q_;fx*=q_
fade=np.ones(N);k=int(.18*SR);fade[-k:]=np.linspace(1,0,k);y=np.tanh((v+(mu+fx)*d)*1.15)*fade;p=S+D;y.astype(np.float32).tofile(p+'.f32')
L=['-f','f32le','-ar','48000','-ac','1','-i',p+'.f32'];F=f'loudnorm=I={LU}:TP=-1.5:LRA=9'
o=subprocess.run(['ffmpeg','-hide_banner',*L,'-af',F+':print_format=json','-f','null','-'],capture_output=True,text=True).stderr;q=json.loads(o[o.rindex('{'):])
subprocess.run(['ffmpeg','-v','error','-y',*L,'-af',F+f":measured_I={q['input_i']}:measured_TP={q['input_tp']}:measured_LRA={q['input_lra']}:measured_thresh={q['input_thresh']}:offset={q['target_offset']}:linear=true",'-ar','48000','-ac','2',p+'.wav'],check=True)
print(D,'voice/music dB',round(20*np.log10(rm(v)/rm(mu*d)),1),'voice/fx',round(20*np.log10(rm(v)/rm(fx*d)),1))
