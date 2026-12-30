"""Fit models to the baked map using the same paired datums and thresholds as the web renderer."""
from pack import *
catalog=js(src/"city-stream-catalog.js")
from transport_geometry import ground
north=np.frombuffer(zlib.decompress((out/'outer.fm').read_bytes()),'<f4').reshape(1921,3201)
def level(x,z):
 if 40<=x<=2088 and 30<=z<=2046:return float(ground(x,z))
 x,z=(x-40)*.5,(z+738)*.5
 i,j=int(x),int(z)
 return float((north[j,i]*(1-x+i)+north[j,i+1]*(x-i))*(1-z+j)+(north[j+1,i]*(1-x+i)+north[j+1,i+1]*(x-i))*(z-j))
anchors={}
for pair,x,z,b in [(['BU.29274620','BU.29274621'],1672.2,1253.25,307.9747619628906),(['BU.29274618','BU.29274619'],1699.8,1239.7,308.39874267578125),(['OB.91730779','OB.91730425'],2356.23,1510.145,302.1398162841797),(['BU.29276119'],1956.4,1226,None),(['BU.29274801'],1573,1590,None)]:
 for id in pair:anchors[id]=(x,z,b)
def datum(key,x,z,bpv):
 if key not in anchors:return level(x,z)
 a,b,base=anchors[key]
 return level(a,b)+(bpv-base if base is not None else 0)
def foundation(key,x,z,y,p):
 # Extend only the lowest support vertices downwards; leave upper floors and door heads fixed.
 bottom=p[:,1].min()
 low=p[:,1]<bottom+.02
 if low.sum()>=6:
  support=p[low]
  base=np.array([level(x+a,z+b)-y for a,_,b in support])
  if (base<support[:,1]).any():
   p[low,1]=np.minimum(support[:,1],base-.15)
 if key not in anchors or not key.startswith('BU.'):return
 low=np.abs(p[:,1]+1.05)<.001
 p[low,1]=min([-1.05]+[level(x+a,z+b)-y-.35 for a,_,b in p[low]])
 if key=='BU.29274621':
  near=(p[:,1]>=0)&(p[:,1]<.9)&(np.hypot(x+p[:,0]-1659.6,z+p[:,2]-1262.55)<1.65)
  p[near,1]+=level(1660.6,1261.7)-y
def locate():
 rows=load(root/'outputs/datum08.json')
 slots={r['id']:i+1 for i,r in enumerate(catalog['targets'])}
 for r in rows:
  r[3]=datum(r[0],r[2]+1110,r[4]+1070,r[3])
  r.append(slots[r[0]])
 (out/'neighborhood.fm').write_text(json.dumps(rows,ensure_ascii=False))
if __name__=='__main__':locate()
