import re,json,subprocess,os,sys
from PIL import Image
S=sys.argv[1];G=S+'/gal'
exec(open('article-ai5/src/posts9.py').read())
C=[]
def add(k,g,t,v,cov,cap,pin='',warn=''):
    d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',v]))
    im=Image.open(cov).convert('RGB');im.save(f'{G}/c/{k}.jpg',quality=92);w=im.copy();w.thumbnail((300,534));w.save(f'{G}/t/{k}.jpg',quality=78)
    s=f'{S}/small/{os.path.basename(v)}';small=os.path.getsize(v)>32*1024*1024
    C.append(dict(k=k,g=g,t=t,d=round(d),cap=cap.strip(),pin=pin.strip(),warn=warn,small=small,src=os.path.abspath(s if small else v)))
for p in re.split(r'\n---\n',open('kcs-s20/POST.md').read())[1:]:
    m=re.match(r'\s*## EP\.(\d+) (.*)\n',p);n=int(m[1]);b=p[m.end():].strip()
    c,_,pin=b.partition('คอมเมนต์ปักหมุด:')
    add(f'KCS-EP{n:02d}','s20',f'EP.{n} {m[2]}',f'kcs-s20/out/kcs-s20-ep{n:02d}.mp4',f'kcs-s20/out/kcs-s20-ep{n:02d}-cover.jpg',c,pin)
def sec(t,h):
    m=re.search(r'^## '+h+r'[^\n]*\n(.*?)(?=^## |\Z)',t,re.S|re.M);return m[1].strip() if m else ''
def kcs(k,g,v,cov,f,title=None,warn=''):
    t=open(f).read();add(k,g,title or re.match(r'# (.*)',t)[1],v,cov,sec(t,'แคปช')+'\n\n'+sec(t,'แฮชแท็ก'),sec(t,'คอมเมนต์ปักหมุด'),warn)
people='มีคนจริงในคลิป โพสต์เมื่อแน่ใจว่าคนในภาพอนุญาตแล้ว'
price='ก่อนโพสต์ เช็กราคาบ้าน 36 ตร.ม. ในคลิป (300,000 บาท) เพราะในแอปมีอีกจุดเขียน 360,000'
kcs('KCS-promo','kad','kcs-promo/kcs-promo.mp4','kcs-promo/kcs-promo-cover.jpg','kcs-promo/post.md','แนะนำแอป K.C.S กับน้องเค',price)
kcs('KCS-3d','kad','kcs-3d/kcs-3d.mp4','kcs-3d/kcs-3d-cover.jpg','kcs-3d/post.md','เช็ก 3 เรื่องก่อนเซ็นสัญญา',price)
kcs('KCS-ad','kad','kcs-ad/kcs-ad.mp4','kcs-ad/kcs-ad-cover.jpg','kcs-ad/post.md','ใครรับผิดชอบบ้านคุณจนเสร็จ?',people)
for i in range(1,6): 
    f=f'kcs-series/ep0{i}/post.md';kcs(f'KCS-short{i}','k30',f'kcs-series/kcs-ep0{i}.mp4',f'kcs-series/kcs-ep0{i}-cover.jpg',f,re.sub(r'^# EP\.(\d) ',r'สั้น \1 ',open(f).readline().strip()),people if i==1 else '')
O='aomt-'
def code(f,h):
    return re.search(r'### '+h+r'\s*```\n(.*?)```',open(f).read(),re.S)[1]
add('AomT-01-ep0','ao','ออมทีทำอะไรได้บ้าง 14 อย่าง',O+'short-ep0.mp4',O+'short-ep0-cover.jpg',code(O+'short-ep0-caption.md','TikTok'))
fr=S+'/tutc.png';subprocess.run(['ffmpeg','-v','error','-y','-ss','2.5','-i','aomt-tutorial.mp4','-frames:v','1',fr],check=True)
add('AomT-02-tutorial','ao','สอนใช้แอปออมทีใน 1 นาที',O+'tutorial.mp4',fr,'เพิ่งเริ่มใช้แอปออมที เริ่มตรงไหนดี?\nวาวาพาทำทีละขั้น ใส่รายได้ จดรายจ่าย ตั้งเป้าเก็บเงิน วางแผนปลดหนี้ แล้วก็เล่นเกมตอบคำถาม\n\nลืมขั้นไหน เปิดดูซ้ำได้ในหน้า "ฉัน"\n\nหน้าจอในคลิปใช้ข้อมูลสมมติ · เสียงและภาพตัวละครสร้างด้วย AI\n\n#ออมที #AomT #จัดการเงิน #ออมเงิน #สอนใช้แอป')
for k,t,f in(('AomT-03-debt','ปลดหนี้ โปะก้อนไหนก่อน','debt'),('AomT-04-spoon','ไม้ช้อน แบ่งเงินซื้อหุ้นกับพี่ทุน','spoon'),('AomT-05-news-nvda','ข่าว NVDA ร่วง 4.6%','news-nvda')):
    x=open(f'{O}short-{f}-caption.md').read()
    add(k,'ao',t,f'{O}short-{f}.mp4',f'{O}short-{f}-cover.jpg',sec(x,'แคปชั่น \(TikTok') if f=='debt' else sec(x,'TikTok'),'','ข่าววันที่ 22–23 ธ.ค. 69 ราคาหุ้นในคลิปเก่าแล้ว' if f=='news-nvda' else '')
add('AomT-06-intro','aa','5 หุ้น AI ในบทความ (เปิดเรื่อง)',O+'short-intro.mp4',O+'short-intro-cover.jpg','กำไรโต แต่ราคาหุ้นร่วง แบบนี้เรียกว่าของถูก หรือกับดัก?\nพี่ทุนกับวาวาเปิดโพสต์ของ อ.Shay ที่พูดถึง 5 หุ้น AI: VRT, DOCN, ALAB, ASTS และ CRDO\nดูทีละตัวได้ในคลิปต่อไป'+END+'\n\n#หุ้นAI #หุ้นอเมริกา #ออมที #AomT #มือใหม่หัดลงทุน')
for i,(k,f) in enumerate((('V','vrt'),('D','docn'),('A','alab'),('S','asts'),('C','crdo')),7):
    add(f'AomT-{i:02d}-{f}','aa',POSTS[k][0],f'{O}short-{f}.mp4',f'{O}short-{f}-cover.jpg',text(k))
add('AomT-12-full','aa',POSTS['MAIN'][0]+' แนวนอน',O+'article-main-169.mp4',O+'article-main-cover.jpg',text('MAIN'))
add('AomT-13-duo','ap','จับจังหวะหุ้นโคตรยาก (ตัดใหม่)',O+'creator-duo-v4.mp4',O+'creator-duo-v4-thumbnail-suit.png',open('creator-duo/caption-v4.txt').read())
add('AomT-14-review','ap','รีวิวแอปออมที (ฉบับยาว)',O+'creator-review.mp4',O+'creator-review-cover.jpg','ผมมีแอปออมทีมาให้ดู: ดูข้อมูลบริษัทและข่าว แบ่งงบซื้อหุ้นเป็นไม้ จัดงบเงินเดือน แล้วก็มีเกมสอนการเงิน\nแอปไม่ได้ซื้อขายหุ้นแทนเรา ต้องเปิดแอปโบรกเกอร์ของตัวเอง\n\nอยากลอง คอมเมนต์คำว่า "ออม"\n\nข้อมูลเพื่อการศึกษา ไม่ใช่คำแนะนำการลงทุน · มาสคอตสร้างด้วย AI\n\n#ออมที #AomT #มือใหม่หัดลงทุน #การเงินส่วนบุคคล')
json.dump(C,open(S+'/clips.json','w'),ensure_ascii=False,indent=1)
for c in C: print(c['k'],c['d'],len(c['cap']),len(c['pin']),c['small'],c['cap'][-45:].replace('\n','|'))
