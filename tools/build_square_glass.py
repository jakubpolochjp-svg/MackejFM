"""Glass classification solely from GLB material names/colors and actual packed solid triangles.
Compute static sky-reflection gradient coordinates per connected pane, no new geometry."""
import pathlib,json,base64,struct,hashlib,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
p=pathlib.Path(__file__).resolve().parents[1]
ids={'BU.29274913','BU.29274914','BU.29274915'}
out={}
for f in sorted((p/'fm-data').glob('square-block-0[1-9].js')):
 for m in json.loads(f.read_text().split('=',1)[1].rstrip(';\n')):
  if m['id'] not in ids:continue
  glb=next((p/'square-block-source').glob(m['modelId']+'*.glb'));b=glb.read_bytes();j=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]])
  mats=[x for x in j['materials'] if 'zasklení' in x.get('name','').lower()];assert len(mats)==1
  rgb=np.asarray(mats[0]['pbrMetallicRoughness']['baseColorFactor'][:3],dtype=np.float32)
  assert all(not np.array_equal(np.asarray(x.get('pbrMetallicRoughness',{}).get('baseColorFactor',[1,1,1,1])[:3],np.float32),rgb) for x in j['materials'] if x is not mats[0])
  pos=np.frombuffer(base64.b64decode(m['p']),'<f4').reshape(-1,3)
  col=np.frombuffer(base64.b64decode(m['c']),'<f4').reshape(-1,3)
  ix=np.frombuffer(base64.b64decode(m['i']),'<u2').reshape(-1,3)
  solid=m['groups'][0];assert solid[2]==0
  ts=ix[solid[0]//3:(solid[0]+solid[1])//3]
  sel=np.all(col==rgb,axis=1)
  tri=ts[sel[ts].all(1)];assert len(tri)>0
  verts=np.unique(tri);assert np.array_equal(verts,np.flatnonzero(sel))
  unique,inv=np.unique(np.round(pos[verts],4),axis=0,return_inverse=True)
  remap=np.full(len(pos),-1);remap[verts]=inv
  tt=remap[tri];edge=np.vstack([tt[:,[0,1]],tt[:,[1,2]],tt[:,[2,0]]]);g=coo_matrix((np.ones(len(edge)),(edge[:,0],edge[:,1])),shape=(len(unique),len(unique)))
  n,labels=connected_components(g,directed=False)
  lo=np.full(n,np.inf);hi=np.full(n,-np.inf);np.minimum.at(lo,labels,unique[:,1]);np.maximum.at(hi,labels,unique[:,1])
  frac=np.clip((unique[:,1]-lo[labels])/np.maximum(.05,hi[labels]-lo[labels]),0,1)
  out[m['id']]={'indices':base64.b64encode(verts.astype('<u2').tobytes()).decode(),'height':base64.b64encode(np.rint(frac[inv]*255).astype('u1').tobytes()).decode(),'vertices':m['vertices'],'sourceColor':rgb.tolist(),'panes':n,'triangles':len(tri)}
  print(m['id'],mats[0]['name'],'components',n,'vertices',len(verts),'triangles',len(tri))
(p/'fm-data/square-gfx-glass.js').write_text('window.FM_DATA.squareGfxGlass='+json.dumps(out,separators=(',',':'))+';\n')
