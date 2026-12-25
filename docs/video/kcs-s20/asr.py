# asr.py N ... : listens to the finished files and compares with the script (share of matching letters)
import sys,json,re,subprocess,numpy as np,difflib
from faster_whisper import WhisperModel
m=WhisperModel('medium',device='cpu',compute_type='int8',cpu_threads=2);X=json.load(open('lines.json'))
c=lambda s:re.sub(r'[^ก-๙0-9a-z]','',s.lower())
for n in sys.argv[1:]:
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'out/kcs-s20-ep{int(n):02d}.mp4','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    L=X[n];tl=json.load(open(f'tl/{n}.json'))['tl'];R=[]
    for l,o in zip(L,tl):
        t=''.join(s.text for s in m.transcribe(a[int(max(0,o['a']-.15)*16000):int((o['b']+.25)*16000)],language='th',beam_size=1,without_timestamps=True,condition_on_previous_text=False)[0])
        R.append((difflib.SequenceMatcher(None,c(l['x']),c(t),autojunk=False).ratio()*100,l['x'],t))
    print(f'EP{n} lines {len(R)} mean {sum(r[0] for r in R)/len(R):.0f}% lowest {min(r[0] for r in R):.0f}%',flush=True)
    for r in R:
        if r[0]<70:print(f'   {r[0]:.0f}% | {r[1]} | {r[2]}',flush=True)
