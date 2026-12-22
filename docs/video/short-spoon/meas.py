import os,re,subprocess,wave,numpy as np,sys
src=open('mix4.py').read()
ns={}
# reuse filter strings from mix4 without running ffmpeg
code=src.split("subprocess.run(['ffmpeg'")[0]
code=code.replace("open('sfx.wav','wb')","open('/dev/null','wb')") 
exec(code,ns)
fc=ns['fc'].split('[2:a]')[0]+"[v1][wet]amix=inputs=2:normalize=0[vv]"
subprocess.run(['ffmpeg','-y','-v','error','-i','vo.wav','-i','aud/pocket.wav','-filter_complex',fc,'-map','[vv]','-ac','1','st_v.wav','-map','[md]','-ac','1','st_m.wav'],check=True)
def rd(f):
  w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768,w.getframerate()
v,sr=rd('st_v.wav');m,_=rd('st_m.wav');n=min(len(v),len(m));win=2048;fq=np.fft.rfftfreq(win,1/sr)
B=[(80,300),(300,1000),(1000,4000),(4000,10000)];acc={b:[0,0] for b in B};tot=[0,0];gaps=[]
for i in range(0,n-win,win):
  sv=v[i:i+win];r=np.sqrt(np.mean(sv**2))
  if r<0.03:continue
  rm=np.sqrt(np.mean(m[i:i+win]**2));gaps.append(20*np.log10(r/(rm+1e-9)))
  V=np.abs(np.fft.rfft(sv*np.hanning(win)))**2;M=np.abs(np.fft.rfft(m[i:i+win]*np.hanning(win)))**2
  for b in B:k=(fq>=b[0])&(fq<b[1]);acc[b][0]+=V[k].sum();acc[b][1]+=M[k].sum()
print('MV',ns['MV'],'overall voice-over-music median %.1f dB, worst10%% %.1f'%(np.median(gaps),np.percentile(gaps,10)),' bands:',' '.join('%d-%d:%+.1f'%(b[0],b[1],10*np.log10(acc[b][0]/acc[b][1])) for b in B))
# music level in voice gaps (energy between sentences)
fr=int(.2*sr);mg=[20*np.log10(np.sqrt(np.mean(m[i:i+fr]**2))+1e-9) for i in range(0,n-fr,fr) if np.sqrt(np.mean(v[i:i+fr]**2))<0.01]
print('music in gaps median %.1f dBFS vs voice speech median %.1f dBFS'%(np.median(mg),20*np.log10(np.median([np.sqrt(np.mean(v[i:i+fr]**2)) for i in range(0,n-fr,fr) if np.sqrt(np.mean(v[i:i+fr]**2))>0.03]))))
