# voice + synthesised effects, ducked under the voice, no music
import json,re,subprocess,numpy as np
S='/tmp/claude-0/s/186562664521/scratchpad/';src=open('../kcs-s20/mix.py').read();J=json.load(open('tl.json'));Q=J['q']
SR=48000;v=np.fromfile(S+'rj_vo.f32',np.float32);N=len(v);fx=np.zeros(N);rg=np.random.default_rng(5)
exec(src[src.index('def add('):src.index('J=json.load')])
A=[q['a'] for q in Q]
def boom(a,g=.8):add(a,thump(.6,100,36,.14),g);add(a,shut(),.35)
def buzz(a,d=.35):t=T(d);add(a,np.sign(np.sin(2*np.pi*120*t))*np.exp(-t/.12),.12)
def zap(a):t=T(.3);add(a,lp(nz(.3),6000.)*np.exp(-t/.07)*(np.sin(2*np.pi*50*t)>0),.3)
def up(a,n):add(a,pop(520+n*110),.42);add(a+.09,ding(),.2)
for i,a in enumerate(A):
    if i and i not in(8,9,31,35,40):add(a-.13,whoosh(.3,300,4200),.2 if i%2 else .14)
boom(.02);[add(.35+k*.5,pop(1500),.15) for k in range(3)]
[add(A[1]+.06+k*.157,step(),.2) for k in range(5)];boom(A[2],.5)
for i in(5,6,7):add(A[i]+.22,thump(.3,130,55,.07),.6);add(A[i]+.22,clack(),.25)
for i in(8,9):add(A[i],pop(640),.25)
boom(A[10]);[add(A[11]+k*.35,pop(1300 if k%2 else 1650),.16) for k in range(4)]
t=T(.6);add(A[12],np.sin(2*np.pi*np.cumsum(600*np.exp(-t*3)+60)/SR)*np.exp(-t/.2),.35);add(A[13]+.05,ding(),.2)
add(A[14]+.42,clack(),.5);zap(A[14]+.42);add(A[14]+.6,riser(.6),.18)
boom(A[15]+.2,.7);boom(A[17],.7);boom(A[18],.6);add(A[19]+.45,whoosh(.22,700,6000),.4);add(A[20]+.1,boing(),.18)
add(A[21]+.3,clack(),.5);add(A[22]+.1,coin(),.2);buzz(A[22]+.62)
up(A[23]+.45,0)
for n,i in enumerate((25,27,29)):up(A[i]+.03,n+1)
[add(A[26]+k*.39,step(),.22) for k in range(5)];add(A[28]+1.0,coin(),.4)
[add(A[30]+k*.25,pop(520+k*130),.34) for k in range(5)];boom(A[31],.7);add(A[31]+.05,coin(),.25)
add(A[34]+.1,boing(),.12);add(A[34]+.25,pop(800),.25);add(A[35]+.25,ding(),.2);add(A[37]+.3,clack(),.25);boom(A[40],.35);[add(J['N']/30-.95+k*.33,pop(1500),.12) for k in range(2)]
e=np.sqrt(np.convolve(v*v,np.ones(2400)/2400,'same'));d=1-.55*np.clip(e/.08,0,1);d=np.convolve(d,np.ones(4800)/4800,'same')
y=np.tanh((v*1.6+fx*d*.5)*1.1);y.astype(np.float32).tofile(S+'rj.f32')
L=['-f','f32le','-ar','48000','-ac','1','-i',S+'rj.f32'];F='loudnorm=I=-14.5:TP=-1.5:LRA=7'
o=subprocess.run(['ffmpeg','-hide_banner',*L,'-af',F+':print_format=json','-f','null','-'],capture_output=True,text=True).stderr;m=json.loads(o[o.rindex('{'):])
subprocess.run(['ffmpeg','-v','error','-y',*L,'-af',F+f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true",'-ar','48000','-ac','2',S+'rj.wav'],check=True)
r=np.sqrt((v**2).mean())/np.sqrt((fx*d*.5)**2).mean() if 0 else 0;print(m['input_i'])
