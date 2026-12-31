"""Audit immediate Rubikova street view context; no import or asset changes.
Uses exact public legacy map and Daisy source index, and current Godot registry.
The bounding rectangle is a local QA scope, not the entire urban district.
"""
import argparse,json,hashlib
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--legacy-world',type=Path,required=True)
p.add_argument('--public-index',type=Path,required=True)
p.add_argument('--project',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
a=p.parse_args()
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def gitsha(path):
 b=path.read_bytes();return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def clip(poly,axis,v,greater):
 if not poly:return []
 out=[];prev=poly[-1];ps=(prev[axis]>=v if greater else prev[axis]<=v)
 for cur in poly:
  cs=(cur[axis]>=v if greater else cur[axis]<=v)
  if cs!=ps:
   t=(v-prev[axis])/(cur[axis]-prev[axis])
   out.append([prev[k]+t*(cur[k]-prev[k]) for k in range(2)])
  if cs:out.append(cur)
  prev=cur;ps=cs
 return out
def area_centroid(poly):
 if len(poly)<3:return 0.,[0.,0.]
 terms=[(x*z2-x2*z,x,z,x2,z2) for (x,z),(x2,z2) in zip(poly,poly[1:]+poly[:1])]
 A=sum(t[0] for t in terms)
 if abs(A)<1e-10:return 0.,[0.,0.]
 return abs(A)/2,[sum(t[0]*(t[1]+t[3]) for t in terms)/(3*A),sum(t[0]*(t[2]+t[4]) for t in terms)/(3*A)]
legacy=json.loads(json.loads(a.legacy_world.read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]))
pub=json.loads(a.public_index.read_text())
w=a.project/'world';active={r[0]:r for n in ('houses.fm','neighborhood.fm') for r in json.load(open(w/n))}
registry=json.load(open(w/'detail.fm'));registry.update(json.load(open(w/'new_lod.fm')))
assert set(active)==set(registry)
by_id={}
for s in pub:
 for k in [s['mapId'],*s.get('fallbackIds',[])]:by_id.setdefault(k,[]).append(s)
bounds=[480.,220.,590.,365.]
rows=[]
for b in legacy['buildings']:
 id, label=b[0],b[1]
 outer=[[x-1110,z-1070] for x,z in b[2][0]]
 inside=outer
 for axis,v,g in [(0,bounds[0],True),(1,bounds[1],True),(0,bounds[2],False),(1,bounds[3],False)]:inside=clip(inside,axis,v,g)
 ia,_=area_centroid(inside)
 for hole in b[2][1:]:
  hp=[[x-1110,z-1070] for x,z in hole]
  for axis,v,g in [(0,bounds[0],True),(1,bounds[1],True),(0,bounds[2],False),(1,bounds[3],False)]:hp=clip(hp,axis,v,g)
  ha,_=area_centroid(hp);ia-=ha
 if ia<=.001:continue
 area,center=area_centroid(outer)
 asset=w/(('model_'+id if id.startswith('AUX.') else id)+'.fm')
 rows.append(dict(mapId=id,legacyLabel=label,legacyOuterAreaM2=round(area,3),intersectionM2=round(ia,3),centerXZ=[round(x,3) for x in center],active=id in active,assetPresent=asset.exists(),sourceMatches=[{k:s.get(k) for k in ('address','modelId','mapId','sha256','path','manifest','status','releaseGate')} for s in by_id.get(id,[])]))
rows.sort(key=lambda r:r['mapId'])
report=dict(scope='Immediate street-view facade context only; exact positive intersection with 110x145m rectangle, no completeness claim for neighborhoods or 250m zones.',boundsXZ=bounds,legacyWorldGitBlob=gitsha(a.legacy_world),publicIndexGitBlob=gitsha(a.public_index),publicIndexCount=len(pub),totalGlobalActive=len(active),count=len(rows),active=sum(r['active'] for r in rows),assets=sum(r['assetPresent'] for r in rows),exactPublicMatches=sum(bool(r['sourceMatches']) for r in rows),heldMatches=sum(any(s.get('releaseGate') for s in r['sourceMatches']) for r in rows),records=rows)
a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print({k:v for k,v in report.items() if k!='records'})
for r in rows:
 if r['sourceMatches']:print(r['mapId'],[(s['address'],s['releaseGate']) for s in r['sourceMatches']])
