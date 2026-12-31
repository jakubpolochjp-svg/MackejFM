"""Align SE/S approach asphalt against official CAD edge lines, corroborated
by native orthophoto. Visual material correction only; preserve physics,
all CAD road paint and all unchanged external paving. No source images."""
from pathlib import Path
import struct,zlib,json,hashlib
import numpy as np
from shapely import Polygon,LineString,union_all,constrained_delaunay_triangles
from shapely.geometry.polygon import orient
import pack
project=Path(__file__).resolve().parents[1];world=project/'world';pack.out=world
e=json.load(open(project/'tools/rubik49_user_evidence.json'))
cad=json.load(open(project/'tools/rubik50_cad_evidence.json'))
mat=np.array(e['orthoGrid']['gameToEPSG5514'])
# Previous ortho comparison: coordinate origin and 8px/m display scale.
def ortho(p):return (np.array(p)-[-466946,-1118830])*[8,-8]
def game(p):return (np.array(p)/[8,-8]+[-466946,-1118830]-mat[2])@np.linalg.inv(mat[:2])
def cad_poly(i):return Polygon(ortho(cad['polygons'][i]['ring']),[ortho(r) for r in cad['polygons'][i]['holes']]).buffer(0)
left,right=cad_poly(85),cad_poly(142)
# In the corridor after both branch merge crossings (y=780 onward),
# polygon 142's east-most intersection is the outer carriageway edge,
# polygon 85's west-most is its opposite outer edge below y=841.
# Above the beginning of 85, restrict the correction to the east half
# (interior x=730), leaving the west crossing and refuge untouched.
def bounds_at(pg,y):
 q=pg.intersection(LineString([(580,y),(1000,y)]))
 assert not q.is_empty,(y,pg.bounds)
 return q.bounds[0],q.bounds[2]
ys=list(range(780,1061,2))
r=[];l=[]
for y in ys:
 x1,x2=bounds_at(right,y)
 r.append([x2+1.,y])
 x=730 if y<842 else bounds_at(left,y)[0]-1.
 l.append([x,y])
mask=Polygon(game(l+r[::-1])).buffer(0)
assert mask.is_valid and mask.area>100
def load(name):
 b=(world/(name+'.fm')).read_bytes();raw=zlib.decompress(b[8:]);q=0;out=[]
 for i in range(struct.unpack_from('<I',b,4)[0]):
  fields=[]
  for j in range(6):
   size=struct.unpack_from('<I',raw,q)[0];q+=4;fields.append(raw[q:q+size]);q+=size
  p=np.frombuffer(fields[0],'<f4').reshape(-1,3)
  n=np.frombuffer(fields[1],'<f4').reshape(-1,3)
  c=np.frombuffer(fields[2],'u1').reshape(-1,4)[:,:3].astype(float)/255.
  c=np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
  uv=np.frombuffer(fields[3],'<f4').reshape(-1,2)
  idx=np.frombuffer(fields[4],'<i4').reshape(-1,3)[:,::-1]
  out.append((p,n,c,uv,idx,fields[5]))
 assert q==len(raw)
 return out
def polys(g):
 if g.geom_type=='Polygon':
  if g.area>1e-8:yield g
 elif hasattr(g,'geoms'):
  for q in g.geoms:yield from polys(q)
def triangles(g):
 for p in polys(g):
  for q in constrained_delaunay_triangles(p).geoms:
   if q.area>1e-9:yield np.asarray(orient(q,sign=-1).exterior.coords[:3])
def xy(t):return t[:,:3][:,[0,2]]
groups=load('rubik49_surface')
domain0=union_all([Polygon(xy(groups[0][0][i])) for i in groups[0][4] if Polygon(xy(groups[0][0][i])).area>1e-9])
converted=[];saved=[groups[0]];stats=[]
for group,(p,n,c,uv,ix,tex) in enumerate(groups[1:],1):
 offset={1:.06,2:.025,3:.04}[group]-.010
 attr=np.column_stack([p,n,c,uv]);old=[];area=0;clip_count=0;new_count=0;prev=0
 for i in ix:
  a=attr[i];xz=xy(a);poly=Polygon(xz)
  if poly.area<1e-9 or not poly.intersects(mask):old.append(a);continue
  cut=poly.intersection(mask)
  if cut.area<1e-9:old.append(a);continue
  clip_count+=1;area+=cut.area
  A=np.column_stack([xz[1]-xz[0],xz[2]-xz[0]])
  def interpolate(t):
   weights=(t-xz[0])@np.linalg.inv(A).T
   return a[0]+weights[:,0:1]*(a[1]-a[0])+weights[:,1:2]*(a[2]-a[0])
  for t in triangles(poly.difference(mask)):old.append(interpolate(t))
  # Remove superseded visual curb within confirmed drive corridor.
  # Use asphalt for remaining legacy pavers but avoid duplicate coplanar
  # use where asphalt already exists.
  if group<3:
   for t in triangles(cut.difference(domain0)):
    pts=interpolate(t)[:,:3];pts[:,1]-=offset
    converted.append(pts);new_count+=1
 v=np.concatenate(old)
 # Concrete curbs must read as separate neutral grey masonry, not white road paint.
 if group==3:v[:,6:9]=[.34,.33,.31]
 saved.append((v[:,:3],v[:,3:6],v[:,6:9],v[:,9:11],np.arange(len(v)),tex))
 stats.append({'group':group,'clippedTriangles':clip_count,'areaM2':area,'convertedTriangles':new_count})
assert converted
v=np.concatenate(converted)
saved.append((v,None,np.ones(3),(v[:,[0,2]]+[1110,1070])/3.,np.arange(len(v)),groups[0][5]))
pack.write('rubik52_surface.fm',saved)
report={'source':'C401.02 polygons 85 and 142, corroborated by ČÚZK native orthophoto. Only visual materials on SE approach after the crossing; 1px (0.125m) outward margin from CAD edge. No collision, markings, road shape or sidewalk width changes.', 'maskGameXZ':np.asarray(mask.exterior.coords).tolist(),'maskAreaM2':mask.area,'groups':stats,'convertedAreaM2':sum(Polygon(t[:,[0,2]]).area for t in converted),'sha256':hashlib.sha256((world/'rubik52_surface.fm').read_bytes()).hexdigest()}
(project/'tools/rubik52_surface_qa.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='maskGameXZ'},indent=2))
