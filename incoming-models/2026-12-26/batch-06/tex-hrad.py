from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
rng=np.random.default_rng(202612260500);N=512
def noise(n):return np.array(Image.fromarray(rng.integers(10,245,(n,n),dtype=np.uint8)).resize((N,N),Image.Resampling.BICUBIC))/255-.5
n=noise(12)*8+noise(60)*11+noise(N)*7
for cp in [1775,46460004]:
 p=Path('tex'+str(cp));p.mkdir(exist_ok=True)
 for nm,base in [('plaster',[218,215,205]),('neutral',[180,177,170]),('plinth',[143,139,125]),('trim',[184,163,122]),('portal',[146,121,81]),('green',[148,173,139]),('roofother',[151,86,61])]:Image.fromarray(np.uint8(np.clip(np.array(base)+n[:,:,None],0,255))).save(p/(nm+'.png'))
 # Irregular hand-laid rough stones; mortar between staggered polygonal shapes, non-photographic procedural pattern.
 im=Image.new('RGB',(N,N),(166,159,141));d=ImageDraw.Draw(im);y=0
 while y<N:
  h=int(rng.integers(30,57)); x=-int(rng.integers(10,85))
  while x<N:
   w=int(rng.integers(38,105));v=int(rng.integers(-19,25));color=np.array([170,160,139])+v;ifwarm=rng.random()<.30
   if ifwarm:color=color+np.array([17,5,-11])
   sh=int(rng.integers(4,10));pts=[(x+3,y+sh),(x+w*.21,y+2),(x+w*.76,y+int(rng.integers(1,8))),(x+w-3,y+sh),(x+w-4,y+h-7),(x+w*.68,y+h-2),(x+w*.19,y+h-4),(x+2,y+h*.63)]
   d.polygon(pts,fill=tuple(np.maximum(color-22,0)),outline=(126,119,107),width=1)
   pp=[(x+(a-x)*.96+1,y+(b-y)*.90+1)for a,b in pts];d.polygon(pp,fill=tuple(color),outline=tuple(np.minimum(color+16,255)),width=1)
   x+=w
  y+=h
 arr=np.asarray(im,dtype=float);arr=np.clip(arr+n[:,:,None]*1.55,0,255).astype('uint8');Image.fromarray(arr).save(p/'stone.png')
 # Aged upright oak timber and horizontal boarding; tile seams, dry-brushed colour variation.
 for nm,vertical in [('woodface',True),('boards',False)]:
  im=Image.new('RGB',(N,N),(75,64,52));d=ImageDraw.Draw(im)
  for x in range(0,N,29 if vertical else 34):
   vv=int(rng.integers(-14,17));col=(83+vv,72+vv,59+vv)
   if vertical:d.rectangle((x,0,x+27,N),fill=col);d.line((x+1,0,x+1,N),fill=(43,37,29),width=2)
   else:d.rectangle((0,x,N,x+32),fill=col);d.line((0,x+1,N,x+1),fill=(43,37,29),width=2)
  Image.fromarray(np.uint8(np.clip(np.asarray(im,dtype=float)+n[:,:,None],0,255))).save(p/(nm+'.png'))
 for nm,col in [('roof',[157,87,56]),('roofdark',[73,67,60])]:
  im=Image.new('RGB',(N,N),tuple(np.array(col)-13));d=ImageDraw.Draw(im)
  for y in range(0,N,36):
   for x in range(-19 if y%72 else 0,N,38):
    vv=int(rng.integers(-9,9));d.rectangle((x,y,x+36,y+34),fill=tuple(np.array(col)+vv));d.line((x,y+32,x+36,y+32),fill=tuple(np.array(col)-20+vv),width=2)
  Image.fromarray(np.uint8(np.clip(np.asarray(im,dtype=float)+n[:,:,None]*.32,0,255))).save(p/(nm+'.png'))
