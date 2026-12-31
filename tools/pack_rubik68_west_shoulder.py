"""Repair actual R2 upper road shoulder gap between the reconstructed wall
and measured existing supported ramp surface. Fill only cross-section gaps
with an exactly matched visible/collision asphalt strip. No extra lane.
"""
from pathlib import Path
import numpy as np,json,struct,zlib,hashlib,argparse
from shapely import Polygon,LineString,Point,union_all,constrained_delaunay_triangles
import pack
P=Path(__file__).resolve().parents[1]
a=argparse.ArgumentParser();a.add_argument('--output',type=Path,required=True);args=a.parse_args();args.output.mkdir(exist_ok=True,parents=True);pack.out=args.output
d=json.loads((P/'tools/rubik68_west_shoulder_support.json').read_text())
frame=json.loads((P/'tools/rubik63_west_transition_profiles.json').read_text())
o=np.array(frame['originXZ']);axis=np.array(frame['axis']);n=np.array(frame['normal'])
rows=[]
for r in d['rows']:
 off=np.array([v['offset'] for v in r['samples']]);ys=np.array([v['y'] for v in r['samples']]);norm=np.array([v['normalY'] for v in r['samples']])
 # Existing actual upper ramp is supported, near-horizontal and continuous
 # across the outer 2.5..3m region in each measured cross-section.
 m=(off>=2.5)&(norm>.98)
 assert m.sum()>=3
 slope,b=np.polyfit(off[m],ys[m],1)
 assert abs(slope)<.08
 expected=b+slope*off
 # Exclude original curb top from the gap test; actual drop in neighboring
 # shoulder is independently measured, not inferred from wall height.
 gaps=(expected-ys>.09)
 if not np.any(gaps):width=0.
 else:
  j=int(np.flatnonzero(gaps)[-1]);assert j+1<len(off)
  width=float(off[j+1]) # first physically supported road sample beyond void
  assert abs(float(expected[j+1]-ys[j+1]))<.09
 # End of fill lands on the actual measured supported road, never above it.
 rows.append({'s':r['s'],'outerN':r['outerN'],'widthM':width,'roadAtWallY':float(b),'slope':float(slope),'maxGapM':float(np.max(expected-ys)),'edgeRoadY':float(np.interp(width,off,ys)) if width else float(b),'capY':r['capY']})
# Add a 30mm final exact existing-face overlap so measurement stations are
# not coincident with an open numerical end edge. Existing visible cap
# support is clipped below, not duplicated.
last=rows[-1];rows.append({**last,'s':last['s']+.03})
# Cap footprint has an actual low-level taper at far west. The first
# 0.25m beyond verified support is feathered to no shoulder rather than
# a sharp isolated raised end. The inner end is stopped before original
# source cap appearance, and follows measured actual road surface.
first=rows[0];rows.insert(0,{**first,'s':first['s']-.25,'widthM':0.,'edgeRoadY':first['roadAtWallY']})
def point(r,u):
 off=u*r['widthM'];xz=o+axis*r['s']+n*(r['outerN']-.004-off)
 # At the outer seam exact measured floor, a millimetre below lane top.
 y=r['roadAtWallY']*(1-u)+(r['edgeRoadY']-.001)*u
 return np.array([xz[0],y,xz[1]])
faces=[]
def face(a,b,c,upper=False):
 t=np.array([a,b,c])
 N=np.cross(t[1]-t[0],t[2]-t[0])
 if np.linalg.norm(N)<1e-8:return
 if upper and N[1]<0:t=t[::-1]
 faces.append(t)
def quad(a,b,c,d,upper=False):
 face(a,b,c,upper);face(a,c,d,upper)
for a,b in zip(rows,rows[1:]):
 # Core top precisely joined to actual lane edge; same geometry is collision.
 for j in range(12):
  u=j/12;v=(j+1)/12
  quad(point(a,u),point(b,u),point(b,v),point(a,v),True)
# No added retaining wall underneath the lane: close only the small visible
# inner edge to the actual new-wall-side terrain/shoulder, max 0.15m.
# The supporting end wall already has physical sides. Top alone physically
# supports the player, with existing terrain below. No invisible obstruction.
# Candidate desired strip triangles; original surface10 asphalt is already
# visible across the old cap seam. Add collision directly to exact original
# clipped visible triangles wherever it covers the intended strip, and
# build new visual asphalt only where the source has no such surface.
raw=(P/'world/rubik50_structures.fm').read_bytes();payload=zlib.decompress(raw[8:]);q=0
for i in range(struct.unpack_from('<I',raw,4)[0]):
 f=[]
 for j in range(6):
  c=struct.unpack_from('<I',payload,q)[0];q+=4;f.append(payload[q:q+c]);q+=c
 if i==10:
  tex=f[5];v=np.frombuffer(f[0],'<f4').reshape(-1,3)
  ix=np.frombuffer(f[4],'<i4').reshape(-1,3);old=v[ix].astype(float);break
wanted=np.asarray(faces)
strip=union_all([Polygon(t[:,[0,2]]) for t in wanted if Polygon(t[:,[0,2]]).area>1e-10]).buffer(0)
oldpieces=[];oldpolys=[]
def pieces(geom):
 if geom.geom_type=='Polygon':
  if geom.area>1e-9:yield geom
 elif hasattr(geom,'geoms'):
  for a in geom.geoms:yield from pieces(a)
def triangles(geom,t):
 xz=t[:,[0,2]];m=np.column_stack([xz[1]-xz[0],xz[2]-xz[0]])
 det=np.linalg.det(m)
 if abs(det)<1e-10:return
 for q in pieces(geom):
  for a in constrained_delaunay_triangles(q).geoms:
   if a.area<1e-10:continue
   p=np.array(a.exterior.coords[:3]);uv=(p-xz[0])@np.linalg.inv(m).T
   y=t[0,1]+uv[:,0]*(t[1,1]-t[0,1])+uv[:,1]*(t[2,1]-t[0,1])
   z=np.column_stack([p[:,0],y,p[:,1]])
   if np.cross(z[1]-z[0],z[2]-z[0])[1]<0:z=z[::-1]
   yield z
for t in old:
 a=Polygon(t[:,[0,2]])
 if a.area<1e-9 or not a.intersects(strip):continue
 sub=a.intersection(strip)
 if sub.area<1e-8:continue
 oldpolys.append(sub);oldpieces.extend(triangles(sub,t))
cover=union_all(oldpolys).buffer(0)
newfaces=[]
for t in wanted:
 a=Polygon(t[:,[0,2]])
 if a.area<1e-9:continue
 newfaces.extend(triangles(a.difference(cover),t))
a=np.asarray(newfaces,dtype='<f4');p=a.reshape(-1,3)
pack.write('rubik68_west_shoulder.fm',[(p,None,[1.,1.,1.],p[:,[0,2]]/2.,np.arange(len(p)),tex)])
oldfaces=np.asarray(oldpieces,dtype='<f4')
collision=np.concatenate([a,oldfaces],axis=0)
(args.output/'rubik68_west_shoulder_collision.fm').write_bytes(collision.tobytes())
area=float(np.abs(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])[:,1]).sum()/2)
out={'source':'Public documented upper ramp contiguous to outer coping, 69 actual cross-sections x25 floor rays, actual supported adjacent lane. New visible asphalt only missing visual area; exact existing surface10 clipped support on original seam. Remaining original shoulder beyond measured extent not certified.','triangles':len(collision),'newVisualTriangles':len(a),'existingVisibleCollisionTriangles':len(oldfaces),'areaM2':area,'existingVisualSupportAreaM2':float(cover.area),'maxExistingGapM':max(x['maxGapM'] for x in rows),'maxWidthM':max(x['widthM'] for x in rows),'collisionSHA256':hashlib.sha256(collision.tobytes()).hexdigest(),'rows':rows}
(args.output/'rubik68_west_shoulder_qa.json').write_text(json.dumps(out,indent=2)+'\n')
print({k:v for k,v in out.items() if k!='rows'})
