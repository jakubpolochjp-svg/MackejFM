"""Road ribbons use final road profiles, distinct upper and lower collision surfaces."""
from transport_geometry import *
def decks():
 routes=load(region/'transport.json')['road']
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
  raised=np.array([y-ground(x,z) for x,z,y in pts])
  if not bridge and raised.max()<.25:continue
  if kind=='secondary':width=max(7.5,width)
  if kind=='secondary_link':width=max(5.2,width)
  half=width*.5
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
 assert sample
 (out/'piers.fm').write_text(json.dumps([sample,columns]))
 print(segments,'profiles',len(columns),'supports',sample)
if __name__=='__main__':decks()
