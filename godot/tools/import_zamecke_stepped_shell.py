"""Generate a closed, three-tier Hasičská 3036 working shell from measured evidence.
Reproducible source preflight; --install installs only the exact sole-owner
replacement, preserving the legacy block bytes. No raw photos or invented facade/interior.
"""
import argparse,pathlib,json,sys,hashlib,struct,zlib,io,collections
import numpy as np
from PIL import Image
from shapely import Polygon, Point, LineString, STRtree, constrained_delaunay_triangles, union_all,set_precision
from shapely.geometry.polygon import orient
from scipy.ndimage import gaussian_filter
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--project',type=pathlib.Path,required=True);ap.add_argument('--fm-data',type=pathlib.Path,required=True);ap.add_argument('--evidence',type=pathlib.Path,required=True);ap.add_argument('--output',type=pathlib.Path,required=True);ap.add_argument('--install',action='store_true')
a=ap.parse_args();p=a.project;w=p/'world';out=a.output;out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(p/'tools'));import pack
pack.out=out
sha=lambda v:hashlib.sha256(v).hexdigest()
raw=json.loads(a.evidence.read_text());r=raw['records'][0];id=r['mapId'];assert id=='BU.29276222'
src=json.loads(json.loads((a.fm_data/'world.js').read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]))
polys={t[0]:Polygon(t[2][0],t[2][1:]).buffer(0) for t in src['buildings']};ids=list(polys);tree=STRtree(list(polys.values()))
legal=set_precision(Polygon(r['ringGameAbsolute']),1e-4);old=polys[id];assert legal.intersection(old).area/legal.union(old).area>.995
assert not any(legal.intersection(polys[ids[i]]).area>1e-4 for i in tree.query(legal) if ids[i]!=id)
regions={k:orient(Polygon(v),sign=1.) for k,v in r['regionsGameAbsolute'].items()}
assert set(regions)=={'main','terrace','north'} and all(q.is_valid and not q.interiors for q in regions.values())
assert union_all(list(regions.values())).symmetric_difference(legal).area<.002
blocks=json.loads((w/'blocks.fm').read_text());block,owners=next((k,rs) for k,rs in blocks if id in rs)
assert owners==[id] and block not in json.loads((w/'block_owners.fm').read_text())
bb=(w/(block+'.fm')).read_bytes();size,parts=struct.unpack_from('<II',bb);assert parts==1
payload=zlib.decompress(bb[8:]);cur=0;fields=[]
for _ in range(6):
 n=struct.unpack_from('<I',payload,cur)[0];cur+=4;fields.append(payload[cur:cur+n]);cur+=n
assert cur==size
v=np.frombuffer(fields[0],'<f4').reshape(-1,3);ix=np.frombuffer(fields[4],'<i4').reshape(-1,3)
assert all(old.buffer(.002).covers(Point(*v[j,[0,2]]+[1110,1070])) for j in np.unique(ix))
# Actual game terrain referenced once at the official centroid. All exterior
# walls extend beneath the minimum terrain sample (closed solid, no interior).
height=np.frombuffer(zlib.decompress((w/'region.fm').read_bytes()),'<f4').reshape(2017,2049)
def ground(x,z):
 u=np.clip(x-40,0,2047.999);v0=np.clip(z-30,0,2015.999);i=int(u);j=int(v0);u-=i;v0-=j
 return float((height[j,i]*(1-u)+height[j,i+1]*u)*(1-v0)+(height[j+1,i]*(1-u)+height[j+1,i+1]*u)*v0)
center=np.array(r['centroidGameAbsolute']);gy=ground(*center);anchor=np.array([center[0]-1110,gy,center[1]-1070]);datum=r['nativeGroundDatumBpv'];aff=np.array(r['gameToUVAffine'])
def uv(q):return (np.array(q)-center)@aff[:2]+aff[2]
def roof_y(k,q):return float(np.dot(np.r_[uv(q),1.],r['fits'][k]['planeUV'])-datum+gy)
def xyz(q,y):return np.array([q[0]-1110,y,q[1]-1070])-anchor
gvals=[]
for poly in regions.values():
 ring=list(poly.exterior.coords)
 for aa,bb0 in zip(ring,ring[1:]):
  aa=np.array(aa);bb0=np.array(bb0)
  for t in np.linspace(0,1,max(2,int(np.linalg.norm(bb0-aa)*6))):gvals.append(ground(*(aa*(1-t)+bb0*t)))
base_y=min(gvals)-.45
assert min(roof_y(k,q)-ground(*q) for k,poly in regions.items() for q in poly.exterior.coords)>2.5
nodes=collections.defaultdict(list)
def key(q):return tuple(np.round(q,4))
for k,poly in regions.items():
 for q in poly.exterior.coords[:-1]:nodes[key(q)].append(roof_y(k,q))
parts=collections.defaultdict(list);uvs=collections.defaultdict(list)
def emit(kind,pts,uvcoords):
 pts=np.asarray(pts);assert pts.shape==(3,3) and np.linalg.norm(np.cross(pts[1]-pts[0],pts[2]-pts[0]))>1e-8
 parts[kind].extend(pts.tolist());uvs[kind].extend(np.asarray(uvcoords).tolist())
# Each area has exact constrained roof triangulation; bottom triangulated by
# the same partition so shared edges remain noded.
for k,poly in regions.items():
 area=0.
 for tr in constrained_delaunay_triangles(poly).geoms:
  q=list(orient(tr,sign=-1.).exterior.coords)[:3];area+=tr.area
  emit('roof_main' if k=='main' else 'roof_terrace' if k=='terrace' else 'roof_north',[xyz(pt,roof_y(k,pt)) for pt in q],[uv(pt) for pt in q])
  qq=q[::-1];emit('wall_neutral',[xyz(pt,base_y) for pt in qq],[uv(pt) for pt in qq])
 assert abs(area-poly.area)<.001
def wall(k,aa,bb0,lowA,lowB,topA,topB,kind):
 aa=np.array(aa);bb0=np.array(bb0);d=bb0-aa;L=np.linalg.norm(d)
 if L<.0002:return
 assert topA-lowA>1e-6 and topB-lowB>1e-6
 # Insert all intermediate tier levels in the endpoint vertical edges so
 # external walls and stair walls share identical vertices (no T-junction).
 left=sorted(set([lowA,topA]+[x for x in nodes[key(aa)] if lowA+1e-6<x<topA-1e-6]))
 right=sorted(set([lowB,topB]+[x for x in nodes[key(bb0)] if lowB+1e-6<x<topB-1e-6]),reverse=True)
 p2=Polygon([(0,y) for y in left]+[(L,y) for y in right])
 assert p2.is_valid
 for tr in constrained_delaunay_triangles(p2).geoms:
  q=list(orient(tr,sign=-1.).exterior.coords)[:3]
  emit(kind,[xyz(aa+d*(x/L),y) for x,y in q],[(x,y-base_y) for x,y in q])
outer_faces=0;step_faces=0
for k,poly in regions.items():
 ring=list(poly.exterior.coords)
 for aa,bb0 in zip(ring,ring[1:]):
  aa=np.array(aa);bb0=np.array(bb0);d=bb0-aa;mid=(aa+bb0)/2;L=np.linalg.norm(d)
  if L<.0002:continue
  tA,tB=roof_y(k,aa),roof_y(k,bb0)
  # Region polygons were clipped to legal boundary at submillimetre precision.
  if legal.boundary.distance(Point(*mid))<.0002:
   wall(k,aa,bb0,base_y,base_y,tA,tB,'wall_neutral');outer_faces+=1
  else:
   outvec=np.array([d[1],-d[0]])/L;probe=Point(*(mid+outvec*.006))
   other=[i for i,q in regions.items() if i!=k and q.buffer(.0001).covers(probe)]
   assert len(other)==1,(k,aa,bb0,other,legal.boundary.distance(Point(*mid)))
   other=other[0];lA,lB=roof_y(other,aa),roof_y(other,bb0)
   if (tA+tB)<(lA+lB):continue
   # Ortho directly shows red-toned upper south facade band; exact facade
   # material and windows unknown. Use a muted broad color only on that face.
   red=k=='main' and other=='terrace' and abs(uv(aa)[1]-uv(bb0)[1])<.1 and abs(uv(mid)[1]-r['frontCutV'])<.1
   wall(k,aa,bb0,lA,lB,tA,tB,'wall_red_approx' if red else 'wall_neutral');step_faces+=1
# Closed boundary check at float32 runtime precision. Every edge must occur
# exactly twice (roof, base, adjacent wall). A non-manifold shell is held.
edges=collections.Counter()
for pts in parts.values():
 q=np.asarray(pts,dtype='<f4').reshape(-1,3,3)
 for t in q:
  v=[tuple(np.round(a.astype('f8'),5)) for a in t]
  for x,y in zip(v,v[1:]+v[:1]):edges[tuple(sorted([x,y]))]+=1
bad=[(edge,count) for edge,count in edges.items() if count!=2]
print('edge audit',len(edges),'bad',len(bad),bad[:8])
assert not bad
def neutral_texture(seed):
 rng=np.random.default_rng(seed);v0=rng.normal(size=(128,128));broad=gaussian_filter(v0,3.,mode='wrap');n=np.clip(np.rint(232+3.*v0+13.*broad),216,246).astype('u1')
 b=io.BytesIO();Image.fromarray(np.repeat(n[:,:,None],3,axis=2),'RGB').save(b,format='PNG');return b.getvalue()
roof_tex=neutral_texture(19);wall_tex=neutral_texture(33)
colors={'roof_main':[.25,.27,.28],'roof_terrace':[.46,.42,.36],'roof_north':[.30,.31,.30],'wall_neutral':[.58,.56,.52],'wall_red_approx':[.47,.22,.15]}
order=list(colors);packed=[];pbr={};surface_tri=[]
for k in order:
 assert parts[k]
 vv=np.asarray(parts[k]);tex=roof_tex if k.startswith('roof') else wall_tex
 packed.append((vv,None,colors[k],np.asarray(uvs[k])*.8,np.arange(len(vv)),tex))
 pbr[str(len(packed)-1)]={'inlineSHA256':sha(tex),'roughness':.90 if k.startswith('roof') else .96,'metallic':0}
 surface_tri.append(len(vv)//3)
meshid='measured_'+id;pack.write(meshid+'.fm',packed)
probes=[]
for k,poly in regions.items():
 pt=np.array(poly.representative_point().coords[0]);probes.append({'tier':k,'xz':(pt-[1110,1070]).tolist(),'roofY':roof_y(k,pt)})
# Choose exterior wall for exact physics test; do not touch adjoining 3035.
best=None
for aa,bb0 in zip(list(legal.exterior.coords),list(legal.exterior.coords)[1:]):
 aa=np.array(aa);bb0=np.array(bb0);d=bb0-aa;L=np.linalg.norm(d)
 if L<2:continue
 q=(aa+bb0)/2;n=np.array([-d[1],d[0]])/L
 if legal.contains(Point(*(q+n*.2))):n=-n
 start=q+n*1.6;end=q-n*.5
 line=LineString([start,q+n*.05]).buffer(.18)
 if any(ids[i]!=id and polys[ids[i]].intersects(line) for i in tree.query(line)):continue
 if best is None or L>best[0]:best=(L,start,end)
assert best
_,start,end=best
row={'id':id,'mesh':meshid,'block':block,'label':'Hasičská 3036 – měřená víceúrovňová hmota, fasáda nedoložena','status':'MEASURED_ROOF_AND_FOOTPRINT_ONLY_FACADE_PENDING','exclusiveBlock':True,'anchor':anchor.tolist(),'removedTriangles':len(ix),'retainedTriangles':0,'retainedSHA256':sha(b''),'beforeBlockSHA256':sha((w/(block+'.fm')).read_bytes()),'afterBlockSHA256':sha((w/(block+'.fm')).read_bytes()),'meshSHA256':sha((out/(meshid+'.fm')).read_bytes()),'surfaceNames':order,'surfaceTriangles':surface_tri,'roofProbes':probes,'wallProbeXZ':[(start-[1110,1070]).tolist(),(end-[1110,1070]).tolist()],'legalIoU':r['legalIoU'],'ruianSO':r['ruianSO'],'nativeCount':r['nativeCoreCount'],'fits':r['fits'],'baseY':base_y,'foundationSampleCount':len(gvals),'minimumFoundationBurialM':min(gvals)-base_y,'closedEdgeCount':len(edges),'facadeStatus':'Unverified. Broad neutral walls; approximate upper south red tone from ortho only; no invented windows, doors or interior. North roof datum low confidence.'}
(out/'row.json').write_text(json.dumps(row,ensure_ascii=False,indent=2));(out/'pbr.json').write_text(json.dumps(pbr,separators=(',',':')))
if a.install:
 assert out.resolve()!=w.resolve()
 meta=json.loads((w/'zamecke_measured_shells.fm').read_text());mats=json.loads((w/'zamecke_measured_shells_pbr.fm').read_text())
 assert meta['schema']==mats['schema']==1 and block not in meta['blocks'] and meshid not in mats['models']
 assert not (w/(meshid+'.fm')).exists()
 (w/(meshid+'.fm')).write_bytes((out/(meshid+'.fm')).read_bytes())
 meta['blocks'][block]=row;mats['models'][meshid]=pbr
 (w/'zamecke_measured_shells.fm').write_text(json.dumps(meta,ensure_ascii=False,separators=(',',':')))
 (w/'zamecke_measured_shells_pbr.fm').write_text(json.dumps(mats,separators=(',',':')))
 print("Installed exact sole-owner shell; original block bytes unchanged.")
print(json.dumps(row,ensure_ascii=False,indent=2))
