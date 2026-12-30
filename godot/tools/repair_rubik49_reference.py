"""Stage 49: trace directional lanes from the user's five September/October 2025
reference views. Source photographs stay private; only interpreted vectors are used.
Existing stage 48 top, lower tunnel and railway remain intact; fill verified gaps,
replace generic visual pavement and marking geometry only in the reference region.
"""
import base64, json, struct, zlib, hashlib, math
from pathlib import Path
import numpy as np
from shapely import Polygon, Point, LineString, STRtree, union_all, constrained_delaunay_triangles
from shapely.geometry.polygon import orient
from shapely.ops import substring
from shapely.affinity import rotate
import pack
project=Path(__file__).resolve().parents[1];world=project/'world';pack.out=world
e=json.load(open(project/'tools/rubik49_user_evidence.json'));g=e['orthoGrid'];mat=np.array(g['gameToEPSG5514']);bbox=g['bbox'];user=np.array(e['userToOrthoAffine'])
def coords(p):
 p=np.asarray(p);ort=p@user[:2]+user[2];return (ort*[.25,-.25]+[bbox[0],bbox[3]]-mat[2])@np.linalg.inv(mat[:2])
def poly(points):return Polygon(coords(points)).buffer(0)
def load(name):
 data=(world/(name+'.fm')).read_bytes();r=zlib.decompress(data[8:]);q=0;out=[]
 for i in range(struct.unpack_from('<I',data,4)[0]):
  fields=[]
  for j in range(6):
   sz=struct.unpack_from('<I',r,q)[0];q+=4;fields.append(r[q:q+sz]);q+=sz
  p=np.frombuffer(fields[0],'<f4').reshape(-1,3);ix=np.frombuffer(fields[4],'<i4').reshape(-1,3);out.append(p[ix].astype(float))
 assert q==len(r);return out
def polys(geometry):
 if geometry.is_empty:return
 if geometry.geom_type=='Polygon':
  if geometry.area>1e-8:yield geometry
 elif hasattr(geometry,'geoms'):
  for part in geometry.geoms:yield from polys(part)
def triangles(geometry):
 for p in polys(geometry):
  for t in constrained_delaunay_triangles(p).geoms:
   if t.area>1e-9:yield np.asarray(orient(t,sign=-1).exterior.coords[:3])
def face(xz,ys):return np.column_stack([xz[:,0],ys,xz[:,1]])
def mesh(faces,col,tex=b'',uvscale=3.):
 p=np.concatenate(faces).astype(float);return (p,None,col,(p[:,[0,2]]+[1110,1070])/uvscale,np.arange(len(p)),tex)
html=(project.parent/'Frydek-Mistek.html').read_text();kit=json.JSONDecoder().raw_decode(html.split('const ROADKIT243=',1)[1])[0]
texture=lambda k:base64.b64decode(kit['maps'][k].split(',',1)[1]);asphalt=texture('asphalt');kerb=texture('kerb');yard=texture('yard')
bounds=poly([[0,-140],[1114,-140],[1114,760],[0,760]]).buffer(4)
tops=[];top_polys=[]
# Exact top plate, existing gap fill, and elevated approach ribbons. Lower
# roadway is 6.4 m below at the intersection; exclude it from projection.
for name in ['rubik48_plate','rubik48_infill','rubik_adjusted_decks']:
 for tris in load(name):
  for t in tris:
   p=Polygon(t[:,[0,2]])
   if p.area>1e-8 and p.intersects(bounds) and (name!='rubik_adjusted_decks' or t[:,1].mean()>-21.1):
    tops.append(t);top_polys.append(p)
tree=STRtree(top_polys);coverage=union_all(top_polys)
def interp(t,xz):
 a=t[:,[0,2]];m=np.column_stack([a[1]-a[0],a[2]-a[0]])
 w=(np.asarray(xz)-a[0])@np.linalg.inv(m).T
 return t[0,1]+w[:,0]*(t[1,1]-t[0,1])+w[:,1]*(t[2,1]-t[0,1])
# Nearest source triangle projection, with limited extrapolation. For wide missing
# sidewalks retain the closest surface level instead of stretching irregular planes.
from shapely.ops import nearest_points
def at(xz):
 pt=Point(xz);ids=tree.query(pt);ids=[i for i in ids if top_polys[i].buffer(1e-6).covers(pt)]
 if ids:return max(float(interp(tops[i],np.array([xz]))[0]) for i in ids)
 ix=tree.nearest(pt);near=np.asarray(nearest_points(top_polys[ix],pt)[0].coords[0]);y=float(interp(tops[ix],np.asarray([near]))[0])
 # A 2m extrapolation follows approach slope without absurd extrapolation
 # of tiny irregular source triangles into adjoining ground.
 t=tops[ix];grad=np.linalg.lstsq(np.column_stack([t[:,[0,2]],np.ones(3)]),t[:,1],rcond=None)[0][:2];grad=np.clip(grad,-.10,.10)
 return y+float(np.clip((xz-near)@grad,-.22,.22))
road_geoms=[poly(a['road']) for a in e['approaches'].values()]
cross_geoms=[poly(q) for x in e['crosswalks'] for q in x['quads']]
# Missing asphalt only where the actual reference explicitly shows an elevated
# carriageway or pedestrian crossing. No filling the underpass opening.
required=union_all(road_geoms+cross_geoms)
roadgap=required.difference(coverage)
roadExtra=[]
for xz in triangles(roadgap):roadExtra.append(face(xz,[at(v) for v in xz]))
# South bridge sidewalks connect to the railway bridge's actual outer edge.
# North sidewalks at ground level are only projected where existing support
# exists; do not extend the elevated slab over unrelated park or buildings.
south=e['approaches']['south'];south_pave=union_all([poly(south['outerPavingLeft']),poly(south['outerPavingRight'])])
southgap=south_pave.difference(coverage.union(roadgap));sideExtra=[]
for xz in triangles(southgap):sideExtra.append(face(xz,[at(v) for v in xz]))
for t in roadExtra+sideExtra:
 tops.append(t);top_polys.append(Polygon(t[:,[0,2]]))
tree=STRtree(top_polys);upper=union_all(top_polys)
# Preserve source triangle height precisely; avoid overlays detached from road.
def project_geom(geom,offset):
 p=geom.intersection(upper);out=[]
 for i in tree.query(p,predicate='intersects'):
  q=p.intersection(top_polys[i])
  # Resolve overlapping ribbons by actual top elevation, then stable source
  # order at identical level. This removes double paint/shadow seams.
  if q.area<1e-8:continue
  for j in tree.query(q,predicate='intersects'):
   if i==j:continue
   common=q.intersection(top_polys[j])
   if common.area<1e-8:continue
   pt=np.asarray([common.representative_point().coords[0]])
   delta=float(interp(tops[j],pt)[0]-interp(tops[i],pt)[0])
   if delta>.008 or (abs(delta)<=.008 and j<i):q=q.difference(common)
   if q.area<1e-8:break
  for c in triangles(q):out.append(face(c,interp(tops[i],c)+offset))
 return out
# Only new measured shoulder infill becomes physical support. All paint is visual.
pack.write('rubik49_extra_top.fm',[mesh(roadExtra,np.ones(3),asphalt),mesh(sideExtra,[.8,.78,.72],kerb,1.2)])
# Overlay actual asphalt boundaries and material-coded paving. Existing stage48
# paving meshes are no longer displayed; original physical top remains.
brick=union_all([poly(x['points']) for x in e['paving'] if x['surface']=='brick'])
concrete=union_all([poly(x['points']) for x in e['paving'] if x['surface']=='concrete'])
cobbles=union_all([poly(a[k]) for a in e['approaches'].values() for k in ['outerPavingLeft','outerPavingRight']])
road=union_all(road_geoms).difference(brick.union(concrete))
cobbles=cobbles.difference(road.union(brick).union(concrete))
rfaces=project_geom(road,.010);cfaces=project_geom(concrete,.12);bfaces=project_geom(brick,.06);wfaces=project_geom(cobbles,.025)
# Concrete cap edge/curb is a narrow physically legible visual band instead of
# huge grey squares. Preserve safe road collisions from previous verified base.
curb=union_all([p.boundary.buffer(.095,cap_style='flat',join_style='round') for p in [brick,cobbles]])
curbfaces=project_geom(curb,.040)
# The island itself is a raised walkable platform, not an asphalt marking.
# Fit a local smooth plane to source support and lift the cap just above the
# original surface; the two discrete islands do not share a fictional flat Y.
islandwalls=[];island_support=[];island_planes=[]
for geom in polys(concrete):
 sampled=project_geom(geom,.12)
 pp=np.concatenate(sampled);A=np.column_stack([pp[:,[0,2]],np.ones(len(pp))]);coef=np.linalg.lstsq(A,pp[:,1],rcond=None)[0]
 base_residual=pp[:,1]-.12-A@coef
 coef[2]+=max(.0,float(base_residual.max())+.021)
 island_planes.append((geom,coef))
 for xz in triangles(geom):island_support.append(face(xz,np.column_stack([xz,np.ones(len(xz))])@coef))
 ring=np.asarray(geom.exterior.coords)
 for a,b in zip(ring,ring[1:]):
  ya,yb=at(a),at(b);A=np.array([a[0],ya,a[1]]);B=np.array([b[0],yb,b[1]])
  C=np.array([b[0],np.r_[b,1.]@coef,b[1]]);D=np.array([a[0],np.r_[a,1.]@coef,a[1]])
  islandwalls.extend([np.array([A,B,C]),np.array([A,C,D])])
def island_y(xz):
 pt=Point(xz);matches=[(p,c) for p,c in island_planes if p.buffer(.02).covers(pt)]
 if not matches:matches=[min(island_planes,key=lambda q:q[0].distance(pt))]
 return float(np.r_[xz,1.]@matches[0][1])
cfaces=island_support
pack.write('rubik49_islands.fm',[mesh(cfaces,[.78,.71,.59]),mesh(islandwalls,[.52,.50,.44])])
tactile=union_all([LineString(coords(x['p'])).buffer(x['widthM']/2,cap_style='flat',join_style='round') for x in e['tactilePaths']]).intersection(concrete)
tactileFaces=[]
for xz in triangles(tactile):tactileFaces.append(face(xz,[island_y(v)+.008 for v in xz]))
pack.write('rubik49_tactile.fm',[mesh(tactileFaces,[.91,.89,.76])])
pack.write('rubik49_surface.fm',[mesh(rfaces,np.ones(3),asphalt),mesh(bfaces,[.68,.37,.31],kerb,.45),mesh(wfaces,[.73,.72,.68],kerb,.40),mesh(curbfaces,[.77,.75,.70])])
mark=[]
# Zebra bars follow the precise screenshot alignment (10 crossings, 12 bands).
for cr in e['crosswalks']:
 for quad in cr['quads']:
  a1,b1,c1,d1=coords(quad);width=(np.linalg.norm(b1-a1)+np.linalg.norm(c1-d1))/2;count=max(3,round(width/.78))
  for i in range(count):
   t0=(i+.13)/count;t1=(i+.81)/count
   mark.append(Polygon([a1+(b1-a1)*t0,a1+(b1-a1)*t1,d1+(c1-d1)*t1,d1+(c1-d1)*t0]))
for h in e['hatches']:
 p=poly(h['pts']);center=p.centroid;ang=h['angle'];rb=rotate(p,-ang,origin=center);minx,minz,maxx,maxz=rb.bounds
 for z in np.arange(minz,maxz,.72):
  strip=Polygon([(minx-1,z),(maxx+1,z),(maxx+1,z+.21),(minx-1,z+.21)])
  mark.append(rotate(strip,ang,origin=center).intersection(p))
 mark.append(p.boundary.buffer(.085,cap_style='flat').intersection(p))
for l in e['lines']:
 path=LineString(coords(l['p']));w=l['w']/2.
 if 'dash' in l:
  a1,b1=l['dash']
  for s in np.arange(0,path.length,a1+b1):mark.append(substring(path,s,min(s+a1,path.length)).buffer(w,cap_style='flat'))
 else:mark.append(path.buffer(w,cap_style='flat',join_style='round'))
def arrow(a,b,kind):
 d=b-a;length=np.linalg.norm(d);d/=length;n=np.array([d[1],-d[0]]) # driver's left in the game's XZ plane
 # invariant sign check: facing north (-Z), driver's left -X
 if kind=='straight':
  tip=b;back=b-d*.95
  return Polygon([a-n*.13,a+n*.13,back+n*.13,back+n*.42,tip,back-n*.42,back-n*.13])
 # Turn arrow stem with recognisable angular hook; no real road design claim.
 side=n if kind=='left' else -n;end=b-d*.5+side*.8;elbow=b-d*.5
 stem=LineString([a,elbow-d*.35,elbow,end]).buffer(.14,cap_style='flat',join_style='round')
 tri=Polygon([end+side*.42,end-side*.37+d*.41,end-side*.37-d*.41])
 return stem.union(tri)
arrowCoverage=[]
for ar in e['arrows']:
 a,b=coords([ar['base'],ar['tip']]);shape=arrow(a,b,ar['type'])
 ratio=shape.intersection(upper).area/max(shape.area,1e-8);arrowCoverage.append([ar['id'],ratio]);
 if ratio>.55:mark.append(shape)
markgeom=union_all(mark)
paint=project_geom(markgeom.difference(concrete.buffer(-.05)),.030)
pack.write('rubik49_paint.fm',[mesh(paint,[.88,.88,.84])])
# Continuous guardrails following actual outer edges on the railway bridge.
# Fine pickets rather than the older widely spaced two-bar strips.
guard=[]
def bar(a,b,width,height):
 a=np.asarray(a);b=np.asarray(b);delta=b[[0,2]]-a[[0,2]]
 if np.linalg.norm(delta)<1e-6:side=np.array([width/2,0,0]);other=np.array([0,0,height/2])
 else:
  delta=delta/np.linalg.norm(delta);side=np.array([-delta[1],0,delta[0]])*width/2;other=np.array([0,height/2,0])
 corners=[a-side-other,a+side-other,a+side+other,a-side+other,b-side-other,b+side-other,b+side+other,b-side+other]
 for f in [(0,1,2,3),(4,7,6,5),(0,4,5,1),(3,2,6,7),(0,3,7,4),(1,5,6,2)]:
  guard.extend([np.array([corners[j] for j in (f[0],f[1],f[2])]),np.array([corners[j] for j in (f[0],f[2],f[3])])])
edges=[coords([[435,471],[461,494],[472,548],[484,634]]),coords([[613,434],[612,487],[620,535],[628,634]])]
for edge in edges:
 path=LineString(edge)
 for level in [.18,1.04]:
  for a,b in zip(edge,edge[1:]):bar([a[0],at(a)+level,a[1]],[b[0],at(b)+level,b[1]],.07,.07)
 for s in np.linspace(0,path.length,math.ceil(path.length/.20)+1):
  x,z=path.interpolate(s).coords[0];y=at(np.array([x,z]));bar([x,y+.16,z],[x,y+1.04,z],.033,.033)
 for s in np.linspace(0,path.length,math.ceil(path.length/1.8)+1):
  x,z=path.interpolate(s).coords[0];y=at(np.array([x,z]));bar([x,y+.02,z],[x,y+1.10,z],.085,.085)
bridgeguard=guard.copy();guard=[]
for path_u in e['islandRails']:
 edge=coords(path_u);path=LineString(edge)
 for level in [.32,.66,1.05]:
  for a,b in zip(edge,edge[1:]):bar([a[0],island_y(a)+level,a[1]],[b[0],island_y(b)+level,b[1]],.055,.055)
 for s in np.linspace(0,path.length,max(2,math.ceil(path.length/1.1)+1)):
  x,z=path.interpolate(s).coords[0];y=island_y(np.array([x,z]));bar([x,y,z],[x,y+1.09,z],.085,.085)
pack.write('rubik49_guardrail.fm',[mesh(bridgeguard,[.07,.095,.13]),mesh(guard,[.12,.24,.52])])
near_islands=concrete.buffer(.72)
def replace_old(t,kerb_face=False):
 p=t[:,[0,2]].mean(0)
 if not near_islands.covers(Point(p)):return False
 return float(t[:,1].max() if kerb_face else t[:,1].min())>at(p)-.38
data=(world/'rubik_structures.fm').read_bytes();raw=zlib.decompress(data[8:]);q=0;parts=[];removed={}
for i in range(struct.unpack_from('<I',data,4)[0]):
 fields=[]
 for j in range(6):
  sz=struct.unpack_from('<I',raw,q)[0];q+=4;fields.append(raw[q:q+sz]);q+=sz
 if i in (9,15,16):
  pos=np.frombuffer(fields[0],'<f4').reshape(-1,3);ix=np.frombuffer(fields[4],'<i4').reshape(-1,3)
  keep=np.array([not replace_old(t,i==15) for t in pos[ix]],bool)
  removed[str(i)]=int((~keep).sum());assert keep.any()
  fields[4]=ix[keep].tobytes()
 parts.append(fields)
out=b''.join(struct.pack('<I',len(f))+f for part in parts for f in part)
(world/'rubik49_structures.fm').write_bytes(struct.pack('<II',len(out),len(parts))+zlib.compress(out,4))
# Use exact capture group order of stage 31 collision buffer. Retain all
# non-island collisions, including lower original walls and entire slab.
counts={x['captureId']:x['faces'] for x in json.load(open(project/'tools/rubik_legacy_qa.json'))['groups']}
solid=[23,25,26,27,28,32,34,35,37,39,40,41]
oldfaces=np.frombuffer((world/'rubik_structure_collision.fm').read_bytes(),'<f4').reshape(-1,3,3)
off=0;kept=[];collision_removed=0
for id in solid:
 t=oldfaces[off:off+counts[id]];off+=len(t)
 if id in (32,40,41):
  keep=np.array([not replace_old(a,id==40) for a in t],bool);collision_removed+=int((~keep).sum());t=t[keep]
 kept.append(t)
assert off==len(oldfaces)
(world/'rubik49_structure_collision.fm').write_bytes(np.concatenate(kept).astype('<f4').tobytes())
# Preserve all original lane heights; semantic cross-section geometry fixture
# for independent physical raycasts and actual directed tests.
profiles={}
for key,profile in e['laneProfiles'].items():
 y=profile.get('y',profile.get('fourAtY'));x=coords([[x,y] for x in profile['westToEast']]);profiles[key]={'points':[[p[0],at(p),p[1]] for p in x],'widthsM':np.linalg.norm(np.diff(x,axis=0),axis=1).tolist(),'labels':profile['labels']}
# Reference polyline fixtures, separate inbound and outbound, and all four north
# directional lanes. They are geometry/visual checks, not new NPC routing.
lane_samples={
'south_opposing':[[517,420],[522,460],[529,510],[537,550],[545,590],[548,625]],
'south_straight':[[581,625],[582,590],[581,550],[580,510],[572,465],[566,416]],
'south_left':[[563,584],[559,552],[551,510],[548,460],[543,415]],
'north_right':[[429,20],[430,42],[428,66],[419,91],[398,112]],
'north_straight':[[462,20],[466,55],[470,83],[474,113],[486,141]],
'north_left':[[484,20],[488,52],[492,83],[497,113],[499,140]],
'north_opposing':[[530,137],[526,106],[519,71],[517,43],[516,20]],
}
lanes={}
for name,pts in lane_samples.items():
 p=coords(pts);lanes[name]=[[x,at(np.array([x,z])),z] for x,z in p]
island_walks={}
for path in e['tactilePaths']:
 points=coords(path['p']);island_walks[path['id']]=[[p[0],island_y(p),p[1]] for p in points]
rail_probes=[]
for px in [e['islandRails'][0],e['islandRails'][4]]:
 line=LineString(coords(px));p=np.asarray(line.interpolate(line.length*.49).coords[0]);island,c=min(island_planes,key=lambda a:a[0].distance(Point(p)))
 toward=np.asarray(island.centroid.coords[0])-p;toward/=np.linalg.norm(toward)
 start=p+toward*1.25;end=p-toward*1.25;y=island_y(p)
 rail_probes.append({'from':[start[0],y+.55,start[1]],'to':[end[0],y+.55,end[1]],'walkStart':[start[0],island_y(start),start[1]]})
signals=[]
for spec in e['signals']:
 p,direction=coords([spec['p'],spec['face']]);forward=direction-p;forward/=np.linalg.norm(forward)
 y=island_y(p) if concrete.covers(Point(p)) else at(p)+(.06 if brick.covers(Point(p)) else 0.)
 signals.append({'id':spec['id'],'position':[p[0],y,p[1]],'facing':[forward[0],forward[1]],'group':spec['group']})
report={'railProbes':rail_probes,'signals':signals,'islandWalks':island_walks,'schema':1,'photoToOrthoRMSM':e['rmsOrthoPixel']*.25,'crossings':len(e['crosswalks']),'crossingBands':sum(len(x['quads']) for x in e['crosswalks']),'directionArrows':sum(r>.55 for _,r in arrowCoverage),'directionArrowsTraced':len(e['arrows']),'arrowCoverage':arrowCoverage,'hatches':len(e['hatches']),'lineCount':len(e['lines']),
'roadGapM2':roadgap.area,'sidewalkGapM2':southgap.area,'extraTopFaces':len(roadExtra)+len(sideExtra),'paintFaces':len(paint),'surfaceFaces':len(rfaces)+len(bfaces)+len(wfaces)+len(curbfaces),'railFaces':len(guard)+len(bridgeguard),'raisedIslandFaces':len(cfaces)+len(islandwalls),'raisedIslandM2':concrete.area,'supersededIslandVisualFaces':removed,'supersededIslandCollisionFaces':collision_removed,'tactileFaces':len(tactileFaces),'laneProfiles':profiles,'laneSamples':lanes,
'assetsSHA256':{k:hashlib.sha256((world/(k+'.fm')).read_bytes()).hexdigest() for k in ['rubik49_extra_top','rubik49_surface','rubik49_paint','rubik49_guardrail','rubik49_islands','rubik49_tactile','rubik49_structures','rubik49_structure_collision']}}
(project/'tools/rubik49_qa.json').write_text(json.dumps(report,indent=2)+'\n')
print({k:v for k,v in report.items() if k not in ['laneProfiles','laneSamples','assetsSHA256','arrowCoverage']})
print('arrow surface coverage',[(n,round(r,3)) for n,r in arrowCoverage])
