import json, numpy as np, wave
FPS = 30
TOTAL = 40.0

# caption chunks: (start, text); a None text ends the line
CAP = [
 (0.18,"ใครเงินเดือนออก"),(1.56,"แล้วหายเกลี้ยง"),(2.20,"ใน 2 อาทิตย์?"),(2.98,None),
 (3.26,"วาวามีตัวช่วย"),(4.30,"แล้วนะ!"),(4.80,None),
 (5.02,"ปัญหาไม่ใช่"),(5.82,"เงินน้อย"),(6.22,"อย่างเดียว"),(6.90,None),
 (7.18,"แต่เราไม่รู้"),(7.92,"ว่ามันไปไหน"),(8.38,"ต่างหาก"),(9.00,None),
 (9.16,"ออมที"),(10.14,"แบ่งเงินเป็น"),(10.78,"กระปุก 6 ใบ"),(11.74,None),
 (11.86,"ของจำเป็น"),(12.90,"เงินออม"),(13.58,"เงินลงทุน"),(14.66,"แยกกันชัด"),(15.24,None),
 (15.42,"ใช้เงินปุ๊บ"),(16.40,"จดปั๊บ!"),(16.95,None),
 (17.06,"ขี้เกียจกด?"),(18.00,"บอกวาวา"),(18.60,"ในแชทก็ได้"),(19.52,None),
 (19.66,"พิมพ์ว่า"),(20.16,"“กินข้าว 60”"),(21.49,"วาวาจดให้เลย!"),(22.66,None),
 (22.80,"อยากได้อะไร"),(23.92,"ตั้งเป้าไว้"),(24.74,None),
 (24.96,"วาวาบอกเลยว่า"),(25.88,"ต้องเก็บ"),(26.46,"เดือนละเท่าไร"),(27.24,None),
 (27.38,"มีหนี้?"),(28.18,"ใส่ไว้"),(28.92,None),
 (29.00,"รู้เลยว่า"),(29.58,"หมดเมื่อไร"),(30.36,"ดอกรวมเท่าไร"),(31.38,None),
 (31.50,"เรื่องปรับเงิน"),(32.54,"วาวาถาม"),(33.20,"ก่อนเสมอ"),(33.88,None),
 (34.02,"เปิดในเว็บได้เลย"),(35.14,"ไม่ต้องลงแอป"),(35.84,None),
 (36.00,"คอมเมนต์คำว่า"),(36.96,"“ออม”"),(37.28,"เดี๋ยววาวา"),(37.90,"ส่งลิงก์ให้นะ!"),(38.80,None),
]

def A(src, x, y, h, inn="pop", at=0, anim="bob", flip=False, talk=False, z=0):
    return dict(src=src, x=x, y=y, h=h, inn=inn, at=at, anim=anim, flip=flip, talk=talk, z=z)

W3 = "w3d_happy"
# card: img, crop [y0,y1] in 780-wide source px; hl: [at, x, y, w, h]
S = [
 dict(t0=0.00, bg="paper",   label="เงินเดือนออกแล้ว!", lc=0, g="hook1",
      actors=[A("wawa_wow",300,1620,418,talk=True), A("c_mochi",760,1670,237,"pop",0.45,"shake")]),
 dict(t0=1.45, bg="cork",    label="2 อาทิตย์ หมดเกลี้ยง", lc=1, g="hook2", shake=1,
      actors=[A("wawa_sad",300,1620,418,"none",talk=True), A("c_kao",760,1670,237,"pop",0.2,"shake")]),
 dict(t0=3.15, bg="greengrid", label="วาวามีตัวช่วย", lc=2, card=dict(img="home", crop=[0,860], rot=-2),
      actors=[A("wawa_cheer",250,1640,380,"none",anim="jump",talk=True), A(W3,700,1600,446,"rise",0.15,"bob")]),
 dict(t0=4.95, bg="cream",   label="ไม่ใช่แค่เงินน้อย", lc=3, g="problem",
      actors=[A("c_owl",250,1650,313,"slide",0,"explain"), A("wawa_think",680,1630,380,"pop",0.1,talk=True)]),
 dict(t0=7.00, bg="bluegrid", label="เงินไปไหน??", lc=4, g="where",
      actors=[A(W3,300,1610,418,"slide",0,"confused"), A("wawa_think",740,1640,361,"pop",0.15,talk=True)]),
 dict(t0=9.10, bg="note",    label="กระปุก 6 ใบ", lc=0, card=dict(img="jars", crop=[285,1310], rot=2),
      actors=[A("aom_cheer",280,1650,380,"jump",0,"bob"), A("wawa_hi",720,1640,361,"pop",0.15,talk=True)]),
 dict(t0=11.80, bg="mat",    label="แยกกันชัด ไม่ปน", lc=5, card=dict(img="jars", crop=[285,1310], rot=-1.5,
      hl=[[11.95,10,100,760,100],[12.95,10,565,760,100],[13.62,10,715,760,100]]),
      actors=[A("aom_tip",250,1650,361,"none",anim="explain"), A("buff_cheer",560,1650,380,"pop",13.58-11.80,"jump"),
              A("wawa_happy",840,1670,285,"none",talk=True)]),
 dict(t0=15.30, bg="paper",  label="ใช้ปุ๊บ จดปั๊บ", lc=1, punch=1, card=dict(img="add", crop=[380,1220], rot=2,
      hl=[[15.55,150,0,480,240]]),
      actors=[A("wawa_tip",290,1630,399,"none",talk=True), A(W3,740,1610,380,"slide",0.05,"bob")]),
 dict(t0=16.95, bg="coins",  label="หรือบอกวาวา", lc=2, card=dict(img="chopen", crop=[400,1240], rot=-2),
      actors=[A("wawa_hi",260,1640,380,"none",anim="point",talk=True), A(W3,720,1600,427,"rise",0.1,"wave")]),
 dict(t0=19.60, bg="cork",   label="พิมพ์ทีเดียวจบ", lc=3, card=dict(img="chtype", crop=[860,1688], rot=1.5,
      swap=[[21.45,"chdone",[560,1500]]], hl=[[20.10,0,740,640,90],[21.75,0,360,700,250]]),
      actors=[A("wawa_party",280,1630,399,"none",anim="jump",talk=True), A(W3,740,1610,399,"none",0,"jump")], confetti=21.5),
 dict(t0=22.75, bg="doodle", label="ตั้งเป้าหมาย", lc=4, card=dict(img="goals", crop=[0,900], rot=-2),
      actors=[A("c_mochi",270,1650,313,"jump",0,"bob"), A("wawa_happy",720,1640,380,"pop",0.1,talk=True)]),
 dict(t0=24.85, bg="greengrid", label="เก็บเดือนละเท่าไร", lc=0, card=dict(img="goalchat", crop=[780,1460], rot=1.5,
      hl=[[25.9,20,198,560,80]]),
      actors=[A("buff_tip",270,1640,399,"slide",0,"explain"), A("wawa_wow",720,1640,380,"pop",0.1,talk=True)]),
 dict(t0=27.30, bg="cream",  label="มีหนี้ก็ใส่", lc=5, card=dict(img="debtchat", crop=[600,1440], rot=-1.5),
      actors=[A("c_knight",270,1650,323,"jump",0,"bob"), A("wawa_warn",720,1640,380,"pop",0.1,talk=True)]),
 dict(t0=28.95, bg="bluegrid", label="หมดเมื่อไร ดอกเท่าไร", lc=1, card=dict(img="debtchat", crop=[600,1440], rot=1,
      hl=[[29.55,20,250,650,150]]),
      actors=[A(W3,300,1600,437,"none",0,"wow"), A("wawa_wow",740,1640,361,"none",talk=True)]),
 dict(t0=31.45, bg="note",   label="ถามก่อนเสมอ", lc=2, card=dict(img="askfirst", crop=[780,1440], rot=-1.5,
      hl=[[33.1,20,520,640,110]]),
      actors=[A("wawa_hi",270,1640,380,"none",anim="nod",talk=True), A(W3,720,1610,418,"slide",0,"nod")], passobj=32.3),
 dict(t0=33.95, bg="gradient", label="ไม่ต้องลงแอป", lc=3, g="web",
      actors=[A("c_bit",270,1650,304,"jump",0,"bob"), A("wawa_cheer",720,1640,380,"pop",0.1,talk=True)]),
 dict(t0=35.90, bg="coins",  label="", lc=0, g="cta",
      actors=[A("wawa_tip",300,1710,361,"pop",0.1,"pointdown",talk=True), A(W3,740,1690,380,"rise",0.3,"wink")]),
]
for i, s in enumerate(S):
    s["t1"] = S[i+1]["t0"] if i+1 < len(S) else TOTAL
    s["i"] = i

# voice loudness per frame for the talking bounce
with wave.open("vo.wav") as w:
    sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)/32768
hop = sr//FPS; n = int(TOTAL*FPS)
rms = [float(np.sqrt(np.mean(x[i*hop:(i+1)*hop]**2))) if i*hop < len(x) else 0 for i in range(n)]
m = max(rms); rms = [round(min(1, r/m*1.6), 3) for r in rms]

json.dump(dict(fps=FPS, total=TOTAL, shots=S, cap=CAP, rms=rms,
               cast=[k for k in ["mochi","som","honey","puy","jib","kao","night","mok","radio","bit","owl","tiger","ninja","eye","drag","mage","knight","bat","imp","samu","kitsune","aom","buff"]]),
          open("tl2.json","w"), ensure_ascii=False)
print("shots", len(S), "frames", n)
