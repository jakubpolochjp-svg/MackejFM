"""Candidate trim of *only* original internal slab wall surface 13 that
protrudes through the physically supported upper deck. Preserve lower
geometry and mirror replacements in exact collision faces. Does not
automatically install: outputs separate candidate folder."""
from pathlib import Path
import numpy as np,struct,zlib,json,hashlib,argparse,collections
ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
root=Path(__file__).resolve().parents[1];world=root/'world';out=args.output;out.mkdir(parents=True,exist_ok=True)
def load(name):
 b=(world/(name+'.fm')).read_bytes();raw=zlib.decompress(b[8:]);q=0;ss=[]
 for i in range(struct.unpack_from('<I',b,4)[0]):
  fields=[]
  for j in range(6):
   n=struct.unpack_from('<I',raw,q)[0];q+=4;fields.append(raw[q:q+n]);q+=n
  ss.append(fields)
 assert q==len(raw);return ss
def save(path,ss):
 raw=b''.join(struct.pack('<I',len(b))+b for f in ss for b in f)
 path.write_bytes(struct.pack('<II',len(raw),len(ss))+zlib.compress(raw,4))
def geom(f):
 p=np.frombuffer(f[0],'<f4').reshape(-1,3)
 ix=np.frombuffer(f[4],'<i4').reshape(-1,3)
 return p[ix].astype(float)
# Exact existing physical upper support meshes, only above lower road.
tops=np.concatenate([geom(f) for n in ('rubik48_plate','rubik48_infill','rubik49_extra_top','rubik50_top_repair','rubik49_islands','rubik51_curb_ramps') for f in load(n)])
e1=tops[:,1][:,[0,2]]-tops[:,0][:,[0,2]];e2=tops[:,2][:,[0,2]]-tops[:,0][:,[0,2]]
det=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]
tops=tops[(abs(det)>1e-8)&(tops[:,:,1].mean(1)>-21)]
grid=collections.defaultdict(list)
for i,t in enumerate(tops):
 a=np.floor(t[:,[0,2]].min(0)).astype(int);b=np.floor(t[:,[0,2]].max(0)).astype(int)
 for x in range(a[0],b[0]+1):
  for z in range(a[1],b[1]+1):grid[x,z].append(i)
def floor(p):
 cell=tuple(np.floor(p).astype(int));ids=grid.get(cell,[])
 if not ids:return None
 t=tops[ids];a=t[:,0][:,[0,2]];b=t[:,1][:,[0,2]]-a;c=t[:,2][:,[0,2]]-a;d=p-a
 det=b[:,0]*c[:,1]-b[:,1]*c[:,0]
 u=(d[:,0]*c[:,1]-d[:,1]*c[:,0])/det;v=(b[:,0]*d[:,1]-b[:,1]*d[:,0])/det
 m=(u>=-1e-5)&(v>=-1e-5)&(u+v<=1.00001)
 if not np.any(m):return None
 y=t[:,0,1]+u*(t[:,1,1]-t[:,0,1])+v*(t[:,2,1]-t[:,0,1])
 return float(y[m].max())
ss=load('rubik50_structures');f=ss[13]
p=np.frombuffer(f[0],'<f4').reshape(-1,3);n=np.frombuffer(f[1],'<f4').reshape(-1,3);rgba=np.frombuffer(f[2],'u1').reshape(-1,4);uv=np.frombuffer(f[3],'<f4').reshape(-1,2);ix=np.frombuffer(f[4],'<i4').reshape(-1,3)
attrs=np.column_stack([p,n,rgba,uv]).astype(float);faces=attrs[ix];replacement={};result=[];uncovered=0;maxrise=0.;protrusions=[]
def key(t):return tuple(sorted(tuple(v) for v in np.asarray(t,dtype='<f4')))
for i,t in enumerate(faces):
 ys=[floor(v[[0,2]]) for v in t]
 if any(y is None for y in ys):uncovered+=1;result.append(t);continue
 ds=t[:,1]-np.array(ys)+.035
 if max(ds)<=0:result.append(t);continue
 # Also require support below centroid and every edge midpoint, avoiding
 # a clipping plane bridging an unverified hole or discontinuity.
 checks=[t[:,:3].mean(0)]+[(t[j,:3]+t[(j+1)%3,:3])*.5 for j in range(3)]
 if any(floor(q[[0,2]]) is None for q in checks):uncovered+=1;result.append(t);continue
 maxrise=max(maxrise,float(max(ds)));poly=[]
 for j in range(3):
  a,b=t[j],t[(j+1)%3];da,db=ds[j],ds[(j+1)%3]
  if da<=0:poly.append(a)
  if (da<=0)!=(db<=0):poly.append(a+(b-a)*da/(da-db))
 new=[np.array([poly[0],poly[j],poly[j+1]]) for j in range(1,len(poly)-1)]
 result.extend(new);replacement[key(t[:,:3])]=(t[:,:3],[x[:,:3].astype('<f4') for x in new])
 protrusions.append(i)
# All unchanged geometry is byte-exact at existing float and rgba precision.
a=np.concatenate(result);v=np.column_stack([a[:,:6].astype('<f4'),np.rint(a[:,6:10]).astype('u1'),a[:,10:].astype('<f4')])
# New vertices may use an interpolated unit normal. Existing normals retained.
vv,ii=np.unique(v,axis=0,return_inverse=True)
ss[13]=[vv[:,:3].astype('<f4').tobytes(),vv[:,3:6].astype('<f4').tobytes(),vv[:,6:10].astype('u1').tobytes(),vv[:,10:].astype('<f4').tobytes(),ii.astype('<i4').tobytes(),f[5]]
save(out/'rubik50_structures.fm',ss)
col=np.fromfile(world/'rubik50_structure_collision.fm',dtype='<f4').reshape(-1,3,3);count=0;new=[]
for t in col:
 k=key(t)
 if k in replacement:
  # Match source collision orientation (all faces use the same winding
  # convention or reverse). Exact geometry mirrored on both sides.
  old,parts=replacement[k]
  normal=np.cross(old[1]-old[0],old[2]-old[0]);cn=np.cross(t[1]-t[0],t[2]-t[0])
  new.extend([v if normal.dot(cn)>=0 else v[::-1] for v in parts]);count+=1
 else:new.append(t)
assert count==len(replacement),(count,len(replacement))
np.asarray(new,dtype='<f4').tofile(out/'rubik50_structure_collision.fm')
qa={'sourceSurface':13,'oldTriangles':len(faces),'clippedOriginalTriangles':len(replacement),'newTriangles':len(result),'untouchedUncoveredTriangles':uncovered,'maxProtrusionPlusMarginM':maxrise,'collisionReplacedExactly':count,'collisionBefore':len(col),'collisionAfter':len(new),'identifiedScreenshotTrianglesClipped':[i in protrusions for i in [716,1083,1947]],'note':'Candidate only; no physical/render QA yet. Every modified visual triangle matched exact old collision geometry. Preserve all other surfaces.'}
(out/'rubik58_trim_qa.json').write_text(json.dumps(qa,indent=2)+'\n');print(qa)
