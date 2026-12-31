"""Generate *unactivated* E/W continuations from actual public game source
road IDs discovered in stage57. No routes are accepted until collision floor,
actual driving, and exact legacy handoff are tested."""
from pathlib import Path
import numpy as np,json,struct
root=Path(__file__).resolve().parents[1]
def paths(p):
    b=p.read_bytes();i=0
    while i<len(b):
        n=struct.unpack_from('<I',b,i)[0];i+=4
        yield np.frombuffer(b,dtype='<f4',count=3*n,offset=i).reshape(-1,3)
        i+=n*12
def read(name,key):
    s=(root.parent/'fm-data'/name).read_text()
    return {str(r[-1]):r for r in json.loads(json.loads(s.split('JSON.parse(',1)[1].rsplit(')',1)[0]))[key]}
roads=read('world.js','roads');roads.update(read('outer.js','r'))
chains={'E':['1067219971','29357953','542417464','420795167','542417463','27561519','27561520','1067219968','542417462'],
        'W':['244008427','38054550','38059289','38059312','493036653','542417465']}
routes=list(paths(root/'world/rubik55_traffic.fm'));legacy=list(paths(root/'world/traffic.fm'))
targets={'E':(206,208),'W':(237,2080)}
def cum(a):return np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
def smooth(a):
    # Circular tangent fillets through each connected source node. At the
    # tight east turn a quadratic fillet measured radius 1.27m, below the
    # game's real steering circle; choose a legal continuous arc within
    # neighboring source road lengths, then physically verify clearance.
    lens=np.linalg.norm(np.diff(a,axis=0),axis=1)
    directions=np.diff(a,axis=0)/lens[:,None]
    amt=np.zeros(len(a));ang=np.zeros(len(a))
    for i in range(1,len(a)-1):
        v,w=directions[i-1],directions[i]
        theta=np.arccos(np.clip(v@w,-1,1))
        ang[i]=theta
        if theta<.012:continue
        amt[i]=min(7.5*np.tan(theta*.5),lens[i-1]*.92,lens[i]*.92)
    for i,L in enumerate(lens):
        if amt[i]+amt[i+1]>L*.985:
            f=L*.985/(amt[i]+amt[i+1]);amt[i]*=f;amt[i+1]*=f
    out=[a[0]]
    for i in range(1,len(a)-1):
        p=a[i];v,w=directions[i-1],directions[i]
        if amt[i]<.03 or ang[i]<.012:out.append(p);continue
        R=amt[i]/np.tan(ang[i]*.5)
        sign=1 if v[0]*w[1]-v[1]*w[0]>0 else -1
        left=p-v*amt[i];right=p+w*amt[i]
        center=left+np.array([-v[1],v[0]])*sign*R
        start=np.arctan2(left[1]-center[1],left[0]-center[0])
        arc=np.linspace(start,start+sign*ang[i],max(3,int(np.ceil(R*ang[i]/.18))+1))
        pts=center+R*np.column_stack([np.cos(arc),np.sin(arc)])
        assert np.linalg.norm(pts[-1]-right)<1e-4
        out.extend(pts)
    out.append(a[-1]);return np.asarray(out)
def sample(a,t):
    s=cum(a);return np.column_stack([np.interp(t,s,a[:,i]) for i in range(2)])
def project(a,p):
    x=a[:-1];v=np.diff(a,axis=0);q=np.clip(np.sum((p-x)*v,axis=1)/np.sum(v*v,axis=1),0,1)
    dist=np.linalg.norm(x+q[:,None]*v-p,axis=1);i=dist.argmin()
    return float(cum(a)[i]+q[i]*np.linalg.norm(v[i]))
def ease(t):
    x=np.clip(t,0.,1.);return x*x*(3-2*x)
results=[]
for side in ('E','W'):
    ids=chains[side];points=[]
    for road in ids:
        r=roads[road];a=np.array(r[4])-[1110,1070]
        if len(points):
            assert np.linalg.norm(points[-1]-a[0])<.05,(road,points[-1],a[0])
            points.extend(a[1:])
        else:points.extend(a)
    center=smooth(np.asarray(points));k,j=targets[side];old=legacy[k]
    target=old[j,[0,2]]
    cut=project(center,target)
    t=np.arange(0.,cut,.5);t=np.r_[t,cut]
    base=sample(center,t);v=np.gradient(base,axis=0);v/=np.maximum(np.linalg.norm(v,axis=1)[:,None],1e-8);normal=v[:,::-1]*[-1,1]
    group=(2,3) if side=='E' else (0,1)
    for i in group:
        start=routes[i][-1].astype(float);offset=float((start[[0,2]]-base[0])@normal[0])
        last_offset=float((target-base[-1])@normal[-1])
        if side=='E':
            # First source segment is three lanes followed by a single-lane
            # connector. Blend the known two approach lanes to its real center.
            o=offset*(1-ease((t-26.)/50.))
            # The exact legacy lane begins at the final source junction.
            o+=last_offset*ease((t-cut+24.)/24.)
        else:
            # Continue the known two-lane road, merge to the verified old
            # right-hand route only after a long, gentle approach.
            o=offset+(last_offset-offset)*ease((t-32.)/65.)
        a=base+normal*o[:,None]
        # Exact continuity to current route endpoint and old route target.
        a+=(start[[0,2]]-a[0])*(1-ease(t/14.))[:,None]
        a+=(target-a[-1])*ease((t-cut+18.)/18.)[:,None]
        a[0]=start[[0,2]];a[-1]=target
        # A few exact legacy samples follow for ray and actual car QA.
        tail=old[(j+np.arange(1,13))%len(old)][:,[0,2]]
        a=np.vstack([a,tail])
        results.append({'id':f'{side}_{i}','side':side,'matchingRoutes':[x for x,vv in enumerate(routes) if np.linalg.norm(vv[-1]-start)<.0001 and x in [0,1,2,3,5,6,8,9]],'localRouteIndex':i,'legacyRoute':k,'legacyAt':j,'sourceRoadIds':ids,'startXYZ':start.tolist(),'joinCandidateXZ':target.tolist(),'newLengthM':float(cum(a)[-1]),'xz':a.round(6).tolist()})
        print(side,i,'start offset',offset,'end offset',last_offset,'distance',round(float(cum(a)[-1]),2), 'matching',results[-1]['matchingRoutes'])
(root/'tools/rubik59_east_west_exit_candidates.json').write_text(json.dumps({'source':'Connected source public game road centerlines from pinned stage55 world.js/outer.js. Rounded centerline corner candidates, lane merge and actual legacy overlap. Not active or physically verified.','routes':results},separators=(',',':'))+'\n')
