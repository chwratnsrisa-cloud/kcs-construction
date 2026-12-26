from PIL import Image;import numpy as np
a=np.array(Image.open('sheet.png').convert('RGBA'));print((a[...,3]<10).mean(),((a[...,3]>10)&(a[...,3]<245)).mean())
B=[(130,20,390,556),(600,40,900,556),(1120,10,1400,556),(1590,10,1890,556),(30,630,490,1135),(640,590,950,1135),(1110,590,1400,1103),(1560,585,2020,1139)]
W=Image.new('RGB',(2000,1200),(0,0,0))
for i,b in enumerate(B):
    c=a[b[1]:b[3],b[0]:b[2]].astype(float);al=np.clip((c[...,3]-40)/200,0,1);c[...,3]=al*255
    A=al>.5;ys=np.where(A.sum(1)>2)[0];xs=np.where(A.sum(0)>2)[0];m=6
    c=c[max(0,ys[0]-m):ys[-1]+m,max(0,xs[0]-m):xs[-1]+m];p=Image.fromarray(c.astype('uint8'));p=p.resize((p.width*2,p.height*2),3);p.save(f't{i+1}.png');print(i+1,p.size)
    p.thumbnail((480,580));W.paste(p,(i%4*500,i//4*600),p)
W.save('/tmp/claude-0/s/186562664521/scratchpad/c.png')
