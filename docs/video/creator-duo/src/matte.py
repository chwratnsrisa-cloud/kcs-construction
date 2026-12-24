import onnxruntime as o,numpy as np,sys,time
from PIL import Image
s=o.InferenceSession('../models/rvm.onnx',providers=['CPUExecutionProvider'])
f0,f1=int(sys.argv[1]),int(sys.argv[2])
rec=[np.zeros([1,1,1,1],np.float32)]*4;dr=np.array([0.4],np.float32)
def load(f):
  im=Image.open(f'fr/{f:05d}.jpg').resize((540,960),Image.BILINEAR)
  return (np.asarray(im,np.float32)/255).transpose(2,0,1)[None]
x=load(f0)
for _ in range(8): _,_,*rec=s.run(None,{'src':x,'r1i':rec[0],'r2i':rec[1],'r3i':rec[2],'r4i':rec[3],'downsample_ratio':dr})
t=time.time()
for f in range(f0,f1):
  x=load(f);fgr,pha,*rec=s.run(None,{'src':x,'r1i':rec[0],'r2i':rec[1],'r3i':rec[2],'r4i':rec[3],'downsample_ratio':dr})
  a=(np.clip(pha[0,0],0,1)*255).astype(np.uint8)
  m=np.zeros((960,540,4),np.uint8);m[...,:3]=255;m[...,3]=a
  Image.fromarray(m,'RGBA').save(f'mt/{f:05d}.png')
print('done',f1-f0,round((time.time()-t)/(f1-f0),3),'s/frame')
