"""Controlled Godot source-only import of exact reviewed Jiřího z Poděbrad adjacent pair with replacement collision.
No automatic publication and no mutation of the public Daisy source branch.
"""
import base64,gzip,hashlib,io,json,struct,sys,zlib
from pathlib import Path
import numpy as np
from PIL import Image
from shapely import Polygon, STRtree, Point
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import argparse
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--prepared',type=Path,required=True,help='Public source index selection, manifests, gzip files, original world.js and regenerated block owners')
parser.add_argument('--base-project',type=Path,required=True,help='Exact pre-import Godot project')
parser.add_argument('--output-project',type=Path,required=True,help='Isolated work copy of Godot project')
args=parser.parse_args();root=args.prepared.resolve();project=args.output_project.resolve();world_dir=project/'world'
sys.path.insert(0,str(project/'tools'));import pack
pack.out=world_dir
sha=lambda x:hashlib.sha256(x).hexdigest()
idx=json.load(open(root/'selected-low-pair.json'));assert len(idx)==2 and {m['modelId'] for m in idx}=={'BP-20192096','BP-20192100'}
manifest={};docs={};by_source={m['modelId']:m for m in idx}
for m in idx:
 name=Path(m['manifest']).parent.name
 if name not in docs:docs[name]=json.load(open(root/(name+'.json')))
 doc=docs[name]
 for entry in doc['models']:
  assert entry['modelId'] in by_source and not by_source[entry['modelId']]['releaseGate'],name
  manifest[entry['modelId']]=entry
 for candidate in doc.get('atomicReviewPair',[]):assert candidate in by_source
 if 'neighborModelId' in doc:
  assert doc['neighborModelId'] in by_source and doc['neighborFingerprintSHA256']==by_source[doc['neighborModelId']]['sha256']
 assert not doc.get('pairedGroups')
 pairdoc=(root/'pair-714-715-qa.json').read_bytes();assert sha(pairdoc)==doc['pairReview']['qaSHA256'];pairdata=json.loads(pairdoc);assert pairdata['modelSHA256']=={p['modelId']:p['sha256'] for p in idx}
assert set(manifest)==set(by_source)
# Connected review bundle, not 14 arbitrary standalone insertions.
group_ids=[[m['modelId'] for m in idx]]
assert {m for g in group_ids for m in g}==set(manifest) and sum(map(len,group_ids))==len(manifest)
mapgroups=[[by_source[m]['mapId'] for m in g] for g in group_ids if len(g)>1]
base=json.loads(json.loads((root/'fm-data/world.js').read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]));bounds=base['bounds'];w,s,e,n=bounds
xy=lambda lon,lat:((lon-w)*base['width']/(e-w),(n-lat)*base['depth']/(n-s))
maprows={b[0]:b for b in base['buildings']}
outer_source=json.loads(json.loads((root/'fm-data/outer.js').read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]))
for poly,h,_,_,name,ref in outer_source['b']:
 ident='OB.'+str(ref)
 if ident in maprows or len(poly)<6:continue
 q=np.array(poly).reshape(-1,2)/10.;maprows[ident]=[ident,name,[q.tolist()],0,h*.1,False]
mapids=list(maprows);polys=[Polygon(maprows[k][2][0],maprows[k][2][1:]).buffer(0) for k in mapids];tree=STRtree(polys)
region=np.frombuffer(zlib.decompress((world_dir/'region.fm').read_bytes()),'<f4').reshape(2017,2049)
outer=np.frombuffer(zlib.decompress((world_dir/'outer.fm').read_bytes()),'<f4').reshape(1921,3201)
def ground(x,z):
 if not (40<=x<=2088 and 30<=z<=2046):
  a,b=(x-40)*.5,(z+738)*.5;i,j=int(a),int(b);return float((outer[j,i]*(1-a+i)+outer[j,i+1]*(a-i))*(1-b+j)+(outer[j+1,i]*(1-a+i)+outer[j+1,i+1]*(a-i))*(b-j))
 u,v=np.clip(x-40,0,2047.99),np.clip(z-30,0,2015.99);i,j=int(u),int(v);return float((region[j,i]*(1-u+i)+region[j,i+1]*(u-i))*(1-v+j)+(region[j+1,i]*(1-u+i)+region[j+1,i+1]*(u-i))*(v-j))
baseworld=args.base_project.resolve()/'world'
rows=json.load(open(baseworld/'neighborhood.fm'));assert len(rows)==765
lods=json.load(open(baseworld/'new_lod.fm'));assert len(lods)==765
oldowners=json.load(open(baseworld/'suburb_owners.fm'));preparedowners=json.load(open(root/'godot/world/suburb_owners.fm'));newowners=dict(oldowners);k='suburb_24_16';newowners[k]=[{752:766,753:767}.get(v,v) if i%2 else v for i,v in enumerate(preparedowners[k])]
affected={k for k in newowners if newowners[k]!=oldowners.get(k)}
assert affected=={'suburb_24_16'}
assert all((root/'godot/world'/f'{k}.fm').read_bytes()==(baseworld/f'{k}.fm').read_bytes() for k in affected)
assert {int(v[i]) for k,v in newowners.items() for i in range(1,len(v),2) if v[i]>=766}==set(range(766,768))
assert not any(m['mapId'] in {r[0] for r in rows} for m in idx)
anchors={}
for group in group_ids:
 first=manifest[group[0]];px,pz=xy(*first['pivotWGS84']);datum=ground(px,pz);bpv=first['kotvaBpv']
 for id in group:anchors[id]=(datum,bpv)
report={'schema':1,'sourceCommit':'2797c238e449a7c8bc57481793f96ec4e8dbb31f','baseProject':'da41172993a819002b61ba8084129b41533963da','modelSelection':'Manual special review of the exact 714/715 pair with documented lower map IoU and source geometric evidence. Both original fallback collision ranges are removed, replaced by exact imported exterior collision plus low legal-envelope barrier; no source gates changed. Unseen facades remain neutral.','groups':mapgroups,'pairGeometryQA':pairdata,'sourceGroupQA':{k:{kk:vv for kk,vv in v.items() if kk not in ('models','schema','source','batch')} for k,v in docs.items()},'changedFallbackBlocks':sorted(affected),'models':[]}
newpbr=json.load(open(baseworld/'daisy_import_pbr.fm'))['models'];collision_records=[]
road_mask=np.asarray(Image.open(baseworld/'routes.fm'))
for order,m in enumerate(idx):
 info=manifest[m['modelId']];id=m['mapId'];assert info['mapPreflight']['id']==id and info['autoImport'] is False and not m['releaseGate'] and not m['fallbackIds'] and info['yaw']==0 and info['fingerprintSHA256']==m['sha256']
 legal=Polygon([xy(*v) for v in info['footprintWGS84'][0]]);p=polys[mapids.index(id)]; overlap=legal.intersection(p).area/legal.union(p).area;assert info['mapPreflight']['status']=='reviewed_pair_714_715' and .79<overlap<.92 and abs(overlap-info['mapPreflight']['iou'])<.00005,(id,overlap)
 minx,minz,maxx,maxz=legal.bounds;xx,zz=np.meshgrid(np.arange(int(minx)-2,int(maxx)+3)+.5,np.arange(int(minz)-2,int(maxz)+3)+.5);from shapely import contains_xy;inside=contains_xy(legal,xx,zz);sample=road_mask[(zz[inside]+738).astype(int),(xx[inside]-40).astype(int)];assert len(sample)>50 and not np.isin(sample,[90,165,255]).any(),id
 others=[]
 for i in tree.query(legal):
  if mapids[i]==id:continue
  q=legal.intersection(polys[i]).area/legal.area
  if q>.001:others.append((mapids[i],q))
 assert all(q<.025 for _,q in others),(id,others)
 x,z=xy(*info['pivotWGS84']);anchor,bpv=anchors[m['modelId']];y=anchor+(info['kotvaBpv']-bpv);error=y-ground(x,z);assert abs(error)<1.25,(id,error)
 gz=(root/Path(m['path']).name).read_bytes();assert sha(gz)==m['gzipSHA256']==info['compressedSHA256'];raw=gzip.decompress(gz);assert sha(raw)==m['sha256'] and len(raw)==info['bytes']
 magic,version,length=struct.unpack_from('<4sII',raw);assert (magic,version,length)==(b'glTF',2,len(raw));length,typ=struct.unpack_from('<II',raw,12);assert typ==0x4e4f534a;j=json.loads(raw[20:20+length]);data=raw[28+length:]
 def view(i):
  v=j['bufferViews'][i];assert v['buffer']==0;start=v.get('byteOffset',0);return data[start:start+v['byteLength']]
 def acc(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];assert 'byteStride' not in v and not a.get('sparse');dtype={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']];k={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']];return np.frombuffer(view(a['bufferView']),dtype,a['count']*k,a.get('byteOffset',0)).reshape(-1,k)
 images=[]
 for im in j.get('images',[]):
  source=view(im['bufferView']);photo=Image.open(io.BytesIO(source));photo.thumbnail((384,384),Image.Resampling.LANCZOS);buf=io.BytesIO();assert 'A' not in photo.getbands() or photo.getchannel('A').getextrema()[0]==255;photo.convert('RGB').save(buf,'JPEG',quality=89);images.append(buf.getvalue())
 groups={};floor_points=[];source_faces=0
 for ni in j['scenes'][j.get('scene',0)]['nodes']:
  node=j['nodes'][ni];assert not set(node)&{'matrix','children','rotation','scale','translation'}
  for prim in j['meshes'][node['mesh']]['primitives']:
   assert prim.get('mode',4)==4;attrs=prim['attributes'];pos=acc(attrs['POSITION']).copy();norm=acc(attrs['NORMAL']);indices=acc(prim['indices']).ravel().astype(np.int32);source_faces+=len(indices)//3;assert np.isfinite(pos).all() and np.isfinite(norm).all() and indices.max()<len(pos)
   mat=j['materials'][prim['material']];pbr=mat['pbrMetallicRoughness'];assert mat.get('alphaMode','OPAQUE')=='OPAQUE' and not set(mat)&{'normalTexture','emissiveTexture','occlusionTexture'} and 'metallicRoughnessTexture' not in pbr
   factor=pbr.get('baseColorFactor',[1,1,1,1]);assert factor[3]==1;rough=float(pbr['roughnessFactor']);metal=float(pbr['metallicFactor']);assert metal==0
   texture=j['textures'][pbr['baseColorTexture']['index']]['source'] if 'baseColorTexture' in pbr else -1;assert texture<0 or abs(rough-.84)<1e-6
   uv=acc(attrs['TEXCOORD_0']) if 'TEXCOORD_0' in attrs else np.zeros((len(pos),2));assert texture<0 or 'TEXCOORD_0' in attrs
   key=(texture,round(rough,4),metal);groups.setdefault(key,[]).append((pos,norm,np.broadcast_to(factor[:3],pos.shape),uv,indices))
 # Preserve source roof and upper geometry; extend only the true lowest
 # foundation points using the exact terrain rather than stacking Bpv twice.
 lowest=min(float(v[0][:,1].min()) for group in groups.values() for v in group)
 sink=0.;foundation=0
 parts=[];runs=[];pbrrows={};total=0;plane_positions=[]
 for key,group in sorted(groups.items()):
  tex,rough,metal=key;allv=[];alli=[];off=0
  for pos,norm,color,uv,indices in group:
   low=pos[:,1]<lowest+.02
   for k in np.flatnonzero(low):
    gg=ground(x+pos[k,0],z+pos[k,2])-y-.15
    if gg<pos[k,1]:sink=max(sink,float(pos[k,1]-gg));pos[k,1]=gg;foundation+=1
   combined=np.column_stack([pos,norm,color,uv]);allv.append(combined);alli.append(indices+off);off+=len(pos)
  uniq,inv=np.unique(np.concatenate(allv),axis=0,return_inverse=True);ix=inv[np.concatenate(alli)];total+=len(ix)//3;plane_positions.append(uniq[:,:3]);parts.append((uniq[:,:3],uniq[:,3:6],uniq[:,6:9],uniq[:,9:11],ix,images[tex] if tex>=0 else b''));runs.append([])
  if tex<0:pbrrows[str(len(parts)-1)]={'imageKey':None,'roughness':rough,'metallic':metal}
 # Same conservative component analysis as the existing project: weld
 # positions only for connectivity analysis. Never drop textured components,
 # alter positions or remove entire material surfaces.
 allverts=np.concatenate([q[0] for q in parts]);_,vinv=np.unique(np.round(allverts,4),axis=0,return_inverse=True);faces=[];off=0
 for q in parts:
  faces.append(vinv[q[4].reshape(-1,3)+off]);off+=len(q[0])
 # Bounding coordinates are for the welded connectivity graph only.
 vertices=np.unique(np.round(allverts,4),axis=0);full=np.concatenate(faces);edges=np.vstack([full[:,[0,1]],full[:,[1,2]],full[:,[2,0]]]);graph=coo_matrix((np.ones(len(edges)),(edges[:,0],edges[:,1])),shape=(len(vertices),len(vertices)));nc,labels=connected_components(graph,directed=False)
 lo=np.full((nc,3),np.inf);hi=-lo.copy();np.minimum.at(lo,labels,vertices);np.maximum.at(hi,labels,vertices);small=np.max(hi-lo,axis=1)<.45
 for q,f in zip(parts,faces):
  if q[-1]:small[labels[f[:,0]]]=False
 reduced=0
 for k,(q,f) in enumerate(zip(parts,faces)):
  keep=~small[labels[f[:,0]]]
  if not keep.any() or keep.all():continue
  rr=[]
  for i in np.flatnonzero(keep):
   t=int(i)*3
   if rr and rr[-2]+rr[-1]==t:rr[-1]+=3
   else:rr.extend([t,3])
  runs[k]=rr;reduced+=len(keep)-int(keep.sum())
 assert total==source_faces and sink<3.,(id,total,source_faces,sink)
 packed=pack.write(id+'.fm',parts);lods[id]=runs;newpbr[id]=pbrrows
 allp=np.concatenate(plane_positions)
 # The old low-IoU map proxy cannot be kept as collision. These triangles
 # describe the actual provided external mesh, including roof surfaces.
 # Add low walls on the legally measured footprint to preserve a closed
 # exterior boundary even where visual doorway/window geometry is open.
 collision_faces=[]
 for pp,nn,cc,uv,ix,tex in parts:
  collision_faces.extend(pp[ix.reshape(-1,3)].reshape(-1,3).tolist())
 ring=list(legal.exterior.coords)
 for (a,b),(c,d) in zip(ring,ring[1:]):
  ya=ground(a,b)-y-.25;yb=ground(c,d)-y-.25
  q0=[a-x,ya,b-z];q1=[c-x,yb,d-z];q2=[c-x,yb+2.9,d-z];q3=[a-x,ya+2.9,b-z]
  collision_faces.extend([q0,q1,q2,q0,q2,q3])
 # A source-only region distinguishes the corrected collision from the old
 # simplified fallback. Save a reproducible representative roof query.
 new_only=legal.difference(p);probe=new_only.representative_point();assert new_only.area>5.;filename='collision_'+id+'.fm';collision_data=np.asarray(collision_faces,dtype='<f4').tobytes();(world_dir/filename).write_bytes(collision_data)
 rec={'mapId':id,'slot':766+order,'pivot':[x-1110,y,z-1070],'file':filename,'sha256':sha(collision_data),'triangles':len(collision_faces)//3,'sourceOnlyAreaM2':new_only.area,'oldOnlyAreaM2':p.difference(legal).area,'sourceOnlyProbeXZ':[probe.x-1110,probe.y-1070],'roadMaskSamplesClear':len(sample)};collision_records.append(rec)
 report['models'].append({'mapId':id,'modelId':m['modelId'],'address':m['address'],'sourceSHA256':m['sha256'],'gzipSHA256':m['gzipSHA256'],'packedSHA256':sha((world_dir/(id+'.fm')).read_bytes()),'slot':766+order,'pivot':[x-1110,y,z-1070],'mapIoU':overlap,'otherOverlaps':others,'terrainOffsetM':error,'foundationVerticesExtended':foundation,'maxFoundationExtensionM':sink,'surfaces':len(parts),'texturedSurfaces':len(images),'triangles':total,'farTriangles':total-reduced,'bounds':allp.min(0).tolist()+allp.max(0).tolist(),'sourcePBR':pbrrows,'replacementCollision':rec})
 rows.append([id,m['address'],x-1110,y,z-1070,total,m['modelId'],766+order])
# Derive reproducible physical proxy probe positions from true map polygon.
for row in report['models']:
 b=maprows[row['mapId']];poly=Polygon(b[2][0],b[2][1:]);inside=poly.representative_point();row['roofProbeXZ']=[inside.x-1110,inside.y-1070];best=None
 for a,c in zip(poly.exterior.coords,list(poly.exterior.coords)[1:]):
  a=np.array(a);c=np.array(c);v=c-a;l=np.linalg.norm(v)
  if l<3:continue
  q=(a+c)*.5;out=np.array([-v[1],v[0]])/l
  if poly.contains(Point(*(q+out*.4))):out=-out
  if out[0]>-.4:continue
  if best is None or l>best[0]:best=(l,q,out)
 l,q,out=best;start=q+out*3.;end=q-out*2.;row['wallProbeXZ']=[(start-[1110,1070]).tolist(),(end-[1110,1070]).tolist()];row['wallEdgeXZ']=(q-[1110,1070]).tolist();row['fallbackHeightM']=b[4]-b[3]
for name,obj in [('neighborhood.fm',rows),('new_lod.fm',lods),('suburb_owners.fm',newowners),('daisy_import_pbr.fm',{'schema':1,'models':newpbr}),('daisy_import_groups.fm',json.load(open(baseworld/'daisy_import_groups.fm'))+mapgroups),('daisy_collision_sources.fm',{'schema':1,'blocks':{'suburb_24_16':collision_records}})]:(world_dir/name).write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')))
(project/'tools/daisy_import_low_pair_qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False,indent=2))
