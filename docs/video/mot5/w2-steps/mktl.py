# phrase starts read from the voice waveform (the panting made automatic timing loop)
import json,subprocess,os,numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)));C=json.load(open('conf.json'))
A=[0,2.28,3.48, 4.72,6.93, 8.32, 10.22,11.02, 12.17, 13.36,14.53, 15.68,16.92, 18.2,19.06, 20.52, 21.5, 23.7,24.5, 25.73, 26.97, 28.08,29.08, 31.4,32.62, 33.76,35.08,36.12];V={0:1.3,3:5.93,5:8.45}
Q=[dict(l=i,w=C['who'][i],s=z.split('|')[0],t=z.split('|')[1].replace('...','…')) for i,p in enumerate(C['P']) for z in p.split('/')];assert len(Q)==len(A)
for i,q in enumerate(Q):
    q['a']=A[i];q['z']=A[i+1] if i+1<len(A) else 38.8
    if i in V:q['v']=V[i]
N=int(38.8*30);v=np.frombuffer(subprocess.check_output('ffmpeg -v error -i vo.mp3 -ac 1 -ar 48000 -f f32le -'.split()),np.float32);v=np.concatenate([v,np.zeros(48000*3)])
am=np.array([np.sqrt((v[f*1600:f*1600+1600]**2).mean()) for f in range(N)]);am=np.clip(am/np.percentile(am,92),0,1)
json.dump(dict(N=N,q=Q,amp=[round(float(x),2) for x in am]),open('tl.json','w'),ensure_ascii=False)
