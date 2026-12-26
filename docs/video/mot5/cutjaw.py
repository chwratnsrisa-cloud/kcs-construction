# half-open mouths for the ghost and the cockroach
from PIL import Image;import numpy as np
def jaw(f,o,q,t0,b0,e0,x0,x1,fd):
    s=np.array(Image.open(f)).astype(float);h=s.shape[0];r=s.copy();D=(b0-t0)*(1-q);y=np.arange(t0,e0)
    for x in range(max(0,x0-fd),min(s.shape[1],x1+fd)):
        v=1. if x0<=x<=x1 else 1-((x0-x) if x<x0 else (x-x1))/fd;v=v*v*(3-2*v);d=D*v
        c=np.where(y<b0-d,t0+(y-t0)*(b0-t0)/(b0-t0-d),b0+(y-(b0-d))*(e0-b0)/(e0-b0+d));i=np.clip(c.astype(int),0,h-2);k=(c-i)[:,None];r[t0:e0,x]=s[i,x]*(1-k)+s[i+1,x]*k
    Image.fromarray(r.clip(0,255).astype('uint8')).save(o)
G='m1-ghost/';R='m5-roach/'
jaw(G+'c4.png',G+'c4b.png',.62,455,692,930,385,545,70);jaw(G+'c4.png',G+'c4a.png',.36,455,692,930,385,545,70)
jaw(R+'c3.png',R+'c3b.png',.62,585,925,1085,330,740,80)
