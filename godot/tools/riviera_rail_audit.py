"""Audit the mapped rail corridor entering the Riviera extension.
No inferred bridges, rail traffic or claimed surveyed vertical profile.
"""
import argparse,json,hashlib,zlib
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
from adjacent_patch import load_grid
IDS=[4,3,100,101,83,85,1]
def sha(b):return hashlib.sha256(b).hexdigest()
def run(source,world,out):
 raw=Path(source).read_bytes();data=json.loads(json.loads(raw.decode().split('JSON.parse(')[1].split(');')[0]))
 world=Path(world);pdir=world/'patches/riviera14'
 hm,hraw,h=load_grid(pdir/'height')
 assert hm['sourceSHA256']==sha(raw)
 old_raw=zlib.decompress((world/'outer.fm').read_bytes())
 assert sha(old_raw)==hm['bakedRawSHA256']
 old=np.frombuffer(old_raw,'<f4').reshape(1921,3201)
 oldmask=np.array(Image.open(world/'roads.fm').convert('RGB'))
 maskbytes=(pdir/'surface/roads.png').read_bytes();sm=json.loads((pdir/'surface/manifest.json').read_text())
 assert sha(maskbytes)==sm['files']['roads.png']['sha256']
 newmask=np.array(Image.open(pdir/'surface/roads.png').convert('RGB'))
 service=np.fromfile(world/'service.fm','<f4').reshape(-1,3)
 service_tree=cKDTree(service[:,[0,2]]+[1110,1070])
 rows=[]
 for i in IDS:
  row=data['rl'][i];p=np.array(row[1]).reshape(-1,2)/10.
  d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
  t=np.arange(0,d[-1],1.);q=np.array([np.interp(t,d,p[:,j]) for j in range(2)]).T
  a=((q>=[40,-738])&(q<=[6440,3102])).all(1);b=((q>=[1576,3102])&(q<=[2600,3870])).all(1)
  y=np.full(len(q),np.nan);water=np.zeros(len(q),bool);road=np.zeros(len(q),bool)
  for ok,grid,mask,origin in [(a,old,oldmask,(40,-738)),(b,h,newmask,(1576,3102))]:
   pts=q[ok]-origin
   y[ok]=map_coordinates(grid,[pts[:,1]/2,pts[:,0]/2],order=1)
   pix=mask[np.clip(pts[:,1].astype(int),0,mask.shape[0]-1),np.clip(pts[:,0].astype(int),0,mask.shape[1]-1)]
   water[ok]=pix[:,0]>230;road[ok]=pix[:,1]>128
  ok=np.isfinite(y)
  grade=np.abs(np.diff(y))
  rows.append({'sourceLineIndex':i,'sourceType':row[0],'sourceStart':p[0].tolist(),'sourceEnd':p[-1].tolist(),'sourceLengthM':round(float(d[-1]),3),'coveredSamples':int(ok.sum()),'oldSamples':int(a.sum()),'newSamples':int(b.sum()),'waterMaskSamples':int(water.sum()),'roadMaskSamples':int(road.sum()),'maxGroundGradePercent':round(float(np.nanmax(grade))*100,3),'nearestExistingTrainRouteM':round(float(service_tree.query(q[ok])[0].min()),3),'status':'unverified crossing or bridge; no train movement' if water.any() or road.any() else 'alignment-only; no train movement'})
 doc={'sourceSHA256':sha(raw),'rivieraHeightManifestSHA256':sha(hraw),'rivieraRoadMaskSHA256':sha(maskbytes),'bakedRawSHA256':sha(old_raw),'railRows':rows,'status':'source alignment audit only; vertical track profile and bridge/crossing geometry unverified'}
 Path(out).write_text(json.dumps(doc,indent=2)+'\n')
 print([(r['sourceLineIndex'],r['coveredSamples'],r['waterMaskSamples'],r['roadMaskSamples'],r['maxGroundGradePercent']) for r in rows])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--world',required=True);p.add_argument('--out',required=True);a=p.parse_args();run(a.source,a.world,a.out)
