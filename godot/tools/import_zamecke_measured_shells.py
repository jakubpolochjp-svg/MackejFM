"""Replace two unverified procedural facades with measured roof/footprint studies.

Run on the unmodified stage44 project. The official WFS ring and native DMP/DMR
samples are captured in the evidence JSON. No map imagery, photographs or
unknown facade features are embedded. Non-target packed geometry is unchanged.
"""
import argparse,pathlib,json,sys,hashlib,struct,zlib,io
import numpy as np
from PIL import Image
from shapely import Polygon, Point, LineString, STRtree, constrained_delaunay_triangles
from shapely.geometry.polygon import orient
from scipy.ndimage import gaussian_filter
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--project',type=pathlib.Path,required=True)
ap.add_argument('--fm-data',type=pathlib.Path,required=True)
ap.add_argument('--evidence',type=pathlib.Path,required=True)
a=ap.parse_args();p=a.project;w=p/'world'
sys.path.insert(0,str(p/'tools'));import pack
pack.out=w
sha=lambda v:hashlib.sha256(v).hexdigest()
raw=json.loads(a.evidence.read_text());assert raw['schema']==1
world=json.loads(json.loads((a.fm_data/'world.js').read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]))
polys={r[0]:Polygon(r[2][0],r[2][1:]).buffer(0) for r in world['buildings']}
ids=list(polys);tree=STRtree(list(polys.values()))
blocks=json.loads((w/'blocks.fm').read_text())
height=np.frombuffer(zlib.decompress((w/'region.fm').read_bytes()),'<f4').reshape(2017,2049)
def ground(x,z):
 u=np.clip(x-40,0,2047.999);v=np.clip(z-30,0,2015.999);i=int(u);j=int(v);u-=i;v-=j
 return float((height[j,i]*(1-u)+height[j,i+1]*u)*(1-v)+(height[j+1,i]*(1-u)+height[j+1,i+1]*u)*v)
def read_block(path):
 bb=path.read_bytes();size,parts=struct.unpack_from('<II',bb);assert parts==1
 data=zlib.decompress(bb[8:]);assert len(data)==size
 cursor=0;fields=[]
 for _ in range(6):
  n=struct.unpack_from('<I',data,cursor)[0];cursor+=4;fields.append(data[cursor:cursor+n]);cursor+=n
 assert cursor==size
 return bb,fields
def write_block(path,fields):
 data=b''.join(struct.pack('<I',len(b))+b for b in fields)
 path.write_bytes(struct.pack('<II',len(data),1)+zlib.compress(data,4))
def neutral_texture(seed):
 rng=np.random.default_rng(seed);v=rng.normal(size=(128,128))
 broad=gaussian_filter(v,3.,mode='wrap')
 n=np.clip(np.rint(232+3.0*v+13.*broad),216,246).astype('u1')
 b=io.BytesIO();Image.fromarray(np.repeat(n[:,:,None],3,axis=2),'RGB').save(b,format='PNG');return b.getvalue()
roof_tex=neutral_texture(19);wall_tex=neutral_texture(33)
result={};pbr={}
names={'BU.31368843':'Drobný objekt bez čp/če, RÚIAN 99622751','BU.29275440':'Na Štěpnici 2138 (ověřená střecha, fasáda neověřena)'}
for r in raw['records']:
 id=r['mapId'];old=polys[id];legal=Polygon(r['ringGameAbsolute']);assert legal.is_valid and not legal.interiors
 assert legal.intersection(old).area/legal.union(old).area>.98
 assert not any(legal.intersection(polys[ids[i]]).area>1e-5 for i in tree.query(legal) if ids[i]!=id)
 block,owners=next((k,rs) for k,rs in blocks if id in rs)
 assert len(owners)==2 and block not in json.loads((w/'block_owners.fm').read_text())
 neighbor=next(i for i in owners if i!=id);other=polys[neighbor];path=w/(block+'.fm')
 before,fields=read_block(path)
 vp=np.frombuffer(fields[0],'<f4').reshape(-1,3)
 ix=np.frombuffer(fields[4],'<i4').reshape(-1,3)
 # Mesh float32 quantization can differ a few 1e-5 m from source map vertices.
 allxz=vp[:,[0,2]]+[1110,1070]
 def belongs(poly,tri):return all(poly.buffer(.002).covers(Point(*allxz[i])) for i in tri)
 remove=np.array([belongs(old,t) for t in ix]);keep=np.array([belongs(other,t) for t in ix])
 assert (remove^keep).all() and remove.any() and keep.any(),(id,remove.sum(),keep.sum(),len(ix))
 untouched=vp[ix[keep]].reshape(-1,3).astype('<f4').tobytes()
 # Change only the selected owner's indices. Old unused vertices and every
 # other field stay exactly identical, preserving neighbor positions/colors/UV.
 newfields=fields.copy();newfields[4]=ix[keep].astype('<i4').tobytes()
 write_block(path,newfields)
 _,got=read_block(path);assert got==newfields and all(got[i]==fields[i] for i in [0,1,2,3,5])
 assert vp[np.frombuffer(got[4],'<i4')].astype('<f4').tobytes()==untouched
 ring=np.array(r['ringGameAbsolute']);roof=np.array(r['roofBpvAtVertices'])
 cx,cz=r['centroidGameAbsolute'];gy=ground(cx,cz);datum=r['nativeGroundDatumBpv']
 roofY=roof-datum+gy
 baseY=[ground(*pt)-.35 for pt in ring]
 assert np.min(roofY-np.array(baseY))>2.2
 burial=[]
 for i,aa in enumerate(ring):
  j=(i+1)%len(ring);bb=ring[j]
  for t in np.linspace(0,1,max(2,int(np.linalg.norm(bb-aa)*5))):
   burial.append(ground(*(aa*(1-t)+bb*t))-(baseY[i]*(1-t)+baseY[j]*t))
 assert min(burial)>.05

 anchor=np.array([cx-1110,gy,cz-1070])
 mapping={tuple(q):float(h) for q,h in zip(ring,roofY)}
 low={tuple(q):float(h) for q,h in zip(ring,baseY)}
 def xyz(q,y):return np.array([q[0]-1110,y,q[1]-1070])-anchor
 rp=[];ru=[];wp=[];wu=[]
 for tr in constrained_delaunay_triangles(legal).geoms:
  pts=list(orient(tr,sign=-1.).exterior.coords)[:3]
  rp.extend(xyz(q,mapping[tuple(q)]) for q in pts)
  ru.extend([(q[0]-cx,q[1]-cz) for q in pts])
 assert abs(sum(Polygon(np.array(rp)[j:j+3][:,[0,2]]).area for j in range(0,len(rp),3))-legal.area)<1e-5
 wall_ring=list(orient(legal,sign=1.).exterior.coords)
 offset=0.
 for aa,bb in zip(wall_ring,wall_ring[1:]):
  length=np.linalg.norm(np.array(aa)-bb)
  a0,a1,b1,b0=xyz(aa,low[aa]),xyz(aa,mapping[aa]),xyz(bb,mapping[bb]),xyz(bb,low[bb])
  wp.extend([a0,a1,b1,a0,b1,b0])
  wu.extend([(offset,a0[1]),(offset,a1[1]),(offset+length,b1[1]),(offset,a0[1]),(offset+length,b1[1]),(offset+length,b0[1])])
  offset+=length
 def part(verts,uv,color,tex):
  vv=np.asarray(verts);return(vv,None,color,np.asarray(uv)*.8,np.arange(len(vv)),tex)
 # Plain neutral surface is deliberately a working shell, not a reconstruction.
 roofcolor=[.25,.27,.28] if id=='BU.31368843' else [.14,.16,.17]
 wallcolor=[.59,.60,.59] if id=='BU.31368843' else [.53,.54,.53]
 parts=[part(rp,ru,roofcolor,roof_tex),part(wp,wu,wallcolor,wall_tex)]
 meshid='measured_'+id;pack.write(meshid+'.fm',parts)
 pbr[meshid]={'0':{'inlineSHA256':sha(roof_tex),'roughness':.90,'metallic':0},'1':{'inlineSHA256':sha(wall_tex),'roughness':.96,'metallic':0}}
 # Find a simple exterior probe with no adjacent footprint or tree-obscured wall claim.
 best=None
 for aa,bb in zip(wall_ring,wall_ring[1:]):
  aa=np.array(aa);bb=np.array(bb);diff=bb-aa;length=np.linalg.norm(diff)
  if length<2:continue
  q=(aa+bb)/2;normal=np.array([-diff[1],diff[0]])/length
  if legal.contains(Point(*(q+normal*.2))):normal=-normal
  start=q+normal*1.6;end=q-normal*.5
  line=LineString([start,q+normal*.05]).buffer(.18)
  if any(ids[i]!=id and polys[ids[i]].intersects(line) for i in tree.query(line)):continue
  if best is None or length>best[0]:best=(length,start,end)
 assert best
 _,start,end=best
 # Sample a triangle interior and exact plane interpolation for runtime ray.
 tri=list(constrained_delaunay_triangles(legal).geoms)[0];pts=list(tri.exterior.coords)[:3];pp=np.array(pts).mean(axis=0)
 expected=np.mean([mapping[q] for q in pts])
 absroof=np.array(rp)+anchor;abswall=np.array(wp)+anchor
 record=dict(id=id,mesh=meshid,block=block,label=names[id],status='MEASURED_ROOF_AND_FOOTPRINT_ONLY_FACADE_PENDING',anchor=anchor.tolist(),removedTriangles=int(remove.sum()),retainedTriangles=int(keep.sum()),retainedSHA256=sha(untouched),beforeBlockSHA256=sha(before),afterBlockSHA256=sha(path.read_bytes()),meshSHA256=sha((w/(meshid+'.fm')).read_bytes()),roofYRange=[float(min(roofY)),float(max(roofY))],groundYRange=[float(min(baseY)),float(max(baseY))],roofTriangles=len(rp)//3,wallTriangles=len(wp)//3,roofProbeXZ=(pp-[1110,1070]).tolist(),roofProbeY=float(expected),wallProbeXZ=[(start-[1110,1070]).tolist(),(end-[1110,1070]).tolist()],ruianSO=r['ruianSO'],legalIoU=r['legalIoU'],nativeCount=r['nativeCoreCount'],inlierCount=r['inlierCount'],roofPitchDeg=r['pitchDeg'],medianResidualM=r['inlierMedianAbsM'],groundDatumBpv=datum,gameGroundPivotY=gy,foundationSampleCount=len(burial),minimumFoundationBurialM=float(min(burial)))
 result[block]=record
 print(record)
assert len(result)==2
(w/'zamecke_measured_shells.fm').write_text(json.dumps({'schema':1,'blocks':result},ensure_ascii=False,separators=(',',':')))
(w/'zamecke_measured_shells_pbr.fm').write_text(json.dumps({'schema':1,'models':pbr},separators=(',',':')))
(p/'tools/zamecke_measured_evidence.json').write_text(json.dumps(raw,ensure_ascii=False,indent=2)+'\n')
