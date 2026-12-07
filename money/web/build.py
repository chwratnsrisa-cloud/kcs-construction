# builds the own-website copy of the app into ../../aom-t/  (python3 web/build.py, from money/)
import re,shutil,os,sys
src=open("index.html").read(); out=os.path.join("..","aom-t"); os.makedirs(out,exist_ok=True)
s=src.replace('<html lang="th">','<html lang="th" data-web="1">',1)
assert 'data-web="1"' in s
head='<link rel="manifest" href="manifest.webmanifest">\n<meta name="apple-mobile-web-app-capable" content="yes">\n<meta name="mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-title" content="Aom T">\n<meta property="og:title" content="Aom T แอปออมเงิน สนุกได้ทุกวัย">\n<meta property="og:image" content="icon-512.png">\n'
s=s.replace('<title>',head+'<title>',1)
open(os.path.join(out,"index.html"),"w").write(s)
for f in ["sw.js","manifest.webmanifest","icon-192.png","icon-512.png"]: shutil.copy(os.path.join("web",f),out)
print("built",len(s))
