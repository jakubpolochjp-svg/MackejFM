"""Generate player barrier probe stations from actual original visible rail and
coping cross-sections, not synthetic axes or new visual geometry."""
from pathlib import Path
import numpy as np,json,zlib,struct
P=Path(__file__).resolve().parents[1]
f=json.loads((P/'tools/rubik63_west_transition_profiles.json').read_text())
O=np.array(f['originXZ']);A=np.array(f['axis']);N=np.array(f['normal'])
p=(P/'world/rubik50_structures.fm').read_bytes();raw=zlib.decompress(p[8:]);q=0;mesh={}
for s in range(struct.unpack_from('<I',p,4)[0]):
 fs=[]
 for _ in range(6):
  c=struct.unpack_from('<I',raw,q)[0];q+=4;fs.append(raw[q:q+c]);q+=c
 if s not in [8,9,10]:continue
 v=np.frombuffer(fs[0],'<f4').reshape(-1,3)
 x=v[:,[0,2]]-O
 v=np.column_stack([x@A,x@N,v[:,1]])
 ix=np.frombuffer(fs[4],'<i4').reshape(-1,3)
 mesh[s]=v[ix]
def section(s,st):
 t=mesh[s];t=t[(t[:,:,0].min(axis=1)<=st)&(t[:,:,0].max(axis=1)>=st)]
 data=[]
 for a,b in [(0,1),(1,2),(2,0)]:
  r=t[:,a,:];v=t[:,b,:]-r
  ok=(abs(v[:,0])>1e-8)&((st-r[:,0])*(st-r[:,0]-v[:,0])<=0)
  rr=r[ok];vv=v[ok];data.extend((rr+vv*((st-rr[:,0])/vv[:,0])[:,None])[:,1:])
 return np.array(data)
rows=[]
for st in [-135.4,-119.2,-105.3,-90.6,-75.1,-60.4,-45.7,45.7,60.4,75.1,90.6,105.3,120.7,135.4,150.2]:
 rail=section(9,st);cap=section(8,st);shoulder=section(10,st)
 if len(rail)<4:continue
 rail=rail[rail[:,0].argsort()]
 groups=np.split(rail,np.where(np.diff(rail[:,0])>3.)[0]+1)
 if len(groups)!=2:continue
 for j,rr in enumerate(groups):
  side=(-1,1)[j];rn=float(np.median(rr[:,0]));q=cap[abs(cap[:,0]-rn)<.8]
  if len(q)==0:continue
  by=float(q[:,1].max());h=float(rr[:,1].max()-by)
  if h<.65:continue
  # The side away from lower through-road is the genuine upper ramp shoulder.
  distances=np.arange(.75,2.01,.25)
  candidates=shoulder[(shoulder[:,0]-rn)*side>.3]
  if len(candidates)==0:continue
  dist=min(1.5,float(np.max((candidates[:,0]-rn)*side))-.12)
  if dist<.6:continue
  xz=O+A*st+N*rn
  rows.append({'s':st,'side':side,'edgeXZ':xz.tolist(),'baseY':by,'startDistanceM':dist,'railTopAboveCapM':h,'railWidthM':float(np.ptp(rr[:,0]))})
out={'source':'Exact original rendered surface8/9/10 cross-sections. Outer side of each rail is upper ramp; probes are physical safety checks, not a new pedestrian route.','normal':N.tolist(),'rows':rows}
(P/'tools/rubik70_original_edges.json').write_text(json.dumps(out,indent=2)+'\n');print(len(rows),[(r['s'],r['side'],round(r['startDistanceM'],2),round(r['railTopAboveCapM'],2)) for r in rows])
