import argparse,json,struct,hashlib
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
from PIL import Image
parser=argparse.ArgumentParser(description='Audit packed NPC lane footprint samples against existing map raster; not physical collision certification.');parser.add_argument('--world',required=True);parser.add_argument('--out',required=True);args=parser.parse_args();R=Path(args.world);raw=(R/'traffic.fm').read_bytes();im=np.asarray(Image.open(R/'roads.fm').convert('RGB'));off=0;rows=[];zones=np.array([[4067.1,1511.],[3895.7,1259.6]])
while off<len(raw):
 n=struct.unpack_from('<I',raw,off)[0];off+=4;p=np.frombuffer(raw,'<f4',count=3*n,offset=off).reshape(n,3).astype(float);off+=n*12;xy=p[:,[0,2]];v=np.roll(xy,-2,axis=0)-np.roll(xy,2,axis=0);v/=np.maximum(.05,np.linalg.norm(v,axis=1))[:,None];right=np.column_stack([-v[:,1],v[:,0]])
 bad=np.zeros(n,bool);center=np.zeros(n,bool);water=np.zeros(n,bool);min_g=np.full(n,255.)
 for fore in [-2.1,0.,2.1]:
  for side in [-.905,0.,.905]:
   q=xy+v*fore+right*side+[1070,1808]
   g=map_coordinates(im[:,:,1],[(q[:,1]-.5),(q[:,0]-.5)],order=1,mode='constant',cval=0);r=map_coordinates(im[:,:,0],[(q[:,1]-.5),(q[:,0]-.5)],order=1,mode='constant',cval=255)
   bad|=g<127;water|=r>127;min_g=np.minimum(min_g,g)
   if fore==0 and side==0:center=g<127
 z=[]
 for pt in zones:
  near=np.linalg.norm(xy-pt,axis=1)<30
  z.append({'samples':int(near.sum()),'badFootprint':int((near&bad).sum()),'badCenter':int((near&center).sum()),'minG':float(min_g[near].min()) if near.any() else None,'badIndexes':np.flatnonzero(near&bad).tolist()})
 rows.append({'lane':len(rows),'samples':n,'badFootprint':int(bad.sum()),'badCenter':int(center.sum()),'water':int(water.sum()),'zones':z})
print('lanes',len(rows),'total samples',sum(x['samples'] for x in rows),'bad footprint',sum(x['badFootprint'] for x in rows),'bad center',sum(x['badCenter'] for x in rows))
for row in rows:
 if any(z['samples'] for z in row['zones']):print(row['lane'], 'whole',row['samples'],row['badFootprint'],row['badCenter'], 'zone',[(z['samples'],z['badFootprint'],z['badCenter']) for z in row['zones']])
Path(args.out).write_text(json.dumps({'trafficSHA256':hashlib.sha256(raw).hexdigest(),'roadsSHA256':hashlib.sha256((R/'roads.fm').read_bytes()).hexdigest(),'lanes':rows},indent=2))
