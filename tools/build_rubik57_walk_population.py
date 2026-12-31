"""Pack candidate NPC footpaths only from the four physically traversed
public journeys. Mark every exact crossing interval for future game
pedestrian control. No runtime activation until collision/signal QA."""
from pathlib import Path
import numpy as np,json,struct,hashlib,sys
p=Path(__file__).resolve().parents[1]
src=json.load(open(sys.argv[1]));assert not src['failures'] and len(src['routes'])==4
fixture=json.load(open(p/'tools/rubik51_walks_qa.json'))
by_id={x['id']:x for x in fixture['journeys']}
data=bytearray();metrics=[];coverage=set()
for r in src['routes']:
 a=np.array(r['points']);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a[:,[0,2]],axis=0),axis=1))]
 assert np.all(np.diff(d)>.001)
 t=np.linspace(0,d[-1],round(d[-1]/.5)+1);step=float(t[1]-t[0])
 b=np.column_stack([np.interp(t,d,a[:,i]) for i in range(3)]).astype('<f4')
 data+=struct.pack('<I',len(b))+b.tobytes()
 journey=np.array(by_id[r['id']]['xz']);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(journey,axis=0),axis=1))]
 crossings=[]
 for c in fixture['crossings']:
  x,y=np.array(c['xz'])
  for i,(u,v) in enumerate(zip(journey[:-1],journey[1:])):
   if (np.linalg.norm(u-x)+np.linalg.norm(v-y)<.02) or (np.linalg.norm(u-y)+np.linalg.norm(v-x)<.02):
    # Both directions stop before the physical curb/zebra, not in it.
    start,end=s[i]/step,s[i+1]/step
    crossings.append({'id':c['id'],'enter':float(start),'exit':float(end),'stopForward':float(start-.55/step),'stopReverse':float(end+.55/step),'lengthM':float(s[i+1]-s[i])})
    coverage.add(c['id'])
 metrics.append({'id':r['id'],'points':len(b),'lengthM':float(d[-1]),'metersPerStep':step,'crossings':sorted(crossings,key=lambda x:x['enter'])})
assert len(coverage)==10
(p/'world/rubik57_walk_candidate.fm').write_bytes(data)
report={'source':'Four stage51 physically driven walking journeys and actual Godot ray heights. Candidate only, not runtime. Each 0.5m sample and all ten real public crossings marked for a separate simulated pedestrian phase.','sha256':hashlib.sha256(data).hexdigest(),'crossingsCovered':sorted(coverage),'routes':metrics}
(p/'tools/rubik57_walk_candidate.json').write_text(json.dumps(report,indent=2)+'\n')
print('routes',len(metrics),'points',sum(x['points'] for x in metrics),'crossings',sorted(coverage))
