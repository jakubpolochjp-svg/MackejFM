"""Conservative distant detail removal. Preserve every vertex of retained components.
Exact material/UV attributes, no deformation of retained walls or decorative geometry.
"""
import base64,json,pathlib,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
root=pathlib.Path(__file__).resolve().parents[1]
def read(n):return json.loads((root/f'fm-data/square-block-{n:02}.js').read_text().split('=',1)[1].rstrip(';\n'))
def dec(m,k,d,n):return np.frombuffer(base64.b64decode(m[k]),d).reshape(-1,n)
def enc(a,d):return base64.b64encode(np.asarray(a,dtype=d).tobytes()).decode()
def build_lod(m):
 a=np.column_stack([dec(m,'p','<f4',3),dec(m,'n','<f4',3),dec(m,'c','<f4',3),dec(m,'uv','<f4',2)])
 dtype='<u4' if m.get('indexType')=='u32' else '<u2'
 ix=dec(m,'i',dtype,3)
 # Build connectivity across normal, color, and UV seams by welding for analysis only.
 # The exported positions and triangles are never welded or moved.
 u,inv=np.unique(np.round(a[:,:3],4),axis=0,return_inverse=True)
 f=inv[ix];edges=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
 g=coo_matrix((np.ones(len(edges)),(edges[:,0],edges[:,1])),shape=(len(u),len(u)))
 k,labels=connected_components(g,directed=False)
 component=labels[f[:,0]]
 mi=np.full((k,3),np.inf);ma=-mi.copy();np.minimum.at(mi,labels,u);np.maximum.at(ma,labels,u)
 small=np.max(ma-mi,axis=1)<.45
 # Never remove any component touching a textured face, which may be part of a cladding/roof.
 for start,count,slot in m['groups']:
  if slot:small[component[start//3:(start+count)//3]]=False
 keep=~small[component]
 faces=[];groups=[];start=0
 for first,count,slot in m['groups']:
  t=ix[first//3:(first+count)//3][keep[first//3:(first+count)//3]]
  if not len(t):continue
  faces.append(t);groups.append([start,t.size,slot]);start+=t.size
 ix=np.concatenate(faces)
 assert 0<len(ix)<=m['triangles']
 lod=dict(i=enc(ix,dtype),vertices=m['vertices'],referencedVertices=len(np.unique(ix)),triangles=len(ix),groups=groups,maxClusterDeviationM=0,removedComponents=int(small.sum()),componentMaxSpanM=.45)
 if dtype=='<u4':lod['indexType']='u32'
 return lod

def main():
 import argparse,hashlib,os,tempfile
 from import_square_manifest import packed_hash,load_lod
 parser=argparse.ArgumentParser()
 parser.add_argument('--write',action='store_true',help='write only after validation; default dry run')
 args=parser.parse_args()
 reg=json.loads((root/'tools/square-import-registry.json').read_text())
 path=root/'fm-data/square-block-lod.js'
 prefix='window.FM_DATA.squareBlockLod='
 old=load_lod()
 cachepath=root/'tools/square-lod-cache.json'
 cache=json.loads(cachepath.read_text()) if cachepath.exists() else {}
 algorithm=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()
 out={}; nextcache={}; reused=0
 for block in sorted({v['block'] for v in reg['models'].values()}):
  for m in read(block):
   entry=reg['models'][m['modelId']]; key=m['id']
   assert entry['id']==key and entry['block']==block and entry['packedSHA256']==packed_hash(m)
   assert key not in out
   token={'source':entry['packedSHA256'],'algorithm':algorithm}
   if key in old and cache.get(key)==dict(token,lod=packed_hash(old[key])):
    lod=old[key];reused+=1
   else:lod=build_lod(m)
   out[key]=lod;nextcache[key]=dict(token,lod=packed_hash(lod))
 assert len(out)==len(reg['models'])
 if args.write:
  shards={}
  for entry in reg['models'].values():
   n=entry['block'] if entry['block']>=13 else 0
   shards.setdefault(n,{})[entry['id']]=out[entry['id']]
  files=[]
  for n,subset in sorted(shards.items()):
   suffix=f'-{n:02}' if n else ''
   symbol=f'{n:02}' if n else ''
   files.append((path.with_name('square-block-lod'+suffix+'.js'),'window.FM_DATA.squareBlockLod'+symbol+'='+json.dumps(subset,separators=(',',':'))+';\n'))
  for p,content in [*files,(cachepath,json.dumps(nextcache,indent=2)+'\n')]:
   with tempfile.NamedTemporaryFile(mode='w',dir=p.parent,delete=False) as f:f.write(content)
   os.replace(f.name,p)
 print('LOD:',len(out),'reused',reused,'rebuilt',len(out)-reused,'equivalent',out==old,'write',args.write)
if __name__=='__main__':main()
