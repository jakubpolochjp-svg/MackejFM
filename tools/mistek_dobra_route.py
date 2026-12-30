"""Reproducible directed Místek–Dobrá station road graph from existing map data.
No external road geometry, no inferred paved surface, and no virtual teleport link.
The path is a controlled driving-study centerline, not a lane-level survey.
"""
import argparse, hashlib, json, math, struct
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d, minimum_filter1d

KINDS={'primary','primary_link','secondary','secondary_link','tertiary','tertiary_link','residential','unclassified','living_street'}
ORIGIN=np.array([1110.,1070.])
POINTS={'Mistek':(-515.,605.),'Dobra':(4825.47,1682.02)}
def load(p):
    raw=Path(p).read_bytes()
    return raw,json.loads(json.loads(raw.decode().split('JSON.parse(')[1].split(');')[0]))
def sha(raw):return hashlib.sha256(raw).hexdigest()
def radii(path):
    v=np.diff(path,axis=0)
    cross=np.abs(v[:-1,0]*v[1:,1]-v[:-1,1]*v[1:,0])
    radius=np.divide(np.linalg.norm(v[:-1],axis=1)*np.linalg.norm(v[1:],axis=1)*np.linalg.norm(v[:-1]+v[1:],axis=1),2*cross,out=np.full(len(v)-1,1e9),where=cross>1e-8)
    return np.r_[radius[0],radius,radius[-1]]
def run(inner,outer,dest):
    iraw,I=load(inner);oraw,O=load(outer)
    idx={};edges={}
    for r in I['roads']+O['r']:
        if r[1] not in KINDS or r[8] or r[9] in ('private','no'):continue
        points=[(round(a,1),round(b,1)) for a,b in r[4]]
        one=r[13] in ('yes','1','-1') or r[12]=='roundabout'
        if r[13]=='-1':points.reverse()
        for a,b in zip(points,points[1:]):
            if not all(48<x<6432 and -730<z<3094 for x,z in (a,b)) or math.dist(a,b)<.15:continue
            u=idx.setdefault(a,len(idx));v=idx.setdefault(b,len(idx));edges[u,v]=r
            if not one:edges[v,u]=r
    pts=np.array(list(idx));tree=cKDTree(pts);arcs=list(edges)
    starts=defaultdict(list);ends=defaultdict(list)
    for k,(u,v) in enumerate(arcs):starts[u].append(k);ends[v].append(k)
    vec=pts[np.array(arcs)[:,1]]-pts[np.array(arcs)[:,0]]
    distance=np.linalg.norm(vec,axis=1);vec/=distance[:,None]
    weights=np.array([d*(1.4 if edges[arc][1]=='residential' else 1.) for arc,d in zip(arcs,distance)])
    links=[];cost=[]
    for k,(u,v) in enumerate(arcs):
        for nxt in starts[v]:
            angle=vec[k]@vec[nxt]
            if angle<-.58:continue
            links.append((k,nxt));cost.append(weights[nxt]+15*(1-angle))
    graph=csr_matrix((cost,np.array(links).T),shape=(len(arcs),len(arcs)))
    output=bytearray();lane_output=bytearray();adaptive_output=bytearray();manifest=[]
    for src,dst in [('Mistek','Dobra'),('Dobra','Mistek')]:
        a,b=tree.query(np.array([POINTS[src],POINTS[dst]])+ORIGIN)[1]
        d,prev=dijkstra(graph,indices=starts[a],return_predecessors=True)
        candidates=d[:,ends[b]]+weights[starts[a],None]
        origin,goal=np.unravel_index(candidates.argmin(),candidates.shape)
        assert np.isfinite(candidates[origin,goal]),(src,dst)
        edge=ends[b][goal];ids=[b];used=[]
        while edge>=0:
            used.append(edge);ids.append(arcs[edge][0]);edge=prev[origin,edge]
        ids.reverse();used.reverse()
        path=pts[ids];segments=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
        sample=np.arange(0,segments[-1],1.);sample=np.r_[sample,segments[-1]]
        coords=np.column_stack([np.interp(sample,segments,path[:,i]) for i in range(2)])
        smooth=gaussian_filter1d(coords,2.,axis=0,mode='nearest')
        smooth[0]=path[0];smooth[-1]=path[-1]
        data=(smooth-ORIGIN).astype('<f4');output.extend(struct.pack('<I',len(data)));output.extend(data.tobytes())
        rows=[edges[arcs[k]] for k in used]
        # Right-hand diagnostic lane, matching the existing traffic packer.
        offsets=np.array([0. if (r[13] in ('yes','1','-1') or r[12]=='roundabout') and (r[6] or 1)<=1 else (1.22 if r[1] in ('residential','unclassified','living_street') else 1.55) for r in rows])
        at=np.minimum(np.searchsorted(segments[1:],sample,side='right'),len(offsets)-1)
        off=gaussian_filter1d(offsets[at],2.,mode='nearest')
        # Preserve the previously qualified source lane. The separate
        # smoother variant is a held layout study, not a released route.
        direction=np.gradient(smooth,axis=0);norm=np.linalg.norm(direction,axis=1);assert np.all(norm>.01)
        right=np.column_stack([-direction[:,1],direction[:,0]])/norm[:,None]
        lane_world=smooth+right*off[:,None]
        lane=(lane_world-ORIGIN).astype('<f4');lane_output.extend(struct.pack('<I',len(lane)));lane_output.extend(lane.tobytes())
        # Offset inside a tight curve can collapse to a cusp. Fade the
        # offset before smoothing; retain it separately for future QA.
        turn_radius=radii(smooth)
        fade=np.clip((turn_radius-2.5)/4.5,0.,1.)
        fade=gaussian_filter1d(minimum_filter1d(fade,size=7,mode='nearest'),1.8,mode='nearest')
        adaptive=gaussian_filter1d(smooth+right*(off*fade)[:,None],1.2,axis=0,mode='nearest')
        adapted=(adaptive-ORIGIN).astype('<f4');adaptive_output.extend(struct.pack('<I',len(adapted)));adaptive_output.extend(adapted.tobytes())
        source_ids=list(dict.fromkeys(r[-1] for r in rows))
        manifest.append({'from':src,'to':dst,'start':(path[0]-ORIGIN).tolist(),'end':(path[-1]-ORIGIN).tolist(),'sourceDistanceM':round(float(segments[-1]),3),'samples':len(data),'laneMinRadiusM':round(float(radii(lane_world).min()),3),'laneTightSamplesBelow4m':int((radii(lane_world)<4).sum()),'adaptiveMinRadiusM':round(float(radii(adaptive).min()),3),'adaptiveTightSamplesBelow4m':int((radii(adaptive)<4).sum()),'sourceRows':source_ids,'roadNames':list(dict.fromkeys(r[0] for r in rows if r[0])),'bridgeRows':list(dict.fromkeys(r[-1] for r in rows if r[2]))})
    dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
    (dest/'mistek_dobra.fm').write_bytes(output)
    (dest/'mistek_dobra_lanes.fm').write_bytes(lane_output)
    (dest/'mistek_dobra_adaptive_lanes.fm').write_bytes(adaptive_output)
    report={'schema':1,'innerSHA256':sha(iraw),'outerSHA256':sha(oraw),'routeSHA256':sha(output),'lanesSHA256':sha(lane_output),'adaptiveLanesSHA256':sha(adaptive_output),'adaptiveStatus':'HOLD full live route not verified','routes':manifest}
    (dest/'mistek_dobra.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    for r in manifest:print(r['from'],r['to'],r['sourceDistanceM'],r['start'],r['end'],r['roadNames'],r['bridgeRows'],len(r['sourceRows']))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--inner',required=True);p.add_argument('--outer',required=True);p.add_argument('--out',required=True);a=p.parse_args();run(a.inner,a.outer,a.out)
