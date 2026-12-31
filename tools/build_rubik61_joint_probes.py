"""Find visible original wall surfaces on the derived joint stations, then
produce actual scene ray fixtures. No change to geometry or collision."""
from pathlib import Path
import numpy as np,json,struct,zlib
P=Path(__file__).resolve().parents[1]
design=json.loads((P/'tools/rubik58_wall_design.json').read_text())
j=json.loads((P/'tools/rubik61_working_joints.json').read_text())
origin=np.array(j['originXZ']);d=np.array(j['axis']);n=np.array([-d[1],d[0]])
walls={r['id']:np.stack([(np.array(r['trianglesXZ'])-origin)@d,(np.array(r['trianglesXZ'])-origin)@n],axis=-1) for r in design['walls'] if r['id'].startswith('R')}
def on_section(tris,s):
 vals=[]
 for t in tris:
  for i in range(3):
   a,b=t[i],t[(i+1)%3]
   if min(a[0],b[0])<=s<=max(a[0],b[0]) and abs(a[0]-b[0])>1e-8:vals.append(float(a[1]+(b[1]-a[1])*(s-a[0])/(b[0]-a[0])))
 return vals
b=(P/'world/rubik59_traffic.fm').read_bytes();q=0;routes=[]
for _ in range(4):
 c=struct.unpack_from('<I',b,q)[0];q+=4;routes.append(np.frombuffer(b,dtype='<f4',count=c*3,offset=q).reshape(-1,3));q+=12*c
lower=np.concatenate(routes)
# Intersect exact source triangle planes with horizontal wall probe.
b=(P/'world/rubik50_structures.fm').read_bytes();raw=zlib.decompress(b[8:]);q=0;ss=[]
for i in range(struct.unpack_from('<I',b,4)[0]):
 f=[]
 for _ in range(6):
  c=struct.unpack_from('<I',raw,q)[0];q+=4;f.append(raw[q:q+c]);q+=c
 v=np.frombuffer(f[0],'<f4').reshape(-1,3);ix=np.frombuffer(f[4],'<i4').reshape(-1,3);ss.append(v[ix].astype(float))
def intersect(o,a,tri):
 v=tri[:,1]-tri[:,0];w=tri[:,2]-tri[:,0];h=np.cross(a,w);det=np.sum(v*h,axis=1);ok=abs(det)>1e-8
 u=np.zeros(len(v));t=u.copy();z=u.copy()
 s=o-tri[:,0];u[ok]=np.sum(s[ok]*h[ok],axis=1)/det[ok];qq=np.cross(s,v);z[ok]=np.sum(a*qq[ok],axis=1)/det[ok];t[ok]=np.sum(w[ok]*qq[ok],axis=1)/det[ok]
 ok &= (u>=-1e-6)&(z>=-1e-6)&(u+z<=1.000001)&(t>0.)
 return [(float(t[i]),int(i)) for i in np.flatnonzero(ok)]
rows=[]
for wall in j['walls']:
 name=wall['wall'];left=name in ('R1','R2')
 for joint in wall['joints']:
  s=joint['projectedStationM'];v=on_section(walls[name],s)
  assert v
  edge=max(v) if left else min(v)
  p=origin+d*s;direction=n*(-1 if left else 1);p3=np.array([p[0],0.,p[1]])
  closest=lower[np.linalg.norm(lower[:,[0,2]]-p,axis=1).argmin()]
  p3[1]=closest[1]-.024
  ray=np.array([direction[0],0,direction[1]])
  tests=[]
  for h in [.5,1.4]:
   o=p3+[0,h,0];hits=[]
   for i,tri in enumerate(ss):
    for dist,k in intersect(o,ray,tri):
     if abs(dist-abs(edge))<2.5:hits.append((dist,i,k))
   hits.sort();nearest=hits[0] if hits else None
   tests.append({'heightM':h,'nearestVisualSurface':None if nearest is None else nearest[1], 'nearestVisualDistanceM':None if nearest is None else nearest[0], 'shaderWallVisible':False if nearest is None else nearest[1] in (4,5)})
  rows.append({'wall':name,'stationM':s,'centerXZ':p.tolist(),'directionXZ':direction.tolist(),'cadFaceDistanceM':abs(edge),'expectedLowerY':float(p3[1]),'visualTests':tests})
out={'source':'49 derived PDPS stations evaluated against exact existing game mesh and actual collision independently. Visual triangle ray calculation is not a GPU render.','rows':rows}
(P/'tools/rubik61_joint_probes.json').write_text(json.dumps(out,indent=2)+'\n')
for height in [.5,1.4]:
 a=[r for r in rows if any(t['heightM']==height and t['shaderWallVisible'] for t in r['visualTests'])]
 print('height',height,'material faces',len(a),'of',len(rows),'unmatched',[(r['wall'],round(r['stationM'],2),[t['nearestVisualSurface'] for t in r['visualTests'] if t['heightM']==height][0]) for r in rows if r not in a])
