"""Convert reviewed DOT exteriors in an isolated copy of Godot 94.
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
east=np.frombuffer(zlib.decompress((w/'outer.fm').read_bytes()),'<f4').reshape(1921,3201)
def grade(pt):
 x,z=pt+[1110,1070]
 if 40<=x<2088 and 30<=z<2046:a,u,v=region,x-40,z-30
 else:a,u,v=east,(x-40)/2,(z+738)/2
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
next_batch = "--96" in sys.argv
if next_batch:
 ids=['BU.29275583', 'BU.29274812', 'BU.29274684', 'BU.29274808', 'BU.29274809', 'BU.29275001', 'BU.29275004', 'BU.29275423', 'BU.29275787', 'BU.29275758', 'BU.29275425', 'BU.29274347']
from shapely import union_all
from collections import defaultdict
sha=lambda b:hashlib.sha256(b).hexdigest()
original=lambda f:read(Path('tools' if f.endswith('.json') else 'world',f))
rows=original('neighborhood.fm');lod=original('new_lod.fm');props=original('legacy_import_pbr.fm');maps=original('legacy_map_index.fm')
qa=original('rebuilt93.json')
out=[]
assert all(r[6].startswith('REBUILT_') for r in rows if r[0] in ids)
pair=[]
if not next_batch:
 pair=ids[:2]
 joint=read(Path('../podklady-pro-modelovani',idx[pair[0]]['manifest']).with_name('row-geometry-qa.json'))
 assert {idx[k]['modelId']:idx[k]['sha256'] for k in pair}==joint['modelSHA256']
 assert abs(polys[pair[0]].boundary.intersection(polys[pair[1]].boundary).length-joint['pairs'][0]['sharedLegalEdgeM'])<.05
for id in ids:
 meta=idx[id];src=next(m for m in read(Path('../podklady-pro-modelovani')/meta['manifest'])['models'] if m['modelId']==meta['modelId'])
 assert meta['modelId']==src['modelId'] and src['mapPreflight']['id']==id and src['yaw']==0
 poly=polys[id];a=np.array(poly.exterior.coords[:-1])-[1110,1070]
 west,south,east,north=raw['bounds']
 def xy(lon,lat):return np.array([(lon-west)*raw['width']/(east-west)-1110,(north-lat)*raw['depth']/(north-south)-1070])
 b=np.array([xy(*v) for v in src['footprintWGS84'][0][:-1]])
 assert a.shape==b.shape
 shift=(a-b).mean(axis=0);residual=np.linalg.norm(a-b-shift,axis=1).max()
 assert residual<.025 and np.linalg.norm(shift)<.45
 pivot=xy(*src['pivotWGS84'])+shift
 corners=b-xy(*src['pivotWGS84'])
 source=list(load94(id))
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
  if name in ('roof','roofMetal','lowSurface','roofDark','bay_roof','roofSkylight','solarBlue','glassRoof','redSheet','mansardSlate'):
   for tri in p[ix]:
    shape=Polygon(tri[:,[0,2]]+pivot+[1110,1070])
    if shape.area>1e-6:proj.append(shape)
  key=None;rgb=np.array(m.get('baseColorFactor',[1,1,1,1])[:3],float)
  if img:
   im=Image.open(io.BytesIO(img))
   assert im.convert('RGBA').getchannel('A').getextrema()==(255,255)
   if name in ['stucco','roof','roof2','parter','beigeCenter','baseSmooth','brick','creamPanel','solarBlue','timber','salmon','mansardSlate','redSheet','terraTile','stoneBase','cementPanel','woodField','darkGreen','blackTile'] or name.startswith('sign-'):
    key=sha(img)[:24];maps['images'][key]=dict(sha256=sha(img),bytes=len(img))
    (w/'legacy_maps'/(key+'.fm')).write_bytes(img)
   else:rgb*= (np.array(im.convert('RGB').resize((1,1)))[0,0]/255.)**2.2
  parts[(key,round(m['roughnessFactor'],3),m['metallicFactor'])].append((p,ix,uv,rgb,name))
 coverage=union_all(proj)
 other={keys[j]:round(coverage.intersection(polys[keys[j]]).area,4) for j in tree.query(coverage) if keys[j]!=id and coverage.intersection(polys[keys[j]]).area>.001}
 overlap=coverage.intersection(poly).area/coverage.union(poly).area
 rise=max(0.,.07-min(glazing,default=10.),.03-min(threshold,default=10.))
 print(id,round(overlap,4),round(coverage.area,3),round(poly.area,3),round(poly.difference(coverage).area,3),other,round(rise,4))
 assert overlap>.99 and sum(other.values())<.015 and rise<1.2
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
   if name in ('opaque','bay_opaque','glassEntry') and id not in pair[:1] and (not next_batch or p[:,1].min()<.5):
    v=p[ix[0]]
    n=np.cross(v[1]-v[0],v[2]-v[0]);n/=np.linalg.norm(n)
    if n@v[0]<0:n=-n
    p+=n*.071
    for j in np.flatnonzero(p[:,1]<p[:,1].min()+.01):
     p[j,1]=grade(p[j,[0,2]]+pivot)-datum-.035
   bottom=p[:,1]<-.1
   for j in np.flatnonzero(bottom):
    p[j,1]=min(p[j,1],grade(p[j,[0,2]]+pivot)-datum-.26)
   if name in ['neutral','baseSmooth']:sourceBase.extend(p[bottom])
   vs.extend(p);cs.extend([rgb]*len(p));us.extend(uv);ts.extend(ix+off);off+=len(p)
   if name not in ['ornamentRelief','ornament','brownFrame','bayFrame','sill','baySill','chimneyCap']:far.extend([(len(ts)-len(ix))*3,len(ix)*3])
  runs.append(far if sum(far[1::2])<len(ts)*3 else [])
  materials[str(len(surfaces))]=dict(imageKey=key,roughness=rough,metallic=metal)
  surfaces.append((vs,None,cs,us,ts,b'@'+key.encode() if key else b''))
 pack.write(id+'.fm',surfaces)
 count=sum(features.values());row=next(r for r in rows if r[0]==id);old=row[5]
 row[2:7]=[pivot[0],datum,pivot[1],count,meta['modelId']]
 lod[id]=runs;props['models'][id]=materials
 q=next(m for m in qa if m['id']==id);q['triangles']=count
 for k in ('simple','windows','fronts'):q.pop(k,None)
 q['dot']=True
 out.append(dict(id=id,modelId=meta['modelId'],source=meta['path'],sha256=meta['sha256'],slot=row[7],old=old,faces=count,surfaces=len(surfaces),offset=shift.tolist(),residual=residual,roofIoU=overlap,adjacentOverlapM2=other,lift=rise,features=features,glassClearance=min(glazing,default=0)+rise,foundationCover=min(grade(v[[0,2]]+pivot)-datum-v[1] for v in sourceBase)))
if not next_batch:
 groups=original('daisy_import_groups.fm')
 assert not any(set(pair)&set(g) for g in groups)
 groups.append(pair)
 (w/'daisy_import_groups.fm').write_text(json.dumps(groups,separators=(',',':')))
for f,obj in [('neighborhood.fm',rows),('new_lod.fm',lod),('legacy_import_pbr.fm',props),('legacy_map_index.fm',maps)]:
 (w/f).write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')))
Path('tools/rebuilt93.json').write_text(json.dumps(qa,indent=1))
Path('tools/dot96.json' if next_batch else 'tools/dot95.json').write_text(json.dumps(out,indent=1))
print('total',sum(r[5] for r in rows))
