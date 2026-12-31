"""Generate exact legal/roof measured shell of Na Štěpnici1265.
7 2024 DMP planes in 3 connected surveyed-footprint volumes, unknown facade
neutral. Preserve existing legacy block and exact previous shell 2138; only
replace remaining verified map owner. No raw photos/interiors."""
import argparse,pathlib,json,sys,hashlib,struct,zlib,io,collections
import numpy as np
from PIL import Image
from shapely import Polygon, Point, LineString, STRtree, constrained_delaunay_triangles, union_all,set_precision
from shapely.ops import polygonize
from shapely.geometry.polygon import orient
from scipy.ndimage import gaussian_filter
from pyproj import Transformer
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--project',type=pathlib.Path,required=True);ap.add_argument('--fm-data',type=pathlib.Path,required=True);ap.add_argument('--evidence',type=pathlib.Path,required=True);ap.add_argument('--output',type=pathlib.Path,required=True);ap.add_argument('--install',action='store_true');a=ap.parse_args();p=a.project;w=p/'world';out=a.output;out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(p/'tools'));import pack
pack.out=out
sha=lambda v:hashlib.sha256(v).hexdigest()
r=json.loads(a.evidence.read_text());id=r['mapId'];assert id=='BU.29274926'
src=json.loads(json.loads((a.fm_data/'world.js').read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]))
polys={t[0]:Polygon(t[2][0],t[2][1:]).buffer(0) for t in src['buildings']};ids=list(polys);tree=STRtree(list(polys.values()))
legal=Polygon(r['legalRingGameAbsolute']);old=polys[id];iou=legal.intersection(old).area/legal.union(old).area;assert iou>.999
others=[(ids[i],legal.intersection(polys[ids[i]]).area) for i in tree.query(legal) if ids[i]!=id and legal.intersection(polys[ids[i]]).area>1e-4];assert not others,others
block,owners=next((k,rs) for k,rs in json.loads((w/'blocks.fm').read_text()) if id in rs)
assert block=='block_9_10' and set(owners)=={id,'BU.29275440'}
meta=json.loads((w/'zamecke_measured_shells.fm').read_text());mats=json.loads((w/'zamecke_measured_shells_pbr.fm').read_text())
prior=meta['blocks'][block];assert prior['id']=='BU.29275440' and prior['retainedTriangles']==43 and 'completeBlockRows' not in prior
assert block not in json.loads((w/'block_owners.fm').read_text()) and sha((w/(block+'.fm')).read_bytes())==prior['afterBlockSHA256']
bb=(w/(block+'.fm')).read_bytes();size,parts=struct.unpack_from('<II',bb);assert parts==1
payload=zlib.decompress(bb[8:]);cur=0;fields=[]
for _ in range(6):
 n=struct.unpack_from('<I',payload,cur)[0];cur+=4;fields.append(payload[cur:cur+n]);cur+=n
assert cur==size
v=np.frombuffer(fields[0],'<f4').reshape(-1,3);ix=np.frombuffer(fields[4],'<i4').reshape(-1,3)
assert len(ix)==43 and sha(v[ix.reshape(-1)].tobytes())==prior['retainedSHA256']
assert all(old.buffer(.002).covers(Point(*v[j,[0,2]]+[1110,1070])) for j in np.unique(ix))
# exact coordinate transform from legal EPSG to game's absolute coordinates
center=np.asarray(r['centerEPSG5514']);B=np.asarray(r['basisUV']);offset=np.asarray(r['mapRegistrationOffsetM']);trans=Transformer.from_crs(5514,4326,always_xy=True)
lon_min,lat_min,lon_max,lat_max=src['bounds']
def game_uv(q):
 z=np.asarray(q);epsg=z@B.T+center;lon,lat=trans.transform(*epsg.T)
 return np.column_stack([(lon-lon_min)/(lon_max-lon_min)*src['width'],(lat_max-lat)/(lat_max-lat_min)*src['depth']])+offset
# Noded shared edges; same-volume roof planes are the same height on shared
# seams. Build one closed shell, not three overlapping boxed structures.
orig=[(x,Polygon(x['ringUV'])) for x in r['regions']]
# Canonicalize source vertices once and explicitly split every shared edge
# at all incident vertices, rather than polygonizing tiny precision slivers.
# Source partition union is exact within source numeric tolerance.
vertices=[]
for _,p0 in orig:
 for q in list(p0.exterior.coords)[:-1]:
  k=tuple(np.round(q,6))
  if k not in vertices:vertices.append(k)
def canon(q):return tuple(np.round(q,6))
regions=[]
for reg,p0 in orig:
 raw=[canon(q) for q in list(orient(p0,sign=1.).exterior.coords)[:-1]];ring=[]
 for a0,b0 in zip(raw,raw[1:]+raw[:1]):
  aa=np.array(a0);bb=np.array(b0);d=bb-aa;L=np.linalg.norm(d)
  if L<1e-6:continue
  candidates=[]
  for k in vertices:
   pt=np.array(k);t=np.dot(pt-aa,d)/(L*L)
   if 1e-5<t<1-1e-5 and np.linalg.norm(pt-(aa+t*d))<2e-5:candidates.append((t,k))
  ring.append(a0)
  for _,q in sorted(candidates):
   if q!=ring[-1]:ring.append(q)
 poly=Polygon(ring);assert poly.is_valid,(reg['volume'],reg['planeIndex'],ring)
 regions.append((reg,orient(poly,sign=1.)))
locallegal=union_all([q for _,q in orig])
assert union_all([q for _,q in regions]).symmetric_difference(locallegal).area<.001
edge_owners=collections.defaultdict(list)
for i,(reg,poly) in enumerate(regions):
 ring=list(poly.exterior.coords)
 for aa,bb0 in zip(ring,ring[1:]):edge_owners[tuple(sorted([canon(aa),canon(bb0)]))].append(i)
assert max(map(len,edge_owners.values()))<=2
# One common nodal height for shared same-volume roof seams, avoiding
# float32 hairline cracks between independently fit plane cells.
def key(q):return canon(q)
def plane(reg,q):return float(np.dot(np.r_[q,1.],reg['planeBpvUV'])+r['bpvToGameYOffsetM'])
node_candidates=collections.defaultdict(list)
for reg,poly in regions:
 for q in list(poly.exterior.coords)[:-1]:node_candidates[(reg['volume'],key(q))].append(plane(reg,q))
nodes={}
for k,vs in node_candidates.items():
 assert max(vs)-min(vs)<.0005,(k,vs)
 nodes[k]=float(np.mean(vs))
node_levels=collections.defaultdict(list)
for (volume,q),y in nodes.items():node_levels[q].append(y)
def roof(reg,q):return nodes.get((reg['volume'],key(q)),plane(reg,q))
datum=r['actualGameGround'];anchor=np.array(datum['centerGameXYZ']);base_y=float(datum['minGroundY'])-.45
# Every roof vertex has a corresponding source runtime terrain sample,
# mapped nearest by exact XZ. The user wants physically safe foundations.
groundrows=np.array(datum['rows']);allclear=[]
for reg,poly in regions:
 for q in poly.exterior.coords[:-1]:
  loc=game_uv(np.asarray(q).reshape(1,2))[0];k=np.argmin(np.linalg.norm(groundrows[:,:2]-loc,axis=1));distance=np.linalg.norm(groundrows[k,:2]-loc)
  assert distance<.05,(distance,loc);allclear.append(roof(reg,q)-groundrows[k,2])
print('ground clearance',min(allclear),'base',base_y,'regions',len(regions))
assert min(allclear)>1.5
def xyz(q,y):
 g=game_uv(np.asarray(q).reshape(1,2))[0];return np.array([g[0]-1110,y,g[1]-1070])-anchor
parts=collections.defaultdict(list);uvs=collections.defaultdict(list)
def emit(kind,pts,uvcoords):
 pts=np.asarray(pts);assert pts.shape==(3,3) and np.linalg.norm(np.cross(pts[1]-pts[0],pts[2]-pts[0]))>1e-9
 parts[kind].extend(pts.tolist());uvs[kind].extend(np.asarray(uvcoords).tolist())
# Roof and bottom constrained triangulations preserve every region boundary.
for reg,poly in regions:
 area=0.
 for tr in constrained_delaunay_triangles(poly).geoms:
  q=list(orient(tr,sign=-1.).exterior.coords)[:3];area+=tr.area
  kind='roof_'+('connector' if reg['volume']=='connector' else 'dark')
  emit(kind,[xyz(pt,roof(reg,pt)) for pt in q],q)
  qq=q[::-1];emit('wall_neutral',[xyz(pt,base_y) for pt in qq],qq)
 assert abs(area-poly.area)<.001
def wall(aa,bb0,lowA,lowB,topA,topB):
 aa=np.array(aa);bb0=np.array(bb0);d=bb0-aa;L=np.linalg.norm(d)
 if L<1e-5:return
 assert topA-lowA>1e-5 and topB-lowB>1e-5,(aa,bb0,lowA,lowB,topA,topB)
 left=sorted(set([lowA,topA]+[x for x in node_levels[key(aa)] if lowA+1e-6<x<topA-1e-6]))
 right=sorted(set([lowB,topB]+[x for x in node_levels[key(bb0)] if lowB+1e-6<x<topB-1e-6]),reverse=True)
 p2=Polygon([(0,y) for y in left]+[(L,y) for y in right]);assert p2.is_valid
 for tr in constrained_delaunay_triangles(p2).geoms:
  q=list(orient(tr,sign=-1.).exterior.coords)[:3];emit('wall_neutral',[xyz(aa+d*(x/L),y) for x,y in q],[(x,y-base_y) for x,y in q])
outer_faces=step_faces=0
for i,(reg,poly) in enumerate(regions):
 ring=list(poly.exterior.coords)
 for aa,bb0 in zip(ring,ring[1:]):
  aa=np.array(aa);bb0=np.array(bb0);d=bb0-aa;mid=(aa+bb0)/2;L=np.linalg.norm(d)
  if L<1e-5:continue
  tA,tB=roof(reg,aa),roof(reg,bb0)
  own=edge_owners[tuple(sorted([canon(aa),canon(bb0)]))]
  if len(own)==1:
   assert locallegal.boundary.distance(Point(*mid))<.0002,(aa,bb0,locallegal.boundary.distance(Point(*mid)))
   wall(aa,bb0,base_y,base_y,tA,tB);outer_faces+=1
  else:
   assert len(own)==2 and i in own
   other=regions[own[1] if own[0]==i else own[0]][0]
   if other['volume']==reg['volume']:continue
   lA,lB=roof(other,aa),roof(other,bb0)
   if (tA+tB)<(lA+lB):continue
   wall(aa,bb0,lA,lB,tA,tB);step_faces+=1
edges=collections.Counter()
for pts in parts.values():
 q=np.asarray(pts,dtype='<f4').reshape(-1,3,3)
 for t in q:
  v=[tuple(np.round(a.astype('f8'),5)) for a in t]
  for x,y in zip(v,v[1:]+v[:1]):edges[tuple(sorted([x,y]))]+=1
bad=[(edge,count) for edge,count in edges.items() if count!=2]
print('edge audit',len(edges),'bad',len(bad),bad[:12],'outer',outer_faces,'step',step_faces)
assert not bad
# Uniform neutral mineral textures; no windows or invented facade data. Roof
# colors approximate from official ortho dark roofs/light connector.
def neutral_texture(seed):
 rng=np.random.default_rng(seed);v0=rng.normal(size=(128,128));broad=gaussian_filter(v0,3.,mode='wrap');n=np.clip(np.rint(232+3.*v0+13.*broad),216,246).astype('u1')
 b=io.BytesIO();Image.fromarray(np.repeat(n[:,:,None],3,axis=2),'RGB').save(b,format='PNG');return b.getvalue()
roof_tex=neutral_texture(19);wall_tex=neutral_texture(33)
colors={'roof_dark':[.24,.26,.27],'roof_connector':[.49,.46,.40],'wall_neutral':[.58,.56,.52]}
order=list(colors);packed=[];pbr={};surface_tri=[]
for k in order:
 assert parts[k];vv=np.asarray(parts[k]);tex=roof_tex if k.startswith('roof') else wall_tex
 packed.append((vv,None,colors[k],np.asarray(uvs[k])*.8,np.arange(len(vv)),tex))
 pbr[str(len(packed)-1)]={'inlineSHA256':sha(tex),'roughness':.90 if k.startswith('roof') else .96,'metallic':0};surface_tri.append(len(vv)//3)
meshid='measured_'+id;pack.write(meshid+'.fm',packed)
probes=[]
for reg,poly in regions:
 pt=np.array(poly.representative_point().coords[0]);probes.append({'tier':reg['volume']+str(reg['planeIndex']),'xz':(game_uv(pt.reshape(1,2))[0]-[1110,1070]).tolist(),'roofY':plane(reg,pt)})
# Choose clear outward wall probe in existing public terrain, avoid adjacent
# legal owners. No path access/inferred entrances.
best=None
for a0,b0 in zip(list(legal.exterior.coords),list(legal.exterior.coords)[1:]):
 a0=np.array(a0);b0=np.array(b0);d=b0-a0;L=np.linalg.norm(d)
 if L<2:continue
 q=(a0+b0)/2;n=np.array([-d[1],d[0]])/L
 if legal.contains(Point(*(q+n*.2))):n=-n
 start=q+n*1.6;end=q-n*.5;line=LineString([start,q+n*.05]).buffer(.18)
 if any(ids[i]!=id and polys[ids[i]].intersects(line) for i in tree.query(line)):continue
 if best is None or L>best[0]:best=(L,start,end)
assert best
_,start,end=best
row={'id':id,'mesh':meshid,'block':block,'label':'Na Štěpnici 1265 – měřená sedlová/valbová střecha a půdorys, fasáda nedoložena','status':'MEASURED_ROOF_AND_FOOTPRINT_ONLY_FACADE_PENDING','anchor':anchor.tolist(),'removedTriangles':len(ix),'retainedTriangles':0,'beforeBlockSHA256':prior['afterBlockSHA256'],'afterBlockSHA256':prior['afterBlockSHA256'],'meshSHA256':sha((out/(meshid+'.fm')).read_bytes()),'surfaceNames':order,'surfaceTriangles':surface_tri,'roofProbes':probes,'wallProbeXZ':[(start-[1110,1070]).tolist(),(end-[1110,1070]).tolist()],'legalIoU':iou,'ruianSO':r['ruianSO'],'fits':r['fits'],'baseY':base_y,'foundationSampleCount':len(groundrows),'minimumFoundationBurialM':float(datum['minGroundY'])-base_y,'minimumRoofTerrainClearanceM':min(allclear),'closedEdgeCount':len(edges),'facadeStatus':'Unverified. Broad neutral walls; roof darkness/light connector approximate 2024 ortho only; no invented windows, doors or interior.'}
(out/'row.json').write_text(json.dumps(row,ensure_ascii=False,indent=2));(out/'pbr.json').write_text(json.dumps(pbr,separators=(',',':')))
if a.install:
 assert not (w/(meshid+'.fm')).exists() and meshid not in mats['models']
 (w/(meshid+'.fm')).write_bytes((out/(meshid+'.fm')).read_bytes());prior['completeBlockRows']=[row];mats['models'][meshid]=pbr
 (w/'zamecke_measured_shells.fm').write_text(json.dumps(meta,ensure_ascii=False,separators=(',',':')))
 (w/'zamecke_measured_shells_pbr.fm').write_text(json.dumps(mats,separators=(',',':')))
 print('Install measured 1265 in complete two-owner block adapter; exact previous 2138 preserved.')
print(json.dumps(row,ensure_ascii=False,indent=2))
