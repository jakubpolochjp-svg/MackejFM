"""Generate lamps beside mapped streets and a seamless sky texture for Compatibility."""
from walkers import *
from scipy.ndimage import zoom
def cloud():
 rng=np.random.default_rng(42)
 noise=sum(zoom(rng.standard_normal((n,n)),1024//n,mode='grid-wrap',grid_mode=True)*(8/n)**.74 for n in (8,16,32,64,128,256,512))
 stars=rng.random(noise.shape)
 stars=np.where(stars>.997,(stars-.997)*85000,0)
 value=np.clip(127+noise*43,0,255)
 Image.fromarray(np.stack([value,stars,np.roll(value,4,0)],axis=-1).astype('u1')).save(out/'clouds.fm','PNG')
def lighting():
 blocks=[Polygon(poly[0],poly[1:]).buffer(0) for _,_,poly,*_ in world['buildings']]+[Polygon(pairs(r[0])).buffer(0) for r in O['b'] if len(r[0])>5]
 tree=shapely.STRtree(blocks)
 data=load(out/'nature.fm')
 trees=cKDTree(np.array([r[:2] for r in data[1]+data[2]+load(out/'groves.fm')]))
 roads=np.array(Image.open(out/'roads.fm'))[:,:,0]
 points=[]
 widths=dict(primary=8.2,secondary=6.8,tertiary=6.1,residential=5.1,unclassified=4.5)
 for r in world['roads']+O['r']:
  kind=r[1]
  if kind not in widths or r[2] or r[8] or len(r[4])<2:continue
  l=LineString(r[4])
  if not l.intersects(shapely.box(40,-738,6440,3102)):continue
  w=r[5] or (max(3,min(18,r[6]*3.05)) if r[6] else widths[kind])
  for i,t in enumerate(np.arange(9,l.length-6,29)):
   p=l.interpolate(t);a=l.interpolate(t-1);b=l.interpolate(t+1)
   theta=math.atan2(b.y-a.y,b.x-a.x)+(-1 if i%2 else 1)*math.pi/2
   u,v=math.cos(theta),math.sin(theta)
   x,z=p.x+u*(w*.5+.95),p.y+v*(w*.5+.95)
   if not (50<x<6430 and -728<z<3092) or (x-1110)**2+(z-1070)**2<72**2:continue
   # The two original road-edge candidates here would protrude through the viaduct.
   dx,dz=x-1207.07,z-1675.03
   if -28<.75*dx-.66144*dz<61 and -20<.66144*dx+.75*dz<17:continue
   if roads[int(z+738),int(x-40)]>=145 or trees.query([x,z])[0]<1.9:continue
   if len(tree.query(Point(x,z),predicate='dwithin',distance=1.6)):continue
   points.append([x,z,-u,-v])
 xy=np.array(points)[:,:2]
 nearby=cKDTree(xy).query_ball_tree(cKDTree(xy),20)
 used=set()
 result=[]
 for i,adj in enumerate(nearby):
  if i in used:continue
  used.update(adj)
  x,z,u,v=points[i]
  result.append([x-1110,z-1070,u,v])
 print(len(result),'street lights')
 np.asarray(result,'<f4').tofile(out/'lights.fm')
if __name__=='__main__':cloud();lighting()
