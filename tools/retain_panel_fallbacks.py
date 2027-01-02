"""Keep the existing game placeholder window rhythm only on previously neutral,
unobserved exterior wall faces of the 7 Anenska source assets. No verified
source face, source geometry, collision or roof is modified. Old block UVs
and vertex colors are transferred by an affine map from the same real map edge.
"""
from pathlib import Path
import sys,json,gzip,struct,zlib,hashlib,io
import numpy as np
from shapely import Polygon,Point,LineString
w=Path(sys.argv[1]);sources=Path(sys.argv[2]);fm=Path(sys.argv[3]);rd=lambda p:json.loads(p.read_text());sha=lambda b:hashlib.sha256(b).hexdigest();report=rd(w.parent/'tools/district142-import-qa.json');raw=json.loads(json.loads((fm/'world.js').read_text().split('JSON.parse(')[1].split(');')[0]));west,south,east,north=raw['bounds']
def xy(lo,la):return np.array([(lo-west)*raw['width']/(east-west),(north-la)*raw['depth']/(north-south)])
def unpack(path):
 h=path.read_bytes();size,count=struct.unpack_from('<II',h);data=zlib.decompress(h[8:]);assert len(data)==size;result=[];k=0
 for _ in range(count):
  raw=[]
  for dt,n in [('f',3),('f',3),('B',4),('f',2),('i',3),('B',1)]:
   l=struct.unpack_from('<I',data,k)[0];k+=4;value=data[k:k+l];k+=l
   raw.append(value if len(raw)==5 else np.frombuffer(value,dt).reshape(-1,n).copy())
  result.append(raw)
 assert k==len(data);return result

def write(path,parts):
 out=io.BytesIO()
 for part in parts:
  for a in part:
   data=a if isinstance(a,bytes) else a.tobytes();out.write(struct.pack('<I',len(data)));out.write(data)
 b=out.getvalue();path.write_bytes(struct.pack('<II',len(b),len(parts))+zlib.compress(b,4));return sha(path.read_bytes())
polys=[];refs=[]
for m,b in zip(report,range(689,696)):
 f=next(sources.rglob(f'batch-{b}/manifest.json'));src=rd(f)['models'][0];p=Polygon([xy(*v)+np.array(m['shift'])-[1110,1070] for v in src['footprintWGS84'][0]]);polys.append(p);refs.append((m,b,f,src,p))
props=rd(w/'legacy_import_pbr.fm');lod=rd(w/'new_lod.fm');shadows=rd(w/'dot_closed_shadow_proxies.fm');registry={'schema':1,'models':{}};total=0
for m,b,f,src,poly in refs:
 path=w/(m['id']+'.fm');assert sha(path.read_bytes())==m['packedSHA256'];parts=unpack(path)
 d=gzip.decompress(next(f.parent.glob('*.glb.gz')).read_bytes());assert sha(d)==m['sourceSHA256'];n=struct.unpack_from('<I',d,12)[0];j=json.loads(d[20:20+n]);neutral=[];i=0
 for node in j['nodes']:
  for pr in j['meshes'][node['mesh']]['primitives']:
   if j['materials'][pr['material']]['name']=='neutral':neutral.append(i)
   i+=1
 assert len(parts)==i and len(neutral)==1;si=neutral[0];pos,norm,col,uv,ix,tex=parts[si];oldpath=w/(m['block']+'.fm');oldparts=unpack(oldpath);assert len(oldparts)==1;pp,nn,cc,uvv,ixx,_=oldparts[0];start,end=m['range'];old=ixx[((ixx>=start)&(ixx<end)).all(1)];
 before_count=len(ix);keep=[];fpos=[];fnorm=[];fcol=[];fuv=[];checked=[];piv=np.array(m['pivot']);
 for ti in ix:
  p3=pos[ti]+piv;xz=p3[:,[0,2]];mid=np.mean(xz,axis=0);cross=np.cross(p3[1]-p3[0],p3[2]-p3[0]);ln=np.linalg.norm(cross);normal=np.mean(norm[ti],axis=0);normal=normal/max(np.linalg.norm(normal),1e-8)
  if ln<1e-7 or abs(normal[1])>.1 or poly.boundary.distance(Point(mid))>.015 or any(q.boundary.distance(Point(mid))<.025 and q.distance(Point(mid))<.025 for q in polys if q is not poly):keep.append(ti);continue
  # Old facade UV affine from exact existing original owner wall. Match both plane
  # normal and horizontal edge to within centimetres, never a new invented grid.
  matches=[]
  for oi in old:
   q3=pp[oi];on=np.mean(nn[oi],axis=0);on=on/max(np.linalg.norm(on),1e-8)
   if abs(on[1])>.1 or np.dot(normal,on)<.98 or np.min(uvv[oi,0])<0:continue
   oxz=q3[:,[0,2]];pair=max(((np.linalg.norm(oxz[a]-oxz[c]),a,c) for a in range(3) for c in range(a+1,3)),key=lambda x:x[0]);L,a,c=pair
   if L<.1:continue
   seg=LineString([oxz[a],oxz[c]]);err=max(seg.distance(Point(v)) for v in xz)
   if err>.05:continue
   tangent=(oxz[c]-oxz[a])/L;M=np.c_[(oxz-oxz[a])@tangent,q3[:,1],np.ones(3)]
   if abs(np.linalg.det(M))<1e-7:continue
   uvcoef=np.linalg.solve(M,uvv[oi]);mapped=np.c_[(xz-oxz[a])@tangent,p3[:,1],np.ones(3)]@uvcoef
   # Preserve original monotonic wall UV mapping, including foundation y<0.
   if not np.isfinite(mapped).all() or np.min(mapped[:,0])<-.05:continue
   # Preserve the old full upper row on the measured source roof height.
   # UV.y=0 (existing ground window phase) remains fixed; shift only the
   # vertical placeholder scale, never positions or verified source openings.
   old_top=float(np.max(uvv[oi,1]));new_top=float(np.max(mapped[:,1]));scale=old_top/new_top
   assert .95<scale<1.08 and abs(old_top-round(old_top))<.05
   mapped[:,1]*=scale
   mapped[:,0]=np.maximum(mapped[:,0],0.);c0=cc[oi];color=np.c_[(xz-oxz[a])@tangent,p3[:,1],np.ones(3)]@np.linalg.solve(M,c0.astype(float));color=np.rint(color).clip(0,255).astype('u1')
   matches.append((err,oi,mapped,color,scale))
  if not matches:keep.append(ti);continue
  err,oi,mapped,color,scale=min(matches,key=lambda a:a[0]);fpos.extend(pos[ti]);fnorm.extend(norm[ti]);fcol.extend(color);fuv.extend(mapped);checked.append({'oldTriangle':oi.tolist(),'sourceTriangle':ti.tolist(),'edgeResidualM':err,'placeholderVerticalScale':scale})
 assert checked and keep,(m['id'],len(checked),len(keep));assert len(checked)+len(keep)==before_count
 parts[si][4]=np.asarray(keep,dtype='<i4');newidx=len(parts);parts.append([np.asarray(fpos,dtype='<f4'),np.asarray(fnorm,dtype='<f4'),np.asarray(fcol,dtype='u1'),np.asarray(fuv,dtype='<f4'),np.arange(len(fpos),dtype='<i4').reshape(-1,3),b'']);before=m['packedSHA256'];newsha=write(path,parts);assert len(parts)==m['surfaces']+1 and sum(len(a[4]) for a in parts)==m['faces']
 lod[m['id']].append([]);props['models'][m['id']][str(newidx)]={'imageKey':None,'roughness':.91,'metallic':0.};shadows['models'][m['id']]['sourceSHA256']=newsha
 m['packedSHA256']=newsha;m['surfaces']=len(parts);m['unverifiedFallback']={'originalPackedSHA256':before,'oldBlockSHA256':sha(oldpath.read_bytes()),'surface':newidx,'triangles':len(checked),'maxMapEdgeResidualM':max(x['edgeResidualM'] for x in checked),'sourceNeutralMaterialIndex':si,'verifiedSourceFacadeUnchanged':True,'originalPlaceholderUVOnly':True,'matches':checked};registry['models'][m['id']]={'sourceSHA256':newsha,'surfaces':[newidx],'triangleCount':len(checked)};total+=len(checked);print(m['id'],'retained original placeholder',len(checked),'unverified triangles; max residual',m['unverifiedFallback']['maxMapEdgeResidualM'])
for name,obj in [('legacy_import_pbr.fm',props),('new_lod.fm',lod),('dot_closed_shadow_proxies.fm',shadows),('dot_neutral_fallbacks.fm',registry)]: (w/name).write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')))
(w.parent/'tools/district142-import-qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,default=float));print('PASS original unverified facade fallback triangles',total)
