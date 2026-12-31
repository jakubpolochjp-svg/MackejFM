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
D=json.loads((P/'tools/rubik90_fine_gap_evidence.json').read_text())
rows=D['qualified'];assert len(rows)==int(D['qualifiedRows']) and int(D['openRows'])>=1700
groups={}
for r in rows:
 assert len(r['gaps'])==1
 groups[(float(r['side']),float(r['s']))]=r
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
wanted=[];pairs=[];unpaired=set(groups);links=set()
# Consecutive exact station pairs only. Do not construct strip across a
# missing measurement or a crossing with altered rail group.
for (side,s),r in groups.items():
 if (side,s+.25) not in groups:continue
 b=groups[(side,s+.25)]
 ga=r['gaps'][0];gb=b['gaps'][0]
 ia,oa=ga['innerSupported'],ga['outerSupported'];ib,ob=gb['innerSupported'],gb['outerSupported']
 if max(np.linalg.norm(pt(ia)-pt(ib)),np.linalg.norm(pt(oa)-pt(ob)))>.60:continue
 if max(abs(ia[2]-ib[2]),abs(oa[2]-ob[2]))>.22:continue
 assert ga['maxWidthM']<=.81 and gb['maxWidthM']<=.81
 assert ia[5] in ['RubikOriginalSupport10','RubikHeldAsphaltSupport'] and ib[5] in ['RubikOriginalSupport10','RubikHeldAsphaltSupport']
 assert oa[5]=='@StaticBody3D@4466' and ob[5]=='@StaticBody3D@4466'
 a0,a1,b0,b1=pt(ia),pt(oa),pt(ib),pt(ob)
 # Measured support brackets provide exact endpoints; no widening.
 for t in [up([a0,b0,b1]),up([a0,b1,a1])]:
  if poly(t).area>1e-8:wanted.append(t)
 pairs.append({'side':side,'s0':s,'s1':s+.25,'inner0':a0.tolist(),'outer0':a1.tolist(),'inner1':b0.tolist(),'outer1':b1.tolist(),'maxDropM':max(ga['dropM'],gb['dropM'])})
 unpaired.discard((side,s));unpaired.discard((side,s+.25));links.add((side,s,s+.25))
# 20 mm numerical seam welding only at a measured terminal cross-
# section. Actual physically supported brackets establish both ends.
# The tolerance is purely longitudinal, never widens the road.
frame=json.loads((P/'tools/rubik63_west_transition_profiles.json').read_text());axis=np.array([frame['axis'][0],0.,frame['axis'][1]])
caps=0
for side,s in sorted(groups):
 r=groups[side,s];g=r['gaps'][0]
 if (side,s) in unpaired or not r.get('isOpen',True):continue
 for sign in [-1,1]:
  linked=(side,s-.25,s) in links if sign<0 else (side,s,s+.25) in links
  if linked:continue
  a,b=pt(g['innerSupported']),pt(g['outerSupported'])
  da,db=a+axis*sign*.020,b+axis*sign*.020
  for t in [up([a,da,db]),up([a,db,b])]:
   if poly(t).area>1e-8:wanted.append(t)
  caps+=1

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
visualspec=[('rubik50_structures',[8,10]),('rubik81_deck_outer',[0]),('rubik48_plate',[0]),('rubik48_infill',[0,1]),('rubik49_extra_top',[0,1]),('rubik50_top_repair',[0,1,2]),('rubik90_crossing_surface',[0,1,2,3,4]),('rubik68_west_shoulder',[0])]
physicalspec=[('rubik81_adjusted_decks',[0]),('rubik48_plate',[0]),('rubik48_infill',[0,1]),('rubik49_extra_top',[0,1]),('rubik50_top_repair',[0,1,2])]
rawspec=['rubik70_original_support_8','rubik70_original_support_10','rubik71_held_asphalt_support','rubik68_west_shoulder_collision','rubik50_structure_collision','rubik50_safety_floor']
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
for t in wanted:
 p=poly(t)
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
pack.write('rubik90_inner_gap.fm',[(v,None,[1.,1.,1.],(v[:,[0,2]]+[1110,1070])/3.,np.arange(len(v)),tex)])
(W/'rubik90_inner_gap_collision.fm').write_bytes(c.tobytes())
report={'source':'Fine 0.25m longitudinal / 0.05m transverse actual source shoulder/deck brackets; adjacent measured cross-sections only and 20mm longitudinal numerical seam weld at open measured termini. Exact source geometry projected clipping. New faces only in missing actual support; no added lane or original roads/rail changes. Existing visible high source exact triangles copied only in missing physical parts. Unpaired stations held pending independent probe.','qualifiedRows':len(rows),'pairedIntervals':len(pairs),'openRows':D['openRows'],'endpointWelds20mm':caps,'unpairedStations':[list(x) for x in sorted(unpaired)],'wantedAreaM2':domain.area,'missingPhysicalAreaM2':physical_area,'newVisualAreaM2':visual_area,'copiedVisualCollisionM2':sourcecol_area,'copiedBySource':copied_by,'newVisualTriangles':len(newvis),'newCollisionTriangles':len(newcol),'sourceVisualTriangles':len(V[0]),'sourcePhysicalTriangles':len(C[0]),'pairs':pairs,'visualSHA256':hashlib.sha256((W/'rubik90_inner_gap.fm').read_bytes()).hexdigest(),'collisionSHA256':hashlib.sha256((W/'rubik90_inner_gap_collision.fm').read_bytes()).hexdigest()}
(P/'tools/rubik90_inner_gap_qa.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='pairs'},indent=2))
