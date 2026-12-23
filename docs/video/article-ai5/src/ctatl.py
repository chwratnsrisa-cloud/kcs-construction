import json
exec(open('tl9.py').read().split('# ---- caption chunk times ----')[0].replace("SEC=sys.argv[1]","SEC='I'").replace("LJ=json.load(open(f'{KEY}_lines.json'));TOTAL=LJ['total'];L=LJ['lines']","L=[]"))
T=3.4
sh=dict(bg=['rays','#14532d','#052e16'],tr='zoom',nocap=True,punch=[0.9],t0=0,t1=T,
   panels=[PN(CTA,110,300,860,0.05,anim=[dict(type='hl',sel='.w',at=0.9,c='#facc15')]),PN(DISC,70,1040,940,0.4,frm='d')],
   kt=[P('อยากเห็นไม้ช้อนหุ้นที่คุณสนใจ',1.4,y=200,bg='#4ade80',size=46,anim='slam',rot=-2)],conf=[dict(at=0.9,x=540,y=650)],
   chars=[C([[0,'w3_wave']],230,1830,430),C([[0,'t_spoon']],850,1830,450)])
n=int(T*30)
json.dump(dict(fps=30,total=T,shots=[sh],cap=[],rmsW=[0]*n,rmsB=[0]*n,curSp=[None]*n),open('XCTA_tl.json','w'),ensure_ascii=False)
import numpy as np,wave
with wave.open('XCTA_vo.wav','wb') as o:o.setnchannels(1);o.setsampwidth(2);o.setframerate(44100);o.writeframes(np.zeros(int(T*44100),np.int16).tobytes())
print('cta ok')
