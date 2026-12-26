from PIL import Image,ImageDraw
from pathlib import Path
import numpy as np
rng=np.random.default_rng(20261226);N=512
def noise(n):return np.array(Image.fromarray(rng.integers(10,245,(n,n),dtype=np.uint8)).resize((N,N),Image.Resampling.BICUBIC))/255-.5
n=noise(12)*8+noise(60)*7+noise(N)*4
for cp,plaster,plinth,roof,trim in [(3297,[220,217,206],[143,94,83],[80,82,84],[129,131,130])]:
 p=Path('tex'+str(cp));p.mkdir(exist_ok=True)
 for nm,base in [('plaster',plaster),('neutral',[180,177,170]),('plinth',plinth),('trim',trim),('portal',[146,121,81])]:
  Image.fromarray(np.uint8(np.clip(np.array(base)+n[:,:,None],0,255))).save(p/(nm+'.png'))
 im=Image.new('RGB',(N,N),tuple(np.array(roof)-12));d=ImageDraw.Draw(im)
 if cp==2298:
  for x in range(0,N,28):
   v=int(rng.integers(-4,5));d.rectangle((x,0,x+27,N),fill=tuple(np.array(roof)+v));d.line((x+1,0,x+1,N),fill=tuple(np.array(roof)-13+v),width=2)
 else:
  for y in range(0,N,48):
   for x in range(-28 if y%96 else 0,N,56):
    v=int(rng.integers(-6,7));d.rectangle((x,y,x+55,y+45),fill=tuple(np.array(roof)+v));d.line((x,y+44,x+55,y+44),fill=tuple(np.array(roof)-12+v),width=2)
 Image.fromarray(np.uint8(np.clip(np.asarray(im,dtype=float)+n[:,:,None]*.16,0,255))).save(p/'roof.png')
