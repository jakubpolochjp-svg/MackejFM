import json,math,numpy as np
from osgeo import ogr
from pyproj.transformer import TransformerGroup
from pyproj import Geod
D=json.load(open('inventory240-242.json'));tr=next(t for t in TransformerGroup(5514,4326,always_xy=True).transformers if '(1)' in t.description);geo=Geod(ellps='WGS84');res=[];roof=[]
def prep(cp,poly):
 I=D[str(cp)];pivot=I['pivot'];B=I['terrain_pivot'];prefix=str(cp);A=json.load(open(f'{prefix}/axes-rotated.json'));uvmat=np.array([A['u'],A['v']]).T;Z=json.load(open(f'{prefix}/roof-fit.json'))['zones'];G=[ogr.CreateGeometryFromJson(json.dumps({'type':'Polygon','coordinates':[z['ring']+[z['ring'][0]]]}))for z in Z]
 def enu(x):
  az,_,r=geo.inv(*pivot,*tr.transform(*x));return np.array([r*math.sin(math.radians(az)),r*math.cos(math.radians(az))])
 def top(pt,inside):
  uv=enu(pt)@uvmat;vi=enu(inside)@uvmat;P=ogr.Geometry(ogr.wkbPoint);P.AddPoint_2D(*vi)
  i=min(range(len(G)),key=lambda i:G[i].Distance(P));v=np.array(Z[i]['planes'])@np.r_[uv,1.]
  return (max(v[:Z[i]['split']].min(),v[Z[i]['split']:].min()) if Z[i]['mode']=='maxmin' else v.min())-.14
 return I,B,enu,top
for a,b in [(2985,2986),(2986,2987),(2987,2988)]:
 p,q=[ogr.CreateGeometryFromJson(json.dumps({'type':'Polygon','coordinates':[D[str(i)]['epsg5514']]}))for i in(a,b)];h=p.Boundary().Intersection(q.Boundary())
 for seg in ([h] if h.GetGeometryName()=='LINESTRING' else [h.GetGeometryRef(i)for i in range(h.GetGeometryCount())]):
  if seg.GetGeometryName()!='LINESTRING' or seg.Length()<.01:continue
  coords=np.array(seg.GetPoints());lo,hi=coords[0],coords[-1];unit=(hi-lo)/np.linalg.norm(hi-lo);n=np.array([-unit[1],unit[0]]);checks=[];maxfloor=max(min(D[str(cp)]['terrain_vertices'])-.45 for cp in(a,b));infos=[]
  for cp,poly in [(a,p),(b,q)]:
   I,B,enu,top=prep(cp,poly);pt=ogr.Geometry(ogr.wkbPoint);pt.AddPoint_2D(*((lo+hi)/2+n*.2));nn=-n if poly.Contains(pt) else n
   infos.append((cp,B,enu,top,nn,[]))
  rr=[]
  for t in np.linspace(.06,.94,16):
   pt=lo+t*(hi-lo);height=min(top(pt,pt-nn*.01)for cp,B,enu,top,nn,out in infos)
   pair=[]
   for cp,B,enu,top,nn,out in infos:
    px=pt-nn*.015;pair.append(dict(cp=cp,xy=enu(px).tolist(),base=B,fit=top(pt,px)+.14))
   rr.append(pair)
   assert height>maxfloor+.20,(pt,height,maxfloor)
   zs=maxfloor+(height-maxfloor)*np.array([.20,.46,.72])
   for cp,B,enu,top,nn,out in infos:
    p0=enu(pt+nn*.30);p1=enu(pt)
    for z in zs:out.append([*p0,z-B,*(p1-p0)/.30,0.,.30])
  roof+=rr
  for cp,B,enu,top,nn,out in infos:checks.append({'cp':cp,'rays':out})
  res.append({'a':a,'b':b,'shared':seg.Length(),'checks':checks,'note':'Heights sampled only within modeled common wall; low rear DMP extension is not a full-height shared wall.'})
json.dump(res,open('join-rays-2985-2988.json','w'),indent=2)

json.dump(roof,open('roof-rays-2985-2988.json','w'),indent=2)
print('fit max seam meters',max(abs(a['fit']-b['fit']) for a,b in roof))
