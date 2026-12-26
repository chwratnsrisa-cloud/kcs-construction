import json,os,sys
S=sys.argv[1];C=json.load(open(S+'/clips.json'));U=json.load(open(S+'/urls.json')) if os.path.exists(S+'/urls.json') else {}
P=S+'/page';os.makedirs(P,exist_ok=True);o=[]
for c in C:
    if c['k'] in U or len(sys.argv)>2:
        o.append(dict({k:c[k] for k in('k','g','t','d','cap','pin','warn','small')},u=U.get(c['k'],'v/'+c['k']+'.mp4'),n=os.path.getsize(c['src']) if os.path.exists(c['src']) else 1))
open(P+('/test.html' if len(sys.argv)>2 else '/index.html'),'w').write(open(S+'/gal/index.html').read().replace('__DATA__',json.dumps(o,ensure_ascii=False).replace('<','\\u003c')))
print(len(o))
