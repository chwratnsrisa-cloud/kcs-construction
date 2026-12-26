# phrase starts read from the voice waveform and word timing
import json,subprocess,os,numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)));Q=json.load(open('phrases.json'));N=int(Q[-1]['z']*30)
v=np.frombuffer(subprocess.check_output('ffmpeg -v error -i vo.mp3 -ac 1 -ar 48000 -f f32le -'.split()),np.float32);v=np.concatenate([v,np.zeros(48000*4)])
am=np.array([np.sqrt((v[f*1600:f*1600+1600]**2).mean()) for f in range(N)]);am=np.clip(am/np.percentile(am,92),0,1)
json.dump(dict(N=N,q=Q,amp=[round(float(x),2) for x in am]),open('tl.json','w'),ensure_ascii=False)
