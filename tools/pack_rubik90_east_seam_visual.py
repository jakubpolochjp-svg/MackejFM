"""Small asphalt visual cover over actual, fully verified patched gap
cells. The cover is only over the original measured holes plus 25 mm
of adjacent supported surface, follows the actual physical ray heights,
is not a new road or collision, and leaves original paint above it."""
import json,sys,numpy as np,struct,zlib,hashlib
from pathlib import Path
import pack
P=Path(__file__).resolve().parents[1];W=P/'world';pack.out=W
raw=Path(sys.argv[1]);D=json.loads(raw.read_text());e=json.loads((P/'tools/rubik90_east_dense_evidence.json').read_text()); f=json.loads((P/'tools/rubik90_east_finer_evidence.json').read_text())
grid={}
for r in D:
 s=round(r['s']/.025)
 for q in r['samples']:
  k=round(-q[0]/.025)
  grid[s,k]=q
cells=set()
# 5cm original samples are 2x2 fine cells. Adjacent +25mm seam overlap
# is within independently measured physical floor, not extrapolated.
for data,extent in [(e,2),(f,1)]:
 for r in data['qualified']:
  i=round(r['s']/.025)
  for q in r['gaps'][0]['missingSamples']:
   j=round(-q[0]/.025)
   for di in range(-extent,extent):
    for dj in range(-extent,extent):cells.add((i+di,j+dj))
V=[];skip=0;keep=0;maxspan=0
for i,j in sorted(cells):
 keys=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
 if any(k not in grid for k in keys):skip+=1;continue
 qs=[grid[k] for k in keys]
 if any(q[2] is None or q[4]<.85 or q[2]<-17.24 or q[2]>-16.75 or q[5]=='RubikLegacyStructures' for q in qs):skip+=1;continue
 span=max(q[2] for q in qs)-min(q[2] for q in qs)
 if span>.07:skip+=1;continue
 maxspan=max(maxspan,span);keep+=1
 pts=np.array([[q[1],q[2]+.012,q[3]] for q in qs],float)
 for k in [[0,1,2],[0,2,3]]:
  t=pts[k]
  if np.cross(t[1]-t[0],t[2]-t[0])[1]<0:t=t[::-1]
  V.append(t)
v=np.concatenate(V);b=(W/'rubik48_plate.fm').read_bytes();rawb=zlib.decompress(b[8:]);off=0;fields=[]
for k in range(6):
 l=struct.unpack_from('<I',rawb,off)[0];off+=4;fields.append(rawb[off:off+l]);off+=l
pack.write('rubik90_east_seam_visual.fm',[(v,None,[1.,1.,1.],(v[:,[0,2]]+[1110,1070])/3.,np.arange(len(v)),fields[5])])
out=W/'rubik90_east_seam_visual.fm';report={'source':'Visual-only 12mm asphalt skin limited to actual previously missing measured cells plus 25mm adjacent verified support. All four vertices of every 2.5cm cell independently ray-verified at actual upper grade; all curb/rail obstacles/high slopes omitted. Existing paint, source assets, floor, collision unchanged.','finalFineProbeSHA256':hashlib.sha256(raw.read_bytes()).hexdigest(),'outputSHA256':hashlib.sha256(out.read_bytes()).hexdigest(),'cells':keep,'skippedUnsafeCells':skip,'areaM2':keep*.025**2,'triangleCount':len(V),'maxCellHeightSpanM':maxspan}
(P/'tools/rubik90_east_seam_visual_qa.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
