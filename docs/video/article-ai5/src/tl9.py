# Timeline v9: one shot per beat, synced to the dialogue turns. Usage: python3 tl9.py V  (reads XV_lines.json)
import json,wave,numpy as np,sys
from caps9 import CAPS
FPS=30;SEC=sys.argv[1];KEY='X'+SEC
LJ=json.load(open(f'{KEY}_lines.json'));TOTAL=LJ['total'];L=LJ['lines']
def K(text,at,x=540,y=500,size=110,c='#fff',anim='pop',**kw): d=dict(text=text,at=at,x=x,y=y,size=size,c=c,anim=anim);d.update(kw);return d
def P(text,at,x=540,y=250,bg='#facc15',c='#0b0f0d',size=46,anim='pop',**kw): d=dict(text=text,at=at,x=x,y=y,bg=bg,c=c,size=size,anim=anim,pill=True);d.update(kw);return d
def C(poses,x,y,h,at=0,enter='pop',sp=None,**kw): d=dict(poses=poses,x=x,y=y,h=h,at=at,enter=enter,sp=sp);d.update(kw);return d
def PN(html,x,y,w,at,frm='pop',anim=None,rot=0): return {'x':x,'y':y,'w':w,'at':at,'from':frm,'html':html,'anim':anim or [],'rot':rot}
def bars(title,rows,sub='',lw=250):
  h=f'<div style="font:800 46px/1.3 Anuphan;padding:26px 30px 8px">{title}</div>'
  for lab,cl,col in rows:
    h+=(f'<div style="display:flex;align-items:center;gap:18px;padding:14px 30px"><div style="width:{lw}px;text-align:right;font:700 36px/1.2 Anuphan;color:#334155">{lab}</div>'
        f'<div style="flex:1;height:80px;background:#e2e8f0;border-radius:18px;overflow:hidden"><div class="{cl}b" style="height:100%;width:0;background:{col};border-radius:18px"></div></div>'
        f'<div class="{cl}n" style="width:230px;text-align:left;font:800 56px Outfit;color:#0b0f0d">0</div></div>')
  h+=f'<div style="font:600 30px/1.4 Anuphan;color:#64748b;padding:6px 30px 24px">{sub}</div>' if sub else '<div style="height:20px"></div>'
  return h
def card(title,items,col='#0b0f0d'):
  h=f'<div style="font:800 48px/1.3 Anuphan;padding:26px 34px 6px;text-align:left;color:{col}">{title}</div><div style="padding:6px 34px 26px;text-align:left">'
  for j,(a,b) in enumerate(items): h+=f'<div class="i{j}" style="font:700 42px/1.45 Anuphan;opacity:0;border-top:3px dashed #cbd5e1;padding:10px 0">{a} <b style="font-family:Outfit,Anuphan;font-weight:800">{b}</b></div>'
  return h+'</div>'
def shows(n,t0,step): return [dict(type='show',sel=f'.i{j}',at=t0+j*step) for j in range(n)]
CTA=('<div style="font:700 60px Anuphan;padding-top:26px">คอมเมนต์คำว่า</div><div class="w" style="display:inline-block;margin:14px 0 18px;font:800 170px/1.15 Anuphan;background:#facc15;border:9px solid #0b0f0d;border-radius:34px;padding:0 64px 18px">ออม</div>'
     '<div style="font:700 50px Anuphan;color:#334155;padding-bottom:30px">ดูไม้ช้อนหุ้นที่คุณสนใจ</div>')
DISC=('<div style="font:700 30px/1.45 Anuphan;color:#334155;padding:16px 22px 20px">ข้อมูลเพื่อการศึกษา ผู้ลงทุนควรประเมินความเสี่ยงก่อนตัดสินใจ<br>'
      'ตัวเลขบริษัทอ้างอิงบทความของ อ.Shay · ไม่ใช่คำแนะนำการลงทุน<br>แอปไม่ได้ซื้อขายแทน · เสียงและภาพตัวละครสร้างด้วย AI</div>')
F_ART='ตัวเลขตามบทความของ อ.Shay · ไม่ใช่คำแนะนำการลงทุน'
F_EST='ประมาณการของ อ.Shay (ผู้เขียน) · ไม่ใช่ตัวเลขจากบริษัท'
F_OPN='ความเห็นของผู้เขียนบทความ · ยังไม่ใช่ข้อเท็จจริง'
F_APP='หน้าจอจริงจากแอปออมที ณ 23 ธ.ค. 69'
F_ILL='ภาพประกอบเพื่อเข้าใจง่าย ไม่ใช่ข้อมูลจริง'
F_ASM='ตัวเลขสมมติของผู้เขียน ไม่ใช่ประมาณการรายได้'
NUM={'I':0,'V':1,'D':2,'A':3,'S':4,'C':5,'O':0}[SEC]
# ---- caption chunk times ----
CH=[[w for w in CAPS[SEC][i].split('|')] for i in range(len(L))]
assert len(CAPS[SEC])==len(L),(len(CAPS[SEC]),len(L))
def chunks(i):
  a,b=L[i]['t0'],L[i]['t1'];ws=CH[i];tot=sum(max(3,len(w.lstrip('!'))) for w in ws);t=a;out=[]
  for w in ws: out.append(t);t+=(b-a)*max(3,len(w.lstrip('!')))/tot
  return out
CT=[chunks(i) for i in range(len(L))]
def c(i,j=0,d=0.0): return CT[i][j]+d
CUR=[0.0]
def at(i,j=0,d=0.0): CUR[0]=c(i,j,d);return CUR[0]
def R(i,j=0,d=0.0): return round(c(i,j,d)-CUR[0],2)
def duo(w='w3_happy',b='t_explain',wh=380,bh=460,**kw): return [C(w if isinstance(w,list) else [[0,w]],220,1830,wh,sp='w',**kw),C(b if isinstance(b,list) else [[0,b]],850,1830,bh,sp='b',**kw)]
def solo(sp,pose,h=600,x=540,marks=None,enter='jump'): return [C(pose if isinstance(pose,list) else [[0,pose]],x,1830,h,enter=enter,sp=sp,focus=False,marks=marks or [])]
S=[]
def add(**s):
  s['t0']=CUR[0];kt=s.setdefault('kt',[])
  ch=s.get('chars',[])
  if len(ch)==1 and ch[0].get('focus') is False and ch[0]['h']>=560: s['capY']=1110
  for k in kt:
    if len(ch)==1 and ch[0].get('focus') is False and k.get('y',0)==500: k['y']=560
  if NUM: kt.append(P(f'หุ้นตัวที่ {NUM}/5',0,x=900,y=78,bg='#fff',size=30,anim='up',nosfx=True))
  S.append(s)
def ladder(img,rows,t_rows,top,pill,foot_extra=''):
  return dict(bg=['grad','#166534','#04140a'],tr='zoom',capY=1455,punch=[0.1,t_rows[0]],
   phone=dict(img=img,y0=0,y1=660,x=560,y=230,w=640,tilt=-18,at=0.1,hmax=1100,hl=[[t,14,r[0],358,r[1]-r[0]] for t,r in zip(t_rows,rows)]),
   kt=[K(top,0.05,y=150,size=74,c='#4ade80',anim='slam'),P(pill,t_rows[0]+0.2,x=390,y=1290,bg='#facc15',size=48,anim='slam',rot=-3)],
   foot=F_APP+' · ไม้ช้อน = เครื่องมือวางแผน ไม่ใช่การทำนายราคา'+foot_extra)
def lrows(runs,y0=820): return [((a-y0)/2.8-3,(b-y0)/2.8+2) for a,b in runs]
LR={'V':lrows([(875,1108),(1154,1444),(1490,1843),(1889,2242),(2288,2641)]),'D':lrows([(875,1108),(1154,1507),(1553,1843),(1889,2179),(2225,2458)]),
    'S':lrows([(875,1108),(1154,1444),(1490,1843),(1889,2242),(2288,2641)]),'C':lrows([(878,1111),(1157,1447),(1493,1846),(1892,2245),(2291,2641)])}
LR['A']=[(15,110),(118,226),(236,348),(356,488),(497,606)]
# ============================== sections ==============================
if SEC=='I':
  tick=['VRT','DOCN','ALAB','ASTS','CRDO']
  at(0,0);add(bg=['speed','#fca5a5','#2a0606'],flash=False,nocap=True,punch=[R(0,1),R(0,3)],shake=[[R(0,3),0.4,26]],
    kt=[K('พี่ทุน!',0.05,y=260,size=120,c='#facc15',anim='slam',rot=-3)]+[P(t,R(0,1)+j*0.12,x=200+(j%3)*340,y=470+(j//3)*130,bg='#fff',size=56,anim='slam',font='Outfit') for j,t in enumerate(tick)]
       +[K('กำไรโตเกือบเท่าตัว',R(0,2),y=800,size=84,c='#4ade80',anim='up'),K('แต่ราคาร่วงยับ!',R(0,3),y=990,size=130,c='#ff4d4d',anim='slam',rot=-2,wob=True)],
    chars=solo('w',[[0,'w3_shock']],h=560,x=270)+[C([[0,'t_think' if False else 't_explain']],860,1830,420,sp='b')],foot='ชื่อหุ้นและตัวเลขจากบทความของ อ.Shay')
  at(1,0);add(bg=['dots','#fde68a','#713f12'],tr='slide',capY=1250,punch=[0.05],kt=[K('ถูก?',0.05,x=330,y=520,size=200,c='#4ade80',anim='left',rot=-5),K('กับดัก?',0.4,x=760,y=760,size=170,c='#ff4d4d',anim='right',rot=4)],
    chars=duo('w3_think','t_wink'))
  at(2,0);add(bg=['rays','#facc15','#a16207'],tr='zoom',nocap=False,capY=1250,punch=[0.05,R(2,1)],kt=[K('ช้อนเลย!',R(2,1),y=520,size=200,c='#fff',anim='slam',rot=-4,wob=True)],
    conf=[dict(at=R(2,1),x=540,y=560)],chars=solo('w',[[0,'w3_party']],marks=[[0.1,'!',1.2,160]]))
  at(3,0);add(bg=['grad','#b91c1c','#2a0606'],tr='zoom',capY=1300,punch=[0.05,R(3,1)],shake=[[R(3,1),0.3,14]],
    kt=[K('ใจเย็น!',0.05,y=300,size=150,c='#facc15',anim='slam'),K('หุ้นลงเยอะ ≠ ถูกเสมอ',R(3,1),y=560,size=88,anim='up'),P('ต้องดูว่าทำไมลง',R(3,2),y=760,bg='#fff',size=56,anim='slam',rot=-2)],
    chars=duo('w3_worry',[[0,'t_shock'],[0.6,'t_explain']]))
  at(4,0);add(bg=['dots','#c4b5fd','#3b0764'],tr='slide',nocap=False,capY=1250,kt=[K('ดูยังไง?',0.05,y=520,size=170,c='#facc15',anim='slam',rot=-3)],
    chars=solo('w',[[0,'w3_think']],marks=[[0.1,'?',1.4,180]]))
  at(5,0);add(bg=['grad','#1e3a8a','#0b1640'],tr='zoom',capY=1300,punch=[0.05,R(5,3)],
    kt=[P('โพสต์ของ อ.Shay · 5 หุ้น',0.05,y=260,bg='#fff',size=54,anim='slam')]+[P(t,R(5,1)+j*0.15,x=160+j*190,y=480,bg='#4ade80' if j<4 else '#ff4d4d',c='#0b0f0d' if j<4 else '#fff',size=40,anim='pop',font='Outfit') for j,t in enumerate(tick)]
       +[K('ตัวสุดท้าย…',R(5,2),y=700,size=96,anim='up'),K('กับดักน่ากลัวที่สุด',R(5,3),y=880,size=100,c='#ff4d4d',anim='slam',rot=-2,wob=True)],
    chars=duo('w3_shock','t_key'))
  at(6,0);add(bg=['speed','#86efac','#052e16'],tr='zoom',capY=1250,punch=[0.05],kt=[K('ห้ามข้าม!',0.05,y=520,size=190,c='#facc15',anim='slam',rot=-4)],
    chars=solo('w',[[0,'w3_point']]))
  hl=('<div style="padding:22px 28px;text-align:left">'+''.join(f'<div class="i{j}" style="opacity:0;font:700 40px/1.4 Anuphan;padding:10px 0;border-top:3px dashed #cbd5e1">{x}</div>' for j,x in enumerate(
      ['Nasdaq ปิดเขียว 4 วันติด','สภาสหรัฐฯ โหวต 331 : 0 ห้ามขายชิป Blackwell ให้จีน','โดรน · นิวเคลียร์ · ดาวเทียม · ชิป']))+'</div>')
  at(7,0);add(bg=['grad','#334155','#0f172a'],tr='slide',capY=1330,punch=[0.05],
    panels=[PN(hl,70,330,940,0.1,frm='d',anim=[dict(type='show',sel='.i2',at=R(7,1)),dict(type='show',sel='.i0',at=R(8,1)),dict(type='show',sel='.i1',at=R(8,2))])],
    kt=[P('พาดหัวข่าวในบทความ',0.05,y=230,bg='#facc15',size=52,anim='slam')],chars=duo('w3_point','t_phone'),foot='พาดหัวตามบทความ · บทความไม่ได้ให้รายละเอียด')
  at(9,0);add(bg=['rays','#14532d','#052e16'],tr='zoom',capY=1300,punch=[0.05,R(9,2)],
    kt=[K('ไม่แต่งเพิ่ม',0.05,y=330,size=120,c='#fff',anim='slam'),P('ใช้เฉพาะที่บทความเขียน',0.5,y=520,bg='#4ade80',size=52),K('ไปตัวแรก!',R(9,2),y=760,size=150,c='#facc15',anim='slam',rot=-3)],
    chars=duo('w3_happy','t_thumb'))
elif SEC=='V':
  at(0,0);add(bg=['speed','#93c5fd','#0b1640'],flash=False,nocap=True,punch=[0.05],
    kt=[K('Vertiv',0.05,y=330,size=170,font='Outfit',anim='slam'),P('VRT · ระบบไฟ + ระบายความร้อน ศูนย์ข้อมูล',0.5,y=520,size=44)],chars=duo('w3_point','t_explain'),foot=F_ART)
  at(1,1);add(bg=['grad','#15803d','#052e16'],tr='zoom',capY=1300,punch=[R(1,1)+0.6,R(1,2)+0.9],
    panels=[PN(bars('กำไรต่อหุ้นที่ตลาดคาด (12 เดือนข้างหน้า)',[('เดิม','a','#94a3b8'),('ล่าสุด','b','#22c55e')]),70,250,940,0.05,
      anim=[dict(type='bar',sel='.ab',at=0.3,to=54,d=0.6),dict(type='count',sel='.an',at=0.3,**{'from':0},to=529,d=0.6,pre='$',post=''),
            dict(type='bar',sel='.bb',at=R(1,2),to=100,d=0.9),dict(type='count',sel='.bn',at=R(1,2),**{'from':0},to=981,d=0.9,pre='$')])],
    kt=[P('เกือบเท่าตัว!',R(1,3),x=760,y=780,bg='#facc15',size=60,anim='slam',rot=-4)],chars=duo('w3_happy','t_explain'),foot=F_ART)
  # count shows cents as integer -> fix with post: show 5.29 via custom text below
  S[-1]['panels'][0]['anim'][1].update(to=5.29,d=0.6);S[-1]['panels'][0]['anim'][3].update(to=9.81)
  at(3,0);add(bg=['grad','#b91c1c','#2a0606'],tr='slide',capY=1300,punch=[0.05,R(3,1)],shake=[[0.05,0.35,20]],
    panels=[PN(bars('ตลาดยอมจ่ายกี่เท่าของกำไร (P/E)',[('เดิม','a','#94a3b8'),('ตอนนี้','b','#ef4444')]),70,250,940,0.05,
      anim=[dict(type='bar',sel='.ab',at=R(3,1),to=100,d=0.6),dict(type='count',sel='.an',at=R(3,1),**{'from':0},to=31,d=0.6,post='x'),
            dict(type='bar',sel='.bb',at=0.15,to=58,d=0.6),dict(type='count',sel='.bn',at=0.15,**{'from':0},to=18,d=0.6,post='x')])],
    kt=[K('แปลกนะ!',R(3,2),x=780,y=820,size=110,c='#facc15',anim='slam',rot=-5)],chars=duo([[0,'w3_shock']],'t_think' if False else 't_wink'),foot=F_ART)
  at(4,0);add(bg=['dots','#93c5fd','#0b1640'],tr='zoom',capY=1300,punch=[R(5,0),R(5,1)],
    kt=[K('Vertiv ขายอะไร?',0.05,y=280,size=96,anim='slam'),P('ระบบจ่ายไฟ',R(5,0),x=320,y=520,bg='#facc15',size=60,anim='left',rot=-3),
        P('ระบบระบายความร้อน',R(5,1),x=700,y=680,bg='#93c5fd',size=60,anim='right',rot=3),K('ให้ศูนย์ข้อมูล',R(5,2),y=880,size=90,c='#4ade80',anim='up')],
    chars=duo('w3_think','t_explain'),foot=F_ART)
  at(6,0);add(bg=['grad','#0e7490','#082f49'],tr='slide',capY=1300,punch=[R(6,1),R(8,1)],shake=[[R(8,1),0.4,22]],
    panels=[PN(bars('ไฟที่ตู้เซิร์ฟเวอร์ 1 ตู้ใช้',[('ไม่กี่ปีก่อน','a','#94a3b8'),('รุ่นใหม่','b','#f97316')],'ตามบทความ'),70,240,940,0.05,
      anim=[dict(type='bar',sel='.ab',at=R(6,1),to=8,d=0.5),dict(type='count',sel='.an',at=R(6,1),**{'from':0},to=40,d=0.5,post=' kW'),
            dict(type='bar',sel='.bb',at=R(8,1),to=100,d=1.0),dict(type='count',sel='.bn',at=R(8,1),**{'from':0},to=500,d=1.0,post=' kW')])],
    kt=[P('แล้วตอนนี้ล่ะ?',R(7,0),x=300,y=830,bg='#fff',size=50,anim='slam'),P('ไฟมากขึ้น > 10 เท่า',R(9,0),x=700,y=830,bg='#facc15',size=56,anim='slam',rot=-3)],
    chars=duo([[0,'w3_think'],[R(9,0),'w3_shock']],'t_key'),foot=F_ART)
  at(9,1);add(bg=['rays','#facc15','#a16207'],tr='zoom',capY=1250,punch=[0.05],kt=[K('รวยแน่!',0.05,y=500,size=200,c='#fff',anim='slam',rot=-4,wob=True)],
    coins=[dict(at=0.1,x=540,y=700,n=14)],chars=solo('w',[[0,'w3_party']]))
  donut=('<div style="padding:24px 20px 10px;font:800 46px Anuphan">รายได้รวมปี 2025 ~$10.2B</div><div style="display:flex;align-items:center;justify-content:center;gap:40px;padding:10px 0 26px">'
         '<div style="width:380px;height:380px;border-radius:50%;background:conic-gradient(#ef4444 0 14deg,#cbd5e1 14deg 360deg);display:grid;place-items:center">'
         '<div style="width:220px;height:220px;border-radius:50%;background:#fff;display:grid;place-items:center;font:800 64px Outfit">&lt;4%</div></div>'
         '<div style="text-align:left;font:700 40px/1.5 Anuphan"><span style="color:#ef4444">■</span> ระบบน้ำหล่อเย็น<br><b style="font:800 56px Outfit">~$390M</b></div></div>')
  at(10,0);add(bg=['grad','#475569','#0f172a'],tr='slide',capY=1300,punch=[R(10,3),R(11,0)],
    kt=[K('ช้าก่อน…',0.05,y=230,size=110,c='#facc15',anim='slam',rot=-3)],panels=[PN(donut,90,380,900,R(10,1),frm='d')],
    chars=duo('w3_shock',[[0,'t_wink'],[R(10,1),'t_explain']]),foot=F_EST)
  at(12,0);add(bg=['dots','#cbd5e1','#334155'],tr='zoom',capY=1250,kt=[K('อ้าว…',0.05,y=500,size=200,c='#94a3b8',anim='pop')],chars=solo('w',[[0,'w3_worry']]))
  at(13,0);add(bg=['rays','#15803d','#052e16'],tr='slide',capY=1300,punch=[R(13,2),R(13,3)],
    kt=[P('แต่…',0.05,y=230,bg='#fff',size=56,anim='slam'),K('ยอดขายต่อ MW',R(13,1),y=440,size=100),K('×2',R(13,2),y=660,size=260,c='#4ade80',font='Outfit',anim='slam',wob=True),
        P('นี่แหละโอกาส',R(13,3),y=900,bg='#facc15',size=60,anim='slam',rot=-3)],chars=duo('w3_happy','t_thumb'),foot=F_EST)
  fear=card('ตลาดกลัว 2 เรื่อง',[('1) งบ AI ยังโต แต่<span style="color:#dc2626">โตช้าลง</span>',''),('→ หุ้นขายอุปกรณ์มักโดนก่อน',''),('2) ไฟแบบ <b>800V DC</b>',''),('→ อาจลดความต้องการเครื่องสำรองไฟ','')])
  at(14,0);add(bg=['grad','#7f1d1d','#2a0606'],tr='zoom',capY=1330,punch=[R(15,1),R(16,0)],
    kt=[K('ตลาดกลัวอะไร?',0.05,y=230,size=100,c='#facc15',anim='slam')],panels=[PN(fear,80,360,920,R(15,0),frm='d',anim=[dict(type='show',sel='.i0',at=R(15,1)),dict(type='show',sel='.i1',at=R(15,3)),dict(type='show',sel='.i2',at=R(16,0)),dict(type='show',sel='.i3',at=R(16,1))])],
    chars=duo('w3_worry','t_explain'),foot=F_ART)
  at(17,0);add(bg=['grad','#1e3a8a','#0b1640'],tr='slide',capY=1300,punch=[R(18,1),R(19,1),R(19,2)],shake=[[R(19,2),0.4,22]],
    panels=[PN(bars('JPMorgan · กำไรต่อหุ้น (EPS)',[('ปี 2028 คาด','a','#22c55e'),('กรณีชะลอ 2028','b','#f59e0b'),('กรณีชะลอ 2030','c','#ef4444')],lw=300),70,250,940,0.05,
      anim=[dict(type='bar',sel='.ab',at=R(18,1),to=100,d=0.6),dict(type='count',sel='.an',at=R(18,1),**{'from':0},to=13.31,d=0.6,pre='$'),
            dict(type='bar',sel='.bb',at=R(19,1),to=89,d=0.6),dict(type='count',sel='.bn',at=R(19,1),**{'from':0},to=11.9,d=0.6,pre='$'),
            dict(type='bar',sel='.cb',at=R(19,2),to=45,d=0.6),dict(type='count',sel='.cn',at=R(19,2),**{'from':0},to=6,d=0.6,pre='$')])],
    kt=[P('กรณีชะลอ = สมมติฐานของนักวิเคราะห์',R(19,0),y=960,bg='#fff',size=40)],chars=duo('w3_think',[[0,'t_phone'],[R(19,0),'t_shock']]),foot='ตัวเลขนักวิเคราะห์ตามที่บทความอ้าง')
  at(20,0);add(bg=['speed','#fca5a5','#7f1d1d'],tr='zoom',capY=1250,punch=[0.05],shake=[[0.05,0.4,26]],kt=[K('หายไปเกือบครึ่ง!',0.05,y=520,size=120,c='#ff4d4d',anim='slam',rot=-3,wob=True)],
    chars=solo('w',[[0,'w3_shock']],marks=[[0.1,'!',1.2,160]]))
  sell=card('สิ่งที่ อ.Shay ทำ (ตามบทความ)',[('ขาย','100 หุ้น @ $195.66'),('=','12.5% ของที่ถือ'),('ขาดทุน','6.97%'),('เหลือสัดส่วน','6%'),('ต้นทุนเฉลี่ย','$210.33')])
  at(21,0);add(bg=['grad','#334155','#0f172a'],tr='slide',capY=1360,punch=[R(22,0),R(23,0)],
    panels=[PN(sell,80,240,920,0.05,frm='d',anim=[dict(type='show',sel='.i0',at=R(22,0)),dict(type='show',sel='.i1',at=R(22,0)+0.3),dict(type='show',sel='.i2',at=R(22,1)),dict(type='show',sel='.i3',at=R(22,2)),dict(type='show',sel='.i4',at=R(22,2)+0.6)])],
    kt=[K('ยอมขาดทุน!?',R(23,0),x=540,y=1080,size=110,c='#facc15',anim='slam',rot=-3)],chars=duo([[0,'w3_think'],[R(23,0),'w3_shock']],'t_explain'),foot='การตัดสินใจของผู้เขียน ไม่ใช่คำแนะนำ')
  at(24,0);add(bg=['grad','#15803d','#052e16'],tr='zoom',capY=1300,punch=[R(25,1),R(25,3)],
    panels=[PN(bars('งานในมือ (backlog)',[('สิ้นปี 2025','a','#94a3b8'),('คาดสิ้นปี 2026','b','#22c55e')],'ตัวเลขปี 2026 = ประมาณการของผู้เขียน',lw=270),70,330,940,0.05,
      anim=[dict(type='bar',sel='.ab',at=R(25,1),to=47,d=0.6),dict(type='count',sel='.an',at=R(25,1),**{'from':0},to=15,d=0.6,pre='$',post='B'),
            dict(type='bar',sel='.bb',at=R(25,3),to=100,d=0.9),dict(type='count',sel='.bn',at=R(25,3),**{'from':32},to=32,d=0.1,pre='$22–',post='B')])],
    kt=[P('งบรอบหน้า: เปิดยอดงานในมือรายปี ครั้งแรก',0.05,y=230,bg='#facc15',size=42,anim='slam')],chars=duo('w3_happy','t_key'),foot=F_EST)
  at(26,0);S.append(ladder('V_lad',LR['V'],[R(27,0)+j*0.45 for j in range(5)],'หนูไม่ซื้อทีเดียว!','งบ 30,000 → 5 ไม้'));S[-1]['t0']=CUR[0]
  S[-1]['kt'].append(P(f'หุ้นตัวที่ 1/5',0,x=900,y=78,bg='#fff',size=30,anim='up',nosfx=True));S[-1]['chars']=duo('w3_point','t_spoon',wh=300,bh=370)
  at(28,0);add(bg=['grad','#1e3a8a','#0b1640'],tr='zoom',capY=1300,punch=[R(28,2)],
    kt=[K('เก่งมาก!',0.05,y=280,size=130,c='#4ade80',anim='slam'),P('ไม้ช้อน = ช่วยวางแผน',R(28,2),y=520,bg='#facc15',size=60,anim='slam',rot=-2),P('ไม่ได้ทำนายราคา',R(28,3),y=680,bg='#fff',size=60,anim='slam',rot=2)],
    chars=duo('w3_happy','t_spoon'))
elif SEC=='D':
  at(0,0);add(bg=['speed','#93c5fd','#0b1640'],flash=False,nocap=True,punch=[0.05],
    kt=[K('DigitalOcean',0.05,y=330,size=140,font='Outfit',anim='slam'),P('DOCN · คลาวด์สำหรับนักพัฒนา',0.5,y=500,size=48)],chars=duo('w3_think','t_explain'),foot=F_ART)
  at(1,0);add(bg=['speed','#86efac','#052e16'],tr='zoom',nocap=False,capY=1300,punch=[R(1,1),R(1,2)],shake=[[R(1,2),0.4,24]],
    kt=[P('คาดรายได้ปี 2027',0.05,y=250,size=56,anim='slam'),K('~30%',R(1,1),y=480,size=150,c='#94a3b8',font='Outfit',anim='pop',out=R(1,2)),
        K('60%+',R(1,2),y=560,size=300,c='#4ade80',font='Outfit',anim='slam',wob=True),P('แผนศูนย์ข้อมูลแทบไม่เปลี่ยน!',R(1,2)+0.9,y=860,bg='#facc15',size=50,anim='slam',rot=-2)],
    conf=[dict(at=R(1,2),x=540,y=600)],chars=duo('w3_shock','t_thumb'),foot=F_ART)
  at(2,0);add(bg=['dots','#f9a8d4','#831843'],tr='slide',capY=1250,punch=[0.05],kt=[K('หา!?',0.05,y=480,size=220,c='#facc15',anim='slam',rot=-4)],chars=solo('w',[[0,'w3_shock']],marks=[[0.1,'?',2.0,200]]))
  at(3,0);add(bg=['grad','#15803d','#052e16'],tr='zoom',capY=1300,punch=[R(3,2),R(5,0)],shake=[[R(5,0),0.35,18]],
    panels=[PN(bars('รายได้จากลูกค้า AI<br><span style="font-size:34px;color:#64748b">(คิดเป็นยอดต่อปี)</span>',[('ก่อน','a','#94a3b8'),('ล่าสุด','b','#22c55e')]),70,230,940,0.05,
      anim=[dict(type='bar',sel='.ab',at=R(3,2),to=25.8,d=0.6),dict(type='count',sel='.an',at=R(3,2),**{'from':0},to=97,d=0.6,pre='$',post='M'),
            dict(type='bar',sel='.bb',at=R(5,0),to=100,d=0.6),dict(type='count',sel='.bn',at=R(5,0),**{'from':0},to=376,d=0.6,pre='$',post='M')])],
    kt=[P('เป็นเท่าไหร่ๆ!?',R(4,0),x=330,y=880,bg='#fff',size=50,anim='slam',rot=-3),P('เกือบ 4 เท่า!',R(6,0),x=760,y=880,bg='#facc15',size=64,anim='slam',rot=3)],
    conf=[dict(at=R(6,0),x=540,y=700)],chars=duo([[0,'w3_think'],[R(4,0),'w3_point'],[R(6,0),'w3_party']],'t_explain'),foot=F_ART)
  at(7,0);add(bg=['rays','#1e3a8a','#0b1640'],tr='slide',capY=1300,punch=[R(7,2)],
    kt=[P('อ.Shay คำนวณ',0.05,y=230,bg='#fff',size=50,anim='slam'),K('ไฟเฉลี่ยปีหน้า ~110 MW',R(7,1),y=390,size=74,anim='up'),
        K('',R(7,2),y=600,size=220,c='#facc15',font='Outfit',anim='slam',count=[0,18,0.7],pre='~$',post='M'),K('ต่อ 1 MW',R(7,3),y=790,size=90)],
    chars=duo('w3_think','t_key'),foot=F_EST)
  at(8,0);add(bg=['speed','#86efac','#052e16'],tr='zoom',capY=1300,punch=[R(9,0),R(9,1)],
    kt=[K('ถ้าทำได้มากกว่านั้น?',0.05,y=260,size=84,anim='slam'),P('+$1M ต่อ MW',R(9,0),x=320,y=520,bg='#facc15',size=64,anim='left',rot=-3),K('→',R(9,0)+0.4,y=690,size=120,c='#fff'),
        K('',R(9,1),y=860,size=150,c='#4ade80',font='Outfit',anim='slam',count=[0,110,0.7],pre='+$',post='M/ปี')],
    chars=duo('w3_point','t_explain'),foot=F_EST)
  at(10,0);add(bg=['grad','#0f766e','#042f2e'],tr='slide',capY=1300,punch=[R(10,1),R(10,2)],
    panels=[PN(bars('ระยะเวลาคืนทุน (ลงทุน $35M/MW)',[('ขายบริการหลายอย่าง','a','#22c55e'),('แค่ให้เช่าการ์ดจอ','b','#94a3b8')],'ประมาณการของผู้เขียน',lw=330),70,280,940,0.05,
      anim=[dict(type='bar',sel='.ab',at=R(10,1),to=67,d=0.6),dict(type='count',sel='.an',at=R(10,1),**{'from':0},to=4,d=0.6,post=' ปี'),
            dict(type='bar',sel='.bb',at=R(10,2),to=100,d=0.6),dict(type='count',sel='.bn',at=R(10,2),**{'from':6},to=6,d=0.1,pre='5–',post=' ปี')])],
    chars=duo('w3_happy','t_explain'),foot=F_EST)
  at(11,0);add(bg=['rays','#facc15','#a16207'],tr='zoom',capY=1250,punch=[0.05],kt=[K('ต้องพุ่งแล้ว!',0.05,y=500,size=150,c='#fff',anim='slam',rot=-3,wob=True)],chars=solo('w',[[0,'w3_party']]))
  at(12,0);add(bg=['grad','#b91c1c','#2a0606'],tr='slide',capY=1270,punch=[R(12,2)],shake=[[R(12,2),0.35,16]],
    phone=dict(img='D_chart',y0=0,y1=205,x=540,y=300,w=860,tilt=16,at=0.1,rot=-1),
    kt=[P('นั่นแหละ…',0.05,y=230,bg='#fff',size=50),K('ต่ำกว่าเดือน มิ.ย.',R(12,1),y=830,size=80),K('~60%',R(12,2),y=990,size=200,c='#ff4d4d',font='Outfit',anim='slam',rot=-3)],
    chars=duo('w3_worry','t_phone'),foot='กราฟจากแอปออมที ณ 23 ธ.ค. 69 · ตัวเลข ~60% จากบทความ')
  at(13,0);add(bg=['dots','#f9a8d4','#831843'],tr='zoom',capY=1250,punch=[0.05],shake=[[0.05,0.3,20]],kt=[K('ทำไม!?',0.05,y=500,size=200,c='#facc15',anim='slam',rot=4)],chars=solo('w',[[0,'w3_shock']],marks=[[0.1,'!?',1.4,200]]))
  at(14,0);add(bg=['speed','#fca5a5','#7f1d1d'],tr='zoom',capY=1300,punch=[0.05,R(14,1),R(14,3)],shake=[[0.05,0.4,24]],
    kt=[K('จุดที่หลายคนมองข้าม!',0.05,y=270,size=90,c='#ff4d4d',anim='slam',rot=-2,wob=True),K('',R(14,1),y=500,size=180,c='#facc15',font='Outfit',anim='slam',count=[0,25,0.6],pre='~',post='M'),
        K('หุ้นใหม่',R(14,1)+0.6,y=660,size=80),P('ยังขายเพิ่มได้อีก ถึง $1,000M',R(14,3),y=860,bg='#fff',size=42,anim='slam',rot=2)],
    chars=duo('w3_shock','t_shock'),foot=F_ART)
  def pie(n,size,cls):
    stops=','.join(f'#fbbf24 {i*360/n+1.5}deg {(i+1)*360/n-1.5}deg,#78350f {(i+1)*360/n-1.5}deg {(i+1)*360/n+1.5}deg' for i in range(n))
    return f'<div class="{cls}" style="width:{size}px;height:{size}px;border-radius:50%;background:conic-gradient({stops});border:8px solid #78350f;margin:0 auto"></div>'
  cake=('<div style="display:flex;align-items:flex-end;justify-content:space-around;padding:30px 20px 10px">'
        f'<div><div style="height:420px;display:flex;align-items:flex-end">{pie(4,240,"p1")}</div><div style="font:800 44px Anuphan;padding-top:12px">ก่อน · 4 คน</div></div>'
        f'<div><div style="height:420px;display:flex;align-items:flex-end">{pie(10,400,"p2")}</div><div style="font:800 44px Anuphan;padding-top:12px">ตอนนี้ · 10 คน</div></div></div>'
        '<div style="font:600 30px Anuphan;color:#64748b;padding:4px 20px 22px">ภาพเปรียบเทียบเพื่อเข้าใจง่าย ไม่ใช่ตัวเลขจริง</div>')
  at(15,0);add(bg=['dots','#fde68a','#92400e'],tr='slide',capY=1360,punch=[R(16,1),R(16,2)],
    panels=[PN(cake,90,330,900,R(16,0),anim=[dict(type='show',sel='.p1',at=R(16,1)),dict(type='show',sel='.p2',at=R(16,2))])],
    kt=[K('แย่ตรงไหน?',0.05,y=220,size=110,c='#facc15',anim='slam'),P('แต่คนแย่งกินเยอะขึ้น!',R(16,2),y=1150,bg='#ef4444',c='#fff',size=56,anim='slam',rot=2)],
    chars=duo([[0,'w3_think'],[R(17,0),'w3_happy']],'t_wink'))
  at(17,0);add(bg=['rays','#fde68a','#92400e'],tr='zoom',capY=1250,punch=[0.05],kt=[K('อ๋อออ!',0.05,y=480,size=200,c='#facc15',anim='slam')],chars=solo('w',[[0,'w3_point']],marks=[[0.1,'!',1.2,160]]))
  at(18,0);add(bg=['grad','#6d28d9','#1e0b3d'],tr='slide',capY=1330,punch=[R(18,1),R(18,2)],
    panels=[PN(bars('ประมาณการของ อ.Shay (ปีนี้)',[('รายได้','a','#22c55e'),('รายได้ต่อหุ้น','b','#ef4444')],'หุ้นเพิ่ม = รายได้ถูกแบ่งให้คนมากขึ้น'),70,330,940,0.05,
      anim=[dict(type='bar',sel='.ab',at=R(18,1),to=100,d=0.8),dict(type='count',sel='.an',at=R(18,1),**{'from':0},to=34,d=0.8,post='%'),
            dict(type='bar',sel='.bb',at=R(18,2),to=47,d=0.7),dict(type='count',sel='.bn',at=R(18,2),**{'from':0},to=16,d=0.7,post='%')])],
    chars=duo('w3_worry','t_explain'),foot=F_EST)
  at(19,0);add(bg=['grad','#0f766e','#042f2e'],tr='zoom',capY=1330,punch=[R(20,1),R(20,2),R(20,4),R(20,5)],
    panels=[PN(bars('ขายได้ $100 เหลือหลังหักต้นทุนขาย',[('เดิม','a','#22c55e'),('ตอนนี้','b','#f59e0b')]),70,230,940,0.05,
      anim=[dict(type='bar',sel='.ab',at=R(20,1),to=60,d=0.6),dict(type='count',sel='.an',at=R(20,1),**{'from':0},to=60,d=0.6,pre='$'),
            dict(type='bar',sel='.bb',at=R(20,2),to=50,d=0.6),dict(type='count',sel='.bn',at=R(20,2),**{'from':0},to=50,d=0.6,pre='~$')]),
            PN(bars('ลูกค้า 25 รายใหญ่ / รายได้',[('เดิม','c','#94a3b8'),('ตอนนี้','e','#ef4444')]),70,640,940,R(20,3),frm='d',
      anim=[dict(type='bar',sel='.cb',at=R(20,5),to=37,d=0.5),dict(type='count',sel='.cn',at=R(20,5),**{'from':0},to=10,d=0.5,post='%'),
            dict(type='bar',sel='.eb',at=R(20,4),to=100,d=0.6),dict(type='count',sel='.en',at=R(20,4),**{'from':0},to=27,d=0.6,post='%')])],
    kt=[P('ต้องระวังอะไรอีก?',0.05,y=170,bg='#fff',size=44,anim='slam')],chars=duo('w3_think','t_explain',wh=300,bh=360),foot=F_ART)
  at(21,0);S.append(ladder('D_lad',LR['D'],[R(21,1)+j*0.4 for j in range(5)],'ข่าวดีข่าวร้ายปนกัน','งบ 30,000 → 5 ไม้'));S[-1]['t0']=CUR[0]
  S[-1]['kt'].append(P('หุ้นตัวที่ 2/5',0,x=900,y=78,bg='#fff',size=30,anim='up',nosfx=True));S[-1]['chars']=duo('w3_happy','t_spoon',wh=300,bh=370)
elif SEC=='A':
  grid='<div style="display:grid;grid-template-columns:repeat(10,1fr);gap:12px;padding:26px">'+''.join(f'<div class="g{i}" style="aspect-ratio:1;border-radius:10px;background:#0b0f0d;border:5px solid #4ade80;opacity:0"></div>' for i in range(50))+'</div>'
  at(0,0);add(bg=['speed','#86efac','#052e16'],flash=False,nocap=True,punch=[R(0,2),R(0,3)],shake=[[R(0,3),0.4,20]],
    panels=[PN(grid,90,560,900,0.0,anim=[dict(type='show',sel=f'.g{i}',at=R(0,2)+i*0.025) for i in range(50)])],
    kt=[K('ชิป AI',R(0,2),y=300,size=130,c='#facc15',anim='slam'),K('หลักพันตัว',R(0,2)+0.6,y=450,size=100,anim='up'),K('คุยกันยังไง?',R(0,3),y=1120,size=130,c='#facc15',anim='slam',rot=-3)],
    chars=[C([[0,'w3_think'],[R(0,3),'w3_shock']],230,1830,440,sp='w',marks=[[R(0,3)+0.1,'?',1.2,160]]),C([[0,'t_explain']],850,1830,420,sp='b')],foot=F_ILL)
  at(1,0);add(bg=['rays','#1e3a8a','#0b1640'],tr='zoom',capY=1250,punch=[0.05,R(1,2)],
    kt=[K('คำถามดี!',0.05,y=260,size=110,c='#4ade80',anim='slam'),K('Astera Labs',R(1,2),y=480,size=140,font='Outfit',anim='slam'),P('ALAB · ทำให้ชิป AI คุยกันได้',R(1,2)+0.5,y=660,size=52)],
    chars=duo('w3_happy','t_thumb'),foot=F_ART)
  def chip(n): return ''.join('<div style="width:64px;height:64px;border-radius:10px;background:#1e293b;border:5px solid #4ade80;display:grid;place-items:center;font:800 18px Outfit;color:#4ade80">GPU</div>' for _ in range(n))
  def tag(cls,name,desc,col,css): return f'<div class="{cls}" style="position:absolute;{css};background:{col};border:6px solid #0b0f0d;border-radius:20px;padding:6px 16px 10px;opacity:0;text-align:left"><div style="font:800 40px Outfit">{name}</div><div style="font:700 28px Anuphan">{desc}</div></div>'
  rack=lambda x: f'<div style="position:absolute;left:{x}px;top:250px;width:250px;height:420px;border:7px solid #0b0f0d;border-radius:20px;background:#f1f5f9;display:flex;flex-wrap:wrap;gap:16px;padding:22px;align-content:flex-start">{chip(6)}</div>'
  dia=('<div style="position:relative;height:900px">'
       '<div style="position:absolute;left:60px;top:200px;font:800 34px Anuphan">ตู้ที่ 1</div><div style="position:absolute;left:600px;top:200px;font:800 34px Anuphan">ตู้ที่ 2</div>'
       +rack(60)+rack(600)+'<div class="lk1" style="position:absolute;left:330px;top:450px;width:250px;height:14px;background:#a855f7;border-radius:7px;opacity:0"></div>'
       +tag('sc','Scorpio','เชื่อม GPU ในตู้','#4ade80','left:30px;top:30px')+tag('ar','Aries','ช่วยให้สัญญาณชัด','#93c5fd','left:520px;top:30px')
       +tag('ta','Taurus','ข้ามตู้ ส่งข้อมูลเร็ว','#d8b4fe','left:290px;top:500px')+tag('le','Leo','ให้ชิปใช้หน่วยความจำเพิ่ม','#fde68a','left:30px;top:700px')
       +tag('co','COSMOS','ซอฟต์แวร์คอยเฝ้าระบบ','#fca5a5','left:520px;top:700px')+'</div>')
  at(2,0);add(bg=['grad','#0e7490','#082f49'],tr='slide',capY=1300,punch=[R(2,1),R(2,3),R(3,0),R(3,2),R(3,3)],
    panels=[PN(dia,60,220,960,0.0,anim=[dict(type='show',sel='.sc',at=R(2,1)),dict(type='show',sel='.ar',at=R(2,3)),dict(type='show',sel='.lk1',at=R(3,0)),dict(type='show',sel='.ta',at=R(3,0)),
            dict(type='show',sel='.le',at=R(3,2)),dict(type='show',sel='.co',at=R(3,3))])],
    chars=duo([[0,'w3_think'],[R(3,3),'w3_happy']],[[0,'t_explain'],[R(3,0),'t_key']],wh=340,bh=400),foot='ชื่อสินค้าและหน้าที่ตามบทความ · ภาพประกอบเพื่อเข้าใจง่าย')
  at(4,0);add(bg=['rays','#312e81','#0b0a2e'],tr='zoom',capY=1250,punch=[0.05],kt=[K('กลุ่มดาว!',0.05,y=520,size=180,c='#facc15',anim='slam',rot=-3,wob=True)],conf=[dict(at=0.1,x=540,y=600)],
    chars=solo('w',[[0,'w3_party']],marks=[[0.1,'✦',1.4,180]]))
  at(5,0);add(bg=['speed','#86efac','#052e16'],tr='slide',capY=1300,punch=[R(5,1),R(5,2)],
    kt=[K('ใช่!',0.05,y=280,size=120,c='#4ade80',anim='slam'),K('GPU หลักสิบ',R(5,1),y=450,size=96,anim='left'),K('↓',R(5,2)-0.2,y=600,size=110,c='#facc15'),K('หลักพัน!',R(5,2),y=760,size=150,c='#4ade80',anim='slam',rot=-3),
        P('จุดเชื่อมยิ่งเยอะ',R(5,3),y=950,bg='#facc15',size=56,anim='slam')],chars=duo('w3_happy','t_wink'),foot=F_ART)
  op=('<div style="padding:30px 34px;font:700 54px/1.5 Anuphan;text-align:left">อ.Shay มองว่า ตลาดอาจยัง<span class="h1">ประเมินต่ำไป</span> '
      'ว่าแอสเทอร่าจะทำ<span class="h2">รายได้ต่อเซิร์ฟเวอร์ AI</span> ได้แค่ไหน</div>')
  at(6,0);add(bg=['grad','#9d174d','#3b0820'],tr='zoom',capY=1300,punch=[0.05,R(6,1)],
    panels=[PN(op,90,380,900,0.2,frm='d',anim=[dict(type='hl',sel='.h1',at=R(6,1),c='#fde68a'),dict(type='hl',sel='.h2',at=R(6,2),c='#bbf7d0')])],
    kt=[P('ความเห็นของผู้เขียน',0.05,y=260,bg='#f472b6',c='#fff',size=54,anim='slam',rot=-2)],chars=duo('w3_think','t_explain'),foot=F_OPN)
  at(7,0);add(bg=['dots','#c4b5fd','#3b0764'],tr='slide',capY=1250,punch=[R(7,1),R(7,2)],
    kt=[P('ข้อเท็จจริง?',R(7,1),x=300,y=460,bg='#4ade80',size=70,anim='left',rot=-4),P('ความเห็น?',R(7,2),x=780,y=640,bg='#f472b6',c='#fff',size=70,anim='right',rot=4)],
    chars=solo('w',[[0,'w3_think']],marks=[[0.2,'?',2.4,190]]))
  chk=('<div style="padding:24px 30px;text-align:left;font:700 44px/1.45 Anuphan">'
       '<div class="i0" style="opacity:0">✓ สินค้า 5 ตัว: <span style="color:#16a34a">มีในบทความ</span></div>'
       '<div class="i1" style="opacity:0">✗ ตัวเลขรายได้: <span style="color:#dc2626">บทความไม่มี</span></div>'
       '<div class="i2" style="opacity:0">! ตลาดประเมินต่ำ: <span style="color:#db2777">ความเห็นผู้เขียน</span></div></div>')
  at(8,0);add(bg=['grad','#15803d','#052e16'],tr='zoom',capY=1300,punch=[0.05,R(9,0),R(9,1)],
    panels=[PN(chk,70,420,940,0.3,frm='d',anim=[dict(type='show',sel='.i0',at=0.5),dict(type='show',sel='.i2',at=0.9),dict(type='show',sel='.i1',at=R(9,0))])],
    kt=[K('ถูกต้อง!',0.05,y=270,size=140,c='#4ade80',anim='slam'),P('รอตัวเลขจริงก่อน',R(9,1),y=900,bg='#facc15',size=58,anim='slam',rot=-2)],
    conf=[dict(at=0.1,x=540,y=300)],chars=duo('w3_happy','t_thumb'))
  at(9,2);S.append(ladder('A_lad',LR['A'],[R(9,2)+0.2+j*0.35 for j in range(5)],'ระหว่างนี้…','แบ่งเป็นไม้ ดีกว่าทุ่มก้อนเดียว'));S[-1]['t0']=CUR[0]
  for j,tt in enumerate(S[-1]['phone']['hl']): tt[0]=0.3+j*0.35
  S[-1]['kt'][1]['x']=540;S[-1]['kt'][1]['size']=44;S[-1]['kt'][1]['at']=0.4
  S[-1]['kt'].append(P('หุ้นตัวที่ 3/5',0,x=900,y=78,bg='#fff',size=30,anim='up',nosfx=True));S[-1]['chars']=duo('w3_happy','t_spoon',wh=300,bh=370)
elif SEC=='S':
  sats=('<div style="padding:24px 26px 10px;font:800 44px Anuphan">ดาวเทียมในวงโคจร</div><div style="display:grid;grid-template-columns:repeat(9,1fr);gap:14px;padding:10px 30px 26px">'
        +''.join(f'<div class="s{i}" style="aspect-ratio:1;border-radius:50%;background:{"#facc15" if i<13 else "#e2e8f0"};border:5px solid #0b0f0d;opacity:0"></div>' for i in range(45))+'</div>'
        '<div class="lg" style="font:700 36px Anuphan;padding:0 20px 24px;opacity:0"><span style="color:#ca8a04">●</span> มีแล้ว 13 &nbsp; <span style="color:#94a3b8">●</span> เป้า ~45 (กลางปี 2027)</div>')
  at(0,0);add(bg=['speed','#a5b4fc','#0b0a2e'],flash=False,nocap=True,punch=[R(0,1),R(0,3)],shake=[[R(0,3),0.35,20]],
    panels=[PN(sats,90,420,900,R(0,1),anim=[dict(type='show',sel=f'.s{i}',at=R(0,1)+i*0.05) for i in range(13)])],
    kt=[K('ดาวเทียมแค่ 13 ดวง',R(0,1),y=290,size=100,c='#facc15',anim='slam'),K('แต่ค่ายมือถือยักษ์เลือก!',R(0,3),y=1150,size=88,c='#4ade80',anim='slam',rot=-2)],
    chars=duo('w3_point','t_explain'),foot=F_ART)
  at(1,0);add(bg=['rays','#1e3a8a','#0b1640'],tr='zoom',capY=1300,punch=[0.05,R(1,1),R(1,3)],
    kt=[K('AST SpaceMobile',0.05,y=260,size=110,font='Outfit',anim='slam'),K('',R(1,1),y=430,size=150,c='#4ade80',font='Outfit',anim='slam',count=[0,17,0.5],pre='+',post='%'),
        P('AT&T',R(1,3),x=250,y=640,bg='#fff',size=56,anim='left',font='Outfit'),P('Verizon',R(1,3)+0.2,x=540,y=640,bg='#fff',size=56,anim='pop',font='Outfit'),P('T-Mobile',R(1,3)+0.4,x=840,y=640,bg='#fff',size=56,anim='right',font='Outfit'),
        P('บริษัทร่วมทุน → พันธมิตรดาวเทียมรายแรก',R(1,4),y=810,bg='#facc15',size=46,anim='slam',rot=-2)],chars=duo('w3_happy','t_explain'),foot=F_ART+' · ชื่อบริษัทเป็นตัวอักษร ไม่ใช้โลโก้')
  at(2,0);add(bg=['grad','#b91c1c','#2a0606'],tr='slide',capY=1270,punch=[R(2,1)],shake=[[R(2,1),0.35,16]],
    phone=dict(img='S_chart',y0=0,y1=205,x=540,y=300,w=860,tilt=16,at=0.05,rot=-1),
    kt=[K('ต่ำกว่าเดือน พ.ค.',0.3,y=830,size=80),K('~75%',R(2,1),y=990,size=200,c='#ff4d4d',font='Outfit',anim='slam',rot=-3)],chars=duo('w3_worry','t_phone'),foot='กราฟจากแอปออมที ณ 23 ธ.ค. 69 · ตัวเลข ~75% จากบทความ')
  at(3,0);add(bg=['dots','#fde68a','#713f12'],tr='zoom',capY=1250,punch=[0.05],kt=[K('ได้เงินเท่าไหร่?',0.05,y=500,size=120,c='#facc15',anim='slam',rot=-3)],chars=solo('w',[[0,'w3_think']],marks=[[0.1,'$',1.4,170]]))
  at(4,0);add(bg=['grad','#475569','#0f172a'],tr='slide',capY=1300,punch=[R(4,1),R(4,2),R(6,0)],shake=[[R(6,0),0.35,18]],
    kt=[P('สมมติเล่นๆ ของผู้เขียน',0.05,y=220,bg='#fff',size=48,anim='slam'),K('$1 / เดือน',R(4,1),x=300,y=420,size=96,font='Outfit',anim='left'),K('× 100 ล้านคน',R(4,2),x=760,y=560,size=90,anim='right'),
        P('เท่ากับ!?',R(5,0),y=700,bg='#facc15',size=56,anim='slam'),K('',R(6,0),y=880,size=170,c='#4ade80',font='Outfit',anim='slam',count=[0,1200,0.7],pre='$',post='M/ปี'),
        P('แค่สมมติ! การแบ่งรายได้จริงยังไม่ชัด',R(6,1),y=1060,bg='#ef4444',c='#fff',size=44,anim='slam',rot=-2)],
    chars=duo([[0,'w3_think'],[R(5,0),'w3_point'],[R(6,0),'w3_shock']],'t_explain'),foot=F_ASM)
  at(7,0);add(bg=['grad','#15803d','#052e16'],tr='zoom',capY=1300,punch=[R(7,1),R(7,2)],
    panels=[PN(bars('ผู้เขียนคาดรายได้ปี 2027',[('จากรัฐบาล','a','#22c55e'),('ทั้งหมด','b','#94a3b8')],'ประมาณการของผู้เขียน',lw=260),70,300,940,0.05,
      anim=[dict(type='bar',sel='.ab',at=R(7,1),to=62,d=0.6),dict(type='count',sel='.an',at=R(7,1),**{'from':0},to=375,d=0.6,pre='~$',post='M'),
            dict(type='bar',sel='.bb',at=R(7,2),to=100,d=0.6),dict(type='count',sel='.bn',at=R(7,2),**{'from':0},to=600,d=0.6,pre='~$',post='M')])],chars=duo('w3_think','t_key'),foot=F_EST)
  at(8,0);add(bg=['speed','#a5b4fc','#0b0a2e'],tr='slide',capY=1300,punch=[R(9,1),R(9,2)],
    panels=[PN(sats,90,330,900,0.05,anim=[dict(type='show',sel=f'.s{i}',at=0.1 if i<13 else R(9,1)+(i-13)*0.04) for i in range(45)]+[dict(type='show',sel='.lg',at=R(9,1))])],
    kt=[P('13 ดวง พอเหรอ?',0.05,y=230,bg='#fff',size=52,anim='slam'),P('ปล่อยเดือนละ 6 ดวง (เป้า)',R(9,2),y=1080,bg='#facc15',size=54,anim='slam',rot=-2)],
    chars=duo('w3_think','t_explain'),foot=F_ART)
  at(10,0);add(bg=['rays','#1e3a8a','#0b1640'],tr='zoom',capY=1300,punch=[R(10,0),R(10,2)],
    kt=[K('BlueBird 34+',0.05,y=300,size=120,font='Outfit',anim='slam'),P('ใช้ชิปของตัวเอง',R(10,1),y=490,bg='#fff',size=56,anim='slam'),
        K('',R(10,2),y=700,size=220,c='#4ade80',font='Outfit',anim='slam',count=[1,10,0.6],pre='~',post='x'),K('ประมวลผล',R(10,2)+0.5,y=880,size=70)],chars=duo('w3_shock','t_thumb'),foot=F_ART)
  at(11,0);add(bg=['dots','#fca5a5','#7f1d1d'],tr='slide',capY=1250,punch=[0.05],kt=[K('น่ากลัวสุดคือ?',0.05,y=500,size=130,c='#facc15',anim='slam',rot=-3)],chars=solo('w',[[0,'w3_worry']],marks=[[0.1,'?',1.4,170]]))
  risk=card('ความเสี่ยงหลัก (ตามบทความ)',[('ปล่อยช้า →','ใช้เงินนานขึ้น'),('อาจต้อง','ออกหุ้นเพิ่ม'),('คู่แข่งอาจ','กดราคาต่อ GB'),('อยากเห็น','New Glenn กลับมาบิน')],col='#b91c1c')
  at(12,0);add(bg=['grad','#7f1d1d','#2a0606'],tr='zoom',capY=1360,punch=[0.05,R(12,1),R(12,2),R(12,3),R(13,1)],shake=[[0.05,0.35,22]],
    kt=[K('ความล่าช้า!',0.05,y=230,size=130,c='#ff4d4d',anim='slam',rot=-2,wob=True)],
    panels=[PN(risk,80,380,920,0.4,frm='d',anim=[dict(type='show',sel='.i0',at=R(12,1)),dict(type='show',sel='.i1',at=R(12,2)),dict(type='show',sel='.i2',at=R(12,3)),dict(type='show',sel='.i3',at=R(13,1))])],
    chars=duo('w3_worry','t_explain'),foot=F_ART)
  at(14,0);S.append(ladder('S_lad',LR['S'],[R(14,2)+j*0.4 for j in range(5)],'ไม่ต้องไล่ราคา!','ราคาถึงไม้ไหน แอปเด้งเตือน'));S[-1]['t0']=CUR[0]
  S[-1]['kt'][1]['x']=540;S[-1]['kt'][1]['size']=44
  S[-1]['kt'].append(P('หุ้นตัวที่ 4/5',0,x=900,y=78,bg='#fff',size=30,anim='up',nosfx=True));S[-1]['chars']=duo('w3_point','t_spoon',wh=300,bh=370)
elif SEC=='C':
  at(0,0);add(bg=['grad','#1c1917','#000000'],flash=False,nocap=False,capY=1300,punch=[R(0,1)],shake=[[R(0,1),0.4,18]],
    kt=[K('ตัวสุดท้าย…',0.1,y=360,size=110,c='#e5e7eb',anim='up'),K('กับดัก',R(0,1),y=600,size=230,c='#ff4d4d',anim='slam',rot=-3,wob=True),K('น่ากลัวที่สุด',R(0,2),y=800,size=100,anim='up')],
    chars=duo('w3_worry','t_key'))
  at(1,0);add(bg=['dots','#57534e','#1c1917'],tr='zoom',capY=1250,kt=[K('ตัวอะไร?',0.05,y=500,size=150,c='#facc15',anim='slam')],chars=solo('w',[[0,'w3_worry']],marks=[[0.1,'?',1.4,170]]))
  ruler=('<div style="padding:24px 26px;font:800 44px Anuphan">สายทองแดง ส่งข้อมูลได้ดีราว</div><div style="position:relative;height:150px;margin:10px 40px 30px;background:#fde68a;border:6px solid #0b0f0d;border-radius:16px">'
         +''.join(f'<div style="position:absolute;left:{j*14.28}%;top:0;width:4px;height:{60 if j%7==0 else 34}px;background:#0b0f0d"></div><div style="position:absolute;left:calc({j*14.28}% - 12px);top:70px;font:800 40px Outfit">{j}</div>' for j in range(8))
         +'<div class="cu" style="position:absolute;left:0;top:118px;height:22px;width:100%;background:#b45309;border-radius:11px;opacity:0"></div></div><div style="font:800 64px Outfit;padding-bottom:24px">~6.5–7 m</div>')
  at(2,0);add(bg=['rays','#b45309','#431407'],tr='slide',capY=1300,punch=[0.05,R(2,3)],
    kt=[K('Credo',0.05,y=250,size=150,font='Outfit',anim='slam'),P('CRDO · สายทองแดงต่อเซิร์ฟเวอร์',R(2,1),y=420,size=50,anim='slam')],
    panels=[PN(ruler,90,540,900,R(2,2),frm='d',anim=[dict(type='show',sel='.cu',at=R(2,3))])],chars=duo('w3_think','t_explain',wh=330,bh=400),foot=F_ART)
  at(3,0);add(bg=['dots','#f9a8d4','#831843'],tr='zoom',capY=1250,punch=[0.05],kt=[K('ไม่แย่เหรอ?',0.05,y=500,size=140,c='#facc15',anim='slam',rot=3)],chars=solo('w',[[0,'w3_think']],marks=[[0.1,'?',1.4,170]]))
  split=('<div style="padding:24px 26px 6px;font:800 44px Anuphan">จุดเชื่อมเซิร์ฟเวอร์ ↔ อุปกรณ์เครือข่ายตัวแรก</div>'
         '<div style="display:flex;height:150px;margin:20px 34px 14px;border:6px solid #0b0f0d;border-radius:20px;overflow:hidden">'
         '<div class="i0" style="width:40%;background:#f59e0b;display:grid;place-items:center;font:800 56px Outfit;opacity:0">40%</div>'
         '<div class="i1" style="width:60%;background:#60a5fa;display:grid;place-items:center;font:800 56px Outfit;opacity:0">60%</div></div>'
         '<div style="display:flex;justify-content:space-between;padding:0 40px 26px;font:700 36px Anuphan"><span>ทองแดงถึง</span><span>ต้องใช้แสง / สายรุ่นใหม่</span></div>')
  at(4,0);add(bg=['grad','#1e3a8a','#0b1640'],tr='slide',capY=1300,punch=[R(4,2),R(5,0)],
    kt=[K('ตรงข้ามเลย!',0.05,y=260,size=120,c='#4ade80',anim='slam'),P('โอกาสของ Credo!',R(5,2),y=900,bg='#facc15',size=60,anim='slam',rot=-3)],
    panels=[PN(split,70,400,940,R(4,1),frm='d',anim=[dict(type='show',sel='.i0',at=R(4,2)),dict(type='show',sel='.i1',at=R(5,0))])],
    chars=duo('w3_happy','t_thumb'),foot='ตามงานวิจัยที่ผู้เขียนอ้างถึงในบทความ')
  at(6,0);add(bg=['grad','#15803d','#052e16'],tr='zoom',capY=1300,punch=[R(7,1),R(7,2)],
    panels=[PN(bars('กำไรต่อหุ้น (ปีบัญชี 2026 คาด)',[('ก่อน','a','#94a3b8'),('คาด','b','#22c55e')]),70,280,940,R(7,0),
      anim=[dict(type='bar',sel='.ab',at=R(7,2),to=50,d=0.5),dict(type='count',sel='.an',at=R(7,2),**{'from':0},to=2.63,d=0.5,pre='$'),
            dict(type='bar',sel='.bb',at=R(7,2)+0.6,to=100,d=0.7),dict(type='count',sel='.bn',at=R(7,2)+0.6,**{'from':0},to=5.31,d=0.7,pre='$')])],
    kt=[P('กำไรล่ะพี่?',0.05,y=200,bg='#fff',size=50,anim='slam'),P('~2 เท่า!',R(7,1),x=780,y=700,bg='#facc15',size=64,anim='slam',rot=-4)],chars=duo('w3_point','t_explain'),foot=F_ART)
  svg=('<svg viewBox="0 0 900 420" width="900" height="420"><polyline class="ln" points="60,330 300,330 520,40 840,250" fill="none" stroke="#ef4444" stroke-width="14" stroke-linejoin="round" stroke-linecap="round"/>'
       '<g font-family="Outfit" font-weight="800" font-size="46"><text x="40" y="300">$144</text><text x="470" y="30">$300</text><text x="770" y="320">$102</text></g>'
       '<g font-family="Anuphan" font-weight="700" font-size="32" fill="#475569"><text x="40" y="400">ต้นปี</text><text x="480" y="400">มิ.ย.</text><text x="770" y="400">ล่าสุด</text></g></svg>')
  at(8,0);add(bg=['grad','#b91c1c','#2a0606'],tr='slide',capY=1300,punch=[R(8,0),R(8,1)],shake=[[R(8,1),0.35,16]],
    panels=[PN('<div style="padding:20px 0 10px;font:800 44px Anuphan">ราคาหุ้น (ตามบทความ)</div>'+svg,90,330,900,0.05,frm='d')],
    kt=[K('แต่…',0.05,y=230,size=110,c='#facc15',anim='slam')],chars=duo('w3_shock','t_phone'),foot='ภาพประกอบจากตัวเลข 3 จุดในบทความ ไม่ใช่กราฟราคาจริง')
  at(9,0);add(bg=['speed','#86efac','#052e16'],tr='zoom',capY=1300,punch=[R(10,0),R(10,2)],shake=[[R(10,2),0.35,18]],
    kt=[P('แล้วปีหน้าล่ะ?',0.05,y=230,bg='#fff',size=52,anim='slam'),K('ผู้บริหารคาดรายได้ปีบัญชี 2027',R(10,0),y=430,size=70),
        K('',R(10,2),y=640,size=240,c='#4ade80',font='Outfit',anim='slam',count=[0,85,0.7],pre='>',post='%'),P('โตจากปีก่อน',R(10,2)+0.7,y=840,bg='#facc15',size=56)],
    conf=[dict(at=R(10,2),x=540,y=650)],chars=duo('w3_shock','t_thumb'),foot=F_ART)
  at(11,0);add(bg=['grad','#0f766e','#042f2e'],tr='slide',capY=1330,punch=[R(11,1),R(11,3)],
    panels=[PN(bars('ผู้เขียนคำนวณว่าต้องได้',[('ไตรมาส เม.ย.','a','#22c55e'),('อุปกรณ์แสง (เดิม)','b','#94a3b8'),('อุปกรณ์แสง (ต้องได้)','c','#60a5fa')],'ประมาณการของผู้เขียน',lw=330),70,260,940,0.05,
      anim=[dict(type='bar',sel='.ab',at=R(11,1),to=100,d=0.6),dict(type='count',sel='.an',at=R(11,1),**{'from':0},to=800,d=0.6,pre='$',post='M+'),
            dict(type='bar',sel='.bb',at=R(11,2),to=12,d=0.4),dict(type='count',sel='.bn',at=R(11,2),**{'from':0},to=100,d=0.4,pre='<$',post='M'),
            dict(type='bar',sel='.cb',at=R(11,3),to=37,d=0.6),dict(type='count',sel='.cn',at=R(11,3),**{'from':0},to=300,d=0.6,pre='~$',post='M')])],
    chars=duo('w3_think','t_key'),foot=F_EST)
  at(12,0);add(bg=['grad','#1c1917','#000'],tr='zoom',capY=1250,punch=[0.05],kt=[K('กับดักล่ะ?',0.05,y=500,size=150,c='#ff4d4d',anim='slam',rot=-3)],chars=solo('w',[[0,'w3_worry']],marks=[[0.1,'!',1.2,160]]))
  at(13,0);add(bg=['speed','#fca5a5','#2a0606'],tr='slide',capY=1300,punch=[R(13,1),R(13,2)],shake=[[R(13,2),0.4,24]],
    kt=[P('กับดักข้อ 1',0.05,y=230,bg='#ef4444',c='#fff',size=56,anim='slam'),K('ลูกค้ารายเดียว',R(13,1),y=430,size=100),
        K('',R(13,2),y=660,size=260,c='#ff4d4d',font='Outfit',anim='slam',count=[0,51,0.6],pre='~',post='%'),K('ของรายได้',R(13,2)+0.6,y=860,size=80),
        P('ครึ่งนึงเลย!?',R(14,0),y=1020,bg='#facc15',size=60,anim='slam',rot=-3)],chars=duo([[0,'w3_think'],[R(14,0),'w3_shock']],'t_shock'),foot=F_ART)
  at(15,0);add(bg=['grad','#7c2d12','#1c0a04'],tr='zoom',capY=1330,punch=[R(15,1),R(15,2)],
    panels=[PN(bars('เพิ่มขึ้นจากไตรมาสก่อน',[('สินค้าคงคลัง','a','#ef4444'),('รายได้','b','#22c55e')],'สินค้าคงคลังรวม ~$397M',lw=260),70,300,940,0.05,
      anim=[dict(type='bar',sel='.ab',at=R(15,1),to=100,d=0.6),dict(type='count',sel='.an',at=R(15,1),**{'from':0},to=84,d=0.6,pre='+$',post='M'),
            dict(type='bar',sel='.bb',at=R(15,2),to=73,d=0.6),dict(type='count',sel='.bn',at=R(15,2),**{'from':0},to=61,d=0.6,pre='+$',post='M')])],
    kt=[P('กับดักข้อ 2',0.05,y=220,bg='#ef4444',c='#fff',size=56,anim='slam')],chars=duo('w3_worry','t_explain'),foot=F_ART)
  trap=card('กับดักข้อ 3–4',[('ลูกค้าอุปกรณ์แสง ~6 ใน 10','= คลาวด์ AI หน้าใหม่'),('ขาย $100 กำไรขั้นต้น','68 → 64 (ผู้เขียนคาด)')],col='#b91c1c')
  at(16,0);add(bg=['grad','#7f1d1d','#2a0606'],tr='slide',capY=1330,punch=[R(16,1),R(16,4)],
    panels=[PN(trap,80,330,920,0.05,frm='d',anim=[dict(type='show',sel='.i0',at=R(16,1)),dict(type='show',sel='.i1',at=R(16,4))])],chars=duo('w3_worry','t_explain'),foot=F_ART+' · ส่วนกำไรขั้นต้นเป็นประมาณการของผู้เขียน')
  at(17,0);S.append(ladder('C_lad',LR['C'],[R(17,2)+j*0.4 for j in range(5)],'ความเสี่ยงใหญ่…','แบ่งเงินเป็นไม้ในแอป'));S[-1]['t0']=CUR[0]
  S[-1]['kt'][1]['x']=540
  S[-1]['kt'].append(P('หุ้นตัวที่ 5/5',0,x=900,y=78,bg='#fff',size=30,anim='up',nosfx=True));S[-1]['chars']=duo('w3_worry','t_spoon',wh=300,bh=370)
elif SEC=='O':
  summ=('<div style="padding:22px 30px;text-align:left">'+''.join(f'<div class="i{j}" style="opacity:0;display:flex;gap:20px;align-items:center;border-top:3px dashed #cbd5e1;padding:12px 0"><b style="font:800 44px Outfit;width:190px">{a}</b><span style="font:700 40px Anuphan">{b}</span></div>'
        for j,(a,b) in enumerate([('VRT','ดูงานในมือ'),('DOCN','ดูรายได้ต่อหุ้น'),('ALAB','รอตัวเลขจริง'),('ASTS','ดูวันปล่อยดาวเทียม'),('CRDO','ลูกค้ารายใหญ่ + สินค้าคงคลัง')]))+'</div>')
  at(0,0);add(bg=['rays','#14532d','#052e16'],tr='zoom',capY=1330,punch=[R(1,0),R(1,1),R(1,2),R(2,0),R(2,1)],
    kt=[K('สรุป 5 ตัว',0.05,y=230,size=120,c='#facc15',anim='slam')],
    panels=[PN(summ,80,350,920,0.3,frm='d',anim=[dict(type='show',sel='.i0',at=R(1,0)),dict(type='show',sel='.i1',at=R(1,1)),dict(type='show',sel='.i2',at=R(1,2)),dict(type='show',sel='.i3',at=R(2,0)),dict(type='show',sel='.i4',at=R(2,1))])],
    chars=duo('w3_think','t_explain'),foot=F_ART)
  at(3,0);add(bg=['grad','#1e3a8a','#0b1640'],tr='slide',capY=1300,punch=[R(3,1),R(3,2),R(3,3)],shake=[[R(3,1),0.3,14]],
    kt=[K('จำไว้…',0.05,y=250,size=110,c='#fff',anim='up'),K('หุ้นลง ≠ ถูก',R(3,1),y=440,size=140,c='#ff4d4d',anim='slam',rot=-2),
        P('ธุรกิจแย่ลง?',R(3,2),x=300,y=660,bg='#fff',size=56,anim='left',rot=-3),P('ตลาดแค่ลดความคาดหวัง?',R(3,3),x=680,y=800,bg='#facc15',size=52,anim='right',rot=3)],
    chars=duo('w3_think','t_key'))
  at(4,0);add(bg=['rays','#14532d','#052e16'],tr='zoom',nocap=True,punch=[0.9],
    panels=[PN(CTA,110,300,860,0.05,anim=[dict(type='hl',sel='.w',at=R(4,2),c='#facc15')]),PN(DISC,70,1040,940,0.4,frm='d')],
    kt=[P('แล้วค่อยช้อนเป็นไม้!',0.1,y=230,bg='#4ade80',size=54,anim='slam',rot=-2)],conf=[dict(at=R(4,2),x=540,y=650)],
    chars=[C([[0,'w3_wave']],230,1830,430,sp='w'),C([[0,'t_spoon'],[R(5,0),'t_wink']],850,1830,450,sp='b')])
elif SEC=='CTA':
  pass
# ============================== finalize ==============================
S.sort(key=lambda s:s['t0'])
for i,s in enumerate(S):
  s['t1']=S[i+1]['t0'] if i+1<len(S) else TOTAL
  for p in s.get('panels',[]):
    for a in p.get('anim',[]):
      if a['type']=='count' and float(a['to'])!=int(a['to']): a['dec']=len(str(a['to']).split('.')[1])
CAP=[]
for i,l in enumerate(L):
  for j,w in enumerate(CH[i]): CAP.append([round(CT[i][j],2),w,l['sp']])
  CAP.append([round(l['t1']+0.04,2),None,l['sp']])
CAP.sort(key=lambda c:c[0])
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
d=[round(s['t1']-s['t0'],2) for s in S]
print(KEY,len(S),'shots',TOTAL,'s · avg shot %.1fs · min %.2f · max %.2f'%(sum(d)/len(d),min(d),max(d)))
