"""Find continuous driving loops on mapped road segments with no immediate U-turn or endpoint teleport."""
from corridor import *
from locations import north
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.ndimage import gaussian_filter1d
import shapely
from shapely import Polygon
from collections import Counter
import heapq
kinds={'primary','primary_link','secondary','secondary_link','tertiary','tertiary_link','residential','unclassified','living_street'}
def links():
 edges={}
 for row in world['roads']+O['r']:
  kind=row[1]
  if kind not in kinds or row[2] or row[8] or row[9] in ('private','no'):continue
  p=[(round(a,1),round(b,1)) for a,b in row[4]]
  one=row[13] in ('yes','1','-1') or row[12]=='roundabout'
  if row[13]=='-1':p.reverse()
  lane=0. if one and (row[6] or 1)<=1 else (1.22 if kind in ('residential','unclassified','living_street') else 1.55)
  for a,b in zip(p,p[1:]):
   if not all(48<x<6432 and -730<z<3094 for x,z in (a,b)) or math.dist(a,b)<.15:continue
   edges[a,b]=lane
   if not one:edges[b,a]=lane
 return edges
def cycles(edges):
 look=defaultdict(list)
 arr=list(edges)
 for i,(a,b) in enumerate(arr):look[a].append(i)
 cost=[];rows=[];cols=[]
 for i,(a,b) in enumerate(arr):
  for j in look[b]:
   c=arr[j][1]
   if a==c:continue
   cos=((b[0]-a[0])*(c[0]-b[0])+(b[1]-a[1])*(c[1]-b[1]))/math.dist(a,b)/math.dist(b,c)
   if cos<-.70:continue
   cost.append(math.dist(b,c)+14*(1-cos))
   rows.append(i);cols.append(j)
 graph=csr_matrix((cost,(rows,cols)),(len(arr),len(arr)))
 back=graph.T.tocsr()
 covered=set();found=set()
 for i in sorted(range(len(arr)),key=lambda i:-math.dist(*arr[i])):
  if i in covered:continue
  prev=back.indices[back.indptr[i]:back.indptr[i+1]]
  if not len(prev):continue
  dist,pred=dijkstra(graph,indices=i,return_predecessors=True,limit=3400)
  j=prev[np.argmin(dist[prev])]
  if not np.isfinite(dist[j]):continue
  ids=[]
  while j!=i:
   ids.append(j);j=pred[j]
  ids.append(i);ids.reverse()
  if len(set(ids)-covered)<2:continue
  route=[(*arr[k][0],edges[arr[k]]) for k in ids]
  length=sum(math.dist(*arr[k]) for k in ids)
  if length<145 or len(set(r[:2] for r in route))!=len(route):continue
  yield route
  covered.update(ids)

def lanes(route):
 p=np.array(route+[route[0]])
 ds=np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1)
 d=np.r_[0,np.cumsum(ds)]
 t=np.linspace(0,d[-1],round(d[-1]),endpoint=False)
 x,z,off=[np.interp(t,d,a) for a in p.T]
 def smooth(v,sigma):return gaussian_filter1d(v,sigma,mode='wrap')
 x,z=smooth(x,2.4),smooth(z,2.4)
 dx,dz=np.roll(x,-1)-np.roll(x,1),np.roll(z,-1)-np.roll(z,1)
 f=smooth(off,3)/np.maximum(.05,np.hypot(dx,dz))
 # Positive z faces south. Eastbound traffic keeps to the south side.
 return smooth(x-f*dz,1.3),smooth(z+f*dx,1.3)
def heights(x,z):
 inside=(x<2088)&(z>30)&(z<2046)
 return np.where(inside,map_coordinates(H,[z-30,x-40],order=1),map_coordinates(north,[(z+738)*.5,(x-40)*.5],order=1))
def routes():
 network=links()
 print('segments',len(network),flush=True)
 bank=np.array(Image.open(out/'roads.fm'))[:,:,0]
 blocks=[Polygon(poly[0],poly[1:]).buffer(0) for _,_,poly,*_ in world['buildings']]+[Polygon(pairs(r[0])).buffer(0) for r in O['b'] if len(r[0])>5]
 tree=shapely.STRtree(blocks)
 miss=Counter()
 paths=[]
 for route in cycles(network):
  x,z=lanes(route)
  if bank[(z+738).astype(int),(x-40).astype(int)].max()>200:miss['water']+=1;continue
  y=heights(x,z)
  if np.abs(y-np.roll(y,1)).max()>.28:miss['grade']+=1;continue
  line=LineString(np.column_stack([x,z]))
  if len(tree.query(line,predicate='dwithin',distance=1.13)):miss['building']+=1;continue
  if np.hypot(x-np.roll(x,1),z-np.roll(z,1)).min()<.18:miss['tight']+=1;continue
  path=np.column_stack([x-1110,y+.024,z-1070])
  paths.append(path)
 print(len(paths),sum(map(len,paths)),miss)
 print('nearest',sorted(round(np.linalg.norm(p[:,[0,2]],axis=1).min()) for p in paths)[:9])
 store('traffic',paths)
def store(name,paths):
 with (out/(name+'.fm')).open('wb') as f:
  for path in paths:
   f.write(struct.pack('<I',len(path)))
   f.write(np.asarray(path,dtype='<f4').tobytes())
if __name__=='__main__':routes()
