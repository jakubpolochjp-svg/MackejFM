from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
rng=np.random.default_rng(202612260700);N=512
def noise(n):return np.array(Image.fromarray(rng.integers(10,245,(n,n),dtype=np.uint8)).resize((N,N),Image.Resampling.BICUBIC))/255-.5
n=noise(12)*8+noise(60)*8+noise(N)*4
spec={3029:([201,195,181],[144,136,121],[104,110,113],[181,177,164]),3003:([160,157,144],[139,132,120],[89,95,96],[181,177,164])}
for cp,(facade,plinth,roof,trim) in spec.items():
 p=Path('tex'+str(cp));p.mkdir(exist_ok=True)
 for nm,base in [('plaster',facade),('neutral',[180,177,170]),('plinth',plinth),('trim',trim),('portal',[142,115,89]),('green',[155,190,106]),('woodface',[84,67,53] if cp==3212 else [106,72,48] if cp==1814 else [158,102,58]),('roofother',[115,87,72])]:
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
 if cp in (2695,2787):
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

# Original tileable stonework, approximated from the two different photo-documented claddings.
from scipy.spatial import Voronoi
for cp in (3029,3003):
 p=Path('tex'+str(cp));r=np.random.default_rng(20261226+cp)
 N=768
 step=128 if cp==3029 else 100
 nx=6 if cp==3029 else 8;ny=7 if cp==3029 else 9
 q=np.array([((i+.5)*N/nx+r.uniform(-.35,.35)*N/nx,(j+.5)*N/ny+r.uniform(-.35,.35)*N/ny) for j in range(ny) for i in range(nx)])
 pts=np.concatenate([q+np.array([x*N,y*N]) for x in (-1,0,1) for y in (-1,0,1)])
 vor=Voronoi(pts);im=Image.new('RGB',(N,N),(109,104,94) if cp==3029 else (129,124,112));dr=ImageDraw.Draw(im)
 palettes=[(178,165,141),(161,151,131),(193,177,148),(170,160,143),(154,143,125)] if cp==3029 else [(137,137,123),(167,149,116),(151,129,104),(169,169,152),(127,139,135),(188,158,121)]
 cols=[np.array(palettes[r.integers(len(palettes))])+r.integers(-12,13) for _ in q]
 for k,regidx in enumerate(vor.point_region):
  reg=vor.regions[regidx]
  if not reg or -1 in reg:continue
  vv=vor.vertices[reg];ctr=vv.mean(0);v=ctr+(vv-ctr)*(.948 if cp==3029 else .938)
  dr.polygon([tuple(t) for t in v],fill=tuple(np.clip(cols[k%len(q)],0,255).astype(int)),outline=tuple(np.clip(cols[k%len(q)]-20,0,255).astype(int)))
 nn=r.normal(0,4,(N,N,1));Image.fromarray(np.uint8(np.clip(np.asarray(im,dtype=float)+nn,0,255))).save(p/'stoneface.png')
 # Actual dark vertically clad upper façade of 3003; narrow textured wood strips.
 if cp==3003:
  im=Image.new('RGB',(N,N),(89,66,48));dr=ImageDraw.Draw(im)
  for i in range(32):
   x=round(i*N/32);xx=round((i+1)*N/32);base=np.array([89,65,48])+r.integers(-18,20)
   dr.rectangle((x,0,xx-2,N),fill=tuple(np.clip(base,0,255).astype(int)));dr.line((xx-2,0,xx-2,N),fill=(43,34,28),width=2)
   for j in range(5):
    u=int(r.integers(x,xx-2));v=int(r.integers(0,N));t=int(r.integers(70,600))
    dr.line((u,v,u,min(N,v+t)),fill=tuple(np.clip(base+r.integers(-15,14),0,255).astype(int)),width=1)
  im.save(p/'woodface.png')
 # Flat/low-slope membrane roofing instead of tiled gable.
 im=Image.new('RGB',(N,N),(111,114,114) if cp==3029 else (91,93,91));dr=ImageDraw.Draw(im)
 for y in range(0,N,190):dr.line((0,y,N,y),fill=(77,80,80),width=3)
 Image.fromarray(np.uint8(np.clip(np.asarray(im,dtype=float)+r.normal(0,2.1,(N,N,1)),0,255))).save(p/'roof.png')
