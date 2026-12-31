"""Close only measured narrow upper ramp seams. Original road and rail
assets are unchanged; actual shoulder support and actual deck are the
two verified sides. New visual only in unrendered space; collision-only
where an exact source triangle was rendered without matching support.
No assumed continuation between unqualified stations or extra lane."""
from pathlib import Path
import numpy as np,json,struct,zlib,hashlib
from shapely import Polygon, STRtree, union_all, constrained_delaunay_triangles
from shapely.geometry.polygon import orient
import pack
P=Path(__file__).resolve().parents[1];W=P/'world';pack.out=W
D=json.loads((P/'tools/rubik90_east_finer_evidence.json').read_text())
rows=D['qualified'];assert len(rows)==int(D['qualifiedRows'])
def pt(x):return np.array([x[1],x[2],x[3]],float)
def xyz(p,y):return np.array([p[0],y,p[1]])
def area2(t):return np.cross(t[1]-t[0],t[2]-t[0])[1]
def up(t):
 t=np.array(t,float)
 return t if area2(t)>0 else t[::-1]
def poly(t):return Polygon(t[:,[0,2]])
def split(g):
 if g.geom_type=='Polygon':
  if g.area>1e-8:yield g
 elif hasattr(g,'geoms'):
  for x in g.geoms:yield from split(x)
def y_at(t,xz):
 a=t[:,[0,2]];A=np.column_stack([a[1]-a[0],a[2]-a[0]])
 v=(np.asarray(xz)-a[0])@np.linalg.inv(A).T
 return t[0,1]+v[:,0]*(t[1,1]-t[0,1])+v[:,1]*(t[2,1]-t[0,1])
def tess(geom,t):
 for g in split(geom):
  for q in constrained_delaunay_triangles(g).geoms:
   if q.area<1e-9:continue
   xy=np.array(q.exterior.coords[:3]);yield up(np.column_stack([xy[:,0],y_at(t,xy),xy[:,1]]))
wanted=[];pairs=[];unpaired=[];caps=0
frame=json.loads((P/'tools/rubik63_west_transition_profiles.json').read_text());axis=np.array([frame['axis'][0],0.,frame['axis'][1]])
# Each actual bounded row has its own narrow supported strip. A 5cm grid
# cell spans +/-2.5cm; 5mm additional longitudinal overlap avoids cracks.
# No row is interpolated over an unknown interval, no outer width extension.
for r in rows:
 g=r['gaps'][0];a,b=pt(g['innerSupported']),pt(g['outerSupported'])
 assert g['maxWidthM']<=1.55
 pa,pb=a-axis*.018,b-axis*.018
 qa,qb=a+axis*.018,b+axis*.018
 for t in [up([pa,qa,qb]),up([pa,qb,pb])]:
  if poly(t).area>1e-8:wanted.append(t)
 pairs.append({'side':-1,'s0':r['s']-.018,'s1':r['s']+.018,'inner0':pa.tolist(),'outer0':pb.tolist(),'inner1':qa.tolist(),'outer1':qb.tolist(),'maxDropM':g['dropM']})
domain=union_all([poly(t) for t in wanted]).buffer(0)
assert domain.is_valid
# Keep only relevant and near-horizontal source triangles. For each desired
# polygon, vertically gate projected coverage to that exact upper grade,
# preventing a lower tunnel or rail side from claiming support.
def fields(name):
 b=(W/(name+'.fm')).read_bytes();raw=zlib.decompress(b[8:]);off=0;out=[]
 for part in range(struct.unpack_from('<I',b,4)[0]):
  f=[]
  for k in range(6):
   l=struct.unpack_from('<I',raw,off)[0];off+=4;f.append(raw[off:off+l]);off+=l
  out.append(f)
 assert off==len(raw)
 return out
def tris(f):
 return np.frombuffer(f[0],'<f4').reshape(-1,3)[np.frombuffer(f[4],'<i4').reshape(-1,3)].astype(float)
def source_set(spec,rawspec):
 ts=[];ps=[];names=[]
 def handle(name,arr):
  for t in arr:
   p=poly(t)
   if p.area<=1e-8 or not p.intersects(domain):continue
   if abs(area2(t))/max(np.linalg.norm(np.cross(t[1]-t[0],t[2]-t[0])),1e-8)<.45:continue
   ts.append(t);ps.append(p);names.append(name)
 for name,parts in spec:
  for i in parts:handle(name+':'+str(i),tris(fields(name)[i]))
 for name in rawspec:
  arr=np.frombuffer((W/(name+'.fm')).read_bytes(),'<f4').reshape(-1,3,3).astype(float);handle(name,arr)
 return ts,ps,names,STRtree(ps)
visualspec=[('rubik50_structures',[8,10]),('rubik81_deck_outer',[0]),('rubik48_plate',[0]),('rubik48_infill',[0,1]),('rubik49_extra_top',[0,1]),('rubik50_top_repair',[0,1,2]),('rubik90_crossing_surface',[0,1,2,3,4]),('rubik68_west_shoulder',[0]),('rubik90_east_gap',[0])]
physicalspec=[('rubik81_adjusted_decks',[0]),('rubik48_plate',[0]),('rubik48_infill',[0,1]),('rubik49_extra_top',[0,1]),('rubik50_top_repair',[0,1,2])]
rawspec=['rubik70_original_support_8','rubik70_original_support_10','rubik71_held_asphalt_support','rubik68_west_shoulder_collision','rubik50_structure_collision','rubik50_safety_floor','rubik90_east_gap_collision']
V=source_set(visualspec,[]);C=source_set(physicalspec,rawspec)
def proximate(t,p,S):
 ts,ps,names,tree=S;out=[]
 for i in tree.query(p):
  sub=p.intersection(ps[i])
  if sub.area<1e-9:continue
  # all intersection outer vertices must be at near grade; lower-level
  # meshes have meter scale separation and never pass this gate.
  for g in split(sub):
   xy=np.asarray(g.exterior.coords[:-1])
   dif=y_at(ts[i],xy)-y_at(t,xy)
   if abs(dif).max()<=.22:
    out.append((g,ts[i],names[i],float(np.mean(dif))))
 return out
newvis=[];newcol=[];copied_by={};physical_area=0.;visual_area=0.;sourcecol_area=0.
handled=Polygon()
for t in wanted:
 p=poly(t).difference(handled)
 handled=handled.union(poly(t))
 if p.area<1e-9:continue
 covered=union_all([q[0] for q in proximate(t,p,C)])
 missing=p.difference(covered)
 if missing.area<1e-9:continue
 physical_area+=missing.area
 # Prefer exact existing visual faces, where physically absent. Their exact
 # height comes from original asset, not the interpolated bracket plane.
 rendered=proximate(t,p,V)
 remaining=missing
 for q,src,name,dy in sorted(rendered,key=lambda a:a[3],reverse=True):
  cut=remaining.intersection(q)
  if cut.area<1e-9:continue
  pieces=list(tess(cut,src));newcol+=pieces;sourcecol_area+=cut.area
  copied_by[name]=copied_by.get(name,0.)+cut.area
  remaining=remaining.difference(q)
  if remaining.area<1e-9:break
 if remaining.area>1e-9:
  pieces=list(tess(remaining,t));newvis+=pieces;newcol+=pieces;visual_area+=remaining.area
assert newvis and newcol
v=np.concatenate(newvis).astype('<f4');c=np.asarray(newcol,dtype='<f4')
tex=fields('rubik48_plate')[0][5]
pack.write('rubik90_east_weld.fm',[(v,None,[1.,1.,1.],(v[:,[0,2]]+[1110,1070])/3.,np.arange(len(v)),tex)])
(W/'rubik90_east_weld_collision.fm').write_bytes(c.tobytes())
report={'source':'Actual fixed 0.025m follow-up rays and strictly local seam weld within measured two-sided brackets. Exact source geometry projected clipping. New faces only in missing actual support; no added lane or original roads/rail changes. Existing visible high source exact triangles copied only in missing physical parts. Unpaired stations held pending independent probe.','qualifiedRows':len(rows),'pairedIntervals':len(pairs),'openRows':D['openRows'],'endpointWelds20mm':caps,'unpairedStations':[list(x) for x in sorted(unpaired)],'wantedAreaM2':domain.area,'missingPhysicalAreaM2':physical_area,'newVisualAreaM2':visual_area,'copiedVisualCollisionM2':sourcecol_area,'copiedBySource':copied_by,'newVisualTriangles':len(newvis),'newCollisionTriangles':len(newcol),'sourceVisualTriangles':len(V[0]),'sourcePhysicalTriangles':len(C[0]),'pairs':pairs,'visualSHA256':hashlib.sha256((W/'rubik90_east_weld.fm').read_bytes()).hexdigest(),'collisionSHA256':hashlib.sha256((W/'rubik90_east_weld_collision.fm').read_bytes()).hexdigest()}
(P/'tools/rubik90_east_weld_qa.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='pairs'},indent=2))
