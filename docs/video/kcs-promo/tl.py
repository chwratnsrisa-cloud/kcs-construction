# Timeline for the K.C.S app promo: voice lines -> subtitle chunks, shots, sfx cue times.
import json
OFF=0.15; FPS=30; TOTAL=40.6
env=json.load(open('env.json'))
# line start/duration from the vidIQ voiceover result (seconds in vo.wav)
L=[(0,3.631),(3.631,3.971),(7.602,3.553),(11.154,2.429),(13.584,3.631),(17.215,3.553),
   (20.767,2.586),(23.353,3.004),(26.358,2.508),(28.865,3.971),(32.836,4.911)]
# subtitle chunks per line; *x* = accent word (one accent colour for the whole clip)
C=[["จะสร้างบ้าน","ทั้งที…","กลัว *โดนทิ้งงาน*","ไหมครับ?"],
   ["สวัสดีครับ","ผม *น้องเค*","จาก *K.C.S*","ช่างก่อสร้าง"],
   ["ในแอปนี้","ดูได้ทุกอย่าง","ก่อนจ่าย","*สักบาท*"],
   ["มีแบบบ้าน","จริง","*พร้อมราคา*"],
   ["บ้าน","ชั้นเดียว","*36* ตร.ม.","*สามแสน*","บาท"],
   ["อยากรู้งบ?","เลื่อนพื้นที่","แอปคิดให้","*ทันที*"],
   ["จ่ายเป็น *งวด*","ตามงานที่","*เสร็จจริง*"],
   ["รับงาน *ทีละไซต์*","ดูแลหน้างาน","*เอง* ครับ"],
   ["รับประกันงาน","*1 ปีเต็ม!*"],
   ["สงสัยอะไร","ทัก *น้องเค*","ได้ตลอด","*24 ชั่วโมง*"],
   ["โทร *083*","*431 7893*","หรือ","ทักไลน์","มาเลยครับ!"]]
def speech(a,b):
    i0,i1=int(a*FPS),int((a+b)*FPS); seg=env[i0:i1]
    on=[k for k,v in enumerate(seg) if v>0.12]
    return (a+on[0]/FPS, a+(on[-1]+1)/FPS) if on else (a,a+b)
subs=[]
for li,((a,d),ch) in enumerate(zip(L,C)):
    s,e=speech(a,d); w=[len(c.replace('*',''))+2 for c in ch]; tot=sum(w); t=s
    for c,k in zip(ch,w):
        dt=(e-s)*k/tot; subs.append(dict(t0=round(OFF+t,3),t1=round(OFF+t+dt,3),txt=c,line=li)); t+=dt
# close gaps between chunks of one line; hold the last chunk until the next line
for i in range(len(subs)-1):
    n=subs[i+1]; subs[i]['t1']=n['t0'] if n['t0']-subs[i]['t1']<0.6 else round(subs[i]['t1']+0.25,3)
subs[-1]['t1']=round(subs[-1]['t1']+0.3,3)
for s in subs:
    if s['t1']-s['t0']>0.9: s['t1']=round(s['t0']+0.9,3); s['fade']=1
ls=lambda i:round(OFF+L[i][0],3)
shots=[ # k = shot kind drawn by stage.html
 dict(k='hook1',t0=0),dict(k='hook2',t0=1.85),
 dict(k='hello',t0=ls(1)),dict(k='phone',t0=5.75,img='s_home',pose='wave',head='แอป K.C.S',sub='ดูแบบบ้าน ราคา และขั้นตอนสร้าง'),
 dict(k='phone',t0=ls(2),img='s_home_600',pose='point',head='ดูก่อนตัดสินใจ',side=1),
 dict(k='phone',t0=9.55,img='s_home_1200',pose='point',head='เปิดดูในมือถือได้เลย',zoom=[1.0,1.22,.5,.35],side=1),
 dict(k='phone',t0=ls(3),img='s_works',pose='plan',head='แบบบ้าน K.C.S'),
 dict(k='phone',t0=ls(4),img='s_work_detail',pose='point',head='บ้านชั้นเดียว 36 ตร.ม.',zoom=[1.05,1.35,.5,.22],side=1),
 dict(k='price',t0=15.55),
 dict(k='phone',t0=ls(5),img='s_calc',pose='think',head='ประเมินงบเอง',sub='ใส่พื้นที่ แอปคำนวณให้'),
 dict(k='calc',t0=19.1,img='s_calc_60',pose='think'),
 dict(k='phone',t0=ls(6),img='s_steps_2',pose='plan',head='จ่ายตามงวดงาน',sub='มัดจำ 20% + ค่าเดินทาง 25,000 บาท<br>ที่เหลือแบ่ง 4 งวดตามงานที่เสร็จ',side=1),
 dict(k='photo',t0=ls(7),img='ph_015',chip='ทำทีละหลัง ไม่ขายงานต่อ'),
 dict(k='photo',t0=25.0,img='ph_024',chip='ดูแลหน้างานเอง'),
 dict(k='warranty',t0=ls(8)),
 dict(k='phone',t0=ls(9),img='s_chat',pose='phone',head='ถามน้องเคในแอป',sub='ผู้ช่วย AI ตอบทันที 24 ชม.'),
 dict(k='phone',t0=31.0,img='s_chat',pose='phone',head='คุยกับทีมช่าง',sub='ทุกวัน 08:00–18:00 · โทร 083 431 7893',zoom=[1.0,1.45,.2,.0]),
 dict(k='end',t0=ls(10)),
]
for i,s in enumerate(shots): s['t1']=shots[i+1]['t0'] if i+1<len(shots) else TOTAL
json.dump(dict(fps=FPS,total=TOTAL,off=OFF,env=env,subs=subs,shots=shots,lines=[ls(i) for i in range(len(L))]),open('tl.json','w'),ensure_ascii=False)
d=[s['t1']-s['t0'] for s in subs]; print('subs',len(subs),'min %.2f max %.2f'%(min(d),max(d)))
print('shots',[(s['k'],round(s['t1']-s['t0'],2)) for s in shots])
