"""Repair upper Rubikova geometry based on user cross-section and native orthophoto.
Run against the source tree with original HTML and world.js available. No aerial
photo pixels are distributed: only measured vector geometry and original road kit.
"""
import base64, json, struct, zlib, hashlib, math
from pathlib import Path
import numpy as np
from shapely import Polygon, Point, LineString, STRtree, union_all, constrained_delaunay_triangles
from shapely.geometry.polygon import orient
from shapely.ops import substring
from shapely.affinity import rotate, translate
import pack
project=Path(__file__).resolve().parents[1];world=project/'world';pack.out=world
e=json.load(open(project/'tools/rubik_ortho_evidence.json'));g=e['orthoGrid'];mat=np.array(g['gameToEPSG5514']);b=g['bbox']
def inv(p):return (np.array(p)*[.25,-.25]+[b[0],b[3]]-mat[2])@np.linalg.inv(mat[:2])
def poly(points):return Polygon(inv(points)).buffer(0)
def load(name):
 data=(world/(name+'.fm')).read_bytes();r=zlib.decompress(data[8:]);q=0;out=[]
 for i in range(struct.unpack_from('<I',data,4)[0]):
  fields=[]
  for j in range(6):
   sz=struct.unpack_from('<I',r,q)[0];q+=4;fields.append(r[q:q+sz]);q+=sz
  out.append(fields)
 assert q==len(r)
 return out
def store(name,parts):
 raw=b''.join(struct.pack('<I',len(f))+f for part in parts for f in part)
 (world/(name+'.fm')).write_bytes(struct.pack('<II',len(raw),len(parts))+zlib.compress(raw,4))
def triangle_data(f):
 p=np.frombuffer(f[0],'<f4').reshape(-1,3)
 ix=np.frombuffer(f[4],'<i4').reshape(-1,3)
 return p[ix].astype(float)
def polys(geometry):
 if geometry.is_empty:return
 if geometry.geom_type=='Polygon':
  if geometry.area>1e-8:yield geometry
 elif hasattr(geometry,'geoms'):
  for part in geometry.geoms:yield from polys(part)
def triangles(geometry):
 for p in polys(geometry):
  for t in constrained_delaunay_triangles(p).geoms:
   if t.area>1e-9:yield np.asarray(orient(t,sign=-1).exterior.coords[:3])
def uv(v):return (v[:,[0,2]]+[1110,1070])/3
def mesh(faces,col,tex=b''):
 p=np.concatenate(faces).astype(float);return (p,None,col,uv(p),np.arange(len(p)),tex)
def face(xz,ys):
 return np.column_stack([xz[:,0],ys,xz[:,1]])
# Actual source kit. Original exported placeholder was a 2x2 fallback PNG.
html=(project.parent/'Frydek-Mistek.html').read_text();kit=json.JSONDecoder().raw_decode(html.split('const ROADKIT243=',1)[1])[0]
texture=lambda k:base64.b64decode(kit['maps'][k].split(',',1)[1])
asphalt=texture('asphalt');kerb=texture('kerb');yard=texture('yard')
plate=load('rubik_plate');plate[0][5]=asphalt;store('rubik48_plate',plate)
old_detail=load('rubik_details');store('rubik48_lower_details',old_detail[2:])
orig=triangle_data(plate[0]);tops=[];top_polys=[]
for t in orig:
 p=Polygon(t[:,[0,2]])
 if p.area>1e-9:tops.append(t);top_polys.append(p)
coverage=union_all(top_polys);tree=STRtree(top_polys)
def interp(t,xz):
 a=t[:,[0,2]];m=np.column_stack([a[1]-a[0],a[2]-a[0]])
 w=(np.asarray(xz)-a[0])@np.linalg.inv(m).T
 return t[0,1]+w[:,0]*(t[1,1]-t[0,1])+w[:,1]*(t[2,1]-t[0,1])
def at(xz):
 pt=Point(xz);ids=tree.query(pt);ids=[i for i in ids if top_polys[i].buffer(1e-6).covers(pt)]
 if not ids:ids=[tree.nearest(pt)]
 t=tops[ids[0]];return float(interp(t,np.asarray([xz]))[0])
holes=[];fills=[]
for p in polys(coverage):
 for ring in p.interiors:
  h=Polygon(ring);holes.append(h)
  for coords in triangles(h):fills.append(face(coords,[at(v) for v in coords]))
# Eliminate uncovered voids in the deck, preserving actual top datum at boundaries.
fillarea=sum(h.area for h in holes)
# Straight portal edge, narrow cap outside measured original plate. Follow levels at top edge.
d=np.array([556.355-518.025,288.065-303.06]);d/=np.linalg.norm(d);n=np.array([-d[1],d[0]])
fascia=[];extensions=[]
for c,sgn in [(np.array([518.025,303.06]),-1),(np.array([556.355,288.065]),1)]:
 edge=c+d*sgn*.95;line=[edge+n*s for s in np.linspace(-8.65,8.65,25)]
 def cap_y(x):return at(x-d*sgn*.8)
 cap_poly=Polygon([line[0],line[-1],line[-1]-d*sgn*1.45,line[0]-d*sgn*1.45])
 for coords in triangles(cap_poly.difference(coverage)):extensions.append(face(coords,[cap_y(v) for v in coords]))
 ya,yb=cap_y(line[0]),cap_y(line[-1])
 for i,(a1,b1) in enumerate(zip(line,line[1:])):
  y1,y2=np.interp([i,i+1],[0,len(line)-1],[ya,yb])
  A=np.array([a1[0],y1+.12,a1[1]]);B=np.array([b1[0],y2+.12,b1[1]])
  C=B.copy();D=A.copy();C[1]=-18.93;D[1]=-18.93
  fascia.extend([np.array([A,B,C]),np.array([A,C,D])])
# All new asphalt top and portal caps share original slope. Add top triangles to projection index.
for t in fills+extensions:
 tops.append(t);top_polys.append(Polygon(t[:,[0,2]]))
tree=STRtree(top_polys);upper=union_all(top_polys)
# Project every paint and paving triangle onto the exact top triangles rather than a flat plane.
def project_geom(geom,offset):
 p=geom.intersection(upper)
 out=[]
 for i in tree.query(p,predicate='intersects'):
  q=p.intersection(top_polys[i])
  for c in triangles(q):out.append(face(c,interp(tops[i],c)+offset))
 return out
paving_geoms=[poly(x['points']) for x in e['paving']]
paving=project_geom(union_all(paving_geoms),.025)
# Each native crossing's bars occupy about half the crossing width, with actual
# individual widths approximated at 0.25 m orthophoto resolution.
mark=[]
for cr in e['crossings']:
 a1,b1,c1,d1=inv(cr['quad']);w=(np.linalg.norm(b1-a1)+np.linalg.norm(c1-d1))/2
 count=max(3,round(w/.92))
 for i in range(count):
  t0=(i+.18)/count;t1=(i+.76)/count
  mark.append(Polygon([a1+(b1-a1)*t0,a1+(b1-a1)*t1,d1+(c1-d1)*t1,d1+(c1-d1)*t0]))
for h in e['hatches']:
 p=poly(h['polygon']);center=p.centroid;ang=h['angle']
 # Pixel grids have opposite vertical axis; conversion rotates by about 5 degrees.
 rb=rotate(p,-ang,origin=center);minx,minz,maxx,maxz=rb.bounds
 for z in np.arange(minz,maxz,.72):
  strip=Polygon([(minx-1,z),(maxx+1,z),(maxx+1,z+.20),(minx-1,z+.20)])
  mark.append(rotate(strip,ang,origin=center).intersection(p))
 mark.append(p.boundary.buffer(.065,cap_style='flat').intersection(p))
for l in e['lines']:
 path=LineString(inv(l['points']));w=l['widthM']/2
 if 'dashM' in l:
  a1,b1=l['dashM']
  for s in np.arange(0,path.length,a1+b1):mark.append(substring(path,s,min(s+a1,path.length)).buffer(w,cap_style='flat'))
 else:mark.append(path.buffer(w,cap_style='flat',join_style='mitre'))
markgeom=union_all(mark)
paint=project_geom(markgeom,.055)
# South railway bridge: measured exterior footprint, close ONLY missing deck gaps
# between original road/footway ribbons. Existing lanes and rail remain unmodified.
rb=e['railBridge'];left=inv(rb['leftOuterPixels']);right=inv(rb['rightOuterPixels'])
bridge=Polygon(np.concatenate([left,right[::-1]])).buffer(0)
ww=json.loads(json.loads((project.parent/'fm-data/world.js').read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]))
route=[]
for k in rb['mainSourceIds']:
 for p in ww['decks'][k]:
  v=[p[0]-1110,p[2]-41,p[1]-1070]
  if not route or np.linalg.norm(np.asarray(v)-route[-1])>.03:route.append(v)
route=np.asarray(route);main=LineString(route[:,[0,2]]);stations=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(route[:,[0,2]],axis=0),axis=1))])
def main_y(v):return float(np.interp(main.project(Point(v)),stations,route[:,1]))
decktri=triangle_data(load('rubik_adjusted_decks')[0]);bridge_old=[]
for t in decktri:
 p=Polygon(t[:,[0,2]])
 if p.area>1e-8 and p.intersects(bridge) and abs(t[:,1].mean()-main_y(p.centroid.coords[0]))<.85:bridge_old.append(p)
gap=bridge.difference(union_all(bridge_old+[upper]))
bridgefill=[]
for xz in triangles(gap):bridgefill.append(face(xz,[main_y(v)+.02 for v in xz]))
# Side fascia of a single bridge slab, no pylons or collision in the railway below.
for edge in [left,right]:
 for a1,b1 in zip(edge,edge[1:]):
  A=np.array([a1[0],main_y(a1)+.10,a1[1]]);B=np.array([b1[0],main_y(b1)+.10,b1[1]])
  C=B-[0,.92,0];D=A-[0,.92,0]
  fascia.extend([np.array([A,B,C]),np.array([A,C,D])])
# Scale original curb texture for sidewalk slabs (rather than 3m road tiles).
def sidewalk(faces,col):
 p,n,c,u,i,tex=mesh(faces,col,kerb);return p,n,c,u*2.5,i,tex
pack.write('rubik48_infill.fm',[mesh(fills+extensions,np.ones(3),asphalt),sidewalk(bridgefill,[.84,.82,.78])])
pack.write('rubik48_paving.fm',[sidewalk(paving,[.91,.88,.81])])
pack.write('rubik48_paint.fm',[mesh(paint,[.88,.86,.78])])
pack.write('rubik48_fascia.fm',[mesh(fascia,[.57,.55,.49])])
# Continuous safety rail on measured outer railway bridge edges. Posts join the
# slab and do not intrude into the original rail corridor or driving lanes.
guard=[]
def bar(a,b,width,height):
 a=np.asarray(a);b=np.asarray(b);delta=b[[0,2]]-a[[0,2]]
 if np.linalg.norm(delta)<1e-6:side=np.array([width/2,0,0]);other=np.array([0,0,height/2])
 else:
  delta=delta/np.linalg.norm(delta);side=np.array([-delta[1],0,delta[0]])*width/2;other=np.array([0,height/2,0])
 corners=[a-side-other,a+side-other,a+side+other,a-side+other,b-side-other,b+side-other,b+side+other,b-side+other]
 for f in [(0,1,2,3),(4,7,6,5),(0,4,5,1),(3,2,6,7),(0,3,7,4),(1,5,6,2)]:
  guard.extend([np.array([corners[j] for j in (f[0],f[1],f[2])]),np.array([corners[j] for j in (f[0],f[2],f[3])])])
for edge in [left,right]:
 path=LineString(edge)
 for level in [.51,1.03]:
  for a1,b1 in zip(edge,edge[1:]):bar([a1[0],main_y(a1)+level,a1[1]],[b1[0],main_y(b1)+level,b1[1]],.075,.075)
 for station in np.linspace(0,path.length,math.ceil(path.length/1.8)+1):
  x,z=path.interpolate(station).coords[0];y=main_y([x,z]);bar([x,y+.05,z],[x,y+1.08,z],.085,.085)
pack.write('rubik48_guardrail.fm',[mesh(guard,[.11,.22,.35])])
report={'schema':1,'sourceKitSHA256':kit['sourceSha'],'asphaltSHA256':hashlib.sha256(asphalt).hexdigest(),
 'originalPlateFaces':len(orig),'originalPlateAreaM2':coverage.area,'infillHoleCount':len(holes),'infillHoleAreaM2':fillarea,
 'newUpperFaces':len(fills)+len(extensions),'pavingFaces':len(paving),'paintFaces':len(paint),'crossings':len(e['crossings']),
 'hatchZones':len(e['hatches']),'railBridgeGapAreaM2':gap.area,'railBridgeGapFaces':len(bridgefill),
 'portalAndBridgeFasciaFaces':len(fascia),'guardrailFaces':len(guard),'railBridgeRoute':route.tolist(),'newMeshSHA256':{k:hashlib.sha256((world/(k+'.fm')).read_bytes()).hexdigest() for k in ['rubik48_plate','rubik48_lower_details','rubik48_infill','rubik48_paving','rubik48_paint','rubik48_fascia','rubik48_guardrail']}}
report['allUpperProfiles']={k:[[a[0]-1110,a[2]-41,a[1]-1070] for a in ww['decks'][k]] for k in ww['rubik']['upper']}
(project/'tools/rubik48_qa.json').write_text(json.dumps(report,indent=2)+'\n')
print({k:v for k,v in report.items() if k not in ['railBridgeRoute','newMeshSHA256','allUpperProfiles']})
