"""Public M7 new-state CAD geometry and 2025 view cross-check. Replace hand
approximated markings by measured vector geometry; repair actual pedestrian
support seams and remove superseded original obstacle meshes and lamp poles.
No raw drawings or images are distributed."""
from pathlib import Path
import numpy as np,struct,zlib,json,hashlib,math,base64,io
from shapely import Polygon, Point, LineString, STRtree, union_all, constrained_delaunay_triangles, box
from shapely.geometry.polygon import orient
from shapely.ops import nearest_points
from PIL import Image,ImageDraw
import pack
project=Path(__file__).resolve().parents[1];world=project/'world';pack.out=world
e=json.load(open(project/'tools/rubik49_user_evidence.json'));cad=json.load(open(project/'tools/rubik50_cad_evidence.json'))
g=e['orthoGrid'];mat=np.array(g['gameToEPSG5514']);bbox=g['bbox'];u=np.array(e['userToOrthoAffine'])
def coords(p):ort=np.array(p)@u[:2]+u[2];return (ort*[.25,-.25]+[bbox[0],bbox[3]]-mat[2])@np.linalg.inv(mat[:2])
def poly(p):return Polygon(coords(p)).buffer(0)
def en(p):return (np.array(p)-mat[2])@np.linalg.inv(mat[:2])
def load_fields(name):
 b=(world/(name+'.fm')).read_bytes();raw=zlib.decompress(b[8:]);q=0;out=[]
 for i in range(struct.unpack_from('<I',b,4)[0]):
  fields=[]
  for j in range(6):
   sz=struct.unpack_from('<I',raw,q)[0];q+=4;fields.append(raw[q:q+sz]);q+=sz
  out.append(fields)
 assert q==len(raw);return out
def store(name,parts):
 raw=b''.join(struct.pack('<I',len(f))+f for part in parts for f in part)
 (world/(name+'.fm')).write_bytes(struct.pack('<II',len(raw),len(parts))+zlib.compress(raw,4))
def tris(fields):
 p=np.frombuffer(fields[0],'<f4').reshape(-1,3)
 ix=np.frombuffer(fields[4],'<i4').reshape(-1,3)
 return p[ix].astype(float)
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
def tess(geom,step=1.):
 if geom.is_empty:return
 b=geom.bounds
 for x in np.arange(math.floor(b[0]/step)*step,b[2],step):
  for z in np.arange(math.floor(b[1]/step)*step,b[3],step):
   yield from triangles(geom.intersection(box(x,z,x+step,z+step)))
def face(xz,ys):return np.column_stack([xz[:,0],ys,xz[:,1]])
def mesh(faces,col,tex=b'',uvscale=3.):
 p=np.concatenate(faces).astype(float);return (p,None,col,(p[:,[0,2]]+[1110,1070])/uvscale,np.arange(len(p)),tex)
html=(project.parent/'Frydek-Mistek.html').read_text();kit=json.JSONDecoder().raw_decode(html.split('const ROADKIT243=',1)[1])[0]
texture=lambda k:base64.b64decode(kit['maps'][k].split(',',1)[1]);asphalt=texture('asphalt');kerb=texture('kerb')
H=np.frombuffer(zlib.decompress((world/'region.fm').read_bytes()),'<f4').reshape(2017,2049)
def ground(p):
 x,z=np.asarray(p)+[1070,1040];j=int(x);i=int(z);u=x-j;v=z-i
 return float((1-v)*((1-u)*H[i,j]+u*H[i,j+1])+v*((1-u)*H[i+1,j]+u*H[i+1,j+1]))
slab=Polygon(cad['slab']['ringGameXZ']).buffer(0)
cadmarks=union_all([Polygon(en(m['ring']),[en(r) for r in m['holes']]).buffer(0) for m in cad['polygons']])
bounds=cadmarks.buffer(9).envelope
tops=[];top_polys=[]
for name in ['rubik48_plate','rubik48_infill','rubik49_extra_top','rubik_adjusted_decks']:
 for f in load_fields(name):
  for t in tris(f):
   p=Polygon(t[:,[0,2]])
   if p.area>1e-8 and p.intersects(bounds) and (name!='rubik_adjusted_decks' or t[:,1].mean()>-22.0):
    tops.append(t);top_polys.append(p)
tree=STRtree(top_polys);cov=union_all(top_polys);old_top_count=len(tops)
def interp(t,xz):
 a=t[:,[0,2]];m=np.column_stack([a[1]-a[0],a[2]-a[0]])
 w=(np.asarray(xz)-a[0])@np.linalg.inv(m).T
 return t[0,1]+w[:,0]*(t[1,1]-t[0,1])+w[:,1]*(t[2,1]-t[0,1])
def at(xz):
 pt=Point(xz);ids=[i for i in tree.query(pt) if top_polys[i].buffer(1e-7).covers(pt)]
 if ids:return max(float(interp(tops[i],np.array([xz]))[0]) for i in ids)
 ix=tree.nearest(pt);near=np.asarray(nearest_points(top_polys[ix],pt)[0].coords[0]);y=float(interp(tops[ix],np.asarray([near]))[0])
 t=tops[ix];grad=np.linalg.lstsq(np.column_stack([t[:,[0,2]],np.ones(3)]),t[:,1],rcond=None)[0][:2];grad=np.clip(grad,-.10,.10)
 return y+float(np.clip((xz-near)@grad,-.22,.22))
# Explicit structural footprint, not raster mask, joins every existing slab
# seam. Pedestrian access is separately supported from the actual sidewalks.
slabgap=slab.difference(cov)
paved=union_all([poly(a[k]) for a in e['approaches'].values() for k in ['outerPavingLeft','outerPavingRight']])
refuges=union_all([poly(x['points']) for x in e['paving']])
crossings=union_all([poly(q) for x in e['crosswalks'] for q in x['quads']])
# Physical support under verified crossing ends (margin for a person's feet)
# and pedestrian refuges, not a fictional bridge over arbitrary garden areas.
ped_domain=paved.union(refuges).union(crossings.buffer(.45)).buffer(0)
ped_gap=ped_domain.difference(cov.union(slabgap))
# CAD edge markings missing near actual elevated roads. A strip joined to
# existing surface fills only confirmed missing pavement, never the trench.
roadedge=[]
for p in polys(cadmarks.difference(cov.union(slabgap).union(ped_gap))):
 mid=np.asarray(p.representative_point().coords[0]);delta=at(mid)-ground(mid)
 if delta>.7 and p.distance(cov)<.25:
  piece=p.buffer(.48).difference(cov.union(slabgap).union(ped_gap))
  # A marking at a retaining wall, not free-floating terrain.
  if piece.area>1e-5:roadedge.append(piece)
edgegap=union_all(roadedge)
fill_slab=[face(c,[at(v) for v in c]) for c in tess(slabgap,.7)]
fill_ped=[]
def walk_y(p):
 near=at(p);terrain=ground(p)+.025;dist=cov.distance(Point(p))
 if slab.buffer(.08).covers(Point(p)):return near
 # On the known upper sidewalk adjacent to terrain, do not float above
 # actual uphill ground and do not descend into a trench-side void.
 if dist<.20:return max(near,terrain) if abs(near-terrain)<.4 else near
 if near-terrain>1.0 and dist<4.:return near
 if dist<2.0:
  alpha=min(1.,dist/2.);return near*(1-alpha)+terrain*alpha
 return terrain
for c in tess(ped_gap,.8):fill_ped.append(face(c,[walk_y(v) for v in c]))
fill_edge=[face(c,[at(v) for v in c]) for c in tess(edgegap,.7)]
parts=[]
if fill_slab:parts.append(mesh(fill_slab,np.ones(3),asphalt))
if fill_ped:parts.append(mesh(fill_ped,[.75,.74,.71],kerb,.45))
if fill_edge:parts.append(mesh(fill_edge,np.ones(3),asphalt))
pack.write('rubik50_top_repair.fm',parts)
for t in fill_slab+fill_ped+fill_edge:
 tops.append(t);top_polys.append(Polygon(t[:,[0,2]]))
tree=STRtree(top_polys);upper=union_all(top_polys)
# The outer SIDE walls under the bridge slab close inaccessible voids behind
# the existing retaining walls. End portals stay open at full four-lane width.
ring=np.asarray(slab.exterior.coords[:4]);sidewalls=[]
tunnel_center=np.array([518.025,303.06]);dr=np.array([38.33,-14.995]);dr/=np.linalg.norm(dr);nr=np.array([-dr[1],dr[0]])
for a,b in zip(ring,np.roll(ring,-1,axis=0)):
 vector=b-a
 if abs(vector@dr)/np.linalg.norm(vector)<.8:continue # actual end portal
 lateral=((a+b)/2-tunnel_center)@nr
 assert abs(lateral)>8.0
 # Side closure lies outside traffic, from the exact slab grade to terrain
 # or the base of the original retaining wall, whichever lies lower.
 nseg=max(1,math.ceil(np.linalg.norm(vector)/1.5))
 for j in range(nseg):
  pa=a+vector*j/nseg;pb=a+vector*(j+1)/nseg
  ya,yb=at(pa),at(pb);ga=min(ground(pa)-.05,ya-.15);gb=min(ground(pb)-.05,yb-.15)
  A=np.array([pa[0],ya-.015,pa[1]]);B=np.array([pb[0],yb-.015,pb[1]])
  C=np.array([pb[0],gb,pb[1]]);D=np.array([pa[0],ga,pa[1]])
  sidewalls.extend([np.array([A,B,C]),np.array([A,C,D])])
pack.write('rubik50_side_closure.fm',[mesh(sidewalls,[.37,.38,.36])])
# Remove entire old grey random pedestrian rail and old blue raster/zigzag
# plate rail. Keep the clean new stage49 isolated authentic rail system and
# original cut retaining rails that run along the lower corridor. Trim old grid
# curb parapet above the actual surface; preserve slab fascia below.
source=load_fields('rubik49_structures');removed={}
movement=json.load(open(project/'tools/rubik50_movement_qa.json'))
# Physically reproduced obstruction: old plate extrusion crosses N->S and
# E->S in front of the south zebra. Clip only original internal slab faces
# whose footprints intersect documented, distinct driving paths. Preserve
# external fascia, concrete islands and supporting face below the road.
drive_corridor=union_all([LineString(r['designXZ']).buffer(1.45) for r in movement['routes'] if r['level']=='upper']).difference(refuges.buffer(.25))
def in_driving_lane(t):
 return drive_corridor.covers(Point(t[:,[0,2]].mean(0)))

def convert_clipped_faces(f,clamp_upper,only_lane=False):
 p=np.frombuffer(f[0],'<f4').reshape(-1,3).astype(float);n=np.frombuffer(f[1],'<f4').reshape(-1,3).astype(float)
 rgba=np.frombuffer(f[2],'u1').reshape(-1,4)[:,:3]/255.;col=np.where(rgba<=.04045,rgba/12.92,((rgba+.055)/1.055)**2.4)
 uv=np.frombuffer(f[3],'<f4').reshape(-1,2).astype(float);ix=np.frombuffer(f[4],'<i4').reshape(-1,3)[:,::-1]
 attrs=np.column_stack([p,n,col,uv]);out=[];clipped=0
 for ids in ix:
  t=attrs[ids]
  if only_lane and not in_driving_lane(t):out.append(t);continue
  h=np.array([at(a[[0,2]])+(-.035 if only_lane else .035) for a in t]);ds=t[:,1]-h
  if np.max(ds)<=0:out.append(t);continue
  clipped+=1;res=[]
  for i in range(3):
   a=t[i];b=t[(i+1)%3];va=ds[i];vb=ds[(i+1)%3]
   if va<=0:res.append(a)
   if (va<=0)!=(vb<=0):res.append(a+(b-a)*va/(va-vb))
  for j in range(1,len(res)-1):out.append(np.array([res[0],res[j],res[j+1]]))
 a=np.concatenate(out);v,ids=np.unique(a,axis=0,return_inverse=True)
 return (v[:,:3],v[:,3:6],v[:,6:9],v[:,9:11],ids,f[5]),clipped
# Write remaining parts preserving original indices and material bytes except group15.
# Group 13 and 16 are omitted (they are the problematic user-marked rails).
parts=[]
for i,f in enumerate(source):
 if i in (13,16):removed[str(i)]=len(f[4])//12;continue
 if i in (14,15):
  meshdata,cut=convert_clipped_faces(f,True,i==14);removed['internal_fascia_clipped' if i==14 else 'curb_triangles_clipped']=cut
  pack.write('rubik50_temp_kerb.fm',[meshdata]);f=load_fields('rubik50_temp_kerb')[0];(world/'rubik50_temp_kerb.fm').unlink()
 parts.append(f)
store('rubik50_structures',parts)
# Rebuild exact original collision groups to keep visual/collision identical.
counts={x['captureId']:x['faces'] for x in json.load(open(project/'tools/rubik_legacy_qa.json'))['groups']}
solid=[23,25,26,27,28,32,34,35,37,39,40,41]
oldfaces=np.frombuffer((world/'rubik_structure_collision.fm').read_bytes(),'<f4').reshape(-1,3,3)
off=0;keep=[];removedcollision=0
for id in solid:
 t=oldfaces[off:off+counts[id]];off+=len(t)
 if id in (37,41):removedcollision+=len(t);continue
 if id==32:
  # retain cut-top rails except the already identified overlap inside the islands.
  near=refuges.buffer(.72);keepmask=[]
  for a in t:
   p=a[:,[0,2]].mean(0);keepmask.append(not (near.covers(Point(p)) and float(a[:,1].min())>at(p)-.38))
  keepmask=np.asarray(keepmask);removedcollision+=int((~keepmask).sum());t=t[keepmask]
 if id in (39,40):
  new=[]
  for a in t:
   if id==39 and not in_driving_lane(a):new.append(a);continue
   ds=a[:,1]-np.array([at(v[[0,2]])+(-.035 if id==39 else .035) for v in a]);res=[]
   if ds.max()<=0:new.append(a);continue
   removedcollision+=1
   for j in range(3):
    v,w=a[j],a[(j+1)%3];x,y=ds[j],ds[(j+1)%3]
    if x<=0:res.append(v)
    if (x<=0)!=(y<=0):res.append(v+(w-v)*x/(x-y))
   for j in range(1,len(res)-1):new.append(np.array([res[0],res[j],res[j+1]]))
  t=np.asarray(new,dtype='<f4').reshape(-1,3,3)
 keep.append(t)
assert off==len(oldfaces)
(world/'rubik50_structure_collision.fm').write_bytes(np.concatenate(keep).astype('<f4').tobytes())
# Superseded four-to-six procedural lamps whose bases overlap the actual
# carriageway. Their pooled nighttime light and visible model are both removed.
lights=np.fromfile(world/'lights.fm','<f4').reshape(-1,4);ids=[395,396,598,667,751,798]
removed_lamps=[{'index':i,'original':lights[i].tolist()} for i in ids]
np.delete(lights,ids,axis=0).astype('<f4').tofile(world/'rubik50_lights.fm')
# Actual official CAD paint projected to the top or terrain (no raw PDF texture).
def project_geom(geom,offset):
 p=geom.intersection(upper);out=[]
 for i in tree.query(p,predicate='intersects'):
  q=p.intersection(top_polys[i])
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
# Only road markings, not inside the actually raised tactile pedestrian cap.
concrete=union_all([poly(x['points']) for x in e['paving'] if x['surface']=='concrete'])
cadroad=cadmarks.difference(concrete.buffer(-.04))
paint=project_geom(cadroad,.032)
remaining=cadroad.difference(upper)
groundpaint=[];omitted=0.
for pg in polys(remaining):
 mid=np.asarray(pg.representative_point().coords[0])
 if at(mid)-ground(mid)>.9 and pg.distance(upper)<1.2:
  omitted+=pg.area;continue
 for c in tess(pg,.7):groundpaint.append(face(c,[ground(v)+.028 for v in c]))
# Retain the previous photo-traced road paint only outside the exact official
# drawing coverage (the remote parts of the ramps, already in the game).
domain=cadroad.buffer(2.6).union(slab).union(crossings).buffer(0)
retained=[]
for t in tris(load_fields('rubik49_paint')[0]):
 p=Polygon(t[:,[0,2]])
 if p.area<1e-9:continue
 for c in triangles(p.difference(domain)):
  retained.append(face(c,interp(t,c)))
pack.write('rubik50_cad_paint.fm',[mesh(paint+groundpaint+retained,[.88,.88,.84])])
# New source coverage mask suppresses generic per-ribbon bridge paint beneath
# the actual CAD markings, and is shared by the same bridge shader.
mask_domain=domain.union(union_all([Polygon(t[:,[0,2]]) for t in retained]).buffer(1.7))
mask_box=(470.,220.,630.,380.);size=640
im=Image.new('L',(size,size),0);draw=ImageDraw.Draw(im)
def pixel(xz):return tuple((np.asarray(xz)-mask_box[:2])*[size/(mask_box[2]-mask_box[0]),size/(mask_box[3]-mask_box[1])])
for p in polys(mask_domain):
 draw.polygon([pixel(v) for v in p.exterior.coords],fill=255)
 for ring in p.interiors:draw.polygon([pixel(v) for v in ring.coords],fill=0)
io0=io.BytesIO();im.save(io0,format='PNG');(world/'rubik50_mark_mask.fm').write_bytes(io0.getvalue())
# Physical sample fixture covering the four approach sidewalks, zebra ends,
# and the now continuous structural slab; every point near an edge is included.
checks=[]
walkable=ped_domain.union(slab)
# A physically continuous slab support surface 8 cm below the documented
# upper walking datum prevents stepping through isolated triangle seams while
# keeping the actual visual and higher collision surface intact. It covers
# only the real CAD slab plus the verified walks, not the open tunnel approaches.
backup=[]
for c in tess(walkable,1.0):backup.append(face(c,[at(v)-.08 for v in c]))
(world/'rubik50_safety_floor.fm').write_bytes(np.concatenate(backup).astype('<f4').tobytes())
for x in np.arange(math.floor(walkable.bounds[0]),walkable.bounds[2],.35):
 for z in np.arange(math.floor(walkable.bounds[1]),walkable.bounds[3],.35):
  pt=Point(x,z)
  if not walkable.buffer(-.04).covers(pt):continue
  v=np.array([x,z]);y=at(v)
  if concrete.covers(pt):continue # actual raised platforms separate ray fixtures
  checks.append([round(x,3),round(y,4),round(z,3)])
report={'schema':1,'cadSource':cad['sources']['procurement'],'cadPolygons':len(cad['polygons']),'cadAreaM2':cadroad.area,'slabAreaM2':slab.area,'slabGapM2':slabgap.area,'sidewalkGapM2':ped_gap.area,'laneEdgeGapM2':edgegap.area,'slabFaces':len(fill_slab),'sidewalkFaces':len(fill_ped),'edgeFaces':len(fill_edge),'sideClosureFaces':len(sidewalls),'supersededRailsAndCurb':removed,'oldCollisionFacesRemovedOrClipped':removedcollision,'removedLamps':removed_lamps,'cadProjectedFaces':len(paint),'groundPaintFaces':len(groundpaint),'outsideCADRetainedFaces':len(retained),'unsupportedMarkingAreaM2':omitted,'floorChecks':checks,'continuousBackupFaces':len(backup),'maskBox':mask_box,
'assetSHA256':{k:hashlib.sha256((world/(k+'.fm')).read_bytes()).hexdigest() for k in ['rubik50_top_repair','rubik50_side_closure','rubik50_structures','rubik50_structure_collision','rubik50_lights','rubik50_cad_paint','rubik50_mark_mask','rubik50_safety_floor']}}
(project/'tools/rubik50_cad_qa.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
print({k:v for k,v in report.items() if k not in ['floorChecks','assetSHA256','removedLamps']});print('floor sample count',len(checks))
