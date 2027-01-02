"""Reviewed source visual replacement, originally POST648/651/655.
Input is private source archive directory, never committed. Preserve old physics
and exact fallback mesh ranges; align the independent legal profile to existing
game coordinates using a measured rigid translation. Do not clear source HOLDs.
"""
from pathlib import Path
import numpy as np,json,zlib,struct,hashlib,sys,io
from shapely import Polygon,Point,STRtree,points,covers,union_all
from PIL import Image
import pack
w=pack.out; p=Path(sys.argv[1]); read=lambda q:json.loads(Path(q).read_text());sha=lambda b:hashlib.sha256(b).hexdigest()
raw=json.loads(json.loads((pack.src/'world.js').read_text().split('JSON.parse(')[1].split(');')[0]))
outer=json.loads(json.loads((pack.src/'outer.js').read_text().split('JSON.parse(')[1].split(');')[0]))
polys={r[0]:Polygon(r[2][0],r[2][1:]).buffer(0) for r in raw['buildings']}
for a,h,_,_,name,i in outer['b']:
 if len(a)>=6:polys.setdefault('OB.'+str(i),Polygon(np.array(a).reshape(-1,2)/10.).buffer(0))
keys=list(polys);tree=STRtree(list(polys.values()))
groups=dict(read(w/'blocks.fm')+read(w/'suburbs.fm'));owners=read(w/'suburb_owners.fm');inner=read(w/'block_owners.fm')
rows=read(w/'neighborhood.fm');lod=read(w/'new_lod.fm');props=read(w/'legacy_import_pbr.fm');alpha=read(w/'legacy_import_alpha.fm');maps=read(w/'legacy_map_index.fm')
region=np.frombuffer(zlib.decompress((w/'region.fm').read_bytes()),'<f4').reshape(2017,2049)
east=np.frombuffer(zlib.decompress((w/'outer.fm').read_bytes()),'<f4').reshape(1921,3201)
def grade(pt):
 x,z=pt+[1110,1070]
 if 40<=x<2088 and 30<=z<2046:a,u,v=region,x-40,z-30
 else:a,u,v=east,(x-40)/2,(z+738)/2
 i,j=int(u),int(v);u-=i;v-=j
 return float((a[j,i]*(1-u)+a[j,i+1]*u)*(1-v)+(a[j+1,i]*(1-u)+a[j+1,i+1]*u)*v)
west,south,est,north=raw['bounds']
def xy(lo,la):return np.array([(lo-west)*raw['width']/(est-west),(north-la)*raw['depth']/(north-south)])
def unpk(k):
 data=zlib.decompress((w/(k+'.fm')).read_bytes()[8:]);arr=[]
 for d,n in [('f',3),('f',3),('B',4),('f',2),('i',3)]:
  size=struct.unpack_from('<I',data)[0];arr.append(np.frombuffer(data[4:4+size],d).reshape(-1,n));data=data[4+size:]
 return arr
selection={
'BP-20332688':('BU.29287929','0530dab87a775b18ca7b7fb8f0e4a7f410c2b2e5e7642e9de18b5adc9b301f53','suburb_7_21',0,92),
'BP-27150011':('BU.29888463','bb67c7c7f4e4e56c5bf1b4d20e467d4ff2cd9819e1dbe03fb15c4147f9a68b6c','suburb_8_21',88,124),
'BP-20332645':('OB.47642395','8632190f30a4fedae41f89817504c424bac1496d6dd864099eb512aafb7160b1','suburb_7_22',330,412)
}
report=[];original_len=len(rows)
for id,(mid,digest,block,start,end) in selection.items():
 if id not in sys.argv[2:]:continue
 assert mid not in {r[0] for r in rows} and id not in {r[6] for r in rows} and mid not in lod
 matches=[f for f in p.rglob('manifest.json') if isinstance((d:=read(f)),dict) and d.get('modelId')==id];assert len(matches)==1
 f=matches[0];m=read(f);assert m['sha256']==digest and m['mapId']==mid and m['physicalFootprintIoU']==1.
 g=next(f.parent.glob('*.glb'));b=g.read_bytes();assert sha(b)==digest
 inv=list(read(next(f.parent.glob('inventura*.json'))).values())[0];src=Polygon([xy(*v) for v in inv['wgs84']]);dest=polys[mid];shift=np.array(dest.centroid.coords[0])-np.array(src.centroid.coords[0]);orig=Polygon(np.array(src.exterior.coords)+shift);res=orig.hausdorff_distance(dest);assert res<.10 and np.linalg.norm(shift)<.50,(id,res,shift)
 assert mid in groups[block] and all(mid not in gg for gg in groups.values() if gg!=groups[block])
 # Every triangle inside the chosen contiguous range belongs to its original map parcel; projected coverage exact.
 pp,nn,cc,uvv,ixx=unpk(block);ixmask=((ixx>=start)&(ixx<end)).all(1);used=np.unique(ixx[ixmask]);assert np.array_equal(used,np.arange(start,end));assert not ((ixx>=start)&(ixx<end)).any(1)[~ixmask].any()
 xz=pp[:,[0,2]]+[1110,1070];assert covers(dest.buffer(.004),points(xz[start:end])).all()
 roof=union_all([q for tri in ixx[ixmask] if (q:=Polygon(xz[tri])).area>1e-6]);assert roof.intersection(dest).area/roof.union(dest).area>.9999
 # Source meshes contain no node transform; use glTF coordinates directly.
 n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);data=b[28+n:];assert all(not set(a)&{'matrix','translation','rotation','scale','children'} for a in j['nodes'])
 def view(i):
  v=j['bufferViews'][i];assert v['buffer']==0;s=v.get('byteOffset',0);return data[s:s+v['byteLength']]
 def acc(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];assert 'byteStride' not in v and not a.get('sparse')
  return np.frombuffer(view(a['bufferView']),{5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],count=a['count']*{'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
 pivot=xy(*m['pivot'])+shift-[1110,1070];components=[];roofpieces=[];clearances=[]
 for node in j['nodes']:
  mesh=j['meshes'][node['mesh']]
  for pr in mesh['primitives']:
   attrs=pr['attributes'];pos=acc(attrs['POSITION']).copy();normal=acc(attrs['NORMAL']);idx=acc(pr['indices']).reshape(-1,3)
   mat=j['materials'][pr['material']];pm=mat['pbrMetallicRoughness'];name=mat['name'];tex=None
   assert not set(mat)&{'normalTexture','emissiveTexture','occlusionTexture'} and 'metallicRoughnessTexture' not in pm
   if 'baseColorTexture' in pm:
    tex=view(j['images'][j['textures'][pm['baseColorTexture']['index']]['source']]['bufferView'])
    im=Image.open(io.BytesIO(tex));assert im.width<=2048 and im.height<=2048
   uv=acc(attrs['TEXCOORD_0']) if 'TEXCOORD_0'in attrs else np.zeros((len(pos),2));assert tex is None or 'TEXCOORD_0'in attrs
   # Only sub-decimetre map residual, no façade rescaling or snap. Source footprint remains exact.
   if name.startswith('roof') and name!='roof_frame':
    roofpieces += [q for tri in pos[idx] if (q:=Polygon(tri[:,[0,2]]+pivot+[1110,1070])).area>1e-6]
   if 'glass' in name.lower():
    clearances += [float(v[1]-grade(v[[0,2]]+pivot)) for v in pos]
   components.append((name,pos,normal,idx,uv,mat,pm,tex))
 proj=union_all(roofpieces);riou=proj.intersection(dest).area/proj.union(dest).area
 # Roof may include sub-decimetre eave geometry; overlap increase with adjacent parcels must remain bounded.
 ov={}
 for i in tree.query(proj):
  k=keys[i]
  if k==mid:continue
  inc=proj.intersection(polys[k]).area-dest.intersection(polys[k]).area
  if inc>.001:ov[k]=inc
 print(id,'map residual',res,'roof overlap',riou,'neighbor increase',ov,flush=True)
 assert riou>.975 and max(ov.values(),default=0)<.22,(id,riou,ov)
 datum=max(grade(pivot),.10-min(clearances,default=10.))
 assert datum-grade(pivot)<1.20,(id,datum,grade(pivot))
 surfaces=[];materials={};trans={};runs=[];roofprobe=dest.representative_point();lowest=min(float(a[1][:,1].min()) for a in components);basecover=[]
 for name,pos,normal,idx,uv,mat,pm,tex in components:
  for k in np.flatnonzero(pos[:,1]<lowest+.012):
   pt=pos[k];pt[1]=min(pt[1],grade(pt[[0,2]]+pivot)-datum-.26);basecover.append(grade(pt[[0,2]]+pivot)-datum-pt[1])
  tris=pos[idx];ok=np.linalg.norm(np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]),axis=1)>1e-7;idx=idx[ok];assert len(idx)>0
  key=sha(tex)[:24] if tex else None
  if tex:
   target=w/'legacy_maps'/(key+'.fm')
   if target.exists():assert target.read_bytes()==tex
   else:target.write_bytes(tex)
   maps['images'][key]={'sha256':sha(tex),'bytes':len(tex)}
  i=len(surfaces);factor=pm.get('baseColorFactor',[1,1,1,1]);surfaces.append((pos,normal,np.array(factor[:3]),uv,idx,b'@'+key.encode() if key else b''))
  materials[str(i)]={'imageKey':key,'roughness':float(pm.get('roughnessFactor',1)),'metallic':float(pm.get('metallicFactor',1))}
  mode=mat.get('alphaMode','OPAQUE')
  if mode!='OPAQUE':trans[str(i)]={'mode':mode,'opacity':factor[3],'textured':bool(tex)}
  if mode=='MASK':trans[str(i)]['cutoff']=mat.get('alphaCutoff',.5)
  # Preserve all source detail at current near/far mesh distances; normal distance streaming remains active.
  runs.append([])
 assert basecover and min(basecover)>.25
 pack.write(mid+'.fm',surfaces)
 slot=len(rows)+1;rr=owners.get(block,[])
 # convert original sparse owner ranges to explicit events, only override target zero range.
 events=dict(zip(rr[::2],rr[1::2]))
 def owner(k):return next((v for a,v in sorted(events.items(),reverse=True) if a<=k),0)
 assert all(owner(k)==0 for k in [start,end-1]) and all(v==0 for a,v in events.items() if start<a<end)
 old_end=owner(end);events[start]=slot
 if end<len(pp):events[end]=old_end
 owners[block]=[x for item in sorted(events.items()) for x in item]
 faces=sum(len(a[4]) for a in surfaces);rows.append([mid,m['address'],float(pivot[0]),datum,float(pivot[1]),faces,id,slot]);lod[mid]=runs
 props['models'][mid]=materials
 if trans:alpha['models'][mid]=trans
 geom=read(f.parent/'trzni-geometry.json');ax=read(f.parent/'axes-rotated.json')
 A=np.array([ax['u'],ax['v']]).T
 front=np.array(geom['frontEdge'])@A.T;front[:,1]*=-1
 c=front.mean(0)+pivot;dd=front[1]-front[0];normal=np.array([dd[1],-dd[0]])/np.linalg.norm(dd)
 if dest.contains(Point(c+normal*.4+[1110,1070])):normal=-normal
 wall_start=c+normal*3.;wall_end=c-normal*2.
 assert not dest.contains(Point(wall_start+[1110,1070])) and dest.contains(Point(wall_end+[1110,1070]))
 report.append({'wallProbeXZ':[wall_start.tolist(),wall_end.tolist()],'id':mid,'modelId':id,'sourceSHA256':digest,'sourceDate':m['sourceDate'],'slot':slot,'block':block,'range':[start,end],'faces':faces,'surfaces':len(surfaces),'textures':sum(bool(a[-1]) for a in surfaces),'transparent':len(trans),'shift':shift.tolist(),'residual':res,'roofIoU':riou,'adjacentOverlapIncrease':ov,'lift':datum-grade(pivot),'foundationCover':min(basecover),'packedSHA256':sha((w/(mid+'.fm')).read_bytes()),'probe':[roofprobe.x-1110,roofprobe.y-1070],'pivot':[pivot[0],datum,pivot[1]],'limitations':'Source-only reviewed exterior adaptation, unverified rear neutral; old exact fallback collision retained. No actual current whole-building claim; no private reference photo included.'})
assert len(report)==len(sys.argv[2:]) and len(rows)==original_len+len(report)
for name,obj in [('neighborhood.fm',rows),('new_lod.fm',lod),('suburb_owners.fm',owners),('legacy_import_pbr.fm',props),('legacy_import_alpha.fm',alpha),('legacy_map_index.fm',maps)]: (w/name).write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')))
(w.parent/'tools/post660-import-qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,default=float))
print('PACKED',len(report),sum(x['faces'] for x in report))
