"""Generate closed, inset structural shadow shells for reviewed DOT imports.
The visible source meshes/materials and all physical colliders stay unchanged.
Use actual roof triangles and fit the shell wholly inside the source envelope.
"""
import json,hashlib,struct,sys,numpy as np
from pathlib import Path
from shapely import Polygon,Point,LineString,constrained_delaunay_triangles,union_all
import pack
w=pack.out; inp=Path(sys.argv[1]); read=lambda p:json.loads(Path(p).read_text());sha=lambda b:hashlib.sha256(b).hexdigest()
rep=read(w.parent/'tools/pavilions117-import-qa.json')
records=read(w/'dot_closed_shadow_proxies.fm')['models']
for m in rep:
 id=m['modelId'];mid=m['id'];f=next(inp.rglob(id+'*.glb'));b=f.read_bytes();assert sha(b)==m['sourceSHA256']
 n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);data=b[28+n:]
 def view(i):
  v=j['bufferViews'][i];s=v.get('byteOffset',0);return data[s:s+v['byteLength']]
 def acc(i):
  a=j['accessors'][i];return np.frombuffer(view(a['bufferView']),{5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],count=a['count']*{'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
 pairs=[]
 for mesh in j['meshes']:
  for pr in mesh['primitives']:
   name=j['materials'][pr['material']]['name']
   if name not in ('roof','roof_rear'):continue
   p=acc(pr['attributes']['POSITION']);ix=acc(pr['indices']).reshape(-1,3)
   for tri in p[ix]:
    shape=Polygon(tri[:,[0,2]])
    if shape.area<1e-8:continue
    c=np.linalg.solve(np.c_[tri[:,[0,2]],np.ones(3)],tri[:,1]);pairs.append((shape,c))
 whole=union_all([x[0] for x in pairs]);inner=whole.buffer(-.18,join_style=2);assert inner.geom_type=='Polygon' and inner.is_valid
 assert inner.area/whole.area>.86
 v=[];ix=[];bounds=[]
 def emit(pts):
  if np.linalg.norm(np.cross(np.array(pts[1])-pts[0],np.array(pts[2])-pts[0]))<1e-7:return
  a=len(v);v.extend(pts);ix.append([a,a+1,a+2])
 boundary=inner.boundary;coverage=[]
 def xyz(q,c):return [float(q[0]),float(c@np.r_[q,1.]-.17),float(q[1])]
 for shape,c in pairs:
  clip=shape.intersection(inner)
  areas=[clip] if clip.geom_type=='Polygon' else [u for u in getattr(clip,'geoms',[]) if u.geom_type=='Polygon']
  for P in areas:
   if P.area<1e-8:continue
   coverage.append(P)
   for t in constrained_delaunay_triangles(P).geoms:
    emit([xyz(q,c) for q in list(t.exterior.coords)[:-1]])
 # Split each inset exterior edge precisely at source roof-plane triangle boundaries.
 for a,b in zip(inner.exterior.coords,list(inner.exterior.coords)[1:]):
  a=np.array(a);b=np.array(b);d=b-a;L=float(np.linalg.norm(d))
  if L<1e-8:continue
  t=[0.,1.];line=LineString([a,b])
  for shape,c in pairs:
   hit=line.intersection(shape)
   if hit.is_empty:continue
   for q in ([hit] if hit.geom_type in ('Point','LineString') else getattr(hit,'geoms',[])):
    if q.geom_type not in ('Point','LineString'):continue
    for v0 in q.coords:t.append(float(np.clip((np.array(v0)-a)@d/(L*L),0,1)))
  t=sorted(set(round(k,9) for k in t))
  for t0,t1 in zip(t,t[1:]):
   if t1-t0<1e-8:continue
   q0=a+d*t0;q1=a+d*t1;sample_pt=(q0+q1)/2
   p0=[c for shape,c in pairs if shape.buffer(1e-6).covers(Point(sample_pt))]
   assert p0,(sample_pt,t0,t1)
   c=min(p0,key=lambda c:c@np.r_[sample_pt,1.]);a0=xyz(q0,c);b0=xyz(q1,c);a1=[a0[0],-.8,a0[2]];b1=[b0[0],-.8,b0[2]]
   emit([a0,b0,b1]);emit([a0,b1,a1]);bounds.append((t1-t0)*L)
 assert abs(sum(bounds)-inner.length)<.001
 for t in constrained_delaunay_triangles(inner).geoms:
  emit([[q[0],-.8,q[1]] for q in list(t.exterior.coords)[:-1]])
 covered=union_all(coverage);assert inner.difference(covered).area<1e-4,(mid,inner.difference(covered).area)
 # Boundary rays: test every actual inset perimeter segment is present as a vertical wall.
 # Boundary clipping can create tiny coterminous fragments; triangle set is purely shadow-only.
 assert v and ix and mid not in records
 fpath='shadow_dot_'+mid+'.fm';p=np.array(v);pack.write(fpath,[(p,None,[.4,.4,.4],np.zeros((len(p),2)),ix,b'')])
 records[mid]={'asset':fpath,'sourceSHA256':m['packedSHA256'],'assetSHA256':sha((w/fpath).read_bytes()),'triangleCount':len(ix),'sourceTriangles':m['faces'],'insetM':.18,'lowerRoofM':.17,'footprintCoverage':inner.area/whole.area}
 print(mid,records[mid])
(w/'dot_closed_shadow_proxies.fm').write_text(json.dumps({'schema':1,'models':records},separators=(',',':')))
