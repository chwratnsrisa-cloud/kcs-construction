# cut the figures, match the two close-ups, and make in-between jaws for talking
from PIL import Image,ImageDraw,ImageFilter;import numpy as np
S='/tmp/claude-0/s/186562664521/scratchpad/';im=Image.open('sheet.png').convert('RGBA');a=np.array(im);H,W=a.shape[:2];k=W/1600
B=[(85,5,340,455),(475,5,725,450),(800,15,1100,436),(1208,20,1597,436),(20,525,380,890),(430,455,775,899),(800,510,1245,890),(1280,450,1550,892)]
B[2]=(800,15,1200,436)
P=[]
for i,b in enumerate(B):
    x0,y0,x1,y1=[int(v*k) for v in b];c=a[y0:y1,x0:min(x1,W)].astype(float)
    al=np.clip((c[...,3]-70)/150,0,1);c[...,3]=al*255;A=al>.5
    if i==2:  # drop the loose spit smudge on the right
        yy,xx=np.mgrid[:A.shape[0],:A.shape[1]];z=(xx>int(292*k))&(yy>int(188*k))&(yy<int(262*k));c[z,3]=0;A=c[...,3]>127
    ys=np.where(A.sum(1)>3)[0];xs=np.where(A.sum(0)>3)[0];c=c[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1];p=Image.fromarray(c.astype('uint8'));p=p.resize((p.width*2,p.height*2),3);p.save(f'c{i+1}.png');P.append(p);print(i+1,p.size)
# half-open jaw: squeeze the mouth of the roaring close-up, stretch the throat under it
s=np.array(P[2]).astype(float);h,w=s.shape[:2]
def jaw(q,o):
    r=s.copy();t0,b0,e0=470,745,1000;D=(b0-t0)*(1-q)
    for x in range(300,740):
        v=1.0 if 385<=x<=655 else max(0,1-(385-x if x<385 else x-655)/85);v=v*v*(3-2*v);d=D*v;y=np.arange(t0,e0)
        src=np.where(y<b0-d,t0+(y-t0)*(b0-t0)/(b0-t0-d),b0+(y-(b0-d))*(e0-b0)/(e0-b0+d));s0=np.clip(src.astype(int),0,h-2);f=(src-s0)[:,None];r[t0:e0,x]=s[s0,x]*(1-f)+s[s0+1,x]*f
    Image.fromarray(r.clip(0,255).astype('uint8')).save(o)
jaw(.55,'c3b.png');jaw(.25,'c3a.png')
W_=Image.new('RGB',(2000,1100),(70,110,95))
for i,p in enumerate(P):q=p.copy();q.thumbnail((480,530));W_.paste(q,(i%4*500,i//4*550),q)
V=Image.new('RGB',(2000,540),(70,110,95))
for i,n in enumerate(['c4','c3a','c3b','c3']):q=Image.open(n+'.png');q.thumbnail((500,540));V.paste(q,(i*500,0),q)
V.save(S+'c.png')
