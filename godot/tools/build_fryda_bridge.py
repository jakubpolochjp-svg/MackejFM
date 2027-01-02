"""Join the two original Hlavní třída deck profiles, preserving the four ramps."""
import numpy as np
import pack

import json
w=json.loads(json.loads((pack.src/"world.js").read_text().split("JSON.parse(")[1].split(");")[0]))
def route(*ids):
    return np.vstack([np.array(w['decks'][i])[1 if j else 0:] for j,i in enumerate(ids)])[:,[0,2,1]]-[1110,40.945,1070]

s=route('38054551','509640480')
n=route('493036654','244008427')[::-1]
up=np.array([0.,1.,0.])
def right(a):
    t=np.gradient(a,axis=0)
    # Roads run north-east in this local frame.
    r=np.cross(t,up)
    return r/np.linalg.norm(r,axis=1)[:,None]

verts=[];colors=[];collision=[]
concrete=[.44,.43,.392];dark=[.088,.094,.102];rail=[.081,.146,.161]
def quad(a,b,c,d,color,solid=False):
    verts.extend([a,b,c,a,c,d])
    colors.extend([color]*6)
    if solid:collision.extend([a,b,c,a,c,d])

def strip(a,b,color,solid=False):
    for i in range(len(a)-1):
        quad(a[i],a[i+1],b[i+1],b[i],color,solid)

def beam(a,r,lo,hi,width,color,solid=False):
    edges=[a+r*x+up*y for x,y in [(-width,lo),(-width,hi),(width,hi),(width,lo)]]
    for i in range(4):strip(edges[i-1],edges[i],color,solid)
    for i in [0,-1]:quad(*(e[i] for e in edges),color,solid)

left=s-right(s)*3.75
right_edge=n+right(n)*3.75
gap=np.linalg.norm((left-right_edge)[:,[0,2]],axis=1)
assert len(n)==len(s) and min(gap)>1.3 and max(gap)<3.5
strip(left,right_edge,dark,True)
strip(left-.72*up,right_edge-.72*up,concrete)
mid=(left+right_edge)*.5
r=right(mid)
beam(mid,r,-.035,.21,.34,concrete,True)
strip(mid-r*.34+up*.21,mid-r*.135+up*.81,concrete,True)
strip(mid+r*.34+up*.21,mid+r*.135+up*.81,concrete,True)
strip(mid-r*.135+up*.81,mid+r*.135+up*.81,[.57,.55,.49],True)
for i in [0,-1]:
    quad(mid[i]-r[i]*.34+up*.21,mid[i]+r[i]*.34+up*.21,mid[i]+r[i]*.135+up*.81,mid[i]-r[i]*.135+up*.81,concrete,True)

# Leave a through lane on the outer side for slip roads. Clip footways and
# rails wherever a branch actually crosses the pedestrian alignment.
for road,sign,ids in [(s,1,['38054341','38068388']),(n,-1,['38068386','38054514'])]:
    r=right(road)*sign
    ramps=[route(k) for k in ids]
    # Connect to the ramp edge below the wearing surface. Limit the
    # depression to the overlap and keep the original road profile intact.
    inner=road+8.25*r
    outer=road+10.3*r
    last=road+3.75*r
    for distance in np.linspace(4.5,8.25,6):
        edge=road+r*distance
        for ramp in ramps:
            dist=np.linalg.norm(edge[:,None,[0,2]]-ramp[None,:,[0,2]],axis=-1)
            near=dist.min(1)<3.55
            edge[near,1]=np.minimum(edge[near,1],ramp[dist.argmin(1)[near],1]-.045)
        strip(last,edge,dark,True)
        last=edge
    strip(road+3.75*r-.72*up,inner-.72*up,concrete)
    valid=np.ones(len(road),bool)
    for ramp in ramps:
        dist=np.linalg.norm(((inner+outer)*.5)[:,None,[0,2]]-ramp[None,:,[0,2]],axis=-1)
        valid &= dist.min(1)>4.1
    for run in np.split(np.flatnonzero(valid),np.where(np.diff(np.flatnonzero(valid))>1)[0]+1):
        if len(run)<3:continue
        print(sign,run[0],run[-1])
        a,b=inner[run],outer[run]
        lift=np.full((len(run),1),.115);lift[[0,-1]]=0.
        strip(a+lift*up,b+lift*up,[.46,.425,.365],True)
        strip(a-.72*up,a+lift*up,concrete,True)
        for j in [0,-1]:quad(a[j]-.72*up,b[j]-.72*up,b[j],a[j],concrete)
        strip(b-.72*up,b+lift*up,concrete,True)
        strip(a-.72*up,b-.72*up,concrete)
        beam(b,r[run],.10,.24,.1,concrete)
        for h in (.53,.82,1.15):beam(b,r[run],h,h+.06,.035,rail)
        for j in range(len(run)):
            beam(np.array([b[j]-.04*r[run[j]],b[j]+.04*r[run[j]]]),np.cross(up,r[run[j]]),.18,1.2,.041,rail)
        for j in range(len(b)-1):
            collision.extend([b[j],b[j+1],b[j]+1.21*up,b[j]+1.21*up,b[j+1],b[j+1]+1.21*up])

# Exposed slip-road edges. Leave the merge tapers, landings and
# crossings clear, including the 8.25 m through-lane connection above.
ramp_ids=['38054341','38068388','38068386','38054514']
samples={}
for key in ramp_ids:
    axis=route(key)
    samples[key]=[]
    for side in (-1,1):
        across=side*right(axis)
        edge=axis+2.52*across
        good=np.ones(len(axis),bool)
        for other,width in [(s,8.5),(n,8.5)]+[(route(j),2.95) for j in ramp_ids if j!=key]:
            diff=edge[:,None,:]-other[None,:,:]
            good&=~((np.linalg.norm(diff[:,:,[0,2]],axis=2)<width)&(np.abs(diff[:,:,1])<2.8)).any(1)
        good[:3]=False
        good[-3:]=False
        valid=np.flatnonzero(good)
        for run in np.split(valid,np.where(np.diff(valid)>1)[0]+1):
            if len(run)<6:continue
            a=edge[run]
            normal=across[run]
            beam(a,normal,-.06,.14,.12,concrete)
            beam(a-.075*normal,normal,.46,.74,.055,[.43,.49,.5])
            for h in (.84,1.10):beam(a,normal,h,h+.055,.035,rail)
            for j in sorted(set(range(0,len(run),2))|{len(run)-1}):
                beam(np.array([a[j]-.04*normal[j],a[j]+.04*normal[j]]),np.cross(up,normal[j]),.12,1.15,.043,rail)
            for u,v in zip(a,a[1:]):
                collision.extend([u,v,v+1.15*up,u,v+1.15*up,u+1.15*up])
            for i in run[2:-2:6]:
                samples[key].append([axis[i].tolist(),edge[i].tolist()])
    assert len(samples[key])>8
(pack.out/'ramp_checks.fm').write_text(json.dumps(samples,separators=(',',':')))
pack.write('fryda_bridge.fm',[(verts,None,colors,np.zeros((len(verts),2)),np.arange(len(verts)),b'')])
(pack.out/'fryda_bridge_collision.fm').write_bytes(np.array(collision,dtype='<f4').tobytes())
print('triangles',len(verts)//3,len(collision)//3,'length',np.linalg.norm(np.diff(mid,axis=0),axis=1).sum())
