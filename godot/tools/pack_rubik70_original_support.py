"""Install ONLY exact audited original visual triangles, not a new visual mesh.
Hold the 110 potentially conflicting candidates independently. Reproducible
with published stage69 evidence and the exact geometry fingerprint."""
from pathlib import Path
import gzip,hashlib,json,struct,zlib
import numpy as np
P=Path(__file__).resolve().parents[1]
src=P/'world/rubik50_structures.fm'
raw=src.read_bytes()
qa=json.loads(gzip.decompress((P/'tools/rubik69_coping_classification.json.gz').read_bytes()))
audit=json.loads(gzip.decompress((P/'tools/rubik69_original_coping_support.json.gz').read_bytes()))
assert hashlib.sha256(raw).hexdigest()==qa['structuresSHA256']
source={(int(x['surface']),int(x['triangle'])):x for x in audit['rows']}
payload=zlib.decompress(raw[8:]);q=0;rows=[]
for s in range(struct.unpack_from('<I',raw,4)[0]):
    f=[]
    for _ in range(6):
        n=struct.unpack_from('<I',payload,q)[0];q+=4;f.append(payload[q:q+n]);q+=n
    if s not in (8,10):continue
    v=np.frombuffer(f[0],'<f4').reshape(-1,3)
    ix=np.frombuffer(f[4],'<i4').reshape(-1,3)
    candidates=sorted([x for x in qa['rows'] if x['surface']==s and x['status']=='safe_candidate'],key=lambda x:x['triangle'])
    keep=[]
    for x in candidates:
        i=x['triangle'];t=v[ix[i]];a=source[s,i]
        assert a['above']==0 and a['misses']+a['below']>0 and x['carDistanceM']>=1.6 and x['walkDistanceM']>=.55
        assert np.linalg.norm(t.astype(float).mean(0)-a['center'])<.002
        assert abs(np.linalg.norm(np.cross(t[1]-t[0],t[2]-t[0]))*.5-a['area'])<.0005
        keep.append(t)
    data=np.asarray(keep,dtype='<f4').tobytes()
    (P/f'world/rubik70_original_support_{s}.fm').write_bytes(data)
    rows.append({'surface':s,'triangles':[x['triangle'] for x in candidates],'triangleCount':len(candidates),'areaM2':sum(x['area'] for x in candidates),'collisionSHA256':hashlib.sha256(data).hexdigest(),'heldCount':sum(x['surface']==s and x['status']=='hold' for x in qa['rows'])})
report={'source':'Exact original rendered triangles identified by actual stage69 measurements and conservative route classification. No new visuals; no held faces added. Runtime implementation and actual regressions required.','structuresSHA256':qa['structuresSHA256'],'surfaces':rows}
(P/'tools/rubik70_original_support_qa.json').write_text(json.dumps(report,indent=2)+'\n')
print([(r['surface'],r['triangleCount'],r['areaM2'],r['collisionSHA256']) for r in rows])
