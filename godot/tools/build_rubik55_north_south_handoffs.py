"""Candidate seamless handoffs from finite Rubikova exits N/S to legacy
city loops. Only exact near-collinear known connections; no invented
routes or teleport. Stage54 active route file remains unchanged."""
from pathlib import Path
import numpy as np,struct,json,hashlib
p=Path(__file__).resolve().parents[1];w=p/'world'
def read(path):
 data=path.read_bytes();q=0;out=[]
 while q<len(data):
  n=struct.unpack_from('<I',data,q)[0];q+=4
  a=np.frombuffer(data,'<f4',count=n*3,offset=q).reshape(-1,3).copy();q+=12*n;out.append(a)
 assert q==len(data)
 return out
old=read(w/'traffic.fm');local=read(w/'rubik54_traffic.fm')
m=json.load(open(p/'tools/rubik54_traffic_manifest.json'))
assert len(local)==len(m['routes'])==14
data=bytearray();newmeta=[]
for i,(a,r) in enumerate(zip(local,m['routes'])):
 target=None
 if r['level']=='upper':
  # Verified nearest original same-direction points from actual 54 endpoints.
  if r['id'].endswith('_to_N'):target=(147,959)
  elif r['id'].endswith('_to_S'):target=(110,200)
 if target:
  k,j=target;legacy=old[k]
  u=a[-1]-a[-6];u/=np.linalg.norm(u)
  v=legacy[(j+3)%len(legacy)]-legacy[(j-3)%len(legacy)];v/=np.linalg.norm(v)
  gap=np.linalg.norm(a[-1]-legacy[j]);dot=np.dot(u,v)
  assert gap<.5 and dot>.98,(r['id'],gap,dot)
  tail=legacy[(j+np.arange(13))%len(legacy)].copy()
  weight=np.clip(1.-np.arange(13)/8.,0,1);weight=weight*weight*(3.-2.*weight)
  tail+=(a[-1]-tail[0])*weight[:,None]
  assert np.linalg.norm(tail[0]-a[-1])<1e-4
  b=np.vstack([a,tail[1:]])
  switch=len(b)-4
  legacy_switch=(j+9)%len(legacy)
  # Exact overlapping forward/rear path positions across the transfer.
  assert np.array_equal(b[switch-1:switch+3],legacy[(legacy_switch+np.arange(-1,3))%len(legacy)])
  def interp(route,d):
   q=int(d);return route[q%len(route)]*(1.-(d-q))+route[(q+1)%len(route)]*(d-q)
  diffs=[]
  for t in np.linspace(-.9,1.3,25):
   diffs.append(np.linalg.norm(interp(b,switch+t)-interp(legacy,legacy_switch+t)))
  assert max(diffs)<1e-5
  handoff={'routeIndex':i,'openAt':switch,'legacyRoute':k,'legacyAt':legacy_switch,'joinGapM':float(gap),'headingDot':float(dot),'continuityMaxM':float(max(diffs))}
  a=b
 else:handoff=None
 data+=struct.pack('<I',len(a))+np.asarray(a,'<f4').tobytes()
 newmeta.append(dict(r,points=len(a),handoff=handoff))
out=w/'rubik55_traffic.fm';out.write_bytes(data)
report={'source':'Stage54 actual verified local routes and already public legacy traffic.fm, exact overlapping tail sample transition only N/S; west and east remain finite. Candidate not runtime until ray and controller QA.','sha256':hashlib.sha256(data).hexdigest(),'routes':newmeta}
(p/'tools/rubik55_handoff_candidates.json').write_text(json.dumps(report,indent=2)+'\n')
print('candidate',[(x['id'],x['handoff']) for x in newmeta if x['handoff']])
