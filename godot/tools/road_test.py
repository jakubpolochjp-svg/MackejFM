"""Directed road paths for continuous driving tests. Calculate using the original OSM network."""
from traffic import *
from scipy.spatial import cKDTree
def drive_paths():
 idx={}
 edges={}
 for row in world['roads']+O['r']:
  kind=row[1]
  if kind not in kinds or row[8] or row[9] in ('private','no'):continue
  p=[(round(a,1),round(b,1)) for a,b in row[4]]
  one=row[13] in ('yes','1','-1') or row[12]=='roundabout'
  if row[13]=='-1':p.reverse()
  for a,b in zip(p,p[1:]):
   if not all(48<x<6432 and -730<z<3094 for x,z in (a,b)) or math.dist(a,b)<.15:continue
   i=idx.setdefault(a,len(idx));j=idx.setdefault(b,len(idx))
   edges[i,j]=row
   if not one:edges[j,i]=row
 pts=np.array(list(idx))
 tree=cKDTree(pts)
 weights=[math.dist(pts[a],pts[b])*(1.4 if r[1]=='residential' else 1) for (a,b),r in edges.items()]
 # Route over directed segments, so a shortest path cannot switch carriageways
 # with a physically impossible hairpin at a single graph vertex.
 arcs=list(edges)
 starts=defaultdict(list)
 ends=defaultdict(list)
 for k,(i,j) in enumerate(arcs):
  starts[i].append(k)
  ends[j].append(k)
 vector=pts[np.array(arcs)[:,1]]-pts[np.array(arcs)[:,0]]
 vector/=np.linalg.norm(vector,axis=1)[:,None]
 links=[];cost=[]
 for k,(i,j) in enumerate(arcs):
  for nxt in starts[j]:
   angle=vector[k]@vector[nxt]
   if angle<-.58:continue
   links.append((k,nxt))
   cost.append(weights[nxt]+15*(1-angle))
 graph=csr_matrix((cost,np.array(links).T),shape=(len(arcs),len(arcs)))
 labels={'centrum':(2,13),'dobra':(4825,1695),'sle':(2311,1049),'mistek':(-28,1407),'most':(-515,605),'north':(-18,-745),'station':(500,863)}
 for src,dst in [('centrum','dobra'),('north','mistek'),('most','station'),('mistek','sle'),('station','centrum')]:
  a,b=tree.query(np.array([labels[src],labels[dst]])+[1110,1070])[1]
  distance,prev=dijkstra(graph,indices=starts[a],return_predecessors=True)
  routes=distance[:,ends[b]]+np.array(weights)[starts[a],None]
  origin,goal=np.unravel_index(routes.argmin(),routes.shape)
  assert np.isfinite(routes[origin,goal]),(src,dst)
  edge=ends[b][goal]
  ids=[b]
  while edge>=0:
   ids.append(arcs[edge][0]);edge=prev[origin,edge]
  ids.reverse()
  line=LineString(pts[ids])
  coords=shapely.get_coordinates(shapely.line_interpolate_point(line,np.arange(0,line.length,1.)))
  smooth=gaussian_filter1d(coords,2.,axis=0,mode='nearest')
  rows=[edges[i,j] for i,j in zip(ids,ids[1:])]
  print(src,dst,int(line.length),list(dict.fromkeys(r[0] for r in rows)),set(r[18] for r in rows if r[2]))
  yield np.column_stack([smooth[:,0]-1110,heights(*smooth.T),smooth[:,1]-1070])
if __name__=='__main__':
 store('drives',list(drive_paths()))
 (out/'drives.fm').replace(root/'godot/tools/drives.fm')
