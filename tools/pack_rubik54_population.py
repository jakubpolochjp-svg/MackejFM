"""Pack only physically probed, validated candidate directions (finite 1m paths).
Use capture_rubik54_exit_candidates.gd to produce input in a private working folder.
Do not activate any failed route. This tool is deterministic given ray results."""
from pathlib import Path
import numpy as np,json,struct,hashlib,sys
p=Path(__file__).resolve().parents[1]
src=json.load(open(sys.argv[1]));assert not src['failures'] and len(src['routes'])==14
data=bytearray();metrics=[]
for r in src['routes']:
 a=np.array(r['points']);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a[:,[0,2]],axis=0),axis=1))]
 assert np.all(np.diff(d)>.001)
 t=np.linspace(0,d[-1],round(d[-1])+1)
 b=np.column_stack([np.interp(t,d,a[:,i]) for i in range(3)]).astype('<f4')
 delta=np.diff(b,axis=0);grade=float(np.max(np.abs(delta[:,1])))
 assert grade<.40,(r['id'],grade)
 data+=struct.pack('<I',len(b))+b.tobytes()
 metrics.append({'id':r['id'],'level':r['level'],'points':len(b),'lengthM':float(d[-1]),'maxGradePerM':grade,'startDistanceM':float(np.linalg.norm(b[0,[0,2]]-[538,295])),'endDistanceM':float(np.linalg.norm(b[-1,[0,2]]-[538,295]))})
(p/'world/rubik54_traffic.fm').write_bytes(data)
m={'source':'Public legacy road alignments, stage51 physical QA, stage53 actual Godot ray heights; finite directions, not closed loops. Stage54 exit continuations are for NPC cars, not a motorcycle acceptance claim outside previous Rubikova corridor.','sha256':hashlib.sha256(data).hexdigest(),'routes':metrics}
(p/'tools/rubik54_traffic_manifest.json').write_text(json.dumps(m,indent=2)+'\n')
print('routes',len(metrics),'points',sum(x['points'] for x in metrics),'sha',m['sha256'])
