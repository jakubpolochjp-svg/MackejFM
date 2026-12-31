"""Close the four visible portal-side seams between the original cut and tunnel
walls. Endpoint geometry is read from the exact previous mesh, not guessed."""
from pathlib import Path
import numpy as np,struct,zlib,json,hashlib
import pack
world=Path(__file__).resolve().parents[1]/'world';pack.out=world
data=(world/'rubik49_structures.fm').read_bytes();raw=zlib.decompress(data[8:]);q=0;groups=[]
for i in range(struct.unpack_from('<I',data,4)[0]):
 f=[]
 for j in range(6):
  sz=struct.unpack_from('<I',raw,q)[0];q+=4;f.append(raw[q:q+sz]);q+=sz
 groups.append(np.frombuffer(f[0],'<f4').reshape(-1,3).astype(float))
c=np.array([518.025,303.06]);d=np.array([38.33,-14.995]);d/=np.linalg.norm(d);n=np.array([-d[1],d[0]])
def endpoint(group,side,west,inner):
 p=groups[group];v=p[:,[0,2]]-c;s=v@d;l=v@n
 mask=(side*l>6.8)&(side*l<9.5)
 if inner:station=s[mask].min() if west else s[mask].max()
 else:
  ss=s[mask&((s<10) if west else (s>30))]
  station=ss.max() if west else ss.min()
 ids=mask&(abs(s-station)<.055)
 v=p[ids]
 assert len(v)>=2
 lo=v[np.argmin(v[:,1])];hi=v[np.argmax(v[:,1])]
 return lo,hi,float(station),float(np.mean(l[ids]))
faces=[];joins=[]
for side in [-1,1]:
 for west in [True,False]:
  a,b,s1,l1=endpoint(4,side,west,False)
  d0,c0,s2,l2=endpoint(0,side,west,True)
  # Extend exact endpoint by 8 cm into the existing wall, not into the road.
  # Wall varies laterally only over the seam; lower corridor remains 15.1 m.
  outward=-1 if west else 1
  shift=np.array([d[0],0,d[1]])*.10
  a=a+shift*outward;b=b+shift*outward;d0=d0-shift*outward;c0=c0-shift*outward
  # Double sided closed strip thickness extends away from the lower road.
  inner=np.array([a,d0,c0,b]);out=inner+np.array([n[0],0,n[1]])*side*.17
  for ring in [inner,out[::-1]]:
   faces.extend([ring[[0,1,2]],ring[[0,2,3]]])
  for i in range(4):
   j=(i+1)%4;faces.extend([np.array([inner[i],inner[j],out[j]]),np.array([inner[i],out[j],out[i]])])
  joins.append({'side':side,'portal':'west' if west else 'east','cutStation':s1,'tunnelStation':s2,'cutLateral':l1,'tunnelLateral':l2,'bottoms':[a.tolist(),d0.tolist()],'tops':[b.tolist(),c0.tolist()]})
p=np.concatenate(faces);assert len(faces)==48
# Ensure each part lies well outside both 2-lane travel ribbons.
laterals=(p[:,[0,2]]-c)@n;assert abs(laterals).min()>7.45
pack.write('rubik50_portal_joins.fm',[(p,None,[.31,.32,.30],p[:,[0,2]]/2,np.arange(len(p)),b'')])
# Continuous narrow paved shoulder between the lower road and the real
# retaining wall. Reconstruct the inner edge from the existing wall bottom
# profiles, never cover the 4 travel lanes or generate a new road level.
shoulders=[]
H=np.frombuffer(zlib.decompress((world/"region.fm").read_bytes()),"<f4").reshape(2017,2049)
def terrain(p):
 x,z=np.array(p)+[1070,1040];j=int(x);i=int(z);u=x-j;v=z-i;return float((1-v)*((1-u)*H[i,j]+u*H[i,j+1])+v*((1-u)*H[i+1,j]+u*H[i+1,j+1]))
for side in [-1,1]:
 points=[]
 for group in [0,4]:
  v=groups[group];local=v[:,[0,2]]-c;ss=local@d;ll=local@n
  mask=(side*ll>7.45)&(side*ll<10.)&(ss>-43)&(ss<84)&(v[:,1]<-22.)
  for x,y,z in v[mask]:
   p=np.array([x,z]);s0=float((p-c)@d);l0=float((p-c)@n)
   points.append([s0,l0,y+.34])
 points=np.asarray(points);idx=np.argsort(points[:,0]);points=points[idx]
 # Remove coincident wall faces; interpolate reference lower shoulder at
 # half-metre stations. A small inward shoulder is outside the car lanes.
 ss=np.arange(-40.,81.,.6)
 for sa,sb in zip(ss,ss[1:]):
  row=[]
  for s0 in [sa,sb]:
   l=float(np.interp(s0,points[:,0],points[:,1]));y=float(np.interp(s0,points[:,0],points[:,2]))
   for la in [side*7.12,l+side*.04]:
    xz=c+d*s0+n*la;yy=y if abs(la-side*7.12)<.001 else max(y,terrain(xz)+.045);row.append(np.array([xz[0],yy,xz[1]]))
  if side>0:row=[row[0],row[1],row[3],row[2]]
  else:row=[row[1],row[0],row[2],row[3]]
  shoulders.extend([np.array(row)[[0,1,2]],np.array(row)[[0,2,3]]])
pp=np.concatenate(shoulders);pack.write('rubik50_shoulders.fm',[(pp,None,[.35,.35,.33],pp[:,[0,2]]/2,np.arange(len(pp)),b'')])
report={'schema':1,'joins':joins,'faces':len(faces),'shoulderFaces':len(shoulders),'minDistanceFromRoadCenterM':float(abs(laterals).min()),'sha256':hashlib.sha256((world/'rubik50_portal_joins.fm').read_bytes()).hexdigest()}
(Path(__file__).parent/'rubik50_tunnel_qa.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
