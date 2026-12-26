import json,numpy as np
from pathlib import Path
from shapely import Polygon,LineString,constrained_delaunay_triangles
from shapely.ops import split,unary_union
for cp in [3451,3452,3547,3555]:
 p=Path(str(cp)) if cp!=3555 else Path('../zatisi-south/3555');f=p/'roof-fit-next.json';raw=json.load(open(f));z=raw['zones'][0];R=np.array(z['ring']);P=np.array(z['planes']);B=np.roll(R,-1,axis=0);T=B-R;T/=np.linalg.norm(T,axis=1)[:,None];sgn=np.sign(sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(R,B)));N=np.c_[T[:,1],-T[:,0]]*sgn
 M=[]
 for k,q in enumerate(R):
  A=np.array([N[k-1],N[k]]);rhs=np.array([.14,.14]);delta=np.linalg.lstsq(A,rhs,rcond=None)[0];delta=N[k-1]*.14 if np.linalg.norm(delta)>.42 else delta;M.append(q+delta)
 M=np.array(M);poly=Polygon(M);assert poly.is_valid and poly.covers(Polygon(R).buffer(-1e-7))
 def which(q):
  v=P@np.r_[q,1.];ids=[];i=0
  for n in z['groups']:ids.append(i+int(np.argmin(v[i:i+n])));i+=n
  return max(ids,key=lambda i:v[i])
 polys=[poly]
 for i in range(len(P)):
  for j in range(i+1,len(P)):
   ln=P[i]-P[j];d=ln[:2];norm=np.linalg.norm(d)
   if norm<1e-9:continue
   base=-ln[2]*d/norm**2;along=np.array([d[1],-d[0]])/norm;line=LineString([base-along*5000,base+along*5000]);new=[]
   for q in polys:
    if q.intersects(line):new.extend(v for v in split(q,line).geoms if v.area>1e-9)
    else:new.append(q)
   polys=new
 groups={}
 for q in polys:
  pt=q.representative_point();groups.setdefault(which([pt.x,pt.y]),[]).append(q)
 regions=[];tris=[]
 for j,parts in groups.items():
  u=unary_union(parts).simplify(.0000001,preserve_topology=True);regions.append(u)
  for g in (list(u.geoms) if u.geom_type=='MultiPolygon' else [u]):
   for tri in constrained_delaunay_triangles(g).geoms:
    if tri.area>1e-9:tris.append(dict(plane=j,ring=[list(q) for q in list(tri.exterior.coords)[:-1]]))
 union=unary_union(regions);gap=poly.difference(union).area;overlap=sum(q.area for q in regions)-union.area
 assert gap<.00002 and overlap<.00002,(cp,gap,overlap)
 assert abs(sum(Polygon(t['ring']).area for t in tris)-poly.area)<.00003
 raw['mergedRoof']={'outerRing':M.tolist(),'triangles':tris,'area':poly.area,'gap':gap,'overlap':overlap,'originalArrangementPolygons':len(polys)};f.write_text(json.dumps(raw,indent=2));print(cp,'original arrangement',len(polys),'merged triangles',len(tris),'gap',gap,'overlap',overlap)
