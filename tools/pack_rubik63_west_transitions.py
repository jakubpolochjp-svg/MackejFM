"""Reconcile documented missing west end-wall strips to existing visible cap
start edges and actual ramp grades. Candidate meshes + exact matching faces.
No geometry under foundations, no change to vehicle routes or existing road.
"""
from pathlib import Path
import numpy as np,json,struct,zlib,hashlib,math,argparse
from shapely import Polygon, Point, union_all, constrained_delaunay_triangles, box, points, distance
import pack
P=Path(__file__).resolve().parents[1]
a=argparse.ArgumentParser();a.add_argument('--output',type=Path,required=True);args=a.parse_args();args.output.mkdir(exist_ok=True,parents=True);pack.out=args.output
D=json.loads((P/'tools/rubik63_west_transition_profiles.json').read_text());S=json.loads((P/'tools/rubik63_transition_support.json').read_text());G=json.loads((P/'tools/rubik62_end_transitions.json').read_text());M=json.loads((P/'tools/rubik58_wall_design.json').read_text())
o=np.array(D['originXZ']);d=np.array(D['axis']);n=np.array(D['normal'])
def convert(p):
 a=np.array(p)-o;return np.stack([a@d,a@n],axis=-1)
def world(s,v):return o+d*s+n*v
raw=(P/'world/rubik50_structures.fm').read_bytes();payload=zlib.decompress(raw[8:]);q=0;ss=[]
for i in range(struct.unpack_from('<I',raw,4)[0]):
 f=[]
 for j in range(6):
  z=struct.unpack_from('<I',payload,q)[0];q+=4;f.append(payload[q:q+z]);q+=z
 v=np.frombuffer(f[0],'<f4').reshape(-1,3);ix=np.frombuffer(f[4],'<i4').reshape(-1,3);ss.append(v[ix].astype(float))
def proj(t):return convert(t[:,:,[0,2]])
def hits(p,t):
 a=t[:,0][:,[0,2]];b=t[:,1][:,[0,2]]-a;c=t[:,2][:,[0,2]]-a;d=p-a;det=b[:,0]*c[:,1]-b[:,1]*c[:,0];mask=(np.abs(det)>1e-8)
 u=np.zeros(len(t));v=u.copy();u[mask]=(d[mask,0]*c[mask,1]-d[mask,1]*c[mask,0])/det[mask];v[mask]=(b[mask,0]*d[mask,1]-b[mask,1]*d[mask,0])/det[mask]
 m=mask&(u>=-1e-5)&(v>=-1e-5)&(u+v<=1.00001)
 y=t[:,0,1]+u*(t[:,1,1]-t[:,0,1])+v*(t[:,2,1]-t[:,0,1])
 return y[m].tolist()
def paths(name):
 b=(P/'world'/f'{name}.fm').read_bytes();q=0;rows=[]
 while q<len(b):
  c=struct.unpack_from('<I',b,q)[0];q+=4;rows.append(np.frombuffer(b,dtype='<f4',count=c*3,offset=q).reshape(-1,3));q+=12*c
 return np.concatenate(rows)
cars=np.concatenate([paths('traffic'),paths('rubik59_traffic')]);walk=np.concatenate([paths('footpaths'),paths('rubik57_walk_lanes')])
def nearest(p,a):
 st=convert(a[:,[0,2]]);m=(st[:,0]>-185)&(st[:,0]<-115)&(st[:,1]>-8)&(st[:,1]<30)
 return float(distance(p,points(st[m])).min())
# Actual source start-edge endpoints independently read from the exact triangles.
# The shared sloping boundary is dictated by source cap triangles, not a CAD guess.
edges={'R2':(220,0,1, 660,0,1),'R3':(223,2,1, 666,2,0)}
def boundary(name):
 # Use the first original surface10 end row on the west, exact endpoints.
 if name=='R2':a,b=ss[10][220][0],ss[10][220][1]
 else:a,b=ss[10][223][2],ss[10][223][0]
 a=convert(a[[0,2]]);b=convert(b[[0,2]])
 # Surface8 has a different visible coping elevation but continues the same plan edge.
 slope=(b[0]-a[0])/(b[1]-a[1])
 return float(a[0]),float(a[1]),float(slope)
allfaces=[];summary=[];installed=[]
for w,sup in zip(D['walls'],S['walls']):
 name=w['wall'];t=np.array(next(r['trianglesXZ'] for r in G['walls'] if r['wall']==name))
 if name=='R3':t=np.concatenate([t,np.array(next(x['trianglesXZ'] for x in M['walls'] if x['id']=='detached_unclassified'))])
 p=union_all([Polygon(x) for x in convert(t)]).buffer(0)
 b=boundary(name);f=lambda v:b[0]+b[2]*(v-b[1])
 print(name,'boundary',b)
 q=Polygon([(-200,-50),(f(-50),-50),(f(50),50),(-200,50)])
 p=p.intersection(q).buffer(0)
 # Numerical exact source overlap exclusion (non-ground visible caps only).
 old=[]
 for i in [8,10]:
  for t1 in proj(ss[i]):
   if t1[:,0].min()>-132 or t1[:,0].max()<-170:continue
   if (name=='R2' and t1[:,1].mean()>8) or (name=='R3' and t1[:,1].mean()<9):continue
   a=Polygon(t1)
   if a.area>1e-8:old.append(a)
 occ=union_all(old);overlap=p.intersection(occ).area
 p=p.difference(occ).buffer(0)
 # Ignore floating numerical slivers only; never join arbitrary disconnected footprint.
 assert p.geom_type=='Polygon',p.geom_type
 clearance=nearest(p,cars);walkclear=nearest(p,walk)
 assert clearance>1.8 and walkclear>.65
 z=np.array([v['stationM'] for v in w['rows']]);sz=np.array([v['stationM'] for v in sup['rows']])
 lo=np.array([v['lowerRoadY'] for v in sup['rows']]);up=np.array([v['upperRoadY'] for v in sup['rows']])
 terrain=np.array([v['terrainAcross'] for v in sup['rows']])
 h=np.array([v['relativeVisibleHeightM'] for v in w['rows']])
 bands=np.array([v['normalBoundsM'] for v in w['rows']])
 def eval_(s,v):
  a0=np.interp(s,z,bands[:,0]);a1=np.interp(s,z,bands[:,1]);width=max(.001,a1-a0)
  frac=np.clip((v-a0)/width,0,1);u=frac if name=='R2' else 1-frac
  low=np.interp(s,sz,lo);upper=np.interp(s,sz,up);design=low+np.interp(s,z,h)
  # Cross sections specify 4% slope on coping and 150mm above upper ramp.
  from_upper=upper+.15+.04*width
  top=(design+from_upper)*.5-.04*width*(1-u)
  val=np.array([np.interp(s,sz,terrain[:,i]) for i in range(5)])
  # capture starts on inside (lower-road) edge; direction reversed for R2.
  bottom=np.interp(1-u,np.linspace(0,1,5),val)-.035
  # At the tapered extreme end blend to actual ground, no artificial step.
  blend=np.clip((s-p.bounds[0])/.8,0,1)
  top=max(bottom+.025,bottom+(top-bottom)*blend)
  # Actual old cap at the oblique start edge, blend only within 1.0m.
  delta=f(v)-s
  if delta<1.0:
   at=world(f(v)+.012,v)
   hs=[y for k in (8,10) for y in hits(at,ss[k])]
   if hs:
    blend=np.clip(1.-delta,0,1)
    top=top*(1-blend)+max(hs)*blend
  return top,bottom,abs(design-from_upper),top-upper
 # Check profile against actual measured upper ramp and lane.
 deviations=[];min_height=99.;max_height=0.;vertices=[]
 for r in w['rows']:
  s=r['stationM'];v=sum(r['normalBoundsM'])*.5
  if p.covers(Point(s,v)):
   t,b0,delta,rel=eval_(s,v);deviations.append(delta);min_height=min(min_height,t-b0);max_height=max(max_height,t-b0)
   vertices.append({'stationM':s,'centerXZ':world(s,v).tolist(),'topY':t,'baseY':b0,'relativeUpperM':rel})
 assert max(deviations)<.32,(name,max(deviations))
 def point3(s,v,top=True):
  yy=eval_(s,v)[0 if top else 1];xz=world(s,v);return np.array([xz[0],yy,xz[1]])
 def face(a,b,c,flip=False):
  t=np.array([a,b,c])
  if np.linalg.norm(np.cross(t[1]-t[0],t[2]-t[0]))>1e-7:faces.append(t[::-1] if flip else t)
 faces=[]
 def polys(a):
  if a.geom_type=='Polygon':
   if a.area>1e-8:yield a
  elif hasattr(a,'geoms'):
   for x in a.geoms:yield from polys(x)
 # Tessellate precise footprint in station/normal strips for smooth continuous height.
 minx,miny,maxx,maxy=p.bounds
 for s in np.arange(math.floor(minx/.25)*.25,maxx,.25):
  for v in np.arange(math.floor(miny/.25)*.25,maxy,.25):
   for cut in polys(p.intersection(box(s,v,s+.25,v+.25))):
    for tri in constrained_delaunay_triangles(cut).geoms:
     if tri.area<1e-9:continue
     xy=np.array(tri.exterior.coords[:3]);t=np.array([point3(*q) for q in xy])
     face(*t,flip=np.cross(t[1]-t[0],t[2]-t[0])[1]<0)
 top_count=len(faces)
 # Close exact outer/inner sides using the same break points as the top.
 # Sample all boundary intersections with the tessellation grid; the top edges
 # share coordinates at the same vertices, with no gaps or artificial collision.
 rings=[p.exterior]+list(p.interiors)
 for ring in rings:
  rr=np.array(ring.coords)
  for a,b0 in zip(rr[:-1],rr[1:]):
   ts=[0.,1.]
   for k in [0,1]:
    if abs(b0[k]-a[k])<1e-9:continue
    for v in np.arange(math.floor(min(a[k],b0[k])/.25)*.25,max(a[k],b0[k]),.25):
     z0=(v-a[k])/(b0[k]-a[k])
     if 1e-8<z0<1-1e-8:ts.append(float(z0))
   ts=sorted(set(ts))
   for lo0,hi0 in zip(ts[:-1],ts[1:]):
    a1=a+(b0-a)*lo0;b1=a+(b0-a)*hi0
    A=point3(*a1);B=point3(*b1);C=point3(*a1,False);E=point3(*b1,False)
    face(A,C,B);face(B,C,E)
 # Positive visual cap thickness at every tested center.
 allfaces.extend(faces)
 summary.append({'wall':name,'footprintAreaM2':p.area,'originalCapOverlapRemovedM2':overlap,'capStartBoundary':b,'nearestCarSampleM':clearance,'nearestWalkSampleM':walkclear,'maxDifferenceDesignToGameRampM':max(deviations),'minVisibleHeightM':min_height,'maxVisibleHeightM':max_height,'topTriangles':top_count,'totalTriangles':len(faces),'centerStations':vertices,'outlineStationNormal':list(map(list,p.exterior.coords))})
 installed.append(p)
a=np.asarray(allfaces,dtype='<f4')
p=a.reshape(-1,3);pack.write('rubik63_west_end_walls.fm',[(p,None,[.34,.34,.33],p[:,[0,2]]/2.,np.arange(len(p)),b'')])
# Physical collision uses exact original vertex data from the rendered triangles.
(args.output/'rubik63_west_end_wall_collision.fm').write_bytes(a.tobytes())
out={'source':'Public registered end-wall footprints, exact gray exterior elevation profiles, current Godot rays; local height reconciliation and precise clipping at existing cap boundary. Candidate; not as-built.','sourceStructuresSHA256':hashlib.sha256(raw).hexdigest(),'faces':len(a),'walls':summary,'collisionSHA256':hashlib.sha256(a.tobytes()).hexdigest()}
(args.output/'rubik63_west_end_wall_qa.json').write_text(json.dumps(out,indent=2)+'\n')
print('candidate',[(r['wall'],round(r['footprintAreaM2'],3),r['totalTriangles'],round(r['maxDifferenceDesignToGameRampM'],3)) for r in summary])
