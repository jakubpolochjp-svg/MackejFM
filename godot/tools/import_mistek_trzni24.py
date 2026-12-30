"""Pack original Trzni 24 connector facade and source passage collision."""
import argparse,pathlib,json,sys,hashlib,collections,base64,zlib
import numpy as np
from shapely import Polygon,Point,LineString,union_all,STRtree,constrained_delaunay_triangles
from shapely.geometry.polygon import orient
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--capture',type=pathlib.Path,required=True);ap.add_argument('--prepared',type=pathlib.Path,required=True);ap.add_argument('--project',type=pathlib.Path,required=True);a=ap.parse_args();r=a.capture;prep=a.prepared;p=a.project;w=p/'world';sys.path.insert(0,str(p/'tools'));import pack;pack.out=w
sha=lambda b:hashlib.sha256(b).hexdigest()
base_meshes=[q for q in json.loads((r/'mistek-connector-buildings-capture.json').read_text()) if q['owner']=='OB.47636591'];overlays=json.loads((r/'trzni24-facade-capture.json').read_text());raw=base_meshes;assert len(base_meshes)==5 and len(overlays)==1 and sum(len(q['ix'])//3 for q in raw)==42
slots=json.loads((prep/'slots.json').read_text());assert slots=={"OB.47636591":784}
fallback=prep/'godot/world'
oldowners=json.loads((w/'suburb_owners.fm').read_text());newowners=json.loads((fallback/'suburb_owners.fm').read_text())
assert len(newowners)==1 and all((fallback/(k+'.fm')).read_bytes()==(w/(k+'.fm')).read_bytes() for k in newowners)
assert {slot for v in newowners.values() for slot in v[1::2] if slot>=784}==set(slots.values())
for key,v in newowners.items():
 old=oldowners[key];
 # all existing assigned spans preserved; only formerly zero slots change.
 def slot_at(r,i):
  vals=[r[j+1] for j in range(0,len(r),2) if r[j]<=i];return vals[-1] if vals else 0
 for i in set(old[::2]+v[::2]):
  assert slot_at(old,i)==0 or slot_at(old,i)==slot_at(v,i)
oldowners.update(newowners)
src=(prep/'fm-data/outer.js').read_text();outer=json.loads(json.loads(src.split('JSON.parse(')[1].split(');')[0]))
by={f'OB.{q[5]}':Polygon(np.asarray(q[0]).reshape(-1,2)/10).buffer(0) for q in outer['b']}
allids=list(by);allpolys=list(by.values());tree=STRtree(allpolys)
h=np.frombuffer(zlib.decompress((w/'outer.fm').read_bytes()),'<f4').reshape(1921,3201)
def ground(v):
 u=(v[:,0]+1070)/2;z=(v[:,2]+1808)/2;i=u.astype(int);j=z.astype(int)
 return (h[j,i]*(1-u+i)+h[j,i+1]*(u-i))*(1-z+j)+(h[j+1,i]*(1-u+i)+h[j+1,i+1]*(u-i))*(z-j)
g=collections.defaultdict(list)
for q in raw:g[q['owner']].append(q)
assert set(g)==set(slots)
rows=json.loads((w/'neighborhood.fm').read_text());assert len(rows)==783 and not set(slots)&{q[0] for q in rows}
lods=json.loads((w/'new_lod.fm').read_text());assert len(lods)==783
legacy_maps=json.loads((w/'legacy_map_index.fm').read_text())['images'];pbr_models=json.loads((w/'legacy_import_pbr.fm').read_text())['models'];report=[];collisions=collections.defaultdict(list)
m=(w/'legacy_maps');m.mkdir(exist_ok=True)
original_index=json.loads((w/'map_index.fm').read_text())
for id,slot in sorted(slots.items(),key=lambda x:x[1]):
 parts=[];materials=[];positions=[];projection=[];mesh_groups=collections.defaultdict(list)
 poly=by[id];center=poly.centroid;cx,cz=center.x-1110,center.y-1070
 source_positions=np.concatenate([np.asarray(q['p']).reshape(-1,3)-[1110,41,1070] for q in g[id]])
 anchor=np.array([cx,source_positions[:,1].min(),cz])
 roof_clipped=0.
 for q in g[id]:
  point=np.asarray(q['p']).reshape(-1,3)-[1110,41,1070]-anchor
  norm=np.asarray(q['n']).reshape(-1,3);uv=np.asarray(q['uv']).reshape(-1,2);ix=np.asarray(q['ix'],dtype=np.int32)
  col=np.broadcast_to(np.asarray(q['color'],dtype=float),point.shape).copy()
  if q['vc']:col*=np.asarray(q['vc']).reshape(-1,3)
  assert not q['transparent'] and q['opacity']==1.
  tex=base64.b64decode(q['map'].split(',',1)[1]) if q['map'] else b''
  if tex:uv[:,1]=1-uv[:,1]
  # Original Trzni 25 generated roof quads cross two neighboring cadastral
  # owners by more than 35 square metres. Clip only this source roof plane
  # to its true original owner, carrying the original height, UV and
  # material by barycentric interpolation; all other source geometry stays.
  if id=='OB.47636590' and len(ix)==12 and tex:
   attrs=np.column_stack([point,norm,col,uv]);generated=[]
   for tri in ix.reshape(-1,3):
    v=attrs[tri];xz=(v[:,:3]+anchor+[1110,41,1070])[:,[0,2]]
    original=Polygon(xz)
    assert original.area>1e-6
    clipped=original.intersection(poly);roof_clipped+=original.area-clipped.area
    if clipped.area<1e-7:continue
    for piece in constrained_delaunay_triangles(clipped).geoms:
     if piece.area<1e-7:continue
     xy=np.array(orient(piece,sign=1. if original.exterior.is_ccw else -1.).exterior.coords[:3])
     bary=np.linalg.solve(np.vstack([xz.T,np.ones(3)]),np.vstack([xy.T,np.ones(3)])).T
     generated.append(bary@v)
   assert generated and roof_clipped>30.
   v=np.concatenate(generated);point=v[:,:3];norm=v[:,3:6];norm/=np.linalg.norm(norm,axis=1,keepdims=True);col=v[:,6:9];uv=v[:,9:11];ix=np.arange(len(v),dtype=np.int32)
  key=(q['roughness'],q['metallic'],tex)
  mesh_groups[key].append((point,norm,col,uv,ix))
  v=point+anchor+[1110,41,1070]
  for t in ix.reshape(-1,3):
   pp=Polygon(v[t][:,[0,2]])
   if pp.area>1e-6 and pp.is_valid:projection.append(pp)
 coverage=union_all(projection);iou=coverage.intersection(poly).area/coverage.union(poly).area
 assert iou>.95 and poly.difference(coverage).area<.01,(id,iou)
 low=source_positions[:,1]<anchor[1]+.04
 foundation=source_positions[low,1]-ground(source_positions[low]);assert foundation.max()<.05,(id,foundation.max())
 pbr={}
 for key,rs in mesh_groups.items():
  values=[];indices=[];offset=0
  for v,n,c,uv,ix in rs:values.append(np.column_stack([v,n,c,uv]));indices.append(ix+offset);offset+=len(v)
  v,inv=np.unique(np.concatenate(values),axis=0,return_inverse=True);ix=inv[np.concatenate(indices)]
  rough,metal,tex=key;imageKey=None
  if tex:
   digest=sha(tex);imageKey=digest[:24];assert imageKey not in original_index
   if imageKey not in legacy_maps:
    (m/(imageKey+'.fm')).write_bytes(tex);legacy_maps[imageKey]={'sha256':digest,'bytes':len(tex)}
   else:assert legacy_maps[imageKey]['sha256']==digest
  parts.append((v[:,:3],v[:,3:6],v[:,6:9],v[:,9:11],ix,b'@'+imageKey.encode() if tex else b''))
  pbr[str(len(parts)-1)]={'imageKey':imageKey,'roughness':rough,'metallic':metal}
  materials.append(dict(faces=len(ix)//3,vertices=len(v),imageKey=imageKey,roughness=rough,metallic=metal))
 pack.write(id+'.fm',parts)
 # Actual original arcade surfaces include their arch, columns, roof,
 # interior wall and floor. Replace only this owner's old solid collision
 # triangles, keeping all other owners and the original city ground intact.
 collision_faces=[]
 for q in base_meshes:
  pos=np.asarray(q['p']).reshape(-1,3)-[1110,41,1070]-anchor
  ix=np.asarray(q['ix'],dtype=np.int32)
  collision_faces.extend(pos[ix.reshape(-1,3)].reshape(-1,3).tolist())
 assert len(collision_faces)//3==42
 collision_data=np.asarray(collision_faces,dtype='<f4').tobytes();filename='arcade_collision_'+id+'.fm';(w/filename).write_bytes(collision_data)
 ownerblock=next(k for k,v in newowners.items() if slot in v[1::2])
 collisions[ownerblock].append(dict(mapId=id,slot=slot,pivot=anchor.tolist(),file=filename,sha256=sha(collision_data),triangles=len(collision_faces)//3))

 faces=sum(q['faces'] for q in materials);source_faces=sum(len(q['ix'])//3 for q in g[id]);assert faces==source_faces or id=='OB.47636590'
 rows.append([id,'Náměstí Svobody, původní fasáda '+id[3:]+', Místek',*anchor.tolist(),faces,'LEGACY_HTML_'+id,slot])
 # anchor list is x,y,z (catalog uses same order)
 lods[id]=[[] for q in parts];pbr_models[id]=pbr
 center=poly.representative_point();best=None
 for aa,bb in zip(poly.exterior.coords,list(poly.exterior.coords)[1:]):
  aa=np.array(aa);bb=np.array(bb);diff=bb-aa;length=np.linalg.norm(diff)
  if length<3:continue
  q=(aa+bb)/2;out=np.array([-diff[1],diff[0]])/length
  if poly.contains(Point(*(q+out*.4))):out=-out
  start=q+out*2.;approach=LineString([start,q+out*.05]);blocked=any(allids[int(i)]!=id and allpolys[int(i)].buffer(.4).intersects(approach) for i in tree.query(approach.buffer(.4)))
  if blocked:continue
  if best is None or length>best[0]:best=(length,q,out)
 length,q,out=best
 report.append(dict(id=id,slot=slot,ownerBlocks=[k for k,v in newowners.items() if slot in v[1::2]],anchor=anchor.tolist(),sourceMeshes=len(g[id]),sourceFaces=source_faces,faces=faces,roofClipM2=roof_clipped,materials=materials,packedSHA256=sha((w/(id+'.fm')).read_bytes()),mapIoU=iou,foundationMaxDeltaM=float(foundation.max()),sourceExcessM2=coverage.difference(poly).area,roofProbeXZ=[center.x-1110,center.y-1070],wallProbeXZ=[(q+out*2.-[1110,1070]).tolist(),(q-out*1.-[1110,1070]).tolist()]))
assert len(rows)==784 and sum(q['sourceFaces'] for q in report)==42 and len(legacy_maps)==10
for fname,obj in [('neighborhood.fm',rows),('new_lod.fm',lods),('suburb_owners.fm',oldowners),('legacy_import_pbr.fm',{'schema':1,'models':pbr_models}),('legacy_map_index.fm',{'schema':1,'images':legacy_maps}),('legacy_arcade_collision_sources.fm',{'schema':1,'blocks':{k:json.loads((w/'legacy_arcade_collision_sources.fm').read_text())['blocks'].get(k,[])+collisions.get(k,[]) for k in set(json.loads((w/'legacy_arcade_collision_sources.fm').read_text())['blocks'])|set(collisions)}})]:
 (w/fname).write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')))
qa={'schema':1,'legacyHTMLSHA256':sha((r/'Frydek-Mistek.html').read_bytes()),'source':'actual original Trzni24 outerWorld per-owner geometry and original base passage collision; extra cosmetic overlay held because of adjacent owner overlap','objects':report,'sharedImages':legacy_maps,'unchangedFallbackBlocks':sorted(newowners),'sourceMeshes':5,'sourceFaces':42,'heldDecorativeOverlay':'Original mkFacade overlap 16.44 m² with adjacent owner OB.47636550; retained only exact original base until separate visual alignment QA.','faces':sum(q['faces'] for q in report),'sourceArcadeRoutes':json.loads((r/'west-arcade-routes.json').read_text()),'sourcePublicWay':json.loads((r/'mistek-square-arcades-source-routes.json').read_text())['way'],'collisionRecords':dict(collisions)}
(p/'tools/mistek_trzni24_qa.json').write_text(json.dumps(qa,indent=2,ensure_ascii=False)+'\n')
print('Trzni24 model',len(legacy_maps),'shared original images,',sum(q['faces'] for q in report),'triangles')
