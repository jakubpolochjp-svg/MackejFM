"""Outer edges from actual original ramp deck triangles. No invented edge,
no new geometry. Use cross sections at 2m intervals and physical floor rays."""
from pathlib import Path
import numpy as np,json,zlib,struct,hashlib
P=Path(__file__).resolve().parents[1]
f=json.loads((P/'tools/rubik63_west_transition_profiles.json').read_text())
O=np.array(f['originXZ']);A=np.array(f['axis']);N=np.array(f['normal'])
p=(P/'world/rubik54_deck_outer.fm').read_bytes();raw=zlib.decompress(p[8:]);q=0;mesh=[]
for s in range(struct.unpack_from('<I',p,4)[0]):
 fs=[]
 for _ in range(6):
  c=struct.unpack_from('<I',raw,q)[0];q+=4;fs.append(raw[q:q+c]);q+=c
 v=np.frombuffer(fs[0],'<f4').reshape(-1,3)
 x=v[:,[0,2]]-O
 v=np.column_stack([x@A,x@N,v[:,1]])
 ix=np.frombuffer(fs[4],'<i4').reshape(-1,3)
 mesh.extend(v[ix])
mesh=np.asarray(mesh)
def section(st):
 t=mesh[(mesh[:,:,0].min(axis=1)<=st)&(mesh[:,:,0].max(axis=1)>=st)]
 data=[]
 for a,b in [(0,1),(1,2),(2,0)]:
  r=t[:,a,:];v=t[:,b,:]-r
  ok=(abs(v[:,0])>1e-8)&((st-r[:,0])*(st-r[:,0]-v[:,0])<=0)
  rr=r[ok];vv=v[ok];data.extend((rr+vv*((st-rr[:,0])/vv[:,0])[:,None])[:,1:])
 data=np.asarray(data);return data[np.abs(data[:,0])<35]
rows=[]
for st in np.r_[np.arange(-144.,-43.,2.),np.arange(44.,161.,2.)]:
 a=section(st)
 if len(a)<4:continue
 for side in (-1,1):
  r=a[np.argmax(a[:,0]*side)]
  n0,y0=float(r[0]),float(r[1]);xz=O+A*st+N*n0
  rows.append({'s':float(st),'side':side,'edgeN':n0,'edgeXZ':xz.tolist(),'edgeY':y0})
doc={'source':'Exact original rendered ramp deck outer edge cross section, physical profile pending. Axis from prepared original registered source.','deckSHA256':hashlib.sha256(p).hexdigest(),'normal':N.tolist(),'axis':A.tolist(),'originXZ':O.tolist(),'rows':rows}
(P/'tools/rubik75_outer_ramp_edges.json').write_text(json.dumps(doc,separators=(',',':'))+'\n')
print(len(rows),rows[:2])
