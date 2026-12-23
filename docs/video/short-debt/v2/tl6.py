import json,wave,numpy as np
FPS=30;LJ=json.load(open('lines.json'));TOTAL=LJ['total'];L=LJ['lines']
cuts=[0,2.80,5.72,8.30,11.16,13.13,15.06,19.07,24.31,26.10,30.25,34.17]
def K(text,at,x=540,y=500,size=110,c='#fff',anim='pop',**kw): d=dict(text=text,at=at,x=x,y=y,size=size,c=c,anim=anim);d.update(kw);return d
def P(text,at,x=540,y=250,bg='#facc15',c='#0b0f0d',size=46,anim='pop',**kw): d=dict(text=text,at=at,x=x,y=y,bg=bg,c=c,size=size,anim=anim,pill=True);d.update(kw);return d
def C(poses,x,y,h,at=0,enter='pop',sp=None,**kw): d=dict(poses=poses,x=x,y=y,h=h,at=at,enter=enter,sp=sp);d.update(kw);return d
N="font-family:Outfit"
S=[]
# 0 HOOK A — salary in, straight out to the cards
S.append(dict(bg=['speed','#93c5fd','#1e3a8a'],flash=False,nocap=True,punch=[0.2,1.55],shake=[[1.55,0.45,26]],
 kt=[K('เงินเดือนออก!',0.15,y=420,size=124,c='#4ade80'),K('จ่ายบัตรหมด!',1.5,y=640,size=134,c='#ff4d4d',anim='slam',rot=-3)],
 panels=[dict(x=40+i*345,y=800,w=310,at=1.45+i*0.12,from_='d',rot=[-6,3,-2][i],html=f'<div style="background:{c};color:#fff;font:800 34px/1.2 Anuphan;padding:6px 0 10px">{n}</div><div style="font:800 58px/1.2 Outfit;padding:4px 0 10px">{a}</div>') for i,(n,a,c) in enumerate([('บัตรเครดิต','30,000','#2563eb'),('สินเชื่อบุคคล','50,000','#ef4444'),('บัตรใบสอง','8,000','#a855f7')])],
 coins=[dict(at=0.25,x=540,y=1300,n=12,dir=-90,spread=70,g=0.7),dict(at=1.55,x=540,y=1250,n=14,dir=-90,spread=120,g=0.4)],
 chars=[C([[0,'w3_happy'],[1.5,'w3_shock']],540,1780,640,sp='w',focus=False,marks=[[1.5,'!',1.0,150]])],
 foot='หนี้ตัวอย่าง'))
# 1 HOOK B — a whole year of paying, still not done
S.append(dict(bg=['grad','#6d28d9','#1e0b3d'],tr='zoom',nocap=True,punch=[1.05],shake=[[1.05,0.5,24]],
 kt=[K('จ่ายมา',0.05,y=380,size=90),dict(text='',at=0.1,x=540,y=560,size=170,c='#facc15',anim='pop',count=[1,12,0.9],pre='',post=' เดือน',font='Outfit,Anuphan'),
     K('หนี้ยังไม่หมด!?',1.04,y=800,size=132,c='#ff4d4d',anim='slam',rot=2,wob=True)],
 chars=[C([[0,'w3_worry']],540,1790,620,sp='w',focus=False,marks=[[1.1,'!?',1.6,170]])]))
# 2 พี่ทุน: interest eats ~1,548 a month
S.append(dict(bg=['rays','#3a2a00','#1a1300'],tr='slide',nocap=True,punch=[1.02],shake=[[1.02,0.35,16]],
 kt=[K('ดอกเบี้ยแอบกิน',0.1,y=360,size=104),dict(text='',at=0.95,x=540,y=590,size=230,c='#ff4d4d',anim='slam',count=[0,1548,0.6],pre='−',post='',font='Outfit'),
     P('บาท / เดือน',1.35,y=800,bg='#fff',size=56)],
 coins=[dict(at=1.0,x=540,y=600,n=12,dir=90,spread=80,g=1.2)],
 chars=[C([[0,'t_explain']],760,1790,700,enter='right',sp='b'),C([[0,'w3_shock']],230,1790,420,sp='w')],
 foot='ดอกเบี้ยเดือนแรกโดยประมาณ จากหนี้ตัวอย่าง 88,000 บาทในแอป'))
# 3 stakes: wrong order costs almost 1,000
S.append(dict(bg=['speed','#fca5a5','#7f1d1d'],tr='zoom',nocap=True,punch=[1.86],shake=[[1.86,0.5,26]],
 kt=[K('แถมโปะผิดลำดับ',0.05,y=400,size=100),K('ดอกต่างกัน',1.2,y=600,size=96,c='#fde68a',anim='up'),
     dict(text='',at=1.85,x=540,y=820,size=210,c='#facc15',anim='slam',count=[0,994,0.5],pre='',post=' ฿',font='Outfit'),
     P('ก้อนไหนก่อน? เดี๋ยวบอก',2.3,y=1030,bg='#fff',size=44,rot=-2)],
 coins=[dict(at=1.9,x=540,y=820,n=16,spread=360,g=1.0)],
 chars=[C([[0,'t_explain'],[1.85,'t_thumb']],800,1790,600,sp='b'),C([[0,'w3_think'],[1.85,'w3_shock']],250,1790,440,sp='w',marks=[[1.9,'!',1.0]])],
 foot='คิดจากหนี้ตัวอย่างในแอป · ไม่ใช่คำแนะนำทางการเงิน'))
# 4 Wawa: which one first?!
S.append(dict(bg=['dots','#86efac','#14532d'],tr='slide',nocap=True,punch=[0.08],
 kt=[K('ห้ะ!',0.05,y=380,size=170,c='#facc15',anim='slam'),K('ก้อนไหนก่อน!?',0.7,y=600,size=130,c='#4ade80',anim='slam',rot=-2)],
 chars=[C([[0,'w3_shock'],[0.65,'w3_think']],540,1820,860,enter='jump',sp='w',focus=False,marks=[[0.7,'?',1.4,200]])]))
# 5 พี่ทุน: add debts to the app one by one
S.append(dict(bg=['grad','#2563eb','#0b1640'],tr='zoom',capY=1290,
 phone=dict(img='form_card',y0=60,y1=440,x=540,y=300,w=700,tilt=28,at=0,taps=[[0.55,200,122],[1.05,200,324],[1.5,200,425]],hl=[[0.6,8,96,374,54],[1.1,8,298,374,54],[1.55,8,398,374,56]]),
 kt=[P('ใส่หนี้ทีละก้อน',0.1,y=230)],
 chars=[C([[0,'t_phone']],860,1790,480,sp='b'),C([[0,'w3_happy']],210,1790,380,sp='w')]))
# 6 Wawa: three debts, app sorts them, 25% first
ph6=dict(img='list_ava',y0=0,y1=309,x=600,y=330,w=720,tilt=-24,at=0,hl=[[2.15,2,4,386,98]])
S.append(dict(bg=['dots','#4ade80','#052e16'],tr='slide',capY=1290,punch=[0.15,0.4,0.65,3.3],shake=[[3.3,0.4,20]],phone=ph6,
 kt=[K(str(i+1),0.15+i*0.25,x=180,y=[496,671,855][i],size=110,c='#facc15',anim='slam',font='Outfit') for i in range(3)]+[P('ดอก 25% โปะก่อน!',3.3,y=1110,bg='#ef4444',c='#fff',size=54,anim='slam',rot=-3),P('แอปเรียงให้',1.0,y=260)],
 chars=[C([[0,'w3_point'],[3.3,'w3_party']],230,1790,420,sp='w'),C([[0,'t_thumb']],860,1790,440,sp='b')]))
# 7 พี่ทุน: the numbers
S.append(dict(bg=['grad','#166534','#04140a'],tr='zoom',nocap=True,punch=[0.1,1.55,3.45,4.7],
 kt=[K('หนี้รวม',0.05,y=330,size=60,c='#bbf7d0'),dict(text='',at=0.05,x=540,y=450,size=150,c='#fff',anim='slam',count=[0,88000,0.9],post=' บาท',font='Outfit,Anuphan'),
     K('ขั้นต่ำ / เดือน',1.55,y=620,size=60,c='#bbf7d0'),dict(text='',at=1.55,x=540,y=740,size=150,c='#fff',anim='slam',count=[0,5540,0.8],post=' บาท',font='Outfit,Anuphan'),
     K('หมดใน',3.45,y=910,size=66,c='#bbf7d0'),dict(text='',at=3.45,x=540,y=1060,size=170,c='#facc15',anim='slam',months=True,pulse=True)],
 conf=[dict(at=4.7,x=540,y=1100)],
 chars=[C([[0,'t_explain']],860,1790,440,sp='b'),C([[0,'w3_happy'],[4.6,'w3_party']],220,1790,400,sp='w')],
 foot='ตัวเลขจากแอป · หนี้ตัวอย่าง 3 ก้อน · จ่ายตามแผนทุกเดือน'))
# 8 Wawa: what if smallest first?
S.append(dict(bg=['dots','#c4b5fd','#2e1065'],tr='slide',nocap=True,punch=[0.1],
 kt=[K('ถ้าโปะ',0.05,y=380,size=96),K('ก้อนเล็กก่อนล่ะ?',0.45,y=560,size=124,c='#c4b5fd',anim='slam',rot=-2)],
 chars=[C([[0,'w3_think']],540,1820,800,enter='jump',sp='w',focus=False,marks=[[0.5,'?',1.3,180]])]))
# 9 พี่ทุน payoff: race of the two methods
def pan(i,title,col,to,first,badge):
  return dict(x=40+i*510,y=300,w=490,at=0.05+i*0.15,from_='l' if i==0 else 'r',rot=[-2,2][i],
   html=f'<div style="background:{col};color:#fff;font:800 48px/1.2 Anuphan;padding:10px 0 16px">{title}</div><div style="font:600 30px Anuphan;color:#6b7a70;margin-top:10px">ดอกรวมที่จ่าย</div><div class="v" style="font:800 86px/1.1 Outfit">0</div><div style="margin:10px 22px 0;height:26px;border-radius:13px;background:#e5e7eb;overflow:hidden"><div class="bar" style="height:100%;width:0;background:{col}"></div></div><div class="r" style="margin:12px 18px 16px;border-radius:16px;padding:4px 0 8px"><div style="font:600 30px Anuphan;color:#6b7a70">ก้อนแรกหมดใน</div><div style="font:800 54px/1.2 Anuphan">{first}</div></div><div class="bd" style="font:800 38px Anuphan;color:#0b0f0d;background:{"#4ade80" if i==0 else "#facc15"};padding:6px 0 12px;opacity:0">{badge}</div>',
   anim=[dict(type='count',sel='.v',at=0.25,frm=0,to=to,d=1.2),dict(type='bar',sel='.bar',at=0.25,to=[94,100][i],d=1.2)]+
        ([dict(type='hl',sel='.r',at=1.75,c='#fef08a'),dict(type='show',sel='.bd',at=1.75)] if i else [dict(type='show',sel='.bd',at=1.6)]))
p9=[pan(0,'ดอกสูงก่อน','#16a34a',16060,'1 ปี 5 เดือน','ดอกน้อยกว่า'),pan(1,'ก้อนเล็กก่อน','#7c3aed',17054,'8 เดือน','เห็นหนี้หายไวกว่า')]
for p in p9:
  p['from']=p.pop('from_')
  for a in p['anim']:
    if 'frm' in a: a['from']=a.pop('frm')
S.append(dict(bg=['rays','#1e293b','#0f172a'],tr='zoom',nocap=True,punch=[1.6,3.15],shake=[[1.6,0.4,20]],panels=p9,
 kt=[K('+994 ฿',1.6,x=800,y=290,size=96,c='#ff4d4d',anim='slam',rot=8,font='Outfit,Anuphan'),P('เลือกเองได้เลย!',3.15,y=1110,bg='#fff',size=60,anim='slam',rot=-2)],
 chars=[C([[0,'t_explain'],[3.15,'t_thumb']],850,1790,460,sp='b'),C([[0,'w3_think'],[1.8,'w3_wink']],220,1790,400,sp='w')],
 foot='ตัวเลขจากแอป · หนี้ตัวอย่าง · ไม่ใช่คำแนะนำทางการเงิน'))
for p in S[0]['panels']: p['from']=p.pop('from_')
# 10 Wawa: paid from the jars, tap, real balance
S.append(dict(bg=['grad','#db2777','#3b0820'],tr='slide',nocap=True,punch=[2.0,2.75],shake=[[2.75,0.35,16]],
 phone=dict(img='now_ava',y0=0,y1=215,x=600,y=400,w=700,tilt=22,at=0,taps=[[2.0,195,170]],swap=[[2.25,'now_paid',0,142]],hl=[[0.5,6,48,378,46],[2.45,6,12,380,62,'now_paid']]),
 kt=[P('หักจากกระปุกให้เลย!',0.15,y=250,bg='#fff'),dict(text='เหลือ 84,009 บาท',at=2.75,x=540,y=1030,size=100,c='#facc15',anim='slam',font='Outfit,Anuphan')],
 coins=[dict(at=0.3,x=170,y=900,n=10,dir=-30,spread=50,g=0.5)],
 chars=[C([[0,'aom_cheer']],170,1010,260,enter='drop',focus=False),C([[0,'w3_point'],[2.7,'w3_party']],230,1790,420,sp='w'),C([[0,'t_wink']],860,1790,430,sp='b')],
 foot='แอปไม่ได้จ่ายหนี้แทน · คุณจ่ายเอง แล้วกดบันทึก'))
# 11 CTA
cta='<div style="font:700 60px Anuphan;padding-top:26px">คอมเมนต์คำว่า</div><div class="w" style="display:inline-block;margin:14px 0 18px;font:800 170px/1.15 Anuphan;background:#facc15;border:9px solid #0b0f0d;border-radius:34px;padding:0 64px 18px">ออม</div><div style="font:700 50px Anuphan;color:#334155;padding-bottom:30px">รู้วันหมดหนี้ของคุณ</div>'
S.append(dict(bg=['rays','#14532d','#052e16'],tr='zoom',nocap=True,punch=[2.25],
 panels=[dict(x=110,y=300,w=860,at=0.05,from_='pop',html=cta,anim=[dict(type='hl',sel='.w',at=2.2,c='#facc15')]),
         dict(x=90,y=1090,w=900,at=0.5,from_='d',html='<div style="font:700 32px/1.45 Anuphan;color:#334155;padding:16px 22px 20px">ตัวเลขคิดจากที่คุณกรอก ไม่ได้ดึงจากธนาคาร<br>แอปไม่ได้จ่ายหนี้แทน · ไม่ใช่คำแนะนำทางการเงิน<br>เสียงและภาพตัวละครสร้างด้วย AI</div>')],
 kt=[P('เลือกก้อนให้ดีนะ!',2.75,y=1000,bg='#4ade80',size=56,anim='slam',rot=-2)],
 conf=[dict(at=2.25,x=540,y=700)],
 chars=[C([[0,'w3_wave']],230,1800,430,sp='w'),C([[0,'t_wink']],850,1800,440,sp='b')]))
for p in S[11]['panels']: p['from']=p.pop('from_')
for i,s in enumerate(S): s['t0']=cuts[i]; s['t1']=cuts[i+1] if i+1<len(S) else TOTAL
# captions (speaker-coloured chunks) from line timings
CH={('w','h'):['เงินเดือนออกปุ๊บ','จ่ายบัตรหมด…','จ่ายมาทั้งปี','!หนี้ยังไม่หมด!?'],('b','h'):['ดอกเบี้ยแอบกิน','เดือนละพันห้า!','แถมโปะผิดลำดับ','ดอกต่างเกือบพัน!'],
 ('w',0):['ห้ะ!','ก้อนไหนก่อนล่ะพี่!?'],('b',1):['ใส่หนี้ลงแอป','ทีละก้อน!'],('w',1):['สามก้อน!','แอปเรียงให้เลย','ดอก 25%','โปะก่อน!'],
 ('b',2):['หนี้รวม 88,000','ขั้นต่ำ 5,540','หมดใน 1 ปี 7 เดือน!'],('w',2):['ถ้าโปะก้อนเล็กก่อนล่ะ?'],('b',3):['ดอกเพิ่ม 994 บาท','แต่เห็นหนี้หายไวกว่า','เลือกเองได้เลย!'],
 ('w',3):['หักจากกระปุกให้เลย!','กดจ่ายปุ๊บ','เหลือ 84,009!'],('w',4):['อยากรู้วันหมดหนี้','คอมเมนต์ “ออม”','เลือกก้อนให้ดีนะ!']}
CAP=[]
for l in L:
  ws=CH[(l['sp'],l['i'])];a,b=l['t0'],l['t1'];tot=sum(max(3,len(w)) for w in ws);t=a
  for w in ws: CAP.append([round(t,2),w,l['sp']]);t+=(b-a)*max(3,len(w))/tot
  CAP.append([round(b+0.04,2),None,l['sp']])
def rmsof(f):
  w=wave.open(f);sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
  return [round(min(1.0,float(np.sqrt(np.mean(x[int(k/FPS*sr):int(k/FPS*sr)+int(sr/FPS)]**2)))*8),3) for k in range(int(TOTAL*FPS))]
RW=rmsof('vo_w.wav');RB=rmsof('vo_b.wav')
cs=[]
for k in range(int(TOTAL*FPS)):
  t=k/FPS;sp=None
  for l in L:
    if l['t0']-0.1<=t<=l['t1']+0.15: sp=l['sp']
  cs.append(sp)
json.dump(dict(fps=FPS,total=TOTAL,shots=S,cap=CAP,rmsW=RW,rmsB=RB,curSp=cs),open('tl6.json','w'),ensure_ascii=False)
print(len(S),'shots',TOTAL)
