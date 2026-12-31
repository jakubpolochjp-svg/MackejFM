"""Install exact pre-existing lower concrete strip surfaces after physical
audit, preserving held near-route faces which fail conservative clearance."""
from pathlib import Path
import numpy as np,json,zlib,struct,hashlib,gzip
P=Path(__file__).resolve().parents[1]
a=json.loads((P/'tools/rubik72_lower_shoulder_classification.json').read_text())
p=P/'tools/rubik72_lower_held_route_physical.json'
held=json.loads(p.read_text() if p.exists() else gzip.decompress(p.with_suffix('.json.gz').read_bytes()))
e={int(r['triangle']):r for r in held['rows']}
raw0=(P/'world/rubik50_shoulders.fm').read_bytes();assert hashlib.sha256(raw0).hexdigest()==a['shouldersSHA256']
raw=zlib.decompress(raw0[8:]);q=0;ss=[]
for i in range(struct.unpack_from('<I',raw0,4)[0]):
 f=[]
 for _ in range(6):
  z=struct.unpack_from('<I',raw,q)[0];q+=4;f.append(raw[q:q+z]);q+=z
 v=np.frombuffer(f[0],'<f4').reshape(-1,3)
 ix=np.frombuffer(f[4],'<i4').reshape(-1,3);ss.append(v[ix])
faces=[];rows=[];hold=[]
for r in a['rows']:
 s=r['surface'];i=r['triangle'];t=ss[s][i]
 if r['status']=='hold':
  z=e[i]['samples']; assert all(x['delta'] is not None for x in z)
  mx=max(x['delta'] for x in z);mn=min(x['delta'] for x in z)
  if mx>.08 or mn<-.25:
   hold.append({'triangle':i,'minM':mn,'maxM':mx,'areaM2':r['area']});continue
  assert np.max(np.abs(t.astype(float)-np.asarray(e[i]['vertices'])))<.00001
  typ='actual_route_plane_cleared'
 else:typ='separated'
 faces.append(t);rows.append({'surface':s,'triangle':i,'type':typ,'areaM2':r['area']})
b=np.asarray(faces,dtype='<f4').tobytes()
(P/'world/rubik72_lower_shoulder_collision.fm').write_bytes(b)
out={'source':'Exact original stage50 already visible lower shoulder triangles, selected by actual floor support and route separation or 312 actual near-route floor measurements. Never add held conflicting faces.','shouldersSHA256':a['shouldersSHA256'],'collisionSHA256':hashlib.sha256(b).hexdigest(),'triangleCount':len(rows),'areaM2':sum(r['areaM2'] for r in rows),'separatedCount':sum(r['type']=='separated' for r in rows),'actualRouteClearedCount':sum(r['type']=='actual_route_plane_cleared' for r in rows),'heldCount':len(hold),'heldAreaM2':sum(r['areaM2'] for r in hold),'rows':rows,'held':hold}
(P/'tools/rubik72_lower_shoulder_qa.json').write_text(json.dumps(out,indent=2)+'\n');print({k:v for k,v in out.items() if k not in ('rows','held')})
