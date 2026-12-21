"""Measure shared cadastral boundaries and horizontal cross-sections of exported game meshes.
Requires preview02/after.json from export_square_preview02.cjs. Geometry QA only, not runtime collision.
"""
import json,pathlib,sys,numpy as np
root=pathlib.Path(__file__).resolve().parents[1]
world=json.loads(json.loads((root/'fm-data/world.js').read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]))
manifest=json.loads((root/'square-block-source/manifest-20-12.json').read_text())['models'][:11]
def xy(p):
 x,z=p;W,S,E,N=world['bounds'];return [(x-W)*world['width']/(E-W),(N-z)*world['depth']/(N-S)]
rings=[np.array([xy(p) for p in m['footprintWGS84'][0]]) for m in manifest]
buildings=json.loads(pathlib.Path(sys.argv[1]).read_text())
mesh=[]
for m in manifest[:10]:
 obj=next(a for a in buildings if a['name']=='Square block: '+m['address'])
 v=np.asarray(obj['verts']).reshape(-1,3);idx=np.asarray(obj['index']).reshape(-1,3);mesh.append(v[idx])
def shared(a,b):
 candidates=[]
 for x,y in zip(a[:-1],a[1:]):
  for u,v in zip(b[:-1],b[1:]):
   if max(np.linalg.norm(x-v),np.linalg.norm(y-u))<1e-5 or max(np.linalg.norm(x-u),np.linalg.norm(y-v))<1e-5:candidates.append((np.linalg.norm(y-x),x,y))
 return max(candidates,key=lambda v:v[0])
def sections(tri,h):
 a=tri[:,0];b=tri[:,1];c=tri[:,2];segs=[]
 for u,v in [(a,b),(b,c),(c,a)]:
  ok=(u[:,1]<h)!=(v[:,1]<h)
  d=v[ok]-u[ok];pos=u[ok]+d*((h-u[ok,1])/d[:,1])[:,None]
  segs.extend(zip(np.flatnonzero(ok),pos[:,[0,2]]))
 hits={}
 for i,p in segs:hits.setdefault(i,[]).append(p)
 return np.asarray([p for p in hits.values() if len(p)==2])
def wall_at(seg,p,n,d):
 # intersect normal line with horizontal section segments; use nearest position.
 s=seg-p;t=s@d
 valid=(t[:,0]<=0)&(t[:,1]>=0)|(t[:,1]<=0)&(t[:,0]>=0)
 t=t[valid];s=s[valid];ok=np.abs(t[:,1]-t[:,0])>1e-8;t=t[ok];s=s[ok]
 f=-t[:,0]/(t[:,1]-t[:,0]);hit=(s[:,0]+f[:,None]*(s[:,1]-s[:,0]))@n
 hit=hit[np.abs(hit)<1.0]
 return float(hit[np.argmin(abs(hit))]) if len(hit) else None
for i in range(10):
 L,a,b=shared(rings[i],rings[i+1]);d=(b-a)/L;n=np.array([d[1],-d[0]])
 if (rings[i+1].mean(0)-rings[i].mean(0))@n<0:n=-n
 print('pair',manifest[i]['address'].split(',')[0],manifest[i+1]['address'].split(',')[0],'identical shared cadastral edge',round(L,3),'m')
 if i<9:
  vals=[]
  for h in [44.5,46.5,48.5]:
   sa,sb=sections(mesh[i],h),sections(mesh[i+1],h)
   for t in [.2,.35,.5,.65,.8]:
    p=a+t*(b-a);u,v=wall_at(sa,p,n,d),wall_at(sb,p,n,d)
    if u is not None and v is not None:vals.append(v-u)
  print('  mesh cross-section: matched',len(vals),'/15; signed gaps (m, + gap / - overlap):',np.round(vals,3).tolist())
  if vals:print('  min, max',round(min(vals),3),round(max(vals),3))
 else:
  old=np.array(next(b[2][0] for b in world['buildings'] if b[0]=='BU.31947297'))
  def point_dist(p):
   q=np.roll(old,-1,axis=0);v=q-old;t=np.clip(((p-old)*v).sum(1)/np.maximum((v*v).sum(1),1e-12),0,1)
   return np.linalg.norm(old+t[:,None]*v-p,axis=1).min()
  print('  distance to old 1259 footprint, samples:',[round(point_dist(a+t*(b-a)),3) for t in [.2,.35,.5,.65,.8]])
