"""Stage71: actual floor query points at the 107 held visible shoulder triangles.
No installation; evaluate proximity to original and active route geometry."""
from pathlib import Path
import numpy as np,json,gzip,zlib,struct
P=Path(__file__).resolve().parents[1]
a=json.loads((P/'tools/rubik72_lower_shoulder_classification.json').read_text())
p=(P/'world/rubik50_shoulders.fm').read_bytes();raw=zlib.decompress(p[8:]);q=0
for s in range(struct.unpack_from('<I',p,4)[0]):
 f=[]
 for _ in range(6):
  c=struct.unpack_from('<I',raw,q)[0];q+=4;f.append(raw[q:q+c]);q+=c
 if s==0:
  v=np.frombuffer(f[0],'<f4').reshape(-1,3)
  ix=np.frombuffer(f[4],'<i4').reshape(-1,3)
  tris=v[ix].astype(float);break
def routes(name):
 b=(P/'world'/f'{name}.fm').read_bytes();q=0;r=[]
 while q<len(b):
  c=struct.unpack_from('<I',b,q)[0];q+=4
  p=np.frombuffer(b,dtype='<f4',count=c*3,offset=q).reshape(-1,3);q+=12*c
  good=(p[:,0]>370)&(p[:,0]<715)&(p[:,2]>210)&(p[:,2]<390)
  r.extend(p[good])
 return np.asarray(r,float)
paths=[('legacy',routes('traffic')),('active',routes('rubik59_traffic'))];rows=[]
for r in a['rows']:
 if r['surface']!=0 or r['status']!='hold':continue
 i=r['triangle'];t=tris[i];center=t.mean(0)
 # Exact original plane, extended only to nearby road sample points.
 normal=np.cross(t[1]-t[0],t[2]-t[0])
 qs=[]
 for label,pts in paths:
  d=np.linalg.norm(pts[:,[0,2]]-center[[0,2]],axis=1)
  valid=(d<4.)&(abs(pts[:,1]-center[1])<2.1)
  pts=pts[valid];d=d[valid]
  for k in np.argsort(d):
   p=pts[k];dd=d[k]
   if any(np.linalg.norm(p[[0,2]]-np.asarray(z['xyz'])[[0,2]])<.35 for z in qs):continue
   y=float(t[0,1]-(normal[0]*(p[0]-t[0,0])+normal[2]*(p[2]-t[0,2]))/normal[1])
   qs.append({'route':label,'xyz':p.tolist(),'distanceM':float(dd),'planeY':y})
   if sum(z['route']==label for z in qs)>=8:break
 rows.append({'triangle':i,'center':center.tolist(),'vertices':t.tolist(),'samples':qs})
(P/'tools/rubik72_lower_held_route_queries.json').write_text(json.dumps({'source':'Exact existing stage50 lower-side shoulder visual planes, nearby legacy and active route points within 4m and 2.1m vertical; physical comparison pending','rows':rows},separators=(',',':'))+'\n')
print(len(rows),sum(len(x['samples']) for x in rows),sum(not x['samples'] for x in rows))
