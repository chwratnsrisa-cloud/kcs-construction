# python3 mix.py ep01 WORKDIR : voice + effects synthesised here (list in epNN/sfx.py), ducked under the voice, loudnorm
import sys,json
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
J=json.load(open(f'tl/{sys.argv[1]}.shots.json'));Q=J['shots']
def alarm(a):
    for i in range(9):add(a+i*.075,pop(1750 if i%2 else 1500),.12)
for i,o in enumerate(Q):
    a,b,D=o['a'],o['b'],o['b']-o['a'];p=o.get('p','').split(':');n=p[0];new=o['k']=='w' and n and o['pa']==a
    if i and o['k']!='end':
        if i%3==0:add(a-.13,whoosh(.32,300,4200),.22)
        elif i%3==1:add(a-.02,shut(),.24)
        else:add(a-.1,whoosh(.24,500,3000),.15)
    for q in o['seg'][1:]:add(q[0]-.08,whoosh(.2,400,2600),.09)
    if o.get('fx')=='boom':add(a+.08,thump(.6,100,36,.14),.8);add(a+.09,shut(),.45)
    if o.get('fx')=='hit':add(a+.08,thump(.35,130,55,.07),.5);add(a+.08,clack(),.22)
    if o.get('t') and i>1:add(a+.06,pop(700),.14)
    if o['k']=='end':fin(a);continue
    if o['k']=='m':
        k,_,r=o['m'].partition(':');r=r.split('|')
        if k=='slam':add(a+.1,thump(.3,120,55,.07),.42);add(a+min(.62,D*.38)+.1,thump(.45,100,42,.1),.6)
        elif k=='num':num(a+.08);add(a+.1,thump(.25,140,60,.06),.35);add(a+.3,ding(),.14)
        elif k in('list','flow'):
            w=r if k=='flow' else r[1:]
            for x in range(len(w)):add(a+.18+x*min(1.5,(D-.6)/len(w))+.06,clack(),.3);add(a+.2+x*min(1.5,(D-.6)/len(w)),pop(820+x*70),.14)
        elif k=='vs':add(a+.1,thump(.3,120,55,.07),.4);add(a+D*.42,whoosh(.3,300,4200),.22);add(a+D*.42+.12,thump(.3,140,60,.07),.42)
        elif k=='math':[add(a+D*x+.06,clack(),.3) for x in(.02,.3)];add(a+D*.56,ding(),.24)
        elif k=='timer':[add(a+x*(D-.1)/10,pop(1900),.12) for x in range(10)]
        elif k=='quiz':[add(a+min(1.1,D*.3)+x*min(.9,D*.22)+.05,clack(),.28) for x in(0,1)]
        elif k=='quizans':[add(a+D*x/3,pop(1500),.22) for x in(0,1,2)];add(b,ding(),.32)
        elif k=='src':add(a+.5,shut(),.25)
    if o['k']=='s':
        if o.get('mk'):add(a+.75,pop(980),.18);add(a+.76,shut(),.14)
        if o.get('tap') and not o['s'].startswith('calc:'):add(a+min(.75,D*.45)+.1,clack(),.34);add(a+min(.75,D*.45)+.14,pop(1150),.2)
        if o['s'].startswith('calc:'):
            L=max(.35,min(2.2,D*.62));[add(a+.35+x*L/9,pop(1900),.07) for x in range(10)];add(a+.35+L,ding(),.16)
    if new:
        if n in('cash','piggy','stairs'):[add(a+.2+x*.22,coin(),.11) for x in range(3)]
        if n=='wings':[add(a+.1+x*.3,whoosh(.22,700,3000),.12) for x in range(3)]
        if n=='domino':[add(a+.02+x*.1,clack(),.3) for x in range(6)]
        if n=='clock':alarm(a+.12)
        if n=='phonecall':alarm(a+.2);alarm(a+1.2)
        if n in('flood','indoorrain','tap','slopefloor','gutter') or o['p'] in('bucket:pour','slab:water','cup'):water(a+.05,max(.4,min(D,3.2)),.07)
        if n=='camera':add(a+.55,shut(),.5);add(a+.6,clack(),.2)
        if n=='calendar':[add(a+.2+x*.12,shut(),.13) for x in range(8)]
        if n in('doors','door'):add(a+.3,clack(),.3)
        if n in('question','bubbles','thoughts'):add(a+.1,boing(),.12)
        if n in('trophy','key'):add(a+.35,ding(),.3)
        if n in('column','crackwall','doorcrack','ripkitchen'):add(a+.3,skid(),.14)
        if n=='hourglass':add(a+.1,boing(),.1)
        if n=='buzzer':add(a+.2,boing(),.2)
        if n=='toolbox':[add(a+.5+x*.15,pop(800+x*120),.18) for x in range(3)]
fx=np.tanh(fx)*.72;fx.astype(np.float32).tofile(S+'fx.f32')
r=subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','1','-i',S+'vo.f32','-f','f32le','-ar','48000','-ac','1','-i',S+'fx.f32','-filter_complex','[0]acompressor=threshold=0.12:ratio=2.5:attack=6:release=120,asplit[a][k];[1][k]sidechaincompress=threshold=0.04:ratio=6:attack=4:release=220[f];[a][f]amix=normalize=0:weights=1 0.62,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,pan=stereo|c0=0.708*c0|c1=0.708*c0','-c:a','pcm_s16le',S+'mix.wav']);print('mix',r.returncode)
