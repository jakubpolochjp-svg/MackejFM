"""Compare turning-radius smoothing studies against the current map's actual
road raster. A raster is not a physics mesh or surveyed vehicle clearance;
never activate a candidate based on this study alone.
"""
import argparse,hashlib,json,struct
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d,map_coordinates
from PIL import Image

def run(world,tools,out):
 world=Path(world);tools=Path(tools);raw=(tools/'bus_routes_study.fm').read_bytes();doc=json.load(open(tools/'bus_routes_study.json'));roads=(world/'roads.fm').read_bytes();im=np.asarray(Image.open(world/'roads.fm').convert('RGB'))
 assert hashlib.sha256(raw).hexdigest()==doc['routeSHA256']
 start=0;report=[]
 for l in doc['lines']:
  if 'samples' not in l:continue
  n=struct.unpack_from('<I',raw,start)[0];start+=4;p=np.frombuffer(raw,'<f4',count=n*2,offset=start).reshape(-1,2).astype(float);start+=n*8
  assert n==l['samples'];variants=[]
  for sigma in [0.,1.5,2.5,3.5,4.5]:
   lane=p.copy() if sigma==0 else gaussian_filter1d(p,sigma,axis=0,mode='wrap')
   tangent=np.roll(lane,-1,axis=0)-np.roll(lane,1,axis=0);tangent/=np.maximum(.05,np.linalg.norm(tangent,axis=1))[:,None];right=np.column_stack([-tangent[:,1],tangent[:,0]])
   delta=np.roll(lane,-1,axis=0)-lane;d=np.linalg.norm(delta,axis=1);prev=np.roll(delta,1,axis=0);cross=np.abs(prev[:,0]*delta[:,1]-prev[:,1]*delta[:,0]);radius=np.divide(np.roll(d,1)*d*np.linalg.norm(prev+delta,axis=1),2*cross,out=np.full_like(d,1e9),where=cross>1e-8)
   center_xy=lane+[1070,1808]
   center_g=map_coordinates(im[:,:,1],[(center_xy[:,1]-.5),(center_xy[:,0]-.5)],order=1,mode='constant',cval=0)
   tight=radius<5;bad=np.zeros(n,bool);water=np.zeros(n,bool)
   for fore in [-5.8,-3.,0.,3.,5.8]:
    for side in [-1.25,0.,1.25]:
     q=lane+tangent*fore+right*side+[1070,1808]
     g=map_coordinates(im[:,:,1],[q[:,1]-.5,q[:,0]-.5],order=1,mode='constant',cval=0);r=map_coordinates(im[:,:,0],[q[:,1]-.5,q[:,0]-.5],order=1,mode='constant',cval=255)
     bad|=g<127;water|=r>127
   moved=np.linalg.norm(lane-p,axis=1)
   variants.append({'sigmaM':sigma,'lengthM':round(float(d.sum()),2),'minRadiusM':round(float(radius.min()),3),'tightBelow5':int(tight.sum()),'centerOutsideRoadMask':int((center_g<127).sum()),'footprintOutsideRoadMask':int(bad.sum()),'footprintOverWaterMask':int(water.sum()),'maxShiftM':round(float(moved.max()),3),'status':'HOLD_NO_PHYSICS_QA'})
  report.append({'line':l['line'],'samples':n,'variants':variants})
 result={'routeSHA256':doc['routeSHA256'],'roadsSHA256':hashlib.sha256(roads).hexdigest(),'note':'Road-mask footprint check using 12m x 2.55m source bus approximate footprint; masks omit vertical bridge layers and cannot certify bus collision or legal traffic access.','lines':report};Path(out).write_text(json.dumps(result,indent=2)+'\n')
 for i in report:print(i['line'],i['variants'])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--world',required=True);p.add_argument('--tools',required=True);p.add_argument('--out',required=True);a=p.parse_args();run(a.world,a.tools,a.out)
