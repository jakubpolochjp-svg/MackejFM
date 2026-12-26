from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
rng=np.random.default_rng(202612260700);N=512
def noise(n):return np.array(Image.fromarray(rng.integers(10,245,(n,n),dtype=np.uint8)).resize((N,N),Image.Resampling.BICUBIC))/255-.5
n=noise(12)*8+noise(60)*8+noise(N)*4
spec={3908:([183,177,163],[113,111,105],[78,80,82],[168,164,154]),3447:([231,222,204],[143,144,141],[116,72,54],[233,226,213]),1780:([224,154,60],[156,90,68],[126,65,46],[47,73,203]),3911:([235,233,226],[48,49,50],[55,58,58],[112,109,102]),1782:([170,168,158],[127,125,120],[103,75,58],[186,181,173])}
for cp,(facade,plinth,roof,trim) in spec.items():
 p=Path('tex'+str(cp));p.mkdir(exist_ok=True)
 for nm,base in [('plaster',facade),('neutral',[180,177,170]),('plinth',plinth),('trim',trim),('portal',[142,115,89]),('green',[148,173,139]),('woodface',[147,101,64]),('roofother',[115,87,72])]:
  if nm=='woodface' and cp in (3447,3911):
   a=np.uint8(np.clip(np.array([142,99,67] if cp==3454 else [143,98,63])+n[:,:,None],0,255));im=Image.fromarray(a);dd=ImageDraw.Draw(im)
   for yy in range(0,N,34):dd.line((0,yy,N,yy),fill=(105,65,43),width=2)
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
 im=Image.new('RGB',(N,N),(46,47,48) if cp==3911 else (170,159,146));d=ImageDraw.Draw(im)
 for y in range(0,N,25):
  for x in range(-48 if y%50 else 0,N,52):
   v=int(rng.integers(-12,13));col=np.array([66,66,66] if cp==3911 else [156,91,67] if cp==3555 else [137,62,46])+v;d.rectangle((x+1,y+1,x+50,y+23),fill=tuple(np.clip(col,0,255)))
 Image.fromarray(np.uint8(np.clip(np.asarray(im,dtype=float)+n[:,:,None],0,255))).save(p/'brickfront.png')
 if cp in (3908,):
  im=Image.new('RGB',(N,N),tuple(roof));d=ImageDraw.Draw(im)
  for x in range(0,N,48):d.line((x,0,x,N),fill=tuple(np.array(roof)-21),width=2);d.line((x+3,0,x+3,N),fill=tuple(np.minimum(np.array(roof)+9,255)),width=1)
  for y in range(0,N,88):d.line((0,y,N,y),fill=tuple(np.array(roof)-10),width=2)
  im.save(p/'roof.png');continue
 im=Image.new('RGB',(N,N),tuple(np.array(roof)-12));d=ImageDraw.Draw(im)
 for y in range(0,N,44):
  for x in range(-24 if y%88 else 0,N,48):
   v=int(rng.integers(-6,7));d.rounded_rectangle((x,y,x+46,y+42),radius=5,fill=tuple(np.array(roof)+v));d.line((x,y+40,x+46,y+40),fill=tuple(np.array(roof)-12+v),width=2)
 Image.fromarray(np.uint8(np.clip(np.asarray(im,dtype=float)+n[:,:,None]*.16,0,255))).save(p/'roof.png')
