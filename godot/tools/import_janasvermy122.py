"""Controlled visual + structural gameplay adaptation of six reviewed adjoining private DOT studies, 2025 partial facade evidence.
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
groups=dict(read(w/'blocks.fm')+read(w/'suburbs.fm'));owners=read(w/'block_owners.fm')
rows=read(w/'neighborhood.fm');lod=read(w/'new_lod.fm');props=read(w/'legacy_import_pbr.fm');alpha=read(w/'legacy_import_alpha.fm');maps=read(w/'legacy_map_index.fm')
collisions=read(w/'zamecke_retail_collisions.fm');shadows=read(w/'dot_closed_shadow_proxies.fm');atomic=read(w/'daisy_import_groups.fm')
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
selection={
'BP-20189974':(620,'BU.29274617','42be9170f201cc89d42b9d6b92b4be0e555e9e6acf3453df22663de2bdf39118','block_17_12',601,714),
'BP-20189966':(621,'BU.29274616','50f4d3d5256009fbc902cebdd1ae7f7987e3d6e65ff346e13b9b0d8c71f1e1f6','block_17_12',360,424),
'BP-20189958':(622,'BU.29274615','59898efbe76a038f9535bb8c507fccd60ccd760f8989b7143eeb88191811b293','block_17_12',424,474),
'BP-20189672':(623,'BU.29274591','85b486be57c360b17da2edcd4df9eb4162346ae57da475bfae276f690532e481','block_17_12',474,601),
'BP-20189681':(624,'BU.29274592','073b6f3c2129572562b7d0406065281bb97c811ae1b54bf7a675148847ecb529','block_17_12',0,36),
'BP-20189699':(625,'BU.29274593','8b7641226dc635cf7626d24a7428a81a51ad6cecc655cbf6e78636177c2ae1b7','block_17_12',714,750)}
man={}
for id,(batch,mid,digest,block,start,end) in selection.items():
 f=next(p.rglob(f'batch-{batch}/manifest.json'));m=read(f)['models'][0];assert m['modelId']==id and m['fingerprintSHA256']==digest and m['mapPreflight']['id']==mid
 src=Polygon([xy(*v) for v in m['footprintWGS84'][0]]);dest=polys[mid];shift=np.array(dest.centroid.coords[0])-np.array(src.centroid.coords[0]);man[id]=(f,m,src,shift)
common_shift=np.mean([v[3] for v in man.values()],axis=0)
common_datum=max(grade(xy(*m['pivotWGS84'])+common_shift-[1110,1070])-m['kotvaBpv'] for f,m,src,shift in man.values())+.40
assert 'block_17_12' not in collisions['blocks']
replacement_records=[];all_ranges=[]
for group in [['BU.29274617','BU.29274616','BU.29274615'],['BU.29274592','BU.29274593']]:
 assert not any(set(group)&set(old) for old in atomic);atomic.append(group)
report=[]
for id,(batch,mid,digest,block,start,end) in selection.items():
 f,m,src,shift0=man[id];assert mid not in {r[0] for r in rows} and id not in {r[6] for r in rows} and mid not in lod
 # Keep the actual source validation state; this is a reviewed game approximation, not release of the source study.
 assert m['sourceValidationStatus']=='PARTIAL_SOURCE_ONLY' and m['releaseGate'].startswith('BLOCKED_') and m['autoImport'] is False
 g=next(f.parent.glob('*.glb.gz')).read_bytes();assert sha(g)==m['compressedSHA256'];b=gzip.decompress(g);assert sha(b)==digest and len(b)==m['bytes']
 qa=next(iter(json.loads(gzip.decompress((f.parent/'source-qa.json.gz').read_bytes())).values()))
 date='2025-09'
 views=[k for k in qa['photoRayQA'] if k['publicPanoramaDate']==date and len(k['rays'])==5 and all(v['intersectedBuildingFootprints'] and v['intersectedBuildingFootprints'][0][1]==m['so'] for v in k['rays'])]
 assert views
 chosen=next((k for k in views if batch==560 and k['panoramaId']=='7heVUkyA_quysnVu5s7PZA'),views[0])
 assert qa['fit']['allError'][1]<.5 and qa['maxOutsideLegalM']<.001
 dest=polys[mid];orig=Polygon(np.array(src.exterior.coords)+common_shift);res=orig.hausdorff_distance(dest);map_iou=orig.intersection(dest).area/orig.union(dest).area
 assert res<.02 and map_iou>.998 and np.linalg.norm(common_shift)<.5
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
 pivot=xy(*m['pivotWGS84'])+common_shift-[1110,1070];datum=common_datum+m['kotvaBpv']
 roof=[];components=[];glazing=[];roof_clearances=[]
 for node in j['nodes']:
  for pr in j['meshes'][node['mesh']]['primitives']:
   attrs=pr['attributes'];pos=acc(attrs['POSITION']).copy();normal=acc(attrs['NORMAL']);idx=acc(pr['indices']).reshape(-1,3)
   mat=j['materials'][pr['material']];pm=mat['pbrMetallicRoughness'];name=mat['name'];tex=None
   assert not set(mat)&{'normalTexture','emissiveTexture','occlusionTexture'} and 'metallicRoughnessTexture' not in pm
   assert mat.get('alphaMode','OPAQUE')=='OPAQUE' and pm.get('baseColorFactor',[1,1,1,1])[3]==1
   if 'baseColorTexture' in pm:
    tex=view(j['images'][j['textures'][pm['baseColorTexture']['index']]['source']]['bufferView']);im=Image.open(io.BytesIO(tex));assert im.width<=2048 and im.height<=2048
   uv=acc(attrs['TEXCOORD_0']) if 'TEXCOORD_0'in attrs else np.zeros((len(pos),2));assert tex is None or 'TEXCOORD_0'in attrs
   if name in ('roof','lowSurface'):
    for tri in pos[idx]:
     q=Polygon(tri[:,[0,2]])
     if q.area<1e-8:continue
     plane=np.linalg.solve(np.c_[tri[:,[0,2]],np.ones(3)],tri[:,1]);roof.append((q,plane,tri.copy(),name))
     roof_clearances.extend([float(v[1]+datum-grade(v[[0,2]]+pivot)) for v in tri])
   if 'glass' in name.lower():glazing.extend([float(v[1]+datum-grade(v[[0,2]]+pivot)) for v in pos])
   components.append((name,pos,normal,idx,uv,mat,pm,tex))
 assert min(glazing,default=10.)>.10 and min(roof_clearances)>.05 and .0<datum-grade(pivot)<.75,(id,min(glazing),min(roof_clearances),datum-grade(pivot))
 whole=union_all([q for q,_,_,_ in roof]);roof_global=Polygon(np.array(whole.exterior.coords)+pivot+[1110,1070]) if whole.geom_type=='Polygon' else union_all([Polygon(np.array(q.exterior.coords)+pivot+[1110,1070]) for q in whole.geoms])
 riou=roof_global.intersection(dest).area/roof_global.union(dest).area;assert riou>.998 and abs(sum(q.area for q,_,_,_ in roof)-whole.area)<.001
 ov={}
 for i in tree.query(roof_global):
  k=keys[i]
  if k==mid:continue
  inc=roof_global.intersection(polys[k]).area-dest.intersection(polys[k]).area
  if inc>.001:ov[k]=inc
 assert max(ov.values(),default=0)<.1,(id,ov)
 mnx,mnz,mxx,mxz=orig.union(dest).bounds;xx,zz=np.meshgrid(np.arange(int(mnx)-2,int(mxx)+3)+.5,np.arange(int(mnz)-2,int(mxz)+3)+.5)
 inside=contains_xy(orig,xx,zz);old=contains_xy(dest,xx,zz);mask=road_mask[(zz+738).astype(int),(xx-40).astype(int)];road=np.isin(mask,[90,165,255]);sample=mask[inside]
 assert len(sample)>100 and not (inside&~old&road).any()
 oldroad=int(np.count_nonzero(old&road));newroad=int(np.count_nonzero(inside&road));assert oldroad==newroad
 # Modest source meshes preserve all details in both tiers; distance streaming remains active.
 surfaces=[];materials={};runs=[];far_faces=0;basecover=[];moved=0;lod_reduced={};removed_degenerate=0
 # Extend only the lowest structural vertex per XZ; never collapse the upper
 # base strip onto its own foundation bottom.
 bottom={}
 for name,pos,*_ in components:
  if name not in ('neutral','baseSmooth','stoneClad','stoneBase','stucco'):continue
  for pt in pos:
   if pt[1]<=-.048:
    key=tuple(np.round(pt[[0,2]],4));bottom[key]=min(bottom.get(key,1e9),float(pt[1]))
 for name,pos,normal,idx,uv,mat,pm,tex in components:
  orig_tri=pos[idx].copy();orig_ok=np.linalg.norm(np.cross(orig_tri[:,1]-orig_tri[:,0],orig_tri[:,2]-orig_tri[:,0]),axis=1)>1e-7
  if name in ('neutral','baseSmooth','stoneClad','stoneBase','stucco'):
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
 # Structural collision roof from source triangles plus exterior walls and
 # step risers; internal planar triangle edges are not turned into walls.
 cf=[];segments=union_all([set_precision(q,.0001).boundary for q,_,_,_ in roof]);wall_segments=[]
 def emit(arr,a,b,c):
  if np.linalg.norm(np.cross(np.array(b)-a,np.array(c)-a))>1e-7:arr.extend([list(a),list(b),list(c)])
 def Y(plane,q):return float(plane@np.r_[q,1.])
 def v(q,y):return [float(q[0]),float(y),float(q[1])]
 for q,pl,tri,name in roof:emit(cf,*tri)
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
  if best is None or L>best[0]:best=(L,start0,end0,c,out)
 assert best,(id,'no exterior wall probe')
 _,a,b0,c,out=best;wall_start=a+pivot;wall_end=b0+pivot
 payload=(np.array(cf,dtype='<f4')+np.array([pivot[0],datum,pivot[1]],dtype='<f4')).astype('<f4').tobytes();cpath='collision_'+mid+'.fm';(w/cpath).write_bytes(payload)
 ctri=np.array(cf).reshape(-1,3,3);assert np.isfinite(ctri).all() and len(ctri)>=10
 crec={'mapId':mid,'slot':slot,'pivot':[float(pivot[0]),datum,float(pivot[1])],'file':cpath,'sha256':sha(payload),'triangles':len(ctri),'roadMaskSamplesClear':len(sample)-newroad,'oldRoadMaskCells':oldroad,'newRoadMaskCells':newroad,'newAdditionalRoadMaskCells':0,'sourceOnlyAreaM2':orig.difference(dest).area,'oldOnlyAreaM2':dest.difference(orig).area}
 crec['removedFaces']=int(np.count_nonzero(ixmask));replacement_records.append(crec);all_ranges.append((start,end))
 # Closed inset shadow proxy for each planar roof zone. Separate stepped
 # zones are inset inside the legal source, not a single invented roof slab.
 zones={}
 for q,pl,tri,name in roof:
  key=tuple(np.round(pl,3));zones.setdefault(key,[]).append((q,pl))
 sv=[];shadow_area=0.
 for pieces in zones.values():
  group=union_all([q for q,_ in pieces]);pl=pieces[0][1];geom=group.buffer(-.15,join_style=2)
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
 assert shadow_area/whole.area>.80 and len(sv)//3<max(100,faces*.4),(id,shadow_area/whole.area,len(sv)//3)
 asset='shadow_dot_'+mid+'.fm';vp=np.array(sv);pack.write(asset,[(vp,None,[.4,.4,.4],np.zeros((len(vp),2)),np.arange(len(vp)).reshape(-1,3),b'')])
 shadows['models'][mid]={'asset':asset,'sourceSHA256':sha((w/(mid+'.fm')).read_bytes()),'assetSHA256':sha((w/asset).read_bytes()),'triangleCount':len(sv)//3,'sourceTriangles':faces,'insetM':.15,'lowerRoofM':.15,'footprintCoverage':shadow_area/whole.area}
 # Use documented public panorama station for street camera. No image transferred.
 cam=xy(*chosen['cameraWGS84'])+common_shift-[1110,1070]
 report.append({'id':mid,'modelId':id,'sourceSHA256':digest,'sourceGate':m['releaseGate'],'sourceDate':date+' partial public panorama; legal WFS and measured native roof; current appearance and rear unverified','slot':slot,'block':block,'range':[start,end],'faces':faces,'farFaces':far_faces,'lodReduced':lod_reduced,'surfaces':len(surfaces),'textures':sum(bool(a[-1]) for a in surfaces),'shift':common_shift.tolist(),'residual':res,'legalIoU':map_iou,'roofIoU':riou,'adjacentOverlapIncrease':ov,'lift':datum-grade(pivot),'foundationCover':min(basecover),'foundationExtendedVertices':moved,'removedDegenerate':removed_degenerate,'minRoofAboveGround':min(roof_clearances),'minGlassAboveGround':min(glazing) if glazing else None,'packedSHA256':sha((w/(mid+'.fm')).read_bytes()),'pivot':[float(pivot[0]),datum,float(pivot[1])],'wallProbeXZ':[wall_start.tolist(),wall_end.tolist()],'wallEdge':(best[3]+pivot).tolist(),'wallOut':out.tolist(),'roofProbes':roof_probes,'collision':crec,'shadowTriangles':len(sv)//3,'shadowCoverage':shadow_area/whole.area,'streetCamera':cam.tolist(),'limitations':'Reviewed game approximation only; original PARTIAL_SOURCE_ONLY gate retained; neutral unseen sides, public exterior source date and native mixed-level outliers retained; source geometry only; road mask cells already occupied by old proxy. No private photos included.'})
 # Select a 14m walking path alongside a documented wall, outside every legal
 # building polygon. Actual movement is verified independently in Godot.
 centre=np.array(report[-1]['wallEdge']);direction=np.array(report[-1]['wallOut']);tangent=np.array([-direction[1],direction[0]])
 choices=[]
 for off in [2.4,3.2,4.0,5.0]:
  for n in [4,5,6,7]:
   start0,end0=centre+direction*off-tangent*n,centre+direction*off+tangent*n
   line=LineString([start0+[1110,1070],end0+[1110,1070]])
   distance=min(q.distance(line) for q in polys.values())
   if distance>1.3:choices.append((n,-off,distance,start0,end0))
 assert choices
 n,off,dist,start0,end0=max(choices,key=lambda v:(v[0],v[1]));report[-1]['frontageWalk']=[start0.tolist(),end0.tolist(),float(dist)]
 print(mid,'faces',faces,'far',far_faces,'texture',report[-1]['textures'],'roof',(min(roof_clearances),riou),'shadow',len(sv)//3,'collision',len(ctri),flush=True)
# Shapes for all six owners are checked in one pass, so all other original faces
# (including the existing detailed owner 488) survive byte-for-byte.
pp,nn,cc,uvv,ixx=unpk('block_17_12');mask=np.zeros(len(ixx),bool)
for start,end in all_ranges:
 take=((ixx>=start)&(ixx<end)).all(1);assert not (mask&take).any();mask|=take
retained=pp[ixx[~mask]].astype('<f4').reshape(-1,3).tobytes()
collision_group={'rows':replacement_records,'removedFaces':int(np.count_nonzero(mask)),'retainedFaces':int(np.count_nonzero(~mask)),'retainedSHA256':sha(retained)}
assert sum(x['removedFaces'] for x in replacement_records)==collision_group['removedFaces']
collisions['blocks']['block_17_12']=collision_group
for row in report:row['retainedGroup']={k:v for k,v in collision_group.items() if k!='rows'}
for name,obj in [('zamecke_retail_collisions.fm',collisions),('daisy_import_groups.fm',atomic),('dot_closed_shadow_proxies.fm',shadows),('neighborhood.fm',rows),('new_lod.fm',lod),('block_owners.fm',owners),('legacy_import_pbr.fm',props),('legacy_import_alpha.fm',alpha),('legacy_map_index.fm',maps)]: (w/name).write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')))
(w.parent/'tools/janasvermy122-import-qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,default=float))
