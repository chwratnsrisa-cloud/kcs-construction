# lip-sync variants: swap mouth patches between poses with a soft mask
from PIL import Image,ImageDraw,ImageFilter;import numpy as np
I={k:Image.open(k+'.png').convert('RGBA') for k in('s0','s1','s2','s3','m0','m1','m2','m3')}
def off(a,b,box):
    x0,y0,x1,y1=box;A=np.array(I[a].convert('L'),float)[y0:y1,x0:x1];B=np.array(I[b].convert('L'),float);best=None
    for dy in range(-24,25,2):
        for dx in range(-40,41,2):
            C=B[y0+dy:y1+dy,x0+dx:x1+dx]
            if C.shape!=A.shape:continue
            e=abs(A-C).mean()
            if best is None or e<best[0]:best=(e,dx,dy)
    return best
def patch(dst,src,c,r,d,f=9):
    w,h=dst.size;m=Image.new('L',(w,h),0);ImageDraw.Draw(m).ellipse((c[0]-r[0],c[1]-r[1],c[0]+r[0],c[1]+r[1]),fill=255);m=m.filter(ImageFilter.GaussianBlur(f))
    s=Image.new('RGBA',(w,h));s.paste(src,(-d[0],-d[1]));o=dst.copy();o.paste(s,(0,0),m);o.putalpha(dst.getchannel('A'));return o
ear=(180,150,660,330)
d1=off('s0','s1',ear);d3=off('s0','s3',ear);print(d1,d3)
V={'s0a':I['s0'],'s0b':patch(I['s0'],I['s3'],(420,402),(100,52),d3[1:]),'s0c':patch(I['s0'],I['s1'],(420,425),(105,95),d1[1:])}
V['s3a']=patch(I['s3'],I['s0'],(420+d3[1],405+d3[2]),(105,60),(-d3[1],-d3[2]));V['s3b']=I['s3']
V['m1a']=patch(I['m1'],I['m3'],(400,285),(44,40),(-5,-10),5);V['m1b']=I['m1'];V['m3a']=I['m3'];V['m3b']=patch(I['m3'],I['m1'],(395,274),(42,36),(5,10),5)
# m0 closed: squeeze the mouth rows
a=np.array(I['m0']);o=a.copy();t,b=203,254
for x in range(328,398):
    k=1-min(1,abs(x-363)/35)**4
    for y in range(t,b+36):
        u=(y-t)/(b+36-t);ys=t+ (u*6 if u<.12 else 0);src=(t-3+u*20 if u<.1 else b-2+(y-t-.1*(b+36-t))*(38/(.9*(b+36-t))))
        o[y,x]=a[int(round(y*(1-k)+src*k)),x]
V['m0a']=Image.fromarray(o);V['m0b']=I['m0'];V['s2a']=I['s2'];V['m2a']=I['m2']
for k,v in V.items():v.save('p_'+k+'.png')
W=Image.new('RGB',(2000,1000),(60,90,80))
for i,(k,b) in enumerate([('s0a',0),('s0b',0),('s0c',0),('s3a',0),('m0a',1),('m1a',1),('m3b',1),('m0b',1)]):
    p=V[k].crop((120,80,720,680) if not b else (230,50,530,350)).resize((490,490));W.paste(p,(i%4*500,i//4*500),p)
W.save('/tmp/claude-0/s/186562664521/scratchpad/c.png')
