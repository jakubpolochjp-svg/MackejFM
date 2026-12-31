"""Conservative first-pass classification of actual unsupported original
rendered coping/shoulder faces. No geometry installed. Verify proximity
against actual packed source and local active routes; hold any close face."""
from pathlib import Path
import numpy as np,json,struct,zlib,hashlib,gzip
from shapely import Polygon,points,distance
P=Path(__file__).resolve().parents[1]
path=P/'tools/rubik69_original_coping_support.json'
a=json.loads(path.read_text() if path.exists() else gzip.decompress(path.with_suffix('.json.gz').read_bytes()))
raw0=(P/'world/rubik50_structures.fm').read_bytes();raw=zlib.decompress(raw0[8:]);q=0;ss=[]
for i in range(struct.unpack_from('<I',raw0,4)[0]):
 f=[]
 for _ in range(6):
  z=struct.unpack_from('<I',raw,q)[0];q+=4;f.append(raw[q:q+z]);q+=z
 v=np.frombuffer(f[0],'<f4').reshape(-1,3);ix=np.frombuffer(f[4],'<i4').reshape(-1,3);ss.append(v[ix].astype(float))
def paths(name):
 b=(P/'world'/f'{name}.fm').read_bytes();q=0;r=[]
 while q<len(b):
  c=struct.unpack_from('<I',b,q)[0];q+=4;r.append(np.frombuffer(b,dtype='<f4',count=c*3,offset=q).reshape(-1,3));q+=12*c
 p=np.concatenate(r);return p[(p[:,0]>370)&(p[:,0]<715)&(p[:,2]>210)&(p[:,2]<390)]
cars=np.concatenate([paths('traffic'),paths('rubik59_traffic')]);walk=np.concatenate([paths('footpaths'),paths('rubik57_walk_lanes')])
def gap(poly,t,a,height):
 x0,z0,x1,z1=poly.bounds;y0=t[:,1].min();y1=t[:,1].max()
 mask=(a[:,0]>x0-4)&(a[:,0]<x1+4)&(a[:,2]>z0-4)&(a[:,2]<z1+4)&(a[:,1]>=y0-height)&(a[:,1]<=y1+1.0)
 if not np.any(mask):return 99.
 return float(distance(poly,points(a[mask][:,[0,2]])).min())
out=[]
for r in a['rows']:
 if r['misses']+r['below']==0:continue
 t=ss[int(r['surface'])][int(r['triangle'])]
 assert np.linalg.norm(t.mean(0)-np.array(r['center']))<.002,(r['surface'],r['triangle'])
 p=Polygon(t[:,[0,2]])
 c=gap(p,t,cars,2.1);w=gap(p,t,walk,1.9)
 # Any physical surface > the original visible target or route risk remains held.
 hold=r['above']>0 or c<1.6 or w<.55
 out.append(dict(surface=int(r['surface']),triangle=int(r['triangle']),area=r['area'],missingSamples=r['misses']+r['below'],above=r['above'],carDistanceM=c,walkDistanceM=w,status='hold' if hold else 'safe_candidate'))
summary={}
for s in (8,10):
 k=[x for x in out if x['surface']==s];safe=[x for x in k if x['status']=='safe_candidate'];held=[x for x in k if x['status']=='hold']
 summary[str(s)]={'suspect':len(k),'safeCandidate':len(safe),'safeCandidateAreaM2':sum(x['area'] for x in safe),'held':len(held),'heldAreaM2':sum(x['area'] for x in held),'note':'Not installed; independent actual collision and route checks still required.'}
doc={'source':'Actual main scene original horizontal coping/shoulder floor audit over 11196 rays. Source face exact triangle order verified. Conservative route-sample 3D clearance classification; no new geometry.','structuresSHA256':hashlib.sha256(raw0).hexdigest(),'summary':summary,'rows':out}
(P/'tools/rubik69_coping_classification.json').write_text(json.dumps(doc,separators=(',',':'))+'\n')
(P/'tools/rubik69_coping_classification.json.gz').write_bytes(gzip.compress((json.dumps(doc,separators=(',',':'))+'\n').encode(),mtime=0))
print(json.dumps(summary,indent=2))
