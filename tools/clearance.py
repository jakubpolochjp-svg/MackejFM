from corridor import *
from shapely import Polygon
from scipy.spatial import cKDTree
route=np.fromfile(out/'service.fm','<f4').reshape(-1,3)
xy=route[:,[0,2]]+[1110,1070]
track=LineString(xy).buffer(1.54)
hits=[]
for ident,name,poly,*_ in world['buildings']:
 if track.intersects(Polygon(poly[0],poly[1:]).buffer(0)):hits.append([ident,name])
for poly,h,_,_,name,ref in O['b']:
 if len(poly)>5 and track.intersects(Polygon(pairs(poly)).buffer(0)):hits.append([ref,name])
print('Train/building overlaps',len(hits),hits[:8])
mask=np.array(Image.open(out/'routes.fm'))
trees=[t for t in O['t'] if 40<=t[0]<6440 and -738<=t[1]<3102 and (t[0]>2088 or t[1]>2046 or t[1]<30) and mask[int(t[1]+738),int(t[0]-40)]==0]
near,_=cKDTree(xy).query(np.array(trees)[:,:2])
trees=[t for t,d in zip(trees,near) if d>4]
print('Outer trees',len(trees))
(out/'groves.fm').write_text(json.dumps(trees))
