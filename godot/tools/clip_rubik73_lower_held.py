"""Conservatively clip held original visible lower shoulder faces to the
outside of continuous same-level active and legacy swept route corridors.
No in-corridor collision is created; exact source height per triangle."""
from pathlib import Path
import numpy as np,json,zlib,struct,hashlib
from shapely import Polygon,LineString,union_all,constrained_delaunay_triangles
P=Path(__file__).resolve().parents[1]
a=json.loads((P/'tools/rubik72_lower_shoulder_qa.json').read_text())
raw0=(P/'world/rubik50_shoulders.fm').read_bytes();assert hashlib.sha256(raw0).hexdigest()==a['shouldersSHA256']
raw=zlib.decompress(raw0[8:]);q=0;ss=[]
for i in range(struct.unpack_from('<I',raw0,4)[0]):
 f=[]
 for _ in range(6):
  z=struct.unpack_from('<I',raw,q)[0];q+=4;f.append(raw[q:q+z]);q+=z
 v=np.frombuffer(f[0],'<f4').reshape(-1,3)
 ix=np.frombuffer(f[4],'<i4').reshape(-1,3);ss.append(v[ix].astype(float))
def segments(name):
 b=(P/'world'/f'{name}.fm').read_bytes();q=0;r=[]
 while q<len(b):
  c=struct.unpack_from('<I',b,q)[0];q+=4
  p=np.frombuffer(b,dtype='<f4',count=c*3,offset=q).reshape(-1,3);q+=12*c
  z=np.stack([p[:-1],p[1:]],axis=1)
  good=(z[:,:,0].max(axis=1)>360)&(z[:,:,0].min(axis=1)<730)&(z[:,:,2].max(axis=1)>200)&(z[:,:,2].min(axis=1)<400)
  r.extend(z[good])
 return np.asarray(r,float)
cars=np.concatenate([segments('traffic'),segments('rubik59_traffic')]);walk=np.concatenate([segments('footpaths'),segments('rubik57_walk_lanes')])
def corridor(t,ss,r,hh):
 x=t[:,[0,2]]
 m=(ss[:,:,0].max(1)>=x[:,0].min()-4)&(ss[:,:,0].min(1)<=x[:,0].max()+4)&(ss[:,:,2].max(1)>=x[:,1].min()-4)&(ss[:,:,2].min(1)<=x[:,1].max()+4)&(ss[:,:,1].max(1)>=t[:,1].min()-hh)&(ss[:,:,1].min(1)<=t[:,1].max()+1.)
 lines=[LineString(z[:,[0,2]]) for z in ss[m] if np.linalg.norm(z[0,[0,2]]-z[1,[0,2]])>.0001]
 return union_all(lines).buffer(r,quad_segs=12) if lines else Polygon()
out=[];faces=[];residual=[]
for h in a['held']:
 i=h['triangle'];t=ss[0][i];xz=t[:,[0,2]];p=Polygon(xz)
 c=corridor(t,cars,1.65,2.1);w=corridor(t,walk,.60,1.9);safe=p.difference(c.union(w))
 mat=np.column_stack([xz[1]-xz[0],xz[2]-xz[0]])
 if abs(np.linalg.det(mat))<1e-10:continue
 kept=[]
 for tri in constrained_delaunay_triangles(safe).geoms:
  if tri.area<1e-7:continue
  z=np.asarray(tri.exterior.coords[:3]);uv=(z-xz[0])@np.linalg.inv(mat).T
  y=t[0,1]+uv[:,0]*(t[1,1]-t[0,1])+uv[:,1]*(t[2,1]-t[0,1])
  q=np.column_stack([z[:,0],y,z[:,1]])
  if np.cross(q[1]-q[0],q[2]-q[0])[1]<0:q=q[::-1]
  assert tri.intersection(c.union(w)).area<1e-8
  kept.append(q)
 for tri in constrained_delaunay_triangles(p.intersection(c.union(w))).geoms:
  if tri.area<1e-7:continue
  z=np.asarray(tri.exterior.coords[:3]);uv=(z-xz[0])@np.linalg.inv(mat).T
  y=t[0,1]+uv[:,0]*(t[1,1]-t[0,1])+uv[:,1]*(t[2,1]-t[0,1])
  q=np.column_stack([z[:,0],y,z[:,1]])
  residual.append({'triangle':i,'areaM2':tri.area,'vertices':q.tolist()})
 out.append({'triangle':i,'originalAreaM2':p.area,'retainedAreaM2':safe.area,'remainingAreaM2':p.area-safe.area,'triangleCount':len(kept),'first':len(faces)})
 faces.extend(kept)
b=np.asarray(faces,dtype='<f4').tobytes()
(P/'world/rubik73_lower_shoulder_clipped.fm').write_bytes(b)
doc={'source':'Exact original stage50 visual planes clipped outside continuous same-level car 1.65m and walk .60m corridors. Held in-corridor portions remain unmodified; no runtime installation or actual test yet.','shouldersSHA256':a['shouldersSHA256'],'collisionSHA256':hashlib.sha256(b).hexdigest(),'triangleCount':len(faces),'retainedAreaM2':sum(x['retainedAreaM2'] for x in out),'remainingAreaM2':sum(x['remainingAreaM2'] for x in out),'rows':out}
(P/'tools/rubik73_lower_shoulder_clipped_qa.json').write_text(json.dumps(doc,indent=2)+'\n')
(P/'tools/rubik73_lower_shoulder_residual_queries.json').write_text(json.dumps({'source':'Exact original held visible portions inside swept route corridor, not installed. Actual physical floor diagnostic only.','rows':residual},separators=(',',':'))+'\n')
print({k:v for k,v in doc.items() if k!='rows'},len(residual))
