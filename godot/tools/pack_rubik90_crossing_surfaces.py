"""Remove only superseded visual curb/paving fragments crossing eight exact
CAD stripe groups; source asphalt is already present below each clipped area.
No physical collisions, original surface files, CAD paint or routes change."""
from pathlib import Path
import numpy as np,json,zlib,struct,hashlib
from shapely import Polygon,LineString,union_all,constrained_delaunay_triangles
from shapely.geometry.polygon import orient
P=Path(__file__).resolve().parents[1];W=P/'world'
ref=json.loads((P/'tools/rubik49_user_evidence.json').read_text());cad=json.loads((P/'tools/rubik50_cad_evidence.json').read_text());m=np.array(ref['orthoGrid']['gameToEPSG5514']);inv=np.linalg.inv(m[:2]);cads=[Polygon((np.array(p['ring'])-m[2])@inv,[(np.array(r)-m[2])@inv for r in p['holes']]).buffer(0) for p in cad['polygons']]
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
def polys(g):
 if g.geom_type=='Polygon':
  if g.area>1e-8:yield g
 elif hasattr(g,'geoms'):
  for x in g.geoms:yield from polys(x)
cross={'NW_outer':[15,16,17,18,19,28],'NE_outer':[159,160,161,162,163],'SW_inner':[50,51,52,53,54],'SW_outer':[65,66,67,68,69]}
hulls={name:union_all([cads[i] for i in ids]).convex_hull.buffer(-.10) for name,ids in cross.items()}
# User 11:04 marked paving instead of asphalt immediately before the
# NE outer zebra (same exact camera as the delivered A/B). CAD outer
# curve 45 is the true road edge; cut only its ROAD side within 5 m.
edge=[]
for z in np.arange(262.,269.51,.125):
 g=cads[45].intersection(LineString([(520,z),(550,z)]))
 if not g.is_empty:edge.append([g.bounds[2],z])
# End of curve 45 and exact near endpoint of stripe 163.
edge.extend([[539.83,269.71],[540.23,269.84],[540.08,270.32]])
hulls['NE_outer_approach_line45']=Polygon([[x-5,z] for x,z in edge]+edge[::-1]).buffer(0)
cross['NE_outer_approach_line45']=[45,163]
# Actual first stage90b A/B still shows a small triangular paver wedge
# on the asphalt approach immediately WEST of stripe163. The exact
# 2024 orthophoto and fixed camera world projection corroborate this
# polygon, safely inside the road between curve45 and zebra163.
hulls['NE_outer_transition_inside_road']=Polygon([[536.7,270.0],[539.65,269.45],[540.28,270.27],[539.20,272.98],[538.0,272.9],[536.7,270.45]]).buffer(0)
cross['NE_outer_transition_inside_road']=[45,163]
mask=union_all(list(hulls.values()))
# Verify every removed fragment lies within already existing upper asphalt
# visual mesh; no patch, texture or new geometry on the actual road.
asphalt=[]
for name,parts in [('rubik48_plate',[0]),('rubik48_infill',[0]),('rubik49_extra_top',[0]),('rubik50_top_repair',[0,2]),('rubik52_surface',[0,4]),('rubik81_deck_outer',[0])]:
 fs=fields(name)
 for p in parts:
  for t in tris(fs[p]):
   if t[:,1].mean()<-21:continue
   g=Polygon(t[:,[0,2]])
   if g.area>1e-8 and g.intersects(mask):asphalt.append(g.intersection(mask))
cover=union_all(asphalt).buffer(0)
old=fields('rubik52_surface');out=[];report=[]
for part,f in enumerate(old):
 if part not in [1,2,3]:
  out.append(f);continue
 p=np.frombuffer(f[0],'<f4').reshape(-1,3);n=np.frombuffer(f[1],'<f4').reshape(-1,3);c=np.frombuffer(f[2],np.uint8).reshape(-1,4);uv=np.frombuffer(f[3],'<f4').reshape(-1,2);ix=np.frombuffer(f[4],'<i4').reshape(-1,3)
 arr=np.column_stack([p,n,c,uv]).astype(float);keep=[];append=[];removed=0;area=0.;miss=0.;areas={k:0. for k in cross}
 for tri in ix:
  a=arr[tri];xy=a[:,[0,2]];poly=Polygon(xy)
  if poly.area<1e-9 or not poly.intersects(mask):keep.append(tri);continue
  cut=poly.intersection(mask)
  if cut.area<1e-8:keep.append(tri);continue
  removed+=1;area+=cut.area;miss+=cut.difference(cover).area
  for k,g in hulls.items():areas[k]+=cut.intersection(g).area
  M=np.column_stack([xy[1]-xy[0],xy[2]-xy[0]]);assert abs(np.linalg.det(M))>1e-9
  for sub in polys(poly.difference(mask)):
   for t in constrained_delaunay_triangles(sub).geoms:
    if t.area<1e-9:continue
    q=np.array(orient(t,sign=1 if np.linalg.det(M)>0 else -1).exterior.coords[:3])
    ww=(q-xy[0])@np.linalg.inv(M).T
    append.append(a[0]+ww[:,0:1]*(a[1]-a[0])+ww[:,1:2]*(a[2]-a[0]))
 assert miss<1e-3,miss
 if append:
  extra=np.concatenate(append);extra_n=extra[:,3:6];extra_n/=np.maximum(np.linalg.norm(extra_n,axis=1)[:,None],1e-8)
  new=[p.tobytes()+extra[:,:3].astype('<f4').tobytes(),n.tobytes()+extra_n.astype('<f4').tobytes(),c.tobytes()+np.rint(extra[:,6:10]).clip(0,255).astype('u1').tobytes(),uv.tobytes()+extra[:,10:12].astype('<f4').tobytes(),np.asarray(keep,'<i4').reshape(-1,3).tobytes()+np.arange(len(p),len(p)+len(extra),dtype='<i4').tobytes(),f[5]]
 else:new=[*f[:4],np.asarray(keep,'<i4').reshape(-1,3).tobytes(),f[5]]
 assert all(new[i].startswith(f[i]) for i in range(4)) and new[5]==f[5]
 out.append(new);report.append({'part':part,'sourceTriangles':len(ix),'retainedExactTriangles':len(keep),'splitOriginalTriangles':removed,'newClippedTriangles':len(append),'removedAreaM2':area,'outsideAsphaltM2':miss,'crossingAreasM2':areas})
raw=b''.join(struct.pack('<I',len(f))+f for q in out for f in q)
path=W/'rubik90_crossing_surface.fm';path.write_bytes(struct.pack('<II',len(raw),len(out))+zlib.compress(raw,4))
r={'source':'User screenshots 2 and 4 plus annotated screenshot at 11:04 CET (NE outer approach). Exact registered publicly documented CAD C401.02 zebra stripe polygons, hull eroded 0.10m; adjacent NE road side bounded by exact outer curve45 and stripe163, plus actual residual wedge inside road verified from registered 2024 0.125m orthophoto and fixed camera. Visual-only correction only where original existing asphalt covers every removed fragment. Original triangle arrays and textures retained byte-for-byte; only explicitly clipped face indices replaced; no actual island/collision/marking/route changes.','sourceSHA256':hashlib.sha256((W/'rubik52_surface.fm').read_bytes()).hexdigest(),'outputSHA256':hashlib.sha256(path.read_bytes()).hexdigest(),'crossingCadPolygonIds':cross,'parts':report}
(P/'tools/rubik90_crossing_surface_qa.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
