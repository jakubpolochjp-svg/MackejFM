"""Generate inexpensive sky-gradient for exact, unique opaque glass colors in plaza GLBs."""
import pathlib,json,base64,struct,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
p=pathlib.Path(__file__).resolve().parents[1]
files={m['modelId']:m['file'] for m in json.loads((p/'square-block-source/manifest-20-12.json').read_text())['models']}
out=json.loads((p/'fm-data/square-gfx-glass.js').read_text().split('=',1)[1].rstrip(';\n'))
for f in sorted((p/'fm-data').glob('square-block-[0-9][0-9].js')):
 for m in json.loads(f.read_text().split('=',1)[1].rstrip(';\n')):
  if not m['name'].startswith('Zámecké nám.'):continue
  glb=p/'square-block-source'/pathlib.Path(files[m['modelId']]).name;b=glb.read_bytes();j=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]])
  mats=j['materials'];colors=[tuple(np.asarray(x.get('pbrMetallicRoughness',{}).get('baseColorFactor',[1,1,1,1])[:3],np.float32)) for x in mats]
  selrgb=[]
  for k,x in enumerate(mats):
   if any(a in x.get('name','').lower() for a in ('sklo','zaskl','glass','proskl','skla','ve skle')) and x.get('alphaMode','OPAQUE')=='OPAQUE' and 'baseColorTexture' not in x.get('pbrMetallicRoughness',{}) and colors.count(colors[k])==1:selrgb.append(colors[k])
  if not selrgb:continue
  pos=np.frombuffer(base64.b64decode(m['p']),'<f4').reshape(-1,3);col=np.frombuffer(base64.b64decode(m['c']),'<f4').reshape(-1,3)
  dtype='<u4' if m.get('indexType')=='u32' else '<u2';ix=np.frombuffer(base64.b64decode(m['i']),dtype).reshape(-1,3)
  solid=next((a for a in m['groups'] if a[2]==0),None)
  if solid is None:continue
  ts=ix[solid[0]//3:(solid[0]+solid[1])//3]
  sel=np.zeros(len(col),bool)
  for rgb in selrgb:sel|=np.all(col==rgb,axis=1)
  tri=ts[sel[ts].all(1)];verts=np.unique(tri)
  if not len(verts):continue
  other=np.concatenate([ix[a//3:(a+c)//3].ravel() for a,c,slot in m['groups'] if slot!=0]) if len(m['groups'])>1 else np.array([],dtype=int)
  if np.intersect1d(verts,other).size:continue
  unique,inv=np.unique(np.round(pos[verts],4),axis=0,return_inverse=True)
  remap=np.full(len(pos),-1);remap[verts]=inv;tt=remap[tri];edge=np.vstack([tt[:,[0,1]],tt[:,[1,2]],tt[:,[2,0]]]);g=coo_matrix((np.ones(len(edge)),(edge[:,0],edge[:,1])),shape=(len(unique),len(unique)))
  n,labels=connected_components(g,directed=False);lo=np.full(n,np.inf);hi=np.full(n,-np.inf);np.minimum.at(lo,labels,unique[:,1]);np.maximum.at(hi,labels,unique[:,1])
  frac=np.clip((unique[:,1]-lo[labels])/np.maximum(.05,hi[labels]-lo[labels]),0,1)
  # Local horizontal coordinate and constant room key across each connected pane.
  uv=np.zeros((len(unique),2),dtype='u1')
  for pane in range(n):
   mask=labels==pane
   xyz=unique[mask]
   axis=0 if np.ptp(xyz[:,0])>=np.ptp(xyz[:,2]) else 2
   uv[mask,0]=np.rint(255*(xyz[:,axis]-xyz[:,axis].min())/max(.05,np.ptp(xyz[:,axis])))
   x,y,z=xyz.mean(axis=0)
   uv[mask,1]=round((m['x']+x)*37+(m['z']+z)*71+y*53)%256
  out[m['id']]={'room':base64.b64encode(uv[inv].tobytes()).decode(),'indices':base64.b64encode(verts.astype(dtype).tobytes()).decode(),'height':base64.b64encode(np.rint(frac[inv]*255).astype('u1').tobytes()).decode(),'vertices':m['vertices'],'panes':n,'triangles':len(tri),'indexType':'u32' if dtype=='<u4' else 'u16'}
  print(m['id'],n,len(verts),flush=True)
(p/'fm-data/square-gfx-glass.js').write_text('window.FM_DATA.squareGfxGlass='+json.dumps(out,separators=(',',':'))+';\n')
