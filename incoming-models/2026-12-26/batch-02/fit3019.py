import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
from shapely import Polygon,LineString
from shapely.ops import split
p=Path('3019');a=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));x=S[:,:2]@np.array([a['u'],a['v']]).T;z=S[:,2];base=Polygon(a['ring'])
# Geometric partition from measured change lines only; wall appearance from street imagery.
zone0,zone1=[],[]
parts=list(split(base,LineString([(-50,-15.7+.44*(-50+17.5)),(3,-15.7+.44*(3+17.5))])).geoms)
for q in parts:
 if q.representative_point().y < -15.7+.44*(q.representative_point().x+17.5):zone0.append(q)
 else:zone1.append(q)
assert len(zone0)==1 and len(zone1)==1
# North wing vs connecting west wing, shallow plane change between two sections.
parts=list(split(zone1[0],LineString([(-50,4.8),(50,4.8)])).geoms)
west=[q for q in parts if q.representative_point().y<4.8];north=[q for q in parts if q.representative_point().y>4.8]
assert len(west)==1 and len(north)==1
nparts=list(split(north[0],LineString([(11,-50),(11,50)])).geoms);nwest=[q for q in nparts if q.representative_point().x<11];neast=[q for q in nparts if q.representative_point().x>11]
assert len(neast)==len(nwest)==1
from shapely import contains_xy
zones=[]
for name,poly in [('south-high',zone0[0]),('west-link',west[0]),('north-west',nwest[0]),('north-east',neast[0])]:
 mask=contains_xy(poly,x[:,0],x[:,1]);M=np.c_[x[mask],np.ones(sum(mask))];v=z[mask];fit=least_squares(lambda a:M@a-v,[0,0,np.median(v)],loss='soft_l1',f_scale=.14).x
 print(name,len(v),fit,np.quantile(abs(M@fit-v),[.5,.9,1]))
 zones.append(dict(name=name,ring=list(poly.exterior.coords)[:-1],planes=[fit.tolist()],mode='min'))
assert abs(base.area-sum(Polygon(q['ring']).area for q in zones))<1e-6
json.dump({'zones':zones},open(p/'roof-fit.json','w'),indent=2)
