import json,numpy as np
from pathlib import Path
from shapely import Polygon,LineString,constrained_delaunay_triangles
from shapely.ops import split,unary_union
for cp in [2114,'SO147749832']:
 p=Path(str(cp));f=p/'roof-fit-east.json';raw=json.load(open(f));z=raw['zones'][0];R=np.array(z['ring']);P=np.array(z['planes']);B=np.roll(R,-1,axis=0);T=B-R;T/=np.linalg.norm(T,axis=1)[:,None];sgn=np.sign(sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(R,B)));N=np.c_[T[:,1],-T[:,0]]*sgn
 offset={2114:.29,'SO147749832':.25}[cp]
 M=[]
 for k,q in enumerate(R):
  A=np.array([N[k-1],N[k]]);rhs=np.array([offset,offset]);delta=np.linalg.lstsq(A,rhs,rcond=None)[0];delta=N[k-1]*offset if np.linalg.norm(delta)>3*offset else delta;M.append(q+delta)
 M=np.array(M);poly=Polygon(M);assert poly.is_valid and poly.covers(Polygon(R).buffer(-1e-7))
 def which(q):
  v=P@np.r_[q,1.];ids=[];i=0
  if z['mode']=='doubleShed2114':
   ids=[int(np.argmin(v[:2]))]
   if q[0]>z['eastX'] and z['eastYMin']<=q[1]<=z['eastYMax']:ids.append(2)
   if q[0]<z['westX'] and z['westYMin']<=q[1]<=z['westYMax']:ids.append(3)
   return max(ids,key=lambda i:v[i])
  if z['mode']=='garageGable':return 2+int(np.argmin(v[2:4])) if q[0]<z['thresholdX'] else int(np.argmin(v[:2]))
  if z['mode']=='westTwo':return 0 if q[0]>=z['thresholdX'] else 1 if q[1]<z['thresholdY'] else 2
  if z['mode']=='stepXY':return 0 if q[1]>z['thresholdY'] and q[0]>z['thresholdX2'] else 1 if q[0]>z['thresholdX'] else 2
  if z['mode']=='crossShed':
   ids=[int(np.argmin(v[:2]))]
   if q[1]>z['rearThreshold']:ids.append(2+int(np.argmin(v[2:4])))
   if q[1]>z['thresholdY']:ids.append(4+int(np.argmin(v[4:])))
   return max(ids,key=lambda i:v[i])
  if z['mode']=='garageDormer':
   if q[0]<z['thresholdX']:return 2+int(np.argmin(v[2:4]))
   j=int(np.argmin(v[:2]));k=4+int(np.argmin(v[4:]))
   return k if q[1]>z['thresholdY'] and v[k]>v[j] else j
  if z['mode']=='stepYBoth':return 3 if q[1]>z['thresholdYHigh'] else 2 if q[1]<z['thresholdY'] else int(np.argmin(v[:2]))
  if z['mode']=='stepYLow':return 2 if q[1]<z['thresholdY'] else int(np.argmin(v[:2]))
  if z['mode']=='stepXCross':
   a=int(np.argmin(v[:2]));b=2+int(np.argmin(v[2:4]));return max([a,b],key=lambda i:v[i]) if q[0]>z['thresholdX'] and (q[0]>z['thresholdX2'] or z['thresholdY']<q[1]<z['thresholdYHigh']) else 4+int(np.argmin(v[4:]))
  if z['mode']=='stepXOne':return 0 if q[0]>z['thresholdX'] else 1+int(np.argmin(v[1:]))
  if z['mode']=='flatSteps':return 0 if q[0]<z['thresholdX'] and q[1]>z['thresholdY'] else 1
  if z['mode']=='stepXMulti':return int(np.argmin(v[:2])) if q[0]>z['thresholdX'] and (q[0]>z['thresholdX2'] or z['thresholdY']<q[1]<z['thresholdYHigh']) else 2+int(np.argmin(v[2:]))
  if z['mode']=='stepXHigh':return 2 if q[0]>z['thresholdX'] else int(np.argmin(v[:2]))
  if z['mode']=='stepY':return 2 if q[1]>z['thresholdY'] else int(np.argmin(v[:2]))
  if z['mode']=='annexX' and q[0]<z['thresholdX'] and q[1]>z['thresholdY']:return len(P)-1
  if z['mode']=='annexY' and q[1]>z['thresholdY']:return len(P)-1
  if z['mode']=='annexYLow' and q[1]<z['thresholdY'] and q[0]>z['thresholdX2']:return len(P)-1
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
 for key,axis in [('thresholdX',0),('thresholdX2',0),('thresholdY',1),('thresholdYHigh',1),('rearThreshold',1),('eastX',0),('westX',0),('eastYMin',1),('eastYMax',1),('westYMin',1),('westYMax',1)]:
  if key not in z:continue
  t=z[key];line=LineString([(t,-1000),(t,1000)] if axis==0 else [(-1000,t),(1000,t)]);polys=[v for q in polys for v in (split(q,line).geoms if q.intersects(line) else [q]) if v.area>1e-9]
 groups={}
 for q in polys:
  pt=q.representative_point();groups.setdefault((which([pt.x,pt.y]),'glass2' if cp==3492 and pt.x>4.60 else 'roofmetal'),[]).append(q)
 regions=[];tris=[]
 for (j,mat),parts in groups.items():
  u=unary_union(parts).simplify(.0000001,preserve_topology=True);regions.append(u)
  for g in (list(u.geoms) if u.geom_type=='MultiPolygon' else [u]):
   for tri in constrained_delaunay_triangles(g).geoms:
    if tri.area>1e-9:tris.append(dict(plane=j,material=mat,ring=[list(q) for q in list(tri.exterior.coords)[:-1]]))
 union=unary_union(regions);gap=poly.difference(union).area;overlap=sum(q.area for q in regions)-union.area
 assert gap<.00002 and overlap<.00002,(cp,gap,overlap)
 assert abs(sum(Polygon(t['ring']).area for t in tris)-poly.area)<.00003
 raw['mergedRoof']={'outerRing':M.tolist(),'triangles':tris,'area':poly.area,'gap':gap,'overlap':overlap,'originalArrangementPolygons':len(polys)};f.write_text(json.dumps(raw,indent=2));print(cp,'original arrangement',len(polys),'merged triangles',len(tris),'gap',gap,'overlap',overlap)
