"""Pack exact original per-owner photo-verified Mistek square exterior meshes."""
import argparse,pathlib,json,sys,hashlib,collections,base64,zlib
import numpy as np
from shapely import Polygon,Point,LineString,union_all,STRtree
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--capture',type=pathlib.Path,required=True);ap.add_argument('--prepared',type=pathlib.Path,required=True);ap.add_argument('--project',type=pathlib.Path,required=True);a=ap.parse_args();r=a.capture;prep=a.prepared;p=a.project;w=p/'world';sys.path.insert(0,str(p/'tools'));import pack;pack.out=w
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=json.loads((r/'mistek-square-buildings-capture.json').read_text());assert len(raw)==68 and sum(len(q['ix'])//3 for q in raw)==20190
slots=json.loads((prep/'slots.json').read_text());assert len(slots)==14 and set(slots.values())==set(range(752,766))
fallback=prep/'godot/world'
oldowners=json.loads((w/'suburb_owners.fm').read_text());newowners=json.loads((fallback/'suburb_owners.fm').read_text())
assert len(newowners)==4 and all((fallback/(k+'.fm')).read_bytes()==(w/(k+'.fm')).read_bytes() for k in newowners)
assert {slot for v in newowners.values() for slot in v[1::2] if slot}==set(slots.values())
assert not set(oldowners)&set(newowners)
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
rows=json.loads((w/'neighborhood.fm').read_text());assert len(rows)==751 and not set(slots)&{q[0] for q in rows}
lods=json.loads((w/'new_lod.fm').read_text());assert len(lods)==751
legacy_maps={};pbr_models={};report=[]
m=(w/'legacy_maps');m.mkdir(exist_ok=True)
original_index=json.loads((w/'map_index.fm').read_text())
for id,slot in sorted(slots.items(),key=lambda x:x[1]):
 parts=[];materials=[];positions=[];projection=[];mesh_groups=collections.defaultdict(list)
 poly=by[id];center=poly.centroid;cx,cz=center.x-1110,center.y-1070
 source_positions=np.concatenate([np.asarray(q['p']).reshape(-1,3)-[1110,41,1070] for q in g[id]])
 anchor=np.array([cx,source_positions[:,1].min(),cz])
 for q in g[id]:
  point=np.asarray(q['p']).reshape(-1,3)-[1110,41,1070]-anchor
  norm=np.asarray(q['n']).reshape(-1,3);uv=np.asarray(q['uv']).reshape(-1,2);ix=np.asarray(q['ix'],dtype=np.int32)
  col=np.broadcast_to(np.asarray(q['color'],dtype=float),point.shape).copy()
  if q['vc']:col*=np.asarray(q['vc']).reshape(-1,3)
  assert not q['transparent'] and q['opacity']==1.
  tex=base64.b64decode(q['map'].split(',',1)[1]) if q['map'] else b''
  if tex:uv[:,1]=1-uv[:,1]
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
 faces=sum(q['faces'] for q in materials);assert faces==sum(len(q['ix'])//3 for q in g[id])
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
 report.append(dict(id=id,slot=slot,ownerBlocks=[k for k,v in newowners.items() if slot in v[1::2]],anchor=anchor.tolist(),sourceMeshes=len(g[id]),faces=faces,materials=materials,packedSHA256=sha((w/(id+'.fm')).read_bytes()),mapIoU=iou,foundationMaxDeltaM=float(foundation.max()),sourceExcessM2=coverage.difference(poly).area,roofProbeXZ=[center.x-1110,center.y-1070],wallProbeXZ=[(q+out*2.-[1110,1070]).tolist(),(q-out*1.-[1110,1070]).tolist()]))
assert len(rows)==765 and sum(q['faces'] for q in report)==20190 and len(legacy_maps)==8
for fname,obj in [('neighborhood.fm',rows),('new_lod.fm',lods),('suburb_owners.fm',oldowners),('legacy_import_pbr.fm',{'schema':1,'models':pbr_models}),('legacy_map_index.fm',{'schema':1,'images':legacy_maps})]:
 (w/fname).write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')))
qa={'schema':1,'legacyHTMLSHA256':sha((r/'Frydek-Mistek.html').read_bytes()),'source':'actual original outerWorld per-owner runtime capture; Mistek square explicit photo-verified facades without known through-arcade flag, closed legal proxies retained; no redesign','objects':report,'sharedImages':legacy_maps,'unchangedFallbackBlocks':sorted(newowners),'sourceMeshes':68,'faces':20190}
(p/'tools/mistek_square_buildings_qa.json').write_text(json.dumps(qa,indent=2,ensure_ascii=False)+'\n')
print('14 models',len(legacy_maps),'shared original images,',sum(q['faces'] for q in report),'triangles')
