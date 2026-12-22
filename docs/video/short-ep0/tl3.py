# Timeline for Aom-T short ep0 "ทำอะไรได้บ้าง ใน 40 วิ". Times follow vo.wav (Whisper-timed).
import json, wave, numpy as np
FPS=30; TOTAL=40.0
# (start, end, text) spoken lines; captions are split from these, 1-3 words each, gold on the current word
LINES=[
 (0.00,2.20,["เงินเดือนออก","ทีไร","หายทุกที?"]),
 (2.20,4.24,["ออมที","ช่วยได้","14 อย่าง!"]),
 (4.24,5.14,["ดูให้จบนะ!"]),
 (5.14,6.70,["1","ใส่รายได้"]),
 (6.78,8.75,["2","แบ่งกระปุก","6 ใบให้เอง"]),
 (8.90,10.30,["3","ใช้ปุ๊บ","จดปั๊บ"]),
 (10.30,13.30,["4","ขี้เกียจกด?","บอกวาวา","ในแชท","จดให้เลย"]),
 (13.50,15.66,["5","ได้เงินพิเศษ","ก็แยกจดได้"]),
 (15.66,18.22,["6","ตั้งเป้า","รู้เลย","เก็บเดือนละ","เท่าไร"]),
 (18.22,19.70,["7","กันเงิน","ฉุกเฉินไว้"]),
 (19.70,22.12,["8","มีหนี้?","รู้เลย","หมดเมื่อไร"]),
 (22.12,23.64,["9","ดูสรุป","ทั้งเดือน"]),
 (23.64,26.40,["10","วาวา","ถามก่อนเสมอ","กดย้อนกลับได้"]),
 (26.40,28.80,["11","หุ้น","มีพี่ทุน","ช่วยแบ่งไม้"]),
 (28.92,30.80,["12","ข่าวหุ้น","เวลาไทย"]),
 (30.98,32.90,["13","เกมฝึก","ความรู้การเงิน"]),
 (33.00,34.70,["14","สอนใช้","ทีละขั้น"]),
 (34.70,36.55,["เปิดในเว็บ","ได้เลย","ไม่ต้องลงแอป"]),
 (36.60,38.90,["คอมเมนต์","คำว่า ออม","เดี๋ยวส่งลิงก์ให้นะ!"]),
]
CAP=[]
for a,b,ws in LINES:
    tot=sum(max(2,len(w)) for w in ws); t=a
    for w in ws:
        CAP.append([round(t,2),w]); t+= (b-a)*max(2,len(w))/tot
    CAP.append([round(b+0.05,2),None])
# number words ("1".."14") are shown by the badge, so drop them from captions
CAP=[c for c in CAP if not (c[1] and c[1].isdigit())]

def W(x,y,h,inn="pop",at=0,moods=None,arms=None,flip=False,z=0,talk=True,walk=None):
    return dict(k="rig",x=x,y=y,h=h,inn=inn,at=at,moods=moods or [[0,"happy"]],arms=arms or [[0,"idle"]],flip=flip,z=z,talk=talk,walk=walk)
def I(src,x,y,h,inn="pop",at=0,anim="bob",flip=False,z=0,bubble=None,swap=None):
    return dict(k="img",src=src,x=x,y=y,h=h,inn=inn,at=at,anim=anim,flip=flip,z=z,bubble=bubble,swap=swap)
def C(img,y0,y1,w=620,rot=-2,hl=None,zoom=None,tap=None,swap=None,x=540,top=360):
    return dict(img=img,y0=y0,y1=y1,w=w,rot=rot,hl=hl or [],zoom=zoom,tap=tap or [],swap=swap or [],x=x,top=top)

S=[]
# HOOK 1: payslip slams in, money flies away, both Wawas react
S.append(dict(t0=0,bg="paper",tr="cut",g="hook",shake=0.55,actors=[
  W(300,1700,420,inn="pop",at=0.05,moods=[[0,"wow"],[1.2,"sad"]],arms=[[0,"cheer"],[1.2,"worry"]]),
  I("w3_worry",780,1690,440,inn="slide",at=0.9,anim="shake"),
]))
# HOOK 2: promise + open loop: count 1->14, the team peeks in
S.append(dict(t0=2.20,bg="gradient",tr="whip",g="promise",actors=[
  I("w3_party",540,1720,470,inn="jump",at=0.0,anim="jump"),
  W(170,1730,300,inn="slide",at=0.25,moods=[[0,"cheer"],[2.0,"hi"]],arms=[[0,"cheer"],[2.0,"wave"]]),
  I("aom_cheer",900,1740,230,inn="peek",at=0.5,anim="bob"),
  I("buff_happy",900,1500,230,inn="peek",at=0.7,anim="bob"),
  I("c_mochi",170,1440,190,inn="peek",at=0.9,anim="bob"),
]))
# 1 income: tap "per month", amount counts
S.append(dict(t0=5.14,n=1,label="ใส่รายได้",lc=0,bg="cream",tr="whip",card=C("s_income",330,844,w=600,rot=-2,
  tap=[[0.35,302,438],[0.95,189,780]],hl=[[0.55,190,500,170,60]]),actors=[
  W(230,1720,330,inn="slide",at=0.1,moods=[[0,"happy"]],arms=[[0,"pointup"]]),
  I("c_honey",860,1700,210,inn="pop",at=0.4,anim="nod",bubble=[0.5,"เงินเดือนเข้า!",1.1]),
]))
# 2 jars: zoom down the jar list, coins drop, น้องออม owns it
S.append(dict(t0=6.78,n=2,label="กระปุก 6 ใบ",lc=4,bg="mat",tr="circle",card=C("s_jars",300,844,w=700,rot=2,
  zoom=[[0.0,195,360,1.0],[1.1,195,600,1.25]]),coins=0.3,actors=[
  I("aom_cheer",230,1730,330,inn="jump",at=0.1,anim="jump",bubble=[0.4,"แบ่งให้เอง!",1.4]),
  I("w3_hug",820,1730,420,inn="rise",at=0.25,anim="bob"),
]))
# 3 add expense: finger taps amount, jar, save -> punch
S.append(dict(t0=8.90,n=3,label="ใช้ปุ๊บ จดปั๊บ",lc=1,bg="paper",tr="whip",punch=True,card=C("s_add",60,844,w=560,rot=-3,
  tap=[[0.2,171,244],[0.6,72,487],[1.0,189,780]],hl=[[0.25,110,215,130,70]]),actors=[
  W(800,1730,340,inn="jump",at=0.05,moods=[[0,"happy"],[1.0,"cheer"]],arms=[[0,"pointup"],[1.0,"cheer"]],flip=True),
  I("c_kao",230,1720,220,inn="pop",at=0.5,anim="wow"),
]))
# 4 chat: split screen "tap" vs "tell Wawa", then the done message
S.append(dict(t0=10.30,n=4,label="หรือบอกวาวา",lc=2,bg="bluegrid",tr="circle",split=dict(
  a=C("s_add",60,640,w=430,rot=-4,x=290,top=400),b=C("s_chtype",300,844,w=430,rot=3,x=790,top=400),
  at=1.35,full=C("s_chdone",470,720,w=780,rot=-1,hl=[[1.75,15,540,290,58]])),actors=[
  W(200,1730,330,inn="pop",at=0.1,moods=[[0,"think"],[1.35,"cheer"]],arms=[[0,"think"],[1.35,"cheer"]]),
  I("w3_point",820,1730,400,inn="rise",at=0.3,anim="point",swap=[[1.4,"w3_party"]]),
]))
# 5 extra income: coins rain, chick shouts
S.append(dict(t0=13.50,n=5,label="เงินพิเศษ",lc=5,bg="coins",tr="whip",rain=0.2,card=C("s_salary",220,844,w=560,rot=2,
  hl=[[0.6,95,350,200,65]]),actors=[
  I("c_jib",240,1720,250,inn="jump",at=0.1,anim="jump",bubble=[0.3,"ได้โบนัส!",1.3]),
  W(830,1730,330,inn="slide",at=0.3,moods=[[0,"wow"],[1.0,"cheer"]],arms=[[0,"cheer"]],flip=True),
]))
# 6 goal: zoom on the monthly amount, rabbit dreams of a bike
S.append(dict(t0=15.66,n=6,label="ตั้งเป้าหมาย",lc=3,bg="doodle",tr="circle",card=C("s_goalchat",400,700,w=800,rot=-1,
  zoom=[[0.0,195,550,1.0],[0.9,150,510,1.35],[2.2,150,510,1.35]],hl=[[1.0,18,494,250,40]]),actors=[
  I("c_mochi",230,1730,250,inn="pop",at=0.15,anim="wow",bubble=[0.3,"อยากได้จักรยาน!",1.6]),
  I("w3_think",820,1730,400,inn="slide",at=0.4,anim="confused",swap=[[1.3,"w3_wink"]]),
]))
# 7 emergency fund: shield flash, knight guards
S.append(dict(t0=18.22,n=7,label="เงินฉุกเฉิน",lc=0,bg="greengrid",tr="whip",shield=0.3,card=C("s_goals",60,520,w=600,rot=2,
  hl=[[0.45,20,90,350,150]]),actors=[
  I("c_knight",240,1730,280,inn="jump",at=0.05,anim="nod",bubble=[0.3,"กันไว้ก่อน!",1.1]),
  W(830,1730,320,inn="pop",at=0.3,moods=[[0,"happy"]],arms=[[0,"thumb"]],flip=True),
]))
# 8 debt: 3D shocked, zoom on payoff date and total interest
S.append(dict(t0=19.70,n=8,label="มีหนี้ก็ใส่",lc=1,bg="cork",tr="cut",shake=0.4,card=C("s_debtchat",300,700,w=800,rot=-2,
  zoom=[[0.0,195,500,1.0],[0.8,160,450,1.3],[2.3,160,450,1.3]],hl=[[0.95,14,428,280,52]]),actors=[
  I("w3_shock",230,1730,420,inn="pop",at=0.0,anim="shake",swap=[[1.3,"w3_happy"]]),
  I("c_samu",830,1730,260,inn="slide",at=0.5,anim="explain",bubble=[0.7,"หมดใน 1 ปี 2 เดือน",1.5]),
]))
# 9 month summary: owl, numbers count
S.append(dict(t0=22.12,n=9,label="สรุปทั้งเดือน",lc=2,bg="note",tr="whip",card=C("s_summary",230,844,w=600,rot=-2,
  zoom=[[0.0,195,420,1.0],[0.9,195,690,1.15]],hl=[[1.0,15,615,340,150]]),actors=[
  I("c_owl",240,1730,280,inn="pop",at=0.1,anim="nod",bubble=[0.3,"เดือนนี้ใช้ไปเท่าไร?",1.2]),
  W(830,1730,310,inn="slide",at=0.2,moods=[[0,"think"],[0.8,"happy"]],arms=[[0,"think"],[0.8,"pointup"]],flip=True),
]))
# 10 ask first + undo: ✓ passes from 2D to 3D
S.append(dict(t0=23.64,n=10,label="ถามก่อนเสมอ",lc=5,bg="cream",tr="circle",card=C("s_askfirst",400,700,w=780,rot=1,
  hl=[[0.55,14,475,330,100],[1.95,40,645,240,45]],tap=[[1.2,97,667],[1.8,150,666]],swap=[[1.55,"s_chdone",400,700]]),passobj=1.75,actors=[
  W(250,1730,330,inn="pop",at=0.05,moods=[[0,"hi"],[1.6,"happy"]],arms=[[0,"wave"],[1.6,"give"]]),
  I("w3_wave",800,1730,400,inn="rise",at=0.25,anim="nod",swap=[[2.3,"w3_wink"]]),
]))
# 11 stocks: พี่ทุน takes the stage
S.append(dict(t0=26.40,n=11,label="หุ้นกับพี่ทุน",lc=3,bg="gradient",tr="whip",card=C("s_stk",0,500,w=620,rot=-2,
  hl=[[0.7,85,125,290,115]]),actors=[
  I("buff_cheer",260,1740,360,inn="jump",at=0.05,anim="explain",bubble=[0.4,"แบ่งไม้ซื้อทีละนิด",1.6],swap=[[1.4,"buff_tip"]]),
  W(840,1730,300,inn="pop",at=0.35,moods=[[0,"wow"],[1.0,"happy"]],arms=[[0,"idle"],[1.0,"thumb"]],flip=True),
]))
# 12 news: ticker tape across the screen
S.append(dict(t0=28.92,n=12,label="ข่าวหุ้น เวลาไทย",lc=2,bg="bluegrid",tr="circle",ticker=0.2,card=C("s_news",0,480,w=640,rot=2,
  hl=[[0.8,15,330,360,110]]),actors=[
  I("c_radio",240,1730,270,inn="slide",at=0.05,anim="explain",bubble=[0.4,"ข่าวจริง!",1.2]),
  I("w3_point",820,1730,380,inn="pop",at=0.3,anim="point",flip=True),
]))
# 13 games: stars burst, tiger
S.append(dict(t0=30.98,n=13,label="เกมความรู้",lc=4,bg="doodle",tr="whip",stars=0.6,card=C("s_quiz",40,600,w=600,rot=-2,
  hl=[[0.55,20,400,350,130]],tap=[[1.1,195,470]]),actors=[
  I("c_tiger",240,1730,280,inn="jump",at=0.05,anim="jump",bubble=[0.3,"มาแข่งกัน!",1.2]),
  W(830,1730,320,inn="pop",at=0.25,moods=[[0,"happy"],[1.1,"cheer"]],arms=[[0,"pointup"],[1.1,"cheer"]],flip=True),
]))
# 14 guide: lessons step by step
S.append(dict(t0=33.00,n=14,label="สอนใช้ทีละขั้น",lc=0,bg="greengrid",tr="circle",card=C("s_guide",60,620,w=580,rot=2,
  hl=[[0.5,20,100,350,60]]),actors=[
  I("w3_wave",240,1730,400,inn="rise",at=0.05,anim="wave"),
  W(830,1730,310,inn="slide",at=0.2,moods=[[0,"happy"]],arms=[[0,"wave"]],flip=True),
]))
# web: phone with browser bar
S.append(dict(t0=34.70,bg="gradient",tr="whip",g="web",actors=[
  I("c_bit",200,1740,260,inn="pop",at=0.15,anim="explain",bubble=[0.3,"กดลิงก์ก็ใช้ได้",1.3]),
  W(860,1730,320,inn="jump",at=0.1,moods=[[0,"cheer"]],arms=[[0,"pointup"]],flip=True),
]))
# CTA: the whole team
S.append(dict(t0=36.60,bg="coins",tr="circle",g="cta",actors=[
  W(300,1720,360,inn="pop",at=0.1,moods=[[0,"happy"]],arms=[[0,"pointdown"]],z=30),
  I("w3_wink",770,1720,440,inn="rise",at=0.2,anim="wink",z=30),
]))
for i,s in enumerate(S): s["t1"]=S[i+1]["t0"] if i+1<len(S) else TOTAL

w=wave.open('vo.wav');sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
N=int(TOTAL*FPS);rms=[]
for f in range(N):
    a=int(f/FPS*sr);seg=x[a:a+int(sr/FPS)]
    rms.append(round(min(1.0,float(np.sqrt(np.mean(seg**2)))*7) if len(seg) else 0,3))
CAST=["mochi","som","honey","puy","jib","kao","night","mok","radio","bit","owl","tiger","ninja","eye","drag","mage","knight","bat","imp","samu","kitsune","aom","buff"]
json.dump(dict(fps=FPS,total=TOTAL,shots=S,cap=CAP,rms=rms,cast=CAST),open('tl3.json','w'),ensure_ascii=False)
print(len(S),'shots',len(CAP),'caps')
