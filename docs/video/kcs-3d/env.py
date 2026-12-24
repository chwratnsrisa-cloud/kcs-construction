# places the voice lines on the clip timeline and writes the 60 fps loudness curve that drives the mouth
import subprocess,numpy as np,json
SR=48000;x=np.frombuffer(subprocess.run('ffmpeg -v error -i aud/vo-all.mp3 -ar 48000 -ac 1 -f f32le -'.split(),capture_output=True).stdout,np.float32)
src=[(0,1.2278),(1.2278,3.7094),(4.9371,3.0041)];at=[.30,1.35,5.42];END=8.7
v=np.zeros(int(END*SR),np.float32)
for (a,d),t in zip(src,at):
    s=x[int(a*SR):int((a+d)*SR)].copy();n=240;s[:n]*=np.linspace(0,1,n);s[-n:]*=np.linspace(1,0,n);i=int(t*SR);s=s[:len(v)-i];v[i:i+len(s)]+=s
v.tofile('/tmp/claude-0/s/186562664521/scratchpad/vo_s.f32')
e=[]
for f in range(int(END*60)+2):
    c=int(f/60*SR);w=v[max(0,c-700):c+700];e.append(float(np.sqrt(np.mean(w**2))) if len(w) else 0)
e=np.array(e);e=np.clip(e/np.percentile(e[e>.01],88),0,1)**.8;e[e<.09]=0
s=np.copy(e)
for i in range(1,len(e)):s[i]=e[i]*.7+s[i-1]*.3
json.dump([round(float(a),3) for a in s],open('env.json','w'))
