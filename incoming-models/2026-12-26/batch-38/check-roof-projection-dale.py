import json,struct,numpy as np,sys
from pathlib import Path
from shapely import Polygon
from shapely.ops import unary_union
for arg in sys.argv[1:]:
 p=Path(arg);cp=int(p.name) if p.name.isdigit() else p.name;f=next(p.glob('*.glb'));b=f.read_bytes();s=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+s]);raw=b[28+s:]
 def acc(i):
  a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];n={'SCALAR':1,'VEC3':3,'VEC2':2}[a['type']];return np.frombuffer(raw[o:o+a['count']*n*np.dtype(dt).itemsize],dtype=dt).reshape(-1,n)
 r=json.load(open(p/f'inventura{cp}.json'))[str(cp)];outline=Polygon(r['enu']);polys=[];triangles=0
 for m in g['meshes']:
  for pr in m['primitives']:
   a=acc(pr['attributes']['POSITION']);inds=acc(pr['indices']).reshape(-1,3);triangles+=len(inds);mat=g['materials'][pr['material']]['name']
   if mat!='roofmetal' and not (cp==3492 and mat=='glass2') and not (cp==1086 and mat=='roofother'):continue
   for idx in inds:
    t=a[idx];q=Polygon(np.c_[t[:,0],-t[:,2]])
    if q.is_valid and q.area>1e-10:polys.append(q)
 u=unary_union(polys);gap=outline.difference(u).area
 print(cp,'roof gap',gap,'legal area',outline.area,'projected roof area',u.area,'triangle',triangles)
 assert gap<.00002
