"""Generate conservative dry mapped railway visualization, not a train route.
Only source line rows 83 and 1, ground-following strips outside the detailed
old track mesh coverage. Hold all crossings and road/water/footprint conflicts.
"""
import argparse,json,hashlib,zlib
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
from south_life import near_polygons
from adjacent_patch import load_grid
def sha(data):return hashlib.sha256(data).hexdigest()
def js(path):
 raw=Path(path).read_bytes()
 return raw,json.loads(json.loads(raw.decode().split('JSON.parse(')[1].split(');')[0]))
def run(source,inner,world,out):
 raw,src=js(source); iraw,ins=js(inner);world=Path(world)
 patch=world/'patches/riviera14'
 hm,hraw,h=load_grid(patch/'height')
 assert sha(raw)==hm['sourceSHA256']
 smraw=(patch/'surface/manifest.json').read_bytes();sm=json.loads(smraw)
 assert sha(iraw)==sm['worldSourceSHA256']
 bmraw=(patch/'buildings/manifest.json').read_bytes()
 lmraw=(patch/'life/manifest.json').read_bytes()
 lmd=json.loads(lmraw)
 treebytes=(patch/'life/trees.json').read_bytes()
 assert sha(treebytes)==lmd['files']['trees.json']['sha256']
 oldraw=zlib.decompress((world/'outer.fm').read_bytes());assert sha(oldraw)==hm['bakedRawSHA256']
 newmask=(patch/'surface/roads.png').read_bytes()
 assert sha(newmask)==sm['files']['roads.png']['sha256']
 om=np.array(Image.open(world/'roads.fm').convert('RGB'))
 nm=np.array(Image.open(patch/'surface/roads.png').convert('RGB'))
 masks=[(np.array([40,-738]),distance_transform_edt(om.max(axis=2)<64)),(np.array([1576,3102]),distance_transform_edt(nm.max(axis=2)<64))]
 trees=json.loads(treebytes)+json.loads((world/'nature.fm').read_text())[2]+json.loads((world/'groves.fm').read_text())
 tree=cKDTree(np.array([r[:2] for r in trees]))
 polys=[]
 for r in src['b']:
  p=np.array(r[0]).reshape(-1,2)/10.
  if len(p)>=3 and (p.max(0)>=[2000,2800]).all() and (p.min(0)<=[2600,3870]).all():polys.append(p)
 for r in ins['buildings']:
  p=np.array(r[2][0])
  if len(p)>=3 and (p.max(0)>=[2000,2800]).all() and (p.min(0)<=[2600,3870]).all():polys.append(p)
 spans=[];audit=[]
 for id in (83,1):
  r=src['rl'][id];assert r[0]==0
  p=np.array(r[1]).reshape(-1,2)/10.
  d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
  t=np.r_[np.arange(0,d[-1],1.),d[-1]]
  q=np.stack([np.interp(t,d,p[:,j]) for j in range(2)],axis=1)
  old=((q>=[45,2051])&(q<=[6435,3102])).all(1)
  new=((q>=[1581,3102])&(q<=[2595,3865])).all(1)
  owned=old|new
  dist=np.zeros(len(q))
  for ok,(o,field) in zip([old,new],masks):
   xy=np.floor(q[ok]-o).astype(int)
   xy=np.clip(xy,[0,0],[field.shape[1]-1,field.shape[0]-1])
   dist[ok]=field[xy[:,1],xy[:,0]]
  # Conservative five-metre exclusion around ANY road, path, water mask,
  # including a five-metre longitudinal buffer around excluded crossing.
  good=owned&(dist>=4.5)&(tree.query(q)[0]>=3.5)&~near_polygons(q,polys,3.)
  bad=np.flatnonzero(~good)
  for k in bad:
   if owned[k]:good[max(0,k-4):k+5]=False
  start=None;accepted=0.;runs=0
  for i,yes in enumerate(np.r_[good,False]):
   if yes and start is None:start=i
   if not yes and start is not None:
    if i-start>=12:
     line=q[start:i];length=float(t[i-1]-t[start])
     spans.append({'sourceLineIndex':id,'sourceDistanceStartM':float(t[start]),'sourceDistanceEndM':float(t[i-1]),'points':np.round(line,5).tolist()})
     accepted+=length;runs+=1
    start=None
  audit.append({'sourceLineIndex':id,'coveredSamples':int(owned.sum()),'acceptedLengthM':round(accepted,3),'spanCount':runs,'heldSamples':int((owned&~good).sum())})
 doc={'schema':1,'status':'static visual strips; no service, crossings or surveyed vertical profile','sourceSHA256':sha(raw),'worldSourceSHA256':sha(iraw),'heightManifestSHA256':sha(hraw),'surfaceManifestSHA256':sha(smraw),'buildingManifestSHA256':sha(bmraw),'lifeManifestSHA256':sha(lmraw),'oldRoadMaskSHA256':sha((world/'roads.fm').read_bytes()),'audit':audit,'spans':spans}
 Path(out).write_text(json.dumps(doc,separators=(',',':'))+'\n')
 print(audit)
 return doc
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for a in ('source','inner','world','out'):p.add_argument('--'+a,required=True)
 a=p.parse_args();run(a.source,a.inner,a.world,a.out)
