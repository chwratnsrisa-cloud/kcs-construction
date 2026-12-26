# talking and blinking versions of the close-up, plus a soft glow for every pose
from PIL import Image,ImageDraw,ImageFilter;import numpy as np
S='/tmp/claude-0/s/186562664521/scratchpad/';p=Image.open('t8.png').convert('RGBA');a=np.array(p).astype(float)
def mouth(o,hw,op):
    r=a.copy();cx=428;y0=607
    for x in range(cx-hw,cx+hw+1):
        u=(x-cx)/hw;d=op*(1-u*u)**.8;top=y0-2*(1-abs(u))
        for y in range(int(y0-4),y0+75):
            k=y-top
            if k<0:continue
            if k<d:
                e=min(1,k/2.5,(d-k)/2.5);c=26+ (70*max(0,(k/d-.55)) if op>12 else 0);r[y,x,:3]=a[int(top),x,:3]*(1-e)*.55+c*e
            else:
                f=max(0,1-(k-d)/60);src=y-d*f;s0=int(src);w=src-s0;r[y,x]=a[s0,x]*(1-w)+a[s0+1,x]*w
    Image.fromarray(r.clip(0,255).astype('uint8')).save(o)
mouth('t8b.png',30,9);mouth('t8c.png',36,20)
r=a.copy()
for cx,x0,x1 in((320,262,378),(526,470,586)):
    for x in range(x0,x1):
        u=(x-(x0+x1)/2)/((x1-x0)/2);h=34*(1-u*u)**.5;t=int(456-h-6);b=int(456+h+6)
        for y in range(t,b):
            k=(y-t)/(b-t);r[y,x,:3]=(a[t-2,x,:3]*(1-k)+a[b+2,x,:3]*k)*.5+112
q=Image.fromarray(r.clip(0,255).astype('uint8'));m=Image.new('L',p.size,0);g=ImageDraw.Draw(m)
for cx in(320,526):g.ellipse((cx-60,412,cx+60,500),fill=255)
m=m.filter(ImageFilter.GaussianBlur(5));k=p.copy();k.paste(q.filter(ImageFilter.GaussianBlur(3)),(0,0),m)
big=Image.new('RGBA',(p.width*3,p.height*3));g=ImageDraw.Draw(big)
for cx,s in((320,-1),(526,1)):
    P=[];n=40
    for i in range(n+1):
        u=-1+2*i/n;x=cx+u*52;y=462+13*(1-u*u);P.append((x,y,(1-abs(u)**3)*3.4+1))
    for x,y,w in P:g.ellipse((3*(x-w),3*(y-w*.8),3*(x+w),3*(y+w*.8)),fill=(22,22,24,255))
    for j in range(4):
        u=s*(.45+j*.17);x=cx+u*52;y=462+13*(1-u*u);g.line((3*x,3*y,3*(x+s*11),3*(y+10-j*2)),fill=(22,22,24,255),width=6)
k.alpha_composite(big.resize(p.size,3));k.putalpha(p.getchannel('A'));k.save('t8k.png')
for i in range(1,9):
    s=Image.open(f't{i}.png').getchannel('A');w=Image.new('L',(s.width+240,s.height+240),0);w.paste(s,(120,120));al=Image.fromarray(np.clip(np.array(w.filter(ImageFilter.GaussianBlur(46)),float)*.42+np.array(w.filter(ImageFilter.GaussianBlur(14)),float)*.2,0,255).astype('uint8'));o=Image.new('RGBA',w.size,(255,255,255,0));o.putalpha(al);o=o.resize((w.width//2,w.height//2));o.save(f'g{i}.png')
W=Image.new('RGB',(2400,620))
for i,n in enumerate(['t8','t8b','t8c','t8k']):c=Image.open(n+'.png').crop((130,250,730,860));W.paste(c,(i*600,0),c)
W.save(S+'c.png')
