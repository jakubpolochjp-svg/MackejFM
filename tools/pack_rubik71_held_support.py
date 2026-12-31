"""Release held asphalt faces only after actual same-level route floor measurement.
S8 3 overlapping visible faces stay held. No extra visual geometry."""
from pathlib import Path
import numpy as np,json,gzip,hashlib
P=Path(__file__).resolve().parents[1]
a=json.loads(gzip.decompress((P/'tools/rubik69_coping_classification.json.gz').read_bytes()))
path=P/'tools/rubik71_held_route_physical.json'
data=json.loads(path.read_text() if path.exists() else gzip.decompress(path.with_suffix('.json.gz').read_bytes()))
known={r['triangle']:r for r in a['rows'] if r['surface']==10 and r['status']=='hold'}
rows=[];faces=[]
for r in data['rows']:
 i=int(r['triangle']);q=known[i];z=r['samples']
 assert q['above']==0 and q['walkDistanceM']>=.55 and z
 assert all(s['delta'] is not None for s in z)
 mx=max(s['delta'] for s in z);mn=min(s['delta'] for s in z)
 if mx>.08 or mn<-.25:continue
 faces.append(r['vertices']);rows.append({'triangle':i,'samples':len(z),'planeMinM':mn,'planeMaxM':mx,'areaM2':q['area']})
b=np.asarray(faces,dtype='<f4').tobytes()
(P/'world/rubik71_held_asphalt_support.fm').write_bytes(b)
assert len(rows)==len(known)
out={'source':'107 originally held S10 triangles released only after 706 actual route floor rays; exact visual planes remain at most 0.08m above and 0.25m below neighboring route floor. No new visuals; three S8 conflicting surfaces still held.','structuresSHA256':a['structuresSHA256'],'triangleCount':len(rows),'collisionSHA256':hashlib.sha256(b).hexdigest(),'areaM2':sum(r['areaM2'] for r in rows),'routeSamples':sum(r['samples'] for r in rows),'routePlaneDeltaMinM':min(r['planeMinM'] for r in rows),'routePlaneDeltaMaxM':max(r['planeMaxM'] for r in rows),'triangles':[r['triangle'] for r in rows],'rows':rows}
(P/'tools/rubik71_held_support_qa.json').write_text(json.dumps(out,indent=2)+'\n')
print({k:v for k,v in out.items() if k not in ('triangles','rows')})
