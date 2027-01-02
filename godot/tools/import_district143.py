"""Controlled visual + structural gameplay adaptation of two reviewed private DOT studies, 2025 partial facade evidence.
Preserve original manifests/gates and source meshes outside the extended foundation.
No raw source/photographs are published; inputs supplied from exact private archives.
"""
from pathlib import Path
import numpy as np,json,zlib,struct,hashlib,sys,io,gzip
from shapely import Polygon,Point,STRtree,points,covers,union_all,contains_xy,LineString,constrained_delaunay_triangles,set_precision
from PIL import Image
import pack
w=pack.out;p=Path(sys.argv[1]);read=lambda q:json.loads(Path(q).read_text());sha=lambda b:hashlib.sha256(b).hexdigest()
raw=json.loads(json.loads((pack.src/'world.js').read_text().split('JSON.parse(')[1].split(');')[0]))
outer=json.loads(json.loads((pack.src/'outer.js').read_text().split('JSON.parse(')[1].split(');')[0]))
polys={r[0]:Polygon(r[2][0],r[2][1:]).buffer(0) for r in raw['buildings']}
for a,h,_,_,name,i in outer['b']:
 if len(a)>=6:polys.setdefault('OB.'+str(i),Polygon(np.array(a).reshape(-1,2)/10.).buffer(0))
keys=list(polys);tree=STRtree(list(polys.values()))
groups=dict(read(w/'blocks.fm')+read(w/'suburbs.fm'));outerowners=read(w/'suburb_owners.fm');innerowners=read(w/'block_owners.fm')
rows=read(w/'neighborhood.fm');lod=read(w/'new_lod.fm');props=read(w/'legacy_import_pbr.fm');alpha=read(w/'legacy_import_alpha.fm');maps=read(w/'legacy_map_index.fm')
collisions=read(w/'daisy_collision_sources.fm');innercollisions=read(w/'zamecke_retail_collisions.fm');shadows=read(w/'dot_closed_shadow_proxies.fm')
region=np.frombuffer(zlib.decompress((w/'region.fm').read_bytes()),'<f4').reshape(2017,2049)
eastgrid=np.frombuffer(zlib.decompress((w/'outer.fm').read_bytes()),'<f4').reshape(1921,3201)
road_mask=np.asarray(Image.open(w/'routes.fm'))
def grade(pt):
 x,z=pt+[1110,1070]
 if 40<=x<2088 and 30<=z<2046:a,u,v=region,x-40,z-30
 else:a,u,v=eastgrid,(x-40)/2,(z+738)/2
 i,j=int(u),int(v);u-=i;v-=j
 return float((a[j,i]*(1-u)+a[j,i+1]*u)*(1-v)+(a[j+1,i]*(1-u)+a[j+1,i+1]*u)*v)
west,south,east,north=raw['bounds']
def xy(lo,la):return np.array([(lo-west)*raw['width']/(east-west),(north-la)*raw['depth']/(north-south)])
def unpk(k):
 data=zlib.decompress((w/(k+'.fm')).read_bytes()[8:]);arr=[]
 for d,n in [('f',3),('f',3),('B',4),('f',2),('i',3)]:
  size=struct.unpack_from('<I',data)[0];arr.append(np.frombuffer(data[4:4+size],d).reshape(-1,n));data=data[4+size:]
 return arr
selection={'BP-20202806': (672, 'BU.31822800', 'f13254df76c8d97c7f08153c29734d29354d76df5e97f25ca61edbbf79151d8e', 'block_20_9', 515, 615), 'BP-20333901': (682, 'OB.91713071', '776e0bac36886c7192e1c394ba96a699e720f7078c14cedcc700d44dd16aa792', 'suburb_4_27', 185, 221)}
man={}
for id,(batch,mid,digest,block,start,end) in selection.items():
 f=next(p.rglob(f'batch-{batch}/manifest.json'));m=read(f)['models'][0];assert m['modelId']==id and m['fingerprintSHA256']==digest and m['mapPreflight']['id']==mid
 src=Polygon([xy(*v) for v in m['footprintWGS84'][0]]);dest=polys[mid];shift=np.array(dest.centroid.coords[0])-np.array(src.centroid.coords[0]);man[id]=(f,m,src,shift)
## Independent legal owner shifts measured individually; different source map coordinate bands.
## Individual terrain datums: independent buildings, game terrain differs from source Bpv by up to 1.8m.
report=[];inner_pending={}
for id,(batch,mid,digest,block,start,end) in selection.items():
 f,m,src,common_shift=man[id];is_inner=block.startswith('block_');owners=innerowners if is_inner else outerowners
 assert mid not in {r[0] for r in rows} and id not in {r[6] for r in rows} and mid not in lod and all(r['mapId']!=mid for r in collisions['blocks'].get(block,[]))
 # Keep the actual source validation state; this is a reviewed game approximation, not release of the source study.
 assert m['sourceValidationStatus'] in ('PARTIAL_SOURCE_ONLY','MIXED_DATE_SOURCE_ONLY') and m['releaseGate'].startswith('BLOCKED_') and m['autoImport'] is False
 g=next(f.parent.glob('*.glb.gz')).read_bytes();assert sha(g)==m['compressedSHA256'];b=gzip.decompress(g);assert sha(b)==digest and len(b)==m['bytes']
 qa=next(iter(json.loads(gzip.decompress((f.parent/'source-qa.json.gz').read_bytes())).values()))
 if batch==682:
  # Source QA identifies exact official Heimstaden Janackova 183 renovation,
  # completed 2023, photographs published 2026 (capture date unspecified).
  assert '2023' in m['omezeni'] and 'Heimstaden' in m['omezeni'] and '2026' in m['omezeni']
  assert len(qa['publicPhotoSource']['reviewedImages'])==4 and qa['blenderReimport']['roofP90']<.5 and qa['blenderReimport']['roofMiss']==0
  assert qa['extraQA']['accidentalRoofGapM2']<.001 and max(qa['extraQA']['maxOutsideByMaterial'].values())<.001
  photo_evidence='official Heimstaden post-renovation photo evidence 2023 project, images published 2026; no exact dated street camera; 2024 native DMP OK'
 else:
  assert '2025' in m['omezeni'] and '2397' in m['omezeni'] and len(qa['publicPhotoSource']['reviewedImages'])==3
  assert qa['blenderReimport']['roofP90']<.5 and qa['blenderReimport']['roofMiss']==0
  assert qa['extraQA']['roofGap']<.001 and qa['extraQA']['canopyOutsideM2']<2.26
  assert max(v for k,v in qa['extraQA']['maxOutsideByMaterial'].items() if k not in ('roofDark','canopy'))<.009
  photo_evidence='three identified contractor post-renovation photographs, project completed 2025; 2024 native DMP; no exact street-camera claim; unverified 2398/back neutral'
 dest=polys[mid];orig=Polygon(np.array(src.exterior.coords)+common_shift);res=orig.hausdorff_distance(dest);map_iou=orig.intersection(dest).area/orig.union(dest).area
 assert res<.35 and map_iou>.99 and np.linalg.norm(common_shift)<.5
 pp,nn,cc,uvv,ixx=unpk(block);ixmask=((ixx>=start)&(ixx<end)).all(1);used=np.unique(ixx[ixmask]);assert np.array_equal(used,np.arange(start,end));assert not ((ixx>=start)&(ixx<end)).any(1)[~ixmask].any()
 xz=pp[:,[0,2]]+[1110,1070];assert covers(dest.buffer(.004),points(xz[start:end])).all()
 roof_old=union_all([q for tri in ixx[ixmask] if (q:=Polygon(xz[tri])).area>1e-6]);assert roof_old.intersection(dest).area/roof_old.union(dest).area>.9999
 assert mid in groups[block] and all(mid not in gg for gg in groups.values() if gg!=groups[block])
 n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);data=b[28+n:];assert all(not set(a)&{'matrix','translation','rotation','scale','children'} for a in j['nodes'])
 def view(i):
  v=j['bufferViews'][i];assert v['buffer']==0;s=v.get('byteOffset',0);return data[s:s+v['byteLength']]
 def acc(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];assert 'byteStride' not in v and not a.get('sparse')
  return np.frombuffer(view(a['bufferView']),{5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],count=a['count']*{'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
 pivot=xy(*m['pivotWGS84'])+common_shift-[1110,1070];datum=grade(pivot)+(.16 if batch==682 else .15)
 roof=[];components=[];glazing=[];roof_clearances=[];vertical_trim=[];accessory=[];accessory_top=[]
 for node in j['nodes']:
  for pr in j['meshes'][node['mesh']]['primitives']:
   attrs=pr['attributes'];pos=acc(attrs['POSITION']).copy();normal=acc(attrs['NORMAL']);idx=acc(pr['indices']).reshape(-1,3)
   mat=j['materials'][pr['material']];pm=mat['pbrMetallicRoughness'];name=mat['name'];tex=None
   assert not set(mat)&{'normalTexture','emissiveTexture','occlusionTexture'} and 'metallicRoughnessTexture' not in pm
   assert mat.get('alphaMode','OPAQUE') in ('OPAQUE','BLEND')
   av=pm.get('baseColorFactor',[1,1,1,1])[3]
   if mat.get('alphaMode','OPAQUE')=='BLEND':assert name in ('ornamentGlass','railGlass') and 0<av<1 and 'baseColorTexture' not in pm
   else:assert av==1
   if 'baseColorTexture' in pm:
    tex=view(j['images'][j['textures'][pm['baseColorTexture']['index']]['source']]['bufferView']);im=Image.open(io.BytesIO(tex));assert im.width<=2048 and im.height<=2048
   uv=acc(attrs['TEXCOORD_0']) if 'TEXCOORD_0'in attrs else np.zeros((len(pos),2));assert tex is None or 'TEXCOORD_0'in attrs
   if name in ('roof','roofSilver','roofDark','roofMetal','roofSkylight','standingMetal','lowSurface','solarBlue','flatRoof','raisedRoof','redSheet'):
    for tri in pos[idx]:
     q=Polygon(tri[:,[0,2]])
     if batch==672 and name=='roofDark' and np.max(tri[:,1])<4.:
      assert np.min(tri[:,1])>2.5 and q.area>0
      accessory.append(tri.copy());accessory_top.append((q,tri.copy()))
      continue
     area3=float(np.linalg.norm(np.cross(tri[1]-tri[0],tri[2]-tri[0]))*.5)
     # Vertical architectural trim has no horizontal walking/roof surface.
     # Floating point source coordinates can give a near-zero projected sliver.
     if q.area<max(1e-8,area3*1e-5):
      if area3>1e-7:vertical_trim.append(tri.copy())
      continue
     plane=np.linalg.solve(np.c_[tri[:,[0,2]],np.ones(3)],tri[:,1]);roof.append((q,plane,tri.copy(),name))
     roof_clearances.extend([float(v[1]+datum-grade(v[[0,2]]+pivot)) for v in tri])
   if batch==672 and name=='canopy':
    assert np.min(pos[:,1])>2.5 and np.max(pos[:,1])<3.0
    accessory.extend(tri.copy() for tri in pos[idx])
   if 'glass' in name.lower():glazing.extend([float(v[1]+datum-grade(v[[0,2]]+pivot)) for v in pos])
   components.append((name,pos,normal,idx,uv,mat,pm,tex))
 assert min(glazing,default=10.)>.10 and min(roof_clearances)>.05 and .0<datum-grade(pivot)<.75,(id,min(glazing),min(roof_clearances),datum-grade(pivot))
 # A source PV patch replaces, rather than overlies, part of the measured roof.
 # Include it in structural collision only if disjoint and coplanar with the
 # neighboring actual source roof, preserving the original planar surface.
 pv=[(q,pl,tri) for q,pl,tri,n in roof if n=='solarBlue']
 pv_checks=[]
 if pv:
  main=[(q,pl,tri) for q,pl,tri,n in roof if n!='solarBlue'];u=union_all([q for q,_,_ in main]);v=union_all([q for q,_,_ in pv])
  assert u.intersection(v).area<.001
  for q,pl,tri in pv:
   errors=[float(np.max(abs(np.c_[tri[:,[0,2]],np.ones(3)]@r-tri[:,1]))) for p,r,_ in main if p.distance(q)<.001]
   assert errors and min(errors)<.002,(id,'PV does not replace same source plane')
   pv_checks.append({'area':q.area,'maxPlaneDeviationM':min(errors)})
 whole=union_all([q for q,_,_,_ in roof])
 canopyQA=[]
 if batch==672:
  assert len(accessory)==12 and len(accessory_top)==2
  legal=Polygon(np.array(orig.exterior.coords)-pivot-[1110,1070]);topshape=union_all([q for q,_ in accessory_top]);outside=topshape.difference(legal)
  assert 2.25<outside.area<2.27 and max(legal.distance(Point(v[[0,2]])) for t in accessory for v in t)<.70
  assert min(float(v[1]+datum-grade(v[[0,2]]+pivot)) for t in accessory for v in t)>2.15
  cg=Polygon(np.array(topshape.exterior.coords)+pivot+[1110,1070]);assert all(cg.intersection(polys[k]).area<.001 for k in keys if k!=mid and polys[k].distance(cg)<1.)
  ext=Polygon(np.array(outside.exterior.coords)+pivot+[1110,1070]) if outside.geom_type=='Polygon' else union_all([Polygon(np.array(q.exterior.coords)+pivot+[1110,1070]) for q in outside.geoms]);aa,bb,cc,dd=ext.bounds;xxc,zzc=np.meshgrid(np.arange(int(aa)-1,int(cc)+2)+.5,np.arange(int(bb)-1,int(dd)+2)+.5);hit=contains_xy(ext,xxc,zzc);rr=road_mask[(zzc+738).astype(int),(xxc-40).astype(int)];assert not np.isin(rr[hit],[90,165,255]).any()
  # A point well clear of the main legal wall must hit only the source closed canopy.
  probe=outside.buffer(-.12).representative_point();assert not probe.is_empty and legal.distance(probe)>.1
  a=np.array(probe.coords[0]);y0=float(accessory_top[0][1][0,1]);y1=float(min(v[1] for t in accessory for v in t));
  canopyQA=[{'xz':(a+pivot).tolist(),'top':datum+y0,'underside':datum+y1,'ground':grade(a+pivot),'outsideM2':outside.area,'triangles':len(accessory)}]

 trim_checks=[]
 for tri in vertical_trim:
  assert all(whole.boundary.distance(Point(v[[0,2]]))<.001 for v in tri),(id,'vertical trim not on true roof boundary')
  pairs=[(np.linalg.norm(tri[i,[0,2]]-tri[j,[0,2]]),i,j) for i in range(3) for j in range(i+1,3)]
  L,i,j=max(pairs)
  if L<.05:continue
  p0,p1=tri[i,[0,2]],tri[j,[0,2]];c=(p0+p1)*.5;out=np.array([-(p1-p0)[1],(p1-p0)[0]])/L
  if whole.buffer(.0005).covers(Point(c+out*.05)):out=-out
  assert whole.contains(Point(c-out*.05)) and not whole.contains(Point(c+out*.05))
  h=float(np.mean(tri[:,1]))+datum
  trim_checks.append({'start':(c+pivot+out*.12).tolist(),'end':(c+pivot-out*.12).tolist(),'y':h})
 roof_global=Polygon(np.array(whole.exterior.coords)+pivot+[1110,1070]) if whole.geom_type=='Polygon' else union_all([Polygon(np.array(q.exterior.coords)+pivot+[1110,1070]) for q in whole.geoms])
 riou=roof_global.intersection(dest).area/roof_global.union(dest).area;assert riou>.99 and abs(sum(q.area for q,_,_,_ in roof)-whole.area)<.001
 ov={}
 for i in tree.query(roof_global):
  k=keys[i]
  if k==mid:continue
  inc=roof_global.intersection(polys[k]).area-dest.intersection(polys[k]).area
  if inc>.001:ov[k]=inc
 assert max(ov.values(),default=0)<.1,(id,ov)
 mnx,mnz,mxx,mxz=orig.union(dest).bounds;xx,zz=np.meshgrid(np.arange(int(mnx)-2,int(mxx)+3)+.5,np.arange(int(mnz)-2,int(mxz)+3)+.5)
 inside=contains_xy(orig,xx,zz);old=contains_xy(dest,xx,zz);mask=road_mask[(zz+738).astype(int),(xx-40).astype(int)];road=np.isin(mask,[90,165,255]);sample=mask[inside]
 assert len(sample)>=max(40,int(orig.area*.75)) and not (inside&~old&road).any(),(id,len(sample),orig.area,int((inside&~old&road).sum()))
 oldroad=int(np.count_nonzero(old&road));newroad=int(np.count_nonzero(inside&road));assert oldroad==newroad
 # Modest source meshes preserve all details in both tiers; distance streaming remains active.
 surfaces=[];materials={};trans={};runs=[];far_faces=0;basecover=[];moved=0;lod_reduced={};removed_degenerate=0
 # Extend only the lowest structural vertex per XZ; never collapse the upper
 # base strip onto its own foundation bottom.
 bottom={}
 for name,pos,*_ in components:
  if name not in ('neutral','baseSmooth','stoneClad','stoneBase','tileBase','stucco','baseDark','plinth'):continue
  for pt in pos:
   if pt[1]<=-.048:
    key=tuple(np.round(pt[[0,2]],4));bottom[key]=min(bottom.get(key,1e9),float(pt[1]))
 for name,pos,normal,idx,uv,mat,pm,tex in components:
  orig_tri=pos[idx].copy();orig_ok=np.linalg.norm(np.cross(orig_tri[:,1]-orig_tri[:,0],orig_tri[:,2]-orig_tri[:,0]),axis=1)>1e-7
  if name in ('neutral','baseSmooth','stoneClad','stoneBase','tileBase','stucco','baseDark','plinth'):
   for k in np.flatnonzero(pos[:,1]<=-.048):
    pt=pos[k];old=float(pt[1]);key=tuple(np.round(pt[[0,2]],4))
    if old>bottom[key]+.001:continue
    pt[1]=min(old,grade(pt[[0,2]]+pivot)-datum-.30);basecover.append(grade(pt[[0,2]]+pivot)-datum-pt[1]);moved+=int(abs(old-pt[1])>1e-5)
  tri=pos[idx];ok=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)>1e-7
  if not ok.all():
   print(id,name,'degenerate source',np.count_nonzero(~orig_ok),'result',np.count_nonzero(~ok),flush=True)
   assert np.array_equal(ok,orig_ok),(id,name,'new degenerate')
   removed_degenerate+=int(np.count_nonzero(~ok));idx=idx[ok]
   assert len(idx)>0
  rr=[];keep=np.ones(len(idx),bool)
  key=sha(tex)[:24] if tex else None
  if tex:
   target=w/'legacy_maps'/(key+'.fm')
   if target.exists():assert target.read_bytes()==tex
   else:target.write_bytes(tex)
   maps['images'][key]={'sha256':sha(tex),'bytes':len(tex)}
  i=len(surfaces);factor=pm.get('baseColorFactor',[1,1,1,1]);surfaces.append((pos,normal,np.array(factor[:3]),uv,idx,b'@'+key.encode() if key else b''))
  materials[str(i)]={'imageKey':key,'roughness':float(pm.get('roughnessFactor',1)),'metallic':float(pm.get('metallicFactor',1))}
  if mat.get('alphaMode','OPAQUE')=='BLEND':trans[str(i)]={'mode':'BLEND','opacity':float(factor[3]),'textured':bool(tex)}
  runs.append(rr);far_faces+=int(keep.sum())
 assert basecover and min(basecover)>.2999
 pack.write(mid+'.fm',surfaces)
 slot=len(rows)+1;rr=owners.get(block,[]);events=dict(zip(rr[::2],rr[1::2]))
 def owner(k):return next((v for a,v in sorted(events.items(),reverse=True) if a<=k),0)
 assert all(owner(k)==0 for k in [start,end-1]) and all(v==0 for a,v in events.items() if start<a<end)
 old_end=owner(end);events[start]=slot
 if end<len(pp):events[end]=old_end
 owners[block]=[x for item in sorted(events.items()) for x in item]
 faces=sum(len(a[4]) for a in surfaces);rows.append([mid,m['address'],float(pivot[0]),datum,float(pivot[1]),faces,id,slot]);lod[mid]=runs;props['models'][mid]=materials
 if trans:alpha['models'][mid]=trans
 # Structural collision roof from source triangles plus exterior walls and
 # step risers; internal planar triangle edges are not turned into walls.
 cf=[];segments=union_all([set_precision(q,.0001).boundary for q,_,_,_ in roof]);wall_segments=[]
 def emit(arr,a,b,c):
  if np.linalg.norm(np.cross(np.array(b)-a,np.array(c)-a))>1e-7:arr.extend([list(a),list(b),list(c)])
 def Y(plane,q):return float(plane@np.r_[q,1.])
 def v(q,y):return [float(q[0]),float(y),float(q[1])]
 for q,pl,tri,name in roof:emit(cf,*tri)
 for tri in accessory:emit(cf,*tri)
 for line in ([segments] if segments.geom_type=='LineString' else segments.geoms):
  for a,b0 in zip(line.coords,list(line.coords)[1:]):
   a=np.array(a);b0=np.array(b0);d=b0-a;L=np.linalg.norm(d)
   if L<.0002:continue
   c=(a+b0)*.5;out=np.array([-d[1],d[0]])/L;eps=min(.004,L*.15)
   def side(q):return [pl for shape,pl,_,_ in roof if shape.buffer(.00015).covers(Point(q))]
   left=side(c+out*eps);right=side(c-out*eps)
   if not left and not right:continue
   if left and right:
    l=max(left,key=lambda pl:Y(pl,c));r=max(right,key=lambda pl:Y(pl,c))
    if abs(Y(l,c)-Y(r,c))<.025:continue
    high,low=(l,r) if Y(l,c)>Y(r,c) else (r,l)
    ta,tb=Y(high,a),Y(high,b0);ba,bb=Y(low,a),Y(low,b0)
   else:
    high=max(left or right,key=lambda pl:Y(pl,c));ta,tb=Y(high,a),Y(high,b0)
    ba=grade(a+pivot)-datum-.32;bb=grade(b0+pivot)-datum-.32
    wall_segments.append((a,b0,high,ba,bb))
   emit(cf,v(a,ba),v(b0,bb),v(b0,tb));emit(cf,v(a,ba),v(b0,tb),v(a,ta))
 assert sum(np.linalg.norm(a-b0) for a,b0,_,_,_ in wall_segments)>orig.length*.95
 # Physically test one roof point for every roof region and one clear wall.
 roof_probes=[]
 for q,pl,tri,name in roof:
  c=np.array(q.representative_point().coords[0]);roof_probes.append({'xz':(c+pivot).tolist(),'y':datum+Y(pl,c),'zone':name})
 # Choose exterior wall long enough, above terrain, with outside walk corridor.
 best=None
 for a,b0,pl,_,_ in wall_segments:
  d=b0-a;L=np.linalg.norm(d);c=(a+b0)*.5;out=np.array([-d[1],d[0]])/L
  if whole.buffer(.0005).covers(Point(c+out*.05)):out=-out
  start0=c+out*3.;end0=c-out*1.
  if L<3. or whole.contains(Point(start0)) or not whole.contains(Point(end0)):continue
  if Y(pl,c)+datum-grade(c+pivot)<2.0:continue
  if any(k!=mid and polys[k].buffer(.4).intersects(LineString([start0+pivot+[1110,1070],c+pivot+[1110,1070]])) for k in keys if polys[k].distance(Point(start0+pivot+[1110,1070]))<4):continue
  tangent=np.array([-out[1],out[0]])
  paths=[]
  for off in [2.4,3.2,4.0,5.0,6.0]:
   for n in [4,5,6,7]:
    pa,pb=c+out*off-tangent*n,c+out*off+tangent*n
    line=LineString([pa+pivot+[1110,1070],pb+pivot+[1110,1070]])
    nearby=tree.query(line.buffer(1.3))
    if all(polys[keys[i]].distance(line)>1.3 for i in nearby):
     paths.append((n,-off,pa,pb))
  if not paths:continue
  path=max(paths,key=lambda v:(v[0],v[1]))
  score=(path[0],L,path[1])
  if best is None or score>best[0]:best=(score,start0,end0,c,out)
 assert best,(id,'no exterior wall probe with a legal clear frontage')
 _,a,b0,c,out=best;wall_start=a+pivot;wall_end=b0+pivot
 payload=(np.array(cf,dtype='<f4')+np.array([pivot[0],datum,pivot[1]],dtype='<f4')).astype('<f4').tobytes() if is_inner else np.array(cf,dtype='<f4').tobytes();cpath='collision_'+mid+'.fm';(w/cpath).write_bytes(payload)
 ctri=np.array(cf).reshape(-1,3,3);assert np.isfinite(ctri).all() and len(ctri)>=10
 crec={'mapId':mid,'slot':slot,'pivot':[float(pivot[0]),datum,float(pivot[1])],'file':cpath,'sha256':sha(payload),'triangles':len(ctri),'roadMaskSamplesClear':len(sample)-newroad,'oldRoadMaskCells':oldroad,'newRoadMaskCells':newroad,'newAdditionalRoadMaskCells':0,'sourceOnlyAreaM2':orig.difference(dest).area,'oldOnlyAreaM2':dest.difference(orig).area}
 if is_inner:
  crec['removedFaces']=int(np.count_nonzero(ixmask))
  inner_pending.setdefault(block,[]).append((crec,start,end))
 else:collisions['blocks'].setdefault(block,[]).append(crec)
 # Closed inset shadow proxy for each planar roof zone. Separate stepped
 # zones are inset inside the legal source, not a single invented roof slab.
 zones={}
 for q,pl,tri,name in roof:
  key=tuple(np.round(pl,3));zones.setdefault(key,[]).append((q,pl))
 sv=[];shadow_area=0.
 for pieces in zones.values():
  group=union_all([q for q,_ in pieces]);pl=pieces[0][1];geom=group.buffer(-.15,join_style=2)
  # Preserve source roof and physics; simplify only inset shadow proxies in this batch.
  if not geom.is_empty:
   for tolerance in [.002,.005,.01]:
    slim=geom.simplify(tolerance,preserve_topology=True)
    if slim.is_valid and slim.hausdorff_distance(geom)<=.010001 and slim.symmetric_difference(geom).area<=max(.001,geom.area*.001) and slim.difference(geom).area<.001:
     print("Shadow simplification",tolerance,geom.area,slim.area,geom.hausdorff_distance(slim),flush=True)
     geom=slim
  for inner in ([geom] if geom.geom_type=='Polygon' else geom.geoms):
   if inner.is_empty or inner.area<.01:continue
   shadow_area+=inner.area
   low=min(-1.5,min(grade(np.array(u)+pivot)-datum-.35 for u in inner.exterior.coords))
   def top(q):return v(q,Y(pl,q)-.15)
   for t in constrained_delaunay_triangles(inner).geoms:
    a,b0,c=list(t.exterior.coords)[:-1];emit(sv,top(a),top(b0),top(c));emit(sv,v(a,low),v(c,low),v(b0,low))
   for ring in [inner.exterior,*inner.interiors]:
    for a,b0 in zip(ring.coords,list(ring.coords)[1:]):
     emit(sv,top(a),v(a,low),v(b0,low));emit(sv,top(a),v(b0,low),top(b0))
 assert shadow_area/whole.area>.80 and len(sv)//3<max(160,faces*.4),(id,shadow_area/whole.area,len(sv)//3)
 asset='shadow_dot_'+mid+'.fm';vp=np.array(sv);pack.write(asset,[(vp,None,[.4,.4,.4],np.zeros((len(vp),2)),np.arange(len(vp)).reshape(-1,3),b'')])
 shadows['models'][mid]={'asset':asset,'sourceSHA256':sha((w/(mid+'.fm')).read_bytes()),'assetSHA256':sha((w/asset).read_bytes()),'triangleCount':len(sv)//3,'sourceTriangles':faces,'insetM':.15,'lowerRoofM':.15,'footprintCoverage':shadow_area/whole.area}
 # Use documented public panorama station for street camera. No image transferred.
 cam=wall_start+out*20.  # synthetic QA camera, not source-photo station
 report.append({'id':mid,'modelId':id,'sourceSHA256':digest,'sourceGate':m['releaseGate'],'photoRayEvidence':photo_evidence,'sourceDate':('official 2023 renovation, photos uploaded 2026; capture date unknown; 2024 native DMP OK; partial, other sides unverified' if batch==682 else '2025 contractor renovation exterior photos, 2024 native DMP, 2397 partial and 2398/rear unverified'),'slot':slot,'block':block,'range':[start,end],'faces':faces,'farFaces':far_faces,'lodReduced':lod_reduced,'surfaces':len(surfaces),'textures':sum(bool(a[-1]) for a in surfaces),'transparentSurfaces':trans,'shift':common_shift.tolist(),'residual':res,'legalIoU':map_iou,'roofIoU':riou,'adjacentOverlapIncrease':ov,'lift':datum-grade(pivot),'foundationCover':min(basecover),'foundationExtendedVertices':moved,'removedDegenerate':removed_degenerate,'minRoofAboveGround':min(roof_clearances),'minGlassAboveGround':min(glazing) if glazing else None,'packedSHA256':sha((w/(mid+'.fm')).read_bytes()),'pivot':[float(pivot[0]),datum,float(pivot[1])],'wallProbeXZ':[wall_start.tolist(),wall_end.tolist()],'wallEdge':(best[3]+pivot).tolist(),'wallOut':out.tolist(),'roofProbes':roof_probes,'verticalTrimChecks':trim_checks,'flushPVChecks':pv_checks,'canopyQA':canopyQA,'collision':crec,'shadowTriangles':len(sv)//3,'shadowCoverage':shadow_area/whole.area,'streetCamera':cam.tolist(),'limitations':'Reviewed game approximation only; original PARTIAL_SOURCE_ONLY gate retained; neutral unseen sides, public exterior source date and native mixed-level outliers retained; source geometry only; road mask cells already occupied by old proxy. No private photos included.'})
 # Select a 14m walking path alongside a documented wall, outside every legal
 # building polygon. Actual movement is verified independently in Godot.
 centre=np.array(report[-1]['wallEdge']);direction=np.array(report[-1]['wallOut']);tangent=np.array([-direction[1],direction[0]])
 choices=[]
 for off in [2.4,3.2,4.0,5.0,6.0]:
  for n in [4,5,6,7]:
   start0,end0=centre+direction*off-tangent*n,centre+direction*off+tangent*n
   line=LineString([start0+[1110,1070],end0+[1110,1070]])
   distance=min(q.distance(line) for q in polys.values())
   if distance>1.3:choices.append((n,-off,distance,start0,end0))
 assert choices
 n,off,dist,start0,end0=max(choices,key=lambda v:(v[0],v[1]));report[-1]['frontageWalk']=[start0.tolist(),end0.tolist(),float(dist)]
 print(mid,'faces',faces,'far',far_faces,'texture',report[-1]['textures'],'roof',(min(roof_clearances),riou),'shadow',len(sv)//3,'collision',len(ctri),flush=True)
# One exact pass for all newly replaced owners in each inner block.
for block,items in inner_pending.items():
 pp,nn,cc,uvv,ixx=unpk(block);mask=np.zeros(len(ixx),bool)
 old=innercollisions['blocks'].get(block)
 old_records=old.get('rows',[old]) if old else []
 events=np.array(innerowners[block]).reshape(-1,2)
 vi=np.searchsorted(events[:,0],np.arange(len(pp)),side='right')-1
 owner=np.where(vi>=0,events[np.maximum(vi,0),1],0)
 for r in old_records:
  take=(owner[ixx]==int(r['slot'])).all(1);assert not (mask&take).any()
  assert int(np.count_nonzero(take))==r['removedFaces']
  assert sha((w/r['file']).read_bytes())==r['sha256']
  mask|=take
 if old:
  retained_old=pp[ixx[~mask]].astype('<f4').reshape(-1,3).tobytes()
  assert len(retained_old)==old['retainedFaces']*36 and sha(retained_old)==old['retainedSHA256']
 for rec,start,end in items:
  take=((ixx>=start)&(ixx<end)).all(1);assert not (mask&take).any();mask|=take
 retained=pp[ixx[~mask]].astype('<f4').reshape(-1,3).tobytes()
 group={'rows':old_records+[rec for rec,_,_ in items],'removedFaces':int(np.count_nonzero(mask)),'retainedFaces':int(np.count_nonzero(~mask)),'retainedSHA256':sha(retained)}
 assert sum(rec['removedFaces'] for rec in group['rows'])==group['removedFaces']
 innercollisions['blocks'][block]=group
 for row in report:
  if row['block']==block:row['retainedGroup']={k:v for k,v in group.items() if k!='rows'}
for name,obj in [('daisy_collision_sources.fm',collisions),('zamecke_retail_collisions.fm',innercollisions),('dot_closed_shadow_proxies.fm',shadows),('neighborhood.fm',rows),('new_lod.fm',lod),('suburb_owners.fm',outerowners),('block_owners.fm',innerowners),('legacy_import_pbr.fm',props),('legacy_import_alpha.fm',alpha),('legacy_map_index.fm',maps)]: (w/name).write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')))
(w.parent/'tools/district143-import-qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,default=float))
