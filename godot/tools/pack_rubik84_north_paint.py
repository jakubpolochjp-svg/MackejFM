"""Pack only five visible, source-local 2024 orthophoto paint dashes.
Original CAD mesh unchanged; no new collision. Actual physical ray heights
all from existing live Godot terrain. No original photograph embedded."""
from pathlib import Path
import numpy as np,json,hashlib,struct,zlib
P=Path(__file__).resolve().parents[1];W=P/'world';T=P/'tools'
cand=json.loads((T/'rubik84_north_paint_candidates.json').read_text())
support=json.loads((T/'rubik84_north_paint_support.json').read_text())
assert support['checked']==len(cand['verticesXZ'])==100 and not support['failures']
xz=np.asarray(cand['verticesXZ']);points=np.column_stack([xz[:,0],np.array([x['y'] for x in support['rows']])+.028,xz[:,1]])
assert np.max(np.abs(xz-np.asarray([x['xz'] for x in support['rows']])))<.00001
normal=np.asarray([r['normal'] for r in support['rows']]);assert np.min(normal[:,1])>.9
indices=np.array(cand['triangles']).reshape(-1,3)
# Source indices clockwise, original source CAD used same upward surface orientation.
cross=np.cross(points[indices[:,1]]-points[indices[:,0]],points[indices[:,2]]-points[indices[:,0]])
assert np.max(cross[:,1])<0
color=bytes((241,241,236,255))*len(points)
uv=(xz+np.array([1110.,1070.]))/3.
fields=[points.astype('<f4').tobytes(),normal.astype('<f4').tobytes(),color,uv.astype('<f4').tobytes(),indices.astype('<i4').tobytes(),b'']
raw=b''.join(struct.pack('<I',len(b))+b for b in fields);data=struct.pack('<II',len(raw),1)+zlib.compress(raw,4)
out=W/'rubik84_north_paint.fm';out.write_bytes(data)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
report={'candidateSHA256':sha(T/'rubik84_north_paint_candidates.json'),'supportSHA256':sha(T/'rubik84_north_paint_support.json'),'sourceCADSHA256':sha(W/'rubik81_cad_paint.fm'),'existingMaterialSHA256':sha(W/'rubik83_north_transition_mask.fm'),'outputSHA256':sha(out),'vertices':len(points),'triangles':len(indices),'dashes':len(cand['newDashes']),'widthM':.23,'lengthM':sum(s['lengthM'] for s in cand['newDashes']),'coverageM2':sum(s['lengthM'] for s in cand['newDashes'])*.23,'paintOffsetM':.028,'maxActualGroundDeltaM':support['maxGroundDeltaM'],'minimumDistanceFromCADM':min(s['minimumCADPolygonDistanceM'] for s in cand['newDashes']),'noCollision':True}
(T/'rubik84_north_paint_qa.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
