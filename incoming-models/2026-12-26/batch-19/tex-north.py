from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
rng=np.random.default_rng(202612260700);N=512
def noise(n):return np.array(Image.fromarray(rng.integers(10,245,(n,n),dtype=np.uint8)).resize((N,N),Image.Resampling.BICUBIC))/255-.5
n=noise(12)*8+noise(60)*8+noise(N)*4
spec={3717:([205,205,202],[104,104,101],[93,65,58],[184,179,174]),3738:([220,218,195],[124,125,117],[115,75,60],[191,187,172]),3212:([224,220,201],[132,128,116],[105,86,67],[214,210,199]),3437:([226,215,181],[139,125,106],[135,88,64],[222,210,186]),1822:([158,158,142],[124,125,113],[131,103,92],[124,153,119]),7:([225,218,181],[126,124,111],[123,85,70],[195,188,164]),3873:([230,229,222],[139,95,84],[158,79,63],[185,165,141]),1821:([223,174,157],[143,111,105],[121,87,66],[194,182,155])}
for cp,(facade,plinth,roof,trim) in spec.items():
 p=Path('tex'+str(cp));p.mkdir(exist_ok=True)
 for nm,base in [('plaster',facade),('neutral',[180,177,170]),('plinth',plinth),('trim',trim),('portal',[142,115,89]),('green',[155,190,106]),('woodface',[84,67,53] if cp==3212 else [106,72,48] if cp==1814 else [158,102,58]),('roofother',[115,87,72])]:
  if nm=='woodface' and cp in (3212,7,1821):
   a=np.uint8(np.clip(np.array([84,67,53] if cp==3212 else [106,72,48])+n[:,:,None],0,255));im=Image.fromarray(a);dd=ImageDraw.Draw(im)
   for yy in range(-N,N,34):
    if cp==3212:dd.line((yy,0,yy,N),fill=(65,50,40),width=2)
    else:dd.line((0,yy,N,yy),fill=(79,49,32),width=2)
   im.save(p/(nm+'.png'))
  else:Image.fromarray(np.uint8(np.clip(np.array(base)+n[:,:,None],0,255))).save(p/(nm+'.png'))
 im=Image.new('RGB',(N,N),(180,128,73));dd=ImageDraw.Draw(im)
 for yy in range(0,N,36):dd.line((0,yy,N,yy),fill=(121,81,44),width=2)
 Image.fromarray(np.uint8(np.clip(np.asarray(im,dtype=float)+n[:,:,None],0,255))).save(p/'woodwarm.png')
 if cp==1778:
  im=Image.new('RGB',(N,N),tuple(facade));d=ImageDraw.Draw(im)
  for y in range(0,N,36):
   d.line((0,y,N,y),fill=tuple(np.array(facade)-25),width=2);d.line((0,y+3,N,y+3),fill=tuple(np.minimum(np.array(facade)+7,255)),width=2)
  im.save(p/'plaster.png')
 im=Image.new('RGB',(N,N),(158,154,144) if cp in (3717,3738) else (170,159,146));d=ImageDraw.Draw(im)
 if cp in (3717,3738):
  for y in range(0,N,11):
   x=-int(rng.integers(10,38))
   while x<N:
    w=int(rng.integers(30,88));v=int(rng.integers(-23,25));col=np.array([131,134,126])+v
    d.rectangle((x+1,y+1,x+w-1,y+10),fill=tuple(np.clip(col,0,255)));x+=w
 else:
  for y in range(0,N,25):
   for x in range(-48 if y%50 else 0,N,52):
    v=int(rng.integers(-12,13));col=np.array([179,143,105] if cp==3873 else [137,62,46])+v;d.rectangle((x+1,y+1,x+50,y+23),fill=tuple(np.clip(col,0,255)))
 Image.fromarray(np.uint8(np.clip(np.asarray(im,dtype=float)+n[:,:,None],0,255))).save(p/'brickfront.png')
 if cp in ():
  im=Image.new('RGB',(N,N),tuple(roof));d=ImageDraw.Draw(im)
  for x in range(0,N,48):d.line((x,0,x,N),fill=tuple(np.array(roof)-21),width=2);d.line((x+3,0,x+3,N),fill=tuple(np.minimum(np.array(roof)+9,255)),width=1)
  for y in range(0,N,88):d.line((0,y,N,y),fill=tuple(np.array(roof)-10),width=2)
  im.save(p/'roof.png');continue
 im=Image.new('RGB',(N,N),tuple(np.array(roof)-12));d=ImageDraw.Draw(im)
 for y in range(0,N,44):
  for x in range(-24 if y%88 else 0,N,48):
   v=int(rng.integers(-6,7));d.rounded_rectangle((x,y,x+46,y+42),radius=5,fill=tuple(np.array(roof)+v));d.line((x,y+40,x+46,y+40),fill=tuple(np.array(roof)-12+v),width=2)
 Image.fromarray(np.uint8(np.clip(np.asarray(im,dtype=float)+n[:,:,None]*.16,0,255))).save(p/'roof.png')
