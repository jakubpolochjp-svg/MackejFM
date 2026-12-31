"""Repair only the small exact design mast-foot area at held root59.
The original procedural coping surfaces 8/10 are discontinuous across the
flange (two visible levels). The actual local design is a 1600mm monolithic
coping with 4% slope; adapt its tiny foot patch to the measured upper road.
Keep all rail geometry and all original collision unchanged, clip the old
visual fragments exactly and add matching visible/physical cap + closures.
Candidate, not assertion of actual as-built location or details.
"""
from pathlib import Path
import numpy as np,struct,zlib,json,hashlib,argparse
from shapely import Polygon, Point, LineString
import pack
P=Path(__file__).resolve().parents[1]
a=argparse.ArgumentParser();a.add_argument('--output',type=Path,required=True);args=a.parse_args();args.output.mkdir(exist_ok=True,parents=True);pack.out=args.output
world=P/'world'
data=json.loads((P/'tools/rubik60_lighting_design.json').read_text())
r=next(r for r in data['records'] if r['id']==59)
root=np.array(r['xz']);director=np.array([.932,-.363]);director/=np.linalg.norm(director);n=np.array([-director[1],director[0]]);origin=np.array([538.,295.])
st=float((root-origin)@director);cn=float((root-origin)@n)
assert 114.5<st<114.8
w=json.loads((P/'tools/rubik58_wall_design.json').read_text())
t=np.array(next(w['trianglesXZ'] for w in w['walls'] if w['id']=='R4'))
t=np.stack([(t-origin)@director,(t-origin)@n],axis=-1)
def section(s):
 vals=[]
 for tri in t:
  for a,b in zip(tri,np.roll(tri,-1,axis=0)):
   if min(a[0],b[0])<=s<=max(a[0],b[0]) and abs(a[0]-b[0])>1e-8:vals.append(float(a[1]+(b[1]-a[1])*(s-a[0])/(b[0]-a[0])))
 assert vals
 return min(vals),max(vals)
bounds=section(st);assert 1.55<bounds[1]-bounds[0]<1.65
S=json.loads((P/'tools/rubik65_coping_59_support.json').read_text())
stations=np.array([x['s'] for x in S['rows']]);up=np.array([x['actualUpperRoadY'] for x in S['rows']])
def height(p):
 a=p-origin;s=float(a@director);v=float(a@n);b0,b1=section(s)
 return float(np.interp(s,stations,up)+.15+.04*(b1-v))
R=.16
# 32 sides; radius .16 safely supports the .14 flange, rail .183m away.
angles=np.arange(32)*2*np.pi/32
disk=root+R*np.column_stack([np.cos(angles),np.sin(angles)])
for p in disk:
 a=p-origin;s=float(a@director);v=float(a@n);lo,hi=section(s);assert lo<=v<=hi
poly=Polygon(disk)
original=(world/'rubik50_structures.fm').read_bytes();raw=zlib.decompress(original[8:]);q=0;ss=[]
for i in range(struct.unpack_from('<I',original,4)[0]):
 f=[]
 for _ in range(6):
  z=struct.unpack_from('<I',raw,q)[0];q+=4;f.append(raw[q:q+z]);q+=z
 ss.append(f)
assert q==len(raw)
def geom(f):
 v=np.frombuffer(f[0],'<f4').reshape(-1,3);ix=np.frombuffer(f[4],'<i4').reshape(-1,3);return v[ix].astype(float)
orig={j:geom(ss[j]) for j in [8,10]}
rail=geom(ss[9]);rail_distance=min(Polygon(a[:,[0,2]]).distance(Point(root)) if Polygon(a[:,[0,2]]).area>1e-8 else LineString(a[:,[0,2]]).distance(Point(root)) for a in rail)
assert rail_distance>R+.01,(rail_distance,R)
def key(t):return tuple(sorted(tuple(v) for v in np.asarray(t,dtype='<f4')))
collision=(world/'rubik50_structure_collision.fm').read_bytes()
collkeys={key(t) for t in np.frombuffer(collision,'<f4').reshape(-1,3,3)}
def split(vertices,a,b):
 v=b-a
 # disk vertices CCW in x/z; interior is the left half-plane.
 d=[]
 for z in vertices:
  w=z[[0,2]]-a;d.append(v[0]*w[1]-v[1]*w[0])
 pos=[];neg=[]
 for i in range(len(vertices)):
  p=vertices[i];q=vertices[(i+1)%len(vertices)];dp=d[i];dq=d[(i+1)%len(vertices)]
  if dp>=-1e-10:pos.append(p)
  if dp<=1e-10:neg.append(p)
  if (dp>1e-10 and dq<-1e-10) or (dp<-1e-10 and dq>1e-10):
   m=p+(q-p)*dp/(dp-dq);pos.append(m);neg.append(m)
 return np.array(pos),np.array(neg)
def fan(poly):
 for j in range(1,len(poly)-1):
  t=np.array([poly[0],poly[j],poly[j+1]])
  if np.linalg.norm(np.cross(t[1,:3]-t[0,:3],t[2,:3]-t[0,:3]))>1e-9:yield t
clipped=[];covered_collision=[]
for i in [8,10]:
 f=ss[i];v=np.frombuffer(f[0],'<f4').reshape(-1,3);nrm=np.frombuffer(f[1],'<f4').reshape(-1,3);c=np.frombuffer(f[2],'u1').reshape(-1,4);uv=np.frombuffer(f[3],'<f4').reshape(-1,2);ix=np.frombuffer(f[4],'<i4').reshape(-1,3)
 attrs=np.column_stack([v,nrm,c,uv]).astype(float);faces=attrs[ix];final=[];removed=0;outside_n=0
 for face in faces:
  a=face[:,[0,2]]
  if (a.max(0)<root-R).any() or (a.min(0)>root+R).any():
   final.append(face);continue
  remain=face.copy();outside=[]
  for a,b in zip(disk,np.roll(disk,-1,axis=0)):
   if len(remain)<3:break
   remain,m=split(remain,a,b)
   if len(m)>=3:outside.extend(fan(m))
  inside=list(fan(remain)) if len(remain)>=3 else []
  if not inside:final.append(face);continue
  removed+=1;outside_n+=len(outside);final.extend(outside)
  if key(face[:,:3]) in collkeys:covered_collision.append((i,removed))
 assert removed>0
 clipped.append({'surface':i,'oldFaces':len(faces),'clippedOriginalFaces':removed,'newFacesFromOutside':outside_n,'remainingFaces':len(final)})
 b=np.concatenate(final)
 values=np.column_stack([b[:,:6].astype('<f4'),np.rint(b[:,6:10]).astype('u1'),b[:,10:].astype('<f4')])
 uniq,ids=np.unique(values,axis=0,return_inverse=True)
 ss[i]=[uniq[:,:3].astype('<f4').tobytes(),uniq[:,3:6].astype('<f4').tobytes(),uniq[:,6:10].astype('u1').tobytes(),uniq[:,10:].astype('<f4').tobytes(),ids.astype('<i4').tobytes(),f[5]]
assert not covered_collision,'unexpected original solid faces'
raw=b''.join(struct.pack('<I',len(v))+v for f in ss for v in f)
new=struct.pack('<II',len(raw),len(ss))+zlib.compress(raw,4)
(args.output/'rubik50_structures.fm').write_bytes(new)
def old_height(p):
 hits=[]
 for t in orig.values():
  a=t[:,0][:,[0,2]];b=t[:,1][:,[0,2]]-a;c=t[:,2][:,[0,2]]-a;d=p-a;det=b[:,0]*c[:,1]-b[:,1]*c[:,0];mask=(np.abs(det)>1e-8)
  u=np.zeros(len(t));v=u.copy();u[mask]=(d[mask,0]*c[mask,1]-d[mask,1]*c[mask,0])/det[mask];v[mask]=(b[mask,0]*d[mask,1]-b[mask,1]*d[mask,0])/det[mask]
  m=mask&(u>=-1e-5)&(v>=-1e-5)&(u+v<=1.00001)
  y=t[:,0,1]+u*(t[:,1,1]-t[:,0,1])+v*(t[:,2,1]-t[:,0,1]);hits.extend(y[m].tolist())
 assert hits,(p,'missing existing coping')
 return max(hits)
# Dense boundary samples keep the vertical connection faithful to the actual
# old two-level cap; all side closure triangles are visible and collide alike.
perimeter=[]
for a,b in zip(disk,np.roll(disk,-1,axis=0)):
 for j in range(3):perimeter.append(a+(b-a)*j/3.)
def pos(p,y):return np.array([p[0],y,p[1]])
center=pos(root,height(root));faces=[];deltas=[]
for a,b in zip(perimeter,np.roll(perimeter,-1,axis=0)):
 A=pos(a,height(a));B=pos(b,height(b))
 tri=np.array([center,A,B])
 if np.cross(tri[1]-tri[0],tri[2]-tri[0])[1]<0:tri=tri[::-1]
 faces.append(tri)
 Aold=pos(a,old_height(a+(a-root)/np.linalg.norm(a-root)*.001))
 Bold=pos(b,old_height(b+(b-root)/np.linalg.norm(b-root)*.001))
 deltas.extend([abs(Aold[1]-A[1]),abs(Bold[1]-B[1])])
 for tri in [np.array([A,Aold,B]),np.array([B,Aold,Bold])]:
  if np.linalg.norm(np.cross(tri[1]-tri[0],tri[2]-tri[0]))>1e-8:faces.append(tri)
assert max(deltas)<.22,max(deltas)
a=np.asarray(faces,dtype='<f4');p=a.reshape(-1,3)
pack.write('rubik65_root59_coping.fm',[(p,None,[.34,.34,.33],p[:,[0,2]]/2.,np.arange(len(p)),b'')])
(args.output/'rubik65_root59_coping_collision.fm').write_bytes(a.tobytes())
qa={'source':'Public SO401 exact root59 and C201-9.1.1 monolithic 1600mm coping with 4% slope. Local visible surface8/10 discrepancy corrected only under model flange, upper ramp height from actual game rays. Reference design, not as-built.',
 'id':59,'xz':root.tolist(),'position':[float(root[0]),height(root),float(root[1])],'heading':r['heading'],'radiusM':R,'flangeRadiusM':.14,'nearestOriginalRailDistanceM':rail_distance,'minRailMarginM':rail_distance-R,'oldRootHeightM':old_height(root),'designAdaptedRootHeightM':height(root),'planWidthM':bounds[1]-bounds[0],'maxJoinDeltaM':max(deltas),'originalVisualSHA256':hashlib.sha256(original).hexdigest(),'modifiedVisualSHA256':hashlib.sha256(new).hexdigest(),'collisionUnchangedSHA256':hashlib.sha256(collision).hexdigest(),'newPatchCollisionSHA256':hashlib.sha256(a.tobytes()).hexdigest(),'patchTriangles':len(a),'clipped':clipped,'noOldCollisionFacesRemoved':not covered_collision}
(args.output/'rubik65_root59_qa.json').write_text(json.dumps(qa,indent=2)+'\n');print(qa)
