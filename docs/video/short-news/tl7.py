import json,wave,numpy as np
FPS=30;LJ=json.load(open('lines.json'));TOTAL=LJ['total'];L=LJ['lines']
cuts=[0,3.1,6.31,10.89,12.39,16.3,19.92,21.38,27.41,30.92,33.9,36.46,39.6,42.55,45.86]
def K(text,at,x=540,y=500,size=110,c='#fff',anim='pop',**kw): d=dict(text=text,at=at,x=x,y=y,size=size,c=c,anim=anim);d.update(kw);return d
def P(text,at,x=540,y=250,bg='#facc15',c='#0b0f0d',size=46,anim='pop',**kw): d=dict(text=text,at=at,x=x,y=y,bg=bg,c=c,size=size,anim=anim,pill=True);d.update(kw);return d
def C(poses,x,y,h,at=0,enter='pop',sp=None,**kw): d=dict(poses=poses,x=x,y=y,h=h,at=at,enter=enter,sp=sp);d.update(kw);return d
def card(html,x,y,w,at,frm='d',rot=0,anim=None): return dict(x=x,y=y,w=w,at=at,html=html,rot=rot,anim=anim or []); 
S=[]
# 0 HOOK: NVDA -4.6% with the app's real chart
S.append(dict(bg=['speed','#fca5a5','#7f1d1d'],flash=False,nocap=True,punch=[0.15,1.2],shake=[[1.2,0.5,28]],
 kt=[K('เมื่อคืน NVDA',0.1,y=330,size=104),K('−4.6%',1.15,y=560,size=260,c='#ff4d4d',anim='slam',rot=-3,font='Outfit',wob=True)],
 phone=dict(img='n_chart',y0=0,y1=205,x=540,y=760,w=720,tilt=-18,at=0.5,rot=-2),
 chars=[C([[0,'w3_shock']],540,1830,560,sp='w',focus=False,marks=[[1.2,'!',1.4,170]])],
 foot='กราฟและราคาจากแอปออมที ณ 23 ธ.ค. 69 · ราคาล่าช้าได้ 15–30 นาที'))
for p in [S[0]]: pass
# 1 confusion: buy or run?
S.append(dict(bg=['grad','#6d28d9','#1e0b3d'],tr='zoom',nocap=True,punch=[1.3,2.1],shake=[[2.1,0.35,16]],
 kt=[K('ข่าวเยอะจนหัวหมุน!',0.05,y=330,size=96),K('รีบซื้อ?',1.25,x=300,y=600,size=120,c='#4ade80',anim='left',rot=-6),K('รีบหนี?',2.05,x=790,y=760,size=120,c='#ff4d4d',anim='right',rot=5)],
 chars=[C([[0,'w3_worry'],[1.9,'w3_shock']],540,1830,600,sp='w',focus=False,marks=[[0.3,'?',2.6,180]])]))
# 2 พี่ทุน calm down
S.append(dict(bg=['rays','#14532d','#052e16'],tr='slide',nocap=True,punch=[0.1,2.2],
 kt=[K('ใจเย็นวาวา!',0.05,y=330,size=120,c='#4ade80',anim='slam'),K('ราคาเหวี่ยงได้',1.2,y=530,size=90),K('ทั้งขึ้น ▲  ทั้งลง ▼',1.7,y=670,size=90,c='#facc15'),P('ดูทีละข่าวก่อน',3.1,y=850,bg='#fff',size=56,anim='slam',rot=-2)],
 chars=[C([[0,'t_explain'],[3.0,'t_thumb']],780,1830,700,enter='right',sp='b'),C([[0,'w3_think']],230,1830,420,sp='w')]))
# 3 Wawa: first news?
S.append(dict(bg=['dots','#93c5fd','#1e3a8a'],tr='slide',nocap=True,punch=[0.1],
 kt=[K('ข่าวแรก',0.05,y=430,size=150,c='#facc15',anim='slam'),K('คืออะไร?',0.45,y=620,size=120,anim='up')],
 chars=[C([[0,'w3_think']],540,1830,800,enter='jump',sp='w',focus=False,marks=[[0.4,'?',1.2,190]])]))
# 4a news 1: chip bill
S.append(dict(bg=['speed','#93c5fd','#0b1640'],tr='zoom',nocap=True,punch=[0.1,1.6],shake=[[1.6,0.35,16]],
 kt=[P('ข่าว 1',0.05,y=250,bg='#ef4444',c='#fff',size=60,anim='slam'),K('สภาสหรัฐฯ ผ่านร่างกฎหมาย',0.4,y=420,size=78),K('คุมขายชิป AI ให้จีน',1.0,y=560,size=104,c='#facc15',anim='slam',rot=-2),
     K('หุ้นชิปโดนเท!',2.4,y=760,size=110,c='#ff4d4d',anim='slam',rot=3)],
 coins=[dict(at=2.45,x=540,y=760,n=12,dir=90,spread=80,g=1.2)],
 chars=[C([[0,'t_explain']],820,1830,560,sp='b'),C([[0,'w3_shock']],230,1830,420,sp='w')],
 foot='ที่มา: Motley Fool, Yahoo Finance 22 ธ.ค. 69'))
# 4b real app news + caveat
S.append(dict(bg=['grad','#1e3a8a','#0b1640'],tr='slide',capY=1290,
 phone=dict(img='n_news',y0=0,y1=300,x=540,y=270,w=800,tilt=20,at=0,hl=[[0.6,4,143,382,75]]),
 kt=[P('ข่าวจริงในแอป · หน้าหุ้น NVDA',0.1,y=210,bg='#fff',size=40),P('ยังต้องรอประธานาธิบดีลงนาม',2.0,y=1130,bg='#facc15',size=48,anim='slam',rot=-2)],
 chars=[C([[0,'t_phone']],840,1830,430,sp='b'),C([[0,'w3_think']],220,1830,380,sp='w')]))
# 5 Wawa: good news?
S.append(dict(bg=['dots','#86efac','#14532d'],tr='slide',nocap=True,punch=[0.1],
 kt=[K('แล้วข่าวดี',0.05,y=430,size=130,c='#4ade80',anim='slam'),K('มีบ้างมั้ย?',0.45,y=610,size=120,anim='up')],
 chars=[C([[0,'w3_point']],540,1830,800,enter='jump',sp='w',focus=False,marks=[[0.4,'?',1.0,190]])]))
# 6 news 2: Vistra x Amazon
S.append(dict(bg=['rays','#3a2a00','#1a1300'],tr='zoom',nocap=True,punch=[0.1,1.3,2.9],shake=[[1.3,0.3,14]],
 kt=[P('ข่าว 2',0.05,y=250,bg='#4ade80',size=60,anim='slam'),K('Vistra × Amazon',0.5,y=420,size=110,c='#fff',font='Outfit'),
     dict(text='',at=1.3,x=540,y=600,size=190,c='#facc15',anim='slam',count=[0,20,0.6],post=' ปี',font='Outfit,Anuphan'),
     K('ขายไฟนิวเคลียร์',2.3,y=790,size=96),P('ศูนย์ข้อมูล AI กินไฟมหาศาล',3.7,y=950,bg='#fff',size=48,anim='slam',rot=-2)],
 conf=[dict(at=1.35,x=540,y=600)],
 chars=[C([[0,'t_explain'],[1.3,'t_thumb']],820,1830,560,sp='b'),C([[0,'w3_happy']],230,1830,420,sp='w')],
 foot='ที่มา: แบบ 8-K ของ Vistra ต่อ ก.ล.ต. สหรัฐฯ (SEC)'))
# 7 Wawa worried
S.append(dict(bg=['grad','#7f1d1d','#2a0606'],tr='slide',nocap=True,punch=[1.8],shake=[[1.8,0.45,20]],
 kt=[K('ข่าวขึ้น ข่าวลง…',0.05,y=380,size=100),K('กลัวติดดอย!',1.75,y=600,size=150,c='#ff4d4d',anim='slam',rot=-3,wob=True)],
 chars=[C([[0,'w3_worry']],540,1830,760,sp='w',focus=False,marks=[[1.8,'!',1.5,180]])]))
# 8a spoon: budget into 5 steps (real app ladder)
S.append(dict(bg=['grad','#166534','#04140a'],tr='zoom',capY=1370,punch=[0.1,1.4],
 phone=dict(img='n_lad',y0=0,y1=694,x=560,y=330,w=640,tilt=-22,at=0.1,hmax=760,zoom=[[0,320,1]]),
 kt=[K('ใช้ไม้ช้อน!',0.05,y=220,size=104,c='#4ade80',anim='slam'),P('งบ 30,000 → 5 ไม้',1.4,x=330,y=1230,bg='#facc15',size=50,anim='slam',rot=-3)],
 chars=[C([[0,'t_spoon']],860,1830,480,sp='b'),C([[0,'w3_happy']],200,1830,360,sp='w')],
 foot='ตัวอย่างการใช้งานจริงในแอป · ราคา NVDA ณ 23 ธ.ค. 69'))
# 8b price reaches a step -> buy that step
S.append(dict(bg=['grad','#166534','#04140a'],flash=False,capY=1300,
 phone=dict(img='n_lad',y0=90,y1=640,x=540,y=260,w=760,tilt=0,at=0,hmax=900,hl=[[0.3,8,100,374,132],[1.0,8,242,374,133],[1.7,8,384,374,133]]),
 kt=[P('ราคาลงถึงไม้ไหน ค่อยซื้อไม้นั้น',0.1,y=200,bg='#fff',size=44)],
 chars=[C([[0,'t_explain']],860,1830,440,sp='b'),C([[0,'w3_think']],200,1830,360,sp='w')]))
# 9a Wawa: first step reached, tick
S.append(dict(bg=['grad','#db2777','#3b0820'],tr='slide',capY=1300,punch=[1.25],
 phone=dict(img='n_lad',y0=0,y1=300,x=540,y=380,w=800,tilt=18,at=0,taps=[[1.1,28,45]],swap=[[1.3,'n_lad1',0,91]],hl=[[1.4,4,0,382,91,'n_lad1']]),
 kt=[K('ไม้แรกถึงแล้ว!',0.05,y=250,size=104,c='#facc15',anim='slam'),P('ซื้อแล้วกดติ๊ก ✓',1.4,y=850,bg='#4ade80',size=56,anim='slam',rot=-2)],
 chars=[C([[0,'w3_point'],[1.4,'w3_party']],230,1830,440,sp='w'),C([[0,'t_wink']],860,1830,420,sp='b')],
 foot='แอปไม่ได้ซื้อขายแทน · ซื้อจริงในแอปโบรกเกอร์ของคุณ แล้วมาติ๊ก'))
# 9b remaining steps wait + news in the same app
S.append(dict(bg=['grad','#db2777','#3b0820'],flash=False,capY=1300,
 phone=dict(img='n_row',y0=0,y1=167,x=540,y=380,w=860,tilt=-14,at=0,hl=[[0.4,78,95,215,52],[1.6,286,79,88,32]]),
 kt=[P('ไม้ที่เหลือรอไว้',0.2,y=230,bg='#fff',size=52),P('ข่าวหุ้นตัวนั้นก็ดูในแอปได้',1.6,y=900,bg='#facc15',size=50,anim='slam',rot=2)],
 chars=[C([[0,'w3_wink']],230,1830,440,sp='w'),C([[0,'t_thumb']],860,1830,420,sp='b')]))
# 10 caution
S.append(dict(bg=['grad','#334155','#0f172a'],tr='zoom',nocap=True,punch=[0.1,1.6],
 kt=[K('ไม้ช้อน',0.05,y=330,size=110,c='#facc15'),K('ไม่รับประกันกำไร',0.5,y=500,size=110,c='#ff4d4d',anim='slam',rot=-2),P('ใช้เงินเย็นเท่านั้น',1.6,y=700,bg='#fff',size=64,anim='slam',rot=2)],
 chars=[C([[0,'t_explain']],780,1830,640,sp='b'),C([[0,'w3_think']],230,1830,420,sp='w')]))
# 11 CTA
cta='<div style="font:700 60px Anuphan;padding-top:26px">คอมเมนต์คำว่า</div><div class="w" style="display:inline-block;margin:14px 0 18px;font:800 170px/1.15 Anuphan;background:#facc15;border:9px solid #0b0f0d;border-radius:34px;padding:0 64px 18px">ออม</div><div style="font:700 50px Anuphan;color:#334155;padding-bottom:30px">ดูไม้ช้อนหุ้นของคุณ</div>'
S.append(dict(bg=['rays','#14532d','#052e16'],tr='zoom',nocap=True,punch=[1.7],
 panels=[dict(x=110,y=280,w=860,at=0.05,from_='pop',html=cta,anim=[dict(type='hl',sel='.w',at=1.6,c='#facc15')]),
         dict(x=70,y=1060,w=940,at=0.5,from_='d',html='<div style="font:700 30px/1.45 Anuphan;color:#334155;padding:16px 22px 20px">หัวข้อข่าวอ้างอิงโพสต์ของ อ.Shay ตรวจกับข่าว Motley Fool, Yahoo Finance และ SEC<br>ไม่ใช่คำแนะนำการลงทุน · แอปไม่ได้ซื้อขายแทน · การลงทุนมีความเสี่ยง<br>เสียงและภาพตัวละครสร้างด้วย AI</div>')],
 kt=[P('ข่าวแรงแค่ไหน ก็ช้อนให้เป็นนะ!',3.0,y=970,bg='#4ade80',size=50,anim='slam',rot=-2)],
 conf=[dict(at=1.7,x=540,y=650)],
 chars=[C([[0,'w3_wave']],230,1830,430,sp='w'),C([[0,'t_spoon']],850,1830,450,sp='b')]))
for s in S:
  for p in s.get('panels',[]):
    if 'from_' in p: p['from']=p.pop('from_')
for i,s in enumerate(S): s['t0']=cuts[i]; s['t1']=cuts[i+1] if i+1<len(S) else TOTAL
CH={('w',0):['เมื่อคืน NVDA','!ร่วง 4.6%!','ข่าวเยอะจนหัวหมุน','รีบซื้อ หรือรีบหนี!?'],('b',0):['ใจเย็นวาวา!','ราคาเหวี่ยงได้ทั้งขึ้นทั้งลง','ดูทีละข่าวก่อน!'],
 ('w',1):['ข่าวแรกคืออะไรพี่?'],('b',1):['สภาสหรัฐฯ ผ่านร่างกฎหมาย','คุมขายชิป AI ให้จีน','หุ้นชิปเลยโดนเทขาย','แต่ยังต้องรอ','ประธานาธิบดีเซ็นก่อน!'],
 ('w',2):['แล้วมีข่าวดีบ้างมั้ย?'],('b',2):['มีสิ!','Vistra ประกาศขายไฟนิวเคลียร์','ให้ Amazon ยาว 20 ปี','ศูนย์ข้อมูล AI กินไฟมหาศาล!'],
 ('w',3):['ข่าวขึ้นข่าวลงแบบนี้','!กลัวซื้อแล้วติดดอย!'],('b',3):['งั้นใช้ไม้ช้อน!','ใส่งบ 30,000 ลงแอป','แบ่งให้ 5 ไม้','ราคาลงถึงไม้ไหน','ค่อยซื้อไม้นั้น!'],
 ('w',4):['ว้าว! ไม้แรกถึงแล้ว','ซื้อแล้วกดติ๊ก','ไม้ที่เหลือรอไว้!','ข่าวหุ้นตัวนั้น','ก็ดูในแอปได้เลย!'],('b',4):['!ไม้ช้อนไม่รับประกันกำไร','ใช้เงินเย็นเท่านั้น!'],
 ('w',5):['อยากรู้ไม้ช้อนหุ้นตัวเอง','คอมเมนต์ “ออม”','ข่าวแรงแค่ไหน','ก็ช้อนให้เป็นนะ!']}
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
json.dump(dict(fps=FPS,total=TOTAL,shots=S,cap=CAP,rmsW=RW,rmsB=RB,curSp=cs),open('tl7.json','w'),ensure_ascii=False)
print(len(S),'shots',TOTAL)
