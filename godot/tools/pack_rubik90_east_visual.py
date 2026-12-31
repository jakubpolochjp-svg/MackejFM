"""Remove only duplicate rendering of the original asphalt surface 10 where
the exact same-grade M7 road plate already spans the local east approach.
Preserve all source bytes in other surfaces, original physical assets,
markings, and the original source itself. Never change the road shape."""
from pathlib import Path
import numpy as np,struct,zlib,json,hashlib,io
from shapely import Polygon, STRtree, union_all, constrained_delaunay_triangles
P=Path(__file__).resolve().parents[1];W=P/'world'
frame=json.loads((P/'tools/rubik63_west_transition_profiles.json').read_text());O=np.asarray(frame['originXZ']);A=np.asarray(frame['axis']);N=np.asarray(frame['normal'])
def world(s,n):return O+s*A+n*N
domain=Polygon([world(19,-12),world(42,-12),world(42,-8),world(19,-8)])
def fields(name):
 b=(W/(name+'.fm')).read_bytes();raw=zlib.decompress(b[8:]);off=0;out=[]
 for part in range(struct.unpack_from('<I',b,4)[0]):
  f=[]
  for k in range(6):
   l=struct.unpack_from('<I',raw,off)[0];off+=4;f.append(raw[off:off+l]);off+=l
  out.append(f)
 assert off==len(raw)
 return out
def tris(f):
 return np.frombuffer(f[0],'<f4').reshape(-1,3)[np.frombuffer(f[4],'<i4').reshape(-1,3)].astype(float)
def split(q):
 if q.geom_type=='Polygon':
  if q.area>1e-10:yield q
 elif hasattr(q,'geoms'):
  for x in q.geoms:yield from split(x)
def bary(t,xy):
 a=t[:,[0,2]];m=np.column_stack([a[1]-a[0],a[2]-a[0]])
 v=(xy-a[0])@np.linalg.inv(m).T
 return np.column_stack([1-v.sum(1),v])
def y(t,xy): return bary(t,xy)@t[:,1]
plate=[]
for name,parts in [('rubik48_plate',[0]),('rubik48_infill',[0]),('rubik50_top_repair',[2])]:
 for part in parts:
  for t in tris(fields(name)[part]):
   p=Polygon(t[:,[0,2]])
   if t[:,1].mean()<-17.4 or t[:,1].mean()>-16.6 or p.area<1e-8 or not p.intersects(domain):continue
   plate.append((t,p))
ps=[p for _,p in plate];tree=STRtree(ps)
surfaces=fields('rubik50_structures'); f=surfaces[10]; p=np.frombuffer(f[0],'<f4').reshape(-1,3); n=np.frombuffer(f[1],'<f4').reshape(-1,3); c=np.frombuffer(f[2],'u1').reshape(-1,4); uv=np.frombuffer(f[3],'<f4').reshape(-1,2); ix=np.frombuffer(f[4],'<i4').reshape(-1,3)
assert len(p)==len(n)==len(c)==len(uv)
vp=list(p);vn=list(n);vc=list(c);vu=list(uv);vi=[];removed=0.;touched=0;overlap=[]
for ii in ix:
 t=p[ii].astype(float);poly=Polygon(t[:,[0,2]])
 if poly.area<1e-8 or t[:,1].mean()<-17.4 or t[:,1].mean()>-16.6 or not poly.intersects(domain):vi.append(ii);continue
 focus=poly.intersection(domain);pairs=[]
 for k in tree.query(focus):
  for q in split(focus.intersection(ps[k])):
   xy=np.asarray(q.exterior.coords[:-1]);dif=y(t,xy)-y(plate[k][0],xy)
   if abs(dif).max()<=.06:pairs.append(q)
 cut=union_all(pairs)
 if cut.area<1e-8:vi.append(ii);continue
 removed+=cut.area;touched+=1;overlap.append(cut)
 rem=poly.difference(cut)
 for q in split(rem):
  for tr in constrained_delaunay_triangles(q).geoms:
   if tr.area<1e-10:continue
   xy=np.asarray(tr.exterior.coords[:3])
   coeff=bary(t,xy)
   pos=coeff@p[ii];norm=coeff@n[ii]
   norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-9)
   col=np.rint(coeff@c[ii]).clip(0,255);u=coeff@uv[ii]
   # Match the original stored index winding.
   if np.dot(np.cross(pos[1]-pos[0],pos[2]-pos[0]),np.cross(t[1]-t[0],t[2]-t[0]))<0:
    pos=pos[::-1];norm=norm[::-1];col=col[::-1];u=u[::-1]
   k=len(vp);vp.extend(pos);vn.extend(norm);vc.extend(col);vu.extend(u);vi.append([k,k+1,k+2])
assert touched and removed>0
surfaces[10]=[np.asarray(vp,'<f4').tobytes(),np.asarray(vn,'<f4').tobytes(),np.asarray(vc,'u1').tobytes(),np.asarray(vu,'<f4').tobytes(),np.asarray(vi,'<i4').tobytes(),f[5]]
raw=io.BytesIO()
for f in surfaces:
 for data in f:raw.write(struct.pack('<I',len(data)));raw.write(data)
data=raw.getvalue();out=W/'rubik90_east_structures.fm';out.write_bytes(struct.pack('<II',len(data),len(surfaces))+zlib.compress(data,4))
source=W/'rubik50_structures.fm';orig=fields('rubik50_structures')
assert all(orig[i]==surfaces[i] for i in range(len(orig)) if i!=10)
report={'source':'Exact original S10 visual duplicate clipped only where existing same-grade M7 plate also spans local upper east transition (max 6cm height difference at every intersection vertex). Other surfaces byte-identical; original physical assets and CAD paint unchanged.','sourceSHA256':hashlib.sha256(source.read_bytes()).hexdigest(),'outputSHA256':hashlib.sha256(out.read_bytes()).hexdigest(),'changedSurface':10,'sameGradeGateM':.06,'affectedTriangles':touched,'removedAreaM2':removed,'uniqueRemovedAreaM2':union_all(overlap).area,'originalTriangleCount':len(ix),'outputTriangleCount':len(vi),'byteIdenticalOtherSurfaces':len(orig)-1}
(P/'tools/rubik90_east_visual_qa.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
