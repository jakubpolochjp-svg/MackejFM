import json,struct,numpy as np
from pathlib import Path
from shapely import Polygon
from shapely.geometry import LineString,Point
from pyproj import Geod
from pyproj.transformer import TransformerGroup
G=Geod(ellps='WGS84');tr=next(t for t in TransformerGroup(4326,5514,always_xy=True).transformers if '(1)' in t.description)
def glb(cp):
 p=Path(str(cp));I=json.load(open(p/f'inventura{cp}.json'))[str(cp)];f=next(p.glob('*.glb'));b=f.read_bytes();s=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+s]);raw=b[28+s:]
 def acc(i):
  a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];n={'SCALAR':1,'VEC3':3,'VEC2':2}[a['type']];return np.frombuffer(raw[o:o+a['count']*n*np.dtype(dt).itemsize],dtype=dt).reshape(-1,n)
 out={}
 for m in g['meshes']:
  for pr in m['primitives']:
   a=acc(pr['attributes']['POSITION']);inds=acc(pr['indices']).reshape(-1,3);mat=g['materials'][pr['material']]['name'];x,n=a[:,0],-a[:,2];r=np.hypot(x,n);az=np.rad2deg(np.arctan2(x,n));lon,lat,_=G.fwd(np.full(len(r),I['pivot'][0]),np.full(len(r),I['pivot'][1]),az,r);e,n=tr.transform(lon,lat);b=np.c_[e,n,a[:,1]+I['terrain_pivot']]
   out.setdefault(mat,[]).extend(b[inds])
 return I,out
a,A=glb(2686);b,B=glb(2687);p1,p2=(Polygon(i['epsg5514']) for i in (a,b));common=p1.boundary.intersection(p2.boundary);assert common.length>9.33 and p1.intersection(p2).area==0
controls=np.array([common.interpolate(t,normalized=True).coords[0] for t in np.linspace(.002,.998,96)])
def calculate(matmap):
 roof=np.array(matmap['roofmetal']).reshape(-1,3)
 ps=[Polygon(t[:,:2]) for t in np.array(matmap['roofmetal'])]
 edge=LineString(common.coords)
 v=np.array([p for p in roof if edge.distance(Point(p[:2]))<.002]);assert len(v)>=2
 mx=max(edge.distance(Point(p[:2])) for p in v); zerr=max(abs(v[:,2]-338.65)); d=max(min(p.distance(Point(q)) for p in ps) for q in controls)
 assert d<.005 and zerr<.00002
 return {'roofEdgeVertexCount':len(v),'maxBoundaryDistanceM':mx,'maxControlDistanceM':d,'maxBpvDifferenceM':float(zerr)}
res={'legalCommonEdgeM':common.length,'legalOverlapAreaM2':p1.intersection(p2).area,'commonRoofHeightBpv':338.65,'controlCountEach':len(controls),'2686':calculate(A),'2687':calculate(B)}
print(json.dumps(res,indent=2));Path('join-2686-2687.json').write_text(json.dumps(res,indent=2))
