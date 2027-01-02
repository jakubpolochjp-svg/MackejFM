"""Diagnostic closed shadow-only proxy. Uses original map footprint and
existing exact packed source roof heights; never changes visible/physical
castle. Not a survey or a completed building."""
from pathlib import Path
import numpy as np, json, struct,zlib,hashlib,math,sys,collections
from shapely import Polygon, Point, box, STRtree, constrained_delaunay_triangles
from shapely.geometry.polygon import orient
import argparse
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--world-js',type=Path,required=True)
parser.add_argument('--godot',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args();P=args.output;P.mkdir(parents=True,exist_ok=True);project=args.godot;W=project/'world'
raw=args.world_js.read_text();world=json.loads(json.loads(raw.split('JSON.parse(',1)[1].rsplit(')',1)[0]))
id='BU.29274925'; row=next(r for r in json.loads((W/'houses.fm').read_text()) if r[0]==id); q=next(q for q in world['buildings'] if q[0]==id)
origin=np.asarray(row[2:5],float);off=origin[[0,2]]+[1110,1070]
source_poly=Polygon(np.array(q[2][0])-off,[np.array(r)-off for r in q[2][1:]]).buffer(0)
b=(W/(id+'.fm')).read_bytes();raw=zlib.decompress(b[8:]);off0=0;T=[]
for i in range(struct.unpack_from('<I',b,4)[0]):
 f=[]
 for k in range(6):
  l=struct.unpack_from('<I',raw,off0)[0];off0+=4;f.append(raw[off0:off0+l]);off0+=l
 v=np.frombuffer(f[0],'<f4').reshape(-1,3)
 ix=np.frombuffer(f[4],'<i4').reshape(-1,3)
 for t in v[ix].astype(float):
  a=t[:,[0,2]]
  if abs(np.linalg.det(np.column_stack([a[1]-a[0],a[2]-a[0]])))<1e-8:continue
  p=Polygon(a)
  if p.area<=1e-9:continue
  T.append((t,p))
polys=[p for _,p in T];tree=STRtree(polys)
def top(x,z):
 pt=Point(x,z);v=[]
 for j in tree.query(pt.buffer(1e-6)):
  t,p=T[j]
  if p.distance(pt)>1e-6:continue
  a=t[:,[0,2]];m=np.column_stack([a[1]-a[0],a[2]-a[0]])
  uv=np.linalg.solve(m,np.array([x,z])-a[0])
  if min(uv)>=-1e-5 and uv.sum()<=1.00001:v.append(t[0,1]+uv@(t[1:,1]-t[0,1]))
 return max(v) if v else None
def split(g):
 if g.geom_type=='Polygon':
  if g.area>1e-9:yield g
 elif hasattr(g,'geoms'):
  for x in g.geoms:yield from split(x)
def make(inset,grid,roof_inset):
 domain=source_poly.buffer(-inset,join_style=2);assert domain.geom_type=='Polygon' and len(domain.interiors)==1
 xmin,zmin,xmax,zmax=domain.bounds;pts=[];ids={};tri=[];missing=[];roof=[]
 def vertex(x,z):
  key=(round(float(x),6),round(float(z),6))
  if key not in ids:
   y=top(*key)
   if y is None:
    # Only for a shadow-only proxy, bounded nearest measured original
    # source roof within 30cm. Avoid extrapolating over unresolved areas.
    options=[]
    for d in [.05,.10,.20,.30]:
     for a in np.linspace(0,2*np.pi,12,endpoint=False):
      px,pz=key[0]+d*np.cos(a),key[1]+d*np.sin(a)
      if not domain.buffer(.00001).covers(Point(px,pz)):continue
      h=top(px,pz)
      if h is not None:options.append(h)
     if options:break
    if not options:missing.append(key);y=0
    else:y=min(options)
   ids[key]=len(pts);pts.append([key[0],float(y)-roof_inset,key[1]])
  return ids[key]
 for x in np.arange(math.floor(xmin/grid)*grid,xmax,grid):
  for z in np.arange(math.floor(zmin/grid)*grid,zmax,grid):
   g=domain.intersection(box(x,z,x+grid,z+grid))
   for poly in split(g):
    for tr in constrained_delaunay_triangles(poly).geoms:
     if tr.area<1e-10:continue
     xy=np.asarray(orient(tr,sign=-1).exterior.coords[:3])
     ix=[vertex(*p) for p in xy]
     if len(set(ix))==3:tri.append(ix)
 assert not missing,missing[:20]
 p=np.asarray(pts,float);toptri=np.asarray(tri,int)
 # Ensure top triangles oriented +Y in source-order coordinates.
 tt=p[toptri];cross=np.cross(tt[:,1]-tt[:,0],tt[:,2]-tt[:,0])
 bad=cross[:,1]<0;toptri[bad]=toptri[bad][:,::-1]
 # Conservative projection: every sampled source roof point imposes a
 # linear upper bound on the invisible proxy. Smooth shared vertices
 # only move down, never above the source. Keep closure/footprint exact.
 weights=[]
 for a in range(5):
  for b1 in range(5-a):
   c=4-a-b1
   if max(a,b1,c)==4:continue
   weights.append(np.array([a,b1,c])/4.)
 weights.append(np.array([1.,1.,1.])/3.)
 lowering=np.zeros(len(p));constraints=[];unknown=0
 for ids0 in toptri:
  vv=p[ids0]
  for w in weights:
   x,y,z=w@vv;h=top(x,z)
   if h is None:unknown+=1;continue
   excess=y-(h-.04)
   if excess>0:constraints.append((float(excess),ids0,w,float(h-.04)))
 # Monotone least-norm updates, larger conflicts first. Later updates
 # can only further satisfy earlier inequalities.
 for excess,ids0,w,target in sorted(constraints,key=lambda q:q[0],reverse=True):
  current=p[ids0,1]-lowering[ids0]
  need=w@current-target
  if need>1e-8:
   # Lower only vertices still above the sampled roof target. This
   # satisfies the inequality without dragging a low neighbor below it.
   headroom=np.maximum(current-target,0.)
   weighted=w@headroom
   assert weighted>=need-1e-8
   lowering[ids0]+=headroom*min(1.,need/max(weighted,1e-10))
 p[:,1]-=lowering
 assert min(p[:,1])>-9.0
 # Closed side wall and optimized bottom. Reuse exactly the welded
 # directed boundary loops, including the legal courtyard. Constrained
 # triangulation of the bottom retains every boundary vertex so edges
 # remain exactly two-sided, but does not duplicate all interior roof cells.
 edge=np.concatenate([toptri[:,[0,1]],toptri[:,[1,2]],toptri[:,[2,0]]]);sorted_edge=np.sort(edge,axis=1)
 unique,idx,counts=np.unique(sorted_edge,axis=0,return_index=True,return_counts=True)
 assert max(counts)<=2
 boundary=edge[idx[counts==1]];n=len(p)
 outgoing={int(a):int(b0) for a,b0 in boundary};assert len(outgoing)==len(boundary)
 loops=[]
 while outgoing:
  a=next(iter(outgoing));ring=[a];b0=outgoing.pop(a)
  while b0!=a:
   ring.append(b0);b0=outgoing.pop(b0)
  loops.append(ring)
 assert len(loops)==2
 loops.sort(key=lambda l:Polygon(p[l][:,[0,2]]).area,reverse=True)
 bottom_poly=Polygon(p[loops[0]][:,[0,2]],[p[l][:,[0,2]] for l in loops[1:]])
 bottom_tri=[]
 for tr in constrained_delaunay_triangles(bottom_poly).geoms:
  if tr.area<1e-10:continue
  xy=np.asarray(orient(tr,sign=1).exterior.coords[:3])
  k=[ids[(round(float(x),6),round(float(z),6))] for x,z in xy]
  t=p[k]
  if np.cross(t[1]-t[0],t[2]-t[0])[1]>0:k=k[::-1]
  bottom_tri.append(np.array(k)+n)
 bottom=p.copy();bottom[:,1]=-9.0
 vertices=np.vstack([p,bottom]);faces=[*toptri.tolist(),*np.asarray(bottom_tri).tolist()]
 for a,b0 in boundary:faces.extend([[b0,a,a+n],[b0,a+n,b0+n]])
 faces=np.asarray(faces,int)
 ed=np.sort(np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]),axis=1)
 _,ct=np.unique(ed,axis=0,return_counts=True);assert np.all(ct==2)
 used,ind=np.unique(faces,return_inverse=True)
 vertices=vertices[used];faces=ind.reshape(-1,3)
 # Top proxy must be below actual source roof at center where known.
 # Count overshoot, do not claim exact visual geometry.
 tc=p[toptri].mean(1);delta=[]
 for x,y,z in tc:
  h=top(x,z)
  if h is not None:delta.append(y-h)
 print('proxy',inset,grid,roof_inset,'verts',len(vertices),'faces',len(faces),'area',domain.area,'boundary',len(boundary),'max roof centroid overshoot',max(delta),'over 10cm',sum(x>.1 for x in delta),'median',np.median(delta))
 np.savez_compressed(P/f'proxy-conservative-{inset}-{grid}.npz',vertices=vertices,indices=faces,topCount=len(toptri))
 return {'footprintInsetM':inset,'gridM':grid,'roofInsetM':roof_inset,'sourceFootprintM2':source_poly.area,'proxyFootprintM2':domain.area,'triangleCount':len(faces),'vertexCount':len(vertices),'closedEdges':len(ct),'roofCentroidOvershootMaxM':float(max(delta)),'roofCentroidOver10cm':int(sum(x>.1 for x in delta)),'roofCentroidMedianDeltaM':float(np.median(delta)),'sourceRoofConstraintRows':len(constraints),'unknownSampleCount':unknown,'maxConservativeLoweringM':float(lowering.max()),'medianConservativeLoweringM':float(np.median(lowering))}
if __name__=='__main__':
 results=[make(.15,1.,.20),make(.20,1.,.25)]
 sys.path.insert(0,str(project/'tools'))
 import pack
 pack.out=P
 for record,label in zip(results,['015opt','020']):
  q=np.load(P/f"proxy-conservative-{record['footprintInsetM']}-{record['gridM']}.npz")
  v=q['vertices'];ix=q['indices'];f='castle_shadow_proxy_'+label+'.fm'
  pack.write(f,[(v,None,[.9,.9,.9],np.zeros((len(v),2)),ix,b'')])
  record['packedAsset']=f;record['packedSHA256']=hashlib.sha256((P/f).read_bytes()).hexdigest()
 (P/'shadow_proxy_diagnostic.json').write_text(json.dumps({'sourceModelSHA256':hashlib.sha256(b).hexdigest(),'sourceMapSHA256':hashlib.sha256(args.world_js.read_bytes()).hexdigest(),'sourceOnly':True,'variants':results},indent=2)+'\n')
