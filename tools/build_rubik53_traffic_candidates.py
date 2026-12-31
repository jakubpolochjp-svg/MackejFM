"""Finite local directional routes along actual public map roads, extending
validated Rubikova approaches beyond the normal local traffic population range.
QA candidates only until physically tested. Never invent connectors or loop
from route end back to start."""
from pathlib import Path
import numpy as np,json
from shapely import LineString,Point
p=Path(__file__).resolve().parents[1]
src=json.loads(json.loads((p.parent/'fm-data/world.js').read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]))
roads={r[-1]:r for r in src['roads']}
# Results of the initial extended candidates are preserved outside this generator.
qa=json.load(open(p/'tools/rubik51_extended_qa.json'))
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
def join(exterior,core): # exterior->core[0]; exact closest projection and smooth offset continuity
 line=LineString(exterior);s=line.project(Point(core[0]));pivot=np.asarray(line.interpolate(s).coords[0]);delta=core[0]-pivot
 if s<.5:return np.empty((0,2))
 ds=np.linspace(0,s,max(2,int(np.ceil(s/.55))+1));a=np.array([line.interpolate(float(t)).coords[0] for t in ds])
 w=np.clip(1-(s-ds)/17,0,1);w=w*w*(3-2*w)
 return (a+delta*w[:,None])[:-1]
n_ids=['23721515'];s_ids=['166280720','485592967','485592968','485592996']
n=sample(ctr(n_ids[0]));s=sample(concat([ctr(k) for k in s_ids]))
inbound={'N':off(n,1.6),'S':off(s[::-1],1.6)}
outbound={'N':off(n[::-1],1.6),'S':off(s,1.6)}
in_ids={'N':n_ids,'S':s_ids,'W':[],'E':[]};out_ids={'N':n_ids,'S':s_ids,'W':[],'E':[]}

routes=[]
for r in qa['routes']:
 if r['level']=='upper':
  f,_,t=r['id'].removeprefix('extended_').split('_');core=np.asarray(r['xz'])
  pre=join(inbound[f],core) if f in inbound else np.empty((0,2))
  post=join(outbound[t][::-1],core[::-1])[::-1] if t in outbound else np.empty((0,2))
  a=sample(np.vstack([pre,core,post]))
  routes.append({'id':r['id'],'level':'upper','xz':a.round(5).tolist(),'sourceExtensions':in_ids[f]+out_ids[t]})
 else:
  # Stage51 lower paths already pass both physical vehicles and reach
  # the edge of local traffic range. Longer eastern approach produced
  # motorcycle contacts; keep exact verified geometry instead.
  routes.append(dict(r,sourceExtensions=[]))
for r in routes:
 a=np.array(r.get('xyz',r.get('xz')));v=a[:,[0,-1]]
 r['routeLengthM']=round(np.linalg.norm(np.diff(v,axis=0),axis=1).sum(),3)
 r['endpointDistancesM']=[round(float(np.linalg.norm(v[i]-[538,295])),2) for i in [0,-1]]
 print(r['id'],r['routeLengthM'],r['endpointDistancesM'])
(p/'tools/rubik53_traffic_candidates.json').write_text(json.dumps({'source':'Stage51 verified physical paths; extended along exact connected legacy source road IDs only. Finite route QA, not runtime.' ,'routes':routes},separators=(',',':'))+'\n')
