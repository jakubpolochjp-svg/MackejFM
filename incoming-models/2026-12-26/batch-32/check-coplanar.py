import json,struct,numpy as np,sys
from pathlib import Path
from shapely import Polygon,STRtree
from collections import defaultdict
f=next(Path(sys.argv[1]).glob('*.glb'));b=f.read_bytes();s=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+s]);raw=b[28+s:]
def acc(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];n={'SCALAR':1,'VEC3':3,'VEC2':2}[a['type']];return np.frombuffer(raw[o:o+a['count']*n*np.dtype(dt).itemsize],dtype=dt).reshape(-1,n)
groups=defaultdict(list)
for i,m in enumerate(g['meshes']):
 for p in m['primitives']:
  a=acc(p['attributes']['POSITION']);inds=acc(p['indices']).reshape(-1,3);mat=g['materials'][p['material']]['name'];
  for idx in inds:
   t=a[idx];n=np.cross(t[1]-t[0],t[2]-t[0]);l=np.linalg.norm(n)
   if l<1e-7:continue
   n/=l
   d=np.dot(n,t[0]);j=np.argmax(abs(n));
   if n[j]<0:n=-n;d=-d
   if abs(n[1])>.1:continue # glTF Y up
   key=tuple(np.round(n,4))+(round(float(d),3),j);k=[x for x in range(3) if x!=j];poly=Polygon(t[:,k]);
   if poly.area>1e-5:groups[key].append((mat,poly,t))
res=[]
for k,vs in groups.items():
 if len(vs)<2:continue
 ps=[v[1] for v in vs];tree=STRtree(ps)
 for i,p in enumerate(ps):
  for j in tree.query(p):
   if i>=j:continue
   q=ps[j];a=p.intersection(q).area
   if a>.002:res.append((a,k,vs[i][0],vs[j][0],vs[i][2].mean(axis=0).tolist(),vs[j][2].mean(axis=0).tolist()))
print('overlap',len(res),'sum',sum(x[0] for x in res));print(*sorted(res,reverse=True)[:30],sep='\n')
