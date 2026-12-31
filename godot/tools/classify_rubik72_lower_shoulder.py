"""Measure exact visual shoulder strips against original and active paths.
Only far-from-route candidate collision; hold any close face."""
from pathlib import Path
import numpy as np,json,zlib,struct,hashlib,gzip
P=Path(__file__).resolve().parents[1]
path=P/'tools/rubik72_lower_shoulder_support.json'
a=json.loads(path.read_text() if path.exists() else gzip.decompress(path.with_suffix('.json.gz').read_bytes()))
raw0=(P/'world/rubik50_shoulders.fm').read_bytes();raw=zlib.decompress(raw0[8:]);q=0;ss=[]
for i in range(struct.unpack_from('<I',raw0,4)[0]):
 f=[]
 for _ in range(6):
  z=struct.unpack_from('<I',raw,q)[0];q+=4;f.append(raw[q:q+z]);q+=z
 v=np.frombuffer(f[0],'<f4').reshape(-1,3)
 ix=np.frombuffer(f[4],'<i4').reshape(-1,3);ss.append(v[ix].astype(float))
def points(name):
 b=(P/'world'/f'{name}.fm').read_bytes();q=0;r=[]
 while q<len(b):
  c=struct.unpack_from('<I',b,q)[0];q+=4
  p=np.frombuffer(b,dtype='<f4',count=c*3,offset=q).reshape(-1,3);q+=12*c
  good=(p[:,0]>370)&(p[:,0]<715)&(p[:,2]>210)&(p[:,2]<390)
  r.extend(p[good])
 return np.asarray(r,float)
cars=np.concatenate([points('traffic'),points('rubik59_traffic')]);walk=np.concatenate([points('footpaths'),points('rubik57_walk_lanes')])
def gap(t,pts,hh):
 x=t[:,[0,2]]
 m=(pts[:,0]>=x[:,0].min()-4)&(pts[:,0]<=x[:,0].max()+4)&(pts[:,2]>=x[:,1].min()-4)&(pts[:,2]<=x[:,1].max()+4)&(pts[:,1]>=t[:,1].min()-hh)&(pts[:,1]<=t[:,1].max()+1.)
 p=pts[m][:,[0,2]]
 if len(p)==0:return 99.
 u=x[1]-x[0];v=x[2]-x[0];mat=np.column_stack([u,v])
 if abs(np.linalg.det(mat))>1e-10:
  z=(p-x[0])@np.linalg.inv(mat).T
  if np.any((z.min(axis=1)>=0)&(z.sum(axis=1)<=1)):return 0.
 ds=[]
 for ia,ib in [(0,1),(1,2),(2,0)]:
  d=x[ib]-x[ia]
  if np.dot(d,d)<1e-10:ds.append(np.linalg.norm(p-x[ia],axis=1));continue
  t=np.clip((p-x[ia])@d/np.dot(d,d),0,1)
  ds.append(np.linalg.norm(p-x[ia]-t[:,None]*d,axis=1))
 return float(np.min(ds))
rows=[];faces=[]
for r in a['rows']:
 if r['below']+r['misses']==0:continue
 s=r['surface'];i=r['triangle'];t=ss[s][i]
 assert np.linalg.norm(t.mean(0)-r['center'])<.002
 c=gap(t,cars,2.1);w=gap(t,walk,1.9)
 hold=r['above']>0 or c<1.6 or w<.55
 rows.append({'surface':s,'triangle':i,'area':r['area'],'minCarM':c,'minWalkM':w,'maxDown':r['maxDown'],'status':'hold' if hold else 'safe_candidate'})
 if not hold:faces.append(t)
doc={'source':'Actual lower physical support audit of visually present stage50 concrete strips; exact source vertices, original/active packed path separation. No new visuals; held near-path candidates not installed.','shouldersSHA256':hashlib.sha256(raw0).hexdigest(),'rows':rows}
(P/'tools/rubik72_lower_shoulder_classification.json').write_text(json.dumps(doc,separators=(',',':'))+'\n')
print('candidate',len(faces),'held',sum(r['status']=='hold' for r in rows),'area',sum(r['area'] for r in rows if r['status']=='safe_candidate'),'min clear',min(r['minCarM'] for r in rows if r['status']=='safe_candidate'),'max previous drop',max(r['maxDown'] for r in rows))
