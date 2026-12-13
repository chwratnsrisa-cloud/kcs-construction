# builds the own-website copy of the app into ../../aom-t/  (python3 web/build.py, from money/)
import re,shutil,os,sys
src=open("index.html").read(); out=os.path.join("..","aom-t"); os.makedirs(out,exist_ok=True)
s=src.replace('<html lang="th">','<html lang="th" data-web="1">',1)
assert 'data-web="1"' in s
head='<link rel="manifest" href="manifest.webmanifest">\n<meta name="apple-mobile-web-app-capable" content="yes">\n<meta name="mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-title" content="Aom-T">\n<meta property="og:title" content="Aom-T แอปออมเงิน สนุกได้ทุกวัย">\n<meta property="og:image" content="icon-512.png">\n'
s=s.replace('<title>',head+'<title>',1)
# the developer's stats database (public anon key; it can only call the two locked functions)
import json
cf=os.path.join("web","stats.json")
if os.path.exists(cf):
    c=json.load(open(cf)); assert c["statsUrl"].startswith("https://") and c["statsKey"]
    jc={"statsUrl":c["statsUrl"],"statsKey":c["statsKey"]}
    if c.get("pushKey"): jc["pushKey"]=c["pushKey"]   # public push key: phones can get ladder alerts with the app closed
    s=s.replace('<script>','<script>window.JAR6_CONFIG='+json.dumps(jc)+';</script>\n<script>',1)
    print("stats on"+(" + push" if c.get("pushKey") else ""))
open(os.path.join(out,"index.html"),"w").write(s)
for f in ["sw.js","manifest.webmanifest","icon-192.png","icon-512.png"]: shutil.copy(os.path.join("web",f),out)
shutil.copy("en.json",out)   # English words, loaded only when English is chosen
shutil.copy("lwc.js",out)   # TradingView Lightweight Charts (Apache-2.0), loaded when the candle chart opens
if os.path.exists(os.path.join("web","stocks.json")): shutil.copy(os.path.join("web","stocks.json"),out)   # first copy; the site's scheduled job keeps it fresh
os.makedirs(os.path.join(out,"tools"),exist_ok=True)
for f in ["stocks.py","stx.py","claude_pack.py","news.py"]: shutil.copy(os.path.join("tools",f),os.path.join(out,"tools",f))   # the site's data job runs these
shutil.copy(os.path.join("tools","push.py"),os.path.join(out,"tools","push.py"))
pj=os.path.join(out,"tools","push.json")
if os.path.exists(cf) and json.load(open(cf)).get("pushKey"):
    c=json.load(open(cf)); json.dump({"url":c["statsUrl"],"key":c["statsKey"],"pub":c["pushKey"],"site":"https://aom-t.github.io"},open(pj,"w"))
elif os.path.exists(pj): os.remove(pj)
os.makedirs(os.path.join(out,".github","workflows"),exist_ok=True); shutil.copy(os.path.join("web","github","data.yml"),os.path.join(out,".github","workflows","data.yml")); shutil.copy(os.path.join("web","github","news.yml"),os.path.join(out,".github","workflows","news.yml"))
print("built",len(s))
