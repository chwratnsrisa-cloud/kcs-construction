# Builds the Wawa <-> พี่ทุน dialogue: cut each speaker's take into lines, alternate, no clipping.
import numpy as np,wave,subprocess,json
SR=44100
def rd(f):
  w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
def wr(f,x):
  with wave.open(f,'wb') as o:o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes())
W=rd('aud/w.wav');B=rd('aud/b.wav')
wl=[(0,6.10),(7.06,11.40),(12.31,13.63),(14.52,15.32),(16.11,17.41),(18.14,21.64),(22.30,25.76)]
bl=[(0,2.51),(3.96,6.57),(7.57,14.10),(14.55,17.16),(18.06,22.49),(22.97,27.73),(28.20,29.60)]
TXT={'w':["หนี้บัตร หนี้สินเชื่อ จ่ายขั้นต่ำทุกเดือน... เมื่อไรจะหมดเนี่ย?","งั้นวาวาใส่หนี้ทีละก้อนนะ ยอดค้าง ดอกเบี้ย ค่างวด","แล้วหนักไหมพี่?","แล้วหมดเมื่อไร?","ถ้าโปะก้อนเล็กก่อนล่ะ?","ค่างวด แอปหักจากกระปุกให้เอง จ่ายแล้วกดบันทึก!","อยากรู้ว่าหนี้หมดเมื่อไร คอมเมนต์คำว่า ออม!"],
 'b':["ใจเย็นวาวา พี่ทุนช่วยคิดเอง!","แอปเรียงให้แล้ว ก้อนดอกสูง โปะก่อน","หนี้รวมแปดหมื่นแปดพัน ขั้นต่ำเดือนละห้าพันห้าร้อยสี่สิบ เทียบรายได้ 28% ยังไหว","จ่ายแบบนี้ 1 ปี 7 เดือน หนี้หมด!","จ่ายดอกเพิ่ม 994 บาท แต่เห็นหนี้หายเร็วกว่า เลือกได้เลย","ตัวเลขคิดจากที่เรากรอก ไม่ได้ดึงจากธนาคาร และแอปไม่ได้จ่ายหนี้แทนนะ","เดี๋ยวพวกเราส่งลิงก์ให้!"]}
TEMPO=1.08;GAP=0.16;WGAIN=10**(5.1/20)
def cut(x,a,b):
  s=x[int(max(0,a-0.04)*SR):int((b+0.06)*SR)];open('t.raw','wb').write(s.astype(np.float32).tobytes())
  return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar','44100','-ac','1','-i','t.raw','-af',f'atempo={TEMPO}','-f','f32le','-'],capture_output=True).stdout,np.float32)
order=[x for i in range(7) for x in (('w',i),('b',i))]
t=0.15;trk={'w':np.zeros(60*SR,np.float32),'b':np.zeros(60*SR,np.float32)};lines=[]
for sp,i in order:
  seg=cut(W if sp=='w' else B,*(wl if sp=='w' else bl)[i]);trk[sp][int(t*SR):int(t*SR)+len(seg)]+=seg
  lines.append(dict(sp=sp,i=i,t0=round(t,2),t1=round(t+len(seg)/SR,2),txt=TXT[sp][i]));t+=len(seg)/SR+GAP
END=round(t+2.4,1)
w=trk['w'][:int(END*SR)]*WGAIN;b=trk['b'][:int(END*SR)];k=0.95/max(np.max(np.abs(w+b)),1e-9);w*=k;b*=k
wr('vo_w.wav',w);wr('vo_b.wav',b);wr('vo.wav',w+b)
json.dump(dict(total=END,lines=lines),open('lines.json','w'),ensure_ascii=False,indent=0)
print('total',END,'scale %.2f peak %.3f'%(k,np.max(np.abs(w+b))))
