from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
rng=np.random.default_rng(202612260430);N=512
def noise(n):return np.array(Image.fromarray(rng.integers(10,245,(n,n),dtype=np.uint8)).resize((N,N),Image.Resampling.BICUBIC))/255-.5
n=noise(12)*8+noise(60)*8+noise(N)*4
spec={3938:([232,230,224],[102,102,100],[64,67,71],[221,219,213]),3620:([207,144,115],[139,111,85],[165,81,46],[174,122,98]),1777:([184,97,82],[109,63,54],[65,65,66],[210,133,117]),3676:([211,177,170],[126,110,107],[88,57,51],[181,135,125]),132:([233,231,223],[100,103,103],[75,82,88],[222,221,214])}
for cp,(facade,plinth,roof,trim) in spec.items():
 p=Path('tex'+str(cp));p.mkdir(exist_ok=True)
 for nm,base in [('plaster',facade),('neutral',[180,177,170]),('plinth',plinth),('trim',trim),('portal',[146,121,81]),('green',[148,173,139]),('woodface',[122,93,65]),('roofother',[115,87,72])]:
  Image.fromarray(np.uint8(np.clip(np.array(base)+n[:,:,None],0,255))).save(p/(nm+'.png'))
 for name,col in [('plaster',facade)] if cp==1765 else [('plinth',plinth)] if cp==1771 else []:
  im=Image.new('RGB',(N,N),(166,158,142) if cp==1765 else (97,69,63));d=ImageDraw.Draw(im)
  for y in range(0,N,25):
   for x in range(-48 if y%50 else 0,N,52):
    v=int(rng.integers(-19,20));d.rectangle((x+1,y+1,x+50,y+23),fill=tuple(np.array(col)+v))
  Image.fromarray(np.uint8(np.clip(np.asarray(im,dtype=float)+n[:,:,None],0,255))).save(p/(name+'.png'))
 if cp==1777:
  Image.fromarray(np.uint8(np.clip(np.array(roof)+n[:,:,None],0,255))).save(p/'roof.png');continue
 if cp==132:
  im=Image.new('RGB',(N,N),tuple(roof));d=ImageDraw.Draw(im)
  for x in range(0,N,78):
   d.line((x,0,x,N),fill=(43,49,53),width=4);d.line((x+4,0,x+4,N),fill=(100,106,111),width=2)
  im.save(p/'roof.png');continue
 im=Image.new('RGB',(N,N),tuple(np.array(roof)-12));d=ImageDraw.Draw(im)
 for y in range(0,N,44):
  for x in range(-24 if y%88 else 0,N,48):
   v=int(rng.integers(-6,7));d.rectangle((x,y,x+46,y+42),fill=tuple(np.array(roof)+v));d.line((x,y+40,x+46,y+40),fill=tuple(np.array(roof)-12+v),width=2)
 Image.fromarray(np.uint8(np.clip(np.asarray(im,dtype=float)+n[:,:,None]*.16,0,255))).save(p/'roof.png')
