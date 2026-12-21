"""Audit imported existing roof groups, without creating any speculative roof geometry."""
import json,base64,pathlib,numpy as np
root=pathlib.Path(__file__).resolve().parents[1]
def read(n):return json.loads((root/'fm-data'/n).read_text().split('=',1)[1].rstrip(';\n'))
m=next(m for m in read('square-block-08.js') if m['modelId']=='BP-20194552')
lod=read('square-block-lod.js')[m['id']]
near=np.frombuffer(base64.b64decode(m['i']),'<u4')
far=np.frombuffer(base64.b64decode(lod['i']),'<u4')
assert len(m['images'])==3
for a,n,slot in m['groups']:
 if slot==0:continue
 b,k,_=next(g for g in lod['groups'] if g[2]==slot)
 assert k==n and np.array_equal(near[a:a+n],far[b:b+k])
 print('PASS castle roof texture group',slot,n//3,'triangles, exact same LOD indices')
