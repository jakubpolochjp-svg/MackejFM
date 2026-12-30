"""Pack the original Kaufland and Hruska exteriors into exact owner slots."""
import argparse,pathlib,json,sys,hashlib,collections,base64,zlib
import numpy as np
from shapely import Polygon,Point,LineString,union_all,STRtree
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--capture',type=pathlib.Path,required=True);ap.add_argument('--prepared',type=pathlib.Path,required=True);ap.add_argument('--project',type=pathlib.Path,required=True);a=ap.parse_args()
r=a.capture;p=a.project;w=p/'world';prep=a.prepared
sys.path.insert(0,str(p/'tools'));import pack
pack.out=w
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=json.loads((r/'zamecke-retail-capture.json').read_text())
assert len(raw)==32 and sum(len(q['ix'])//3 for q in raw)==2019
slots=json.loads((prep/'slots.json').read_text())
assert slots=={'BU.29839942':785,'BU.29274654':786}
oldowners=json.loads((w/'block_owners.fm').read_text())
newowners=json.loads((prep/'godot/world/block_owners.fm').read_text())
assert set(newowners)=={'block_11_9','block_13_8'}
assert all((prep/'godot/world'/(k+'.fm')).read_bytes()==(w/(k+'.fm')).read_bytes() for k in newowners)
oldowners.update(newowners)
src=(prep/'fm-data/world.js').read_text();data=json.loads(json.loads(src.split('JSON.parse(',1)[1].rsplit(')',1)[0]))
by={q[0]:Polygon(q[2][0],q[2][1:]).buffer(0) for q in data['buildings']};allids=list(by);allpolys=list(by.values());tree=STRtree(allpolys)
height=np.frombuffer(zlib.decompress((w/'region.fm').read_bytes()),'<f4').reshape(2017,2049)
def ground(v):
 u=np.clip(v[:,0]-40.,0.,2047.99);z=np.clip(v[:,2]-30.,0.,2015.99);i=u.astype(int);j=z.astype(int)
 return (height[j,i]*(1-u+i)+height[j,i+1]*(u-i))*(1-z+j)+(height[j+1,i]*(1-u+i)+height[j+1,i+1]*(u-i))*(z-j)
g=collections.defaultdict(list)
for q in raw:g[q['owner']].append(q)
assert set(g)==set(slots)
rows=json.loads((w/'neighborhood.fm').read_text());lods=json.loads((w/'new_lod.fm').read_text())
assert len(rows)==len(lods)==784 and not set(slots)&{q[0] for q in rows}
pbr=json.loads((w/'legacy_import_pbr.fm').read_text())
maps=json.loads((w/'legacy_map_index.fm').read_text())
alpha={'schema':1,'models':{}}
original_index=json.loads((w/'map_index.fm').read_text())
m=w/'legacy_maps';m.mkdir(exist_ok=True)
new_images=[];report=[]
names={'BU.29839942':'Kaufland, Revoluční 3470, Frýdek-Místek','BU.29274654':'Hruška, Růžový pahorek 547, Frýdek-Místek'}
for id,slot in sorted(slots.items(),key=lambda x:x[1]):
 poly=by[id];center=poly.centroid
 globalp=np.concatenate([np.asarray(q['p']).reshape(-1,3) for q in g[id]])
 anchor=np.array([center.x-1110,globalp[:,1].min()-41,center.y-1070])
 low=globalp[:,1]<globalp[:,1].min()+.20
 foundation=globalp[low,1]-41-ground(globalp[low]);assert foundation.max()<.05
 groups=collections.defaultdict(list);projection=[]
 for q in g[id]:
  srcp=np.asarray(q['p']).reshape(-1,3);v=srcp-[1110,41,1070]-anchor
  n=np.asarray(q['n']).reshape(-1,3);uv=np.asarray(q['uv']).reshape(-1,2);ix=np.asarray(q['ix'],dtype=np.int32)
  col=np.broadcast_to(np.asarray(q['color']),v.shape).copy()
  if q['vc']:col*=np.asarray(q['vc']).reshape(-1,3)
  tex=base64.b64decode(q['map'].split(',',1)[1]) if q['map'] else b''
  if tex:uv[:,1]=1-uv[:,1]
  assert np.isfinite(v).all() and np.isfinite(n).all() and len(ix)%3==0
  # The source texture and outward winding are preserved, including signs.
  for t in ix.reshape(-1,3):
   pp=Polygon(srcp[t][:,[0,2]])
   if pp.area>1e-6 and pp.is_valid:projection.append(pp)
  groups[(q['roughness'],q['metallic'],q['transparent'],q['opacity'],tex)].append((v,n,col,uv,ix))
 coverage=union_all(projection);iou=coverage.intersection(poly).area/coverage.union(poly).area
 others=[(allids[i],coverage.intersection(allpolys[i]).area) for i in tree.query(coverage) if allids[i]!=id and coverage.intersection(allpolys[i]).area>.01]
 assert iou>.99 and poly.difference(coverage).area<.01 and not others,(id,iou,others)
 parts=[];materials=[];pbrrows={};alpharows={}
 for key,rs in groups.items():
  values=[];indices=[];offset=0
  for v,n,c,uv,ix in rs:values.append(np.column_stack([v,n,c,uv]));indices.append(ix+offset);offset+=len(v)
  v,inv=np.unique(np.concatenate(values),axis=0,return_inverse=True);ix=inv[np.concatenate(indices)]
  rough,metal,transparent,opacity,tex=key;imageKey=None
  if tex:
   digest=sha(tex);imageKey=digest[:24]
   assert imageKey not in original_index
   if imageKey in maps['images']:
    assert maps['images'][imageKey]['sha256']==digest and (m/(imageKey+'.fm')).read_bytes()==tex
   else:
    (m/(imageKey+'.fm')).write_bytes(tex);maps['images'][imageKey]={'sha256':digest,'bytes':len(tex)};new_images.append(imageKey)
  parts.append((v[:,:3],v[:,3:6],v[:,6:9],v[:,9:11],ix,b'@'+imageKey.encode() if tex else b''))
  k=str(len(parts)-1)
  pbrrows[k]={'imageKey':imageKey,'roughness':rough,'metallic':metal}
  if transparent:alpharows[k]={'mode':'BLEND','opacity':opacity,'textured':bool(tex)}
  materials.append(dict(faces=len(ix)//3,vertices=len(v),imageKey=imageKey,roughness=rough,metallic=metal,transparent=transparent,opacity=opacity))
 pack.write(id+'.fm',parts)
 faces=sum(q['faces'] for q in materials);assert faces==sum(len(q['ix'])//3 for q in g[id])
 rows.append([id,names[id],*anchor.tolist(),faces,'LEGACY_HTML_'+id,slot])
 lods[id]=[[] for q in parts];pbr['models'][id]=pbrrows
 if alpharows:alpha['models'][id]=alpharows
 best=None
 for aa,bb in zip(poly.exterior.coords,list(poly.exterior.coords)[1:]):
  aa=np.array(aa);bb=np.array(bb);diff=bb-aa;length=np.linalg.norm(diff)
  if length<4:continue
  q=(aa+bb)/2;out=np.array([-diff[1],diff[0]])/length
  if poly.contains(Point(*(q+out*.4))):out=-out
  start=q+out*2.7;approach=LineString([start,q+out*.05]);blocked=any(allids[int(i)]!=id and allpolys[int(i)].buffer(.4).intersects(approach) for i in tree.query(approach.buffer(.4)))
  if blocked:continue
  if best is None or length>best[0]:best=(length,q,out)
 assert best
 length,q,out=best;start=q+out*2.7;end=q-out*1.1;roof=poly.representative_point()
 report.append(dict(id=id,address=names[id],slot=slot,ownerBlocks=[k for k,v in newowners.items() if slot in v[1::2]],anchor=anchor.tolist(),sourceMeshes=len(g[id]),faces=faces,materials=materials,packedSHA256=sha((w/(id+'.fm')).read_bytes()),mapIoU=iou,foundationGroundDiffM=[float(foundation.min()),float(foundation.max())],projectionMissingM2=poly.difference(coverage).area,projectionExcessM2=coverage.difference(poly).area,otherOverlap=others,roofProbeXZ=[roof.x-1110,roof.y-1070],wallProbeXZ=[(start-[1110,1070]).tolist(),(end-[1110,1070]).tolist()]))
assert len(rows)==786 and sum(q['faces'] for q in report)==2019
assert len(alpha['models'])==1
for f,obj in [('neighborhood.fm',rows),('new_lod.fm',lods),('block_owners.fm',oldowners),('legacy_import_pbr.fm',pbr),('legacy_map_index.fm',maps),('legacy_import_alpha.fm',alpha)]:
 (w/f).write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')))
qa={'schema':1,'legacyHTMLSHA256':sha((r/'Frydek-Mistek.html').read_bytes()),'source':'Direct original kaufland3470Build / hruska547Build capture; original public exterior and texture canvases; no interior. Existing legal closed collision proxy retained pending real physics QA.','newImages':new_images,'objects':report}
(p/'tools/zamecke_retail_qa.json').write_text(json.dumps(qa,indent=2,ensure_ascii=False)+'\n')
print([(x['address'],x['faces'],len(x['materials']),round(x['mapIoU'],5)) for x in report],len(new_images),'new shared source textures')
