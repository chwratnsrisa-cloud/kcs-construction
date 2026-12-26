# does each on-screen phrase match what is heard while it is on screen?  python3 sync.py <file> [part parts]
import sys,json,re,subprocess,difflib,numpy as np
from faster_whisper import WhisperModel
import os;os.chdir(sys.argv.pop(1));f=sys.argv[1];p,n=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>2 else (0,1)
m=WhisperModel('medium',device='cpu',compute_type='int8',cpu_threads=2);Q=json.load(open('tl.json'))['q']
a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-']),np.float32)
def c(s):
    for x,y in [('สามสิบ','30'),('สองพัน','2000'),('สามพัน','3000'),('ห้าร้อย','500'),('หกวัน','6วัน'),(',','')]:s=s.replace(x,y)
    return re.sub(r'[\s!?.…]','',s)
for i,q in enumerate(Q):
    if (i not in map(int,sys.argv[4].split(',')) if len(sys.argv)>4 else i%n!=p):continue
    x=a[int(max(0,q['a']-.06)*16000):int((q['z']+.06)*16000)];x=np.concatenate([np.zeros(4800,np.float32),x,np.zeros(4800,np.float32)])
    s,_=m.transcribe(x,language='th',beam_size=1,condition_on_previous_text=False);h=''.join(t.text for t in s);w=q['s']+q['t']
    print(f"{i:02d} {q['w']} {round(100*difflib.SequenceMatcher(None,c(w),c(h)).ratio()):3d}  จอ:{w}  เสียง:{h}",flush=True)
