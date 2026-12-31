"""Extend finite NPC car routes along actual approach/exit continuation roads.
Use stage53 verified north/south paths, exact west and east merges and
original lower twin carriageways. New extensions are unverified until
physical Godot automobile runs and actual clearance ray checks."""
from pathlib import Path
import numpy as np,json
from shapely import LineString,Point
p=Path(__file__).resolve().parents[1]
src=json.loads(json.loads((p.parent/'fm-data/world.js').read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]))
roads={r[-1]:r for r in src['roads']}
qa=json.load(open(p/'tools/rubik53_traffic_candidates.json'))
def ctr(k):return np.array(roads[k][4])-[1110,1070]
def concat(arrs):return np.vstack([a if i==0 else a[1:] for i,a in enumerate(arrs)])
def sample(a,step=.55):
 d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a[:,[0,-1]],axis=0),axis=1))]
 keep=np.r_[True,np.diff(d)>1e-5];a=a[keep];d=d[keep]
 t=np.linspace(0,d[-1],int(np.ceil(d[-1]/step))+1)
 return np.column_stack([np.interp(t,d,a[:,i]) for i in range(a.shape[1])])
def off(a,d):
 b=a.copy();v=np.gradient(a[:,[0,-1]],axis=0);v/=np.maximum(1e-8,np.linalg.norm(v,axis=1)[:,None])
 b[:,0]-=v[:,1]*d;b[:,-1]+=v[:,0]*d;return b
def join(exterior,core):
 line=LineString(exterior);s=line.project(Point(core[0]));pivot=np.asarray(line.interpolate(s).coords[0]);delta=core[0]-pivot
 if s<.5:return np.empty((0,2))
 ds=np.linspace(0,s,max(2,int(np.ceil(s/.55))+1));a=np.array([line.interpolate(float(t)).coords[0] for t in ds]);w=np.clip(1-(s-ds)/18,0,1);w=w*w*(3-2*w)
 return (a+delta*w[:,None])[:-1]
def blend_ramp(incoming,ramp):
 # Match the ramp center at the shared topological node, blending offset
 # in the last 16m of public main-road approach.
 a=off(sample(incoming),1.6);b=sample(ramp);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
 w=np.clip(1-(d[-1]-d)/16,0,1);w=w*w*(3-2*w)
 a+=(b[0]-a[-1])*w[:,None]
 return concat([a,b])
def blend_departure(ramp,outgoing):
 a=sample(ramp);b=off(sample(outgoing),1.6);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(b,axis=0),axis=1))]
 w=np.clip(1-d/16,0,1);w=w*w*(3-2*w)
 b+=(a[-1]-b[0])*w[:,None]
 return concat([a,b])
inbound={'W':blend_ramp(ctr('509640480'),concat([ctr('438453121'),ctr('26580926')])), 'E':off(sample(ctr('448521182')),1.6)}
outbound={'W':blend_departure(concat([ctr('26580931'),ctr('438885382')]),ctr('493036654')), 'E':off(sample(ctr('448521180')),1.6)}
routes=[]
for r in qa['routes']:
 if r['level']=='upper':
  f,_,t=r['id'].removeprefix('extended_').split('_');core=np.asarray(r['xz'])
  pre=join(inbound[f],core) if f in inbound else np.empty((0,2))
  post=join(outbound[t][::-1],core[::-1])[::-1] if t in outbound else np.empty((0,2))
  a=sample(np.vstack([pre,core,post]))
  routes.append(dict(r,xz=a.round(5).tolist(),extraRoads=({'W':['509640480','438453121'],'E':['448521182']}.get(f,[])+{'W':['438885382','493036654'],'E':['448521180']}.get(t,[]))))
 else:
  core=np.asarray(r['xyz']);westbound='166981679' in r['id'];shift=float(r['id'].split('_')[-1])
  east=off(sample(ctr('448521182' if westbound else '448521180')),shift)
  west=off(sample(concat([ctr('340355540'),ctr('493036654')]) if westbound else concat([ctr('509640480'),ctr('509640481')])),shift)
  v=core[:,[0,2]]
  pre=join(east if westbound else west,v)
  post=join(west[::-1] if westbound else east[::-1],v[::-1])[::-1]
  # Actual Godot broad upper physical support is sampled only outside the
  # previously verified lower corridor near non-overlapping approach roads.
  a=np.vstack([np.column_stack([pre[:,0],np.full(len(pre),core[0,1]),pre[:,1]]),core,np.column_stack([post[:,0],np.full(len(post),core[-1,1]),post[:,1]])])
  a=sample(a)
  # This legacy bridge ribbon starts outside its actual supported footprint
  # for the -1.6m eastern lane. First physical ray fell 9.2m to terrain;
  # begin safely inside the documented approach, not at an unsupported edge.
  if r['id']=='full_lower_166981685_-1.6':a=a[12:]
  routes.append(dict(r,xyz=a.round(5).tolist(),extraRoads=['448521182','340355540','493036654'] if westbound else ['509640480','509640481','448521180']))
for r in routes:
 a=np.array(r.get('xyz',r.get('xz')));v=a[:,[0,-1]];r['routeLengthM']=round(np.linalg.norm(np.diff(v,axis=0),axis=1).sum(),3)
 r['endpointDistancesM']=[round(float(np.linalg.norm(v[i]-[538,295])),2) for i in [0,-1]]
 print(r['id'],r['routeLengthM'],r['endpointDistancesM'])
(p/'tools/rubik54_exit_candidates.json').write_text(json.dumps({'source':'Stage53 actual verified lanes extended along public source connected bridge/road alignments for NPC car continuation. Candidate only until actual physical car QA.' ,'routes':routes},separators=(',',':'))+'\n')
