"""Generate exact lower through-road rail cross-sections from original visual
surface11. Only diagnostic player attempts, no new pedestrian routes."""
from pathlib import Path
import numpy as np,json,zlib,struct
P=Path(__file__).resolve().parents[1]
f=json.loads((P/'tools/rubik63_west_transition_profiles.json').read_text())
O=np.array(f['originXZ']);A=np.array(f['axis']);N=np.array(f['normal'])
p=(P/'world/rubik50_structures.fm').read_bytes();raw=zlib.decompress(p[8:]);q=0
for s in range(struct.unpack_from('<I',p,4)[0]):
 fs=[]
 for _ in range(6):
  c=struct.unpack_from('<I',raw,q)[0];q+=4;fs.append(raw[q:q+c]);q+=c
 if s!=11:continue
 v=np.frombuffer(fs[0],'<f4').reshape(-1,3)
 x=v[:,[0,2]]-O
 v=np.column_stack([x@A,x@N,v[:,1]])
 ix=np.frombuffer(fs[4],'<i4').reshape(-1,3);mesh=v[ix];break
def section(st):
 t=mesh;t=t[(t[:,:,0].min(axis=1)<=st)&(t[:,:,0].max(axis=1)>=st)]
 data=[]
 for a,b in [(0,1),(1,2),(2,0)]:
  r=t[:,a,:];v=t[:,b,:]-r
  ok=(abs(v[:,0])>1e-8)&((st-r[:,0])*(st-r[:,0]-v[:,0])<=0)
  rr=r[ok];vv=v[ok];data.extend((rr+vv*((st-rr[:,0])/vv[:,0])[:,None])[:,1:])
 return np.array(data)
rows=[]
for st in [-135.4,-119.2,-105.3,-90.6,-75.1,-60.4,-45.7,-30.3,30.3,45.7,60.4,75.1,90.6,105.3,120.7,135.4,150.2]:
 rail=section(st)
 if len(rail)<4:continue
 rail=rail[rail[:,0].argsort()]
 groups=np.split(rail,np.where(np.diff(rail[:,0])>3.)[0]+1)
 if len(groups)!=2:continue
 for j,rr in enumerate(groups):
  side=(-1,1)[j];rn=float(np.median(rr[:,0]));y=float(rr[:,1].min());h=float(rr[:,1].max()-y)
  if h<.15:continue
  xz=O+A*st+N*rn
  rows.append({'s':st,'side':side,'edgeXZ':xz.tolist(),'baseY':y,'startDistanceM':1.4,'railTopAboveBaseM':h,'railWidthM':float(np.ptp(rr[:,0]))})
out={'source':'Exact original lower guardrail rendered surface11 cross-sections. Probe from safe side of lower through-road, not an NPC walking route.','normal':N.tolist(),'rows':rows}
(P/'tools/rubik72_lower_edges.json').write_text(json.dumps(out,indent=2)+'\n');print(len(rows),[(r['s'],r['side'],round(r['railTopAboveBaseM'],2)) for r in rows])
