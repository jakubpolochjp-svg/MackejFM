"""Seven measured 2.5cm grid residuals at sub-millimetre tessellation
edges. Collision-only 30mm numerical collars, at measured support grade."""
from pathlib import Path
import numpy as np,json,hashlib,sys
from shapely import Point,Polygon
P=Path(__file__).resolve().parents[1];W=P/'world'
raw=Path(sys.argv[1]); rows=json.loads(raw.read_text());bad=[]
for r in rows:
 samples=r['samples']; i=0
 while i<len(samples):
  a=samples[i]
  if a[2] is not None and a[2]>=-17.24: i+=1; continue
  j=i
  while i<len(samples) and (samples[i][2] is None or samples[i][2]<-17.24):i+=1
  if j and i<len(samples):
   l,b=samples[j-1],samples[i]; n=i-j
   if l[4]<.85 or b[4]<.85 or abs(l[2]-b[2])>.25 or max(l[2],b[2])>-16.75 or n>60: continue
   bad.append((r['s'],l,b,samples[j:i]))
assert len(bad)==7 and all(len(r[3])==1 for r in bad)
frame=json.loads((P/'tools/rubik63_west_transition_profiles.json').read_text());axis=np.array(frame['axis']);normal=np.array(frame['normal'])
C=[]
for name in ['rubik90_east_gap_collision','rubik90_east_weld_collision']:
 t=np.frombuffer((W/(name+'.fm')).read_bytes(),'<f4').reshape(-1,3,3).astype(float)
 for tri in t:
  if abs(tri[:,1].mean()+17)<.2:
   p=Polygon(tri[:,[0,2]])
   if p.area>1e-10:C.append(p)
tri=[];e=[]
for s,a,b,miss in bad:
 q=miss[0];xz=np.array([q[1],q[3]],float);p=Point(xz)
 dist=min(p.distance(poly) for poly in C);assert dist<.00005
 yy=a[2]+(q[0]-a[0])/(b[0]-a[0])*(b[2]-a[2]);pts=[]
 for sa,sn in [(-1,-1),(1,-1),(1,1),(-1,1)]:
  pos=xz+.015*(sa*axis+sn*normal);h=yy+sn*.015*(b[2]-a[2])/(b[0]-a[0]);pts.append([pos[0],h,pos[1]])
 for t in (np.array(pts)[[0,1,2]],np.array(pts)[[0,2,3]]):
  if np.cross(t[1]-t[0],t[2]-t[0])[1]<0:t=t[::-1]
  tri.append(t)
 e.append({'s':s,'n':q[0],'xz':xz.tolist(),'gradeY':yy,'existingMeshDistanceM':dist,'actualPreviousY':q[2]})
out=W/'rubik90_east_pinholes.fm';out.write_bytes(np.asarray(tri,'<f4').tobytes())
report={'source':'7 actual residuals; each is <0.05mm from existing repaired projected geometric collision, so 30mm square numerical collision-only collar at measured bracket grade. No visual or original geometry change.','rawProbeSHA256':hashlib.sha256(raw.read_bytes()).hexdigest(),'sourceGapSHA256':hashlib.sha256((W/'rubik90_east_gap_collision.fm').read_bytes()).hexdigest(),'sourceWeldSHA256':hashlib.sha256((W/'rubik90_east_weld_collision.fm').read_bytes()).hexdigest(),'collarSHA256':hashlib.sha256(out.read_bytes()).hexdigest(),'collisionTriangles':len(tri),'areaM2':len(bad)*.0009,'points':e}
(P/'tools/rubik90_east_pinholes_qa.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
