"""Pack physically driven E/W tails at ~1m index spacing and switch to
exact old loop samples (no teleport). Existing north/south and signal
indexes are unchanged. Output candidates, not an active runtime."""
from pathlib import Path
import numpy as np,struct,json,hashlib,argparse
ap=argparse.ArgumentParser();ap.add_argument('capture',type=Path);args=ap.parse_args()
p=Path(__file__).resolve().parents[1];w=p/'world'
def read(path):
 b=path.read_bytes();i=0
 while i<len(b):
  n=struct.unpack_from('<I',b,i)[0];i+=4
  yield np.frombuffer(b,dtype='<f4',count=3*n,offset=i).reshape(-1,3).copy()
  i+=n*12
base=list(read(w/'rubik55_traffic.fm'));old=list(read(w/'traffic.fm'))
meta=json.loads((p/'tools/rubik55_handoff_candidates.json').read_text())
fixture=json.loads((p/'tools/rubik59_east_west_exit_candidates.json').read_text())
cap=json.loads(args.capture.read_text());assert not cap['failures'] and len(cap['routes'])==4
tails={}
for r,c in zip(fixture['routes'],cap['routes']):
 assert r['id']==c['id'] and c['pass']
 points=np.array(c['points']);k,j=r['legacyRoute'],r['legacyAt'];legacy=old[k]
 ref=legacy[(j+np.arange(13))%len(legacy)]
 assert np.max(np.linalg.norm(points[-13:]-ref,axis=1))<.002
 head=points[:-12].copy();head[-1]=ref[0]
 s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(head[:,[0,2]],axis=0),axis=1))]
 assert np.all(np.diff(s)>1e-5)
 t=np.linspace(0,s[-1],round(s[-1])+1)
 new=np.column_stack([np.interp(t,s,head[:,i]) for i in range(3)]).astype('<f4')
 new[-1]=ref[0]
 new=np.vstack([new,ref[1:]])
 for idx in r['matchingRoutes']:
  assert np.linalg.norm(new[0]-base[idx][-1])<.001
  tails[idx]=(new,k,j,r)
data=bytearray();rows=[]
for i,(a,r) in enumerate(zip(base,meta['routes'])):
 h=r['handoff']
 if i in tails:
  tail,k,j,rr=tails[i];a=np.vstack([a,tail[1:]])
  switch=len(a)-4;legacy_at=(j+9)%len(old[k])
  assert np.array_equal(a[switch-1:switch+3],old[k][(legacy_at+np.arange(-1,3))%len(old[k])])
  h={'routeIndex':i,'openAt':switch,'legacyRoute':k,'legacyAt':legacy_at,'continuityMaxM':0.,'sourceRoadIds':rr['sourceRoadIds'],'tailLengthM':float(np.linalg.norm(np.diff(tail[:,[0,2]],axis=0),axis=1).sum()),'joinGapM':0.}
 rows.append(dict(r,points=len(a),handoff=h))
 data+=struct.pack('<I',len(a))+np.asarray(a,'<f4').tobytes()
assert sum(r['handoff']!=None for r in rows)==14
(w/'rubik59_traffic.fm').write_bytes(data)
(p/'tools/rubik59_handoff_candidates.json').write_text(json.dumps({'source':'Physically driven four E/W routes, eight added handoffs to exact legacy sample sequences; preserve six existing N/S handoffs and original stop-index data. Candidate until actual NPC QA.','sha256':hashlib.sha256(data).hexdigest(),'routes':rows},indent=2)+'\n')
print('candidate',[(r['id'],r['handoff']['legacyRoute'],r['handoff']['legacyAt'],r['points']) for r in rows])
