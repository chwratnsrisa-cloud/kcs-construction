# Timeline for the "ไม้ช้อน" short (พี่ทุน leads). Times follow vo.wav (Whisper-timed, no speed change).
import json, wave, numpy as np
FPS=30; TOTAL=41.0
# captions: 1-3 words per beat. "!" prefix = red (price falls / warnings), "~" prefix = white (plain info), else gold.
LINES=[
 (0.00,3.28,["ทุ่มเงินซื้อ","ทีเดียว","!แล้วร่วงต่อ..."]),
 (3.28,4.09,["!เจ็บไหม?"]),
 (4.09,7.08,["พี่ทุนมีวิธี","ชื่อว่า","ไม้ช้อน!"]),
 (7.08,10.96,["แบ่งเงิน","เป็นหลายไม้","ราคาลงถึงไม้ไหน","ค่อยซื้อเพิ่ม"]),
 (10.96,15.41,["ใส่หุ้น","ใส่งบหมื่นนึง","แบ่งให้ 3 ไม้","พร้อมบอกเหตุผล"]),
 (15.41,18.52,["บอกด้วยว่า","โอกาสราคาลงถึง","กี่เปอร์เซ็นต์"]),
 (18.52,21.72,["ซื้อครบ","ต้นทุนเฉลี่ย","ต่ำกว่าตอนนี้ 4%"]),
 (21.72,24.76,["ซื้อไม้แรก","กดติ๊ก","ไม้ที่เหลือ","ล็อกไว้รอ"]),
 (24.76,28.32,["ราคาลงถึงไม้ไหน","มือถือเด้งเตือน","ไม่ต้องเฝ้าจอ"]),
 (28.32,31.84,["ก่อนซื้อ","ดูสุขภาพบริษัท","ข่าว","เช็กลิสต์"]),
 (31.84,36.69,["!ไม่ใช่คำแนะนำ","~ซื้อจริงในแอปโบรกเกอร์","~ใช้เงินเย็น"]),
 (36.85,39.46,["คอมเมนต์","คำว่า ช้อน","เดี๋ยวส่งลิงก์ให้!"]),
]
CAP=[]
for a,b,ws in LINES:
    tot=sum(max(2,len(w)) for w in ws); t=a
    for w in ws:
        CAP.append([round(t,2),w]); t+=(b-a)*max(2,len(w))/tot
    CAP.append([round(b+0.05,2),None])

def B(x,y,h,inn="pop",at=0,moods=None,arms=None,flip=False,z=0,talk=True,out=None,bubble=None):
    return dict(k="rig",who="buff",x=x,y=y,h=h,inn=inn,at=at,moods=moods or [[0,"happy"]],arms=arms or [[0,"idle"]],flip=flip,z=z,talk=talk,out=out,bubble=bubble)
def W(x,y,h,inn="pop",at=0,moods=None,arms=None,flip=False,z=0,out=None,bubble=None):
    return dict(k="rig",who="wawa",x=x,y=y,h=h,inn=inn,at=at,moods=moods or [[0,"happy"]],arms=arms or [[0,"idle"]],flip=flip,z=z,talk=False,out=out,bubble=bubble)
def I(src,x,y,h,inn="pop",at=0,anim="bob",flip=False,z=0,bubble=None,swap=None,path=None,out=None):
    return dict(k="img",src=src,x=x,y=y,h=h,inn=inn,at=at,anim=anim,flip=flip,z=z,bubble=bubble,swap=swap,path=path,out=out)
def C(img,y0,y1,w=620,rot=-2,hl=None,zoom=None,tap=None,swap=None,x=540,top=330,lock=None,notag=False):
    return dict(img=img,y0=y0,y1=y1,w=w,rot=rot,hl=hl or [],zoom=zoom,tap=tap or [],swap=swap or [],x=x,top=top,lock=lock,notag=notag)

S=[]
# 1 HOOK: all-in buy, red line dives, 3D พี่ทุน shocked, Wawa gasps
S.append(dict(t0=0,bg="paper",tr="cut",g="hook",shake=0.3,shakeAt=[1.05,0.6],actors=[
  I("t_shock",790,1730,470,inn="pop",at=0.95,anim="shake"),
  W(260,1720,300,inn="pop",at=0.05,moods=[[0,"happy"],[1.1,"wow"],[3.3,"sad"]],arms=[[0,"cheer"],[1.1,"worry"]]),
]))
# 2 TITLE: 2D พี่ทุน walks in with his spoon -> turns into 3D; Wawa asks
S.append(dict(t0=4.09,bg="gradient",tr="whip",g="title",burst=[1.45,540,1450],actors=[
  B(540,1730,430,inn="slide",at=0.0,moods=[[0,"happy"],[0.5,"cheer"]],arms=[[0,"spoonup"]],out=1.45),
  I("t_spoon",540,1740,560,inn="pop",at=1.5,anim="bob"),
  W(900,1760,230,inn="peek",at=0.6,moods=[[0,"think"]],arms=[[0,"think"]],bubble=[0.7,"ไม้ช้อนคืออะไร?",1.6]),
]))
# 3 PRINCIPLE: 10,000 splits into 25/35/40, 3D พี่ทุน hops down the price stairs
S.append(dict(t0=7.08,label="หลักการ",lc=0,bg="cream",tr="circle",g="split",actors=[
  I("t_walk",250,560,300,inn="pop",at=1.55,anim="none",path=[[1.55,250,560],[2.15,540,700],[2.85,820,840]],z=40),
]))
# 4 REAL APP: search PTT -> ladder, tap 3 ไม้, zoom on step 2 and its reason
S.append(dict(t0=10.96,label="ระบบจริงในแอป",lc=2,bg="bluegrid",tr="whip",card=C("e_search",60,200,w=640,rot=-2,
  tap=[[0.45,200,125],[1.75,205,222]],swap=[[0.95,"e_lad",60,640]],
  zoom=[[0,195,300,1.0],[2.2,195,300,1.0],[2.9,215,465,1.2],[4.4,215,465,1.2]],hl=[[3.05,75,440,240,52,"e_lad"]]),actors=[
  B(220,1730,330,inn="slide",at=0.1,moods=[[0,"happy"],[2.8,"think"]],arms=[[0,"pointup"],[2.8,"spoonup"]]),
  W(870,1750,240,inn="pop",at=0.5,moods=[[0,"happy"],[3.2,"wow"]],arms=[[0,"idle"],[3.2,"thumb"]],flip=True),
]))
# 5 PROBABILITY: rings 74% / 45% + the app's own line as proof
S.append(dict(t0=15.41,label="โอกาสราคาลงถึง",lc=3,bg="greengrid",tr="circle",g="prob",card=C("e_lad",486,512,w=760,rot=0,top=805,notag=True,
  hl=[[1.2,250,484,52,30]]),actors=[
  I("t_explain",300,1740,430,inn="rise",at=0.1,anim="explain"),
  W(860,1750,230,inn="pop",at=0.4,moods=[[0,"think"],[1.6,"wow"]],arms=[[0,"think"],[1.6,"idle"]],flip=True),
]))
# 6 AVERAGE COST: 38.20 -> 36.67, stacks merge, proof line from the app
S.append(dict(t0=18.52,label="ต้นทุนเฉลี่ย",lc=5,bg="coins",tr="whip",punch=True,g="avg",card=C("e_lad",628,678,w=760,rot=0,top=885,notag=True,
  hl=[[1.5,15,650,240,28]]),actors=[
  B(230,1730,320,inn="jump",at=0.05,moods=[[0,"happy"],[1.4,"cheer"]],arms=[[0,"pointup"],[1.4,"cheer"]]),
  I("t_thumb",820,1740,430,inn="pop",at=0.35,anim="nod"),
]))
# 7 LOCK: tick step 1 -> "ซื้อแล้ว ที่ 38.20", padlock drops over steps 2-3, 3D key
S.append(dict(t0=21.72,label="ล็อกไม้",lc=1,bg="cork",tr="circle",card=C("e_lad",300,620,w=700,rot=-1,
  tap=[[0.45,49,354]],swap=[[0.62,"e_lad_lock",300,620]],hl=[[0.9,75,365,170,30,"e_lad_lock"]],lock=1.45),actors=[
  W(210,1750,250,inn="pop",at=0.1,moods=[[0,"happy"],[1.5,"wow"]],arms=[[0,"idle"],[1.5,"cheer"]]),
  I("t_key",810,1740,440,inn="rise",at=0.2,anim="nod"),
]))
# 8 ALERT: phone buzzes, the app's alert text drops in
S.append(dict(t0=24.76,label="แจ้งเตือน",lc=4,bg="bluegrid",tr="whip",g="alert",actors=[
  I("t_phone",800,1740,440,inn="slide",at=0.1,anim="bob",flip=True),
  B(240,1730,310,inn="pop",at=0.3,moods=[[0,"happy"],[1.0,"wow"],[2.0,"happy"]],arms=[[0,"idle"],[1.0,"cheer"],[2.0,"thumb"]]),
]))
# 9 CHECK FIRST: health 92/100 -> news -> checklist 3/5 -> AI committee
S.append(dict(t0=28.32,label="เช็กก่อนซื้อ",lc=0,bg="note",tr="circle",card=C("e_health",0,354,w=700,rot=2,
  hl=[[0.3,190,14,78,34],[2.0,168,14,70,32,"e_check"]],swap=[[1.05,"e_newstop",0,102],[1.75,"e_check",0,283],[2.75,"e_ai",0,159]]),actors=[
  B(230,1730,320,inn="slide",at=0.05,moods=[[0,"think"],[1.2,"happy"]],arms=[[0,"pointup"],[1.75,"spoonup"]]),
  I("t_explain",830,1740,400,inn="pop",at=0.3,anim="point",flip=True),
]))
# 10 HONEST WARNING: พี่ทุน in front of the sign
S.append(dict(t0=31.84,bg="cream",tr="whip",g="warn",actors=[
  B(540,1750,400,inn="rise",at=0.05,moods=[[0,"happy"]],arms=[[0,"idle"],[1.0,"pointup"],[2.6,"idle"]]),
]))
# 11 CTA + end card: 3D and 2D พี่ทุน together, Wawa winks with her spoon
S.append(dict(t0=36.85,bg="coins",tr="circle",g="cta",actors=[
  B(250,1730,340,inn="pop",at=0.1,moods=[[0,"cheer"],[1.2,"happy"]],arms=[[0,"cheer"],[1.2,"spoonup"]],z=30),
  I("t_wink",790,1740,470,inn="rise",at=0.2,anim="wink",z=30),
  W(530,1770,220,inn="peek",at=0.5,moods=[[0,"hi"]],arms=[[0,"wave"]],z=31),
]))
for i,s in enumerate(S): s["t1"]=S[i+1]["t0"] if i+1<len(S) else TOTAL

w=wave.open('vo.wav');sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
N=int(TOTAL*FPS);rms=[]
for f in range(N):
    a=int(f/FPS*sr);seg=x[a:a+int(sr/FPS)]
    rms.append(round(min(1.0,float(np.sqrt(np.mean(seg**2)))*7) if len(seg) else 0,3))
TAG="ตัวอย่างการใช้งาน · ราคา ณ 8 ธ.ค. 69 · ไม่ใช่คำแนะนำการลงทุน"
json.dump(dict(fps=FPS,total=TOTAL,shots=S,cap=CAP,rms=rms,tag=TAG),open('tl4.json','w'),ensure_ascii=False)
print(len(S),'shots',len(CAP),'caps')
