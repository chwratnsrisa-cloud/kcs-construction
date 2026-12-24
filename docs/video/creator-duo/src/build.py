# Build the mixed clip timeline: creator footage segments + animated Wawa/Tun segments.
import json,subprocess,os
FPS=30
SRC='/root/.claude/uploads/555236dc-1701-5cae-8774-83e43b63c52c/1d7b0224-b450840340094e4a8b30693f76cf92df.mp4'
LD=json.load(open('ldur.json'))
CAPS=json.load(open('../kv1/tl.json'))['caps']        # creator captions in source time
# AI line texts (tags removed), chunked with |
AIT=['เดี๋ยวนะ! ชิวได้ไงอะพี่?|หุ้นขึ้นก็*กลัวตก*|หุ้นลงก็*กลัวติดดอย!*',
     'ก็เพราะเขา*มีแผน*ไง|*ไม้ช้อน!*|แบ่งงบเป็น *5 ไม้*|ไม่ทุ่มทีเดียว',
     'แต่ก่อนจะช้อน...|ต้องดูก่อนว่า|บริษัท*แข็งแรง*ไหม',
     'แอปมีให้ดูด้วย!|*สุขภาพบริษัท*|*ข่าวล่าสุด* ครบเลย!',
     'แต่จำไว้นะ...|ไม้ช้อนช่วย*วางแผน*|*ไม่ได้ทายราคา*',
     'แล้วถ้า*ไม่รู้เรื่องการเงิน*เลยล่ะ?',
     'อยากได้แอปนี้|คอมเมนต์คำว่า *ออม!*',
     'ข้อมูลเพื่อการศึกษานะครับ|ไม่ใช่คำแนะนำการลงทุน']
SPK=['W','T','T','W','T','W','W','T']
# segments: ('his',[[a,b],...],label) or ('ai',[line idx...],kind)
SEG=[('his',[[0.0,7.7]],'hook'),('his',[[7.7,11.7]],'app'),
     ('ai',[0,1],'spoon'),
     ('his',[[49.6,55.7],[57.6,72.6]],'ladder'),
     ('ai',[2,3,4],'health'),
     ('his',[[131.4,136.0],[137.4,144.7]],'money'),
     ('ai',[5],'ask'),
     ('his',[[155.75,164.6]],'game'),('his',[[165.4,171.3]],'cta'),
     ('ai',[6,7],'end')]
GAP=0.25
t=0;shots=[];caps=[];audio=[];cuts=[];frames=[]
for kind,items,lab in SEG:
    st=t
    if kind=='his':
        for a,b in items:
            cuts.append(t)
            shots.append(dict(k='his',t0=t,t1=t+(b-a),src0=a,lab=lab))
            audio.append(dict(k='his',at=t,a=a,b=b))
            for c0,c1,s in CAPS:
                if min(c1,b)-max(c0,a)>0.35 and s:
                    caps.append([t+max(c0,a)-a,t+min(c1,b)-a,s,'P'])
            t+=b-a
    else:
        lines=[]
        for i in items:
            d=LD[i];audio.append(dict(k='ai',at=t,f=f'L{i}.wav'))
            ch=AIT[i].split('|');w=[len(c.replace('*','')) for c in ch];tot=sum(w);x=t
            for c,ww in zip(ch,w):
                dd=d*ww/tot;caps.append([x,x+dd,c,SPK[i]]);x+=dd
            lines.append(dict(i=i,t0=t,t1=t+d,spk=SPK[i]));t+=d+GAP
        shots.append(dict(k='ai',t0=st,t1=t,lab=lab,lines=lines));cuts.append(st)
TOTAL=round(t,3)
json.dump(dict(fps=FPS,total=TOTAL,shots=shots,caps=caps,audio=audio,cuts=cuts),open('tl.json','w'),ensure_ascii=False,indent=0)
print('total',TOTAL)
for s in shots: print(s['k'],s['lab'],round(s['t0'],2),round(s['t1'],2))
# extract creator frames (flipped, 1080x1920) named by output frame index
if not os.path.exists('fr'):
    os.makedirs('fr')
    for s in shots:
        if s['k']!='his':continue
        f0=round(s['t0']*FPS);n=round((s['t1']-s['t0'])*FPS)
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(s['src0']),'-i',SRC,'-frames:v',str(n),'-vf',f'hflip,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,fps={FPS}',
                        '-q:v','3','-start_number',str(f0),'fr/%05d.jpg'],check=True)
    print('frames',len(os.listdir('fr')))
