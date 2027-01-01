"""Use --104 on 103 for remaining DOT addresses, including composite 3086.
Use --103 on version 102 for reviewed outer models, selection103.json.
Convert reviewed DOT exteriors in an isolated copy of Godot 94.
Use --97 on Godot 96 with the reviewed selection in selection97.json.
Use --96 on Godot 95 to convert the next twelve individual buildings.
Run in godot/ with numpy, shapely 2 and Pillow. Provide ../fm-data/world.js
and outer.js from HTML 6b850305, ../podklady-pro-modelovani from 2797c238.
Do not expand the hand-selected list without reviewing individual source images,
parcel neighbours, projection and ground heights. Only the game copy is modified.
"""
from pathlib import Path
import numpy as np,json,hashlib,zlib,struct,math
from shapely import Polygon,Point,STRtree,LineString
from collections import Counter
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pack
w=Path('world')
read=lambda p:json.loads(Path(p).read_text())
targets={r[0]:r for r in read('tools/audit216.json')['rows']}
raw=json.loads(json.loads(Path('../fm-data/world.js').read_text().split('JSON.parse(')[1].split(');')[0]))
outer=json.loads(json.loads(Path('../fm-data/outer.js').read_text().split('JSON.parse(')[1].split(');')[0]))
polys={r[0]:Polygon(r[2][0],r[2][1:]).buffer(0) for r in raw['buildings']}
for a,h,_,_,name,i in outer['b']:
 if len(a)>=6:polys.setdefault('OB.'+str(i),Polygon(np.array(a).reshape(-1,2)/10.).buffer(0))
keys=list(polys);tree=STRtree(list(polys.values()))
region=np.frombuffer(zlib.decompress((w/'region.fm').read_bytes()),'<f4').reshape(2017,2049)
eastern=np.frombuffer(zlib.decompress((w/'outer.fm').read_bytes()),'<f4').reshape(1921,3201)
def grade(pt):
 x,z=pt+[1110,1070]
 if 40<=x<2088 and 30<=z<2046:a,u,v=region,x-40,z-30
 else:a,u,v=eastern,(x-40)/2,(z+738)/2
 i,j=int(u),int(v);u-=i;v-=j
 return float((a[j,i]*(1-u)+a[j,i+1]*u)*(1-v)+(a[j+1,i]*(1-u)+a[j+1,i+1]*u)*v)
from PIL import Image
import io,gzip
idx={a['mapId']:a for a in read('../podklady-pro-modelovani/INDEX.json')}
def load94(id):
 a=idx[id];b=gzip.decompress(Path('../podklady-pro-modelovani',a['path']).read_bytes())
 assert hashlib.sha256(b).hexdigest()==targets[id][-1]
 n=struct.unpack_from('<I',b,12)[0];d=json.loads(b[20:20+n]);data=b[28+n:]
 def buf(j):
  v=d['bufferViews'][j];s=v.get('byteOffset',0);return data[s:s+v['byteLength']]
 def acc(i):
  ac=d['accessors'][i];return np.frombuffer(buf(ac['bufferView']),{5126:'<f4',5123:'<u2',5125:'<u4'}[ac['componentType']],offset=ac.get('byteOffset',0),count=ac['count']*{'VEC3':3,'VEC2':2,'SCALAR':1}[ac['type']]).reshape(ac['count'],-1)
 assert all(not set(node)&{'matrix','translation','rotation','scale','children'} for node in d['nodes'])
 for mesh in d['meshes']:
  for prim in mesh['primitives']:
   m=d['materials'][prim['material']];pbr=m['pbrMetallicRoughness'];attrs=prim['attributes'];pos=acc(attrs['POSITION']).astype(float);ix=acc(prim['indices']).reshape(-1,3)
   tex=None
   if 'baseColorTexture' in pbr:tex=buf(d['images'][d['textures'][pbr['baseColorTexture']['index']]['source']]['bufferView'])
   yield m['name'],pos,ix,acc(attrs['TEXCOORD_0']) if 'TEXCOORD_0' in attrs else np.zeros((len(pos),2)),tex,pbr
ids=['BU.29274826', 'BU.29274823', 'BU.29274817', 'BU.29274998', 'BU.29274810', 'BU.29274860', 'BU.29274991']
last = "--104" in sys.argv
outer_batch = last or "--103" in sys.argv
complete = "--97" in sys.argv or outer_batch
next_batch = "--96" in sys.argv or complete
if next_batch:
 ids=['BU.29275583', 'BU.29274812', 'BU.29274684', 'BU.29274808', 'BU.29274809', 'BU.29275001', 'BU.29275004', 'BU.29275423', 'BU.29275787', 'BU.29275758', 'BU.29275425', 'BU.29274347']
from shapely import union_all
from collections import defaultdict
sha=lambda b:hashlib.sha256(b).hexdigest()
original=lambda f:read(Path('tools' if f.endswith('.json') else 'world',f))
rows=original('neighborhood.fm');lod=original('new_lod.fm');props=original('legacy_import_pbr.fm');maps=original('legacy_map_index.fm')
qa=original('rebuilt93.json')
out=[]
if outer_batch and not last:
 ids=read(Path(__file__).with_name('selection103.json'))
 assert len(ids)==len(set(ids))==len({idx[k]['sha256'] for k in ids})
 assert not any(set(ids)&set(g) for g in original('daisy_import_groups.fm'))
 assert all(not idx[k]['fallbackIds'] for k in ids)
 offsets={}
elif complete:
 ids=read(Path(__file__).with_name('selection104.json' if last else 'selection97.json'))
 assert len(set(ids))==len(ids)==(44 if last else 135)
 assert last or set(ids)=={m['id'] for m in qa if not m.get('dot')}
 assert len({idx[k]['sha256'] for k in ids})==len(ids)
 # Connected components of buildings sharing a party wall.
 clusters=[]
 for k in ids:
  merged=[k]
  for cluster in clusters[:]:
   if any(polys[k].boundary.intersection(polys[j].boundary).length>3 for j in cluster):
    merged+=cluster
    clusters.remove(cluster)
  clusters.append(merged)
 groups=original('daisy_import_groups.fm')
 assert not any(set(ids)&set(g) for g in groups)
 groups.extend(c for c in clusters if len(c)>1)
 offsets={}
 for cluster in clusters:
  if len(cluster)<2:continue
  # Preserve source height differences within rows. Use the highest
  # local terrain requirement so no neighbour loses its ground floor.
  required=[]
  for k in cluster:
   info=idx[k]
   model=next(m for m in read(Path('../podklady-pro-modelovani')/info['manifest'])['models'] if m['modelId']==info['modelId'])
   west,south,east,north=raw['bounds']
   def local(lon,lat):
    return np.array([(lon-west)*raw['width']/(east-west)-1110,(north-lat)*raw['depth']/(north-south)-1070])
   outline=Polygon([local(*v) for v in model['footprintWGS84'][0]])
   center=local(*model['pivotWGS84'])+np.array(polys[k].centroid.coords[0])-[1110,1070]-np.array(outline.centroid.coords[0])
   bpv=model['kotvaBpv']
   required.append(grade(center)-bpv)
   for label,pts,*_ in load94(k):
    if 'glass' in label.lower():
     for pt in pts[pts[:,1]<2]:
      required.append(grade(center+pt[[0,2]])+.10-pt[1]-bpv)
  for k in cluster:offsets[k]=max(required)

assert all(r[6].startswith('LEGACY_HTML_' if outer_batch else 'REBUILT_') for r in rows if r[0] in ids)
pair=[]
if not next_batch:
 pair=ids[:2]
 joint=read(Path('../podklady-pro-modelovani',idx[pair[0]]['manifest']).with_name('row-geometry-qa.json'))
 assert {idx[k]['modelId']:idx[k]['sha256'] for k in pair}==joint['modelSHA256']
 assert abs(polys[pair[0]].boundary.intersection(polys[pair[1]].boundary).length-joint['pairs'][0]['sharedLegalEdgeM'])<.05
for id in ids:
 meta=idx[id];src=next(m for m in read(Path('../podklady-pro-modelovani')/meta['manifest'])['models'] if m['modelId']==meta['modelId'])
 if outer_batch:
  assert sha(Path('../podklady-pro-modelovani',meta['path']).read_bytes())==meta['gzipSHA256']==src['compressedSHA256']
  assert src['fingerprintSHA256']==meta['sha256']
  assert sum(a['modelId']==meta['modelId'] for a in read(Path('../podklady-pro-modelovani')/meta['manifest'])['models'])==1
  assert sum(r[0]==id for r in rows)==1
 parcels=src['mapPreflight'].get('ids',[src['mapPreflight'].get('id')])
 assert meta['modelId']==src['modelId'] and parcels[0]==id and src['yaw']==0
 poly=polys[id]
 if len(parcels)>1:
  assert last and parcels==['OB.91708600','OB.91708381','OB.91708609']
  poly=union_all([polys[j] for j in parcels]).buffer(.12,join_style=2).buffer(-.12,join_style=2)
 a=np.array(poly.exterior.coords[:-1])-[1110,1070]
 west,south,east,north=raw['bounds']
 def xy(lon,lat):return np.array([(lon-west)*raw['width']/(east-west)-1110,(north-lat)*raw['depth']/(north-south)-1070])
 if complete:
  b=np.array([xy(*v) for v in src['footprintWGS84'][0][:-1]])
  dest=Polygon(a);orig=Polygon(b)
  shift=np.array(dest.centroid.coords[0])-np.array(orig.centroid.coords[0])
  residual=dest.hausdorff_distance(Polygon(b+shift))
  if last and id in ('OB.1488015508','OB.1488015512'):
   # Thin party-wall tips omitted in the decimetre map. Compare the
   # main volumes, then check the full roof against all neighbours.
   def core(shape):return shape.buffer(-.14,join_style=2).buffer(.14,join_style=2)
   residual=core(dest).hausdorff_distance(core(Polygon(b+shift)))
  assert residual<(.30 if last else .10) and np.linalg.norm(shift)<.5
 else:
  b=np.array([xy(*v) for v in src['footprintWGS84'][0][:-1]])
  assert a.shape==b.shape
  shift=(a-b).mean(axis=0);residual=np.linalg.norm(a-b-shift,axis=1).max()
  assert residual<.025 and np.linalg.norm(shift)<.45
 pivot=xy(*src['pivotWGS84'])+shift
 corners=b-xy(*src['pivotWGS84'])
 source=list(load94(id))
 if complete:
  def fit(p):
   import shapely
   v=p.copy()
   xz=p[:,[0,2]]+pivot
   pts=shapely.points(xz)
   boundary=dest.boundary
   # Translate the whole reveal with the facade. Clamping all points
   # to the parcel flattens window frames and produces coplanar faces.
   source_edge=Polygon(b+shift).boundary
   mask=shapely.distance(source_edge,pts)<.40
   if mask.any():
    def nearest(line,points):
     return shapely.line_interpolate_point(line,shapely.line_locate_point(line,points))
    edge=nearest(source_edge,pts[mask])
    delta=shapely.get_coordinates(nearest(boundary,edge))-shapely.get_coordinates(edge)
    if last:
     # Snap shared corners to corresponding map vertices and interpolate
     # along an edge so adjoining lots meet at the same line.
     src_pts=b+shift
     distances=np.linalg.norm(src_pts[:,None,:]-a[None,:,:],axis=2)
     mapped=a[distances.argmin(axis=1)]
     valid=distances.min(axis=1)<.18
     if valid.all() and len(set(distances.argmin(axis=1)))==len(a)==len(b):
      coords=shapely.get_coordinates(edge)
      segments=np.roll(src_pts,-1,axis=0)-src_pts
      t=np.clip(((coords[:,None,:]-src_pts)*segments).sum(axis=2)/(segments**2).sum(axis=1),0,1)
      j=np.linalg.norm(coords[:,None,:]-src_pts-t[:,:,None]*segments,axis=2).argmin(axis=1)
      delta=mapped[j]+t[np.arange(len(j)),j,None]*(mapped[(j+1)%len(b)]-mapped[j])-coords
    v[np.ix_(mask,[0,2])]+=delta
   return v
 else:
  def fit(p):
   # Interpolate centimetre corrections between corresponding footprint corners.
   d=np.linalg.norm(p[:,None,[0,2]]-corners[None,:,:],axis=2)
   wt=1/np.maximum(d,.00001)**2;wt/=wt.sum(axis=1,keepdims=True)
   v=p.copy();v[:,[0,2]]+=wt@(a-b-shift)
   # Exactly interpolate vertices on the original boundary onto their map edges.
   best=np.full(len(p),.001)
   for j in range(len(a)):
    e=corners[j]-corners[j-1]
    f=np.clip((p[:,[0,2]]-corners[j-1])@e/(e@e),0,1)
    dist=np.linalg.norm(p[:,[0,2]]-corners[j-1]-f[:,None]*e,axis=1)
    pick=np.flatnonzero(dist<best)
    best[pick]=dist[pick]
    v[np.ix_(pick,[0,2])]=a[j-1]+f[pick,None]*(a[j]-a[j-1])-pivot
   return v
 parts=defaultdict(list);features={};proj=[];low=[];threshold=[];glazing=[]
 datum=grade(pivot)
 if complete and id in offsets:datum=offsets[id]+src["kotvaBpv"]
 if pair and id==pair[0]:pairZero=datum-src['kotvaBpv']
 if id in pair:datum=pairZero+src['kotvaBpv']
 for name,p,ix,uv,img,m in source:
  assert np.isfinite(p).all() and ix.max()<len(p)
  p=fit(p);features[name]=len(ix)
  if name=='opaque' or 'glass' in name.lower():
   for v in p:
    if next_batch or v[1]<2:
     q=v[1]+datum-grade(v[[0,2]]+pivot)
     (threshold if name=='opaque' else glazing).append(q)
  if name in ['neutral','baseSmooth']:
   low.extend(p[p[:,1]<-1][:,[0,2]])
  if (complete and name in ('upperDiamond','roof2','roofMuted','roofSilver','brownRoof','dormerRoof','dormerTop','tileBrown','brownTile')) or name in ('roof','roofMetal','lowSurface','roofDark','bay_roof','roofSkylight','solarBlue','glassRoof','redSheet','mansardSlate'):
   for tri in p[ix]:
    shape=Polygon(tri[:,[0,2]]+pivot+[1110,1070])
    if shape.area>1e-6:proj.append(shape)
  key=None;rgb=np.array(m.get('baseColorFactor',[1,1,1,1])[:3],float)
  if img:
   im=Image.open(io.BytesIO(img))
   assert im.convert('RGBA').getchannel('A').getextrema()==(255,255)
   if (last and name in ('roofDark','blueSheet','roofEdge','roofMetal')) or (outer_batch and name in ['roofMetal','siding','gablePanel','poster1','poster2','poster3','poster4']) or (complete and name in ['cream','cream2','darkbrick','base','roofMuted','roofSilver','upperDiamond','grayField','woodField','darkBase','frontGray','panelColor','sandstone','baseBlue','timberField','tileBrown','brownRoof','wingWall']) or name in ['stucco','roof','roof2','parter','beigeCenter','baseSmooth','brick','creamPanel','solarBlue','timber','salmon','mansardSlate','redSheet','terraTile','stoneBase','cementPanel','woodField','darkGreen','blackTile'] or name.startswith('sign-'):
    key=sha(img)[:24];maps['images'][key]=dict(sha256=sha(img),bytes=len(img))
    (w/'legacy_maps'/(key+'.fm')).write_bytes(img)
   else:rgb*= (np.array(im.convert('RGB').resize((1,1)))[0,0]/255.)**2.2
  rough=round(m['roughnessFactor'],3)
  if complete and not key and not m['metallicFactor'] and 'glass' not in name.lower():
   rough=.76
  parts[(key,rough,m['metallicFactor'])].append((p,ix,uv,rgb,name))
 coverage=union_all(proj)
 other={keys[j]:round(coverage.intersection(polys[keys[j]]).area,4) for j in tree.query(coverage) if keys[j] not in parcels and coverage.intersection(polys[keys[j]]).area>.001}
 overlap=coverage.intersection(poly).area/coverage.union(poly).area
 rise=max(0.,.07-min(glazing,default=10.),.03-min(threshold,default=10.))
 print(id,round(overlap,4),round(coverage.area,3),round(poly.area,3),round(poly.difference(coverage).area,3),other,round(rise,4))
 if complete:
  # Outer footprints are quantized to 10 cm. Compare only additional
  # encroachment, excluding overlaps present in the collision map.
  assert overlap>(.98 if last else .984) and rise<1.2
  for neighbor,area in other.items():
   assert area-poly.intersection(polys[neighbor]).area<(.10 if last else .05)
  if id in offsets:assert rise<.001
 else:assert overlap>.99 and sum(other.values())<.015 and rise<1.2
 if pair and id==pair[0]:sharedRise=rise
 if id in pair:
  assert sharedRise>=rise
  rise=sharedRise
 datum+=rise
 surfaces=[];materials={};runs=[];sourceBase=[]
 for (key,rough,metal),items in parts.items():
  vs=[];cs=[];us=[];ts=[];off=0;far=[]
  for p,ix,uv,rgb,name in items:
   # Close the bottom of street-level visual panels on inclined pavements.
   # The multi-level panels on 1121 are part of the upper facade too.
   if name in ('opaque','bay_opaque','glassEntry') and (not complete or len(ix)==2) and id not in pair[:1] and (not next_batch or p[:,1].min()<.5):
    v=p[ix[0]]
    n=np.cross(v[1]-v[0],v[2]-v[0]);n/=np.linalg.norm(n)
    if n@v[0]<0:n=-n
    p+=n*.071
    for j in np.flatnonzero(p[:,1]<p[:,1].min()+.01):
     p[j,1]=grade(p[j,[0,2]]+pivot)-datum-.035
   bottom=p[:,1]<-.1
   for j in np.flatnonzero(bottom):
    p[j,1]=min(p[j,1],grade(p[j,[0,2]]+pivot)-datum-.26)
   if complete or name in ['neutral','baseSmooth']:sourceBase.extend(p[bottom])
   if complete:
    tri=p.astype('<f4')[ix]
    normals=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    ix=ix[np.linalg.norm(normals,axis=1)>=1e-6]
    features[name]=len(ix)
    if not len(ix):continue
   vs.extend(p);cs.extend([rgb]*len(p));us.extend(uv);ts.extend(ix+off);off+=len(p)
   if not (complete and name in ('frameWhite','frameBrown','frameGray','frameDark','trim','reveal','woodRail','balconyRail','railMetal','roofEdge','cornice')) and name not in ['ornamentRelief','ornament','brownFrame','bayFrame','sill','baySill','chimneyCap']:far.extend([(len(ts)-len(ix))*3,len(ix)*3])
  if not ts:continue
  runs.append(far if sum(far[1::2])<len(ts)*3 else [])
  materials[str(len(surfaces))]=dict(imageKey=key,roughness=rough,metallic=metal)
  surfaces.append((vs,None,cs,us,ts,b'@'+key.encode() if key else b''))
 pack.write(id+'.fm',surfaces)
 count=sum(features.values());row=next(r for r in rows if r[0]==id);old=row[5]
 row[2:7]=[pivot[0],datum,pivot[1],count,meta['modelId']]
 lod[id]=runs;props['models'][id]=materials
 if not outer_batch:
  q=next(m for m in qa if m['id']==id);q['triangles']=count
  for k in ('simple','windows','fronts'):q.pop(k,None)
  q['dot']=True
 out.append(dict(id=id,modelId=meta['modelId'],source=meta['path'],sha256=meta['sha256'],slot=row[7],old=old,faces=count,surfaces=len(surfaces),offset=shift.tolist(),residual=residual,roofIoU=overlap,adjacentOverlapM2=other,lift=rise,features=features,glassClearance=(min(glazing)+rise if glazing else None) if complete else min(glazing,default=0)+rise,foundationCover=min(grade(v[[0,2]]+pivot)-datum-v[1] for v in sourceBase)))
 if last:
  out[-1]['probes']=[[float(x-1110),float(z-1070)] for k in parcels for x,z in polys[k].representative_point().coords]
  assert sourceBase and out[-1]['foundationCover']>.25
if last:
 # One render slot replaces three original proxy ranges. Keep all three
 # physics bodies and check the exact vertex bounds before assigning.
 owners=original('suburb_owners.fm')
 slot=next(r[7] for r in rows if r[0]=='OB.91708600')
 for block,start,k in [('suburb_25_19',455,'OB.91708609'),('suburb_26_18',254,'OB.91708381'),('suburb_26_19',99,'OB.91708600')]:
  runs=owners[block]
  i=2*runs[::2].index(start)
  assert runs[i+1]==(slot if k=='OB.91708600' else 0)
  data=zlib.decompress((w/(block+'.fm')).read_bytes()[8:])
  verts=np.frombuffer(data,'<f4',struct.unpack_from('<I',data)[0]//4,4).reshape(-1,3)
  pts=verts[start:runs[i+2] if i+2<len(runs) else len(verts),[0,2]]+[1110,1070]
  assert np.max(np.abs(np.r_[pts.min(0),pts.max(0)]-polys[k].bounds))<.001
  runs[i+1]=slot
 (w/'suburb_owners.fm').write_text(json.dumps(owners,separators=(',',':')))
if complete and (last or not outer_batch):
 (w/'daisy_import_groups.fm').write_text(json.dumps(groups,separators=(',',':')))
if not next_batch:
 groups=original('daisy_import_groups.fm')
 assert not any(set(pair)&set(g) for g in groups)
 groups.append(pair)
 (w/'daisy_import_groups.fm').write_text(json.dumps(groups,separators=(',',':')))
for f,obj in [('neighborhood.fm',rows),('new_lod.fm',lod),('legacy_import_pbr.fm',props),('legacy_map_index.fm',maps)]:
 (w/f).write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')))
if not outer_batch:Path('tools/rebuilt93.json').write_text(json.dumps(qa,indent=1))
Path('tools/dot104.json' if last else 'tools/dot103.json' if outer_batch else 'tools/dot97.json' if complete else 'tools/dot96.json' if next_batch else 'tools/dot95.json').write_text(json.dumps(out,indent=1))
print('total',sum(r[5] for r in rows))
