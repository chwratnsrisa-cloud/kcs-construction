import json,wave,numpy as np,sys
FPS=30;KEY=sys.argv[1]
LJ=json.load(open(f'{KEY}_lines.json'));TOTAL=LJ['total'];L=LJ['lines']
def K(text,at,x=540,y=500,size=110,c='#fff',anim='pop',**kw): d=dict(text=text,at=at,x=x,y=y,size=size,c=c,anim=anim);d.update(kw);return d
def P(text,at,x=540,y=250,bg='#facc15',c='#0b0f0d',size=46,anim='pop',**kw): d=dict(text=text,at=at,x=x,y=y,bg=bg,c=c,size=size,anim=anim,pill=True);d.update(kw);return d
def C(poses,x,y,h,at=0,enter='pop',sp=None,**kw): d=dict(poses=poses,x=x,y=y,h=h,at=at,enter=enter,sp=sp);d.update(kw);return d
def PN(html,x,y,w,at,frm='pop',anim=None,rot=0): return {'x':x,'y':y,'w':w,'at':at,'from':frm,'html':html,'anim':anim or [],'rot':rot}
def bars(title,rows,sub=''):
  # rows: (label, cls, color, value_text_cls)
  h=f'<div style="font:800 46px/1.3 Anuphan;padding:26px 30px 8px">{title}</div>'
  for lab,cl,col in rows:
    h+=(f'<div style="display:flex;align-items:center;gap:18px;padding:16px 30px"><div style="width:250px;text-align:right;font:700 36px/1.2 Anuphan;color:#334155">{lab}</div>'
        f'<div style="flex:1;height:84px;background:#e2e8f0;border-radius:18px;overflow:hidden;position:relative"><div class="{cl}b" style="height:100%;width:0;background:{col};border-radius:18px"></div></div>'
        f'<div class="{cl}n" style="width:220px;text-align:left;font:800 60px Outfit;color:#0b0f0d">0</div></div>')
  if sub: h+=f'<div style="font:600 30px/1.4 Anuphan;color:#64748b;padding:6px 30px 24px">{sub}</div>'
  else: h+='<div style="height:20px"></div>'
  return h
CTA=('<div style="font:700 60px Anuphan;padding-top:26px">คอมเมนต์คำว่า</div><div class="w" style="display:inline-block;margin:14px 0 18px;font:800 170px/1.15 Anuphan;background:#facc15;border:9px solid #0b0f0d;border-radius:34px;padding:0 64px 18px">ออม</div>'
     '<div style="font:700 50px Anuphan;color:#334155;padding-bottom:30px">ดูไม้ช้อนหุ้นที่คุณสนใจ</div>')
DISC=('<div style="font:700 30px/1.45 Anuphan;color:#334155;padding:16px 22px 20px">ข้อมูลเพื่อการศึกษา ผู้ลงทุนควรประเมินความเสี่ยงก่อนตัดสินใจ<br>'
      'ตัวเลขบริษัทอ้างอิงบทความของ อ.Shay · ไม่ใช่คำแนะนำการลงทุน<br>แอปไม่ได้ซื้อขายแทน · เสียงและภาพตัวละครสร้างด้วย AI</div>')
def cta_shot(line):
  return dict(bg=['rays','#14532d','#052e16'],tr='zoom',nocap=True,punch=[0.9],
   panels=[PN(CTA,110,300,860,0.05,anim=[dict(type='hl',sel='.w',at=0.9,c='#facc15')]),PN(DISC,70,1040,940,0.4,frm='d')],
   kt=[P(line,1.4,y=960,bg='#4ade80',size=50,anim='slam',rot=-2)],conf=[dict(at=0.9,x=540,y=650)],
   chars=[C([[0,'w3_wave']],230,1830,430,sp='w'),C([[0,'t_spoon']],850,1830,450,sp='b')])
def ladder(img,at_rows,top_text,pill,rows):
  return dict(bg=['grad','#166534','#04140a'],tr='zoom',capY=1490,punch=[0.1,at_rows[0]],
   phone=dict(img=img,y0=0,y1=660,x=560,y=230,w=640,tilt=-18,at=0.1,hmax=1100,hl=[[t,14,r[0],358,r[1]-r[0]] for t,r in zip(at_rows,rows)]),
   kt=[K(top_text,0.05,y=150,size=78,c='#4ade80',anim='slam'),P(pill,at_rows[0]+0.2,x=380,y=1290,bg='#facc15',size=48,anim='slam',rot=-3)],
   chars=[C([[0,'t_spoon']],880,1830,420,sp='b'),C([[0,'w3_happy']],190,1830,340,sp='w')],
   foot='ราคาในแอปออมที ณ 23 ธ.ค. 69 · ไม้ช้อน = เครื่องมือวางแผน ไม่ใช่การทำนายราคา')
S=[]
if KEY=='D':
  cuts=[0,4.96,8.58,11.18,17.10,22.79,27.58,32.07,39.94,43.69,49.34,53.97,59.13]
  FOOT='ตัวเลขตามบทความของ อ.Shay · ไม่ใช่คำแนะนำการลงทุน'
  S.append(dict(bg=['speed','#93c5fd','#0b1640'],flash=False,nocap=True,punch=[0.1,3.75],
    kt=[K('DigitalOcean',0.1,y=330,size=130,font='Outfit',anim='slam'),P('DOCN · คาดการณ์รายได้ปี 2027',1.4,y=490,size=50),
        K('โตราว',3.6,x=300,y=720,size=90),K('~30%',3.75,x=640,y=720,size=200,font='Outfit',anim='slam')],
    chars=[C([[0,'t_explain']],820,1830,560,sp='b'),C([[0,'w3_think']],230,1830,420,sp='w')],foot=FOOT))
  S.append(dict(bg=['speed','#86efac','#052e16'],flash=False,nocap=True,punch=[0.35],shake=[[0.35,0.45,24]],
    kt=[K('<s>~30%</s>',0,x=540,y=420,size=120,c='#94a3b8',font='Outfit'),K('60%+',0.35,y=680,size=320,c='#4ade80',anim='slam',font='Outfit',wob=True),
        P('ทั้งที่แผนศูนย์ข้อมูล แทบไม่เปลี่ยน!',1.6,y=960,bg='#facc15',size=52,anim='slam',rot=-2)],
    conf=[dict(at=0.4,x=540,y=680)],
    chars=[C([[0,'t_thumb']],820,1830,560,sp='b'),C([[0,'w3_shock']],230,1830,420,sp='w')],foot=FOOT))
  S.append(dict(bg=['dots','#f9a8d4','#831843'],tr='slide',nocap=True,punch=[0.1,0.8],
    kt=[K('หา!?',0.1,y=420,size=220,c='#facc15',anim='slam',rot=-4),K('โตเท่าตัว ได้ไง?',0.8,y=650,size=110,anim='up')],
    chars=[C([[0,'w3_shock']],540,1830,800,enter='jump',sp='w',focus=False,marks=[[0.2,'?',2.2,200]])]))
  S.append(dict(bg=['grad','#15803d','#052e16'],tr='zoom',capY=1300,punch=[2.6,4.0],
    panels=[PN(bars('รายได้จากลูกค้า AI<br><span style="font-size:34px;color:#64748b">(คิดเป็นยอดต่อปี)</span>',[('ก่อน','a','#94a3b8'),('ล่าสุด','b','#22c55e')]),70,230,940,0.1,
      anim=[dict(type='bar',sel='.ab',at=2.6,to=25.8,d=0.6),dict(type='count',sel='.an',at=2.6,**{'from':0},to=97,d=0.6,pre='$',post='M'),
            dict(type='bar',sel='.bb',at=4.0,to=100,d=0.9),dict(type='count',sel='.bn',at=4.0,**{'from':0},to=376,d=0.9,pre='$',post='M')])],
    kt=[P('≈ 3.9 เท่า',5.0,x=760,y=830,bg='#facc15',size=64,anim='slam',rot=-4)],
    chars=[C([[0,'t_explain']],840,1830,470,sp='b'),C([[0,'w3_happy']],220,1830,380,sp='w')],foot=FOOT))
  S.append(dict(bg=['rays','#1e3a8a','#0b1640'],tr='slide',capY=1300,punch=[0.5,3.9],
    kt=[K('ต้องทำเงินได้',0.1,y=300,size=90),K('',0.5,y=500,size=220,c='#facc15',font='Outfit',anim='slam',count=[0,18,0.7],pre='~$',post='M'),
        K('ต่อ 1 เมกะวัตต์ (MW)',1.3,y=690,size=80),P('คำนวณโดย อ.Shay',2.0,y=850,bg='#fff',size=48),P('ใกล้ที่ทำได้ใน Q3 แล้ว',3.9,y=980,bg='#4ade80',size=54,anim='slam',rot=-2)],
    chars=[C([[0,'t_key']],840,1830,470,sp='b'),C([[0,'w3_think']],220,1830,380,sp='w')],foot=FOOT))
  S.append(dict(bg=['grad','#b91c1c','#2a0606'],tr='slide',capY=1270,punch=[2.2],shake=[[2.2,0.35,16]],
    phone=dict(img='D_chart',y0=0,y1=205,x=540,y=300,w=860,tilt=16,at=0.2,rot=-1),
    kt=[P('ฟังดูดีนะพี่…',0.05,y=230,bg='#fff',size=50),K('แต่หุ้นยังต่ำกว่าเดือน มิ.ย.',1.5,y=830,size=74),K('~60%',2.2,y=990,size=200,c='#ff4d4d',font='Outfit',anim='slam',rot=-3)],
    chars=[C([[0,'w3_point']],230,1830,440,sp='w'),C([[0,'t_phone']],850,1830,420,sp='b')],
    foot='กราฟจากแอปออมที ณ 23 ธ.ค. 69 · ตัวเลข ~60% จากบทความ'))
  S.append(dict(bg=['speed','#fca5a5','#7f1d1d'],tr='zoom',nocap=True,punch=[0.5,2.15],shake=[[0.5,0.45,24]],
    kt=[K('จุดที่หลายคน',0.05,y=330,size=100),K('มองข้าม!',0.5,y=510,size=180,c='#ff4d4d',anim='slam',rot=-3,wob=True),
        P('บริษัทออกหุ้นใหม่ ~25 ล้านหุ้น',2.15,y=760,bg='#facc15',size=58,anim='slam',rot=2)],
    chars=[C([[0,'t_shock']],820,1830,560,sp='b'),C([[0,'w3_shock']],230,1830,420,sp='w')],foot=FOOT))
  S.append(dict(bg=['grad','#6d28d9','#1e0b3d'],tr='slide',capY=1330,punch=[3.2,5.7],
    panels=[PN(bars('ประมาณการของ อ.Shay (ปีนี้)',[('รายได้','a','#22c55e'),('รายได้ต่อหุ้น','b','#ef4444')],'หุ้นเพิ่ม = รายได้ถูกแบ่งให้คนมากขึ้น'),70,420,940,2.4,frm='d',
      anim=[dict(type='bar',sel='.ab',at=3.2,to=100,d=0.8),dict(type='count',sel='.an',at=3.2,**{'from':0},to=34,d=0.8,post='%'),
            dict(type='bar',sel='.bb',at=5.7,to=47,d=0.7),dict(type='count',sel='.bn',at=5.7,**{'from':0},to=16,d=0.7,post='%')])],
    kt=[P('ยังขายหุ้นเพิ่มได้อีก ถึง $1,000M',0.1,y=250,bg='#fff',size=50,anim='slam')],
    chars=[C([[0,'t_explain']],850,1830,460,sp='b'),C([[0,'w3_worry']],220,1830,380,sp='w')],foot=FOOT))
  def pie(n,size,cls):
    stops=','.join(f'#fbbf24 {i*360/n+1.5}deg {(i+1)*360/n-1.5}deg,#78350f {(i+1)*360/n-1.5}deg {(i+1)*360/n+1.5}deg' for i in range(n))
    return f'<div class="{cls}" style="width:{size}px;height:{size}px;border-radius:50%;background:conic-gradient({stops});border:8px solid #78350f;margin:0 auto"></div>'
  cake=('<div style="display:flex;align-items:flex-end;justify-content:space-around;padding:30px 20px 10px">'
        f'<div><div style="height:420px;display:flex;align-items:flex-end">{pie(4,240,"p1")}</div><div style="font:800 44px Anuphan;padding-top:12px">ก่อน · 4 คน</div></div>'
        f'<div><div style="height:420px;display:flex;align-items:flex-end">{pie(10,400,"p2")}</div><div style="font:800 44px Anuphan;padding-top:12px">ตอนนี้ · 10 คน</div></div></div>'
        '<div style="font:600 30px Anuphan;color:#64748b;padding:4px 20px 22px">ภาพเปรียบเทียบเพื่อเข้าใจง่าย ไม่ใช่ตัวเลขจริง</div>')
  S.append(dict(bg=['dots','#fde68a','#92400e'],tr='zoom',nocap=True,punch=[1.0,2.2],
    panels=[PN(cake,90,420,900,0.1,anim=[dict(type='show',sel='.p1',at=0.2),dict(type='show',sel='.p2',at=1.0)])],
    kt=[K('อ๋อ!',0.05,y=250,size=130,c='#facc15',anim='slam'),P('เค้กใหญ่ขึ้น',1.0,x=330,y=380,bg='#4ade80',size=52,anim='slam',rot=-3),
        P('แต่คนแบ่งเยอะขึ้น!',2.2,y=1150,bg='#ef4444',c='#fff',size=60,anim='slam',rot=2)],
    chars=[C([[0,'w3_think'],[1.0,'w3_point']],540,1830,520,sp='w',focus=False)]))
  S.append(dict(bg=['grad','#0f766e','#042f2e'],tr='slide',capY=1300,punch=[1.6,3.8],
    panels=[PN(bars('ขายได้ $100 เหลือหลังหักต้นทุนขาย',[('เดิม','a','#22c55e'),('ตอนนี้','b','#f59e0b')]),70,250,940,0.3,
      anim=[dict(type='bar',sel='.ab',at=1.6,to=60,d=0.7),dict(type='count',sel='.an',at=1.6,**{'from':0},to=60,d=0.7,pre='$'),
            dict(type='bar',sel='.bb',at=3.8,to=50,d=0.7),dict(type='count',sel='.bn',at=3.8,**{'from':0},to=50,d=0.7,pre='~$')])],
    kt=[P('ใช่เลย!',0.05,y=200,bg='#4ade80',size=54,anim='slam')],
    chars=[C([[0,'t_thumb'],[1.4,'t_explain']],840,1830,460,sp='b'),C([[0,'w3_think']],220,1830,380,sp='w')],foot=FOOT))
  S.append(dict(bg=['grad','#334155','#0f172a'],tr='zoom',capY=1390,punch=[0.05],
    phone=dict(img='D_risk',y0=0,y1=267,x=540,y=560,w=860,tilt=-14,at=1.4,rot=1),
    kt=[P('สิ่งที่ต้องติดตาม',0.05,y=210,bg='#facc15',size=56,anim='slam'),K('ลูกค้า AI ซื้อบริการอื่นเพิ่มไหม?',0.5,y=380,size=70),
        P('ในแอป: การ์ดความเสี่ยงของหุ้นตัวนั้น',1.6,y=1140,bg='#fff',size=42)],
    chars=[C([[0,'t_explain']],860,1830,400,sp='b'),C([[0,'w3_think']],210,1830,340,sp='w')],foot='การ์ดความเสี่ยงจากแอปออมที ณ 23 ธ.ค. 69'))
  rows=[(15,109),(116,249),(259,368),(380,488),(500,587)]
  S.append(ladder('D_lad',[1.9,2.4,2.9,3.4,3.9],'ข่าวดีข่าวร้ายปนกัน','งบ 30,000 → 5 ไม้',rows))
  S.append(cta_shot('ข่าวปนกัน ก็ช้อนเป็นไม้ได้!'))
  CH={('b',0):['ดิจิทัลโอเชียน','คาดรายได้ปี 2027','จากโตราว 30%','!เป็น 60% ขึ้นไป!','ทั้งที่แผนศูนย์ข้อมูล','แทบไม่เปลี่ยน'],
      ('w',0):['หา!','โตเพิ่มเท่าตัว ได้ยังไง?'],
      ('b',1):['รายได้จากลูกค้า AI','คิดเป็นยอดต่อปี','จาก 97 ล้านดอลลาร์','เป็น 376 ล้านดอลลาร์!','อ.Shay คำนวณว่า','ต้องได้ราว 18 ล้านดอลลาร์','ต่อเมกะวัตต์','ใกล้ที่ทำได้ในไตรมาส 3'],
      ('w',1):['ฟังดูดีนะพี่','แล้วทำไมหุ้นยังต่ำกว่า','ตอน มิ.ย. ราว 60%?'],
      ('b',2):['!นี่คือจุดที่หลายคนมองข้าม!','ออกหุ้นใหม่ราว 25 ล้านหุ้น','ยังขายหุ้นเพิ่มได้อีก','ถึง 1,000 ล้านดอลลาร์','อ.Shay ประเมินว่า','รายได้ปีนี้อาจโต 34%','!แต่รายได้ต่อหุ้นโตแค่ 16%'],
      ('w',2):['อ๋อ!','เค้กใหญ่ขึ้น','แต่คนแบ่งเยอะขึ้นด้วย!'],
      ('b',3):['ใช่เลย!','ขายได้ 100 ดอลลาร์','เคยเหลือ 60 หลังหักต้นทุนขาย','!ตอนนี้เหลือราว 50','ต้องดูว่าลูกค้า AI','จะซื้อบริการอื่นเพิ่มได้ไหม','โดยไม่ต้องซื้อเครื่องเพิ่มทุกครั้ง'],
      ('w',3):['ข่าวดีข่าวร้ายปนกัน','หนูขอวางไม้ช้อนไว้ก่อน','ไม่รีบซื้อหมดทีเดียว!']}
else:
  cuts=[0,4.13,7.27,11.48,18.26,20.79,25.23,31.17,34.74,40.70,44.24]
  FOOT='เนื้อหาจากบทความของ อ.Shay · ไม่ใช่คำแนะนำการลงทุน'
  grid='<div style="display:grid;grid-template-columns:repeat(10,1fr);gap:12px;padding:26px">'+''.join(f'<div class="g{i}" style="aspect-ratio:1;border-radius:10px;background:#0b0f0d;border:5px solid #4ade80;opacity:0"></div>' for i in range(50))+'</div>'
  S.append(dict(bg=['speed','#86efac','#052e16'],flash=False,nocap=True,punch=[0.95,2.8],shake=[[2.8,0.4,20]],
    panels=[PN(grid,90,560,900,0.0,anim=[dict(type='show',sel=f'.g{i}',at=0.95+i*0.03) for i in range(50)])],
    kt=[K('ชิป AI',0.9,y=300,size=130,c='#facc15',anim='slam'),K('หลักพันตัว',1.7,y=450,size=100,anim='up'),K('คุยกันยังไง?',2.8,y=1120,size=130,c='#facc15',anim='slam',rot=-3)],
    chars=[C([[0,'w3_think'],[2.8,'w3_shock']],230,1830,440,sp='w',marks=[[2.9,'?',1.2,160]]),C([[0,'t_explain']],850,1830,420,sp='b')],foot=FOOT))
  S.append(dict(bg=['rays','#1e3a8a','#0b1640'],tr='zoom',capY=1250,punch=[0.1],
    kt=[K('Astera Labs',0.1,y=380,size=140,font='Outfit',anim='slam'),P('ALAB · ทำให้ชิป AI คุยกันได้',0.9,y=560,size=54)],
    chars=[C([[0,'t_explain']],820,1830,600,sp='b'),C([[0,'w3_happy']],230,1830,420,sp='w')],foot=FOOT))
  def chip(n): return ''.join('<div style="width:64px;height:64px;border-radius:10px;background:#1e293b;border:5px solid #4ade80;display:grid;place-items:center;font:800 18px Outfit;color:#4ade80">GPU</div>' for _ in range(n))
  def tag(cls,name,desc,col,css): return f'<div class="{cls}" style="position:absolute;{css};background:{col};border:6px solid #0b0f0d;border-radius:20px;padding:6px 16px 10px;opacity:0;text-align:left"><div style="font:800 40px Outfit">{name}</div><div style="font:700 28px Anuphan">{desc}</div></div>'
  rack=lambda x: f'<div style="position:absolute;left:{x}px;top:250px;width:250px;height:420px;border:7px solid #0b0f0d;border-radius:20px;background:#f1f5f9;display:flex;flex-wrap:wrap;gap:16px;padding:22px;align-content:flex-start">{chip(6)}</div>'
  dia=('<div style="position:relative;height:900px">'
       '<div style="position:absolute;left:60px;top:200px;font:800 34px Anuphan">ตู้ที่ 1</div><div style="position:absolute;left:600px;top:200px;font:800 34px Anuphan">ตู้ที่ 2</div>'
       +rack(60)+rack(600)+
       '<div class="lk1" style="position:absolute;left:330px;top:450px;width:250px;height:14px;background:#a855f7;border-radius:7px;opacity:0"></div>'
       +tag('sc','Scorpio','เชื่อม GPU ในตู้','#4ade80','left:30px;top:30px')
       +tag('ar','Aries','ช่วยให้สัญญาณชัด','#93c5fd','left:520px;top:30px')
       +tag('ta','Taurus','ข้ามตู้ ส่งข้อมูลเร็ว','#d8b4fe','left:290px;top:500px')
       +tag('le','Leo','ให้ชิปใช้หน่วยความจำเพิ่ม','#fde68a','left:30px;top:700px')
       +tag('co','COSMOS','ซอฟต์แวร์คอยเฝ้าระบบ','#fca5a5','left:520px;top:700px')+'</div>')
  S.append(dict(bg=['grad','#0e7490','#082f49'],tr='slide',capY=1300,punch=[0.05,2.55],
    panels=[PN(dia,60,220,960,0.0,anim=[dict(type='show',sel='.sc',at=0.05),dict(type='show',sel='.ar',at=2.55)])],
    chars=[C([[0,'t_explain']],880,1830,400,sp='b'),C([[0,'w3_think']],200,1830,340,sp='w')],foot='ชื่อสินค้าและหน้าที่ตามบทความ · ภาพประกอบเพื่อเข้าใจง่าย'))
  S.append(dict(bg=['grad','#0e7490','#082f49'],flash=False,capY=1300,punch=[0.05,2.82,4.96],
    panels=[PN(dia,60,220,960,-1,anim=[dict(type='show',sel='.sc',at=-1),dict(type='show',sel='.ar',at=-1),dict(type='show',sel='.lk1',at=0.05),dict(type='show',sel='.ta',at=0.05),
            dict(type='show',sel='.le',at=2.82),dict(type='show',sel='.co',at=4.96)])],
    chars=[C([[0,'t_explain'],[2.8,'t_key']],880,1830,400,sp='b'),C([[0,'w3_think'],[4.9,'w3_happy']],200,1830,340,sp='w')],foot='ชื่อสินค้าและหน้าที่ตามบทความ · ภาพประกอบเพื่อเข้าใจง่าย'))
  S.append(dict(bg=['rays','#312e81','#0b0a2e'],tr='zoom',nocap=True,punch=[0.9],
    kt=[K('ชื่อเหมือน',0.85,y=380,size=110),K('กลุ่มดาว!',1.15,y=570,size=180,c='#facc15',anim='slam',rot=-3,wob=True)],conf=[dict(at=1.15,x=540,y=600)],
    chars=[C([[0,'w3_party']],540,1830,760,enter='jump',sp='w',focus=False,marks=[[1.1,'✦',1.4,180]]),C([[0,'t_wink']],900,1830,360,sp='b')]))
  S.append(dict(bg=['speed','#86efac','#052e16'],tr='slide',capY=1300,punch=[1.4,2.6],
    kt=[K('เชื่อม GPU',0.6,y=330,size=100),K('หลักสิบ',1.4,x=280,y=580,size=130,anim='left'),K('→',2.2,y=580,size=130,c='#facc15'),K('หลักพัน!',2.6,x=800,y=580,size=150,c='#4ade80',anim='slam',rot=-3)],
    chars=[C([[0,'t_explain']],840,1830,500,sp='b'),C([[0,'w3_happy']],220,1830,400,sp='w')],foot=FOOT))
  op=('<div style="padding:30px 34px;font:700 54px/1.5 Anuphan;text-align:left">อ.Shay มองว่า ตลาดอาจยัง<span style="background:#fde68a">ประเมินต่ำไป</span> '
      'ว่าแอสเทอร่าจะทำ<span style="background:#bbf7d0">รายได้ต่อเซิร์ฟเวอร์ AI</span> ได้แค่ไหน</div>')
  S.append(dict(bg=['grad','#9d174d','#3b0820'],tr='zoom',capY=1300,punch=[0.1],
    panels=[PN(op,90,380,900,0.3,frm='d')],kt=[P('ความเห็นของผู้เขียน',0.1,y=260,bg='#f472b6',c='#fff',size=54,anim='slam',rot=-2)],
    chars=[C([[0,'t_explain']],850,1830,460,sp='b'),C([[0,'w3_think']],220,1830,380,sp='w')],foot='ยังไม่มีตัวเลขรายได้ยืนยันในบทความ'))
  S.append(dict(bg=['dots','#c4b5fd','#3b0764'],tr='slide',nocap=True,punch=[0.6,1.3],
    kt=[P('ข้อเท็จจริง?',0.6,x=300,y=460,bg='#4ade80',size=70,anim='left',rot=-4),P('ความเห็น?',1.3,x=780,y=640,bg='#f472b6',c='#fff',size=70,anim='right',rot=4)],
    chars=[C([[0,'w3_think']],540,1830,760,enter='jump',sp='w',focus=False,marks=[[0.4,'?',2.6,190]])]))
  chk=('<div style="padding:24px 30px;text-align:left;font:700 44px/1.45 Anuphan">'
       '<div class="c1" style="opacity:0">✓ สินค้า 5 ตัว: <span style="color:#16a34a">มีในบทความ</span></div>'
       '<div class="c2" style="opacity:0">✗ ตัวเลขรายได้: <span style="color:#dc2626">บทความไม่มี</span></div>'
       '<div class="c3" style="opacity:0">! ตลาดประเมินต่ำ: <span style="color:#db2777">ความเห็นผู้เขียน</span></div></div>')
  S.append(dict(bg=['grad','#15803d','#052e16'],tr='zoom',capY=1300,punch=[0.05,1.0,4.5],
    panels=[PN(chk,70,420,940,0.4,frm='d',anim=[dict(type='show',sel='.c1',at=0.6),dict(type='show',sel='.c2',at=1.0),dict(type='show',sel='.c3',at=2.6)])],
    kt=[K('ถูกต้อง!',0.05,y=270,size=140,c='#4ade80',anim='slam'),P('รอตัวเลขจริงก่อน',4.5,y=900,bg='#facc15',size=58,anim='slam',rot=-2)],
    chars=[C([[0,'t_thumb']],850,1830,460,sp='b'),C([[0,'w3_happy']],220,1830,380,sp='w')]))
  rows=[(15,110),(118,226),(236,348),(356,488),(497,606)]
  S.append(ladder('A_lad',[0.6,1.0,1.4,1.8,2.2],'ระหว่างนี้…','แบ่งเงินเป็นไม้ ดีกว่าทุ่มก้อนเดียว',rows))
  S[-1]['kt'][1]['x']=540;S[-1]['kt'][1]['size']=44
  S.append(cta_shot('รอตัวเลขจริง แล้วค่อยช้อนเป็นไม้!'))
  CH={('w',0):['พี่ทุน','ชิป AI เป็นพันตัว','มันคุยกันยังไงอะ?'],
      ('b',0):['นั่นแหละธุรกิจของแอสเทอร่าแล็บส์!','ในตู้ Scorpio','เชื่อม GPU ให้ทำงานร่วมกัน','Aries ช่วยให้สัญญาณชัด','ข้ามตู้ Taurus','ช่วยส่งข้อมูลเร็วขึ้น','Leo ให้ชิปใช้หน่วยความจำเพิ่ม','COSMOS คอยเฝ้าระบบ'],
      ('w',1):['555','ชื่อเหมือนกลุ่มดาวเลย!'],
      ('b',1):['ฮ่าๆ ใช่','จากเชื่อม GPU หลักสิบ','ขยับไปหลักพัน','อ.Shay มองว่า','ตลาดยังประเมินต่ำไป','ว่าจะทำรายได้ต่อเซิร์ฟเวอร์','ได้อีกแค่ไหน'],
      ('w',2):['แต่อันนั้น','เป็นความเห็นของอาจารย์','ใช่มั้ยพี่?'],
      ('b',2):['ถูกต้อง!','ส่วนนี้บทความไม่มีตัวเลขรายได้','เป็นมุมมองล้วน','ต้องรอตัวเลขจริงประกอบ','ระหว่างนี้ ใช้ไม้ช้อนแบ่งเงิน','ดีกว่าทุ่มก้อนเดียว!']}
for i,s in enumerate(S): s['t0']=cuts[i]; s['t1']=cuts[i+1] if i+1<len(S) else TOTAL
assert len(S)==len(cuts),(len(S),len(cuts))
CAP=[]
for l in L:
  ws=CH[(l['sp'],l['i'])];a,b=l['t0'],l['t1'];tot=sum(max(3,len(w)) for w in ws);t=a
  for w in ws: CAP.append([round(t,2),w,l['sp']]);t+=(b-a)*max(3,len(w))/tot
  CAP.append([round(b+0.04,2),None,l['sp']])
def rmsof(f):
  w=wave.open(f);sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
  return [round(min(1.0,float(np.sqrt(np.mean(x[int(k/FPS*sr):int(k/FPS*sr)+int(sr/FPS)]**2)))*8),3) for k in range(int(TOTAL*FPS))]
RW=rmsof(f'{KEY}_vo_w.wav');RB=rmsof(f'{KEY}_vo_b.wav')
cs=[]
for k in range(int(TOTAL*FPS)):
  t=k/FPS;sp=None
  for l in L:
    if l['t0']-0.1<=t<=l['t1']+0.15: sp=l['sp']
  cs.append(sp)
json.dump(dict(fps=FPS,total=TOTAL,shots=S,cap=CAP,rmsW=RW,rmsB=RB,curSp=cs),open(f'{KEY}_tl.json','w'),ensure_ascii=False)
print(KEY,len(S),'shots',TOTAL)
