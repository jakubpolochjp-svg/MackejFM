"""Road ribbons use final road profiles, distinct upper and lower collision surfaces."""
from transport_geometry import *
from traffic import O, kinds, heights, LineString, shapely

def additional(existing):
 # Only infer a missing profile where the measured elevation grid covers both ends.
 widths=dict(primary=8.2,secondary=7.5,tertiary=6.4,residential=5.1,unclassified=4.5)
 for r in world['roads']+O['r']:
  name,kind,bridge,_,line,width,lanes=r[:7]
  if kind not in kinds or not bridge or len(line)<2 or r[18] in existing:continue
  if not all(40<=x<=6440 and -738<=z<=3102 for x,z in line):continue
  l=LineString(line)
  if l.length<1:continue
  t=np.linspace(0,l.length,int(np.ceil(l.length/1.5))+1)
  xy=shapely.get_coordinates(shapely.line_interpolate_point(l,t))
  h=heights(*xy.T)
  grade=np.linspace(h[0],h[-1],len(t))
  # Keep the ribbon above terrain and limit changes of grade on short approaches.
  y=np.maximum(h,grade)
  for a in [y,y[::-1]]:
   for i in range(1,len(a)):a[i]=max(a[i],a[i-1]-.12*t[1])
  if max(abs(y[0]-h[0]),abs(y[-1]-h[-1]))>.14:
   print('skipped grade',r[18]);continue
  existing.add(r[18])
  w=width or (max(3,min(18,lanes*3.05)) if lanes else widths.get(kind,5.2))
  yield [r[18],name,kind,w,True,np.column_stack([xy,y+41]).tolist()]

def approaches(routes):
 # Join the raised road over the Ostravice to the two surveyed approach roads.
 deck=next(r for r in routes if r[0]=='41115794')
 for key,end in [('542417470',0),('41115793',-1)]:
  row=next(r for r in world['roads'] if r[18]==key)
  center=LineString(row[4])
  t=np.linspace(0,center.length,int(np.ceil(center.length))+1)
  xy=shapely.get_coordinates(shapely.line_interpolate_point(center,t))
  h=heights(*xy.T)
  landing=deck[-1][end]
  if math.dist(xy[0],landing[:2])>math.dist(xy[-1],landing[:2]):
   xy=xy[::-1];h=h[::-1]
  assert math.dist(xy[0],landing[:2])<.01
  distance=min(40.,center.length)
  last=np.searchsorted(t,distance)
  ramp=np.linspace(landing[2]-41,h[last],last+1)
  y=np.maximum(h[:last+1],ramp)
  assert abs(y[0]-landing[2]+41)<.01 and max(abs(np.diff(y)))<.16
  yield [key,row[0],row[1],7.5,False,np.column_stack([xy[:last+1],y+41]).tolist()]

def decks():
 routes=load(region/'transport.json')['road']
 extra=list(additional({r[0] for r in routes}))
 routes.extend(extra)
 routes.extend(approaches(routes))
 print(len(extra),'additional road bridges')
 checks=[]
 cells=set()
 tops=([],[],[]);shell=([],[],[])
 sample=None
 def panel(vertices):add(shell,vertices,[(0,0)]*4)
 columns=[]
 segments=0
 for ident,name,kind,width,bridge,line in routes:
  if len(line)<2 or kind in ('cycleway','footway','steps','path'):continue
  pts=np.array(line,dtype=float)
  if pts.shape[1]!=3:continue
  pts[:,2]-=41
  pts[:,2]+=.055
  raised=pts[:,2]-heights(*pts[:,:2].T)
  if not bridge and raised.max()<.25 and kind not in ("secondary","secondary_link"):continue
  if kind=='secondary':width=max(7.5,width)
  if kind=='secondary_link':width=max(5.2,width)
  half=width*.5
  if bridge:
   x,z,y=pts[len(pts)//2]
   checks.append([ident,x-1110,y,z-1070])
  for a,b in zip(pts,pts[1:]):
   low=np.floor((np.minimum(a[:2],b[:2])-[1110,1070]-half-2)/24).astype(int)
   high=np.floor((np.maximum(a[:2],b[:2])-[1110,1070]+half+2)/24).astype(int)
   cells.update((x,z) for x in range(low[0],high[0]+1) for z in range(low[1],high[1]+1))
  rows=[]
  length=0
  next_pier=12.
  for i,(x,z,y) in enumerate(pts):
   dx,dz=pts[min(i+1,len(pts)-1),:2]-pts[max(i-1,0),:2]
   norm=math.hypot(dx,dz)
   if norm<.001:continue
   if i:length+=np.linalg.norm(pts[i,:2]-pts[i-1,:2])
   nx,nz=dz/norm,-dx/norm
   def p(o,h):return [x+o*nx,y+h,z+o*nz]
   a,b=p(-half,0),p(half,0)
   rows.append((a,b,p(-half,-.72),p(half,-.72),length))
   if length>=next_pier and raised[i]>2.5:
    next_pier=length+24
    columns.append([x-1110,y-.65,z-1070,raised[i]-.4])
   if ident=='38059289' and i==len(pts)//2:sample=[x-1110,y,z-1070]
  for a,b in zip(rows,rows[1:]):
   if b[4]-a[4]<.001:continue
   add(tops,[a[0],b[0],b[1],a[1]],[(0,a[4]),(0,b[4]),(1,b[4]),(1,a[4])])
   panel([a[0],a[2],b[2],b[0]])
   panel([a[1],b[1],b[3],a[3]])
   panel([a[2],a[3],b[3],b[2]])
  segments+=1
 def export(key,buff,col):
  p,ix,uv=buff
  write(key+'.fm',[(np.array(p)-[1110,0,1070],None,col,uv,ix,b'')])
 export('decks',tops,[1]*3);export('girders',shell,[.33,.32,.28])
 (out/'bridge_cells.fm').write_text(json.dumps(sorted(cells)))
 (out/'bridge_checks.fm').write_text(json.dumps(checks))
 assert sample
 (out/'piers.fm').write_text(json.dumps([sample,columns]))
 print(segments,'profiles',len(columns),'supports',sample)
if __name__=='__main__':decks()
