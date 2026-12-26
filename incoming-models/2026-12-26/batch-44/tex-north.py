from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
rng=np.random.default_rng(202612260700);N=512
def noise(n):return np.array(Image.fromarray(rng.integers(10,245,(n,n),dtype=np.uint8)).resize((N,N),Image.Resampling.BICUBIC))/255-.5
n=noise(12)*8+noise(60)*8+noise(N)*4
spec={3889:([119,121,124],[85,87,84],[79,81,83],[145,69,67]),2551:([215,201,158],[91,82,70],[79,73,62],[227,211,172]),2976:([205,205,202],[122,123,111],[86,85,80],[198,202,190])}
for cp,(facade,plinth,roof,trim) in spec.items():
 p=Path('tex'+str(cp));p.mkdir(exist_ok=True)
 for nm,base in [('plaster',facade),('neutral',[180,177,170]),('plinth',plinth),('trim',trim),('portal',[142,115,89]),('green',[155,190,106]),('woodface',[84,67,53] if cp==3212 else [106,72,48] if cp==1814 else [158,102,58]),('roofother',[128,126,113])]:
  if nm=='woodface' and cp in (2912,2687,2843):
   a=np.uint8(np.clip(np.array([73,54,49])+n[:,:,None],0,255));im=Image.fromarray(a);dd=ImageDraw.Draw(im)
   for yy in range(0,N,19):dd.line((0,yy,N,yy),fill=(43,34,32),width=2)
   im.save(p/(nm+'.png'))
  elif nm=='woodface' and cp=='SO40329739':
   a=np.uint8(np.clip(np.array([115,63,38])+n[:,:,None],0,255));im=Image.fromarray(a);dd=ImageDraw.Draw(im)
   for yy in range(0,N,25):dd.line((0,yy,N,yy),fill=(76,41,26),width=2)
   im.save(p/(nm+'.png'))
  elif nm=='woodface' and cp in (3212,7,1821):
   a=np.uint8(np.clip(np.array([84,67,53] if cp==3212 else [106,72,48])+n[:,:,None],0,255));im=Image.fromarray(a);dd=ImageDraw.Draw(im)
   for yy in range(-N,N,34):
    if cp==3212:dd.line((yy,0,yy,N),fill=(65,50,40),width=2)
    else:dd.line((0,yy,N,yy),fill=(79,49,32),width=2)
   im.save(p/(nm+'.png'))
  else:Image.fromarray(np.uint8(np.clip(np.array(base)+n[:,:,None],0,255))).save(p/(nm+'.png'))
 if cp==2696:
  im=Image.new('RGB',(N,N),(193,193,186));dd=ImageDraw.Draw(im)
  for yy in range(0,N,20):dd.line((0,yy,N,yy),fill=(156,157,150),width=2);dd.line((0,yy+2,N,yy+2),fill=(213,213,205),width=1)
  im.save(p/'trim.png')
 im=Image.new('RGB',(N,N),(180,128,73));dd=ImageDraw.Draw(im)
 for yy in range(0,N,36):dd.line((0,yy,N,yy),fill=(121,81,44),width=2)
 Image.fromarray(np.uint8(np.clip(np.asarray(im,dtype=float)+n[:,:,None],0,255))).save(p/'woodwarm.png')
 if cp in (2500,2149):
  im=Image.new('RGB',(N,N),tuple(facade));d=ImageDraw.Draw(im)
  step=64 if cp==2149 else 36
  for y in range(0,N,step):
   d.line((0,y,N,y),fill=tuple(np.array(facade)-35),width=3);d.line((0,y+3,N,y+3),fill=tuple(np.minimum(np.array(facade)+7,255)),width=2)
  if cp==2149:
   for row,y in enumerate(range(0,N,step)):
    for xx in range(-64 if row%2 else 0,N,128):d.line((xx,y+4,xx,y+step-2),fill=tuple(np.array(facade)-28),width=2)
  im.save(p/'plaster.png')
 im=Image.new('RGB',(N,N),(158,154,144) if cp in (3717,3738) else (170,159,146));d=ImageDraw.Draw(im)
 if cp in (3686,):
  for y in range(0,N,11):
   x=-int(rng.integers(10,38))
   while x<N:
    w=int(rng.integers(30,88));v=int(rng.integers(-23,25));col=np.array([175,156,132])+v
    d.rectangle((x+1,y+1,x+w-1,y+10),fill=tuple(np.clip(col,0,255)));x+=w
 else:
  for y in range(0,N,25):
   for x in range(-48 if y%50 else 0,N,52):
    v=int(rng.integers(-12,13));col=np.array([179,143,105] if cp==3873 else [137,62,46])+v;d.rectangle((x+1,y+1,x+50,y+23),fill=tuple(np.clip(col,0,255)))
 Image.fromarray(np.uint8(np.clip(np.asarray(im,dtype=float)+n[:,:,None],0,255))).save(p/'brickfront.png')
 if cp in (3939,3909):
  im=Image.new('RGB',(N,N),tuple(roof));d=ImageDraw.Draw(im)
  for x in range(0,N,48):d.line((x,0,x,N),fill=tuple(np.array(roof)-21),width=2);d.line((x+3,0,x+3,N),fill=tuple(np.minimum(np.array(roof)+9,255)),width=1)
  for y in range(0,N,88):d.line((0,y,N,y),fill=tuple(np.array(roof)-10),width=2)
  im.save(p/'roof.png');continue
 if cp in (2695,2787,2828,2724,2817,2976):
  im=Image.new('RGB',(N,N),tuple(roof));dd=ImageDraw.Draw(im)
  for yy in range(0,N,24):dd.line((0,yy,N,yy),fill=tuple(np.array(roof)-12),width=1)
  im.save(p/'roof.png')
  im=Image.new('RGB',(N,N),tuple(plinth));dd=ImageDraw.Draw(im)
  for yy in range(0,N,60):
   x=0
   while x<N:
    w=int(rng.integers(30,80));v=int(rng.integers(-20,25));dd.rectangle((x+1,yy+1,x+w-1,yy+57),fill=tuple(np.clip(np.array(plinth)+v,0,255)));x+=w
  im.save(p/'plinth.png')
  continue
 if cp in (2481,3521):
  im=Image.new('RGB',(N,N),tuple(np.array(roof)-12));d=ImageDraw.Draw(im)
  for y in range(-48,N+48,24):
   for x in range(-48+(y//24%2)*24,N+48,48):
    v=int(rng.integers(-12,13));col=tuple(np.clip(np.array(roof)+v,0,255));d.polygon([(x,y-24),(x+24,y),(x,y+24),(x-24,y)],fill=col,outline=tuple(np.clip(np.array(roof)-19,0,255)))
  Image.fromarray(np.uint8(np.clip(np.asarray(im,dtype=float)+n[:,:,None]*.32,0,255))).save(p/'roof.png')
  if cp==2481:
   im=Image.new('RGB',(N,N),tuple(plinth));dd=ImageDraw.Draw(im)
   for yy in range(0,N,22):
    for xx in range(-48 if yy%44 else 0,N,70):
     v=int(rng.integers(-15,15));dd.rectangle((xx,yy,xx+67,yy+19), fill=tuple(np.clip(np.array(plinth)+v,0,255)))
   im.save(p/'plinth.png')
  continue
 im=Image.new('RGB',(N,N),tuple(np.array(roof)-12));d=ImageDraw.Draw(im)
 for y in range(0,N,44):
  for x in range(-24 if y%88 else 0,N,48):
   v=int(rng.integers(-6,7));d.rounded_rectangle((x,y,x+46,y+42),radius=5,fill=tuple(np.array(roof)+v));d.line((x,y+40,x+46,y+40),fill=tuple(np.array(roof)-12+v),width=2)
 Image.fromarray(np.uint8(np.clip(np.asarray(im,dtype=float)+n[:,:,None]*.16,0,255))).save(p/'roof.png')


# Original surface texture variants based only on observed categories and hues; no imagery reproduction.
p=Path('tex3889');im=Image.new('RGB',(N,N),(80,83,86));dd=ImageDraw.Draw(im)
for xx in range(0,N,35):
 dd.line((xx,0,xx,N),fill=(59,62,64),width=2);dd.line((xx+3,0,xx+3,N),fill=(107,110,111),width=1)
Image.fromarray(np.uint8(np.clip(np.asarray(im,dtype=float)+n[:,:,None]*.35,0,255))).save(p/'roof.png')
p=Path('tex2551');im=Image.new('RGB',(N,N),(70,66,58));dd=ImageDraw.Draw(im)
for yy in range(0,N,30):
 for xx in range(-38 if yy%60 else 0,N,70):dd.rectangle((xx,yy,xx+68,yy+28),fill=(66,63,57))
im.save(p/'brickfront.png')
p=Path('tex2976');rng=np.random.default_rng(2976);im=np.tile(np.array([205.,205.,200.]),(N,N,1));n2=rng.normal(0,2,(N,N,1));
for j in range(100):
 xx=rng.integers(0,N);w=rng.integers(2,13);l=rng.integers(45,N);start=rng.integers(0,140);a=np.linspace(rng.uniform(.09,.43),.01,l);end=min(N,start+l);w=min(w,N-xx);im[start:end,xx:xx+w]=im[start:end,xx:xx+w]*(1-a[:end-start,None,None])+np.array([105,128,85])*a[:end-start,None,None]
Image.fromarray(np.uint8(np.clip(im+n2,0,255))).save(p/'trim.png')
