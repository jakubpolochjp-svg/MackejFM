from corridor import *
from blocks import blocks
from scipy.ndimage import gaussian_filter1d

def houses(y):
 ids={row[0] for row in world['buildings']}
 rows=list(world['buildings'])
 for poly,h,_,_,name,ref in O['b']:
  ident='OB.'+str(ref)
  if ident in ids or len(poly)<6:continue
  xy=pairs(poly)
  x,z=xy.mean(axis=0)
  if 0<x<6500 and -800<z<3200:rows.append([ident,name,[xy],0,h*.1,False])
 blocks(y,rows)

def trainbed(y):
 p=np.fromfile(out/'service.fm','<f4').reshape(-1,3)
 x,z=p[:,0]+1110,p[:,2]+1070
 alt=map_coordinates(y,[(z+738)/2,(x-40)/2],order=1)
 level=gaussian_filter1d(alt,10)
 for _ in range(2):
  level=np.maximum(level,alt)
  for i in range(1,len(level)):level[i]=max(level[i],level[i-1]-.042)
  for i in range(len(level)-2,-1,-1):level[i]=max(level[i],level[i+1]-.042)
  level=gaussian_filter1d(level,4)
 p[:,1]=level+.19
 print('grade',np.abs(np.diff(level)).max(),'clearance',(p[:,1]-alt).min(),(p[:,1]-alt).max())
 p.tofile(out/'service.fm')
 lateral=np.column_stack([np.gradient(z),np.zeros_like(z),-np.gradient(x)])
 lateral/=np.linalg.norm(lateral,axis=1)[:,None]
 bins=defaultdict(lambda:([],[],[]))
 profiles=[]
 for o in [-2.15,-1.59,1.59,2.15]:
  v=p+[1110,0,1070]+lateral*o
  if abs(o)>2:
   v[:,1]=np.minimum(v[:,1]-.24,map_coordinates(y,[(v[:,2]+738)/2,(v[:,0]-40)/2],order=1)-.2)
  profiles.append(v)
 for i in range(len(p)-1):
  data=bins[int(x[i]/128),int(z[i]/128)]
  for j,(l,r) in enumerate([(-2.15,-1.59),(-1.59,1.59),(1.59,2.15)]):
   a,b=profiles[j:j+2]
   add(data,[a[i],a[i+1],b[i+1],b[i]],[(l,i),(l,i+1),(r,i+1),(r,i)])
 batch('line',bins)
if __name__=='__main__':
 y=np.frombuffer(zlib.decompress((out/'outer.fm').read_bytes()),'<f4').reshape(1921,3201)
 trainbed(y)
 houses(y)
