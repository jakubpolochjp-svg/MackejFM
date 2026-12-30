"""Derive closed MHD route candidates from the existing repository's archived
GTFS stop order, and the same directed map road graph. No GTFS shapes exist in
this source; no new city coverage or direct shortcut is inferred.
"""
import argparse,hashlib,json,math,struct
from pathlib import Path
from collections import defaultdict
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
ORIGIN=np.array([1110.,1070.])
TERMINAL_SERVICE={'307032978','199566517','199766607','199766608','199766611','199766612','493036651','493036652','869742987','38054841','38054842','215115805','724714466'}
DRIVE={'primary','primary_link','secondary','secondary_link','tertiary','tertiary_link','residential','unclassified','living_street'}
def js_data(path):
 raw=Path(path).read_bytes();return raw,json.loads(json.loads(raw.decode().split('JSON.parse(')[1].split(');')[0]))
def sha(x):return hashlib.sha256(x).hexdigest()
def run(inner,outer,bus,patches,out):
 ir,I=js_data(inner);orr,O=js_data(outer);br=Path(bus).read_bytes();s=br.decode();start=s.index('const BUS_LINES=')+len('const BUS_LINES=');lines,_=json.JSONDecoder().raw_decode(s[start:])
 rects=[np.array([40,-738,6440,3102],float)]
 for p in Path(patches).glob('*/height/manifest.json'):rects.append(np.array(json.loads(p.read_text())['rect'],float))
 def contains(points):
  p=np.atleast_2d(points);inside=np.zeros(len(p),bool)
  for r in rects:inside|=np.all((p>=r[:2]+.3)&(p<=r[2:]-.3),axis=1)
  return inside
 # Filter every segment through the union, with a second per-sample gate.
 edges={}
 for r in I['roads']+O['r']:
  if (r[1] not in DRIVE and not (r[1]=='service' and r[-1] in TERMINAL_SERVICE and r[3]=='asphalt')) or r[8] or r[9] in ('private','no'):continue
  q=[tuple(round(v,2) for v in x) for x in r[4]]
  one=r[13] in ('yes','1','-1') or r[12]=='roundabout'
  if r[13]=='-1':q.reverse()
  for a,b in zip(q,q[1:]):
   length=math.dist(a,b)
   if length<.15:continue
   points=np.linspace(a,b,max(2,math.ceil(length/10)+1))
   if not contains(points).all():continue
   edges[a,b]=r
   if not one:edges[b,a]=r
 coverage=[]
 for l in lines:
  # Conservative five-metre external edge guard for archived stop coverage.
  inside=[any(np.all(np.array(st[1:3])>=r[:2]+5) and np.all(np.array(st[1:3])<=r[2:]-5) for r in rects) for st in l['stops']]
  coverage.append({'line':l['id'],'stopCount':len(inside),'insideStops':sum(inside),'archivedTrips':len(l['trips']),'fullyCoveredArchivedTrips':sum(all(inside[i] for i in t[3]) for t in l['trips']),'outsideStops':[st[0] for st,ok in zip(l['stops'],inside) if not ok]})
 stops=[]
 chosen=[]
 for l in lines:
  if l['id'] not in ('302','309','310'):continue
  if l['id']=='302':
   forward=next(t for t in l['trips'] if t[3]==list(range(len(l['stops']))))
   reverse=next(t for t in l['trips'] if t[3]==list(range(len(l['stops'])-1,-1,-1)))
   t=[forward[0]+' + '+reverse[0],None,None,forward[3]+reverse[3][1:]]
  else:t=next(t for t in l['trips'] if len(t[3])>=10 and t[3][0]==t[3][-1])
  chosen.append((l,t))
  for i in t[3][:-1]:
   stop=l['stops'][i];stops.append((l['id'],i,stop))
 arcs=list(edges);A=np.array([a for a,b in arcs]);B=np.array([b for a,b in arcs]);V=B-A;length=np.linalg.norm(V,axis=1);mid=(A+B)*.5
 # All segment projections: few stops, exact distances and no node shortcut.
 splits=defaultdict(list);stopmap={};held_stops=defaultdict(list)
 for line,i,st in stops:
  p=np.array(st[1:3]);t=np.clip(np.sum((p-A)*V,axis=1)/(length**2),0,1);q=A+V*t[:,None];dist=np.linalg.norm(q-p,axis=1)
  k=int(np.argmin(dist))
  if dist[k]>25:
   held_stops[line].append({"name":st[0],"distance":round(float(dist[k]),2)});continue
  a,b=arcs[k];u=tuple(round(float(x),2) for x in q[k]);
  if math.dist(a,u)<.05:u=a
  if math.dist(b,u)<.05:u=b
  if u not in (a,b):
   splits[a,b].append(u)
   if (b,a) in edges:splits[b,a].append(u)
  stopmap[line,i]=(u,float(dist[k]),st)
 # Split edges at each projected GTFS stop, respecting directions.
 e2={}
 for (a,b),r in edges.items():
  s=sorted(set(splits.get((a,b),[])),key=lambda p:math.dist(a,p));nodes=[a]+s+[b]
  for u,v in zip(nodes,nodes[1:]):
   if math.dist(u,v)>.05:e2[u,v]=r
 edges=e2;arcs=list(edges);starts=defaultdict(list);ends=defaultdict(list)
 v=np.array([np.array(b)-np.array(a) for a,b in arcs]);dist=np.linalg.norm(v,axis=1);v/=dist[:,None]
 for k,(a,b) in enumerate(arcs):starts[a].append(k);ends[b].append(k)
 weights=np.array([d*(1.4 if edges[arc][1]=='residential' else 1.) for arc,d in zip(arcs,dist)])
 links=[];cost=[];legal=set()
 for k,(a,b) in enumerate(arcs):
  for nxt in starts[b]:
   cosine=v[k]@v[nxt]
   if cosine<-.4:continue
   links.append((k,nxt));legal.add((k,nxt));cost.append(weights[nxt]+25*(1-cosine))
 graph=csr_matrix((cost,np.array(links).T),shape=(len(arcs),len(arcs)))
 report=[];output=bytearray()
 for l,t in chosen:
  if held_stops[l['id']]:
   report.append({'line':l['id'],'status':'HOLD_STOP_UNSNAPPED','stops':held_stops[l['id']]});continue
  nodes=[stopmap[l['id'],i][0] for i in t[3]]
  solutions=[]
  # Try the initial directed departure, preserving heading at each stop.
  for first in starts[nodes[0]]:
   route=[];stop_arcs=[0];last=None;score=0.;ok=True
   for leg,(a,b) in enumerate(zip(nodes,nodes[1:])):
    begin=[first] if leg==0 else [k for k in starts[a] if (last,k) in legal]
    goals=ends[b]
    if not begin or not goals:ok=False;break
    distance,prev=dijkstra(graph,indices=begin,return_predecessors=True)
    opts=distance[:,goals]+weights[begin,None];row,col=np.unravel_index(opts.argmin(),opts.shape)
    if not np.isfinite(opts[row,col]):ok=False;break
    edge=goals[col];seq=[]
    while edge>=0:seq.append(edge);edge=prev[row,edge]
    seq.reverse();assert arcs[seq[0]][0]==a and arcs[seq[-1]][1]==b
    route+=seq;last=seq[-1];stop_arcs.append(len(route));score+=opts[row,col]
   if ok and (last,first) in legal:solutions.append((score,route,stop_arcs))
  if not solutions:
   report.append({'line':l['id'],'status':'HOLD_NO_CLOSED_PATH'});continue
  score,route,stop_arcs=min(solutions,key=lambda x:x[0]);points=np.array([arcs[route[0]][0]]+[arcs[k][1] for k in route]);seg=np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
  samples=np.linspace(0,seg[-1],max(1,round(seg[-1])),endpoint=False)
  raw=np.column_stack([np.interp(samples,seg,points[:,j]) for j in range(2)])
  smooth=gaussian_filter1d(raw,2.4,axis=0,mode='wrap')
  rows=[edges[arcs[k]] for k in route]
  offset=np.array([0. if (r[13] in ('yes','1','-1') or r[12]=='roundabout') and (r[6] or 1)<=1 else (1.3 if r[1] in ('residential','unclassified','living_street') else 1.55) for r in rows])
  sample_segment=np.minimum(np.searchsorted(seg[1:],samples,side='right'),len(offset)-1);offset=gaussian_filter1d(offset[sample_segment],2.4,mode='wrap')
  direction=np.roll(smooth,-1,axis=0)-np.roll(smooth,1,axis=0);norm=np.linalg.norm(direction,axis=1);right=np.column_stack([-direction[:,1],direction[:,0]])/np.maximum(.05,norm[:,None]);lane=gaussian_filter1d(smooth+right*offset[:,None],1.2,axis=0,mode='wrap')
  # Retain exact stop order and project each pole only on its incoming leg.
  stop_list=[]
  for i,st_index in enumerate(t[3]):
   stop=stopmap[l['id'],st_index][2];q=np.array(stop[1:3]);lo=0 if i==0 else int(np.searchsorted(samples,seg[stop_arcs[i-1]]));hi=min(len(lane),int(np.searchsorted(samples,seg[stop_arcs[i]]))+1 if i else min(len(lane),25));
   if i==len(t[3])-1:lo=max(lo,len(lane)-25)
   if hi<=lo:hi=min(len(lane),lo+1)
   d=np.linalg.norm(lane[lo:hi]-q,axis=1);k=lo+int(d.argmin());stop_list.append({'index':st_index,'name':stop[0],'source':stop[4],'at':k,'separation':round(float(d.min()),2)})
  # Geometry gates, not a proof a 12 m bus can negotiate the turns.
  delta=np.roll(lane,-1,axis=0)-lane;d=np.linalg.norm(delta,axis=1);dprev=np.roll(delta,1,axis=0);cross=np.abs(dprev[:,0]*delta[:,1]-dprev[:,1]*delta[:,0]);radius=np.divide(np.roll(d,1)*d*np.linalg.norm(dprev+delta,axis=1),2*cross,out=np.full_like(d,1e9),where=cross>1e-8)
  status='HOLD_OUTSIDE' if not contains(lane).all() else ('HOLD_TIGHT_CURVATURE' if np.min(radius)<5. else 'STUDY_NEEDS_PHYSICS')
  packed=(lane-ORIGIN).astype('<f4');output.extend(struct.pack('<I',len(packed)));output.extend(packed.tobytes())
  report.append({'line':l['id'],'color':l['color'],'trip':t[0],'source':l['source'],'status':status,'lengthM':round(float(d.sum()),2),'samples':len(lane),'minRadiusM':round(float(radius.min()),2),'tightSamplesBelow5m':int((radius<5).sum()),'bridgeRows':list(dict.fromkeys(r[-1] for r in rows if r[2])),'maxStopSeparation':max(q['separation'] for q in stop_list),'stops':stop_list,'sourceRows':list(dict.fromkeys(r[-1] for r in rows))})
 dest=Path(out);dest.mkdir(parents=True,exist_ok=True);(dest/'bus_routes_study.fm').write_bytes(output);summary={'schema':1,'innerSHA256':sha(ir),'outerSHA256':sha(orr),'archivedBusSHA256':sha(br),'routeSHA256':sha(output),'notice':'Archived 2026 GTFS stop itinerary, no shapes; road-derived working study, not current timetable or verified bus service. Frozen map union maintained.','coverage':coverage,'lines':report};(dest/'bus_routes_study.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
 for r in report:print({k:v for k,v in r.items() if k not in ('stops','sourceRows')})
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--inner',required=True);p.add_argument('--outer',required=True);p.add_argument('--bus',required=True);p.add_argument('--patches',required=True);p.add_argument('--out',required=True);a=p.parse_args();run(a.inner,a.outer,a.bus,a.patches,a.out)
