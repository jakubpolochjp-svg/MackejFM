"""Smooth curb transitions at the four real CAD zebra entrances to the
raised tunnel caps. Original concrete platforms, slabs, rail and tunnels
remain; add a short supported curb ramp inside the actual zebra footprint."""
from pathlib import Path
import numpy as np,struct,zlib,json,math,hashlib,base64
from shapely import Polygon, Point, LineString, STRtree, union_all
from shapely.ops import nearest_points
import pack
p=Path(__file__).resolve().parents[1];world=p/'world';pack.out=world
e=json.load(open(p/'tools/rubik49_user_evidence.json'));g=e['orthoGrid'];mat=np.array(g['gameToEPSG5514']);bbox=g['bbox'];u=np.array(e['userToOrthoAffine'])
def coords(q):ort=np.array(q)@u[:2]+u[2];return (ort*[.25,-.25]+[bbox[0],bbox[3]]-mat[2])@np.linalg.inv(mat[:2])
def fields(name):
 b=(world/(name+'.fm')).read_bytes();raw=zlib.decompress(b[8:]);q=0;out=[]
 for i in range(struct.unpack_from('<I',b,4)[0]):
  f=[]
  for j in range(6):
   n=struct.unpack_from('<I',raw,q)[0];q+=4;f.append(raw[q:q+n]);q+=n
  out.append(f)
 assert q==len(raw);return out
def triangles(f):
 v=np.frombuffer(f[0],'<f4').reshape(-1,3)
 ix=np.frombuffer(f[4],'<i4').reshape(-1,3)
 return v[ix].astype(float)
cap_polys={x['id']:Polygon(coords(x['points'])).buffer(0) for x in e['paving'] if x['surface']=='concrete'}
caps=union_all(list(cap_polys.values()))
# Use only documented true road support, excluding island and rail vertical
# geometry, which would otherwise be sampled as a false floor.
T=[];P=[]
for name in ['rubik48_plate','rubik48_infill','rubik49_extra_top','rubik50_top_repair','rubik_adjusted_decks']:
 for f in fields(name):
  for t in triangles(f):
   q=Polygon(t[:,[0,2]])
   if t[:,1].mean()>-22 and q.area>1e-8 and q.intersects(caps.buffer(72)):T.append(t);P.append(q)
tree=STRtree(P)
def interp(t,v):
 w=np.linalg.solve((t[1:,[0,2]]-t[0,[0,2]]).T,np.asarray(v)-t[0,[0,2]])
 return float(t[0,1]+np.dot(w,t[1:,1]-t[0,1]))
def road(z):
 pt=Point(z);ii=tree.query(pt);ids=[i for i in ii if P[i].buffer(1e-6).covers(pt)]
 if ids:return max(interp(T[i],z) for i in ids)
 ix=tree.nearest(pt);near=np.asarray(nearest_points(P[ix],pt)[0].coords[0]);return interp(T[ix],near)
# Original existing raised platforms are smooth planes. Fit separately
# from the actual physical island surface (not the reference markup).
top=triangles(fields('rubik49_islands')[0]);coeff={}
for k,q in cap_polys.items():
 a=np.concatenate([t for t in top if q.buffer(.02).covers(Point(t[:,[0,2]].mean(0)))])
 coeff[k]=np.linalg.lstsq(np.column_stack([a[:,[0,2]],np.ones(len(a))]),a[:,1],rcond=None)[0]
cross={w['id']:np.array(w['xz']) for w in json.load(open(p/'tools/rubik51_walks_qa.json'))['crossings']}
ramps=[];meta=[]
for key,cap,inside in [('NW_inner','west_Tunnel_cap',1),('SW_inner','west_Tunnel_cap',0),('NE_inner','east_Tunnel_cap',1),('SE_inner','east_Tunnel_cap',0)]:
 a=cross[key][1-inside];b=cross[key][inside];v=(b-a)/np.linalg.norm(b-a);n=np.array([-v[1],v[0]])
 # Find the actual crossing-line/outline intersection. Extrapolate just
 # enough in case the source stripe endpoint is a few centimetres shy.
 q=cap_polys[cap];line=LineString([a-v,b+v*1.5])
 hits=q.boundary.intersection(line)
 if hits.geom_type=='Point':edge=np.array(hits.coords[0])
 elif hasattr(hits,'geoms'):edge=np.array(min(hits.geoms,key=lambda x:x.distance(Point(b))).coords[0])
 else:raise RuntimeError((key,hits.geom_type))
 # Width 2.0 m (< CAD crossing width); avoid touching original rail. Each
 # lateral row uses its own precise boundary intersection and surface Y.
 columns=[];ramp_length=1.05
 for lateral in np.linspace(-1.,1.,9):
  ext=edge+n*lateral
  l=LineString([ext-v*2,ext+v*2])
  inter=q.boundary.intersection(l)
  if inter.geom_type=='Point':edge0=np.array(inter.coords[0])
  elif hasattr(inter,'geoms'):edge0=np.array(min(inter.geoms,key=lambda x:x.distance(Point(ext))).coords[0])
  else:raise RuntimeError((key,lateral,inter.geom_type))
  cy=float(np.r_[edge0,1.]@coeff[cap])
  ext0=edge0-v*ramp_length
  y0=road(ext0)+.025
  row=[]
  for f in np.linspace(0,1,7):
   pt=ext0*(1-f)+edge0*f;yy=max(road(pt)+.018,y0*(1-f)+(cy+.012)*f)
   row.append([pt[0],yy,pt[1]])
  # 0.16 m overlap joins directly into raised platform, visual seam flush.
  pt=edge0+v*.16;row.append([pt[0],float(np.r_[pt,1.]@coeff[cap])+.01,pt[1]])
  columns.append(row)
 a=np.array(columns)
 for j in range(len(a)-1):
  for i in range(a.shape[1]-1):
   t=[a[j,i],a[j+1,i],a[j+1,i+1]];u0=[a[j,i],a[j+1,i+1],a[j,i+1]]
   # Orient upward in the source pack convention.
   for vv in [t,u0]:
    f=np.array(vv)
    if np.cross(f[1]-f[0],f[2]-f[0])[1]<0:f=f[::-1]
    ramps.append(f)
 meta.append(dict(id=key,edge=edge.round(4).tolist(),widthM=2.,outsideLengthM=ramp_length,profileHeightM=[round(float(a[:,0,1].min()),3),round(float(a[:,-1,1].max()),3)]))
v=np.concatenate(ramps);pack.write('rubik51_curb_ramps.fm',[(v,None,[.78,.71,.59],(v[:,[0,2]]+[1110,1070])/.6,np.arange(len(v)),b'')])
(p/'tools/rubik51_curb_ramps.json').write_text(json.dumps({'source':'Four exact CAD zebra entrances to the existing raised tunnel caps; support ramp derived from existing top and source road mesh, actual geometry/physics check required.','ramps':meta,'triangles':len(ramps),'sha256':hashlib.sha256((world/'rubik51_curb_ramps.fm').read_bytes()).hexdigest()},indent=2)+'\n')
print(meta,len(ramps))

# Guardrail on the railway bridge: keep the western outer edge from the
# photo trace, but replace the east guard which started across the CAD
# crossing approach. Actual ortho shows barrier beginning on the bridge
# edge only, beyond the sidewalk entrance. Keep the two D-cap rail surfaces.
def ortho2(q):return (np.asarray(q)/8*[1,-1]+[-466946,-1118830]-mat[2])@np.linalg.inv(mat[:2])
edges=[coords([[435,471],[461,494],[472,548],[484,634]]),
       ortho2([[837,830],[842,852],[857,905],[872,960],[884,1017]])]
guard=[]
def bar(a,b,width,height):
 a=np.asarray(a);b=np.asarray(b);delta=b[[0,2]]-a[[0,2]]
 if np.linalg.norm(delta)<1e-6:side=np.array([width/2,0,0]);other=np.array([0,0,height/2])
 else:
  delta=delta/np.linalg.norm(delta);side=np.array([-delta[1],0,delta[0]])*width/2;other=np.array([0,height/2,0])
 corners=[a-side-other,a+side-other,a+side+other,a-side+other,b-side-other,b+side-other,b+side+other,b-side+other]
 for f in [(0,1,2,3),(4,7,6,5),(0,4,5,1),(3,2,6,7),(0,3,7,4),(1,5,6,2)]:
  guard.extend([np.array([corners[j] for j in (f[0],f[1],f[2])]),np.array([corners[j] for j in (f[0],f[2],f[3])])])
probes=[]
for k,edge in enumerate(edges):
 ln=LineString(edge)
 # Piecewise linear railing base, matched to actual physical surface.
 for a,b in zip(edge,edge[1:]):
  for level in [.18,1.04]:bar([a[0],road(a)+level,a[1]],[b[0],road(b)+level,b[1]],.07,.07)
 for s in np.linspace(0,ln.length,math.ceil(ln.length/.20)+1):
  x,z=ln.interpolate(s).coords[0];y=road([x,z]);bar([x,y+.16,z],[x,y+1.04,z],.033,.033)
 for s in np.linspace(0,ln.length,math.ceil(ln.length/1.8)+1):
  x,z=ln.interpolate(s).coords[0];y=road([x,z]);bar([x,y+.02,z],[x,y+1.1,z],.085,.085)
 for s in np.linspace(1.,ln.length-1,12):
  pt=np.array(ln.interpolate(s).coords[0]);a=np.array(ln.interpolate(s-.25).coords[0]);b=np.array(ln.interpolate(s+.25).coords[0])
  v=(b-a)/np.linalg.norm(b-a);n=np.array([-v[1],v[0]])
  # Point inward toward the bridge centre. Both edges run generally south.
  n*= -1 if k==0 else 1
  if (k==0 and n[0]<0) or (k==1 and n[0]>0):n=-n
  y=road(pt)
  probes.append(dict(side=k,edge=pt.tolist(),inside=(pt+n*.8).tolist(),outside=(pt-n*.8).tolist(),baseY=y))
v=np.concatenate(guard);pack.write('rubik51_bridge_guard_tmp.fm',[(v,None,[.07,.095,.13],(v[:,[0,2]]+[1110,1070])/.6,np.arange(len(v)),b'')])
parts=fields('rubik51_bridge_guard_tmp')+fields('rubik49_guardrail')[1:]
raw=b''.join(struct.pack('<I',len(f))+f for part in parts for f in part)
(world/'rubik51_guardrail.fm').write_bytes(struct.pack('<II',len(raw),len(parts))+zlib.compress(raw,4))
(world/'rubik51_bridge_guard_tmp.fm').unlink()
report=json.load(open(p/'tools/rubik51_curb_ramps.json'));report['bridgeRail']={'westEdgeGameXZ':edges[0].tolist(),'eastEdgeOrtho2Pixels':[[837,830],[842,852],[857,905],[872,960],[884,1017]],'eastEdgeGameXZ':edges[1].tolist(),'bridgeRailTriangles':len(guard),'capRailPreserved':True,'barrierProbes':probes,'sha256':hashlib.sha256((world/'rubik51_guardrail.fm').read_bytes()).hexdigest()}
(p/'tools/rubik51_curb_ramps.json').write_text(json.dumps(report,indent=2)+'\n')
