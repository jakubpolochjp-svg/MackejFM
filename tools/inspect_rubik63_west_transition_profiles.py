"""Public C201-2 and C201-4.2/4.3: visible end wall candidate only.
Use gray elevation fill relative height, not absolute Bpv labels (the R2
longitudinal engraving differs by 10m from C201-6.2 cross-section labels).
Keep detached cyan end segment separate in provenance. No runtime edits.
"""
from pathlib import Path
import numpy as np,fitz,json,hashlib,argparse
P=Path(__file__).resolve().parents[1]
a=argparse.ArgumentParser();a.add_argument('folder',type=Path);args=a.parse_args()
plan=json.loads((P/'tools/rubik62_end_transitions.json').read_text())
main=json.loads((P/'tools/rubik58_wall_design.json').read_text())
o=np.array([538.,295.]);d=np.array([.932,-.363]);d/=np.linalg.norm(d);n=np.array([-d[1],d[0]])
# Identify the visible gray exterior fill ONLY from exact vector sequence ranges.
# C201-4.2/4.3 and cross sections agree on relative sizes; no subgrade geometry.
def triangles2(page,seqs):
 result=[]
 for row in page.get_drawings():
  if row['seqno'] not in seqs:continue
  assert tuple(round(x,3) for x in row['fill'])==(.859,.859,.859)
  st=None;path=[]
  for it in row['items']:
   assert it[0]=='l'
   a=np.array(it[1]*page.rotation_matrix);b=np.array(it[2]*page.rotation_matrix)
   if st is None:st=a;path=[a]
   elif np.linalg.norm(path[-1]-a)>.02:st=a;path=[a]
   path.append(b)
   if np.linalg.norm(st-b)<.02:
    if len(path)==4:result.append(np.array(path[:-1]))
    st=None;path=[]
 return np.array(result)
def section(t,s):
 v=[]
 for tri in t:
  for a,b in zip(tri,np.roll(tri,-1,axis=0)):
   if min(a[0],b[0])-1e-7<=s<=max(a[0],b[0])+1e-7 and abs(a[0]-b[0])>1e-8:
    z=(s-a[0])/(b[0]-a[0]);v.append(float(a[1]+(b[1]-a[1])*z))
 return v
records=[]
for i in [2,3]:
 name=f'R{i}'
 f=next(args.folder.glob(f'C201_4.{i}_*.pdf'));p=fitz.open(f)[0]
 seqs=set(range(6,29,2)) if i==2 else set(range(2,21,2))|{24}
 tri=triangles2(p,seqs);assert len(tri)>10
 # R3 detached cyan triangle shape independently tested as contiguous with
 # end green footprint and drawing 37.86m; no wholesale classification outside.
 t=np.array(next(w['trianglesXZ'] for w in plan['walls'] if w['wall']==name))
 provenance='green'
 if i==3:
  un=np.array(next(w['trianglesXZ'] for w in main['walls'] if w['id']=='detached_unclassified'))
  t=np.concatenate((t,un));provenance='green + contiguous cyan end segment (classification candidate only)'
 t=np.stack([(t-o)@d,(t-o)@n],axis=-1)
 a0=float(t[:,:,0].min());a1=float(t[:,:,0].max())
 x0=float(tri[:,:,0].min());x1=float(tri[:,:,0].max())
 lengthDraw=(x1-x0)*2.54/72
 rows=[]
 for s in np.linspace(a0+.01,a1-.01,round((a1-a0)/.25)+1):
  band=section(t,s)
  if len(band)<2:continue
  u=(s-a0)/(a1-a0)
  x=x0+(x1-x0)*(u if i==2 else 1-u)
  yy=section(tri,x)
  if len(yy)<2:continue
  height=(max(yy)-min(yy))*2.54/72
  v0=min(band);v1=max(band)
  rows.append(dict(stationM=float(s),centerXZ=(o+d*s+n*(v0+v1)*.5).tolist(),normalBoundsM=[v0,v1],widthM=v1-v0,relativeVisibleHeightM=height,projectedFraction=u))
 records.append(dict(wall=name,sourceSHA256=hashlib.sha256(f.read_bytes()).hexdigest(),drawingLengthM=lengthDraw,projectedLengthM=a1-a0,sourceVectorSequences=sorted(seqs),planProvenance=provenance,rows=rows))
out={'source':'Public PDPS 11/2018, registered plan exterior fill and exact visible gray elevation triangles (no absolute elevation due R2 annotation inconsistency). Relative geometry candidate; no current as-built or runtime geometry.','originXZ':o.tolist(),'axis':d.tolist(),'normal':n.tolist(),'walls':records}
(P/'tools/rubik63_west_transition_profiles.json').write_text(json.dumps(out,indent=2)+'\n')
for w in records:
 print(w['wall'],len(w['rows']),w['drawingLengthM'],w['projectedLengthM'],'height range',min(x['relativeVisibleHeightM'] for x in w['rows']),max(x['relativeVisibleHeightM'] for x in w['rows']))
