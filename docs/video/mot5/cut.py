# cut every sheet into figures: python3 cut.py
from PIL import Image;import numpy as np
S='/tmp/claude-0/s/186562664521/scratchpad/'
def boxes(A,n,rows):
    H,W=A.shape;ys=A.sum(1);out=[];mid=min(range(int(H*.42),int(H*.58)),key=lambda y:ys[y]);print('row split',mid,ys[mid])
    for (y0,y1) in((0,mid),(mid,H)):
        x=A[y0:y1].sum(0);cols=[int(W*i/n) for i in range(n+1)]
        for i in range(1,n):
            c=cols[i];r=range(c-int(W/n*.32),c+int(W/n*.32));m=min(x[q] for q in r);g=[q for q in r if x[q]<=m+1];cols[i]=min(g,key=lambda q:abs(q-c));print('  col',cols[i],m,end='')
        out+=[(cols[i],y0,cols[i+1],y1) for i in range(n)]
    print();return out
import json
for d,n in(('m1-ghost',4),('m2-court',4),('m3-voyager',3),('m4-mae',4),('m5-roach',4)):
    a=np.array(Image.open(d+'/sheet.png').convert('RGBA')).astype(float);a[...,3]=np.clip((a[...,3]-60)/160,0,1)*255;A=a[...,3]>110;print(d);sz={};P=[]
    for k,(x0,y0,x1,y1) in enumerate(boxes(A,n,2)):
        c=a[y0:y1,x0:x1];M=c[...,3]>110;ys=np.where(M.sum(1)>3)[0];xs=np.where(M.sum(0)>3)[0];c=c[max(0,ys[0]-3):ys[-1]+2,max(0,xs[0]-3):xs[-1]+3];p=Image.fromarray(c.astype('uint8'));p=p.resize((p.width*2,p.height*2),3);p.save(f'{d}/c{k+1}.png');sz[k+1]=p.size;P.append(p)
    json.dump(sz,open(d+'/sz.json','w'));print(sz)
W=Image.new('RGB',(2000,1080),(110,130,140))
for i,(d,k) in enumerate((('m1-ghost',3),('m1-ghost',4),('m5-roach',2),('m5-roach',3))):q=Image.open(f'{d}/c{k}.png');q.thumbnail((500,1060));W.paste(q,(i*500,0),q);print(d,k,'scale',q.width/Image.open(f'{d}/c{k}.png').width)
W.save(S+'cl.png')
