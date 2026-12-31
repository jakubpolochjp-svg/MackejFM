"""Read-only native roof height audit. Exact prior official raw DMP/ortho
hashes, exact current packed visible model and original map footprint."""
import json,struct,zlib,hashlib
import numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
from shapely import Polygon, Point, STRtree, contains_xy
from pyproj import Transformer
import argparse
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--evidence-dir',type=Path,required=True)
parser.add_argument('--godot',type=Path,required=True)
args=parser.parse_args();P=args.evidence_dir;project=args.godot;W=project/'world'
meta=json.loads((P/'zamecke89_castle_native_evidence.json').read_text())
for file in ['castle-dmp.tif','castle-ortho.jpg']:
 assert hashlib.sha256((P/file).read_bytes()).hexdigest()==meta['sourceRawSHA256'][file]
world=json.loads(json.loads((P/'world.js').read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]));a,b,c,e=world['bounds']
owner='BU.29274925';row=next(r for r in json.loads((W/'houses.fm').read_text()) if r[0]==owner);orig=next(q for q in world['buildings'] if q[0]==owner)[2]
anchor=np.array(row[2:5],float);off=anchor[[0,2]]+[1110,1070]
poly=Polygon(np.array(orig[0])-off,[np.array(r)-off for r in orig[1:]]).buffer(0)
ev=json.loads((project/'tools/zamecke_stepnice_1265_evidence.json').read_text());offset=ev['mapRegistrationOffsetM'];datum=-ev['bpvToGameYOffsetM']
im=np.array(Image.open(P/'castle-dmp.tif'));j,k=np.mgrid[:im.shape[0],:im.shape[1]]
X=-467550+(k+.5)*.5;Y=-1118510-(j+.5)*.5
t=Transformer.from_crs(5514,4326,always_xy=True);lon,lat=t.transform(X.ravel(),Y.ravel())
local=np.column_stack([(lon-a)/(c-a)*world['width'],(e-lat)/(e-b)*world['depth']])+offset-off
grid=local.reshape(*X.shape,2);mask=contains_xy(poly.buffer(-.25),grid[:,:,0],grid[:,:,1])
target=im-datum-anchor[1]
b=(W/(owner+'.fm')).read_bytes();assert hashlib.sha256(b).hexdigest()==meta['sourceOriginalModelSha256'];raw=zlib.decompress(b[8:]);off0=0;T=[]
for part in range(struct.unpack_from('<I',b,4)[0]):
 f=[]
 for k0 in range(6):
  l=struct.unpack_from('<I',raw,off0)[0];off0+=4;f.append(raw[off0:off0+l]);off0+=l
 v=np.frombuffer(f[0],'<f4').reshape(-1,3);indices=np.frombuffer(f[4],'<i4').reshape(-1,3);n=np.frombuffer(f[1],'<f4').reshape(-1,3)
 for i,tri in enumerate(v[indices].astype(float)):
  a0=tri[:,[0,2]];m=np.column_stack([a0[1]-a0[0],a0[2]-a0[0]])
  det=np.linalg.det(m)
  if abs(det)<1e-8:continue
  p=Polygon(a0)
  if p.area<=1e-9:continue
  T.append((part,i,tri,a0[0],np.linalg.inv(m),p))
tree=STRtree([p[-1] for p in T]);roof=np.full(im.shape,np.nan);partmap=np.full(im.shape,-1);facemap=np.full(im.shape,-1);count=np.zeros(im.shape,np.int16);diff=np.full(im.shape,np.nan)
for ji,ki in zip(*np.where(mask)):
 xy=grid[ji,ki];pt=Point(xy);hits=[]
 for idx in tree.query(pt.buffer(1e-6)):
  part,i,tri,base,m,p=T[idx]
  if p.distance(pt)>1e-6:continue
  uv=m@(xy-base)
  if min(uv)<-1e-5 or uv.sum()>1.00001:continue
  y=tri[0,1]+uv@(tri[1:,1]-tri[0,1])
  hits.append((y,part,i))
 if hits:
  v=max(hits);roof[ji,ki]=v[0];partmap[ji,ki]=v[1];facemap[ji,ki]=v[2];count[ji,ki]=sum(abs(h[0]-v[0])<.003 for h in hits);diff[ji,ki]=v[0]-target[ji,ki]
np.savez_compressed(P/'castle_roof_grid.npz',grid=grid,target=target,roof=roof,part=partmap,face=facemap,mask=mask,count=count,diff=diff)
for part in range(4):
 m=(partmap==part)&mask
 d=diff[m]
 print('top part',part,'count',m.sum(),'median',np.median(d),'absP90',np.percentile(abs(d),90),'more1m',sum(abs(d)>1),'more2m',sum(abs(d)>2))
# Internal data audit images, not game screenshots.
from PIL import Image
O=np.asarray(Image.open(P/'castle-ortho.jpg')).copy()
for what,vals in [('error',diff),('sourcepart',partmap)]:
 a=np.zeros((*im.shape,3),np.uint8)
 if what=='error':
  d=np.nan_to_num(vals);a[:,:,0]=np.clip(d/3,0,1)*200;a[:,:,2]=np.clip(-d/3,0,1)*200
  a[:,:,1]=np.clip(1-np.abs(d)/1.0,0,1)*200
 else:
  palette=np.array([[230,170,20],[210,70,70],[80,170,210],[210,80,200]],np.uint8);a=palette[np.maximum(vals,0)]
 a[~mask]=0
 out=np.array(Image.fromarray(a).resize((O.shape[1],O.shape[0]),Image.Resampling.NEAREST))
 m=out.max(2)>0;z=O.copy();z[m]=(O[m]*.35+out[m]*.65).astype(np.uint8)
 Image.fromarray(z).save(P/f'roof-{what}.png')
