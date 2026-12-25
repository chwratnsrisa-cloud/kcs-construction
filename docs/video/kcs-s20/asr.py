# asr.py N ... : listens to the finished files and compares with the script (share of matching letters)
import sys,json,re,subprocess,numpy as np,difflib
from faster_whisper import WhisperModel
m=WhisperModel('medium',device='cpu',compute_type='int8',cpu_threads=2);X=json.load(open('lines.json'))
c=lambda s:re.sub(r'[^ก-๙0-9a-z]','',s.lower())
for n in sys.argv[1:]:
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'out/kcs-s20-ep{int(n):02d}.mp4','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    t=''.join(s.text for s in m.transcribe(a,language='th',beam_size=1,without_timestamps=True,condition_on_previous_text=False,vad_filter=True)[0])
    r=X[n];w=''.join(re.sub(r'\[.*?\]|\{\{.*?\}\}','',x if isinstance(x,str) else x.get('text',x.get('x',''))) for x in (r if isinstance(r,list) else r.values()))
    q=difflib.SequenceMatcher(None,c(w),c(t),autojunk=False);print(f'EP{n} match {q.ratio()*100:.0f}% script {len(c(w))} heard {len(c(t))}',flush=True)
