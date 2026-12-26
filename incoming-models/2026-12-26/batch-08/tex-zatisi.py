from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
rng=np.random.default_rng(202612260630);N=512
def noise(n):return np.array(Image.fromarray(rng.integers(10,245,(n,n),dtype=np.uint8)).resize((N,N),Image.Resampling.BICUBIC))/255-.5
n=noise(12)*8+noise(60)*8+noise(N)*4
spec={3590:([224,211,182],[101,92,82],[66,67,65],[188,170,145]),3588:([201,144,111],[112,80,68],[103,73,65],[222,210,185]),3752:([224,205,172],[130,114,97],[98,60,55],[216,198,168]),1778:([232,214,155],[113,72,48],[94,86,82],[220,203,151]),3433:([200,166,155],[110,90,82],[68,72,73],[184,158,150])}
for cp,(facade,plinth,roof,trim) in spec.items():
 p=Path('tex'+str(cp));p.mkdir(exist_ok=True)
 for nm,base in [('plaster',facade),('neutral',[180,177,170]),('plinth',plinth),('trim',trim),('portal',[142,115,89]),('green',[148,173,139]),('woodface',[122,93,65]),('roofother',[115,87,72])]:
  Image.fromarray(np.uint8(np.clip(np.array(base)+n[:,:,None],0,255))).save(p/(nm+'.png'))
 if cp==1778:
  im=Image.new('RGB',(N,N),tuple(facade));d=ImageDraw.Draw(im)
  for y in range(0,N,36):
   d.line((0,y,N,y),fill=tuple(np.array(facade)-25),width=2);d.line((0,y+3,N,y+3),fill=tuple(np.minimum(np.array(facade)+7,255)),width=2)
  im.save(p/'plaster.png')
 im=Image.new('RGB',(N,N),(170,159,146));d=ImageDraw.Draw(im)
 for y in range(0,N,25):
  for x in range(-48 if y%50 else 0,N,52):
   v=int(rng.integers(-12,13));col=np.array([120,65,52])+v;d.rectangle((x+1,y+1,x+50,y+23),fill=tuple(np.clip(col,0,255)))
 Image.fromarray(np.uint8(np.clip(np.asarray(im,dtype=float)+n[:,:,None],0,255))).save(p/'brickfront.png')
 if cp==1778:
  im=Image.new('RGB',(N,N),tuple(roof));d=ImageDraw.Draw(im)
  for x in range(0,N,65):d.line((x,0,x,N),fill=tuple(np.array(roof)-27),width=3)
  for y in range(0,N,88):d.line((0,y,N,y),fill=tuple(np.array(roof)-10),width=2)
  im.save(p/'roof.png');continue
 im=Image.new('RGB',(N,N),tuple(np.array(roof)-12));d=ImageDraw.Draw(im)
 for y in range(0,N,44):
  for x in range(-24 if y%88 else 0,N,48):
   v=int(rng.integers(-6,7));d.rounded_rectangle((x,y,x+46,y+42),radius=5,fill=tuple(np.array(roof)+v));d.line((x,y+40,x+46,y+40),fill=tuple(np.array(roof)-12+v),width=2)
 Image.fromarray(np.uint8(np.clip(np.asarray(im,dtype=float)+n[:,:,None]*.16,0,255))).save(p/'roof.png')
