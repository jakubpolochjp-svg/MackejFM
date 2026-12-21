"""Pack only two explicitly matched GLBs, retaining transforms, UVs and embedded PNGs."""
import pathlib,json,struct,hashlib,base64,numpy as np
root=pathlib.Path(__file__).resolve().parents[1]
src=root/'square-block-source'
world=json.loads(json.loads((root/'fm-data/world.js').read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]))
targets={'BP-20194412':'BU.29274913','BP-20194421':'BU.29274914'}
def enc(a,d):return base64.b64encode(np.asarray(a,dtype=d).tobytes()).decode()
def xy(lon,lat):
 w,s,e,n=world['bounds'];return [(lon-w)*world['width']/(e-w),(n-lat)*world['depth']/(n-s)]
def contains(x,z,r):
 return sum((a[1]>z)!=(b[1]>z) and x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0] for a,b in zip(r,r[1:]+r[:1]))%2
models=[]
for m in json.loads((src/'manifest-20-12.json').read_text())['models']:
 if m['modelId'] not in targets:continue
 b=(src/pathlib.Path(m['file']).name).read_bytes();assert hashlib.sha256(b).hexdigest()==m['fingerprintSHA256'];assert m['yaw']==0
 size=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+size]);raw=b[28+size:]
 def view(i):
  v=j['bufferViews'][i];o=v.get('byteOffset',0);return raw[o:o+v['byteLength']]
 def acc(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];assert 'byteStride' not in v and not a.get('sparse')
  dt={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']];k={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
  return np.frombuffer(view(a['bufferView']),dt,a['count']*k,a.get('byteOffset',0)).reshape(-1,k)
 # Group by texture, all plain colors share a single draw call per building.
 parts={}; images=[]
 for image in j['images']:
  assert image['mimeType']=='image/png';images.append('data:image/png;base64,'+base64.b64encode(view(image['bufferView'])).decode())
 for ni in j['scenes'][j.get('scene',0)]['nodes']:
  node=j['nodes'][ni];assert not set(node)&{'matrix','scale','children'}
  x,y,z,w=node.get('rotation',[0,0,0,1]);R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
  for p in j['meshes'][node['mesh']]['primitives']:
   assert p.get('mode',4)==4
   a=p['attributes'];pos=acc(a['POSITION'])@R.T+node.get('translation',[0,0,0]);norm=acc(a['NORMAL'])@R.T
   mat=j['materials'][p['material']];assert mat.get('alphaMode','OPAQUE')=='OPAQUE'
   br=mat['pbrMetallicRoughness'];color=np.tile(br.get('baseColorFactor',[1,1,1,1])[:3],(len(pos),1))
   slot=0 if 'baseColorTexture' not in br else 1+j['textures'][br['baseColorTexture']['index']]['source']
   uv=acc(a['TEXCOORD_0']) if 'TEXCOORD_0' in a else np.zeros((len(pos),2));assert not slot or 'TEXCOORD_0' in a
   i=acc(p['indices']).ravel();assert i.max()<len(pos)
   parts.setdefault(slot,[]).append((np.column_stack([pos,norm,color,uv]).astype('<f4'),i))
 verts=[];indices=[];groups=[];off=0;start=0
 for slot,pp in sorted(parts.items()):
  a=np.concatenate([p[0] for p in pp]);ix=[];v=0
  for p,i in pp:ix.append(i.astype('uint32')+v);v+=len(p)
  ix=np.concatenate(ix);unique,inv=np.unique(a,axis=0,return_inverse=True);ix=inv[ix]+off
  verts.append(unique);indices.append(ix);groups.append([start,len(ix),slot]);off+=len(unique);start+=len(ix)
 a=np.concatenate(verts);ix=np.concatenate(indices);assert off<65536 and np.isfinite(a).all()
 x,z=xy(*m['pivotWGS84']);id=targets[m['modelId']];old=next(b for b in world['buildings'] if b[0]==id);ring=old[2][0];new=[xy(*p) for p in m['footprintWGS84'][0]]
 # grid overlap test on actual game coordinates
 bb=np.array(ring+new);both=orig=updated=0
 for xx in np.arange(bb[:,0].min(),bb[:,0].max(),.2):
  for zz in np.arange(bb[:,1].min(),bb[:,1].max(),.2):
   o=contains(xx,zz,ring);n=contains(xx,zz,new);both+=o and n;orig+=o;updated+=n
 overlap=both/(orig+updated-both);assert overlap>.75,(id,overlap)
 model=dict(id=id,modelId=m['modelId'],name=m['address'],x=x,z=z,bpv=m['kotvaBpv'],area=m['areaM2'],overlap=round(overlap,4),bounds=[a[:,:3].min(0).tolist(),a[:,:3].max(0).tolist()],p=enc(a[:,:3],'<f4'),n=enc(a[:,3:6],'<f4'),c=enc(a[:,6:9],'<f4'),uv=enc(a[:,9:],'<f4'),i=enc(ix,'<u2'),groups=groups,images=images,vertices=off,triangles=len(ix)//3)
 models.append(model);print(id,model['vertices'],model['triangles'],model['bounds'],overlap)
assert len(models)==2
(root/'fm-data/square-block-02.js').write_text('window.FM_DATA.squareBlock02='+json.dumps(models,ensure_ascii=False,separators=(',',':'))+';\n')
