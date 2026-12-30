"""Low-cost infill, one draw per populated block. Never duplicate a detailed ID."""
from district import *
from shapely import Polygon, constrained_delaunay_triangles
from shapely.geometry.polygon import orient
from collections import defaultdict

def blocks(h,extra=None):
 groups=defaultdict(list)
 detail={r[0] for r in load(out/'houses.fm')}
 palette=np.array([[.74,.65,.51],[.64,.52,.39],[.57,.57,.53],[.83,.77,.64],[.58,.65,.64],[.71,.48,.36],[.81,.70,.46],[.68,.64,.59]])
 roofs=np.array([[.27,.09,.047],[.24,.15,.11],[.14,.16,.18],[.32,.15,.08]])
 prefix='block' if extra is None else 'suburb'
 source=world['buildings'] if extra is None else extra
 for ident,name,poly,base,top,flag in source:
  if ident in detail:continue
  shape=Polygon(poly[0],poly[1:]).buffer(0)
  if shape.is_empty:continue
  x,z=shape.centroid.coords[0]
  if extra is None:
   if not (40<=x<=2088 and 30<=z<=2046):continue
  elif not (40<x<6440 and 30<z<3102 and (x>2088 or z>2046)):continue
  groups[int(x/96),int(z/96)].append((ident,shape,base,top))
 records=[]
 for (cx,cz),items in sorted(groups.items()):
  verts=[];uv=[];rgb=[];ix=[];ids=[]
  def add(points,color,tex):
   k=len(verts)
   verts.extend(points);rgb.extend([color]*len(points));uv.extend(tex)
   ix.extend([k,k+1,k+2])
   if len(points)==4:ix.extend([k,k+2,k+3])
  for ident,shape,base,top in items:
   ids.append(ident)
   n=int(ident.split('.')[1])
   for piece in ([shape] if shape.geom_type=='Polygon' else shape.geoms):
    piece=orient(piece,sign=1.)
    outer=np.array(piece.exterior.coords)
    if extra is not None:outer=(outer+[40,30])*.5
    ys=h[np.clip(np.rint(outer[:,1]-30).astype(int),0,h.shape[0]-1),np.clip(np.rint(outer[:,0]-40).astype(int),0,h.shape[1]-1)]
    grade=float(np.median(ys))
    lo=float(ys.min())-1.6
    height=max(2.6,min(72,top-base))
    hi=max(grade+height,float(ys.max())+1.6)
    count=max(1,round(height/3.15))
    industrial=piece.area>900 and height<9
    wall=palette[n%len(palette)] if not industrial else [.44,.49,.5]
    roof=roofs[n%4] if count<=3 and not industrial else [.21,.22,.21]
    for ring in [piece.exterior,*piece.interiors]:
     for (x,z),(u,v) in zip(ring.coords,ring.coords[1:]):
      length=np.hypot(u-x,v-z)
      if length<.001:continue
      size=max(1,round(length/(4.8 if industrial else 2.85))) if length>1.65 else 0
      y0=(lo-grade)/(hi-grade)*count
      add([(x,lo,z),(x,hi,z),(u,hi,v),(u,lo,v)],wall,[(0,y0),(0,count),(size,count),(size,y0)])
    for tri in constrained_delaunay_triangles(piece).geoms:
     add([(x,hi,z) for x,z in orient(tri,sign=-1.).exterior.coords[:3]],roof,[(-1,-1)]*3)
  if not verts:continue
  key=f'{prefix}_{cx}_{cz}'
  write(key+'.fm',[(np.array(verts)-[1110,0,1070],None,rgb,uv,ix,b'')])
  records.append([key,ids])
 (out/(prefix+'s.fm')).write_text(json.dumps(records))
 print('Parcels',sum(len(r[1]) for r in records),'blocks',len(records))
if __name__=='__main__':blocks(np.frombuffer(zlib.decompress((out/'region.fm').read_bytes()),'<f4').reshape(2017,2049))
