# python3 mix.py ep01 WORKDIR : voice + effects synthesised here (list in epNN/sfx.py), ducked under the voice, loudnorm
import sys
import numpy as np,subprocess
S=sys.argv[2]+'/';SR=48000;v=np.fromfile(S+'vo.f32',np.float32);N=len(v);fx=np.zeros(N);rg=np.random.default_rng(5)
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
def fin(a): # the end card, the same in every episode
    add(a-.14,whoosh(.34,300,4600),.26);add(a+.38,thump(.55,96,38,.12),.75);add(a+1.35,whoosh(.3,300,3000),.2);add(a+1.52,thump(.3,110,50,.08),.35);add(a+2.1,pop(640),.2);add(a+2.5,coin(),.16)
    for i in range(3):add(a+.55+i*.28,clack(),.32);add(a+.55+i*.28,pop(900),.13)
def cut(*L):
    for a in L:add(a-.13,whoosh(.32,300,4200),.24)
def num(*L):
    for a in L:add(a,shut(),.3);add(a,pop(760),.22)
def water(a,d,g=.1):
    t=T(d);n=lp(nz(d),2600.);n-=lp(n,500.);add(a,n/abs(n).max()*np.minimum(1,np.minimum(t/.06,(d-t)/.08))*(1+.3*np.sin(2*np.pi*9*t)),g)
exec(open(sys.argv[1]+'/sfx.py').read())
fx=np.tanh(fx)*.72;fx.astype(np.float32).tofile(S+'fx.f32')
r=subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','1','-i',S+'vo.f32','-f','f32le','-ar','48000','-ac','1','-i',S+'fx.f32','-filter_complex','[0]acompressor=threshold=0.12:ratio=2.5:attack=6:release=120,asplit[a][k];[1][k]sidechaincompress=threshold=0.04:ratio=6:attack=4:release=220[f];[a][f]amix=normalize=0:weights=1 0.62,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,pan=stereo|c0=0.708*c0|c1=0.708*c0','-c:a','pcm_s16le',S+'mix.wav']);print('mix',r.returncode)
