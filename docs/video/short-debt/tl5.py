# Timeline for the debt short: Wawa (asks, uses the app) <-> พี่ทุน (numbers, plan, warnings).
import json, wave, numpy as np
FPS=30
LJ=json.load(open('lines.json')); TOTAL=LJ['total']; L=LJ['lines']
CH=[["หนี้บัตร","หนี้สินเชื่อ","จ่ายขั้นต่ำทุกเดือน","!เมื่อไรจะหมด?"],["ใจเย็นวาวา","พี่ทุนช่วยคิด!"],
 ["ใส่หนี้ทีละก้อน","ยอดค้าง","ดอกเบี้ย","ค่างวด"],["แอปเรียงให้","ดอกสูง โปะก่อน"],["หนักไหมพี่?"],
 ["หนี้รวม 88,000","ขั้นต่ำ 5,540/เดือน","เทียบรายได้ 28%","ยังไหว"],["หมดเมื่อไร?"],["จ่ายแบบนี้","1 ปี 7 เดือน","หนี้หมด!"],
 ["โปะก้อนเล็กก่อนล่ะ?"],["!ดอกเพิ่ม 994 บาท","แต่เห็นหนี้หายเร็วกว่า","เลือกได้เลย"],["แอปหักจากกระปุก","ให้เอง","จ่ายแล้วกดบันทึก!"],
 ["~ตัวเลขจากที่เรากรอก","~ไม่ได้ดึงจากธนาคาร","!แอปไม่ได้จ่ายแทน"],["คอมเมนต์","คำว่า ออม"],["ส่งลิงก์ให้!"]]
CAP=[]
for l,ws in zip(L,CH):
    a,b=l['t0'],l['t1'];tot=sum(max(2,len(w)) for w in ws);t=a
    for w in ws: CAP.append([round(t,2),w,l['sp']]); t+=(b-a)*max(2,len(w))/tot
    CAP.append([round(b+0.05,2),None,l['sp']])
st=lambda i:0 if i==0 else round(L[i]['t0']-0.12,2)
def B(x,y,h,inn="pop",at=0,moods=None,arms=None,flip=False,z=0,out=None,bubble=None):
    return dict(k="rig",who="buff",x=x,y=y,h=h,inn=inn,at=at,moods=moods or [[0,"happy"]],arms=arms or [[0,"idle"]],flip=flip,z=z,talk=True,out=out,bubble=bubble)
def W(x,y,h,inn="pop",at=0,moods=None,arms=None,flip=False,z=0,out=None,bubble=None):
    return dict(k="rig",who="wawa",x=x,y=y,h=h,inn=inn,at=at,moods=moods or [[0,"happy"]],arms=arms or [[0,"idle"]],flip=flip,z=z,talk=True,out=out,bubble=bubble)
def I(src,x,y,h,inn="pop",at=0,anim="bob",flip=False,z=0,bubble=None,swap=None,path=None,out=None,sp=None):
    return dict(k="img",src=src,x=x,y=y,h=h,inn=inn,at=at,anim=anim,flip=flip,z=z,bubble=bubble,swap=swap,path=path,out=out,sp=sp)
def C(img,y0,y1,w=620,rot=-2,hl=None,zoom=None,tap=None,swap=None,x=540,top=330,lock=None,notag=False):
    return dict(img=img,y0=y0,y1=y1,w=w,rot=rot,hl=hl or [],zoom=zoom,tap=tap or [],swap=swap or [],x=x,top=top,lock=lock,notag=notag)
S=[]
# 1 HOOK (Wawa): three debts drop, months tick by at the minimum, big "when?"
S.append(dict(t0=0,bg="paper",tr="cut",g="dhook",shakeAt=[3.9,0.5],actors=[
  I("w3_worry",300,1740,420,inn="pop",at=0.05,anim="shake",sp="w"),
  B(840,1760,260,inn="peek",at=4.6,moods=[[0,"think"]],arms=[[0,"idle"]]),
]))
# 2 TITLE (พี่ทุน): "หนี้หมดเมื่อไร?" + 3D พี่ทุน, Wawa 2D listens
S.append(dict(t0=st(1),bg="gradient",tr="whip",g="dtitle",burst=[0.15,540,700],actors=[
  I("t_thumb",720,1740,520,inn="pop",at=0.1,anim="nod",sp="b"),
  W(250,1760,280,inn="pop",at=0.2,moods=[[0,"wow"],[1.0,"happy"]],arms=[[0,"cheer"],[1.0,"idle"]]),
]))
# 3 ENTER DEBTS (Wawa): real add-debt form, taps on type / balance / interest
S.append(dict(t0=st(2),label="ใส่หนี้ทีละก้อน",lc=2,bg="bluegrid",tr="circle",card=C("form_card",60,440,w=660,rot=-2,top=300,
  tap=[[0.5,200,121],[1.6,200,324],[2.7,200,424]],hl=[[0.55,8,96,374,54],[1.65,8,298,374,54],[2.75,8,398,374,56]]),actors=[
  W(230,1750,300,inn="slide",at=0.05,moods=[[0,"happy"]],arms=[[0,"thumb"]]),
  I("t_explain",830,1740,400,inn="pop",at=0.4,anim="explain",flip=True,sp="b"),
]))
# 4 ORDER (พี่ทุน): real list, highest interest first
S.append(dict(t0=st(3),label="เรียงลำดับให้",lc=0,bg="cream",tr="whip",card=C("list_ava",0,310,w=760,rot=1,top=330,
  hl=[[0.45,2,4,386,98]]),g="dorder",actors=[
  B(240,1730,330,inn="pop",at=0.05,moods=[[0,"happy"]],arms=[[0,"pointup"]]),
  I("w3_think",830,1740,360,inn="pop",at=0.3,anim="bob",sp="w"),
]))
# 5 HOW HEAVY (Wawa asks -> พี่ทุน answers): tiles + the app's own rows
S.append(dict(t0=st(4),label="หนักไหม?",lc=3,bg="greengrid",tr="circle",g="dsum",card=C("out_ava",80,320,w=760,rot=0,top=575,notag=False,
  hl=[[1.55,6,82,378,42],[3.25,6,190,378,44],[4.95,6,244,378,64]]),actors=[
  W(220,1760,280,inn="pop",at=0.0,moods=[[0,"think"],[1.5,"happy"],[5.6,"wow"]],arms=[[0,"think"],[5.6,"cheer"]]),
  B(860,1740,320,inn="slide",at=0.1,moods=[[0,"happy"]],arms=[[0,"idle"],[1.5,"pointup"]],flip=True),
]))
# 6 WHEN (Wawa asks -> พี่ทุน): months count up to 1 ปี 7 เดือน, confetti
S.append(dict(t0=st(6),label="หมดเมื่อไร?",lc=5,bg="coins",tr="whip",punch=True,g="dpay",burst=[2.6,540,480],card=C("out_ava",325,430,w=760,rot=0,top=830,notag=True,
  hl=[[2.5,6,328,378,42]]),actors=[
  W(230,1760,290,inn="jump",at=0.0,moods=[[0,"wow"],[2.5,"cheer"]],arms=[[0,"idle"],[2.5,"cheer"]]),
  I("t_wink",820,1740,460,inn="pop",at=0.3,anim="wink",sp="b"),
]))
# 7 AVALANCHE vs SNOWBALL (Wawa asks -> พี่ทุน): split screen, real numbers from both modes
S.append(dict(t0=st(8),label="โปะก้อนไหนก่อน?",lc=1,bg="cork",tr="circle",g="dvs",card=C("out_ava",552,640,w=760,rot=0,top=870,hl=[[1.9,40,560,340,70]]),actors=[
  I("w3_think",250,1740,380,inn="pop",at=0.0,anim="bob",sp="w"),
  B(840,1740,320,inn="pop",at=0.2,moods=[[0,"happy"],[3.4,"cheer"]],arms=[[0,"idle"],[1.5,"pointup"],[4.6,"thumb"]],flip=True),
]))
# 8 PAY FROM JARS (Wawa): real "this month" card -> tap paid -> home row
S.append(dict(t0=st(10),label="หักจากกระปุก",lc=4,bg="bluegrid",tr="whip",card=C("now_ava",0,215,w=760,rot=-1,top=360,
  tap=[[2.2,195,170]],swap=[[2.6,"now_paid",0,142]],hl=[[0.4,6,48,378,46],[2.85,6,12,380,62,"now_paid"]]),actors=[
  W(240,1760,300,inn="pop",at=0.0,moods=[[0,"happy"],[2.1,"cheer"]],arms=[[0,"thumb"],[2.1,"cheer"]]),
  I("t_thumb",820,1740,420,inn="rise",at=0.3,anim="nod",sp="b"),
]))
# 9 HONEST NOTES (พี่ทุน)
S.append(dict(t0=st(11),bg="cream",tr="whip",g="warn",step=0.95,head="ข้อควรรู้",lines=["ตัวเลขคิดจากที่คุณกรอก ไม่ได้ดึงจากธนาคาร","แอปไม่ได้จ่ายหนี้หรือโอนเงินแทนคุณ","ดอกเบี้ยหรือยอดเปลี่ยน ผลก็เปลี่ยน","หนี้เกินกำลัง ลองเจรจากับเจ้าหนี้"],actors=[
  B(540,1750,400,inn="rise",at=0.05,moods=[[0,"happy"]],arms=[[0,"idle"],[1.0,"pointup"],[3.0,"idle"]]),
]))
# 10 CTA + end card: both mascots, 2D and 3D together
S.append(dict(t0=st(12),bg="coins",tr="circle",g="cta",word="ออม",sub="เดี๋ยววาวากับพี่ทุนส่งลิงก์ให้",E=5.0,foot="ไม่ใช่คำแนะนำทางการเงิน · ตัวเลขคิดจากที่คุณกรอกเอง",actors=[
  W(230,1750,300,inn="pop",at=0.05,moods=[[0,"cheer"],[1.5,"hi"]],arms=[[0,"cheer"],[1.5,"wave"]],z=30),
  I("t_wink",800,1740,440,inn="rise",at=0.2,anim="wink",z=30,sp="b"),
]))
for i,s in enumerate(S): s["t1"]=S[i+1]["t0"] if i+1<len(S) else TOTAL
def rmsof(f):
    w=wave.open(f);sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    return [round(min(1.0,float(np.sqrt(np.mean(x[int(k/FPS*sr):int(k/FPS*sr)+int(sr/FPS)]**2)))*9),3) for k in range(int(TOTAL*FPS))]
RW=rmsof('vo_w.wav');RB=rmsof('vo_b.wav')
TAG="ตัวอย่างการใช้งาน · หนี้สมมติ คำนวณจริงในแอป"
json.dump(dict(fps=FPS,total=TOTAL,shots=S,cap=CAP,rms=[max(a,b) for a,b in zip(RW,RB)],rmsW=RW,rmsB=RB,tag=TAG),open('tl5.json','w'),ensure_ascii=False)
print(len(S),'shots',len(CAP),'caps',TOTAL,'s')
