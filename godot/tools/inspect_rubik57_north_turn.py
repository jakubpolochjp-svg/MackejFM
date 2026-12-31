"""Measure simulated legacy NPC turn envelope against verified northbound
game route. This gate is a fictional simulation rule."""
import numpy as np,struct,json
from pathlib import Path
w=Path(__file__).resolve().parents[1]/'world'
def paths(p):
    b=p.read_bytes();i=0
    while i<len(b):
        n=struct.unpack_from('<I',b,i)[0];i+=4
        yield np.frombuffer(b,dtype='<f4',count=3*n,offset=i).reshape(-1,3)
        i+=n*12
a=list(paths(w/'traffic.fm'))[177];l=list(paths(w/'rubik55_traffic.fm'))[7]
def sample(a,t):
    i=np.floor(t).astype(int);return a[i]+(a[i+1]-a[i])*(t-i)[:,None]
def poses(a,t):
    h=sample(a,t+1.34);r=sample(a,t-1.34);f=(h-r)[:,[0,2]]
    f/=np.linalg.norm(f,axis=1)[:,None]
    return ((h+r)*.5)[:,[0,2]],f
t=np.arange(285,350,.1);u=np.arange(280,355,.1);p,d=poses(a,t);q,e=poses(l,u)
d0=d[:,::-1]*[1,-1];e0=e[:,::-1]*[1,-1];delta=q[None,:,:]-p[:,None,:]
dot=lambda x,y:np.sum(x*y,axis=-1)
d=d[:,None,:];d0=d0[:,None,:];e=e[None,:,:];e0=e0[None,:,:]
hit=np.ones((len(t),len(u)),bool)
for axis in [d,d0,e,e0]:
    radius=1.02*(abs(dot(axis,d0))+abs(dot(axis,e0)))+2.49*(abs(dot(axis,d))+abs(dot(axis,e)))
    hit&=abs(dot(axis,delta))<radius
legacy=t[hit.any(1)];north=u[hit.any(0)]
result={'legacyRoute':177,'northboundRouteWithinLocal':7,'legacyConflictIndex':[round(float(legacy[0]),2),round(float(legacy[-1]),2)],'northboundConflictIndex':[round(float(north[0]),2),round(float(north[-1]),2)],'gameYieldIndex':318.,'gameClearIndex':333.,'notes':'Conservative horizontal vehicle footprint 1.02 x 2.49 m half extents (game only), sampled every .1m. Actual 177 spawn positions use stride32 from5; index325 previously in conflict. Exclude spawn within turn and yield until outgoing same-level corridor clears. Not real-world traffic control.'}
assert result['legacyConflictIndex'][0]>318. and result['legacyConflictIndex'][1]<333.
print(json.dumps(result,indent=2))
