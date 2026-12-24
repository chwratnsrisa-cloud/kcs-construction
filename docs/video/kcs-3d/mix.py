# sound for the scene 1-2 sample: voice + effects synthesised here, ducked under the voice, loudnorm
import numpy as np,subprocess
S='/tmp/claude-0/s/186562664521/scratchpad/';SR=48000;v=np.fromfile(S+'vo_s.f32',np.float32);N=len(v);fx=np.zeros(N);rg=np.random.default_rng(5)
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
for i in range(5):add(.02+i*.172,step(),.36)
add(0,whoosh(.5,300,2600),.16);add(.74,skid(),.42);add(1.05,whoosh(.26),.26);add(1.21,thump(.25,120,60,.05),.34)
add(2.42,whoosh(.26,300,3000),.14);add(2.62,pop(),.26);add(3.72,step(),.2);add(3.86,pop(620),.20)
add(4.86,boing(),.17);add(4.92,whoosh(.42,300,4200),.26);add(5.42,thump(.6,96,38,.13),.85);add(5.42,lp(nz(.5),900.)*np.exp(-T(.5)/.09),1.1)
for k,q in enumerate([.0,.18,.26,.38,.5,.6,.68,.74,.8,.88,1.0,1.06]):add(5.44+q+.42,clack(),.20 if k%2 else .26)
add(5.44+1.15+.44,thump(.4,110,50,.09),.42);add(6.03,pop(900),.12);add(7.34,whoosh(.3,300,3200),.18);add(7.66,ding(),.20)
fx=np.tanh(fx)*.72;fx.astype(np.float32).tofile(S+'fx.f32')
r=subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','1','-i',S+'vo_s.f32','-f','f32le','-ar','48000','-ac','1','-i',S+'fx.f32','-filter_complex','[0]acompressor=threshold=0.12:ratio=2.5:attack=6:release=120,asplit[a][k];[1][k]sidechaincompress=threshold=0.04:ratio=6:attack=4:release=220[f];[a][f]amix=normalize=0:weights=1 0.62,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,pan=stereo|c0=0.708*c0|c1=0.708*c0','-c:a','pcm_s16le',S+'mix.wav']);print('mix',r.returncode)
