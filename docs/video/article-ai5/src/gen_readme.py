# Rebuild docs/video/article-ai5/README.md for the v2 clip set (dialogue voices, longer clips).
import json,re,sys
sys.path.insert(0,'.')
from script3 import SEC
from caps9 import CAPS
from posts9 import POSTS,text
OLD=open('/home/user/kcs-construction/docs/video/article-ai5/README.md').read()
keep=OLD[OLD.index('## 1. วิเคราะห์บทความ'):OLD.index('## 4. บทเต็ม')]
keep=keep.replace('## 3. ฮุก (6 แบบ) — เลือกแบบที่ 1','## 3. ฮุก (7 แบบ) — คลิปเต็มใช้แบบที่ 7')
keep=keep.rstrip()+'\n7. **(คลิปเต็ม v2)** "ห้าหุ้นเอไอ กำไรโตเกือบเท่าตัว… แต่ราคาร่วงยับ!" + เปิดปมไว้ "ตัวสุดท้ายมีกับดักที่น่ากลัวที่สุด" ให้ดูจนจบ (เฉลยจริงในช่วง CRDO)\n\n'
QC=json.load(open('qc9.json'))
NAME={'I':'เปิดเรื่อง','V':'VRT','D':'DOCN','A':'ALAB','S':'ASTS','C':'CRDO','O':'สรุป'}
out=['# Aom-T × บทความ อ.Shay — ชุดคลิป "5 หุ้นสาย AI" v2 (พี่ทุน × วาวา คุยกันจริง)\n',
'สถานะ ณ 23 ธ.ค. 69 · v2 แก้ตามคำติ: ข้อมูลน้อยเกินไป / คลิปไม่ตื่นเต้น / เสียงเฉื่อยขาดมิติ\n',
'| ชิ้นงาน | ความยาว | สถานะ |','|---|---|---|']
for k,v in QC['files'].items(): out.append(f"| {v['label']} | {v['dur']:.1f} วิ | {v['status']} |")
out+=['',
'**เปลี่ยนจาก v1**',
'- บทยาวขึ้น ~3 เท่า ใช้ตัวเลขเกือบทุกตัวในบทความ และติดป้ายที่มาทุกจอ (ตามบทความ / ประมาณการผู้เขียน / ความเห็นผู้เขียน / ตัวเลขสมมติ / ภาพประกอบ)',
'- เสียง: อัดเป็นบทสนทนาสองคนในไฟล์เดียว (vidIQ dialogue) ให้ตอบรับกันจริง มีพูดแทรก หัวเราะ กระซิบก่อนเฉลย ประโยคสั้นไม่เกิน ~6 วิ',
'- ตัดช่วงเงียบเหลือไม่เกิน 0.24 วิ และเร่ง 5% (เสียงไม่เพี้ยน)',
'- ภาพเปลี่ยนตามจังหวะพูด มีตัวเลขนับขึ้น กราฟแท่งวิ่ง เสียงกระแทกทุกตัวเลขใหญ่ และป้าย "หุ้นตัวที่ N/5"',
'- เสียงวาวาเปลี่ยนเป็น **Hammy** (เสียงเดิม Rung ไม่มีใน vidIQ) และจะใช้เสียงนี้ต่อไปทั้งชุด · พี่ทุนเสียงเดิม (ToNCe)',
'','---','',keep,
'## 4. บทเต็ม v2 (ข้อความที่ส่งเข้าเครื่องเสียงจริง · คำในวงเล็บเหลี่ยม = คำกำกับอารมณ์ ไม่ถูกอ่านออกเสียง)','',
'ไฟล์ต้นฉบับ: `src/script3.py` · คำบรรยายบนจอ: `src/caps9.py`','']
for k,L in SEC.items():
  out.append(f'### {NAME[k]}')
  for s,t in L: out.append(f"- **{'วาวา' if s=='W' else 'พี่ทุน'}:** {t}")
  out.append('')
out+=['## 5. ตารางตัดต่อ (สร้างจากไทม์ไลน์จริงที่ใช้เรนเดอร์)','']
for k in 'IVDASCO':
  t=json.load(open(f'X{k}_tl.json'));out+=[f'### {NAME[k]} ({t["total"]:.1f} วิ · {len(t["shots"])} ช็อต)','','| เวลา | ภาพบนจอ | ป้ายที่มา |','|---|---|---|']
  for s in t['shots']:
    vis=[]
    if s.get('phone'): vis.append('หน้าจอแอป '+s['phone']['img'])
    for p in s.get('panels',[]):
      m=re.search(r'>([^<>]{4,60})<',p['html']);vis.append('การ์ด: '+(m.group(1).strip() if m else 'ข้อมูล'))
    for kk in s.get('kt',[]):
      if kk.get('nosfx'): continue
      tx=re.sub('<[^>]+>','',kk['text']) or ('ตัวเลขนับ '+str(kk.get('count',['',''])[1]))
      vis.append(tx)
    vis=' · '.join(vis[:4]).replace('|','/')
    out.append(f"| {s['t0']:.1f}–{s['t1']:.1f} | {vis} | {s.get('foot','—')} |")
  out.append('')
out+=['## 6. แคปชั่น + แฮชแท็ก (วางได้เลย)','']
for k,lab in [('MAIN','คลิปเต็ม'),('V','Short VRT'),('D','Short DOCN'),('A','Short ALAB'),('S','Short ASTS'),('C','Short CRDO')]:
  out+=[f'### {lab}','','```',text(k),'```','']
out+=['## 7. ไฟล์',
'| ไฟล์ | คืออะไร |','|---|---|']
for k,v in QC['files'].items(): out.append(f"| `{v['path']}` | {v['label']} |")
out+=['| `docs/video/article-ai5/covers/*.jpg` | ปก 9:16 ครบ 6 แบบ (หน้าจอแอปจริง) |',
'| `docs/video/article-ai5/src/` | สคริปต์ทั้งหมดที่ใช้ทำ (บท, เสียง, ไทม์ไลน์, เรนเดอร์, มิกซ์) |','',
'## 8. ผลตรวจ (QC)','',
'| ไฟล์ | ภาพ | เสียง (LUFS / พีค) | จอดำ | ช่วงเงียบ > 1 วิ |','|---|---|---|---|---|']
for k,v in QC['files'].items(): out.append(f"| {v['label']} | {v['video']} | {v['lufs']} / {v['peak']} dBFS | {v['black']} | {v['silence']} |")
out+=['',*QC['notes'],'']
open('/home/user/kcs-construction/docs/video/article-ai5/README.md','w').write('\n'.join(out))
print('readme ok',len(out))
