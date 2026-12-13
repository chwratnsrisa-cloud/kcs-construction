import json,glob,sys,re
o=json.load(open('order.json',encoding='utf8'))
d={}
for e in sorted(glob.glob('e*.txt')):
    for l in open(e,encoding='utf8').read().split('\n'):
        if not l: continue
        i,_,v=l.partition('\t'); v=v.strip()
        if not v: continue
        k=o[int(i)].rstrip('\\')
        k=k.replace('\\n','\n').replace('\\"','"').replace("\\'","'").strip(); v=v.replace('\\n','\n')
        if not k: continue
        if k not in d: d[k]=v
        m=re.match(r'[^\u0e00-\u0e7f]+',k)
        if m and len(m.group())<len(k):
            pre=m.group(); k2=k[len(pre):].strip(); pv=pre.strip()
            if k2 and k2 not in d: d[k2]=v[len(pv):].strip() if pv and v.startswith(pv) else v
for k,v in list(d.items()):
    if '\n' in k:
        ks,vs=k.split('\n'),v.split('\n')
        if len(ks)==len(vs):
            for a,b in zip(ks,vs):
                a=a.strip(); b=b.strip(); m=re.match(r'[^\u0e00-\u0e7f]+',a)
                if m and len(m.group())<len(a): pv=m.group().strip(); a=a[len(m.group()):].strip(); b=b[len(pv):].strip() if pv and b.startswith(pv) else b
                if a and b and a not in d: d[a]=b
d.update(json.load(open('extra.json',encoding='utf8')))
d.update({"บาท":"baht","ข่าว":"News","กับ":"with","หน้า":"Page","กระปุก":"Jar","เป้าหมาย":"Goal","เก็บแล้ว":"Saved"})
for k,v in {"จ":"Mon","อ":"Tue","พ":"Wed","พฤ":"Thu","ศ":"Fri","ส":"Sat","อา":"Sun"}.items(): d.setdefault(k,v)
json.dump(d,open(sys.argv[1],'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
print(len(d))
