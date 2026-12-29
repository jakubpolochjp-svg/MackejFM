"""Manifest-driven importer: explicit approved IDs, SHA-256 and exact packed output validation.
Default verifies existing assets; --repack checks legacy equivalence without writing.
New/changed model packing requires explicit approved registry entry and review.
"""
import pathlib,json,struct,hashlib,base64,gzip,numpy as np
root=pathlib.Path(__file__).resolve().parents[1]
src=root/'square-block-source'
world=json.loads(json.loads((root/'fm-data/world.js').read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]))
def enc(a,d):return base64.b64encode(np.asarray(a,dtype=d).tobytes()).decode()
def xy(lon,lat):
 w,s,e,n=world['bounds'];return [(lon-w)*world['width']/(e-w),(n-lat)*world['depth']/(n-s)]
def contains(x,z,r):
 return sum((a[1]>z)!=(b[1]>z) and x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0] for a,b in zip(r,r[1:]+r[:1]))%2
import argparse
def read_source(m,source):
 # Keep existing LFS assets authoritative. Newly staged gzip is lossless,
 # verified against both committed digests, not a substitute for LFS pointers.
 file=source/pathlib.Path(m['file']).name
 if file.is_file():
  data=file.read_bytes()
 else:
  rel=pathlib.Path(m['stagedPath'])
  assert not rel.is_absolute() and '..' not in rel.parts
  stage=(root/rel).resolve()
  assert stage.is_relative_to((root/'incoming-models').resolve()) and stage.name.endswith('.glb.gz')
  compressed=stage.read_bytes()
  assert hashlib.sha256(compressed).hexdigest()==m['compressedSHA256']
  data=gzip.decompress(compressed)
  assert len(data)==m['bytes']
 assert hashlib.sha256(data).hexdigest()==m['fingerprintSHA256']
 return data
def load_lod():
 base=root/'fm-data/square-block-lod.js'
 paths=[base,*sorted(base.parent.glob('square-block-lod-[0-9][0-9].js'))]
 result={}
 for path in paths:
  suffix='' if path==base else path.stem.rsplit('-',1)[1]
  prefix='window.FM_DATA.squareBlockLod'+suffix+'='
  text=path.read_text()
  assert text.startswith(prefix),path
  part=json.loads(text[len(prefix):].rstrip(';\n'))
  assert not (set(result)&set(part)),path
  result.update(part)
 return result
def pack(m,target_id,source,target_ring=None,min_overlap=.75,*,target_rings=None):
 b=read_source(m,source);assert m['yaw']==0
 size=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+size]);raw=b[28+size:]
 def view(i):
  v=j['bufferViews'][i];o=v.get('byteOffset',0);return raw[o:o+v['byteLength']]
 def acc(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];assert 'byteStride' not in v and not a.get('sparse')
  dt={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']];k={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
  return np.frombuffer(view(a['bufferView']),dt,a['count']*k,a.get('byteOffset',0)).reshape(-1,k)
 # Group by texture, all plain colors share a single draw call per building.
 parts={}; images=[]; extra=[]
 for image in j.get('images',[]):
  assert image['mimeType']=='image/png';images.append('data:image/png;base64,'+base64.b64encode(view(image['bufferView'])).decode())
 for ni in j['scenes'][j.get('scene',0)]['nodes']:
  node=j['nodes'][ni];assert not set(node)&{'matrix','children'}
  x,y,z,w=node.get('rotation',[0,0,0,1]);R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
  for p in j['meshes'][node['mesh']]['primitives']:
   assert p.get('mode',4)==4
   a=p['attributes']
   if 'scale' in node:
    scale=np.array(node['scale'],dtype=float);assert np.all(np.abs(scale)>1e-12)
    pos=(acc(a['POSITION'])*scale)@R.T+node.get('translation',[0,0,0])
    norm=(acc(a['NORMAL'])/scale)@R.T
    norm/=np.linalg.norm(norm,axis=1)[:,None]
   else:
    # Preserve the byte-identical legacy path for all original models.
    pos=acc(a['POSITION'])@R.T+node.get('translation',[0,0,0]);norm=acc(a['NORMAL'])@R.T
   mat=j['materials'][p['material']];mode=mat.get('alphaMode','OPAQUE');assert mode in ('OPAQUE','BLEND','MASK')
   br=mat['pbrMetallicRoughness'];color=np.tile(br.get('baseColorFactor',[1,1,1,1])[:3],(len(pos),1))
   slot=0 if 'baseColorTexture' not in br else 1+j['textures'][br['baseColorTexture']['index']]['source']
   uv=acc(a['TEXCOORD_0']) if 'TEXCOORD_0' in a else np.zeros((len(pos),2));assert not slot or 'TEXCOORD_0' in a
   if mode!='OPAQUE':
    spec=dict(image=slot-1,alphaMode=mode,opacity=float(br.get('baseColorFactor',[1,1,1,1])[3]),cutoff=float(mat.get('alphaCutoff',.5)))
    if spec not in extra:extra.append(spec)
    slot=1+len(images)+extra.index(spec)
   i=acc(p['indices']).ravel();assert i.max()<len(pos)
   if 'scale' in node and np.prod(scale)<0:i=i.reshape(-1,3)[:,[0,2,1]].ravel()
   parts.setdefault(slot,[]).append((np.column_stack([pos,norm,color,uv]).astype('<f4'),i))
 from novodvorska_detail import DETAIL,infill
 if m["modelId"] in DETAIL:
  parts.setdefault(0,[]).append(infill(m["modelId"]))
 verts=[];indices=[];groups=[];off=0;start=0
 for slot,pp in sorted(parts.items()):
  a=np.concatenate([p[0] for p in pp]);ix=[];v=0
  for p,i in pp:ix.append(i.astype('uint32')+v);v+=len(p)
  ix=np.concatenate(ix);unique,inv=np.unique(a,axis=0,return_inverse=True);ix=inv[ix]+off
  verts.append(unique);indices.append(ix);groups.append([start,len(ix),slot]);off+=len(unique);start+=len(ix)
 a=np.concatenate(verts);ix=np.concatenate(indices);assert off<2**32 and np.isfinite(a).all(); index_type='<u4' if off>65535 else '<u2'
 x,z=xy(*m['pivotWGS84']);id=target_id
 if target_rings is not None:
  assert target_ring is None and len(target_rings)>1 and all(len(r)>=3 for r in target_rings)
  rings=target_rings
 else:
  rings=[target_ring if target_ring is not None else next(b for b in world['buildings'] if b[0]==id)[2][0]]
 new=[xy(*p) for p in m['footprintWGS84'][0]]
 # grid overlap test on actual game coordinates
 bb=np.array([v for ring in rings for v in ring]+new);xx,zz=np.meshgrid(np.arange(bb[:,0].min(),bb[:,0].max(),.2),np.arange(bb[:,1].min(),bb[:,1].max(),.2))
 def raster_mask(poly):
  inside=np.zeros(xx.shape,dtype=bool)
  for a,b in zip(poly,poly[1:]+poly[:1]):
   if a[1]!=b[1]:inside^=((a[1]>zz)!=(b[1]>zz)) & (xx<(b[0]-a[0])*(zz-a[1])/(b[1]-a[1])+a[0])
  return inside
 o=np.logical_or.reduce([raster_mask(ring) for ring in rings]);n=raster_mask(new);both=int((o&n).sum());orig=int(o.sum());updated=int(n.sum())
 overlap=both/(orig+updated-both);assert overlap>min_overlap,(id,overlap)
 model=dict(id=id,modelId=m['modelId'],name=m['address'],x=x,z=z,bpv=m['kotvaBpv'],area=m['areaM2'],overlap=round(overlap,4),bounds=[a[:,:3].min(0).tolist(),a[:,:3].max(0).tolist()],p=enc(a[:,:3],'<f4'),n=enc(a[:,3:6],'<f4'),c=enc(a[:,6:9],'<f4'),uv=enc(a[:,9:],'<f4'),i=enc(ix,index_type),groups=groups,images=images,vertices=off,triangles=len(ix)//3)
 if index_type=='<u4':model['indexType']='u32'
 if extra:model['extraMaterials']=extra
 return model
def packed_hash(m):
 return hashlib.sha256(json.dumps(m,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('--repack',action='store_true',help='check existing models byte-equivalent to importer; no writes')
 args=parser.parse_args()
 reg=json.loads((root/'tools/square-import-registry.json').read_text())
 manifest={m['modelId']:m for m in json.loads((src/reg['sourceManifest']).read_text())['models']}
 known={};area=0
 for block in sorted(set(v['block'] for v in reg['models'].values())):
  prefix=f'window.FM_DATA.squareBlock{block:02}='
  text=(root/f'fm-data/square-block-{block:02}.js').read_text()
  assert text.startswith(prefix),prefix
  for m in json.loads(text[len(prefix):].rstrip(';\n')):
   mid=m['modelId'];assert mid not in known
   entry=reg['models'][mid];sm=manifest[mid]
   assert entry['block']==block and entry['id']==m['id']
   assert entry['sourceSHA256']==sm['fingerprintSHA256']==hashlib.sha256(read_source(sm,src)).hexdigest()
   assert packed_hash(m)==entry['packedSHA256']
   if args.repack:assert packed_hash(pack(sm,entry['id'],src))==entry['packedSHA256'],mid
   known[mid]=entry;area+=m['area']
 assert set(known)==set(reg['models'])
 assert len(set(m['id'] for m in known.values()))==len(known)
 lod=load_lod()
 assert set(lod)==set(m['id'] for m in known.values())
 progress=json.loads((root/'MAP_PROGRESS.json').read_text())
 assert len(known)==progress['integratedTotal'] and abs(area-progress['integratedAreaM2'])<1e-6
 assert reg['sourceModelCount']==progress['sourceModels']
 assert sum(v['triangles'] for v in lod.values())==progress['lod']['farTriangles']
 print('PASS registry/source SHA, packed SHA, script assignment, unique IDs, LOD coverage:',len(known),'area',area,'repack',args.repack)
if __name__=='__main__':main()
