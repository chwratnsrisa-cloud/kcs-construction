import json,subprocess,difflib,re,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('medium',device='cpu',compute_type='int8',cpu_threads=4);L=json.load(open('lines.json'))
for i,l in enumerate(L):
    a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f'vo/{i:02d}.mp3','-ac','1','-ar','16000','-f','s16le','-']),np.int16).astype('float32')/32768
    e=np.sqrt(np.convolve(a*a,np.ones(320)/320,'same'))[::160];v=e>e.max()*.05
    t=[];s=None
    for k,x in enumerate(np.append(v,False)):
        if x and s is None:s=k
        if not x and s is not None:t.append([s,k]);s=None
    g=[t[0]]
    for x in t[1:]:
        if x[0]-g[-1][1]<11:g[-1][1]=x[1]
        else:g.append(x)
    s,_=m.transcribe(a,language='th',beam_size=1);h=''.join(x.text for x in s)
    n=lambda z:re.sub(r'[\s!?.,]','',z);print(i,round(len(a)/16000,2),round(100*difflib.SequenceMatcher(None,n(l),n(h)).ratio()),[(x/100,y/100) for x,y in g if y-x>5],h,flush=True)
