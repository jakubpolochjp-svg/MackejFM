"""Only exact measured sub-millimeter collision boundary pinholes. Preserve
visible mesh, source geometry and main gap collision. Seven local 30mm
collision collars lie 1mm below the nearest verified candidate plane."""
from pathlib import Path
import numpy as np,json,hashlib
from shapely import Point,Polygon,STRtree
P=Path(__file__).resolve().parents[1];W=P/'world'
bad=json.loads((P/'tools/rubik90_pinholes.json').read_text())
raw=(W/'rubik90_inner_gap_collision.fm').read_bytes();C=np.frombuffer(raw,'<f4').reshape(-1,3,3).astype(float);ps=[Polygon(t[:,[0,2]]) for t in C];tree=STRtree(ps);out=[]
for r in bad:
 p=np.array(r['xz']);pt=Point(p);idx=int(tree.nearest(pt));t=C[idx];dist=ps[idx].distance(pt);assert dist<.00005,r
 # 30mm total width, matched to actual adjacent candidate triangles.
 xz=t[:,[0,2]];A=np.column_stack([xz[1]-xz[0],xz[2]-xz[0]])
 corners=p+np.array([[-.015,-.015],[.015,-.015],[.015,.015],[-.015,.015]])
 uv=(corners-xz[0])@np.linalg.inv(A).T;ys=t[0,1]+uv[:,0]*(t[1,1]-t[0,1])+uv[:,1]*(t[2,1]-t[0,1])-.001
 assert abs(ys.mean()-r['expectedY'])<.15
 v=np.column_stack([corners[:,0],ys,corners[:,1]])
 out.extend([v[[0,2,1]],v[[0,3,2]]])
c=np.asarray(out,'<f4').tobytes();(W/'rubik90_inner_gap_weld.fm').write_bytes(c)
j={'source':'Seven exact measured numeric collision ray pinholes, all within 0.00005m of a verified candidate triangle projection. Local 30mm collar 1mm lower than adjacent candidate plane; no visual mesh, no original terrain/roads altered.','sourceCollisionSHA256':hashlib.sha256(raw).hexdigest(),'collars':len(bad),'collisionTriangles':len(out),'totalAreaM2':len(bad)*.03*.03,'weldSHA256':hashlib.sha256(c).hexdigest(),'rows':bad}
(P/'tools/rubik90_inner_gap_weld_qa.json').write_text(json.dumps(j,indent=2)+'\n')
print(json.dumps({k:v for k,v in j.items() if k!='rows'},indent=2))
