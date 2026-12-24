# sound for the 46 s ad: voice + effects synthesised here, ducked under the voice, loudnorm
import numpy as np,subprocess
S='/tmp/claude-0/s/186562664521/scratchpad/ad/';SR=48000;v=np.fromfile(S+'vo.f32',np.float32);N=len(v);fx=np.zeros(N);rg=np.random.default_rng(5)
def add(t,s,g):
    i=int(t*SR);s=s[:max(0,N-i)];fx[i:i+len(s)]+=s*g
T=lambda d:np.arange(int(d*SR))/SR
def lp(x,fc):
    fc=np.broadcast_to(fc,x.shape);a=1-np.exp(-2*np.pi*fc/SR);y=np.zeros_like(x);p=0.
    for i in range(len(x)):p+=a[i]*(x[i]-p);y[i]=p
    return y
nz=lambda d:rg.standard_normal(int(d*SR))
def whoosh(d=.38,a=350,b=5200):
    t=T(d);n=lp(nz(d),a+(b-a)*np.sin(np.pi*t/d)**2);n-=lp(n,200.);n*=np.sin(np.pi*t/d)**1.5;return n/abs(n).max()
def thump(d=.4,a=92,b=42,k=.085):
    t=T(d);f=b+(a-b)*np.exp(-t/.05);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/k)
def step():
    t=T(.11);return thump(.11,150,70,.028)*.8+lp(nz(.11),1800.)*np.exp(-t/.016)*1.3
def skid():
    d=.52;t=T(d);n=lp(nz(d),3200.);n-=lp(n,700.);e=np.minimum(1,t/.03)*(1-t/d)**1.2;return n/abs(n).max()*e*(1+.35*np.sin(2*np.pi*38*t))
def pop(f=760):
    t=T(.12);return np.sin(2*np.pi*f*t*(1+t*2))*np.exp(-t/.032)
def boing():
    t=T(.4);return np.sin(2*np.pi*np.cumsum(220+520*(t/.4)**.7)/SR)*np.exp(-t/.14)
def clack():
    t=T(.13);return thump(.13,210,120,.03)*.7+lp(nz(.13),3500.)*np.exp(-t/.012)
def ding():
    t=T(.7);return (np.sin(2*np.pi*1320*t)+.5*np.sin(2*np.pi*1980*t))*np.exp(-t/.18)*.6
def shut():
    t=T(.09);return lp(nz(.09),4200.)*np.exp(-t/.010)
def riser(d=.5):
    t=T(d);return whoosh(d,250,3600)*(t/d)
def coin():
    t=T(.8);return (np.sin(2*np.pi*1046*t)+.6*np.sin(2*np.pi*1568*t)+.3*np.sin(2*np.pi*2637*t))*np.exp(-t/.16)*.5
LD=.24;SL=.56
add(.0,whoosh(.5,300,1600),.10);add(.6,thump(.5,96,38,.12),.75);add(.6,shut(),.4);add(1.28,whoosh(.24),.2);add(1.44,thump(.7,90,34,.16),.95);add(3.2,whoosh(.3,300,2600),.12);add(4.55,whoosh(.25,300,3000),.14)
add(5.36,shut(),.34)
for t in [6.4,7.32,8.56]:add(t-.05,whoosh(.32,320,4600),.26);add(t+.12,thump(.22,130,60,.05),.3)
for i in range(22):add(6.3+i*.085+.16,pop(900+i*35),.05)
add(9.98,thump(.5,86,36,.12),.6);add(10.55,riser(.5),.22)
add(11.05,thump(.6,96,38,.13),.8);add(11.05,lp(nz(.5),900.)*np.exp(-T(.5)/.09),.9)
for i,l in enumerate([11.1,11.32,11.54]):add(l+LD,thump(.3,150-i*14,58,.07),.5);add(l+LD,clack(),.3)
add(11.95,ding(),.2)
for i,t in enumerate([12.64,13.24,13.84]):add(t,whoosh(.22,400,4200),.17);add(t+.08,pop(560+i*140),.16)
for t in [13.5,13.74]:add(t,clack(),.32)
d=0
while d<4:add(14.42+d/1.92,step(),.2);d+=SL
add(16.48,whoosh(.36,300,4600),.28)
for i in range(12):add(16.95+i*.075,clack(),.17 if i%2 else .24)
add(17.86,thump(.4,110,46,.1),.6);add(17.9,ding(),.24);add(18.58,whoosh(.24),.16);add(18.72,thump(.4,96,42,.1),.6)
add(19.36,whoosh(.34,350,5200),.3);add(19.62,shut(),.42);add(20.44,whoosh(.32,350,5200),.28);add(20.68,shut(),.42)
add(21.7,whoosh(.35,250,2200),.2);add(22.75,shut(),.2);add(22.8,pop(620),.2);add(23.05,coin(),.18);add(24.05,whoosh(.25,300,2600),.13);add(24.2,shut(),.2);add(25.66,coin(),.16)
add(26.56,whoosh(.36,300,4200),.24)
for i,h in enumerate([26.95,27.55,28.15,28.8]):add(h,pop(520+i*130),.24);add(h+.42,thump(.25,130+i*12,60,.06),.36);add(h+.5,clack(),.18)
add(29.2,ding(),.16);add(29.55,whoosh(.3,300,3600),.22)
for i in range(18):add(29.98+i*.11,shut(),.15)
add(31.95,ding(),.24);add(32.1,riser(.3),.24)
for t in [32.42,32.6,32.78]:add(t,thump(.2,150,70,.05),.3);add(t,pop(700),.15)
add(33.56,whoosh(.34,300,4200),.24);add(33.95,whoosh(.85,250,2400),.17);add(34.75,ding(),.12)
add(35.7,boing(),.12);add(36.06,thump(.6,96,38,.13),.95);add(36.06,lp(nz(.4),1100.)*np.exp(-T(.4)/.06),.8);add(36.2,ding(),.18)
add(37.68,whoosh(.34,300,4200),.24);add(38.2,thump(.3,110,50,.08),.4);add(39.35,pop(620),.12)
add(40.72,whoosh(.36,300,4600),.26);add(41.2,thump(.7,92,36,.15),.9);add(41.2,lp(nz(.5),900.)*np.exp(-T(.5)/.09),.9);add(41.62,ding(),.22);add(42.08,whoosh(.3,300,3000),.18);add(42.3,pop(640),.16);add(45.0,coin(),.16);add(45.32,thump(.6,84,38,.16),.55);add(45.35,ding(),.2)
for t in [12.62,13.24,13.84,14.52,15.72,16.66,17.22,32.36]:add(t,shut(),.36)
for t in [16.66,17.22]:add(t,thump(.25,130,60,.06),.4)
fx=np.tanh(fx)*.72;fx.astype(np.float32).tofile(S+'fx.f32')
r=subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','1','-i',S+'vo.f32','-f','f32le','-ar','48000','-ac','1','-i',S+'fx.f32','-filter_complex','[0]acompressor=threshold=0.12:ratio=2.5:attack=6:release=120,asplit[a][k];[1][k]sidechaincompress=threshold=0.04:ratio=6:attack=4:release=220[f];[a][f]amix=normalize=0:weights=1 0.62,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,pan=stereo|c0=0.708*c0|c1=0.708*c0','-c:a','pcm_s16le',S+'mix.wav']);print('mix',r.returncode)
